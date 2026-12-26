# Lab 01 — Troubleshooting Reale: Inode, File Aperti Cancellati (`lsof +L1`), Systemd e Firewall/SELinux

> **Modalità *Learn by Doing***: Questo laboratorio è pensato per essere eseguito integralmente a mano su una VM Linux di test (Rocky Linux 9 / AlmaLinux 9 / Ubuntu 24.04 LTS). Non contiene script pre-fatti: dovrai simulare i guasti in modo controllato su un loop filesystem isolato (così da non danneggiare il sistema host) e risolverli passo-passo come in produzione e nelle PBQ dell'esame XK0-005.

## Obiettivi di Apprendimento (Domini 4.0, 1.0, 2.0)
1. Simulare e diagnosticare un **esaurimento di inode** (`df -i` al 100% con `df -h` quasi vuoto) e risolverlo senza incappare in `Argument list too long`.
2. Simulare un **file enorme eliminato ma ancora aperto** da un processo, diagnosticarlo con `lsof +L1` e recuperare spazio in due modi (reload/restart e troncamento via `/proc/<PID>/fd/<N>`).
3. Creare, rompere e diagnosticare una **custom unit `systemd`** tramite `systemctl status`, `journalctl -xeu` e `systemd-analyze verify`.
4. Diagnosticare e risolvere un blocco di rete/accesso causato da **firewall (`firewalld`/`ufw`) e SELinux** (su distro RHEL-like) o **AppArmor/permessi** (su Debian/Ubuntu).

---

## Prerequisiti
- Una macchina Linux di test con privilegi `sudo`.
- Pacchetti diagnostici installati: `lsof`, `iproute2` (`ss`), `curl`, `python3` (e `policycoreutils-python-utils` su RHEL/Rocky per `semanage`).

---

## Esercizio 1 — Esaurimento Inode su Filesystem ext4 Isolato

### Passo 1.1: Creare un Loop Filesystem ext4 con Pochi Inode
Creiamo un'immagine disco da 32 MiB formattata in ext4 con un numero ridotto di inode (es. ~1024) e montiamola su `/mnt/lab_inodes`:
```bash
sudo mkdir -p /mnt/lab_inodes
dd if=/dev/zero of=/tmp/lab_inodes.img bs=1M count=32
sudo mkfs.ext4 -N 1024 /tmp/lab_inodes.img
sudo mount -o loop /tmp/lab_inodes.img /mnt/lab_inodes
sudo chmod 777 /mnt/lab_inodes
```

### Passo 1.2: Simulare l'Incidente
Genera 1100 file vuoti all'interno di `/mnt/lab_inodes/sessions`:
```bash
mkdir -p /mnt/lab_inodes/sessions
for i in $(seq 1 1100); do
    touch "/mnt/lab_inodes/sessions/sess_${i}.tmp"
done
```
Osserva l'errore finale: `touch: cannot touch ...: No space left on device`.

### Passo 1.3: Diagnosi e Risoluzione
1. Confronta lo spazio blocchi con gli inode:
   ```bash
   df -h /mnt/lab_inodes
   df -i /mnt/lab_inodes
   ```
   Noterai `Use%` bassissimo (pochi %), ma **`IUse% = 100%`** (`IFree = 0`).
2. Individua la directory responsabile contando i file per sottodirectory:
   ```bash
   find /mnt/lab_inodes -xdev -printf '%h\n' | sort | uniq -c | sort -nr | head -n 5
   ```
3. Rimuovi i file in sicurezza (pattern valido anche per 2 milioni di file):
   ```bash
   find /mnt/lab_inodes/sessions -type f -delete
   ```
4. Verifica il recupero degli inode:
   ```bash
   df -i /mnt/lab_inodes
   ```

---

## Esercizio 2 — File Eliminato ma Ancora Aperto (`lsof +L1`)

### Passo 2.1: Simulare il Processo che Blocca lo Spazio Disco
Avvia un processo Python in background che apre `/mnt/lab_inodes/app_big.log` in scrittura, ci scrive 15 MiB di dati e rimane in esecuzione:
```bash
python3 -c '
import time
f = open("/mnt/lab_inodes/app_big.log", "wb")
f.write(b"A" * (15 * 1024 * 1024))
f.flush()
time.sleep(600)
' &
echo "PID processo simulato: $!"
```

### Passo 2.2: Eliminare il File e Osservare la Discrepanza `df` vs `du`
```bash
rm -f /mnt/lab_inodes/app_big.log
df -h /mnt/lab_inodes
du -sh /mnt/lab_inodes
```
**Osservazione critica**: `du -sh` mostra pochi KB, ma `df -h` mostra ancora ~15–16 MiB occupati!

### Passo 2.3: Diagnosi con `lsof +L1` e Recupero Spazio
1. Trova il processo colpevole e il numero del file descriptor (`FD`):
   ```bash
   sudo lsof +L1 | grep lab_inodes
   ```
   Annota il **PID** (es. `12345`) e il numero **FD** senza la lettera finale `w` (es. `3w` -> `3`).
2. **Metodo A (emergenza senza uccidere il processo)**: tronca il file descriptor tramite `/proc`:
   ```bash
   # Sostituisci <PID> e <FD> con i valori letti da lsof
   : > /proc/<PID>/fd/<FD>
   df -h /mnt/lab_inodes
   ```
   Lo spazio viene liberato **istantaneamente**!
3. **Metodo B (pulizia definitiva)**: termina il processo di test (`kill <PID>`).

---

## Esercizio 3 — Diagnosi di un Servizio Systemd Fallito

### Passo 3.1: Creare una Unit con Errori Intenzionali
Crea `/etc/systemd/system/lab-web.service` con un percorso `ExecStart` errato (es. `/usr/bin/python3_typo`):
```bash
sudo tee /etc/systemd/system/lab-web.service > /dev/null <<'EOF'
[Unit]
Description=Lab Simple HTTP Service
After=network.target

[Service]
Type=simple
WorkingDirectory=/srv/labweb
ExecStart=/usr/bin/python3_typo -m http.server 8088 --bind 127.0.0.1
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

sudo mkdir -p /srv/labweb
echo "<h1>CompTIA Linux+ Lab 01 OK</h1>" | sudo tee /srv/labweb/index.html
sudo systemctl daemon-reload
sudo systemctl start lab-web.service
```

### Passo 3.2: Investigare il Guasto e Ripararlo
1. Ispeziona stato, log e validazione sintattica:
   ```bash
   systemctl status lab-web.service --no-pager
   journalctl -xeu lab-web.service -n 20 --no-pager
   systemd-analyze verify /etc/systemd/system/lab-web.service
   ```
   Noterai `status=203/EXEC` (eseguibile inesistente o non eseguibile).
2. Correggi il file unit usando un override o modificando `ExecStart` in `/usr/bin/python3 -m http.server 8088 --bind 0.0.0.0`:
   ```bash
   sudo sed -i 's|python3_typo|python3|; s|127.0.0.1|0.0.0.0|' /etc/systemd/system/lab-web.service
   sudo systemctl daemon-reload
   sudo systemctl restart lab-web.service
   systemctl is-active lab-web.service
   ss -tulnp | grep 8088
   ```

---

## Esercizio 4 — Firewall (`firewalld` / `ufw`) e Verifica SELinux

1. **Apri la porta `8088/tcp` in modo persistente**:
   - Su **RHEL / Rocky / Fedora (`firewalld`)**:
     ```bash
     sudo firewall-cmd --zone=public --add-port=8088/tcp --permanent
     sudo firewall-cmd --reload
     sudo firewall-cmd --list-ports
     ```
   - Su **Ubuntu / Debian (`ufw`)**:
     ```bash
     sudo ufw allow 8088/tcp
     sudo ufw status numbered
     ```
2. **Solo su sistemi con SELinux Enforcing (`getenforce` == `Enforcing`)**:
   - Verifica il contesto della directory `/srv/labweb`: `ls -Zd /srv/labweb`.
   - Etichetta la directory in modo persistente come contenuto web e applica con `restorecon`:
     ```bash
     sudo semanage fcontext -a -t httpd_sys_content_t "/srv/labweb(/.*)?"
     sudo restorecon -Rv /srv/labweb
     ls -Zd /srv/labweb
     ```
3. **Test finale**:
   ```bash
   curl -i http://127.0.0.1:8088/
   ```

---

## Pulizia dell'Ambiente (Cleanup)
Al termine del laboratorio, rimuovi tutte le risorse di test:
```bash
sudo systemctl disable --now lab-web.service
sudo rm -f /etc/systemd/system/lab-web.service
sudo systemctl daemon-reload
sudo umount /mnt/lab_inodes
sudo rm -rf /mnt/lab_inodes /tmp/lab_inodes.img /srv/labweb
```

## Checklist di Verifica Finale
- [ ] Ho riprodotto `No space left on device` con `df -h` libero e `df -i` al 100%, ripulendo con `find ... -delete`.
- [ ] Ho individuato un file `(deleted)` tramite `lsof +L1` e recuperato spazio troncando `/proc/<PID>/fd/<N>`.
- [ ] Ho diagnosticato un errore `203/EXEC` via `journalctl -xeu`, corretto `ExecStart` e verificato il bind `0.0.0.0:8088` con `ss -tulnp`.
- [ ] Ho aperto la porta `8088/tcp` sul firewall e (se su RHEL-like) verificato il contesto SELinux con `semanage fcontext` + `restorecon`.
