# Modulo 08: Servizi Core di Produzione — Chrony/PTP, `logrotate`, Nginx `epoll` Internals, Cgroups v2 & NFSv4/Samba

> **Livello:** Principal Linux Systems Engineer / Senior SRE
> **Obiettivo:** Progettare e debuggare i servizi infrastrutturali critici di ogni flotta Linux: sincronizzazione temporale (**Chrony** *slew* vs *step* & **PTP**), rotazione log zero-downtime (**`logrotate`**), **Nginx** (architettura `epoll`, dimensionamento worker/FD, rate limiting token-bucket, upstream keepalive), controllo diretto di **cgroups v2 (`/sys/fs/cgroup/`)** e storage condiviso **NFSv4 / Samba SMB3**.

---

## 1. Sincronizzazione Temporale: Chrony (NTP), *Slew* vs *Step* & PTP

Un orologio disallineato anche di pochi minuti su un server di produzione può causare guasti a cascata:
* Fallimento di **TLS/HTTPS**, **Kerberos/Active Directory** (tolleranza max 5 minuti!), token **JWT/OAuth2** e firme **AWS SigV4**.
* Impossibilità di ricostruire la timeline di un **Incident Response** su log distribuiti.
* Perdita di consenso / corruzione dati in sistemi distribuiti (**`etcd`/Kubernetes**, Raft, Cassandra, Ceph).

### 1.1 Stratum, *Slew* vs *Step* & PTP (`linuxptp`)
* **Stratum**: `Stratum 0` = orologio atomico/GPS; `Stratum 1` = server connesso direttamente a Stratum 0; i server aziendali sono tipicamente `Stratum 2` o `3` (max 15; `16` = non sincronizzato!).
* **Slew (*aggiustamento graduale*)**: Chrony modifica leggermente la frequenza del clock (es. +500 ppm) per riallineare l'ora **senza mai fare salti indietro** — preserva la monotonicità dei timestamp per database e cron!
* **Step (*salto brusco*)**: imposta l'ora di colpo. In `/etc/chrony/chrony.conf` si configura **`makestep 1.0 3`** (consente lo step **solo nei primi 3 aggiornamenti al boot** se lo scarto supera 1 secondo; a regime usa **solo slew**!).
* **PTP (*Precision Time Protocol* — IEEE 1588 / `ptp4l`)**: sfruttando l'hardware timestamping delle NIC enterprise, scende dal millisecondo di NTP alla precisione **sub-microsecondo** (HFT finanza, telco 5G, robotica/IoT industriale).

```bash
timedatectl status                     # Sui server usa SEMPRE fuso UTC: sudo timedatectl set-timezone UTC
chronyc tracking                       # Offset reale (System time), Frequency drift (ppm), Stratum, Root dispersion
chronyc sources -v                     # '^*' = sorgente attiva selezionata, '^+' = candidata, '^?' = irraggiungibile
chronyc sourcestats -v                 # Analisi statistica dello skew per ogni server NTP
```

---

## 2. Rotazione Log senza Downtime (`logrotate`)

Esempio production-ready in **`/etc/logrotate.d/myapp`**:
```text
/var/log/myapp/*.log {
    daily
    rotate 14
    maxsize 200M                       # Ruota anche prima della mezzanotte se il log supera 200 MB!
    missingok
    notifempty
    compress
    delaycompress                      # Lascia .1 non compresso (facilita grep recenti e processi lenti a chiudere il FD)
    create 0640 appuser adm            # Crea il nuovo file con permessi, utente e gruppo precisi
    sharedscripts                      # Esegue postrotate 1 sola volta anche se ruota 10 file .log!
    postrotate
        # Invia SIGHUP / SIGUSR1 al demone così rilascia il vecchio FD e apre il nuovo inode!
        systemctl reload myapp.service >/dev/null 2>&1 || true
    endscript
}
```
* **`postrotate` vs `copytruncate`**:
  * **`postrotate` (gold standard)**: `logrotate` rinomina `app.log` → `app.log.1` (`rename()` è atomica!), crea il nuovo `app.log` e manda `reload`/`USR1` al demone → **zero righe perse e nessun file cancellato bloccato (`lsof +L1`)**.
  * **`copytruncate`**: copia il file e poi chiama `truncate(0)` sull'originale senza toccare il processo. Usalo **solo** con app legacy che non sanno riaprire i log (esiste una minuscola finestra di perdita righe tra copia e troncamento).
* **Test sicuro**: `sudo logrotate -d /etc/logrotate.d/myapp` (dry-run); storico esecuzioni in `/var/lib/logrotate/status`.

---

## 3. Nginx Internals: Architettura `epoll`, Dimensionamento Worker & Tuning Upstream

A differenza dei vecchi server *process-per-connection*, **Nginx** usa 1 processo **Master** (che legge config, apre porte privilegiate e gestisce i worker) e N processi **Worker** single-threaded, **event-driven e non-bloccanti** basati sulla syscall **`epoll()`**: un singolo worker può gestire **10.000+ connessioni simultanee** con pochi MB di RAM!

### 3.1 Dimensionamento Reale (Formula delle Connessioni)
```nginx
worker_processes auto;                 # 1 worker per core CPU fisico/logico
worker_rlimit_nofile 65535;            # Alza il limite FD del worker (allinealo a LimitNOFILE in systemd!)

events {
    worker_connections 4096;           # Max FD simultanei per singolo worker
    multi_accept on;
}
```
* Come **Reverse Proxy**, ogni client usa **2 File Descriptor** (1 socket verso il client + 1 verso il backend upstream):
  $$\text{Max Client Simultanei} \approx \frac{\text{worker\_processes} \times \text{worker\_connections}}{2}$$

### 3.2 Configurazione Production-Grade (TLS 1.3, Rate Limiting Token-Bucket, Upstream Keepalive)
```nginx
# Nel blocco http {}:
# Rate limiting (algoritmo Leaky/Token Bucket): max 20 req/s per IP sorgente (10 MB ≈ 160.000 IP in RAM)
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=20r/s;
limit_req_status 429;

upstream backend_api {
    server 127.0.0.1:8080 max_fails=3 fail_timeout=15s;
    server 127.0.0.1:8081 max_fails=3 fail_timeout=15s;
    keepalive 64;                      # Pool di 64 connessioni TCP persistenti verso i backend (azzera TIME_WAIT!)
}

server {
    listen 443 ssl http2;
    server_name api.example.com;

    ssl_certificate     /etc/letsencrypt/live/api.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.example.com/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_session_cache   shared:SSL:10m;
    ssl_session_timeout 10m;
    server_tokens       off;           # Non esporre la versione esatta di Nginx!
    client_max_body_size 20M;

    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options nosniff always;

    location / {
        limit_req zone=api_limit burst=40 nodelay;
        proxy_pass http://backend_api;
        proxy_http_version 1.1;        # OBBLIGATORIO per usare upstream keepalive!
        proxy_set_header Connection "";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 5s;
        proxy_read_timeout    30s;
    }
}
```
* **Diagnostica Codici Nginx**: `sudo nginx -t && sudo systemctl reload nginx`.
  * **`502 Bad Gateway`**: backend spento, crashato, porta errata, socket Unix con permessi errati o SELinux (`httpd_can_network_connect`).
  * **`504 Gateway Timeout`**: backend lento oltre `proxy_read_timeout` (controlla query DB o deadlock).
  * **`499 Client Closed Request`** (access log): il client ha chiuso la connessione prima che il backend finisse di rispondere!
  * **`413 Payload Too Large`**: aumenta `client_max_body_size`.

---

## 4. Cgroups v2 Internals (`/sys/fs/cgroup/`)

Sui kernel moderni, **cgroups v2** utilizza una **singola gerarchia unificata** sotto `/sys/fs/cgroup/` gestita da `systemd` tramite **Slices**:
* `system.slice`: tutti i demoni di sistema (`nginx.service`, `postgresql.service`).
* `user.slice`: sessioni utenti (`user-1000.slice`).
* `machine.slice`: VM KVM e container (`systemd-nspawn`, Podman, libvirt).

### File di Controllo & Telemetria Nativi in `/sys/fs/cgroup/system.slice/<svc>/`
| File cgroup v2 | Funzionamento Interno | Direttiva `systemd` |
| :--- | :--- | :--- |
| **`cpu.max`** | `50000 100000` → quota 50 ms ogni periodo da 100 ms (= **50% di 1 core**). | `CPUQuota=50%` |
| **`cpu.stat`** | **`nr_throttled`** e **`throttled_usec`**: se crescono rapidamente, il servizio è **frenato dal CFS bandwidth throttling** anche con CPU host scarica! | — |
| **`memory.high`** | **Soft cap**: oltre questa soglia il kernel frena le allocazioni e fa reclaim aggressivo (avviso prima dell'OOM!). | `MemoryHigh=400M` |
| **`memory.max`** | **Hard cap**: oltre questa soglia l'OOM Killer uccide un processo **solo dentro questo cgroup**! | `MemoryMax=512M` |
| **`memory.events`** | Contatori esatti di `high`, `max`, `oom` e **`oom_kill`** subiti dal servizio! | — |
| **`memory.pressure`** | **PSI dedicato al singolo servizio!** | — |
| **`pids.max`** | Tetto massimo di task/thread (immunità totale da fork bomb). | `TasksMax=256` |
| **`io.max`** | Cap banda/IOPS per singolo device `MAJ:MIN rbps=... wbps=... riops=...`. | `IOReadBandwidthMax=` |

```bash
systemd-cgls                           # Albero completo dei cgroup e PID
systemd-cgtop                          # Live top aggregato PER SERVIZIO (CPU, RAM, I/O!)
sudo systemd-run --scope -p CPUQuota=50% -p MemoryMax=256M /usr/local/bin/batch-job.sh
cat /sys/fs/cgroup/system.slice/nginx.service/cpu.stat
cat /sys/fs/cgroup/system.slice/nginx.service/memory.events
```

---

## 5. File Sharing Enterprise: NFSv4 (`hard` vs `soft`, `idmapd`) & Samba SMB3 (`seal`)

### 5.1 NFSv4 (Linux ↔ Linux)
**NFSv4** usa un'unica porta TCP **`2049`** (addio alle porte RPC random di NFSv3!), integra locking e mappatura identità (`idmapd` / Kerberos `sec=krb5p`).
* **Server (`/etc/exports`)**:
  ```text
  /srv/nfs/shared  10.0.1.0/24(rw,sync,no_subtree_check,root_squash)
  ```
  * **`root_squash`** (obbligatorio): mappa `UID 0` del client a `nobody` sul server (impedisce a un client compromesso di piantare binari SUID root sullo share!).
  * Applica senza downtime con **`sudo exportfs -rav`**, verifica con `exportfs -v`.
* **Client (`/etc/fstab`) — La Scelta Critica `hard` vs `soft`**:
  * **`hard`** *(obbligatorio per dati scrivibili/DB)*: se il server NFS cade, i processi client restano in attesa (stato `D`) finché torna online, **impedendo corruzione silenziosa dei file!**
  * **`soft`**: dopo `timeo`/`retrans` restituisce un errore I/O all'app (usalo **solo** su mount **Read-Only** non critici!).
  ```text
  10.0.1.10:/srv/nfs/shared  /mnt/shared  nfs4  _netdev,nofail,hard,timeo=600,retrans=2  0  0
  ```
* **Diagnostica Performance NFS**: `nfsstat -m` (verifica `rsize`/`wsize` negoziati, versione NFS e opzioni reali) e `mountstats`.

### 5.2 Samba / SMB3 (Linux ↔ Windows)
* Config `/etc/samba/smb.conf` (valida sempre con **`testparm`**); password utenti Samba separate da `/etc/shadow` (`sudo smbpasswd -a mario`).
* Mount client Linux cifrato end-to-end (**`vers=3.1.1,seal`**):
  ```text
  //10.0.1.10/share  /mnt/win  cifs  credentials=/root/.smbcreds,vers=3.1.1,seal,_netdev,nofail  0  0
  ```
  *(Proteggi `/root/.smbcreds` con `chmod 600`!)*
