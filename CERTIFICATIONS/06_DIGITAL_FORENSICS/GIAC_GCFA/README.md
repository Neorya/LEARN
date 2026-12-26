# GCFA — GIAC Certified Forensic Analyst (GIAC / SANS FOR508)

Corso di preparazione completo e autosufficiente per la certificazione **GIAC Certified Forensic Analyst (GCFA)**, allineato al syllabus ufficiale **SANS FOR508: Advanced Incident Response, Threat Hunting, and Digital Forensics**.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Codice Esame** | GCFA (GIAC Certified Forensic Analyst) |
| **Ente Certificatore** | GIAC (Global Information Assurance Certification) |
| **Corso di Riferimento** | SANS FOR508 — Advanced Incident Response, Threat Hunting & Digital Forensics |
| **Durata** | 3 ore (180 minuti) |
| **Numero di Domande** | 82 domande (Multiple Choice + CyberLive practical questions su VM live) |
| **Formato** | Open-book / Open-notes (consentito materiale cartaceo e indici personalizzati) |
| **Passing Score** | 71% |
| **Prerequisiti** | Nessun prerequisito formale; consigliata esperienza in DFIR Windows, NTFS e networking |
| **Validità / Rinnovo** | 4 anni (rinnovo tramite 36 CPE o re-exam) |

---

## Domini Ufficiali e Materiale di Studio (`docs/`)

| # | Dominio GCFA / FOR508 | Peso Indicativo | Documento |
| :-: | :--- | :-: | :--- |
| 1 | Enterprise Threat Hunting & Incident Response | ~20% | [01_enterprise_threat_hunting_ir.md](./docs/01_enterprise_threat_hunting_ir.md) |
| 2 | Advanced Memory Forensics con Volatility 3 | ~20% | [02_advanced_memory_forensics.md](./docs/02_advanced_memory_forensics.md) |
| 3 | Super Timeline Analysis & NTFS Deep Dive | ~25% | [03_super_timeline_ntfs_deep_dive.md](./docs/03_super_timeline_ntfs_deep_dive.md) |
| 4 | Lateral Movement, Credential Theft & Persistence Forensics | ~20% | [04_lateral_movement_credentials_persistence.md](./docs/04_lateral_movement_credentials_persistence.md) |
| 5 | Anti-Forensics Detection & Ransomware/APT Case Study | ~15% | [05_antiforensics_ransomware_apt_case_study.md](./docs/05_antiforensics_ransomware_apt_case_study.md) |

---

## Laboratori Pratici (`labs/`)

1. **[Lab 01 — Triage Enterprise & Scoping con KAPE e Velociraptor](./labs/lab01_enterprise_triage_hunting/README.md)**  
   Raccolta selettiva di artefatti, strutturazione del triage su scala e correlazione di indicatori di movimento laterale.
2. **[Lab 02 — Analisi Forense della Memoria con Volatility 3](./labs/lab02_memory_forensics_volatility3/README.md)**  
   Workflow operativo per identificare processi anomali, iniezioni in memoria, connessioni di rete e artefatti nascosti.
3. **[Lab 03 — Super Timeline & Rilevazione Anti-Forensics su NTFS](./labs/lab03_super_timeline_ntfs_antiforensics/README.md)**  
   Generazione di una Super Timeline con Plaso/log2timeline, confronto `$STANDARD_INFORMATION` vs `$FILE_NAME` per timestomping e verifica cancellazione log/shadow copies.

---

## Simulazione d'Esame e Study Guide PDF

- **Mock Exam Completo (20 domande + soluzioni ragionate)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Stampabile (Open-Book Ready)**: [GIAC_GCFA_Study_Guide.pdf](./GIAC_GCFA_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Focus | Obiettivo |
| :---: | :--- | :--- |
| **1** | Dominio 1 (Threat Hunting & IR) | Padroneggiare metodologia di scoping, KAPE, Velociraptor e mappatura tattica ad alto livello. |
| **2** | Dominio 2 (Memory Forensics) | Esercitarsi con i plugin core di Volatility 3 e riconoscere anomalie di processo e memoria. |
| **3** | Dominio 3 (Timeline & NTFS) | Dominare Plaso/log2timeline, struttura `$MFT`, `$UsnJrnl`, `$LogFile` e `$I30`. |
| **4** | Dominio 4 (Lateral Movement & Credenziali) | Correlare eventi di autenticazione/RDP, movimenti remoti e anomalie Kerberos/AD. |
| **5** | Dominio 5 (Anti-Forensics & Case Study) | Rilevare log clearing, timestomping e cancellazione shadow copies; ricostruire la kill chain. |
| **6** | Laboratori, Indexing & Mock Exam | Costruire l'indice cartaceo personalizzato per l'open-book e completare il Mock Exam cronometrato. |

### Strategia d'Esame GIAC (Open-Book & CyberLive)
- **Indice alfabetico essenziale**: prepara un indice cartaceo con keyword tecniche (artefatti, nomi plugin, attributi NTFS, macro-categorie di log) e numero di pagina.
- **Gestione del tempo**: dedica ~1,5 minuti alle domande a scelta multipla per lasciare almeno 45–60 minuti alle domande pratiche **CyberLive**.
- **Verify, don't guess**: nelle domande CyberLive usa sempre i comandi CLI sugli artefatti forniti nella VM anziché affidarti alla memoria.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1: Enterprise Threat Hunting & Incident Response | [MD](./docs/01_enterprise_threat_hunting_ir.md) | [Dispensa PDF](./lezioni/01_enterprise_threat_hunting_ir/dispensa_01_enterprise_threat_hunting_ir.pdf) | [Slide PDF](./lezioni/01_enterprise_threat_hunting_ir/slide_01_enterprise_threat_hunting_ir.pdf) |
| **02** | Dominio 2: Advanced Memory Forensics con Volatility 3 | [MD](./docs/02_advanced_memory_forensics.md) | [Dispensa PDF](./lezioni/02_advanced_memory_forensics/dispensa_02_advanced_memory_forensics.pdf) | [Slide PDF](./lezioni/02_advanced_memory_forensics/slide_02_advanced_memory_forensics.pdf) |
| **03** | Dominio 3: Super Timeline Analysis & NTFS Deep Dive | [MD](./docs/03_super_timeline_ntfs_deep_dive.md) | [Dispensa PDF](./lezioni/03_super_timeline_ntfs_deep_dive/dispensa_03_super_timeline_ntfs_deep_dive.pdf) | [Slide PDF](./lezioni/03_super_timeline_ntfs_deep_dive/slide_03_super_timeline_ntfs_deep_dive.pdf) |
| **04** | Dominio 4: Lateral Movement, Credential Theft & Persistence Forensics | [MD](./docs/04_lateral_movement_credentials_persistence.md) | [Dispensa PDF](./lezioni/04_lateral_movement_credentials_persistence/dispensa_04_lateral_movement_credentials_persistence.pdf) | [Slide PDF](./lezioni/04_lateral_movement_credentials_persistence/slide_04_lateral_movement_credentials_persistence.pdf) |
| **05** | Dominio 5: Anti-Forensics Detection & Ransomware/APT Case Study | [MD](./docs/05_antiforensics_ransomware_apt_case_study.md) | [Dispensa PDF](./lezioni/05_antiforensics_ransomware_apt_case_study/dispensa_05_antiforensics_ransomware_apt_case_study.pdf) | [Slide PDF](./lezioni/05_antiforensics_ransomware_apt_case_study/slide_05_antiforensics_ransomware_apt_case_study.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
