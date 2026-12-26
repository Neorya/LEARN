# OpenText EnCE — EnCase Certified Examiner

Corso completo, autosufficiente e orientato all'esame per la certificazione **OpenText EnCE (EnCase Certified Examiner)**, strutturato per coprire sia la **Fase I (Esame Scritto)** sia la **Fase II (Esame Pratico con EnCase Forensic)**.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio Ufficiale OpenText EnCE |
|---|---|
| **Certificazione** | EnCase Certified Examiner (EnCE) |
| **Ente Certificatore** | OpenText (ex Guidance Software) |
| **Struttura Esame** | **2 Fasi obbligatorie**: Fase I (Written Exam) + Fase II (Practical Exam) |
| **Fase I — Formato** | 180 domande (Multiple Choice, True/False, scenari tecnici) |
| **Fase I — Durata** | 120 minuti (2 ore), proctored online o test center |
| **Fase I — Passing Score** | **80%** (144/180 risposte corrette) |
| **Fase II — Formato** | Analisi forense completa di un set di Evidence Files (`.E01`/`.Ex01`/`.L01`) con EnCase Forensic + redazione di un **Forensic Examination Report** formale rispondendo a quesiti investigativi |
| **Fase II — Durata** | **60 giorni** dalla ricezione del pacchetto pratico (deve essere avviata entro 1 anno dal superamento della Fase I) |
| **Fase II — Passing Score** | **85%** (valutazione da parte di esaminatori certificati OpenText su accuratezza tecnica, metodologia, catena di custodia e qualità del report) |
| **Prerequisiti** | Almeno **64 ore** di formazione ufficiale OpenText Digital Forensics (es. *DF120* + *DF210*) **oppure** almeno **12 mesi** di esperienza lavorativa documentata in Digital Forensics |
| **Validità e Rinnovo** | **3 anni**; rinnovo tramite 32 CPE (Continuing Professional Education) nel triennio e pagamento renewal fee |
| **Lingua d'esame** | Inglese (in questo corso la terminologia ufficiale EnCase è mantenuta in inglese) |

---

## Struttura del Corso e Domini d'Esame

Il blueprint ufficiale EnCE copre cinque macro-aree fondamentali che si riflettono sia nei quesiti teorici della Fase I sia nelle attività di laboratorio e reporting della Fase II.

| # | Modulo / Dominio | Peso Indicativo | Documento |
|---:|---|:---:|---|
| 1 | Architettura EnCase, Evidence Files (`E01`/`Ex01`/`L01`/`Lx01`) & Acquisizione | 20% | [01_architettura_evidence_files_acquisizione.md](./docs/01_architettura_evidence_files_acquisizione.md) |
| 2 | Case Management, Evidence Processing & Indexing | 20% | [02_case_management_evidence_processing_indexing.md](./docs/02_case_management_evidence_processing_indexing.md) |
| 3 | File Systems & Low-Level Forensics in EnCase | 25% | [03_file_systems_low_level_forensics.md](./docs/03_file_systems_low_level_forensics.md) |
| 4 | Windows Artifacts, Registry, Email & Internet Artifacts con EnCase | 20% | [04_windows_artifacts_registry_email_internet.md](./docs/04_windows_artifacts_registry_email_internet.md) |
| 5 | Bookmarking, Reporting & Preparazione Fase I e Fase II Pratica EnCE | 15% | [05_bookmarking_reporting_fase1_fase2.md](./docs/05_bookmarking_reporting_fase1_fase2.md) |

---

## Laboratori Pratici

I tre laboratori sono eseguibili su Linux in `/tmp/` tramite tool forensi open-source compatibili con gli standard EnCase (`libewf` / `ewf-tools`, `sleuthkit`, `sqlite3`, `python3`) per replicare i flussi di lavoro EnCase in assenza di licenza commerciale dongle/software.

1. **[Lab 01 — Acquisizione Evidence File E01, Hashing e Verifica Integrità](./labs/lab01_acquisizione_e01_verifica_hash/README.md)**
   Creazione di un'immagine disco di test, acquisizione in formato `.E01` con metadati di caso, verifica CRC/MD5/SHA-1 e simulazione di corruzione di un chunk.
2. **[Lab 02 — Analisi File System NTFS/FAT, Signature Analysis, File Carving e GREP](./labs/lab02_analisi_fs_ntfs_carving_grep/README.md)**
   Ispezione a basso livello di partizioni e `$MFT`, rilevamento di file con estensione falsificata (file signature mismatch), carving da unallocated space e ricerche GREP mirate.
3. **[Lab 03 — Artefatti Windows, Registry/SQLite e Redazione del Report Fase II](./labs/lab03_artefatti_windows_registry_report_fase2/README.md)**
   Estrazione di artefatti stile EnCase (cronologia browser SQLite, artefatti `.lnk`/`$I`, timeline eventi) e compilazione di un Forensic Report conforme alla rubrica di valutazione Fase II EnCE.

---

## Preparazione all'Esame e Materiale Stampabile

- **Simulazione d'Esame (20 Domande + Scenari Fase II)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Stampabile**: [OPENTEXT_ENCE_Study_Guide.pdf](./OPENTEXT_ENCE_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Obiettivo Principale | Attività Chiave |
|---|---|---|
| **Settimana 1** | Acquisizione & Evidence Files | Studiare Modulo 01, completare Lab 01, memorizzare differenze `E01`/`Ex01`/`L01`/`Lx01`, blocco CRC ogni 64 settori, write blockers Tableau. |
| **Settimana 2** | Processing, Hash & Search | Studiare Modulo 02, padroneggiare EnCase Evidence Processor (EEP), NSRL/Project VIC, Signature Analysis (`Alias`/`Bad`/`Unknown`), sintassi GREP EnCase. |
| **Settimana 3** | File Systems & Low-Level | Studiare Modulo 03, completare Lab 02, esercitarsi su MBR/GPT, FAT16/32 (SFN/LFN), NTFS (`$MFT`, attributi `$STANDARD_INFORMATION` vs `$FILE_NAME`, resident/non-resident, data runs), ext4/APFS, RAID. |
| **Settimana 4** | Windows, Email & EnScripts | Studiare Modulo 04, memorizzare percorsi Registry (SAM, SYSTEM, SOFTWARE, NTUSER.DAT, UsrClass.dat), `$I`/`$R` Recycle Bin, LNK, EVTX, PST/OST, SQLite browser, Conditions/Filters. |
| **Settimana 5** | Bookmarking, Reporting & Mock | Studiare Modulo 05, completare Lab 03, eseguire il Mock Exam cronometrato (obiettivo >= 85%). |
| **Settimana 6** | Ripasso Finale & Strategia | Ripassare lo Study Guide PDF, rivedere tutte le **Trappole d'esame**, verificare i prerequisiti amministrativi OpenText e pianificare Fase I. |

### Strategia d'Esame

- **Fase I (Written — 180 domande / 120 minuti)**: hai **40 secondi medi per domanda**. Rispondi subito alle domande dirette (formati, offset, percorsi Registry, operatori GREP), marca (*flag*) i calcoli esadecimali o little-endian per il secondo passaggio. Non lasciare risposte in bianco.
- **Fase II (Practical — 60 giorni)**: leggi l'intera consegna prima di lanciare l'Evidence Processor; configura correttamente **Time Zone** del sistema target (es. da `SYSTEM\ControlSet001\Control\TimeZoneInformation`) prima di generare bookmark e timeline; verifica sempre l'acquisizione (**Verification Hash**) e includi hash MD5/SHA-1, percorso completo, date UTC/locali e screenshot/bookmark chiari nel report finale.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 01 — Architettura EnCase, Evidence Files (`E01`/`Ex01`/`L01`/`Lx01`) & Acquisizione | [MD](./docs/01_architettura_evidence_files_acquisizione.md) | [Dispensa PDF](./lezioni/01_architettura_evidence_files_acquisizione/dispensa_01_architettura_evidence_files_acquisizione.pdf) | [Slide PDF](./lezioni/01_architettura_evidence_files_acquisizione/slide_01_architettura_evidence_files_acquisizione.pdf) |
| **02** | Modulo 02 — Case Management, Evidence Processing & Indexing | [MD](./docs/02_case_management_evidence_processing_indexing.md) | [Dispensa PDF](./lezioni/02_case_management_evidence_processing_indexing/dispensa_02_case_management_evidence_processing_indexing.pdf) | [Slide PDF](./lezioni/02_case_management_evidence_processing_indexing/slide_02_case_management_evidence_processing_indexing.pdf) |
| **03** | Modulo 03 — File Systems & Low-Level Forensics in EnCase | [MD](./docs/03_file_systems_low_level_forensics.md) | [Dispensa PDF](./lezioni/03_file_systems_low_level_forensics/dispensa_03_file_systems_low_level_forensics.pdf) | [Slide PDF](./lezioni/03_file_systems_low_level_forensics/slide_03_file_systems_low_level_forensics.pdf) |
| **04** | Modulo 04 — Windows Artifacts, Registry, Email & Internet Artifacts con EnCase | [MD](./docs/04_windows_artifacts_registry_email_internet.md) | [Dispensa PDF](./lezioni/04_windows_artifacts_registry_email_internet/dispensa_04_windows_artifacts_registry_email_internet.pdf) | [Slide PDF](./lezioni/04_windows_artifacts_registry_email_internet/slide_04_windows_artifacts_registry_email_internet.pdf) |
| **05** | Modulo 05 — Bookmarking, Reporting & Preparazione Fase I e Fase II Pratica EnCE | [MD](./docs/05_bookmarking_reporting_fase1_fase2.md) | [Dispensa PDF](./lezioni/05_bookmarking_reporting_fase1_fase2/dispensa_05_bookmarking_reporting_fase1_fase2.pdf) | [Slide PDF](./lezioni/05_bookmarking_reporting_fase1_fase2/slide_05_bookmarking_reporting_fase1_fase2.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
