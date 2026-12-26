# Lab 01 — Storage Stack Completo: RAID 1 (`mdadm`) + Cifratura LUKS + LVM su Loopback

> **Modalità**: *Learn by Doing* (esegui ogni passo a mano nel terminale, nessun script pre-confezionato)  
> **Durata stimata**: 40–50 minuti  
> **Dominio LFCS coperto**: *Storage (20%)*  
> **Sicurezza**: tutto il laboratorio utilizza **dischi virtuali loopback (`losetup`)** dentro `/tmp/lfcs_lab01/`, quindi non tocca mai i dischi reali del tuo sistema!

---

## Obiettivo del Laboratorio

Costruire da zero lo stack storage enterprise tipico dell'esame LFCS e simulare il guasto hardware di un disco con ripristino (*rebuild*) senza alcuna perdita di dati:

```mermaid
flowchart BT
    IMG["File Immagine (disk1.img, disk2.img, disk3.img da 200M)"]
    LOOP["Loopback Devices (/dev/loopX, /dev/loopY, /dev/loopZ)"]
    RAID["RAID 1 mdadm (/dev/md10)"]
    LUKS["LUKS2 dm-crypt (/dev/mapper/lfcs_crypt)"]
    LVM["LVM: PV -> vg_lfcs -> lv_app (ext4) + lv_logs (xfs)"]
    MNT["Mount Points (/mnt/lfcs_app e /mnt/lfcs_logs)"]

    IMG --> LOOP --> RAID --> LUKS --> LVM --> MNT
```

---

## Prerequisiti

Verifica di avere installati gli strumenti necessari su Ubuntu LTS:
```bash
sudo apt update
sudo apt install -y mdadm cryptsetup lvm2 xfsprogs e2fsprogs
```

---

## Step 1 — Creazione di 3 Dischi Virtuali con `losetup`

Creiamo 3 file immagine da 200 MiB ciascuno (`disk1.img`, `disk2.img` per il RAID 1 e `disk3.img` come disco sostitutivo per il test di guasto):

```bash
mkdir -p /tmp/lfcs_lab01
dd if=/dev/zero of=/tmp/lfcs_lab01/disk1.img bs=1M count=200
dd if=/dev/zero of=/tmp/lfcs_lab01/disk2.img bs=1M count=200
dd if=/dev/zero of=/tmp/lfcs_lab01/disk3.img bs=1M count=200

# Associa ogni file al primo device loopback libero e salva i nomi in variabili
LOOP1=$(sudo losetup -f --show /tmp/lfcs_lab01/disk1.img)
LOOP2=$(sudo losetup -f --show /tmp/lfcs_lab01/disk2.img)
LOOP3=$(sudo losetup -f --show /tmp/lfcs_lab01/disk3.img)

echo "Dischi creati: LOOP1=$LOOP1 LOOP2=$LOOP2 LOOP3=$LOOP3"
losetup -a | grep lfcs_lab01
```

---

## Step 2 — Costruzione dell'Array Software RAID 1 con `mdadm`

Creiamo l'array `/dev/md10` in mirroring (`--level=1`) usando `LOOP1` e `LOOP2`:

```bash
sudo mdadm --create /dev/md10 \
  --level=1 \
  --raid-devices=2 \
  --metadata=1.2 \
  "$LOOP1" "$LOOP2"
```

Ispeziona lo stato di sincronizzazione e i dettagli dell'array:
```bash
cat /proc/mdstat
sudo mdadm --detail /dev/md10
```
Verifica che `State : clean` e `Active Devices : 2` compaiano nell'output.  
*(In un sistema reale/d'esame, qui salveresti la configurazione con `sudo mdadm --detail --scan | sudo tee -a /etc/mdadm/mdadm.conf && sudo update-initramfs -u`.)*

---

## Step 3 — Cifratura del Volume RAID con LUKS (`cryptsetup`)

Cifriamo `/dev/md10` con **LUKS2** (quando richiesto digita `YES` in maiuscolo e scegli una passphrase, ad es. `LfcsLab2026!`):

```bash
sudo cryptsetup luksFormat /dev/md10
```

Apri il container cifrato esponendolo come `/dev/mapper/lfcs_crypt`:
```bash
sudo cryptsetup open /dev/md10 lfcs_crypt
sudo cryptsetup status lfcs_crypt
sudo cryptsetup luksDump /dev/md10 | head -n 20
```
Osserva che `blkid /dev/md10` riporta `TYPE="crypto_LUKS"` e un `UUID` specifico: è **questo** l'UUID che va inserito in `/etc/crypttab` per la persistenza al boot.

---

## Step 4 — Configurazione LVM Sopra il Volume Cifrato

Creiamo PV, VG (`vg_lfcs`) e due Logical Volume (`lv_app` da 80 MiB in `ext4` e `lv_logs` da 60 MiB in `xfs`):

```bash
sudo pvcreate /dev/mapper/lfcs_crypt
sudo vgcreate vg_lfcs /dev/mapper/lfcs_crypt
sudo lvcreate -L 80M -n lv_app vg_lfcs
sudo lvcreate -L 60M -n lv_logs vg_lfcs

sudo pvs && sudo vgs && sudo lvs
```

Formattazione e montaggio:
```bash
sudo mkfs.ext4 -L LFCS_APP /dev/vg_lfcs/lv_app
sudo mkfs.xfs -L LFCS_LOGS /dev/vg_lfcs/lv_logs

sudo mkdir -p /mnt/lfcs_app /mnt/lfcs_logs
sudo mount /dev/vg_lfcs/lv_app /mnt/lfcs_app
sudo mount /dev/vg_lfcs/lv_logs /mnt/lfcs_logs

df -hT /mnt/lfcs_app /mnt/lfcs_logs
```

Scriviamo un file di test e calcoliamo il suo checksum SHA-256 per verificare l'integrità dopo il guasto:
```bash
echo "Dati critici LFCS su RAID1+LUKS+LVM" | sudo tee /mnt/lfcs_app/test.txt
sha256sum /mnt/lfcs_app/test.txt
```

---

## Step 5 — Estensione Online del Volume `lv_app`

Aumentiamo `lv_app` di `+20M` a caldo (con filesystem montato!) usando `-r` (`--resizefs`):
```bash
sudo lvextend -r -L +20M /dev/vg_lfcs/lv_app
df -hT /mnt/lfcs_app
```
Verifica che la dimensione montata sia salita da ~80 MiB a ~100 MiB senza aver smontato `/mnt/lfcs_app`.

---

## Step 6 — Simulazione di Guasto Disco (`--fail`) e Rebuild (`--add`)

Simuliamo la rottura improvvisa di `LOOP2`:
```bash
# 1. Marca LOOP2 come guasto
sudo mdadm --manage /dev/md10 --fail "$LOOP2"
sudo mdadm --detail /dev/md10 | grep -E 'State :|Active|Failed|faulty'
```
Nota che lo stato passa a **`clean, degraded`**, ma i dati restano perfettamente accessibili! Verifica:
```bash
cat /mnt/lfcs_app/test.txt
```

Ora rimuoviamo il disco guasto e inseriamo il disco sostitutivo `LOOP3`:
```bash
# 2. Rimuovi il disco guasto
sudo mdadm --manage /dev/md10 --remove "$LOOP2"

# 3. Inserisci il nuovo disco LOOP3 -> avvia il rebuild automatico
sudo mdadm --manage /dev/md10 --add "$LOOP3"

# Monitora fino al ritorno a [UU]
cat /proc/mdstat
sudo mdadm --detail /dev/md10
```

Verifica finale dell'integrità dei dati (il checksum deve essere identico allo Step 4):
```bash
sha256sum /mnt/lfcs_app/test.txt
```

---

## Step 7 — Pulizia Completa (Teardown Sicuro)

Smonta tutto in ordine inverso (Mount $\rightarrow$ LVM $\rightarrow$ LUKS $\rightarrow$ RAID $\rightarrow$ Loopback):

```bash
sudo umount /mnt/lfcs_app /mnt/lfcs_logs
sudo rmdir /mnt/lfcs_app /mnt/lfcs_logs
sudo vgchange -an vg_lfcs
sudo cryptsetup close lfcs_crypt
sudo mdadm --stop /dev/md10
sudo losetup -d "$LOOP1" "$LOOP2" "$LOOP3"
rm -rf /tmp/lfcs_lab01
```

Verifica che non rimanga alcun residuo: `losetup -a`, `cat /proc/mdstat`, `ls /dev/mapper/`.
