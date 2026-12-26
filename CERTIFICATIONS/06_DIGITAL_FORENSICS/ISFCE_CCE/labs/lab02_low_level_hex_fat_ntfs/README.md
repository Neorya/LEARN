# Lab 02 — Low-Level Hex Analysis: MBR, FAT32 Cluster Chains & Deleted Files

> **Domini CCE coperti**: Modulo 03 (Hex/ASCII Analysis, Little-Endian, MBR Partition Table, VBR/BPB FAT32, Directory Entries 8.3/LFN, File Eliminati `0xE5`, Slack Space, The Sleuth Kit).
> **Ambiente di esecuzione**: Linux (`/tmp/cce_lab02`) — interamente riproducibile senza privilegi di root (usando `mtools` o Python + `xxd` + The Sleuth Kit).

---

## 1. Obiettivo del Laboratorio

Costruire un'immagine disco partizionata MBR con una partizione **FAT32** reale, crearvi file, eliminarne uno e analizzare **manualmente in Hex** (e poi verificare con The Sleuth Kit):
1. La **Partition Table MBR** (offset `0x1BE`, Partition Type, Starting LBA in Little-Endian, Signature `55 AA`).
2. Il **VBR (Volume Boot Record) FAT32** (Bytes per Sector, Sectors per Cluster, Reserved Sectors, calcolo manuale del Data Area Start LBA).
3. Le **Directory Entry FAT32**, identificando il byte `0xE5` del file eliminato e recuperandone manualmente il contenuto direttamente dai cluster grezzi.
4. Il **File Slack Space** residuo nell'ultimo cluster di un file piccolo.

---

## 2. Prerequisiti

- `python3`, `xxd`, `dd`, `mkfs.vfat` (pacchetto `dosfstools`), `mtools` (`mcopy`, `mdel`, `mdir`) oppure `mount` con `sudo`.
- Opzionale per Dual-Tool Verification: `sleuthkit` (`mmls`, `fsstat`, `fls`, `icat`).

---

## 3. Procedura Passo-Passo

### Step 1 — Creazione di un'Immagine Disco MBR + Partizione FAT32 Reale
Creiamo un'immagine disco da 40 MiB con partizione FAT32 che inizia esattamente a **LBA 2048** (offset `1.048.576` byte):
```bash
mkdir -p /tmp/cce_lab02
cd /tmp/cce_lab02

# 1. Creiamo un'immagine vuota da 40 MiB (81920 settori da 512 byte)
dd if=/dev/zero of=disk_mbr_fat32.raw bs=512 count=81920 status=none

# 2. Scriviamo un MBR valido con 1 partizione FAT32 LBA (Type 0x0C) da LBA 2048 per 79872 settori
python3 - <<'PY'
import struct
with open("disk_mbr_fat32.raw", "r+b") as f:
    # Partition Entry #1 a offset 0x1BE (446):
    # Boot=0x80, CHS_start=00 00 00, Type=0x0C (FAT32 LBA), CHS_end=00 00 00, LBA_start=2048, Sectors=79872
    entry1 = struct.pack("<B3sB3sII", 0x80, b"\x00\x00\x00", 0x0C, b"\x00\x00\x00", 2048, 79872)
    f.seek(446)
    f.write(entry1)
    f.seek(510)
    f.write(b"\x55\xAA")
print("MBR scritto con successo.")
PY

# 3. Formattiamo la partizione (offset 2048*512 = 1048576) in FAT32 tramite immagine temporanea
dd if=/dev/zero of=part1.fat32 bs=512 count=79872 status=none
mkfs.vfat -F 32 -n "CCE_LAB02" -s 8 part1.fat32 > /dev/null

# 4. Popoliamo la partizione con mtools (senza bisogno di sudo/mount!)
echo "Documento attivo: Piano operativo Q3." > active.txt
echo "SEGRETO_ELIMINATO: Password archivio = ForensicsCCE2026!" > secret.txt
mcopy -i part1.fat32 active.txt ::/ACTIVE.TXT
mcopy -i part1.fat32 secret.txt ::/SECRET.TXT

# 5. Eliminiamo SECRET.TXT (imposta 0xE5 nella directory entry e azzera la FAT chain!)
mdel -i part1.fat32 ::/SECRET.TXT

# 6. Inseriamo la partizione popolata nell'immagine disco a LBA 2048
dd if=part1.fat32 of=disk_mbr_fat32.raw bs=512 seek=2048 conv=notrunc status=none
```

### Step 2 — Analisi Manuale in Hex dell'MBR (Offset `0x1BE` – `0x1FF`)
```bash
xxd -s 446 -l 66 /tmp/cce_lab02/disk_mbr_fat32.raw
```
**Come leggere l'output Hex (verifica manuale CCE)**:
```text
000001be: 8000 0000 0c00 0000 0008 0000 0038 0100  .............8..
...
000001f0: 0000 0000 0000 0000 0000 0000 0000 55aa  ..............U.
```
- `80`: Partizione avviabile (*Active*).
- `0c`: Partition Type `0x0C` = **FAT32 (LBA)**.
- `00 08 00 00` (Little-Endian) -> `0x00000800` = **LBA 2048** (offset $2048 \times 512 = 1.048.576$ byte).
- `00 38 01 00` (Little-Endian) -> `0x00013800` = **79.872 settori**.
- `55 aa`: Boot signature valida a `0x1FE`.

### Step 3 — Analisi Manuale del VBR FAT32 (LBA 2048 = Byte `1048576`)
```bash
xxd -s 1048576 -l 64 /tmp/cce_lab02/disk_mbr_fat32.raw
```
Verifica i campi del BPB:
- Offset `+0x0B` (2 byte LE): `00 02` -> **512 byte/settore**.
- Offset `+0x0D` (1 byte): `08` -> **8 settori/cluster** (Cluster Size = **4096 byte**).
- Offset `+0x0E` (2 byte LE): `20 00` -> **32 Reserved Sectors**.
- Offset `+0x10` (1 byte): `02` -> **2 FATs**.
- Offset `+0x24` (4 byte LE): **Sectors per FAT** (es. `4e 00 00 00` = 78 settori; calcoliamolo dinamicamente con Python sotto!).

### Step 4 — Calcolo Automatico del Data Area Start & Ispezione Root Directory (Cluster 2)
```bash
python3 - <<'PY'
import struct
with open("/tmp/cce_lab02/disk_mbr_fat32.raw", "rb") as f:
    part_start = 2048
    f.seek(part_start * 512)
    vbr = f.read(512)
    bps = struct.unpack_from("<H", vbr, 0x0B)[0]
    spc = vbr[0x0D]
    rsvd = struct.unpack_from("<H", vbr, 0x0E)[0]
    nfats = vbr[0x10]
    spf = struct.unpack_from("<I", vbr, 0x24)[0]
    root_cluster = struct.unpack_from("<I", vbr, 0x2C)[0]
    data_start_lba = part_start + rsvd + (nfats * spf)
    root_lba = data_start_lba + (root_cluster - 2) * spc

    print(f"Bytes/Sector={bps}, Sectors/Cluster={spc}, Reserved={rsvd}, NumFATs={nfats}, Sectors/FAT={spf}")
    print(f"Data Area Start LBA = {data_start_lba} (Root Dir Cluster {root_cluster} -> LBA {root_lba})")

    # Leggiamo le prime 8 directory entry da 32 byte nella Root Directory
    f.seek(root_lba * 512)
    for i in range(8):
        entry = f.read(32)
        if entry[0] == 0x00:
            break
        status = "DELETED (0xE5)" if entry[0] == 0xE5 else "ACTIVE"
        name = entry[0:11].decode("ascii", errors="replace")
        attr = entry[11]
        cl_hi = struct.unpack_from("<H", entry, 20)[0]
        cl_lo = struct.unpack_from("<H", entry, 26)[0]
        cluster = (cl_hi << 16) | cl_lo
        size = struct.unpack_from("<I", entry, 28)[0]
        print(f"Entry #{i}: [{status}] Name='{name}' Attr=0x{attr:02X} StartCluster={cluster} Size={size}B")
        if status.startswith("DELETED") and cluster >= 2:
            file_lba = data_start_lba + (cluster - 2) * spc
            pos = f.tell()
            f.seek(file_lba * 512)
            recovered = f.read(size)
            print(f"   >>> RECUPERO MANUALE DA LBA {file_lba}: {recovered.decode('utf-8', errors='replace').strip()}")
            f.seek(pos)
PY
```

### Step 5 — Dual-Tool Verification con The Sleuth Kit (se installato)
```bash
if command -v mmls >/dev/null 2>&1; then
    mmls /tmp/cce_lab02/disk_mbr_fat32.raw
    fsstat -o 2048 /tmp/cce_lab02/disk_mbr_fat32.raw | head -n 30
    fls -r -p -o 2048 /tmp/cce_lab02/disk_mbr_fat32.raw
else
    echo "Sleuthkit non installato: analisi manuale Python/Hex già completata con successo."
fi
```

---

## 4. Verifica Finale

Il laboratorio è superato quando:
1. Hai decodificato manualmente `Starting LBA = 2048` e `Type = 0x0C` dai byte grezzi dell'MBR.
2. Lo script ha calcolato correttamente `Data Area Start LBA` a partire dal VBR FAT32.
3. Hai individuato la directory entry marcata **`0xE5`** (`_ECRET  TXT`) e recuperato la stringa `SEGRETO_ELIMINATO: Password archivio = ForensicsCCE2026!` direttamente dal cluster di unallocated space, verificando che i byte residui nel cluster da 4096 byte costituiscono il **File Slack**.
