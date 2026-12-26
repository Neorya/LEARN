# 06 — Mobile, Cloud, Dark Web & Reportistica Peritale

L'ultimo modulo del blueprint **CHFI v11** affronta gli ambienti moderni (dispositivi mobili iOS/Android, infrastrutture Cloud AWS/Azure, Dark Web) e la fase conclusiva dell'investigazione: la **stesura della relazione tecnica peritale** e la testimonianza in giudizio.

---

## 1. Mobile Forensics (Android & iOS)

### Isolamento di Rete (Preservazione Immediata)
Un dispositivo mobile acceso può ricevere comandi di **Remote Wipe** (es. Apple Find My, Google Find My Device, MDM). Prima azione obbligatoria:
1. Attivare la **Modalità Aereo** (se il dispositivo è sbloccato e documentato) oppure inserire il dispositivo in una **Faraday Bag** (busta schermata RF) per bloccare segnali cellulari, Wi-Fi, Bluetooth e GPS.
2. **Attenzione alla batteria**: in Faraday Bag il dispositivo aumenta la potenza radio cercando segnale, scaricando rapidamente la batteria. Spegnere lo smartphone o collegarlo a un powerbank schermato può essere necessario per non perdere lo stato **AFU** (*After First Unlock*).

> **Trappola d'esame**: Su iOS e Android moderni con **File-Based Encryption (FBE)**, lo stato **AFU** (*After First Unlock*, dispositivo sbloccato almeno una volta dall'avvio) permette di estrarre molti più dati rispetto allo stato **BFU** (*Before First Unlock*, dopo un riavvio), poiché molte chiavi di decifratura sono già caricate in memoria.

### Livelli di Acquisizione Mobile (NIST SP 800-101)

| Tipo di Acquisizione | Cosa Estrae | Vantaggi / Limiti |
| :--- | :--- | :--- |
| **Manual Acquisition** | Navigazione manuale dello schermo (foto/video dello schermo). | Non richiede tool; lenta, nessun dato eliminato, alto rischio di alterare timestamp. |
| **Logical Acquisition** | File allocati tramite API ufficiali (ADB backup, iTunes/Finder backup). | Rapida e sicura; **non** estrae spazio non allocato né file di sistema protetti. |
| **File System Acquisition** | Copia dell'intero file system accessibile (inclusi database SQLite, plist, log di sistema). | Molto più ricca della logica (es. acquisizione *Full File System* via agent/checkm8). |
| **Physical Acquisition** | Dump bit-a-bit della memoria flash (es. bootloader, JTAG, EDL). | Massimo recupero (inclusi dati eliminati), ma spesso ostacolata dalla crittografia hardware (FBE/Secure Enclave). |
| **Chip-Off / Micro-Read** | Rimozione fisica del chip NAND/eMMC dalla scheda madre. | Distruttiva per il dispositivo; inutile su chip cifrati con chiavi legate al SoC (hardware-backed keys). |

### Artefatti Chiave Android & iOS
- **Android**: database SQLite in `/data/data/<package>/databases/` (SMS in `mmssms.db`, contatti in `contacts2.db`, chiamate in `calllog.db`), file `packages.xml`, log via `adb logcat`.
- **iOS**: backup strutturato tramite `Manifest.db` (mappa hash SHA-1 ai percorsi reali), database `sms.db`, `CallHistory.storedata`, `KnowledgeC.db` (ricchissima timeline di utilizzo app, schermo, batteria), file `.plist`.

---

## 2. Cloud Forensics (AWS, Azure & Modello di Responsabilità Condivisa)

La Cloud Forensics presenta sfide specifiche: **multi-tenancy**, volatilità delle risorse effimere (container, serverless), assenza di accesso fisico all'hardware e questioni giurisdizionali transfrontaliere.

### Shared Responsibility Model nell'Investigazione
- **IaaS (es. AWS EC2, Azure VM)**: il cliente ha accesso a OS, dischi virtuali (EBS snapshot), RAM (live acquisition) e log di rete/applicazione.
- **PaaS / SaaS (es. S3, RDS, Microsoft 365)**: il cliente dipende quasi interamente da **API di audit e log** forniti dal Cloud Service Provider (CSP).

### AWS Forensics: Artefatti e Workflow Operativo
1. **AWS CloudTrail**: log immutabile di tutte le chiamate API (chi, cosa, quando, da quale IP, User-Agent, esito). Fonte primaria per tracciare compromissione di chiavi IAM, creazione di utenti backdoor o modifica di policy S3.
2. **VPC Flow Logs**: equivalenti cloud di NetFlow per il traffico di rete in ingresso/uscita dalle ENI (*Elastic Network Interfaces*).
3. **Amazon S3 Server Access Logs & Object Versioning**: tracciano download/esfiltrazione di oggetti e permettono il recupero di versioni eliminate se il versioning è attivo.
4. **Acquisizione Forense di un'Istanza EC2 Compromessa**:
   - **Isolamento**: applicare un Security Group di quarantena (bloccare traffico in ingresso/uscita tranne la workstation forense) **senza terminare** l'istanza (per non perdere RAM e volumi effimeri).
   - **Acquisizione RAM**: eseguire dump della memoria live prima dello spegnimento.
   - **Acquisizione Disco**: creare uno **snapshot EBS** del volume, copiarlo in un **account AWS Forense dedicato** (isolato), creare un nuovo volume dallo snapshot e montarlo in **sola lettura** (`ro,noload`) su una workstation di analisi.

```bash
# Esempio AWS CLI: creazione snapshot EBS e query eventi CloudTrail
aws ec2 create-snapshot --volume-id vol-0a1b2c3d4e5f67890 \
  --description "Forensic Snapshot Case-2026-01"

aws cloudtrail lookup-events \
  --lookup-attributes AttributeKey=EventName,AttributeValue=CreateAccessKey \
  --max-results 20
```

---

## 3. Dark Web & Tor Forensics (Cenni Operativi)

- **Surface Web / Deep Web / Dark Web**: il *Deep Web* include contenuti non indicizzati ma leciti (intranet, webmail, database autenticati); il *Dark Web* richiede reti overlay anonime come **Tor** (`.onion`), I2P o Freenet.
- **Artefatti Locali Tor Browser**: sebbene Tor Browser sia progettato per minimizzare le tracce su disco (navigazione privata di default), l'investigatore cerca:
  - Tracce di esecuzione in **RAM** (URL `.onion`, sessioni, credenziali prima della chiusura).
  - Artefatti OS di esecuzione: **Prefetch** (`TOR.EXE-*.pf`, `FIREFOX.EXE-*.pf`), **Amcache**, **Shimcache**, file `torrc`, directory di installazione e **SRUM** (traffico di rete del processo `tor.exe`).
  - **Correlazione di rete**: connessioni verso nodi di ingresso Tor (*Entry/Guard Nodes*, elenchi pubblici) sui log firewall/NetFlow.

---

## 4. Reportistica Peritale e Testimonianza in Giudizio

Un'investigazione tecnicamente impeccabile perde valore se il report finale è ambiguo, fazioso o incomprensibile per giudici, avvocati e management.

### Struttura Standard di una Relazione Tecnica Forense
1. **Executive Summary**: sintesi non tecnica per decisori e autorità giudiziaria (scopo dell'incarico, conclusioni principali).
2. **Informazioni sul Caso & Autorizzazione**: mandato, date, ambito (*scope*), identificazione del perito e qualifiche.
3. **Elenco dei Reperti & Chain of Custody**: inventario dettagliato con numeri di serie, hash **SHA-256** di acquisizione e verifica.
4. **Metodologia e Strumenti Utilizzati**: versioni esatte di software/hardware forensi, procedure di validazione (conformità a standard **SWGDE / ISO 27037 / Daubert**).
5. **Risultati dell'Analisi (Findings) & Timeline**: esposizione oggettiva e fattuale degli artefatti rinvenuti, supportata da screenshot, estratti di log, percorsi file e timestamp normalizzati in **UTC**.
6. **Conclusioni**: deduzioni strettamente ancorate alle evidenze raccolte (evitare speculazioni non provate).
7. **Appendici & Glossario**: log completi di acquisizione, liste di hash, spiegazione dei termini tecnici per pubblico non specialistico.

### Regole di Comportamento come Expert Witness (Consulente Tecnico / Perito)
- **Oggettività assoluta**: il perito risponde ai fatti e alla scienza, non sostiene una tesi preconcetta di parte.
- **Chiarezza**: tradurre concetti complessi (es. hashing, slack space) con analogie comprensibili senza semplificazioni fuorvianti.
- **Onestà sui limiti**: se una domanda esula dall'ambito delle proprie verifiche o non è provabile dai dati, dichiarare chiaramente *"Non è possibile determinarlo dalle evidenze analizzate"*.

> **Trappola d'esame**: Un report forense deve sempre separare nettamente i **fatti osservati** dalle **opinioni/conclusioni**, includere gli **hash di integrità** e mantenere un linguaggio **neutrale e riproducibile** da un altro esperto indipendente.
