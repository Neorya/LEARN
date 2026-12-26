# GIAC GICSP — Global Industrial Cyber Security Professional (SANS ICS410)

Corso completo, autosufficiente e operativo per la preparazione all'esame **GIAC GICSP (Global Industrial Cyber Security Professional)**, allineato al curriculum ufficiale **SANS ICS410: ICS/SCADA Security Essentials**.

Il materiale copre in profondità la convergenza tra **Information Technology (IT)**, **Operational Technology (OT)** e **Engineering**, fornendo le basi architetturali, di rete, di hardening, di governance e di risposta agli incidenti per proteggere infrastrutture critiche e sistemi di controllo industriale (ICS/SCADA/DCS/SIS).

---

## Scheda Ufficiale Esame

| Parametro | Dettaglio Ufficiale |
| :--- | :--- |
| **Certificazione** | GIAC Global Industrial Cyber Security Professional (**GICSP**) |
| **Ente Certificatore** | GIAC (Global Information Assurance Certification) / SANS Institute |
| **Corso di Riferimento** | SANS ICS410 — ICS/SCADA Security Essentials |
| **Formato Esame** | Esame proctored, **Open-Book** (solo materiale cartaceo / indice personale; nessun accesso a Internet o dispositivi elettronici) |
| **Numero di Domande** | **115 domande** (Multiple Choice, scenari operativi e analisi di architetture/pacchetti/configurazioni) |
| **Durata** | **3 ore** (180 minuti) |
| **Passing Score** | **71%** |
| **Prerequisiti** | Nessuno formale; fortemente consigliata esperienza pratica in networking, sistemi Windows/Linux o ingegneria dell'automazione industriale |
| **Validità e Rinnovo** | **4 anni** (rinnovo tramite 36 CPE — Continuing Professional Education — o superamento esame di ricertificazione) |

---

## Mappa dei Domini e Moduli di Studio (`docs/`)

I 5 capitoli fondativi del blueprint GIAC GICSP / SANS ICS410 con pesi orientativi e collegamento diretto ai moduli tecnici:

| # | Dominio / Capitolo | Peso Orientativo | Modulo di Studio |
| :-: | :--- | :-: | :--- |
| **01** | Fondamenti ICS/SCADA/DCS, Purdue Model & Standard (IEC 62443, NIST SP 800-82, NERC CIP) | ~20% | [01_ICS_Fondamenti_Purdue_Standard.md](./docs/01_ICS_Fondamenti_Purdue_Standard.md) |
| **02** | Architettura di Rete Industriale, Protocolli Fieldbus/Ethernet, IDMZ & Data Diodes | ~25% | [02_Reti_Industriali_Protocolli_Segmentazione.md](./docs/02_Reti_Industriali_Protocolli_Segmentazione.md) |
| **03** | Hardening Sistemi Windows/Linux ICS, Controllori (PLC/RTU), Patch Management & Allowlisting | ~20% | [03_Hardening_Sistemi_ICS_Controllori.md](./docs/03_Hardening_Sistemi_ICS_Controllori.md) |
| **04** | Wireless Industriale, Remote Access Sicuro, Vendor Management & Sicurezza Fisica | ~15% | [04_Wireless_Remote_Access_Sicurezza_Fisica.md](./docs/04_Wireless_Remote_Access_Sicurezza_Fisica.md) |
| **05** | Governance OT, Risk Assessment Cyber-Fisico (PHA/HAZOP), Backup PLC & Incident Response | ~20% | [05_Governance_Risk_Assessment_IR_ICS.md](./docs/05_Governance_Risk_Assessment_IR_ICS.md) |

---

## Laboratori Pratici (`labs/`)

Tre laboratori riproducibili in ambiente Linux (`/tmp/...`) per applicare i concetti chiave di monitoraggio passivo, segmentazione e hardening/integrità OT:

1. **[Lab 01 — Analisi Passiva di Traffico Industriale (Modbus TCP & DNP3) e Baseline di Rete](./labs/lab01_analisi_protocolli_ics/README.md)**
   - Ispezione di pacchetti ICS, identificazione di Function Codes critici e definizione di regole di monitoraggio passivo senza impatto sul processo.
2. **[Lab 02 — Segmentazione Purdue Model, Regole Firewall IDMZ e Simulazione Data Diode](./labs/lab02_segmentazione_idmz_datadiode/README.md)**
   - Progettazione e verifica di policy `nftables`/firewall stateful per isolare il Livello 3 dal Livello 4 tramite IDMZ (Livello 3.5) e trasferimento unidirezionale verso Historian aziendale.
3. **[Lab 03 — Hardening di Workstation Linux ICS, Application Allowlisting e Backup Verificato Configurazioni PLC](./labs/lab03_hardening_backup_plc/README.md)**
   - Hardening kernel/servizi, integrità crittografica dei file di progetto PLC (`sha256sum`), verifica offline e audit trail di sistema.

---

## Simulazione Esame e Study Guide PDF

- **Mock Exam completo (20 scenari ad alta difficoltà con soluzioni e spiegazioni)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Stampabile (PDF per consultazione Open-Book)**: [GIAC_GICSP_Study_Guide.pdf](./GIAC_GICSP_Study_Guide.pdf) *(sorgente LaTeX in [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))*

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Obiettivo Principale | Attività Chiave |
| :---: | :--- | :--- |
| **Settimana 1** | Fondamenti ICS & Standard | Studia Modulo 01 (CIA vs AIC, Purdue Model, IEC 62443 SL 1–4, NIST 800-82, NERC CIP). Inizia a costruire il tuo **Indice Cartaceo** (fondamentale per gli esami GIAC). |
| **Settimana 2** | Reti OT & Protocolli | Studia Modulo 02 (RS-485, Modbus, DNP3, Profinet, OPC-UA, BACnet, IDMZ, Data Diodes) ed esegui **Lab 01**. |
| **Settimana 3** | Segmentazione & Hardening | Studia Modulo 03 (EWS, HMI, Historian, PLC/RTU, patch windows, allowlisting) ed esegui **Lab 02**. |
| **Settimana 4** | Wireless, Remote Access & Fisica | Studia Modulo 04 (ISA100, WirelessHART, LoRaWAN, jump host, MFA, vendor access, difesa fisica) ed esegui **Lab 03**. |
| **Settimana 5** | Governance, Risk & IR | Studia Modulo 05 (Cyber-PHA, HAZOP, backup offline, supply chain OT, Incident Response ICS). Completa l'indice cartaceo. |
| **Settimana 6** | Ripasso, Mock Exam & Indice | Svolgi il [Mock Exam](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) in modalità cronometrata (open-book con il tuo indice). Ripassa le *Trappole d'esame* e la [Study Guide PDF](./GIAC_GICSP_Study_Guide.pdf). |

### Strategia per l'Esame Open-Book GIAC
1. **Costruisci un Indice Alfabetico (Pancake Method)**: con 115 domande in 180 minuti hai circa **93 secondi per domanda**. Non puoi sfogliare i libri a caso: un indice alfabetico per parola chiave (es. `IEC 62443 SL-3`, `Modbus FC 06`, `Purdue Level 3.5`, `DNP3 SAv5`) è il fattore decisivo.
2. **Priorità Sicurezza Fisica (Safety First)**: in ogni scenario GICSP, la sicurezza delle persone (**Safety**) e la continuità deterministica del processo (**Availability / Integrity**) prevalgono sulla riservatezza (**Confidentiality**).
3. **Attenzione alle azioni "IT-centriche" in OT**: non scegliere mai risposte che propongono scansioni attive aggressive (es. `nmap -sS -T4`) su PLC in produzione o patching automatico immediato senza finestra di manutenzione e test di regressione.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 01 — Fondamenti ICS/SCADA/DCS, Purdue Model & Standard | [MD](./docs/01_ICS_Fondamenti_Purdue_Standard.md) | [Dispensa PDF](./lezioni/01_ICS_Fondamenti_Purdue_Standard/dispensa_01_ICS_Fondamenti_Purdue_Standard.pdf) | [Slide PDF](./lezioni/01_ICS_Fondamenti_Purdue_Standard/slide_01_ICS_Fondamenti_Purdue_Standard.pdf) |
| **02** | Modulo 02 — Architettura di Rete Industriale, Protocolli & Segmentazione | [MD](./docs/02_Reti_Industriali_Protocolli_Segmentazione.md) | [Dispensa PDF](./lezioni/02_Reti_Industriali_Protocolli_Segmentazione/dispensa_02_Reti_Industriali_Protocolli_Segmentazione.pdf) | [Slide PDF](./lezioni/02_Reti_Industriali_Protocolli_Segmentazione/slide_02_Reti_Industriali_Protocolli_Segmentazione.pdf) |
| **03** | Modulo 03 — Hardening Sistemi Windows/Linux ICS & Controllori | [MD](./docs/03_Hardening_Sistemi_ICS_Controllori.md) | [Dispensa PDF](./lezioni/03_Hardening_Sistemi_ICS_Controllori/dispensa_03_Hardening_Sistemi_ICS_Controllori.pdf) | [Slide PDF](./lezioni/03_Hardening_Sistemi_ICS_Controllori/slide_03_Hardening_Sistemi_ICS_Controllori.pdf) |
| **04** | Modulo 04 — Wireless Industriale, Remote Access & Sicurezza Fisica | [MD](./docs/04_Wireless_Remote_Access_Sicurezza_Fisica.md) | [Dispensa PDF](./lezioni/04_Wireless_Remote_Access_Sicurezza_Fisica/dispensa_04_Wireless_Remote_Access_Sicurezza_Fisica.pdf) | [Slide PDF](./lezioni/04_Wireless_Remote_Access_Sicurezza_Fisica/slide_04_Wireless_Remote_Access_Sicurezza_Fisica.pdf) |
| **05** | Modulo 05 — Governance, Risk Assessment ICS & Incident Response Base | [MD](./docs/05_Governance_Risk_Assessment_IR_ICS.md) | [Dispensa PDF](./lezioni/05_Governance_Risk_Assessment_IR_ICS/dispensa_05_Governance_Risk_Assessment_IR_ICS.pdf) | [Slide PDF](./lezioni/05_Governance_Risk_Assessment_IR_ICS/slide_05_Governance_Risk_Assessment_IR_ICS.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
