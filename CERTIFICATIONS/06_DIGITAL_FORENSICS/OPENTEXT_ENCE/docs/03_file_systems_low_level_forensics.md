# Modulo 03 — File Systems & Low-Level Forensics in EnCase

## 1. Struttura del Disco Fisico: MBR vs GPT nel Disk View

In EnCase, la vista **Disk View** (scheda *Disk* nel View Pane) mostra i blocchi fisici del disco colorati per tipo (MBR/VBR, spazio allocato, unallocated, slack, bad sectors) e consente la navigazione diretta a settore.

### Master Boot Record (MBR — Settore Fisico 0, 512 byte)
```text
Offset (Hex) | Lunghezza | Contenuto MBR
-------------+-----------+--------------------------------------------------
0x000 - 0x1BD| 446 byte  | Bootstrap Code (codice di avvio)
0x1BE - 0x1CD|  16 byte  | Partition Entry 1 (Stato, CHS, Tipo, LBA, Size)
0x1CE - 0x1DD|  16 byte  | Partition Entry 2
0x1DE - 0x1ED|  16 byte  | Partition Entry 3
0x1EE - 0x1FD|  16 byte  | Partition Entry 4 (Max 4 primarie o 3 + 1 estesa)
0x1FE - 0x1FF|   2 byte  | Boot Signature: 55 AA (Little-Endian: 0xAA55)
```

**Anatomia di una Partition Entry MBR (16 byte)**:
- Offset `+0x00` (1 byte): Bootable flag (`0x80` = attiva/avviabile, `0x00` = non avviabile).
- Offset `+0x04` (1 byte): Partition Type (`0x07` = NTFS/exFAT, `0x0B`/`0x0C` = FAT32, `0x83` = Linux ext, `0x05`/`0x0F` = Extended, `0xEE` = Protective MBR per GPT).
- Offset `+0x08` (4 byte, **Little-Endian**): **Starting LBA** (settore fisico iniziale della partizione).
- Offset `+0x0C` (4 byte, **Little-Endian**): **Total Sectors** (dimensione partizione in settori).

### GUID Partition Table (GPT — Dischi > 2 TiB e UEFI)
- **Settore 0**: Protective MBR (tipo `0xEE`) per impedire a vecchi tool MBR di sovrascrivere il disco.
- **Settore 1**: GPT Header (signature `EFI PART` = `45 46 49 20 50 41 52 54`, CRC32, LBA del Backup GPT Header a fine disco).
- **Settori 2–33**: Partition Entry Array (default **128 partizioni**, 128 byte ciascuna).
- **Ultimi 33 settori del disco**: Backup Partition Array + Backup GPT Header (fondamentale per recuperare partizioni cancellate).

> **Trappola d'esame**: Tutti i campi multi-byte in MBR, GPT, FAT e NTFS sono memorizzati in **Little-Endian** (il byte meno significativo viene prima). Esempio: i byte `00 08 00 00` a offset `0x1C6` si leggono come `0x00000800` = **2048** (settore iniziale standard di Windows Vista/7/10/11).

---

## 2. File System FAT (FAT12 / FAT16 / FAT32 / exFAT)

| Caratteristica | FAT16 | FAT32 | exFAT |
|---|---|---|---|
| **Dimensione massima file** | 2 GiB (4 GiB con 64 KiB cluster) | **4 GiB - 1 byte** | 16 EiB |
| **Root Directory** | Area fissa subito dopo FAT2 | Catena di cluster dinamica (tipicamente Cluster 2) | Catena di cluster |
| **Timestamp** | Local Time (risoluzione Written: **2 secondi**!) | Local Time (Created: 10 ms; Accessed: **solo data, no ora!**) | Local Time + campo Timezone offset |
| **Directory Entry Size** | 32 byte (SFN) + multipli di 32 byte per LFN | 32 byte (SFN) + multipli di 32 byte per LFN | Entry sets da 32 byte (0x85, 0xC0, 0xC1) |

### Comportamento alla Cancellazione in FAT
1. Il **primo byte** del nome file nella Directory Entry (SFN e relative entry LFN) viene sovrascritto con **`0xE5`** (in EnCase il nome appare con `_` al posto del primo carattere, es. `_eport.docx`).
2. I cluster occupati nella **File Allocation Table (FAT1 e FAT2)** vengono azzerati (`0x00000000`).
3. **Problema critico**: poiché la catena dei cluster nella FAT viene azzerata, se il file cancellato era **frammentato**, EnCase conosce solo lo **Starting Cluster** (rimasto nella Directory Entry) e la dimensione logica; tenterà quindi di leggere cluster contigui a partire dallo Starting Cluster, recuperando dati corrotti dopo il primo frammento!

> **Trappola d'esame**: Su FAT32, quando un file viene eliminato, i 2 byte alti dello Starting Cluster (`High Word` a offset `0x14` della Directory Entry) vengono spesso **azzerati da Windows**, rendendo impossibile il recupero diretto per file posizionati oltre il cluster `65535` senza carving o recupero dell'entry originale.

---

## 3. File System NTFS e Master File Table (`$MFT`)

NTFS è il file system principale negli esami EnCE. In NTFS **tutto è un file**, inclusi i metadati del file system stesso.

### File di Metadati NTFS Chiave (Primi Record `$MFT`)

| MFT Record # | Nome | Funzione Forense |
|---:|---|---|
| **0** | `$MFT` | Master File Table: tabella di tutti i file e directory del volume (ogni record = **1024 byte**). |
| **1** | `$MFTMirr` | Copia dei primi 4 record critici della `$MFT` per recovery. |
| **2** | `$LogFile` | Journal transazionale NTFS (operazioni recenti sui metadati). |
| **3** | `$Volume` | Nome volume, versione NTFS, Serial Number. |
| **6** | `$Bitmap` | Mappa di bit di tutti i cluster del volume (`1` = allocato, `0` = non allocato). |
| **7** | `$Boot` | Volume Boot Record (VBR, settore 0 del volume) + copia di backup all'ultimo settore del volume. |
| **8** | `$BadClus` | Elenco dei cluster danneggiati. |
| **11** | `$Extend` | Contiene `$UsnJrnl` (Change Journal: `$J` e `$Max`), `$ObjId`, `$Quota`, `$Reparse`. |

### Anatomia di un Record MFT (1024 byte)
```text
+-----------------------------------------------------------------------+
| MFT Entry Header (48-56 byte):                                        |
|  - Signature: "FILE" (46 49 4C 45)                                    |
|  - Flags (offset 0x16): 0x00=Deleted File, 0x01=Active File,          |
|                         0x02=Deleted Dir,  0x03=Active Dir            |
|  - Sequence Number (incrementato al riutilizzo del record)            |
+-----------------------------------------------------------------------+
| Attribute 0x10: $STANDARD_INFORMATION ($SI) — Sempre Resident         |
|  - Timestamps MACB (modificabili da API user-mode / timestomping!)    |
|  - DOS Permissions, Security ID                                       |
+-----------------------------------------------------------------------+
| Attribute 0x30: $FILE_NAME ($FN) — Sempre Resident                    |
|  - Nome file (UTF-16LE), Parent Directory MFT Reference               |
|  - Timestamps MACB (aggiornati SOLO dal kernel NTFS!)                 |
+-----------------------------------------------------------------------+
| Attribute 0x80: $DATA                                                 |
|  - Resident: dati salvati DIRETTAMENTE dentro il record MFT (~<700 B) |
|  - Non-Resident: contiene "Data Runs" (cluster runs su disco)         |
|  - Possibili Alternate Data Streams (ADS), es. file.exe:Zone.Identifier|
+-----------------------------------------------------------------------+
| End Marker: FF FF FF FF                                               |
+-----------------------------------------------------------------------+
```

### Analisi Forense: `$STANDARD_INFORMATION` vs `$FILE_NAME` (Timestomping)
- Strumenti anti-forensi (es. `timestomp`, `SetFileTime`) modificano i timestamp in **`$STANDARD_INFORMATION` (`0x10`)**, ma **non** riescono a modificare facilmente **`$FILE_NAME` (`0x30`)**, che viene aggiornato solo dal kernel Windows.
- **Indicatore di manipolazione**: se `Created` in `$SI` è **precedente** a `Created` in `$FN`, o se i nanosecondi in `$SI` sono tutti zeri (`0000000`), è un forte indizio di **timestomping**!

### Resident vs Non-Resident Files e Comportamento alla Cancellazione
- **File Resident** (piccoli, circa <= 700 byte): vivono interamente dentro il record `$MFT` (attributo `$DATA` resident). Non occupano alcun cluster esterno e **non hanno file slack**!
- **File Non-Resident**: l'attributo `$DATA` contiene i **Data Runs** (coppie lunghezza/offset di cluster). Quando il file viene cancellato:
  1. Il flag del record MFT cambia da `0x01` (Active) a `0x00` (Deleted).
  2. I bit corrispondenti in `$Bitmap` vengono impostati a `0` (liberi).
  3. **I Data Runs nel record MFT rimangono intatti** finché il record MFT non viene riutilizzato! Per questo motivo su NTFS EnCase può recuperare anche file eliminati **frammentati**, a differenza di FAT.

### Alternate Data Streams (ADS)
In NTFS un file può avere più attributi `$DATA` (uno anonimo predefinito e uno o più con nome):
- Esempio legittimo ma forensicamente prezioso: `documento.pdf:Zone.Identifier` (creato dai browser Windows: `ZoneId=3` = Internet, contiene anche `ReferrerUrl` e `HostUrl`!).
- Esempio malevolo: nascondere un eseguibile o testo in `note.txt:hidden.exe`. EnCase mostra gli ADS come figli/entry dedicate nella Table Pane.

---

## 4. File Slack, Unallocated Clusters e Volume Slack

```text
|<-------------- Cluster (es. 4096 byte = 8 settori da 512 B) -------------->|
+-------------------------------------------+--------------------------------+
|  Dati Logici del File (es. 2200 byte)     |        FILE SLACK (1896 B)     |
|                                           +---------------+----------------+
|                                           | RAM Slack*    | Residual Slack |
|                                           | (fine settore)| (settori 5-7)  |
+-------------------------------------------+---------------+----------------+
|<---------- Logical Size (2200 B) -------->|<--------- Slack Space -------->|
|<----------------------- Physical Size (4096 B) --------------------------->|
```
*\*Nota storica/esame*: nei sistemi moderni Windows NT/10/11, lo spazio tra la fine logica del file e la fine del settore corrente viene riempito con **zeri (`0x00`)** (non più byte casuali di RAM come in Windows 95/98). I settori residui del cluster (*Residual / Drive Slack*) possono però contenere **frammenti di file precedentemente cancellati**!

- **Unallocated Clusters**: cluster marcati come liberi (`0` in `$Bitmap` o `0x00` in FAT). Contengono dati di file cancellati non ancora sovrascritti.
- **Volume Slack**: spazio tra la fine del file system (ultimo cluster indirizzabile dal volume) e la fine fisica della partizione (poiché la partizione può non essere un multiplo esatto della dimensione del cluster).
- **Unpartitioned Space**: settori fisici del disco non assegnati ad alcuna partizione (es. tra MBR e LBA 2048, o dopo l'ultima partizione).

---

## 5. File System Linux (`ext4`) e macOS (`APFS`), RAID e Compound Files

### Linux `ext2` / `ext3` / `ext4`
- **Superblock**: offset `1024 byte` dall'inizio della partizione (magic `0xEF53`), descrive block size (tipicamente 4096 B), inode count, block groups.
- **Inode**: contiene permessi, UID/GID, dimensione, timestamp (**MACB**: `mtime`, `atime`, `ctime` = inode change, `crtime` = birth in ext4) e puntatori ai blocchi dati (**Extent Tree** in ext4).
- **Cancellazione in ext3/ext4**: i puntatori ai blocchi nell'inode vengono azzerati e `dtime` (deletion time) viene valorizzato — il recupero richiede carving o analisi del journal (`ext4` journal).

### Apple File System (`APFS`)
- Usa **Container** (condivisione dinamica dello spazio tra volumi), **Copy-on-Write (CoW)**, **Snapshots**, crittografia nativa per file/volume e timestamp a risoluzione di **1 nanosecondo** (epoch Unix 1970).
- EnCase supporta il parsing di container APFS non cifrati (o decifrati con password/recovery key) e l'esplorazione degli snapshot.

### Ricostruzione RAID in EnCase
EnCase permette di ricostruire array RAID software/hardware direttamente da più immagini `.E01` tramite *Add Evidence -> Add Raw Image / Build RAID*:
- **RAID 0 (Striping)**: nessuna ridondanza; servono **tutti** i dischi, l'ordine esatto dei dischi e la **Stripe Size** (es. 64 KiB, 128 KiB).
- **RAID 1 (Mirroring)**: copia identica; basta **1 disco** integro.
- **RAID 5 (Striping + Distributed Parity)**: tollera la perdita di **1 disco**; occorre configurare ordine dischi, Stripe Size e algoritmo di parità (**Left Synchronous**, Left Asynchronous, Right Synchronous, Right Asynchronous).

### Compound Files
File che agiscono come contenitori strutturati (archivi `.zip`/`.rar`, documenti Office OOXML/OLE2, `.pst`/`.ost`, Registry hives, `.evtx`). In EnCase, attivando **Expand Compound Files** (o tramite *View File Structure* / *Mount*), il file appare nel Tree Pane come una cartella espandibile.

---

## 6. Comandi CLI di Verifica File System (Sleuth Kit)

```bash
# 1. Ispezionare la tabella delle partizioni (MBR/GPT) di un'immagine E01
mmls /mnt/dest/CASE2026_EV01.E01

# 2. Informazioni dettagliate sul file system NTFS (offset partizione = 2048 settori)
fsstat -o 2048 /mnt/dest/CASE2026_EV01.E01

# 3. Elencare file attivi e cancellati (*) con numeri di inode/MFT
fls -r -p -o 2048 /mnt/dest/CASE2026_EV01.E01

# 4. Ispezionare i dettagli di un singolo record MFT (es. MFT entry #42: $SI vs $FN, Data Runs)
istat -o 2048 /mnt/dest/CASE2026_EV01.E01 42

# 5. Estrarre un file (anche eliminato) tramite il suo numero di MFT
icat -o 2048 /mnt/dest/CASE2026_EV01.E01 42 > /tmp/recovered_42.bin
```

---

## 7. Riepilogo Rapido per l'Esame (Modulo 03)
- **MBR**: 512 byte, 4 partition entries da 16 byte a `0x1BE`, firma `55 AA` a `0x1FE`, campi in **Little-Endian**.
- **NTFS `$MFT`**: record da 1024 byte, firma `FILE`. `$SI` (`0x10`) manipolabile da timestomping; `$FN` (`0x30`) gestito dal kernel.
- **Resident vs Non-Resident**: i file resident vivono nella `$MFT` e non hanno slack space.
- **ADS**: `Zone.Identifier` (`ZoneId=3`) prova il download da Internet.
- **FAT Deletion**: primo byte = `0xE5`, catena FAT azzerata (difficile recuperare file frammentati).
- **RAID 5**: ricostruibile anche con 1 disco mancante conoscendo ordine, stripe size e rotazione parità.
