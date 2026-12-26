# CHFI v11 — Computer Hacking Forensic Investigator (EC-Council)

Corso completo e autosufficiente di preparazione alla certificazione **EC-Council Computer Hacking Forensic Investigator (CHFI v11)**, progettato per coprire integralmente il blueprint ufficiale dell'esame **312-49** con riferimento a procedure forensi standard, artefatti di sistema, acquisizione bit-stream, analisi di rete/memoria/malware e reportistica peritale.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Certificazione** | Computer Hacking Forensic Investigator (CHFI v11) |
| **Codice Esame** | `312-49` (ECC EXAM) |
| **Ente Certificatore** | EC-Council |
| **Numero di Domande** | 150 domande (Multiple Choice) |
| **Durata** | 4 ore (240 minuti) |
| **Passing Score** | 60% – 85% (variabile per form d'esame; target consigliato: $\ge 80\%$) |
| **Formato** | Proctored online (ECC Exam Portal) o Pearson VUE |
| **Prerequisiti** | Corso ufficiale EC-Council oppure almeno 2 anni di esperienza documentata in Information Security / Digital Forensics |
| **Validità & Rinnovo** | 3 anni (mantenimento tramite 120 ECE credits nel triennio) |

---

## Mappa dei Domini e Moduli Didattici

Il blueprint CHFI v11 (16 moduli ufficiali EC-Council) è consolidato in **6 macro-domini operativi** con peso d'esame indicativo:

| # | Macro-Dominio | Peso % | Modulo di Studio |
| :-: | :--- | :-: | :--- |
| 1 | Processo Forense, Chain of Custody, RFC 3227 & Acquisizione Bit-Stream | 18% | [01_processo_forense_chain_of_custody_acquisizione.md](./docs/01_processo_forense_chain_of_custody_acquisizione.md) |
| 2 | File System Forensics (MBR/GPT, NTFS, FAT32, ext4, APFS, Carving & ADS) | 18% | [02_file_system_forensics.md](./docs/02_file_system_forensics.md) |
| 3 | Operating System Forensics (Windows, Linux & macOS) | 20% | [03_windows_linux_macos_forensics.md](./docs/03_windows_linux_macos_forensics.md) |
| 4 | Network, Log & Email Forensics (PCAP, NetFlow, SMTP/SPF/DKIM/DMARC, Web) | 16% | [04_network_log_email_forensics.md](./docs/04_network_log_email_forensics.md) |
| 5 | Malware, Memory & Database Forensics (Volatility 3, Static/Dynamic, SQLite/MSSQL) | 14% | [05_malware_memory_database_forensics.md](./docs/05_malware_memory_database_forensics.md) |
| 6 | Mobile, Cloud, Dark Web & Reportistica Peritale | 14% | [06_mobile_cloud_darkweb_reportistica.md](./docs/06_mobile_cloud_darkweb_reportistica.md) |

---

## Laboratori Pratici (`labs/`)

Tre esercitazioni riproducibili in ambiente Linux (`/tmp/...`) per fissare comandi CLI, strutture binarie e procedure di triage forense:

1. **[Lab 01 — Acquisizione Bit-Stream, Hashing SHA-256 & Data Carving](./labs/lab01_acquisizione_hashing_carving/README.md)**
   Creazione di un'immagine disco di test, acquisizione con `dd`/`dc3dd`, verifica integrità SHA-256, analisi tabella partizioni e data carving tramite magic bytes.
2. **[Lab 02 — Analisi Artefatti OS, Timeline & Log Linux/Windows](./labs/lab02_analisi_artefatti_os_e_log/README.md)**
   Correlazione di log di autenticazione, `journalctl`, timeline MACB, ricerca di file nascosti/anomali e triage di artefatti di persistenza.
3. **[Lab 03 — Triage di Rete (PCAP), Header Email (SPF/DKIM/DMARC) & Analisi SQLite](./labs/lab03_network_memory_email_triage/README.md)**
   Analisi di traffico catturato con `tshark`, verifica forense di header SMTP/MIME e ispezione di database SQLite (inclusi WAL e record residui).

---

## Preparazione all'Esame & Risorse

- **Simulazione d'Esame (20 domande ad alta difficoltà con spiegazioni)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Stampabile (PDF)**: [CHFI_EC_COUNCIL_Study_Guide.pdf](./CHFI_EC_COUNCIL_Study_Guide.pdf)
- **Sorgente LaTeX dello Study Guide**: [src_pdf/study_guide.tex](./src_pdf/study_guide.tex)

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Obiettivo | Attività Principali |
| :---: | :--- | :--- |
| **1** | Fondamenti & Acquisizione | Studio Modulo 01, memorizzazione RFC 3227, Chain of Custody, formati E01/AFF4/RAW, Lab 01. |
| **2** | File System Forensics | Studio Modulo 02: MBR/GPT, NTFS (`$MFT`, `$UsnJrnl`, `$LogFile`), ext4 inode, APFS, slack space, carving. |
| **3** | OS Forensics | Studio Modulo 03: Windows Registry hives, Prefetch, Shimcache, Amcache, LNK, EVTX, Linux/macOS artifacts, Lab 02. |
| **4** | Network, Log & Email | Studio Modulo 04: Wireshark/tshark, NetFlow, header SMTP, SPF/DKIM/DMARC, log web/SIEM, Lab 03. |
| **5** | Malware, Memory & DB | Studio Modulo 05: Volatility 3, analisi statica/dinamica sicura, SQLite/MSSQL transaction logs. |
| **6** | Mobile, Cloud, Legal & Review | Studio Modulo 06, ripasso Study Guide PDF, esecuzione completa del Mock Exam (target $\ge 85\%$). |

### Strategia d'Esame (`312-49`)
1. **Gestione del tempo**: 150 domande in 240 minuti equivalgono a **1,6 minuti per domanda**. Segna le domande lunghe (log/header/hex) e torna su di esse al secondo passaggio.
2. **Parole chiave forensi**: presta attenzione a termini come *FIRST*, *MOST volatile*, *BEST preserves integrity*, *admissible in court*, *read-only*.
3. **Regola d'oro**: non lavorare **mai** sull'evidenza originale; documenta sempre ogni passaggio nella Chain of Custody; verifica gli hash prima e dopo ogni copia.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Processo Forense, Chain of Custody, RFC 3227 & Acquisizione Bit-Stream | [MD](./docs/01_processo_forense_chain_of_custody_acquisizione.md) | [Dispensa PDF](./lezioni/01_processo_forense_chain_of_custody_acquisizione/dispensa_01_processo_forense_chain_of_custody_acquisizione.pdf) | [Slide PDF](./lezioni/01_processo_forense_chain_of_custody_acquisizione/slide_01_processo_forense_chain_of_custody_acquisizione.pdf) |
| **02** | 02 — File System Forensics (MBR/GPT, NTFS, FAT32, ext4, APFS, Carving & ADS) | [MD](./docs/02_file_system_forensics.md) | [Dispensa PDF](./lezioni/02_file_system_forensics/dispensa_02_file_system_forensics.pdf) | [Slide PDF](./lezioni/02_file_system_forensics/slide_02_file_system_forensics.pdf) |
| **03** | 03 — Windows, Linux & macOS Forensics | [MD](./docs/03_windows_linux_macos_forensics.md) | [Dispensa PDF](./lezioni/03_windows_linux_macos_forensics/dispensa_03_windows_linux_macos_forensics.pdf) | [Slide PDF](./lezioni/03_windows_linux_macos_forensics/slide_03_windows_linux_macos_forensics.pdf) |
| **04** | 04 — Network, Log & Email Forensics | [MD](./docs/04_network_log_email_forensics.md) | [Dispensa PDF](./lezioni/04_network_log_email_forensics/dispensa_04_network_log_email_forensics.pdf) | [Slide PDF](./lezioni/04_network_log_email_forensics/slide_04_network_log_email_forensics.pdf) |
| **05** | 05 — Malware, Memory & Database Forensics | [MD](./docs/05_malware_memory_database_forensics.md) | [Dispensa PDF](./lezioni/05_malware_memory_database_forensics/dispensa_05_malware_memory_database_forensics.pdf) | [Slide PDF](./lezioni/05_malware_memory_database_forensics/slide_05_malware_memory_database_forensics.pdf) |
| **06** | 06 — Mobile, Cloud, Dark Web & Reportistica Peritale | [MD](./docs/06_mobile_cloud_darkweb_reportistica.md) | [Dispensa PDF](./lezioni/06_mobile_cloud_darkweb_reportistica/dispensa_06_mobile_cloud_darkweb_reportistica.pdf) | [Slide PDF](./lezioni/06_mobile_cloud_darkweb_reportistica/slide_06_mobile_cloud_darkweb_reportistica.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
