# Modulo 02 — Case Management, Evidence Processing & Indexing

## 1. Creazione del Caso e Gestione del Fuso Orario (Time Zone)

In EnCase Forensic la configurazione iniziale del caso determina l'accuratezza di ogni timestamp successivo.

### Parametri Critici alla Creazione del Caso (`New Case`)
1. **Case Name & Base Case Folder**: directory principale contenente `<CaseName>.case`, sottocartelle `Export`, `Index`, `Temp`, `Tags`, `EvidenceCache`.
2. **Primary / Secondary Evidence Cache**: EnCase scrive i dati elaborati dall'Evidence Processor nella cache; mantenerla su SSD veloce riduce drasticamente i tempi di indicizzazione e parsing.
3. **Time Zone Configuration**:
   - **NTFS** memorizza i timestamp in **UTC** (`FILETIME`, intervalli di 100 nanosecondi dal 1° gennaio 1601).
   - **FAT12/FAT16/FAT32** memorizza i timestamp in **Local Time** del sistema che ha scritto il file (senza offset UTC).
   - In EnCase occorre impostare la **Time Zone corretta per ciascun dispositivo** (tasto destro sul device -> *Modify Time Zone Settings*), ricavandola dal registro Windows del reperto:
     `SYSTEM\ControlSet00X\Control\TimeZoneInformation` (`ActiveTimeBias`, `TimeZoneKeyName`, `DaylightBias`).

> **Trappola d'esame**: Se si lascia il fuso orario di default della workstation dell'esaminatore invece di quello del sistema sospetto, tutti i timestamp NTFS verranno visualizzati spostati di ore (e quelli FAT saranno interpretati erroneamente rispetto agli eventi NTFS/Event Log). Nella **Fase II EnCE**, sbagliare la Time Zone compromette l'intera timeline.

---

## 2. EnCase Evidence Processor (EEP)

L'**EnCase Evidence Processor (EEP)** è il motore batch di pre-elaborazione che esegue moduli forensi in parallelo sull'evidenza acquisita, salvando i risultati nella Evidence Cache.

### Moduli Principali dell'Evidence Processor

| Modulo EEP | Funzione Tecnica | Impatto su Performance | Note d'Esame |
|---|---|---|---|
| **Recover Folders** | Scansiona lo spazio non allocato alla ricerca di cartelle/entry FAT o record MFT eliminati | Medio | Essenziale per ricostruire alberi di directory cancellati. |
| **File Signature Analysis** | Confronta i *magic bytes* (header) di ogni file con la tabella interna dei tipi di file e con l'estensione | Basso-Medio | Identifica estensioni rinominate (es. `.jpg` rinominato in `.txt` -> `Alias`). |
| **Protected File Analysis** | Rileva file protetti da password o cifrati (Office, PDF, ZIP, PST, EFS) | Basso | Utile per individuare dati occultati o container cifrati. |
| **Hash Analysis** | Calcola MD5 e/o SHA-1 per tutti i file e confronta con **Hash Sets** caricati | Medio-Alto | Necessario per filtrare *Known Good* (NSRL) e trovare *Notable* (Project VIC / malware). |
| **Expand Compound Files** | Monta e indicizza il contenuto interno di archivi (`.zip`, `.rar`, `.7z`), documenti Office (`.docx`, `.xlsx`), Registry hives, email (`.pst`, `.ost`, `.mbox`), `.lnk` | Alto | Senza questo modulo, ricerche testuali e signature analysis non vedono i file dentro ZIP/DOCX/PST. |
| **Index Text** | Crea un indice full-text (parole, email, URL) per ricerche istantanee nell'*Index Query* | Molto Alto | Rallenta l'elaborazione ma rende istantanee le query booleane su milioni di file. |
| **Find Email / Find Internet Artifacts** | Estrae client email (Outlook, Thunderbird, webmail) e artefatti browser (Chrome, Edge, Firefox, Safari) | Medio | Popola la vista dedicata *Records* e *Artifacts*. |
| **File Carver** | Scansiona unallocated space / slack space cercando header e footer di file noti | Alto | Recupera file i cui metadati di file system sono stati sovrascritti. |
| **System Info Parser / Windows Artifact Parser** | Estrae info OS, utenti, USBSTOR, MRU, Prefetch, Recycle Bin, Link files | Basso | Riduce drasticamente i tempi di triage iniziale. |

> **Trappola d'esame**: I moduli **Expand Compound Files**, **File Signature Analysis** e **Hash Analysis** possono essere eseguiti **una sola volta** in modo persistente nella cache, oppure rieseguiti; tuttavia l'**Index Text** eseguito *senza* aver abilitato **Expand Compound Files** non indicizzerà il testo contenuto all'interno di archivi ZIP o allegati email compressi!

---

## 3. Hash Sets e Hash Libraries (NSRL, Project VIC, Notable)

EnCase v7/v8/v21+ utilizza **Hash Libraries** (`.hashlib`, database SQLite/indicizzati ad alte prestazioni) al posto dei vecchi file `.hash` di EnCase v6.

### Categorie Fondamentali di Hash Sets
1. **Known (Known Good / Whitelist)**: file di sistema operativi, librerie Microsoft/Apple, applicazioni commerciali note.
   - Fonte principale: **NIST NSRL (National Software Reference Library)** — RDS (*Reference Data Set*).
   - Scopo: escludere (de-NISTing) centinaia di migliaia di file benigni per concentrarsi sui file utente e sospetti.
2. **Notable (Known Bad / Blacklist)**: file di interesse investigativo certo (es. malware noto, documenti confidenziali trafugati, materiale illecito da database **Project VIC** / **CAID** / **ICAC**).
   - Scopo: generare alert immediati e bookmark prioritari.

```text
Flusso De-NISTing & Triage in EnCase:
[Tutti i File (350.000)]
         |
         +--> Confronto Hash Library (MD5/SHA-1)
                   |
                   +---> Category = "Known" (NSRL: 295.000 file) --> Filtrati fuori
                   |
                   +---> Category = "Notable" (12 file)          --> Evidenziati (Priorità 1)
                   |
                   +---> Nessun match (54.988 file)              --> Analisi mirata utente/dati
```

---

## 4. File Signature Analysis (Header vs Extension)

EnCase confronta i primi byte (header / magic number) di ciascun file con la propria **File Types Table** (gestibile in *View -> File Types*).

### I 4 Possibili Risultati della Colonna `Signature`

| Valore Colonna `Signature` | Significato Tecnico | Esempio Concreto |
|---|---|---|
| **`Match`** | L'header corrisponde esattamente all'estensione dichiarata. | Header `FF D8 FF E0` con estensione `.jpg`. |
| **`Alias`** | L'header corrisponde a un tipo di file noto, ma l'estensione appartiene a un **altro** tipo noto (possibile occultamento intenzionale!). | Header `FF D8 FF E0` (JPEG) salvato come `note.txt` o `report.dll`. |
| **`Bad`** | L'estensione è nota in EnCase (es. `.jpg`), ma i byte iniziali **non** corrispondono all'header atteso né a un altro tipo noto (file corrotto, cifrato o troncato). | File `foto.jpg` che inizia con byte casuali o zeri `00 00 00 00`. |
| **`Unknown`** | Né l'estensione né l'header sono riconosciuti nella tabella File Types di EnCase. | File `.xyz` con header proprietario non censito. |

### Magic Bytes Fondamentali da Memorizzare per l'Esame

| Tipo File | Estensione | Header (Hex) | Footer / Trailer (Hex) |
|---|---|---|---|
| **JPEG / JFIF** | `.jpg`, `.jpeg` | `FF D8 FF E0` / `FF D8 FF E1` | `FF D9` |
| **PNG** | `.png` | `89 50 4E 47 0D 0A 1A 0A` | `49 45 4E 44 AE 42 60 82` (`IEND`) |
| **GIF** | `.gif` | `47 49 46 38 37 61` (`GIF87a`) / `...39 61` (`GIF89a`) | `00 3B` |
| **PDF** | `.pdf` | `25 50 44 46 2D` (`%PDF-`) | `25 25 45 4F 46` (`%%EOF`) |
| **ZIP / DOCX / XLSX / PPTX** | `.zip`, `.docx` | `50 4B 03 04` (`PK..`) | `50 4B 05 06` (EOCD) |
| **OLE2 (Legacy Office)** | `.doc`, `.xls`, `.ppt` | `D0 CF 11 E0 A1 B1 1A E1` | Variabile |
| **Windows Executable (PE)** | `.exe`, `.dll` | `4D 5A` (`MZ`) + `50 45 00 00` (`PE..`) | Nessuno fisso |
| **Windows Registry Hive** | `SAM`, `NTUSER.DAT` | `72 65 67 66` (`regf`) | Nessuno fisso |
| **Windows Shortcut (LNK)** | `.lnk` | `4C 00 00 00 01 14 02 00` | Nessuno fisso |
| **SQLite 3 Database** | `.sqlite`, `.db` | `53 51 4C 69 74 65 20 66 6F 72 6D 61 74 20 33 00` | Nessuno fisso |
| **Windows Event Log (EVTX)** | `.evtx` | `45 6C 66 46 69 6C 65 00` (`ElfFile.`) | Nessuno fisso |
| **Outlook PST / OST** | `.pst`, `.ost` | `21 42 44 4E` (`!BDN`) | Nessuno fisso |

---

## 5. File Carving vs File Recovery

| Caratteristica | File Recovery (Metadata-based) | File Carving (Signature-based) |
|---|---|---|
| **Fonte dati** | Metadati del file system (`$MFT`, FAT directory entry, inode) | Flusso grezzo di byte in unallocated space / slack space |
| **Nome file originale e timestamp** | Spesso **preservati** | **Persi** (EnCase assegna nomi generici es. `Carved_0001.jpg`) |
| **Gestione file frammentati** | **Eccellente** (usa i data runs / catena FAT) | **Scarsa** (assume cluster contigui, salvo smart carving) |
| **Quando usarlo** | File eliminati di recente con entry MFT/FAT ancora integra | Disco formattato, MFT sovrascritta, spazio non allocato |

> **Trappola d'esame**: Il File Carving in unallocated space **NON** può recuperare i timestamp MACB originali del file system né il nome file originale (salvo metadati interni al file stesso, come EXIF in un JPEG o proprietà interne di un PDF/DOCX).

---

## 6. Keyword Search, Raw Search e Sintassi GREP in EnCase

EnCase offre due motori di ricerca distinti:

1. **Index Search (Index Query)**: cerca nell'indice generato dall'EEP. **Istantaneo**, supporta operatori booleani (`AND`, `OR`, `NOT`, `w/5` proximity), ma **non** cerca nello spazio non allocato grezzo né pattern binari/GREP complessi arbitrari.
2. **Raw Keyword Search (Search Engine)**: scansiona byte-per-byte file, file slack, unallocated clusters e compound files espansi. Più lento, ma supporta **GREP**, **Unicode (UTF-16LE/UTF-8)**, **Code Pages** e ricerche **Case Sensitive**.

### Operatori GREP Specifici di EnCase (Attenzione alle Differenze con PCRE!)

| Operatore EnCase GREP | Significato | Esempio |
|---|---|---|
| `.` | Qualsiasi singolo carattere | `f.le` trova `file`, `f1le` |
| `\xNN` | Singolo byte esadecimale | `\xFF\xD8\xFF\xE0` (header JPEG) |
| `\w` | Carattere alfanumerico (`[a-zA-Z0-9_]`) | `\w+@company\.com` |
| `#` | **Qualsiasi cifra decimale (`0-9`)** — *specifico EnCase!* | `###-##-####` (SSN USA) |
| `[a-z]` / `[^0-9]` | Classe di caratteri / negazione | `[A-F0-9]{32}` |
| `?` | 0 o 1 occorrenza del token precedente | `colou?r` |
| `+` | 1 o più occorrenze | `#+` (una o più cifre) |
| `*` | 0 o più occorrenze | `.*` |
| `{m,n}` | Da `m` a `n` ripetizioni | `#{4}` (4 cifre esatte) |
| `(a\|b)` | Alternanza (OR) | `(secret\|confidential)` |
| `\<` e `\>` | Confine di parola (inizio / fine parola) | `\<pass\>` non trova `password` |

> **Trappola d'esame**: Nella sintassi GREP di **EnCase**, il simbolo **`#`** rappresenta una cifra numerica (`0-9`), a differenza di `\d` in PCRE/Python! Inoltre, se si cerca testo dentro file Windows (es. Registry, LNK, Office, memoria), abilitare sempre l'opzione **Unicode** (UTF-16LE) oltre ad ASCII/ANSI, altrimenti le stringhe a 2 byte per carattere (es. `p\x00a\x00s\x00s\x00`) non verranno trovate.

### Esempio Pratico di Pattern GREP EnCase
```text
# Ricerca carte di credito Visa/MasterCard (16 cifre con spazi o trattini opzionali):
\<(4###|5[1-5]##)[ -]?####[ -]?####[ -]?####\>

# Ricerca indirizzi IPv4:
\<#{1,3}\.#{1,3}\.#{1,3}\.#{1,3}\>

# Ricerca codice fiscale italiano (semplificato):
\<[A-Z]{6}##[A-Z]##[A-Z]###[A-Z]\>
```

---

## 7. Riepilogo Rapido per l'Esame (Modulo 02)
- **Time Zone**: verificare `SYSTEM\ControlSet00X\Control\TimeZoneInformation` e impostarla sul device prima di creare timeline.
- **Signature Analysis**: `Match` (ok), `Alias` (estensione camuffata!), `Bad` (corrotto/cifrato), `Unknown` (non noto).
- **NSRL vs Project VIC**: NSRL = *Known Good* (riduzione rumore), Project VIC = *Notable / Known Bad*.
- **EnCase GREP**: `#` = cifra `0-9`; attivare sempre **Unicode** per stringhe Windows UTF-16LE.
- **Index vs Raw Search**: Index = veloce su testo estratto; Raw = lento ma copre unallocated, slack e pattern binari/GREP.
