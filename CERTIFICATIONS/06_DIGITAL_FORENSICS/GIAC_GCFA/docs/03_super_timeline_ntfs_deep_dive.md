# Dominio 3: Super Timeline Analysis & NTFS Deep Dive

La ricostruzione temporale ad alta risoluzione (**Super Timeline**) e l'analisi approfondita delle strutture interne del file system **NTFS** rappresentano il cuore dell'esame GCFA (~25% del punteggio).

---

## 1. Super Timeline con Plaso (`log2timeline` & `psort`)

Una **Super Timeline** aggrega in un unico flusso cronologico artefatti eterogenei: file system (`$MFT`, `$UsnJrnl`), Windows Event Logs, Registry Hives, Prefetch, browser history e LNK files.

### Workflow a Due Fasi

```
[ Immagine Disco / Raccolta KAPE ]
               │
               ▼  (Fase 1: Estrazione e Parsing)
      log2timeline.py  ──►  timeline.plaso (Storage file)
               │
               ▼  (Fase 2: Filtraggio e Formattazione)
          psort.py     ──►  super_timeline.csv (L2TCSV / Dynamic)
```

### Comandi CLI Reali

```bash
# Fase 1: Creazione del file .plaso da immagine disco o directory di triage
log2timeline.py --storage-file /cases/host01.plaso /cases/host01_image.E01

# Fase 1 (Mirata): Limitare i parser per velocizzare il triage
log2timeline.py --parsers "win7,mft,usnjrnl" --storage-file /cases/host01.plaso /cases/host01_triage/

# Fase 2: Esportazione filtrata per finestra temporale (UTC) in formato CSV
psort.py -o l2tcsv -w /cases/host01_window.csv /cases/host01.plaso \
  "date > '2026-10-01 00:00:00' AND date < '2026-10-05 23:59:59'"

# Analisi statistiche rapide sul contenitore .plaso
pinfo.py /cases/host01.plaso
```

### Analisi della Timeline: Pivot Point
Non si legge mai una Super Timeline dalla prima all'ultima riga. Si identifica un **Pivot Point** (es. timestamp di un alert, creazione di un file malevolo o logon anomalo) e si analizza la finestra temporale immediatamente precedente e successiva (es. ±15 minuti), applicando filtri per rimuovere il rumore di fondo.

---

## 2. NTFS Deep Dive: `$MFT` (Master File Table)

In NTFS, ogni file e directory è descritto da un record di **1024 byte** all'interno di `$MFT`. I file molto piccoli (tipicamente < ~700 byte) possono essere memorizzati direttamente all'interno del record MFT stesso (**Resident Data**); i file più grandi usano puntatori a cluster esterni (**Non-Resident Data**).

### Attributi Critici del Record `$MFT`

| Attributo | Codice Hex | Descrizione |
| :--- | :---: | :--- |
| **`$STANDARD_INFORMATION` (`$SI`)** | `0x10` | Contiene i timestamp MACB mostrati da Windows Explorer e strumenti standard. **Facilmente modificabile** da API user-mode (`SetFileTime`). |
| **`$FILE_NAME` (`$FN`)** | `0x30` | Contiene il nome del file, il riferimento alla directory padre e un secondo set di timestamp MACB. **Modificato solo dal kernel NTFS** (non alterabile tramite standard API user-mode). |
| **`$DATA`** | `0x80` | Contiene i dati del file (resident o runlist non-resident). Può avere **Alternate Data Streams (ADS)** come `:Zone.Identifier`. |
| **`$INDEX_ROOT` / `$INDEX_ALLOCATION`** | `0x90` / `0xA0` | Strutture B-Tree utilizzate dalle directory per elencare i file contenuti (`$I30`). |

---

## 3. Rilevazione del Timestomping: `$SI` vs `$FN`

Il **timestomping** è una tecnica anti-forense in cui l'attaccante retrodata i timestamp di un eseguibile malevolo per mimetizzarlo tra i file di sistema.

### Regole Forensi per Identificare il Timestomping
Confrontando i timestamp MACB (Modified, Accessed, Changed, Born/Created) di `$STANDARD_INFORMATION` e `$FILE_NAME`:

1. **`$SI` Born < `$FN` Born**: in condizioni normali su NTFS, la data di creazione (`Born`) in `$SI` non dovrebbe essere precedente a quella in `$FN` (a meno di copia del file tra volumi con mantenimento del Modified, ma `Born` in `$FN` riflette quando il file è apparso in quel volume/directory). Se `$SI` mostra un anno remoto (es. `2019`) mentre `$FN` mostra la data dell'incidente (es. `2026`), è un forte indicatore di timestomping.
2. **Azzeramento dei nanosecondi**: molti strumenti di timestomping impostano i timestamp a precisione di secondi, lasciando zeri finali nei nanosecondi (es. `.0000000`) nel campo `$SI`, mentre i timestamp genuini NTFS hanno risoluzione a 100 nanosecondi.
3. **Discrepanza con `$MFT` Entry Number**: i record MFT vengono assegnati sequenzialmente. Un file con Entry Number alto (adiacente a file creati oggi) ma con timestamp `$SI` di 5 anni fa è altamente sospetto.

```bash
# Parsing della $MFT con MFTECmd (Eric Zimmerman)
MFTECmd.exe -f C:\Cases\HOST01\$MFT --csv C:\Cases\HOST01\out --csvf mft.csv
```

> **Trappola d'esame**: Quando un file viene **spostato** sullo stesso volume NTFS, i timestamp `$SI` e `$FN` in genere restano invariati (cambia solo il puntatore alla directory padre e il campo `Entry Modified`). Quando viene **copiato**, il campo `Created (Born)` viene aggiornato al momento della copia, mentre `Modified` mantiene il timestamp originale del file sorgente (`Modified < Created` è quindi normale per un file copiato, non è di per sé timestomping!).

---

## 4. `$UsnJrnl`, `$LogFile` e `$I30` Slack

Oltre a `$MFT`, NTFS mantiene tre artefatti essenziali per tracciare file cancellati, rinominati o modificati:

| Artefatto NTFS | Percorso / Struttura | Funzione Forense | Finestra Temporale |
| :--- | :--- | :--- | :--- |
| **`$UsnJrnl:$J`** | `$Extend\$UsnJrnl` (stream `$J`) | Change Journal: registra ogni creazione, modifica, rinomina e cancellazione di file con **Reason Flags** (es. `FILE_CREATE`, `RENAME_NEW_NAME`, `FILE_DELETE`). | Da giorni a settimane (buffer circolare) |
| **`$LogFile`** | Root del volume (`$LogFile`) | Transaction Journal NTFS per crash recovery: registra operazioni a livello di metadati con altissima granularità. | Poche ore (tipicamente 64 MB, si sovrascrive rapidamente) |
| **`$I30` (Directory Index)** | Attributi `0x90`/`0xA0` delle directory | Indice B-Tree dei file in una cartella. Lo **slack space** del B-Tree conserva spesso voci `$FN` di file già eliminati (nome, dimensione, timestamp `$FN`). | Finché il nodo B-Tree non viene riallocato |

### Comandi CLI per Parsing Artefatti NTFS

```bash
# Parsing di $UsnJrnl:$J con MFTECmd
MFTECmd.exe -f C:\Cases\HOST01\$J -m C:\Cases\HOST01\$MFT --csv C:\Cases\HOST01\out --csvf usnjrnl.csv

# Parsing degli indici di directory $I30 (incluso slack space)
MFTECmd.exe -f C:\Cases\HOST01\$I30 --csv C:\Cases\HOST01\out --csvf i30_slack.csv
```

---

## 5. Checklist Rapida Dominio 3
- Conoscere i due comandi Plaso: `log2timeline.py` (estrazione) e `psort.py` (filtraggio/esportazione).
- Ricordare che `$SI` è modificabile in user-mode, mentre `$FN` è gestito dal kernel NTFS.
- Non confondere un file **copiato** (`Modified < Created`) con il **timestomping** (`$SI Born < $FN Born` o nanosecondi azzerati).
- Usare `$UsnJrnl:$J` per tracciare creazione/rinomina/cancellazione su giorni/settimane, `$LogFile` per le ultime ore e `$I30` slack per recuperare metadati di file eliminati da una directory.
