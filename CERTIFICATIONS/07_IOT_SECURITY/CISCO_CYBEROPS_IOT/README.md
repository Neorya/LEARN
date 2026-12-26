# Cisco CyberOps Associate (200-201 CBROPS) & Cisco IoT Security

Corso di certificazione completo, autosufficiente e orientato alla pratica SOC (Security Operations Center) e alla sicurezza industriale OT/IoT su ecosistema **Cisco**. Copre integralmente il blueprint ufficiale **Cisco 200-201 CBROPS** integrato con le architetture **Cisco Industrial/IoT Security** (Cisco Cyber Vision, Cisco ISE TrustSec/SGT, Catalyst IE Switches e Industrial Routers IR).

---

## Scheda Ufficiale Esame

| Parametro | Dettaglio Ufficiale |
|---|---|
| **Certificazione** | Cisco Certified CyberOps Associate (+ estensione Cisco IoT/OT Security) |
| **Codice Esame** | `200-201 CBROPS` (Understanding Cisco Cybersecurity Operations Fundamentals) |
| **Ente Certificatore** | Cisco Systems (erogato tramite Pearson VUE) |
| **Durata** | 120 minuti (incluso NDA e survey iniziale; +30 min per candidati non madrelingua inglese in paesi non anglofoni) |
| **Numero Domande & Formato** | 95–105 domande: Multiple Choice (single/multi-select), Drag-and-Drop, Fill-in-the-blank, scenari di analisi log/PCAP/Snort/host artifacts |
| **Passing Score** | Variabile su scala 300–1000 (tipicamente **~825/1000**) |
| **Prerequisiti Formali** | Nessuno obbligatorio (consigliate basi di TCP/IP, routing/switching livello CCNA, fondamenti Linux e Windows) |
| **Validità & Ricertificazione** | **3 anni** (rinnovabile tramite esame Associate/Professional o 30 crediti Cisco Continuing Education - CE) |
| **Lingue Disponibili** | Inglese, Giapponese |

---

## Blueprint Ufficiale & Moduli del Corso (`docs/`)

I 5 domini ufficiali dell'esame `200-201 CBROPS` (totale 100%) sono organizzati in 4 moduli tecnici densi, affiancati da un 5° modulo specialistico interamente dedicato alla **Cisco IoT & OT Security Architecture**:

| # | Modulo / Dominio | Peso Esame CBROPS | Contenuti Chiave | File |
|---|---|---|---|---|
| 01 | **Security Concepts & Security Monitoring** | **20% + 25% = 45%** | CIA Triad, AAA, tipologie di attacchi, visibilità di rete (TAP/SPAN), NetFlow v5/v9/IPFIX, PCAP, Firewall/IPS/DNS/Proxy/HTTP logs, SIEM | [docs/01_security_concepts_monitoring.md](./docs/01_security_concepts_monitoring.md) |
| 02 | **Host-Based Analysis** | **20%** | Artefatti Windows (Event ID, Sysmon, Registry, Prefetch, NTFS ADS) e Linux (`auditd`, `/proc`, systemd, auth logs), Malware Analysis, Cisco Secure Endpoint (AMP) & Sandbox | [docs/02_host_based_analysis.md](./docs/02_host_based_analysis.md) |
| 03 | **Network Intrusion Analysis** | **25%** | Regole Snort 2/3 & Suricata, PCRE/Regex, estrazione artefatti da PCAP (`tshark`/`tcpdump`/`zeek`), Cyber Kill Chain, Diamond Model, MITRE ATT&CK, TP/FP/TN/FN | [docs/03_network_intrusion_analysis.md](./docs/03_network_intrusion_analysis.md) |
| 04 | **Security Policies, Procedures & Incident Response** | **10%** | NIST SP 800-61r2, NIST SP 800-86, RFC 3227 Order of Volatility, Chain of Custody, VERIS (4 A's), Playbook SOC Tier 1/2/3, CVSS v3.1, Compliance | [docs/04_security_policies_incident_response.md](./docs/04_security_policies_incident_response.md) |
| 05 | **Cisco IoT & OT Security Architecture** | *Modulo Specialistico IoT/OT* | Purdue Model / IEC 62443, Cisco Cyber Vision (Sensors + Center + DPI OT), Microsegmentazione TrustSec/SGT con Cisco ISE & pxGrid, IE Switches & IR Routers Secure Remote Access | [docs/05_cisco_iot_ot_security_architecture.md](./docs/05_cisco_iot_ot_security_architecture.md) |

---

## Laboratori Pratici (`labs/`)

Tutti i laboratori sono riproducibili localmente in `/tmp/...` su Linux con strumenti standard (`tcpdump`, `tshark`, `python3`, `grep`, `sha256sum`, `openssl`) e simulazioni realistiche di traffico IT/OT:

1. **[Lab 01 — NetFlow, PCAP Triage & Log Correlation](./labs/lab01_netflow_pcap_triage/README.md)**
   Generazione e analisi di tracce PCAP multi-protocollo (DNS tunneling, HTTP C2, port scan SYN), estrazione statistiche stile NetFlow/IPFIX e correlazione di log Proxy/Firewall/DNS.
2. **[Lab 02 — Snort/Suricata Rules & Host Forensics Triage](./labs/lab02_snort_suricata_host_forensics/README.md)**
   Scrittura e verifica di firme Snort/Suricata con PCRE e `content`/`offset`/`depth`, combinata con investigazione di artefatti host (persistenze Linux, simulazione Windows Event Log XML, estrazione IoC e SHA-256).
3. **[Lab 03 — Cisco IoT/OT Security: Cyber Vision DPI, TrustSec SGT & ISE pxGrid](./labs/lab03_cisco_iot_sgt_cybervision/README.md)**
   Ispezione pacchetti Modbus/TCP (function codes, rilevamento scritture non autorizzate su PLC), definizione della matrice TrustSec SGT/SGACL su Catalyst IE/Cisco ISE e verifica configurazione Secure Remote Access su IR1101.

---

## Simulazione Esame & Study Guide PDF

- **Mock Exam Completo (20 domande/scenari con soluzioni commentate)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Compilata in PDF (stampabile / ripasso rapido)**: [CISCO_CYBEROPS_IOT_Study_Guide.pdf](./CISCO_CYBEROPS_IOT_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Obiettivo | Moduli & Attività |
|---|---|---|
| **Settimana 1** | Fondamenti & Visibilità di Rete | Studia `01_security_concepts_monitoring.md` (prima metà: CIA, attacchi, AAA, TAP/SPAN, NetFlow). |
| **Settimana 2** | Log Analysis & Packet Inspection | Completa `01_security_concepts_monitoring.md` + esegui **Lab 01** (`lab01_netflow_pcap_triage`). |
| **Settimana 3** | Host Forensics & Malware | Studia `02_host_based_analysis.md` (Windows Event ID, Sysmon, Linux artifacts, Cisco Secure Endpoint). |
| **Settimana 4** | Intrusion Analysis & Snort/PCRE | Studia `03_network_intrusion_analysis.md` + esegui **Lab 02** (`lab02_snort_suricata_host_forensics`). |
| **Settimana 5** | Incident Response & Cisco IoT/OT | Studia `04_security_policies_incident_response.md` e `05_cisco_iot_ot_security_architecture.md` + esegui **Lab 03**. |
| **Settimana 6** | Ripasso Intensivo & Mock Exam | Svolgi `MOCK_EXAM_CON_SOLUZIONI.md` a tempo (30 min), ripassa tutte le *Trappole d'esame* e il `CISCO_CYBEROPS_IOT_Study_Guide.pdf`. |

### Strategia d'Esame `200-201 CBROPS`

1. **Nessun ritorno indietro (No Backtracking)**: negli esami Cisco non puoi tornare alle domande precedenti. Leggi con attenzione ogni domanda prima di confermare.
2. **Gestione del tempo**: con ~100 domande in 120 minuti hai circa **70 secondi per domanda**. Non bloccarti oltre 2 minuti su un singolo log o regola Snort.
3. **Analisi Snort & Regex**: controlla sempre **direzione** (`->` vs `<>`), **porte**, **opzioni `flow:to_server,established`** e se i modificatori `nocase`, `offset`, `depth` corrispondono esattamente al payload mostrato.
4. **Distingui i tipi di dato NSM**: ricorda la differenza netta tra *Full Packet Capture (PCAP)*, *Session Data (NetFlow/IPFIX)*, *Transaction Data (HTTP/DNS/Proxy logs)*, *Alert Data (IDS/IPS)* e *Statistical Data*.
5. **Focus OT/IoT**: nei contesti industriali la priorità è **Availability & Safety** prima della Confidentiality; mai usare scansioni attive aggressive (es. `nmap -sV -A`) su PLC legacy — usa sempre **passive DPI** (Cisco Cyber Vision).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 01 — Security Concepts & Security Monitoring (45% CBROPS) | [MD](./docs/01_security_concepts_monitoring.md) | [Dispensa PDF](./lezioni/01_security_concepts_monitoring/dispensa_01_security_concepts_monitoring.pdf) | [Slide PDF](./lezioni/01_security_concepts_monitoring/slide_01_security_concepts_monitoring.pdf) |
| **02** | Modulo 02 — Host-Based Analysis (20% CBROPS) | [MD](./docs/02_host_based_analysis.md) | [Dispensa PDF](./lezioni/02_host_based_analysis/dispensa_02_host_based_analysis.pdf) | [Slide PDF](./lezioni/02_host_based_analysis/slide_02_host_based_analysis.pdf) |
| **03** | Modulo 03 — Network Intrusion Analysis (25% CBROPS) | [MD](./docs/03_network_intrusion_analysis.md) | [Dispensa PDF](./lezioni/03_network_intrusion_analysis/dispensa_03_network_intrusion_analysis.pdf) | [Slide PDF](./lezioni/03_network_intrusion_analysis/slide_03_network_intrusion_analysis.pdf) |
| **04** | Modulo 04 — Security Policies, Procedures & Incident Response (10% CBROPS) | [MD](./docs/04_security_policies_incident_response.md) | [Dispensa PDF](./lezioni/04_security_policies_incident_response/dispensa_04_security_policies_incident_response.pdf) | [Slide PDF](./lezioni/04_security_policies_incident_response/slide_04_security_policies_incident_response.pdf) |
| **05** | Modulo 05 — Cisco IoT & OT Security Architecture | [MD](./docs/05_cisco_iot_ot_security_architecture.md) | [Dispensa PDF](./lezioni/05_cisco_iot_ot_security_architecture/dispensa_05_cisco_iot_ot_security_architecture.pdf) | [Slide PDF](./lezioni/05_cisco_iot_ot_security_architecture/slide_05_cisco_iot_ot_security_architecture.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
