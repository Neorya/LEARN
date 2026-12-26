# 03 — LPIC-2 (201-450): Capacity Planning, Kernel Linux, System Startup e Storage Avanzato

Questo capitolo copre integralmente i **Topic 200, 201, 202, 203, 204 e 206** dell'esame **LPIC-2 201-450**: analisi delle prestazioni e capacity planning, compilazione e gestione avanzata del kernel Linux, regole `udev`, startup/recovery/PXE, filesystem avanzati (`ext4`, `XFS`, `Btrfs`, `autofs`, SMART), RAID software (`mdadm`), LVM, iSCSI, NVMe e compilazione da sorgente/backup.

---

## 1. Capacity Planning e Analisi delle Prestazioni (Topic 200 — Peso 8)

### 1.1 Comprendere i Colli di Bottiglia (CPU, RAM, Disk I/O, Network)

Il **Load Average** (mostrato da `uptime`, `w`, `top`, `/proc/loadavg`) rappresenta la media su 1, 5 e 15 minuti del numero di processi in stato **`R` (Runnable — in esecuzione o in coda per la CPU)** **PIÙ** i processi in stato **`D` (Uninterruptible Sleep — tipicamente in attesa di I/O disco/NFS)**. Un load average alto con CPU idle indica quasi sempre un **collo di bottiglia I/O** (`wa` alto).

#### Strumenti diagnostici di sistema (`sysstat` e procps)
| Comando | Pacchetto | Metriche Principali e Colonne Critiche | Esempio d'Uso |
| :--- | :--- | :--- | :--- |
| **`vmstat`** | `procps` | `r` (runnable), `b` (blocked I/O), `si`/`so` (**swap-in / swap-out**: se ≠ 0 costante → memory thrashing!), `us`/`sy`/`id`/`wa` (CPU %) | `vmstat 2 10` (ogni 2 sec, 10 campioni) |
| **`iostat`** | `sysstat` | `%iowait`, `r/s`, `w/s`, `rkB/s`, `wkB/s`, `await` (latenza media I/O ms), **`%util`** (saturazione disco) | `iostat -xz 2 5` |
| **`mpstat`** | `sysstat` | Statistiche CPU **per singolo core** (identifica processi single-thread che saturano 1 core) | `mpstat -P ALL 2` |
| **`sar`** | `sysstat` | Storico e real-time di CPU (`-u`), RAM (`-r`), Swap (`-W`), I/O (`-b`/`-d`), Rete (`-n DEV`), Load (`-q`). Legge `/var/log/sysstat/saXX` (o `/var/log/sa/saXX`) | `sar -u -f /var/log/sa/sa15` |
| **`iotop`** | `iotop` | Mostra l'I/O disco in tempo reale **per singolo processo/PID** | `iotop -oPa` |
| **`free`** | `procps` | RAM totale, usata, `buff/cache`, **`available`** (memoria realmente disponibile senza swappare) | `free -h` |
| **`lsof` / `fuser`** | `lsof`/`psmisc` | File aperti, socket, processi che bloccano un mountpoint | `lsof +D /mnt/data`, `fuser -km /mnt/data` |
| **`pstree`** | `psmisc` | Albero gerarchico dei processi | `pstree -p` |

### 1.2 Monitoraggio Storico e Previsione (Topic 200.2)
Per prevedere la crescita delle risorse (*Capacity Planning*) servono serie temporali storiche e grafici di trend:
- **`collectd`**: demone leggero scritto in C che raccoglie metriche di sistema (CPU, RAM, disco, rete, Apache, ecc.) tramite plugin (`/etc/collectd/collectd.conf`) e le scrive su **RRDtool**, Graphite o InfluxDB.
- **`RRDtool`** (*Round Robin Database*): database a dimensione fissa circolare (i dati vecchi vengono consolidati con funzioni `AVERAGE`, `MIN`, `MAX`) e generatore di grafici PNG usato da **Cacti**, **Munin**, **Nagios/PNP4Nagios**, **MRTG**.
- **Icinga / Nagios / Zabbix / Prometheus**: piattaforme di monitoring e alerting enterprise.

---

## 2. Il Kernel Linux: Compilazione, Moduli e `udev` (Topic 201 — Peso 9)

### 2.1 Componenti del Kernel e Gerarchia Sorgenti
- **`vmlinuz`** (o `bzImage` su x86): immagine compressa del kernel (`/boot/vmlinuz-<version>`).
- **`System.map-<version>`**: tabella dei simboli del kernel (mappa nomi funzioni ↔ indirizzi memoria, usata per debugging/oops).
- **`config-<version>`**: copia del file `.config` usato per compilare il kernel corrente (disponibile spesso anche in `/proc/config.gz`).
- **`initramfs` / `initrd`**: immagine compressa `cpio` montata in RAM prima di `/` reale.
- I sorgenti del kernel vengono estratti convenzionalmente in **`/usr/src/linux-<version>/`** (spesso con symlink `/usr/src/linux`).

### 2.2 Procedura Completa di Compilazione del Kernel Linux (Topic 201.2)

```mermaid
flowchart LR
    A["Download & Estrazione sorgenti (/usr/src/linux)"] --> B["Pulizia opzionale (make clean / make mrproper)"]
    B --> C["Configurazione .config (make oldconfig / menuconfig / xconfig)"]
    C --> D["Compilazione Kernel e Moduli (make -j$(nproc) bzImage modules)"]
    D --> E["Installazione Moduli (make modules_install -> /lib/modules/VER)"]
    E --> F["Installazione Kernel (make install -> /boot/vmlinuz-VER)"]
    F --> G["Creazione initramfs (mkinitramfs / dracut) + update-grub"]
```

#### Target `make` critici all'esame LPIC-2
| Target `make` | Effetto |
| :--- | :--- |
| `make clean` | Rimuove file oggetto `.o` e binari compilati, ma **mantiene `.config`** |
| `make mrproper` | Pulizia profonda: rimuove anche **`.config`** e file generati |
| `make distclean` | Come `mrproper` + rimuove patch e file di backup dell'editor |
| `make oldconfig` | Parte da un `.config` esistente e chiede solo le **nuove opzioni** introdotte |
| `make olddefconfig` | Come `oldconfig` ma accetta i default senza chiedere |
| `make menuconfig` | Interfaccia TUI `ncurses` per selezionare opzioni (`*` = built-in, `M` = modulo `.ko`, vuoto = escluso) |
| `make xconfig` / `gconfig` | Interfacce grafiche Qt / GTK |
| `make localmodconfig` | Genera `.config` abilitando solo i moduli attualmente caricati (`lsmod`) |
| `make bzImage` | Compila l'immagine compressa del kernel (`arch/x86/boot/bzImage`) |
| `make modules` | Compila tutti i moduli selezionati con `M` |
| `make modules_install` | Installa i moduli in `/lib/modules/<versione>/` ed esegue `depmod` |
| `make install` | Copia `vmlinuz`, `System.map` e `.config` in `/boot` |
| `make deb-pkg` / `make rpm-pkg` | Compila e impacchetta direttamente in `.deb` o `.rpm` |

- **Patching del kernel**: applicare una patch dalla root dei sorgenti con **`patch -p1 < ../patch-6.x.y`** (opzione `--dry-run` per simulare senza modificare; `-R` per revertire).
- **Generazione `initramfs`**:
  - Debian/Ubuntu: `mkinitramfs -o /boot/initrd.img-6.x.y 6.x.y` oppure `update-initramfs -c -k 6.x.y` (`-u` per aggiornare).
  - RHEL/Fedora/SUSE: `dracut /boot/initramfs-6.x.y.img 6.x.y` (o `mkinitrd` su sistemi legacy).
- **DKMS** (*Dynamic Kernel Module Support*): ricompila automaticamente moduli out-of-tree (es. driver NVIDIA, ZFS, VirtualBox) a ogni aggiornamento del kernel (`dkms status`, `dkms build`, `dkms install`).

### 2.3 Gestione Runtime (`sysctl`) e Regole `udev` (Topic 201.3)

#### `sysctl`
Modifica i parametri del kernel esposti in `/proc/sys/`.
```bash
sysctl -a                                   # Mostra tutti i parametri
sysctl -w net.ipv4.ip_forward=1             # Modifica temporanea (runtime)
sysctl -p /etc/sysctl.d/99-router.conf      # Applica configurazione persistente
```

#### Regole `udev` (`/etc/udev/rules.d/*.rules`)
Le regole di sistema risiedono in `/usr/lib/udev/rules.d/` (o `/lib/udev/rules.d/`); quelle dell'amministratore in **`/etc/udev/rules.d/`** (priorità superiore, ordinate alfabeticamente per numero es. `99-custom-usb.rules`).
- **Operatori di confronto (match)**: `==` (uguale), `!=` (diverso).
- **Operatori di assegnazione (azione)**: `=` (assegna), `+=` (aggiunge a una lista, es. `SYMLINK+=`), `:=` (assegna e impedisce sovrascritture successive).
- **Chiavi comuni**: `ACTION` (`add`, `remove`, `change`), `SUBSYSTEM` (`block`, `net`, `usb`), `KERNEL`, `ATTR{...}` (attributo del dispositivo corrente), `ATTRS{...}` (attributo di qualsiasi dispositivo padre nella gerarchia `/sys`), `ENV{...}`, `SYMLINK+=`, `OWNER=`, `GROUP=`, `MODE=`, `RUN+=`.

```udev
# /etc/udev/rules.d/99-backup-disk.rules
# Crea un symlink persistente /dev/backup_drive per uno specifico disco USB
ACTION=="add", SUBSYSTEM=="block", ATTRS{idVendor}=="0781", ATTRS{idProduct}=="5581", \
  ATTRS{serial}=="4C5300012345", SYMLINK+="backup_drive", GROUP="backup", MODE="0660"
```

```bash
# Comandi di ispezione e reload udev (FONDAMENTALI ALL'ESAME)
udevadm info -a -n /dev/sdb1            # Mostra tutti gli attributi /sys risalendo i padri
udevadm monitor --udev --property       # Osserva eventi udev in tempo reale
udevadm control --reload-rules          # Ricarica i file .rules senza riavviare
udevadm trigger --action=add /dev/sdb1  # Riapplica le regole al dispositivo
udevadm test /sys/block/sdb/sdb1        # Simula l'applicazione delle regole
```

---

## 3. System Startup Avanzato, Recovery e Bootloader Alternativi (Topic 202 — Peso 9)

### 3.1 Customizing SysVinit & `systemd` Recovery
- **SysVinit**: `/etc/init.d/mioservizio` con commenti **LSB header** (`### BEGIN INIT INFO` ... `Default-Start: 2 3 4 5` ... `### END INIT INFO`), gestito da `update-rc.d` (Debian) o `chkconfig` (RHEL).
- **System Recovery (chroot da Live ISO)**:
  Quando il sistema non avvia (GRUB rotto, `initramfs` corrotto, `/etc/fstab` errato):
  ```bash
  mount /dev/sda2 /mnt
  mount /dev/sda1 /mnt/boot
  mount --bind /dev /mnt/dev
  mount --bind /proc /mnt/proc
  mount --bind /sys /mnt/sys
  chroot /mnt /bin/bash
  # Ora siamo dentro il sistema danneggiato: possiamo rigenerare initramfs e GRUB!
  grub-install /dev/sda && update-grub
  ```
- **GRUB2 Rescue Shell (`grub rescue>`)**:
  ```text
  ls
  set prefix=(hd0,gpt2)/boot/grub
  set root=(hd0,gpt2)
  insmod normal
  normal
  ```

### 3.2 Bootloader Alternativi e Avvio di Rete PXE (Topic 202.3)
- **GRUB Legacy (0.97)**: configurazione in `/boot/grub/menu.lst` o `/boot/grub/grub.conf`. Attenzione alla numerazione delle partizioni: GRUB Legacy parte da **0** (`(hd0,0)` = `/dev/sda1`), mentre GRUB2 parte da **1** (`(hd0,1)` o `(hd0,gpt1)` = `/dev/sda1`).
- **Famiglia SYSLINUX**: `syslinux` (FAT), **`extlinux`** (ext2/3/4/btrfs), **`isolinux`** (CD/DVD ISO9660), **`pxelinux`** (boot di rete PXE). File di configurazione: `pxelinux.cfg/default`.
- **PXE (*Preboot Execution Environment*)**:
  1. Il client NIC invia broadcast **DHCP** (UDP 67/68).
  2. Il server DHCP risponde con IP, `next-server` (IP del server TFTP) e `filename "pxelinux.0"` (o `grubx64.efi` su UEFI).
  3. Il client scarica il bootloader, il kernel e l'`initramfs` via **TFTP** (UDP **69**).

---

## 4. Filesystem Avanzati, `autofs` e SMART (Topic 203 — Peso 9)

### 4.1 Confronto Filesystem Enterprise: `ext4`, `XFS`, `Btrfs`

| Caratteristica | `ext4` | `XFS` | `Btrfs` |
| :--- | :--- | :--- | :--- |
| **Architettura** | Extent-based, journaling | B+ tree, journaling metadati, altissime prestazioni I/O parallelo | **Copy-on-Write (CoW)** B-tree, checksum dati/metadati |
| **Ridimensionamento** | Grow online (`resize2fs`); **Shrink solo offline** | Grow online (`xfs_growfs /mountpoint`); **NON supporta shrink!** | Grow e shrink online (`btrfs filesystem resize`) |
| **Riparazione / Verifica** | `e2fsck` (offline) | `xfs_repair` (offline) | `btrfs scrub` (online), `btrfs check` |
| **Backup / Metadati** | `tune2fs`, `dumpe2fs`, `debugfs` | `xfs_admin`, `xfs_info`, `xfs_metadump`, `xfs_dump`/`xfs_restore` | Subvolume (`btrfs subvolume create`), Snapshot istantanei, RAID nativo |
| **Swap** | File/partizione swap standard | File/partizione swap standard | Swapfile solo con `chattr +C` (NoCoW) |

#### Gestione ISO e Swapfile
```bash
# Creare un'immagine ISO 9660 (con estensioni Rock Ridge -R e Joliet -J)
mkisofs -o backup.iso -R -J /srv/files/      # oppure genisoimage
mount -o loop backup.iso /mnt/iso

# Creare un file di swap da 2 GiB
dd if=/dev/zero of=/swapfile bs=1M count=2048
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
```

### 4.2 `autofs` (Automount on-demand)
Monta automaticamente filesystem locali o remoti (NFS/SMB) **solo al momento dell'accesso** e li smonta dopo un timeout di inattività.
- File master: **`/etc/auto.master`**
  ```text
  # <directory_base>  <file_mappa>        <opzioni>
  /mnt/nfs            /etc/auto.nfs       --timeout=60
  /-                  /etc/auto.direct    --timeout=120   # Mappa diretta (path assoluti)
  ```
- File mappa indiretta: **`/etc/auto.nfs`**
  ```text
  # <chiave>   <opzioni_mount>                      <sorgente>
  progetti     -fstype=nfs4,rw,soft,intr            192.168.1.20:/srv/progetti
  *            -fstype=nfs4,rw                      192.168.1.20:/home/&   # Wildcard dinamico
  ```

### 4.3 Monitoraggio Salute Dischi con SMART (`smartmontools`)
```bash
smartctl -i /dev/sda          # Informazioni disco e supporto SMART
smartctl -H /dev/sda          # Stato di salute sintetico (PASSED / FAILED)
smartctl -A /dev/sda          # Attributi SMART (Reallocated_Sector_Ct, Current_Pending_Sector)
smartctl -t short /dev/sda    # Avvia self-test breve (-t long per test esteso)
```
Demone di monitoraggio continuo: `smartd` (`/etc/smartd.conf`).

---

## 5. Storage Avanzato: RAID (`mdadm`), LVM, iSCSI, NVMe e Tuning (Topic 204 — Peso 9)

### 5.1 RAID Software con `mdadm`

| Livello RAID | Min. Dischi | Ridondanza (Guasti tollerati) | Capacità Utile ($N$ dischi di taglia $S$) | Caratteristiche |
| :---: | :---: | :---: | :---: | :--- |
| **RAID 0** | 2 | 0 (nessuna!) | $N \times S$ | Striping puro, massime prestazioni, zero fault tolerance |
| **RAID 1** | 2 | $N - 1$ | $1 \times S$ | Mirroring, lettura veloce, sicurezza massima |
| **RAID 5** | 3 | 1 | $(N - 1) \times S$ | Striping con parità distribuita |
| **RAID 6** | 4 | 2 | $(N - 2) \times S$ | Doppia parità distribuita |
| **RAID 10** | 4 | 1 per coppia mirror | $(N / 2) \times S$ | Stripe di mirror: ottime prestazioni e alta affidabilità |

```bash
# Creare un RAID 5 con 3 dischi + 1 hot spare
mdadm --create /dev/md0 --level=5 --raid-devices=3 /dev/sdb1 /dev/sdc1 /dev/sdd1 --spare-devices=1 /dev/sde1

# Verificare stato array (file del kernel e comando mdadm)
cat /proc/mdstat
mdadm --detail /dev/md0

# Salvare la configurazione persistente
mdadm --detail --scan >> /etc/mdadm/mdadm.conf    # (o /etc/mdadm.conf su RHEL)

# Simulare guasto, rimuovere e sostituire un disco
mdadm --manage /dev/md0 --fail /dev/sdc1
mdadm --manage /dev/md0 --remove /dev/sdc1
mdadm --manage /dev/md0 --add /dev/sdf1
```

### 5.2 Logical Volume Manager (LVM2)

Architettura a 3 strati: **Physical Volumes (PV)** → **Volume Groups (VG)** → **Logical Volumes (LV)**.

```bash
# 1. Inizializzare Physical Volumes
pvcreate /dev/sdb1 /dev/sdc1
pvs / pvdisplay

# 2. Creare Volume Group
vgcreate vg_data /dev/sdb1 /dev/sdc1
vgs / vgdisplay

# 3. Creare Logical Volume (10 GiB oppure 100% dello spazio libero)
lvcreate -L 10G -n lv_app vg_data
lvcreate -l 100%FREE -n lv_logs vg_data

# 4. Estendere LV E filesystem IN UN SOLO COMANDO (-r / --resizefs!)
lvextend -r -L +5G /dev/vg_data/lv_app

# 5. Creare uno Snapshot LVM (CoW per backup coerenti)
lvcreate -L 2G -s -n snap_app /dev/vg_data/lv_app

# 6. Migrare i dati da un disco in guasto prima di rimuoverlo dal VG
pvmove /dev/sdb1
vgreduce vg_data /dev/sdb1

# 7. Ripristinare uno snapshot LVM (merge) o rimuoverlo
lvconvert --merge /dev/vg_data/snap_app    # Al prossimo mount/attivazione sovrascrive l'originale!
lvremove /dev/vg_data/snap_app
```

#### Ispezione `initramfs` e Parametri `sysctl` Critici per Performance/Storage
Per ispezionare o estrarre manualmente un `initramfs` durante il troubleshooting del boot (Topic 201/202):
```bash
# Elencare il contenuto dell'initramfs senza estrarlo
lsinitramfs /boot/initrd.img-$(uname -r) | grep -E 'mdadm|lvm|nvme'   # Debian/Ubuntu
lsinitrd /boot/initramfs-$(uname -r).img | grep -E 'mdadm|lvm|nvme'   # RHEL/Fedora

# Parametri sysctl chiave per memoria, swap e storage (Topic 200/201.3)
sysctl -w vm.swappiness=10              # Riduce propensione allo swap (0-100, default 60)
sysctl -w vm.dirty_ratio=15             # % max RAM sporca prima di bloccare I/O sincrono
sysctl -w vm.dirty_background_ratio=5   # % RAM sporca che attiva il flush asincrono pdflush/kworker
sysctl -w fs.file-max=2097152           # Numero massimo globale di file descriptor aperti
```

### 5.3 Tuning Dischi, iSCSI e NVMe (Topic 204.2)
- **`hdparm`** (dischi SATA/PATA): `hdparm -I /dev/sda` (info dettagliate), `hdparm -tT /dev/sda` (benchmark lettura cache e disco), `hdparm -W 1 /dev/sda` (write cache).
- **`sdparm`** (dischi SCSI/SAS/SATA via layer SCSI): `sdparm -a /dev/sda`.
- **I/O Scheduler**: configurabile per dispositivo in `/sys/block/<dev>/queue/scheduler` (es. `none` per NVMe/VM, `mq-deadline` per database/HDD, `bfq` per desktop).
- **NVMe**: namespace `/dev/nvme0n1`, partizioni `/dev/nvme0n1p1`. Tool: `nvme list`, `nvme smart-log /dev/nvme0`.
- **iSCSI** (SCSI su TCP/IP, porta **TCP 3260**):
  - **Target** (server storage, configurato con `targetcli`) vs **Initiator** (client, `open-iscsi`, configurazione `/etc/iscsi/iscsid.conf` e nome IQN in `/etc/iscsi/initiatorname.iscsi`).
  - Discovery e login da initiator:
    ```bash
    iscsiadm -m discovery -t sendtargets -p 192.168.1.50
    iscsiadm -m node --login
    iscsiadm -m session -P 3
    ```

### 5.4 Compilazione da Sorgenti e Backup (Topic 206.1 & 206.2)
- **Compilazione standard Autotools**:
  ```bash
  ./configure --prefix=/usr/local/myapp
  make -j$(nproc)
  make install
  ```
- **Strategie di Backup**:
  - *Full*: copia tutto (ripristino veloce, backup lento/pesante).
  - *Differenziale*: copia tutto ciò che è cambiato dall'ultimo **Full** (ripristino = Full + ultimo Differenziale).
  - *Incrementale*: copia solo ciò che è cambiato dall'ultimo backup (Full o Incrementale; ripristino = Full + **tutti** gli incrementali in sequenza).
- **`rsync`** (sincronizzazione delta-transfer efficiente):
  ```bash
  rsync -avz --delete -e ssh /srv/data/ backup@192.168.1.90:/backups/data/
  # Attenzione allo slash finale '/': '/srv/data/' copia il CONTENUTO, '/srv/data' copia la DIRECTORY!
  ```
- Backup su nastro magnetico (`mt -f /dev/nst0 status`, `/dev/st0` riavvolge automaticamente, `/dev/nst0` **non** riavvolge) e backup enterprise (`Amanda`, `Bacula`, `BorgBackup`).

---

## 6. Trappole d'Esame LPI (201-450 — Parte 1)

1. **`make clean` vs `make mrproper`**: `make mrproper` **cancella `.config`**! Se vuoi preservare la tua configurazione del kernel usa `make clean`.
2. **XFS non si può ridurre (shrink)**: `xfs_growfs` espande un filesystem XFS montato (passando il **mountpoint**, NON il device `/dev/...`!), ma per ridurre XFS l'unica strada è backup → ricreazione → restore.
3. **`ATTR{}` vs `ATTRS{}` nelle regole `udev`**: `ATTR{}` verifica solo l'attributo del dispositivo esatto; `ATTRS{}` risale i dispositivi genitori nell'albero `/sys` (es. `idVendor`/`idProduct` USB stanno sul device padre, non sulla partizione `sdb1`!). Non si possono mescolare `ATTRS{}` appartenenti a due dispositivi genitori diversi nella stessa regola.
4. **Numerazione GRUB Legacy vs GRUB2**: in GRUB Legacy `/dev/sda1` è `(hd0,0)`; in GRUB2 è `(hd0,1)` (o `(hd0,msdos1)` / `(hd0,gpt1)`).
5. **`vmstat` prima riga**: la **prima riga** dell'output di `vmstat 2 5` rappresenta sempre la **media dall'ultimo boot**, NON l'intervallo corrente di 2 secondi! Per l'analisi real-time guardare dalla seconda riga in poi.
6. **`lvextend` senza `-r`**: estendere il Logical Volume con `lvextend -L +5G` non espande automaticamente il filesystem interno; occorre aggiungere `-r` (`--resizefs`) oppure eseguire poi `resize2fs` / `xfs_growfs`.
7. **Slash finale in `rsync`**: `rsync -a /src/ /dst/` copia i file *dentro* `/dst/`; `rsync -a /src /dst/` crea `/dst/src/`.
8. **Device `/dev/st0` vs `/dev/nst0`**: con più archivi su uno stesso nastro usare sempre `/dev/nst0` (*non-rewinding*) altrimenti ogni `tar` sovrascrive il precedente.
