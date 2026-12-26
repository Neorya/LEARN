# 04 — File Recovery, Carving, Artifacts & Decryption

> **Peso indicativo d'esame**: ~25% (scritto + parte centrale dell'analisi nei 3 Practical Test Media CCE).
> **Obiettivo**: Recuperare file eliminati o rinominati tramite firme binarie e data carving, analizzare gli artefatti forensi Windows critici (Registry, LNK, Shellbags, Prefetch, Recycle Bin, Browser, EVTX), estrarre metadati EXIF/Office/PDF e gestire file cifrati/protetti da password.

---

## 1. File Signatures (Magic Bytes) e Signature Analysis

Un errore classico del principiante è fidarsi dell'estensione del file (es. `.txt`, `.jpg`, `.dll`). Nei test pratici CCE i sospettati **rinominano sistematicamente i file** (es. un archivio ZIP rinominato in `.jpg` o un PDF rinominato in `.dat`).

### Tabella dei Magic Bytes Fondamentali per l'Esame CCE

| Tipo File | Estensione | Header (Magic Bytes Hex) | ASCII | Footer (Trailer Hex) |
| :--- | :---: | :--- | :--- | :--- |
| **JPEG** | `.jpg`, `.jpeg` | `FF D8 FF E0` / `FF D8 FF E1` (EXIF) | `ÿØÿà` / `ÿØÿá` | **`FF D9`** |
| **PNG** | `.png` | `89 50 4E 47 0D 0A 1A 0A` | `.PNG....` | `49 45 4E 44 AE 42 60 82` (`IEND`) |
| **GIF** | `.gif` | `47 49 46 38 37 61` / `47 49 46 38 39 61` | `GIF87a` / `GIF89a` | `00 3B` |
| **PDF** | `.pdf` | `25 50 44 46 2D` | `%PDF-` | `25 25 45 4F 46` (`%%EOF`) |
| **ZIP / OOXML** | `.zip`, `.docx`, `.xlsx`, `.pptx` | **`50 4B 03 04`** | `PK..` | `50 4B 05 06` (+18B EOCD) |
| **OLE2 (Legacy Office)** | `.doc`, `.xls`, `.ppt`, `.msg` | **`D0 CF 11 E0 A1 B1 1A E1`** | (DOCFILE) | Nessuno fisso (FAT interna) |
| **Windows PE (EXE/DLL)** | `.exe`, `.dll` | `4D 5A` (+ `50 45 00 00` a PE offset) | `MZ` ... `PE..` | Nessuno fisso |
| **Windows Shortcut** | `.lnk` | `4C 00 00 00 01 14 02 00` | `L.......` | Nessuno fisso |
| **SQLite 3 DB** | `.sqlite`, `.db` | `53 51 4C 69 74 65 20 66 6F 72 6D 61 74 20 33 00` | `SQLite format 3.` | Nessuno fisso |
| **Windows Registry Hive** | `SAM`, `SYSTEM`, `NTUSER.DAT` | `72 65 67 66` | `regf` | Nessuno fisso |
| **Windows EVTX Log** | `.evtx` | `45 6C 66 46 69 6C 65 00` | `ElfFile.` | Nessuno fisso |
| **RAR v4 / v5** | `.rar` | `52 61 72 21 1A 07 00` / `...01 00` | `Rar!...` | Variabile |
| **7-Zip** | `.7z` | `37 7A BC AF 27 1C` | `7z¼¯'.` | Nessuno fisso |

> **Trappola d'esame**: Un file `.docx`, `.xlsx` o `.pptx` ha lo **stesso magic byte `50 4B 03 04` (`PK..`) di un normale file `.zip`** perché Office Open XML (OOXML) è fisicamente un archivio ZIP contenente file XML (`[Content_Types].xml`, `word/document.xml`, `docProps/core.xml`). Inoltre, un JPEG può contenere un'anteprima EXIF con un proprio footer `FF D9` **interno**: fermare il carving al primo `FF D9` troncherebbe l'immagine reale!

---

## 2. File Recovery vs File Carving

| Tecnica | Quando Funziona | Come Opera | Limiti |
| :--- | :--- | :--- | :--- |
| **File System Recovery (Metadata-based)** | Il record MFT (NTFS) o la Directory Entry (FAT) del file eliminato esiste ancora e i cluster non sono stati sovrascritti. | Ricostruisce il file seguendo i Data Runs (NTFS) o i cluster contigui (FAT), preservando **nome originale, percorso e timestamp**. | Fallisce se il record MFT è stato riutilizzato o sovrascritto, o se il file system è stato riformattato. |
| **File Carving (Content-based)** | Metadati del file system assenti, corrotti o sovrascritti (es. unallocated space, disk formattato). | Scansiona i byte grezzi cercando **Header/Footer** o **Header/MaxSize** (o analisi strutturale interna). | **Perde nome file originale e timestamp** del file system; i file **frammentati** su più cluster non contigui risultano corrotti con carving base. |

### Strategie di Carving e Comandi CLI
1. **Header-Footer Carving**: cerca header (es. `FF D8 FF`) fino al footer (`FF D9`).
2. **Header-Maximum Size Carving**: per formati senza footer univoco (es. OLE2, SQLite), estrae fino a una dimensione massima predefinita.
3. **File Structure-Based Carving**: interpreta i campi interni (es. chunk `IEND` PNG, *End of Central Directory* ZIP, tabella `xref` PDF).

```bash
# Identificazione rapida signature mismatch su tutti i file estratti
file /mnt/extracted/*

# Carving con Scalpel (configurazione esplicita in /etc/scalpel/scalpel.conf)
scalpel -c /tmp/scalpel_custom.conf -o /tmp/carved_out /tmp/unallocated.bin

# Carving con Foremost
foremost -t jpg,pdf,zip,png -i /tmp/unallocated.bin -o /tmp/foremost_out

# Carving manuale di un file conoscendo offset iniziale e dimensione (es. offset 40960, size 12480 byte)
dd if=/tmp/evidence.raw bs=1 skip=40960 count=12480 of=/tmp/carved_manual.jpg
```

---

## 3. Windows Forensic Artifacts (Essenziali per il CCE)

I 3 Practical Test Media del CCE riguardano frequentemente immagini Windows (o volumi FAT/NTFS con artefatti utente). Ecco la mappa degli artefatti ad altissimo valore probatorio:

### A. Windows Registry Hives
Percorso principale: `C:\Windows\System32\config\` (hive di sistema) e `C:\Users\<user>\` (hive utente).

| Hive | Percorso Chiave | Informazioni Forensi Critiche |
| :--- | :--- | :--- |
| **`SYSTEM`** | `ControlSet001\Control\ComputerName\ComputerName` | Hostname della macchina. |
| **`SYSTEM`** | `ControlSet001\Control\TimeZoneInformation` | **Fuso orario del sistema** (obbligatorio per interpretare i timestamp FAT/locali!). |
| **`SYSTEM`** | `ControlSet001\Enum\USBSTOR` & `MountedDevices` | **Dispositivi USB collegati**: produttore, modello, **Serial Number**, lettera di unità assegnata, prima/ultima connessione. |
| **`SOFTWARE`** | `Microsoft\Windows NT\CurrentVersion` | Versione OS, Build, `InstallDate` (Unix epoch), `RegisteredOwner`. |
| **`SAM`** | `SAM\Domains\Account\Users` | Account locali, RID, ultimo login, numero di login, password reset, account disabilitati. |
| **`NTUSER.DAT`** | `Software\Microsoft\Windows\CurrentVersion\Explorer\RecentDocs` | File aperti recentemente dall'utente (ordinati per MRU — Most Recently Used). |
| **`NTUSER.DAT`** | `...\Explorer\UserAssist` | Programmi GUI eseguiti dall'utente (nomi codificati in **ROT-13**!), conteggio esecuzioni e ultimo timestamp. |
| **`NTUSER.DAT`** | `...\Explorer\TypedPaths` & `RunMRU` | Percorsi digitati in Esplora Risorse e comandi digitati in *Esegui* (`Win+R`). |
| **`UsrClass.dat`** | `Local Settings\Software\Microsoft\Windows\Shell\BagMRU` | **Shellbags**: prova che l'utente ha navigato una cartella (anche se la cartella era su chiavetta USB o è stata **eliminata**!). |

### B. Artefatti di Esecuzione, Accesso File e Cancellazione
- **LNK Files (Shortcut)** (`%APPDATA%\Microsoft\Windows\Recent\*.lnk`): creati automaticamente da Windows quando un utente apre un file locale o remoto. Contengono: percorso completo del target, MACB timestamps del file target, Volume Serial Number, NetBIOS name e MAC address (nel blocco *TrackerDataBlock*).
- **Jump Lists** (`...\Recent\AutomaticDestinations\` e `CustomDestinations\`): file OLE2 che raggruppano gli LNK per applicazione (AppID), provando quali file sono stati aperti con Word, Excel, Notepad, VLC, ecc.
- **Prefetch** (`C:\Windows\Prefetch\<EXE>-<HASH>.pf`): prova l'**esecuzione di un programma** (fino a 8 timestamp di esecuzione in Win10/11, run count, file/DLL caricati nei primi 10 secondi).
- **Recycle Bin (`$Recycle.Bin\<SID>\`)**: su Windows Vista/7/10/11 ogni file cestinato genera **due file**:
  - **`$I<random>.<ext>`** (metadata): contiene dimensione originale, **timestamp esatto di cancellazione** (FILETIME UTC) e **percorso originale completo** del file!
  - **`$R<random>.<ext>`** (data): contiene il **contenuto reale** del file eliminato.
- **Event Logs (`.evtx`)** (`C:\Windows\System32\winevt\Logs\`):
  - `Security.evtx`: Event ID **4624** (Logon riuscito), **4625** (Logon fallito), **4672** (Special Privileges), **1102** (Audit log cleared — anti-forensics!).
  - `System.evtx`: Event ID **7045** (Nuovo servizio installato), **6005/6006** (Avvio/Arresto Event Log).
- **Browser Artifacts**: SQLite database in `Chrome/Edge` (`History`, `Login Data`, `Cookies`, `Web Data` — timestamp in WebKit/Chrome epoch: microsecondi dal 1601-01-01) e `Firefox` (`places.sqlite`).

---

## 4. Analisi dei Metadati (EXIF, Office, PDF) e Dati Nascosti

Spesso nei casi CCE la "pistola fumante" non è visibile aprendo il file, ma si trova nei metadati interni o in dati appesi dopo il footer (*trailing data*):

```bash
# Estrazione completa metadati con exiftool (JPEG, PNG, PDF, DOCX, XLSX, MP4...)
exiftool -a -u -g1 /tmp/extracted/foto_sospetta.jpg

# Ispezione manuale struttura interna di un DOCX (che è uno ZIP)
unzip -l /tmp/extracted/contratto.docx
unzip -p /tmp/extracted/contratto.docx docProps/core.xml
```

### Cosa Cercare nei Metadati
- **EXIF (Immagini JPEG/TIFF)**: Modello fotocamera/smartphone, `DateTimeOriginal`, **coordinate GPS** (`GPSLatitude`, `GPSLongitude`), software di editing (es. Photoshop), campo `Comment` / `UserComment`, **EXIF Thumbnail** (può mostrare l'immagine *prima* che venisse ritagliata o censurata!).
- **Office (OLE2 / OOXML)**: `Author`, `LastModifiedBy`, `Created`, `Modified`, `Revision`, `TotalEditingTime`, commenti eliminati o revisioni tracciate (*Track Changes*), immagini incorporate non visibili.
- **PDF**: `Author`, `Creator`, `Producer`, `CreationDate`, `ModDate`, oggetti incrementali (versioni precedenti salvate prima di una modifica nel PDF).
- **Steganografia & Trailing Data**:
  - Testo o archivi ZIP concatenati dopo il footer `FF D9` di un JPEG (`cat image.jpg secret.zip > innocua.jpg`). Rilevabile con `binwalk` o ispezionando i byte dopo `FF D9` in Hex!
  - LSB Steganography (Least Significant Bit) in PNG/BMP/WAV o tool classici (`steghide`, `OpenStego`).

---

## 5. Decryption, Password Cracking e File Protetti

Nei test pratici CCE possono comparire archivi ZIP/RAR/7z o documenti Office/PDF protetti da password, oppure volumi cifrati (VeraCrypt/TrueCrypt, BitLocker).

### Metodologia Forense per File Protetti
1. **Ricerca della password nell'evidenza stessa** (spesso presente in file di testo eliminati, sticky notes, cronologia browser, email, slack space o dizionario costruito dalle parole presenti sul disco!).
2. **Estrazione dell'hash e cracking offline** con `John the Ripper` o `Hashcat`:
```bash
# Generare una wordlist mirata dalle stringhe presenti nell'immagine disco
strings -n 6 /tmp/evidence.raw | sort -u > /tmp/case_wordlist.txt

# Estrarre hash da ZIP / Office / PDF e craccare con John the Ripper
zip2john /tmp/extracted/secret.zip > /tmp/secret.hash
john --wordlist=/tmp/case_wordlist.txt /tmp/secret.hash
john --show /tmp/secret.hash

# Esempio per file Office (DOCX/XLSX) e PDF
office2john /tmp/extracted/bilancio.xlsx > /tmp/office.hash
pdf2john /tmp/extracted/report.pdf > /tmp/pdf.hash
```
3. **Full Disk Encryption (BitLocker / VeraCrypt)**:
   - Se il sistema è acceso: acquisire **RAM** (es. con `WinPmem` / `DumpIt` / `FTK Imager`) per estrarre le chiavi di cifratura (FVEK/VMK) in memoria e acquisire il volume **logico decifrato** prima dello spegnimento.
   - Se il sistema è spento: cercare **BitLocker Recovery Key** (48 cifre) in Active Directory, account Microsoft, file `.BEK` su chiavette USB o stampati sulla scena.
