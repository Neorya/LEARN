# Lab 01 — Azure IoT Hub: Device Twins, Direct Methods & Message Routing

## Obiettivo
Configurare una pipeline end-to-end su **Azure IoT Hub (Standard S1)** che integra:
1. Generazione di telemetria D2C JSON con system properties corrette (`contentType=application/json`, `contentEncoding=utf-8`) per abilitare il **body-based Message Routing**.
2. Sincronizzazione di stato tramite **Device Twin** (`tags`, `desired` e `reported` properties).
3. Controllo sincrono tramite **Direct Methods** (`setTelemetryInterval`).
4. Validazione locale della logica di routing e enrichment in `/tmp/az220_lab01` (eseguibile anche offline senza subscription Azure) affiancata ai comandi reali `az iot hub`.

## Domini AZ-220 Coperti
- **Dominio 1**: Implement the IoT Solution Infrastructure & Device Communication (20–25%)
- **Dominio 5**: Monitoring & Troubleshooting (verifica codici errore e routing)

## Prerequisiti
- Linux/macOS con `python3`, `jq`, `curl` (per la simulazione locale in `/tmp/az220_lab01`).
- Per l'esecuzione live su Azure: `az` CLI con estensione `azure-iot` (`az extension add --name azure-iot`).

---

## Step 1 — Preparazione Workspace Locale
```bash
mkdir -p /tmp/az220_lab01 && cd /tmp/az220_lab01
```

## Step 2 — Provisioning IoT Hub Standard S1 & Device Identity (Azure CLI)
Se disponi di una subscription Azure attiva, esegui questi comandi (altrimenti procedi allo Step 3 per la simulazione locale completa):

```bash
RG="rg-az220-lab01"
LOC="westeurope"
HUB="ih-az220-lab-$RANDOM"
DEV="pump-sensor-01"

az group create --name "$RG" --location "$LOC"

# Standard S1 è OBBLIGATORIO per Device Twins e Direct Methods (Basic B1 NON li supporta!)
az iot hub create \
  --name "$HUB" \
  --resource-group "$RG" \
  --location "$LOC" \
  --sku S1 \
  --unit 1 \
  --partition-count 4

az iot hub device-identity create \
  --hub-name "$HUB" \
  --device-id "$DEV" \
  --auth-method shared_private_key

# Imposta i Tags sul Device Twin (visibili solo al cloud, usati per Message Enrichment)
az iot hub device-twin update \
  --hub-name "$HUB" \
  --device-id "$DEV" \
  --tags '{"location":{"plant":"Milan-01","line":"L2"},"criticality":"tier1"}' \
  --desired '{"telemetryIntervalSec":5,"tempThreshold":75.0}'
```

## Step 3 — Simulatore Dispositivo + Motore di Routing & Enrichment in `/tmp/az220_lab01`
Creiamo uno script Python eseguibile localmente che simula fedelmente:
- Un dispositivo con **Device Twin** (`desired` → `reported`), **Direct Method** (`rebootPump`) e telemetria **D2C**.
- Il motore di **Message Routing** di IoT Hub che valuta la condizione `$body.temperature > 75.0` **solo** se `contentType == "application/json"` e `contentEncoding == "utf-8"`, applicando **Message Enrichment** dal Twin (`$twin.tags.location.plant`).

```bash
cat << 'EOF' > /tmp/az220_lab01/simulate_iothub.py
import json
from datetime import datetime, timezone

# 1. Stato simulato del Device Twin in IoT Hub
device_twin = {
    "deviceId": "pump-sensor-01",
    "etag": "AAAAAAAAAAE=",
    "tags": {"location": {"plant": "Milan-01", "line": "L2"}},
    "properties": {
        "desired": {"telemetryIntervalSec": 5, "tempThreshold": 75.0, "$version": 2},
        "reported": {"telemetryIntervalSec": 10, "firmware": "1.2.0", "$version": 1},
    },
}

# 2. Sincronizzazione Desired -> Reported Properties (come fa DeviceClient)
def sync_twin(twin):
    desired_interval = twin["properties"]["desired"]["telemetryIntervalSec"]
    twin["properties"]["reported"]["telemetryIntervalSec"] = desired_interval
    twin["properties"]["reported"]["$version"] += 1
    print(f"[TWIN SYNC] Reported telemetryIntervalSec aggiornato a {desired_interval}s (v{twin['properties']['reported']['$version']})")

# 3. Direct Method sincrono (fallisce con 404103 se offline)
def invoke_direct_method(is_online, method_name, payload):
    if not is_online:
        return {"status": 404103, "error": "DeviceNotOnline"}
    if method_name == "rebootPump":
        delay = payload.get("delaySeconds", 0)
        return {"status": 200, "payload": {"result": f"Pump reboot scheduled in {delay}s"}}
    return {"status": 404, "payload": {"error": "MethodNotFound"}}

# 4. Simulazione Message Routing + Enrichment
def route_message(msg, twin):
    sys_props = msg["systemProperties"]
    app_props = dict(msg["applicationProperties"])
    body = msg["body"]

    # Verifica prerequisito critico AZ-220 per body routing ($body.*)
    can_parse_body = (
        sys_props.get("contentType") == "application/json"
        and sys_props.get("contentEncoding") == "utf-8"
    )

    # Message Enrichment: $twin.tags.location.plant
    app_props["plantLocation"] = twin["tags"]["location"]["plant"]

    if can_parse_body and body.get("temperature", 0) > twin["properties"]["desired"]["tempThreshold"]:
        endpoint = "alert-servicebus-ep (Route: high-temp-route)"
    else:
        endpoint = "events (Fallback Route)"
    return endpoint, app_props

sync_twin(device_twin)
print("[DIRECT METHOD ONLINE]", invoke_direct_method(True, "rebootPump", {"delaySeconds": 3}))
print("[DIRECT METHOD OFFLINE]", invoke_direct_method(False, "rebootPump", {"delaySeconds": 3}))

messages = [
    {
        "systemProperties": {"contentType": "application/json", "contentEncoding": "utf-8"},
        "applicationProperties": {"level": "normal"},
        "body": {"temperature": 82.4, "pressure": 3.1, "ts": datetime.now(timezone.utc).isoformat()},
    },
    {
        # Trappola d'esame: contentEncoding mancante -> body routing FALLISCE!
        "systemProperties": {"contentType": "application/json"},
        "applicationProperties": {"level": "normal"},
        "body": {"temperature": 95.0, "pressure": 3.8, "ts": datetime.now(timezone.utc).isoformat()},
    },
]

for idx, m in enumerate(messages, 1):
    ep, enriched = route_message(m, device_twin)
    print(f"[MSG #{idx}] Temp={m['body']['temperature']} -> Endpoint: {ep} | EnrichedProps: {enriched}")
EOF

python3 /tmp/az220_lab01/simulate_iothub.py
```

### Output Atteso
```text
[TWIN SYNC] Reported telemetryIntervalSec aggiornato a 5s (v2)
[DIRECT METHOD ONLINE] {'status': 200, 'payload': {'result': 'Pump reboot scheduled in 3s'}}
[DIRECT METHOD OFFLINE] {'status': 404103, 'error': 'DeviceNotOnline'}
[MSG #1] Temp=82.4 -> Endpoint: alert-servicebus-ep (Route: high-temp-route) | EnrichedProps: {'level': 'normal', 'plantLocation': 'Milan-01'}
[MSG #2] Temp=95.0 -> Endpoint: events (Fallback Route) | EnrichedProps: {'level': 'normal', 'plantLocation': 'Milan-01'}
```

## Step 4 — Configurazione Routing & Enrichment su Azure IoT Hub (Comandi Reali)
```bash
# 1. Rotta sul body JSON
az iot hub route create \
  --hub-name "$HUB" \
  --route-name high-temp-route \
  --source DeviceMessages \
  --endpoint-name events \
  --condition '$body.temperature > 75.0' \
  --enabled true

# 2. Message Enrichment dal tag del Device Twin
az iot hub message-enrichment create \
  --hub-name "$HUB" \
  --key plantLocation \
  --value '$twin.tags.location.plant' \
  --endpoints events

# 3. Invocazione Direct Method
az iot hub invoke-device-method \
  --hub-name "$HUB" \
  --device-id "$DEV" \
  --method-name "rebootPump" \
  --method-payload '{"delaySeconds":3}' \
  --timeout 15
```

## Verifica Finale
1. Controlla che nell'output dello Step 3 **MSG #2** (nonostante `temperature = 95.0 > 75.0`) sia finito sulla **Fallback Route** perché mancava `contentEncoding: "utf-8"`.
2. Controlla che il Direct Method offline restituisca `404103 DeviceNotOnline`.
3. Pulizia locale: `rm -rf /tmp/az220_lab01` (su Azure: `az group delete --name rg-az220-lab01 --yes --no-wait`).
