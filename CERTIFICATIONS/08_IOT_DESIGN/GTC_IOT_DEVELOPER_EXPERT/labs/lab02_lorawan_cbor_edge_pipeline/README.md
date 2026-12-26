# Lab 02 — Pipeline Edge: Simulazione Sensore ADC/LoRaWAN, Encoding CBOR, Ingestion Time-Series & Digital Twin

## Obiettivo
Costruire in `/tmp/gtc_lab02` una pipeline IoT end-to-end in Python che:
1. Simula un nodo MCU a batteria (ADC 12-bit + calcolo **Power Budget** e **Duty Cycle LoRaWAN EU868**).
2. Confronta la dimensione del payload in **JSON** vs **CBOR** (o packing binario `struct`) rispetto al limite di 51 byte di LoRaWAN SF12.
3. Implementa un **Edge Gateway** con *deadbanding*, generazione di **InfluxDB Line Protocol** e riconciliazione di un **Digital Twin (Device Shadow)** (`desired` / `reported` / `delta`).

## Domini Coperti
- **Dominio 1 (20%)**: Campionamento ADC 12-bit, conversione ingegneristica, calcolo Power Budget.
- **Dominio 2 (20%)**: Vincoli LoRaWAN EU868 (MTU SF12 = 51 byte, duty cycle 1%).
- **Dominio 3 (20%)**: Serializzazione binaria compatta vs JSON.
- **Dominio 4 (20%)**: Edge filtering, InfluxDB Line Protocol, Digital Twin Shadow reconciliation.

## Prerequisiti
- Python 3.8+ (solo libreria standard; opzionale `cbor2` se installato, altrimenti lo script usa un encoder CBOR/binario autonomo senza dipendenze esterne).

---

## Step 1 — Creazione Workspace e Simulatore Nodo MCU (ADC + Power Budget + Payload Binario)

```bash
mkdir -p /tmp/gtc_lab02
cd /tmp/gtc_lab02

cat << 'EOF' > sensor_node.py
import json, struct, time, random

# Parametri Hardware Nodo (ESP32/STM32 + Radio LoRa SX1276)
ADC_BITS = 12
V_REF = 3.3
BATTERY_MAH = 2400.0
DERATING = 0.80

def sample_adc_temp_c():
    # Simula lettura ADC 12-bit (0..4095) di un sensore TMP36: V = 0.5V + 0.01V/°C
    raw = random.randint(880, 960)
    voltage = (raw / (2**ADC_BITS - 1)) * V_REF
    temp_c = (voltage - 0.5) * 100.0
    return raw, round(voltage, 4), round(temp_c, 2)

def compute_power_budget(period_s=1800, active_s=2.5, i_active_ma=55.0, i_sleep_ua=15.0):
    i_sleep_ma = i_sleep_ua / 1000.0
    i_avg = ((i_active_ma * active_s) + (i_sleep_ma * (period_s - active_s))) / period_s
    hours = (BATTERY_MAH * DERATING) / i_avg
    return round(i_avg, 4), round(hours / 24.0 / 365.0, 2)

def encode_binary_payload(dev_num, temp_c, hum_pct, batt_mv, ts):
    # Packing compatto Big-Endian: DevID(H), Temp*100(h), Hum*100(H), Batt_mV(H), Timestamp(I) = 12 byte
    return struct.pack(">HhHHI", dev_num, int(temp_c * 100), int(hum_pct * 100), batt_mv, ts)

if __name__ == "__main__":
    raw, v, temp = sample_adc_temp_c()
    hum = round(random.uniform(45.0, 62.0), 2)
    batt_mv = 3620
    ts = int(time.time())

    json_payload = json.dumps({
        "device_id": "agri_node_0042",
        "temp_c": temp,
        "hum_pct": hum,
        "batt_mv": batt_mv,
        "ts": ts
    }).encode("utf-8")

    bin_payload = encode_binary_payload(42, temp, hum, batt_mv, ts)
    i_avg, years = compute_power_budget()

    print(f"[ADC 12-bit] raw={raw} -> V={v}V -> Temp={temp} °C")
    print(f"[POWER] I_avg={i_avg} mA | Autonomia stimata (2400mAh @80%): {years} anni")
    print(f"[PAYLOAD] JSON={len(json_payload)} byte (SF12 max=51B -> {'OK' if len(json_payload)<=51 else 'OVERFLOW!'})")
    print(f"[PAYLOAD] BIN ={len(bin_payload)} byte (hex={bin_payload.hex()}) -> Risparmio: {100*(1-len(bin_payload)/len(json_payload)):.1f}%")

    # Verifica Duty Cycle EU868 (1%): con ToA = 1.48s a SF12 per 12B -> min interval = ToA * 99
    toa_s = 1.48
    min_interval_s = toa_s * 99
    print(f"[LORAWAN EU868] ToA={toa_s}s -> Intervallo minimo legale (1% duty cycle): {min_interval_s:.1f}s")

    # Salva burst di 5 frame binari per il Gateway Edge
    with open("/tmp/gtc_lab02/uplink_frames.bin", "wb") as f:
        for i, t_sim in enumerate([22.10, 22.25, 22.30, 23.40, 23.45]):
            f.write(encode_binary_payload(42, t_sim, 55.0 + i, batt_mv - i*5, ts + i*60))
    print("[OK] Scritti 5 frame binari in /tmp/gtc_lab02/uplink_frames.bin")
EOF

python3 sensor_node.py
```

**Output atteso**:
- JSON supera i 51 byte (`OVERFLOW!` su LoRaWAN SF12), mentre il payload binario occupa solo **12 byte** (~85% di risparmio).
- Autonomia stimata ~2.4 anni con invio ogni 30 minuti.

---

## Step 2 — Edge Gateway: Decodifica, Deadbanding e InfluxDB Line Protocol

Crea lo script del gateway Edge che decodifica i frame binari, applica un **deadband filter** ($\Delta T \ge 0.5\ ^\circ\text{C}$) per ridurre le scritture verso il Cloud e genera righe valide in **InfluxDB Line Protocol** (rispettando la regola della bassa cardinalità nei Tags):

```bash
cat << 'EOF' > edge_gateway.py
import struct

FRAME_FMT = ">HhHHI"
FRAME_SIZE = struct.calcsize(FRAME_FMT)
DEADBAND_C = 0.5

last_sent_temp = None
line_protocol_out = []

with open("/tmp/gtc_lab02/uplink_frames.bin", "rb") as f:
    raw_bytes = f.read()

for offset in range(0, len(raw_bytes), FRAME_SIZE):
    dev_num, temp_x100, hum_x100, batt_mv, ts = struct.unpack_from(FRAME_FMT, raw_bytes, offset)
    temp_c = temp_x100 / 100.0
    hum_pct = hum_x100 / 100.0

    # Deadband filtering su Edge
    if last_sent_temp is not None and abs(temp_c - last_sent_temp) < DEADBAND_C:
        print(f"[EDGE FILTER] Scartato campione ridondante: temp={temp_c}°C (delta < {DEADBAND_C}°C)")
        continue

    last_sent_temp = temp_c
    # InfluxDB Line Protocol: Tags = bassa cardinalità (site, device_id), Fields = misure
    lp = f"agri_telemetry,site=po_valley,device_id=agri_node_{dev_num:04d} temp_c={temp_c},hum_pct={hum_pct},batt_mv={batt_mv}i {ts}000000000"
    line_protocol_out.append(lp)
    print(f"[EDGE INGEST] {lp}")

with open("/tmp/gtc_lab02/influx_batch.lp", "w") as out:
    out.write("\n".join(line_protocol_out) + "\n")

print(f"\n[SUMMARY] Frame ricevuti: {len(raw_bytes)//FRAME_SIZE} | Inoltrati al TSDB: {len(line_protocol_out)}")
EOF

python3 edge_gateway.py
```

**Output atteso**:
Dei 5 campioni (`22.10, 22.25, 22.30, 23.40, 23.45`), vengono inoltrati solo **2 campioni** (`22.10` e `23.40`), riducendo del **60%** il traffico WAN verso il Cloud.

---

## Step 3 — Riconciliazione Digital Twin (Device Shadow `desired` / `reported` / `delta`)

Simula il ciclo di configurazione remota di un nodo in Deep Sleep tramite Shadow JSON:

```bash
cat << 'EOF' > digital_twin_sim.py
import json

shadow = {
    "state": {
        "desired":  {"sample_interval_s": 900, "valve_open": True},
        "reported": {"sample_interval_s": 1800, "valve_open": False, "fw": "1.2.0"}
    },
    "version": 7
}

def compute_delta(s):
    d, r = s["state"]["desired"], s["state"]["reported"]
    return {k: v for k, v in d.items() if r.get(k) != v}

delta = compute_delta(shadow)
print("[CLOUD] Delta pendente per il nodo al prossimo risveglio:", json.dumps(delta))

# Il nodo si sveglia, riceve il delta, applica le impostazioni e aggiorna 'reported'
for k, v in delta.items():
    print(f"[DEVICE] Applico parametro {k} = {v}")
    shadow["state"]["reported"][k] = v

shadow["version"] += 1
new_delta = compute_delta(shadow)
print(f"[CLOUD] Shadow riconciliato (v{shadow['version']}). Delta residuo: {new_delta}")
EOF

python3 digital_twin_sim.py
```

**Output atteso**:
- Delta iniziale: `{"sample_interval_s": 900, "valve_open": true}`
- Dopo applicazione e sync: `Shadow riconciliato (v8). Delta residuo: {}`

---

## Step 4 — Verifica Finale e Pulizia

```bash
cat /tmp/gtc_lab02/influx_batch.lp
rm -rf /tmp/gtc_lab02
```

### Checklist di Verifica
- [x] Calcolato il Power Budget e verificato il rispetto del duty cycle 1% EU868.
- [x] Dimostrato come il packing binario (12 byte) rispetti l'MTU di LoRaWAN SF12 (51 byte) a differenza di JSON.
- [x] Applicato il deadband filtering su Edge generando InfluxDB Line Protocol senza esplosione di cardinalità.
- [x] Verificato il flusso `desired` -> `delta` -> `reported` di un Digital Twin.
