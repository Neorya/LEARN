# Dominio 4 — Industrial IoT, Fleet Management & Observability (16%)

## 1. AWS IoT SiteWise (Industrial IoT & OPC-UA)

**AWS IoT SiteWise** è il servizio gestito progettato per raccogliere, modellare, archiviare e visualizzare dati provenienti da impianti industriali (fabbriche, turbine eoliche, raffinerie, linee di assemblaggio) tramite protocolli OT come **OPC-UA**, **Modbus TCP** ed **EtherNet/IP**.

```
[PLC / SCADA / Historian (OPC-UA)]
               |
               v
+---------------------------------------+
|  AWS IoT SiteWise Edge Gateway        |  <-- gira come componente su Greengrass v2
|  (Data Collector + Local Processing)  |      (buffer locale se WAN offline)
+------------------+--------------------+
                   | HTTPS / MQTT (Stream Manager)
                   v
+---------------------------------------+
|         AWS IoT SiteWise Cloud        |
|  - Asset Models & Hierarchies         |
|  - Measurements, Attributes,          |
|    Transforms & Metrics (OEE, Avg)    |
|  - Hot / Cold Storage Tiering (S3)    |
+-------+-----------------------+-------+
        |                       |
        v                       v
 [SiteWise Monitor /      [AWS IoT TwinMaker /
  Amazon Managed Grafana]  IoT Events / IoT Core]
```

### I 4 Tipi di Proprietà negli Asset Models di SiteWise
1. **Attributes**: dati statici o raramente modificati (es. `SerialNumber`, `Manufacturer`, `RatedPowerKW`).
2. **Measurements**: flussi raw provenienti dai sensori/OPC-UA (es. `TempCelsius`, `MotorRPM`).
3. **Transforms**: formule matematiche punto-per-punto applicate in real-time ai measurement (es. conversione `temp_f = temp_c * 1.8 + 32`).
4. **Metrics**: aggregazioni su finestre temporali (es. `avg(TempCelsius)` ogni 5 minuti, calcolo **OEE — Overall Equipment Effectiveness**) che possono aggregare anche i dati degli **asset figli** tramite **Hierarchies** (es. `Factory -> ProductionLine -> CNC_Machine`).

```bash
# Creare un Asset Model industriale in AWS IoT SiteWise
aws iotsitewise create-asset-model \
  --asset-model-name "WindTurbineModel" \
  --asset-model-properties '[
    {
      "name": "BladeRPM",
      "dataType": "DOUBLE",
      "unit": "RPM",
      "type": { "measurement": {} }
    },
    {
      "name": "AvgRPM_5m",
      "dataType": "DOUBLE",
      "unit": "RPM",
      "type": {
        "metric": {
          "expression": "avg(rpm)",
          "variables": [{ "name": "rpm", "value": { "propertyId": "BladeRPM" } }],
          "window": { "tumbling": { "interval": "5m" } }
        }
      }
    }
  ]'
```

> **Trappola d'esame**:
> - Per visualizzare dashboard industriali per operatori di stabilimento **senza scrivere codice frontend** e autenticati via IAM Identity Center (SSO), usa **AWS IoT SiteWise Monitor** (Portals) oppure **Amazon Managed Grafana** con plugin nativo SiteWise.
> - Per gemelli digitali **3D** che combinano dati SiteWise + video Kinesis Video Streams + modelli CAD/Matterport, la risposta è **AWS IoT TwinMaker**.

---

## 2. AWS IoT FleetWise (Automotive & Connected Vehicles)

**AWS IoT FleetWise** è specializzato per flotte di veicoli connessi (automotive, camion, flotte agricole) che generano enormi volumi di segnali sul bus **CAN (Controller Area Network) / OBD-II / SOME/IP**:
- **Edge Agent for AWS IoT FleetWise**: gira sul gateway/telematica di bordo e **decodifica i frame binari CAN** usando file **DBC (Database CAN)** caricati nel cloud.
- **Signal Catalog**: vocabolario standardizzato (basato su **COVESA VSS — Vehicle Signal Specification**, es. `Vehicle.Speed`, `Vehicle.Powertrain.TractionBattery.StateOfCharge`).
- **Campaigns (Intelligent Data Collection)**: invece di inviare tutta la telemetria CAN in continuo (costosissimo su rete cellulare 4G/5G!), definisce **raccolta condizionale (Condition-based)** — es. "invia 30 secondi di dati ad alta frequenza *solo quando* `BrakePressure > 80% AND ABS_Active == true`".
- Destinazioni supportate: **Amazon Timestream**, **Amazon S3** (Parquet/JSON), **Amazon Managed Streaming for Apache Kafka (MSK)**.

---

## 3. AWS IoT Device Management: Jobs, Fleet Indexing & Secure Tunneling

### AWS IoT Jobs per Rollout OTA e Comandi Remoti su Scala
Un **IoT Job** definisce operazioni remote (es. aggiornamento firmware, riavvio, rotazione certificati, esecuzione script) verso singoli Thing o **Thing Groups** (Static o Dynamic).

| Parametro Job | Opzioni & Comportamento |
|---|---|
| **`targetSelection`** | `SNAPSHOT` (eseguito una volta sui membri attuali del gruppo, poi termina) vs **`CONTINUOUS`** (rimane attivo e si applica automaticamente anche a nuovi device che entrano nel Dynamic Thing Group!) |
| **`jobExecutionsRolloutConfig`** | Controlla la velocità del rollout: `maximumPerMinute` oppure **`exponentialRate`** (`baseRatePerMinute`, `incrementFactor`, `rateIncreaseCriteria`) per **canary / phased rollout** |
| **`abortConfig`** | Interrompe automaticamente l'intero rollout se la percentuale di fallimenti supera una soglia (es. `failureType: FAILED`, `thresholdPercentage: 5.0`, `minNumberOfExecutedThings: 20`) |
| **`timeoutConfig`** | `inProgressTimeoutInMinutes`: marca l'esecuzione come `TIMED_OUT` se il device non aggiorna lo stato entro N minuti |
| **Presigned S3 URLs** | Inserendo `${aws:iot:s3-presigned-url:https://s3.region.amazonaws.com/bucket/key}` nel Job Document, AWS genera URL temporanei al volo per ogni dispositivo senza dare credenziali S3 permanenti |

```bash
# Creare un IoT Job CONTINUOUS con rollout esponenziale e abort automatico
aws iot create-job \
  --job-id firmware-rollout-2026-q4 \
  --targets arn:aws:iot:eu-west-1:123456789012:thinggroup/outdated-firmware-v1 \
  --document-source https://s3.eu-west-1.amazonaws.com/my-jobs-bucket/ota-doc.json \
  --target-selection CONTINUOUS \
  --job-executions-rollout-config '{
    "exponentialRate": {
      "baseRatePerMinute": 50,
      "incrementFactor": 2.0,
      "rateIncreaseCriteria": { "numberOfSucceededThings": 100 }
    }
  }' \
  --abort-config '{
    "criteriaList": [{
      "failureType": "FAILED",
      "action": "CANCEL",
      "thresholdPercentage": 5.0,
      "minNumberOfExecutedThings": 50
    }]
  }' \
  --timeout-config '{"inProgressTimeoutInMinutes": 30}'
```

### Fleet Indexing & Fleet Hub
- **Fleet Indexing**: indicizza in near real-time Registry (attributi, Thing Groups), Device Shadows, **Device Connectivity** (`connectivity.connected:true`), e **Device Defender violations**. Abilita ricerche complesse (`search-index`), aggregazioni (`get-statistics`, `get-cardinality`, `get-percentiles`) e i **Dynamic Thing Groups**.
- **Secure Tunneling**: crea un tunnel bidirezionale cifrato TLS tramite un proxy gestito AWS per fare **SSH / RDP / VNC** su dispositivi dietro **firewall NAT aziendali** senza aprire porte in ingresso sul firewall locale! Il device riceve il token via topic riservato `$aws/things/<thingName>/tunnels/notify` e apre una connessione in uscita sulla porta `443`.

---

## 4. AWS IoT Events & Observability (CloudWatch)

### AWS IoT Events (Macchine a Stati Finiti Gestite)
**AWS IoT Events** rileva pattern complessi e guasti provenienti da più sensori/sorgenti utilizzando **Detector Models** (macchine a stati finiti — FSM):
- **Inputs**: schemi JSON che ricevono dati da IoT Core Rules, SiteWise, o API `BatchPutMessage`.
- **Detector Model**: definisce **States** (es. `Normal`, `Warning`, `Critical`), **Events** (`onEnter`, `onInput`, `onExit`), **Timers** (es. "se resta in stato `Warning` per > 10 minuti senza tornare normale, transita a `Critical`") e **Actions** (SNS, Lambda, IoT Core Republish, DynamoDB, SQS, **Alarm Models**).
- Ogni `keyValue` (es. `motorId`) istanzia automaticamente un **Detector** isolato con il proprio stato e timer!

> **Trappola d'esame**: Quando lo scenario chiede di generare un allarme **solo se una condizione persiste per N minuti** (es. "temperatura > 90°C per 3 letture consecutive o per 15 minuti continui") o di tracciare transizioni di stato stateful (`Normal -> Overheating -> Shutdown`) per migliaia di macchinari, scegli **AWS IoT Events** (non una semplice IoT Core Rule, che è stateless!).

### Observability con Amazon CloudWatch
- **AWS IoT Core Logging** (`set-v2-logging-options`): invia log JSON strutturati a **CloudWatch Logs** (`AWSIotLogsV2`) con livelli `ERROR`, `WARN`, `INFO`, `DEBUG`. È possibile impostare un livello globale `WARN` e attivare `DEBUG` **solo per un singolo Thing Group** (`set-v2-logging-level --target-type THING_GROUP`) per fare troubleshooting senza esplodere i costi CloudWatch!
- **Metriche CloudWatch chiave**:
  - `Connect.AuthError` / `Connect.ClientError`: picchi indicano certificati scaduti/revocati o policy errate.
  - `RuleMessageThrottled` / `Failure`: indica downstream lento o permessi IAM mancanti sulla Rule.
  - `PublishIn.Throttle`: dispositivo che supera i limiti di rate per connessione (default 100 msg/sec per connessione).
- **Lifecycle Events**: AWS IoT Core pubblica automaticamente su `$aws/events/presence/connected/<clientId>` e `disconnected/<clientId>` (utile per audit o aggiornare lo stato di connettività in DynamoDB).
