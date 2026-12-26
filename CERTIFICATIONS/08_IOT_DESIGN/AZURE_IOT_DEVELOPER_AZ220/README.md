# Microsoft Azure IoT Developer Specialty (AZ-220) — Corso Completo di Certificazione

Corso completo, autosufficiente e orientato all'esame per **Microsoft Certified: Azure IoT Developer Specialty (AZ-220)**, progettato per ingegneri IoT, cloud developer e architect che implementano soluzioni industriali e consumer end-to-end su Microsoft Azure.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio Ufficiale |
| :--- | :--- |
| **Codice Esame** | **AZ-220** (Microsoft Azure IoT Developer) |
| **Ente Certificatore** | Microsoft (Pearson VUE / OnVUE) |
| **Durata** | 120 minuti totali (100 minuti di esame effettivo + 20 minuti di onboarding/survey) |
| **Numero Domande & Formato** | 40–60 domande: Scelta multipla, Case Studies (con scenari multi-domanda), Drag-and-Drop (sequenze/JSON/SQL), Active Screen, Hot Area, Build List |
| **Passing Score** | **700 / 1000** (punteggio scalato) |
| **Prerequisiti Consigliati** | Esperienza con almeno un linguaggio supportato dagli Azure IoT SDK (C#, Python, Node.js, C, Java), conoscenza di Docker/container Linux, basi di networking TCP/IP, TLS/X.509 e Azure CLI |
| **Validità & Rinnovo** | **1 anno** (rinnovo gratuito online tramite assessment su Microsoft Learn a partire da 6 mesi prima della scadenza) |
| **Nota sul ciclo di vita** | Il blueprint AZ-220 rimane il riferimento tecnico canonico per l'architettura Azure IoT (IoT Hub, DPS, IoT Edge, Digital Twins, Stream Analytics, Defender for IoT) |

---

## Mappa dei Domini d'Esame e Capitoli Tecnici

| # | Dominio Ufficiale AZ-220 | Peso % | Modulo del Corso | Argomenti Chiave |
| :---: | :--- | :---: | :--- | :--- |
| **1** | **Implement the IoT Solution Infrastructure & Device Communication** | **20–25%** | [01_iot_hub_device_communication.md](docs/01_iot_hub_device_communication.md) | IoT Hub Tier (Basic vs Standard S1/S2/S3), D2C Telemetry, C2D Messages, Direct Methods, Device Twins (Desired/Reported/Tags), Message Routing, Message Enrichment, File Upload, MQTT/AMQP/HTTPS |
| **2** | **Provision and Manage Devices (DPS)** | **20–25%** | [02_device_provisioning_service_dps.md](docs/02_device_provisioning_service_dps.md) | DPS Architecture, Attestation (X.509, TPM 2.0, Symmetric Key), Individual vs Group Enrollment, Allocation Policies (Lowest Latency, Evenly Weighted, Geo-Latency, Custom Webhook), Reprovisioning, Automatic Device Management |
| **3** | **Implement Azure IoT Edge** | **15–20%** | [03_azure_iot_edge_containers.md](docs/03_azure_iot_edge_containers.md) | IoT Edge Runtime (`edgeAgent`, `edgeHub`), Deployment Manifest JSON, Custom Modules (C#/Python/Docker), Store-and-Forward Offline Buffering, Transparent Gateway, Nested/Layered IoT Edge (ISA-95 / Purdue Model) |
| **4** | **Implement Business Integration, Data Processing & Digital Twins** | **15–20%** | [04_data_processing_digital_twins_analytics.md](docs/04_data_processing_digital_twins_analytics.md) | Azure Stream Analytics (SQL Tumbling, Hopping, Sliding, Session Windows), Azure Data Explorer (ADX / KQL), Azure Digital Twins (DTDL v2/v3, Graph API, Event Routes), Time Series Insights / Microsoft Fabric Real-Time Intelligence |
| **5** | **Implement Security, Monitoring & Troubleshooting** | **15–20%** | [05_security_monitoring_troubleshooting.md](docs/05_security_monitoring_troubleshooting.md) | Microsoft Defender for IoT (Agent-based & Agentless OT), RBAC & SAS Tokens, Private Endpoints & VNet Integration, Azure Monitor Metrics/Diagnostics, Device Streams, Troubleshooting MQTT/AMQP (`401003`, `404103`, `429001`, `504101`) |

---

## Laboratori Pratici (`labs/`)

Ogni laboratorio è progettato per essere riproducibile localmente in `/tmp/...` (con simulazione CLI/JSON/Python/Docker e comandi `az iot` reali pronti per un ambiente Azure):

1. **[Lab 01 — IoT Hub, Device Twin, Direct Methods & Message Routing](labs/lab01_iothub_twins_routing/README.md)**
   - Provisioning di IoT Hub S1 via `az iot hub`, simulatore telemetria D2C in Python, aggiornamento Desired/Reported Properties, invocazione Direct Methods, configurazione routing SQL su proprietà di sistema e body JSON con Message Enrichment.
2. **[Lab 02 — DPS X.509 CA Chain, Group Enrollment & Custom Allocation Policy](labs/lab02_dps_x509_provisioning/README.md)**
   - Generazione PKI completa (Root CA → Intermediate CA → Leaf Device Cert) con OpenSSL, verifica Proof-of-Possession (PoP), configurazione Group Enrollment su DPS, simulazione di Custom Allocation Policy (Azure Function Webhook) e scenari di Reprovisioning.
3. **[Lab 03 — Azure IoT Edge Custom Module, Deployment Manifest & Nested Purdue Topology](labs/lab03_iot_edge_modules_nested/README.md)**
   - Creazione di un modulo Python di filtraggio temperatura containerizzato, stesura e validazione del `deployment.template.json` con rotte `edgeHub` e `storeAndForwardConfiguration`, configurazione `config.toml` per gateway nested ISA-95 (Level 4 → Level 3).

---

## Preparazione Esame e Materiali di Ripasso

- **Simulazione d'Esame Completa (20 Domande & Case Study ad alta difficoltà)**:
  [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Stampabile (Cheat Sheet + Tabelle + Checklist Pre-Esame)**:
  [AZURE_IOT_DEVELOPER_AZ220_Study_Guide.pdf](./AZURE_IOT_DEVELOPER_AZ220_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (4 Settimane)

| Settimana | Focus Principale | Attività Pratiche | Obiettivo di Verifica |
| :---: | :--- | :--- | :--- |
| **Settimana 1** | Capitoli 1 & 2 (IoT Hub + DPS) | Completare **Lab 01** e **Lab 02** | Padroneggiare i 4 pattern di comunicazione IoT Hub, i tier B vs S, i flussi di attestation DPS (X.509/TPM/Symmetric) e le Allocation Policies |
| **Settimana 2** | Capitolo 3 (Azure IoT Edge) | Completare **Lab 03** | Saper leggere/correggere un Deployment Manifest JSON, rotte `$upstream`, TTL store-and-forward e topologie Nested Edge su Purdue |
| **Settimana 3** | Capitoli 4 & 5 (Analytics, DTDL, Security & Troubleshooting) | Scrivere query ASA (Tumbling/Hopping/Sliding), modelli DTDL e analizzare codici errore IoT Hub | Distinguere windowing SQL ASA, comprendere DTDL (`Interface`, `Telemetry`, `Property`, `Relationship`), Private Link e codici `401003`/`429001` |
| **Settimana 4** | Ripasso intensivo & Mock Exam | Svolgere le 20 domande in `exam_prep/MOCK_EXAM_CON_SOLUZIONI.md` + ripasso `AZURE_IOT_DEVELOPER_AZ220_Study_Guide.pdf` | Raggiungere almeno **85% (17/20)** al primo tentativo senza consultare le soluzioni |

### Strategia d'Esame AZ-220
1. **Leggi prima i requisiti non-funzionali nei Case Study**: vincoli di costo (Basic vs Standard), connettività intermittente (IoT Edge + Store-and-Forward), rete OT isolata (Nested Edge / Proxy / Port 443 WebSockets) e sicurezza hardware (TPM 2.0 / HSM X.509) eliminano immediatamente 2–3 distrattori.
2. **Attenzione ai limiti di tier e protocollo**: Basic Tier (`B1`/`B2`/`B3`) **non** supporta C2D, Device Twins, Direct Methods, IoT Edge né Device Streams! HTTPS **non** supporta Direct Methods né notifiche Desired Properties push.
3. **Verifica sempre la sintassi esatta**: nelle domande Drag-and-Drop su Message Routing (`$body.temperature > 30` richiede `contentType = application/json` e `contentEncoding = utf-8`) e sulle query ASA (`TIMESTAMP BY EventEnqueuedUtcTime`, `GROUP BY TumblingWindow(...)`), un dettaglio sintattico cambia la risposta corretta.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 1 — Azure IoT Hub & Device Communication | [MD](./docs/01_iot_hub_device_communication.md) | [Dispensa PDF](./lezioni/01_iot_hub_device_communication/dispensa_01_iot_hub_device_communication.pdf) | [Slide PDF](./lezioni/01_iot_hub_device_communication/slide_01_iot_hub_device_communication.pdf) |
| **02** | Capitolo 2 — Device Provisioning Service (DPS) & Gestione del Ciclo di Vita | [MD](./docs/02_device_provisioning_service_dps.md) | [Dispensa PDF](./lezioni/02_device_provisioning_service_dps/dispensa_02_device_provisioning_service_dps.pdf) | [Slide PDF](./lezioni/02_device_provisioning_service_dps/slide_02_device_provisioning_service_dps.pdf) |
| **03** | Capitolo 3 — Azure IoT Edge & Moduli Containerizzati | [MD](./docs/03_azure_iot_edge_containers.md) | [Dispensa PDF](./lezioni/03_azure_iot_edge_containers/dispensa_03_azure_iot_edge_containers.pdf) | [Slide PDF](./lezioni/03_azure_iot_edge_containers/slide_03_azure_iot_edge_containers.pdf) |
| **04** | Capitolo 4 — Data Processing, Azure Digital Twins & Analytics | [MD](./docs/04_data_processing_digital_twins_analytics.md) | [Dispensa PDF](./lezioni/04_data_processing_digital_twins_analytics/dispensa_04_data_processing_digital_twins_analytics.pdf) | [Slide PDF](./lezioni/04_data_processing_digital_twins_analytics/slide_04_data_processing_digital_twins_analytics.pdf) |
| **05** | Capitolo 5 — Sicurezza, Monitoraggio & Troubleshooting IoT | [MD](./docs/05_security_monitoring_troubleshooting.md) | [Dispensa PDF](./lezioni/05_security_monitoring_troubleshooting/dispensa_05_security_monitoring_troubleshooting.pdf) | [Slide PDF](./lezioni/05_security_monitoring_troubleshooting/slide_05_security_monitoring_troubleshooting.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
