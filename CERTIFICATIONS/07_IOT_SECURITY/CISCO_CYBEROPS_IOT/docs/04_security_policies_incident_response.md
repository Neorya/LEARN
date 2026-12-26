# Modulo 04 — Security Policies, Procedures & Incident Response (10% CBROPS)

Questo modulo copre il dominio **Security Policies and Procedures (10%)** dell'esame `200-201 CBROPS`. Anche se vale il 10% del punteggio, le domande sono molto dirette e basate su standard precisi: **NIST SP 800-61r2**, **NIST SP 800-86**, **RFC 3227**, **VERIS**, **CVSS v3.1**, struttura del **SOC** e gestione legale delle evidenze.

---

## 1. Incident Response Lifecycle — NIST SP 800-61r2

Il framework di riferimento assoluto per Cisco CyberOps è **NIST SP 800-61 Rev. 2**, articolato in **4 fasi cicliche**:

```text
+---------------+     +-------------------------+     +---------------------------------+     +------------------------+
| 1. Preparation| --> | 2. Detection & Analysis | --> | 3. Containment, Eradication     | --> | 4. Post-Incident       |
|               |     |                         |     |    & Recovery                   |     |    Activity            |
+---------------+     +-------------------------+     +---------------------------------+     +------------------------+
        ^                                                          |                                       |
        |                                                          +--- (Loop se emergono nuovi IoC) ------+
        +--------------------------------------- (Lessons Learned aggiorna policy/controlli) --------------+
```

1. **Preparation**: creazione CSIRT, playbook, jump kit forense, configurazione SIEM/EDR/logging, formazione, backup offline testati.
2. **Detection & Analysis**: identificazione di *precursori* (segnali prima dell'attacco, es. port scan) e *indicatori* (segnali durante/dopo, es. alert IDS), triage, scoping, prioritizzazione (impatto funzionale, informativo e recuperabilità) e documentazione.
3. **Containment, Eradication & Recovery**:
   - **Containment**: arresta la diffusione (breve termine: isolamento host su EDR/VLAN quarantena; lungo termine: patching temporaneo, blocco C2 su firewall). *Attenzione*: non spegnere brutalmente l'host se serve preservare la RAM!
   - **Eradication**: rimozione definitiva della root cause (eliminazione malware, rimozione account backdoor, reset credenziali compromesse, chiusura vulnerabilità).
   - **Recovery**: ripristino sistemi da immagini/backup puliti, validazione integrità e monitoraggio intensificato post-ripristino.
4. **Post-Incident Activity (Lessons Learned)**: riunione entro pochi giorni dalla chiusura, aggiornamento playbook/firme IDS/regole firewall, conservazione evidenze secondo retention policy.

> **Trappola d'esame**: Nel modello **NIST SP 800-61r2**, Containment, Eradication e Recovery formano **una singola fase** (la 3ª di 4). Non confonderlo con il modello SANS PICERL che le separa in 6 fasi!

---

## 2. Digital Forensics — NIST SP 800-86 & RFC 3227

### 2.1 Processo Forense NIST SP 800-86 (4 Fasi)
1. **Collection**: identificazione, etichettatura, registrazione e acquisizione dei dati preservandone l'integrità (usare *write blocker* hardware per i dischi e creare copie bit-stream `dd`/`dcfldd` con hash `SHA-256`).
2. **Examination**: estrazione e filtraggio dei dati rilevanti dalle copie forensi (mai lavorare sull'originale!).
3. **Analysis**: correlazione delle evidenze estratte per rispondere a *chi, cosa, quando, dove, come*.
4. **Reporting**: presentazione oggettiva dei risultati, metodologia usata e raccomandazioni.

### 2.2 Order of Volatility (RFC 3227) — Dal Più Volatile al Meno Volatile
Quando si acquisiscono evidenze da un sistema live, occorre procedere rigorosamente in ordine di volatilità:
1. **Registri CPU e Cache** (nanosecondi)
2. **Memoria RAM, tabelle di routing, cache ARP, tabella processi, socket aperti** (si perdono allo spegnimento!)
3. **File system temporanei (`/tmp`), file di swap/pagefile**
4. **Dischi rigidi locali / SSD** (dati persistenti)
5. **Log remoti e dati di monitoraggio (SIEM, NetFlow)**
6. **Configurazione fisica, topologia di rete**
7. **Media di archiviazione / backup offline (nastri, dischi esterni)**

### 2.3 Chain of Custody & Tipi di Evidenza
- **Chain of Custody (Catena di Custodia)**: documento cronologico che traccia **chi** ha raccolto, manipolato, trasferito o archiviato l'evidenza, **quando** (data/ora UTC), **dove** e **perché**, accompagnato dagli **hash crittografici** (SHA-256) per dimostrare che l'evidenza non è stata alterata.
- **Best Evidence**: la prova originale (o una copia forense bit-for-bit verificata tramite hash).
- **Direct Evidence**: prova direttamente un fatto senza deduzioni (es. video sorveglianza o log diretto dell'azione).
- **Indirect / Circumstantial Evidence**: richiede inferenza (es. trovare un tool di hacking sul PC del sospettato).
- **Corroborating Evidence**: evidenza secondaria che rafforza un'altra evidenza (es. log firewall + log EDR concordanti sullo stesso timestamp).

---

## 3. Schema VERIS (Vocabulary for Event Recording and Incident Sharing)

**VERIS** è un framework JSON standardizzato per classificare gli incidenti di sicurezza e condividerli (usato nel Verizon DBIR). Si basa sulle **4 A's** (più 5 sezioni totali: Incident Tracking, Victim Demographics, Incident Description, Discovery & Response, Impact Assessment):

| Le 4 A's di VERIS | Domanda a cui Risponde | Categorie Ufficiali |
|---|---|---|
| **Actor** | *Chi* ha causato l'incidente? | **External** (crimeware, nation-state), **Internal** (insider malevolo/errore), **Partner** (fornitore/terza parte) |
| **Action** | *Cosa* ha fatto l'attore? | **Malware**, **Hacking**, **Social** (phishing), **Misuse**, **Physical**, **Error**, **Environmental** |
| **Asset** | *Quale risorsa* è stata colpita? | **Server**, **Network**, **User Device**, **Media**, **People**, **Kiosk/Terminal** |
| **Attribute** | *Quale proprietà* è stata compromessa? | **Confidentiality**, **Integrity**, **Availability** (triade CIA!) |

> **Trappola d'esame**: Le 4 A's di VERIS sono **Actor, Action, Asset, Attribute**. Se una domanda chiede in quale categoria VERIS rientra un *attacco phishing*, la risposta è **Action -> Social**. Se chiede di un dipendente che invia per sbaglio un file riservato, è **Actor -> Internal**, **Action -> Error**, **Attribute -> Confidentiality**.

---

## 4. Organizzazione SOC, Playbook & Metriche

### 4.1 Struttura a Livelli del SOC (Tiered Model)
- **Tier 1 (Alert Analyst / Triage)**: monitora la coda SIEM/IDS in tempo reale, filtra i False Positive, esegue arricchimento base (reputation IP/hash), apre ticket ed escala gli incidenti reali al Tier 2.
- **Tier 2 (Incident Responder)**: esegue investigazione approfondita (PCAP, host forensics, correlation), applica containment/eradication/recovery seguendo i playbook.
- **Tier 3 (Threat Hunter / SME)**: esegue *proactive threat hunting* (senza attendere alert), reverse engineering malware avanzato, sviluppa nuove regole SIEM/Snort/YARA.
- **SOC Manager**: gestione SLA, KPI, escalation executive, conformità legale e coordinamento CSIRT.

### 4.2 Metriche Chiave SOC
- **MTTD (Mean Time to Detect)**: tempo medio tra la compromissione iniziale (*Dwell Time*) e il rilevamento.
- **MTTR (Mean Time to Respond / Remediate)**: tempo medio dal rilevamento al contenimento/bonifica completa.
- **MTTC (Mean Time to Contain)**: tempo medio per isolare la minaccia.
- **Playbook vs Runbook**: il **Playbook** definisce le procedure strategiche/operative passo-passo per gestire una specifica tipologia di incidente (es. *Playbook Phishing*, *Playbook Ransomware*); il **Runbook** è spesso automatizzato (SOAR) e contiene i comandi tecnici ripetitivi per un singolo task.

---

## 5. CVSS v3.1, Asset Management & Compliance

### 5.1 CVSS v3.1 (Common Vulnerability Scoring System)
Valuta la gravità delle vulnerabilità su scala **0.0 – 10.0** (`0.1-3.9 Low`, `4.0-6.9 Medium`, `7.0-8.9 High`, `9.0-10.0 Critical`) tramite **3 Metric Groups**:
1. **Base Metric Group** *(intrinseco e costante nel tempo)*:
   - *Exploitability*: Attack Vector (`AV:N/A/L/P`), Attack Complexity (`AC:L/H`), Privileges Required (`PR:N/L/H`), User Interaction (`UI:N/R`), Scope (`S:U/C`).
   - *Impact*: Confidentiality (`C`), Integrity (`I`), Availability (`A`) — valori `None/Low/High`.
2. **Temporal Metric Group** *(cambia nel tempo)*: Exploit Code Maturity, Remediation Level (patch ufficiale disponibile?), Report Confidence.
3. **Environmental Metric Group** *(specifico per l'organizzazione)*: requisiti CIA locali dell'asset e metriche base modificate.

### 5.2 Governance, Data Classification & Normative
- **Principi chiave**: *Least Privilege* (privilegio minimo), *Need-to-Know*, *Separation of Duties* (nessun singolo utente controlla un intero processo critico), *Job Rotation*.
- **Data Classification**: es. *Public*, *Internal*, *Confidential*, *Restricted/Top Secret* (definisce crittografia, accesso e retention).
- **Normative citate in CBROPS**:
  - **PCI-DSS**: protezione dati carte di pagamento (titolari di carta, CHD).
  - **HIPAA**: protezione dati sanitari (PHI) negli USA.
  - **SOX (Sarbanes-Oxley)**: integrità dei dati finanziari per società quotate USA.
  - **GDPR**: protezione dati personali dei cittadini UE (notifica data breach all'autorità entro **72 ore**).
