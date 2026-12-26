# KNX Partner — Building Automation & Smart Home (KNX Association)

Corso completo, autosufficiente e orientato all'esame per conseguire la certificazione ufficiale **KNX Partner** (KNX Basic Course) rilasciata dalla **KNX Association**. Il percorso copre integralmente sia la prova teorica (standard ISO/IEC 14543-3, topologia, protocollo TP1, installazione, KNX IP/RF e KNX Secure) sia la prova pratica di progettazione, parametrizzazione e diagnostica su **ETS6**.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio Ufficiale |
| :--- | :--- |
| **Certificazione** | **KNX Partner** (ottenuta superando il *KNX Basic Course*) |
| **Ente Certificatore** | **KNX Association cvba** (erogato tramite KNX Certified Training Centres) |
| **Struttura dell'Esame** | **2 prove obbligatorie**: Esame Teorico (online su portale MyKNX) + Esame Pratico su **ETS6** (su pannello hardware reale o simulato certificato) |
| **Durata** | **Teorico**: 90 minuti \| **Pratico ETS6**: 90 minuti (30 ore minime di corso certificate per l'accesso all'esame ufficiale) |
| **Formato e Domande** | **Teorico**: ~100 domande a scelta multipla / vero-falso (estratte dal database ufficiale KNX) \| **Pratico**: realizzazione da zero di un impianto luci, dimmer, tapparelle, scenari, topologia con Coupler e diagnostica |
| **Passing Score** | **50% minimo** sulla prova teorica **E** **50% minimo** sulla prova pratica (entrambe devono essere superate indipendentemente) |
| **Prerequisiti** | Conoscenze di base di elettrotecnica (impianti BT 230V AC / SELV) e informatica di base (Windows per ETS6) |
| **Validità e Credenziali** | **Permanente** (nessun rinnovo obbligatorio); iscrizione ufficiale nell'elenco mondiale dei KNX Partner su `knx.org`, logo KNX Partner e voucher sconto ETS6 |

---

## Domini d'Esame e Materiale Didattico (`docs/`)

I pesi percentuali riflettono la distribuzione tipica dei quesiti d'esame teorico e dei criteri di valutazione della prova pratica ETS6:

| # | Dominio Ufficiale | Peso % | Documento Tecnico |
| :-: | :--- | :-: | :--- |
| 01 | **Argomenti di Sistema & Topologia KNX** (Aree, Linee, Indirizzi Fisici, Coupler, Filter Tables, PSU & Choke, Limiti Cavi) | 20% | [01_sistema_topologia_knx.md](./docs/01_sistema_topologia_knx.md) |
| 02 | **Protocollo Bus TP1 & Telegrammi KNX** (CSMA/CA, Bit Encoding 9600 bps, Struttura Telegramma, Group Addresses, DPT) | 20% | [02_protocollo_bus_tp1_telegrammi.md](./docs/02_protocollo_bus_tp1_telegrammi.md) |
| 03 | **Installazione Fisica, Mezzi Trasmissivi & Sicurezza** (Cavo YCYM, SELV, KNX TP/RF/IP Multicast, KNX Data & IP Secure) | 15% | [03_installazione_mezzi_sicurezza.md](./docs/03_installazione_mezzi_sicurezza.md) |
| 04 | **Progettazione & Programmazione con ETS6** (Edificio, Cataloghi, Group Objects & Flags C/R/W/T/U/I, Attuatori, Scenari) | 30% | [04_progettazione_programmazione_ets6.md](./docs/04_progettazione_programmazione_ets6.md) |
| 05 | **Diagnostica, Commissioning & Troubleshooting** (Group Monitor, Bus Monitor, Carico Bus, Errori Tipici Esame ETS6) | 15% | [05_diagnostica_commissioning_troubleshooting.md](./docs/05_diagnostica_commissioning_troubleshooting.md) |

---

## Laboratori Pratici (`labs/`)

Ogni laboratorio è riproducibile in ambiente Linux (`/tmp/...`) utilizzando strumenti open-source compatibili con lo standard KNX (`python3`, decoding frame cEMI/TP1, simulazione topologia/filter table e packet crafting KNXnet/IP) abbinati alle esatte procedure di **ETS6**:

1. **[Lab 01 — Progettazione Topologica, Calcolo Carichi & Filter Table](./labs/lab01_topologia_filter_table/README.md)**
   - Dimensionamento di un edificio multi-piano (Aree, Linee, Segmenti, PSU 640 mA, verifica distanze 1000m/700m/350m) e generazione/verifica automatizzata delle *Filter Table* dei Line Coupler.
2. **[Lab 02 — Analisi Bit-Level Telegrammi TP1, Decodifica DPT & KNXnet/IP](./labs/lab02_telegrammi_dpt_knxip/README.md)**
   - Decodifica binaria/esadecimale di telegrammi KNX TP1 e cEMI, conversione DPT (`1.001`, `3.007`, `5.001`, `9.001`, `18.001`), simulazione routing multicast `224.0.23.12:3671` e calcolo CRC/BCC.
3. **[Lab 03 — Simulazione Esame Pratico ETS6: Group Objects, Flags & Troubleshooting](./labs/lab03_ets6_commissioning_troubleshooting/README.md)**
   - Progettazione completa di una stanza smart (luci on/off, dimmer, tapparelle, HVAC, scenari), audit dei Flag `C/R/W/T/U/I` e risoluzione di 5 guasti classici da esame pratico ETS6 mediante analisi di log Group/Bus Monitor.

---

## Preparazione Esame & Study Guide PDF

- **Mock Exam Completo (20 Domande + Scenari Pratici ETS6 con Soluzioni Dettagliate)**:
  [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Compilata in PDF (Pronta per la stampa e il ripasso rapido)**:
  [KNX_PARTNER_Study_Guide.pdf](./KNX_PARTNER_Study_Guide.pdf) (sorgente LaTeX: [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (4 Settimane)

| Settimana | Obiettivo | Attività Principali |
| :---: | :--- | :--- |
| **Settimana 1** | Fondamenti, Topologia e Protocollo | Studio di `01_sistema_topologia_knx.md` e `02_protocollo_bus_tp1_telegrammi.md`. Memorizzazione limiti fisici (1000/700/350m, 64/256 dev), priorità CSMA/CA e principali DPT. Esecuzione **Lab 01**. |
| **Settimana 2** | Installazione, Mezzi e KNX Secure | Studio di `03_installazione_mezzi_sicurezza.md`. Ripasso norme SELV, KNX RF vs TP vs IP (Tunneling vs Routing), architettura AES-128 CCM e FDSK. Esecuzione **Lab 02**. |
| **Settimana 3** | Padronanza ETS6 e Diagnostica | Studio di `04_progettazione_programmazione_ets6.md` e `05_diagnostica_commissioning_troubleshooting.md`. Pratica intensiva su Flag `C/R/W/T/U/I`, scenari (`18.001`) e lettura Group/Bus Monitor. Esecuzione **Lab 03**. |
| **Settimana 4** | Simulazione d'Esame e Rifinitura | Esecuzione del [Mock Exam](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) in modalità cronometrata (target > 85%). Ripasso finale con le tabelle e la checklist del [KNX_PARTNER_Study_Guide.pdf](./KNX_PARTNER_Study_Guide.pdf). |

### Strategia per il Giorno dell'Esame
1. **Prova Teorica**: Leggi con estrema attenzione i dettagli su *routing counter*, *flag `R` unico*, *distanze massime* (350 m alimentatore-dispositivo vs 700 m dispositivo-dispositivo vs 1000 m cavo totale) e *differenze tra Group Monitor e Bus Monitor*.
2. **Prova Pratica ETS6**: Prima di toccare i parametri, costruisci una struttura pulita (Edificio -> Topologia -> Indirizzi Fisici -> Group Addresses a 3 livelli). **Dopo ogni modifica ai Group Addresses che attraversano due linee, scarica SEMPRE nuovamente i Line Coupler** per aggiornare le Filter Table!

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Argomenti di Sistema & Topologia KNX | [MD](./docs/01_sistema_topologia_knx.md) | [Dispensa PDF](./lezioni/01_sistema_topologia_knx/dispensa_01_sistema_topologia_knx.pdf) | [Slide PDF](./lezioni/01_sistema_topologia_knx/slide_01_sistema_topologia_knx.pdf) |
| **02** | 02 — Protocollo Bus TP1 & Telegrammi KNX | [MD](./docs/02_protocollo_bus_tp1_telegrammi.md) | [Dispensa PDF](./lezioni/02_protocollo_bus_tp1_telegrammi/dispensa_02_protocollo_bus_tp1_telegrammi.pdf) | [Slide PDF](./lezioni/02_protocollo_bus_tp1_telegrammi/slide_02_protocollo_bus_tp1_telegrammi.pdf) |
| **03** | 03 — Installazione Fisica, Mezzi Trasmissivi & Sicurezza (KNX Secure) | [MD](./docs/03_installazione_mezzi_sicurezza.md) | [Dispensa PDF](./lezioni/03_installazione_mezzi_sicurezza/dispensa_03_installazione_mezzi_sicurezza.pdf) | [Slide PDF](./lezioni/03_installazione_mezzi_sicurezza/slide_03_installazione_mezzi_sicurezza.pdf) |
| **04** | 04 — Progettazione & Programmazione con ETS6 | [MD](./docs/04_progettazione_programmazione_ets6.md) | [Dispensa PDF](./lezioni/04_progettazione_programmazione_ets6/dispensa_04_progettazione_programmazione_ets6.pdf) | [Slide PDF](./lezioni/04_progettazione_programmazione_ets6/slide_04_progettazione_programmazione_ets6.pdf) |
| **05** | 05 — Diagnostica, Commissioning & Troubleshooting | [MD](./docs/05_diagnostica_commissioning_troubleshooting.md) | [Dispensa PDF](./lezioni/05_diagnostica_commissioning_troubleshooting/dispensa_05_diagnostica_commissioning_troubleshooting.pdf) | [Slide PDF](./lezioni/05_diagnostica_commissioning_troubleshooting/slide_05_diagnostica_commissioning_troubleshooting.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
