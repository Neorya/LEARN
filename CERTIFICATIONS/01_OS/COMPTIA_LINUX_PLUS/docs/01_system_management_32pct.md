# Dominio 1.0 — System Management (32% dell'Esame XK0-005)

Il Dominio 1.0 è il pilastro più pesante dell'esame CompTIA Linux+ XK0-005 (**32%** del punteggio). Verifica la padronanza completa del ciclo di vita di un sistema Linux: dall'avvio hardware/firmware fino alla gestione dello storage avanzato, dei moduli del kernel, dello stack di rete su più distribuzioni, dei gestori di pacchetti, di `systemd` e delle strategie di backup.

---

## 1.1 Fondamenti Linux e Filesystem Hierarchy Standard (FHS)

Su Linux **"tutto è un file"** (o meglio, quasi tutto è esposto tramite un file descriptor nel Virtual File System — VFS): file regolari (`-`), directory (`d`), link simbolici (`l`), device a caratteri (`c`, es. `/dev/tty`, `/dev/null`), device a blocchi (`b`, es. `/dev/sda`, `/dev/nvme0n1`), named pipe/FIFO (`p`) e Unix domain socket (`s`).

### Filesystem Hierarchy Standard (FHS 3.0)

| Directory | Ruolo e Contenuto Critico | Note d'Esame / Architettura |
| :--- | :--- | :--- |
| `/` | Root filesystem; radice unica dell'albero | Deve contenere i file essenziali per montare gli altri filesystem |
| `/boot` | Kernel (`vmlinuz-*`), `initramfs`/`initrd`, configurazione GRUB2 (`/boot/grub2` o `/boot/grub`) | Spesso partizione separata (non cifrata con LUKS) + `/boot/efi` (FAT32) per UEFI |
| `/etc` | File di configurazione statici host-specific | Non contiene binari eseguibili. Es: `/etc/fstab`, `/etc/passwd`, `/etc/hosts` |
| `/var` | Dati variabili persistenti: log (`/var/log`), spool (`/var/spool`), database, cache (`/var/cache`) | In produzione spesso su LV separato per evitare che log fuori controllo saturino `/` |
| `/usr` | Risorse condivisibili e read-only: `/usr/bin`, `/usr/sbin`, `/usr/lib`, `/usr/share`, `/usr/local` | Nelle distro moderne (`UsrMerge`), `/bin`, `/sbin`, `/lib`, `/lib64` sono symlink verso `/usr/*` |
| `/opt` | Pacchetti applicativi di terze parti auto-contenuti | Software non gestito dal package manager standard di sistema |
| `/run` | Dati volatili di runtime in `tmpfs` (PID file, socket, lock) dall'ultimo boot | Sostituisce il vecchio `/var/run` (che oggi è un symlink a `/run`) |
| `/tmp` | File temporanei accessibili a tutti (permessi `1777` con **sticky bit**) | Spesso montato in `tmpfs` o ripulito al reboot / da `systemd-tmpfiles` |
| `/proc` | **Pseudo-filesystem** (in RAM, `procfs`) esposto dal kernel | Informazioni su processi (`/proc/<PID>/`), CPU (`/proc/cpuinfo`), memoria (`/proc/meminfo`), tuning kernel (`/proc/sys/`) |
| `/sys` | **Pseudo-filesystem** (`sysfs`) per oggetti del kernel, bus, driver e dispositivi hardware | Usato da `udev` per popolare `/dev` dinamicamente |
| `/dev` | File di dispositivo gestiti dinamicamente da `devtmpfs` + `systemd-udevd` | `/dev/sda`, `/dev/nvme0n1p1`, `/dev/mapper/*`, `/dev/null`, `/dev/urandom` |
| `/mnt` & `/media` | Mount point temporanei (`/mnt` manuale admin; `/media` mount automatico rimovibili) | Convenzione FHS: mai lasciare mount permanenti critici dentro `/media` |
| `/srv` | Dati serviti da servizi di sistema (es. web root, FTP) | Alternativa FHS-compliant a `/var/www` |

---

## 1.2 Processo di Avvio (Boot Process): BIOS/UEFI, GRUB2, Initramfs e Systemd

Comprendere la sequenza esatta del boot è fondamentale sia per il Dominio 1.0 che per il Troubleshooting (Dominio 4.0).

```mermaid
flowchart TD
    A["1. Power-On & Firmware (BIOS/POST oppure UEFI)"] --> B["2. Bootloader Stage"]
    B -->|"Legacy BIOS"| B1["MBR primi 446 byte -> core.img -> GRUB2"]
    B -->|"UEFI"| B2["ESP FAT32 (/boot/efi/EFI/<distro>/grubx64.efi)"]
    B1 --> C["3. GRUB2 carica vmlinuz (Kernel) + initramfs"]
    B2 --> C
    C --> D["4. Kernel si decomprime in RAM e monta initramfs come root temporanea"]
    D --> E["5. initramfs carica driver storage/LVM/LUKS/RAID e monta root reale (/)"]
    E --> F["6. switch_root -> Avvio PID 1 (/sbin/init -> /usr/lib/systemd/systemd)"]
    F --> G["7. Systemd raggiunge default.target (multi-user.target o graphical.target)"]
```

### Differenze Architetturali: Legacy BIOS vs UEFI
- **Legacy BIOS + MBR**: Il firmware esegue il POST, legge i primi 512 byte del disco (MBR: 446 byte bootloader, 64 byte partition table per max 4 partizioni primarie, 2 byte signature `0x55AA`). Limite disco: **2 TiB**.
- **UEFI + GPT**: Il firmware legge la **EFI System Partition (ESP)** formattata in FAT32 e montata su `/boot/efi`, eseguendo direttamente binari `.efi` (es. `shimx64.efi` per Secure Boot -> `grubx64.efi`). Supporta dischi > 2 TiB (fino a 8 ZiB), fino a 128 partizioni standard senza partizioni estese, e copia di backup della tabella GPT in fondo al disco. Gestione voci UEFI da Linux: `efibootmgr -v`.

### Configurazione di GRUB2
Non si modifica MAI direttamente `grub.cfg`. Si edita `/etc/default/grub` e si rigenera la configurazione:

```ini
# /etc/default/grub (esempio)
GRUB_TIMEOUT=5
GRUB_DISTRIBUTOR="$(sed 's, release .*$,,g' /etc/system-release)"
GRUB_DEFAULT=saved
GRUB_DISABLE_SUBMENU=true
GRUB_TERMINAL_OUTPUT="console"
GRUB_CMDLINE_LINUX="crashkernel=1G-4G:192M resume=/dev/mapper/rl-swap rd.lvm.lv=rl/root quiet rhgb"
```

Comandi di rigenerazione (differenza chiave tra distro!):
- **Debian / Ubuntu**: `update-grub` (wrapper di `grub-mkconfig -o /boot/grub/grub.cfg`)
- **RHEL 8/9 / Rocky / Fedora**:
  - Su RHEL 9+ (unified GRUB): `grub2-mkconfig -o /boot/grub2/grub.cfg` (o con `--update-bls-cmdline` se si modificano parametri kernel BLS)
  - Su RHEL 8 UEFI legacy: `grub2-mkconfig -o /boot/efi/EFI/redhat/grub.cfg`
- Gestione kernel di default con **BLS (Boot Loader Specification)** su RHEL: `grubby --default-kernel`, `grubby --info=ALL`, `grubby --set-default=/boot/vmlinuz-...`.

### Initramfs (`dracut` vs `update-initramfs`)
L'`initramfs` (Initial RAM Filesystem) è un archivio `cpio` compresso contenente un micro-filesystem con i moduli kernel indispensabili per accedere al filesystem root reale (driver NVMe, RAID `mdadm`, LVM, `dm-crypt`/LUKS, NFS).
- **RHEL / Fedora / SUSE**: `dracut -f /boot/initramfs-$(uname -r).img $(uname -r)` (ispezione contenuto: `lsinitrd`).
- **Debian / Ubuntu**: `update-initramfs -u -k all` (ispezione: `lsinitramfs`).

### Parametri Kernel a Runtime (GRUB2 Recovery)
Premendo `e` al menu GRUB2 è possibile aggiungere parametri alla riga `linux`:
- `systemd.unit=rescue.target`: modalità single-user con filesystem montati (richiede password root).
- `systemd.unit=emergency.target`: shell minimale con `/` in read-only, nessun servizio avviato.
- `rd.break` (su RHEL): interrompe l'esecuzione dentro l'initramfs prima dello `switch_root`, montando la root reale su `/sysroot` in read-only (usato per reset password root con `mount -o remount,rw /sysroot`, `chroot /sysroot`, `passwd`, `touch /.autorelabel`).
- `init=/bin/bash` (classico Debian/Ubuntu): avvia direttamente bash come PID 1.

---

## 1.3 Gestione File, Directory, Link, Ricerca e Archivi

### Inode, Hard Link e Soft (Symbolic) Link
Ogni file su un filesystem POSIX (ext4, XFS) è descritto da un **inode** (struttura dati contenente metadati: UID, GID, permessi, timestamp `atime`/`mtime`/`ctime`, dimensione, link count, puntatori ai blocchi dati — **MA NON il nome del file**, che risiede nella directory entry).

| Caratteristica | Hard Link (`ln src dst`) | Symbolic / Soft Link (`ln -s src dst`) |
| :--- | :--- | :--- |
| **Inode Number (`ls -i`)** | Identico al file originale | Nuovo inode dedicato (tipo `l`) |
| **Cross-Filesystem** | **NO** (solo sullo stesso filesystem) | **SÌ** (può puntare a qualsiasi percorso) |
| **Collegamento a Directory** | **NO** (vietato per evitare cicli nel grafo) | **SÌ** |
| **Cancellazione del file originale** | I dati restano accessibili finché `link count > 0` e nessun processo tiene aperto il FD | Il link diventa **dangling / broken** |

### Strumenti di Ricerca e Confronto
- `find`: ricerca live sul filesystem:
  ```bash
  # Trova file > 100M modificati negli ultimi 7 giorni in /var/log e comprimi
  find /var/log -type f -size +100M -mtime -7 -exec gzip {} +
  # Trova file con bit SUID impostato
  find / -perm -4000 -type f 2>/dev/null
  # Trova file senza proprietario valido (utenti rimossi)
  find / -nouser -o -nogroup 2>/dev/null
  ```
- `locate` / `plocate`: ricerca istantanea su database indicizzato (`/var/lib/mlocate` o `/var/lib/plocate`), aggiornato da `updatedb`.
- `which` / `type` / `whereis`: localizzano binari nel `$PATH`, alias, builtin e pagine man.

### Archiviazione, Compressione e Backup (`tar`, `rsync`, `dd`, `cpio`)
- **`tar`**: archivia preservando permessi, ownership e (con flag) ACL/SELinux.
  - Flag compressione: `-z` (`gzip`, veloce), `-j` (`bzip2`, migliore ratio, lento), `-J` (`xz`, altissimo ratio), `--zstd` (`zstd`, moderno: velocissimo + ottimo ratio).
  - Esempio completo preservando ACL e xattr/SELinux:
    ```bash
    tar --acls --xattrs --selinux -czpf /backup/etc_$(date +%F).tar.gz /etc
    # Estrazione in una directory specifica senza sporcare cwd
    tar -xzpf /backup/etc_2026-11-30.tar.gz -C /tmp/restore/
    # Listare contenuto senza estrarre
    tar -tzvf /backup/etc_2026-11-30.tar.gz
    ```
- **`rsync`**: sincronizzazione differenziale (delta-transfer) locale o su SSH.
  ```bash
  # -a (archive = -rlptgoD), -v (verbose), -z (compress), -H (hard links), -A (ACLs), -X (xattrs)
  # ATTENZIONE allo slash finale sulla sorgente!
  # /src/ copia il CONTENUTO di src in /dst; /src copia la DIRECTORY src dentro /dst/src
  rsync -avzHAX --delete -e "ssh -p 2222" /var/www/ backup@10.0.0.50:/srv/backups/www/
  ```
- **`dd`**: copia raw a livello di blocchi (clonazione dischi, creazione immagini ISO/file di swap, backup MBR).
  ```bash
  # Backup dei primi 512 byte (MBR + partition table)
  dd if=/dev/sda of=/backup/sda_mbr.bin bs=512 count=1 status=progress
  # Creazione file da 2 GiB per swap
  dd if=/dev/zero of=/swapfile bs=1M count=2048 status=progress
  ```

---

## 1.4 Gestione Storage: Partizionamento, LVM, RAID, Filesystem, Multipath e Storage di Rete

### Partizionamento e Filesystem
- **Tool**: `fdisk` (MBR e GPT moderno), `gdisk` (specifico GPT), `parted` (scriptabile, MBR/GPT), `lsblk -f` (albero block devices + UUID + FSTYPE), `blkid` (UUID e LABEL), `partprobe` / `udevadm settle` (notifica al kernel la nuova tabella partizioni senza reboot).
- **Confronto Filesystem Linux**:

| Filesystem | Max Volume | Ridimensionamento Online | Caratteristiche Chiave |
| :--- | :--- | :--- | :--- |
| **ext4** | 1 EiB | Grow online (`resize2fs`), Shrink **solo offline** | Default Debian/Ubuntu; journaling robusto, inode allocati staticamente a `mkfs.ext4` |
| **XFS** | 8 EiB | Grow online (`xfs_growfs <mountpoint>`), **NO Shrink** | Default RHEL/Rocky; allocazione dinamica degli inode, eccellente per I/O parallelo e file enormi |
| **Btrfs** | 16 EiB | Grow & Shrink online (`btrfs filesystem resize`) | Copy-on-Write (CoW), snapshot nativi, subvolume, checksum dati/metadati, RAID integrato |
| **ZFS** | 256 ZiB | Gestione pool (`zpool`) | Volume manager + filesystem CoW (OpenZFS), deduplica, RAID-Z, snapshot |

### Logical Volume Manager (LVM2)
LVM disaccoppia i filesystem dai dischi fisici tramite tre livelli di astrazione:
1. **PV (Physical Volume)**: disco o partizione inizializzato con `pvcreate /dev/sdb /dev/sdc` (ispezione: `pvs`, `pvdisplay`).
2. **VG (Volume Group)**: pool aggregato di PV, diviso in *Physical Extents* (default 4 MiB): `vgcreate vg_data /dev/sdb /dev/sdc` (`vgs`, `vgdisplay`).
3. **LV (Logical Volume)**: volume virtuale presentato come `/dev/vg_data/lv_app` (o `/dev/mapper/vg_data-lv_app`): `lvcreate -L 20G -n lv_app vg_data` oppure `lvcreate -l 100%FREE -n lv_app vg_data`.

**Workflow critico d'esame — Espansione a caldo di un LV + Filesystem**:
```bash
# 1. Aggiungere un nuovo disco al VG
pvcreate /dev/sdd
vgextend vg_data /dev/sdd
# 2. Estendere il LV e ridimensionare automaticamente il filesystem (-r!)
lvextend -r -L +10G /dev/vg_data/lv_app
# Senza -r occorre eseguire manualmente: resize2fs /dev/vg_data/lv_app (ext4) oppure xfs_growfs /mnt/app (XFS)
```
**LVM Snapshot** (Copy-on-Write per backup consistenti):
```bash
lvcreate -L 2G -s -n lv_app_snap /dev/vg_data/lv_app
# Ripristino (merge): lvconvert --merge /dev/vg_data/lv_app_snap
```

### Software RAID (`mdadm`)
| Livello RAID | Min Dischi | Tolleranza Guasti | Capacità Utile | Prestazioni |
| :--- | :---: | :---: | :---: | :--- |
| **RAID 0** (Striping) | 2 | 0 dischi | $N \times S$ | Lettura/Scrittura massime, nessuna ridondanza |
| **RAID 1** (Mirroring) | 2 | $N-1$ dischi | $S$ | Lettura veloce, scrittura = 1 disco |
| **RAID 5** (Striping + Parità distribuita) | 3 | 1 disco | $(N-1) \times S$ | Buona lettura, penalità scrittura (calcolo parità) |
| **RAID 6** (Doppia parità) | 4 | 2 dischi | $(N-2) \times S$ | Alta affidabilità per dischi di grande taglio |
| **RAID 10** (1+0) | 4 | 1 per mirror | $(N/2) \times S$ | Miglior compromesso prestazioni/ridondanza (DB) |

Comandi `mdadm` essenziali:
```bash
# Creazione RAID 5 con 3 dischi + 1 hot spare
mdadm --create /dev/md0 --level=5 --raid-devices=3 /dev/sdb /dev/sdc /dev/sdd --spare-devices=1 /dev/sde
# Verifica stato e rebuild
cat /proc/mdstat
mdadm --detail /dev/md0
# Persistenza della configurazione
mdadm --detail --scan >> /etc/mdadm/mdadm.conf   # Debian/Ubuntu (/etc/mdadm.conf su RHEL)
# Simulazione guasto, rimozione e sostituzione disco
mdadm /dev/md0 --fail /dev/sdc --remove /dev/sdc
mdadm /dev/md0 --add /dev/sdf
```

### `/etc/fstab` e Mount Persistenti
Struttura a 6 colonne di `/etc/fstab`:
```text
# <device/UUID/LABEL>                        <mountpoint>  <fstype>  <options>                        <dump> <fsck_pass>
UUID=8f3a1c2d-4b5e-4c6d-9e7f-1a2b3c4d5e6f    /data         xfs       defaults,noatime,nofail          0      0
10.0.10.20:/exports/shared                   /mnt/nfs      nfs4      defaults,_netdev,nofail          0      0
//10.0.10.30/finance                         /mnt/smb      cifs      credentials=/etc/smb.cred,_netdev 0     0
```
- **Colonna 6 (`fsck_pass`)**: `1` per `/`, `2` per altri filesystem locali (ext4), `0` per disabilitare `fsck` al boot (swap, XFS, NFS, CIFS, pseudo-fs).
- **Opzioni salvavita d'esame**:
  - `_netdev`: attende l'inizializzazione della rete prima di tentare il mount (fondamentale per NFS/CIFS/iSCSI).
  - `nofail`: impedisce al sistema di cadere in `emergency.target` se il dispositivo è assente al boot.
  - `mount -a`: testa **sempre** `/etc/fstab` prima di riavviare! (Su systemd moderno eseguire prima `systemctl daemon-reload`).

### SAN, NAS, iSCSI, NFS, SMB e DM-Multipath
- **NAS (File-level)**:
  - **NFS (NFSv4 usa solo TCP porta 2049)**: lato server si configura `/etc/exports` (`/exports/shared 10.0.10.0/24(rw,sync,no_root_squash)`), si applica con `exportfs -rav`, si ispeziona dal client con `showmount -e <server>`.
  - **SMB/CIFS (TCP 445)**: pacchetto `cifs-utils`, credenziali in file con permessi `0600` (`username=...`, `password=...`).
- **SAN (Block-level)**: Fibre Channel o **iSCSI** (`iscsiadm -m discovery -t st -p <target_ip>`, `iscsiadm -m node --login`).
- **DM-Multipath**: quando una LUN SAN è raggiungibile da più HBA/path di rete, il kernel vede più dispositivi (`/dev/sdb`, `/dev/sdc`) per la stessa LUN. Il demone `multipathd` (configurato in `/etc/multipath.conf`) li aggrega in un unico device resiliente `/dev/mapper/mpatha` (verifica: `multipath -ll`).

---

## 1.5 Moduli del Kernel e Parametri `sysctl`

Il kernel Linux è **monolitico modulare**: driver e sottosistemi (`.ko` o `.ko.xz` in `/lib/modules/$(uname -r)/`) vengono caricati/scaricati dinamicamente senza riavviare.

| Comando | Funzione | Note Critiche |
| :--- | :--- | :--- |
| `lsmod` | Elenca i moduli caricati e le dipendenze | Legge `/proc/modules` |
| `modinfo <mod>` | Mostra descrizione, percorso, autore, parametri | Es. `modinfo bonding` |
| `modprobe <mod>` | Carica un modulo **risolvendo le dipendenze** | Preferito rispetto a `insmod`! `-r` per rimuovere |
| `insmod <path.ko>` | Carica un singolo file `.ko` senza dipendenze | Fallisce se mancano simboli dipendenti |
| `rmmod <mod>` | Rimuove un modulo se non in uso (`refcount=0`) | Non rimuove automaticamente le dipendenze |
| `depmod -a` | Rigenera il file delle dipendenze `modules.dep` | Necessario dopo installazione manuale moduli |

- **Caricamento persistente al boot**: creare `/etc/modules-load.d/<nome>.conf` con il nome del modulo.
- **Blacklist di un modulo** (es. disabilitare driver `nouveau` o `usb-storage`):
  ```text
  # /etc/modprobe.d/blacklist-usb.conf
  blacklist usb-storage
  install usb-storage /bin/true
  ```
  *(La riga `install ... /bin/true` è cruciale: `blacklist` da sola impedisce il caricamento via alias/udev, ma un altro modulo potrebbe ancora caricarlo come dipendenza; `install /bin/true` lo blocca del tutto).*

### Tuning del Kernel con `sysctl`
I parametri runtime del kernel sono esposti sotto `/proc/sys/` (es. `/proc/sys/net/ipv4/ip_forward` corrisponde a `net.ipv4.ip_forward`).
- Lettura: `sysctl -a` o `sysctl net.ipv4.ip_forward`.
- Modifica temporanea (volata al reboot): `sysctl -w net.ipv4.ip_forward=1`.
- Modifica persistente: creare un file `/etc/sysctl.d/99-routing.conf` contenente `net.ipv4.ip_forward = 1` e applicare subito con `sysctl --system` (o `sysctl -p /etc/sysctl.d/99-routing.conf`).

---

## 1.6 Gestione della Rete (NetworkManager, Netplan, systemd-networkd, Bonding, VLAN, DNS)

CompTIA Linux+ XK0-005 richiede la conoscenza dei **tre stack di rete** principali e dei comandi `iproute2` (che sostituiscono i deprecati `ifconfig`, `route`, `arp`, `netstat`).

### Comandi `iproute2` (Runtime, non persistenti)
```bash
ip addr show                      # (ip a) Interfacce e indirizzi IP
ip link set eth0 up               # Attiva interfaccia L2
ip addr add 192.168.10.5/24 dev eth0
ip route show                     # (ip r) Tabella di routing
ip route add 10.20.0.0/16 via 192.168.10.1 dev eth0
ip neigh show                     # Tabella ARP / NDP (sostituisce arp -n)
ss -tulnp                         # Socket TCP/UDP in ascolto con PID/processo (sostituisce netstat)
```

### 1. NetworkManager (`nmcli` — RHEL/Rocky/Fedora e desktop)
```bash
nmcli device status
nmcli connection show
# Creare connessione statica persistente (salvata in /etc/NetworkManager/system-connections/)
nmcli con add type ethernet con-name prod-eth0 ifname eth0 \
  ipv4.method manual ipv4.addresses 192.168.10.50/24 \
  ipv4.gateway 192.168.10.1 ipv4.dns "8.8.8.8 1.1.1.1"
nmcli con up prod-eth0
# Modificare un parametro e riapplicare
nmcli con mod prod-eth0 +ipv4.dns 9.9.9.9
nmcli con up prod-eth0
```

### 2. Netplan (Ubuntu Server 18.04+)
Netplan utilizza file YAML in `/etc/netplan/*.yaml` (permessi `0600`) e genera configurazioni per il renderer (`networkd` o `NetworkManager`):
```yaml
# /etc/netplan/01-netcfg.yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    ens192:
      dhcp4: false
      addresses:
        - 192.168.10.50/24
      routes:
        - to: default
          via: 192.168.10.1
      nameservers:
        addresses: [8.8.8.8, 1.1.1.1]
        search: [corp.local]
```
Applicazione sicura: `netplan try` (rollback automatico dopo 120s se si perde SSH) oppure `netplan apply`.

### 3. `systemd-networkd`
File `.network` in `/etc/systemd/network/10-static.network`:
```ini
[Match]
Name=ens192

[Network]
Address=192.168.10.50/24
Gateway=192.168.10.1
DNS=8.8.8.8
```
Attivazione: `systemctl enable --now systemd-networkd`.

### Bonding (NIC Teaming) e VLAN (802.1Q)
- **Modalità Bonding chiave**:
  - `mode=0` (`balance-rr`): round-robin, load balancing + fault tolerance (richiede supporto switch).
  - `mode=1` (`active-backup`): una NIC attiva, una standby (nessuna configurazione speciale sullo switch).
  - `mode=4` (`802.3ad` / LACP): aggregazione dinamica IEEE 802.3ad (richiede LACP sullo switch).
- Esempio creazione Bond LACP + VLAN 100 con `nmcli`:
  ```bash
  nmcli con add type bond con-name bond0 ifname bond0 bond.options "mode=802.3ad,miimon=100"
  nmcli con add type ethernet slave-type bond con-name bond0-p1 ifname ens192 master bond0
  nmcli con add type ethernet slave-type bond con-name bond0-p2 ifname ens224 master bond0
  nmcli con add type vlan con-name vlan100 ifname bond0.100 dev bond0 id 100 \
    ipv4.method manual ipv4.addresses 10.100.0.10/24
  ```

### Risoluzione DNS e Hostname
- Ordine di risoluzione controllato da `/etc/nsswitch.conf`: `hosts: files dns myhostname`.
- `/etc/hosts`: mapping statico locale.
- `/etc/resolv.conf`: server DNS (spesso symlink gestito da `systemd-resolved` -> `resolvectl status` o da NetworkManager).
- Hostname persistente: `hostnamectl set-hostname srv-web01.corp.local` (scrive `/etc/hostname`).
- Diagnostica DNS: `dig +short example.com MX`, `dig @8.8.8.8 example.com`, `host`, `nslookup`.

---

## 1.7 Gestione Pacchetti e Software

| Operazione | Debian/Ubuntu (`apt` / `dpkg`) | RHEL/Rocky/Fedora (`dnf` / `rpm`) | SUSE (`zypper`) |
| :--- | :--- | :--- | :--- |
| Aggiorna indice repo | `apt update` | `dnf check-update` / `dnf makecache` | `zypper refresh` |
| Installa pacchetto | `apt install nginx` | `dnf install nginx` | `zypper install nginx` |
| Rimuovi (con config) | `apt purge nginx` | `dnf remove nginx` | `zypper remove -u nginx` |
| Cerca pacchetto | `apt search nginx` | `dnf search nginx` | `zypper search nginx` |
| Quale pacchetto fornisce un file | `dpkg -S /usr/bin/dig` | `rpm -qf /usr/bin/dig` o `dnf provides */dig` | `rpm -qf /usr/bin/dig` |
| Elenca file del pacchetto | `dpkg -L nginx` | `rpm -ql nginx` | `rpm -ql nginx` |
| Installa file locale | `dpkg -i pkg.deb` (poi `apt -f install`) | `dnf localinstall pkg.rpm` o `rpm -ivh pkg.rpm` | `zypper in pkg.rpm` |
| Verifica integrità file | `debsums -c` | `rpm -Va` (o `rpm -V <pkg>`) | `rpm -V <pkg>` |
| Repository config | `/etc/apt/sources.list` e `/etc/apt/sources.list.d/` | `/etc/yum.repos.d/*.repo` | `/etc/zypp/repos.d/` |

### Formati Universali: Snap, Flatpak, AppImage
- **Snap** (Canonical): pacchetti containerizzati/isolati con dipendenze incluse, montati come loop filesystem SquashFS (`snap list`, `snap install`, `snap refresh`).
- **Flatpak**: sandbox desktop-oriented, runtime condivisi per ridurre duplicazione (`flatpak install`, `flatpak run`).
- **AppImage**: singolo file binario eseguibile portatile (`chmod +x app.AppImage && ./app.AppImage`), nessuna installazione di sistema richiesta.

---

## 1.8 Gestione Processi, Servizi Systemd e Pianificazione Task

### Processi, Segnali e Priorità
- Ispezione: `ps aux`, `ps -ef --forest`, `top`, `htop`, `pgrep -a nginx`.
- **Segnali fondamentali (`kill`, `pkill`, `killall`)**:
  - `1` (`SIGHUP`): ricarica la configurazione senza terminare il processo.
  - `2` (`SIGINT`): interruzione da tastiera (`Ctrl+C`).
  - `9` (`SIGKILL`): terminazione forzata dal kernel (non catturabile, non permette cleanup!).
  - `15` (`SIGTERM`): terminazione pulita (default di `kill <PID>`).
  - `18` (`SIGCONT`) / `19` (`SIGSTOP`): riprende / sospende un processo.
- **Nice Value**: va da **`-20`** (priorità più alta) a **`+19`** (priorità più bassa, default `0`).
  - Avvio: `nice -n 10 /usr/local/bin/backup.sh`.
  - Modifica a runtime: `renice -n -5 -p 1234` (valori negativi richiedono `root`).

### Architettura di `systemd`
`systemd` gestisce unità (`.service`, `.socket`, `.target`, `.timer`, `.mount`, `.path`) con priorità delle directory:
1. `/etc/systemd/system/` (priorità **massima** — override dell'amministratore)
2. `/run/systemd/system/` (unità generate a runtime)
3. `/usr/lib/systemd/system/` (priorità minima — unità installate dai pacchetti; **mai modificare qui!**)

Esempio completo di Custom Unit File (`/etc/systemd/system/myapp.service`):
```ini
[Unit]
Description=Custom Python Web API
Documentation=https://internal.corp/docs/myapp
After=network-online.target postgresql.service
Wants=network-online.target

[Service]
Type=simple
User=myapp
Group=myapp
WorkingDirectory=/opt/myapp
EnvironmentFile=/etc/myapp/env
ExecStart=/opt/myapp/venv/bin/gunicorn -b 127.0.0.1:8000 app:app
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=5s
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
```

Comandi `systemctl` essenziali:
- `systemctl daemon-reload`: obbligatorio dopo ogni modifica ai file unit.
- `systemctl edit myapp.service`: crea un drop-in override in `/etc/systemd/system/myapp.service.d/override.conf` senza sovrascrivere il file originale.
- `systemctl enable --now myapp.service`: abilita al boot (crea symlink in `multi-user.target.wants/`) e avvia subito.
- `systemctl mask myapp.service`: crea un symlink verso `/dev/null` impedendo **qualsiasi** avvio (anche manuale o come dipendenza), più forte di `disable`.
- `systemctl get-default` / `systemctl set-default multi-user.target`.

### Pianificazione Task: `cron`, `at` e `systemd.timer`
- **Cron** (`/etc/crontab`, `/etc/cron.d/`, `crontab -e`): 5 campi `MIN ORA DOM MON DOW comando`.
  - Es: `30 2 * * 1-5 /usr/local/bin/db_backup.sh` (alle 02:30 dal lunedì al venerdì).
  - Controllo accessi: `/etc/cron.allow` (se esiste, solo gli utenti elencati possono usare cron) e `/etc/cron.deny`.
- **`at`**: esecuzione singola una-tantum (`echo "/opt/script.sh" | at now + 2 hours`; `atq`, `atrm`).
- **`systemd.timer`**: alternativa moderna a cron; supporta log integrati in `journald`, `Persistent=true` (recupera esecuzioni perse a macchina spenta), dipendenze e `RandomizedDelaySec=` per evitare picchi simultanei. Elenco timer attivi: `systemctl list-timers --all`; verifica espressioni calendario: `systemd-analyze calendar "Mon..Fri 02:30:00"`.
  ```ini
  # /etc/systemd/system/db-backup.timer
  [Unit]
  Description=Backup giornaliero DB alle 02:30

  [Timer]
  OnCalendar=*-*-* 02:30:00
  RandomizedDelaySec=10m
  Persistent=true

  [Install]
  WantedBy=timers.target
  ```
- **Rimozione sicura di un PV LVM (`pvmove`) e Riduzione (`lvreduce`)**:
  ```bash
  # Migrare tutti gli extent da un disco da sostituire (/dev/sdb) verso altri PV del VG:
  pvmove /dev/sdb && vgreduce vg_data /dev/sdb && pvremove /dev/sdb
  # Ridurre un LV ext4 (MAI XFS!): -r esegue resize2fs PRIMA di lvreduce in sicurezza!
  umount /mnt/app && e2fsck -f /dev/vg_data/lv_app && lvreduce -r -L 10G /dev/vg_data/lv_app
  ```
- **Sincronizzazione Oraria (`chronyd` / `timedatectl`) e `udev`**:
  - `timedatectl status`, `timedatectl set-timezone Europe/Rome`, `chronyc sources -v`, `chronyc makestep` (essenziale per evitare `Clock skew too great` in Kerberos/AD).
  - Regole device persistenti in `/etc/udev/rules.d/*.rules`, applicate a caldo con `udevadm control --reload-rules && udevadm trigger`.
  - *(Per file completi di `journald.conf`, `logrotate`, `chrony.conf`, `udev` e matrici `Requires=` vs `After=`, vedi [Deep Dive Tecnico](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)).*

---

## 1.9 Trappole d'Esame XK0-005 (Dominio 1.0)

> [!WARNING]
> **Trappola 1 — `xfs_growfs` vs `resize2fs`**:
> Su XFS, `xfs_growfs` prende come argomento il **mount point** (es. `xfs_growfs /data`), NON il device (`/dev/vg0/lv_data`), e **XFS non può essere ridotto (shrink)**! Su ext4, `resize2fs` accetta il device (`/dev/vg0/lv_data`) e lo shrink richiede prima `umount` ed `e2fsck -f`.

> [!WARNING]
> **Trappola 2 — `systemctl disable` vs `systemctl mask`**:
> Se una domanda chiede di impedire che un servizio venga avviato *sia al boot sia manualmente o da altri servizi come dipendenza*, la risposta è **`systemctl mask`**, non `disable`.

> [!WARNING]
> **Trappola 3 — Valori `nice` invertiti**:
> Un numero `nice` **più basso** (es. `-10`) significa **priorità PIÙ ALTA**. Solo `root` può assegnare valori negativi o abbassare il nice di un processo esistente.

> [!WARNING]
> **Trappola 4 — `rsync` trailing slash**:
> `rsync -av /data/ /backup/` copia i file *dentro* `/data` direttamente in `/backup/`. Senza lo slash (`rsync -av /data /backup/`), crea `/backup/data/...`.

> [!WARNING]
> **Trappola 5 — `insmod` vs `modprobe`**:
> Se un modulo del kernel non si carica per "Unknown symbol in module", significa che mancano le sue dipendenze: usare `modprobe`, mai `insmod`.
