# AWS IoT Architecture & Specialty Engineering (Amazon Web Services)

Percorso completo, autosufficiente e orientato alla progettazione enterprise per **AWS IoT Architecture & Specialty Engineering** su ecosistema Amazon Web Services: **AWS IoT Core**, **AWS IoT Device Management**, **AWS IoT Greengrass v2**, **FreeRTOS**, **AWS IoT SiteWise**, **AWS IoT FleetWise**, **AWS IoT Events** e **AWS IoT Device Defender**.

---

## Scheda Ufficiale Percorso & Esame

| Parametro | Dettaglio |
|---|---|
| **Denominazione** | AWS IoT Architecture & Specialty Engineering (Specialty Track / AWS IoT Specialty Blueprint) |
| **Codice di riferimento** | `AWS-IOT-ARCH-SPEC` (allineato al blueprint AWS Certified Specialty & AWS IoT Competency) |
| **Ente erogatore** | Amazon Web Services (AWS Training and Certification) |
| **Durata esame** | 170 minuti (2h 50m) |
| **Formato e numero domande** | 65 domande (Multiple Choice, Multiple Response, scenari architetturali complessi e troubleshooting) |
| **Passing Score** | 750 / 1000 (scaled score) |
| **Prerequisiti consigliati** | Esperienza pratica ≥ 2 anni con AWS Core (IAM, VPC, Lambda, Kinesis, DynamoDB, S3, KMS), protocolli MQTT/TLS/X.509, Linux embedded e basi RTOS |
| **Validità certificazione** | 3 anni |
| **Lingue ufficiali** | Inglese (terminologia tecnica ufficiale mantenuta integralmente in questo corso) |

---

## Domini Ufficiali e Struttura del Corso

| # | Dominio Ufficiale | Peso % | Modulo Tecnico | Argomenti Chiave |
|---|---|---|---|---|
| **1** | **AWS IoT Core, Connettività & Provisioning** | **24%** | [01_iot_core_connettivita_provisioning.md](docs/01_iot_core_connettivita_provisioning.md) | MQTT 3.1.1/5.0, HTTPS, WebSockets, Custom Domains, X.509 mTLS, Custom Authorizers, Fleet Provisioning (By Claim / Trusted User), JITP/JITR, IoT Policies, Policy Variables, Thing Groups |
| **2** | **Device Shadow, Rules Engine & Data Pipeline** | **22%** | [02_device_shadow_rules_engine_pipeline.md](docs/02_device_shadow_rules_engine_pipeline.md) | Classic vs Named Shadows, topic riservati `$aws/things/...`, `desired`/`reported`/`delta`, SQL Rules Engine, funzioni SQL, Error Actions, integrazione Kinesis, Timestream, S3, DynamoDB, Lambda, SQS/SNS |
| **3** | **Edge Computing: Greengrass v2 & FreeRTOS** | **20%** | [03_edge_computing_greengrass_freertos.md](docs/03_edge_computing_greengrass_freertos.md) | Architettura Greengrass v2, Nucleus, Componenti Custom & Recipes, Deployment su Thing Groups, IPC Pub/Sub & Stream Manager, ML Inference su Edge, FreeRTOS MQTT/Shadow/OTA Jobs |
| **4** | **Industrial IoT, Fleet Management & Observability** | **16%** | [04_industrial_iot_fleet_observability.md](docs/04_industrial_iot_fleet_observability.md) | AWS IoT SiteWise (OPC-UA, Edge Gateway, Asset Models, Hierarchies, Portal), AWS IoT FleetWise (CAN/OBD-II, Signal Catalog), IoT Jobs (OTA rollouts, abort/timeout), IoT Events, Fleet Indexing, CloudWatch Logs/Metrics |
| **5** | **Sicurezza IoT con Device Defender & Well-Architected** | **18%** | [05_sicurezza_device_defender_well_architected.md](docs/05_sicurezza_device_defender_well_architected.md) | Device Defender Audit (15+ check automatici), Detect (Rule-based & ML Security Profiles), Mitigation Actions, rotazione/revoca certificati X.509, KMS/CloudHSM, Well-Architected IoT Lens |

---

## Laboratori Pratici (`labs/`)

Tutti i laboratori sono riproducibili localmente in `/tmp/...` con certificati X.509 reali, simulazioni MQTT/JSON, template CloudFormation/CLI AWS reali e verifiche automatizzate:

1. **[Lab 01 — AWS IoT Core: PKI X.509, Provisioning (JITP/Claim) & Least-Privilege IoT Policies](labs/lab01_iot_core_provisioning_policies/README.md)**
   - Generazione CA custom e certificati dispositivo con OpenSSL, costruzione template Fleet Provisioning & JITP, validazione policy JSON con Policy Variables (`${iot:Connection.Thing.ThingName}`).
2. **[Lab 02 — Device Shadow State Machine, SQL Rules Engine & Data Pipeline Routing](labs/lab02_shadow_rules_engine_pipeline/README.md)**
   - Simulazione ciclo di vita Named Shadow (`desired`/`reported`/`delta`), scrittura e test locale di regole SQL IoT Rules Engine (filtri, `encode()`, `topic()`, `timestamp()`), routing multi-destinazione con Error Action.
3. **[Lab 03 — Greengrass v2 Custom Component Recipe, OTA Job Document & Device Defender Audit/Detect](labs/lab03_greengrass_v2_device_defender/README.md)**
   - Creazione di una recipe Greengrass v2 con IPC e Stream Manager, configurazione di un IoT Job OTA con rollout esponenziale e criteri di abort, definizione di un Security Profile ML di Device Defender e Mitigation Action.

---

## Preparazione Esame & Materiali

- **Mock Exam Completo (20 scenari ad alta difficoltà con soluzioni dettagliate)**:
  [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF stampabile (tabelle comparative, cheat sheet CLI/MQTT/SQL, checklist pre-esame)**:
  [AWS_IOT_SPECIALTY_Study_Guide.pdf](./AWS_IOT_SPECIALTY_Study_Guide.pdf) (sorgente LaTeX: [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (6 Settimane)

| Settimana | Focus | Attività Pratiche | Obiettivo |
|---|---|---|---|
| **Settimana 1** | Dominio 1 (IoT Core, Connettività & Provisioning) | Studio `01_...md` + **Lab 01** | Padroneggiare mTLS, ALPN porta 443, JITP vs JITR vs Fleet Provisioning, IoT Policy evaluation |
| **Settimana 2** | Dominio 2 (Device Shadow & Rules Engine) | Studio `02_...md` + **Lab 02** | Dominare Named Shadows, topic `$aws/...`, SQL Rules Engine e scelta storage (Timestream vs DynamoDB vs S3 vs Kinesis) |
| **Settimana 3** | Dominio 3 (Greengrass v2 & FreeRTOS) | Studio `03_...md` + **Lab 03 (parte 1)** | Comprendere Recipes, Nucleus, IPC, Stream Manager, ML su Edge e OTA su MCU FreeRTOS |
| **Settimana 4** | Dominio 4 (SiteWise, FleetWise, Jobs, Events) | Studio `04_...md` + **Lab 03 (parte 2)** | Progettare pipeline OPC-UA, rollout OTA sicuri con `JobExecutionsRolloutConfig`, Detector Models |
| **Settimana 5** | Dominio 5 (Device Defender & Well-Architected) | Studio `05_...md` + **Lab 03 (parte 3)** | Configurare Audit, ML Detect, Mitigation Actions, revoca certificati e best practice IoT Lens |
| **Settimana 6** | Ripasso, Mock Exam & Study Guide PDF | `MOCK_EXAM_CON_SOLUZIONI.md` + `AWS_IOT_SPECIALTY_Study_Guide.pdf` | Raggiungere ≥ 85% al Mock Exam analizzando ogni distrattore errato |

### Strategia d'Esame
1. **Identifica i vincoli nascosti nello scenario**: firewall aziendale solo porta 443 (usa MQTT over TLS con ALPN `x-amzn-mqtt-ca` o WebSockets SigV4), MCU con poca RAM (FreeRTOS, non Greengrass), connettività intermittente in fabbrica (Greengrass v2 + Stream Manager o SiteWise Edge), flotta da 500k dispositivi con certificati di fabbrica (Fleet Provisioning by Claim o JITP).
2. **Distinzioni classiche ad alta frequenza**:
   - **JITP vs JITR**: JITP usa un *provisioning template* dichiarativo senza Lambda; JITR richiede una IoT Rule sul topic `$aws/events/certificates/registered/<caCertId>` + Lambda per logica custom (es. check ERP/whitelist).
   - **Classic vs Named Shadow**: Classic è 1 per Thing (max 8 KB); Named consente più shadow indipendenti per sottosistema (es. `firmware`, `telemetry`, `hvac`).
   - **IoT Core Rule vs Kinesis Data Streams**: una Rule può instradare direttamente a Lambda/DynamoDB/Timestream, ma per burst ad altissimo throughput, replay e consumer multipli conviene `Kinesis Data Streams` o `Firehose`.
   - **Device Defender Audit vs Detect**: Audit verifica *configurazioni statiche* (certificati condivisi, policy permissive, scadenze); Detect monitora *comportamento runtime* (metriche cloud-side e device-side, anomalie ML).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1 — AWS IoT Core, Connettività & Provisioning (24%) | [MD](./docs/01_iot_core_connettivita_provisioning.md) | [Dispensa PDF](./lezioni/01_iot_core_connettivita_provisioning/dispensa_01_iot_core_connettivita_provisioning.pdf) | [Slide PDF](./lezioni/01_iot_core_connettivita_provisioning/slide_01_iot_core_connettivita_provisioning.pdf) |
| **02** | Dominio 2 — Device Shadow, Rules Engine & Data Pipeline (22%) | [MD](./docs/02_device_shadow_rules_engine_pipeline.md) | [Dispensa PDF](./lezioni/02_device_shadow_rules_engine_pipeline/dispensa_02_device_shadow_rules_engine_pipeline.pdf) | [Slide PDF](./lezioni/02_device_shadow_rules_engine_pipeline/slide_02_device_shadow_rules_engine_pipeline.pdf) |
| **03** | Dominio 3 — Edge Computing con AWS IoT Greengrass v2 & FreeRTOS (20%) | [MD](./docs/03_edge_computing_greengrass_freertos.md) | [Dispensa PDF](./lezioni/03_edge_computing_greengrass_freertos/dispensa_03_edge_computing_greengrass_freertos.pdf) | [Slide PDF](./lezioni/03_edge_computing_greengrass_freertos/slide_03_edge_computing_greengrass_freertos.pdf) |
| **04** | Dominio 4 — Industrial IoT, Fleet Management & Observability (16%) | [MD](./docs/04_industrial_iot_fleet_observability.md) | [Dispensa PDF](./lezioni/04_industrial_iot_fleet_observability/dispensa_04_industrial_iot_fleet_observability.pdf) | [Slide PDF](./lezioni/04_industrial_iot_fleet_observability/slide_04_industrial_iot_fleet_observability.pdf) |
| **05** | Dominio 5 — Sicurezza IoT con Device Defender & Well-Architected (18%) | [MD](./docs/05_sicurezza_device_defender_well_architected.md) | [Dispensa PDF](./lezioni/05_sicurezza_device_defender_well_architected/dispensa_05_sicurezza_device_defender_well_architected.pdf) | [Slide PDF](./lezioni/05_sicurezza_device_defender_well_architected/slide_05_sicurezza_device_defender_well_architected.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
