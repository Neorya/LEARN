# Lab 03 — Azure IoT Edge: Custom Module, Deployment Manifest & Nested Purdue Topology

## Obiettivo
Progettare e validare una soluzione **Azure IoT Edge** completa in `/tmp/az220_lab03`:
1. Scrivere un **Custom Module Python** (`tempFilter`) + `Dockerfile` per filtrare anomalie termiche sul campo.
2. Costruire e validare sintatticamente un **Deployment Manifest JSON** con rotte `edgeHub` prioritizzate (`priority: 0` vs `priority: 2`) e **Store-and-Forward persistente su host** (`HostConfig.Binds` + `storageFolder`).
3. Configurare `/etc/aziot/config.toml` per una topologia **Nested IoT Edge (ISA-95 / Purdue Level 3 → Level 4)** con immagini scaricate tramite **API Proxy (`$upstream:443`)**.

## Domini AZ-220 Coperti
- **Dominio 3**: Implement Azure IoT Edge (15–20%)
- **Dominio 5**: Network Security & Troubleshooting Edge

## Prerequisiti
- Linux/macOS con `python3` e `jq` (opzionale `docker` per testare il build dell'immagine).

---

## Step 1 — Creazione Modulo Custom Python e Dockerfile
```bash
mkdir -p /tmp/az220_lab03/tempFilter && cd /tmp/az220_lab03

cat << 'EOF' > /tmp/az220_lab03/tempFilter/main.py
import json
import os
import sys

THRESHOLD = float(os.getenv("TEMPERATURE_THRESHOLD", "25.0"))

def process_message(raw_payload: str, threshold: float = THRESHOLD):
    data = json.loads(raw_payload)
    temp = data.get("machine", {}).get("temperature", 0.0)
    if temp > threshold:
        return {"forward": True, "output": "output1", "alert": "HIGH_TEMP", "temperature": temp}
    return {"forward": False, "output": None, "temperature": temp}

if __name__ == "__main__":
    # Modalità test locale (in produzione usa IoTHubModuleClient.create_from_edge_environment())
    samples = [
        '{"machine":{"temperature":21.5,"pressure":1.2}}',
        '{"machine":{"temperature":34.8,"pressure":2.1}}',
    ]
    for s in samples:
        print(json.dumps(process_message(s)))
EOF

cat << 'EOF' > /tmp/az220_lab03/tempFilter/Dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir azure-iot-device==2.13.0
COPY main.py .
USER 1000:1000
CMD ["python3", "-u", "main.py"]
EOF

python3 /tmp/az220_lab03/tempFilter/main.py
```

### Output Atteso
```json
{"forward": false, "output": null, "temperature": 21.5}
{"forward": true, "output": "output1", "alert": "HIGH_TEMP", "temperature": 34.8}
```

## Step 2 — Creazione e Validazione del Deployment Manifest JSON (Nested Level 3)
Nota i dettagli chiave d'esame nel manifest seguente:
- L'immagine di `tempFilter` usa **`$upstream:443/...`** (per passare attraverso il modulo **IoT Edge API Proxy** del parent Level 4).
- `edgeHub` monta lo storage persistente `/var/iotedge/storage` con `storageFolder`.
- La rotta critica `alertsToCloud` ha **`priority: 0`** (massima priorità su `edgeHub`!) e `timeToLiveSecs: 604800` (7 giorni).

```bash
cat << 'EOF' > /tmp/az220_lab03/deployment.l3.json
{
  "modulesContent": {
    "$edgeAgent": {
      "properties.desired": {
        "schemaVersion": "1.1",
        "runtime": {
          "type": "docker",
          "settings": { "minDockerVersion": "v1.25", "loggingOptions": "" }
        },
        "systemModules": {
          "edgeAgent": {
            "type": "docker",
            "settings": { "image": "$upstream:443/azureiotedge-agent:1.5", "createOptions": "{}" }
          },
          "edgeHub": {
            "type": "docker",
            "status": "running",
            "restartPolicy": "always",
            "settings": {
              "image": "$upstream:443/azureiotedge-hub:1.5",
              "createOptions": "{\"HostConfig\":{\"PortBindings\":{\"8883/tcp\":[{\"HostPort\":\"8883\"}],\"443/tcp\":[{\"HostPort\":\"443\"}]},\"Binds\":[\"/var/iotedge/storage:/iotedge/storage\"]}}"
            },
            "env": {
              "storageFolder": { "value": "/iotedge/storage" }
            }
          }
        },
        "modules": {
          "tempFilter": {
            "version": "1.0",
            "type": "docker",
            "status": "running",
            "restartPolicy": "always",
            "settings": {
              "image": "$upstream:443/temp-filter:1.0.0-amd64",
              "createOptions": "{}"
            }
          }
        }
      }
    },
    "$edgeHub": {
      "properties.desired": {
        "schemaVersion": "1.1",
        "routes": {
          "alertsToCloud": {
            "route": "FROM /messages/modules/tempFilter/outputs/output1 INTO $upstream",
            "priority": 0,
            "timeToLiveSecs": 604800
          },
          "telemetryNormal": {
            "route": "FROM /messages/* WHERE NOT IS_DEFINED($connectionModuleId) INTO $upstream",
            "priority": 2,
            "timeToLiveSecs": 86400
          }
        },
        "storeAndForwardConfiguration": {
          "timeToLiveSecs": 604800
        }
      }
    },
    "tempFilter": {
      "properties.desired": {
        "TemperatureThreshold": 28.0
      }
    }
  }
}
EOF

# Validazione automatica JSON e controllo delle regole AZ-220
python3 - << 'EOF'
import json
with open("/tmp/az220_lab03/deployment.l3.json") as f:
    m = json.load(f)

eh = m["modulesContent"]["$edgeHub"]["properties.desired"]
ea = m["modulesContent"]["$edgeAgent"]["properties.desired"]

assert eh["routes"]["alertsToCloud"]["priority"] == 0, "alertsToCloud deve avere priority 0!"
assert eh["storeAndForwardConfiguration"]["timeToLiveSecs"] == 604800
assert "$upstream:443" in ea["modules"]["tempFilter"]["settings"]["image"]
assert ea["systemModules"]["edgeHub"]["env"]["storageFolder"]["value"] == "/iotedge/storage"
print("[OK] Deployment Manifest L3 Nested validato con successo!")
EOF
```

## Step 3 — Configurazione `/etc/aziot/config.toml` per Nested Edge (Level 3)
```bash
cat << 'EOF' > /tmp/az220_lab03/config.l3.toml
hostname = "edge-l3-ot-01.corp.local"
parent_hostname = "edge-l4-dmz-01.corp.local"
trust_bundle_cert = "file:///etc/aziot/certs/acme-root-ca.pem"

[provisioning]
source = "manual"
iothub_hostname = "ih-prod-eu-01.azure-devices.net"
device_id = "edge-l3-ot-01"

[provisioning.authentication]
method = "sas"
device_id_pk = { value = "<BASE64_DEVICE_KEY>" }

[agent]
name = "edgeAgent"
type = "docker"

[agent.config]
image = "$upstream:443/azureiotedge-agent:1.5"
EOF

grep -E "hostname|parent_hostname|trust_bundle_cert|image" /tmp/az220_lab03/config.l3.toml
```

## Step 4 — Comandi Azure CLI per Impostare la Gerarchia Parent-Child e il Deployment
```bash
# 1. Creazione identità Edge Level 4 (Parent) e Level 3 (Child)
az iot hub device-identity create --hub-name ih-prod-eu-01 --device-id edge-l4-dmz-01 --edge-enabled
az iot hub device-identity create --hub-name ih-prod-eu-01 --device-id edge-l3-ot-01 --edge-enabled

# 2. Impostazione relazione Parent-Child su IoT Hub
az iot hub device-identity parent set \
  --hub-name ih-prod-eu-01 \
  --device-id edge-l3-ot-01 \
  --parent-device-id edge-l4-dmz-01

# 3. Applicazione del Deployment Manifest al nodo Level 3
az iot edge set-modules \
  --hub-name ih-prod-eu-01 \
  --device-id edge-l3-ot-01 \
  --content /tmp/az220_lab03/deployment.l3.json
```

## Verifica Finale
1. Il modulo Python filtra correttamente il messaggio a `21.5°C` e inoltra quello a `34.8°C`.
2. Lo script di validazione conferma `[OK] Deployment Manifest L3 Nested validato con successo!`.
3. Il file `config.l3.toml` contiene `parent_hostname`, `trust_bundle_cert` e `image = "$upstream:443/..."`.
4. Pulizia locale: `rm -rf /tmp/az220_lab03`.
