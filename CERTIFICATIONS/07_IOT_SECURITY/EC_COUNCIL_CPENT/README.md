# EC-Council CPENT — Certified Penetration Testing Professional

Percorso di studio completo e autosufficiente per la preparazione alla certificazione **EC-Council CPENT (Certified Penetration Testing Professional)**, con focus su metodologie di verifica della sicurezza in ambienti multi-rete, IoT, OT/ICS, analisi binaria, Active Directory/Cloud e reportistica professionale.

---

## 1. Scheda Ufficiale Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Certificazione** | Certified Penetration Testing Professional (CPENT) |
| **Ente Certificatore** | EC-Council |
| **Codice Esame** | 312-39 (CPENT Practical Exam) |
| **Formato** | Esame pratico su cyber range multi-rete (100% hands-on, con consegna di report tecnico/executive) |
| **Durata** | 24 ore (sessione unica da 24h oppure due sessioni da 12h) |
| **Passing Score** | **>= 70%** per ottenere **CPENT**; **>= 90%** per ottenere **LPT (Master)** |
| **Prerequisiti Consigliati** | Conoscenza avanzata di reti TCP/IP, Linux/Windows, architetture Active Directory, basi di programmazione e certificazioni propedeutiche (es. CEH / ECSA) |
| **Validità e Rinnovo** | 3 anni (mantenimento tramite schema ECE — EC-Council Continuing Education) |

---

## 2. Domini d'Esame e Materiale Didattico (`docs/`)

| # | Dominio / Capitolo | Peso Indicativo | Documento |
| :---: | :--- | :---: | :--- |
| 01 | Scoping, Metodologia & Multi-Zone Pivoting | 15% | [01_scoping_metodologia_pivoting.md](docs/01_scoping_metodologia_pivoting.md) |
| 02 | IoT & Firmware Security Assessment | 15% | [02_iot_firmware_security.md](docs/02_iot_firmware_security.md) |
| 03 | OT/SCADA & ICS Security Assessment | 15% | [03_ot_scada_ics_security.md](docs/03_ot_scada_ics_security.md) |
| 04 | Binary Analysis, Fuzzing & Reverse Engineering | 20% | [04_binary_analysis_reverse_engineering.md](docs/04_binary_analysis_reverse_engineering.md) |
| 05 | Active Directory, Cloud & Web Architecture Security | 20% | [05_ad_cloud_web_security.md](docs/05_ad_cloud_web_security.md) |
| 06 | Automazione, Scripting & Reportistica Executive/Tecnica | 15% | [06_automazione_scripting_reportistica.md](docs/06_automazione_scripting_reportistica.md) |

---

## 3. Laboratori Pratici (`labs/`)

Tutti i laboratori sono progettati per essere eseguiti in sicurezza in ambiente locale (`/tmp/...`) con simulazioni riproducibili e verifiche finali:

1. **[Lab 01 — Multi-Zone Network Segmentation & Tunneling Architecture](labs/lab01_multizone_pivoting/README.md)**
   - Simulazione di zone di rete isolate tramite Linux network namespaces, verifica delle regole di instradamento e gestione del port forwarding SSH locale.
2. **[Lab 02 — Firmware Inspection & IoT Protocol Analysis](labs/lab02_iot_firmware_analysis/README.md)**
   - Ispezione di immagini binarie simulate, verifica dell'entropia, estrazione di metadati/filesystem e validazione della configurazione sicura di servizi IoT.
3. **[Lab 03 — Binary Hardening Check & Automated Assessment Reporting](labs/lab03_binary_hardening_reporting/README.md)**
   - Verifica delle protezioni di compilazione (NX, PIE, Stack Canary, RELRO) su un binario di test e generazione automatica di un report strutturato JSON/Markdown.

---

## 4. Preparazione Esame e Study Guide PDF

- **Simulazione Esame (20 scenari con soluzioni ragionate)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Stampabile**: [EC_COUNCIL_CPENT_Study_Guide.pdf](./EC_COUNCIL_CPENT_Study_Guide.pdf) (sorgente LaTeX in `src_pdf/study_guide.tex`)

---

## 5. Piano di Studio Consigliato (8 Settimane)

| Settimana | Focus Principale | Attività Chiave |
| :---: | :--- | :--- |
| **1** | Scoping, Metodologia e Multi-Zone Pivoting | Studio Capitolo 01, Lab 01, ripasso architetture NAT/firewall e SSH tunneling |
| **2** | IoT & Firmware Security | Studio Capitolo 02, Lab 02, analisi formati firmware e protocolli MQTT/CoAP/BLE |
| **3** | OT/SCADA & ICS Security | Studio Capitolo 03, architettura Purdue Model, protocolli Modbus/DNP3/S7comm/OPC-UA |
| **4** | Binary Analysis & Reverse Engineering | Studio Capitolo 04, protezioni memoria (ASLR/NX/Canary), analisi statica/dinamica |
| **5** | Active Directory, Cloud & Web Security | Studio Capitolo 05, architetture AD/ADCS, metadati cloud e isolamento container |
| **6** | Automazione, Scripting e Reportistica | Studio Capitolo 06, Lab 03, preparazione template di reportistica CPENT |
| **7** | Simulazione e Consolidamento | Completamento Mock Exam (20 scenari), revisione errori e Study Guide PDF |
| **8** | Strategia d'Esame (24h) | Pianificazione gestione tempo (2x12h vs 24h), checklist ambiente e backup note |

### Strategia d'Esame CPENT
- **Gestione del tempo**: l'opzione **2 sessioni da 12 ore** riduce l'affaticamento cognitivo e consente di organizzare gli appunti tra le due giornate.
- **Documentazione continua**: raccogliere screenshot, timestamp, evidenze e note architetturali durante ogni fase per velocizzare la stesura del report finale.
- **Prioritizzazione**: mappare rapidamente tutte le zone di rete all'inizio, identificare i punti di maggior valore e non bloccarsi oltre 45-60 minuti su un singolo obiettivo.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Scoping, Metodologia & Multi-Zone Pivoting | [MD](./docs/01_scoping_metodologia_pivoting.md) | [Dispensa PDF](./lezioni/01_scoping_metodologia_pivoting/dispensa_01_scoping_metodologia_pivoting.pdf) | [Slide PDF](./lezioni/01_scoping_metodologia_pivoting/slide_01_scoping_metodologia_pivoting.pdf) |
| **02** | 02 — IoT & Firmware Security Assessment | [MD](./docs/02_iot_firmware_security.md) | [Dispensa PDF](./lezioni/02_iot_firmware_security/dispensa_02_iot_firmware_security.pdf) | [Slide PDF](./lezioni/02_iot_firmware_security/slide_02_iot_firmware_security.pdf) |
| **03** | 03 — OT/SCADA & ICS Security Architecture | [MD](./docs/03_ot_scada_ics_security.md) | [Dispensa PDF](./lezioni/03_ot_scada_ics_security/dispensa_03_ot_scada_ics_security.pdf) | [Slide PDF](./lezioni/03_ot_scada_ics_security/slide_03_ot_scada_ics_security.pdf) |
| **04** | 04 — Binary Analysis, Fuzzing & Reverse Engineering | [MD](./docs/04_binary_analysis_reverse_engineering.md) | [Dispensa PDF](./lezioni/04_binary_analysis_reverse_engineering/dispensa_04_binary_analysis_reverse_engineering.pdf) | [Slide PDF](./lezioni/04_binary_analysis_reverse_engineering/slide_04_binary_analysis_reverse_engineering.pdf) |
| **05** | 05 — Active Directory, Cloud & Web Architecture Security | [MD](./docs/05_ad_cloud_web_security.md) | [Dispensa PDF](./lezioni/05_ad_cloud_web_security/dispensa_05_ad_cloud_web_security.pdf) | [Slide PDF](./lezioni/05_ad_cloud_web_security/slide_05_ad_cloud_web_security.pdf) |
| **06** | 06 — Automazione, Scripting & Reportistica Executive/Tecnica CPENT | [MD](./docs/06_automazione_scripting_reportistica.md) | [Dispensa PDF](./lezioni/06_automazione_scripting_reportistica/dispensa_06_automazione_scripting_reportistica.pdf) | [Slide PDF](./lezioni/06_automazione_scripting_reportistica/slide_06_automazione_scripting_reportistica.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
