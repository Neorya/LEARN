# Dominio 4.0 — Troubleshooting (28% dell'Esame XK0-005)

Il Dominio 4.0 rappresenta il **28%** dell'esame CompTIA Linux+ XK0-005 ed è il vero banco di prova dell'esperienza pratica. CompTIA presenta output reali di comandi (`df`, `lsof`, `iostat`, `vmstat`, `ss`, `ethtool`, `dmesg`, `journalctl`, `ausearch`, `ldd`) chiedendo di individuare la **causa radice (root cause)** e l'azione correttiva minima e sicura.

---

## 4.1 Metodologia Sistematica di Troubleshooting su Linux

Prima di eseguire comandi a caso, applica una metodologia rigorosa (modello CompTIA + metodo **USE** — *Utilization, Saturation, Errors*):

```mermaid
flowchart TD
    S1["1. Identifica il Problema (raccogli sintomi, log, modifiche recenti)"] --> S2["2. Formula una Teoria sulla Causa Probabile (bottom-up o top-down)"]
    S2 --> S3["3. Testa la Teoria con Comandi Diagnostici Read-Only"]
    S3 -->|"Teoria smentita"| S2
    S3 -->|"Teoria confermata"| S4["4. Definisci un Piano d'Azione (valuta impatto e rollback)"]
    S4 --> S5["5. Implementa la Soluzione"]
    S5 --> S6["6. Verifica Piena Funzionalita e Misure Preventive"]
    S6 --> S7["7. Documenta Causa, Soluzione e Lesson Learned"]
```

### Triage Rapido dei Primi 60 Secondi su un Server in Crisi
1. `uptime` / `w`: load average a 1, 5, 15 minuti.
2. `dmesg -T | tail -n 30`: errori hardware, I/O, OOM Killer, link down.
3. `vmstat 1 5`: CPU (`us`, `sy`, `wa`, `st`), memoria/swap (`si`, `so`), run queue (`r`).
4. `df -h` e `df -i`: spazio blocchi e inode.
5. `systemctl --failed` e `journalctl -p err -b`: unità fallite ed errori dal boot.
6. `ss -tulnp`: porte in ascolto e binding reali.

---

## 4.2 Troubleshooting dello Storage

### Caso 1: `No space left on device` — Spazio Blocchi vs Esaurimento Inode
Questo è uno degli scenari più famosi dell'esame XK0-005!
- **Sintomo**: un'applicazione o `touch /var/app/test` fallisce con `No space left on device`, **MA `df -h` mostra il 45% di spazio libero**!
- **Diagnosi**: eseguire **`df -i`** (inode usage). Se `IUse%` è al **100%**, il filesystem (tipicamente ext4 con tabella inode fissa) ha esaurito gli inode a causa di milioni di file piccolissimi (es. file di sessione PHP in `/var/lib/php/sessions`, mail queue in `/var/spool/postfix/maildrop`, file temporanei).
- **Individuazione directory colpevole**:
  ```bash
  # Conta il numero di file/inode per sottodirectory
  find /var -xdev -printf '%h\n' | sort | uniq -c | sort -nr | head -n 10
  ```
- **Rimozione sicura di milioni di file** (`rm *` fallirebbe con `Argument list too long`!):
  ```bash
  find /var/spool/maildrop -type f -delete
  # oppure con xargs: find /var/spool/maildrop -type f -print0 | xargs -0 rm -f
  ```

### Caso 2: Discrepanza tra `df -h` (100% pieno) e `du -sh` (molto spazio libero) — File Cancellati ma Ancora Aperti!
- **Sintomo**: hai cancellato un file di log enorme (`rm /var/log/app.log` da 40 GB), `du -sh /var` mostra 2 GB usati, **ma `df -h /var` mostra ancora 100% pieno**!
- **Spiegazione sotto il cofano**: `rm` esegue `unlink()`, rimuovendo la directory entry, ma il kernel **non libera l'inode né i blocchi dati** finché almeno un processo mantiene aperto un **file descriptor** verso quel file.
- **Diagnosi**:
  ```bash
  lsof +L1
  # Output tipico:
  # java   4521  appuser  4w  REG  253,2  42949672960  0  131078  /var/log/app.log (deleted)
  ```
- **Soluzione**:
  1. **Pulita (consigliata)**: riavviare o inviare `SIGHUP` (`systemctl reload/restart app`) al processo con PID `4521` così che chiuda il vecchio FD e liberi i blocchi.
  2. **Senza riavviare il processo** (emergenza): troncare il file descriptor aperto via `procfs`:
     ```bash
     : > /proc/4521/fd/4
     ```

### Caso 3: Colli di Bottiglia I/O (`iowait`), Latenza Disco e `iotop` / `iostat`
- **Diagnosi**:
  - `iostat -xz 1`: guarda `%util` (vicino al 100% = disco saturo) e `await` (tempo medio di attesa I/O in ms; su SSD > 10–20 ms è anomalo).
  - `iotop -oPa`: mostra in tempo reale quali processi stanno generando più letture/scritture su disco.
  - Verifica stato SMART hardware: `smartctl -H /dev/sda` e `smartctl -a /dev/sda`.

### Caso 4: Filesystem Corrotto, Read-Only (`ro`) ed Errori `/etc/fstab`
- **Sintomo**: `Read-only file system` su un mount che dovrebbe essere `rw`.
- **Causa**: il kernel rileva errori gravi sul filesystem o errori di I/O dal disco e lo rimonta automaticamente in `ro` (`errors=remount-ro`) per prevenire ulteriori corruzioni.
- **Diagnosi e Riparazione**:
  ```bash
  dmesg -T | grep -iE "ext4|xfs|i/o error|read-only"
  # 1. Smontare il filesystem (MAI eseguire fsck su un filesystem montato in rw!)
  umount /dev/vg_data/lv_app
  # 2. Riparazione in base al tipo di filesystem:
  e2fsck -f -y /dev/vg_data/lv_app     # Per ext4
  xfs_repair /dev/vg_data/lv_app       # Per XFS (se il log è sporco: mount & umount prima; -L solo come ultima spiaggia!)
  # 3. Rimontare in rw
  mount /dev/vg_data/lv_app /data
  ```
- **Errore `/etc/fstab` al boot**: se un UUID errato o un disco mancante (senza `nofail`) manda il server in `emergency.target`, effettuare login come root, rimontare `/` in lettura/scrittura con `mount -o remount,rw /`, correggere `/etc/fstab`, verificare con `mount -a` e riavviare.

---

## 4.3 Troubleshooting di Rete (Bottom-Up: L1 -> L7)

Affronta i problemi di rete seguendo lo stack OSI dal basso verso l'alto:

| Livello | Verifica | Strumenti Diagnostici | Errori Tipici |
| :--- | :--- | :--- | :--- |
| **L1/L2 (Fisico/Link)** | Cavo, link up, speed/duplex, errori CRC/drop | `ip link show`, `ethtool eth0`, `ethtool -S eth0` | `Link detected: no`, `Half Duplex` mismatch, `RX/TX dropped` |
| **L3 (IP/Routing/ARP)** | Indirizzo IP/mask, gateway, route, ARP, MTU | `ip a`, `ip r`, `ip neigh`, `ping -M do -s 1472 <ip>`, `traceroute` / `mtr` | Subnet mask errata, default gateway mancante, **MTU mismatch** (es. tunnel VPN/VXLAN), ARP incompleto |
| **L4 (TCP/UDP/Firewall)** | Porta in ascolto, IP di binding, firewall locale/remoto | `ss -tulnp`, `nc -zv <host> <port>`, `nmap`, `tcpdump` | Servizio in ascolto su `127.0.0.1` invece di `0.0.0.0`, porta bloccata da `firewalld`/`ufw`/`iptables` |
| **L7 (DNS/Applicativo)** | Risoluzione nomi, certificati TLS, HTTP status | `dig`, `resolvectl status`, `curl -vk`, `openssl s_client` | `/etc/resolv.conf` errato, ordine `/etc/nsswitch.conf`, certificato scaduto |

### Diagnosi Avanzata di Scenari Reali
- **Binding su loopback (`127.0.0.1`)**: se `curl http://localhost:8080` funziona localmente ma da un altro host fallisce con `Connection refused`, controlla `ss -tulnp | grep 8080`: se appare `127.0.0.1:8080` invece di `0.0.0.0:8080` o `*:8080`, il demone non sta ascoltando sulle interfacce esterne!
- **Firewall `DROP` vs `REJECT`**:
  - `Connection refused` immediato -> il pacchetto è arrivato all'host ma **nessun processo ascolta sulla porta**, oppure il firewall ha una regola `REJECT` (invia TCP RST / ICMP unreachable).
  - Timeout silenzioso (`Connection timed out`) -> pacchetti scartati silenziosamente da un firewall (`DROP`) o problema di routing asimmetrico.
- **Analisi pacchetti live con `tcpdump` e filtri stato `ss`**:
  ```bash
  # Cattura traffico HTTP/HTTPS verso un host specifico senza risoluzione DNS (-nn)
  tcpdump -i eth0 -nn "host 10.0.10.50 and (port 80 or port 443)" -c 50
  # Salva su file .pcap per analisi Wireshark
  tcpdump -i any -nn port 53 -w /tmp/dns_capture.pcap
  # Sommario stati socket TCP (utile per individuare leak in CLOSE-WAIT vs picchi TIME-WAIT)
  ss -s
  ss -tan state close-wait
  ```
  *(Nota d'esame: molti socket in **`CLOSE-WAIT`** indicano un bug dell'applicazione locale che non sta chiudendo i socket dopo aver ricevuto il `FIN` remoto; molti **`TIME-WAIT`** sono invece normali su server ad alto traffico).*
- **MTU Mismatch (Path MTU Discovery Blackhole)**: ping piccoli funzionano (`ping 10.0.20.1`), ma SSH si blocca dopo l'handshake o i trasferimenti HTTP grandi vanno in timeout. Verifica con:
  `ping -M do -s 1472 10.0.20.1` (1472 + 20 byte IP + 8 byte ICMP = 1500 byte con bit Don't Fragment). Se fallisce con `Frag needed`, abbassa `-s` fino a trovare l'MTU reale (es. 1450 su VXLAN/PPPoE).

---

## 4.4 Troubleshooting di CPU, Processi e Memoria

### Load Average: Come Interpretarlo Correttamente
`uptime` mostra: `load average: 4.50, 3.80, 2.10` (media a 1, 5, 15 minuti).
Su Linux, il **load average** conta il numero medio di processi in stato **Runnable (`R`)** + **Uninterruptible Sleep (`D`, tipicamente in attesa di I/O su disco o NFS)**!
- **Regola d'oro**: confronta sempre il load average con il numero di CPU/vCPU (`nproc` o `lscpu`). Un load di `4.0` su un server con 16 core è basso (25% utilizzo); su un server con 2 core indica saturazione (200%).
- **Load alto ma CPU idle (0% `us`, alto `%wa`)**: il collo di bottiglia NON è la CPU, ma lo **storage/NFS** (molti processi in stato `D`).

### Stati dei Processi: Zombie (`Z`) vs Orphan
| Stato | Nome | Causa Tecnica | Come Risolvere |
| :--- | :--- | :--- | :--- |
| **`Z` (`defunct`)** | **Zombie** | Il processo figlio è terminato, ma il **processo padre (PPID)** non ha ancora letto il suo exit code tramite syscall `wait()` | **`kill -9 <PID_zombie>` NON FUNZIONA** (è già morto!). Invia `SIGCHLD` al padre o riavvia/termina il **processo padre (PPID)** (`ps -ef \| grep defunct`) |
| **Orphan** | **Orfano** | Il processo padre è terminato prima del figlio | Nessun problema immediato: viene adottato automaticamente da **PID 1 (`systemd`)**, che ne raccoglierà l'exit code |
| **`D`** | **Uninterruptible Sleep** | Bloccato in una syscall kernel (es. disco guasto o mount NFS hard non raggiungibile) | Non risponde nemmeno a `SIGKILL` (`kill -9`) finché l'I/O non si sblocca o si ripristina il server NFS / `umount -l` |

### Memoria, Swap Thrashing e OOM Killer
- `free -h`: guarda la colonna **`available`** (non `free`!). Linux usa intenzionalmente la RAM libera per `buff/cache` e la rilascia istantaneamente alle applicazioni quando serve.
- **Swap Thrashing**: `vmstat 1` mostra valori costantemente elevati in **`si`** (swap-in) e **`so`** (swap-out). Il sistema passa più tempo a spostare pagine tra RAM e disco che a lavorare. Controlla `vm.swappiness` (`sysctl vm.swappiness`) e identifica i memory leak (`ps aux --sort=-%mem | head`).
- **OOM Killer (Out-Of-Memory Killer)**: quando RAM + swap sono esauriti, il kernel termina il processo con il punteggio `oom_score` più alto per salvare il sistema.
  - **Diagnosi**: `dmesg -T | grep -i -E "oom|killed process"` o `journalctl -k | grep -i "Out of memory"`.

### Strumenti di Profiling e Tracing (`vmstat`, `sar`, `strace`, `perf`)
- **`sar`** (pacchetto `sysstat`): analizza metriche **storiche** (CPU `sar -u`, RAM `sar -r`, I/O `sar -b`, rete `sar -n DEV`) raccolte in `/var/log/sa/` — insostituibile per problemi "accaduti ieri notte alle 03:00".
- **`strace`**: traccia le **system call** di un processo (`strace -f -e trace=openat,connect -p <PID>`): ideale per scoprire quale file di configurazione o libreria mancante sta cercando un binario che crasha silenziosamente.
- **`perf`**: profiler hardware/kernel per analizzare hotspot CPU (`perf top`).

---

## 4.5 Troubleshooting di Utenti, Permessi, SELinux, Servizi e Librerie

### Permessi Directory (`+x` mancante) e Accesso Utenti
- **Sintomo**: un utente ha permessi `r--` su `/srv/docs/file.txt`, ma `cat /srv/docs/file.txt` fallisce con `Permission denied`.
- **Causa**: per attraversare una directory e accedere agli inode dei file contenuti è obbligatorio il bit **`x` (execute/traverse)** su **tutte** le directory del percorso (`/srv` e `/srv/docs`). Il bit `r` su una directory serve solo a listare i nomi con `ls`.
- **Account bloccato / scaduto / shell errata**: controlla `chage -l <user>`, `/etc/passwd` (shell `/sbin/nologin`?), `/etc/shadow` (prefisso `!`?), `faillock --user <user>`, e presenza del file `/etc/nologin` (blocca tutti gli utenti non-root!).

### Diagnosi Servizi `systemd` Falliti
```bash
systemctl status nginx.service -l --no-pager
journalctl -xeu nginx.service                # Log dettagliati con spiegazioni (-x) dalla fine (-e) per unità (-u)
journalctl -u nginx.service --since "10 minutes ago"
systemd-analyze verify /etc/systemd/system/myapp.service   # Valida sintassi unit file
systemd-analyze blame                        # Mostra quali servizi rallentano il boot
```

### SELinux Denials (Causa Nascosta di Errori "Permission Denied")
Quando permessi POSIX, ownership e ACL sembrano perfetti ma il servizio fallisce comunque:
1. Verifica se SELinux è attivo: `getenforce`.
2. Cerca i denial AVC: `ausearch -m avc -ts recent` oppure `grep AVC /var/log/audit/audit.log`.
3. Analizza le cause principali (le 4 cause classiche di SELinux):
   - **Label errata** (es. file spostato con `mv`): `restorecon -Rv <path>` o `semanage fcontext`.
   - **Porta non autorizzata**: `semanage port -a -t <type> -p tcp <port>`.
   - **Booleano disattivo**: `setsebool -P <boolean> on`.
   - **Bug / policy mancante**: `audit2allow -a -M custom && semodule -i custom.pp`.

### Dipendenze Librerie Condivise (`ldd`, `ldconfig`)
- **Sintomo**: eseguendo un binario appare `error while loading shared libraries: libfoo.so.2: cannot open shared object file`.
- **Diagnosi**: `ldd /usr/local/bin/mytool` mostra tutte le librerie dinamiche richieste e quelle `=> not found`.
- **Soluzione**: installare il pacchetto mancante oppure, se la libreria è in un percorso custom (es. `/opt/myapp/lib`), aggiungerlo in `/etc/ld.so.conf.d/myapp.conf` ed eseguire **`ldconfig`** per aggiornare la cache `/etc/ld.so.cache` (temporaneamente si può testare con `LD_LIBRARY_PATH`).

---

## 4.6 Matrice Rapida Sintomo -> Diagnosi -> Soluzione (Trappole d'Esame XK0-005)

| Sintomo / Messaggio di Errore | Primo Comando Diagnostico | Causa Radice Classica | Soluzione Corretta |
| :--- | :--- | :--- | :--- |
| `No space left on device`, ma `df -h` ha spazio | `df -i` | Inode al 100% (milioni di piccoli file) | Trova dir ed elimina file con `find ... -delete` |
| `df -h` 100%, ma `du -sh` mostra spazio libero | `lsof +L1` | File cancellati ma tenuti aperti da un processo | Riavvia/reload processo o tronca `/proc/<PID>/fd/<N>` |
| `kill -9 <PID>` non elimina il processo `Z` | `ps -ef \| grep defunct` | Processo Zombie (già morto, attende `wait()`) | Invia `SIGCHLD` o riavvia/termina il **PPID (padre)** |
| Servizio locale OK, da remoto `Connection refused` | `ss -tulnp` | Demone legato a `127.0.0.1` invece di `0.0.0.0` | Cambia bind address nella config e riavvia |
| Apache/Nginx `403 Forbidden` dopo `mv` di file | `ls -Z` / `ausearch -m avc` | Contesto SELinux errato (`tmp_t` / `user_home_t`) | `restorecon -Rv /var/www/html` |
| `error while loading shared libraries` | `ldd <binario>` | Libreria mancante o cache `ld.so.cache` obsoleta | Aggiungi path in `/etc/ld.so.conf.d/` + `ldconfig` |
| Boot bloccato in `emergency.target` | `journalctl -xb` / `cat /etc/fstab` | Voce errata o disco assente in `/etc/fstab` | `mount -o remount,rw /`, correggi `fstab` (`nofail`/`_netdev`) |

> [!WARNING]
> **Trappola d'Esame Finale — Mai `fsck` su Filesystem Montato in `rw`!**
> Se un'opzione d'esame propone di eseguire `fsck` o `e2fsck` direttamente su una partizione montata in lettura/scrittura, è **sempre un distrattore errato**: rischia di distruggere il filesystem. Prima occorre sempre `umount` (o rimontare in `ro` / usare live/rescue mode).
