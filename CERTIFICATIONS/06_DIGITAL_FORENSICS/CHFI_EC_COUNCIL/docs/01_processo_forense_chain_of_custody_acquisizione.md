# 01 — Processo Forense, Chain of Custody, RFC 3227 & Acquisizione Bit-Stream

Questo modulo copre le fondamenta metodologiche, legali e tecniche della Digital Forensics secondo il blueprint **CHFI v11 (312-49)**: gestione della scena dell'incidente, ammissibilità della prova, ordine di volatilità (**RFC 3227**) e acquisizione forense bit-stream.

---

## 1. Il Processo Investigativo Forense

Il ciclo di vita forense (allineato a **NIST SP 800-86** e **ISO/IEC 27037**) si articola in fasi sequenziali e documentate:

```text
+------------------+    +------------------+    +------------------+
| 1. Identification| -> | 2. Preservation  | -> | 3. Collection    |
|  (Rilevazione &  |    | (Isolamento &    |    | (Acquisizione    |
|   Autorizzazione)|    |  Chain of Custody|    |  Bit-Stream/Live)|
+------------------+    +------------------+    +------------------+
                                                         |
                                                         v
+------------------+    +------------------+    +------------------+
| 6. Presentation  | <- | 5. Analysis      | <- | 4. Examination   |
| (Report Peritale |    | (Correlazione &  |    | (Estrazione &    |
|  & Testimonianza)|    |  Ricostruzione)  |    |  Parsing)        |
+------------------+    +------------------+    +------------------+
```

### Principi Chiave di Ammissibilità Legale
- **Locard's Exchange Principle**: ogni contatto lascia una traccia (applicato al dominio digitale: log, timestamp, residui di memoria, artefatti di rete).
- **Best Evidence Rule** (Federal Rules of Evidence — FRE 1001–1003): una copia bit-stream verificata tramite hash crittografico ha lo stesso valore probatorio dell'originale.
- **Daubert Standard & Frye Test**: criteri giudiziari per valutare la validità scientifica di strumenti e metodologie forensi (testabilità, peer review, tasso di errore noto, accettazione nella comunità scientifica).
- **SWGDE** (*Scientific Working Group on Digital Evidence*) e **ACPO Guidelines**: linee guida internazionali che impongono di non alterare i dati originali e di garantire che qualsiasi azione sul sistema sia documentata e ripetibile da una terza parte indipendente.

---

## 2. Chain of Custody (Catena di Custodia)

La **Chain of Custody (CoC)** è il registro cronologico che documenta ogni soggetto che ha raccolto, gestito, trasferito, analizzato o conservato un reperto digitale. Un'interruzione nella CoC può rendere la prova **inammissibile in giudizio**.

### Elementi Obbligatori di un Modulo CoC
1. **Case Number** e **Evidence ID** univoco.
2. **Descrizione fisica/tecnica del reperto** (marca, modello, numero di serie, capacità, stato di accensione).
3. **Data, ora (con fuso orario / UTC)** e luogo esatto del sequestro.
4. **Identità e firma** del soggetto che cede e del soggetto che riceve il reperto (*Released by / Received by*).
5. **Motivazione del trasferimento** (es. acquisizione, analisi in laboratorio, archiviazione in cassaforte).
6. **Valori di hash crittografico** (SHA-256) calcolati al momento dell'acquisizione e verificati a ogni passaggio.

> **Trappola d'esame**: Se una domanda chiede cosa garantisce l'*integrità* del dato, la risposta è l'**hashing crittografico** (SHA-256). Se chiede cosa garantisce la *tracciabilità e l'ammissibilità legale del possesso* del reperto, la risposta è la **Chain of Custody**.

---

## 3. Ordine di Volatilità (RFC 3227)

La **RFC 3227** (*Guidelines for Evidence Collection and Archiving*) stabilisce che i dati devono essere raccolti **dal più volatile al meno volatile**:

| Priorità | Livello di Volatilità | Esempi di Artefatti |
| :-: | :--- | :--- |
| **1** | Registri CPU e Cache | Registri, cache L1/L2/L3 (quasi impossibile da acquisire senza hardware dedicato) |
| **2** | Tabella di routing, ARP cache, process table, kernel statistics, **RAM** | Connessioni attive, processi in esecuzione, chiavi di cifratura in memoria, malware fileless |
| **3** | File system temporanei | `/tmp`, `/var/tmp`, `pagefile.sys`, `hiberfil.sys`, swap |
| **4** | Dischi locali (memoria non volatile) | HDD, SSD, NVMe (acquisizione bit-stream) |
| **5** | Dati di logging remoto e monitoraggio | Server syslog, SIEM, firewall logs, IDS/IPS |
| **6** | Configurazione fisica e topologia di rete | Diagrammi di rete, collegamenti switch/router |
| **7** | Media di archiviazione e backup | Nastri LTO, backup offline, DVD/USB archiviati |

### Live Acquisition vs Dead Acquisition
- **Live Acquisition**: eseguita su sistema acceso. Necessaria per catturare RAM, volumi cifrati montati (BitLocker, LUKS, FileVault) e stato di rete. Rischio: leggera alterazione della RAM (footprint dello strumento).
- **Dead Acquisition**: eseguita su sistema spento rimuovendo il disco e collegandolo tramite **Hardware Write Blocker**. Garantisce zero modifiche al supporto originale, ma perde RAM e chiavi di decifratura volatili.

> **Trappola d'esame**: Su un sistema acceso sospettato di avere dischi cifrati o malware in memoria, **non staccare mai la spina prima** di aver eseguito il triage volatile e il dump della RAM.

---

## 4. Write Blockers e Sanitizzazione dei Supporti

### Hardware vs Software Write Blocker
- **Hardware Write Blocker** (es. Tableau, WiebeTech): dispositivo fisico interposto tra il disco sospetto e la workstation forense. Intercetta e blocca a livello di protocollo (SATA, SAS, NVMe, USB) ogni comando di scrittura (`WRITE`). **Preferito in ambito giudiziario**.
- **Software Write Blocker**: driver o configurazione OS (es. `mount -o ro,noexec,noload` in Linux, o chiave Registry Windows `WriteProtect = 1`). Utile in emergenza ma meno robusto di un blocco hardware.

### Sterilizzazione del Media di Destinazione (Wiping)
Prima di scrivere un'immagine forense su un disco di destinazione, questo deve essere **sanitizzato** (azzerato) per evitare contaminazione da casi precedenti (*cross-contamination*):

```bash
# Azzeramento sicuro con dd (zero-fill) e verifica
sudo dd if=/dev/zero of=/dev/sdb bs=4M status=progress
sudo dcfldd pattern=00 of=/dev/sdb

# Verifica che il disco sia interamente azzerato (hash noto o ispezione)
sudo cmp /dev/sdb /dev/zero
```

---

## 5. Acquisizione Bit-Stream e Formati Forensi

Un'**acquisizione bit-stream** (immagine forense fisica) copia ogni settore del supporto: spazio allocato, **spazio non allocato** (*unallocated space*) e **slack space**. Un'acquisizione **logica** copia invece solo i file visibili al file system.

### Comandi CLI Reali di Acquisizione

```bash
# 1. Acquisizione raw con dd (conv=noerror,sync è FONDAMENTALE)
# noerror: continua in caso di bad sectors; sync: riempie i settori illeggibili con zeri
sudo dd if=/dev/sdb of=/cases/case01/evidence.dd bs=4096 conv=noerror,sync status=progress

# 2. Acquisizione con dc3dd (DoD Cyber Crime Center) con hashing on-the-fly e log
sudo dc3dd if=/dev/sdb of=/cases/case01/evidence.raw hash=sha256 log=/cases/case01/dc3dd.log

# 3. Acquisizione in formato E01 compresso tramite ewfacquire (libewf)
sudo ewfacquire -t /cases/case01/evidence -f encase6 -c fast -d sha256 /dev/sdb

# 4. Calcolo e verifica hash SHA-256
sha256sum /cases/case01/evidence.dd > /cases/case01/evidence.dd.sha256
sha256sum -c /cases/case01/evidence.dd.sha256
```

### Confronto tra Formati di Immagine Forense

| Formato | Estensione | Compressione | Metadata & Hash Integrati | Quando Usarlo |
| :--- | :--- | :---: | :---: | :--- |
| **RAW / dd** | `.dd`, `.raw`, `.img` | No | No (hash in file esterno) | Massima compatibilità con tutti gli strumenti open-source e montaggio diretto via loop. |
| **EWF (EnCase)** | `.E01`, `.Ex01` | Sì (zlib) | Sì (case info, CRC per chunk, MD5/SHA) | Standard de facto in ambito giudiziario e corporate; supportato da FTK, EnCase, Autopsy. |
| **AFF / AFF4** | `.aff`, `.aff4` | Sì (Snappy/LZ4) | Sì (RDF metadata, multi-stream, cloud) | Acquisizioni moderne di grandi dimensioni, immagini di memoria e workflow open-source scalabili. |
| **VHD / VMDK** | `.vhd`, `.vmdk` | Opzionale | Limitati | Ambienti virtualizzati o avvio rapido dell'immagine in VM isolata (*bootable forensics*). |

---

## 6. Gestione HPA, DCO e SSD (TRIM)

- **HPA (Host Protected Area)** e **DCO (Device Configuration Overlay)**: aree nascoste del disco ATA non visibili al BIOS/OS standard. Per rilevarle e acquisirle occorre un hardware write blocker o tool specifici (`hdparm -N /dev/sdb`, `disk_stat`).
- **SSD e Comando TRIM**: sugli SSD moderni, il comando TRIM e la *Garbage Collection* possono azzerare fisicamente i blocchi liberati anche senza interventi dell'utente. Di conseguenza, il data carving su SSD è spesso meno efficace rispetto agli HDD magnetici, rendendo ancora più critico l'isolamento immediato del supporto.

> **Trappola d'esame**: L'opzione `conv=noerror,sync` in `dd` è una domanda classica dell'esame CHFI. Senza `sync`, un settore danneggiato verrebbe saltato spostando tutti gli offset successivi e corrompendo la struttura del file system nell'immagine.

---

## Riepilogo Rapido Pre-Esame
- **RFC 3227**: raccogli sempre RAM e stato di rete prima del disco.
- **Hashing**: preferisci **SHA-256** (MD5/SHA-1 sono vulnerabili a collisioni, anche se ancora citati in tool legacy).
- **Lavora sempre sulla copia**: l'originale va sigillato in busta antistatica (*Faraday bag* per dispositivi mobili) e conservato in armadio blindato con controllo accessi.
