# Mock Exam EnCE — 20 Domande & Scenari Pratici con Soluzioni Commentate

Simulazione ad alta difficoltà modellata su **OpenText EnCE Fase I (Written)** e **Fase II (Practical Scenarios)**.
- **Tempo consigliato**: 25 minuti.
- **Soglia target**: almeno **17/20 (85%)**.

---

## Domande

### Domanda 1 — Formato Evidence File `.E01` e Hashing
Un esaminatore acquisisce lo stesso hard disk fisico da 500 GB due volte tramite EnCase Imager:
- Acquisizione A: formato `.E01`, compressione **None**, segmenti da 2000 MB.
- Acquisizione B: formato `.E01`, compressione **Best**, segmenti da 4000 MB.

Quale affermazione è **CORRETTA**?
- **A)** L'Acquisition Hash (MD5) interno di A e B sarà diverso perché cambia il livello di compressione.
- **B)** L'Acquisition Hash (MD5) interno di A e B sarà identico, mentre l'hash MD5 calcolato sui file `.E01` tramite Windows PowerShell (`Get-FileHash`) sarà diverso.
- **C)** Sia l'Acquisition Hash interno sia l'hash dei file `.E01` saranno identici.
- **D)** Solo l'Acquisizione A manterrà i CRC Adler-32 ogni 64 settori; la compressione Best disabilita i CRC.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: EnCase calcola sempre l'**Acquisition Hash** (MD5/SHA-1) sullo stream **grezzo non compresso** dei settori letti dal supporto sorgente; quindi A e B hanno lo stesso Acquisition Hash. I contenitori `.E01` su disco, invece, hanno dimensioni, compressione e segmentazione diverse, quindi il loro hash esterno (`Get-FileHash`) differisce.
- **Perché gli altri sono errati**: A confonde l'hash del contenitore con l'hash forense interno; C ignora che file con byte compressi diversi hanno hash esterni diversi; D è falso perché i CRC Adler-32 ogni 64 settori sono sempre presenti in `.E01` indipendentemente dalla compressione.

---

### Domanda 2 — Crittografia Nativa degli Evidence Files
Un cliente aziendale richiede che le immagini forensi fisiche acquisite siano cifrate nativamente con **AES-256** tramite certificato X.509 e compresse con **bzip2**. Quale formato EnCase devi selezionare?
- **A)** `.E01`
- **B)** `.L01`
- **C)** `.Ex01`
- **D)** `.Lx01`

**Risposta Corretta**: **C**
**Spiegazione**:
- **Perché C è corretta**: `.Ex01` (EWF v2) è il formato per immagini **fisiche/volume** che introduce crittografia nativa AES-256 (password o certificato) e compressione `bzip2`.
- **Perché gli altri sono errati**: A (`.E01`) non supporta crittografia AES nativa né `bzip2`; B (`.L01`) è logico e non cifrato; D (`.Lx01`) supporta AES-256 ma è un **Logical Evidence File**, non un'immagine fisica.

---

### Domanda 3 — Logical Evidence File (`.L01` / `.Lx01`)
Durante una risposta a incidente su un file server da 40 TB, acquisisci la cartella `D:\Finance\` in formato `.Lx01`. Il legale ti chiede successivamente di recuperare un file Excel eliminato due settimane prima dallo spazio non allocato (`unallocated clusters`) del volume `D:`. Cosa puoi fare con quel `.Lx01`?
- **A)** Eseguire il modulo File Carver dell'Evidence Processor sul `.Lx01`.
- **B)** Montare il `.Lx01` nel Disk View e ispezionare i cluster non allocati.
- **C)** Non è possibile recuperare file dall'unallocated space dal `.Lx01`, poiché un Logical Evidence File acquisisce solo i file logici selezionati e non lo spazio non allocato del volume.
- **D)** Convertire il `.Lx01` in `.Ex01` tramite EnCase Imager per esporre i cluster non allocati.

**Risposta Corretta**: **C**
**Spiegazione**:
- **Perché C è corretta**: `.L01`/`.Lx01` memorizzano file e cartelle logiche selezionate con i relativi metadati, **non** i settori non allocati, il volume slack o il file slack del volume sorgente.
- **Perché gli altri sono errati**: A e B falliscono perché nel `.Lx01` non esistono cluster non allocati del volume `D:`; D è impossibile (non si possono ricreare settori mai acquisiti convertendo il contenitore).

---

### Domanda 4 — Error Granularity su Disco Danneggiato
Devi acquisire un hard disk meccanico che presenta alcuni *bad sectors* sparsi in un'area contenente file JPEG critici. Quale valore di **Error Granularity** in EnCase minimizza la perdita di dati?
- **A)** `64` settori
- **B)** `1` settore
- **C)** `512` settori
- **D)** `0` (disabilita la lettura dei settori adiacenti)

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: `Error Granularity = 1` istruisce EnCase a sostituire con zeri (`0x00`) **solo il singolo settore illeggibile** (512 byte), salvando i restanti 63 settori del chunk.
- **Perché gli altri sono errati**: A (`64` settori = 32 KiB) è il default veloce ma azzera un intero blocco di 64 settori al primo errore; C (`512` settori) perderebbe 256 KiB per errore; D non è un valore valido per minimizzare la perdita.

---

### Domanda 5 — EnCase Signature Analysis
Dopo aver eseguito **File Signature Analysis** nell'Evidence Processor, nella colonna `Signature` il file `winlog.dll` mostra il valore **`Alias`** e la categoria `Picture`. Qual è l'interpretazione esatta?
- **A)** Il file è una DLL Windows corrotta o cifrata con header non riconosciuto.
- **B)** Il file ha estensione `.dll`, ma i suoi magic bytes iniziali corrispondono a un formato immagine noto (es. JPEG `FF D8 FF` o PNG `89 50 4E 47`), indicando un probabile tentativo di occultamento.
- **C)** Il file è un collegamento simbolico (alias macOS) che punta a un'immagine.
- **D)** Né l'estensione `.dll` né l'header sono presenti nella tabella File Types di EnCase.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: In EnCase, `Alias` significa che l'header corrisponde a un tipo di file censito nella File Types Table, ma l'estensione del file appartiene a un **altro** tipo (rinomina sospetta).
- **Perché gli altri sono errati**: A descrive il risultato **`Bad`**; C confonde la terminologia EnCase con gli alias macOS; D descrive **`Unknown`**.

---

### Domanda 6 — Evidence Processor & Compound Files
Un esaminatore esegue **Index Text** nell'Evidence Processor per cercare la parola `"OffshoreAccount"`, ma non trova alcun hit, pur sapendo che la stringa è presente in `contratto.pdf` archiviato dentro `backup.zip`. Qual è la causa più probabile?
- **A)** EnCase Index Search non supporta file PDF.
- **B)** Non è stato abilitato il modulo **Expand Compound Files** prima/insieme a Index Text.
- **C)** La ricerca doveva essere eseguita solo con operatore GREP `#`.
- **D)** I file `.zip` non possono essere analizzati senza prima decifrarli con AES-256.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: I file `.zip` sono **Compound Files** compressi; finché non vengono espansi tramite *Expand Compound Files*, il contenuto compresso al loro interno è opaco sia per Index Text sia per Raw Search.
- **Perché gli altri sono errati**: A è falso (EnCase indicizza testo nei PDF non scansionati); C è irrilevante (`#` serve per cifre); D è falso (uno ZIP standard non è cifrato AES-256).

---

### Domanda 7 — Sintassi GREP Specifica di EnCase
Vuoi cercare nell'evidenza tramite **EnCase Raw Keyword Search (GREP)** tutti i codici nel formato `INV-2026-` seguiti esattamente da **4 cifre numeriche** (es. `INV-2026-0491`). Quale espressione GREP di EnCase è corretta?
- **A)** `INV-2026-\d{4}`
- **B)** `INV-2026-####`
- **C)** `INV-2026-****`
- **D)** `INV-2026-[0-9]?`

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: Nella sintassi GREP nativa di EnCase, **`#`** corrisponde a qualsiasi singola cifra decimale (`0-9`); quindi `####` (oppure `#{4}`) matcha esattamente 4 cifre.
- **Perché gli altri sono errati**: A usa `\d`, che è sintassi PCRE/Python ma **non** standard EnCase GREP; C (`*`) è un quantificatore (0 o più); D (`?`) matcha 0 o 1 cifra, non 4.

---

### Domanda 8 — Hash Libraries (NSRL vs Project VIC)
Durante il triage di un PC Windows con 400.000 file, vuoi nascondere i file di sistema operativi benigni e mettere in cima alla lista eventuali file noti di interesse investigativo. Come configuri le **Hash Categories** in EnCase?
- **A)** Importi NSRL come **`Notable`** e Project VIC come **`Known`**.
- **B)** Importi NSRL come **`Known`** (per escluderli/de-NISTing) e gli hash di interesse investigativo (es. Project VIC / malware) come **`Notable`**.
- **C)** Importi entrambi come **`Unknown`**.
- **D)** Non usi Hash Libraries ma solo File Signature Analysis.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: In EnCase, `Known` identifica file benigni noti (NSRL) da filtrare via, mentre `Notable` segnala file di interesse investigativo prioritario.
- **Perché gli altri sono errati**: A inverte le categorie causando centinaia di migliaia di falsi positivi; C non è una categoria Hash Set valida; D non distingue file di sistema da file utente/malware.

---

### Domanda 9 — Lettura Hex MBR e Little-Endian (PBQ / Calcolo)
Esaminando il **Settore 0 (MBR)** nel View Pane (Hex) di EnCase, osservi i 16 byte della **Partition Entry 1** (offset `0x1BE`–`0x1CD`):
```text
80 20 21 00 07 DF 13 0C 00 08 00 00 00 20 03 00
```
Quali sono il **Tipo di Partizione** e il **Starting LBA (settore iniziale)** di questa partizione?
- **A)** FAT32 (`0x0C`), Starting LBA = `8`
- **B)** NTFS/exFAT (`0x07`), Starting LBA = `2048` (`0x00000800`)
- **C)** NTFS/exFAT (`0x07`), Starting LBA = `134217728` (`0x08000000`)
- **D)** Linux ext4 (`0x80`), Starting LBA = `2048`

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**:
  - Offset `+0x00`: `80` = partizione avviabile (Active).
  - Offset `+0x04`: **`07`** = NTFS / exFAT.
  - Offset `+0x08`..`+0x0B`: `00 08 00 00` letto in **Little-Endian** = `0x00000800` = `8 * 256` = **2048**.
- **Perché gli altri sono errati**: A legge l'offset sbagliato per il tipo e ignora la posizione del byte `08`; C legge `00 08 00 00` in Big-Endian errato; D scambia il bootable flag `0x80` per il partition type.

---

### Domanda 10 — NTFS `$MFT`: Rilevamento Timestomping
Analizzando il record `$MFT` di `payload.exe` su un volume NTFS, osservi i seguenti timestamp `Created` (UTC):
- `$STANDARD_INFORMATION` (`0x10`): `2019-01-01 00:00:00.0000000`
- `$FILE_NAME` (`0x30`): `2026-04-11 22:15:43.8471923`

Cosa indica con alta probabilità questa discrepanza?
- **A)** Normale comportamento quando un file viene copiato da un volume FAT32.
- **B)** Probabile **timestomping** (manipolazione anti-forense dei timestamp in `$STANDARD_INFORMATION`, mentre `$FILE_NAME` ha conservato la data reale gestita dal kernel NTFS).
- **C)** Il file è un Resident File e quindi non ha timestamp affidabili.
- **D)** Il fuso orario di EnCase è impostato su UTC-5.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: I tool di timestomping (via API Win32 `SetFileTime`) modificano `$STANDARD_INFORMATION` (`0x10`) spesso azzerando i sub-secondi (`.0000000`), ma non modificano `$FILE_NAME` (`0x30`), che è aggiornato solo dal kernel. Un `$SI Created` antecedente a `$FN Created` è un classico indicatore di timestomping.
- **Perché gli altri sono errati**: A è falso (una copia crea un nuovo `Created` corrente in entrambi gli attributi); C è falso (resident/non-resident riguarda `$DATA`, non i timestamp); D sposterebbe entrambi i timestamp dello stesso offset di ore, non di 7 anni.

---

### Domanda 11 — NTFS File Resident e File Slack
Un file di testo `pass.txt` su una partizione NTFS (cluster size 4096 byte) ha dimensione logica di **180 byte** ed è memorizzato come **Resident File** nell'attributo `$DATA` della `$MFT`. Quanto **File Slack** occupa questo file su disco?
- **A)** `3916` byte (`4096 - 180`)
- **B)** `332` byte (`512 - 180`)
- **C)** **`0` byte** (i file resident vivono interamente nel record `$MFT` da 1024 byte e non allocano cluster esterni)
- **D)** `844` byte (`1024 - 180`)

**Risposta Corretta**: **C**
**Spiegazione**:
- **Perché C è corretta**: Un file **Resident** in NTFS non alloca alcun cluster nel volume; i suoi dati risiedono direttamente dentro l'attributo `$DATA` del record MFT, pertanto non genera **file slack** su cluster esterni.
- **Perché gli altri sono errati**: A e B assumono erroneamente l'allocazione di un cluster da 4096 B o di un settore da 512 B; D descrive lo spazio residuo interno del record MFT (*MFT record slack*), non il file slack di un cluster.

---

### Domanda 12 — Cancellazione su FAT32 vs NTFS
Perché EnCase recupera con molta più facilità un file **frammentato** eliminato da una partizione **NTFS** rispetto a una partizione **FAT32**?
- **A)** Perché FAT32 sovrascrive immediatamente tutti i cluster del file con zeri alla cancellazione.
- **B)** Perché su NTFS i **Data Runs** nel record `$MFT` rimangono intatti finché il record non viene riutilizzato, mentre su FAT32 la catena di puntatori nella tabella FAT viene azzerata (`0x00000000`).
- **C)** Perché NTFS non supporta la frammentazione dei file.
- **D)** Perché FAT32 usa record MFT da 512 byte.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: Alla cancellazione in NTFS cambia solo il flag del record MFT (`0x01 -> 0x00`) e `$Bitmap` libera i cluster, ma i Data Runs restano leggibili nel record MFT. In FAT32 la catena nella FAT viene azzerata e il primo byte del nome diventa `0xE5`, lasciando solo lo Starting Cluster (e spesso azzerando anche i 2 byte alti dello Starting Cluster).
- **Perché gli altri sono errati**: A è falso (FAT32 non fa wipe dei cluster dati); C è falso (NTFS frammenta normalmente); D è falso (FAT32 non ha `$MFT`).

---

### Domanda 13 — Alternate Data Streams (ADS) in NTFS
Su un PC Windows 11 trovi il file `C:\Users\mario\Downloads\fattura.exe` con un Alternate Data Stream chiamato **`fattura.exe:Zone.Identifier`** contenente `ZoneId=3` e `HostUrl=https://malicious.example/fattura.exe`. Cosa dimostra questo artefatto?
- **A)** Il file è stato copiato da una chiavetta USB formattata FAT32.
- **B)** Il file è stato scaricato da Internet (Zona 3 = Internet) tramite un browser/client Windows che supporta Mark-of-the-Web (MotW).
- **C)** Il file è stato eseguito almeno 3 volte dall'utente `mario`.
- **D)** Il file è stato cifrato con EFS.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: `Zone.Identifier` è lo stream ADS creato da Windows (Mark-of-the-Web) sui file scaricati; `ZoneId=3` identifica la **Internet Zone** e `HostUrl`/`ReferrerUrl` registrano l'origine del download.
- **Perché gli altri sono errati**: A è falso (FAT32 non supporta nemmeno gli ADS); C confonde `ZoneId=3` con il RunCount di Prefetch/UserAssist; D è falso.

---

### Domanda 14 — Ricostruzione RAID 5 in EnCase
Ricevi 3 immagini `.E01` provenienti da un server aziendale configurato in **RAID 5** a 4 dischi (il 4° disco era guasto fisicamente e non è stato acquisito). Puoi ricostruire il file system in EnCase?
- **A)** No, il RAID 5 richiede sempre il 100% dei dischi per la ricostruzione.
- **B)** Sì, poiché il RAID 5 tollera la perdita di 1 disco tramite la parità distribuita, a patto di configurare correttamente ordine dei dischi, Stripe Size e schema di parità (es. Left Synchronous).
- **C)** Solo se i dischi erano formattati in FAT32.
- **D)** Sì, ma solo in modalità RAID 0 concatenata.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: Il RAID 5 usa parità XOR distribuita e sopravvive alla perdita di **1 singolo disco**. EnCase ricostruisce dinamicamente i blocchi del disco mancante usando la parità degli altri 3.
- **Perché gli altri sono errati**: A descrive il RAID 0; C è falso (il RAID opera a livello di blocchi, indipendentemente dal file system); D distruggerebbe i dati.

---

### Domanda 15 — Windows Registry Offline e Time Zone
Stai esaminando un'immagine `.E01` di un PC Windows 10 in EnCase e vuoi determinare il **fuso orario attivo** del sistema sospetto prima di generare la timeline. Quale percorso nell'hive **`SYSTEM`** devi consultare per primo per essere sicuro di leggere il ControlSet corretto?
- **A)** `SYSTEM\CurrentControlSet\Control\TimeZoneInformation`
- **B)** `SYSTEM\Select` (valore `Current`) per identificare `ControlSet001` o `ControlSet002`, e poi `SYSTEM\ControlSet00X\Control\TimeZoneInformation`
- **C)** `NTUSER.DAT\Control\TimeZoneInformation`
- **D)** `SAM\Domains\Account\TimeZone`

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: Nell'hive `SYSTEM` acquisito offline **non esiste** `CurrentControlSet` (che è un symlink creato dal kernel solo a sistema avviato). Occorre leggere `SYSTEM\Select\Current` per sapere quale `ControlSet00X` era attivo.
- **Perché gli altri sono errati**: A non esiste in un hive offline; C e D sono percorsi inesistenti per la TimeZone di sistema.

---

### Domanda 16 — Windows Registry `UserAssist`
Esaminando `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}\Count` nel Registry Viewer grezzo, trovi il valore:
`P:\Hfref\wqbr\Qrfxgbc\grfg.rkr`
Cosa rappresenta e con quale algoritmo è codificato?
- **A)** Base64 -> `C:\Users\jdoe\Desktop\test.exe`
- **B)** **ROT13** -> `C:\Users\jdoe\Desktop\test.exe`
- **C)** XOR 0x55 -> `C:\Users\jdoe\Desktop\test.exe`
- **D)** UTF-16BE -> percorso di rete UNC

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: Windows offusca i nomi dei valori `UserAssist` con **ROT13** (spostamento alfabetico di 13 posizioni: `P`->`C`, `H`->`U`, `f`->`s`, `r`->`e`, `g`->`t`, `k`->`x`).
- **Perché gli altri sono errati**: A, C e D non sono la codifica usata da Windows per `UserAssist`.

---

### Domanda 17 — Windows Recycle Bin (`$I` vs `$R`)
In `C:\$Recycle.Bin\S-1-5-21-3623811015-3361044348-30300820-1001\` trovi i file `$I9K2LM1.xlsx` e `$R9K2LM1.xlsx`. Quale affermazione è **CORRETTA**?
- **A)** `$I9K2LM1.xlsx` contiene il foglio Excel originale e `$R9K2LM1.xlsx` contiene solo la data di cancellazione.
- **B)** `$I9K2LM1.xlsx` contiene i **metadati** (percorso originale, dimensione originale, timestamp UTC di eliminazione), mentre `$R9K2LM1.xlsx` contiene i **dati reali** del file Excel.
- **C)** Entrambi i file vengono creati anche quando l'utente elimina il file con `Shift + Canc`.
- **D)** Il numero finale `1001` nel SID indica sempre l'account built-in `Administrator`.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: `$I` = *Information* (metadati binari), `$R` = *Recycle/Real Data* (contenuto effettivo).
- **Perché gli altri sono errati**: A inverte `$I` e `$R`; C è falso (`Shift + Canc` bypassa completamente il Cestino); D è falso (il RID built-in di `Administrator` è **`500`**, mentre gli utenti locali creati partono da **`1000`/`1001`**).

---

### Domanda 18 — Browser Forensics (SQLite Timestamps & WAL)
Analizzando il file `History` di Google Chrome su Windows, trovi una riga nella tabella `visits` con `visit_time = 13357405700000000` e noti nella stessa cartella il file `History-wal` di 256 KB. Quali due fatti sono **CORRETTI**?
- **A)** Il timestamp è in **WebKit epoch** (microsecondi dal 1° gennaio 1601 UTC) e `History-wal` può contenere cronologia recente **non ancora consolidata** nel file principale `History`.
- **B)** Il timestamp è in Unix Epoch (secondi dal 1970) e `History-wal` è un file di backup obsoleto ignorabile.
- **C)** Il timestamp è in Mac Absolute Time (secondi dal 2001) e `History-wal` contiene solo i cookie.
- **D)** Il timestamp è in Local Time senza fuso orario e `History-wal` contiene solo password cifrate.

**Risposta Corretta**: **A**
**Spiegazione**:
- **Perché A è corretta**: Chrome/Chromium utilizza microsecondi dal 1° gennaio 1601 UTC (WebKit epoch). SQLite in modalità *Write-Ahead Logging* scrive le transazioni più recenti in `History-wal` prima del checkpoint: ignorarlo significa perdere le ultime visite/download!
- **Perché gli altri sono errati**: B, C e D sbagliano sia l'epoca dei timestamp di Chrome sia il ruolo critico del file `-wal`.

---

### Domanda 19 — Email Forensics (Analisi Header)
Ricevi un file `.eml` sospetto di phishing in cui il campo `From:` mostra `ceo@azienda.it`. Per identificare il vero indirizzo IP del server mittente che ha iniettato il messaggio su Internet, come devi leggere gli header?
- **A)** Leggere i campi `Received:` **dall'alto verso il basso** (il primo in cima è il mittente originale).
- **B)** Leggere i campi `Received:` **dal basso verso l'alto** (partendo dal primo server affidabile del destinatario fino al primo hop esterno) e verificare `Authentication-Results` (`SPF`/`DKIM`/`DMARC`).
- **C)** Fidarsi del campo `Reply-To:` e `X-Originating-IP:` senza controlli.
- **D)** Calcolare l'MD5 del corpo del messaggio e cercarlo in NSRL.

**Risposta Corretta**: **B**
**Spiegazione**:
- **Perché B è corretta**: Ogni mail server SMTP aggiunge il proprio header `Received:` **in cima** al messaggio; quindi il percorso cronologico va letto **dal basso verso l'alto**, verificando dove inizia la catena dei server attendibili (per individuare eventuali header `Received:` falsificati in fondo).
- **Perché gli altri sono errati**: A inverte l'ordine cronologico; C si affida a campi facilmente falsificabili; D non ha alcun legame con l'IP mittente.

---

### Domanda 20 — Scenario Pratico Fase II EnCE (Reporting & Metodologia)
Stai finalizzando il **Forensic Examination Report** per la **Fase II dell'esame pratico EnCE** (passing score 85%). Quale delle seguenti pratiche è **OBBLIGATORIA** per evitare una grave penalizzazione o la bocciatura?
- **A)** Esportare il report HTML automatico di EnCase senza testo narrativo né spiegazione della metodologia.
- **B)** Scrivere nelle conclusioni che *"L'indagato è legalmente colpevole di esfiltrazione di dati riservati"*.
- **C)** Documentare la verifica dell'integrità dell'evidenza (`Acquisition Hash == Verification Hash`), la **Time Zone** ricavata dal Registry e applicata al caso, i percorsi completi/hash/timestamp (dichiarando UTC o Local Time) di ogni reperto chiave e mantenere un linguaggio **tecnico e oggettivo**.
- **D)** Omettere i file eliminati o carved perché non hanno un nome file originale del file system.

**Risposta Corretta**: **C**
**Spiegazione**:
- **Perché C è corretta**: La rubrica della Fase II EnCE valuta rigore metodologico, verifica dell'integrità (Chain of Custody & Hash), corretta gestione della Time Zone, completezza dei metadati di prova e imparzialità oggettiva dell'esaminatore.
- **Perché gli altri sono errati**: A produce un report illeggibile e privo di correlazione investigativa; B viola la deontologia forense esprimendo giudizi legali/di colpevolezza; D scarta prove potenzialmente decisive per l'indagine.

---

## Autovalutazione
| Punteggio | Valutazione | Azione Consigliata |
|---|---|---|
| **18–20 / 20 (90–100%)** | Ottimo — Pronto per Fase I e Fase II | Ripasso finale dello Study Guide PDF e prenotazione esame. |
| **16–17 / 20 (80–85%)** | Buono — In fascia di superamento | Ripassare i moduli relativi agli errori commessi (soprattutto Hex/Little-Endian e Registry). |
| **< 16 / 20 (< 80%)** | Non ancora pronto | Rileggere i moduli `docs/` deboli e ripetere i laboratori pratici `labs/`. |
