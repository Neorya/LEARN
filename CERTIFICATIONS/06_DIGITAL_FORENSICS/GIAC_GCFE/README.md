# GCFE — GIAC Certified Forensic Examiner (SANS FOR500)

Corso completo, autosufficiente e orientato all'esame per la certificazione **GCFE (GIAC Certified Forensic Examiner)**, allineata al percorso **SANS FOR500: Windows Forensic Analysis**.

---

## Scheda Ufficiale Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Codice Esame** | **GCFE** (GIAC Certified Forensic Examiner) |
| **Ente Certificatore** | GIAC (Global Information Assurance Certification) / SANS Institute |
| **Corso di Riferimento** | SANS FOR500 — Windows Forensic Analysis |
| **Formato** | Proctored exam (Pearson VUE / ProctorU), **Open-Book** (solo materiale cartaceo / indice stampato, no dispositivi elettronici o accesso internet) |
| **Numero di Domande** | **82 – 115 domande** (Multiple Choice + CyberLive hands-on lab questions su VM Windows/SIFT) |
| **Durata** | **3 ore** (180 minuti) |
| **Passing Score** | **71%** |
| **Prerequisiti** | Nessuno formale; fortemente consigliata padronanza di Windows internals, NTFS, CLI PowerShell/CMD e basi di incident response |
| **Validità e Rinnovo** | **4 anni** (rinnovo tramite 36 CPE o re-exam) |

---

## Blueprint Ufficiale e Moduli Didattici (`docs/`)

I pesi percentuali riflettono la distribuzione tipica degli obiettivi GIAC GCFE / SANS FOR500:

| # | Dominio / Capitolo | Peso Indicativo | Documento |
| :---: | :--- | :---: | :--- |
| **01** | **Acquisizione, Triage & Windows Registry Forensics** (`SYSTEM`, `SOFTWARE`, `SAM`, `SECURITY`, `NTUSER.DAT`, `UsrClass.dat`, Shellbags, UserAssist, MUICache, BAM/DAM) | **22%** | [01_Acquisizione_Triage_Registry_Forensics.md](docs/01_Acquisizione_Triage_Registry_Forensics.md) |
| **02** | **USB, External Devices & File Knowledge Artifacts** (`USBSTOR`, `MountPoints2`, `SetupAPI.dev.log`, LNK, Jump Lists, Shellbags, Recycle Bin `$I`/`$R`) | **20%** | [02_USB_External_Devices_File_Knowledge.md](docs/02_USB_External_Devices_File_Knowledge.md) |
| **03** | **Program Execution & Persistence Artifacts** (Prefetch, Shimcache/AppCompatCache, `Amcache.hve`, SRUM, Scheduled Tasks, Services, WMI) | **22%** | [03_Program_Execution_Persistence_Artifacts.md](docs/03_Program_Execution_Persistence_Artifacts.md) |
| **04** | **Browser Forensics & Email/Cloud Sync** (Chrome/Edge/Firefox SQLite, ESE/`WebCacheV01.dat`, Outlook OST/PST, OneDrive/Dropbox logs) | **18%** | [04_Browser_Forensics_Email_Cloud_Sync.md](docs/04_Browser_Forensics_Email_Cloud_Sync.md) |
| **05** | **Windows Event Logs (EVTX), Volume Shadow Copies (VSS) & Timeline Creation** (EVTX chiave, VSS, Plaso/`log2timeline`, Eric Zimmerman Tools) | **18%** | [05_Event_Logs_VSS_Timeline_Analysis.md](docs/05_Event_Logs_VSS_Timeline_Analysis.md) |

---

## Laboratori Pratici (`labs/`)

Tre laboratori guidati, riproducibili interamente in ambiente Linux/WSL (`/tmp/gcfe_lab*`) con script Python, SQLite3, parser forensi e dataset sintetici realistici (file binari `$I`, LNK, SQLite Chrome/Firefox, CSV Zimmerman/Plaso, log SetupAPI ed EVTX):

1. **[Lab 01 — Windows Registry Triage, USB Forensics & Recycle Bin `$I`/`$R`](labs/lab01_registry_usb_triage/README.md)**
   - Correlazione `SetupAPI.dev.log`, chiavi `USBSTOR`/`MountedDevices`/`MountPoints2`, decodifica ROT13 di `UserAssist` e parsing binario di file `$I` (Windows 10/11).
2. **[Lab 02 — Program Execution (Prefetch/Shimcache/SRUM) & Browser SQLite Forensics](labs/lab02_execution_browser_artifacts/README.md)**
   - Analisi di artefatti di esecuzione (Prefetch, Shimcache, Amcache, SRUM) e query SQLite forensi su `History`/`Downloads` Chromium (WebKit timestamp) e `places.sqlite` Firefox (PRTime).
3. **[Lab 03 — EVTX Threat Hunting, Volume Shadow Copies & Super-Timeline Analysis](labs/lab03_evtx_vss_timeline/README.md)**
   - Correlazione di eventi EVTX (Logon 4624/4625, RDP 1149/21/24/25, Service 7045, PowerShell 4104), workflow VSS e creazione/filtraggio di una Super-Timeline stile `log2timeline`/`psort` e `MFTECmd`.

---

## Preparazione Finale ed Esame

- **Simulazione Esame (20 domande + scenari CyberLive con soluzioni ragionate)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Stampabile (PDF per Open-Book Index)**: [GIAC_GCFE_Study_Guide.pdf](./GIAC_GCFE_Study_Guide.pdf)

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Focus | Attività Chiave |
| :---: | :--- | :--- |
| **Settimana 1** | Modulo 01 — Triage & Registry | Studiare gerarchia Hive, Transaction Logs (`.LOG1`/`.LOG2`), `UserAssist`, `MUICache`, `BAM/DAM`, `Shellbags`. Iniziare l'indice cartaceo (pancake/alphabetical index). |
| **Settimana 2** | Modulo 02 — USB & File Knowledge | Completare correlazione USB a 7 step (`USBSTOR` → `EMDMgmt` → `MountedDevices` → `MountPoints2` → `SetupAPI.dev.log`), LNK, Jump Lists, Recycle Bin `$I`/`$R`. Eseguire **Lab 01**. |
| **Settimana 3** | Modulo 03 — Execution & Persistence | Confronto rigoroso: cosa prova *esecuzione* vs *presenza* (Prefetch vs Shimcache vs Amcache vs SRUM). Approfondire Scheduled Tasks, Services, WMI Event Subscriptions. |
| **Settimana 4** | Modulo 04 — Browser, Email & Cloud | Timestamp epoch (WebKit, PRTime, FILETIME, Unix), SQLite WAL/Freelist, `WebCacheV01.dat`, Outlook OST/PST, OneDrive/Dropbox sync logs. Eseguire **Lab 02**. |
| **Settimana 5** | Modulo 05 — EVTX, VSS & Timeline | Memorizzare gli Event ID critici (`Security`, `System`, `TerminalServices`, `PowerShell`, `TaskScheduler`). Padroneggiare `MFTECmd`, `EvtxECmd`, `log2timeline.py`/`psort.py`. Eseguire **Lab 03**. |
| **Settimana 6** | Ripasso, Indexing & Mock Exam | Stampare `GIAC_GCFE_Study_Guide.pdf`, rifinire l'indice alfabetico per l'open-book, completare il **Mock Exam** cronometrato (target ≥ 85%). |

### Strategia per l'Esame Open-Book GIAC
1. **Indice Alfabetico (GIAC Index)**: costruisci un indice ordinato dalla A alla Z con colonne *Termine / Artefatto*, *Percorso / Chiave / Event ID*, *Significato Forense* e *Pagina*. Durante l'esame hai circa **1.5–2 minuti a domanda**: cercare nei libri senza indice fa perdere tempo prezioso.
2. **Distinzione "Prova di Esecuzione" vs "Prova di Presenza"**: è la trappola più frequente del GCFE. *Shimcache* e *Amcache* **non** provano da soli l'esecuzione del binario, mentre *Prefetch*, *UserAssist*, *BAM/DAM* e *SRUM* sì.
3. **Domande CyberLive**: dedica almeno 30–40 minuti alle domande pratiche su VM. Conosci a memoria i flag base di **Eric Zimmerman Tools** (`-f`, `-d`, `--csv`, `--csvf`) e come filtrare rapidamente CSV con `Timeline Explorer` o `PowerShell`/`grep`.
4. **Fuso Orario (UTC vs Local Time)**: controlla sempre `SYSTEM\CurrentControlSet\Control\TimeZoneInformation` prima di confrontare artefatti locali (es. `SetupAPI.dev.log`) con artefatti UTC (`$MFT`, `EVTX`, `Prefetch`, `LNK`).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Acquisizione, Triage & Windows Registry Forensics | [MD](./docs/01_Acquisizione_Triage_Registry_Forensics.md) | [Dispensa PDF](./lezioni/01_Acquisizione_Triage_Registry_Forensics/dispensa_01_Acquisizione_Triage_Registry_Forensics.pdf) | [Slide PDF](./lezioni/01_Acquisizione_Triage_Registry_Forensics/slide_01_Acquisizione_Triage_Registry_Forensics.pdf) |
| **02** | 02 — USB, External Devices & File Knowledge Artifacts | [MD](./docs/02_USB_External_Devices_File_Knowledge.md) | [Dispensa PDF](./lezioni/02_USB_External_Devices_File_Knowledge/dispensa_02_USB_External_Devices_File_Knowledge.pdf) | [Slide PDF](./lezioni/02_USB_External_Devices_File_Knowledge/slide_02_USB_External_Devices_File_Knowledge.pdf) |
| **03** | 03 — Program Execution & Persistence Artifacts | [MD](./docs/03_Program_Execution_Persistence_Artifacts.md) | [Dispensa PDF](./lezioni/03_Program_Execution_Persistence_Artifacts/dispensa_03_Program_Execution_Persistence_Artifacts.pdf) | [Slide PDF](./lezioni/03_Program_Execution_Persistence_Artifacts/slide_03_Program_Execution_Persistence_Artifacts.pdf) |
| **04** | 04 — Browser Forensics, Email & Cloud Sync Artifacts | [MD](./docs/04_Browser_Forensics_Email_Cloud_Sync.md) | [Dispensa PDF](./lezioni/04_Browser_Forensics_Email_Cloud_Sync/dispensa_04_Browser_Forensics_Email_Cloud_Sync.pdf) | [Slide PDF](./lezioni/04_Browser_Forensics_Email_Cloud_Sync/slide_04_Browser_Forensics_Email_Cloud_Sync.pdf) |
| **05** | 05 — Windows Event Logs (EVTX), Volume Shadow Copies (VSS) & Timeline Creation | [MD](./docs/05_Event_Logs_VSS_Timeline_Analysis.md) | [Dispensa PDF](./lezioni/05_Event_Logs_VSS_Timeline_Analysis/dispensa_05_Event_Logs_VSS_Timeline_Analysis.pdf) | [Slide PDF](./lezioni/05_Event_Logs_VSS_Timeline_Analysis/slide_05_Event_Logs_VSS_Timeline_Analysis.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
