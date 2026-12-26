# Capitolo 03 — Storage Locale, LVM, Filesystem, NFS e Autofs

Lo storage rappresenta oltre un quarto del punteggio complessivo dell'esame **RHCSA EX200** (*Configure local storage* + *Create and configure file systems*). È anche il dominio in cui un singolo errore in `/etc/fstab` può impedire al nodo di riavviarsi — bloccando l'intero grading. In questo capitolo esploriamo l'intero stack di storage di RHEL 9 con precisione chirurgica.

---

## 1. Partizionamento Dischi: MBR vs GPT

Prima di creare filesystem o volumi LVM, un disco a blocchi (`/dev/vdb`, `/dev/sdb`, `/dev/nvme0n1`) viene suddiviso in partizioni secondo uno schema di partizionamento.

| Caratteristica | MBR (Master Boot Record / `msdos`) | GPT (GUID Partition Table) |
| :--- | :--- | :--- |
| **Dimensione massima disco** | **2 TiB** (indirizzamento 32-bit LBA) | **8 ZiB** (indirizzamento 64-bit LBA) |
| **Numero max partizioni** | 4 primarie (oppure 3 primarie + 1 estesa con partizioni logiche) | **128 partizioni** native (nessun bisogno di estese/logiche) |
| **Ridondanza tabella** | Nessuna (solo primi 512 byte) | **Copia di backup** alla fine del disco + checksum CRC32 |
| **Tool consigliato RHEL 9** | `fdisk`, `parted` | `gdisk`, `parted`, `fdisk` (moderno supporta entrambi) |
| **Codice tipo LVM / Swap** | `8e` (LVM), `82` (Linux Swap) | `8e00` in `gdisk` / `lvm` in `parted`, `8200` (Swap) |

### 1.1 Comandi di Ispezione e Partizionamento
```bash
# Vista ad albero di dischi, partizioni, LVM, UUID e mountpoint
lsblk -f
lsblk -o NAME,SIZE,TYPE,FSTYPE,UUID,MOUNTPOINT

# Mostra tabelle delle partizioni esistenti
parted -l
fdisk -l /dev/vdb
```

**Esempio con `parted` (non interattivo, ideale per script e velocità all'esame):**
```bash
# 1. Inizializza etichetta GPT sul disco /dev/vdb (ATTENZIONE: cancella tabella esistente!)
parted -s /dev/vdb mklabel gpt

# 2. Crea partizione 1 da 2 GiB per LVM
parted -s /dev/vdb mkpart primary 1MiB 2049MiB
parted -s /dev/vdb set 1 lvm on

# 3. Crea partizione 2 da 512 MiB per Swap
parted -s /dev/vdb mkpart primary linux-swap 2049MiB 2561MiB

# 4. Forza il kernel e udev a rileggere la tabella partizioni IMMEDIATAMENTE
udevadm settle
partprobe /dev/vdb
```

> [!TIP]
> Perché partire da `1MiB` invece che da `0%` o settore `1`? L'allineamento a `1MiB` (settore 2048) garantisce l'allineamento ottimale ai blocchi fisici 4K degli SSD e degli array SAN, evitando penalità di performance e warning di `parted`.

---

## 2. Logical Volume Manager (LVM) Completo

LVM astrae lo storage fisico in un pool flessibile che permette di ridimensionare volumi, aggiungere dischi a caldo e creare snapshot senza ripartizionare.

```mermaid
flowchart TD
    D1["/dev/vdb1 (Partizione 2 GiB)"] --> PV1["Physical Volume (PV)"]
    D2["/dev/vdc1 (Partizione 2 GiB)"] --> PV2["Physical Volume (PV)"]
    PV1 --> VG["Volume Group: vg_data (PE Size = 16 MiB, Totale 4 GiB)"]
    PV2 --> VG
    VG --> LV1["Logical Volume: lv_web (1.5 GiB -> XFS /var/www)"]
    VG --> LV2["Logical Volume: lv_db (1 GiB -> ext4 /srv/db)"]
    VG --> LV3["Logical Volume: lv_swap (512 MiB -> swap)"]
```

### 2.1 Concetti Chiave: Physical Extent (PE)
Quando crei un Volume Group (`vgcreate`), lo spazio viene suddiviso in blocchi di dimensione fissa chiamati **Physical Extent (PE)** (default **4 MiB**). All'esame EX200 spesso viene chiesto esplicitamente: *"Crea un Volume Group `datastore` con extent size di `16M` e un Logical Volume `database` di `50` extents"*.
- `50 extents × 16 MiB = 800 MiB`. Usa sempre `-l 50` (minuscolo = numero di extents) invece di `-L 800M` (maiuscolo = dimensione in byte/MiB/GiB)!

### 2.2 Creazione Stack LVM da Zero
```bash
# 1. Inizializza i Physical Volumes
pvcreate /dev/vdb1 /dev/vdc1
pvs && pvdisplay

# 2. Crea il Volume Group con Physical Extent size (-s) di 16 MiB
vgcreate -s 16M datastore /dev/vdb1 /dev/vdc1
vgs && vgdisplay datastore

# 3. Crea un Logical Volume di esattamente 50 extents (-l)
lvcreate -n database -l 50 datastore

# Oppure crea un LV di 1.5 GiB (-L) o usa il 100% dello spazio libero rimasto (-l 100%FREE)
lvcreate -n webapp -L 1.5G datastore
lvcreate -n logs -l 100%FREE datastore

# Verifica percorso device mapper (equivalenti):
# /dev/datastore/database  <-->  /dev/mapper/datastore-database
lvs && lvdisplay
```

### 2.3 Estensione Online di LV e Filesystem (XFS e ext4)
Se il Volume Group ha ancora spazio libero (`vgs` mostra `VFree > 0`), puoi estendere il Logical Volume **e il filesystem sottostante in un solo comando sicuro** con il flag **`-r` (`--resizefs`)**:

```bash
# Estende lv_web portandolo alla dimensione TOTALE di 2G e ridimensiona XFS/ext4 automaticamente
lvextend -r -L 2G /dev/datastore/webapp

# Oppure AGGIUNGE (+500M) allo spazio attuale
lvextend -r -L +500M /dev/datastore/webapp

# Se invece il VG è pieno, prima aggiungi un nuovo PV al VG:
pvcreate /dev/vdd1
vgextend datastore /dev/vdd1
lvextend -r -l +100%FREE /dev/datastore/webapp
```

Se hai già eseguito `lvextend` **senza `-r`**, devi espandere manualmente il filesystem:
- **XFS** (solo online, richiede il **mountpoint**, NON il device):
  ```bash
  xfs_growfs /mnt/webapp
  ```
- **ext4** (online o offline, richiede il **device**):
  ```bash
  resize2fs /dev/datastore/database
  ```

### 2.4 Riduzione Sicura di un Logical Volume (SOLO ext4!)
> [!CAUTION]
> **XFS NON PUÒ ESSERE RIDOTTO (SHRUNK)!** Se all'esame devi ridurre un volume, sarà quasi certamente **ext4** (se fosse XFS dovresti fare backup, distruggere/ricreare il LV più piccolo, formattare e ripristinare). Inoltre, ridurre un LV ext4 **richiede lo smontaggio (`umount`)** e l'ordine inverso rispetto all'estensione: prima `e2fsck`, poi `resize2fs`, infine `lvreduce` — oppure direttamente **`lvreduce -r`** che fa tutto automaticamente nell'ordine sicuro!

```bash
# 1. Smonta il filesystem ext4 (verifica con lsof/fuser che non sia occupato)
umount /mnt/database

# 2. Metodo sicuro tutto-in-uno (-r chiama e2fsck e resize2fs PRIMA di tagliare il LV!)
lvreduce -r -L 500M /dev/datastore/database

# 3. Rimonta e verifica
mount /mnt/database
df -hT /mnt/database
```

### 2.5 Swap su Partizione o Logical Volume
Lo spazio di swap può risiedere su una partizione dedicata, un Logical Volume o un file di swap.

```bash
# Crea LV di 512 MiB per swap
lvcreate -n lv_swap -L 512M vg_data

# Formatta come area di swap (stampa anche l'UUID!)
mkswap /dev/vg_data/lv_swap

# Aggiungi a /etc/fstab usando l'UUID (ottenuto con blkid /dev/vg_data/lv_swap)
# UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  none  swap  defaults  0 0

# Attiva immediatamente tutte le aree di swap in /etc/fstab
swapon -a

# Verifica
swapon --show
free -h

# Nota avanzata: priorità di swap (valore più alto = usata per prima)
# In /etc/fstab: UUID=...  none  swap  defaults,pri=10  0 0
```

### 2.5.1 Controllo e Riparazione Filesystem (`xfs_repair` vs `e2fsck`)
In caso di filesystem corrotto (sempre su filesystem **smontato**!):
```bash
# XFS (su device smontato)
umount /mnt/webapp
xfs_repair /dev/datastore/webapp

# ext4 (su device smontato; -f forza il check, -y risponde sì automaticamente)
umount /mnt/database
e2fsck -fy /dev/datastore/database
```

### 2.6 Concetti Avanzati: Thin Provisioning, VDO e Stratis
- **LVM Thin Provisioning**: permette di sovra-allocare (*over-provision*) volumi logici rispetto allo spazio fisico reale usando un `thin-pool` (`lvcreate -T vg/thinpool -L 10G`, poi `lvcreate -V 50G -T vg/thinpool -n thinvol`). Lo spazio fisico viene consumato solo quando i dati vengono effettivamente scritti.
- **LVM-VDO (Virtual Data Optimizer)**: su RHEL 9 VDO è integrato direttamente in LVM (`lvmvdo`, pacchetto `vdo` + `kmod-kvdo`) e offre **deduplicazione** e **compressione** inline a livello di blocco (`lvcreate --type vdo --name vdo_lv --size 5G --virtualsize 20G vg_data`).
- **Stratis**: gestore di storage locale di nuova generazione su RHEL 9 (pacchetti `stratisd`, `stratis-cli`) che combina LVM thin provisioning e XFS in un unico layer automatizzato:
  ```bash
  systemctl enable --now stratisd
  stratis pool create mypool /dev/vdb
  stratis filesystem create mypool myfs
  # In /etc/fstab per Stratis è OBBLIGATORIA l'opzione:
  # UUID=... /mnt/stratis xfs defaults,x-systemd.requires=stratisd.service 0 0
  ```

---

## 3. Filesystem (`xfs`, `ext4`, `vfat`) e `/etc/fstab` Sicuro

### 3.1 Creazione e Confronto Filesystem
| Filesystem | Comando Formattazione | Estensione Online | Riduzione | Label | Note RHEL 9 |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **XFS** | `mkfs.xfs /dev/vg/lv` | Sì (`xfs_growfs`) | **No** | `xfs_admin -L label` | Default RHEL 9; altissime prestazioni su file grandi e I/O parallelo |
| **ext4** | `mkfs.ext4 /dev/vg/lv` | Sì (`resize2fs`) | **Sì** (offline) | `e2label` / `tune2fs -L` | Molto versatile; unica scelta standard se serve shrink |
| **vfat** | `mkfs.vfat /dev/vdb1` | No | No | `fatlabel` | Usato per partizioni EFI (ESP) e interoperabilità Windows |

### 3.2 Anatomia di `/etc/fstab`
Ogni riga di `/etc/fstab` contiene **6 campi**:
```text
<Dispositivo / UUID / LABEL>   <Mountpoint>   <FSType>   <Opzioni>   <Dump>   <Fsck Pass>
```

Esempio realistico e completo di `/etc/fstab`:
```text
UUID=6c4a12ef-98b2-4e11-a001-123456789abc  /             xfs   defaults                0 0
UUID=a1b2c3d4-1111-2222-3333-444455556666  /mnt/data     ext4  defaults,noatime        0 2
UUID=99887766-aaaa-bbbb-cccc-ddddeeeeffff  none          swap  defaults                0 0
server.example.com:/exports/share          /mnt/nfs      nfs   defaults,_netdev,nofail 0 0
```

Opzioni critiche da conoscere:
- **Usa sempre `UUID=...`** (ottenuto con `blkid /dev/...`), mai `/dev/sdb1`, perché i nomi dei device possono cambiare ordine al reboot.
- **`_netdev`**: obbliga `systemd` ad attendere che la rete sia attiva prima di montare filesystem di rete (NFS/iSCSI).
- **`nofail`**: impedisce al sistema di bloccarsi in *emergency mode* al boot se il dispositivo o il server NFS non fosse raggiungibile.
- **Colonna 6 (`fsck`)**: `0` per XFS, swap e NFS (XFS non usa `fsck` al boot); `1` per `/` ext4; `2` per altri filesystem ext4.

> [!IMPORTANT]
> **Regola salvavita dopo OGNI modifica a `/etc/fstab`**:
> ```bash
> systemctl daemon-reload
> mount -a
> ```
> Se `mount -a` non restituisce alcun errore (exit code `0`) e `findmnt --verify` è pulito, il sistema si riavvierà senza problemi! Se `mount -a` dà errore, **non riavviare mai** prima di aver corretto `/etc/fstab`.

---

## 4. NFS Client e **Autofs** (Mappe Dirette, Indirette e Wildcard)

All'esame EX200, uno dei task più classici e ad alto punteggio è: *"Configura `autofs` in modo che la home directory dell'utente remoto `ldapuser1` (o tutti gli utenti in `/rhome/*`) venga montata automaticamente da `nfs.example.com:/rhome/ldapuser1` su `/rhome/ldapuser1` al momento del login"*.

### 4.1 Perché `autofs` invece di `/etc/fstab` per NFS?
Con `/etc/fstab`, un mount NFS resta montato permanentemente e può rallentare il boot o bloccare i processi se il server NFS cade. Con **`autofs`**:
- Il filesystem viene montato **on-demand** solo quando un utente/processo accede alla directory.
- Viene **smontato automaticamente** dopo un periodo di inattività (default 300 secondi).
- Anche utenti non privilegiati possono attivare il mount trasparentemente.

### 4.2 Installazione e Verifica Export NFS
```bash
dnf install -y autofs nfs-utils
systemctl enable --now autofs

# (Opzionale) Scopri gli export disponibili sul server NFS
showmount -e nfs.example.com
```

### 4.3 Struttura di `autofs`: Master Map + Map Files
`autofs` legge `/etc/auto.master` e tutti i file `*.autofs` dentro **`/etc/auto.master.d/`** (metodo consigliato su RHEL 9 perché pulito e modulare).

#### Tipo 1: Mappa Indiretta (con Wildcard `*` e `&`) — **LA PIÙ FREQUENTE ALL'EX200**
Obiettivo: montare automaticamente `/rhome/<utente>` da `nfs.example.com:/rhome/<utente>` per qualsiasi utente.

1. Crea `/etc/auto.master.d/rhome.autofs`:
   ```text
   /rhome    /etc/auto.rhome
   ```
2. Crea `/etc/auto.rhome`:
   ```text
   *    -rw,sync,fstype=nfs4    nfs.example.com:/rhome/&
   ```
   - `*` (chiave wildcard): corrisponde a qualsiasi sottodirectory richiesta dentro `/rhome/` (es. `/rhome/remoteuser1`).
   - `&` (sostituzione chiave): viene sostituito automaticamente dal nome della chiave (`remoteuser1`), generando `nfs.example.com:/rhome/remoteuser1`.

#### Tipo 2: Mappa Diretta (`/-`)
Usata quando il mountpoint finale deve essere un percorso assoluto arbitrario (es. `/mnt/docs/project`) senza che `autofs` prenda possesso dell'intera directory padre `/mnt/docs`:

1. Crea `/etc/auto.master.d/direct.autofs`:
   ```text
   /-    /etc/auto.direct
   ```
2. Crea `/etc/auto.direct`:
   ```text
   /mnt/docs/project    -ro,sync    nfs.example.com:/exports/project
   ```

#### Attivazione e Verifica
```bash
systemctl enable --now autofs
systemctl restart autofs

# Test immediato: accedendo alla directory, autofs monta al volo!
su - remoteuser1 -c "pwd && ls -la"
# Oppure verifica con mount / df
mount | grep rhome
```

> [!WARNING]
> **Non creare manualmente le sottodirectory gestite da una mappa indiretta** e non mettere file locali dentro `/rhome`! Quando `autofs` controlla `/rhome`, nasconde qualsiasi contenuto locale preesistente in `/rhome`. La directory padre `/rhome` viene creata automaticamente da `autofs` (ma crearla vuota con `mkdir -p /rhome` non danneggia). Inoltre, se il task dice *"l'utente `remoteuser1` ha già la sua home su NFS ma l'utente va creato localmente senza creare file locali nella home"*, usa `useradd -M -d /rhome/remoteuser1 remoteuser1` (`-M` = non creare la home directory localmente!).

---

## 5. Trappole d'Esame EX200

1. **Non eseguire `mount -a` e `systemctl daemon-reload` dopo aver editato `/etc/fstab`**: un typo nell'UUID o nelle opzioni manda il nodo in *emergency mode* al reboot del grader (0 punti sull'intero nodo!).
2. **Dimenticare `-r` in `lvextend` o `lvreduce`**: il Logical Volume cresce/diminuisce in `lvs`, ma `df -h` mostra ancora la vecchia dimensione del filesystem! Verifica sempre **sia `lvs` sia `df -h`**.
3. **Tentare di ridurre XFS**: XFS non supporta shrink. Controlla sempre `lsblk -f` o `df -T` prima di toccare un LV.
4. **Confondere `-L` (dimensione) con `-l` (numero di extents)** in `lvcreate`/`lvextend`: se l'esame chiede *50 extents da 16 MiB*, usa `vgcreate -s 16M` e `lvcreate -l 50`.
5. **Creare una swap senza `swapon -a` o senza `/etc/fstab`**: senza riga in `/etc/fstab`, la swap scompare al reboot.
6. **In `autofs`, sbagliare l'estensione del file in `/etc/auto.master.d/`**: `/etc/auto.master` include `+dir:/etc/auto.master.d`, che carica **solo i file terminanti in `.autofs`**! Un file chiamato `/etc/auto.master.d/rhome.conf` verrà silenziosamente ignorato!
7. **Dimenticare `autofs` abilitato al boot**: controlla sempre `systemctl is-enabled autofs` e `systemctl is-active autofs`.
