# Lab 03 — Sicurezza Avanzata (ACL/Mask, `chattr`, PKI/OpenSSL, `nftables`), `systemd.timer`, Analisi Log e Troubleshooting Librerie Condivise (`ldd`/`ldconfig`)

> **Modalità *Learn by Doing***: Questo laboratorio avanzato copre gli scenari trasversali più complessi dell'esame **CompTIA Linux+ (XK0-005)** (Domini 1.0, 2.0, 3.0 e 4.0). Tutti i file, i dataset sintetici e il filesystem di test vengono generati in `/tmp/lab03_xk005/` in modo 100% riproducibile e non invasivo.

## Obiettivi di Apprendimento
1. **ACL, `mask` (`#effective`) e Attributi Estesi (`chattr +i`/`+a`)**: riprodurre su un filesystem `ext4` isolato (in `/tmp/lab03_xk005/`) il caso d'esame in cui una ACL sembra concessa ma viene bloccata dalla `mask`, e bloccare/sbloccare un file anche contro `root` con `chattr`.
2. **Pianificazione Moderna con `systemd.timer` + `systemd-analyze calendar`**: creare una coppia `.service` + `.timer` persistente con `OnCalendar` e `RandomizedDelaySec`, verificarne la pianificazione e ispezionare i log via `journalctl`.
3. **Analisi Log di Produzione, PKI OpenSSL e Dry-Run `nftables`**: generare un dataset sintetico realistico (`access.log` e `auth.log`) in `/tmp/lab03_xk005/`, estrarre indicatori di compromissione e banda con pipeline `awk`/`sed`/`sort`/`uniq`, generare e ispezionare un certificato TLS con SAN, e validare un ruleset `nftables` con `nft -c -f`.
4. **Troubleshooting Librerie Condivise (`ldd` / `ldconfig`)**: compilare una vera libreria `.so` e un binario custom in `/tmp/lab03_xk005/`, riprodurre `error while loading shared libraries`, diagnosticarlo con `ldd` e risolverlo sia temporaneamente (`LD_LIBRARY_PATH`) sia in modo persistente (`/etc/ld.so.conf.d/` + `ldconfig`).

---

## Prerequisiti
- Linux con privilegi `sudo` e pacchetti: `acl` (`setfacl`/`getfacl`), `e2fsprogs` (`chattr`/`lsattr`), `openssl`, `nftables` (opzionale per il modulo 3.3), `gcc` (per il modulo 4).
- Prepara la workspace in `/tmp`:
  ```bash
  mkdir -p /tmp/lab03_xk005/{mnt_acl,logs,pki,libdemo}
  cd /tmp/lab03_xk005
  ```

---

## Modulo 1 — SGID, ACL Mask (`#effective`) e `chattr +i` / `+a` su ext4 Isolato

*(Nota tecnica: `/tmp` è spesso montato come `tmpfs`, che non supporta gli attributi `chattr +i`/`+a`. Creiamo quindi un piccolo loop filesystem `ext4` da 16 MiB in `/tmp/lab03_xk005/acl_disk.img` per testare tutto in modo fedele alla produzione!)*

### Passo 1.1: Creare e Montare il Loop Filesystem ext4 con Supporto ACL
```bash
dd if=/dev/zero of=/tmp/lab03_xk005/acl_disk.img bs=1M count=16
sudo mkfs.ext4 -q /tmp/lab03_xk005/acl_disk.img
sudo mount -o loop,acl /tmp/lab03_xk005/acl_disk.img /tmp/lab03_xk005/mnt_acl
```

### Passo 1.2: Riprodurre e Risolvere la Trappola `ACL mask` (`#effective`)
```bash
# Crea directory collaborativa con SGID (2770) e default ACL
sudo mkdir -p /tmp/lab03_xk005/mnt_acl/team_docs
sudo chmod 2770 /tmp/lab03_xk005/mnt_acl/team_docs
sudo touch /tmp/lab03_xk005/mnt_acl/team_docs/policy.txt

# Assegna permessi rwx al tuo utente tramite ACL, poi restringi la mask a r--
sudo setfacl -m "u:${USER}:rwx" /tmp/lab03_xk005/mnt_acl/team_docs/policy.txt
sudo setfacl -m m::r-- /tmp/lab03_xk005/mnt_acl/team_docs/policy.txt

# Ispeziona con getfacl: osserva il commento "#effective:r--" !
getfacl /tmp/lab03_xk005/mnt_acl/team_docs/policy.txt

# Ripristina la mask a rwx e verifica che #effective scompaia
sudo setfacl -m m::rwx /tmp/lab03_xk005/mnt_acl/team_docs/policy.txt
getfacl /tmp/lab03_xk005/mnt_acl/team_docs/policy.txt
```

### Passo 1.3: Attributi Immutabile (`+i`) e Append-Only (`+a`)
```bash
echo "nameserver 10.0.10.53" | sudo tee /tmp/lab03_xk005/mnt_acl/resolv_locked.conf
sudo chattr +i /tmp/lab03_xk005/mnt_acl/resolv_locked.conf
lsattr /tmp/lab03_xk005/mnt_acl/resolv_locked.conf

# Prova a eliminare o modificare il file anche come root: DEVE fallire con "Operation not permitted"!
sudo rm -f /tmp/lab03_xk005/mnt_acl/resolv_locked.conf

# Test append-only (+a) per un file di audit
echo "2026-12-03 INIT" | sudo tee /tmp/lab03_xk005/mnt_acl/audit.log
sudo chattr +a /tmp/lab03_xk005/mnt_acl/audit.log
echo "2026-12-03 APPEND_OK" | sudo tee -a /tmp/lab03_xk005/mnt_acl/audit.log   # Riesce!
echo "OVERWRITE" | sudo tee /tmp/lab03_xk005/mnt_acl/audit.log               # Fallisce!

# Rimozione attributi per consentire la pulizia finale
sudo chattr -i /tmp/lab03_xk005/mnt_acl/resolv_locked.conf
sudo chattr -a /tmp/lab03_xk005/mnt_acl/audit.log
```

---

## Modulo 2 — Pianificazione Moderna con `systemd.timer` (vs `cron`)

### Passo 2.1: Creare lo Script, la Service Unit e la Timer Unit
```bash
cat <<'EOF' | sudo tee /tmp/lab03_xk005/healthcheck.sh > /dev/null
#!/usr/bin/env bash
set -euo pipefail
printf '%s host=%s load="%s"\n' "$(date '+%F %T')" "$(hostname)" "$(cut -d' ' -f1-3 /proc/loadavg)" >> /tmp/lab03_xk005/logs/health.log
EOF
sudo chmod +x /tmp/lab03_xk005/healthcheck.sh

cat <<'EOF' | sudo tee /etc/systemd/system/lab03-health.service > /dev/null
[Unit]
Description=Lab03 System Health Snapshot

[Service]
Type=oneshot
ExecStart=/tmp/lab03_xk005/healthcheck.sh
EOF

cat <<'EOF' | sudo tee /etc/systemd/system/lab03-health.timer > /dev/null
[Unit]
Description=Esegue Lab03 Health Snapshot ogni minuto

[Timer]
OnCalendar=*-*-* *:*:00
RandomizedDelaySec=5s
Persistent=true

[Install]
WantedBy=timers.target
EOF
```

### Passo 2.2: Validazione, Attivazione e Ispezione
```bash
# Valida sintassi unit e calendario
systemd-analyze verify /etc/systemd/system/lab03-health.service /etc/systemd/system/lab03-health.timer
systemd-analyze calendar "Mon..Fri 02:30:00"

# Carica, abilita e verifica il timer
sudo systemctl daemon-reload
sudo systemctl enable --now lab03-health.timer
systemctl list-timers lab03-health.timer --all

# Esegui un trigger immediato della service unit e controlla i log
sudo systemctl start lab03-health.service
journalctl -u lab03-health.service -n 10 --no-pager
cat /tmp/lab03_xk005/logs/health.log
```

---

## Modulo 3 — Dataset Sintetico di Log, PKI OpenSSL e Dry-Run `nftables`

### Passo 3.1: Generare i Dataset di Log in `/tmp/lab03_xk005/logs/`
```bash
cat <<'EOF' > /tmp/lab03_xk005/logs/access.log
198.51.100.12 - - [03/Dec/2026:10:01:01 +0100] "GET /api/v1/users HTTP/1.1" 200 4096
203.0.113.45 - - [03/Dec/2026:10:01:02 +0100] "POST /api/v1/login HTTP/1.1" 500 512
203.0.113.45 - - [03/Dec/2026:10:01:03 +0100] "POST /api/v1/login HTTP/1.1" 500 512
192.0.2.77 - - [03/Dec/2026:10:01:04 +0100] "GET /admin HTTP/1.1" 403 256
203.0.113.45 - - [03/Dec/2026:10:01:05 +0100] "POST /api/v1/login HTTP/1.1" 500 512
198.51.100.12 - - [03/Dec/2026:10:01:06 +0100] "GET /api/v1/orders HTTP/1.1" 200 16384
192.0.2.77 - - [03/Dec/2026:10:01:07 +0100] "GET /api/v1/orders HTTP/1.1" 500 512
198.51.100.99 - - [03/Dec/2026:10:01:08 +0100] "GET /health HTTP/1.1" 200 64
EOF

cat <<'EOF' > /tmp/lab03_xk005/logs/auth.log
Dec  3 10:00:01 srv01 sshd[1201]: Failed password for invalid user admin from 203.0.113.88 port 51234 ssh2
Dec  3 10:00:02 srv01 sshd[1202]: Failed password for invalid user root from 203.0.113.88 port 51235 ssh2
Dec  3 10:00:04 srv01 sshd[1203]: Accepted publickey for opsadmin from 10.0.10.5 port 44120 ssh2
Dec  3 10:00:05 srv01 sshd[1204]: Failed password for root from 203.0.113.88 port 51236 ssh2
Dec  3 10:00:09 srv01 sshd[1205]: Failed password for alice from 192.0.2.15 port 49111 ssh2
EOF
```

### Passo 3.2: Pipeline di Analisi Forense (Stile PBQ XK0-005)
```bash
# 1. Top IP per errori HTTP 500 (colonna 9 == 500)
awk '$9 == 500 {print $1}' /tmp/lab03_xk005/logs/access.log | sort | uniq -c | sort -nr

# 2. Somma totale byte trasferiti (colonna 10) per richieste riuscite (HTTP 200)
awk '$9 == 200 {sum += $10} END {printf "Totale HTTP 200: %d byte (%.2f KiB)\n", sum, sum/1024}' /tmp/lab03_xk005/logs/access.log

# 3. Estrazione IP con tentativi SSH falliti (brute-force) da auth.log
grep "Failed password" /tmp/lab03_xk005/logs/auth.log | grep -Eo 'from ([0-9]{1,3}\.){3}[0-9]{1,3}' | awk '{print $2}' | sort | uniq -c | sort -nr
```

### Passo 3.3: Generazione Certificato TLS con SAN (OpenSSL) & Dry-Run `nftables`
```bash
# 1. Genera chiave privata RSA 2048 e certificato self-signed con Subject Alternative Name (SAN)
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout /tmp/lab03_xk005/pki/web01.key \
  -out /tmp/lab03_xk005/pki/web01.crt \
  -days 365 \
  -subj "/CN=web01.corp.local/O=LinuxPlusLab" \
  -addext "subjectAltName=DNS:web01.corp.local,IP:127.0.0.1"
chmod 600 /tmp/lab03_xk005/pki/web01.key

# Ispeziona date di validità, subject e SAN
openssl x509 -in /tmp/lab03_xk005/pki/web01.crt -noout -subject -dates -ext subjectAltName

# 2. Crea e valida sintatticamente (dry-run -c, NON modifica il firewall host!) un ruleset nftables
cat <<'EOF' > /tmp/lab03_xk005/nftables_test.conf
table inet lab03_filter {
    chain input {
        type filter hook input priority 0; policy drop;
        iifname "lo" accept
        ct state established,related accept
        tcp dport { 22, 443 } accept
    }
}
EOF
# Se nftables è installato:
command -v nft >/dev/null && sudo nft -c -f /tmp/lab03_xk005/nftables_test.conf && echo "Sintassi nftables VALIDA"
```

---

## Modulo 4 — Troubleshooting Librerie Condivise (`ldd` e `ldconfig`)

### Passo 4.1: Compilare una Libreria `.so` Custom e Riprodurre l'Errore
```bash
cd /tmp/lab03_xk005/libdemo
mkdir -p custom_lib

cat <<'EOF' > custom_lib/lab03.c
#include <stdio.h>
void lab03_ping(void) { printf("liblab03.so caricata correttamente!\n"); }
EOF

cat <<'EOF' > main.c
void lab03_ping(void);
int main(void) { lab03_ping(); return 0; }
EOF

# Compila la libreria condivisa e linka l'eseguibile SENZA rpath
gcc -shared -fPIC custom_lib/lab03.c -o custom_lib/liblab03.so
gcc main.c -L./custom_lib -llab03 -o ./checker

# Riproduci l'errore tipico d'esame: "error while loading shared libraries: liblab03.so: cannot open shared object file"
./checker || true
```

### Passo 4.2: Diagnosi con `ldd` e Risoluzione Temporanea vs Persistente
```bash
# 1. Diagnosi: osserva "liblab03.so => not found"
ldd ./checker

# 2. Test temporaneo con LD_LIBRARY_PATH (solo per sessione/debug)
LD_LIBRARY_PATH=/tmp/lab03_xk005/libdemo/custom_lib ./checker

# 3. Risoluzione persistente a livello di sistema tramite /etc/ld.so.conf.d/ + ldconfig
echo "/tmp/lab03_xk005/libdemo/custom_lib" | sudo tee /etc/ld.so.conf.d/lab03.conf
sudo ldconfig

# 4. Verifica finale: ora ldd risolve il path e ./checker funziona senza LD_LIBRARY_PATH!
ldd ./checker | grep liblab03
./checker
```

---

## Pulizia dell'Ambiente (Cleanup)
```bash
sudo systemctl disable --now lab03-health.timer
sudo rm -f /etc/systemd/system/lab03-health.service /etc/systemd/system/lab03-health.timer
sudo systemctl daemon-reload
sudo rm -f /etc/ld.so.conf.d/lab03.conf
sudo ldconfig
sudo umount /tmp/lab03_xk005/mnt_acl
rm -rf /tmp/lab03_xk005
```

## Checklist di Verifica Finale
- [ ] Ho osservato `#effective:r--` in `getfacl` a causa della `mask::r--` e l'ho risolto con `setfacl -m m::rwx`.
- [ ] Ho verificato che `chattr +i` blocca anche `sudo rm` e che `chattr +a` consente solo l'append (`>>` / `tee -a`).
- [ ] Ho creato e attivato `lab03-health.timer` verificando `systemd-analyze verify`, `systemd-analyze calendar` e `systemctl list-timers`.
- [ ] Ho estratto i top IP HTTP 500 e gli IP brute-force SSH con pipeline `awk`/`grep`/`sort`/`uniq -c`.
- [ ] Ho generato e ispezionato un certificato TLS con SAN (`openssl x509 -ext subjectAltName`) e validato `nftables` in dry-run (`nft -c -f`).
- [ ] Ho riprodotto `liblab03.so => not found` con `ldd` e risolto in modo persistente con `/etc/ld.so.conf.d/lab03.conf` + `ldconfig`.
