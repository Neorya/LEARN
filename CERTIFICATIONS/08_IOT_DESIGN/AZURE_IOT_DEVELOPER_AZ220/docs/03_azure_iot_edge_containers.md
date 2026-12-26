# Capitolo 3 — Azure IoT Edge & Moduli Containerizzati

> **Peso d'esame AZ-220**: ~15–20% (Implement Azure IoT Edge)

**Azure IoT Edge** sposta la logica cloud, l'analisi dati, il Machine Learning e il filtraggio direttamente sui dispositivi locali (gateway Linux/Windows) eseguendoli come **container OCI/Docker** gestiti centralmente da **Azure IoT Hub** (richiede obbligatoriamente **Standard Tier S1/S2/S3**).

---

## 1. Architettura dell'IoT Edge Runtime

Un dispositivo Azure IoT Edge esegue tre componenti fondamentali:
1. **IoT Edge Security Daemon (`aziot-edged` + `aziot-identityd`, `aziot-certd`, `aziot-keyd`)**: servizio di sistema nativo (systemd su Linux) configurato tramite `/etc/aziot/config.toml`. Gestisce il bootstrap del dispositivo, il provisioning DPS, l'accesso a TPM/HSM e l'avvio di `edgeAgent`.
2. **`edgeAgent` (IoT Edge Agent — System Module)**:
   - Scarica il **Deployment Manifest** da IoT Hub.
   - Istanziare, avviare, monitorare e riavviare i container (incluso `edgeHub` e tutti i moduli custom).
   - Riporta lo stato di salute dei moduli a IoT Hub tramite il proprio **Module Twin**.
3. **`edgeHub` (IoT Edge Hub — System Module)**:
   - Agisce come **proxy locale di IoT Hub** esponendo gli stessi endpoint MQTT (`8883`), AMQP (`5671`) e HTTPS (`443`).
   - Gestisce il **Message Routing** interno tra moduli (`FROM /messages/modules/... INTO ...`) e verso il cloud (`$upstream`).
   - Implementa **Store-and-Forward (Offline Buffering)** salvando i messaggi su disco quando la connettività verso Azure cade.
   - Autentica e gestisce i dispositivi downstream (gateway trasparente).

```
+-----------------------------------------------------------------------+
|                       AZURE IOT EDGE DEVICE                           |
|                                                                       |
|  [aziot-edged] (config.toml / HSM / Moby Engine)                      |
|        |                                                              |
|        v                                                              |
|  +-----------+       +---------------------------------------------+  |
|  | edgeAgent | ----> |                  edgeHub                    |  |
|  +-----------+       | (Local Broker: MQTT/AMQP + Store & Forward) |  |
|                      +------+-------------------------------+------+  |
|                             ^                               |         |
|           input1 / output1  |                               | $upstream
|                      +------+------+                        v         |
|                      | Custom Mod  |               [Azure IoT Hub]    |
|                      | (Python/C#) |                                  |
|                      +-------------+                                  |
+-----------------------------------------------------------------------+
```

---

## 2. Deployment Manifest JSON

Il **Deployment Manifest** è un documento JSON distribuito da IoT Hub (su singolo dispositivo o su flotta tramite **Layered / Automatic Deployment**) che dichiara lo stato desiderato di `edgeAgent`, `edgeHub` e di tutti i moduli custom.

```json
{
  "modulesContent": {
    "$edgeAgent": {
      "properties.desired": {
        "schemaVersion": "1.1",
        "runtime": {
          "type": "docker",
          "settings": {
            "minDockerVersion": "v1.25",
            "loggingOptions": "",
            "registryCredentials": {
              "myacr": {
                "username": "myacr",
                "password": "<ACR_PASSWORD>",
                "address": "myacr.azurecr.io"
              }
            }
          }
        },
        "systemModules": {
          "edgeAgent": {
            "type": "docker",
            "settings": {
              "image": "mcr.microsoft.com/azureiotedge-agent:1.5",
              "createOptions": "{}"
            }
          },
          "edgeHub": {
            "type": "docker",
            "status": "running",
            "restartPolicy": "always",
            "settings": {
              "image": "mcr.microsoft.com/azureiotedge-hub:1.5",
              "createOptions": "{\"HostConfig\":{\"PortBindings\":{\"5671/tcp\":[{\"HostPort\":\"5671\"}],\"8883/tcp\":[{\"HostPort\":\"8883\"}],\"443/tcp\":[{\"HostPort\":\"443\"}]},\"Binds\":[\"/var/iotedge/storage:/iotedge/storage\"]}}"
            },
            "env": {
              "storageFolder": { "value": "/iotedge/storage" }
            }
          }
        },
        "modules": {
          "tempSensor": {
            "version": "1.0",
            "type": "docker",
            "status": "running",
            "restartPolicy": "always",
            "settings": {
              "image": "mcr.microsoft.com/azureiotedge-simulated-temperature-sensor:1.5",
              "createOptions": "{}"
            }
          },
          "tempFilter": {
            "version": "1.0",
            "type": "docker",
            "status": "running",
            "restartPolicy": "always",
            "startupOrder": 10,
            "settings": {
              "image": "myacr.azurecr.io/temp-filter:1.0.0-amd64",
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
          "sensorToFilter": "FROM /messages/modules/tempSensor/outputs/temperatureOutput INTO BrokeredEndpoint(\"/modules/tempFilter/inputs/input1\")",
          "filterToIoTHub": {
            "route": "FROM /messages/modules/tempFilter/outputs/output1 INTO $upstream",
            "priority": 1,
            "timeToLiveSecs": 86400
          }
        },
        "storeAndForwardConfiguration": {
          "timeToLiveSecs": 7200
        }
      }
    },
    "tempFilter": {
      "properties.desired": {
        "TemperatureThreshold": 25
      }
    }
  }
}
```

### Dettagli Critici del Manifest per l'Esame
- **Sintassi Route `edgeHub`**:
  - Da modulo a modulo: `FROM /messages/modules/<src>/outputs/<out> INTO BrokeredEndpoint("/modules/<dst>/inputs/<in>")`
  - Da modulo a IoT Hub: `FROM /messages/modules/<src>/outputs/<out> INTO $upstream`
  - Da dispositivo downstream a modulo: `FROM /messages/* WHERE NOT IS_DEFINED($connectionModuleId) INTO BrokeredEndpoint("/modules/filter/inputs/input1")`
- **Route Priority**: attenzione! Qui la convenzione è **OPPOSTA** rispetto ad Automatic Device Management (ADM)! Nelle route di `edgeHub`, **0 è la priorità PIÙ ALTA** (es. `priority: 0` viene trasmesso prima di `priority: 1` quando il dispositivo torna online dopo un periodo offline; default `2`).
- **Persistenza Store-and-Forward su Host**: di default `edgeHub` salva i messaggi nel filesystem effimero del container. Per sopravvivere a riavvii/aggiornamenti del container, bisogna montare una directory host tramite `HostConfig.Binds` e impostare la variabile d'ambiente `storageFolder` su `edgeHub`!

> **Trappola d'esame**: Confronto delle priorità in AZ-220:
> - **Automatic Device Management / IoT Edge Deployment Priority**: numero **PIÙ ALTO** vince (`priority: 20` > `priority: 10`).
> - **`edgeHub` Message Route Priority**: numero **PIÙ BASSO** vince (`priority: 0` è la massima priorità, poi `1`, `2`, `3`...).

---

## 3. Sviluppo di Moduli Custom (Python / C# / Docker)

Un modulo IoT Edge usa **`IoTHubModuleClient`** (in Python `azure.iot.device.aio`) o **`ModuleClient`** (in C# `Microsoft.Azure.Devices.Client`) con `create_from_edge_environment()`, che legge automaticamente le variabili d'ambiente iniettate da `edgeAgent` (`IOTEDGE_WORKLOADURI`, `IOTEDGE_MODULEID`, `IOTEDGE_IOTHUBHOSTNAME`, ecc.).

```python
import asyncio, json
from azure.iot.device.aio import IoTHubModuleClient

THRESHOLD = 25.0

async def main():
    client = IoTHubModuleClient.create_from_edge_environment()
    await client.connect()

    async def message_handler(message):
        if message.input_name == "input1":
            data = json.loads(message.data.decode("utf-8"))
            if data.get("machine", {}).get("temperature", 0) > THRESHOLD:
                message.custom_properties["alert"] = "high_temp"
                await client.send_message_to_output(message, "output1")

    async def twin_patch_handler(patch):
        global THRESHOLD
        if "TemperatureThreshold" in patch:
            THRESHOLD = float(patch["TemperatureThreshold"])
            await client.patch_twin_reported_properties({"TemperatureThreshold": THRESHOLD})

    client.on_message_received = message_handler
    client.on_twin_desired_properties_patch_received = twin_patch_handler
    await asyncio.Event().wait()

asyncio.run(main())
```

### Comandi CLI Essenziali per Gestione & Diagnostica IoT Edge
```bash
# Creare identità Edge Device su IoT Hub (--edge-enabled è obbligatorio!)
az iot hub device-identity create \
  --hub-name ih-prod-eu-01 \
  --device-id edge-gw-milan-01 \
  --edge-enabled

# Applicare un Deployment Manifest a un singolo Edge Device
az iot edge set-modules \
  --hub-name ih-prod-eu-01 \
  --device-id edge-gw-milan-01 \
  --content deployment.json

# Creare un Deployment su flotta (Automatic Deployment) tramite tag
az iot edge deployment create \
  --deployment-id dep-factory-v1 \
  --hub-name ih-prod-eu-01 \
  --content deployment.json \
  --target-condition "tags.environment='production' AND tags.plant='Milan-01'" \
  --priority 10

# Comandi eseguiti direttamente sull'host Linux IoT Edge
sudo iotedge check --verbose           # Diagnostica configurazione, DNS, TLS, Docker, porte
sudo iotedge list                      # Elenco moduli in esecuzione e stato
sudo iotedge logs edgeHub --tail 100   # Log del modulo edgeHub
sudo iotedge system logs               # Log dei daemon aziot-edged / aziot-identityd
```

---

## 4. Modalità Gateway e Nested (Layered) IoT Edge su ISA-95 / Purdue

Azure IoT Edge supporta tre pattern di gateway per dispositivi downstream:
1. **Transparent Gateway**: i dispositivi downstream hanno la propria identità su IoT Hub, si connettono a `edgeHub` specificando `GatewayHostName=<FQDN_EDGE>` nella connection string e si fidano della **CA Certificate** del gateway. `edgeHub` inoltra trasparentemente verso IoT Hub.
2. **Protocol Translation Gateway**: dispositivi non-IP/industriali (Modbus, BLE, OPC-UA, Zigbee) si collegano a un modulo traduttore su Edge; solo il gateway ha identità su IoT Hub.
3. **Identity Translation Gateway**: il modulo traduttore mappa ogni dispositivo legacy a una distinta identità su IoT Hub.

### Nested (Layered) IoT Edge per Reti Industriali ISA-95 / Purdue
Negli impianti industriali conformi a **ISA-95 / Purdue Model**, i livelli OT inferiori (Level 3 — Manufacturing Operations, Level 2 — Control Systems) **non hanno accesso diretto a Internet**. Solo il Level 4 (Enterprise/DMZ) può raggiungere Azure.

```
[Azure Cloud: IoT Hub + ACR]
            ^  (HTTPS 443 / MQTT 8883 / AMQP 5671)
            |
+-----------+----------------------------------------------+
| Level 4 (Top Layer Edge — DMZ)                           |
|  - edgeHub (proxy telemetria/twins per figli)            |
|  - Azure IoT Edge API Proxy (porta 443 -> proxy ACR/Blob)|
+-----------+----------------------------------------------+
            ^  (Solo connessione interna L3 -> L4, NO Internet!)
            |
+-----------+----------------------------------------------+
| Level 3 (Lower Layer Edge — OT Network)                  |
|  - config.toml: parent_hostname = "l4-edge.corp.local"   |
|  - Immagini Docker scaricate via $upstream:443 (API Proxy|
|    su Level 4, non direttamente da MCR/ACR!)             |
+----------------------------------------------------------+
```

### Elementi Chiave di una Topologia Nested Edge
- **Relazione Parent-Child su IoT Hub**: impostata sul device figlio tramite `az iot hub device-identity parent set --device-id l3-edge --pd l4-edge`. Un dispositivo può avere un solo parent, ma un parent può avere molti figli.
- **`parent_hostname`** in `/etc/aziot/config.toml` sul dispositivo figlio: punta all'FQDN/IP del gateway parent di livello superiore.
- **Azure IoT Edge API Proxy Module**: eseguito sul livello superiore (Level 4) per inoltrare richieste HTTP/HTTPS (in particolare **pull delle immagini container Docker** da ACR/MCR verso i livelli inferiori tramite `$upstream:443`, e caricamento blob).
- **Catena di Certificati CA condivisa**: tutti i layer condividono la stessa Root CA trust bundle (`trust_bundle_cert` in `config.toml`) affinché il figlio si fidi del certificato TLS presentato dal parent.

> **Trappola d'esame**: In uno scenario **Nested IoT Edge**, se i dispositivi di Level 3 non riescono a scaricare le immagini container dei moduli perché isolati da Internet, la soluzione corretta è distribuire il modulo **`IoT Edge API Proxy`** sul dispositivo parent (Level 4) e referenziare le immagini nei manifest dei figli con `$upstream:443/<repo>/<image>:<tag>`.

---

## 5. Offline Buffering & Extended Offline Operation

Per far funzionare un dispositivo IoT Edge offline per giorni/settimane:
1. Aumentare `storeAndForwardConfiguration.timeToLiveSecs` in `$edgeHub` (default `7200`s = 2 ore; es. `604800`s = 7 giorni).
2. Mappare uno **storage persistente sull'host** (`HostConfig.Binds` + `env.storageFolder`) per sia `edgeHub` che `edgeAgent` (così la cache di autenticazione dei dispositivi downstream e i messaggi sopravvivono ai reboot).
3. Abilitare l'impostazione **DNS/Local Auth Cache** (integrata in `edgeHub` quando i dispositivi downstream si autenticano almeno una volta online).

---

## 6. Riepilogo Rapido per l'Esame

- **Prerequisito IoT Hub**: Azure IoT Edge richiede **Standard Tier** (S1/S2/S3).
- **`edgeAgent`**: gestisce lifecycle dei container e manifest; **`edgeHub`**: gestisce routing, proxy MQTT/AMQP e store-and-forward.
- **Layered Deployment**: permette di applicare moduli aggiuntivi o override su una base esistente senza riscrivere l'intero manifest (vince la priorità più alta).
- **Route Priority in `edgeHub`**: `0` è la più alta priorità (inverso rispetto ad ADM/Deployment priority).
- **Nested Edge**: richiede `parent_hostname` in `config.toml`, relazione Parent-Child su IoT Hub, certificati CA fidati e modulo **API Proxy** sul parent per il pull delle immagini Docker.
