# Dominio 3: Protocolli Applicativi & Messaging (20%)

## 1. MQTT (Message Queuing Telemetry Transport)

MQTT è il protocollo publish/subscribe leggero standard de facto per IoT (OASIS, versioni **3.1.1** e **5.0**). Gira su **TCP** (porta `1883` in chiaro, `8883` con TLS, `8083`/`8084` su WebSockets) con un header fisso minimo di soli **2 byte**.

```text
+---------------+   PUBLISH (topic: plant1/line2/temp)   +----------------+   Fan-out   +-----------------+
|  IoT Device   | -------------------------------------> |  MQTT Broker   | ----------> |  InfluxDB / BI  |
|  (Publisher)  | <------------------------------------- | (Mosquitto/EMQX| ----------> |  Alert Service  |
+---------------+   PUBACK (se QoS 1)                    +----------------+             +-----------------+
```

### Topic Hierarchy e Wildcard
I topic sono stringhe UTF-8 gerarchiche separate da `/` (case-sensitive): es. `factory/milan/oven01/temperature`.
- **`+` (Single-Level Wildcard)**: sostituisce esattamente un livello. `factory/+/oven01/temperature` matcha `factory/milan/oven01/temperature` ma NON `factory/milan/floor2/oven01/temperature`.
- **`#` (Multi-Level Wildcard)**: sostituisce zero o più livelli e **può comparire solo alla fine** del filtro. `factory/milan/#` matcha tutti i sotto-topic di Milano.
- **Regola di Best Practice**: mai iniziare un topic con `/` (crea un livello vuoto superfluo) e mai usare `#` in produzione su broker ad alto traffico senza ACL restrittive. I topic che iniziano con `$SYS/` sono riservati alle metriche interne del broker.

### Livelli di Quality of Service (QoS 0, 1, 2)
| QoS | Nome | Garanzia di Consegna | Handshake Pacchetti | Caso d'Uso |
| :-: | :--- | :--- | :--- | :--- |
| **0** | *At most once* | Best-effort (fire-and-forget), possibile perdita, nessun duplicato | `PUBLISH` (1 pkt) | Telemetria ad alta frequenza (es. temperatura ogni 1 s) |
| **1** | *At least once* | Consegna garantita, **possibili duplicati** (idempotenza lato consumer!) | `PUBLISH` -> `PUBACK` (2 pkt) | Eventi, allarmi, stato dispositivi, telemetria critica |
| **2** | *Exactly once* | Consegna esatta senza duplicati (massimo overhead di rete/RAM) | `PUBLISH` -> `PUBREC` -> `PUBREL` -> `PUBCOMP` (4 pkt) | Transazioni di fatturazione, comandi irreversibili |

> **Trappola d'esame**: Il QoS effettivo tra Publisher e Subscriber è sempre il **minimo** tra il QoS pubblicato dal Publisher e il QoS sottoscritto dal Subscriber (`min(QoS_pub, QoS_sub)`). Inoltre, **AWS IoT Core NON supporta QoS 2** (solo QoS 0 e 1).

### Retained Messages, LWT e Clean Session / Session Expiry
- **Retained Message (`retain=true`)**: il broker memorizza **l'ultimo** messaggio per quel topic e lo consegna immediatamente a qualsiasi nuovo subscriber appena si sottoscrive. Utile per lo *stato corrente* (es. `valve/01/state = OPEN`). Per cancellare un messaggio retained si pubblica un payload vuoto (0 byte) con `retain=true`.
- **Last Will and Testament (LWT)**: messaggio pre-registrato nel pacchetto `CONNECT`. Se il client si disconnette **in modo anomalo** (timeout Keep-Alive scaduto di $1.5 \times \text{KeepAlive}$, crash TCP senza `DISCONNECT`), il broker pubblica automaticamente il LWT (es. `devices/node01/status = offline` con `retain=true`). Se il client invia un `DISCONNECT` pulito, il LWT **non** viene pubblicato.
- **Persistent Session (`clean_session=false` in 3.1.1 / `Session Expiry Interval > 0` in 5.0)**: il broker conserva sottoscrizioni e messaggi QoS 1/2 in coda mentre il client è offline.
- **Novità chiave di MQTT 5.0**: *Shared Subscriptions* (`$share/<group>/<topic>` per load balancing tra worker backend), *Message Expiry Interval*, *Topic Aliases* (risparmio banda sostituendo topic lunghi con interi), *Reason Codes* dettagliati e *Request/Response* (`Response Topic` + `Correlation Data`).

### Sparkplug B (IIoT su MQTT)
MQTT standard è *payload-agnostic*, causando silos non interoperabili in fabbrica. **Eclipse Sparkplug B** standardizza MQTT per l'Industrial IoT (SCADA/PLC/MES) definendo:
1. **Namespace Rigido**: `spBv1.0/<group_id>/<message_type>/<edge_node_id>[/<device_id>]`.
2. **State Management deterministico**:
   - `NBIRTH` / `DBIRTH`: certificati di nascita con schema completo delle metriche e alias.
   - `NDATA` / `DDATA`: invio *Report by Exception* (solo metriche variate, risparmiando fino all'80% di banda).
   - `NDEATH` / `DDEATH`: implementati tramite **MQTT LWT** (`bdSeq` crescente) per notificare immediatamente la perdita di un nodo.
   - `NCMD` / `DCMD`: comandi verso il campo.
3. **Payload binario compatto**: serializzato in **Protocol Buffers (Protobuf)**.

#### Esempio Comandi CLI Mosquitto (`mosquitto_pub` / `mosquitto_sub`)
```bash
# Pubblicazione sicura su TLS 8883 con QoS 1, Retained e Last Will (LWT)
mosquitto_pub -h broker.iot.local -p 8883 \
  --cafile /etc/mosquitto/certs/ca.crt \
  --cert /etc/mosquitto/certs/dev01.crt --key /etc/mosquitto/certs/dev01.key \
  -i dev01 -q 1 -r \
  --will-topic "factory/milan/dev01/status" --will-payload "offline" --will-qos 1 --will-retain \
  -t "factory/milan/dev01/telemetry" -m '{"temp":24.6,"hum":52.1}'

# Sottoscrizione con Shared Subscription MQTT 5.0 (load balancing tra 2 worker)
mosquitto_sub -V mqttv5 -h broker.iot.local -p 8883 --cafile ca.crt \
  -t '$share/ingestors/factory/+/+/telemetry' -v
```

---

## 2. CoAP (Constrained Application Protocol) e DTLS

**CoAP (RFC 7252)** è un protocollo applicativo RESTful progettato per dispositivi altamente vincolati (Class 1: 10 KB RAM, 100 KB Flash) su reti lossy (6LoWPAN, Thread, NB-IoT).
- **Trasporto**: **UDP** (porta `5683` in chiaro, `5684` con **DTLS** — *Datagram TLS*).
- **Header binario compatto**: solo **4 byte fissi** (Ver, Type, TKL, Code, Message ID).
- **Metodi REST**: `GET`, `POST`, `PUT`, `DELETE` con codici di risposta simili a HTTP (`2.05 Content`, `2.01 Created`, `4.04 Not Found`).
- **4 Tipi di Messaggio**:
  - `CON` (*Confirmable*): affidabile, richiede `ACK` con lo stesso Message ID (ritrasmissione con backoff esponenziale).
  - `NON` (*Non-confirmable*): fire-and-forget, nessun ACK.
  - `ACK` (*Acknowledgement*): conferma un `CON` (può trasportare risposta *piggybacked*).
  - `RST` (*Reset*): rifiuto/errore su un messaggio ricevuto.
- **CoAP Observe (RFC 7641)**: estensione pub/sub leggera dove un client registra l'osservazione di una risorsa e riceve notifiche ad ogni cambio stato.
- **Resource Discovery**: endpoint standard `GET /.well-known/core` (formato CoRE Link Format) che elenca tutte le risorse del nodo.

```text
Struttura Header Fisso CoAP (4 Byte / 32 Bit):
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|Ver| T |  TKL  |      Code     |          Message ID           |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|   Token (0..8 byte) ...       |   Options (Delta-encoded)     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|1 1 1 1 1 1 1 1|    Payload (se presente; 0xFF = marker) ...
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

---

## 3. HTTP/REST vs WebSockets vs MQTT vs CoAP

| Criterio | MQTT | CoAP | HTTP/REST | WebSockets |
| :--- | :--- | :--- | :--- | :--- |
| **Trasporto** | TCP (TLS) | UDP (DTLS) | TCP (TLS) | TCP (Upgrade HTTP -> WS/WSS) |
| **Modello** | Publish / Subscribe (Broker) | Request / Response (+ Observe) | Request / Response | Full-Duplex Streaming |
| **Header Minimo** | 2 byte | 4 byte | 100+ byte (testuale HTTP/1.1) | 2–14 byte (dopo handshake) |
| **Overhead / Batteria** | Basso (connessione persistente) | **Minimo** (stateless UDP) | Alto (handshake + header verbosi) | Medio (connessione sempre aperta) |
| **NAT / Firewall** | Buono (outbound TCP 8883/443) | Complesso (UDP timeout su NAT) | **Ottimo** (porte 80/443 ovunque) | Ottimo (porte 80/443) |
| **Quando usarlo** | Telemetria 1-to-N, comandi bidirezionali, IIoT | Nodi constrained NB-IoT/6LoWPAN/Thread | API Cloud, integrazioni web, upload firmware | Dashboard live browser, streaming bidirezionale |

> **Trappola d'esame**: Se un dispositivo constrained su rete **6LoWPAN** o **NB-IoT** deve inviare 20 byte di telemetria ogni 30 minuti evitando l'overhead del 3-way handshake TCP, la scelta corretta è **CoAP over UDP/DTLS** (eventualmente con **LwM2M** sopra CoAP per device management), NON HTTP/REST e NON WebSockets.

---

## 4. Serializzazione Payload: JSON vs Protobuf vs CBOR

In IoT la dimensione del payload impatta direttamente **consumo batteria (Time-on-Air)**, **costi SIM cellulari** e **limiti MTU** (es. 51 byte su LoRaWAN SF12).

| Formato | Tipo | Schema | Dimensione Media | Parsing CPU/RAM | Caso d'Uso IoT |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **JSON** | Testuale (UTF-8) | Schema-less | 100% (baseline) | Medio (string parsing) | Debug, API REST, Wi-Fi/Ethernet con banda ampia |
| **CBOR** (RFC 8949) | Binario (JSON-like) | Schema-less (self-describing) | ~45–65% di JSON | Molto Basso | CoAP, dispositivi constrained, FIDO2/COSE, LwM2M |
| **Protobuf** | Binario | **Rigido (`.proto`)** | ~25–45% di JSON | Minimo | Sparkplug B, gRPC, grandi flotte con banda limitata |

### Esempio Comparativo dello Stesso Messaggio
- **JSON (54 byte)**: `{"id":"s01","temp":23.45,"hum":61,"ts":1733270400}`
- **Protobuf (`.proto` -> ~18 byte binari)**:
```protobuf
syntax = "proto3";
message SensorReading {
  string id = 1;       // field tag 1 (non trasmette il nome "id"!)
  float temp = 2;      // 4 byte IEEE 754
  uint32 hum = 3;      // varint encoding
  uint64 ts = 4;       // varint encoding
}
```
- **CBOR (~28–34 byte binari, o ~16 byte con chiavi intere `{1:"s01",2:23.45,3:61,4:1733270400}`)**: non richiede distribuzione di file `.proto` ma riduce drasticamente i byte rispetto a JSON, supportando nativamente *byte strings* (evitando l'espansione del +33% del Base64 in JSON).


---

## 5. Anatomia Binaria del Pacchetto MQTT e Flussi QoS

Comprendere la struttura binaria di MQTT aiuta a fare troubleshooting con `tcpdump`/`Wireshark` (`mqtt` dissector) e a stimare il consumo di banda:

```text
Fixed Header (minimo 2 byte):
+---------------------------+---------------------------+
| Byte 1: Type (4b) | Flags (4b: DUP, QoS[2], RETAIN)  |
+---------------------------+---------------------------+
| Byte 2..5: Remaining Length (Variable Byte Integer)  |
+---------------------------+---------------------------+
| Variable Header (Topic Name, Packet ID se QoS > 0)   |
+---------------------------+---------------------------+
| Payload (opzionale, binario o UTF-8)                 |
+---------------------------+---------------------------+
```

### Sequenze Handshake QoS 1 vs QoS 2
```text
QoS 1 (At least once - 2 pacchetti):
  Client --- PUBLISH (PacketID=42, DUP=0) ---> Broker
  Client <-- PUBACK  (PacketID=42) ----------- Broker
  (Se PUBACK si perde, Client ritrasmette PUBLISH con DUP=1 -> possibile duplicato!)

QoS 2 (Exactly once - 4 pacchetti):
  Client --- PUBLISH (PacketID=42) ---> Broker  [Broker salva PacketID=42]
  Client <-- PUBREC  (PacketID=42) ---- Broker
  Client --- PUBREL  (PacketID=42) ---> Broker  [Broker rilascia stato PacketID=42]
  Client <-- PUBCOMP (PacketID=42) ---- Broker
```

### Comandi Reali di Diagnostica CoAP (`coap-client` / `libcoap`)
```bash
# Resource Discovery standard su nodo CoAP (porta UDP 5683)
coap-client -m get coap://[fe80::1234]:5683/.well-known/core

# Lettura risorsa temperatura con messaggio Confirmable (CON) su CoAP/DTLS (porta 5684)
coap-client -m get -u "sensor01" -k "SecretPSK123" coaps://10.0.0.50:5684/sensors/temp

# Sottoscrizione asincrona tramite CoAP Observe (-s 60 osserva per 60 secondi)
coap-client -m get -s 60 coap://10.0.0.50:5683/sensors/temp
```

### LwM2M (Lightweight M2M) sopra CoAP/DTLS
Nelle flotte cellulari NB-IoT/LTE-M, **OMA LwM2M** standardizza il *device management* sopra **CoAP/DTLS** usando oggetti numerici standardizzati (IPSO Smart Objects):
- `/3/0/9` = Livello Batteria (`Device` object ID `3`, instance `0`, resource `9`).
- `/5/0/1` = Firmware Update Package URI (`Firmware Update` object ID `5`).
- `/3303/0/5700` = Valore sensore temperatura (`Temperature` object ID `3303`).

### Scenari Comparativi ("Quando usare X vs Y")
- **MQTT QoS 0 vs QoS 1**: usa **QoS 0** per misure periodiche frequenti (se perdi 1 campione ogni secondo, il successivo arriva subito); usa **QoS 1** per allarmi, transizioni di stato e conteggi (implementando idempotenza lato backend tramite `timestamp` o `seq_id`).
- **MQTT vs CoAP**: usa **MQTT** se hai TCP stabile e architettura broker pub/sub 1-to-N; usa **CoAP/DTLS** se hai nodi UDP constrained (6LoWPAN, Thread, NB-IoT) che vogliono evitare l'overhead TCP.
- **Protobuf vs CBOR**: usa **Protobuf** quando controlli sia firmware sia backend (massima compressione, tipizzazione forte, Sparkplug B); usa **CBOR** quando vuoi compattezza binaria senza distribuire schemi `.proto` o su standard IETF (CoAP/COSE).
