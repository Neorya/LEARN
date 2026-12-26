# Capitolo 4 — Storage, Partizionamento, LVM, Software RAID e Cifratura LUKS

> **Dominio LFCS**: *Storage* — **Peso d'esame: 20%**  
> **Obiettivo**: progettare e amministrare lo stack storage Linux completo: partizionamento MBR/GPT, filesystem (`ext4`, `xfs`, `btrfs`, `vfat`), mount persistenti (`/etc/fstab` e unit `.mount`), Logical Volume Manager (LVM) incluso resize e snapshot, Software RAID (`mdadm`) con gestione guasti e rebuild, cifratura a blocchi con LUKS (`cryptsetup`), swap, NFS/Samba e quote disco.

---

## 1. Architettura dello Stack Storage Linux

```mermaid
flowchart BT
    DISK["Dischi Fisici / Loopback (/dev/sdb, /dev/sdc)"]
    PART["Partizioni GPT/MBR (/dev/sdb1, /dev/sdc1)"]
    RAID["Software RAID mdadm (/dev/md0)"]
    LUKS["Cifratura LUKS dm-crypt (/dev/mapper/crypt_data)"]
    LVM["LVM: PV -> VG -> LV (/dev/vg_data/lv_app)"]
    FS["Filesystem (ext4 / xfs / btrfs)"]
    MNT["Mount Point (/mnt/data via /etc/fstab)"]

    DISK --> PART --> RAID --> LUKS --> LVM --> FS --> MNT
```

### Ispezione dei Dispositivi a Blocchi
```bash
lsblk -f                  # Albero dischi, partizioni, FSTYPE, LABEL, UUID e MOUNTPOINT
blkid                     # Stampa UUID e TYPE di ogni blocco formattato
df -hT                    # Spazio disco occupato/libero per filesystem montato
df -i                     # Utilizzo inode
du -sh /var/log/*         # Dimensione effettiva delle directory
```

---

## 2. Partizionamento: MBR vs GPT (`fdisk`, `gdisk`, `parted`)

| Caratteristica | MBR (`msdos`) | GPT (`gpt`) |
| :--- | :--- | :--- |
| **Dimensione massima disco** | **2 TiB** | **9.4 ZiB** (praticamente illimitata) |
| **Numero partizioni primarie** | Max 4 (o 3 primarie + 1 estesa con logiche) | **128** partizioni native (nessuna estesa) |
| **Ridondanza tabella** | Singola copia nel settore 0 | Copia primaria all'inizio + backup a fine disco + CRC32 |
| **Strumenti** | `fdisk`, `parted` | `gdisk`, `fdisk` (moderno), `parted` |

```bash
# Partizionamento non-interattivo con parted (ideale e velocissimo all'esame!)
sudo parted -s /dev/sdb mklabel gpt
sudo parted -s /dev/sdb mkpart primary 1MiB 2GiB
sudo parted -s /dev/sdb set 1 lvm on       # oppure 'raid on' per mdadm

# Notificare al kernel la nuova tabella partizioni senza riavviare
sudo partprobe /dev/sdb
```

---

## 3. Filesystem (`ext4`, `xfs`, `btrfs`, `vfat`) e Manutenzione

| Filesystem | Creazione | Estensione Online | Riduzione Offline | Riparazione (smontato!) | Tuning / Label |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`ext4`** | `mkfs.ext4 -L data /dev/vg/lv` | **Sì** (`resize2fs`) | **Sì** (`e2fsck -f` + `resize2fs`) | `e2fsck -f /dev/...` | `tune2fs -L label -m 1` |
| **`xfs`** | `mkfs.xfs -L data /dev/vg/lv` | **Sì** (`xfs_growfs /mnt`) | **NO!** (mai riducibile) | `xfs_repair /dev/...` | `xfs_admin -L label` |
| **`btrfs`** | `mkfs.btrfs -L data /dev/...` | **Sì** (`btrfs fs resize`) | **Sì** (anche online) | `btrfs check` | `btrfs subvolume` |
| **`vfat`** | `mkfs.vfat -F 32 /dev/...` | Limitata | No | `fsck.vfat` | `fatlabel` |

> **Differenza fondamentale tra `resize2fs` e `xfs_growfs`**:
> - `resize2fs /dev/vg_data/lv_app` prende il **device** come argomento.
> - `xfs_growfs /mnt/data` prende il **mount point** (e il filesystem deve essere **montato**!).

---

## 4. Mount Persistenti: `/etc/fstab` e `systemd` `.mount` Units

### `/etc/fstab` (6 campi)
```text
# <file system>                         <mount point>  <type>  <options>              <dump> <pass>
UUID=5a8b3f10-4c2d-4a91-9e1f-1234567890 /mnt/data      ext4    defaults,noatime       0      2
/dev/vg_data/lv_logs                    /var/log/app   xfs     defaults,nodev,nosuid  0      0
```
- **Campo 1**: preferisci sempre `UUID=...` (da `blkid`), `LABEL=...` o `/dev/mapper/...` (per LVM/LUKS), mai `/dev/sdb1` che può cambiare ordine al boot.
- **Campo 4 (Opzioni)**: `defaults` (`rw,suid,dev,exec,auto,nouser,async`), `noatime`, `noexec`, `nosuid`, `nodev`, `_netdev` (per NFS/iSCSI: attende la rete), `nofail` (non blocca il boot se il disco manca).
- **Campo 6 (`pass`)**: `1` solo per `/`, `2` per altri FS locali (`ext4`), `0` per `xfs`, `swap`, `nfs`, `tmpfs`.

**Verifica OBBLIGATORIA dopo ogni modifica a `/etc/fstab`**:
```bash
sudo systemctl daemon-reload
sudo mount -a
sudo findmnt --verify
```

### `systemd` `.mount` Unit (Alternativa a `/etc/fstab`)
Il nome del file **deve corrispondere esattamente al percorso di mount** con `/` sostituiti da `-` (es. `/mnt/backup` $\rightarrow$ `/etc/systemd/system/mnt-backup.mount`):
```ini
[Unit]
Description=Mount Backup Volume

[Mount]
What=/dev/disk/by-uuid/5a8b3f10-4c2d-4a91-9e1f-1234567890
Where=/mnt/backup
Type=ext4
Options=defaults,noatime

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload && sudo systemctl enable --now mnt-backup.mount
```

---

## 5. Logical Volume Manager (LVM) Completo

LVM introduce tre livelli di astrazione:
1. **PV (Physical Volume)**: disco o partizione inizializzata (`pvcreate`, `pvs`, `pvdisplay`).
2. **VG (Volume Group)**: pool di spazio aggregato da uno o più PV, diviso in **Physical Extents (PE)** (default 4 MiB) (`vgcreate`, `vgs`, `vgextend`, `vgreduce`).
3. **LV (Logical Volume)**: partizione virtuale allocata dal VG (`lvcreate`, `lvs`, `lvextend`, `lvreduce`).

### Creazione Standard
```bash
sudo pvcreate /dev/sdb1 /dev/sdc1
sudo vgcreate -s 8M vg_data /dev/sdb1 /dev/sdc1    # -s 8M imposta Physical Extent a 8 MiB
sudo lvcreate -L 2G -n lv_app vg_data              # Dimensione fissa 2 GiB
sudo lvcreate -l 100%FREE -n lv_logs vg_data       # Usa tutto lo spazio residuo
sudo mkfs.ext4 /dev/vg_data/lv_app
```

### Estensione a Caldo (Online) — Sicura per `ext4` e `xfs`
Il flag **`-r` (`--resizefs`)** ridimensiona automaticamente anche il filesystem sottostante (evita errori!):
```bash
# Aggiungere un nuovo disco al VG se serve spazio
sudo pvcreate /dev/sdd1
sudo vgextend vg_data /dev/sdd1

# Estendere di +1 GiB (oppure a dimensione totale 4G senza '+') e ridimensionare il FS
sudo lvextend -r -L +1G /dev/vg_data/lv_app
```

### Riduzione (Solo `ext4`, MAI `xfs`, OBBLIGATORIAMENTE Smontato!)
```bash
sudo umount /mnt/data
sudo lvreduce -r -L 1G /dev/vg_data/lv_app   # -r esegue e2fsck + resize2fs prima di ridurre l'LV!
sudo mount /mnt/data
```

### LVM Snapshot (Backup Coerente Point-in-Time)
```bash
# Creare uno snapshot Copy-on-Write da 512 MiB di lv_app
sudo lvcreate -s -L 512M -n lv_app_snap /dev/vg_data/lv_app

# Ripristinare (merge) lo snapshot sul volume originale (richiede umount)
sudo umount /mnt/data
sudo lvconvert --merge /dev/vg_data/lv_app_snap
sudo mount /mnt/data
```

### LVM Thin Provisioning (Over-Allocation)
```bash
sudo lvcreate -T -L 5G vg_data/thin_pool                   # Crea thin pool fisico da 5 GiB
sudo lvcreate -T -V 20G -n lv_thin1 vg_data/thin_pool      # Volume virtuale da 20 GiB
```

---

## 6. Software RAID con `mdadm`

| Livello RAID | Min Dischi | Ridondanza (Fault Tolerance) | Capacità Utile ($N$ dischi) | Uso Tipico |
| :---: | :---: | :--- | :---: | :--- |
| **RAID 0** | 2 | Nessuna (1 guasto = perdita totale) | $100\%$ ($N \times S$) | Scratch/cache ad alte prestazioni |
| **RAID 1** | 2 | $N - 1$ dischi (mirroring) | $S$ (1 disco) | `/boot`, OS, database critici |
| **RAID 5** | 3 | 1 disco (striping con parità distribuita) | $(N - 1) \times S$ | File server, equilibrio capacità/costo |
| **RAID 10** | 4 | 1 disco per coppia mirrored | $50\%$ ($(N/2) \times S$) | Database ad alto IOPS + ridondanza |

### Creazione e Persistenza di un Array RAID 1 con Spare
```bash
sudo mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/sdb1 /dev/sdc1 --spare-devices=1 /dev/sdd1

# Monitorare stato e sincronizzazione
cat /proc/mdstat
sudo mdadm --detail /dev/md0

# Salvare la configurazione persistente e aggiornare initramfs!
sudo mdadm --detail --scan | sudo tee -a /etc/mdadm/mdadm.conf
sudo update-initramfs -u
```

### Simulazione Guasto, Rimozione e Rebuild
```bash
# 1. Marcare un disco come guasto (faulty)
sudo mdadm --manage /dev/md0 --fail /dev/sdc1

# 2. Rimuovere il disco guasto dall'array
sudo mdadm --manage /dev/md0 --remove /dev/sdc1

# 3. Aggiungere il disco sostitutivo (avvia rebuild automatico!)
sudo mdadm --manage /dev/md0 --add /dev/sde1
watch -n 1 cat /proc/mdstat
```

---

## 7. Cifratura Dischi con LUKS / `dm-crypt` (`cryptsetup`)

LUKS (*Linux Unified Key Setup*) cifra un intero block device (partizione, LV o RAID) con AES-XTS, memorizzando un header con fino a 8 keyslot (passphrase o keyfile).

```bash
# 1. Formattare il device con header LUKS2 (ATTENZIONE: cancella i dati!)
sudo cryptsetup luksFormat /dev/md0

# 2. Aprire (sbloccare) il volume -> crea /dev/mapper/crypt_data
sudo cryptsetup open /dev/md0 crypt_data

# 3. Creare il filesystem e montare
sudo mkfs.ext4 /dev/mapper/crypt_data
sudo mkdir -p /mnt/secure
sudo mount /dev/mapper/crypt_data /mnt/secure

# Ispezione header e aggiunta di un keyfile per sblocco automatico al boot
sudo cryptsetup luksDump /dev/md0
sudo dd if=/dev/urandom of=/root/luks.key bs=4096 count=1
sudo chmod 400 /root/luks.key
sudo cryptsetup luksAddKey /dev/md0 /root/luks.key
```

### Persistenza al Boot (`/etc/crypttab` + `/etc/fstab`)
In `/etc/crypttab`:
```text
# <target name>  <source device>                         <key file>      <options>
crypt_data       UUID=a1b2c3d4-e5f6-7890-abcd-ef12345678 /root/luks.key  luks
```
*(Usa `none` al posto del keyfile se vuoi che venga chiesta la passphrase interattiva al boot, e usa l'UUID del device cifrato ottenuto con `blkid /dev/md0`, **non** quello del filesystem interno!)*  
Poi aggiungi `/dev/mapper/crypt_data /mnt/secure ext4 defaults 0 2` in `/etc/fstab`.

---

## 8. Swap, NFS/Samba e Quote Disco

### Swap (Partizione o Swap File)
```bash
# Creare uno swap file persistente da 1 GiB
sudo fallocate -l 1G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
swapon --show && free -h
```

### NFS Server e Client
- **Server** (`nfs-kernel-server`): configurare `/etc/exports`:
  ```text
  /srv/nfs_share  192.168.50.0/24(rw,sync,no_subtree_check,no_root_squash)
  ```
  Applicare con `sudo exportfs -ra && sudo exportfs -v`.
- **Client** (`nfs-common`):
  ```bash
  sudo mount -t nfs 192.168.50.10:/srv/nfs_share /mnt/nfs
  # In /etc/fstab: 192.168.50.10:/srv/nfs_share /mnt/nfs nfs defaults,_netdev 0 0
  ```

### Samba (SMB/CIFS) Client
```bash
# Pacchetto cifs-utils
sudo mount -t cifs //192.168.50.10/shared /mnt/smb -o username=bob,password=Secret123
# In produzione/esame usa credentials=/etc/smb.creds (chmod 600)
```

### Quote Disco (`ext4`)
1. Aggiungere `usrquota,grpquota` alle opzioni in `/etc/fstab` e rimontare: `sudo mount -o remount /mnt/data`.
2. Inizializzare i database delle quote: `sudo quotacheck -cugm /mnt/data`.
3. Attivare le quote: `sudo quotaon -v /mnt/data`.
4. Impostare limiti (soft/hard in KiB o inode): `sudo setquota -u alice 102400 122880 0 0 /mnt/data` (oppure interattivo `sudo edquota -u alice`).
5. Report: `sudo repquota -a`.

---

## 9. Trappole d'Esame LFCS (Capitolo 4)

1. **Ridurre un filesystem `xfs`**: **impossibile!** Se il task chiede di ridurre un volume XFS, l'unico modo è fare backup dei dati, ricreare LV + `mkfs.xfs` più piccolo e ripristinare i dati.
2. **Dimenticare `resize2fs` o `xfs_growfs` dopo `lvextend`**: estendere il Logical Volume senza estendere il filesystem lascia `df -h` invariato! Usa sempre `lvextend -r` per far fare entrambi in un solo passo atomico.
3. **`/etc/fstab` rotto blocca il boot**: testa **sempre** con `umount /mnt/target && mount -a && findmnt --verify`.
4. **UUID sbagliato in `/etc/crypttab`**: `/etc/crypttab` vuole l'UUID del container LUKS (`blkid /dev/md0`, `TYPE="crypto_LUKS"`), mentre `/etc/fstab` vuole `/dev/mapper/crypt_data` (o l'UUID del FS interno).
5. **Dimenticare `mdadm.conf` + `update-initramfs -u`**: dopo aver creato un RAID `mdadm`, senza aggiornare `/etc/mdadm/mdadm.conf` l'array potrebbe essere riassemblato come `/dev/md127` al riavvio.
