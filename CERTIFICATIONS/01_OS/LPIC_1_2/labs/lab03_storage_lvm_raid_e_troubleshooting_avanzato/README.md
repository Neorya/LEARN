# Lab 03 — Storage Avanzato (RAID 5 `mdadm`, LVM2, Snapshot CoW), Inode Troubleshooting e Pipeline GNU (LPIC-1 & LPIC-2)

## Obiettivi del Laboratorio (*Learn by Doing*)

In questo laboratorio pratico avanzato (Topic **103**, **104**, **203** e **204**) costruirai un intero stack storage enterprise **senza bisogno di dischi fisici aggiuntivi**, utilizzando file-immagine sicuri in `/tmp/lpic_lab03/` collegati tramite **loop device** (`losetup`), e simulerai due incidenti reali di produzione tipici degli esami LPIC-1 e LPIC-2:

1. **RAID 5 Software con `mdadm` + Hot Spare**: creazione di 4 dischi virtuali, configurazione RAID 5 (3 attivi + 1 spare), simulazione di guasto (`--fail`), osservazione del *rebuild* automatico in `/proc/mdstat` e sostituzione del disco guasto.
2. **LVM2 su RAID + Espansione Online (`ext4` & `XFS`) + Snapshot CoW**: creazione di PV, VG e due LV (`ext4` e `XFS`), estensione online con `lvextend -r` e `xfs_growfs`, creazione e verifica di uno snapshot LVM per backup coerente.
3. **Troubleshooting "No space left on device" (Inode Exhaustion & Deleted Open Files)**: creazione di un filesystem ext4 con pochi inode, saturazione controllata, diagnosi con `df -h` vs `df -i`, e simulazione di un file cancellato ma ancora aperto da un processo individuato con `lsof +L1`.
4. **Analisi Log GNU/Unix & Regex**: generazione di un dataset di log in `/tmp/lpic_lab03/access_sim.log` e costruzione di pipeline avanzate (`awk`, `sed`, `grep -E`, `sort`, `uniq -c`, `cut`).

---

## Prerequisiti

- Una VM Linux (Ubuntu/Debian o RHEL/Rocky) con accesso `sudo`/`root`.
- Pacchetti necessari: `mdadm`, `lvm2`, `xfsprogs`, `lsof`, `util-linux`.
- Circa **700 MB** liberi in `/tmp`.

```bash
# Debian / Ubuntu
sudo apt update && sudo apt install -y mdadm lvm2 xfsprogs lsof

# RHEL / Rocky / AlmaLinux
# sudo dnf install -y mdadm lvm2 xfsprogs lsof
```

---

## Parte 1 — RAID 5 Software con `mdadm` e Simulazione Guasto (Topic 204.1)

### Passo 1.1: Creazione di 4 dischi virtuali in `/tmp/lpic_lab03` e collegamento `losetup`
```bash
mkdir -p /tmp/lpic_lab03
for i in 1 2 3 4; do
    truncate -s 128M "/tmp/lpic_lab03/disk${i}.img"
done

# Associa i 4 file a loop devices liberi e salva i nomi
L1=$(sudo losetup -f --show /tmp/lpic_lab03/disk1.img)
L2=$(sudo losetup -f --show /tmp/lpic_lab03/disk2.img)
L3=$(sudo losetup -f --show /tmp/lpic_lab03/disk3.img)
L4=$(sudo losetup -f --show /tmp/lpic_lab03/disk4.img)
echo "Dischi loop assegnati: $L1 $L2 $L3 $L4"
losetup -a | grep lpic_lab03
```

### Passo 1.2: Creazione dell'array RAID 5 (`/dev/md99`) con 3 dischi + 1 Hot Spare
```bash
sudo mdadm --create /dev/md99 --level=5 --raid-devices=3 "$L1" "$L2" "$L3" --spare-devices=1 "$L4" --run

# Verifica lo stato del kernel e i dettagli completi dell'array
cat /proc/mdstat
sudo mdadm --detail /dev/md99
```
> **Osservazione:** nota che la capacità utile del RAID 5 con 3 dischi da 128 MiB è $(3 - 1) \times 128\text{ MiB} \approx 254\text{ MiB}$ (un disco è usato per la parità distribuita; `$L4` è in stato `spare`).

### Passo 1.3: Simulazione di guasto disco e verifica rebuild automatico
```bash
# Marca $L2 come guasto: lo spare $L4 subentra automaticamente!
sudo mdadm --manage /dev/md99 --fail "$L2"
cat /proc/mdstat
sudo mdadm --detail /dev/md99 | grep -E "State|active|spare|faulty"

# Rimuovi il disco guasto, azzera il vecchio superblock RAID e reinseriscilo come nuovo spare
sudo mdadm --manage /dev/md99 --remove "$L2"
sudo mdadm --zero-superblock "$L2"
sudo mdadm --manage /dev/md99 --add "$L2"
sudo mdadm --detail /dev/md99 | tail -n 10
```

### Passo 1.4: Generazione della configurazione persistente (solo verifica output)
```bash
# In produzione questo output va appeso a /etc/mdadm/mdadm.conf (Debian) o /etc/mdadm.conf (RHEL)
sudo mdadm --detail --scan
```

---

## Parte 2 — Stack LVM2 su RAID 5, Espansione Online (`ext4`/`XFS`) e Snapshot CoW (Topic 204.3 & 203.1)

### Passo 2.1: Creazione di PV, VG e due LV (`lv_app` in `ext4` e `lv_db` in `XFS`)
```bash
sudo pvcreate /dev/md99
sudo vgcreate vg_lpic /dev/md99

sudo lvcreate -L 80M -n lv_app vg_lpic
sudo lvcreate -L 80M -n lv_db  vg_lpic

sudo pvs && sudo vgs && sudo lvs
```

### Passo 2.2: Formattazione e mount dei due filesystem
```bash
sudo mkfs.ext4 -L APP_EXT4 /dev/vg_lpic/lv_app
sudo mkfs.xfs  -L DB_XFS   /dev/vg_lpic/lv_db

sudo mkdir -p /mnt/lpic_app /mnt/lpic_db
sudo mount /dev/vg_lpic/lv_app /mnt/lpic_app
sudo mount /dev/vg_lpic/lv_db  /mnt/lpic_db

echo "Versione 1 del file applicativo" | sudo tee /mnt/lpic_app/config.txt
echo "Record DB iniziale" | sudo tee /mnt/lpic_db/data.txt
df -hT /mnt/lpic_app /mnt/lpic_db
```

### Passo 2.3: Espansione online (confronto `-r` vs `xfs_growfs`)
```bash
# 1. Espansione atomica LV + filesystem ext4 in un colpo solo (-r / --resizefs)
sudo lvextend -r -L +32M /dev/vg_lpic/lv_app

# 2. Espansione in due fasi per XFS (prima LV, poi xfs_growfs sul MOUNTPOINT!)
sudo lvextend -L +32M /dev/vg_lpic/lv_db
sudo xfs_growfs /mnt/lpic_db

df -hT /mnt/lpic_app /mnt/lpic_db
```

### Passo 2.4: Snapshot LVM (Copy-on-Write) per backup coerente
```bash
# Crea uno snapshot da 24M di lv_app
sudo lvcreate -L 24M -s -n snap_app /dev/vg_lpic/lv_app

# Modifica il volume ORIGINALE dopo lo snapshot
echo "Modifica corrotta post-snapshot" | sudo tee /mnt/lpic_app/config.txt

# Monta lo snapshot in sola lettura e verifica che contenga ancora il dato originale!
sudo mkdir -p /mnt/lpic_snap
sudo mount -o ro /dev/vg_lpic/snap_app /mnt/lpic_snap

echo "=== Originale (modificato) ===" && cat /mnt/lpic_app/config.txt
echo "=== Snapshot (stato coerente precedente) ===" && cat /mnt/lpic_snap/config.txt

# Osserva l'allocazione CoW (colonna Data%)
sudo lvs vg_lpic

# Smonta e rimuovi lo snapshot
sudo umount /mnt/lpic_snap
sudo lvremove -y /dev/vg_lpic/snap_app
```

---

## Parte 3 — Troubleshooting: Esaurimento Inode & File Cancellati Aperti (Topic 104.2 & 200.1)

### Passo 3.1: Simulare `No space left on device` con spazio libero disponibile (Inode 100%)
```bash
truncate -s 16M /tmp/lpic_lab03/inode_test.img
# Crea un filesystem ext4 con soli 128 inode totali (-N 128)
sudo mkfs.ext4 -F -N 128 /tmp/lpic_lab03/inode_test.img
sudo mkdir -p /mnt/lpic_inode
sudo mount -o loop /tmp/lpic_lab03/inode_test.img /mnt/lpic_inode

# Satura tutti gli inode creando file vuoti da 0 byte
sudo bash -c 'for i in $(seq 1 130); do touch /mnt/lpic_inode/f_$i 2>&1 || break; done'

# Diagnosi: df -h mostra spazio libero (~90%), ma df -i mostra IUse% = 100%!
df -h /mnt/lpic_inode
df -i /mnt/lpic_inode
```

### Passo 3.2: Simulare un file eliminato ma ancora tenuto aperto da un processo (`lsof +L1`)
```bash
# Avvia un processo in background che scrive e tiene aperto un file su /mnt/lpic_app
sudo bash -c 'dd if=/dev/zero of=/mnt/lpic_app/ghost.bin bs=1M count=20 status=none; exec 3</mnt/lpic_app/ghost.bin; sleep 120' &
GHOST_PID=$!
sleep 1

# Elimina il file mentre il processo lo tiene aperto
sudo rm -f /mnt/lpic_app/ghost.bin

# Nota: ls non vede piu' ghost.bin, ma df -h mostra ancora i 20M occupati!
ls -la /mnt/lpic_app/
df -h /mnt/lpic_app
sudo lsof +L1 | grep ghost.bin

# Termina il processo e verifica che lo spazio venga immediatamente liberato
sudo kill "$GHOST_PID" 2>/dev/null || true
sleep 1
df -h /mnt/lpic_app
```

---

## Parte 4 — Dataset di Log e Pipeline GNU/Unix (Topic 103.2, 103.4, 103.7)

Genera un dataset di log di accesso simulato in `/tmp/lpic_lab03/access_sim.log` e risolvi le query tipiche dell'esame LPIC-1:

```bash
cat << 'EOF' > /tmp/lpic_lab03/access_sim.log
192.168.10.15 - - [03/Dec/2026:10:01:12 +0100] "GET /index.html HTTP/1.1" 200 1024
192.168.10.42 - - [03/Dec/2026:10:01:15 +0100] "POST /login HTTP/1.1" 401 512
192.168.10.42 - - [03/Dec/2026:10:01:16 +0100] "POST /login HTTP/1.1" 401 512
10.0.5.88 - - [03/Dec/2026:10:01:19 +0100] "GET /admin HTTP/1.1" 403 256
192.168.10.42 - - [03/Dec/2026:10:01:21 +0100] "POST /login HTTP/1.1" 401 512
192.168.10.15 - - [03/Dec/2026:10:01:25 +0100] "GET /api/v1/users HTTP/1.1" 200 4096
10.0.5.88 - - [03/Dec/2026:10:01:30 +0100] "GET /admin HTTP/1.1" 403 256
192.168.10.99 - - [03/Dec/2026:10:01:35 +0100] "GET /favicon.ico HTTP/1.1" 404 128
EOF

# 1. Classifica degli IP con piu' errori HTTP 4xx (ordinati dal piu' frequente)
grep -E '" 4[0-9]{2} ' /tmp/lpic_lab03/access_sim.log | cut -d' ' -f1 | sort | uniq -c | sort -rn

# 2. Calcolare il totale dei byte trasferiti per richieste HTTP 200 con awk
awk '$9 == 200 { sum += $10 } END { print "Totale byte HTTP 200:", sum }' /tmp/lpic_lab03/access_sim.log

# 3. Estrarre IP e codice di stato riformattati con sed (ERE -E)
sed -E 's/^([0-9.]+).*HTTP\/1\.1" ([0-9]{3}).*/IP=\1 STATUS=\2/' /tmp/lpic_lab03/access_sim.log
```

---

## Pulizia Completa dell'Ambiente di Laboratorio

Esegui questa sequenza in ordine inverso (mount → LV/VG/PV → RAID → loop devices → `/tmp`) per lasciare la VM completamente pulita:

```bash
sudo umount /mnt/lpic_app /mnt/lpic_db /mnt/lpic_inode 2>/dev/null || true
sudo vgchange -an vg_lpic
sudo vgremove -y vg_lpic
sudo pvremove -y /dev/md99
sudo mdadm --stop /dev/md99
for dev in $(losetup -a | grep lpic_lab03 | cut -d: -f1); do
    sudo losetup -d "$dev"
done
sudo rmdir /mnt/lpic_app /mnt/lpic_db /mnt/lpic_snap /mnt/lpic_inode 2>/dev/null || true
rm -rf /tmp/lpic_lab03
```

---

## Checklist di Verifica Finale

- [ ] Hai creato il RAID 5 `/dev/md99` (3 dischi + 1 hot spare) e osservato il failover automatico in `/proc/mdstat` dopo `mdadm --fail`.
- [ ] Hai esteso online `lv_app` (`ext4`) con `lvextend -r` e `lv_db` (`XFS`) con `lvextend` + `xfs_growfs /mnt/lpic_db`.
- [ ] Hai verificato che lo snapshot LVM CoW (`/mnt/lpic_snap`) preservi il contenuto precedente di `config.txt` anche dopo la modifica del volume originale.
- [ ] Hai riprodotto `No space left on device` con spazio libero su `df -h` ma `IUse% = 100%` su `df -i`.
- [ ] Hai individuato il file eliminato ma aperto `ghost.bin (deleted)` tramite `lsof +L1` e verificato il recupero dello spazio alla chiusura del processo.
- [ ] Hai eseguito le pipeline GNU (`grep -E`, `cut`, `sort | uniq -c`, `awk`, `sed -E`) sul dataset `/tmp/lpic_lab03/access_sim.log` e ripulito l'ambiente.
