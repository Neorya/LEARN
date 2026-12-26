# 01 — LPIC-1 (101-500): Architettura di Sistema, Boot, Pacchetti, GNU/Unix e Filesystem

Questo capitolo copre integralmente i **Topic 101, 102, 103 e 104** dell'esame **LPIC-1 101-500**. Ogni sezione scende a livello architetturale e operativo, fornendo i path esatti dei file, le opzioni critiche dei comandi e le insidie ricorrenti all'esame LPI.

---

## 1. Architettura di Sistema e Hardware (Topic 101.1)

### 1.1 Pseudo-filesystem del Kernel: `/proc`, `/sys` e `/dev`

Linux espone lo stato interno del kernel e i dispositivi hardware tramite tre gerarchie fondamentali montate in memoria (non occupano spazio su disco):

| Pseudo-filesystem | Tipo di Mount | Scopo Principale | Esempi Chiave |
| :--- | :--- | :--- | :--- |
| **`/proc`** | `proc` | Esposizione di processi (`/<PID>/`), statistiche CPU/RAM, parametri runtime del kernel | `/proc/cpuinfo`, `/proc/meminfo`, `/proc/interrupts`, `/proc/ioports`, `/proc/dma`, `/proc/cmdline`, `/proc/sys/` |
| **`/sys`** | `sysfs` | Rappresentazione gerarchica orientata agli oggetti dei dispositivi hardware, bus (PCI, USB), driver e classi | `/sys/class/net/`, `/sys/block/sda/`, `/sys/bus/pci/devices/`, `/sys/module/` |
| **`/dev`** | `devtmpfs` | Nodi dispositivo (*device nodes*) gestiti dinamicamente da `udevd` per l'accesso in user-space a dispositivi a blocchi e a caratteri | `/dev/sda1`, `/dev/nvme0n1p1`, `/dev/null`, `/dev/zero`, `/dev/urandom`, `/dev/tty1` |

#### File di `/proc` da conoscere a memoria
- `/proc/interrupts`: numero di IRQ per CPU e dispositivo associato.
- `/proc/ioports`: regioni di indirizzi I/O registrate dai driver.
- `/proc/dma`: canali DMA (Direct Memory Access) attivi.
- `/proc/cmdline`: parametri passati al kernel dal bootloader all'avvio.
- `/proc/modules`: moduli del kernel attualmente caricati (stessa sorgente letta da `lsmod`).
- `/proc/sys/`: parametri modificabili a runtime tramite `sysctl` (es. `/proc/sys/net/ipv4/ip_forward` corrisponde a `net.ipv4.ip_forward`).

### 1.2 Rilevamento Hardware: `lspci`, `lsusb`, `dmidecode` e D-Bus

- **`lspci`**: elenca i dispositivi sul bus PCI/PCIe.
  - `lspci -v` / `-vv`: output verboso / molto verboso.
  - `lspci -k`: mostra il driver del kernel attualmente in uso (`Kernel driver in use`) e i moduli disponibili (`Kernel modules`).
  - `lspci -n` / `-nn`: mostra Vendor ID e Device ID in esadecimale (es. `[8086:100e]`).
  - `lspci -s 00:1f.2`: filtra per slot specifico.
- **`lsusb`**: elenca i bus e i dispositivi USB.
  - `lsusb -v`: descrittori dettagliati (potenza assorbita, endpoint, interfacce).
  - `lsusb -t`: visualizzazione ad albero con velocità (`480M`, `5000M`) e driver.
- **Coldplug vs Hotplug e `udev`**:
  - *Coldplug*: dispositivi già presenti al boot (rilevati all'inizializzazione del kernel e riprocessati da `udevadm trigger`).
  - *Hotplug*: dispositivi collegati a sistema avviato; il kernel invia un evento **uevent** via socket netlink a **`systemd-udevd`**, che applica le regole in `/usr/lib/udev/rules.d/` e `/etc/udev/rules.d/`, crea i nodi in `/dev`, carica i moduli e notifica il bus di sistema **D-Bus** (`dbus-daemon` / `dbus-broker`) affinché desktop environment e servizi reagiscano.

### 1.3 Gestione dei Moduli del Kernel (`lsmod`, `modinfo`, `modprobe`, `insmod`, `rmmod`)

I moduli del kernel (estensione `.ko`, spesso compressi `.ko.xz` o `.ko.zst`) risiedono in `/lib/modules/$(uname -r)/`.

```bash
# Elencare i moduli caricati (colonne: Module, Size, Used by)
lsmod

# Ispezionare metadati, dipendenze e parametri configurabili di un modulo
modinfo e1000e

# Caricare un modulo RISOLVENDO AUTOMATICAMENTE le dipendenze (usa modules.dep)
modprobe e1000e

# Scaricare un modulo e le sue dipendenze non più utilizzate
modprobe -r e1000e

# Caricamento/rimozione a basso livello (NON risolve dipendenze, richiede path esatto per insmod)
insmod /lib/modules/$(uname -r)/kernel/drivers/net/ethernet/intel/e1000e/e1000e.ko
rmmod e1000e

# Rigenerare la mappa delle dipendenze /lib/modules/$(uname -r)/modules.dep
depmod -a
```

#### Configurazione persistente e blacklist in `/etc/modprobe.d/`
Per impedire il caricamento automatico di un modulo (es. `nouveau` o `usb-storage`) o passare parametri persistenti, si crea un file `.conf` in `/etc/modprobe.d/`:

```ini
# /etc/modprobe.d/blacklist-nouveau.conf
blacklist nouveau
options nouveau modeset=0

# Impedire anche il caricamento forzato da dipendenze di altri moduli
install cramfs /bin/true
```

> **Differenza cruciale:** `blacklist <modulo>` impedisce il caricamento automatico tramite alias hardware (udev), ma un altro modulo che ne dipende può comunque caricarlo. `install <modulo> /bin/true` (o `/bin/false`) blocca del tutto il caricamento.

---

## 2. Sequenza di Boot, Bootloader e Init System (Topic 101.2, 101.3, 102.2)

### 2.1 Sequenza Completa di Avvio (BIOS vs UEFI)

```mermaid
flowchart TD
    A["Accensione Hardware (Power On)"] --> B{"Tipo di Firmware"}
    B -->|Legacy BIOS| C["POST + Lettura MBR (primi 512 byte, 446 byte boot code)"]
    B -->|UEFI| D["POST + Lettura ESP (FAT32 /boot/efi/EFI/distro/grubx64.efi)"]
    C --> E["Bootloader GRUB2 (core.img + /boot/grub/grub.cfg)"]
    D --> E
    E --> F["Caricamento Kernel Linux (vmlinuz) + initramfs/initrd in RAM"]
    F --> G["Decompressione Kernel + Mount temporaneo initramfs (driver storage/LVM/RAID)"]
    G --> H["Mount del Root Filesystem reale (/) in sola lettura (ro)"]
    H --> I["Avvio PID 1 (/sbin/init -> /lib/systemd/systemd)"]
    I --> J["Attivazione unit/target (default.target), fsck, mount /etc/fstab, login"]
```

- **POST** (*Power-On Self-Test*): verifica hardware eseguita da BIOS/UEFI.
- **MBR** (*Master Boot Record*): primi 512 byte del disco = **446 byte** bootloader stage 1 + **64 byte** tabella partizioni (4 partizioni primarie × 16 byte) + **2 byte** magic number (`0x55AA`).
- **UEFI & ESP**: la *EFI System Partition* (tipo `EF00` su GPT, formattata FAT32, montata in `/boot/efi`) contiene binari `.efi` caricati direttamente dal firmware UEFI, gestibili da Linux tramite `efibootmgr`.
- **initramfs**: archivio `cpio` compresso contenente un micro-filesystem con i moduli necessari a montare `/` reale (driver NVMe, LVM, RAID, LUKS).
- **Ispezione dei messaggi di boot**:
  - `dmesg` (legge il *kernel ring buffer*; `dmesg -T` mostra timestamp leggibili; `dmesg -l err,warn` filtra per severità).
  - `journalctl -b` (log del boot corrente con systemd; `journalctl -b -1` boot precedente; `journalctl -k` solo messaggi kernel).

### 2.2 GRUB2 (Grand Unified Bootloader v2)

La configurazione principale è **`/etc/default/grub`**, combinata con gli script eseguibili in **`/etc/grub.d/`** (`00_header`, `10_linux`, `30_os-prober`, `40_custom`). Il file generato **NON va modificato a mano**: è `/boot/grub/grub.cfg` (Debian/Ubuntu) o `/boot/grub2/grub.cfg` (RHEL/CentOS/Fedora).

```bash
# Esempio /etc/default/grub
GRUB_DEFAULT=0
GRUB_TIMEOUT=5
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"
GRUB_CMDLINE_LINUX="crashkernel=auto net.ifnames=0"
```

#### Comandi per rigenerare e installare GRUB2
```bash
# Debian / Ubuntu
update-grub
# Equivalente universale (Debian / RHEL / SUSE)
grub-mkconfig -o /boot/grub/grub.cfg
# Su RHEL/CentOS/Fedora BIOS:
grub2-mkconfig -o /boot/grub2/grub.cfg
# Su RHEL/CentOS/Fedora UEFI (legacy pre-RHEL9):
grub2-mkconfig -o /boot/efi/EFI/redhat/grub.cfg

# Reinstallare GRUB2 nell'MBR di /dev/sda (BIOS)
grub-install /dev/sda
```

#### Parametri kernel passati al volo dal menu GRUB (tasto `e`)
- `init=/bin/bash`: avvia una shell di root senza init system (emergenza password).
- `systemd.unit=rescue.target` (o `1` / `single`): modalità single-user.
- `systemd.unit=emergency.target`: shell minimale con `/` montata `ro`.
- `ro` / `rw`: monta il root filesystem in sola lettura o lettura/scrittura.

### 2.3 SysVinit vs `systemd` (Runlevel vs Target)

| Runlevel SysVinit | Target `systemd` Equivalente | Descrizione |
| :---: | :--- | :--- |
| **`0`** | `poweroff.target` (`runlevel0.target`) | Arresto completo del sistema (halt/poweroff) |
| **`1` / `s` / `S`** | `rescue.target` (`runlevel1.target`) | Modalità single-user / manutenzione, nessuna rete |
| **`2`** | `multi-user.target` (`runlevel2.target`) | Multi-utente senza NFS (RHEL) o completo con GUI (vecchia Debian) |
| **`3`** | `multi-user.target` (`runlevel3.target`) | Multi-utente completo con rete, solo CLI (testuale) |
| **`4`** | `multi-user.target` (`runlevel4.target`) | Non definito / personalizzabile |
| **`5`** | `graphical.target` (`runlevel5.target`) | Multi-utente completo con interfaccia grafica (Display Manager) |
| **`6`** | `reboot.target` (`runlevel6.target`) | Riavvio del sistema |

#### SysVinit (Legacy, richiesto all'esame)
- File di configurazione: `/etc/inittab` (riga `id:3:initdefault:` imposta il runlevel predefinito).
- Script dei servizi in `/etc/init.d/`; link simbolici in `/etc/rcN.d/` con prefisso **`S##`** (Start) e **`K##`** (Kill) ordinati numericamente (es. `S20ssh`, `K80apache2`).
- Comandi: `runlevel`, `telinit 3` (o `init 3`), `service ssh status`, `chkconfig --level 35 httpd on`, `update-rc.d`.

#### `systemd` (Standard moderno)
Le unit risiedono in `/usr/lib/systemd/system/` (o `/lib/systemd/system/`, pacchetti di sistema), `/run/systemd/system/` (runtime) e **`/etc/systemd/system/`** (priorità massima, configurazioni dell'amministratore).

```bash
# Stato e controllo dei servizi
systemctl status sshd.service
systemctl start|stop|restart|reload sshd
systemctl enable --now sshd     # Abilita al boot e avvia subito
systemctl disable sshd
systemctl mask sshd             # Crea symlink a /dev/null: impedisce anche l'avvio manuale!
systemctl unmask sshd

# Gestione dei target
systemctl get-default
systemctl set-default multi-user.target
systemctl isolate rescue.target # Cambia target immediatamente (equivalente a telinit)

# Spegnimento, riavvio e avviso agli utenti
shutdown -r +10 "Manutenzione programmata tra 10 minuti"
shutdown -c                     # Annulla uno shutdown pianificato
shutdown -h now                 # Arresto immediato
wall "Il sistema verra' riavviato"
```

#### Anatomia di una Unit `systemd` e Drop-in Overrides
All'esame LPIC-1/2 è fondamentale riconoscere le 3 sezioni principali di un file `.service` e sapere come personalizzarlo senza modificare il file di pacchetto in `/usr/lib/systemd/system/`:

```ini
# /etc/systemd/system/webapp.service
[Unit]
Description=Custom Web Application
Documentation=man:webapp(8)
After=network-online.target postgresql.service
Wants=network-online.target

[Service]
Type=simple                     # simple (default), forking (demoni classici), oneshot, notify
User=webapp
Group=webapp
WorkingDirectory=/srv/webapp
ExecStart=/usr/local/bin/webapp --config /etc/webapp.conf
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=5s

[Install]
WantedBy=multi-user.target
```

- **Drop-in override (best practice)**: `systemctl edit sshd.service` crea `/etc/systemd/system/sshd.service.d/override.conf` preservando gli aggiornamenti di pacchetto; dopo modifiche manuali eseguire sempre **`systemctl daemon-reload`**.
- **Diagnostica tempi di boot**: `systemd-analyze time`, `systemd-analyze blame` (servizi più lenti), `systemd-analyze critical-chain`, `systemctl list-dependencies multi-user.target`.

---

## 3. Gestione Pacchetti e Librerie Condivise (Topic 102.3, 102.4, 102.5, 102.6)

### 3.1 Librerie Condivise (`ldd`, `ldconfig`, `LD_LIBRARY_PATH`)

I binari Linux sono prevalentemente collegati dinamicamente (*dynamically linked*) a librerie condivise `.so` (*Shared Objects*) situate in `/lib`, `/lib64`, `/usr/lib`, `/usr/lib64`. Il linker dinamico è `/lib64/ld-linux-x86-64.so.2`.

- **`ldd /bin/ls`**: elenca le librerie condivise richieste da un eseguibile e il loro path risolto.
- **`/etc/ld.so.conf`** e **`/etc/ld.so.conf.d/*.conf`**: elenco delle directory in cui cercare le librerie.
- **`ldconfig`**: scansiona le directory configurate, aggiorna i symlink soname e rigenera la cache binaria **`/etc/ld.so.cache`**. Va eseguito ogni volta che si installa manualmente una libreria o si modifica `/etc/ld.so.conf.d/`.
- **`LD_LIBRARY_PATH`**: variabile d'ambiente che aggiunge directory di ricerca con priorità superiore alla cache di sistema (utile per test o app isolate: `LD_LIBRARY_PATH=/opt/app/lib ./myapp`).

### 3.2 Gestione Pacchetti Debian (`dpkg`, `apt`, `apt-cache`)

| Operazione | Comando Basso Livello (`dpkg`) | Comando Alto Livello (`apt` / `apt-get` / `apt-cache`) |
| :--- | :--- | :--- |
| Installare pacchetto | `dpkg -i file.deb` | `apt install pkg` / `apt-get install pkg` |
| Rimuovere (mantieni config) | `dpkg -r pkg` | `apt remove pkg` |
| Rimuovere + file config | `dpkg -P pkg` (o `--purge`) | `apt purge pkg` |
| Riconfigurare pacchetto | `dpkg-reconfigure pkg` | — |
| Aggiornare indice repo | — | `apt update` |
| Aggiornare sistema | — | `apt upgrade` / `apt full-upgrade` (`apt-get dist-upgrade`) |
| Cercare pacchetto | `dpkg -l '*pattern*'` (solo installati) | `apt search pattern` / `apt-cache search pattern` |
| Info dettagliate | `dpkg -s pkg` | `apt show pkg` / `apt-cache show pkg` |
| Lista file nel pacchetto | `dpkg -L pkg` | — |
| A quale pacchetto appartiene un file | **`dpkg -S /path/file`** | — |
| Dipendenze di un pacchetto | — | `apt-cache depends pkg` / `apt-cache rdepends pkg` |

- File di configurazione repository: `/etc/apt/sources.list` e `/etc/apt/sources.list.d/*.list` (o `.sources` in formato DEB822).
- `dpkg --configure -a`: completa la configurazione di pacchetti interrotti.

### 3.3 Gestione Pacchetti RPM (`rpm`, `yum`, `dnf`, `zypper`)

| Operazione | Comando Basso Livello (`rpm`) | Comando Alto Livello (`dnf` / `yum`) | SUSE (`zypper`) |
| :--- | :--- | :--- | :--- |
| Installare | `rpm -ivh pkg.rpm` | `dnf install pkg` | `zypper install pkg` |
| Aggiornare (o installare) | `rpm -Uvh pkg.rpm` | `dnf upgrade pkg` | `zypper update pkg` |
| Aggiornare solo se già presente | `rpm -Fvh pkg.rpm` (*Freshen*) | — | — |
| Rimuovere | `rpm -e pkg` | `dnf remove pkg` | `zypper remove pkg` |
| Verificare integrità file | **`rpm -V pkg`** (`-Va` tutti) | — | — |
| Lista file installati | `rpm -ql pkg` (o `-qlp file.rpm`) | — | — |
| A quale pacchetto appartiene un file | **`rpm -qf /path/file`** | `dnf provides /path/file` | `zypper search --provides` |
| Info / Dipendenze | `rpm -qi pkg` / `rpm -qR pkg` | `dnf info pkg` | `zypper info pkg` |
| Estrarre file senza installare | `rpm2cpio pkg.rpm \| cpio -idmv` | — | — |

- Repository YUM/DNF: `/etc/yum.conf` (o `/etc/dnf/dnf.conf`) e `/etc/yum.repos.d/*.repo`.
- Codici output di `rpm -V`: `S` (size), `M` (mode/permessi), `5` (digest MD5/SHA256), `D` (device), `L` (symlink), `U` (user), `G` (group), `T` (mtime), `c` (config file).

### 3.4 Linux come Virtualization Guest (Topic 102.6)

- **Macchine Virtuali** (KVM/QEMU, Xen, VMware) vs **Container** (LXC, Docker, Podman: condividono il kernel dell'host tramite Linux namespaces e cgroups).
- **Cloud-init**: pacchetto standard per l'inizializzazione al primo avvio di istanze cloud (chiavi SSH, hostname, rete, pacchetti) tramite metadati (`user-data`, `meta-data`).
- **D-Bus Machine ID**: `/etc/machine-id` (e `/var/lib/dbus/machine-id`) deve essere **unico per ogni VM clonata** (azzerarlo prima di creare un template affinché venga rigenerato al boot). Idem per le chiavi host SSH in `/etc/ssh/ssh_host_*`.

---

## 4. Comandi GNU/Unix, Stream, Processi, Regex e `vi` (Topic 103)

### 4.1 Variabili, Quoting e Comando `exec`
- `env` / `printenv`: mostra solo le variabili d'**ambiente** (esportate ai processi figli).
- `set`: mostra tutte le variabili (locali + ambiente) e le funzioni shell.
- `export VAR="valore"`: promuove una variabile locale a variabile d'ambiente. `unset VAR` la elimina.
- **Quoting**:
  - `'...'` (apici singoli): quoting forte, nessuna espansione (`$VAR` resta letterale).
  - `"..."` (apici doppi): quoting debole, espande `$VAR`, `$(cmd)` e `\`.
  - `` `cmd` `` o `$(cmd)`: command substitution.
- `uname -a`: versione kernel, hostname, architettura. `type cmd` / `which cmd`: distingue builtin, alias, funzioni ed eseguibili in `$PATH`.

### 4.2 Elaborazione di Flussi Testuali (Filtri GNU)
Comandi essenziali e flag chiave d'esame:
- `cat -n` (numera righe), `tac` (inverte righe), `nl` (numera righe non vuote).
- `head -n 20` / `tail -n 20` / `tail -f /var/log/syslog` (segue l'accrescimento; `-F` segue anche dopo logrotate).
- `cut -d: -f1,3 /etc/passwd` (delimitatore `:` e campi 1 e 3; `-c1-10` per caratteri).
- `sort`: `-n` (numerico), `-r` (inverso), `-u` (univoci), `-t:` (delimitatore), `-k3,3n` (ordina sul campo 3 numericamente).
- `uniq`: elimina **solo duplicati adiacenti** (va quasi sempre preceduto da `sort`!); `-c` conta le occorrenze, `-d` mostra solo i duplicati, `-u` solo le righe uniche.
- `tr 'a-z' 'A-Z'` (traduce caratteri), `tr -d '\r'` (elimina), `tr -s ' '` (comprime ripetizioni).
- `wc -l` (righe), `-w` (parole), `-c` (byte).
- `split -l 1000 file.txt prefisso_` (spezza in file da 1000 righe), `paste file1 file2` (affianca colonne), `join` (unisce su campo comune ordinato).
- `od -x` / `hexdump -C`: dump ottale/esadecimale.
- `sed`: stream editor non interattivo.
  ```bash
  sed 's/vecchio/nuovo/g' file.txt        # Sostituisce tutte le occorrenze per riga
  sed -i.bak '/^#/d; /^$/d' conf.ini      # Modifica in-place con backup, rimuovendo commenti e righe vuote
  sed -n '10,20p' file.txt                # Stampa solo le righe dalla 10 alla 20
  ```

### 4.3 File Management, Archiviazione e Compressione
- `cp -a` (archivio: equivale a `-dR --preserve=all`), `mv`, `rm -rf`, `mkdir -p`, `touch`.
- **Globbing (espansione pathname della shell, NON regex!)**: `*` (0 o più caratteri), `?` (esattamente 1 carattere), `[a-z]` (classe), `[!0-9]` (negazione).
- **`tar`**:
  ```bash
  tar -czvf backup.tar.gz /etc/     # Crea + gzip + verbose + file
  tar -cjvf backup.tar.bz2 /etc/    # Crea + bzip2
  tar -cJvf backup.tar.xz /etc/     # Crea + xz
  tar -tf backup.tar.gz             # Lista contenuti senza estrarre
  tar -xvf backup.tar.gz -C /tmp/   # Estrae in /tmp (auto-rileva la compressione)
  ```
- **`cpio`**: legge lista file da stdin (`find . -name '*.conf' | cpio -ov > out.cpio`; estrazione: `cpio -idmv < out.cpio`).
- **`dd`**: copia raw a blocchi (`dd if=/dev/sda of=mbr.bin bs=512 count=1`).

### 4.4 Redirezioni, Pipe e `xargs`
File descriptor standard: **`0`** = `stdin`, **`1`** = `stdout`, **`2`** = `stderr`.

```bash
cmd > out.txt 2> err.txt       # Separa stdout e stderr
cmd > all.txt 2>&1             # Unisce stderr su stdout (ORDINE CRITICO: prima > poi 2>&1!)
cmd &> all.txt                 # Scorciatoia Bash equivalente a > all.txt 2>&1
cmd >> log.txt                 # Append su stdout
cmd1 | tee output.txt | cmd2   # Scrive su file E passa alla pipe (-a per append)

# xargs: trasforma stdin in argomenti da riga di comando
find /var/log -name "*.log" -print0 | xargs -0 rm -f
```

### 4.5 Gestione Processi, Segnali e Priorità (`ps`, `top`, `kill`, `nice`)
- `ps aux` (stile BSD) o `ps -ef` (stile UNIX). Stati: `R` (running), `S` (interruptible sleep), `D` (uninterruptible sleep, tipicamente I/O), `T` (stopped), `Z` (zombie: terminato ma il padre non ha letto l'exit status).
- Job control: `cmd &` (background), `Ctrl+Z` (invia `SIGTSTP`, sospende), `jobs`, `bg %1`, `fg %1`, `nohup cmd &` (ignora `SIGHUP` alla chiusura del terminale), `tmux` / `screen`.
- **Segnali POSIX fondamentali da memorizzare**:
  | Numero | Nome | Comportamento |
  | :---: | :--- | :--- |
  | **1** | `SIGHUP` | Hangup — spesso usato dai demoni per ricaricare la configurazione |
  | **2** | `SIGINT` | Interrupt (`Ctrl+C`) |
  | **9** | `SIGKILL` | Terminazione immediata forzata (NON catturabile né ignorabile dal processo) |
  | **15** | `SIGTERM` | Terminazione pulita (default di `kill` e `killall`) |
  | **18** | `SIGCONT` | Riprende un processo sospeso |
  | **19** | `SIGSTOP` | Sospende un processo (non catturabile) |
- **Priorità (Nice Value)**: va da **`-20`** (massima priorità) a **`+19`** (minima priorità); default `0`.
  - Avviare con priorità modificata: `nice -n 10 ./script.sh` (solo `root` può impostare valori negativi).
  - Modificare processo già avviato: `renice -n 5 -p 1234` (o `-u utente`).

### 4.6 Espressioni Regolari (BRE vs ERE) e `grep`
- **BRE (Basic Regular Expressions)** — default di `grep` e `sed`: caratteri `?`, `+`, `{m,n}`, `|`, `( )` richiedono backslash (`\+`, `\{2,4\}`).
- **ERE (Extended Regular Expressions)** — `grep -E` (`egrep`), `sed -E`: `+`, `?`, `|`, `{m,n}`, `( )` sono metacaratteri senza backslash.
- Ancore e classi: `^` (inizio riga), `$` (fine riga), `.` (qualsiasi carattere tranne newline), `[^a-z]` (negazione), `\b` (confine di parola).
- Flag critici di `grep`: `-i` (case-insensitive), `-v` (inverti match), `-r` (ricorsivo), `-n` (numero riga), `-c` (conteggio), `-o` (stampa solo la parte matchata), `-F` (`fgrep`, stringa fissa senza regex).

### 4.7 Editor `vi` / `vim` (Topic 103.8)
Tre modalità: **Normal (Command)**, **Insert** (`i`, `a`, `o`, `O`), **Ex/Command-line** (`:`).
- Navigazione: `h j k l`, `0` (inizio riga), `$` (fine riga), `gg` (prima riga), `G` (ultima riga), `/pattern` (cerca avanti), `?pattern` (cerca indietro), `n`/`N` (prossimo/precedente).
- Editing in Normal mode: `dd` (taglia riga), `yy` (copia riga), `p`/`P` (incolla sotto/sopra), `x` (cancella carattere), `u` (undo), `Ctrl+r` (redo), `.` (ripete ultima modifica).
- Salvataggio/uscita: `:w`, `:q`, `:q!`, `:wq` (o `ZZ` in Normal mode), `ZQ` (esci senza salvare).

---

## 5. Dispositivi, Filesystem, Permessi, Link e FHS (Topic 104)

### 5.1 Partizionamento (MBR vs GPT) e Creazione Filesystem
- **MBR**: max 4 partizioni primarie (o 3 primarie + 1 estesa contenente partizioni logiche), limite dimensione disco **2 TiB**. Tool: `fdisk`, `cfdisk`.
- **GPT** (*GUID Partition Table*): fino a 128 partizioni standard, supporto dischi > 2 TiB, copia di backup della tabella alla fine del disco, CRC32. Tool: `gdisk`, `parted`, `fdisk` (versioni moderne).
- Creazione filesystem e swap:
  ```bash
  mkfs.ext4 -L DATA_VOL /dev/sdb1
  mkfs.xfs /dev/sdb2
  mkfs.vfat -F 32 /dev/sdb3
  mkswap /dev/sdb4 && swapon /dev/sdb4
  ```

### 5.2 Integrità, Monitoring e Mount (`/etc/fstab`)
- `df -h` (spazio libero sui filesystem montati), **`df -i`** (inode liberi — un filesystem può essere "pieno" con GB liberi se esaurisce gli inode!).
- `du -sh /var/log/*` (spazio occupato su disco da directory/file).
- `fsck` / `e2fsck`: controlla e ripara filesystem **SMONTATI** (mai su filesystem montato `rw`!). Per XFS si usa `xfs_repair` (non `fsck`).
- `tune2fs`: modifica parametri ext2/3/4 (es. `tune2fs -m 1 /dev/sdb1` riduce i blocchi riservati a root all'1%; `tune2fs -c 30` forza fsck ogni 30 mount; `tune2fs -L` imposta label). `dumpe2fs` e `debugfs` ispezionano superblocchi e inode.
- `blkid` / `lsblk -f`: mostra UUID, LABEL e FSTYPE.

#### Struttura di `/etc/fstab` (6 campi obbligatori)
```text
# <device/UUID/LABEL>                      <mountpoint>  <type>  <options>                 <dump> <pass>
UUID=8f3c2a1b-4d5e-6f70-89ab-cdef01234567  /             ext4    defaults,errors=remount-ro 0      1
LABEL=DATA_VOL                             /srv/data     xfs     defaults,noatime,nofail    0      2
/dev/sdb4                                  none          swap    sw                         0      0
```
- Campo 5 (`dump`): `0` = ignorato da `dump`, `1` = backup.
- Campo 6 (`pass`/`fsck`): **`1`** per `/`, **`2`** per altri filesystem locali, **`0`** per swap, NFS, tmpfs, xfs.
- `mount -a`: monta tutto ciò che è in `/etc/fstab` (usare sempre dopo una modifica per testare errori di sintassi!). `mount -o remount,ro /srv/data`.
- `systemd.mount`: i mount possono essere gestiti anche da unit `.mount` (il nome del file deve riflettere il path, es. `srv-data.mount`).

### 5.3 Permessi, Ownership, Special Bits e `umask`
- Permessi standard: `r` (4), `w` (2), `x` (1). Sulle **directory**: `r` = elenca nomi (`ls`), `w` = crea/rinomina/elimina file nella directory, `x` = attraversa/accede ai metadati (`cd`).
- **Bit Speciali (4ª cifra ottale a sinistra)**:
  | Bit | Valore Ottale | Simbolo | Effetto su File | Effetto su Directory |
  | :--- | :---: | :---: | :--- | :--- |
  | **SUID** | `4000` | `s` (o `S` se manca `x`) in user | Esegue il binario con l'EUID del **proprietario** (es. `/usr/bin/passwd`) | Ignorato su Linux |
  | **SGID** | `2000` | `s` (o `S`) in group | Esegue con l'EGID del gruppo proprietario | I nuovi file/dir ereditano il **gruppo** della directory |
  | **Sticky Bit** | `1000` | `t` (o `T`) in other | Ignorato su Linux | Solo il proprietario del file, il proprietario della dir o `root` possono **eliminare/rinominare** file (es. `/tmp` `1777`) |
- **`umask`**: maschera di sottrazione bit-a-bit applicata ai permessi base (`666` per file, `777` per directory). Con `umask 0022`: file = `644`, directory = `755`. Con `umask 0027`: file = `640`, directory = `750`.
- `chown user:group file` (`-R` ricorsivo), `chgrp group file`, `chmod 2770 /srv/team`.

### 5.4 Hard Link vs Symbolic Link (Soft Link)
- **Hard Link (`ln orig link`)**: punta allo **stesso numero di inode** (`ls -i`). Non può attraversare filesystem diversi e non può puntare a directory. I dati vengono liberati solo quando il link count scende a `0` e nessun processo tiene il file aperto.
- **Symbolic Link (`ln -s orig link`)**: ha un **proprio inode** e contiene il percorso testuale del target. Può attraversare filesystem e puntare a directory. Se il target viene rimosso diventa un *dangling/broken symlink*.

### 5.5 Filesystem Hierarchy Standard (FHS) e Ricerca File
- `/bin`, `/sbin`: comandi essenziali (nelle distro moderne spesso symlink a `/usr/bin`, `/usr/sbin`).
- `/boot`: kernel (`vmlinuz`), `initramfs`, GRUB.
- `/etc`: configurazioni statiche host-specific.
- `/var`: dati variabili (log `/var/log`, spool `/var/spool`, cache, database).
- `/opt`: software aggiuntivo di terze parti.
- `/srv`: dati serviti dal sistema (web, ftp).
- `/usr`: gerarchia secondaria read-only condivisibile (binari utente, librerie, doc, `/usr/local` per installazioni locali).
- `/run`: dati runtime volatili (`tmpfs`, PID files, socket) sostituto moderno di `/var/run`.
- **Ricerca**:
  - `find /var -type f -size +50M -mtime -7 -perm /4000` (ricerca live su filesystem).
  - `locate filename` (usa il database indicizzato aggiornato da `updatedb`).
  - `whereis bash` (binari, sorgenti, manpage), `which bash` (solo in `$PATH`).

---

## 6. Trappole d'Esame LPI (101-500)

1. **Ordine delle redirezioni**: `cmd 2>&1 > file.txt` **NON** manda `stderr` nel file (prima copia fd 2 sul terminale dove punta fd 1, poi sposta solo fd 1 sul file!). La forma corretta è **`cmd > file.txt 2>&1`**.
2. **`uniq` senza `sort`**: `uniq` rimuove solo righe identiche *adiacenti*. Se il file non è ordinato, molti duplicati sopravvivono.
3. **`rmmod` vs `modprobe -r` e `insmod` vs `modprobe`**: solo `modprobe` risolve le dipendenze leggendo `modules.dep` e cerca automaticamente in `/lib/modules/$(uname -r)/`.
4. **S maiuscola vs s minuscola nei permessi**: `-rwS--x--x` (`S` maiuscola) significa SUID attivo **senza** il bit `x` per il proprietario (`4611`), mentre `-rws--x--x` ha entrambi (`4711`). Lo stesso vale per `T` vs `t` nello Sticky Bit.
5. **Hard link tra partizioni**: domanda classica — tentare `ln /boot/file /tmp/link` su filesystem separati fallisce con `Invalid cross-device link`.
6. **`dpkg -S` vs `rpm -qf`**: all'esame fill-in-the-blank vengono spesso scambiati! Ricorda: **S**earch (Debian) e **q**uery **f**ile (RPM).
7. **`fsck` su filesystem montato**: non eseguire mai `e2fsck` su un filesystem montato in `rw` (rischio corruzione severa). Inoltre per XFS non esiste `fsck.xfs` riparatore: si usa **`xfs_repair`**.
8. **File di GRUB2**: non modificare `/boot/grub/grub.cfg` direttamente; modificare `/etc/default/grub` e rigenerare con `grub-mkconfig -o ...` o `update-grub`.
