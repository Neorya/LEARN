# Certified IoT Developer / Expert (Global Tech Council)

Percorso completo, autosufficiente e orientato alla pratica per la certificazione **Certified IoT Developer / Expert** rilasciata dal **Global Tech Council (GTC)**. Il corso copre l'intero stack di progettazione, sviluppo firmware/hardware, networking LPWAN/mesh, messaging industriale, ingestion time-series, edge computing e sicurezza end-to-end del ciclo di vita di un prodotto IoT.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Nome Certificazione** | Certified IoT Developer / Certified IoT Expert |
| **Ente Certificatore** | Global Tech Council (GTC) |
| **Codice Esame** | `GTC-CIOTD` / `GTC-CIOTE` (Track Developer & Expert) |
| **Formato** | Online proctored / self-paced exam — Domande a scelta multipla, scenari architetturali e analisi di payload/configurazioni |
| **Numero di Domande** | 50–60 domande (a seconda del track Developer vs Expert) |
| **Durata** | 90 minuti |
| **Passing Score** | 60%–70% (consigliato puntare a $\ge$ 85% nei mock per margine di sicurezza) |
| **Prerequisiti Consigliati** | Basi di elettronica digitale, networking TCP/IP, Linux CLI, programmazione C/C++ o Python |
| **Validità** | Permanente (senza scadenza formale; consigliato aggiornamento continuo su standard Matter/PSA/CRA) |
| **Lingua dell'Esame** | Inglese (in questo corso la teoria è in italiano tecnico con terminologia ufficiale d'esame in inglese) |

---

## Domini d'Esame e Pesi Percentuali

| # | Dominio Ufficiale | Peso % | Modulo di Studio |
| :-: | :--- | :-: | :--- |
| **1** | Architettura IoT End-to-End & Hardware Layer | **20%** | [01_architettura_iot_hardware_layer.md](docs/01_architettura_iot_hardware_layer.md) |
| **2** | Connettività & Protocolli di Rete IoT | **20%** | [02_connettivita_protocolli_rete_iot.md](docs/02_connettivita_protocolli_rete_iot.md) |
| **3** | Protocolli Applicativi & Messaging | **20%** | [03_protocolli_applicativi_messaging.md](docs/03_protocolli_applicativi_messaging.md) |
| **4** | Edge Computing, Cloud Ingestion & Time-Series Data | **20%** | [04_edge_computing_cloud_timeseries.md](docs/04_edge_computing_cloud_timeseries.md) |
| **5** | Security-by-Design, Provisioning & Ciclo di Vita Prodotto IoT | **20%** | [05_security_by_design_provisioning_lifecycle.md](docs/05_security_by_design_provisioning_lifecycle.md) |

---

## Laboratori Pratici (`labs/`)

Tutti i laboratori sono progettati per essere eseguiti in modo riproducibile su Linux in `/tmp/` senza hardware fisico obbligatorio (utilizzando simulatori, broker locali, OpenSSL, Python e strumenti CLI standard).

1. **[Lab 01 — Broker MQTT con TLS, ACL, LWT e Telemetria Sparkplug B](labs/lab01_mqtt_tls_sparkplug_edge/README.md)**
   - *Domini coperti*: Dominio 3 (MQTT QoS/LWT/Retained/Sparkplug B), Dominio 4 (Mosquitto Edge), Dominio 5 (TLS/ACL).
2. **[Lab 02 — Pipeline Edge: Simulazione LoRaWAN/CBOR, Ingestion Time-Series e Alerting](labs/lab02_lorawan_cbor_edge_pipeline/README.md)**
   - *Domini coperti*: Dominio 1 (ADC/Power Budget), Dominio 2 (LoRaWAN Duty Cycle & Payload), Dominio 3 (CBOR), Dominio 4 (Edge Ingestion, Line Protocol, Digital Twin).
3. **[Lab 03 — Security-by-Design: PKI Dispositivi, mTLS Provisioning e OTA Firmato con Rollback](labs/lab03_iot_mtls_ota_provisioning/README.md)**
   - *Domini coperti*: Dominio 4 (OTA A/B), Dominio 5 (PKI, mTLS per-device certificates, Secure Boot chain, firma ECDSA firmware).

---

## Preparazione Finale & Materiali di Ripasso

- **Mock Exam Completo (20 scenari ad alta difficoltà con soluzioni motivate)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Stampabile (PDF LaTeX)**: [GTC_IOT_DEVELOPER_EXPERT_Study_Guide.pdf](./GTC_IOT_DEVELOPER_EXPERT_Study_Guide.pdf) (sorgente in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (5 Settimane)

| Settimana | Focus Principale | Attività Pratiche & Verifica |
| :---: | :--- | :--- |
| **Settimana 1** | Dominio 1 — Hardware Layer, MCU vs SBC, Bus seriali, Power Budget | Studia `01_...md`, esercitati a calcolare autonomia batteria (mAh / corrente media) e risoluzione ADC. |
| **Settimana 2** | Dominio 2 — Connettività RF (BLE, Zigbee, Thread/Matter, LoRaWAN, NB-IoT) | Studia `02_...md`, memorizza tabella comparativa range/bitrate/consumo/topologia e classi LoRaWAN A/B/C. |
| **Settimana 3** | Dominio 3 — MQTT, Sparkplug B, CoAP/DTLS, Protobuf/CBOR | Studia `03_...md` ed esegui il **Lab 01** completo con `mosquitto_pub`/`mosquitto_sub`. |
| **Settimana 4** | Dominio 4 — Edge Computing, Time-Series DB, Digital Twins, OTA | Studia `04_...md` ed esegui il **Lab 02** (encoding CBOR, ingestion time-series, shadow state). |
| **Settimana 5** | Dominio 5 — Sicurezza IoT, PKI/mTLS, Secure Boot, Fleet Lifecycle + Ripasso | Studia `05_...md`, esegui il **Lab 03**, svolgi il **Mock Exam** cronometrato (40 min) e ripassa con lo **Study Guide PDF**. |

### Strategia d'Esame
1. **Leggi prima i vincoli fisici dello scenario**: batteria (coin cell vs alimentato a rete), banda (byte per ora vs Mbps), latenza (real-time vs asincrono), ambiente (indoor vs rurale 10 km). Un solo vincolo elimina 2–3 distrattori.
2. **Distingui sempre Layer di Rete da Layer Applicativo**: LoRaWAN/6LoWPAN/Thread sono livelli di trasporto/rete; MQTT/CoAP sono livelli applicativi.
3. **Attenzione ai numeri chiave**: duty cycle EU868 (1%), payload max LoRaWAN SF12 (~51 byte), porte standard (`1883`/`8883` MQTT, `5683`/`5684` CoAP/DTLS), risoluzioni ADC (10-bit = 1024, 12-bit = 4096).
4. **Sicurezza prima della comodità**: in ogni domanda su credenziali condivise vs certificati X.509 per dispositivo, OTA non firmato vs firmato A/B, o HTTP in chiaro vs mTLS/DTLS, scegli sempre l'opzione *Security-by-Design*.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1: Architettura IoT End-to-End & Hardware Layer (20%) | [MD](./docs/01_architettura_iot_hardware_layer.md) | [Dispensa PDF](./lezioni/01_architettura_iot_hardware_layer/dispensa_01_architettura_iot_hardware_layer.pdf) | [Slide PDF](./lezioni/01_architettura_iot_hardware_layer/slide_01_architettura_iot_hardware_layer.pdf) |
| **02** | Dominio 2: Connettività & Protocolli di Rete IoT (20%) | [MD](./docs/02_connettivita_protocolli_rete_iot.md) | [Dispensa PDF](./lezioni/02_connettivita_protocolli_rete_iot/dispensa_02_connettivita_protocolli_rete_iot.pdf) | [Slide PDF](./lezioni/02_connettivita_protocolli_rete_iot/slide_02_connettivita_protocolli_rete_iot.pdf) |
| **03** | Dominio 3: Protocolli Applicativi & Messaging (20%) | [MD](./docs/03_protocolli_applicativi_messaging.md) | [Dispensa PDF](./lezioni/03_protocolli_applicativi_messaging/dispensa_03_protocolli_applicativi_messaging.pdf) | [Slide PDF](./lezioni/03_protocolli_applicativi_messaging/slide_03_protocolli_applicativi_messaging.pdf) |
| **04** | Dominio 4: Edge Computing, Cloud Ingestion & Time-Series Data (20%) | [MD](./docs/04_edge_computing_cloud_timeseries.md) | [Dispensa PDF](./lezioni/04_edge_computing_cloud_timeseries/dispensa_04_edge_computing_cloud_timeseries.pdf) | [Slide PDF](./lezioni/04_edge_computing_cloud_timeseries/slide_04_edge_computing_cloud_timeseries.pdf) |
| **05** | Dominio 5: Security-by-Design, Provisioning & Ciclo di Vita Prodotto IoT (20%) | [MD](./docs/05_security_by_design_provisioning_lifecycle.md) | [Dispensa PDF](./lezioni/05_security_by_design_provisioning_lifecycle/dispensa_05_security_by_design_provisioning_lifecycle.pdf) | [Slide PDF](./lezioni/05_security_by_design_provisioning_lifecycle/slide_05_security_by_design_provisioning_lifecycle.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
