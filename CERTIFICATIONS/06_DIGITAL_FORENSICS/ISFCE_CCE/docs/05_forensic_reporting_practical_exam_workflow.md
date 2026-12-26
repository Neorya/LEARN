# 05 — Forensic Reporting & Practical Exam Workflow

> **Peso indicativo d'esame**: ~15% (scritto) + **fattore decisivo (Pass/Fail)** nei 3 Practical Test Media del CCE.
> **Obiettivo**: Padroneggiare il workflow operativo completo dei 3 esami pratici ISFCE CCE, redigere un *Forensic Examination Report* ineccepibile, costruire timeline accurate e prevenire tutti gli errori fatali che portano alla bocciatura in sede di revisione indipendente.

---

## 1. Come Funzionano i 3 Practical Test Media del CCE

Una volta superato l'esame scritto online ($\ge 80\%$), il candidato riceve accesso in sequenza (o in blocco controllato) a **3 immagini forensi reali** (*Practical Test Media 1, 2 e 3*), ciascuna accompagnata da uno scenario investigativo fittizio (es. frode interna, furto di proprietà intellettuale, abuso di risorse aziendali, illecito informatico).

### Processo di Valutazione ISFCE (*Independent Peer Review*)
- Ogni report consegnato dal candidato viene valutato da **esaminatori CCE certificati indipendenti**.
- Non viene valutato solo *cosa* hai trovato, ma **come lo hai trovato, verificato e documentato**.
- Se il revisore non riesce a verificare le tue affermazioni partendo dal report (mancano path esatti, hash, offset, fuso orario, o ci sono conclusioni speculative non supportate da prove), il test pratico viene **respinto**.

---

## 2. Workflow Operativo Standard per Ogni Practical Test Media

Seguire rigorosamente questa sequenza in 7 fasi elimina le sviste e garantisce completezza:

```
[1. Ricezione & Verifica Hash] -> [2. Backup Master + Working Copy] -> [3. Disk/Partition/FS Analysis]
                                                                                     |
[7. Peer Self-Review & Invio]  <- [6. Stesura Report CCE]  <- [5. Timeline & Correlazione] <- [4. Deep Analysis & Carving]
```

### Fase 1 — Ricezione, Verifica Hash e Preparazione Ambiente
1. Scaricare l'immagine test e calcolare immediatamente **MD5 e SHA-256**, confrontandoli con gli hash forniti da ISFCE.
2. Conservare l'immagine originale intatta in una cartella sola lettura (`Master_Evidence/`).
3. Creare una copia di lavoro (`Working_Copy/`) e verificare che l'hash della copia corrisponda al 100%.
4. Aprire un file di **Contemporaneous Examination Notes** registrando data/ora UTC, OS della workstation forense e **versioni esatte di tutti i tool** usati.

### Fase 2 — Analisi Strutturale (Low-Level)
- Verificare lo schema di partizionamento (`mmls`): controllare eventuali **partizioni eliminate**, spazio non partizionato (*unpartitioned space*) e settori nascosti tra MBR e prima partizione (LBA 1–2047).
- Analizzare il VBR/Superblock (`fsstat`): tipo di file system, dimensione cluster, fuso orario, numero di serie del volume (*Volume Serial Number*).

### Fase 3 — Analisi Sistematica del Contenuto (Checklist Anti-Omissione)
Eseguire **tutti** i seguenti controlli su ogni partizione:
1. **File attivi** (inclusi file nascosti e di sistema).
2. **File eliminati** (MFT / Directory Entry + `$Recycle.Bin` `$I`/`$R`).
3. **File Signature Analysis (Signature Mismatch)**: confrontare l'estensione di **ogni file** con i suoi magic bytes!
4. **Alternate Data Streams (ADS)** (su NTFS).
5. **Unallocated Space & File Slack**: keyword search (ASCII + UTF-16LE!) e data carving completo (JPEG, PNG, GIF, PDF, ZIP/OOXML, OLE2, LNK, testo).
6. **Metadati interni**: EXIF su tutte le immagini, `docProps` su documenti Office, metadati PDF, dati in coda al footer (*trailing data* / steganografia).
7. **Artefatti OS/Applicativi**: Registry hives, LNK, Prefetch, Shellbags, Email (`.pst`, `.ost`, `.eml`, `.mbox`), Browser history/cache/downloads, Chat logs, archivi compressi/protetti da password.
8. **Dual-Tool Verification**: confermare ogni evidenza rilevante con un secondo strumento o ispezione Hex manuale.

---

## 3. Struttura Rigorosa del Forensic Examination Report (Standard CCE)

Un report CCE professionale deve essere **chiaro, oggettivo, comprensibile anche a un giudice/giuria non tecnico**, ma tecnicamente inattaccabile nella sezione di dettaglio.

### Sezioni Obbligatorie del Report CCE

| # | Sezione | Contenuto Essenziale Richiesto |
| :-: | :--- | :--- |
| **1** | **Title Page & Case Information** | Titolo del caso, Case Number, data del report, nome/qualifiche dell'esaminatore, committente/richiedente. |
| **2** | **Executive Summary** | Sintesi chiara e non tecnica (max 1 pagina) dello scopo dell'incarico e dei principali risultati oggettivi. Nessuna opinione legale ("colpevole/innocente"). |
| **3** | **Evidence Received & Chain of Custody** | Elenco reperti/immagini ricevute, identificativi univoci, formato immagine, **Hash MD5 e SHA-256 di acquisizione e verifica**, integrità confermata. |
| **4** | **Examination Environment & Methodology** | Workstation usata, elenco di **tutti i tool forensi con numero di versione esatto**, metodo di validazione, riferimento temporale (UTC + fuso orario del sistema analizzato). |
| **5** | **Disk & File System Overview** | Geometria dell'immagine, dimensione in byte/settori, tabella partizioni (LBA inizio/fine, tipo), dettagli file system (cluster size, Volume Serial Number, OS rilevato). |
| **6** | **Detailed Examination Findings** | Cuore del report: ogni evidenza presentata con **percorso completo** (o offset LBA/byte se da unallocated/carving), stato (Attivo/Eliminato/Carved), dimensione, **hash MD5/SHA-256 del singolo file estratto**, timestamp MACB (in UTC + ora locale se rilevante), e significato tecnico oggettivo. |
| **7** | **Forensic Timeline** | Cronologia ordinata degli eventi chiave (creazione, accesso, modifica, cancellazione, navigazione, collegamento USB) con chiara indicazione della fonte di ogni timestamp (MFT `$SI`, `$FN`, EXIF, `$I`, Registry, EVTX). |
| **8** | **Conclusions (Objective Technical Summary)** | Riepilogo puntuale che collega i fatti tecnici trovati alle domande investigative iniziali, indicando eventuali limiti tecnici (es. file parzialmente sovrascritti o cifrati). |
| **9** | **Appendices & Exhibits** | Export dei file chiave (o hash list completa), screenshot Hex/artefatti leggibili, log di verifica hash (`ewfverify` / `sha256sum`), glossario dei termini tecnici per lettori non specialisti. |

---

## 4. Costruzione della Forensic Timeline (MACB & Plaso/TSK)

La timeline correla eventi provenienti da fonti eterogenee (file system, Registry, LNK, browser, EXIF, log) per ricostruire la sequenza esatta delle azioni.

### Significato dei Timestamp MACB (NTFS / FAT)
- **M (Modified)**: contenuto del file modificato.
- **A (Accessed)**: file letto/aperto (su Windows moderni spesso disabilitato per performance via `NtfsDisableLastAccessUpdate`, tranne su Win10+ in configurazioni specifiche).
- **C (Changed / MFT Entry Modified — solo NTFS)**: metadati del record MFT modificati (rinomina, cambio permessi, spostamento).
- **B (Born / Created)**: creazione del file nel volume corrente.

### Comandi CLI per Timeline Forense con The Sleuth Kit
```bash
# 1. Estrae il bodyfile (formato pipe-delimited) dalla partizione NTFS a LBA 2048
fls -r -m "C:/" -o 2048 /tmp/evidence.raw > /tmp/bodyfile.txt

# 2. Genera la timeline ordinata cronologicamente in UTC con mactime
mactime -b /tmp/bodyfile.txt -d -z UTC > /tmp/timeline_utc.csv

# 3. Filtrare la timeline su una finestra temporale di interesse
mactime -b /tmp/bodyfile.txt -d -z UTC 2026-01-15..2026-01-20 > /tmp/timeline_window.csv
```

> **Trappola d'esame (FAT vs NTFS Timestamps)**:
> - **NTFS** memorizza i timestamp in **UTC** (formato `FILETIME` 64-bit, intervalli da 100 nanosecondi dal `1601-01-01 00:00:00 UTC`).
> - **FAT12/16/32** memorizza i timestamp in **ORA LOCALE** (senza informazione di fuso orario!) e con risoluzione limitata: *Modified* ha risoluzione di **2 secondi**, *Accessed* memorizza **solo la DATA** (nessuna ora, quindi `00:00:00`)! Se dimentichi questo dettaglio nella timeline di un'immagine FAT, introdurrai errori di fuso orario e interpretazioni errate.

---

## 5. Errori Fatali che Portano alla Bocciatura Pratica CCE

Questa checklist riassume le cause più frequenti di fallimento nei 3 Practical Test Media ISFCE:

| # | Errore Fatale | Perché Causa Bocciatura | Come Evitarlo |
| :-: | :--- | :--- | :--- |
| **1** | **Mancata verifica/documentazione degli Hash** | Non dimostra integrità dell'immagine né dei file estratti (viola FRE 901 e standard ISFCE). | Inserire sempre MD5 + SHA-256 dell'immagine (ricezione + verifica) e di **ogni singolo file probatorio** citato. |
| **2** | **Non rilevare file rinominati (Signature Mismatch)** | Perdere un `.zip`, `.pdf` o `.jpg` camuffato da `.dll`/`.txt` significa perdere evidenze primarie del caso. | Eseguire sempre Signature Analysis su 100% dei file (es. `file`, Autopsy File Type ID, X-Ways). |
| **3** | **Ignorare Unallocated Space, File Slack e ADS** | Molte evidenze nei test CCE risiedono in file eliminati, slack space o Alternate Data Streams. | Eseguire carving completo su unallocated + keyword search raw (ASCII & UTF-16LE) + check ADS. |
| **4** | **Errori di Fuso Orario / Timestamp non specificati** | Riportare date senza indicare se sono UTC o Local Time rende la timeline ambiguamente inutilizzabile in tribunale. | Specificare **sempre** il fuso orario (`UTC`) su ogni timestamp e documentare `TimeZoneInformation`. |
| **5** | **Speculazione o Giudizi Legali ("L'utente è colpevole")** | Viola il Codice Etico ISFCE e l'imparzialità scientifica dell'esperto. | Usare linguaggio rigorosamente fattuale: *"L'account `jdoe` risultava autenticato al momento della creazione del file..."* — mai attribuire intenzionalità o colpevolezza. |
| **6** | **Report non riproducibile (mancano path/offset/versioni tool)** | Il revisore indipendente non può verificare da dove provenga il reperto. | Per ogni reperto indicare: Partition, Path completo (o LBA/Byte offset), MFT/Inode #, Hash, Tool + versione. |
| **7** | **Affidarsi ciecamente a un solo tool senza verifica Hex** | Un bug o una mancata decodifica (es. EXIF comment, trailing data, FAT32 deleted high cluster) passa inosservata. | Verificare sempre manualmente in Hex Editor (`HxD`/`xxd`) e incrociare con un secondo tool (TSK + Autopsy/FTK). |

### Checklist Finale Pre-Consegna Report CCE
- [ ] Hash MD5 e SHA-256 dell'immagine originale verificati e riportati correttamente.
- [ ] Versioni esatte di tutti i tool forensi elencate nella metodologia.
- [ ] Tutti i timestamp etichettati esplicitamente con fuso orario (`UTC`).
- [ ] Signature mismatch controllato su tutti i file attivi ed eliminati.
- [ ] Unallocated space, File Slack, Recycle Bin, Metadati EXIF/Office/PDF e archivi protetti analizzati.
- [ ] Nessuna speculazione, opinione personale o affermazione di colpevolezza nel testo.
- [ ] Ogni file probatorio referenziato con percorso completo/offset, dimensione e hash univoco.
