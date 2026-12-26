# Modulo 02: Storage I/O Stack, Partizioni, Filesystem Internals, `/etc/fstab`, LVM Avanzato, RAID & SMART

> **Livello:** Principal Linux Systems Engineer / Senior SRE
> **Obiettivo:** Comprendere ogni strato del **Linux Storage I/O Stack** dalla syscall `write()`/`fsync()` fino alle code multi-queue NVMe; padroneggiare l'architettura interna di `ext4`, `XFS`, `Btrfs` e `ZFS`; progettare partizionamenti e `/etc/fstab` a prova di boot; governare **LVM completo** (Linear, Striped, Thin Provisioning, Snapshot consistenti, Cache, `vgcfgrestore`), **RAID `mdadm`**, **Multipath**, salute dischi **SMART/NVMe** e Swap/`zram`.

---

## 1. Il Linux Storage I/O Stack in Dettaglio

Quando un database o un'app esegue `write(fd, buf, 4096)`, i dati attraversano **6 strati distinti** nel kernel prima di raggiungere fisicamente i chip NAND di un SSD o i piatti magnetici di un HDD:

```mermaid
flowchart TB
    APP["1. User Space Application\nwrite() / read() | fsync() | O_DIRECT | io_uring"] --> VFS["2. VFS & Page Cache (RAM)\nDirty pages -> flush asincrono (kworker writeback)"]
    VFS --> FS["3. Filesystem Layer\next4 / XFS / Btrfs / ZFS\nInode, Extents, Journal (JBD2/XFS log)"]
    FS --> BLK["4. Multi-Queue Block Layer (blk-mq)\nI/O Scheduler: none | mq-deadline | bfq | kyber"]
    BLK --> DM["5. Device Mapper / MD Layer\nLVM (dm-linear/thin), LUKS (dm-crypt), Multipath, mdadm"]
    DM --> DRV["6. Bus Driver & Hardware\nNVMe (PCIe) / SCSI / VirtIO -> Controller Cache -> NAND/Platters"]
```

### 1.1 Buffered I/O vs `fsync()` vs `O_DIRECT` vs `io_uring`
* **Buffered I/O (default)**: `write()` copia i byte nella **Page Cache (RAM)** marcando la pagina come *dirty* e ritorna immediatamente (microsecondi). Il kernel fa flush asincrono su disco quando scadono `vm.dirty_expire_centisecs` (30s) o la soglia `vm.dirty_background_ratio`. *Rischio*: se salta la corrente prima del flush, i dati in Page Cache sono persi!
* **`fsync()` / `fdatasync()`**: forza il kernel a svuotare le pagine dirty **e a inviare un comando `FLUSH CACHE` al controller del disco** prima di ritornare. È l'operazione più costosa di un database (WAL commit) — se `fsync` è lento, tutto il DB rallenta!
* **`O_DIRECT`**: bypassa completamente la Page Cache del kernel, trasferendo i dati direttamente tra il buffer dell'applicazione (es. `InnoDB Buffer Pool` o Oracle SGA) e il disco tramite DMA, evitando la **doppia cache** in RAM!
* **`io_uring`** (Linux 5.1+): interfaccia moderna basata su ring buffer condivisi in RAM tra User Space e Kernel Space per eseguire migliaia di I/O asincroni quasi senza syscall.

### 1.2 I/O Schedulers (`blk-mq`)
Verifica e modifica lo scheduler attivo di un disco:
```bash
cat /sys/block/nvme0n1/queue/scheduler
# Output tipico: [none] mq-deadline kyber bfq
```
* **`none`**: scelta migliore su **NVMe** e dischi cloud (AWS EBS, GCP PD, VirtIO) — NVMe gestisce già fino a 64.000 code hardware parallele, un ulteriore riordino CPU spreca cicli!
* **`mq-deadline`**: scelta migliore su **SATA SSD** e VM con storage locale — garantisce tempi massimi di attesa (evita starvation di letture durante scritture massive).
* **`bfq`**: ottimo su **HDD meccanici** e desktop per mantenere alta la reattività interattiva.

---

## 2. Ispezione Storage, Inode Exhaustion & Loop Devices

```bash
# Radiografia completa: nome, dimensione, filesystem, % uso, mount, UUID, ROTA (0=SSD/NVMe, 1=HDD)
lsblk -f -o NAME,SIZE,FSTYPE,FSUSE%,MOUNTPOINTS,UUID,ROTA,DISC-GRAN
sudo blkid                                                   # UUID, PARTUUID, TYPE di ogni device
df -hT                                                       # Spazio occupato/libero
df -i                                                        # INODE occupati/liberi (critico su ext4!)
du -xh --max-depth=1 /var | sort -hr                         # '-x' evita di attraversare altri mount (/proc, NFS)
```

### Anatomia della Trappola dell'Esaurimento degli Inode (`df -i = 100%`)
Su `ext4`, `mkfs.ext4` crea un numero fisso di inode (tipicamente 1 inode ogni 16 KB di disco: su una partizione da 100 GB hai ~6,5 milioni di inode).
Se una cartella di spool (`/var/spool/postfix/maildrop`) o sessioni PHP crea 6,5 milioni di file da 100 byte, occuperai solo **650 MB su 100 GB (`df -h = 1%`)**, ma **`df -i` sarà al 100%** e il sistema darà `No space left on device`!
```bash
# Trova istantaneamente la directory con più file sullo stesso filesystem:
sudo find /var -xdev -printf '%h\n' | sort | uniq -c | sort -rn | head -n 15

# Cancellazione rapida di milioni di file senza errore 'Argument list too long':
sudo find /var/spool/maildrop -type f -delete
# (Se devi creare un volume destinato a milioni di piccoli file, usa 'mkfs.ext4 -T small' o XFS!)
```

### Loop Devices (`losetup`) — Laboratorio Storage Sicuro su File
Puoi simulare dischi fisici con file normali per testare partizioni, LVM, RAID e LUKS senza rischiare i dischi reali:
```bash
truncate -s 2G /tmp/disk1.img /tmp/disk2.img
sudo losetup -fP --show /tmp/disk1.img       # Es. /dev/loop0
sudo losetup -fP --show /tmp/disk2.img       # Es. /dev/loop1
# Pulizia a fine test: sudo losetup -d /dev/loop0 /dev/loop1 && rm -f /tmp/disk*.img
```

---

## 3. Partizionamento (GPT vs MBR), Filesystem Internals & TRIM

### 3.1 GPT vs MBR e Allineamento 4K
* **MBR (Master Boot Record)**: 512 byte all'inizio del disco, max **2 TiB**, max 4 partizioni primarie (o 3 + 1 estesa).
* **GPT (GUID Partition Table)**: standard UEFI, dischi fino a 9.4 ZB, 128 partizioni native, checksum CRC32 e **tabella di backup alla fine del disco** (recuperabile con `gdisk` se i primi settori si corrompono!).
* **Allineamento 4K / 1 MiB**: gli SSD/NVMe e gli HDD *Advanced Format* hanno settori fisici da 4096 byte (e pagine di erase SSD da 256 KB–4 MB). Tutte le partizioni devono iniziare al settore `2048` (1 MiB) o multipli, altrimenti ogni scrittura da 4 KB colpisce 2 settori fisici dimezzando le performance!
* Dopo aver modificato una tabella partizioni su un disco già in uso: **`sudo partprobe /dev/sdb`** (o `partx -u /dev/sdb`).

### 3.2 Confronto Architetturale Profondo tra Filesystem Linux

| Caratteristica | **`ext4`** | **`XFS`** | **`Btrfs`** | **`OpenZFS`** |
| :--- | :--- | :--- | :--- | :--- |
| **Allocazione & Inode** | Extents; inode fissi alla creazione; **5% riservato a `root`** (`tune2fs -m 1` sui dischi dati!). | *Allocation Groups* paralleli (ottimo su multi-core); inode allocati dinamicamente. | B-tree **Copy-on-Write (CoW)**; subvolume nativi. | Pool (`zpool`) + CoW transazionale + RAID-Z integrato. |
| **Journaling / Integrità** | Journal `JBD2`: `data=ordered` (default), `journal` (più sicuro, più lento), `writeback`. | Journal metadati ad altissimo throughput. | **Checksum end-to-end dati+metadati** (rileva bitrot!). | **Checksum end-to-end + auto-healing** su mirror/RAID-Z (`zpool scrub`). |
| **Resize Online / Shrink** | Grow online (`resize2fs`) + Shrink offline. | Grow online (`xfs_growfs`) — **SHRINK IMPOSSIBILE!** | Grow e Shrink online. | Espansione pool aggiungendo vdev/dischi; shrink limitato. |
| **Riparazione Offline** | `e2fsck -f /dev/sdX1` (con backup superblock `-b 32768`). | `xfs_repair /dev/sdX1` (se il log è sporco: prima monta/smonta per fare replay!). | `btrfs scrub` (online); `btrfs check` (solo ultima spiaggia). | `zpool scrub` (online). |
| **Note Critiche** | Solido, universale, default Debian/Ubuntu. | Default RHEL/Rocky; top su file grandi e DB. | Disabilita CoW (`chattr +C`) su directory DB/VM; evita RAID5/6. | Modulo out-of-tree (CDDL); usa molta RAM (ARC cache). |

* **TRIM / Discard su SSD & NVMe**: l'opzione di mount `discard` esegue TRIM sincrono a ogni `rm` (può aggiungere latenza su certi SSD). Sui server Linux la best practice è abilitare il timer settimanale **`sudo systemctl enable --now fstrim.timer`**.

---

## 4. `/etc/fstab`, Opzioni di Mount & Mount Avanzati

```text
# <device>                                 <mount>    <type>  <options>                             <dump> <pass>
UUID=8f9a1b2c-3d4e-5f6a-7b8c-9d0e1f2a3b4c  /mnt/data  xfs     defaults,noatime,nofail               0      2
UUID=11223344-5566-7788-99aa-bbccddeeff00  /tmp       ext4    defaults,noexec,nosuid,nodev          0      2
tmpfs                                      /dev/shm   tmpfs   defaults,noexec,nosuid,nodev,size=2G  0      0
```
* **Campo `pass` (`fsck` order)**: `1` per `/`, `2` per gli altri filesystem locali, `0` per `XFS` (non usa `fsck` al boot), `tmpfs`, `swap` e mount di rete NFS/CIFS.
* **Opzioni fondamentali**:
  * `noatime`: azzera le scritture di aggiornamento `atime` a ogni lettura (enorme risparmio IOPS su SSD e DB!).
  * `nofail`: impedisce a `systemd` di bloccare il boot in `emergency.target` se il disco secondario è assente.
  * `_netdev`: istruisce `systemd` ad attendere `network-online.target` prima di tentare il mount (obbligatorio su NFS/iSCSI/CIFS!).
  * `ro` / `remount,rw`: rimontaggio al volo senza smontare (`sudo mount -o remount,ro /mnt/data`).
* **Validazione obbligatoria prima del reboot:** `sudo findmnt --verify && sudo mount -a && sudo systemctl daemon-reload`.

---

## 5. LVM Avanzato: Architettura, Resize Online, Thin Provisioning, Snapshot & Recovery

LVM lavora tramite il **Device Mapper** del kernel (`dm-mod`), dividendo i dischi fisici in blocchi chiamati **PE (*Physical Extents*, default 4 MiB)**:
1. **PV (*Physical Volume*)**: disco/partizione inizializzato con header LVM (`pvcreate`, `pvs`, `pvdisplay`).
2. **VG (*Volume Group*)**: pool di PE da uno o più PV (`vgcreate`, `vgextend`, `vgreduce`, `vgs`).
3. **LV (*Logical Volume*)**: dispositivo virtuale esposto in `/dev/mapper/<vg>-<lv>` e `/dev/<vg>/<lv>` (`lvcreate`, `lvextend`, `lvreduce`, `lvs`).

```bash
# --- 1. Espansione a caldo (zero downtime!) ---
sudo pvcreate /dev/sdc
sudo vgextend vg_data /dev/sdc
sudo lvextend -r -L +50G /dev/vg_data/lv_postgres            # '-r' ridimensiona AUTOMATICAMENTE anche ext4/XFS!
# Oppure tutto lo spazio libero del VG:
sudo lvextend -r -l +100%FREE /dev/vg_data/lv_postgres

# --- 2. Riduzione SICURA (SOLO ext4! MAI XFS! Richiede unmount!) ---
sudo umount /mnt/logs
sudo lvreduce -r -L 20G /dev/vg_data/lv_logs                 # '-r' lancia e2fsck + resize2fs PRIMA di tagliare il LV!
sudo mount /mnt/logs

# --- 3. Thin Provisioning (Overcommit controllato + Snapshot rapidissimi!) ---
sudo lvcreate -L 100G --thinpool tp_apps vg_data
sudo lvcreate -V 80G --thin -n lv_app1 vg_data/tp_apps       # Occupa spazio reale SOLO per i blocchi scritti!
sudo lvcreate -V 80G --thin -n lv_app2 vg_data/tp_apps
# VITALE: in /etc/lvm/lvm.conf imposta:
#   thin_pool_autoextend_threshold = 80
#   thin_pool_autoextend_percent = 20
# (Se un thin pool arriva al 100%, TUTTI i LV dentro si bloccano in I/O error!)

# --- 4. Snapshot LVM consistente per backup ---
sudo fsfreeze -f /mnt/data
sudo lvcreate -s -L 5G -n snap_bkp /dev/vg_data/lv_data
sudo fsfreeze -u /mnt/data
sudo mount -o ro,nouuid /dev/vg_data/snap_bkp /mnt/snap      # 'nouuid' obbligatorio su XFS perché ha lo stesso UUID dell'originale!
# ...esegui backup da /mnt/snap...
sudo umount /mnt/snap && sudo lvremove -y /dev/vg_data/snap_bkp

# --- 5. Spostare i dati fuori da un disco vecchio/difettoso A CALDO (zero downtime!) ---
sudo pvmove /dev/sdb /dev/sdd                                # Migra tutti i PE da sdb a sdd mentre i servizi girano!
sudo vgreduce vg_data /dev/sdb && sudo pvremove /dev/sdb

# --- 6. Disaster Recovery Metadata LVM (/etc/lvm/backup & /etc/lvm/archive) ---
sudo vgcfgrestore --list vg_data
sudo vgcfgrestore -f /etc/lvm/archive/vg_data_00002.vg vg_data
```

---

## 6. RAID Software (`mdadm`), Salute Dischi (SMART/NVMe) & Swap/`zram`

### 6.1 Gestione RAID `mdadm` in Produzione
* **RAID 0** (Striping, 0 tolleranza) | **RAID 1** (Mirror, 1 guasto, 50% cap.) | **RAID 5** (1 guasto, $(N-1)/N$, sconsigliato su HDD > 4 TB per alto rischio di *URE — Unrecoverable Read Error* durante il rebuild!) | **RAID 6** (2 guasti, $(N-2)/N$) | **RAID 10** (1 guasto per coppia mirror, 50% cap., **top per DB/VM**).
* **RAID NON È UN BACKUP!** Protegge solo dal guasto hardware di un disco, non da `rm -rf`, corruzione logica o ransomware.

```bash
cat /proc/mdstat                                             # Stato live array e progresso rebuild (%)
sudo mdadm --detail /dev/md0                                 # Stato dischi, chunk size, eventi
# Sostituzione disco guasto /dev/sdb1 con /dev/sdc1:
sudo mdadm --manage /dev/md0 --fail /dev/sdb1 --remove /dev/sdb1
sudo mdadm --manage /dev/md0 --add /dev/sdc1
# Salva sempre la config per il boot in /etc/mdadm/mdadm.conf + rigenera initramfs!
sudo mdadm --detail --scan | sudo tee -a /etc/mdadm/mdadm.conf
```

### 6.2 Lettura Critica SMART (SATA/SAS) e NVMe
```bash
sudo smartctl -H /dev/sda
sudo smartctl -A /dev/sda
```
**I 4 attributi SMART che impongono sostituzione immediata del disco (anche se `-H` dice `PASSED`!):**
* `ID 5 — Reallocated_Sector_Ct > 0`: settori difettosi già rimappati nell'area di riserva.
* `ID 197 — Current_Pending_Sector > 0`: settori illeggibili in attesa di rimappatura.
* `ID 198 — Offline_Uncorrectable > 0`: errori hardware irreversibili.
* `ID 187 — Reported_Uncorrect > 0`: errori non recuperabili da ECC.
```bash
# Su NVMe controlla 'critical_warning' (deve essere 0), 'media_errors' (deve essere 0) e 'percentage_used':
sudo nvme smart-log /dev/nvme0n1
```

### 6.3 Swapfile & `zram`
```bash
sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
swapon --show
```
* **`zram`**: crea un block device compresso in RAM (es. LZ4/zstd con rapporto ~3:1) usato come swap ad altissima priorità prima dello swap su disco — riduce drasticamente il *thrashing* su sistemi con poca RAM o nodi edge/IoT.
