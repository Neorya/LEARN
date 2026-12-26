# Modulo 05: Server Hardening (CIS Benchmark), Backup Consistente 3-2-1-1-0 & Incident Response Forense

> **Livello:** Principal Linux Systems Engineer / Senior SRE & Incident Responder
> **Obiettivo:** Costruire una baseline di **Hardening** difensiva in profondità (*Defense in Depth*) allineata ai **CIS Benchmarks**, progettare **backup transazionalmente consistenti, cifrati e immutabili** a prova di ransomware, applicare il **triage forense (RFC 3227)** per cacciare persistenze/rootkit e padroneggiare **8 Playbook operativi di Incident Response**.

---

## 1. Hardening Difensivo in Profondità (CIS Benchmark Baseline)

La sicurezza di un server Linux non dipende da un singolo firewall, ma da **strati concentrici indipendenti**: anche se un attaccante compromette un'app web, deve restare intrappolato prima di poter fare *privilege escalation* o movimento laterale.

### 1.1 Superficie di Rete, Mount Hardening & `/proc` (`hidepid=2`)
1. **Audit servizi attivi**: `sudo ss -tulpn` e `systemctl list-unit-files --state=enabled`. Disabilita e fai `systemctl mask` di tutto ciò che non serve (es. `avahi-daemon`, `cups`, `rpcbind`).
2. **Isolamento `/proc` (`hidepid=2`)**:
   Di default qualsiasi utente locale può lanciare `ps aux` e leggere argomenti/credenziali di processi altrui! In `/etc/fstab`:
   ```text
   proc  /proc  proc  defaults,hidepid=2,gid=proc  0  0
   ```
   Ogni utente vedrà **solo i propri processi** (mentre `root` e il gruppo `proc`, es. agenti monitoring, vedono tutto).
3. **Mount Options difensive (`/etc/fstab`)**:
   * `/tmp`, `/var/tmp`, `/dev/shm` → `noexec,nosuid,nodev` (impedisce l'esecuzione di binari ELF scaricati in `/tmp`!).
   * `/home` → `nosuid,nodev`.
   * `/boot` → `nosuid,nodev,noexec`.

### 1.2 Hardening Kernel via `sysctl` (`/etc/sysctl.d/99-hardening.conf`)
```ini
# --- Protezione Memoria & Info Leak Kernel ---
kernel.kptr_restrict = 2              # Nasconde indirizzi kernel in /proc/kallsyms (ostacola exploit KASLR bypass)
kernel.dmesg_restrict = 1             # Impedisce a utenti non-root di leggere il ring buffer kernel
kernel.yama.ptrace_scope = 1          # Blocca ptrace/process injection verso processi non-figli (2 = solo CAP_SYS_PTRACE!)
kernel.unprivileged_bpf_disabled = 1  # Impedisce a utenti non privilegiati di caricare programmi eBPF
kernel.kexec_load_disabled = 1        # Impedisce di sostituire il kernel in RAM a caldo (tecnica rootkit/bypass Secure Boot!)
fs.suid_dumpable = 0                  # Nessun core dump di binari SUID (previene dump di password/chiavi da RAM)
fs.protected_hardlinks = 1            # Blocca attacchi race condition via hardlink/symlink in /tmp
fs.protected_symlinks = 1
fs.protected_fifos = 2
fs.protected_regular = 2

# --- Hardening Stack di Rete ---
net.ipv4.conf.all.rp_filter = 1       # Strict Reverse Path Filtering (anti-IP spoofing)
net.ipv4.conf.default.rp_filter = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.conf.all.log_martians = 1    # Logga pacchetti con IP sorgente impossibile
net.ipv4.icmp_echo_ignore_broadcasts = 1
net.ipv4.tcp_rfc1337 = 1              # Protezione contro TIME-WAIT assassination
```

### 1.3 File Integrity Monitoring (`AIDE`), Patch Automatiche & Audit (`lynis`)
* **`AIDE` (*Advanced Intrusion Detection Environment*)**: crea una baseline SHA-256 di tutti i binari (`/bin`, `/sbin`, `/usr/lib`, `/etc`), da conservare **su storage read-only/off-host**; un timer giornaliero segnala qualsiasi file modificato, aggiunto o con permessi cambiati!
  ```bash
  sudo aideinit && sudo aide --check
  ```
* **Patch di Sicurezza Automatiche**:
  * Debian/Ubuntu: `unattended-upgrades` (`/etc/apt/apt.conf.d/50unattended-upgrades`) + check `/var/run/reboot-required`.
  * RHEL/Rocky: `dnf-automatic` (`upgrade_type = security`) + check `needs-restarting -r`.
* **Audit CIS automatizzato**: **`sudo lynis audit system`** (genera *Hardening Index* + lista di remediation prioritarie).

---

## 2. Backup Consistente, Cifrato & Anti-Ransomware (Regola 3-2-1-1-0)

* **3** copie dei dati | **2** supporti diversi | **1** copia Off-Site | **1** copia **Immutabile / Air-Gapped** (es. S3 *Object Lock* in modalità Compliance, dove nemmeno chi ruba le credenziali `root` del server può cancellare gli snapshot!) | **0** errori nei **Restore Drill** periodici.

### 2.1 Consistenza Transazionale dei Database (Errore Mortale da Evitare!)
> [!CAUTION]
> **Non copiare MAI `/var/lib/postgresql` o `/var/lib/mysql` con `rsync`/`tar` mentre il database è acceso!** I file verrebbero letti in istanti diversi a metà di una transazione e il backup sarà **irrimediabilmente corrotto** al momento del ripristino!

Le 3 strategie corrette:
1. **Dump Logico Consistente**: `pg_dump -Fc` / `pg_dumpall` (PostgreSQL) o `mysqldump --single-transaction --routines --triggers` (InnoDB).
2. **Backup Fisico + PITR (*Point-in-Time Recovery*)**: `pgBackRest` / `pg_basebackup` + archiviazione continua dei WAL → permette di ripristinare il DB **al secondo esatto prima di un `DROP TABLE` o di un attacco ransomware!**
3. **Snapshot Atomico LVM/ZFS**: `fsfreeze -f /mnt/data && lvcreate -s ... && fsfreeze -u /mnt/data`.

### 2.2 Pipeline di Backup Production-Grade con `restic` + `systemd.timer`
```bash
#!/usr/bin/env bash
set -euo pipefail
export RESTIC_REPOSITORY="s3:s3.eu-south-1.amazonaws.com/backups-prod-node1"
export RESTIC_PASSWORD_FILE="/root/.restic-pass"   # permessi 0600!

# 1. Dump consistente DB in streaming (senza occupare spazio temporaneo su disco!)
sudo -u postgres pg_dumpall | restic backup --stdin --stdin-filename postgres_dump.sql --tag db

# 2. Backup file di sistema e dati applicativi (cifrato AES-256 lato client + deduplicato)
restic backup /etc /opt/myapp /var/www --exclude-caches --tag fs

# 3. Retention policy (7 giornalieri, 4 settimanali, 6 mensili) + pruning
restic forget --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune

# 4. Verifica crittografica casuale del 5% dei blocchi nel repository!
restic check --read-data-subset=5%
```
*(In produzione esegui lo script tramite `systemd.timer` con **`OnFailure=alert-ops@%n.service`** così vieni avvisato immediatamente in caso di fallimento!)*

---

## 3. Triage Forense Live (RFC 3227) & Threat Hunting su Linux

Se sospetti una compromissione, **NON riavviare e NON uccidere subito i processi sospetti** (distruggeresti la RAM, i socket attivi e i malware *fileless* che esistono solo in memoria!). Segui l'**Ordine di Volatilità (RFC 3227)** raccogliendo prima i dati più volatili verso un disco/server esterno:
1. **Connessioni di rete e stato socket** (`ss -tunap`, `ip neigh`, `nft list ruleset`).
2. **Processi in RAM, FD e binari eseguiti** (`ps auxf`, `/proc/*/exe`, `/proc/*/environ`).
3. **Filesystem in RAM** (`/tmp`, `/dev/shm`, `/run`).
4. **Log e persistenze su disco** (`journalctl`, `/var/log/audit/audit.log`, cron, systemd, SSH, PAM, `LD_PRELOAD`).

### Comandi Essenziali di Threat Hunting Linux
```bash
# 1. Processi eseguiti da cartelle temporanee o con binario cancellato (malware fileless / memfd_create!)
sudo ls -l /proc/*/exe 2>/dev/null | grep -E "deleted|/tmp|/dev/shm|/var/tmp|memfd:"

# 2. Caccia a Rootkit User-Space via LD_PRELOAD (intercetta libc per nascondere processi/file!)
cat /etc/ld.so.preload 2>/dev/null
sudo grep -a "LD_PRELOAD" /proc/*/environ 2>/dev/null

# 3. Verifica integrità crittografica dei binari di sistema (scopre sshd, ps, ls, netstat trojanizzati!)
# RHEL/Rocky:    sudo rpm -Va | grep '^..5'
# Debian/Ubuntu: sudo debsums -c

# 4. Caccia a TUTTE le tecniche classiche di persistenza Linux:
sudo find /home /root -name "authorized_keys" -exec ls -la {} \; -exec cat {} \;
ls -la /etc/cron* /var/spool/cron/crontabs/ /etc/systemd/system/
systemctl list-timers --all
sudo grep -rnE "pam_exec|pam_script" /etc/pam.d/       # Backdoor PAM!
sudo find /etc /usr/local/bin -ctime -3 -ls            # File modificati nei metadati negli ultimi 3 giorni (smaschera timestomping!)
```
> **Regola d'Oro Post-Compromissione:** Se un attaccante ha ottenuto `root`, **non provare mai a "ripulire" il server a mano** (potrebbe aver lasciato un modulo kernel, una backdoor PAM o una modifica nel firmware/initramfs). **Isola la rete, salva le prove forensi, ricostruisci da immagine pulita e ruota TUTTE le chiavi, password e token che erano presenti su quell'host!**

---

## 4. Gli 8 Playbook Operativi di Incident Response

| # | Emergenza in Produzione | Diagnosi Immediata | Causa Radice & Remediation |
| :---: | :--- | :--- | :--- |
| **1** | **Disco `/` al 100% (`df -h`), ma `du` trova solo il 50%** | `sudo lsof +L1` | File cancellati ma ancora aperti in un FD. Esegui `systemctl reload <servizio>` oppure `sudo truncate -s 0 /proc/<PID>/fd/<FD>`. *(Controlla anche file nascosti sotto un mount point con `mount --bind / /mnt/check`!)* |
| **2** | **`No space left on device` con 50% disco libero** | `df -i` → `find /var -xdev -printf '%h\n' \| sort \| uniq -c \| sort -rn \| head` | **Inode esauriti** da milioni di file minuscoli. Pulisci con `sudo find <dir> -type f -delete`. |
| **3** | **Load Average = 25 ma CPU al 5%** | `vmstat 1` (`wa` alto), `ps aux` (stato `D`), `sudo iotop -oPa`, `sudo cat /proc/<PID>/stack` | **I/O Wait**: disco saturo/guasto (`dmesg -T`, `smartctl -A`) o NFS morto. Abbassa priorità (`ionice -c 3`) o sostituisci hardware. |
| **4** | **Processo morto senza errori nei propri log** | `dmesg -T \| grep -iE "oom\|killed"` & `journalctl -k \| grep -i oom` | **OOM Killer**. Controlla memory leak, imposta `MemoryHigh`/`MemoryMax` in `systemd` e cap Heap JVM/Node. |
| **5** | **Servizio `systemd` in stato `failed`** | `systemctl status <svc> -l` + `journalctl -u <svc> -n 50` + `systemd-analyze verify` | Config errata (`nginx -t`/`sshd -t`), permessi `+x`, porta occupata (`ss -tulpn`), blocco SELinux (`ausearch -m avc`). |
| **6** | **Sospetta compromissione / CPU 100% processo ignoto** | `sudo ss -tunap` + `sudo ls -l /proc/*/exe \| grep deleted` + `sudo rpm -Va` | Isola la rete lasciando solo IP admin, acquisisci snapshot + prove volatili, **rebuild pulito** + rotazione segreti. |
| **7** | **Timeout random / pacchetti droppati sotto carico** | `dmesg -T \| grep conntrack` + `ss -s` | **`nf_conntrack` piena** o **porte effimere esaurite**. Alza `nf_conntrack_max`, abilita HTTP Keep-Alive e `tcp_tw_reuse=1`. |
| **8** | **Processi bloccati in `D` su mount NFS irraggiungibile** | `sudo cat /proc/<PID>/stack` + `mount \| grep nfs` | Server NFS caduto su mount `hard`. Ripristina server NFS; se irrecuperabile, smonta con **`sudo umount -l /mnt/nfs`** (*lazy unmount*). |
