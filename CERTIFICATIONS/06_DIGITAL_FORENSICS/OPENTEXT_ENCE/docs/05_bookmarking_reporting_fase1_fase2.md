# Modulo 05 — Bookmarking, Reporting & Preparazione Fase I e Fase II Pratica EnCE

## 1. Metodologia di Bookmarking e Tagging in EnCase

I **Bookmark** sono lo strumento centrale con cui EnCase collega gli artefatti scoperti durante l'esame al **Report Finale** (e alla verifica da parte degli esaminatori nella Fase II EnCE).

### Tipologie di Bookmark in EnCase

| Tipo di Bookmark | Funzione e Utilizzo | Quando Usarlo |
|---|---|---|
| **Notable File / Entry Bookmark** | Punta a un intero file o cartella nella Table Pane, includendo automaticamente metadati (path, MACB, dimensione, MD5/SHA-1). | Documenti incriminanti, immagini, eseguibili, allegati email, file `$I`/`$R`. |
| **Highlighted Data / Swept Data Bookmark** | Punta a una specifica sequenza di byte selezionati (evidenziati) nel View Pane (Hex/Text) e può applicare un **Data Type / View Type** (es. Windows Date/Time, Unix Timestamp, Text, Picture, GUID, Little-Endian Integer). | Chiavi in unallocated space, frammenti in file slack, record MFT grezzi, timestamp binari decodificati. |
| **Folder / Container Bookmark** | Cartella logica per organizzare i bookmark per quesito investigativo o categoria (es. `01_Case_Info`, `02_USB_History`, `03_Deleted_Files`, `04_Email_Evidence`). | **Obbligatorio** nella Fase II per mantenere il report ordinato e leggibile. |
| **Notes Bookmark** | Nota testuale esplicativa dell'esaminatore all'interno di una cartella di bookmark. | Spiegare la correlazione tra due artefatti (es. collegamento tra seriale USB in `USBSTOR` e `.lnk` dell'utente). |

### Tags vs Bookmarks
- **Tags**: etichette rapide assegnabili a migliaia di file durante il triage (es. `Privileged`, `Relevant`, `Follow-Up`, `Exfiltration`). Ottimi per filtrare e collaborare.
- **Bookmarks**: struttura gerarchica finale pronta per essere esportata nel **Report Template** (con commenti dettagliati e viste decodificate).

---

## 2. Generazione del Forensic Examination Report in EnCase

EnCase include **Report Templates** configurabili (HTML, RTF, PDF, CSV) che assemblano automaticamente le cartelle di bookmark. Tuttavia, un **Report Forense di livello EnCE Fase II** non è mai un semplice dump grezzo di EnCase: richiede un documento strutturato, chiaro, riproducibile e imparziale.

### Struttura Standard di un Forensic Report (Fase II EnCE)

```text
1. EXECUTIVE SUMMARY & CASE METADATA
   - Numero Caso, Esaminatore, Date di inizio/fine analisi
   - Scopo dell'incarico / Quesiti investigativi ricevuti
   - Sintesi ad alto livello delle conclusioni (oggettive, senza opinioni legali)

2. EVIDENCE RECEIVED & CHAIN OF CUSTODY
   - Elenco completo dei reperti (.E01 / .Ex01 / .L01)
   - Dati di acquisizione (strumento, write blocker, data, descrizione supporto)
   - Hash di acquisizione vs Hash di verifica (MD5 / SHA-1) e 0 CRC errors

3. EXAMINATION METHODOLOGY & TOOLS
   - Versione esatta di EnCase Forensic e di eventuali tool di validazione
   - Configurazione del caso: Time Zone rilevata dal Registry e applicata
   - Moduli Evidence Processor eseguiti e Hash Sets utilizzati (es. NSRL)

4. SYSTEM INFORMATION & USER PROFILES
   - OS, versione, build, Computer Name, Registered Owner, Install Date
   - Elenco account utente (Username, SID/RID, Last Login, cartelle profilo)
   - Configurazione rete (IP, MAC, Wi-Fi SSID) e periferiche USB collegate

5. DETAILED FINDINGS (Organizzati per Quesito Investigativo)
   - Per ogni reperto chiave:
     * Percorso completo (Full Path) e MFT/Inode se rilevante
     * Dimensione logica/fisica, stato (Allocated / Deleted / Carved)
     * Timestamp chiave (indicando chiaramente UTC vs Local Time!)
     * Valore Hash (MD5 / SHA-1)
     * Spiegazione tecnica oggettiva + correlazione tra artefatti
     * Riferimento a Bookmark / Allegato / Screenshot leggibile

6. TIMELINE OF KEY EVENTS (Cronologia Consolidata)
   - Tabella cronologica in ordine temporale con fonte dell'artefatto

7. CONCLUSIONS & APPENDICES
   - Risposte sintetiche e dirette a ogni domanda della consegna
   - Glossario tecnico (se destinato a pubblico non tecnico/legale)
   - Export Bookmark / Tabelle complete in appendice
```

> **Trappola d'esame (Fase II)**: Non scrivere **mai** conclusioni legali o soggettive come *"L'indagato è colpevole di furto di segreti industriali"* o *"John ha intenzionalmente cancellato le prove"*. Usa sempre un linguaggio forense oggettivo: *"L'account utente `jdoe` (SID `S-1-5-21-...-1001`) era autenticato al sistema al momento della creazione del file `$I4F9A2B.docx` alle 2026-04-12 14:32:10 UTC"*.

---

## 3. Catena di Custodia (Chain of Custody) e Ammissibilità Legale

In sede giudiziaria (standard **Daubert** / **Frye** negli USA, art. 244/354 c.p.p. e ISO/IEC 27037 in Italia/UE), la validità della prova digitale poggia su:
1. **Integrità**: dimostrata matematicamente tramite hash crittografici (`Acquisition Hash == Verification Hash`).
2. **Catena di Custodia (Chain of Custody)**: registro ininterrotto di chi ha preso in carico il reperto, quando, dove è stato custodito, chi vi ha avuto accesso e perché.
3. **Ripetibilità e Verificabilità**: un secondo consulente forense indipendente, applicando la stessa metodologia sulla copia forense, deve giungere agli stessi risultati.
4. **Dual-Tool Verification**: in caso di artefatti critici o contestati (es. timestamp anomali, file carved, chiavi Registry), confermare il risultato con un secondo strumento indipendente (es. Sleuth Kit / Registry Explorer / SQLite Browser) rafforza enormemente la tenuta probatoria.

---

## 4. Strategia Dettagliata per la Fase I (Esame Scritto EnCE)

### Formato e Regole
- **180 domande** in **120 minuti** (media: **40 secondi a domanda**).
- **Soglia di superamento**: **80%** (144 risposte esatte).
- Tipologie di domande:
  - **Concetti teorici forensi**: MBR/GPT, FAT/NTFS, file slack, hashing, write blocking, chain of custody.
  - **Operatività EnCase**: opzioni dell'Evidence Processor, significato di `Alias`/`Bad`/`Unknown`, operatori GREP (`#`, `\xNN`, Unicode), tipi di bookmark, formati `.E01`/`.Ex01`/`.L01`/`.Lx01`.
  - **Conversioni binarie/esadecimali e Little-Endian**: leggere un Starting LBA da una riga hex dell'MBR, convertire offset o dimensioni cluster, riconoscere magic bytes (`FF D8 FF`, `50 4B 03 04`, `4D 5A`, `46 49 4C 45`, `72 65 67 66`).

### Tecnica dei 2 Passaggi per Non Finire il Tempo
1. **Passaggio 1 (minuti 0–85)**: rispondi immediatamente a tutte le domande che conosci con sicurezza (< 25 sec ciascuna). Se una domanda richiede calcoli hex o rilettura di uno scenario lungo, seleziona la tua miglior stima iniziale e clicca **Flag for Review**.
2. **Passaggio 2 (minuti 85–115)**: torna solo sulle domande marcate con calma, verifica i calcoli Little-Endian e le conversioni.
3. **Controllo Finale (minuti 115–120)**: assicurati che nessuna domanda sia rimasta senza risposta (non esiste penalità per risposta errata).

---

## 5. Strategia Dettagliata per la Fase II (Esame Pratico EnCE)

Dopo aver superato la Fase I, hai fino a **1 anno** per richiedere il pacchetto della **Fase II**, e **60 giorni solari** dalla ricezione per consegnare il tuo **Forensic Examination Report** (e i relativi file di supporto richiesti dalle istruzioni ufficiali).

### Checklist Operativa dei 60 Giorni (Fase II)

| Giorni | Fase Operativa | Azioni Obbligatorie |
|---|---|---|
| **Giorni 1–3** | **Intake & Verification** | Leggi tutte le istruzioni ufficiali 2 volte. Verifica l'integrità dei file `.E01`/`.L01` ricevuti (`Verification Hash == Acquisition Hash`). Crea il caso EnCase con struttura ordinata. |
| **Giorni 4–7** | **Triage & Time Zone** | Analizza `SYSTEM`, `SOFTWARE`, `SAM` prima di tutto. Ricava la **Time Zone** esatta del sistema target e impostala sul device in EnCase! Documenta OS, utenti, SID e periferiche. |
| **Giorni 8–18** | **Processing & Deep Analysis** | Esegui **Evidence Processor** completo (Recover Folders, Signature Analysis, Hash Analysis con NSRL, Expand Compound Files, Index Text, Email, Internet Artifacts, File Carving mirato). |
| **Giorni 19–35** | **Indagine Mirata & Correlazione** | Rispondi a ogni quesito investigativo: verifica file cancellati, `$Recycle.Bin`, `.lnk`, `USBSTOR`, `UserAssist`, `Prefetch`, email, browser SQLite, ADS, file `Alias` (estensioni cambiate!), file slack e unallocated space. |
| **Giorni 36–48** | **Bookmarking & Validazione** | Organizza i bookmark in cartelle chiare. Fai **dual-tool verification** sui reperti chiave. Costruisci la Timeline consolidata. |
| **Giorni 49–57** | **Stesura & Revisione Report** | Redigi il report in formato pulito (PDF + eventuali allegati richiesti). Controlla ortografia, coerenza dei fusi orari (UTC vs Local), presenza di tutti gli hash e chiarezza degli screenshot. |
| **Giorni 58–60** | **Consegna Anticipata** | Rileggi la rubrica ufficiale voce per voce e invia con almeno 48 ore di margine rispetto alla scadenza. |

### Gli Errori più Comuni che Fanno Fallire la Fase II (Passing Score: 85%)
1. **Dimenticare di verificare gli hash dell'evidenza** o omettere la verifica nel report.
2. **Fuso orario errato o non dichiarato** (mescolare UTC e Local Time nella timeline senza specificarlo).
3. **Non espandere i Compound Files** (perdendo prove nascoste dentro `.zip`, `.docx` o `.pst`).
4. **Non controllare i file con Signature = `Alias`** (immagini o archivi rinominati con estensioni innocue come `.dll` o `.txt`).
5. **Report disordinato o incompleto**: rispondere solo "Sì/No" senza indicare percorso completo, hash MD5/SHA-1, timestamp e metodologia con cui la prova è stata trovata.
6. **Linguaggio non oggettivo** o mancata distinzione tra fatti verificati e ipotesi.

---

## 6. Riepilogo Rapido per l'Esame (Modulo 05)
- **Fase I**: 180 domande, 120 minuti, passing score **80%**.
- **Fase II**: pratica su Evidence Files con EnCase + Forensic Report, 60 giorni di tempo, passing score **85%**.
- **Validità EnCE**: 3 anni (32 CPE per il rinnovo).
- **Bookmark**: usare *Notable/Entry* per file interi e *Highlighted Data* per byte grezzi/decodifiche in unallocated/slack.
- **Report Forense**: oggettivo, ripetibile, completo di Chain of Custody, Verification Hash, Time Zone e correlazione degli artefatti.
