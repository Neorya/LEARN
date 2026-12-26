# 02 — File System Forensics (MBR/GPT, NTFS, FAT32, ext4, APFS, Carving & ADS)

La comprensione profonda delle strutture di partizionamento e dei file system è centrale nell'esame **CHFI v11**. Questo modulo copre MBR/GPT, NTFS (`$MFT`, `$UsnJrnl`, `$LogFile`, ADS), FAT32, ext4, APFS, slack space e data carving.

---

## 1. Partizionamento Disco: MBR vs GPT

### Struttura MBR (Master Boot Record — 512 byte, LBA 0)
```text
Offset (Hex)   Dimensione    Contenuto
------------------------------------------------------------------
0x000 - 0x1BD  446 byte      Bootstrap Code (codice di avvio)
0x1BE - 0x1FD   64 byte      Partition Table (4 entry da 16 byte)
0x1FE - 0x1FF    2 byte      Boot Signature: 0x55 0xAA (Little Endian)
```
- Limite massimo partizioni primarie: **4** (oppure 3 primarie + 1 estesa con partizioni logiche).
- Dimensione massima indirizzabile: **2 TiB** (indirizzi LBA a 32 bit con settori da 512 byte).

### Struttura GPT (GUID Partition Table — UEFI)
- **LBA 0**: Protective MBR (evita che tool legacy sovrascrivano il disco).
- **LBA 1**: Primary GPT Header (signature ASCII `EFI PART`, CRC32, backup LBA pointer).
- **LBA 2–33**: Partition Entry Array (fino a **128 partizioni** standard su Windows).
- **Ultimi 33 settori**: Backup GPT Header e copia della tabella delle partizioni (fondamentale per il recovery forense in caso di corruzione dell'header primario).

```bash
# Analisi tabella partizioni con The Sleuth Kit (TSK)
mmls evidence.dd

# Verifica informazioni dettagliate su una partizione a offset specifico (es. settore 2048)
fsstat -o 2048 evidence.dd
```

---

## 2. NTFS Forensics (Windows)

NTFS tratta **tutto come un file**, inclusi i metadati del file system stesso.

### File di Metadati Principali di NTFS

| File di Metadati | MFT Entry # | Funzione Forense Chiave |
| :--- | :-: | :--- |
| **`$MFT`** | 0 | *Master File Table*: ogni file/cartella ha almeno un record da **1024 byte** (header `FILE0`). Contiene attributi residenti e non residenti. |
| **`$MFTMirr`** | 1 | Copia dei primi 4 record di `$MFT` per il disaster recovery. |
| **`$LogFile`** | 2 | Journal transazionale NTFS (undo/redo). Registra operazioni recenti sul file system (finestra breve, ore/giorni). |
| **`$Volume`** | 3 | Nome volume, versione NTFS e flag di stato. |
| **`$Bitmap`** | 6 | Mappa dei cluster allocati (1) e liberi (0). |
| **`$Boot`** | 7 | Volume Boot Record (VBR), parametri BPB e posizione di `$MFT`. |
| **`$Extend\$UsnJrnl`** | — | *Update Sequence Number Journal* (`$J` stream): storico esteso delle modifiche ai file (creazione, rinomina, cancellazione) su giorni/settimane. |

### Attributi Critici di un Record `$MFT`
- **`0x10` `$STANDARD_INFORMATION` ($SI)**: contiene i timestamp MACB (Modified, Accessed, MFT Changed, Born/Created) visualizzati da Windows Explorer. **Può essere alterato** da utility di *timestomping*.
- **`0x30` `$FILE_NAME` ($FN)**: contiene nome file, riferimento alla directory padre e una seconda serie di timestamp MACB aggiornati solo dal kernel Windows (creazione/spostamento). **Molto più difficile da falsificare**: confrontare `$SI` vs `$FN` è la tecnica primaria per rilevare *timestomping*.
- **`0x80` `$DATA`**: contiene i dati del file. Se il file è piccolo ($\lesssim 700$ byte), i dati sono **residenti** direttamente nel record MFT; altrimenti il record contiene *Data Runs* (puntatori ai cluster su disco).

### Alternate Data Streams (ADS)
NTFS consente a un singolo file di possedere più attributi `$DATA` nominati (`file.txt:nascosto.txt`).
- Uso legittimo: `Zone.Identifier` (creato da browser/Windows per indicare la provenienza di un file scaricato da Internet, `ZoneId=3`).
- Uso malevolo: occultamento di payload o script all'interno di file innocui senza alterarne la dimensione visibile da `dir`.

```powershell
# Visualizzare gli ADS su Windows
dir /R
Get-Item -Path .\documento.txt -Stream *
Get-Content -Path .\documento.txt -Stream Zone.Identifier
```

> **Trappola d'esame**: Se in un record `$MFT` il timestamp `Born` di `$STANDARD_INFORMATION` è **anteriore** al timestamp `Born` di `$FILE_NAME` (o ha frazioni di secondo tutte a zero `.0000000`), è un forte indicatore di **timestomping**.

---

## 3. FAT32, ext4 (Linux) e APFS (macOS)

### FAT32
- Struttura semplice: *Reserved Area* (VBR), *FAT1* e *FAT2* (copia di backup della catena dei cluster), *Data Area*.
- **Cancellazione file**: il primo byte del nome file nella Directory Entry viene sostituito con **`0xE5`** e i cluster nella FAT vengono marcati come `0x00000000`. I dati restano nei cluster finché non vengono sovrascritti.
- Limite dimensione singolo file: **4 GiB - 1 byte**. Timestamp con risoluzione di 2 secondi per la modifica e solo data (senza ora) per l'ultimo accesso.

### ext4 (Linux)
- Organizzato in **Block Groups**, ciascuno con copia del *Superblock* (backup), *Group Descriptors*, *Block/Inode Bitmaps*, *Inode Table* e *Data Blocks*.
- **Inode**: contiene permessi, UID/GID, dimensione, timestamp (`mtime`, `atime`, `ctime`, `crtime` su ext4) e **extents** (albero di puntatori ai blocchi dati). Il nome del file **non** è nell'inode, ma nella *directory entry*.
- **Journal (`jbd2`)**: registra transazioni recenti; utile per recuperare metadati di file eliminati di recente.
- **Cancellazione**: la directory entry viene scollegata, il link count scende a 0, i blocchi vengono marcati liberi nella bitmap e l'inode registra il `dtime` (*deletion time*).

### APFS (Apple File System)
- File system predefinito di macOS, iOS, iPadOS. Basato su **Copy-on-Write (CoW)**, *Space Sharing* all'interno di container, crittografia nativa per-file e **APFS Snapshots**.
- Gli snapshot locali (`tmutil listlocalsnapshots /`) sono una fonte forense preziosa perché conservano versioni precedenti di file anche dopo la loro eliminazione dal volume attivo.

### Tabella Comparativa File System

| Caratteristica | NTFS | FAT32 | ext4 | APFS |
| :--- | :--- | :--- | :--- | :--- |
| **Struttura Metadati** | `$MFT` (record 1024 B) | Directory Entry + FAT | Inode Table + Superblock | B-Tree + Container |
| **Journaling / CoW** | Journaling (`$LogFile`, `$UsnJrnl`) | Nessuno | Journaling (`jbd2`) | Copy-on-Write + Snapshot |
| **ADS / Extended Attr** | Sì (`$DATA` multipli) | No | Extended Attributes (`xattr`) | Extended Attributes (`xattr`) |
| **Timestamp** | MACB (100 ns, UTC) | Local time (bassa prec.) | `mtime/atime/ctime/crtime` (ns, UTC) | Nanosecondi (UTC) |

---

## 4. Slack Space, Unallocated Space e Data Carving

```text
|<-------------- Cluster (es. 4096 byte) -------------->|
+------------------------+-------------+----------------+
|   Dati attivi del file | RAM Slack   |   File Slack   |
|     (es. 1200 byte)    | (fine sett.)| (settori resid)|
+------------------------+-------------+----------------+
|<---- 3 settori usati -------------->|<-- 5 settori -->|
```

- **File Slack (Slack Space)**: spazio residuo tra la fine logica di un file (*EOF*) e la fine dell'ultimo cluster allocato. Può contenere frammenti di file eliminati in precedenza.
- **Unallocated Space**: cluster marcati come liberi nella bitmap del file system, dove risiedono dati di file cancellati fino a sovrascrittura.
- **Data Carving**: tecnica di recupero file basata esclusivamente su **file signatures** (*magic bytes* di header e footer), indipendente dai metadati del file system. Fallisce o produce file corrotti in caso di **frammentazione** dei cluster.

### File Signatures (Magic Bytes) Essenziali per l'Esame

| Tipo File | Header (Hex) | Footer (Hex) |
| :--- | :--- | :--- |
| **JPEG** | `FF D8 FF E0` / `FF D8 FF E1` | `FF D9` |
| **PNG** | `89 50 4E 47 0D 0A 1A 0A` | `49 45 4E 44 AE 42 60 82` |
| **PDF** | `25 50 44 46` (`%PDF`) | `25 25 45 4F 46` (`%%EOF`) |
| **ZIP / DOCX / XLSX** | `50 4B 03 04` (`PK..`) | `50 4B 05 06` (EOCD) |
| **Windows PE (EXE/DLL)** | `4D 5A` (`MZ`) | — (dimensione in PE Header) |
| **ELF (Linux Binary)** | `7F 45 4C 46` (`.ELF`) | — |
| **SQLite 3** | `53 51 4C 69 74 65 20 66 6F 72 6D 61 74 20 33 00` | — |

### Comandi CLI di Analisi File System e Carving

```bash
# Elencare file (inclusi eliminati, marcati con '*') in una partizione NTFS/ext4
fls -r -p -o 2048 evidence.dd

# Estrarre un file specifico per inode/MFT entry
icat -o 2048 evidence.dd 12345 > recovered_file.bin

# Generare una timeline MACB (bodyfile -> mactime)
fls -r -m / -o 2048 evidence.dd > bodyfile.txt
mactime -b bodyfile.txt -d -z UTC > timeline.csv

# Data carving automatico con foremost o scalpel
foremost -t jpg,pdf,zip -i evidence.dd -o /tmp/carved_out
```

> **Trappola d'esame**: Un file rinominato da `payload.exe` a `foto.jpg` viene immediatamente smascherato ispezionando i primi byte (*File Signature Analysis*): mostrerà `4D 5A` (`MZ`) anziché `FF D8 FF`.
