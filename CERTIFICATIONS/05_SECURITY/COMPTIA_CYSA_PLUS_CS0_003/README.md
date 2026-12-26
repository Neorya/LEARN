# CompTIA CySA+ (CS0-003) — Percorso di Certificazione Completo

Percorso di studio **autosufficiente**, **tecnico** e **orientato all'esame** per **CompTIA Cybersecurity Analyst (CySA+ CS0-003)**. Copre al 100% i 4 domini ufficiali del blueprint CompTIA più un capitolo avanzato dedicato ad analisi dei log, Regular Expressions, YARA, Sigma, KQL (Microsoft Sentinel/Defender) e SPL (Splunk), corredato da laboratori riproducibili, Mock Exam da 20 scenari (inclusi PBQ) e Study Guide in PDF.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio Ufficiale |
| :--- | :--- |
| **Codice Esame** | `CS0-003` (CompTIA CySA+ V3) |
| **Ente Certificatore** | CompTIA (Computing Technology Industry Association) |
| **Livello** | Intermediate — SOC Analyst (Tier 2/3), Vulnerability Analyst, Threat Hunter, Incident Responder |
| **Durata** | **165 minuti** |
| **Numero di Domande** | Massimo **85 domande** |
| **Formato** | Multiple-Choice Questions (MCQ singola e multipla) + **Performance-Based Questions (PBQ)** |
| **Passing Score** | **750 / 900** (scala 100–900) |
| **Prerequisiti Consigliati** | Network+, Security+ (o equivalenti) e 3–4 anni di esperienza pratica in ambito Information Security / SOC |
| **Validità e Rinnovo** | **3 anni** (rinnovabile tramite 60 CEU, CertMaster CE o certificazione di livello superiore come CASP+/SecurityX) |
| **Accreditamenti** | ISO/IEC 17024, DoD 8140 / 8570 (CSSP Analyst, Infrastructure Support, Incident Responder, Auditor) |

---

## Struttura del Corso e Domini Ufficiali (Blueprint CS0-003)

| # | Dominio Ufficiale | Peso Esame | Documento di Riferimento |
| :---: | :--- | :---: | :--- |
| **1** | **Security Operations** (SIEM, EDR/XDR, SOAR, Threat Hunting, MITRE ATT&CK, Diamond Model, Kill Chain, IoC/TTPs) | **33%** | [01_SECURITY_OPERATIONS.md](docs/01_SECURITY_OPERATIONS.md) |
| **2** | **Vulnerability Management** (CVSS v3.1/v4.0, Nessus/OpenVAS, Risk-Based Prioritization, Remediation, Compensating Controls, SAST/DAST/SCA) | **30%** | [02_VULNERABILITY_MANAGEMENT.md](docs/02_VULNERABILITY_MANAGEMENT.md) |
| **3** | **Incident Response and Management** (NIST SP 800-61, Containment/Eradication/Recovery, Packet/Log/Memory Triage, Forensics) | **20%** | [03_INCIDENT_RESPONSE_AND_MANAGEMENT.md](docs/03_INCIDENT_RESPONSE_AND_MANAGEMENT.md) |
| **4** | **Reporting and Communication** (KPI/KRI, MTTD/MTTR/MTTC, Compliance, Executive vs Technical Reporting, Stakeholder Management) | **17%** | [04_REPORTING_AND_COMMUNICATION.md](docs/04_REPORTING_AND_COMMUNICATION.md) |
| **5** | **Deep Dive: Analisi Log, Regex, YARA, Sigma e KQL/SPL** (Trasversale a tutti i domini e critico per i PBQ) | *Trasversale* | [05_DEEP_DIVE_LOG_REGEX_YARA_SIGMA_KQL_SPL.md](docs/05_DEEP_DIVE_LOG_REGEX_YARA_SIGMA_KQL_SPL.md) |

---

## Laboratori Pratici (`labs/`)

Tutti i laboratori sono progettati per essere eseguiti in modo sicuro e riproducibile in `/tmp/...` su Linux con strumenti standard (`grep`, `awk`, `python3`, `tcpdump`/`tshark`, `openssl`, regole YARA/Sigma simulate o reali).

1. **[Lab 01 — Threat Hunting, Log Correlation, YARA & Sigma](labs/lab01_threat_hunting_siem_yara_sigma/README.md)**
   - Generazione di un dataset realistico di eventi Web/SSH/Sysmon, scrittura di espressioni regolari di caccia, creazione di regole YARA/Sigma e correlazione di indicatori di attacco (IoA/IoC) mappati su MITRE ATT&CK.
2. **[Lab 02 — Vulnerability Triage, Calcolo CVSS v3.1/v4.0 e Analisi Report](labs/lab02_vulnerability_triage_cvss_scanning/README.md)**
   - Analisi di un report simulato stile Nessus/OpenVAS, calcolo vettori CVSS v3.1, incrocio con KEV/EPSS, gestione di falsi positivi/negativi e definizione di compensating controls.
3. **[Lab 03 — Incident Response: Triage Log, Artefatti di Rete e Timeline](labs/lab03_incident_response_log_pcap_triage/README.md)**
   - Ricostruzione di una compromissione multi-stadio (SQLi -> Webshell -> Lateral Movement -> DNS Exfiltration), estrazione IoC, costruzione di una timeline forense e stesura di un piano di containment/eradication NIST SP 800-61.

---

## Verifica delle Competenze e Study Guide

- **Mock Exam Completo (20 Domande + PBQ + Soluzioni Ragionate)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Stampabile**: [COMPTIA_CYSA_PLUS_CS0_003_Study_Guide.pdf](./COMPTIA_CYSA_PLUS_CS0_003_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Focus Principale | Attività Pratiche e Obiettivi |
| :---: | :--- | :--- |
| **Settimana 1** | **Dominio 1 — Security Operations (Parte 1)** | Architettura SOC, SIEM, EDR/XDR, SOAR, telemetria di rete/endpoint, email security (SPF/DKIM/DMARC). |
| **Settimana 2** | **Dominio 1 (Parte 2) + Deep Dive Log/Query** | Threat Intelligence, Diamond Model, Kill Chain, MITRE ATT&CK, Threat Hunting, KQL/SPL, Regex, YARA, Sigma + **Lab 01**. |
| **Settimana 3** | **Dominio 2 — Vulnerability Management** | Scanning (credentialed vs non-credentialed, agent vs agentless), CVSS v3.1 & v4.0, EPSS/KEV, SAST/DAST/SCA, remediation + **Lab 02**. |
| **Settimana 4** | **Dominio 3 — Incident Response & Management** | Fasi NIST SP 800-61, containment/eradication/recovery, order of volatility, analisi PCAP/log/processi/memoria + **Lab 03**. |
| **Settimana 5** | **Dominio 4 — Reporting & Communication** | Metriche SOC (MTTD, MTTR, MTTC, dwell time), KPI vs KRI, reportistica esecutiva vs tecnica, compliance (GDPR, PCI-DSS, HIPAA). |
| **Settimana 6** | **Ripasso Intensivo e Simulazioni d'Esame** | Esecuzione del **Mock Exam** cronometrato, ripasso delle *Trappole d'esame* e dello **Study Guide PDF** prima del test ufficiale. |

---

## Strategia d'Esame CS0-003

1. **Gestione dei PBQ (Performance-Based Questions)**: All'inizio dell'esame compaiono 3–5 PBQ (analisi log firewall/SIEM, lettura output `nmap`/scanner vulnerabilità, selezione containment per host compromessi). **Flagga i PBQ e completali alla fine**, oppure risolvi subito solo quelli immediati dedicando massimo 3–4 minuti ciascuno, per garantire tempo sufficiente alle 75–80 MCQ.
2. **Leggi prima l'ultima frase della domanda**: Le domande CySA+ contengono spesso 10–20 righe di log HTTP, Sysmon, firewall o output JSON/XML. Identifica subito cosa chiede la domanda (*BEST next step*, *MOST likely attack*, *FIRST action to take*) prima di analizzare il log.
3. **Distinguere "FIRST" da "BEST"**:
   - *FIRST* in Incident Response spesso significa **verificare/validare** (evitare di spegnere un server critico su un falso positivo) o **contenere** (isolare l'endpoint) prima di eradicare.
   - *BEST* punta alla soluzione strutturale più efficace (es. patching o input validation rispetto a un semplice blocco IP temporaneo).
4. **Conoscere a memoria i codici di stato e gli artefatti**: HTTP (`200`, `301`, `401`, `403`, `404`, `500`), Windows Event IDs (`4624`, `4625`, `4672`, `4688`, `4720`, `7045`, Sysmon `1/3/11/13/22`), porte comuni, e vettori **CVSS v3.1** (`AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` = `9.8`).
5. **Non lasciare mai risposte vuote**: CompTIA non applica penalità per le risposte errate. Usa il metodo di eliminazione scartando prima i distrattori che appartengono alla fase sbagliata (es. *Eradication* invece di *Containment*).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1 — Security Operations (33%) | [MD](./docs/01_SECURITY_OPERATIONS.md) | [Dispensa PDF](./lezioni/01_SECURITY_OPERATIONS/dispensa_01_SECURITY_OPERATIONS.pdf) | [Slide PDF](./lezioni/01_SECURITY_OPERATIONS/slide_01_SECURITY_OPERATIONS.pdf) |
| **02** | Dominio 2 — Vulnerability Management (30%) | [MD](./docs/02_VULNERABILITY_MANAGEMENT.md) | [Dispensa PDF](./lezioni/02_VULNERABILITY_MANAGEMENT/dispensa_02_VULNERABILITY_MANAGEMENT.pdf) | [Slide PDF](./lezioni/02_VULNERABILITY_MANAGEMENT/slide_02_VULNERABILITY_MANAGEMENT.pdf) |
| **03** | Dominio 3 — Incident Response and Management (20%) | [MD](./docs/03_INCIDENT_RESPONSE_AND_MANAGEMENT.md) | [Dispensa PDF](./lezioni/03_INCIDENT_RESPONSE_AND_MANAGEMENT/dispensa_03_INCIDENT_RESPONSE_AND_MANAGEMENT.pdf) | [Slide PDF](./lezioni/03_INCIDENT_RESPONSE_AND_MANAGEMENT/slide_03_INCIDENT_RESPONSE_AND_MANAGEMENT.pdf) |
| **04** | Dominio 4 — Reporting and Communication (17%) | [MD](./docs/04_REPORTING_AND_COMMUNICATION.md) | [Dispensa PDF](./lezioni/04_REPORTING_AND_COMMUNICATION/dispensa_04_REPORTING_AND_COMMUNICATION.pdf) | [Slide PDF](./lezioni/04_REPORTING_AND_COMMUNICATION/slide_04_REPORTING_AND_COMMUNICATION.pdf) |
| **05** | Deep Dive Tecnico — Analisi Log, Regex, YARA, Sigma e KQL/SPL | [MD](./docs/05_DEEP_DIVE_LOG_REGEX_YARA_SIGMA_KQL_SPL.md) | [Dispensa PDF](./lezioni/05_DEEP_DIVE_LOG_REGEX_YARA_SIGMA_KQL_SPL/dispensa_05_DEEP_DIVE_LOG_REGEX_YARA_SIGMA_KQL_SPL.pdf) | [Slide PDF](./lezioni/05_DEEP_DIVE_LOG_REGEX_YARA_SIGMA_KQL_SPL/slide_05_DEEP_DIVE_LOG_REGEX_YARA_SIGMA_KQL_SPL.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
