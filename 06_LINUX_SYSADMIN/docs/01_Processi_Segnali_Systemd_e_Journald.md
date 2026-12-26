# Modulo 01: Processi, `task_struct`, Scheduler (CFS/EEVDF), IPC, `/proc`, `lsof`/`strace`, `systemd` & `journald`

> **Livello:** Principal Linux Systems Engineer / Senior SRE
> **Obiettivo:** Comprendere la meccanica interna dei processi nel kernel (`task_struct`, `clone()`, CoW, Process Groups/Sessions, Scheduler CPU, NUMA, IPC), padroneggiare la diagnostica profonda tramite `/proc`, `lsof` e `strace`, progettare architetture di servizi `systemd` production-grade (Socket Activation, Watchdog, Sandboxing Seccomp) e gestire `journald` in ambienti enterprise.

---

## 1. Internals dei Processi nel Kernel Linux

### 1.1 `task_struct`, `fork()`/`clone()`, Copy-on-Write e Thread (LWP)
Nel kernel Linux non esiste una distinzione strutturale tra "processo" e "thread": ogni unità schedulabile è un **`struct task_struct`**.
* **`fork()`** (internamente `clone(SIGCHLD, ...)`) crea una copia del chiamante con spazio di indirizzi separato ma usando **Copy-on-Write (CoW)**: il kernel duplica solo le *Page Tables* marcando le pagine fisiche in sola lettura (`RO`). Se uno dei due processi scrive su una pagina, scatta un *page fault* trasparente e il kernel copia **solo quella singola pagina da 4 KB**! *(Ecco perché Redis da 32 GB può fare `fork()` per `BGSAVE` in pochi millisecondi senza raddoppiare subito la RAM — ma attenzione: se durante il backup arrivano molte scritture, il CoW può far esplodere la RAM!)*
* **`pthread_create()`** chiama **`clone(CLONE_VM | CLONE_FS | CLONE_FILES | CLONE_SIGHAND | CLONE_THREAD, ...)`**: crea una nuova `task_struct` con il proprio stack e proprio **TID** (*Thread ID*), ma che condivide memoria (`CLONE_VM`), tabella FD (`CLONE_FILES`) e **TGID** (*Thread Group ID*, cioè il "PID" visibile in `ps`).
* **`execve()`** non crea un nuovo processo: sostituisce l'immagine binaria (codice, dati, heap, stack) dentro lo **stesso PID**, mantenendo aperti i File Descriptor che non hanno il flag **`FD_CLOEXEC`** (*Close-on-Exec*).

### 1.2 Process Groups (`PGID`), Sessions (`SID`) e Controllo Terminale
```bash
ps -eo pid,ppid,pgid,sid,tty,stat,comm
```
* **Process Group (`PGID`)**: insieme di processi creati in una pipeline (es. `cat log | grep err | wc -l` hanno tutti lo stesso `PGID`). Quando premi `Ctrl+C`, il driver TTY invia `SIGINT` all'intero *foreground process group*!
* **Session (`SID`)**: collezione di Process Groups collegati a un terminale di controllo (`pts/0`). Quando la connessione SSH cade, il kernel invia **`SIGHUP`** al session leader (la shell), che lo inoltra ai job figli!
* **Come staccare correttamente un processo dal terminale**:
  * Interattivo ad-hoc: `tmux` / `screen` (mantiene vivo un PTY virtuale) oppure `nohup cmd >out.log 2>&1 &` (ignora `SIGHUP`) o `setsid cmd` (nuova sessione senza TTY).
  * In produzione: **sempre e solo una unit `systemd`** (mai lasciare demoni in produzione dentro `nohup` o `tmux`!).

### 1.3 Stati dei Processi (`STAT`) — Anatomia Diagnostica Completa

| Stato | Significato Kernel | Consumo Risorse | Come Diagnosticare e Risolvere |
| :---: | :--- | :--- | :--- |
| **`R`** | **Running / Runnable**: sulla CPU oppure nella run queue dello scheduler. | CPU alta | Se `r > nproc` in `vmstat`, controlla `pidstat 1` e `perf top`. |
| **`S`** | **Interruptible Sleep**: fermo in una wait queue (`epoll_wait`, `futex`, `poll`), svegliabile da segnali. | Minimo (solo RAM) | Stato normale di quasi tutti i demoni idle. |
| **`D`** | **Uninterruptible Sleep**: bloccato dentro una routine kernel che **non può essere interrotta da segnali** (tipicamente attesa risposta hardware disco/NVMe o mount NFS `hard`). **`kill -9` NON ha effetto!** | **Aumenta il Load Average!** | Esegui **`sudo cat /proc/<PID>/stack`** per vedere la funzione C esatta del kernel in cui è bloccato (es. `nfs_wait_bit_uninterruptible` o `io_schedule`), poi verifica `dmesg -T` e `iostat -xz 1`! |
| **`Z`** | **Zombie (`<defunct>`)**: processo già terminato (`exit()`), memoria e FD liberati, resta solo la riga in tabella processi finché il padre non esegue `waitpid()`. | 0 RAM, ma occupa 1 slot PID (`kernel.pid_max`) | **`kill -9` sullo Zombie non fa nulla!** Trova il padre (`ps -o ppid= -p <ZPID>`), invia `kill -CHLD <PPID>` o riavvia il padre. Se il padre muore, il kernel riassegna lo zombie a **PID 1 (`systemd`)** che lo raccoglie immediatamente (*reaping*). |
| **`T` / `t`** | **Stopped / Tracing Stop**: fermato da `SIGSTOP`/`Ctrl+Z` (`T`) o da `ptrace` (`t`). | Congelato in RAM | Riprendi con `kill -CONT <PID>`. |

---

## 2. Scheduler CPU (CFS / EEVDF), Context Switch, CPU Affinity & NUMA

### 2.1 Come lo Scheduler Decide Chi Va su CPU
Linux usa uno scheduler preemptive a classi:
1. **Real-Time (`SCHED_FIFO`, `SCHED_RR`)**: priorità 1–99 (usate da thread critici kernel/audio/robotica; se un thread RT va in loop infinito, congela il core!).
2. **Normal (`SCHED_OTHER`)**: gestito da **CFS (*Completely Fair Scheduler*)** fino al kernel 6.5 e da **EEVDF (*Earliest Eligible Virtual Deadline First*)** dal kernel 6.6+ (ottimizzato per ridurre la latenza dei task interattivi).
   * Ogni task accumula tempo virtuale (`vruntime`) pesato dal valore **`nice`** (`-20` = peso altissimo → `vruntime` avanza lentamente → ottiene molta CPU; `+19` = peso bassissimo).
   * Ogni livello di `nice` cambia la quota CPU di circa il **10%** (un processo a `nice -10` ottiene ~10× la CPU di uno a `nice 0` in contesa).

### 2.2 Context Switch, CPU Affinity (`taskset`) & NUMA (`numactl`)
```bash
# Controlla context switch volontari vs involontari per singolo PID ogni secondo:
pidstat -w 1 5
# cswch/s  (volontari): il processo cede la CPU perché aspetta I/O o lock
# nvcswch/s (involontari): lo scheduler gli toglie la CPU per fine time-slice -> CONTESA CPU!

# Controlla topologia core, cache L1/L2/L3 e nodi NUMA:
lscpu -e
numactl --hardware

# Vincola un processo critico (es. packet processing / database worker) a core dedicati (CPU Pinning):
taskset -cp 0-3 <PID>
# Avvia un processo allocando RAM e CPU esclusivamente sul Nodo NUMA 0 (evita latenza cross-socket UPI/InfinityFabric!):
numactl --cpunodebind=0 --membind=0 /opt/myapp/server
```

---

## 3. Radiografia Completa di `/proc/<PID>/`, IPC, `lsof` e `strace`

### 3.1 I File d'Oro dentro `/proc/<PID>/`
| File `/proc/<PID>/...` | Cosa Contiene | Caso d'Uso Diagnostico Reale |
| :--- | :--- | :--- |
| **`exe`** | Symlink al binario reale su disco. | Se vedi `/usr/sbin/nginx (deleted)`, il binario è stato aggiornato su disco ma il processo gira ancora la vecchia versione in RAM (o è un malware fileless!). |
| **`cmdline`** & **`environ`** | Argomenti di avvio e variabili d'ambiente (separati da `\0`). | `tr '\0' ' ' < /proc/<PID>/cmdline` — verifica flag reali passati al processo. |
| **`fd/`** & **`fdinfo/`** | Tutti i File Descriptor aperti e i loro offset/flag/pos. | Verifica a quale file o socket punta ogni FD e se l'offset sta avanzando (`cat /proc/<PID>/fdinfo/3` ripetuto: capisci se un processo lento sta davvero leggendo o è fermo!). |
| **`limits`** | Soft limit e Hard limit effettivi del processo. | Verifica `Max open files` (`LimitNOFILE`) reale senza indovinare! |
| **`status`** & **`smaps_rollup`** | `Uid`, `CapEff`, `Seccomp`, `Threads`, `VmRSS`, **`Pss`**, `voluntary_ctxt_switches`. | Radiografia completa di sicurezza e memoria reale (`PSS`). |
| **`stack`** | Stack trace delle funzioni del kernel attualmente in esecuzione. | **Unico modo rapido per capire perché un processo è inchiodato in stato `D`!** |
| **`io`** | `rchar`, `wchar`, `read_bytes`, `write_bytes` (I/O fisico reale su storage). | Scopre chi sta scrivendo gigabyte su disco anche se non hai `iotop` installato! |

### 3.2 Meccanismi IPC Linux
* **Pipe anonime (`|`) & FIFO (`mkfifo`)**: buffer circolare nel kernel (64 KB default); il writer si blocca se il buffer è pieno, riceve `SIGPIPE` se il reader chiude.
* **Unix Domain Sockets (`/run/*.sock`)**: comunicazione locale full-duplex tra processi con **zero overhead TCP/IP** (niente checksum, routing o congestion control) e sicurezza tramite permessi POSIX/ACL sul file `.sock`! Ispeziona tutti i socket Unix con **`ss -xlp`**.
* **Shared Memory (`/dev/shm` POSIX & System V `ipcs -m`)**: memoria condivisa a velocità RAM (usata da PostgreSQL `shared_buffers`, NGINX, browser).

### 3.3 `lsof` e `strace` — Ricette Diagnostiche Avanzate
```bash
# --- lsof ---
sudo lsof -iTCP -sTCP:LISTEN -P -n       # Porte TCP in ascolto (-P/-n evitano risoluzioni DNS lente)
sudo lsof +L1                            # File cancellati (link count < 1) ma ANCORA APERTI!
sudo lsof +D /mnt/data                   # Tutti i processi che tengono occupato un mount point
sudo lsof -p <PID>                       # Tutti i file, librerie .so e socket aperti da un PID

# --- strace ---
# 1. Perché il binario fallisce all'avvio senza log? Traccia apertura file e errori (-Z mostra SOLO le syscall fallite!)
strace -f -Z -e trace=file /usr/bin/myapp

# 2. Traccia connessioni di rete e timeout con timestamp microsecondi (-tt) e durata esatta (-T)
sudo strace -f -tt -T -e trace=network -s 256 -p <PID>

# 3. Sommario statistico delle syscall che rubano più tempo (-c)
sudo strace -c -f -p <PID>
```
> **Avvertenza Production:** `strace` sospende il processo tramite `ptrace` due volte per ogni syscall (overhead 10×–50×). Su processi ad altissimo throughput usalo solo per pochi secondi o passa a **eBPF (`opensnoop`/`bpftrace`)**.

---

## 4. Segnali POSIX e Priorità I/O (`nice` / `ionice`)

| Segnale | Num | Azione Default | Intercettabile? | Uso Sistemistico |
| :--- | :---: | :--- | :---: | :--- |
| **`SIGHUP`** | `1` | Terminate | Sì | Ricarica configurazione a caldo (`nginx`, `sshd`, `haproxy`, `prometheus`). |
| **`SIGINT`** | `2` | Terminate | Sì | Interruzione interattiva (`Ctrl+C`). |
| **`SIGQUIT`** | `3` | Core dump | Sì | `Ctrl+\`: forza stack dump (es. JVM thread dump su stdout!). |
| **`SIGKILL`** | `9` | Terminate | **NO** | Uccisione immediata dal kernel: nessuna pulizia, rischio corruzione dati/lock orfani! |
| **`SIGUSR1`/`2`** | `10`/`12` | Terminate | Sì | Segnali applicativi: es. Nginx `USR1` riapre i log dopo `logrotate`; `dd` `USR1` stampa progresso! |
| **`SIGTERM`** | `15` | Terminate | Sì | **Default di `kill`**: graceful shutdown (chiude connessioni, flush su disco). |
| **`SIGCONT`** | `18` | Continue | Sì | Riprende un processo congelato da `SIGSTOP`. |
| **`SIGSTOP`** | `19` | Stop | **NO** | Congela temporaneamente un processo che satura CPU/disco senza ucciderlo! |

```bash
# Lancia un job pesante a minima priorità CPU (+19) e I/O disco (classe 3 = idle: usa il disco solo quando è libero!)
nice -n 19 ionice -c 3 tar -czf /backup/archive.tar.gz /var/data
```

---

## 5. `systemd` Internals: Dipendenze, Socket Activation, Template Units & Sandboxing

### 5.1 Gerarchia di Precedenza dei File Unit
1. `/etc/systemd/system/` (**massima priorità**: unit custom e drop-in override `.d/*.conf`).
2. `/run/systemd/system/` (unit runtime generate dinamicamente, es. da `systemd-fstab-generator`).
3. `/usr/lib/systemd/system/` (unit fornite dai pacchetti — **mai modificare qui!**).

### 5.2 Ordinamento (`After=`) vs Dipendenza (`Wants=`/`Requires=`/`BindsTo=`)
* **`After=` / `Before=`** controlla **SOLO l'ordine temporale**, non avvia nulla!
* **`Wants=`** (debole, preferita): avvia la dipendenza, ma se fallisce il mio servizio resta su.
* **`Requires=`** (forte): se la dipendenza fallisce all'avvio o viene fermata esplicitamente, ferma anche il mio servizio.
* **`BindsTo=`** (stretta): se la dipendenza crasha improvvisamente, ferma immediatamente anche il mio servizio.
* **`PartOf=`**: propaga `stop` e `restart` da una unit ombrello a un gruppo di servizi correlati.

### 5.3 Socket Activation (`.socket`) & Template Units (`@`)
* **Socket Activation**: `systemd` apre la porta TCP/Unix (`myapp.socket`) al boot e avvia `myapp.service` solo alla prima connessione in ingresso — oppure mantiene il socket aperto durante un `systemctl restart myapp.service` così il kernel bufferizza i pacchetti in coda **senza perdere nemmeno una richiesta (zero-downtime restart!)**.
* **Template Unit (`/etc/systemd/system/worker@.service`)**: permette di gestire N istanze con un solo file (`systemctl enable --now worker@{1..4}`), sostituendo `%i` con il nome dell'istanza (`1`, `2`, `3`, `4`).

### 5.4 Unit Production-Grade con Sandboxing Completo + Watchdog
```ini
[Unit]
Description=Production API Service (Hardened + Watchdog)
After=network-online.target postgresql.service
Wants=network-online.target

[Service]
Type=notify                            # Attende sd_notify("READY=1") prima di dichiarare il servizio 'active'
User=appuser
Group=appuser
WorkingDirectory=/opt/myapp
EnvironmentFile=-/etc/myapp/env
ExecStartPre=/opt/myapp/server --validate-config
ExecStart=/opt/myapp/server --port 8080
ExecReload=/bin/kill -HUP $MAINPID
WatchdogSec=30s                        # Se il processo va in deadlock e non invia heartbeat entro 30s, systemd lo riavvia!

# --- Resilienza & Resource Control (cgroups v2) ---
Restart=on-failure
RestartSec=3s
StartLimitIntervalSec=60
StartLimitBurst=5
TimeoutStopSec=30s
LimitNOFILE=65536
MemoryHigh=400M                        # Throttle/reclaim soft prima di arrivare a OOM!
MemoryMax=512M                         # Hard cap cgroup
CPUQuota=100%
TasksMax=256

# --- Sandboxing Avanzato del Kernel ---
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=/var/lib/myapp
ProtectHome=true
PrivateTmp=true
PrivateDevices=true
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true
RestrictNamespaces=true
LockPersonality=true
MemoryDenyWriteExecute=true            # W^X: impedisce pagine di memoria contemporaneamente scrivibili ed eseguibili (blocca shellcode/JIT)!
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources @mount
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl edit nginx              # Crea drop-in override in /etc/systemd/system/nginx.service.d/override.conf
systemctl cat nginx                    # Visualizza unit finale fusa
systemd-analyze verify /etc/systemd/system/myapp.service
systemd-analyze security myapp.service # Audit punteggio di esposizione (target < 2.0 SAFE!)
```

---

## 6. `journald` Enterprise: Campi Strutturati, Persistenza & Forward-Secure Sealing (FSS)

```bash
# Query strutturate su campi binari indicizzati:
journalctl _SYSTEMD_UNIT=sshd.service _TRANSPORT=syslog --since "2 hours ago"
journalctl -u nginx -p err..emerg --since today -o json-pretty
journalctl -k -b -1                    # Log del KERNEL del boot precedente (crash / kernel panic!)
journalctl --list-boots

# Persistenza, limiti e integrità crittografica (/etc/systemd/journald.conf):
#   Storage=persistent
#   Compress=yes
#   SystemMaxUse=1G
#   SystemKeepFree=2G
#   MaxRetentionSec=30day
#   Seal=yes                           # Forward-Secure Sealing: rileva qualsiasi manomissione retroattiva dei log!
sudo journalctl --verify
sudo journalctl --vacuum-size=500M
```
