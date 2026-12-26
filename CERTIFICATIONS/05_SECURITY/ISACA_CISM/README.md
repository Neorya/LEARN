# ISACA CISM — Certified Information Security Manager

Corso completo, autosufficiente e orientato all'esame per conseguire la certificazione **ISACA CISM (Certified Information Security Manager)**, lo standard globale di riferimento per chi progetta, gestisce e governa programmi di Information Security a livello manageriale ed executive.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio Ufficiale ISACA |
| :--- | :--- |
| **Certificazione** | Certified Information Security Manager (**CISM**) |
| **Ente certificatore** | **ISACA** (Information Systems Audit and Control Association) |
| **Formato esame** | **150 domande** a scelta multipla (4 opzioni, singola risposta migliore — *BEST / MOST / FIRST / PRIMARY*) |
| **Durata** | **4 ore** (240 minuti) — Computer-Based Testing (PSI in sede o proctored online) |
| **Passing Score** | **450 / 800** (punteggio scalato da 200 a 800) |
| **Prerequisiti per la certificazione** | **5 anni** di esperienza lavorativa verificata nell'Information Security Management (di cui almeno 3 anni in almeno 3 dei 4 domini CISM, negli ultimi 10 anni). Possibili waiver fino a 2 anni (es. CISSP, CISA, laurea magistrale in InfoSec). L'esame può essere sostenuto anche prima di maturare l'esperienza (fino a 5 anni per fare application). |
| **Validità e mantenimento** | **3 anni** con ciclo CPE: almeno **20 CPE/anno** e **120 CPE nel triennio** + pagamento Annual Maintenance Fee (AMF) + adesione al *Code of Professional Ethics*. |
| **Mindset richiesto** | **ISACA Management-First**: Business Alignment $\rightarrow$ Governance $\rightarrow$ Risk-Based Decision $\rightarrow$ Program $\rightarrow$ Incident Resilience. |

---

## Domini Ufficiali ISACA & Moduli di Studio

| # | Dominio / Modulo | Peso Esame | Argomenti Chiave | File di Studio |
| :-: | :--- | :-: | :--- | :--- |
| **1** | **Information Security Governance** | **17%** | Strategic Business-IT Alignment, Board/CISO/Steering Committee, Policy/Standard/Procedure/Guideline, COBIT 2019, ISO/IEC 27001, RACI, Due Care/Due Diligence | [`docs/01_information_security_governance.md`](docs/01_information_security_governance.md) |
| **2** | **Information Security Risk Management** | **20%** | Asset Classification, Threat/Vulnerability Analysis, Analisi Qualitativa vs Quantitativa (`ALE = SLE * ARO`), Risk Appetite vs Tolerance, Trattamento (Avoid/Mitigate/Transfer/Accept), Third-Party/Supply Chain Risk | [`docs/02_information_security_risk_management.md`](docs/02_information_security_risk_management.md) |
| **3** | **Information Security Program** | **33%** | Program Charter, Roadmap & Architecture, Business Case & ROI/ROSI/NPV, Metriche **KGI / KPI / KRI**, Security Awareness & Culture, Integrazione SDLC/DevSecOps e Cloud | [`docs/03_information_security_program.md`](docs/03_information_security_program.md) |
| **4** | **Incident Management** | **30%** | **BIA**, **RTO / RPO / MTD / WRT**, Piani **IRP / BCP / DRP**, Test (Checklist, Walkthrough, Tabletop, Parallel, Full Interruption), Containment/Eradication/Recovery, Forensics Readiness & Chain of Custody | [`docs/04_incident_management.md`](docs/04_incident_management.md) |
| **5** | **ISACA Mindset & Trappole d'Esame** | **Trasversale** | Decisioni *Management-First* vs *Tech-First*, decodifica parole chiave (`FIRST`, `BEST`, `MOST`, `PRIMARY`), gerarchia decisionale ISACA, 15 trappole classiche d'esame | [`docs/05_isaca_mindset_e_trappole_esame.md`](docs/05_isaca_mindset_e_trappole_esame.md) |

---

## Laboratori Pratici (`labs/`)

I laboratori traducono i concetti manageriali CISM in artefatti concreti (Policy YAML, Risk Register quantitativi, Dashboard KGI/KPI/KRI, calcolatori BIA/RTO/RPO e simulazioni di Forensic Evidence Acquisition) eseguibili in `/tmp/...`:

1. **[Lab 01 — Governance Charter, Policy Hierarchy & Quantitative Risk Register](labs/lab01_governance_e_risk_register/README.md)** *(Domini 1 & 2)*: creazione di un Policy Framework versionato, matrice RACI, e motore CLI Python per il calcolo di `SLE`, `ALE`, `ROSI` e prioritizzazione del Risk Register.
2. **[Lab 02 — Security Program Metrics (KGI/KPI/KRI), ROI & DevSecOps Gates](labs/lab02_security_program_metrics_e_roi/README.md)** *(Dominio 3)*: implementazione di un cruscotto esecutivo KGI/KPI/KRI in Python/JSON, calcolo Business Case (`ROI`, `NPV`, `Payback`) e policy-as-code per security gate SDLC/Cloud.
3. **[Lab 03 — BIA Calculator (RTO/RPO/MTD), Incident Playbook & Forensics Readiness](labs/lab03_bia_rto_rpo_e_incident_tabletop/README.md)** *(Dominio 4)*: simulazione di Business Impact Analysis con validazione vincolo `RTO + WRT <= MTD`, runbook IR strutturato, acquisizione forense con hash `SHA-256` e Chain of Custody verificabile.

---

## Simulazione d'Esame e Study Guide PDF

- **Mock Exam completo (20 domande/scenari ad alta difficoltà + soluzioni commentate)**: [`exam_prep/MOCK_EXAM_CON_SOLUZIONI.md`](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF (pronto per stampa e ripasso rapido)**: [`ISACA_CISM_Study_Guide.pdf`](./ISACA_CISM_Study_Guide.pdf) *(sorgente LaTeX: [`src_pdf/study_guide.tex`](src_pdf/study_guide.tex))*

---

## Piano di Studio Consigliato (8 Settimane)

| Settimana | Focus | Attività Principali | Ore Stimate |
| :-: | :--- | :--- | :-: |
| **1** | Dominio 1 (17%) | Studio `01_information_security_governance.md`, schemi COBIT/ISO 27001, RACI | 8–10h |
| **2** | Dominio 2 (20%) | Studio `02_information_security_risk_management.md`, formule `SLE/ALE/ARO`, Lab 01 | 10–12h |
| **3–4** | Dominio 3 (33%) | Studio `03_information_security_program.md` (dominio più pesante!), KGI/KPI/KRI, Lab 02 | 16–20h |
| **5–6** | Dominio 4 (30%) | Studio `04_incident_management.md`, BIA/RTO/RPO/MTD, test DRP, Forensics, Lab 03 | 14–18h |
| **7** | Mindset & Ripasso | Studio `05_isaca_mindset_e_trappole_esame.md`, ripasso Study Guide PDF, drill su errori | 10–12h |
| **8** | Mock & Rifinitura | Svolgimento `MOCK_EXAM_CON_SOLUZIONI.md` a tempo, analisi distrattori, ripasso formule | 8–10h |

### Strategia per il Giorno dell'Esame
1. **Gestione del tempo**: 150 domande in 240 minuti = **1,6 minuti/domanda**. Punta a completare il primo passaggio in 180 minuti (blocchi da 50 domande/ora) lasciando 60 minuti per revisionare le domande flaggate.
2. **Leggi prima l'ultima riga della domanda**: identifica il qualificatore (`FIRST`, `BEST`, `MOST effective`, `PRIMARY`, `GREATEST`) e il ruolo da cui rispondi (quasi sempre *Information Security Manager*).
3. **Applica il filtro ISACA**: scarta le risposte puramente tecniche/tattiche se esiste un'opzione che risolve il problema a livello di *business alignment*, *risk assessment*, *policy/governance* o *executive sponsorship*.
4. **Nessuna penalità per risposte errate**: rispondi sempre a tutte le 150 domande.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1 — Information Security Governance (17%) | [MD](./docs/01_information_security_governance.md) | [Dispensa PDF](./lezioni/01_information_security_governance/dispensa_01_information_security_governance.pdf) | [Slide PDF](./lezioni/01_information_security_governance/slide_01_information_security_governance.pdf) |
| **02** | Dominio 2 — Information Security Risk Management (20%) | [MD](./docs/02_information_security_risk_management.md) | [Dispensa PDF](./lezioni/02_information_security_risk_management/dispensa_02_information_security_risk_management.pdf) | [Slide PDF](./lezioni/02_information_security_risk_management/slide_02_information_security_risk_management.pdf) |
| **03** | Dominio 3 — Information Security Program (33%) | [MD](./docs/03_information_security_program.md) | [Dispensa PDF](./lezioni/03_information_security_program/dispensa_03_information_security_program.pdf) | [Slide PDF](./lezioni/03_information_security_program/slide_03_information_security_program.pdf) |
| **04** | Dominio 4 — Incident Management (30%) | [MD](./docs/04_incident_management.md) | [Dispensa PDF](./lezioni/04_incident_management/dispensa_04_incident_management.pdf) | [Slide PDF](./lezioni/04_incident_management/slide_04_incident_management.pdf) |
| **05** | Capitolo 5 — ISACA Mindset & Trappole d'Esame | [MD](./docs/05_isaca_mindset_e_trappole_esame.md) | [Dispensa PDF](./lezioni/05_isaca_mindset_e_trappole_esame/dispensa_05_isaca_mindset_e_trappole_esame.pdf) | [Slide PDF](./lezioni/05_isaca_mindset_e_trappole_esame/slide_05_isaca_mindset_e_trappole_esame.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
