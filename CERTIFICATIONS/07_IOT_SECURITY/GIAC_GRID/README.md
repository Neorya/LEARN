# GIAC GRID — Response and Industrial Defense (SANS ICS515)

Corso di certificazione completo, autosufficiente e orientato all'esame **GIAC Response and Industrial Defense (GRID)**, allineato al percorso **SANS ICS515: ICS Visibility, Detection, and Response**.

---

## Scheda Ufficiale Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Codice Esame** | GIAC GRID |
| **Ente Certificatore** | GIAC (Global Information Assurance Certification) / SANS Institute |
| **Corso di Riferimento** | SANS ICS515 — ICS Visibility, Detection, and Response |
| **Formato** | Proctored, Open-Book (materiale cartaceo + indice personale, nessun accesso internet) |
| **Numero di Domande** | 75 domande a risposta multipla / scenari operativi |
| **Durata** | 2 ore (120 minuti) |
| **Passing Score** | 70% |
| **Prerequisiti Consigliati** | Conoscenza base di networking TCP/IP, concetti ICS/OT (es. GIAC GICSP) e fondamenti di Incident Response |
| **Validità / Rinnovo** | 4 anni (36 CPE o ri-esame) |

---

## Domini Ufficiali e Moduli del Corso

| # | Dominio / Area Tematica | Peso Indicativo | Modulo di Studio |
| :-: | :--- | :-: | :--- |
| 1 | Architettura ICS/OT & Purdue Model | 18% | [01_architettura_ics_ot_purdue_model.md](./docs/01_architettura_ics_ot_purdue_model.md) |
| 2 | ICS Cyber Kill Chain & Threat Intelligence | 18% | [02_ics_cyber_kill_chain_threat_intelligence.md](./docs/02_ics_cyber_kill_chain_threat_intelligence.md) |
| 3 | Network Security Monitoring (NSM) & Protocolli Industriali | 24% | [03_nsm_protocolli_industriali.md](./docs/03_nsm_protocolli_industriali.md) |
| 4 | Active Defense & Threat Hunting in Ambienti ICS | 20% | [04_active_defense_threat_hunting_ics.md](./docs/04_active_defense_threat_hunting_ics.md) |
| 5 | ICS Incident Response, Containment & Recovery | 20% | [05_ics_incident_response_containment_recovery.md](./docs/05_ics_incident_response_containment_recovery.md) |

---

## Laboratori Pratici (`labs/`)

1. **[Lab 01 — NSM e Analisi Passiva di Protocolli Industriali (Modbus/TCP e DNP3)](./labs/lab01_nsm_analisi_modbus_dnp3/README.md)**  
   Generazione di traffico industriale simulato, ispezione passiva con `tshark`, estrazione baseline di function code e rilevamento di scritture anomale su registri PLC.
2. **[Lab 02 — Active Defense e Raccolta Artefatti ICS Non Invasiva](./labs/lab02_active_defense_artefatti_ics/README.md)**  
   Acquisizione live a basso impatto su una simulazione di HMI/Engineering Workstation, verifica integrità di file di progetto PLC e triage rapido senza interrompere il processo.
3. **[Lab 03 — ICS Incident Response, CMF e Recovery Sicuro](./labs/lab03_ir_cmf_recovery_ics/README.md)**  
   Costruzione di un Collection Management Framework (CMF), analisi di un incidente OT simulato su più livelli Purdue e validazione crittografica del ripristino della logica di controllo.

---

## Preparazione Esame e Study Guide

- **Mock Exam (20 scenari avanzati con soluzioni commentate)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Compilato (PDF)**: [GIAC_GRID_Study_Guide.pdf](./GIAC_GRID_Study_Guide.pdf)
- **Sorgente LaTeX**: [src_pdf/study_guide.tex](./src_pdf/study_guide.tex)

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Obiettivo | Attività Principali |
| :---: | :--- | :--- |
| **1** | Fondamenta ICS/OT | Studiare Modulo 01 (Purdue Model, SIS, Safety vs CIA). Costruire la prima sezione dell'indice open-book. |
| **2** | Minacce & Kill Chain | Studiare Modulo 02 (ICS Cyber Kill Chain Stage 1 & 2, casi Stuxnet, Industroyer, TRITON, Pipedream). |
| **3** | NSM & Protocolli | Studiare Modulo 03 (Modbus, DNP3, IEC 104, S7, EtherNet/IP, SPAN/TAP) ed eseguire **Lab 01**. |
| **4** | Active Defense & Hunting | Studiare Modulo 04 (Sliding Scale, Active Cyber Defense Cycle, artefatti HMI/EWS/PLC) ed eseguire **Lab 02**. |
| **5** | IR, CMF & Recovery | Studiare Modulo 05 (CMF, malware analysis OT, containment sicuro, recovery firmware) ed eseguire **Lab 03**. |
| **6** | Ripasso & Simulazione | Completare il **Mock Exam**, rifinire l'indice cartaceo alfabetico per parola chiave, ripassare il **Study Guide PDF**. |

### Strategia d'Esame Open-Book GIAC
- **Indice alfabetico essenziale**: organizza i termini chiave (es. `CMF`, `DNP3`, `Purdue Level 3.5`, `SIS`, `Sliding Scale`, `TRITON`) con riferimenti rapidi a pagina e modulo.
- **Gestione del tempo**: 75 domande in 120 minuti (~1,6 minuti per domanda). Rispondi subito ai quesiti certi e consulta l'indice solo per confermare dettagli di protocollo, porte o fasi operative.
- **Regola d'oro OT**: in qualsiasi scenario di risposta, **Safety (sicurezza fisica delle persone e dell'impianto)** e **Availability / Reliability del processo** prevalgono sempre su Confidentiality e su azioni IT aggressive (come scansioni attive o riavvii improvvisi).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Architettura ICS/OT & Purdue Model | [MD](./docs/01_architettura_ics_ot_purdue_model.md) | [Dispensa PDF](./lezioni/01_architettura_ics_ot_purdue_model/dispensa_01_architettura_ics_ot_purdue_model.pdf) | [Slide PDF](./lezioni/01_architettura_ics_ot_purdue_model/slide_01_architettura_ics_ot_purdue_model.pdf) |
| **02** | 02 — ICS Cyber Kill Chain & Threat Intelligence | [MD](./docs/02_ics_cyber_kill_chain_threat_intelligence.md) | [Dispensa PDF](./lezioni/02_ics_cyber_kill_chain_threat_intelligence/dispensa_02_ics_cyber_kill_chain_threat_intelligence.pdf) | [Slide PDF](./lezioni/02_ics_cyber_kill_chain_threat_intelligence/slide_02_ics_cyber_kill_chain_threat_intelligence.pdf) |
| **03** | 03 — Network Security Monitoring (NSM) & Protocolli Industriali | [MD](./docs/03_nsm_protocolli_industriali.md) | [Dispensa PDF](./lezioni/03_nsm_protocolli_industriali/dispensa_03_nsm_protocolli_industriali.pdf) | [Slide PDF](./lezioni/03_nsm_protocolli_industriali/slide_03_nsm_protocolli_industriali.pdf) |
| **04** | 04 — Active Defense & Threat Hunting in Ambienti ICS | [MD](./docs/04_active_defense_threat_hunting_ics.md) | [Dispensa PDF](./lezioni/04_active_defense_threat_hunting_ics/dispensa_04_active_defense_threat_hunting_ics.pdf) | [Slide PDF](./lezioni/04_active_defense_threat_hunting_ics/slide_04_active_defense_threat_hunting_ics.pdf) |
| **05** | 05 — ICS Incident Response, Containment & Recovery | [MD](./docs/05_ics_incident_response_containment_recovery.md) | [Dispensa PDF](./lezioni/05_ics_incident_response_containment_recovery/dispensa_05_ics_incident_response_containment_recovery.pdf) | [Slide PDF](./lezioni/05_ics_incident_response_containment_recovery/slide_05_ics_incident_response_containment_recovery.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
