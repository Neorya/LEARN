# Modulo 00: Filesystem FHS, VFS & Inode Internals, Identità/NSS/SSSD, Permessi DAC, ACL Mask & `xattr`

> **Livello:** Principal Linux Systems Engineer / Senior SRE
> **Obiettivo:** Padroneggiare il sottosistema file e identità di Linux dal livello **VFS del kernel** (`super_block`, `inode`, `dentry`, `struct file`) fino alla gestione enterprise di utenti/NSS, `sudoers` a prova di privilege escalation, algoritmo completo DAC/ACL e attributi estesi (`xattr`/`chattr`).

---

## 1. Gerarchia FHS & Progettazione del Partizionamento di Produzione

Su Linux esiste un **unico albero gerarchico** radicato in `/` (non esistono lettere di unità come `C:\` o `D:\`). Qualsiasi dispositivo di storage locale, rete NFS, memoria RAM (`tmpfs`) o interfaccia del kernel (`procfs`, `sysfs`) viene agganciato (*mounted*) a una directory vuota di questo albero.

### 1.1 Mappa Completa FHS e Comportamento in Produzione

| Directory | Filesystem / Natura | Contenuto Reale | Policy di Produzione & Rischi Operativi |
| :--- | :--- | :--- | :--- |
| **`/`** | Disco/LV root (`ext4`/`XFS`) | Radice del sistema. Deve restare snella e isolata da dati a crescita incontrollata. | Se `/` arriva al 100%, falliscono creazione di file temporanei, socket, PAM e login SSH! |
| **`/boot`** e **`/boot/efi`** | Partizione separata (`ext4`/`XFS`) + FAT32 per ESP | `vmlinuz-*` (kernel compresso), `initramfs-*.img`, `config-*`, `System.map-*`, GRUB2. | Dimensiona almeno **1 GB**. Vecchi kernel non rimossi saturano `/boot` bloccando gli aggiornamenti di sicurezza. |
| **`/etc`** | Su `/` (solo file di testo) | Configurazioni host-specifiche di sistema e servizi (`fstab`, `passwd`, `ssh/`, `nginx/`, `systemd/system/`). | Mai inserire binari, log o database. Versionabile con `etckeeper` o gestito via Ansible/Puppet. |
| **`/usr`** | Su `/` o LV dedicata | `/usr/bin`, `/usr/sbin`, `/usr/lib*`, `/usr/share`, `/usr/include`. Con **UsrMerge** (`/bin -> usr/bin`, `/sbin -> usr/sbin`, `/lib -> usr/lib`), tutti i binari di sistema vivono qui. | Può essere montata in sola lettura (`ro`) in sistemi hardened/immutabili. |
| **`/var`** | **LV separata obbligatoria** | `/var/log` (log), `/var/lib` (stato persistente: PostgreSQL, Docker, RPM/APT db), `/var/spool` (code mail/cron), `/var/cache`. | In produzione conviene separare ulteriormente **`/var/log`** e **`/var/lib/docker`** (o `/var/lib/postgresql`) su LV dedicati! |
| **`/opt`** & **`/usr/local`** | Su `/` o LV dedicata | Pacchetti monolitici di terze parti (`/opt/vendor`) e software compilato/installato localmente (`/usr/local/bin`). | Totalmente fuori dalla gestione di `apt`/`dnf`: mai sovrascritti da upgrade di sistema. |
| **`/tmp`** & **`/var/tmp`** | `tmpfs` (RAM) o LV separata (`1777`) | `/tmp`: file effimeri puliti al reboot (o dopo 10gg da `systemd-tmpfiles`). `/var/tmp`: file temporanei che sopravvivono al reboot (puliti dopo 30gg). | Montare **entrambi** con `noexec,nosuid,nodev` in `/etc/fstab` per neutralizzare payload scaricati ed eseguiti da `/tmp`. |
| **`/run`** | **`tmpfs` (RAM)** | File `.pid`, socket Unix runtime (`/run/docker.sock`, `/run/systemd/`), lock file. | Azzerato a ogni riavvio. `/var/run` e `/var/lock` oggi sono semplici symlink verso `/run` e `/run/lock`. |
| **`/dev`** | **`devtmpfs`** gestito da `systemd-udevd` | Interfaccia file verso i driver del kernel: **block (`b`)** e **character (`c`)** devices. | I dispositivi sono identificati da una coppia **Major:Minor** (`ls -l /dev/sda`: Major = driver del kernel, Minor = istanza specifica del dispositivo!). |
| **`/proc`** | **`procfs`** (virtuale in RAM) | Esposizione diretta delle strutture dati del kernel: processi (`/proc/<PID>`), hardware (`/proc/cpuinfo`, `/proc/meminfo`), tuning (`/proc/sys/`). | Montabile con `hidepid=2` per impedire a utenti non-root di vedere i processi altrui. |
| **`/sys`** | **`sysfs`** (virtuale in RAM) | Modello gerarchico unificato di dispositivi PCI/USB, driver, parametri moduli (`/sys/module/`), NIC (`/sys/class/net/`) e **cgroups v2 (`/sys/fs/cgroup/`)**. | Non occupa spazio su disco; leggere/scrivere file in `/sys` invoca direttamente funzioni C nel kernel. |
| **`/home`** & **`/root`** | LV separata (`/home`), su `/` (`/root`) | Home utenti umani (`/home` montabile con `nosuid,nodev`). `/root` (`0700`) resta su `/` così l'admin può fare login in recovery anche se `/home` (es. NFS) non monta! | Separare `/home` protegge `/` da download/script degli utenti. |

---

## 2. Under the Hood: Il Layer VFS, Inode, Dentry, Open File Description & Timestamp

Quando un'applicazione chiama `open("/var/log/nginx/access.log", O_RDONLY)`, il codice non parla direttamente con `ext4` o `XFS`: parla con il **VFS (*Virtual File System*)**, lo strato di astrazione del kernel Linux che rende identiche le chiamate POSIX su decine di filesystem diversi (`ext4`, `XFS`, `Btrfs`, `NFS`, `procfs`, `tmpfs`).

```mermaid
flowchart TB
    P1["Processo A (PID 1200)\nFD Table: fd 3"] --> OFD1["struct file (Open File Description)\nflags: O_RDONLY | offset: 4096\nrefcount: 2"]
    P2["Processo B (figlio dopo fork)\nFD Table: fd 3"] --> OFD1
    P3["Processo C (nuova open())\nFD Table: fd 4"] --> OFD2["struct file (Open File Description)\nflags: O_WRONLY|O_APPEND | offset: 0"]
    OFD1 --> DEN["struct dentry (Dentry Cache)\n'access.log' -> parent '/var/log/nginx'"]
    OFD2 --> DEN
    DEN --> INO["struct inode (Inode #40219)\nmode=0640, uid=33, gid=4\nsize=1048576, links=1, open_count=2\nextents -> blocchi fisici"]
    INO --> SB["struct super_block\nFilesystem ext4, block_size=4096"]
```

### 2.1 Le 4 Strutture Dati del VFS che Spiegano il Comportamento di Linux
1. **`struct super_block`**: metadati dell'intero filesystem (tipo, dimensione blocco tipicamente 4096 byte, inode totali/liberi, stato *clean/dirty*, opzioni di mount). Su `ext4` il superblock è replicato in copie di backup sparse sul disco (`sudo dumpe2fs -h /dev/sda1` o `mke2fs -n /dev/sda1`): se il superblock primario si corrompe, puoi montare/riparare usando un backup (`e2fsck -b 32768 /dev/sda1`)!
2. **`struct inode`**: rappresenta **l'oggetto file vero e proprio** (permessi, UID/GID, dimensione, link count, timestamp, xattr, puntatori ai blocchi dati/extents). **Non contiene il nome del file!**
3. **`struct dentry` (*Directory Entry*)**: mappa un nome (`"access.log"`) a un `inode`. Le dentry esistono solo in RAM nella **dcache** (parte della memoria `Slab`!) per evitare letture disco ripetute durante la risoluzione dei path (*path walk*).
4. **`struct file` (*Open File Description*)**: rappresenta un'istanza di apertura del file creata da `open()` e contiene il **puntatore di lettura/scrittura (offset)** e i flag di accesso.
   * *Dettaglio critico*: due processi indipendenti che chiamano `open()` sullo stesso file ottengono **due `struct file` diverse** (offset indipendenti). Un processo che fa `fork()` o `dup2()` condivide la **stessa `struct file`** (stesso offset — ecco perché padre e figlio che scrivono sullo stesso stdout non si sovrascrivono a vicenda!).

### 2.2 Anatomia Campo per Campo dell'Output di `stat`
```text
  File: /var/log/nginx/access.log
  Size: 1048576         Blocks: 2048       IO Block: 4096   regular file
Device: 253,1           Inode: 40219       Links: 1
Access: (0640/-rw-r-----)  Uid: (   33/www-data)   Gid: (    4/     adm)
Access: 2026-12-24 08:12:01.412000000 +0100   # atime: ultima lettura
Modify: 2026-12-24 09:00:15.109000000 +0100   # mtime: ultima modifica al CONTENUTO
Change: 2026-12-24 09:00:15.109000000 +0100   # ctime: ultima modifica a METADATI (chmod/chown/ln/mv) o contenuto
 Birth: 2026-12-01 00:00:02.001000000 +0100   # btime: creazione dell'inode (via syscall statx)
```
* **`Blocks: 2048`**: è sempre espresso in blocchi da **512 byte** (`2048 × 512 = 1.048.576 byte`). Se `Size` è enorme (es. 10 GB) ma `Blocks` è `0` (o piccolissimo), stai guardando uno **sparse file** (file con "buchi" di zeri non allocati su disco, usatissimo da immagini VM `qcow2` e Docker overlay!).
* **Perché `ctime` è sacro in Digital Forensics?** Un attaccante può falsificare `atime` e `mtime` usando `touch -d "2023-01-01" backdoor.sh` (syscall `utimensat`), ma il kernel **aggiorna sempre automaticamente `ctime` all'ora attuale** ogni volta che `utimensat`, `chmod`, `chown` o `write` modifica l'inode! Se `ctime` è molto più recente di `mtime` su un binario di sistema, è un forte indicatore di *timestomping*!

### 2.3 Hard Link vs Symlink e la Regola di Deallocazione del Kernel
Il kernel libera fisicamente un inode e i suoi blocchi su disco **solo quando entrambe le condizioni sono vere**:
$$\text{i\_nlink} == 0 \quad \text{AND} \quad \text{i\_count (FD aperti in RAM)} == 0$$
* **`rm file`** invoca la syscall `unlink()`: decrementa `i_nlink` di 1 e rimuove il nome dalla directory. Se un altro **hard link** esiste (`i_nlink >= 1`) oppure un processo tiene il file aperto (`i_count >= 1`), **i dati restano allocati su disco!**
* **Hard Link (`ln a b`)**: stessa `Device` e stesso `Inode`. Non funziona tra partizioni diverse né su directory (impedirebbe all'albero di essere un DAG aciclico).
* **Symlink (`ln -s target link`)**: inode separato di tipo `l`. Se `target` è un path relativo, viene risolto **rispetto alla directory del symlink**, non rispetto alla `pwd` corrente! Per aggiornare un symlink verso una directory in modo atomico senza downtime usa **`ln -sfn /opt/app/v2.5 /opt/app/current`** (`-n` evita di creare il symlink *dentro* la vecchia directory!).

---

## 3. Identità, Credenziali Kernel (`RUID`/`EUID`/`SUID`/`FSUID`), NSS & `sudoers`

### 3.1 Le 4 Credenziali UID/GID di Ogni Processo
In `/proc/<PID>/status`, la riga `Uid:` mostra 4 numeri: **`Real  Effective  Saved  Filesystem`**:
```text
Uid:    1000    0       0       0
```
1. **Real UID (`RUID`)**: l'utente reale che ha avviato il processo (determina chi può inviare segnali `kill` al processo).
2. **Effective UID (`EUID`)**: l'identità **effettivamente controllata dal kernel** per autorizzare syscall e accesso a risorse. Quando `mario` (1000) lancia `/usr/bin/passwd` (SUID root), il processo ha `RUID=1000`, **`EUID=0`**.
3. **Saved Set-UID (`SUID`)**: conserva il vecchio `EUID` privilegiato quando un demone fa *privilege dropping* temporaneo (`seteuid(1000)`), permettendogli di ripristinarlo (`seteuid(0)`) o di dropparlo definitivamente (`setresuid(1000, 1000, 1000)`).
4. **Filesystem UID (`FSUID`)**: usato dal kernel per controlli VFS; normalmente segue `EUID`, ma permette a demoni come NFS server di impersonare un utente per le sole operazioni file senza cambiare `EUID` (impedendo così all'utente di poter inviare segnali al demone!).

### 3.2 Anatomia di `/etc/passwd` e `/etc/shadow`
* **`/etc/passwd`**: `mario:x:1000:1000:Mario Rossi:/home/mario:/bin/bash`
  * Il campo `x` indica che l'hash è spostato in `/etc/shadow`.
* **`/etc/shadow`**: `mario:$y$j9T$...salt...$...hash...:20080:1:90:14:7::`
  * Campo 2 (Hash): **`$id$parametri$salt$hash`** — `$6$` = SHA-512 crypt, `$y$` = **yescrypt** (default moderno Debian/Ubuntu/RHEL, resistente ad attacchi GPU/ASIC!). Un `!`, `!!` o `*` all'inizio blocca l'autenticazione con password.
  * Campi 3–8 (in giorni dal 1° gennaio 1970): ultimo cambio | min giorni tra cambi | max validità | giorni di preavviso | giorni di inattività dopo scadenza prima del blocco | data di scadenza assoluta dell'account (`0` = account scaduto subito, blocca **anche** login SSH con chiave pubblica!).

### 3.3 NSS (`/etc/nsswitch.conf`) e Integrazione Enterprise (LDAP / AD / SSSD)
Su infrastrutture aziendali gli utenti vivono su **Active Directory** o **FreeIPA/LDAP**, gestiti dal demone locale **SSSD** (con cache offline in `/var/lib/sss/db/`). Le funzioni `glibc` (`getpwnam()`, `getaddrinfo()`) leggono `/etc/nsswitch.conf`:
```text
passwd:     files sss systemd
group:      files sss systemd
shadow:     files sss
hosts:      files dns myhostname
```
* **Usa sempre `getent`** (`getent passwd mario`, `getent group wheel`, `getent hosts db.internal`) invece di leggere `/etc/passwd` o `/etc/hosts` a mano: `getent` interroga l'intera catena NSS nell'ordine reale!

### 3.4 `sudoers` Avanzato, `sudoedit` e Prevenzione Privilege Escalation
```bash
# Modifica sicura con validazione sintattica automatica (mai editare /etc/sudoers direttamente!)
sudo visudo -f /etc/sudoers.d/10-ops-policy
# Verifica esattamente cosa può eseguire un utente con sudo:
sudo -l -U deploy
```
```text
# /etc/sudoers.d/10-ops-policy (permessi obbligatori: 0440, owner root:root)
Defaults use_pty                       # Forza allocazione PTY (blocca injection comandi TIOCSTI sul terminale padre)
Defaults env_reset                     # Azzeramento variabili pericolose (LD_PRELOAD, PATH, PERL5OPT)
Defaults secure_path="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
Defaults logfile="/var/log/sudo.log"
Defaults log_input, log_output         # Registrazione I/O completa delle sessioni privilegiate (replay con sudoreplay!)

# Privilegio minimo reale:
Cmnd_Alias NGINX_OPS = /usr/bin/systemctl reload nginx, /usr/bin/systemctl status nginx, /usr/sbin/nginx -t
deploy ALL=(root) NOPASSWD: NGINX_OPS

# Modifica sicura di un singolo file di config SENZA dare sudo vim:
ops ALL=(root) sudoedit /etc/nginx/conf.d/app.conf
```
> [!CAUTION]
> **Trappole Classicissime in `sudoers`:**
> 1. **Wildcard (`*`)**: `deploy ALL=(root) /usr/bin/cat /var/log/*` permette `sudo cat /var/log/../../etc/shadow`!
> 2. **Binari "escape" (GTFOBins)**: dare `sudo` a `vim`, `less`, `man`, `find`, `tar`, `awk`, `python3`, `env`, `nmap` equivale a dare **`root` completo** (es. `sudo find . -exec /bin/sh \; -quit`). Usa `sudoedit` per editare file e script wrapper `root:root` `0755` con argomenti fissi per operazioni custom.

---

## 4. Algoritmo Completo di Controllo Accessi DAC, Bit Speciali, `umask`, ACL Mask & `xattr`

### 4.1 Algoritmo Esatto del Kernel (Ordine di Valutazione)
Quando un processo con `(EUID, EGID, SuppGIDs)` chiede accesso `(R/W/X)` a un inode:
1. Se `EUID == 0` (o il processo possiede `CAP_DAC_OVERRIDE`):
   * Lettura/scrittura sempre concessa (salvo filesystem `ro`, attributo `chattr +i` o blocco MAC SELinux/AppArmor).
   * Esecuzione concessa **solo se almeno uno dei 3 bit `x` (`u`, `g` o `o`) è attivo**!
2. **Match Proprietario**: se `EUID == inode.uid` → il kernel controlla **ESCLUSIVAMENTE la tripletta `User`**. Non scende *mai* a controllare `Group` o `Others`! *(Esempio: file `0077` di proprietà `mario:mario` → `mario` riceve **`Permission denied`**, mentre un altro membro del gruppo `mario` può leggerlo e scriverlo!)*
3. **Match Named User ACL**: se esiste una voce ACL specifica per `EUID` → calcola `ACL_user_perms & ACL_mask`.
4. **Match Gruppo (Proprietario + Supplementari + Named Group ACL)**: fa l'OR di tutte le voci gruppo che matchano il processo, poi applica `& ACL_mask`.
5. **Fallback `Others`**: se nessuno dei precedenti ha matchato, applica la tripletta `Others`.

### 4.2 I 3 Bit Speciali: Dettagli Spesso Sconosciuti
* **SUID (`4xxx`)**: `rws` (se `x` è presente) oppure **`rwS`** (S maiuscola = SUID attivo ma manca il bit `x` → errore di configurazione!). Ignorato dal kernel su script con shebang (`#!/bin/bash`) per evitare race condition; ignorato anche su filesystem montati con **`nosuid`**!
* **SGID (`2xxx`)**: su directory (`/srv/team`), tutti i nuovi file ereditano il gruppo della directory e le nuove sottodirectory ereditano anche il bit SGID. Attenzione: `mv` di un file già esistente da `/tmp` dentro `/srv/team` **mantiene il vecchio gruppo** (perché sposta l'inode), mentre `cp` crea un nuovo inode che eredita il gruppo!
* **Sticky Bit (`1xxx`)**: `rwt` (o `rwT` senza `x`). Su `/tmp` impedisce a un utente di cancellare/rinominare file altrui anche se la directory ha permesso `w` per tutti.

### 4.3 La Trappola della **ACL `mask`** (Mostrata dal Vivo)
```bash
# File iniziale: -rw-r----- (640) root:ops
sudo setfacl -m u:auditor:rw /var/log/app.log
getfacl /var/log/app.log
# user::rw-
# user:auditor:rw-
# group::r--
# mask::rw-          <-- mask calcolata automaticamente = unione di group + ACL!
# other::---

# ORA qualcuno lancia 'chmod 640 /var/log/app.log' pensando di non cambiare nulla!
# Su un file con ACL, il digit centrale di chmod (4 = r--) SOVRASCRIVE la 'mask::', NON 'group::'!
getfacl /var/log/app.log
# user::rw-
# user:auditor:rw-   #effective:r--   <-- AUDITOR HA PERSO LA SCRITTURA SILENZIOSAMENTE!
# group::r--
# mask::r--
# other::---
```
**Regola d'oro:** quando vedi il `+` finale in `ls -l` (`-rw-r-----+`), usa sempre `getfacl`/`setfacl`, mai `chmod` alla cieca!

### 4.4 Extended Attributes (`xattr`) e Attributi Filesystem (`chattr`)
Ogni inode supporta coppie chiave-valore (`xattr`) in 4 namespace:
* `security.*`: **`security.selinux`** (etichetta SELinux) e **`security.capability`** (Linux Capabilities del binario).
* `system.*`: **`system.posix_acl_access`** e **`system.posix_acl_default`** (dove vivono realmente le ACL!).
* `trusted.*`: accessibile solo con `CAP_SYS_ADMIN` (usato da OverlayFS/GlusterFS).
* `user.*`: metadati applicativi personalizzati.

```bash
getfattr -d -m - /usr/bin/ping                 # Ispeziona security.capability / security.selinux
sudo chattr +a /var/log/critical-audit.log     # Append-only (impossibile troncare/cancellare anche da root!)
sudo chattr +i /etc/resolv.conf                # Immutabile assoluto
lsattr /etc/resolv.conf
```

---

## 5. Scenari Pratici & Domande da Colloquio Senior SRE
1. **Scenario:** Un utente `mario` non riesce a leggere `/srv/app/config.yml` nonostante il file abbia permessi `0644`. Perché?
   * *Risposta:* Controlla il bit **`x` su OGNI directory genitore** (`/srv`, `/srv/app`) con `namei -l /srv/app/config.yml`! Senza `x` su una directory intermedia, il kernel non può attraversare il path.
2. **Scenario:** Come `root`, esegui `rm /etc/cron.d/backdoor` e ottieni `rm: cannot remove '...': Operation not permitted`. Perché?
   * *Risposta:* Controlla **`lsattr /etc/cron.d/backdoor`** (probabilmente ha il flag `+i` immutabile o `+a` append-only!) oppure verifica se il filesystem è stato rimontato in sola lettura (`mount | grep " / "` → `ro` per errori hardware del disco!).
