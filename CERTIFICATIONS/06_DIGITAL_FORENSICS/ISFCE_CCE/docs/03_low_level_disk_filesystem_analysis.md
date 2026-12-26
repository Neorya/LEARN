# 03 — Low-Level Disk & File System Analysis

> **Peso indicativo d'esame**: ~25% (cuore tecnico dell'esame scritto e dei 3 Practical Test Media CCE).
> **Obiettivo**: Saper leggere e interpretare manualmente in esadecimale MBR, GPT, VBR, strutture FAT12/16/32 (cluster chain e directory entry) e record NTFS MFT (resident vs non-resident, data runs, timestamp `$SI` vs `$FN`, Slack Space).

---

## 1. Analisi Hex/ASCII e Endianness

In informatica forense a basso livello, i dati su dischi x86/x64 (MBR, FAT, NTFS) sono memorizzati quasi esclusivamente in formato **Little-Endian** (il byte meno significativo si trova all'offset di memoria più basso).

### Conversione Little-Endian (Esempio Pratico d'Esame)
Supponiamo di leggere i 4 byte del campo *Starting LBA* in una Partition Entry MBR:
- Byte su disco (Hex): `00 08 00 00`
- Inversione in ordine Big-Endian (valore numerico): `0x00000800`
- Conversione in decimale: $8 \times 16^2 = 2048$ (settore LBA `2048`, ovvero offset $2048 \times 512 = 1.048.576$ byte = **1 MiB**).

Altro esempio — dimensione file (4 byte): `4A 2B 01 00` -> `0x00012B4A` -> $76.618$ byte.

> **Trappola d'esame**: Le stringhe ASCII/UTF-16LE e i **magic bytes** (es. `FF D8 FF E0` per JPEG, `25 50 44 46` per `%PDF`) si leggono **da sinistra a destra** nell'ordine in cui appaiono; invece i campi numerici multi-byte di MBR, FAT, NTFS e timestamp Windows (`FILETIME` 64-bit) si leggono in **Little-Endian**.

---

## 2. Schemi di Partizionamento: MBR vs GPT

### Master Boot Record (MBR) — Settore LBA 0 (512 byte)
```
+-----------------------------------------------------------------------+
| Offset 0x000 - 0x1BD (446 byte) : Bootstrap Code (Bootloader)         |
+-----------------------------------------------------------------------+
| Offset 0x1BE - 0x1CD (16 byte)  : Partition Table Entry #1            |
| Offset 0x1CE - 0x1DD (16 byte)  : Partition Table Entry #2            |
| Offset 0x1DE - 0x1ED (16 byte)  : Partition Table Entry #3            |
| Offset 0x1EE - 0x1FD (16 byte)  : Partition Table Entry #4            |
+-----------------------------------------------------------------------+
| Offset 0x1FE - 0x1FF (2 byte)   : Boot Signature = 0x55 0xAA          |
+-----------------------------------------------------------------------+
```

#### Struttura di una singola Partition Entry MBR (16 byte)
| Offset Relativo | Dimensione | Campo | Note Forensi |
| :---: | :---: | :--- | :--- |
| `0x00` | 1 byte | Bootable Flag | `0x80` = attiva/avviabile, `0x00` = non avviabile |
| `0x01–0x03` | 3 byte | Starting CHS | Legacy |
| `0x04` | 1 byte | **Partition Type** | `0x07`=NTFS/exFAT, `0x0B`/`0x0C`=FAT32, `0x05`/`0x0F`=Extended, `0x83`=Linux, `0xEE`=GPT Protective |
| `0x05–0x07` | 3 byte | Ending CHS | Legacy |
| `0x08–0x0B` | 4 byte | **Starting LBA** (LE) | Settore iniziale della partizione (limite MBR: $2^{32} \times 512\text{B} = 2\text{ TiB}$) |
| `0x0C–0x0F` | 4 byte | **Total Sectors** (LE) | Numero totale di settori nella partizione |

### GUID Partition Table (GPT) — Standard UEFI
Supera il limite dei 2 TiB e delle 4 partizioni primarie:
- **LBA 0**: *Protective MBR* (tipo partizione `0xEE`) per impedire a vecchi tool MBR di sovrascrivere il disco.
- **LBA 1**: *Primary GPT Header* — firma ASCII **`EFI PART`** (`45 46 49 20 50 41 52 54`), contiene CRC32 dell'header e della partition array.
- **LBA 2 – LBA 33**: *Partition Entry Array* (fino a **128 partizioni** standard, 128 byte ciascuna, con Partition Type GUID, Unique Partition GUID, Starting/Ending LBA a 64 bit e nome UTF-16LE).
- **Ultimi 33 settori del disco**: *Backup GPT Array + Backup GPT Header* (fondamentali per recuperare partizioni se il GPT primario è stato cancellato o danneggiato!).

```bash
# Analisi rapida della tabella delle partizioni con The Sleuth Kit
mmls /tmp/evidence.raw
```

---

## 3. File System FAT (FAT12 / FAT16 / FAT32)

Il file system FAT è composto da **3 regioni sequenziali** a partire dal primo settore della partizione (**VBR — Volume Boot Record**):

```
[ Reserved Area (VBR + FSInfo + Backup VBR) ] -> [ FAT Area (FAT1 + FAT2) ] -> [ Data Area (Cluster 2..N) ]
```

### Campi Chiave del VBR / BPB (BIOS Parameter Block) FAT32
| Offset VBR | Dimensione | Campo | Significato |
| :---: | :---: | :--- | :--- |
| `0x03` | 8 byte | OEM Name | es. `MSDOS5.0`, `mkfs.fat` |
| `0x0B` | 2 byte | **Bytes per Sector** (LE) | Tipicamente `0x0200` = 512 byte |
| `0x0D` | 1 byte | **Sectors per Cluster** | Potenza di 2 (es. `0x08` = 8 settori = 4096B) |
| `0x0E` | 2 byte | **Reserved Sectors** (LE) | Numero settori prima di FAT1 (es. `0x0020` = 32) |
| `0x10` | 1 byte | **Number of FATs** | Quasi sempre `0x02` (FAT1 + copia FAT2) |
| `0x24` | 4 byte | **Sectors per FAT** (FAT32, LE) | Dimensione di ciascuna tabella FAT in settori |
| `0x2C` | 4 byte | **Root Directory Cluster** (LE) | Tipicamente Cluster `2` (`0x02 00 00 00`) |
| `0x1FE` | 2 byte | Signature | `0x55 0xAA` |

### Formula Forense di Calcolo LBA di un Cluster FAT32
$$\text{DataAreaStartLBA} = \text{PartitionStartLBA} + \text{ReservedSectors} + (\text{NumFATs} \times \text{SectorsPerFAT})$$
$$\text{ClusterLBA}(C) = \text{DataAreaStartLBA} + (C - 2) \times \text{SectorsPerCluster}$$
*(I cluster 0 e 1 sono riservati; il primo cluster dati allocabile è sempre il **Cluster 2**).*

### FAT Table & Cluster Chains
Ogni entry nella FAT32 occupa **4 byte (32 bit, di cui 28 usati)** e punta al cluster successivo del file:
- `0x00000000`: cluster libero (*unallocated*).
- `0x00000003`: il file continua al cluster 3.
- `0x0FFFFFF8` – `0x0FFFFFFF`: **EOF (End of File)**, ultimo cluster del file.
- `0x0FFFFFF7`: **Bad Cluster**.

### Directory Entry FAT (32 byte — Formato 8.3 e LFN)
Ogni file/cartella ha una entry standard da 32 byte:
- `0x00–0x0A` (11 byte): Nome file 8.3 (8 nome + 3 estensione). **Se il file viene eliminato, il primo byte (`0x00`) viene sovrascritto con `0xE5`**, mentre il resto del nome, la dimensione e (su FAT16) il cluster iniziale restano intatti!
- `0x0B` (1 byte): Attributi (`0x01`=Read-Only, `0x02`=Hidden, `0x04`=System, `0x08`=Volume Label, `0x10`=Directory, `0x20`=Archive, **`0x0F`=Long File Name / LFN**).
- `0x14–0x15` (2 byte): **High 16 bits** del cluster iniziale (solo FAT32).
- `0x1A–0x1B` (2 byte): **Low 16 bits** del cluster iniziale.
- `0x1C–0x1F` (4 byte): Dimensione esatta del file in byte (LE).

> **Trappola d'esame (FAT32 Deleted Files)**: Quando un file viene eliminato su **FAT32** da Windows, il SO non solo imposta il primo byte a `0xE5` e azzera la cluster chain nella FAT, ma **azzera anche i 2 byte High Cluster (`0x14–0x15`)** nella directory entry! Su volumi grandi (>65.535 cluster), questo significa che i soli 2 byte Low Cluster non bastano a ritrovare il file senza carving o ricostruzione dell'offset superiore.

---

## 4. File System NTFS e Master File Table (MFT)

In **NTFS**, *tutto è un file*, inclusi i metadati del file system (`$MFT`, `$LogFile`, `$Bitmap`, `$Boot`, `$UsnJrnl`). Ogni file o cartella ha almeno un record da **1024 byte** all'interno di `$MFT`.

### Header del Record MFT (primi 48–56 byte)
- `0x00–0x03`: Firma ASCII **`FILE`** (`46 49 4C 45`) — (oppure `BAAD` se corrotto).
- `0x16–0x17`: **Flags** (2 byte LE):
  - `0x00 00`: file **eliminato** (inattivo)
  - `0x01 00`: file **attivo** (in use)
  - `0x02 00`: directory **eliminata**
  - `0x03 00`: directory **attiva**

### Attributi Principali di un Record MFT
| Tipo Hex | Nome Attributo | Contenuto Forense Chiave |
| :---: | :--- | :--- |
| `0x10` | **`$STANDARD_INFORMATION` (`$SI`)** | 4 timestamp MACB (Created, Modified, MFT Modified, Accessed), permessi DOS, Owner ID. **Facilmente alterabile da tool timestomping** (es. `timestomp`, `SetFileTime` API). |
| `0x30` | **`$FILE_NAME` (`$FN`)** | Nome file UTF-16LE, Parent Directory MFT Reference, 4 timestamp MACB. **Aggiornato solo dal kernel NTFS** (difficile da falsificare in user-space). |
| `0x80` | **`$DATA`** | Contenuto del file. Può essere **Resident** (piccoli file < ~700 byte memorizzati direttamente dentro il record MFT da 1024B!) o **Non-Resident** (puntatori a cluster esterni tramite **Data Runs**). |
| `0x90` / `0xA0` | `$INDEX_ROOT` / `$INDEX_ALLOCATION` | Contenuto delle directory (B-tree dei file figli). |

> **Trappola d'esame (Timestomping Detection)**: Se il timestamp `Created` in `$STANDARD_INFORMATION` è **anteriore** al timestamp `Created` in `$FILE_NAME` (oppure i sub-secondi di `$SI` sono esattamente `.0000000`), è un fortissimo indicatore di **Timestomping** (manipolazione anti-forense dei timestamp)! Nota però che una normale copia di file su NTFS aggiorna `$FN` Created al momento della copia lasciando `$SI` Modified al valore originale: analizza sempre entrambi i set di timestamp insieme.

### Decodifica Manuale di un Data Run (Attributo `$DATA` Non-Resident)
Quando un file supera ~700 byte, il flag *Non-Resident* (offset `+0x08` dell'attributo) vale `0x01` e l'attributo contiene una sequenza di **Data Runs** (*Runlist*):

Esempio reale in Hex: `32 20 00 40 01 00 00` (terminato da `0x00`)
1. **Header byte**: `0x32` -> si divide in due nibble:
   - Nibble basso (`2`): **2 byte** per la lunghezza (*cluster count*).
   - Nibble alto (`3`): **3 byte** per l'offset iniziale (*starting cluster*, signed LE).
2. **Cluster Count** (2 byte LE): `20 00` -> `0x0020` = **32 cluster**.
3. **Starting Cluster Offset** (3 byte LE): `40 01 00` -> `0x000140` = **Cluster 320**.
4. **Significato**: il file occupa **32 cluster contigui a partire dal Cluster 320** (da 320 a 351).
5. Se segue un secondo Data Run, il suo offset è **relativo** (signed) allo starting cluster del run precedente!

### Alternate Data Streams (ADS)
NTFS consente a un file di avere più attributi `$DATA`: uno anonimo (default) e uno o più con nome (es. `documento.txt:segreto.exe`).
- Artefatto forense classico: `Zone.Identifier` (`file.pdf:Zone.Identifier`) creato da browser/client Windows, che registra `ZoneId=3` (Internet), `ReferrerUrl` e `HostUrl` da cui il file è stato scaricato!

---

## 5. Slack Space e Unallocated Space

```
|<-------------------- 1 Cluster (es. 4096 byte = 8 settori da 512B) -------------------->|
|======== File Reale (es. 1200 byte) ========|..RAM Slack..|........ File Slack .........|
|<-- Sett. 0 (512B) -->|<-- Sett. 1 -->|<S.2>|             |<---- Settori 3..7 --------->|
```

- **File Slack (Cluster Slack)**: spazio inutilizzato tra la fine logica del file (EOF) e la fine fisica dell'ultimo cluster allocato. Può contenere frammenti di file precedentemente eliminati!
- **RAM Slack**: porzione dal termine logico del file alla fine dell'ultimo settore (512B). Sui sistemi Windows moderni viene azzerata (`0x00`), ma su vecchi OS (Windows 95/98) conteneva residui della RAM.
- **Volume Slack**: spazio tra la fine del file system e la fine della partizione.
- **Unallocated Space**: cluster non attualmente assegnati a nessun file attivo (dove risiedono i dati dei file eliminati finché non sovrascritti).

### Comandi The Sleuth Kit (TSK) Essenziali per l'Esame
```bash
mmls image.raw                      # Mostra partizioni e offset LBA
fsstat -o 2048 image.raw            # Dettagli VBR/Superblock (cluster size, FAT/MFT)
fls -r -p -o 2048 image.raw         # Lista ricorsiva file attivi e cancellati (*)
istat -o 2048 image.raw 42          # Dettagli completi MFT Record #42 ($SI, $FN, Data Runs)
icat -o 2048 image.raw 42 > out.bin # Estrae il contenuto del file (inode/MFT #42)
blkls -o 2048 image.raw > unalloc   # Estrae tutto l'unallocated space per carving/grep
```
