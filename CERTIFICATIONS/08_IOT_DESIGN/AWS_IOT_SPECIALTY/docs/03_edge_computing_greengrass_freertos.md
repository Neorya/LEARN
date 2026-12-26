# Dominio 3 — Edge Computing con AWS IoT Greengrass v2 & FreeRTOS (20%)

## 1. Architettura di AWS IoT Greengrass v2

**AWS IoT Greengrass v2** è un runtime edge open-source e un servizio cloud per costruire, distribuire e gestire software intelligente su dispositivi edge (Linux/Windows, tipicamente ARMv7/ARM64/x86_64 con ≥ 96 MB RAM, Java JVM per il Nucleus).

```
+-------------------------------------------------------------------------+
|                    AWS IoT Greengrass v2 Core Device                    |
|                                                                         |
|  +-----------------------+    IPC Bus (Unix Socket)   +--------------+  |
|  |  Greengrass Nucleus   |<-------------------------->| Custom Comp  |  |
|  | (Lifecycle, Deploy,   |                            | (Python/Go/  |  |
|  |  MQTT Spooler, Auth)  |<---+                       |  Docker/Bin) |  |
|  +-----------+-----------+    |                       +------+-------+  |
|              |                | IPC                          | IPC      |
|              v                v                              v          |
|  +-----------------------+  +-------------------+   +----------------+  |
|  | Token Exchange Service|  |  Stream Manager   |   | ML Inference   |  |
|  | (TES -> IAM RoleAlias)|  | (Local Disk Buf ->|   | (DLR/TFLite +  |  |
|  +-----------------------+  |  Kinesis/S3/SW)   |   |  SageMaker Neo)|  |
|                             +-------------------+   +----------------+  |
|                                                                         |
|  [Local MQTT Broker (Moquette/EMQX)] <--- Client Devices (FreeRTOS/MCU) |
+-------------------------------------------------------------------------+
                                  | mTLS (8883 / 443)
                                  v
                    [AWS IoT Core / Greengrass Cloud]
```

### Greengrass v1 vs Greengrass v2 (Differenze Chiave d'Esame)

| Caratteristica | Greengrass v1 (Legacy) | Greengrass v2 (Moderno) |
|---|---|---|
| **Unità di deployment** | Greengrass Group (monolitico) | **Components** modulari versionati (SemVer) distribuiti su singoli Thing o **Thing Groups** |
| **Runtime applicativo** | Principalmente funzioni AWS Lambda | Qualsiasi eseguibile, script Python/Node/C++, **container Docker**, oppure Lambda legacy |
| **Gestione offline & spooling** | Base | **Nucleus MQTT Spooler** (buffer locale su disco/RAM), **Stream Manager** (priorità, bandwidth throttling, export diretto a Kinesis/S3/SiteWise) |
| **Comunicazione locale** | Subscription table statica | **IPC (Inter-Process Communication)** con policy di autorizzazione granulari nella Recipe |
| **Open Source & CLI locale** | Closed-source | Open-source (Apache 2.0), sviluppo/debug locale con `greengrass-cli` (`aws.greengrass.Cli`) |

---

## 2. Componenti Custom, Recipes e Deployment su Flotta

Un componente Greengrass v2 è composto da:
1. **Recipe** (YAML o JSON): metadati, dipendenze (`ComponentDependencies`), configurazione di default (`ComponentConfiguration`), permessi IPC (`accessControl`), e fasi di `Manifests.Lifecycle` (`Install`, `Run`, `Shutdown`, `Recover`).
2. **Artifacts**: binari, script, modelli ML o archivi ZIP ospitati su **Amazon S3** (il Core Device li scarica usando il **Token Exchange Service - TES**, cioè un IAM Role Alias con permessi `s3:GetObject`).

### Esempio Reale di Recipe Greengrass v2 (`com.example.TempFilter-1.0.0.yaml`)

```yaml
---
RecipeFormatVersion: "2020-01-25"
ComponentName: com.example.TempFilter
ComponentVersion: "1.0.0"
ComponentDescription: "Filtra telemetria sensori locali e pubblica anomalie su AWS IoT Core"
ComponentPublisher: ExampleCorp
ComponentConfiguration:
  DefaultConfiguration:
    thresholdCelsius: 75.0
    publishTopic: "factory/edge/alerts"
    accessControl:
      aws.greengrass.ipc.pubsub:
        "com.example.TempFilter:pubsub:1":
          policyDescription: "Consente sottoscrizione a sensori locali"
          operations:
            - "aws.greengrass#SubscribeToTopic"
            - "aws.greengrass#PublishToTopic"
          resources:
            - "local/sensors/#"
      aws.greengrass.ipc.mqttproxy:
        "com.example.TempFilter:mqttproxy:1":
          policyDescription: "Consente publish verso AWS IoT Core"
          operations:
            - "aws.greengrass#PublishToIoTCore"
          resources:
            - "factory/edge/alerts"
ComponentDependencies:
  aws.greengrass.Nucleus:
    VersionRequirement: ">=2.12.0 <3.0.0"
    DependencyType: SOFT
Manifests:
  - Platform:
      os: linux
      architecture: aarch64
    Artifacts:
      - URI: "s3://my-gg-artifacts-bucket/com.example.TempFilter/1.0.0/temp_filter.py"
        Permission:
          Read: OWNER
          Execute: OWNER
    Lifecycle:
      Run:
        RequiresPrivilege: false
        Script: "python3 -u {artifacts:path}/temp_filter.py --threshold {configuration:/thresholdCelsius} --topic {configuration:/publishTopic}"
```

### Deployment su Thing Group e Gestione Conflitti (`deploymentPolicies`)

```bash
# Creare una nuova versione di componente da recipe
aws greengrassv2 create-component-version \
  --inline-recipe fileb://com.example.TempFilter-1.0.0.yaml

# Distribuire il componente a un Thing Group con rollback automatico su fallimento
aws greengrassv2 create-deployment \
  --target-arn arn:aws:iot:eu-west-1:123456789012:thinggroup/factory-gateways-prod \
  --deployment-name "rollout-temp-filter-v1" \
  --components '{
    "com.example.TempFilter": {
      "componentVersion": "1.0.0",
      "configurationUpdate": {
        "merge": "{\"thresholdCelsius\": 82.5}"
      }
    },
    "aws.greengrass.StreamManager": {
      "componentVersion": "2.1.12"
    }
  }' \
  --deployment-policies '{
    "failureHandlingPolicy": "ROLLBACK",
    "componentUpdatePolicy": {
      "timeoutInSeconds": 60,
      "action": "NOTIFY_COMPONENTS"
    }
  }'
```

> **Trappola d'esame**:
> 1. **Componenti gestiti da AWS chiave da ricordare**:
>    - `aws.greengrass.TokenExchangeService` (TES): fornisce credenziali AWS temporanee ai componenti per accedere a S3, Kinesis, Secrets Manager.
>    - `aws.greengrass.SecretManager`: sincronizza e cifra localmente segreti da **AWS Secrets Manager** per uso offline.
>    - `aws.greengrass.ShadowManager`: sincronizza Classic/Named Shadows tra dispositivi locali e AWS IoT Core anche durante disconnessioni prolungate.
>    - `aws.greengrass.StreamManager`: gestione stream ad alto volume con persistenza su disco, priorità e export diretto verso Kinesis, S3, SiteWise (senza passare per il broker MQTT di IoT Core!).
>    - `aws.greengrass.clientdevices.Auth` + `aws.greengrass.clientdevices.mqtt.Moquette`: trasforma il Core Device in un **broker MQTT locale** per dispositivi MCU/FreeRTOS connessi in LAN senza accesso diretto a Internet.
> 2. Se un dispositivo appartiene a **due Thing Groups** con deployment in conflitto su una stessa versione di componente, Greengrass applica la risoluzione basata sulle dipendenze o fa fallire il deployment se incompatibile; per la configurazione, `merge` aggiorna solo le chiavi specificate, `reset` ripristina i valori di default della recipe.

---

## 3. Machine Learning Inference su Edge con Greengrass v2

Quando servono latenze sub-100ms (es. computer vision su linea di produzione per rilevamento difetti) o la banda verso il cloud è limitata/costosa, si esegue l'inferenza direttamente sul Core Device:
1. **Training nel cloud**: Amazon SageMaker addestra il modello (PyTorch, TensorFlow, ONNX).
2. **Compilazione per target hardware**: **Amazon SageMaker Neo** ottimizza il modello per l'architettura edge specifica (es. NVIDIA Jetson, Raspberry Pi ARM64, Intel Atom) producendo artefatti per **DLR (Deep Learning Runtime)** o **TensorFlow Lite**.
3. **Packaging & Deployment**: si separano il **Model Component** (artefatto modello su S3, es. `com.example.DefectModel`) e l'**Inference Component** (codice Python/C++ che carica il modello via dipendenza). In questo modo si può aggiornare il modello ML senza ridistribuire il codice applicativo!
4. **Feedback Loop (Active Learning)**: le immagini con bassa confidenza (`confidence < 0.70`) vengono inviate a S3 tramite **Stream Manager** per ri-etichettatura e ri-addestramento periodico su SageMaker.

---

## 4. FreeRTOS su Microcontrollori (MCU) & OTA Updates

**FreeRTOS** è un sistema operativo real-time open-source (licenza MIT) progettato per **microcontrollori (MCU)** a bassissimo consumo e memoria limitata (decine di KB di RAM, es. ESP32, STM32, NXP, TI), dove Greengrass v2 non può girare.

### Librerie AWS IoT per FreeRTOS (Modular LTS)
- **coreMQTT** & **coreMQTT-Agent**: client MQTT 3.1.1 thread-safe a basso footprint.
- **corePKCS11**: astrazione crittografica per interfacciarsi con **Hardware Security Modules / Secure Elements** (es. ATECC608A, TrustZone) in modo che la chiave privata TLS non sia mai esposta in RAM.
- **Device Shadow Library** & **AWS IoT Jobs Library**.
- **AWS IoT Fleet Provisioning Library** (onboarding da fabbrica).
- **AWS IoT Over-the-Air (OTA) Update Library**: download affidabile del firmware firmato digitalmente.

### Flusso OTA sicuro su FreeRTOS con AWS Signer
1. Lo sviluppatore carica il binario firmware (`.bin`) su **Amazon S3**.
2. **AWS Signer** firma crittograficamente il firmware con un profilo di firma (`ECDSA-SHA256` o `RSA-SHA256`) la cui chiave pubblica è già memorizzata nella flash protetta del MCU.
3. Si crea un **OTA Update** (che internamente crea un **AWS IoT Job** e un **AWS IoT Stream** per trasferire il file a blocchi su MQTT o via URL presigned HTTPS).
4. Il MCU scarica i blocchi nella **partizione flash inattiva (Dual-Bank / A-B partitioning)**, verifica la firma digitale tramite PKCS#11 e riavvia nella nuova partizione.
5. **Self-Test & Automatic Rollback**: al primo avvio del nuovo firmware, il bootloader avvia un watchdog; se il nuovo firmware non riesce a connettersi ad AWS IoT Core e a confermare lo stato `SUCCEEDED`, il bootloader effettua automaticamente **rollback alla partizione precedente funzionante**.

```bash
# Creare un OTA Update per flotta FreeRTOS con AWS Signer via MQTT
aws iot create-ota-update \
  --ota-update-id ota-stm32-v2-1-0 \
  --targets arn:aws:iot:eu-west-1:123456789012:thinggroup/stm32-sensors-canary \
  --protocols MQTT HTTP \
  --target-selection CONTINUOUS \
  --files '[{
    "fileName": "firmware_v2.1.0.bin",
    "fileVersion": "2.1.0",
    "fileLocation": {
      "s3Location": {
        "bucket": "my-firmware-releases",
        "key": "stm32/firmware_v2.1.0.bin",
        "version": "1"
      }
    },
    "codeSigning": {
      "startSigningJobParameter": {
        "signingProfileName": "STM32_ECDSA_Profile",
        "destination": {
          "s3Destination": { "bucket": "my-firmware-signed" }
        }
      }
    }
  }]' \
  --role-arn arn:aws:iam::123456789012:role/IoTOTAUpdateRole
```

### Quando usare Greengrass v2 vs FreeRTOS vs AWS IoT Device SDK

| Scenario | Scelta Corretta |
|---|---|
| MCU con 256 KB RAM, alimentazione a batteria, sensore di temperatura con OTA sicuro | **FreeRTOS** (+ coreMQTT, corePKCS11, OTA library) |
| Gateway industriale Linux (Raspberry Pi / IPC), inferenza ML locale, buffer offline da GB, aggregation di 50 sensori Modbus/OPC-UA | **AWS IoT Greengrass v2** |
| Dispositivo Linux connesso direttamente al cloud che deve solo pubblicare MQTT/Shadow senza orchestrazione edge o ML locale | **AWS IoT Device SDK v2** (Python, C++, Java, JS) |
