# Modulo 01 — Architettura EnCase, Evidence Files (`E01`/`Ex01`/`L01`/`Lx01`) & Acquisizione

## 1. Architettura di EnCase Forensic

**OpenText EnCase Forensic** è una piattaforma forense integrata basata su un'architettura **read-only rispetto ai reperti**: EnCase non modifica mai il file di evidenza originale; tutte le analisi, annotazioni, bookmark, tag, risultati dell'Evidence Processor e indici sono salvati nei file di caso (`.case`, `.EvidenceCache`, `.EnPack`).

```text
+-----------------------------------------------------------------------+
|                        EnCase Forensic Workstation                    |
|                                                                       |
|  +-----------------------+     +-----------------------------------+  |
|  |   Case File (.case)   |     |       Evidence Cache Folder       |  |
|  |  - Metadati caso      |     |  - Indici testuali / Hash / Meta  |  |
|  |  - Bookmark & Tag     |     |  - Risultati Evidence Processor   |  |
|  |  - Conditions/Filters |     |  - File estratti / Compound cache |  |
|  +-----------+-----------+     +-----------------+-----------------+  |
|              |                                   |                    |
|              +-----------------+-----------------+                    |
|                                v                                      |
|              +-----------------------------------+                    |
|              |      EnCase Read-Only Engine      |                    |
|              |  (Tree | Table | View | Hex/Text) |                    |
|              +-----------------+-----------------+                    |
+--------------------------------|--------------------------------------+
                                 | Read-Only Stream + CRC Verification
                                 v
        +--------------------------------------------------+
        |  Evidence Files (.E01 / .Ex01 / .L01 / .Lx01)    |
        |  Acquisiti via Tableau / EnCase Imager / LinEn   |
        +--------------------------------------------------+
```

### Struttura dell'Interfaccia (4 Quadranti Classici)
1. **Tree Pane** (in alto a sinistra): gerarchia logica dei dispositivi, partizioni, cartelle e file composti montati.
2. **Table Pane** (in alto a destra): elenco tabellare di file/cartelle con colonne filtrabili (Name, File Ext, Category, Signature, Logical Size, Physical Size, Created/Written/Accessed, MD5/SHA-1, Starting Extent, Permissions).
3. **View Pane** (in basso a sinistra): visualizzazione del contenuto selezionato in modalità **Text**, **Hex**, **Picture**, **Report**, **Doc**, **Transcript**, **Decode** e **Fields**.
4. **Dixon / Status / Filter Pane** (in basso a destra): filtri, condizioni (Conditions), EnScript output, console e dettagli di selezione (offset fisico/logico, cluster, settore).

### Gestione Licenze e File di Configurazione
- **CodeMeter / Dongle / Electronic License (NAS)**: EnCase verifica la licenza all'avvio; in modalità senza licenza valida si apre come **EnCase Imager** (solo acquisizione e anteprima limitata, senza Evidence Processor avanzato).
- **Primary Evidence Cache** vs **Secondary Evidence Cache**: configurabili nelle *Case Options* per separare i file temporanei ad alto I/O (SSD NVMe locale) dai file di caso archiviati su storage di rete/NAS.

---

## 2. Formati di Evidence File: `E01`, `Ex01`, `L01`, `Lx01`

I formati proprietari EnCase incapsulano i dati forensi insieme a **metadati del caso** (Case Number, Evidence Number, Unique Description, Examiner Name, Notes, Acquisition Date/Time), **CRC per blocco** e **hash crittografici** di integrità.

### Confronto tra Formati EnCase

| Formato | Tipo di Acquisizione | Versione Standard | Hashing Supportato | Compressione & Crittografia | Quando Usarlo |
|---|---|---|---|---|---|
| **`.E01`** (`.E02`..`.E99`, `.EAA`..) | Immagine fisica o di volume (bit-stream) | EWF v1 (EnCase v1–v6/v7+) | MD5 e/o SHA-1 | Deflate (None/Fast/Best); **no AES nativo** | Massima compatibilità con tool di terze parti (Autopsy, FTK, X-Ways, Volatility, `libewf`). |
| **`.Ex01`** (`.Ex02`..) | Immagine fisica o di volume (bit-stream) | EWF v2 (EnCase v7+) | MD5 e/o SHA-1 | **bzip2** oltre a zlib/deflate + **crittografia AES-256** (password o certificato X.509) | Quando servono crittografia nativa del reperto, compressione superiore o grandi volumi moderni. |
| **`.L01`** (`.L02`..) | **Logical Evidence File** (file e cartelle selezionati) | LEF v1 | MD5/SHA-1 per file + hash contenitore | Deflate | Acquisizione mirata (live triage, file server enormi, email, singole cartelle utente) preservando metadati (MACB, percorso, permessi). |
| **`.Lx01`** (`.Lx02`..) | **Logical Evidence File** v2 | LEF v2 (EnCase v7+) | MD5/SHA-1 | Deflate/bzip2 + **crittografia AES-256** | Acquisizione logica moderna con requisiti di cifratura o compressione avanzata. |
| **`.raw` / `.dd`** | Immagine grezza (raw bit-stream) | Open standard | Esterno (file `.md5`/`.sha256` separato) | Nessuna compressione, nessun metadato interno | Interoperabilità universale, ma privo di CRC per blocco e metadati incapsulati. |

> **Trappola d'esame**: Un Logical Evidence File (`.L01` / `.Lx01`) **NON** acquisisce lo spazio non allocato (*unallocated clusters*), il *volume slack* né il *file slack* dei file non inclusi, a meno che non siano esplicitamente esportati come oggetti logici. Per recuperare file eliminati da unallocated space serve un'acquisizione fisica (`.E01` / `.Ex01`).

### Struttura Interna di un File `.E01` (EWF v1)

```text
+-------------------------------------------------------------------+
| 1. EVF Signature (8 byte): 45 56 46 09 0D 0A FF 00 ("EVF\t\r\n")  |
+-------------------------------------------------------------------+
| 2. Header Section (zlib): Case Info, Examiner, Notes, Timestamp   |
+-------------------------------------------------------------------+
| 3. Volume Section: Sector count, Bytes/Sector (512), Sectors/Chunk|
|    (default 64 settori = 32 KiB per chunk)                        |
+-------------------------------------------------------------------+
| 4. Sectors + Table Sections:                                      |
|    [Chunk 0 (64 settori)] + [Adler-32 CRC (4 byte)]               |
|    [Chunk 1 (64 settori)] + [Adler-32 CRC (4 byte)]               |
|    ...                                                            |
+-------------------------------------------------------------------+
| 5. Hash / Digest Section: MD5 (16 byte) e/o SHA-1 (20 byte)       |
|    calcolati sul flusso RAW non compresso dei dati acquisiti      |
+-------------------------------------------------------------------+
| 6. Done Section (fine ultimo segmento) / Next Section (segmenti)  |
+-------------------------------------------------------------------+
```

- **Segmentazione (File Segment Size)**: default tipico **2000 MB** (o 1500 MB per compatibilità storica FAT32/DVD; massimo teorico superiore su NTFS/ExFAT). I segmenti proseguono da `.E01` fino a `.E99`, poi `.EAA`, `.EAB`... fino a `.ZZZ`.
- **CRC per blocco (Chunk CRC)**: EnCase calcola un **Adler-32 CRC** ogni **64 settori** (32 KiB). Se 1 bit si corrompe su disco durante l'archiviazione, EnCase identifica esattamente il chunk corrotto invece di invalidare ciecamente l'intera immagine.
- **Error Granularity**: durante l'acquisizione di dischi danneggiati con *bad sectors*, definisce quanti settori vengono riempiti con zeri (`0x00`) quando un settore fallisce la lettura. Impostare **Error Granularity = 1** riduce al minimo la perdita di dati (solo il singolo settore illeggibile viene azzerato, al costo di acquisizione più lenta); default tipico 64 settori.

---

## 3. Write Blockers Hardware (Tableau) e Metodologia di Acquisizione

Principio cardine della Digital Forensics: **nessuna modifica deve essere scritta sul supporto originale**.

### Hardware Write Blockers (OpenText Tableau)
- **Tableau T356789iu / T8u / T7u / T35u**: ponti forensi (Forensic Bridges) che intercettano e bloccano a livello hardware qualsiasi comando SCSI/ATA/NVMe di scrittura (`WRITE`, `FORMAT`, `TRIM`, `SECURE ERASE`) consentendo solo comandi di lettura (`READ`, `IDENTIFY`).
- **Tableau TX1 / TD2u / TD3**: duplicatori forensi standalone capaci di acquisire direttamente in `.E01` / `.Ex01` / `.dd` su dischi di destinazione o share di rete (CIFS/SMB, iSCSI) con hashing hardware simultaneo MD5 + SHA-1/SHA-256.
- **HPA (Host Protected Area) e DCO (Device Configuration Overlay)**: aree nascoste del disco configurabili via comandi ATA (`SET MAX ADDRESS`, `DEVICE CONFIGURATION SET`). I bridge Tableau e EnCase rilevano HPA/DCO e segnalano la differenza tra capacità dichiarata e capacità nativa del disco.

> **Trappola d'esame**: Un write blocker hardware **NON** impedisce automaticamente la rimozione permanente di HPA/DCO se l'operatore invia comandi di sblocco temporaneo vs permanente; in sede forense si usa sempre **HPA temporary unlock** (che ripristina lo stato originale al power-cycle) e si documenta il numero esatto di settori prima e dopo.

### Software Write Blocking e Strumenti di Acquisizione EnCase
1. **EnCase Forensic**: acquisizione locale di dischi collegati via write blocker hardware o tramite **EnCase Direct Network Acquisition**.
2. **EnCase Imager**: utility gratuita standalone (Windows) che può girare anche da chiavetta USB (senza installazione) per acquisire immagini fisiche (`.E01`/`.Ex01`), logiche (`.L01`/`.Lx01`) e memoria RAM (su sistemi supportati).
3. **LinEn (Linux EnCase)**: tool CLI per ambienti Linux (es. boot forense Live CD/USB come Paladin o CAINE) che acquisisce dispositivi `/dev/sdX` direttamente in formato `.E01` con metadati e hash.
4. **FastBloc SE (Software Edition)**: driver software di write-blocking (storicamente incluso in EnCase) per bloccare volumi USB/FireWire/SATA in Windows — **meno affidabile** di un write blocker hardware (non protegge durante il boot del BIOS/UEFI o da driver a basso livello).

---

## 4. Comandi CLI Reali di Acquisizione e Verifica (`libewf` / `LinEn`)

In ambiente Linux o in laboratorio, gli strumenti `libewf` (`ewfacquire`, `ewfinfo`, `ewfverify`, `ewfmount`) implementano fedelmente il formato EnCase `.E01`/`.Ex01`.

```bash
# 1. Acquisizione fisica in formato EnCase v6 (.E01) con segmenti da 2 GiB,
#    compressione fast, errore granulare 1 settore e doppio hash MD5 + SHA1
sudo ewfacquire -t /mnt/dest/CASE2026_EV01 \
  -f encase6 \
  -c fast \
  -S 2GiB \
  -g 1 \
  -r 2 \
  -d sha1 \
  -C "CASE-2026-001" \
  -E "EV-01-HDD" \
  -D "Seagate 500GB S/N Z3T01234" \
  -e "Examiner Name" \
  -N "Acquisito tramite Tableau T35u write blocker" \
  -u /dev/sdb

# 2. Ispezione metadati, geometria e hash memorizzati nell'Evidence File
ewfinfo /mnt/dest/CASE2026_EV01.E01

# 3. Verifica completa dell'integrità (CRC di ogni chunk + ricalcolo MD5/SHA1)
ewfverify -d sha1 /mnt/dest/CASE2026_EV01.E01

# 4. Montaggio read-only dell'immagine E01 come file raw virtuale (ewf1)
mkdir -p /mnt/ewf_mount
ewfmount /mnt/dest/CASE2026_EV01.E01 /mnt/ewf_mount
ls -lh /mnt/ewf_mount/ewf1
```

### Verifica in EnCase: Acquisition Hash vs Verification Hash
Quando si aggiunge un `.E01`/`.Ex01` a un caso EnCase:
- **Acquisition Hash**: valore MD5/SHA-1 calcolato durante l'acquisizione e salvato nella sezione Hash del file `.E01`.
- **Verification Hash**: valore MD5/SHA-1 ricalcolato da EnCase leggendo tutti i chunk e verificando ogni CRC.
- **Esito valido**: `Acquisition Hash == Verification Hash` e `0 CRC Errors`. Solo dopo questa conferma si procede all'analisi.

> **Trappola d'esame**: Quando si verifica un file `.E01` compresso, l'hash MD5/SHA-1 memorizzato nel file **NON** è l'hash del file `.E01` su Windows Explorer (che cambierebbe cambiando compressione o segmentazione), ma è l'hash dello **stream di dati grezzi (raw bitstream)** acquisiti dal disco originale. Pertanto un `.E01` con compressione *Fast* e uno con compressione *Best* dello stesso disco avranno lo **stesso Acquisition Hash**.

---

## 5. Acquisizione Live vs Dead-Box e Volatilità (RFC 3227)

| Criterio | Dead-Box Acquisition (Sistema Spento) | Live Acquisition (Sistema Acceso) |
|---|---|---|
| **Integrità dello stato** | Massima (disco fermo, hash ripetibile al 100%) | Dati in continua mutazione (file aperti, swap, log) |
| **Dati volatili (RAM, processi, connessioni)** | **Persi** allo spegnimento | **Acquisibili** prima dello spegnimento |
| **Crittografia Full Disk (BitLocker, FileVault, LUKS)** | Volume cifrato e inaccessibile senza chiave/recovery key | Volume **già montato e decifrato** a livello logico |
| **Formato EnCase tipico** | Immagine fisica `.E01`/`.Ex01` via Tableau | Dump RAM + immagine logica `.L01`/`.Lx01` o fisica live del volume decifrato |

**Ordine di volatilità (RFC 3227)**: Registri CPU/Cache -> Memoria RAM (tabelle di routing, ARP, processi, chiavi di cifratura) -> File temporanei/swap -> Dischi fissi locali -> Log remoti -> Supporti di backup/archivio.

---

## 6. Riepilogo Rapido per l'Esame (Modulo 01)
- **Chunk size default E01**: 64 settori = 32.768 byte (32 KiB), protetti da Adler-32 CRC.
- **Compressione & Hash**: l'hash dell'E01 è sempre calcolato sui dati non compressi.
- **Crittografia AES-256**: disponibile in `.Ex01` e `.Lx01`, **non** in `.E01` / `.L01`.
- **Logical Evidence File (`.L01`/`.Lx01`)**: non include unallocated space o volume slack.
- **Error Granularity = 1**: minimizza la perdita di dati su dischi con bad sectors.
- **Verification**: eseguire sempre la verifica del reperto appena aggiunto al caso e documentarla nel report Fase II.
