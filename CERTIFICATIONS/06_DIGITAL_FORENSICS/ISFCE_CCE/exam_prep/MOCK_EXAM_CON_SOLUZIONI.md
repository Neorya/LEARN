# Mock Exam ISFCE CCE — 20 Domande e Scenari ad Alta Difficoltà con Soluzioni Commentate

> **Soglia di superamento consigliata**: almeno **16/20 (80%)**, in linea con il passing score ufficiale dell'esame scritto ISFCE CCE.
> **Istruzioni**: Copre tutti e 5 i domini del blueprint (Etica/Legale, Hardware/Acquisizione, Low-Level Hex/FAT/NTFS, Carving/Artifacts/Decryption, Reporting & Practical Workflow), inclusi scenari pratici di decodifica esadecimale e analisi forense.

---

## Domande

### Domanda 1 — Standard di Ammissibilità Scientifica (Daubert vs Frye)
Durante un processo federale USA, la difesa contesta l'ammissibilità di un'analisi effettuata con uno script Python forense sviluppato internamente dall'esaminatore. Secondo il **Daubert Standard** (*FRE Rule 702*), quale dei seguenti fattori **NON** fa parte dei 5 criteri valutati dal giudice (*gatekeeper*)?

- A) Se la teoria o tecnica può essere (ed è stata) testata (*Testability*)
- B) Se la metodologia è stata sottoposta a *Peer Review* e pubblicazione
- C) Il tasso di errore noto o potenziale (*Known or Potential Error Rate*)
- D) Se lo strumento utilizzato è un software commerciale con licenza certificata da un tribunale federale

---

### Domanda 2 — Best Evidence Rule (FRE 1001–1003)
L'avvocato difensore obietta che l'esaminatore CCE ha analizzato un'immagine forense `.E01` anziché il disco rigido fisico sequestrato, sostenendo una violazione della *Best Evidence Rule*. Qual è la risposta giuridicamente e tecnicamente corretta?

- A) La difesa ha ragione: l'analisi deve essere ripetuta sul disco fisico originale in aula.
- B) Un'immagine forense bitstream verificata con hash crittografico identico all'originale è considerata equivalente a un *Original / Duplicate* ammissibile secondo le FRE 1001–1003.
- C) Solo le immagini RAW (`.dd`) soddisfano la *Best Evidence Rule*, poiché il formato E01 usa compressione.
- D) La *Best Evidence Rule* si applica esclusivamente ai documenti cartacei e non ai dati digitali.

---

### Domanda 3 — Codice Etico ISFCE & BIOS Clock Skew
Prima di eseguire l'acquisizione dead-box di un laptop sequestrato, entri nel BIOS/UEFI e rilevi che l'orologio di sistema è **avanti di 14 minuti e 22 secondi** rispetto all'orologio atomico NIST (`UTC`). Come devi procedere?

- A) Correggere immediatamente l'orologio del BIOS sull'ora UTC esatta prima di acquisire l'immagine, così tutti i timestamp saranno puliti.
- B) Non modificare l'orologio del BIOS; documentare lo scarto esatto (`+00:14:22`) rispetto a una fonte affidabile nelle note contemporanee e nel report, applicando la correzione analiticamente nella timeline.
- C) Modificare l'orologio del BIOS solo dopo l'acquisizione ma prima di riconsegnare il PC al magazzino reperti.
- D) Ignorare lo scarto perché NTFS salva sempre l'ora NTP sincronizzata da Internet.

---

### Domanda 4 — SSD, TRIM e Hardware Write Blocker
Colleghi un SSD SATA sequestrato a un **Hardware Write Blocker** certificato NIST CFTT e lo alimenti per avviare l'imaging forense. Quale affermazione è tecnicamente corretta riguardo all'integrità dei blocchi eliminati?

- A) L'Hardware Write Blocker impedisce qualsiasi modifica ai blocchi NAND, inclusa la Garbage Collection interna dell'SSD.
- B) L'Hardware Write Blocker blocca i comandi di scrittura provenienti dalla workstation host, ma **non può impedire** al controller firmware interno dell'SSD di eseguire autonomamente *Background Garbage Collection* su blocchi già marcati da TRIM.
- C) Su un SSD il comando TRIM funziona solo se il file system è FAT32.
- D) Per evitare il TRIM basta montare l'SSD in modalità `ro` su Linux senza write blocker.

---

### Domanda 5 — Aree Nascoste del Disco (HPA e DCO)
Eseguendo `hdparm -N /dev/sdb` su un disco SATA da acquisire ottieni `max sectors = 976771055/976773168, HPA is enabled`. Qual è il significato forense di questo output?

- A) Il disco presenta 2.113 settori danneggiati (*bad sectors*) riallocati dallo SMART.
- B) Esiste una **Host Protected Area (HPA)** di 2.113 settori nascosta al normale indirizzamento OS/BIOS; un'acquisizione standard senza gestione HPA escluderebbe quei settori dall'immagine.
- C) Il disco è protetto da cifratura BitLocker sull'ultima partizione.
- D) Il disco utilizza settori 4Kn invece di 512e.

---

### Domanda 6 — Acquisizione Forense e Gestione dei Bad Sectors
Stai acquisendo un vecchio HDD danneggiato con `dd` / `dc3dd`. Perché è fondamentale specificare `conv=noerror,sync` (o `rec=on` in `dc3dd`)?

- A) Perché ripara fisicamente i settori magnetici danneggiati durante la lettura.
- B) Perché consente di continuare l'acquisizione dopo un errore di lettura e riempie i settori illeggibili con byte nulli (`0x00`), preservando l'allineamento esatto degli LBA e degli offset delle partizioni successive.
- C) Perché attiva automaticamente la compressione zlib in formato E01.
- D) Perché disabilita temporaneamente la DCO del disco.

---

### Domanda 7 — Scenario Pratico Hex: Decodifica MBR Partition Entry
Ispezionando il settore LBA 0 di un'immagine disco a offset `0x1BE`, trovi i seguenti 16 byte per la Partition Entry #1:
`80 01 01 00 07 FE FF FF 00 08 00 00 00 20 03 00`

Quali sono il **Tipo di Partizione** e lo **Starting LBA** (in decimale)?

- A) FAT32 (`0x07`), Starting LBA = `800`
- B) NTFS/exFAT (`0x07`), Starting LBA = `2048`
- C) Linux ext4 (`0x80`), Starting LBA = `2048`
- D) NTFS/exFAT (`0x07`), Starting LBA = `524288`

---

### Domanda 8 — GPT (GUID Partition Table) Recovery
Un sospettato ha azzerato intenzionalmente i primi 2 settori del disco (LBA 0 e LBA 1) di un drive partizionato **GPT** per nascondere le partizioni. Come può un esaminatore CCE recuperare la struttura delle partizioni?

- A) Non è possibile: senza LBA 1 l'intero disco è irrecuperabile e si può solo fare carving.
- B) Analizzando il **Backup GPT Header e la Backup Partition Entry Array** memorizzati negli **ultimi 33 settori** del disco fisico.
- C) Leggendo la copia di backup del MBR situata a LBA 63.
- D) Leggendo il file `$MFTMirr` a LBA 2.

---

### Domanda 9 — Calcolo LBA su FAT32
Una partizione FAT32 inizia a **LBA 2048**. Dal VBR leggi: `Bytes per Sector = 512`, `Sectors per Cluster = 8`, `Reserved Sectors = 32`, `Number of FATs = 2`, `Sectors per FAT = 1000`. A quale **LBA assoluto** del disco inizia il **Cluster 5**?

- A) `4080`
- B) `4104`
- C) `4120`
- D) `6080`

---

### Domanda 10 — File Eliminati su FAT32
Un utente elimina un file di 15 MB su una chiavetta USB formattata **FAT32** da 64 GB utilizzando Windows 11. Cosa accade a livello binario nella Directory Entry del file eliminato?

- A) L'intera directory entry da 32 byte viene sovrascritta con `0x00`.
- B) Il primo byte del nome diventa `0xE5`, la cluster chain nella FAT viene azzerata e Windows **azzera anche i 2 byte High Cluster (`0x14–0x15`)**, rendendo spesso necessario il data carving o la ricostruzione dell'offset superiore su volumi grandi.
- C) Il primo byte diventa `0xE5`, ma sia High Cluster sia Low Cluster e l'intera FAT chain rimangono intatti.
- D) Il file viene spostato nel record `$MFT` con flag `0x0000`.

---

### Domanda 11 — NTFS MFT: Resident vs Non-Resident
Analizzando un record MFT da 1024 byte relativo a un file di testo chiamato `password.txt` di soli **64 byte**, noti che l'attributo `$DATA` (`0x80`) ha il flag *Non-Resident* impostato a `0x00`. Dove si trova il contenuto del file?

- A) In un cluster allocato nella Data Area indicato da un Data Run.
- B) Direttamente memorizzato **all'interno del record MFT stesso** (*Resident Data*), senza occupare alcun cluster esterno nella Data Area.
- C) Nello spazio di File Slack del cluster 2.
- D) Nel file `$LogFile` di NTFS.

---

### Domanda 12 — Scenario Pratico Hex: Decodifica NTFS Data Run
In un attributo `$DATA` non-resident di un record MFT, leggi la seguente runlist esadecimale (terminata da `0x00`):
`21 10 00 04 00`

Qual è l'interpretazione esatta di questo Data Run?

- A) Lunghezza = **16 cluster**, Starting Cluster = **1024** (`0x0400`)
- B) Lunghezza = **1 cluster**, Starting Cluster = **16** (`0x0010`)
- C) Lunghezza = **4 cluster**, Starting Cluster = **16** (`0x0010`)
- D) Lunghezza = **16 cluster**, Starting Cluster = **4** (`0x0004`)

---

### Domanda 13 — Rilevamento Timestomping su NTFS
Esaminando un eseguibile sospetto `svchost_bak.exe` in NTFS con `istat`, confronti i timestamp degli attributi `$STANDARD_INFORMATION` (`$SI`) e `$FILE_NAME` (`$FN`):
- `$SI Created`: `2020-01-01 00:00:00.0000000 UTC`
- `$FN Created`: `2026-03-14 21:43:18.4829103 UTC`

Qual è la conclusione forense più probabile?

- A) Il file è stato semplicemente copiato da una chiavetta USB nel 2020.
- B) Forte indicatore di **Timestomping** (manipolazione anti-forense): l'attaccante ha retrodatato `$SI` tramite API user-space (lasciando sub-secondi azzerati), mentre `$FN` — aggiornato dal kernel NTFS — riflette la creazione reale del 2026.
- C) È un normale comportamento del fuso orario FAT32.
- D) Il record MFT è corrotto (`BAAD`) e i dati non sono leggibili.

---

### Domanda 14 — File Signatures & Signature Mismatch
Durante l'esame del Practical Test Media #2, trovi un file chiamato `thumbs_cache.db` il cui header esadecimale inizia con **`50 4B 03 04`** e contiene al suo interno `[Content_Types].xml` e `word/document.xml`. Di che tipo di file si tratta realmente?

- A) Un database SQLite 3 corrotto.
- B) Un file di immagine JPEG con metadati EXIF.
- C) Un documento **Microsoft Word OOXML (`.docx`)** (basato su container ZIP) rinominato con estensione `.db`.
- D) Un documento Microsoft Word legacy OLE2 (`.doc`).

---

### Domanda 15 — Trappola del Carving JPEG
Esegui un header/footer carving manuale di un'immagine JPEG (`FF D8 FF E1 ... FF D9`) dall'unallocated space, ma il file risultante ha dimensioni molto ridotte (160x120 pixel) e appare sfocato, anche se i cluster successivi contengono ancora dati compressi dell'immagine. Qual è la causa più probabile?

- A) Il carver si è fermato al footer **`FF D9` della thumbnail EXIF incorporata** nell'header dell'immagine anziché al `FF D9` finale del JPEG principale.
- B) Il file JPEG è cifrato con AES-256.
- C) Il magic byte del JPEG è `89 50 4E 47`, non `FF D8 FF E1`.
- D) I file JPEG non hanno footer.

---

### Domanda 16 — Windows Artifacts: Prova di Navigazione di Cartelle Eliminate
Un indagato nega di aver mai aperto una cartella chiamata `Progetti_Segreti` contenuta su una chiavetta USB che è stata successivamente distrutta. Quale artefatto Windows (presente in `UsrClass.dat`) può dimostrare con precisione che l'utente ha aperto e navigato quella cartella in Esplora Risorse?

- A) `C:\Windows\Prefetch`
- B) **Shellbags** (`Local Settings\Software\Microsoft\Windows\Shell\BagMRU`)
- C) `SAM\Domains\Account\Users`
- D) `Security.evtx` Event ID 4624

---

### Domanda 17 — Windows Recycle Bin (`$I` vs `$R`)
Nel percorso `C:\$Recycle.Bin\S-1-5-21-...\` trovi la coppia di file `$I9X2A1B.pdf` (544 byte) e `$R9X2A1B.pdf` (1.420.800 byte). Qual è la funzione esatta di `$I9X2A1B.pdf`?

- A) Contiene l'indice crittografico per decifrare il PDF.
- B) Contiene i **metadati della cancellazione**: percorso originale completo del file, dimensione originale e **timestamp esatto (UTC) di invio al Cestino**.
- C) Contiene il contenuto reale del file PDF eliminato.
- D) È un file temporaneo di Adobe Reader senza valore forense.

---

### Domanda 18 — Windows Registry: Programmi Eseguiti (UserAssist)
Analizzando `NTUSER.DAT` trovi la chiave `Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{CEBFF5CD-...}\Count` con nomi di valori apparentemente illeggibili come `P:\Hfref\Wbua\Qrfxgbc\gbef.rkr`. Come devi decodificarli?

- A) Base64
- B) **ROT-13** (`P:\Hfref\...` -> `C:\Users\John\Desktop\tors.exe`)
- C) UTF-16 Big-Endian
- D) XOR con chiave `0xFF`

---

### Domanda 19 — Timestamp FAT vs NTFS nella Forensic Timeline
Stai integrando nella stessa timeline eventi provenienti da un disco di sistema **NTFS** e da una chiavetta USB **FAT32** usata sullo stesso PC (configurato su `UTC+1 / Europe/Rome`). Quale insidia devi gestire obbligatoriamente per evitare errori nella timeline?

- A) NTFS usa ora locale e FAT32 usa UTC.
- B) NTFS memorizza i timestamp in **UTC** (precisione 100 ns), mentre FAT32 memorizza i timestamp in **ora locale senza timezone** (con risoluzione di 2 secondi per *Modified* e **solo la data** per *Accessed*): occorre convertire i timestamp FAT32 in UTC applicando il fuso orario registrato in `SYSTEM\...\TimeZoneInformation`.
- C) FAT32 non memorizza alcun timestamp di creazione o modifica.
- D) Entrambi i file system memorizzano sempre i timestamp in Unix Epoch UTC.

---

### Domanda 20 — Errori Fatali nel Forensic Examination Report CCE
Quale delle seguenti frasi inserite nella sezione *Conclusions* di un Forensic Report per il Practical Test Media #3 ISFCE CCE costituisce un **errore grave** capace di compromettere la valutazione?

- A) *"Il file `C:\Users\mrossi\Documents\listino.xlsx` (SHA-256: `a3f1...`) è stato creato il `2026-02-10 14:22:05 UTC` secondo l'attributo NTFS `$FILE_NAME`."*
- B) *"L'analisi dei metadati EXIF dell'immagine recuperata a offset byte `14827520` mostra coordinate GPS `45.4642 N, 9.1900 E` e modello dispositivo `Apple iPhone 14`."*
- C) *"Sulla base dei file eliminati nel Cestino e della cronologia browser, è evidente che Mario Rossi è colpevole di furto intenzionale di segreti aziendali."*
- D) *"L'archivio `backup.zip` (MD5: `9b2e...`) risulta protetto da cifratura AES-256; i tentativi con dizionario derivato dall'evidenza non hanno permesso la decifrazione del contenuto."*

---

## Soluzioni Dettagliate

| # | Risposta | Spiegazione Tecnica |
| :-: | :-: | :--- |
| **1** | **D** | I 5 fattori **Daubert** sono: *Testability*, *Peer Review & Publication*, *Known/Potential Error Rate*, *Standards & Controls*, *General Acceptance*. Non esiste alcun obbligo di usare software commerciale: anche script open-source o custom sono ammissibili se adeguatamente **validati e testati**. A, B e C sono fattori Daubert autentici. |
| **2** | **B** | Per le **FRE 1001–1003**, una copia forense bitstream la cui integrità è dimostrata da hash crittografico (es. MD5/SHA-256) ha pieno valore probatorio come *Original/Duplicate*. A è errata (non si lavora mai sul disco originale in aula); C è errata (la compressione E01 è lossless e verificata); D è errata. |
| **3** | **B** | Regola aurea forense: **mai alterare** le impostazioni del sistema sequestrato (incluso il BIOS). Si documenta lo scarto (*clock skew*) rispetto a una sorgente NTP/atomica e lo si applica solo in fase di analisi della timeline. A e C alterano lo stato originale; D è falsa (NTFS usa l'orologio di sistema che eredita dal BIOS/OS). |
| **4** | **B** | Un Hardware Write Blocker blocca solo i comandi sul bus provenienti dall'host. Una volta alimentato, il controller FTL dell'SSD può eseguire **Garbage Collection** autonoma su blocchi già marcati da TRIM. A è falsa; C è falsa (TRIM opera su NTFS/ext4/APFS); D è rischiosa e non protegge al boot né blocca GC. |
| **5** | **B** | `hdparm -N` mostra `settori_visibili / settori_nativi_totali`. La differenza ($976773168 - 976771055 = 2113$) indica una **HPA attiva** di 2.113 settori che verrebbero saltati da un imaging standard. A, C e D sono concetti estranei all'output di `hdparm -N`. |
| **6** | **B** | `conv=noerror,sync` (o `rec=on` in `dc3dd`) impedisce l'aborto dell'imaging su errore I/O e scrive zeri (`0x00`) al posto dei settori illeggibili, mantenendo inalterato il conteggio totale dei settori e l'offset LBA di tutto ciò che segue. A, C e D sono false. |
| **7** | **B** | Offset `+0x04` = `0x07` -> **NTFS/exFAT**. Offset `+0x08..0x0B` = `00 08 00 00` -> letto in **Little-Endian** diventa `0x00000800` = $8 \times 256 = \mathbf{2048}$. (`0x80` a offset `0x00` è il Bootable Flag, non il tipo di partizione). |
| **8** | **B** | La specifica **GPT** prevede sempre una copia completa di backup (*Backup Partition Entry Array* + *Backup GPT Header*) negli **ultimi 33 settori** del disco fisico. A è falsa; C e D riguardano rispettivamente MBR legacy e NTFS (non la tabella partizioni GPT). |
| **9** | **B** | Formula FAT32: $\text{DataStart} = 2048 + 32 + (2 \times 1000) = 4080$ (che corrisponde al **Cluster 2**). Per il **Cluster 5**: $4080 + (5 - 2) \times 8 = 4080 + 24 = \mathbf{4104}$. (Errore tipico: dimenticare di sottrarre 2 al numero di cluster, ottenendo 4120 = distrattore C). |
| **10** | **B** | Comportamento critico di Windows su **FAT32**: oltre a scrivere `0xE5` sul primo byte e azzerare la FAT chain, Windows azzera i 2 byte *High Cluster* (`0x14–0x15`). A, C e D sono errate (`$MFT` appartiene a NTFS, non FAT32). |
| **11** | **B** | In NTFS, file piccoli (tipicamente < ~700 byte) sono memorizzati come **Resident Data** (`Non-Resident flag = 0x00`) direttamente dentro il record MFT da 1024 byte, senza allocare cluster nella Data Area. A descrive dati *Non-Resident*; C e D sono errate. |
| **12** | **A** | Runlist `21 10 00 04`: header `0x21` -> nibble basso `1` = **1 byte** per lunghezza (`0x10` = **16 cluster**); nibble alto `2` = **2 byte** per offset cluster iniziale (`00 04` in Little-Endian = `0x0400` = $4 \times 256 = \mathbf{1024}$). `00` finale chiude la runlist. |
| **13** | **B** | Un `$SI Created` anteriore a `$FN Created` (specie con frazione di secondo `.0000000`) è la firma classica del **Timestomping**: tool user-space modificano `$SI` tramite API Windows, ma non riescono a modificare `$FN` (gestito dal kernel NTFS). A, C e D sono errate. |
| **14** | **C** | `50 4B 03 04` (`PK..`) è la firma ZIP, usata dai formati Office Open XML (`.docx`, `.xlsx`, `.pptx`). La presenza di `word/document.xml` identifica inequivocabilmente un **`.docx`** rinominato in `.db`. A (`SQLite format 3`), B (`FF D8 FF`) e D (`D0 CF 11 E0`) hanno firme diverse. |
| **15** | **A** | I file JPEG EXIF (`FF D8 FF E1`) contengono spesso una **thumbnail integrata** che ha un proprio header `FF D8` e un proprio footer **`FF D9` interno**. Un carving ingenuo che si ferma al primo `FF D9` estrae solo la miniatura! B, C e D sono errate. |
| **16** | **B** | Le **Shellbags** (in `UsrClass.dat` e `NTUSER.DAT`) tracciano le preferenze di visualizzazione delle cartelle aperte in Windows Explorer, dimostrando l'accesso a cartelle locali, di rete o su USB **anche dopo la loro eliminazione o rimozione**. A traccia esecuzione di `.exe`; C riguarda account locali; D riguarda logon. |
| **17** | **B** | Nel Recycle Bin di Windows moderno, **`$I`** (*Info/Index*) memorizza i metadati (percorso originale, dimensione, timestamp UTC di cancellazione), mentre **`$R`** (*Raw/Real*) contiene il file vero e proprio. A, C e D sono errate. |
| **18** | **B** | Windows codifica i nomi delle chiavi in **UserAssist** utilizzando il cifrario **ROT-13** (spostamento di 13 lettere nell'alfabeto latino: `P`->`C`, `Hfref`->`Users`, `Qrfxgbc`->`Desktop`). A, C e D sono errate. |
| **19** | **B** | **NTFS** usa sempre **UTC** (64-bit FILETIME, risoluzione 100 ns); **FAT** usa **ora locale** senza fuso orario (risoluzione 2s su Modified, solo data su Accessed). Per correlarli correttamente occorre leggere `TimeZoneInformation` nel Registry e normalizzare tutto in UTC. A, C e D sono errate. |
| **20** | **C** | Dichiarare *"è evidente che Mario Rossi è colpevole di furto intenzionale"* viola il **Codice Etico ISFCE** e il ruolo imparziale dell'esperto: l'esaminatore riporta **fatti tecnici oggettivi** (A, B e D sono esempi perfetti di reporting CCE), lasciando le valutazioni di colpevolezza e intenzionalità esclusivamente al giudice/giuria. |
