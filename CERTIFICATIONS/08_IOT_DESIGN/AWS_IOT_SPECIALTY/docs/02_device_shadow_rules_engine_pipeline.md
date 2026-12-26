# Dominio 2 — Device Shadow, Rules Engine & Data Pipeline (22%)

## 1. AWS IoT Device Shadow Service

Il **Device Shadow** è un documento JSON persistente memorizzato nel cloud che rappresenta lo stato corrente (**reported**) e lo stato desiderato (**desired**) di un dispositivo, consentendo ad applicazioni e utenti di interagire con il dispositivo anche quando è **offline**.

### Classic Shadow vs Named Shadows

| Caratteristica | Classic (Unnamed) Shadow | Named Shadows |
|---|---|---|
| **Numero per Thing** | 1 solo per Thing | Molteplici per Thing (es. `hvac`, `firmware`, `diagnostics`) |
| **Dimensione massima documento** | 8 KB (default, estendibile fino a 30 KB su richiesta) | 8 KB per ciascuna Named Shadow |
| **Granularità controllo accessi** | Unica IoT Policy su tutto lo stato | IoT Policy granulari per singolo nome shadow |
| **Topic MQTT base** | `$aws/things/<thingName>/shadow/...` | `$aws/things/<thingName>/shadow/name/<shadowName>/...` |
| **Caso d'uso** | Dispositivi semplici (lampadina, sensore) | Dispositivi complessi (veicoli, macchinari industriali) con sottosistemi indipendenti per ridurre traffico MQTT e conflitti di versioning |

### Struttura del Documento Shadow e Ciclo di Vita (`desired` / `reported` / `delta`)

```json
{
  "state": {
    "desired": {
      "targetTemp": 22,
      "mode": "eco"
    },
    "reported": {
      "targetTemp": 20,
      "mode": "eco"
    },
    "delta": {
      "targetTemp": 22
    }
  },
  "metadata": {
    "desired": { "targetTemp": { "timestamp": 1733270400 } },
    "reported": { "targetTemp": { "timestamp": 1733270350 } }
  },
  "version": 14,
  "timestamp": 1733270401
}
```

### Topic MQTT Riservati del Device Shadow

| Topic (prefisso `$aws/things/<thingName>/shadow` o `.../shadow/name/<shadowName>`) | Direzione | Funzione |
|---|---|---|
| `.../update` | Publish (App o Device) | Aggiorna `desired` (da App) o `reported` (da Device). Supporta `version` per **optimistic locking** |
| `.../update/accepted` | Subscribe | Conferma aggiornamento accettato |
| `.../update/rejected` | Subscribe | Errore (es. `409 Version conflict`, `400 Invalid JSON`, `413 Payload too large`) |
| `.../update/delta` | Subscribe (Device) | Pubblicato automaticamente da AWS **solo** quando `desired != reported`. Contiene solo le chiavi divergenti |
| `.../update/documents` | Subscribe (App/Rules) | Pubblica lo snapshot completo `previous` + `current` ad ogni modifica |
| `.../get` | Publish (payload vuoto) | Richiede lo stato completo corrente (usato dal device al boot/riconnessione) |
| `.../get/accepted` / `.../get/rejected` | Subscribe | Risposta con il documento shadow completo |
| `.../delete` | Publish | Elimina l'intero documento shadow (per rimuovere una singola chiave si imposta il valore a `null` in `update`) |

> **Trappola d'esame**:
> 1. Per cancellare un singolo attributo dallo Shadow **non** usare `/delete` (che cancella l'intero shadow), ma pubblica un `/update` con `"attributo": null`.
> 2. Se due applicazioni aggiornano contemporaneamente lo stesso Shadow, si previene la race condition passando `"version": <n>` nel payload di `/update`: AWS restituisce **HTTP/MQTT 409 Conflict** su `/update/rejected` se la versione è cambiata.
> 3. I topic riservati che iniziano con `$aws/` sono gestiti dal broker, ma **richiedono comunque autorizzazione esplicita nella IoT Policy** (`iot:Publish`, `iot:Subscribe`, `iot:Receive`).

```bash
# Aggiornare una Named Shadow via AWS CLI (data plane)
aws iot-data update-thing-shadow \
  --thing-name pump-001 \
  --shadow-name motor-config \
  --cli-binary-format raw-in-base64-out \
  --payload '{"state":{"desired":{"rpm":1800,"enabled":true}}}' \
  /tmp/shadow_resp.json
```

---

## 2. AWS IoT Rules Engine (SQL)

Il **Rules Engine** valuta i messaggi in ingresso sul Message Broker tramite una sintassi **SQL-like** (versione `2016-03-23` consigliata) e instrada i dati verso oltre 15 servizi AWS senza gestire server.

```
[MQTT Topic: factory/line1/sensor42/telemetry]
                      |
                      v
+--------------------------------------------------------+
|              AWS IoT Rules Engine (SQL)                |
|  SELECT temp, topic(2) AS line, timestamp() AS ts      |
|  FROM 'factory/+/+/telemetry'                          |
|  WHERE temp > 85                                       |
+-------+---------------------+------------------+-------+
        | (Action 1)          | (Action 2)       | (Error Action)
        v                     v                  v
  [Amazon Timestream]   [Amazon SNS Alert]   [SQS DLQ / S3]
```

### Funzioni SQL Critiche per l'Esame

| Funzione SQL | Descrizione & Esempio |
|---|---|
| `topic(n)` | Estrae l'n-esimo segmento del topic (1-indexed). Es. su `site/milan/pump01`: `topic(2)` = `'milan'` |
| `clientid()` | Restituisce il Client ID MQTT del dispositivo mittente |
| `timestamp()` | Restituisce il timestamp epoch in millisecondi del Rules Engine |
| `encode(value, 'base64')` / `decode()` | Codifica/decodifica payload binari (es. Protobuf, CBOR, LoRaWAN payload raw) |
| `get_thing_shadow(thingName, roleArn)` | **Arricchimento inline**: legge lo Shadow del dispositivo durante la valutazione della Rule |
| `get_dynamodb(tableName, partitionKeyName, partitionKeyValue, roleArn)` | Arricchisce il messaggio con metadati statici da DynamoDB (es. soglia di allarme specifica del cliente) |
| `aws_lambda(functionArn, inputJson)` | Chiama una Lambda sincrona inline per trasformazioni complesse |
| `get_user_properties(key)` | Legge le **MQTT 5.0 User Properties** dal pacchetto MQTT |
| `substring()`, `regexp_matches()`, `cast()` | Manipolazione stringhe e type casting |

### Esempio di IoT Rule Reale con Error Action

```json
{
  "sql": "SELECT clientid() AS device_id, topic(2) AS plant, temperature, vibration, timestamp() AS ingest_ts FROM 'plants/+/sensors/telemetry' WHERE temperature > 80 AND isUndefined(test_mode)",
  "awsIotSqlVersion": "2016-03-23",
  "description": "Instrada anomalie termiche verso Timestream e Kinesis con Error Action su SQS",
  "ruleDisabled": false,
  "actions": [
    {
      "timestream": {
        "roleArn": "arn:aws:iam::123456789012:role/IoTRuleTimestreamRole",
        "databaseName": "IndustrialTelemetry",
        "tableName": "SensorMetrics",
        "dimensions": [
          { "name": "device_id", "value": "${clientid()}" },
          { "name": "plant", "value": "${topic(2)}" }
        ],
        "timestamp": { "value": "${timestamp()}", "unit": "MILLISECONDS" }
      }
    },
    {
      "kinesis": {
        "roleArn": "arn:aws:iam::123456789012:role/IoTRuleKinesisRole",
        "streamName": "iot-high-temp-stream",
        "partitionKey": "${clientid()}"
      }
    }
  ],
  "errorAction": {
    "sqs": {
      "roleArn": "arn:aws:iam::123456789012:role/IoTRuleSQSRole",
      "queueUrl": "https://sqs.eu-west-1.amazonaws.com/123456789012/iot-rules-dlq",
      "useBase64": false
    }
  }
}
```

```bash
# Creare la Topic Rule via AWS CLI
aws iot create-topic-rule \
  --rule-name high-temp-routing \
  --topic-rule-payload file://rule-payload.json
```

> **Trappola d'esame**:
> 1. **Substitution Templates** (`${clientid()}`, `${topic(2)}`, `${temperature}`) si usano nei parametri delle **Actions** (es. S3 key, Kinesis `partitionKey`, DynamoDB key), mentre nella clausola `SELECT` si usa la sintassi SQL normale (`clientid()`, `topic(2)`).
> 2. Se una Rule fallisce (es. throttling DynamoDB, permessi IAM errati, payload non JSON), senza **Error Action** il messaggio viene **scartato silenziosamente** dopo i retry! Configura sempre una `errorAction` (verso SQS, S3, SNS o CloudWatch Logs).
> 3. **Republish Action**: consente a una Rule di ripubblicare su un altro topic MQTT (es. arricchito o filtrato). Attenzione a **non creare loop infiniti** (il topic destinazione non deve fare match con la clausola `FROM` della stessa Rule).
> 4. **Basic Ingest**: pubblicando su `$aws/rules/<ruleName>/<topic>` si bypassa completamente il Message Broker (niente costi di messaging broker, niente subscribe possibili), riducendo drasticamente i costi per ingestion pura verso S3/Kinesis/Timestream.

---

## 3. Progettazione della Data Pipeline IoT su AWS ("Quando usare X vs Y")

La scelta del servizio downstream collegato al Rules Engine è uno dei temi più testati all'esame.

| Servizio Downstream | Quando Usarlo | Limiti / Attenzione |
|---|---|---|
| **Amazon Kinesis Data Streams (KDS)** | Streaming real-time ad altissimo throughput, **multiple consumers** (Lambda, Flink/Managed Service for Apache Flink, EC2), **replay** dei dati (fino a 365 gg), ordinamento garantito per `partitionKey` (`${clientid()}`) | Richiede gestione shard (o modalità On-Demand). Usa `partitionKey` ad alta cardinalità per evitare hot shards |
| **Amazon Data Firehose** | Delivery **serverless/zero-ops** verso **S3** (con conversione automatica in **Parquet/ORC** e compressione GZIP/Snappy), Redshift, OpenSearch | Near real-time (buffer minimo 60s o 1 MB, ora fino a 0s/1s su alcuni target, ma non sub-millisecondo); niente replay |
| **Amazon Timestream** | Database **time-series** gestito per telemetria IoT, query temporali (`INTERPOLATE`, `BIN`), tiering automatico Memory Store -> Magnetic Store | Non adatto a join relazionali complessi o aggiornamenti frequenti di record storici |
| **Amazon DynamoDB** | Lookup a bassa latenza (< 10 ms) di **stato corrente**, metadati dispositivo, configurazioni, o tabella **DynamoDBv2 Action** (mappa automaticamente colonne JSON) | Evitare per analytics su anni di serie storiche (costoso fare scan); attenzione a Partition Key hot |
| **Amazon S3 (direct Action)** | Salvataggio di singoli file/eventi rari o payload binari/immagini | **Anti-pattern** per alta frequenza (genera milioni di tiny files -> usa **Firehose** per aggregare!) |
| **AWS Lambda** | Trasformazioni leggere, orchestrazione, chiamate API esterne | Attenzione a **concurrency limits** durante picchi (thundering herd): interporre **SQS** o **Kinesis** come buffer |
| **AWS IoT Analytics** | *(Nota: in fase di deprecazione/manutenzione legacy su AWS; preferire **Data Firehose + S3 + Glue + Athena + QuickSight** o **Timestream** per nuove architetture)* | Scegliere solo se esplicitamente richiesto da scenari legacy |

### Pattern Architetturale: Ingestion ad Alta Scala a Costo Ottimizzato
1. Dispositivi pubblicano su **`$aws/rules/telemetry_ingest/<deviceType>/<deviceId>`** (**Basic Ingest** -> risparmio sui costi del broker).
2. La Rule invia in parallelo a:
   - **Amazon Data Firehose** -> conversione JSON-to-Parquet via AWS Glue Schema -> **Amazon S3** (Data Lake per Athena/SageMaker).
   - **Amazon Timestream** (o **Kinesis Data Streams -> Managed Flink**) per dashboard real-time (Grafana) e anomaly detection.
3. Error Action della Rule -> **Amazon SQS** (Dead Letter Queue) + allarme CloudWatch su `ApproximateNumberOfMessagesVisible > 0`.
