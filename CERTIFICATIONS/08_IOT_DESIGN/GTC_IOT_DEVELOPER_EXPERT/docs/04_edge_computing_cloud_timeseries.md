# Dominio 4: Edge Computing, Cloud Ingestion & Time-Series Data (20%)

## 1. Architettura Edge Computing & Pattern Store-and-Forward

Spingere l'elaborazione sul bordo della rete (**Edge Computing**, es. su Raspberry Pi / IPC industriale) risolve quattro problemi critici del modello "tutto nel cloud":
1. **Latenza deterministica**: arresto di emergenza di un macchinario in < 10 ms senza dipendere dal round-trip cloud (50–300 ms).
2. **Riduzione banda WAN**: campionamento vibrazioni a 10 kHz elaborato con FFT in locale, inviando al cloud solo l'indice di anomalia ogni 60 s (riduzione traffico > 99%).
3. **Resilienza offline (*Store-and-Forward*)**: un buffer persistente locale (SQLite, Mosquitto persistence, Telegraf buffer) accumula telemetria quando il link LTE/fibra cade e la sincronizza in ordine cronologico al ripristino.
4. **Data Sovereignty & Privacy**: anonimizzazione o elaborazione video/biometrica on-premise prima dell'invio esterno.

```text
[PLC/Sensori] --> [Edge Gateway (Docker)] -------------------------------> [Cloud IoT Ingestion]
                   ├── Node-RED (Protocol Translation + Filtering)          ├── EMQX / AWS IoT Core
                   ├── Mosquitto Bridge (Store & Forward + TLS)             ├── TimescaleDB / InfluxDB
                   └── Edge ML / Local Alerting                             └── Grafana + Digital Twin
```

---

## 2. Stack Software su Edge: Docker, Node-RED, Mosquitto / EMQX

### Containerizzazione su Edge (Docker / Podman / Balena)
Docker su gateway Linux ARM64 (`arm64v8`) garantisce deploy atomici, isolamento dipendenze e riproducibilità. Best practice specifiche per IoT Edge:
- Usare immagini leggere (`alpine`, `distroless`) per ridurre il traffico OTA su link cellulari.
- Montare esplicitamente solo i device hardware necessari (`--device /dev/ttyUSB0`, `--device /dev/i2c-1`) evitando `--privileged` in produzione.
- Configurare `restart: unless-stopped` e limiti di memoria/log (`max-size: "10m"`, `max-file: "3"`) per non saturare la microSD/eMMC del gateway!

### Node-RED per Orchestrazione Flow-Based su Edge
Node-RED (Node.js) permette di collegare rapidamente protocolli OT/IT (Modbus TCP/RTU, OPC-UA, Serial, BLE, MQTT, HTTP) con logica di trasformazione, deadbanding e routing.
- Esempio di funzione *Deadband Filter* in un nodo Function di Node-RED (invia solo se la temperatura cambia di almeno 0.5 °C rispetto all'ultimo invio):
```javascript
const lastTemp = context.get("lastTemp");
const currentTemp = msg.payload.temp;
if (lastTemp === undefined || Math.abs(currentTemp - lastTemp) >= 0.5) {
    context.set("lastTemp", currentTemp);
    return msg; // Inoltra verso MQTT Out
}
return null; // Scarta dato ridondante
```

### Broker MQTT: Eclipse Mosquitto vs EMQX
| Caratteristica | Eclipse Mosquitto | EMQX (Cluster) |
| :--- | :--- | :--- |
| **Linguaggio / Footprint** | C (~5–15 MB RAM), single-threaded | Erlang/OTP (BEAM VM), multi-core distribuito |
| **Scalabilità** | Fino a ~50k–100k connessioni su singolo nodo | **Milioni** di connessioni concorrenti in cluster attivo-attivo |
| **Rule Engine Integrato** | No (serve bridge/client esterno) | **Sì** (SQL-like Rule Engine con bridge nativi verso Kafka, InfluxDB, PostgreSQL) |
| **Bridge Mode (Edge -> Cloud)** | Eccellente, leggero, nativo | Supportato (EMQX Enterprise / NanoMQ su Edge) |
| **Dove usarlo** | Edge Gateway, fabbriche, singoli siti | Cloud Ingestion Layer ad alta disponibilità |

#### Esempio Configurazione Mosquitto Edge Bridge (`mosquitto.conf`)
```conf
# Listener locale su Edge
listener 1883 127.0.0.1
allow_anonymous false
password_file /etc/mosquitto/passwd
acl_file /etc/mosquitto/acl

# Persistenza locale su disco per Store-and-Forward
persistence true
persistence_location /var/lib/mosquitto/
autosave_interval 30

# Bridge TLS verso Cloud Broker (inoltra solo telemetria filtrata)
connection edge-to-cloud
address cloud-broker.example.com:8883
bridge_cafile /etc/mosquitto/certs/cloud-ca.crt
bridge_certfile /etc/mosquitto/certs/gateway01.crt
bridge_keyfile /etc/mosquitto/certs/gateway01.key
topic factory/milan/# out 1
topic commands/milan/# in 1
cleansession false
try_private false
```

---

## 3. Time-Series Databases (TSDB): InfluxDB vs TimescaleDB

I database relazionali tradizionali (MySQL/PostgreSQL standard) degradano rapidamente con milioni di insert cronologici/secondo e cancellazioni massive (*retention*). I **TSDB** ottimizzano scrittura sequenziale, compressione colonnare (Delta-of-Delta per timestamp, Gorilla/XOR per float) e query su finestre temporali (*downsampling*).

| Aspetto | InfluxDB (v2/v3) | TimescaleDB (su PostgreSQL) |
| :--- | :--- | :--- |
| **Modello Dati** | Measurement, **Tags** (indicizzati), **Fields** (valori), Timestamp | Relazionale SQL + **Hypertables** partizionate per tempo (*chunks*) |
| **Linguaggio Query** | Flux / InfluxQL / SQL (v3) | **SQL standard completo** (JOIN nativi con anagrafiche asset/clienti) |
| **Protocollo Ingestion** | Line Protocol (HTTP/Telegraf) | SQL `INSERT` / `COPY` / pgwire |
| **Compressione & Retention** | Nativa TSM / Parquet (v3), Retention Policies | Compressione nativa per chunk (>90%), `add_retention_policy()` |
| **Quando sceglierlo** | Telemetria pura ad altissima velocità, stack TICK/Telegraf | Quando servono **JOIN relazionali** tra telemetria e metadati ERP/Asset |

### InfluxDB Line Protocol e Cardinalità
```text
# Sintassi: <measurement>,<tag_key>=<tag_val> <field_key>=<field_val> <timestamp_ns>
env_telemetry,site=milan,device_id=esp32_042 temp=23.4,hum=54.2,battery_v=3.82 1733270400000000000
```
> **Trappola d'esame**: Mai mettere valori ad **alta cardinalità** (come `timestamp`, `uuid` di sessione o valori float misurati) nei **Tags** di InfluxDB! I Tags sono indicizzati in RAM: l'esplosione della cardinalità (*Series Cardinality Explosion*) causa OOM e blocco del DB. I valori misurati vanno sempre nei **Fields**.

### Query Reale TimescaleDB (Hypertable + Downsampling `time_bucket`)
```sql
CREATE TABLE sensor_data (
    ts        TIMESTAMPTZ NOT NULL,
    device_id TEXT        NOT NULL,
    temp_c    DOUBLE PRECISION,
    hum_pct   DOUBLE PRECISION
);
SELECT create_hypertable('sensor_data', 'ts', chunk_time_interval => INTERVAL '1 day');

-- Aggregazione media e picco per finestre di 15 minuti (ottimizzata per Grafana)
SELECT time_bucket('15 minutes', ts) AS bucket,
       device_id,
       AVG(temp_c) AS avg_temp,
       MAX(temp_c) AS max_temp
FROM sensor_data
WHERE ts > NOW() - INTERVAL '24 hours'
GROUP BY bucket, device_id
ORDER BY bucket DESC;
```

### Visualizzazione e Alerting con Grafana
Grafana si collega a InfluxDB/TimescaleDB/Prometheus per dashboard in tempo reale e regole di alerting multi-dimensionale (es. invia webhook/PagerDuty se `avg(temp_c) > 80` per `5m` consecutivi evitando falsi positivi da singolo spike).

---

## 4. Digital Twins (Device Shadow)

Un **Digital Twin** (o *Device Shadow* in AWS IoT / *Device Twin* in Azure IoT Hub) è la rappresentazione JSON persistente nel cloud dello stato di un dispositivo fisico, disaccoppiando le applicazioni utente dalla connettività intermittente del dispositivo.

```json
{
  "state": {
    "desired":  { "target_temp": 21.0, "mode": "HEAT" },
    "reported": { "target_temp": 19.5, "mode": "IDLE", "battery": 84 },
    "delta":    { "target_temp": 21.0, "mode": "HEAT" }
  },
  "version": 14,
  "timestamp": 1733270512
}
```

### Meccanismo di Sincronizzazione `desired` / `reported` / `delta`
1. L'app mobile aggiorna `desired.target_temp = 21.0` sul Cloud (anche se il termostato è in Deep Sleep).
2. Il Cloud calcola automaticamente il **`delta`** (`desired != reported`) e pubblica sul topic `$aws/things/thermo01/shadow/update/delta`.
3. Al risveglio, il dispositivo legge il `delta`, applica la configurazione all'attuatore e pubblica il nuovo `reported` (`target_temp: 21.0`).
4. Il Cloud aggiorna la `version` (controllo concorrenza ottimistico) e azzera il `delta`.

---

## 5. OTA (Over-The-Air) Firmware Updates

Aggiornare in sicurezza migliaia di dispositivi sul campo richiede un'architettura resiliente ai black-out e ai firmware buggati.

### Partizionamento A/B (Dual-Bank) con Rollback Automatico
```text
Flash MCU:
+------------+---------------+------------------+------------------+----------+
| Bootloader | Partition Tbl | ota_0 (Active v1)| ota_1 (New v2)   | NVS/Data |
+------------+---------------+------------------+------------------+----------+
```
1. Il dispositivo in esecuzione su `ota_0` scarica l'immagine `v2` (o un **Delta/Diff Update** per risparmiare banda LPWAN/cellulare) nella partizione inattiva `ota_1`.
2. Verifica **integrità (SHA-256)** e **autenticità (firma digitale ECDSA/RSA)** prima di marcare `ota_1` come bootabile in stato `PENDING_VERIFY`.
3. Al riavvio il bootloader lancia `ota_1` con un **Hardware Watchdog Timer** attivo.
4. Il nuovo firmware esegue un *self-test* (es. connessione MQTT + ping broker). Se riesce, chiama `esp_ota_mark_app_valid_cancel_rollback()`.
5. Se crasha o non si connette entro il timeout, il bootloader esegue **automaticamente il rollback a `ota_0`** evitando dispositivi *bricked* sul campo.

### Strategia di Rollout Flotta (Canary / Staged Rollout)
Mai aggiornare il 100% della flotta in un colpo solo:
- **Wave 0 (Lab/Internal)**: 10 dispositivi test.
- **Wave 1 (Canary)**: 1% della flotta per 24–48 ore monitorando crash rate e consumo batteria.
- **Wave 2 (Staged)**: 10% -> 25% -> 100%, con **abort automatico** se il tasso di rollback supera la soglia (es. > 2%).

> **Trappola d'esame**: Un singolo controllo **CRC32 o SHA-256** su un pacchetto OTA garantisce solo l'**integrità** contro errori di trasmissione, **NON l'autenticità**: un attaccante MiTM può modificare sia il firmware sia l'hash. Per impedire l'installazione di firmware malevolo serve sempre una **firma digitale asimmetrica** verificata tramite chiave pubblica immutabile nel bootloader.


---

## 6. Esempio Reale: Stack Edge Docker Compose (Mosquitto + Node-RED + Telegraf)

In produzione su un gateway Linux ARM64 (Raspberry Pi / IPC), lo stack Edge viene orchestrato tramite `docker-compose.yml` con limiti rigorosi su log e dispositivi hardware:

```yaml
services:
  mosquitto:
    image: eclipse-mosquitto:2.0
    restart: unless-stopped
    ports:
      - "1883:1883"
      - "8883:8883"
    volumes:
      - ./mosquitto/config:/mosquitto/config:ro
      - mosquitto_data:/mosquitto/data
    logging:
      driver: "json-file"
      options: { max-size: "10m", max-file: "3" }

  nodered:
    image: nodered/node-red:3.1-minimal
    restart: unless-stopped
    devices:
      - "/dev/ttyUSB0:/dev/ttyUSB0"   # Adattatore Modbus RS-485 (no --privileged!)
    volumes:
      - nodered_data:/data
    depends_on: [mosquitto]

  telegraf:
    image: telegraf:1.30-alpine
    restart: unless-stopped
    volumes:
      - ./telegraf/telegraf.conf:/etc/telegraf/telegraf.conf:ro
    depends_on: [mosquitto]

volumes:
  mosquitto_data:
  nodered_data:
```

### Continuous Aggregates & Retention Policy in TimescaleDB
Per evitare che il database cresca all'infinito e velocizzare le dashboard Grafana su archi di 1 anno, si combinano **downsampling automatico** e **retention**:
```sql
-- Mantieni dati grezzi ad alta frequenza solo per 30 giorni
SELECT add_retention_policy('sensor_data', INTERVAL '30 days');

-- Comprimi automaticamente i chunk più vecchi di 7 giorni (riduzione disco ~90%)
ALTER TABLE sensor_data SET (
  timescaledb.compress,
  timescaledb.compress_segmentby = 'device_id'
);
SELECT add_compression_policy('sensor_data', INTERVAL '7 days');
```

### Verifica Rapida di Un Deploy Edge
```bash
# Controllare utilizzo RAM/CPU container su Edge
docker stats --no-stream

# Verificare coda persistente Mosquitto e stato bridge
mosquitto_sub -h localhost -t '$SYS/broker/store/messages/count' -C 1
mosquitto_sub -h localhost -t '$SYS/broker/connection/edge-to-cloud/state' -C 1
```
