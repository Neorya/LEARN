# Lab 03 — Troubleshooting Avanzato: Dataset `/tmp`, ACL Mask, SELinux Equivalence, Quadlet & Bash Scripting

Questo terzo laboratorio avanzato combina scenari reali ad alta difficoltà dell'esame **RHCSA EX200 (RHEL 9)**:
1. **Modulo A (Riproducibile su qualsiasi Linux in `/tmp/lab03_ex200/`)**: generazione automatica di un dataset realistico in `/tmp/lab03_ex200/` (log AVC simulati, file `passwd`/configurazioni, albero file con permessi/ACL mask corrotta/link) per esercitarti con `awk`, `sed`, `grep -E`, `find`, `tar`, `setfacl`/`getfacl` e Bash scripting robusto con exit code e `stderr`.
2. **Modulo B (RHEL 9 / Rocky 9 / AlmaLinux 9)**: troubleshooting end-to-end di Apache su DocumentRoot non standard con **SELinux Equivalence (`semanage fcontext -e`)**, conflitto porta SELinux (`semanage port -m`) e `mv` vs `cp` context trap.
3. **Modulo C (RHEL 9)**: build di un'immagine rootless custom con `Containerfile` (`USER 1001`), bind mount con gestione UID (`:Z,U` / `podman unshare`) e deploy tramite **Podman Quadlet (`.container`)** + `loginctl enable-linger`.
4. **Modulo D**: script di verifica automatica per validare il completamento del laboratorio.

---

## Modulo A — Generazione Dataset in `/tmp/lab03_ex200/` e Sfide Shell/ACL/Scripting

Questo modulo è **100% riproducibile** anche senza dischi secondari né permessi distruttivi sul sistema, perché tutto il dataset viene creato in `/tmp/lab03_ex200/`.

### Passo A.1 — Generazione del Dataset
Esegui questo blocco per creare l'intero ambiente di lavoro in `/tmp/lab03_ex200/`:

```bash
rm -rf /tmp/lab03_ex200
mkdir -p /tmp/lab03_ex200/{logs,configs,tree/alpha,tree/beta,out,bin}

# 1. Genera un mock /var/log/audit/audit.log con denial AVC realistici
cat <<'EOF' > /tmp/lab03_ex200/logs/audit_mock.log
type=AVC msg=audit(1733241001.112:410): avc:  denied  { name_bind } for  pid=2104 comm="httpd" src=8000 scontext=system_u:system_r:httpd_t:s0 tcontext=system_u:object_r:soundd_port_t:s0 tclass=tcp_socket permissive=0
type=AVC msg=audit(1733241005.221:411): avc:  denied  { read } for  pid=2109 comm="httpd" name="index.html" dev="dm-0" ino=1048577 scontext=system_u:system_r:httpd_t:s0 tcontext=unconfined_u:object_r:admin_home_t:s0 tclass=file permissive=0
type=AVC msg=audit(1733241010.334:412): avc:  denied  { name_connect } for  pid=2110 comm="httpd" dest=5432 scontext=system_u:system_r:httpd_t:s0 tcontext=system_u:object_r:postgresql_port_t:s0 tclass=tcp_socket permissive=0
type=SYSCALL msg=audit(1733241010.334:412): arch=c000003e syscall=42 success=no exit=-13 a0=11 comm="httpd" exe="/usr/sbin/httpd"
type=AVC msg=audit(1733241022.500:415): avc:  denied  { write } for  pid=3012 comm="nginx" name="app.log" scontext=system_u:system_r:container_t:s0:c10,c20 tcontext=unconfined_u:object_r:user_home_t:s0 tclass=file permissive=0
EOF

# 2. Genera un mock /etc/passwd e un fstab con errori intenzionali
cat <<'EOF' > /tmp/lab03_ex200/configs/passwd_mock
root:x:0:0:root:/root:/bin/bash
apache:x:48:48:Apache:/usr/share/httpd:/sbin/nologin
natasha:x:1001:1001:Natasha:/home/natasha:/bin/bash
harry:x:1002:1002:Harry:/home/harry:/bin/bash
sarah:x:3533:3533:Service Account:/home/sarah:/sbin/nologin
walhalla:x:1005:1005:Podman User:/home/walhalla:/bin/bash
nobody:x:65534:65534:Kernel Overflow User:/:/sbin/nologin
EOF

cat <<'EOF' > /tmp/lab03_ex200/configs/fstab_broken
# Mock fstab con 3 errori tipici d'esame
UUID=1111-2222 / xfs defaults 0 0
/dev/sdb1 /mnt/data ext4 defualts 0 2
nfs.example.com:/exports/rhome /mnt/nfs nfs defaults 0 0
UUID=9999-8888 /mnt/stratis xfs defaults 0 0
EOF

# 3. Genera file per test find, tar e ACL mask trap
dd if=/dev/zero of=/tmp/lab03_ex200/tree/alpha/big_3m.bin bs=1M count=3 status=none
echo "secret-data-01" > /tmp/lab03_ex200/tree/alpha/report.conf
echo "secret-data-02" > /tmp/lab03_ex200/tree/beta/db.conf
chmod 0644 /tmp/lab03_ex200/tree/alpha/report.conf
chmod 0600 /tmp/lab03_ex200/tree/beta/db.conf

# Simula la trappola ACL mask: assegna rw- all'utente corrente/nobody, poi restringi con chmod g-w!
if command -v setfacl >/dev/null 2>&1; then
    setfacl -m u:nobody:rw- /tmp/lab03_ex200/tree/alpha/report.conf
    chmod g-w /tmp/lab03_ex200/tree/alpha/report.conf
fi

echo "Dataset Lab 03 generato in /tmp/lab03_ex200"
```

### Passo A.2 — Esercizi Pratici sul Dataset (Da Risolvere)

1. **Analisi AVC con `grep`/`awk`**: estrai da `/tmp/lab03_ex200/logs/audit_mock.log` tutte le righe `type=AVC` relative a `comm="httpd"` e salva in `/tmp/lab03_ex200/out/httpd_avc.txt` solo il numero di occorrenze seguito dalle righe trovate.
   ```bash
   grep -E '^type=AVC.*comm="httpd"' /tmp/lab03_ex200/logs/audit_mock.log > /tmp/lab03_ex200/out/httpd_avc.txt
   cat /tmp/lab03_ex200/out/httpd_avc.txt
   ```
   *Domanda diagnostica*: osservando i 3 denial `httpd` appena estratti, quali sono i 3 comandi esatti su RHEL 9 per risolverli?
   - `src=8000` (`soundd_port_t`): **`semanage port -m -t http_port_t -p tcp 8000`** (`-m` perché la porta è già definita!).
   - `name="index.html"` (`admin_home_t`): file spostato con `mv` da `/root` → **`restorecon -Rv /var/www/html`**!
   - `dest=5432` (`postgresql_port_t`): **`setsebool -P httpd_can_network_connect_db on`**!

2. **Estrazione utenti interattivi con `awk`**: estrai da `/tmp/lab03_ex200/configs/passwd_mock` gli username (`$1`) e gli UID (`$3`) degli utenti con `UID >= 1000`, `UID < 65534` e shell `/bin/bash`, salvandoli in `/tmp/lab03_ex200/out/interactive_users.txt` nel formato `username:UID`.
   ```bash
   awk -F: '$3 >= 1000 && $3 < 65534 && $7 == "/bin/bash" {print $1 ":" $3}' \
       /tmp/lab03_ex200/configs/passwd_mock > /tmp/lab03_ex200/out/interactive_users.txt
   cat /tmp/lab03_ex200/out/interactive_users.txt
   ```

3. **Ripristino ACL Mask (`getfacl` / `setfacl`)**: ispeziona `/tmp/lab03_ex200/tree/alpha/report.conf` con `getfacl`: noterai `user:nobody:rw- #effective:r--` perché `chmod g-w` ha modificato la `mask` ACL! Ripristina i permessi effettivi `rw-` per `nobody` senza rimuovere la voce ACL:
   ```bash
   getfacl /tmp/lab03_ex200/tree/alpha/report.conf
   setfacl -m m::rw- /tmp/lab03_ex200/tree/alpha/report.conf
   getfacl /tmp/lab03_ex200/tree/alpha/report.conf | grep -E "nobody|mask"
   ```

4. **Ricerca `find` + Archivio `tar.xz`**: trova tutti i file `.conf` dentro `/tmp/lab03_ex200/tree` e archiviali in `/tmp/lab03_ex200/out/confs.tar.xz` (compressione `xz` = `-J`):
   ```bash
   find /tmp/lab03_ex200/tree -type f -name "*.conf" -print0 | \
       tar --null -T - -cJf /tmp/lab03_ex200/out/confs.tar.xz
   tar -tJf /tmp/lab03_ex200/out/confs.tar.xz
   ```

5. **Script Bash Avanzato con Validazione, `stderr` ed Exit Codes**: crea `/tmp/lab03_ex200/bin/audit_fstab.sh` che accetta un percorso file come `$1`:
   - Se `$# -ne 1` o il file non è leggibile (`[[ ! -r "$1" ]]`), stampa `Usage: $0 <fstab_file>` su **`stderr`** ed esce con codice **`2`**.
   - Controlla se il file contiene il typo `defualts`, un mount `nfs` senza `_netdev` o un mount `stratis` senza `x-systemd.requires=stratisd.service`.
   - Stampa ogni anomalia trovata su `stdout` ed esce con codice **`1`** se trova anomalie, oppure stampa `OK` ed esce con **`0`** se il file è pulito.

   ```bash
   cat <<'EOF' > /tmp/lab03_ex200/bin/audit_fstab.sh
   #!/bin/bash
   set -u

   if [[ $# -ne 1 || ! -r "$1" ]]; then
       echo "Usage: $0 <fstab_file>" >&2
       exit 2
   fi

   FILE="$1"
   ERRORS=0

   if grep -q "defualts" "$FILE"; then
       echo "[ERR] Typo 'defualts' rilevato in $FILE"
       ERRORS=$((ERRORS + 1))
   fi

   if grep -E '^\s*[^#].*\snfs4?\s' "$FILE" | grep -qv '_netdev'; then
       echo "[ERR] Mount NFS senza opzione _netdev rilevato in $FILE"
       ERRORS=$((ERRORS + 1))
   fi

   if grep -E '^\s*[^#].*stratis' "$FILE" | grep -qv 'x-systemd.requires=stratisd.service'; then
       echo "[ERR] Mount Stratis senza x-systemd.requires=stratisd.service rilevato in $FILE"
       ERRORS=$((ERRORS + 1))
   fi

   if [[ $ERRORS -gt 0 ]]; then
       exit 1
   fi

   echo "OK"
   exit 0
   EOF

   chmod +x /tmp/lab03_ex200/bin/audit_fstab.sh
   bash -n /tmp/lab03_ex200/bin/audit_fstab.sh
   /tmp/lab03_ex200/bin/audit_fstab.sh /tmp/lab03_ex200/configs/fstab_broken
   echo "Exit code: $?"
   ```

---

## Modulo B — SELinux Equivalence (`-e`), Porta Occupata (`-m`) e `mv` Trap (Su VM RHEL 9)

Questo modulo va eseguito come **`root`** su una VM RHEL 9 / Rocky 9 / AlmaLinux 9 con SELinux `Enforcing`.

```bash
# 1. Prepara una nuova gerarchia web custom /srv/custom_www/html
dnf install -y httpd policycoreutils-python-utils
mkdir -p /srv/custom_www/html

# 2. Simula la trappola 'mv': crea index.html in /root (contesto admin_home_t) e SPOSTALO con mv!
echo "<h1>Lab 03 - SELinux Equivalence + Port -m OK</h1>" > /root/lab03_index.html
mv /root/lab03_index.html /srv/custom_www/html/index.html
ls -Z /srv/custom_www/html/index.html
# Osserva: ha mantenuto admin_home_t!

# 3. Configura Apache su porta 8000/tcp (già assegnata a soundd_port_t in SELinux!)
cat <<'EOF' > /etc/httpd/conf.d/lab03.conf
Listen 8000
<VirtualHost *:8000>
    DocumentRoot /srv/custom_www/html
    <Directory /srv/custom_www/html>
        Require all granted
    </Directory>
</VirtualHost>
EOF

# 4. Prova semanage port -a (osserva l'errore "Port tcp/8000 already defined") e poi usa -m!
semanage port -l | grep -w 8000
semanage port -m -t http_port_t -p tcp 8000

# 5. Usa una regola di EQUIVALENZA (-e) da /var/www a /srv/custom_www e applica restorecon
semanage fcontext -a -e /var/www /srv/custom_www
restorecon -Rv /srv/custom_www
ls -Z /srv/custom_www/html/index.html
# Atteso: httpd_sys_content_t!

# 6. Firewalld + avvio persistente
firewall-cmd --permanent --add-port=8000/tcp
firewall-cmd --reload
systemctl enable --now httpd
curl -s http://localhost:8000/
```

---

## Modulo C — Podman Rootless Custom `Containerfile`, UID Mapping (`:Z,U`) e Quadlet (Su VM RHEL 9)

Come utente non privilegiato `devpod` (creato nel Lab 02; accedi **sempre** con `ssh devpod@localhost`!):

```bash
ssh devpod@localhost

# 1. Crea una directory di build e un Containerfile rootless con USER 1001
mkdir -p ~/lab03_build ~/lab03_data ~/.config/containers/systemd
cat <<'EOF' > ~/lab03_build/Containerfile
FROM registry.access.redhat.com/ubi9/ubi-minimal:latest
RUN microdnf install -y python3 && microdnf clean all
WORKDIR /app
USER 1001
EXPOSE 8090
CMD ["python3", "-m", "http.server", "8090", "--directory", "/data"]
EOF

# 2. Costruisci l'immagine locale
podman build -t localhost/lab03-pyweb:1.0 ~/lab03_build
echo "<h3>Lab 03 Quadlet + UID 1001 OK</h3>" > ~/lab03_data/index.html

# 3. Crea il file Quadlet ~/.config/containers/systemd/lab03web.container
#    Nota l'opzione :Z,U che applica sia SELinux container_file_t sia chown automatico su UID 1001!
cat <<'EOF' > ~/.config/containers/systemd/lab03web.container
[Unit]
Description=Lab 03 Python Rootless Web Server (Quadlet)
After=network-online.target

[Container]
Image=localhost/lab03-pyweb:1.0
ContainerName=lab03web
PublishPort=8090:8090
Volume=/home/devpod/lab03_data:/data:Z,U

[Service]
Restart=always

[Install]
WantedBy=default.target
EOF

# 4. Verifica sintassi Quadlet con dry-run, ricarica e avvia
/usr/libexec/podman/quadlet -dryrun -user
systemctl --user daemon-reload
systemctl --user start lab03web.service
systemctl --user status lab03web.service --no-pager

# 5. Linger obbligatorio + verifica
loginctl enable-linger devpod
curl -s http://localhost:8090/
```
*(Come `root`, ricorda `firewall-cmd --permanent --add-port=8090/tcp && firewall-cmd --reload` se vuoi raggiungerlo da remoto).*

---

## Modulo D — Script di Verifica Automatica & Checklist

Esegui questo script per verificare automaticamente tutti gli artefatti del **Modulo A** in `/tmp/lab03_ex200/`:

```bash
cat <<'EOF' > /tmp/lab03_ex200/verify_lab03.sh
#!/bin/bash
PASS=0; FAIL=0
check() {
    if eval "$2"; then
        echo "[PASS] $1"; PASS=$((PASS+1))
    else
        echo "[FAIL] $1"; FAIL=$((FAIL+1))
    fi
}

check "Estrazione 3 AVC httpd" '[[ $(wc -l < /tmp/lab03_ex200/out/httpd_avc.txt) -eq 3 ]]'
check "Estrazione utenti interattivi (natasha, harry, walhalla)" '[[ $(wc -l < /tmp/lab03_ex200/out/interactive_users.txt) -eq 3 ]] && grep -q "^natasha:1001$" /tmp/lab03_ex200/out/interactive_users.txt'
check "Archivio tar.xz valido contenente 2 file .conf" '[[ $(tar -tJf /tmp/lab03_ex200/out/confs.tar.xz | wc -l) -eq 2 ]]'
check "Script audit_fstab.sh eseguibile e sintassi valida" '[[ -x /tmp/lab03_ex200/bin/audit_fstab.sh ]] && bash -n /tmp/lab03_ex200/bin/audit_fstab.sh'
check "audit_fstab.sh rileva errori (exit=1)" '/tmp/lab03_ex200/bin/audit_fstab.sh /tmp/lab03_ex200/configs/fstab_broken >/dev/null; [[ $? -eq 1 ]]'
check "audit_fstab.sh senza argomenti esce con 2 su stderr" '/tmp/lab03_ex200/bin/audit_fstab.sh 2>/tmp/lab03_ex200/out/err.tmp; [[ $? -eq 2 && -s /tmp/lab03_ex200/out/err.tmp ]]'

if command -v getfacl >/dev/null 2>&1; then
    check "ACL mask ripristinata (nobody effettivo rw-)" 'getfacl -p /tmp/lab03_ex200/tree/alpha/report.conf | grep -q "^user:nobody:rw-$"'
fi

echo "----------------------------------------"
echo "Risultato Modulo A: PASS=$PASS  FAIL=$FAIL"
EOF
chmod +x /tmp/lab03_ex200/verify_lab03.sh
/tmp/lab03_ex200/verify_lab03.sh
```

### Checklist Completa (Moduli A + B + C)
- [ ] Lo script `/tmp/lab03_ex200/verify_lab03.sh` riporta `FAIL=0`.
- [ ] *(Su VM RHEL 9)* `semanage fcontext -l -C` mostra la regola di equivalenza `/srv/custom_www = /var/www` e `curl http://localhost:8000/` risponde `200 OK` con `getenforce` = `Enforcing`.
- [ ] *(Su VM RHEL 9)* `loginctl show-user devpod -p Linger` restituisce `Linger=yes` e, dopo `systemctl reboot`, `curl http://localhost:8090/` risponde subito senza fare login come `devpod`.
