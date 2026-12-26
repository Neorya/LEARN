# Capitolo 1 — Azure IoT Hub & Device Communication

> **Peso d'esame AZ-220**: ~20–25% (Implement the IoT Solution Infrastructure & Device Communication)

Azure IoT Hub è il servizio PaaS gestito che funge da **cloud gateway bidirezionale** sicuro e scalabile per milioni di dispositivi IoT. A differenza di Event Hubs (unidirezionale, orientato a big data ingestion), IoT Hub mantiene un **Identity Registry** per singolo dispositivo, supporta autenticazione per-device (SAS token / X.509) e offre primitivi specifici per il controllo remoto e la gestione dello stato.

---

## 1. Architettura, Tier e Dimensionamento (Basic vs Standard)

La scelta del tier è una delle domande più frequenti nell'esame AZ-220.

### Confronto Tier: Free, Basic (B1/B2/B3) vs Standard (S1/S2/S3)

| Caratteristica | Free (F1) | Basic (B1 / B2 / B3) | Standard (S1 / S2 / S3) |
| :--- | :---: | :---: | :---: |
| **Messaggi/giorno per unità** | 8.000 (fisso, 1 unità max) | B1: 400k / B2: 6M / B3: 300M | S1: 400k / S2: 6M / S3: 300M |
| **Dimensione blocco fatturazione (meter)** | 0.5 KB | 4 KB | 4 KB |
| **Device-to-Cloud (D2C) Telemetry** | Sì | Sì | Sì |
| **Per-device Identity & Security** | Sì | Sì | Sì |
| **Message Routing & File Upload** | Sì | Sì | Sì |
| **Cloud-to-Device (C2D) Messages** | Sì | **NO** | **Sì** |
| **Device Twins & Module Twins** | Sì | **NO** | **Sì** |
| **Direct Methods** | Sì | **NO** | **Sì** |
| **Azure IoT Edge & Device Management** | Sì | **NO** | **Sì** |
| **Device Streams (Preview)** | Sì | **NO** | **Sì** |
| **Upgrade in-place** | No (non aggiornabile) | B1→B2→B3 o Basic→Standard (senza downtime) | S1→S2→S3 (non è possibile fare downgrade da Standard a Basic) |

> **Trappola d'esame**: Se uno scenario richiede **solo** telemetria D2C, routing verso Storage/Event Hub e ottimizzazione massima dei costi, la risposta corretta è **Basic Tier (B1/B2/B3)**. Appena lo scenario menziona *Device Twins*, *Direct Methods*, *C2D*, *IoT Edge* o *Automatic Device Management*, il Basic Tier è **escluso** e serve **Standard Tier (S1/S2/S3)**. Inoltre, **non è possibile** effettuare il downgrade da Standard a Basic né modificare il numero di partizioni D2C (default 4, max 32) dopo la creazione dell'IoT Hub!

### Calcolo della Capacità e Throttling
- **Dimensione massima messaggio D2C**: **256 KB** (ma la fatturazione conta blocchi da **4 KB** su Basic/Standard; un messaggio da 5 KB consuma **2** messaggi dalla quota giornaliera).
- **Dimensione massima messaggio C2D**: **64 KB**.
- **Numero massimo di dispositivi registrati**: fino a **1.000.000** per IoT Hub.
- **Partizioni D2C**: impostate alla creazione (default `4`, range `2–32`, max `128` tramite supporto). Non modificabili successivamente.

```bash
# Creazione IoT Hub Standard S1 con 2 unità e 4 partizioni D2C
az iot hub create \
  --name ih-prod-eu-01 \
  --resource-group rg-iot-prod \
  --location westeurope \
  --sku S1 \
  --unit 2 \
  --partition-count 4

# Registrazione di un dispositivo con autenticazione Symmetric Key
az iot hub device-identity create \
  --hub-name ih-prod-eu-01 \
  --device-id sensor-pump-001 \
  --auth-method shared_private_key

# Recupero della Connection String del dispositivo
az iot hub device-identity connection-string show \
  --hub-name ih-prod-eu-01 \
  --device-id sensor-pump-001 \
  --output tsv
```

---

## 2. Protocolli di Comunicazione e Porte

IoT Hub espone endpoint nativi su tre protocolli principali (+ variante WebSockets per superare firewall aziendali che bloccano porte non-HTTPS).

| Protocollo | Porta TCP | WebSockets (443) | Supporto Direct Methods / Twins / C2D | Quando usarlo |
| :--- | :---: | :---: | :---: | :--- |
| **MQTT v3.1.1** | `8883` (TLS) | `443` (`MQTT over WS`) | Sì (completo) | Dispositivi constrained (MCU, bassa banda/RAM), connessione 1-to-1 per device |
| **AMQP 1.0** | `5671` (TLS) | `443` (`AMQP over WS`) | Sì (completo) | Field gateway che **multiplexano** più identità dispositivo su una singola connessione TLS |
| **HTTPS 1.1** | `443` (TLS) | N/A | **Parziale** (solo D2C, polling C2D, File Upload; **NO Direct Methods**, **NO push Desired Properties**) | Dispositivi che inviano pochi dati sporadici senza mantenere connessioni persistenti |

### Topic MQTT Ufficiali di IoT Hub (da memorizzare per l'esame!)
Quando un client usa MQTT nativo (senza Azure IoT SDK), deve rispettare esattamente questi topic:
- **Invio D2C Telemetry**: `devices/{device_id}/messages/events/{property_bag}`
- **Ricezione C2D Messages**: `devices/{device_id}/messages/devicebound/#`
- **Invocazione Direct Method (subscribe)**: `$iothub/methods/POST/#`
- **Risposta Direct Method (publish)**: `$iothub/methods/res/{status}/?$rid={request id}`
- **Aggiornamento Reported Properties (publish)**: `$iothub/twin/PATCH/properties/reported/?$rid={request id}`
- **Notifica Desired Properties (subscribe)**: `$iothub/twin/PATCH/properties/desired/#`
- **Richiesta Device Twin completo (publish)**: `$iothub/twin/GET/?$rid={request id}`

> **Trappola d'esame**: Un firewall aziendale blocca le porte `8883` e `5671` consentendo solo `443` in uscita. Il dispositivo deve comunque ricevere **Direct Methods** e aggiornamenti **Device Twin** in tempo reale. La soluzione **NON** è passare a HTTPS (che non supporta Direct Methods), bensì usare **MQTT over WebSockets** o **AMQP over WebSockets** sulla porta `443`.

---

## 3. I 4 Pattern di Comunicazione in IoT Hub

```
                    +------------------------------------------+
                    |              AZURE IOT HUB               |
                    |                                          |
   [Device] ------> | 1. D2C Telemetry (Event Hub endpoint /   | ---> Stream Analytics / Storage / Event Hubs
                    |    Custom Routing Endpoints)             |
                    |                                          |
   [Device] <------ | 2. C2D Messages (Asincrono, TTL, Queue)  | <--- Cloud Backend Service
                    |                                          |
   [Device] <=====> | 3. Direct Methods (Sincrono, Request/    | <==> Cloud Backend Service (Timeout 5-300s)
                    |    Response, Solo se device ONLINE)      |
                    |                                          |
   [Device] <-----> | 4. Device Twin (JSON State Sync:         | <--> Cloud Backend Service (Desired / Tags)
                    |    Reported Properties <-> Desired)      |
                    +------------------------------------------+
```

### Matrice Decisionale: Quando usare C2D vs Direct Methods vs Device Twins

| Criterio | Cloud-to-Device (C2D) | Direct Methods | Device Twins (Desired/Reported) |
| :--- | :--- | :--- | :--- |
| **Modello** | One-way asincrono (coda per-device, max 50 msg) | Request-Response **sincrono** (HTTP-like) | Sincronizzazione di **stato persistente** JSON |
| **Dispositivo Offline** | Messaggio accodato fino al **TTL** (default 1h, max 48h) | **Fallisce immediatamente** (`404103 DeviceNotOnline`) | Lo stato Desired resta salvato e viene applicato al riconnettersi |
| **Feedback immediato** | Solo delivery feedback asincrono (`Complete`, `Reject`, `Abandon`) | Sì: HTTP status code + payload JSON (max 128 KB) entro timeout (5–300s) | Eventual consistency tramite aggiornamento delle `reported` properties |
| **Caso d'uso tipico** | Comandi fire-and-forget accodabili, notifiche | Riavvio immediato (`reboot`), scatto foto live, reset valvola | Configurazione firmware, intervallo telemetria, metadata (`tags`) |

### Struttura JSON di un Device Twin
Un Device Twin ha una dimensione massima di **32 KB per sezione** (`tags`, `properties.desired`, `properties.reported`) e profondità massima di **10 livelli** (senza array di oggetti complessi consigliati per query):

```json
{
  "deviceId": "sensor-pump-001",
  "etag": "AAAAAAAAAAE=",
  "status": "enabled",
  "tags": {
    "location": { "plant": "Milan-01", "line": "A3" },
    "owner": "OT-Maintenance"
  },
  "properties": {
    "desired": {
      "telemetryIntervalSec": 15,
      "fanSpeed": 80,
      "$version": 4
    },
    "reported": {
      "telemetryIntervalSec": 15,
      "firmwareVersion": "2.4.1",
      "batteryLevel": 92,
      "$version": 7
    }
  }
}
```
- **`tags`**: letti e scritti **solo dal backend cloud** (invisibili al dispositivo). Ideali per targetizzare query e deployment IoT Edge (`tags.location.plant = 'Milan-01'`).
- **`properties.desired`**: scritte dal backend cloud, lette dal dispositivo.
- **`properties.reported`**: scritte dal dispositivo, lette dal backend cloud.

```bash
# Aggiornare Tags e Desired Properties via Azure CLI
az iot hub device-twin update \
  --hub-name ih-prod-eu-01 \
  --device-id sensor-pump-001 \
  --tags '{"location":{"plant":"Milan-01"}}' \
  --desired '{"telemetryIntervalSec":30}'

# Invocare un Direct Method sincrono con timeout di 15 secondi
az iot hub invoke-device-method \
  --hub-name ih-prod-eu-01 \
  --device-id sensor-pump-001 \
  --method-name "rebootPump" \
  --method-payload '{"delaySeconds":5}' \
  --timeout 15

# Query SQL sui Device Twin (supportata su tags, properties.desired, properties.reported)
az iot hub query \
  --hub-name ih-prod-eu-01 \
  --query-command "SELECT deviceId, properties.reported.firmwareVersion FROM devices WHERE tags.location.plant = 'Milan-01' AND properties.reported.batteryLevel < 20"
```

---

## 4. Message Routing & Message Enrichment

Il **Message Routing** consente di instradare messaggi D2C, eventi di cambio stato del Device Twin e eventi di ciclo di vita (Device Created/Deleted/Connected/Disconnected) verso **Custom Endpoints** senza scrivere codice di smistamento.

### Custom Endpoints Supportati
1. **Built-in Event Hubs-compatible endpoint (`events`)** — default quando non ci sono rotte o come fallback.
2. **Azure Storage Containers** (Blob Storage / ADLS Gen2) — supporta formati **Avro** (default) e **JSON** (richiede `contentType=application/json` e `contentEncoding=utf-8`).
3. **Azure Service Bus Queues & Topics** (solo senza sessioni o duplicate detection abilitati).
4. **Azure Event Hubs** custom.
5. **Azure Cosmos DB** (API NoSQL — anteprima/GA recente).

### Sintassi delle Query di Routing (SQL-like)
- **Proprietà applicative (Application Properties)**: `level = 'critical' AND region = 'eu'`
- **Proprietà di sistema (prefisso `$`)**: `$contentType = 'application/json' AND $connectionDeviceId = 'sensor-pump-001'`
- **Body del messaggio (prefisso `$body.`)**: `$body.temperature > 85.5 AND $body.vibration.rms > 4.2`
- **Proprietà del Twin (solo per routing su `TwinChangeEvents`)**: `$twin.tags.location.plant = 'Milan-01'`

> **Trappola d'esame**: Una query sul body come `$body.temperature > 80` **non effettua il match** (il messaggio finisce nella Fallback Route o viene scartato) se il dispositivo **non** ha impostato esplicitamente nelle System Properties del messaggio:
> `contentType = "application/json"` **E** `contentEncoding = "utf-8"` (o `utf-16`/`utf-32`). Inoltre, appena si crea **una** rotta personalizzata, i messaggi smettono di arrivare al built-in endpoint `events` a meno che non si crei esplicitamente una rotta verso `events` (o non si abiliti la **Fallback Route** per i messaggi che non corrispondono a nessuna rotta).

### Message Enrichment
Permette di aggiungere fino a **10 coppie chiave-valore** (come Application Properties) ai messaggi prima che raggiungano uno o più endpoint di routing. I valori possono essere:
- Stringhe statiche (`"plant": "Milan-01"`)
- Nome dell'IoT Hub (`$iothubname`)
- Campi del **Device Twin** (`$twin.tags.location.plant`, `$twin.properties.reported.firmwareVersion`)

```bash
# Creazione di un Custom Endpoint verso Blob Storage (formato JSON)
az iot hub routing-endpoint create \
  --hub-name ih-prod-eu-01 \
  --endpoint-name cold-storage-ep \
  --endpoint-type azurestoragecontainer \
  --endpoint-resource-group rg-iot-prod \
  --endpoint-subscription-id 00000000-0000-0000-0000-000000000000 \
  --connection-string "$STORAGE_CONN_STR" \
  --container-name telemetry-archive \
  --encoding json \
  --batch-frequency 60 \
  --chunk-size 10

# Creazione di una Route filtrata sul body JSON
az iot hub route create \
  --hub-name ih-prod-eu-01 \
  --route-name high-temp-route \
  --source DeviceMessages \
  --endpoint-name cold-storage-ep \
  --condition '$body.temperature > 80' \
  --enabled true

# Aggiunta di un Message Enrichment dal Device Twin
az iot hub message-enrichment create \
  --hub-name ih-prod-eu-01 \
  --key plantLocation \
  --value '$twin.tags.location.plant' \
  --endpoints cold-storage-ep
```

---

## 5. File Upload da Dispositivo

Per payload di grandi dimensioni (immagini, log diagnostici, video > 256 KB), IoT Hub offre **File Upload** diretto verso Azure Blob Storage:
1. Il dispositivo richiede a IoT Hub un **SAS URI temporaneo** per un blob specifico (via HTTPS).
2. Il dispositivo carica il file **direttamente su Azure Blob Storage** usando il SAS URI (non attraversa il data plane di IoT Hub e non consuma la quota messaggi D2C).
3. Il dispositivo notifica a IoT Hub il completamento (`completeFileUpload`).
4. IoT Hub emette una **File Upload Notification** verso il backend cloud.

---

## 6. Riepilogo Rapido per l'Esame

- **Max D2C size**: 256 KB (billing chunk 4 KB su B/S, 0.5 KB su F1).
- **Max C2D size**: 64 KB; coda per-device max 50 messaggi; TTL max 48 ore.
- **Direct Method**: sincrono, richiede device online, timeout 5–300s, payload max 128 KB.
- **Body Routing (`$body.*`)**: obbligatori `contentType=application/json` e `contentEncoding=utf-8`.
- **Custom Route attiva**: interrompe l'invio automatico al built-in `events` endpoint salvo rotta esplicita o Fallback Route.
- **Amministrazione SDK**: Service SDK gestisce IoT Hub dal cloud (`RegistryManager`, `ServiceClient`); Device SDK gira sul dispositivo (`DeviceClient`, `ModuleClient`).
