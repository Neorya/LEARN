# Conformità ETSI EN 303 645 & EU Cyber Resilience Act — CRA (TÜV SÜD / UL)

Percorso completo e autosufficiente di preparazione alla conformità, all'audit e alla certificazione di prodotto IoT in ambito europeo secondo **ETSI EN 303 645 (v2.1.1)**, **ETSI TS 103 701**, **EU Cyber Resilience Act (Regolamento UE 2024/2847 — CRA)** e **RED Delegated Act (EN 18031-1/2/3)**, allineato ai programmi di valutazione e certificazione **TÜV SÜD (Cyber Security Certified — CSC)**, **UL Solutions (IoT Security Rating / EN 303 645 Verification)** e laboratori accreditati **ISO/IEC 17025**.

---

## Scheda Ufficiale di Certificazione / Percorso d'Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Percorso / Codice** | ETSI EN 303 645 & EU CRA Product Compliance Specialist / Lead Auditor (TÜV SÜD CSC / UL IoT Security) |
| **Enti di Riferimento** | TÜV SÜD (Notified Body / Certification Body), UL Solutions, Laboratori accreditati **ISO/IEC 17025** & **ISO/IEC 17065** |
| **Normative Core** | ETSI EN 303 645 v2.1.1, ETSI TS 103 701 v1.1.1, Regolamento (UE) 2024/2847 (CRA), RED 2014/53/EU (Art. 3(3)(d)/(e)/(f)) & EN 18031-1/2/3 |
| **Durata Esame** | 120 minuti (esame teorico-pratico di conformità e audit) |
| **Formato e Domande** | 60 domande (scelta multipla + scenari di audit, classificazione CRA, valutazione ICS/IXIT e PBQ su SBOM/fascicolo tecnico) |
| **Passing Score** | 75% (45/60) |
| **Prerequisiti Consigliati** | Conoscenza di base di sistemi embedded/IoT, crittografia applicata (TLS, PKI, Secure Boot), ciclo di vita SDLC e marcatura CE |
| **Validità & Mantenimento** | 3 anni (mantenimento tramite surveillance audit annuale di prodotto o aggiornamento normativo CRA/EN 18031) |

---

## Domini Ufficiali e Materiale di Studio (`docs/`)

| # | Dominio | Peso % | Modulo di Studio |
| :---: | :--- | :---: | :--- |
| **1** | **ETSI EN 303 645 (Provisions 5.1–5.13) & ETSI TS 103 701** | **25%** | [`docs/01_ETSI_EN_303_645_Disposizioni_e_TS_103_701.md`](./docs/01_ETSI_EN_303_645_Disposizioni_e_TS_103_701.md) |
| **2** | **EU Cyber Resilience Act (CRA — Reg. UE 2024/2847): Ambito, Classi e Allegato I** | **25%** | [`docs/02_EU_Cyber_Resilience_Act_CRA_2024_2847.md`](./docs/02_EU_Cyber_Resilience_Act_CRA_2024_2847.md) |
| **3** | **Gestione Vulnerabilità, SBOM & Obblighi di Notifica ENISA/CSIRT** | **20%** | [`docs/03_Gestione_Vulnerabilita_SBOM_e_Notifiche_ENISA.md`](./docs/03_Gestione_Vulnerabilita_SBOM_e_Notifiche_ENISA.md) |
| **4** | **Mappatura Cross-Standard: RED (EN 18031-1/2/3), IEC 62443-4-1/4-2 & ISO/SAE 21434** | **15%** | [`docs/04_Mappatura_RED_EN_18031_IEC_62443_ISO_21434.md`](./docs/04_Mappatura_RED_EN_18031_IEC_62443_ISO_21434.md) |
| **5** | **Preparazione Audit TÜV SÜD / UL: Fascicolo Tecnico, Threat Modeling e EU DoC** | **15%** | [`docs/05_Audit_TUV_SUD_UL_Fascicolo_Tecnico_e_DoC.md`](./docs/05_Audit_TUV_SUD_UL_Fascicolo_Tecnico_e_DoC.md) |

---

## Laboratori Pratici (`labs/`)

Tutti i laboratori sono riproducibili localmente in `/tmp/...` su Linux con strumenti standard (`openssl`, `jq`, `python3`, `sha256sum`, `gpg`) e simulano artefatti reali richiesti da laboratori ISO/IEC 17025 e auditor TÜV SÜD / UL.

1. **[Lab 01 — Audit di Conformità ETSI EN 303 645 & ETSI TS 103 701 (ICS/IXIT e Verifica DUT)](./labs/lab01_etsi_303_645_compliance_audit/README.md)**
   - Compilazione di ICS/IXIT, verifica automatica di credenziali uniche per dispositivo, validazione configurazione TLS, firma firmware e controllo superficie di attacco.
2. **[Lab 02 — Generazione SBOM CycloneDX, Analisi CVE e Workflow Notifica CSIRT/ENISA (24h/72h/14gg)](./labs/lab02_cra_sbom_cyclonedx_csirt_workflow/README.md)**
   - Creazione di una SBOM CycloneDX 1.5 conforme al CRA, gestione `security.txt` (RFC 9116), correlazione CVE/VEX e preparazione dei payload JSON di notifica ENISA/CSIRT.
3. **[Lab 03 — Costruzione Fascicolo Tecnico CRA (Allegato VII), TARA/STRIDE e Dichiarazione di Conformità UE](./labs/lab03_technical_file_tara_and_eu_doc/README.md)**
   - Assemblaggio della struttura del Technical File, matrice STRIDE/TARA per un gateway IoT, raccolta evidenze di test hardware/firmware e validazione della EU Declaration of Conformity (Allegato V).

---

## Simulazione d'Esame e Study Guide PDF

- **Mock Exam Completo (20 domande/scenari con soluzioni commentate)**: [`exam_prep/MOCK_EXAM_CON_SOLUZIONI.md`](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Stampabile (PDF)**: [`ETSI_EN_303_645_CRA_Study_Guide.pdf`](./ETSI_EN_303_645_CRA_Study_Guide.pdf) (sorgente LaTeX in [`src_pdf/study_guide.tex`](./src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (5 Settimane)

| Settimana | Focus Principale | Attività Pratiche |
| :---: | :--- | :--- |
| **Settimana 1** | Dominio 1: ETSI EN 303 645 (Provisions 5.1–5.13) e metodologia ETSI TS 103 701 | Studio `01_...md` + **Lab 01** (ICS/IXIT e test DUT) |
| **Settimana 2** | Dominio 2: Regolamento CRA (UE 2024/2847), classificazione prodotti e Allegato I | Studio `02_...md` + esercizi di classificazione Default vs Class I/II vs Critical |
| **Settimana 3** | Dominio 3: CVD, SBOM (CycloneDX/SPDX), SLA notifiche ENISA/CSIRT e supporto 5 anni | Studio `03_...md` + **Lab 02** (SBOM + VEX + notifiche 24h/72h/14gg) |
| **Settimana 4** | Dominio 4 & 5: Cross-mapping RED/EN 18031, IEC 62443, ISO/SAE 21434 e Audit TÜV SÜD/UL | Studio `04_...md` e `05_...md` + **Lab 03** (Fascicolo Tecnico + TARA + EU DoC) |
| **Settimana 5** | Consolidamento, ripasso trappole d'esame e simulazione cronometrata | Ripasso [`ETSI_EN_303_645_CRA_Study_Guide.pdf`](./ETSI_EN_303_645_CRA_Study_Guide.pdf) + **Mock Exam** (target >= 85%) |

### Strategia d'Esame
1. **Distingui sempre "Mandatory" vs "Recommended"** in ETSI EN 303 645: solo alcune sotto-disposizioni sono *Mandatory* (es. 5.1-1, 5.2-1, 5.3-13 per aggiornamenti se supportati), molte altre sono *Conditional* o *Recommended*.
2. **Memorizza le date chiave del CRA (Reg. UE 2024/2847)**: entrata in vigore **10 dicembre 2024**, obblighi di notifica vulnerabilità attivamente sfruttate dal **11 settembre 2026** (21 mesi), piena applicazione dal **11 dicembre 2027** (36 mesi).
3. **Non confondere RED Delegated Act (EN 18031) con CRA**: RED DA è obbligatorio dal **1° agosto 2025** per i dispositivi radio connessi, mentre il CRA copre *tutti* i prodotti con elementi digitali (anche cablati e software standalone) e sostituirà/assorbirà i requisiti cyber di RED DA a regime.
4. **Controlla sempre il ruolo economico** nelle domande CRA: *Manufacturer* (fabbricante), *Importer* (importatore), *Distributor* (distributore), *Open-Source Software Steward*.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1: ETSI EN 303 645 — Le 13 Disposizioni & ETSI TS 103 701 | [MD](./docs/01_ETSI_EN_303_645_Disposizioni_e_TS_103_701.md) | [Dispensa PDF](./lezioni/01_ETSI_EN_303_645_Disposizioni_e_TS_103_701/dispensa_01_ETSI_EN_303_645_Disposizioni_e_TS_103_701.pdf) | [Slide PDF](./lezioni/01_ETSI_EN_303_645_Disposizioni_e_TS_103_701/slide_01_ETSI_EN_303_645_Disposizioni_e_TS_103_701.pdf) |
| **02** | Dominio 2: EU Cyber Resilience Act (CRA — Regolamento UE 2024/2847) | [MD](./docs/02_EU_Cyber_Resilience_Act_CRA_2024_2847.md) | [Dispensa PDF](./lezioni/02_EU_Cyber_Resilience_Act_CRA_2024_2847/dispensa_02_EU_Cyber_Resilience_Act_CRA_2024_2847.pdf) | [Slide PDF](./lezioni/02_EU_Cyber_Resilience_Act_CRA_2024_2847/slide_02_EU_Cyber_Resilience_Act_CRA_2024_2847.pdf) |
| **03** | Dominio 3: Gestione Vulnerabilità, SBOM & Obblighi di Notifica ENISA/CSIRT | [MD](./docs/03_Gestione_Vulnerabilita_SBOM_e_Notifiche_ENISA.md) | [Dispensa PDF](./lezioni/03_Gestione_Vulnerabilita_SBOM_e_Notifiche_ENISA/dispensa_03_Gestione_Vulnerabilita_SBOM_e_Notifiche_ENISA.pdf) | [Slide PDF](./lezioni/03_Gestione_Vulnerabilita_SBOM_e_Notifiche_ENISA/slide_03_Gestione_Vulnerabilita_SBOM_e_Notifiche_ENISA.pdf) |
| **04** | Dominio 4: Mappatura con RED Delegated Act (EN 18031-1/2/3), IEC 62443-4-1/4-2 e ISO/SAE 21434 | [MD](./docs/04_Mappatura_RED_EN_18031_IEC_62443_ISO_21434.md) | [Dispensa PDF](./lezioni/04_Mappatura_RED_EN_18031_IEC_62443_ISO_21434/dispensa_04_Mappatura_RED_EN_18031_IEC_62443_ISO_21434.pdf) | [Slide PDF](./lezioni/04_Mappatura_RED_EN_18031_IEC_62443_ISO_21434/slide_04_Mappatura_RED_EN_18031_IEC_62443_ISO_21434.pdf) |
| **05** | Dominio 5: Preparazione Audit TÜV SÜD / UL — Fascicolo Tecnico, Threat Modeling e EU DoC | [MD](./docs/05_Audit_TUV_SUD_UL_Fascicolo_Tecnico_e_DoC.md) | [Dispensa PDF](./lezioni/05_Audit_TUV_SUD_UL_Fascicolo_Tecnico_e_DoC/dispensa_05_Audit_TUV_SUD_UL_Fascicolo_Tecnico_e_DoC.pdf) | [Slide PDF](./lezioni/05_Audit_TUV_SUD_UL_Fascicolo_Tecnico_e_DoC/slide_05_Audit_TUV_SUD_UL_Fascicolo_Tecnico_e_DoC.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
