# ISFCE CCE — Certified Computer Examiner

> Percorso di preparazione completo, autosufficiente e orientato alla pratica forense per conseguire la certificazione **Certified Computer Examiner (CCE)** rilasciata dalla **International Society of Forensic Computer Examiners (ISFCE)**.

---

## 1. Scheda Ufficiale dell'Esame

| Parametro | Dettaglio Ufficiale ISFCE CCE |
| :--- | :--- |
| **Certificazione** | Certified Computer Examiner (CCE) |
| **Ente Certificatore** | ISFCE — International Society of Forensic Computer Examiners |
| **Struttura d'Esame** | **2 Fasi obbligatorie**: 1) Online Written Examination + 2) **3 Practical Test Media** (analisi forense su immagini disco reali con consegna di 3 Forensic Reports completi) |
| **Esame Scritto (Online)** | ~75–100 domande a risposta multipla/scenario, open-book/proctored secondo policy ISFCE, durata ~2 ore |
| **Esami Pratici (3 Media)** | 3 immagini forensi reali (tipicamente Media 1, Media 2, Media 3) da esaminare in autonomia entro le finestre temporali assegnate (tipicamente 30–60 giorni per media), valutate da revisori CCE indipendenti (*Independent Peer Review*) |
| **Passing Score** | **80%** minimo su esame scritto **E** superamento rigoroso di tutti e 3 i test pratici (nessun errore metodologico critico o omissione di evidenze chiave) |
| **Prerequisiti** | Almeno 18 mesi di esperienza professionale verificabile in digital forensics **oppure** completamento di un corso di formazione forense approvato da ISFCE (es. CCE Bootcamp) + adesione al *CCE Code of Ethics and Professional Responsibility* |
| **Validità e Rinnovo** | **2 anni** (rinnovo tramite 40 ore CPE — Continuing Professional Education — e quota biennale, oppure re-examination) |
| **Tool Consentiti** | Vendor-neutral (FTK Imager, EnCase, X-Ways Forensics, Autopsy/The Sleuth Kit, Magnet AXIOM, HxD, hexedit, exiftool, RegRipper, ecc. — richiesta **validazione e cross-verification**) |

---

## 2. Domini d'Esame e Materiale di Studio (`docs/`)

Il percorso copre integralmente il blueprint teorico e pratico richiesto da ISFCE, articolato in 5 moduli tecnici approfonditi:

| # | Modulo / Dominio | Peso Stimato (Scritto + Pratico) | Documento di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | **Standard ISFCE, Etica, Ammissibilità Legale & Metodologia Forense** | **15%** | [01_standard_isfce_etica_ammissibilita_metodologia.md](docs/01_standard_isfce_etica_ammissibilita_metodologia.md) |
| **2** | **Hardware, Media Acquisition & Verification** | **20%** | [02_hardware_media_acquisition_verification.md](docs/02_hardware_media_acquisition_verification.md) |
| **3** | **Low-Level Disk & File System Analysis (Hex, MBR/GPT, FAT, NTFS)** | **25%** | [03_low_level_disk_filesystem_analysis.md](docs/03_low_level_disk_filesystem_analysis.md) |
| **4** | **File Recovery, Carving, Artifacts & Decryption** | **25%** | [04_file_recovery_carving_artifacts_decryption.md](docs/04_file_recovery_carving_artifacts_decryption.md) |
| **5** | **Forensic Reporting & Practical Exam Workflow** | **15%** | [05_forensic_reporting_practical_exam_workflow.md](docs/05_forensic_reporting_practical_exam_workflow.md) |

> **Nota sulla componente pratica**: Sebbene il Reporting pesi ~15% nello scritto, nei **3 Practical Test Media** un report incompleto, non riproducibile o privo di hash verification comporta la **bocciatura immediata** anche se tutti gli artefatti tecnici sono stati individuati.

---

## 3. Laboratori Pratici (`labs/`)

Ogni laboratorio è progettato per essere eseguito in autonomia in ambiente Linux (`/tmp/cce_lab*`) con strumenti open-source standard di settore (`dd`, `dc3dd`, `ewfacquire`, `sleuthkit`, `xxd`, `scalpel`, `exiftool`, `python3`), riproducendo esattamente il rigore operativo richiesto nei 3 esami pratici CCE:

1. **[Lab 01 — Forensic Acquisition, Write-Blocking Simulation, Hashing & HPA/DCO Verification](labs/lab01_acquisition_hashing_verification/README.md)**
   - Acquisizione bitstream RAW ed E01, verifica crittografica MD5/SHA-256, creazione della Chain of Custody e audit log, gestione immagini compresse e verifica integrità post-copia.
2. **[Lab 02 — Low-Level Hex Analysis: MBR, FAT32 Cluster Chains & NTFS MFT Parsing](labs/lab02_low_level_hex_fat_ntfs/README.md)**
   - Decodifica manuale in esadecimale di Partition Table MBR, VBR FAT32, directory entry 8.3/LFN, file eliminati (`0xE5`), Slack Space e analisi strutturale MFT/Data Runs con The Sleuth Kit (`mmls`, `fsstat`, `fls`, `istat`, `icat`).
3. **[Lab 03 — File Carving, Metadata Extraction, Timeline & CCE Forensic Report](labs/lab03_carving_artifacts_reporting/README.md)**
   - Data carving manuale e automatizzato (magic bytes JPEG/PDF/ZIP/PNG), recupero da unallocated space, estrazione metadati EXIF/PDF, costruzione timeline MACB e redazione del Forensic Examination Report conforme a ISFCE.

---

## 4. Simulazione d'Esame e Study Guide PDF

- **Mock Exam Completo (20 domande/scenari ad alta difficoltà con soluzioni commentate)**:
  [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Stampabile (PDF LaTeX compilato)**:
  [ISFCE_CCE_Study_Guide.pdf](./ISFCE_CCE_Study_Guide.pdf) *(sorgente in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))*

---

## 5. Piano di Studio Consigliato (8 Settimane)

| Settimana | Obiettivo Principale | Attività Chiave |
| :---: | :--- | :--- |
| **Sett. 1** | Fondamenti Legali & Metodologia ISFCE | Studio Modulo 01: Daubert, Frye, FRE 702/901/1001, Chain of Custody, NIST CFTT, Codice Etico ISFCE. |
| **Sett. 2** | Acquisizione Forense & Hardware | Studio Modulo 02 + esecuzione **Lab 01**: Write Blockers, TRIM/SSD, HPA/DCO, `dc3dd`/`ewfacquire`, MD5 vs SHA-256. |
| **Sett. 3** | Hex Analysis, Partizionamento & FAT | Studio Modulo 03 (Parte 1): Little-Endian, MBR/GPT, VBR, FAT12/16/32, cluster chains, Slack Space. |
| **Sett. 4** | NTFS Internals & MFT Decoding | Studio Modulo 03 (Parte 2) + esecuzione **Lab 02**: MFT records 1024 byte, `$SI` vs `$FN`, Resident vs Non-Resident, Data Runs, ADS. |
| **Sett. 5** | File Recovery, Carving & Decryption | Studio Modulo 04 (Parte 1): Magic bytes, header/footer carving, file frammentati, steganografia, cifratura/archivi protetti. |
| **Sett. 6** | Windows Artifacts & Metadata | Studio Modulo 04 (Parte 2) + esecuzione **Lab 03**: Registry hives, LNK, Shellbags, Prefetch, Recycle Bin `$I/$R`, EXIF/Office/PDF. |
| **Sett. 7** | Reporting CCE & Simulazione Pratica | Studio Modulo 05 + Mock Exam completo (`MOCK_EXAM_CON_SOLUZIONI.md`) + stesura di un report CCE completo da zero. |
| **Sett. 8** | Revisione Finale & Checklist Pre-Esame | Ripasso sullo Study Guide PDF, verifica di tutti i magic bytes e offset hex critici, preparazione ambiente pulito per i 3 Practical Test Media. |

### Strategia d'Esame Vincente
1. **Non affidarti a un solo tool**: il CCE premia l'esaminatore che **verifica manualmente in Hex** ciò che il tool grafico (Autopsy, FTK, EnCase, X-Ways) mostra. Se un tool non parsa correttamente un'estensione rinominata o un Data Run, l'esame pratico fallisce.
2. **Documenta ogni singolo passo con timestamp UTC**: la regola d'oro ISFCE è la *repeatability* — un secondo esaminatore deve poter ottenere esattamente gli stessi hash e gli stessi risultati seguendo solo il tuo report.
3. **Controlla sempre estensioni alterate (Signature Mismatch), file nascosti in Slack Space/Unallocated, Alternate Data Streams (ADS) e metadati interni**: nei test pratici CCE le evidenze critiche sono quasi sempre nascoste su più livelli (file eliminati, archivi ZIP rinominati, immagini con commenti EXIF o testo in coda al footer `FF D9`).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Standard ISFCE, Etica, Ammissibilità Legale & Metodologia Forense | [MD](./docs/01_standard_isfce_etica_ammissibilita_metodologia.md) | [Dispensa PDF](./lezioni/01_standard_isfce_etica_ammissibilita_metodologia/dispensa_01_standard_isfce_etica_ammissibilita_metodologia.pdf) | [Slide PDF](./lezioni/01_standard_isfce_etica_ammissibilita_metodologia/slide_01_standard_isfce_etica_ammissibilita_metodologia.pdf) |
| **02** | 02 — Hardware, Media Acquisition & Verification | [MD](./docs/02_hardware_media_acquisition_verification.md) | [Dispensa PDF](./lezioni/02_hardware_media_acquisition_verification/dispensa_02_hardware_media_acquisition_verification.pdf) | [Slide PDF](./lezioni/02_hardware_media_acquisition_verification/slide_02_hardware_media_acquisition_verification.pdf) |
| **03** | 03 — Low-Level Disk & File System Analysis | [MD](./docs/03_low_level_disk_filesystem_analysis.md) | [Dispensa PDF](./lezioni/03_low_level_disk_filesystem_analysis/dispensa_03_low_level_disk_filesystem_analysis.pdf) | [Slide PDF](./lezioni/03_low_level_disk_filesystem_analysis/slide_03_low_level_disk_filesystem_analysis.pdf) |
| **04** | 04 — File Recovery, Carving, Artifacts & Decryption | [MD](./docs/04_file_recovery_carving_artifacts_decryption.md) | [Dispensa PDF](./lezioni/04_file_recovery_carving_artifacts_decryption/dispensa_04_file_recovery_carving_artifacts_decryption.pdf) | [Slide PDF](./lezioni/04_file_recovery_carving_artifacts_decryption/slide_04_file_recovery_carving_artifacts_decryption.pdf) |
| **05** | 05 — Forensic Reporting & Practical Exam Workflow | [MD](./docs/05_forensic_reporting_practical_exam_workflow.md) | [Dispensa PDF](./lezioni/05_forensic_reporting_practical_exam_workflow/dispensa_05_forensic_reporting_practical_exam_workflow.pdf) | [Slide PDF](./lezioni/05_forensic_reporting_practical_exam_workflow/slide_05_forensic_reporting_practical_exam_workflow.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
