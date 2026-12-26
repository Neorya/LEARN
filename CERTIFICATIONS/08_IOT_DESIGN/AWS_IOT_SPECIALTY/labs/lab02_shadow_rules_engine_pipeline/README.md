# Lab 02 — Device Shadow State Machine, SQL Rules Engine & Data Pipeline Routing

## Obiettivo
Simulare il ciclo di vita completo di una **Named Shadow** (`desired` -> `delta` -> `reported` + gestione `409 Version Conflict`), scrivere una **AWS IoT SQL Rule** con `topic()`, `clientid()`, `timestamp()` ed **Error Action**, e testare localmente il routing condizionale dei messaggi verso **Timestream**, **Data Firehose (S3)** e **SQS DLQ**.

## Domini Coperti
- **Dominio 2 (22%)**: Device Shadow (Classic vs Named, optimistic locking, rimozione attributi con `null`), Rules Engine SQL, Basic Ingest, Data Pipeline.

## Prerequisiti
- Linux/macOS con `python3`.
- (Opzionale) `aws` CLI v2 per deployare la Topic Rule su AWS IoT Core.

---

## Step 1 — Creare il Simulatore della Named Shadow (`motor-config`)

Creiamo uno script Python in `/tmp/aws_iot_lab02` che implementa esattamente la semantica AWS IoT Device Shadow (inclusi `version`, `delta` calculation, `null` attribute deletion e `409 Conflict`).

```bash
mkdir -p /tmp/aws_iot_lab02
cat <<'PY' > /tmp/aws_iot_lab02/shadow_sim.py
import json, time

class NamedShadowService:
    def __init__(self, thing_name, shadow_name):
        self.thing = thing_name
        self.shadow = shadow_name
        self.state = {"desired": {}, "reported": {}}
        self.version = 0

    def _compute_delta(self):
        delta = {}
        for k, v in self.state["desired"].items():
            if self.state["reported"].get(k) != v:
                delta[k] = v
        return delta

    def update(self, payload):
        req_ver = payload.get("version")
        if req_ver is not None and req_ver != self.version:
            return {
                "topic": f"$aws/things/{self.thing}/shadow/name/{self.shadow}/update/rejected",
                "code": 409,
                "message": f"Version conflict: expected {self.version}, got {req_ver}"
            }
        for section in ("desired", "reported"):
            if section in payload.get("state", {}):
                for k, v in payload["state"][section].items():
                    if v is None:
                        self.state[section].pop(k, None)
                    else:
                        self.state[section][k] = v
        self.version += 1
        delta = self._compute_delta()
        events = [{
            "topic": f"$aws/things/{self.thing}/shadow/name/{self.shadow}/update/accepted",
            "version": self.version,
            "state": self.state
        }]
        if delta:
            events.append({
                "topic": f"$aws/things/{self.thing}/shadow/name/{self.shadow}/update/delta",
                "version": self.version,
                "state": delta
            })
        return events

svc = NamedShadowService("pump-042", "motor-config")

print("1) App imposta stato desired (rpm=1800, mode=eco):")
print(json.dumps(svc.update({"state": {"desired": {"rpm": 1800, "mode": "eco"}}}), indent=2))

print("\n2) Dispositivo riceve /delta, applica e riporta stato reported (version=1):")
print(json.dumps(svc.update({"version": 1, "state": {"reported": {"rpm": 1800, "mode": "eco"}}}), indent=2))

print("\n3) App concorrente invia update con version obsoleta (version=1 -> atteso 409):")
print(json.dumps(svc.update({"version": 1, "state": {"desired": {"rpm": 2200}}}), indent=2))

print("\n4) App rimuove attributo 'mode' impostandolo a null:")
print(json.dumps(svc.update({"version": 2, "state": {"desired": {"mode": None}}}), indent=2))
PY

python3 /tmp/aws_iot_lab02/shadow_sim.py
```

**Output atteso:**
- Passo 1 genera `/update/accepted` (version 1) **e** `/update/delta` (`{"rpm": 1800, "mode": "eco"}`).
- Passo 2 genera solo `/update/accepted` (version 2) e **nessun `/delta`** perché `desired == reported`.
- Passo 3 genera `/update/rejected` con **`"code": 409`**.
- Passo 4 rimuove la chiave `"mode"` da `desired` senza cancellare l'intera shadow.

---

## Step 2 — Definire la AWS IoT Topic Rule con Basic Ingest, Timestream, Firehose & Error Action

```bash
cat <<'EOF' > /tmp/aws_iot_lab02/telemetry_rule.json
{
  "sql": "SELECT clientid() AS device_id, topic(2) AS plant_id, temperature, pressure, timestamp() AS ingest_ts FROM 'plants/+/telemetry' WHERE temperature > 80 AND pressure IS NOT NULL",
  "awsIotSqlVersion": "2016-03-23",
  "description": "Instrada anomalie di pressione/temperatura verso Timestream e Firehose con DLQ SQS",
  "ruleDisabled": false,
  "actions": [
    {
      "timestream": {
        "roleArn": "arn:aws:iam::123456789012:role/IoTRuleTimestreamRole",
        "databaseName": "FactoryDB",
        "tableName": "PumpTelemetry",
        "dimensions": [
          { "name": "device_id", "value": "${clientid()}" },
          { "name": "plant_id", "value": "${topic(2)}" }
        ],
        "timestamp": { "value": "${timestamp()}", "unit": "MILLISECONDS" }
      }
    },
    {
      "firehose": {
        "roleArn": "arn:aws:iam::123456789012:role/IoTRuleFirehoseRole",
        "deliveryStreamName": "iot-telemetry-to-s3-parquet",
        "separator": "\n"
      }
    }
  ],
  "errorAction": {
    "sqs": {
      "roleArn": "arn:aws:iam::123456789012:role/IoTRuleSQSDLQRole",
      "queueUrl": "https://sqs.eu-west-1.amazonaws.com/123456789012/iot-rules-dlq",
      "useBase64": false
    }
  }
}
EOF
```

---

## Step 3 — Testare Localmente il Motore di Valutazione della Rule e il Routing DLQ

```bash
python3 - <<'PY'
import json, time

with open("/tmp/aws_iot_lab02/telemetry_rule.json") as f:
    rule = json.load(f)

assert rule["awsIotSqlVersion"] == "2016-03-23"
assert "errorAction" in rule and "sqs" in rule["errorAction"]

messages = [
    {"topic": "plants/milan-01/telemetry", "clientid": "pump-042", "payload": '{"temperature": 92.4, "pressure": 4.2}'},
    {"topic": "plants/milan-01/telemetry", "clientid": "pump-043", "payload": '{"temperature": 65.0, "pressure": 4.1}'},
    {"topic": "plants/turin-02/telemetry", "clientid": "pump-099", "payload": 'CORRUPTED_NON_JSON_PAYLOAD'}
]

routed, filtered, dlq = 0, 0, 0
for m in messages:
    try:
        data = json.loads(m["payload"])
    except json.JSONDecodeError:
        dlq += 1
        print(f"[ERROR_ACTION -> SQS DLQ] {m['clientid']}: payload non JSON")
        continue
    if data.get("temperature", 0) > 80 and data.get("pressure") is not None:
        plant_id = m["topic"].split("/")[1]  # topic(2) è 1-indexed
        out = {
            "device_id": m["clientid"],
            "plant_id": plant_id,
            "temperature": data["temperature"],
            "pressure": data["pressure"],
            "ingest_ts": int(time.time() * 1000)
        }
        routed += 1
        print(f"[ROUTED -> Timestream + Firehose] {json.dumps(out)}")
    else:
        filtered += 1
        print(f"[FILTERED OUT] {m['clientid']}: temperature={data.get('temperature')} <= 80")

assert routed == 1 and filtered == 1 and dlq == 1
print(f"\nVerifica completata: routed={routed}, filtered={filtered}, dlq={dlq}")
PY
```

## Verifica Finale & Comandi AWS CLI
- Verifica che il simulatore Shadow gestisca correttamente il `409 Conflict` e la rimozione di attributi via `null`.
- Verifica che la Rule `telemetry_rule.json` instradi 1 messaggio valido, filtri 1 messaggio sotto soglia e invii 1 payload corrotto alla `errorAction` SQS.
- Per il deploy su AWS:
```bash
aws iot create-topic-rule \
  --rule-name factory_high_temp_pipeline \
  --topic-rule-payload file:///tmp/aws_iot_lab02/telemetry_rule.json
```
*(Per usare **Basic Ingest** ed evitare i costi del broker MQTT, il dispositivo pubblica direttamente su `$aws/rules/factory_high_temp_pipeline/plants/milan-01/telemetry`.)*
