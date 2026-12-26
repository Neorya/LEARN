# Modulo 04: Performance Engineering (Metodo USE), Memoria Virtuale & Slab, `perf`/Flame Graphs, eBPF & `sysctl`

> **Livello:** Principal Linux Systems Engineer / Senior SRE
> **Obiettivo:** Saper leggere ogni singola colonna di `vmstat`, `iostat`, `sar` e `/proc/meminfo` come un radiologo legge una TAC; comprendere a fondo la **memoria virtuale Linux** (Page Tables, TLB, HugePages/THP, Slab Allocator, `kswapd`, Overcommit, PSI, OOM Killer), generare **Flame Graphs** con `perf`, scrivere **one-liner `bpftrace`/eBPF** sicuri in produzione, eseguire benchmark rigorosi (`fio`/`iperf3`) e calibrare il kernel con `sysctl`.

---

## 1. Metodo USE & Lettura Colonna per Colonna di `vmstat` e `iostat`

Il **Metodo USE (*Utilization, Saturation, Errors*)** di Brendan Gregg impone di ispezionare sistematicamente ogni risorsa hardware/software prima di formulare ipotesi.

### 1.1 La Checklist SRE dei 60 Secondi (10 Comandi in Ordine)
1. `uptime` → Load Average (1m, 5m, 15m) vs `nproc`.
2. `dmesg -T | tail -n 30` → Errori kernel (OOM, I/O disco, `nf_conntrack`, thermal throttling).
3. `vmstat 1 5` → Panoramica CPU/RAM/Swap/IO ogni secondo.
4. `mpstat -P ALL 1 3` → Bilanciamento tra i singoli core CPU.
5. `pidstat 1 3` & `pidstat -d 1 3` → Colpevoli CPU e I/O per singolo processo.
6. `iostat -xz 1 3` → Latenza e saturazione dei singoli dischi.
7. `free -h` → RAM `available` e trend `Swap used`.
8. `cat /proc/pressure/{cpu,memory,io}` → **PSI** (% tempo perso in stallo reale).
9. `sar -n DEV 1 3` & `sar -n TCP,ETCP 1 3` → Banda NIC e ritrasmissioni TCP (`retrans/s`).
10. `ss -s` → Distribuzione socket TCP/UDP.

### 1.2 Decodifica Colonna per Colonna di `vmstat 1`
```text
procs -----------memory---------- ---swap-- -----io---- -system-- ------cpu-----
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st
 6  2  12040 184220  42100 842100    0   48  1240  8920 4210 9800 35 12  8 41  4
```
* **`r` (runnable)**: processi su CPU o in coda CPU. Se `r > nproc` costantemente → **saturazione CPU**.
* **`b` (blocked)**: processi in stato **`D`** (bloccati su I/O disco/NFS). `b > 0` persistente → **collo di bottiglia I/O**.
* **`si` / `so` (swap in / swap out KB/s)**: avere dello swap usato (`swpd > 0`) **non** è necessariamente un problema (pagine inattive spostate ore fa), ma **`si`/`so > 0` continuo è un allarme rosso di thrashing!**
* **`in` / `cs`**: interrupt/sec e context switch/sec.
* **`us` / `sy` / `id` / `wa` / `st`**:
  * `us` (User space): codice applicativo.
  * `sy` (Kernel space): syscall, driver, SoftIRQ rete (> 30% indica troppo traffico/syscall o lock contention nel kernel!).
  * `wa` (I/O Wait): CPU ferma in attesa che il disco risponda (`41%` nell'esempio sopra = disco saturo!).
  * **`st` (CPU Steal)**: % di tempo in cui la tua VM voleva la CPU ma **l'hypervisor fisico l'ha data a un'altra VM** (*noisy neighbor* in cloud!).

### 1.3 Decodifica Colonna per Colonna di `iostat -xz 1`
```text
Device    r/s   w/s   rkB/s   wkB/s  r_await  w_await  aqu-sz  %util
nvme0n1  120   850   19200   68000     0.42     8.90    6.40   84.2
```
* **`r_await` / `w_await` (ms)**: tempo medio (attesa in coda + servizio hardware) per ogni operazione I/O. Su **NVMe** deve essere `< 1–2 ms`, su **SATA SSD** `< 5 ms`, su **HDD** `< 15–20 ms`.
* **`aqu-sz`**: lunghezza media della coda di richieste pendenti.
* **`%util`**: attenzione! Sui moderni **NVMe / RAID** che servono decine di richieste in parallelo, `%util` può mostrare 90–100% anche quando il disco ha ancora margine: **guarda sempre `await` come metrica regina di latenza!**

---

## 2. Memoria Virtuale Linux: Page Tables, TLB, Slab, HugePages, Overcommit & OOM

### 2.1 Anatomia di `/proc/meminfo` (Dove Finisce Davvero la RAM!)
Quando la somma degli `RSS` di `ps aux` è molto minore della RAM `used` di `free -h`, controlla **`/proc/meminfo`**:
* **`MemAvailable`**: memoria realmente disponibile per nuove applicazioni senza swapping (Page Cache pulita + Slab recuperabile + MemFree).
* **`Cached` & `Buffers`**: Page Cache dei file su disco e metadati block device — **liberata istantaneamente** su richiesta applicativa.
* **`Dirty` & `Writeback`**: pagine modificate in RAM non ancora scritte su disco. Se `Dirty` cresce a gigabyte, il sottosistema disco è saturo.
* **`AnonPages`**: heap e stack privati dei processi (non hanno un file su disco, possono essere spostati solo in Swap).
* **`Slab` (`SReclaimable` + `SUnreclaim`)**: cache degli oggetti interni del kernel (`dentry`, `ext4_inode_cache`, `skbuff_head_cache`). Ispezionala live con **`sudo slabtop -o -s c`**! Se **`SUnreclaim`** cresce senza fermarsi, hai un **kernel memory leak** (driver, cgroup o modulo difettoso)!
* **`PageTables`**: memoria consumata dalle sole tabelle di traduzione virtuale→fisica (su server con migliaia di processi che condividono 128 GB di RAM senza HugePages, le sole Page Tables possono occupare **decine di GB**!).

### 2.2 `VSZ` vs `RSS` vs `PSS` vs `USS`
* **`VSZ`**: spazio di indirizzi virtuali mappato (include librerie condivise e memoria prenotata ma mai toccata → quasi sempre inutile per misurare RAM reale).
* **`RSS`**: pagine fisiche residenti in RAM, ma **conta per intero le librerie condivise (`libc`, `libssl`) in ogni processo** (sommando gli RSS si supera spesso la RAM fisica totale!).
* **`PSS` (*Proportional Set Size*, in `/proc/<PID>/smaps_rollup` o `smem -tk`)**: divide la memoria condivisa per il numero di processi che la usano — **la somma di tutti i PSS è il consumo reale esatto di RAM fisica!**
* **`USS` (*Unique Set Size*)**: RAM esclusiva di quel processo (quanta RAM liberi **esattamente** uccidendolo!).

### 2.3 Page Faults, TLB, HugePages & Transparent HugePages (THP)
* **Minor Page Fault** (`ps -o min_flt,maj_flt,cmd`): la pagina è già in RAM (es. allocazione lazy o libreria condivisa), il kernel aggiorna solo la Page Table.
* **Major Page Fault**: la pagina deve essere letta da disco o Swap (migliaia di volte più lento → sintomo di **memory thrashing**!).
* **HugePages (2 MB / 1 GB vs 4 KB)**: riducono di **512×** il numero di voci nelle Page Tables e massimizzano gli hit nella cache **TLB** della CPU.
  * **Explicit HugePages (`vm.nr_hugepages`)**: pre-allocate al boot, usate da PostgreSQL (`huge_pages = on`), Oracle e KVM.
  * **Transparent HugePages (`THP`)**: gestite automaticamente da `khugepaged` (`/sys/kernel/mm/transparent_hugepage/enabled`). Sui database ad alta latenza sensibile (Redis, MongoDB, PostgreSQL) la deframmentazione sincrona di THP può causare stalli improvvisi di decine di millisecondi → impostare su `madvise` o `never`!

### 2.4 PSI (*Pressure Stall Information*), Overcommit & OOM Killer
```bash
cat /proc/pressure/memory
# some avg10=12.40 avg60=4.10 avg300=1.20 total=9812340   -> % tempo in cui ALMENO 1 task era bloccato per RAM
# full avg10=2.10  avg60=0.50 avg300=0.10 total=102400    -> % tempo in cui TUTTI i task erano fermi per RAM!
```
* **`vm.overcommit_memory`**: `0` (euristica default) | `1` (sempre permesso, richiesto da Redis `BGSAVE`) | `2` (strict: non alloca mai oltre `Swap + RAM × overcommit_ratio%`, azzera gli OOM improvvisi facendo fallire `malloc()` con `ENOMEM`).
* **OOM Killer**: calcola `/proc/<PID>/oom_score` (`0`–`1000`); puoi proteggere servizi critici con `OOMScoreAdjust=-900` in `systemd` (o `-1000` = immune totale, usato da `sshd`!).

---

## 3. Profiling CPU (`perf` & Flame Graphs) & One-Liner eBPF (`bpftrace`)

### 3.1 `perf` — Contatori Hardware CPU & Flame Graphs
```bash
# 1. Statistiche hardware CPU (guarda 'insn per cycle' = IPC! IPC < 0.8 indica CPU spesso in stallo su RAM/Cache miss!)
sudo perf stat -a sleep 5

# 2. Live top delle funzioni C/kernel che consumano più cicli CPU
sudo perf top -g

# 3. Campionamento stack trace a 99 Hz per 30s (base per Flame Graph SVG!)
sudo perf record -F 99 -a -g -- sleep 30
sudo perf report --stdio --no-children | head -n 40
# Generazione Flame Graph (con script FlameGraph di Brendan Gregg):
# sudo perf script | stackcollapse-perf.pl | flamegraph.pl > cpu-flamegraph.svg
```

### 3.2 `bpftrace` / `bcc` — Osservabilità Kernel in Tempo Reale (Overhead Minimo)
```bash
# Tool bcc pronti (pacchetto bpfcc-tools / bcc-tools):
sudo execsnoop-bpfcc                   # Cattura OGNI processo breve (es. script cron da 5ms invisibili a top!)
sudo opensnoop-bpfcc                   # Ogni openat() sul sistema senza il rallentamento di strace
sudo biolatency-bpfcc -D 5             # Istogramma latenze I/O per singolo disco
sudo tcpretrans-bpfcc                  # Ogni ritrasmissione TCP live con IP, porta e stato!
sudo runqlat-bpfcc 5                   # Istogramma del tempo che i processi aspettano nella coda CPU!

# One-liner bpftrace pronti in produzione:
# 1. Top processi per numero di syscall al secondo:
sudo bpftrace -e 'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); } interval:s:5 { print(@, 10); clear(@); }'

# 2. Chi sta chiamando fsync()/fdatasync() (spesso causa di stalli I/O!):
sudo bpftrace -e 'tracepoint:syscalls:sys_enter_fsync { printf("%s (pid %d) fsync\n", comm, pid); }'

# 3. Latenza in microsecondi delle letture VFS per processo:
sudo bpftrace -e 'kprobe:vfs_read { @start[tid] = nsecs; } kretprobe:vfs_read /@start[tid]/ { @[comm] = hist((nsecs - @start[tid])/1000); delete(@start[tid]); }'
```

---

## 4. Benchmarking Serio (`fio`, `iperf3`, `stress-ng`)

Mai usare `dd` come benchmark disco (misura solo la velocità della RAM Page Cache se non usi `oflag=direct` e non testa IOPS random!):
```bash
# 1. Benchmark Disco Realistico (70% Random Read / 30% Random Write 4K, Direct I/O, iodepth=32):
fio --name=randrw --filename=/tmp/fio-test --size=1G --rw=randrw --rwmixread=70 \
    --bs=4k --ioengine=libaio --iodepth=32 --direct=1 --runtime=30 --group_reporting
rm -f /tmp/fio-test

# 2. Benchmark Rete TCP (4 flussi paralleli per 15s; aggiungi -u -b 1G per test UDP/jitter):
# Server: iperf3 -s
# Client: iperf3 -c 10.0.1.20 -P 4 -t 15
```

---

## 5. `ulimit` vs `systemd` & Kernel Tuning Persistente (`sysctl`)

* **File Descriptors**: `cat /proc/<PID>/limits | grep "open files"`. Per demoni `systemd`, `/etc/security/limits.conf` è **ignorato** → usa sempre `LimitNOFILE=65536` nella unit (o drop-in override `systemctl edit`).
* **Tuning Production (`/etc/sysctl.d/99-production.conf`)**:
  ```ini
  # Rete ad alta concorrenza & BBR Congestion Control
  net.core.somaxconn = 4096
  net.core.netdev_max_backlog = 16384
  net.ipv4.tcp_max_syn_backlog = 8192
  net.ipv4.tcp_syncookies = 1
  net.ipv4.ip_local_port_range = 10240 65535
  net.ipv4.tcp_tw_reuse = 1
  net.core.default_qdisc = fq
  net.ipv4.tcp_congestion_control = bbr

  # File Descriptors, Inotify & Writeback Memoria
  fs.file-max = 2097152
  fs.inotify.max_user_watches = 524288
  vm.swappiness = 10
  vm.dirty_background_ratio = 5
  vm.dirty_ratio = 15
  ```
  Applica senza reboot: **`sudo sysctl --system`**.
