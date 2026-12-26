# Mock Exam Completo LFCS — 22 Task Pratici (inclusi 7 Scenari Avanzati PBQ/Troubleshooting) con Soluzioni e Verifiche

> **Simulazione Esame Reale LFCS (Linux Foundation Certified System Administrator)**  
> **Durata consigliata**: 120 minuti (Task 1–15 standard) + 60 minuti (Task 16–22 avanzati / troubleshooting PBQ) | **Passing Score**: 66% | **Ambiente**: Ubuntu 22.04/24.04 LTS  
> **Regole**: esegui ogni task in modo **persistente al riavvio** dove richiesto. Verifica sempre il risultato prima di aprire la soluzione.

---

## Dominio 1: Essential Commands (Task 1–3)

### Task 1 — Ricerca File SUID/SGID e Archiviazione Compressa `xz`
Trova tutti i file regolari in `/usr/bin` che hanno il bit **SUID** attivo (indipendentemente dagli altri permessi), salva i loro percorsi ordinati alfabeticamente in `/root/suid_files.txt` scartando eventuali errori di permesso. Inoltre, crea un archivio compresso con algoritmo **xz** chiamato `/root/etc_ssh_backup.tar.xz` contenente l'intera directory `/etc/ssh` preservando tutti i permessi.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Ricerca file con bit SUID attivo (-perm -4000), ordinamento e salvataggio
find /usr/bin -type f -perm -4000 2>/dev/null | sort > /root/suid_files.txt

# 2. Archivio tar compresso xz (-J) preservando permessi (-p)
tar -cJpf /root/etc_ssh_backup.tar.xz /etc/ssh

# Verifiche
head -n 10 /root/suid_files.txt
tar -tvf /root/etc_ssh_backup.tar.xz
file /root/etc_ssh_backup.tar.xz
```

**Spiegazione**: `-perm -4000` (con il segno meno) fa match su qualsiasi file che *includa* il bit SUID `4000` oltre ai normali permessi (es. `4755`). Senza il `-`, `find` cercherebbe solo file con permessi esatti `4000`. Il flag `-J` di `tar` invoca `xz`; `file` conferma che l'archivio è effettivamente `XZ compressed data`.
</details>

---

### Task 2 — Elaborazione Log e Testo con `awk` e `sed`
Dato il file `/etc/passwd`, estrai tutti gli utenti il cui UID è compreso tra `1000` e `60000` (inclusi), formattando ogni riga come `USERNAME -> SHELL`, ordinali alfabeticamente e salvali in `/root/human_users.txt`.  
Inoltre, dato un file `/opt/app/config.ini` contenente commenti `#`, righe vuote e la stringa `DEBUG=true`, crea una copia pulita `/opt/app/config_prod.ini` priva di commenti e righe vuote e con `DEBUG=false`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Estrazione utenti con awk
awk -F: '$3 >= 1000 && $3 <= 60000 { print $1 " -> " $7 }' /etc/passwd | sort > /root/human_users.txt

# 2. Pulizia e sostituzione con sed (senza modificare l'originale)
sed -E '/^\s*(#|$)/d; s/DEBUG=true/DEBUG=false/g' /opt/app/config.ini > /opt/app/config_prod.ini

# Verifiche
cat /root/human_users.txt
cat /opt/app/config_prod.ini
```

**Spiegazione**: `awk -F:` usa `:` come separatore di campo (`$1` = username, `$3` = UID, `$7` = shell). In `sed -E`, `/^\s*(#|$)/d` elimina sia le righe vuote (o con soli spazi) sia le righe che iniziano con `#` (anche indentato).
</details>

---

### Task 3 — Gestione Processi e Priorità (`nice`/`renice`)
Un processo chiamato `backup_worker` (eseguito dall'utente `root`) sta saturando la CPU. Riduci la sua priorità impostando il valore di `nice` a **`+15`** senza terminarlo. Inoltre, avvia il comando `sleep 600` in background con `nice` **`+10`** in modo che non venga terminato alla chiusura del terminale.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Trovare il PID e modificare la niceness a +15
PID=$(pgrep -x backup_worker)
sudo renice -n 15 -p "$PID"

# 2. Avviare sleep 600 con nice +10 immune a SIGHUP
nohup nice -n 10 sleep 600 >/dev/null 2>&1 &

# Verifiche (NI mostra il valore di niceness)
ps -eo pid,ni,comm | grep -E 'backup_worker|sleep'
```

**Spiegazione**: `renice` modifica la priorità di un processo già in esecuzione (`+15` = bassa priorità). `nohup` ignora `SIGHUP` alla chiusura della sessione e `nice -n 10` avvia il nuovo processo con priorità `+10`.
</details>

---

## Dominio 2: Operations Deployment (Task 4–7)

### Task 4 — Parametri Kernel Persistenti (`sysctl`)
Abilita il forwarding IPv4 (`net.ipv4.ip_forward = 1`) e imposta `vm.swappiness = 10` in modo che entrambi i parametri siano attivi **immediatamente** e **persistenti al riavvio**, usando un file dedicato in `/etc/sysctl.d/99-lfcs.conf`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
cat <<'EOF' | sudo tee /etc/sysctl.d/99-lfcs.conf
net.ipv4.ip_forward = 1
vm.swappiness = 10
EOF

sudo sysctl --system

# Verifiche
sysctl net.ipv4.ip_forward vm.swappiness
cat /proc/sys/net/ipv4/ip_forward
cat /proc/sys/vm/swappiness
```

**Spiegazione**: `/etc/sysctl.d/99-lfcs.conf` viene caricato per ultimo (prefisso `99-`), sovrascrivendo eventuali default in `/usr/lib/sysctl.d/`. `sysctl --system` ricarica tutti i file di configurazione senza riavviare.
</details>

---

### Task 5 — Custom `systemd` Service Unit + Drop-In Override
Crea una unit `systemd` chiamata `healthcheck.service` che esegue `/usr/local/bin/healthcheck.sh` come utente `nobody`, con `Restart=on-failure` e `RestartSec=5s`, avviata automaticamente in `multi-user.target`. Successivamente crea un **drop-in override** che aggiunge la variabile d'ambiente `CHECK_INTERVAL=30` e `LimitNOFILE=4096`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Creare la unit principale
cat <<'EOF' | sudo tee /etc/systemd/system/healthcheck.service
[Unit]
Description=Custom Healthcheck Daemon
After=network.target

[Service]
Type=simple
User=nobody
ExecStart=/usr/local/bin/healthcheck.sh
Restart=on-failure
RestartSec=5s

[Install]
WantedBy=multi-user.target
EOF

# 2. Creare il drop-in override in /etc/systemd/system/healthcheck.service.d/override.conf
sudo mkdir -p /etc/systemd/system/healthcheck.service.d
cat <<'EOF' | sudo tee /etc/systemd/system/healthcheck.service.d/override.conf
[Service]
Environment="CHECK_INTERVAL=30"
LimitNOFILE=4096
EOF

# 3. Ricaricare systemd, abilitare e avviare
sudo systemctl daemon-reload
sudo systemctl enable --now healthcheck.service

# Verifiche
systemctl cat healthcheck.service
systemctl status healthcheck.service --no-pager
systemctl show healthcheck.service -p Environment -p LimitNOFILE
```

**Spiegazione**: i drop-in in `<unit>.d/*.conf` permettono di estendere o sovrascrivere direttive senza toccare la unit base. `systemctl show` conferma che i valori effettivi caricati in memoria corrispondono ai requisiti.
</details>

---

### Task 6 — `systemd` Timer Periodico
Crea un `systemd` timer `disk-report.timer` e il relativo `disk-report.service` (`Type=oneshot`) che ogni giorno alle **04:15** esegue `df -h` scrivendo l'output in `/var/log/disk-report.log`. Il timer deve recuperare eventuali esecuzioni mancate a macchina spenta (`Persistent=true`) ed essere abilitato e attivo.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
cat <<'EOF' | sudo tee /etc/systemd/system/disk-report.service
[Unit]
Description=Daily Disk Usage Report

[Service]
Type=oneshot
ExecStart=/bin/sh -c '/usr/bin/df -h > /var/log/disk-report.log'
EOF

cat <<'EOF' | sudo tee /etc/systemd/system/disk-report.timer
[Unit]
Description=Run Disk Usage Report daily at 04:15

[Timer]
OnCalendar=*-*-* 04:15:00
Persistent=true

[Install]
WantedBy=timers.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now disk-report.timer

# Verifiche
systemd-analyze calendar "*-*-* 04:15:00"
systemctl list-timers disk-report.timer
sudo systemctl start disk-report.service && cat /var/log/disk-report.log
```

**Spiegazione**: la redirezione `>` è una funzionalità della shell, quindi in `ExecStart` va invocata esplicitamente tramite `/bin/sh -c '...'` (oppure usando `StandardOutput=file:/var/log/disk-report.log`).
</details>

---

### Task 7 — Container Docker Persistente e Journald Persistente
1. Avvia un container Docker chiamato `lfcs-web` basato su `nginx:alpine`, in background, esposto sulla porta host `8088` verso la porta `80` del container, con mount read-only di `/srv/webdata` su `/usr/share/nginx/html` e restart policy `unless-stopped`.
2. Configura `systemd-journald` affinché i log di sistema siano salvati **persistentemente** su disco tra i riavvii.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Container Docker
sudo mkdir -p /srv/webdata
echo "<h1>LFCS OK</h1>" | sudo tee /srv/webdata/index.html
docker run -d --name lfcs-web \
  -p 8088:80 \
  -v /srv/webdata:/usr/share/nginx/html:ro \
  --restart unless-stopped \
  nginx:alpine

# 2. Journald persistente
sudo mkdir -p /var/log/journal
sudo systemd-tmpfiles --create --prefix /var/log/journal
sudo sed -i 's/^#\?Storage=.*/Storage=persistent/' /etc/systemd/journald.conf
sudo systemctl restart systemd-journald

# Verifiche
curl -s http://127.0.0.1:8088
docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' lfcs-web
ls -ld /var/log/journal/*
```

**Spiegazione**: `:ro` nel volume mount impone la sola lettura nel container. `Storage=persistent` in `journald.conf` e la directory `/var/log/journal` garantiscono che `journalctl -b -1` funzioni dopo il riavvio.
</details>

---

## Dominio 3: Networking (Task 8–11)

### Task 8 — Configurazione Rete Statica con Netplan
Configura l'interfaccia secondaria `ens34` tramite **Netplan** (`/etc/netplan/60-static-ens34.yaml`) con:
- IPv4 statico `10.50.10.20/24` (DHCP disabilitato)
- Rotta statica verso `172.16.0.0/16` via `10.50.10.1`
- Server DNS `1.1.1.1` e `8.8.8.8`  
Imposta i permessi sicuri del file YAML e applica la configurazione.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
cat <<'EOF' | sudo tee /etc/netplan/60-static-ens34.yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    ens34:
      dhcp4: false
      addresses:
        - 10.50.10.20/24
      routes:
        - to: 172.16.0.0/16
          via: 10.50.10.1
      nameservers:
        addresses: [1.1.1.1, 8.8.8.8]
EOF

sudo chmod 600 /etc/netplan/60-static-ens34.yaml
sudo netplan generate
sudo netplan apply

# Verifiche
ip -br addr show ens34
ip route show dev ens34
resolvectl status ens34
```

**Spiegazione**: `chmod 600` evita warning di Netplan sui permessi troppo aperti. `routes:` è la sintassi moderna di Netplan (evita il deprecato `gateway4:`).
</details>

---

### Task 9 — Firewalling con `ufw` (oppure `nftables`)
Configura il firewall `ufw` in modo che:
- Policy di default: blocca tutto il traffico in ingresso (`deny incoming`), consenti tutto in uscita (`allow outgoing`).
- Consenti SSH (`22/tcp`) da qualsiasi sorgente.
- Consenti HTTP (`80/tcp`) e HTTPS (`443/tcp`) **solo** dalla subnet `192.168.50.0/24`.
- Blocca esplicitamente tutto il traffico proveniente dall'IP `203.0.113.99`.
- Abilita il firewall in modo persistente.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
sudo ufw allow from 192.168.50.0/24 to any port 80,443 proto tcp
sudo ufw insert 1 deny from 203.0.113.99
sudo ufw --force enable

# Verifica
sudo ufw status verbose numbered
```

**Spiegazione**: `insert 1 deny from 203.0.113.99` colloca la regola di blocco in **cima** alla lista, così che l'IP malevolo venga bloccato anche sulla porta 22 (poiché UFW valuta le regole in ordine sequenziale *first-match*).
</details>

---

### Task 10 — Hardening del Servizio SSH
Configura il demone OpenSSH in modo che:
1. Il login diretto di `root` sia completamente disabilitato (`PermitRootLogin no`).
2. L'autenticazione tramite password sia disabilitata (`PasswordAuthentication no`), consentendo solo chiavi pubbliche.
3. Solo gli utenti `admin` e `ops` possano autenticarsi via SSH (`AllowUsers admin ops`).
4. Il massimo numero di tentativi di autenticazione sia `3`.  
Assicurati che nessun file drop-in sovrascriva questi parametri e ricarica il servizio senza errori.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# Usare prefisso 01- in sshd_config.d/ per vincere su 50-cloud-init.conf (in OpenSSH vince la PRIMA occorrenza!)
cat <<'EOF' | sudo tee /etc/ssh/sshd_config.d/01-lfcs-hardening.conf
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
AllowUsers admin ops
MaxAuthTries 3
EOF

# Validazione sintassi e verifica parametri effettivi
sudo sshd -t
sudo sshd -T | grep -E '^(permitrootlogin|passwordauthentication|allowusers|maxauthtries) '
sudo systemctl reload ssh
```

**Spiegazione**: su Ubuntu `/etc/ssh/sshd_config` include `/etc/ssh/sshd_config.d/*.conf` in cima. Nominando il file `01-lfcs-hardening.conf`, le direttive vengono lette **prima** di `50-cloud-init.conf` o `60-cloudimg-settings.conf` e hanno precedenza assoluta.
</details>

---

### Task 11 — Nginx Reverse Proxy
Un'applicazione locale risponde su `http://127.0.0.1:9000`. Configura **Nginx** affinché risponda sulla porta `80` per il `server_name app.lfcs.local` inoltrando tutte le richieste a `http://127.0.0.1:9000` e passando gli header `Host` e `X-Real-IP`. Disabilita il sito `default`, valida la configurazione e ricarica Nginx.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
cat <<'EOF' | sudo tee /etc/nginx/sites-available/app-lfcs.conf
server {
    listen 80;
    server_name app.lfcs.local;

    location / {
        proxy_pass http://127.0.0.1:9000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/app-lfcs.conf /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl reload nginx

# Verifica (simulando l'header Host senza modificare DNS)
curl -i -H "Host: app.lfcs.local" http://127.0.0.1/
```

**Spiegazione**: `ln -sf` attiva il VirtualHost in `sites-enabled/`. `nginx -t` verifica la sintassi prima del reload; `curl -H "Host: ..."` permette di testare il vhost immediatamente da localhost.
</details>

---

## Dominio 4: Storage (Task 12–13)

### Task 12 — Software RAID 1 (`mdadm`) + LVM + Mount Persistente
Disponi di due dischi vuoti `/dev/sdb` e `/dev/sdc` (ciascuno da 2 GiB).
1. Crea un array **RAID 1** `/dev/md0` usando `/dev/sdb` e `/dev/sdc`, salvando la configurazione in `/etc/mdadm/mdadm.conf`.
2. Inizializza `/dev/md0` come Physical Volume LVM, crea il Volume Group `vg_raid` e il Logical Volume `lv_vault` da **1 GiB**.
3. Formatta `lv_vault` in **`ext4`** con label `VAULT` e montalo persistentemente su `/mnt/vault` tramite `/etc/fstab`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Creazione RAID 1 e persistenza
sudo mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/sdb /dev/sdc --metadata=1.2
sudo mdadm --detail --scan | sudo tee -a /etc/mdadm/mdadm.conf
sudo update-initramfs -u

# 2. Stack LVM
sudo pvcreate /dev/md0
sudo vgcreate vg_raid /dev/md0
sudo lvcreate -L 1G -n lv_vault vg_raid

# 3. Filesystem ext4 e mount persistente
sudo mkfs.ext4 -L VAULT /dev/vg_raid/lv_vault
sudo mkdir -p /mnt/vault
echo "/dev/vg_raid/lv_vault /mnt/vault ext4 defaults 0 2" | sudo tee -a /etc/fstab
sudo systemctl daemon-reload
sudo mount -a

# Verifiche
cat /proc/mdstat
lvs vg_raid
findmnt /mnt/vault && findmnt --verify
```

**Spiegazione**: l'ordine dello stack è `Dischi -> mdadm RAID -> PV -> VG -> LV -> ext4 -> /etc/fstab`. Salvare `mdadm --detail --scan` in `/etc/mdadm/mdadm.conf` e rigenerare `initramfs` garantisce il riassemblaggio corretto come `/dev/md0` al reboot.
</details>

---

### Task 13 — Cifratura Volume LUKS e Swap File Persistente
1. Cifra la partizione `/dev/sdd1` con **LUKS** usando la passphrase `LfcsSecret2026!`, aprila con nome `secure_vol`, formattala in **`xfs`** e montala su `/mnt/secure` (aggiungendo le voci persistenti in `/etc/crypttab` e `/etc/fstab` usando `none` come keyfile).
2. Crea e attiva persistentemente uno **swap file** `/swap_lfcs` da **512 MiB**.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Cifratura LUKS + XFS
printf "LfcsSecret2026!" | sudo cryptsetup luksFormat /dev/sdd1 -
printf "LfcsSecret2026!" | sudo cryptsetup open /dev/sdd1 secure_vol -
sudo mkfs.xfs /dev/mapper/secure_vol
sudo mkdir -p /mnt/secure

UUID_LUKS=$(sudo blkid -s UUID -o value /dev/sdd1)
echo "secure_vol UUID=${UUID_LUKS} none luks" | sudo tee -a /etc/crypttab
echo "/dev/mapper/secure_vol /mnt/secure xfs defaults 0 0" | sudo tee -a /etc/fstab
sudo mount -a

# 2. Swap file da 512 MiB
sudo dd if=/dev/zero of=/swap_lfcs bs=1M count=512 status=progress
sudo chmod 600 /swap_lfcs
sudo mkswap /swap_lfcs
sudo swapon /swap_lfcs
echo "/swap_lfcs none swap sw 0 0" | sudo tee -a /etc/fstab

# Verifiche
sudo cryptsetup status secure_vol
df -hT /mnt/secure
swapon --show
```

**Spiegazione**: in `/etc/crypttab` si inserisce l'UUID del device cifrato (`/dev/sdd1`), mentre in `/etc/fstab` si monta `/dev/mapper/secure_vol` con `pass=0` per XFS. Per lo swap file, `chmod 600` è obbligatorio per sicurezza e `dd` (a differenza di `fallocate` su XFS/btrfs) garantisce blocchi contigui reali.
</details>

---

## Dominio 5: Users, Groups, Permessi e Sicurezza (Task 14–15)

### Task 14 — Utenti, Directory Collaborativa SGID+Sticky, ACL e `sudo`
1. Crea il gruppo `engineering` (GID `3100`) e gli utenti `marco` e `giulia` con shell `/bin/bash`, home directory e gruppo secondario `engineering`. Imposta la scadenza della password di `marco` a massimo `60` giorni.
2. Crea `/srv/engineering` di proprietà `root:engineering`, accessibile solo al gruppo (`rwx`), con **SGID** e **Sticky Bit** attivi.
3. Concedi tramite **ACL** all'utente `auditor` (già esistente) il permesso di sola lettura ed esecuzione (`rx`) su `/srv/engineering` e su tutti i futuri file creati al suo interno.
4. Consenti a `giulia` di eseguire `systemctl restart nginx` tramite `sudo` senza password usando `/etc/sudoers.d/giulia`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Gruppo, utenti e chage
sudo groupadd -g 3100 engineering
sudo useradd -m -s /bin/bash -G engineering marco
sudo useradd -m -s /bin/bash -G engineering giulia
sudo chage -M 60 marco

# 2. Directory collaborativa (SGID 2000 + Sticky 1000 + 0770 = 3770)
sudo mkdir -p /srv/engineering
sudo chown root:engineering /srv/engineering
sudo chmod 3770 /srv/engineering

# 3. ACL immediata e di default (-d)
sudo setfacl -m u:auditor:rx /srv/engineering
sudo setfacl -m d:u:auditor:rx /srv/engineering

# 4. Sudoers drop-in
echo "giulia ALL=(root) NOPASSWD: /usr/bin/systemctl restart nginx" | sudo tee /etc/sudoers.d/giulia
sudo chmod 440 /etc/sudoers.d/giulia
sudo visudo -c

# Verifiche
id marco; sudo chage -l marco
ls -ld /srv/engineering
getfacl /srv/engineering
sudo -l -U giulia
```

**Spiegazione**: `3770` attiva SGID (`2000`, eredita il gruppo `engineering`) e Sticky Bit (`1000`, impedisce a `marco` di cancellare file di `giulia`). `setfacl -m d:...` imposta la Default ACL per i nuovi oggetti.
</details>

---

### Task 15 — Limiti Risorse PAM, Cron e AppArmor
1. Configura un limite PAM persistente in `/etc/security/limits.d/99-dbadmin.conf` affinché l'utente `dbadmin` abbia `soft nofile 4096`, `hard nofile 32768` e `hard nproc 256`.
2. Configura un cron job di sistema in `/etc/cron.d/audit_snapshot` che ogni lunedì alle `06:00` esegue come `root` il comando `/usr/bin/aa-status > /var/log/apparmor_weekly.log`.
3. Verifica lo stato dei profili **AppArmor** e imposta il profilo `/usr/sbin/tcpdump` in modalità `complain`.

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

```bash
# 1. Limiti PAM
cat <<'EOF' | sudo tee /etc/security/limits.d/99-dbadmin.conf
dbadmin soft nofile 4096
dbadmin hard nofile 32768
dbadmin hard nproc  256
EOF

# 2. Cron job di sistema (ricorda il 6° campo USER = root!)
echo "0 6 * * 1 root /usr/sbin/aa-status > /var/log/apparmor_weekly.log 2>&1" | sudo tee /etc/cron.d/audit_snapshot
sudo chmod 644 /etc/cron.d/audit_snapshot

# 3. AppArmor: verifica e cambio modalità a complain
sudo aa-status
sudo aa-complain /usr/sbin/tcpdump

# Verifiche
sudo su - dbadmin -c "ulimit -Sn && ulimit -Hn && ulimit -Hu"
sudo aa-status | grep -A 5 "complain mode"
```

**Spiegazione**: i file in `/etc/security/limits.d/` hanno precedenza su `/etc/security/limits.conf`. In `/etc/cron.d/` è obbligatorio specificare l'utente (`root`) e usare permessi `0644` (owned by `root:root`), altrimenti `cron` ignora il file per sicurezza. `aa-complain` sposta un profilo AppArmor da `enforce` a `complain` (registra le violazioni senza bloccarle).
</details>

---

## Sezione Avanzata — Scenari ad Alta Difficoltà, PBQ e Troubleshooting (Task 16–22)

> Questi 7 scenari riproducono i casi più insidiosi dell'esame LFCS: guasti multi-livello, vincoli di persistenza, interazioni tra sottosistemi (`cgroups v2`, `nftables` NAT, `mdadm` + `pvmove`, ACL mask, drop-in override) e include l'analisi esplicita dei **distrattori / errori comuni** che fanno perdere punti.

---

### Task 16 (Troubleshooting / Storage) — Volume Pieno con Spazio Libero (`deleted` FD) e Riduzione LVM `ext4`
1. Su `/var/log` un'applicazione segnala `No space left on device`, ma `du -sh /var/log` mostra meno di 100 MiB mentre `df -h /var/log` indica `100%` occupato. Individua il processo che tiene aperto un file eliminato (`(deleted)`) e libera lo spazio **senza** riavviare la macchina.
2. Riduci il Logical Volume `/dev/vg_data/lv_archive` (formattato in **`ext4`**, montato su `/mnt/archive`) da `2 GiB` a **`1 GiB`** in sicurezza senza perdere dati, e verifica integrità e montaggio.

<details>
<summary>Mostra Soluzione, Verifica e Analisi Distrattori</summary>

```bash
# 1. Individuare file eliminati ma ancora aperti (lsof o /proc)
sudo lsof +L1
# oppure senza lsof:
sudo find /proc/*/fd -ls 2>/dev/null | grep '(deleted)'

# Soluzione pulita: ricarica o riavvia il daemon proprietario (es. nginx/rsyslog)
# Oppure, se il processo non puo essere riavviato, tronca il FD a 0 byte:
sudo truncate -s 0 /proc/<PID>/fd/<FD_NUM>

# 2. Riduzione SICURA di LVM ext4 (OBBLIGATORIO smontare prima!)
sudo umount /mnt/archive
sudo lvreduce -r -L 1G /dev/vg_data/lv_archive
# Nota: -r (--resizefs) esegue automaticamente e2fsck -f e resize2fs PRIMA di tagliare l'LV!
sudo mount /mnt/archive

# Verifiche
df -hT /var/log /mnt/archive
lvs /dev/vg_data/lv_archive
```

**Spiegazione degli Errori Comuni / Distrattori**:
- *Distrattore A*: eseguire `lvreduce -L 1G /dev/vg_data/lv_archive` **senza `-r`** (e senza `resize2fs` preventivo) **corrompe istantaneamente il filesystem**, perché tronca i blocchi dell'LV mentre il superblock `ext4` crede ancora che sia 2 GiB!
- *Distrattore B*: tentare di ridurre `ext4` **a caldo (montato)** fallisce sempre (`resize2fs` supporta solo shrink offline); peggio ancora, su **`xfs`** la riduzione è tecnicamente **impossibile**.
- *Distrattore C*: rilanciare `rm` su un file già cancellato non libera i blocchi finché il link count e il contatore di FD aperti non scendono entrambi a zero.
</details>

---

### Task 17 (PBQ / Operations Deployment) — `systemd` Slice `cgroups v2`, Drop-In su `ExecStart` e Porta `<1024` senza Root
1. Crea una slice `systemd` chiamata `prod-apps.slice` con limiti `cgroups v2`: `CPUQuota=30%` e `MemoryMax=256M`.
2. Il servizio esistente `/lib/systemd/system/webapi.service` ha `ExecStart=/usr/bin/python3 /opt/api/app.py --port 8080`. Senza modificare il file in `/lib/systemd/system/`, crea un **drop-in override** affinché:
   - giri nella slice `prod-apps.slice` come utente `apiuser` (non-root);
   - esegua invece `/usr/bin/python3 /opt/api/app.py --port 80`;
   - possa fare bind sulla porta privilegiata `80` tramite `AmbientCapabilities=CAP_NET_BIND_SERVICE`;
   - applichi hardening `ProtectSystem=strict`, `PrivateTmp=true`, `NoNewPrivileges=true` con scrittura consentita solo su `/var/log/webapi`.

<details>
<summary>Mostra Soluzione, Verifica e Analisi Distrattori</summary>

```bash
# 1. Creare la slice custom
cat <<'EOF' | sudo tee /etc/systemd/system/prod-apps.slice
[Unit]
Description=Production Applications Resource Slice
Before=slices.target

[Slice]
CPUQuota=30%
MemoryMax=256M
EOF

# 2. Creare il drop-in override (NOTA: ExecStart= vuoto obbligatorio per azzerare il precedente!)
sudo mkdir -p /etc/systemd/system/webapi.service.d
cat <<'EOF' | sudo tee /etc/systemd/system/webapi.service.d/override.conf
[Service]
Slice=prod-apps.slice
User=apiuser
ExecStart=
ExecStart=/usr/bin/python3 /opt/api/app.py --port 80
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/var/log/webapi
EOF

# 3. Assicurarsi che /var/log/webapi esista (altrimenti errore 226/NAMESPACE!)
sudo mkdir -p /var/log/webapi && sudo chown apiuser:apiuser /var/log/webapi
sudo systemctl daemon-reload
sudo systemctl restart webapi.service

# Verifiche
systemctl cat webapi.service
systemctl show webapi.service -p Slice -p AmbientCapabilities -p ExecStart
systemd-analyze security webapi.service | tail -n 3
```

**Spiegazione degli Errori Comuni / Distrattori**:
- *Distrattore A*: omettere la riga `ExecStart=` vuota nel drop-in genera l'errore `Service has more than one ExecStart= setting, which is only allowed for Type=oneshot services`, impedendo il caricamento della unit!
- *Distrattore B*: modificare direttamente `/lib/systemd/system/webapi.service` viola i requisiti del task e viene sovrascritto dagli aggiornamenti `apt`.
- *Distrattore C*: impostare `ReadWritePaths=/var/log/webapi` quando la directory non esiste ancora fa fallire il servizio con `status=226/NAMESPACE`.
</details>

---

### Task 18 (PBQ / Networking) — Router Linux con `nftables` Stateful + DNAT + Masquerade
La VM funge da router tra `ens33` (WAN) e `ens34` (LAN `10.50.0.0/24`).
1. Abilita in modo persistente l'IPv4 forwarding.
2. Disabilita `ufw` (se attivo) e configura **`/etc/nftables.conf`** affinché:
   - la chain `input` abbia policy `drop`, consentendo `lo`, `established,related`, `icmp` e `22/tcp`;
   - la chain `forward` abbia policy `drop`, consentendo `established,related`, traffico da `ens34` (`10.50.0.0/24`) verso `ens33`, e traffico inoltrato verso `10.50.0.20:443`;
   - il traffico in ingresso su `ens33` porta TCP `8443` venga rediretto (**DNAT**) a `10.50.0.20:443`;
   - il traffico in uscita dalla LAN su `ens33` venga mascherato (**MASQUERADE**).
3. Valida, applica e rendi persistente il servizio `nftables`.

<details>
<summary>Mostra Soluzione, Verifica e Analisi Distrattori</summary>

```bash
# 1. IPv4 forwarding persistente
echo "net.ipv4.ip_forward = 1" | sudo tee /etc/sysctl.d/99-router.conf
sudo sysctl --system

# 2. Disabilitare UFW per evitare conflitti di ruleset
sudo ufw disable 2>/dev/null || true

# 3. Configurazione atomica /etc/nftables.conf
cat <<'EOF' | sudo tee /etc/nftables.conf
#!/usr/sbin/nft -f
flush ruleset

table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;
        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop
        ip protocol icmp accept
        tcp dport 22 accept
    }
    chain forward {
        type filter hook forward priority 0; policy drop;
        ct state established,related accept
        iifname "ens34" oifname "ens33" ip saddr 10.50.0.0/24 accept
        iifname "ens33" oifname "ens34" ip daddr 10.50.0.20 tcp dport 443 accept
    }
    chain output {
        type filter hook output priority 0; policy accept;
    }
}

table ip nat {
    chain prerouting {
        type nat hook prerouting priority -100; policy accept;
        iifname "ens33" tcp dport 8443 dnat to 10.50.0.20:443
    }
    chain postrouting {
        type nat hook postrouting priority 100; policy accept;
        oifname "ens33" ip saddr 10.50.0.0/24 masquerade
    }
}
EOF

# 4. Validazione sintattica, applicazione e persistenza
sudo nft -c -f /etc/nftables.conf
sudo nft -f /etc/nftables.conf
sudo systemctl enable --now nftables

# Verifiche
sysctl net.ipv4.ip_forward
sudo nft list ruleset
systemctl is-enabled nftables
```

**Spiegazione degli Errori Comuni / Distrattori**:
- *Distrattore A*: dimenticare la regola nella chain `forward` per `ip daddr 10.50.0.20 tcp dport 443`! Poiché DNAT avviene in `prerouting` (prima del routing), il pacchetto arriva in `forward` con destinazione già riscritta a `10.50.0.20:443` (non più `8443`) e verrebbe droppato dalla policy `drop`.
- *Distrattore B*: applicare `nft -f /etc/nftables.conf` senza `systemctl enable nftables` perde tutte le regole al riavvio.
- *Distrattore C*: lasciare `ufw` attivo insieme a `nftables` crea tabelle concorrenti nel kernel che droppano il traffico.
</details>

---

### Task 19 (PBQ / Networking) — Netplan VLAN 802.1Q e Policy-Based Routing
Configura su `ens34` tramite **Netplan** (`/etc/netplan/70-vlan200.yaml`) una sub-interfaccia **VLAN 200** (`vlan200`) con:
- IPv4 statico `10.200.0.15/24`;
- default gateway `10.200.0.1` inserito nella **tabella di routing dedicata `200`** (per non entrare in conflitto con la default route della NIC principale `ens33`);
- regola di **policy routing** affinché tutto il traffico con sorgente `10.200.0.0/24` usi la tabella `200` con priorità `100`.

<details>
<summary>Mostra Soluzione, Verifica e Analisi Distrattori</summary>

```bash
cat <<'EOF' | sudo tee /etc/netplan/70-vlan200.yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    ens34: {}
  vlans:
    vlan200:
      id: 200
      link: ens34
      addresses:
        - 10.200.0.15/24
      routes:
        - to: default
          via: 10.200.0.1
          table: 200
      routing-policy:
        - from: 10.200.0.0/24
          table: 200
          priority: 100
EOF

sudo chmod 600 /etc/netplan/70-vlan200.yaml
sudo netplan generate
sudo netplan apply

# Verifiche
ip -d link show vlan200
ip addr show vlan200
ip rule show
ip route show table 200
ip route get 8.8.8.8 from 10.200.0.15
```

**Spiegazione degli Errori Comuni / Distrattori**:
- *Distrattore A*: mettere una seconda `to: default` nella tabella `main` senza `table: 200` (o senza metric più alta) causa **routing asimmetrico** e può interrompere la connettività SSH della macchina d'esame!
- *Distrattore B*: dimenticare la sezione `ethernets: ens34: {}` quando `ens34` non è definita altrove può impedire a `systemd-networkd` di portare UP il link fisico padre.
- *Distrattore C*: usare tabulazioni invece di spazi o permessi `644` sul file YAML.
</details>

---

### Task 20 (Troubleshooting / Storage) — Recovery RAID 1 Degradato (`mdadm`) + Evacuazione Online PV LVM (`pvmove`)
1. L'array Software RAID 1 `/dev/md0` (composto da `/dev/sdb1` e `/dev/sdc1`) è in stato `degraded` perché `/dev/sdc1` è marcato come `faulty`. Rimuovi il disco guasto, aggiungi il nuovo disco `/dev/sdd1`, attendi la sincronizzazione e aggiorna la configurazione persistente di `mdadm` e `initramfs`.
2. Nel Volume Group `vg_app` (composto dai PV `/dev/sde1` e `/dev/sdf1`), devi rimuovere fisicamente `/dev/sde1` **senza downtime** spostando tutti i suoi Physical Extents su `/dev/sdf1`.

<details>
<summary>Mostra Soluzione, Verifica e Analisi Distrattori</summary>

```bash
# 1. Recovery RAID 1
sudo mdadm --detail /dev/md0
sudo mdadm --manage /dev/md0 --remove /dev/sdc1
sudo mdadm --manage /dev/md0 --add /dev/sdd1
# Verifica stato rebuild fino a [UU]
cat /proc/mdstat

# Aggiorna /etc/mdadm/mdadm.conf evitando duplicati e rigenera initramfs
sudo mdadm --detail --scan | sudo tee /etc/mdadm/mdadm.conf
sudo update-initramfs -u

# 2. Evacuazione online PV LVM senza smontare alcun filesystem
sudo pvmove /dev/sde1
sudo vgreduce vg_app /dev/sde1
sudo pvremove /dev/sde1

# Verifiche
sudo mdadm --detail /dev/md0 | grep -E 'State :|Active Devices'
sudo pvs -o pv_name,vg_name,pv_free,pv_used
```

**Spiegazione degli Errori Comuni / Distrattori**:
- *Distrattore A*: eseguire `vgreduce vg_app /dev/sde1` **prima** di `pvmove /dev/sde1` fallisce con `Physical volume "/dev/sde1" still in use` (e forzare con `--removemissing --force` distrugge i dati degli LV!).
- *Distrattore B*: usare `tee -a /etc/mdadm/mdadm.conf` invece di sostituire/ripulire una vecchia voce `ARRAY /dev/md0` crea voci duplicate che generano errori al boot.
- *Distrattore C*: dimenticare `pvremove /dev/sde1` lascia le label LVM sul vecchio disco, che verrà ri-scansionato al prossimo reboot creando conflitti di VG UUID.
</details>

---

### Task 21 (Troubleshooting / Users & Security) — Debug SSH `publickey`, Ripristino ACL Mask e Offboarding Sicuro Account
1. L'utente `deploy` ha la sua chiave pubblica in `/home/deploy/.ssh/authorized_keys`, ma `ssh deploy@localhost` fallisce con `Permission denied (publickey)`. Dai log emerge che i permessi di `/home/deploy` sono `0777` e `authorized_keys` è `0664` di proprietà `root:root`. Risolvi il problema.
2. Sul file `/srv/docs/policy.txt` era stata concessa ACL `u:auditor:rw`, ma dopo un `chmod g-w` l'utente `auditor` non riesce più a scrivere (`#effective:r--`). Ripristina l'accesso in scrittura per `auditor` senza cambiare il proprietario del file.
3. Disabilita **completamente** l'account compromesso `contractor` in modo che non possa accedere né via password, né via chiave SSH, né tramite `su`.

<details>
<summary>Mostra Soluzione, Verifica e Analisi Distrattori</summary>

```bash
# 1. Fix permessi e ownership SSH (StrictModes yes in sshd richiede home non scrivibile da group/other!)
sudo chmod 755 /home/deploy
sudo chmod 700 /home/deploy/.ssh
sudo chmod 600 /home/deploy/.ssh/authorized_keys
sudo chown -R deploy:deploy /home/deploy/.ssh

# 2. Ripristino ACL mask (chmod g-w aveva ridotto la mask a r--)
sudo setfacl -m m::rw /srv/docs/policy.txt
getfacl /srv/docs/policy.txt | grep -E 'auditor|mask'

# 3. Offboarding completo account contractor (blocca password + scadenza passata + shell nologin)
sudo usermod -L -e 1 -s /usr/sbin/nologin contractor

# Verifiche
ls -ld /home/deploy /home/deploy/.ssh /home/deploy/.ssh/authorized_keys
sudo chage -l contractor
grep '^contractor:' /etc/passwd /etc/shadow
```

**Spiegazione degli Errori Comuni / Distrattori**:
- *Distrattore A*: sistemare solo `chmod 600 authorized_keys` ignorando `0777` su `/home/deploy`! Con `StrictModes yes` (default OpenSSH), se la home directory è scrivibile da `group` o `others`, `sshd` **rifiuta silenziosamente** tutte le chiavi pubbliche (visibile in `/var/log/auth.log`: `Authentication refused: bad ownership or modes for directory /home/deploy`).
- *Distrattore B*: usare solo `usermod -L contractor` blocca la password in `/etc/shadow` ma **lascia attivo il login tramite chiavi SSH**! Aggiungere `-e 1` (data scadenza 1970-01-02) e `-s /usr/sbin/nologin` blocca ogni vettore di accesso.
- *Distrattore C*: rilanciare `chmod g+w` sul file invece di `setfacl -m m::rw` funziona solo per caso ma altera i permessi di gruppo: la soluzione precisa e pulita è agire sulla mask (`m::rw`).
</details>

---

### Task 22 (PBQ / Essential Commands & Cron) — Audit Log con `awk`, Backup `tar` con ACL e Cron Job di Sistema Sicuro
1. Analizza `/var/log/auth.log` ed estrai tutti gli indirizzi IPv4 che hanno generato **più di 5** tentativi `Failed password`, salvandoli ordinati per conteggio decrescente (formato `<CONTEGGIO> <IP>`) in `/root/bruteforce_ips.txt`.
2. Crea un cron job di sistema in `/etc/cron.d/srv_backup` che ogni giorno alle **03:10** esegue come `root` un archivio `tar` compresso `xz` di `/srv/docs` preservando ACL e xattr nel file `/var/backups/docs_YYYY-MM-DD.tar.xz` (usando la data dinamica del giorno!).

<details>
<summary>Mostra Soluzione, Verifica e Analisi Distrattori</summary>

```bash
# 1. Estrazione IP con > 5 Failed password (funziona sia per "for user from IP" sia "for invalid user X from IP")
awk '/Failed password/ { for (i=1; i<=NF; i++) if ($i == "from") count[$(i+1)]++ }
     END { for (ip in count) if (count[ip] > 5) print count[ip], ip }' /var/log/auth.log \
  | sort -rn > /root/bruteforce_ips.txt

# 2. Cron job di sistema in /etc/cron.d/srv_backup
# ATTENZIONE:
# - Nessun punto nel filename (es. NO srv_backup.cron su Debian/Ubuntu!)
# - 6o campo USER = root
# - Escape obbligatorio di % come \% nel comando date!
cat <<'EOF' | sudo tee /etc/cron.d/srv_backup
10 3 * * * root /usr/bin/tar --acls --xattrs -cJpf /var/backups/docs_$(/usr/bin/date +\%F).tar.xz /srv/docs 2>/dev/null
EOF
sudo chmod 644 /etc/cron.d/srv_backup
sudo chown root:root /etc/cron.d/srv_backup

# Verifiche
cat /root/bruteforce_ips.txt
ls -l /etc/cron.d/srv_backup
sudo grep -i cron /var/log/syslog | tail -n 10
```

**Spiegazione degli Errori Comuni / Distrattori**:
- *Distrattore A*: scrivere `date +%F` senza backslash `\%` in `/etc/cron.d/srv_backup` fa fallire il cron job perché Vixie/Debian `cron` interpreta il `%` non escapato come **carattere di nuova riga** (troncando il comando a `docs_$(/usr/bin/date +`)!
- *Distrattore B*: chiamare il file `/etc/cron.d/srv_backup.sh` o `srv_backup.conf`: su Ubuntu `run-parts`/`cron` **ignora silenziosamente** i file in `/etc/cron.d/` che contengono punti `.` nel nome!
- *Distrattore C*: in `awk`, prendere una colonna fissa (es. `$11`) su `/var/log/auth.log` sbaglia sulle righe `Failed password for invalid user admin from 1.2.3.4` (dove l'IP slitta a `$13`!). Cercare dinamicamente il token successivo a `"from"` funziona su **entrambi** i formati.
</details>
