# Dominio 2: Connettività & Protocolli di Rete IoT (20%)

## 1. Tassonomia delle Reti IoT: PAN, LAN, Mesh e LPWAN

La scelta del protocollo RF è quasi sempre un compromesso (*trade-off*) tra tre variabili fisiche: **Portata (Range)**, **Throughput (Bitrate)** e **Consumo Energetico (Power)**.

| Tecnologia | Banda / Standard | Range Tipico | Bitrate Max | Consumo | Topologia | IP Nativo | Caso d'Uso Ideale |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **Wi-Fi (802.11n/ax)** | 2.4 / 5 GHz | 30 – 100 m | 54 – 600+ Mbps | Alto | Star (AP) | Sì (IPv4/6) | Telecamere, elettrodomestici alimentati a rete, gateway |
| **BLE (5.x)** | 2.4 GHz | 10 – 100 m (Long Range Coded PHY) | 1 – 2 Mbps | Molto Basso | Star / Broadcast / Mesh | No (via GATT/IPSP) | Wearables, beacon, sensori vicini a smartphone/gateway |
| **Zigbee 3.0** | 2.4 GHz (802.15.4) | 10 – 100 m per hop | 250 kbps | Basso | Mesh (Coordinator/Router/End) | No (richiede hub) | Smart home (luci, prese), building automation |
| **Thread / Matter** | 2.4 GHz (802.15.4) | 10 – 100 m per hop | 250 kbps | Basso | Mesh auto-riparante (Border Router) | **Sì (IPv6 / 6LoWPAN)** | Smart home interoperabile multi-vendor (Apple/Google/Amazon) |
| **LoRaWAN** | Sub-GHz (EU868 / US915) | 2 – 5 km urbano; 15+ km rurale | 0.3 – 50 kbps | Ultra-Basso | Star-of-Stars | No (Gateway -> NS) | Agricoltura, smart metering, asset tracking rurale |
| **NB-IoT** | Bande LTE licenziate | 10+ km (ottima penetrazione indoor) | ~60–250 kbps | Basso (PSM/eDRX) | Cellulare (eNodeB) | Sì (IP/Non-IP) | Contatori acqua/gas interrati, smart parking |
| **LTE-M (Cat-M1)** | Bande LTE licenziate | 5 – 10 km | ~1 Mbps | Medio-Basso | Cellulare (handover pieno) | Sì | Fleet tracking mobile, allarmi con voce (VoLTE) |

---

## 2. Wi-Fi e Bluetooth Low Energy (BLE / GATT)

### Wi-Fi per IoT (e Wi-Fi 6 TWT)
Il Wi-Fi tradizionale penalizza i dispositivi a batteria per i tempi di associazione DHCP/WPA2 (1–3 secondi ad alta corrente). **Wi-Fi 6 (802.11ax)** introduce **Target Wake Time (TWT)**, che negozia finestre di risveglio programmate tra AP e dispositivo riducendo la contesa del canale e il consumo.

### Architettura BLE: GAP e GATT
- **GAP (Generic Access Profile)**: gestisce visibilità, advertising (canali 37, 38, 39 a 2.4 GHz) e ruoli di connessione (*Peripheral* che fa advertising vs *Central* che scansiona e si connette; oppure *Broadcaster/Observer* per iBeacon/Eddystone senza connessione).
- **GATT (Generic Attribute Profile)**: struttura gerarchica dei dati scambiati dopo la connessione, basata su **UUID** (16-bit per profili SIG standard come `0x180F` Battery Service, 128-bit per profili custom):

```text
GATT Server (Sensore BLE / Peripheral)
 └── Profile (es. Environmental Sensing)
      └── Service (UUID: 0x181A)
           ├── Characteristic: Temperature (UUID: 0x2A6E)
           │    ├── Value: 0x092E (23.50 °C, int16 * 0.01)
           │    ├── Properties: READ | NOTIFY
           │    └── Descriptor: CCCD (UUID: 0x2902) -> abilita Notify/Indicate
           └── Characteristic: Humidity (UUID: 0x2A6F)
```

- **Notify vs Indicate**: `Notify` invia dati dal Server al Client senza ACK applicativo (più veloce, meno overhead); `Indicate` richiede un ACK esplicito dal Client (affidabile).

#### Comandi CLI BLE su Linux (BlueZ)
```bash
# Avviare scansione BLE interattiva e ispezionare servizi GATT
bluetoothctl scan on
bluetoothctl connect AA:BB:CC:DD:EE:FF
bluetoothctl gatt.list-attributes AA:BB:CC:DD:EE:FF
bluetoothctl gatt.select-attribute /org/bluez/hci0/dev_AA_BB_CC_DD_EE_FF/service0010/char0011
bluetoothctl gatt.read
```

---

## 3. Reti Mesh IEEE 802.15.4: Zigbee, 6LoWPAN, Thread e Matter

Tutte si basano sullo standard fisico/MAC **IEEE 802.15.4** (MTU fisica di soli **127 byte**).

### 6LoWPAN (IPv6 over Low-Power Wireless Personal Area Networks)
IPv6 richiede una MTU minima di **1280 byte**, ma un frame IEEE 802.15.4 è lungo al massimo 127 byte (con soli ~81–102 byte utili). **6LoWPAN (RFC 6282)** risolve il problema fornendo un livello di adattamento tra MAC e IPv6 che esegue:
1. **Header Compression (IPHC / NHC)**: comprime i 40 byte dell'header IPv6 + 8 byte UDP fino a **2–7 byte** in rete locale.
2. **Frammentazione e Riassemblaggio**: spezza pacchetti IPv6 fino a 1280 byte in più frame 802.15.4.
3. **Neighbor Discovery ottimizzato**: riduce il multicast per risparmiare batteria sui nodi dormienti.

### Zigbee vs Thread vs Matter
- **Zigbee**: stack verticale proprietario (MAC 802.15.4 + Network/APS/ZCL). Richiede un **Coordinator** (Single Point of Failure se non ridondato) e un bridge applicativo per parlare con IP/Cloud.
- **Thread**: stack di **rete** aperto basato su **IPv6 + 6LoWPAN + UDP + DTLS**. Nessun single point of failure: se il *Leader* cade, un altro *Router* viene eletto automaticamente. Comunica con la LAN IP tramite uno o più **Thread Border Router** (senza traduzione di protocollo applicativo).
- **Matter** (ex CHIP, CSA): è un **livello applicativo unificato** basato su IPv6 che gira indifferentemente su **Thread**, **Wi-Fi** o **Ethernet** (usando **BLE** solo per il *commissioning* iniziale). Risolve la frammentazione degli ecosistemi smart home (un dispositivo Matter funziona nativamente con Apple Home, Google Home, Alexa e Home Assistant).

> **Trappola d'esame**: **Matter NON sostituisce Thread o Wi-Fi**. Matter è un *application layer* (modello dati + sicurezza + commissioning) che gira **sopra** Thread, Wi-Fi o Ethernet. Allo stesso modo, **Thread** non definisce comandi come "accendi luce", ma solo il trasporto IPv6 mesh affidabile.

---

## 4. LoRa e LoRaWAN (LPWAN Sub-GHz)

- **LoRa**: modulazione proprietaria a livello fisico (PHY) basata su **Chirp Spread Spectrum (CSS)** nelle bande ISM non licenziate (**EU868** in Europa, **US915** in Nord America, **AS923** in Asia). Elevatissima sensibilità di ricezione (fino a `-137 dBm`).
- **LoRaWAN**: protocollo MAC e architettura di rete gestita dalla LoRa Alliance.

```text
[End Node] --(LoRa RF)--> [Gateway (Packet Forwarder)] --(IP/UDP/TLS)--> [Network Server] --> [Application Server]
                           (trasparente, no decifratura)                  (deduplica, ADR,    (decifra FRMPayload
                                                                           NwkSKey MIC)        con AppSKey)
```

### Spreading Factor (SF7 – SF12) e Adaptive Data Rate (ADR)
| SF | Bitrate (BW 125 kHz) | Range | Time-on-Air (51 B) | Max Payload (EU868) | Consumo |
| :-: | :---: | :---: | :---: | :---: | :---: |
| **SF7** | ~5.47 kbps | Più corto | ~118 ms | **222 byte** | Minimo |
| **SF9** | ~1.76 kbps | Medio | ~390 ms | **115 byte** | Medio |
| **SF12** | ~250 bps | Massimo | ~2.46 s | **51 byte** | Massimo (~20x SF7) |

- **ADR (Adaptive Data Rate)**: il Network Server analizza l'SNR degli ultimi 20 uplink e comanda al nodo (se statico) di ridurre SF e potenza TX per ottimizzare batteria e capacità di rete. *Non va usato su dispositivi in rapido movimento.*
- **Duty Cycle EU868**: normativa ETSI limita le trasmissioni nella maggior parte delle sub-bande EU868 all'**1%** (36 secondi/ora per dispositivo). Se un pacchetto SF12 impiega 2.4 s *Time-on-Air*, il nodo deve attendere almeno $2.4 \times 99 \approx 237\text{ s}$ prima di trasmettere sulla stessa sub-banda.

### Classi di Dispositivi LoRaWAN (Class A, B, C)
- **Class A (All — obbligatoria)**: bidirezionale asincrona. Dopo ogni **Uplink**, il nodo apre solo **2 brevi finestre di ricezione** (`RX1` dopo 1 s, `RX2` dopo 2 s), poi torna in Deep Sleep. **Minimo consumo**, massima latenza per i downlink (il server deve aspettare il prossimo uplink).
- **Class B (Beacon)**: aggiunge finestre di ricezione programmate (*ping slots*) sincronizzate tramite **Beacon** periodici inviati dai gateway ogni 128 s. Latenza downlink deterministica, consumo intermedio.
- **Class C (Continuously listening)**: ricevitore sempre aperto tranne durante la trasmissione uplink. Latenza downlink quasi zero (es. lampioni stradali, attuatori elettrici), richiede alimentazione da rete.

### Attivazione LoRaWAN: OTAA vs ABP
- **OTAA (Over-The-Air Activation — Raccomandata)**: il dispositivo ha `DevEUI`, `JoinEUI` e `AppKey` (AES-128). Invia una `Join-Request`, riceve una `Join-Accept` e deriva dinamicamente le chiavi di sessione (`NwkSKey` per integrità/MAC e `AppSKey` per cifratura payload end-to-end).
- **ABP (Activation By Personalization)**: `DevAddr`, `NwkSKey` e `AppSKey` sono hardcoded nel firmware. Evita il Join, ma è meno sicura (chiavi statiche, rischio reset `FCnt` e replay attack).

---

## 5. LPWAN Cellulare: NB-IoT vs LTE-M (Cat-M1)

Entrambe sfruttano bande licenziate (nessun limite di duty cycle del 1%, QoS gestita dall'operatore) e usano due meccanismi di risparmio energetico 3GPP:
- **PSM (Power Saving Mode)**: il modem resta registrato in rete ma spegne la radio fino a 413 giorni (irraggiungibile da downlink finché non si sveglia per trasmettere).
- **eDRX (Extended Discontinuous Reception)**: estende l'intervallo di controllo del *paging* da pochi secondi fino a ~43 minuti (LTE-M) o ~3 ore (NB-IoT), bilanciando raggiungibilità e batteria.

| Caratteristica | NB-IoT (Cat-NB1/NB2) | LTE-M (Cat-M1) |
| :--- | :--- | :--- |
| **Larghezza di Banda** | 180 kHz (1 PRB) | 1.4 MHz |
| **Penetrazione Indoor/Interrati** | Eccellente (+20 dB MCL = 164 dB) | Buona (155 dB) |
| **Mobilità / Handover** | **No** (solo cell reselection in idle; pessimo su veicoli) | **Sì** (connected-mode handover completo) |
| **Supporto Voce (VoLTE)** | No | Sì |
| **Latenza** | 1.5 – 10 secondi | 50 – 100 ms |

> **Trappola d'esame**: Per un tracker GPS installato su camion in movimento in autostrada, scegli **LTE-M** (non NB-IoT, che non supporta l'handover fluido tra celle in movimento). Per un contatore idrico fisso in uno scantinato di cemento armato che invia 50 byte al giorno, scegli **NB-IoT**.


---

## 6. Link Budget RF, Calcolo RSSI/SNR e Comandi AT Modem Cellulari

### Link Budget RF (Decibel — dBm / dB)
Per verificare se un collegamento LoRaWAN o Sub-GHz è fisicamente realizzabile si calcola il **Link Budget**:
$$P_{\text{rx (dBm)}} = P_{\text{tx (dBm)}} + G_{\text{tx (dBi)}} - L_{\text{cavi}} - \text{FSPL} + G_{\text{rx (dBi)}}$$
- **Margine di Link**: $P_{\text{rx}} - \text{Sensitivity}_{\text{rx}}$ (es. se $P_{\text{rx}} = -115\text{ dBm}$ e la sensibilità LoRa SF12 è $-137\text{ dBm}$, il margine è $+22\text{ dB}$, ottimo anche in presenza di pioggia/fogliame).
- **RSSI vs SNR in LoRa**: grazie alla modulazione CSS, LoRa riesce a demodulare pacchetti **sotto il rumore di fondo** (SNR fino a `-20 dB` a SF12, mentre Wi-Fi richiede SNR positivo `+10/+25 dB`).
- **Zona di Fresnel**: anche con linea di vista ottica (*Line of Sight*), ostacoli nella prima zona di Fresnel degradano fortemente il segnale; alzare l'antenna del gateway di pochi metri migliora drasticamente la copertura.

### Struttura Frame LoRaWAN (PHYPayload)
```text
+------+--------------------------------------------+----------+
| MHDR |                MACPayload                  |   MIC    |
| 1 B  |  FHDR (7..22 B) | FPort (1 B) | FRMPayload |   4 B    |
+------+--------------------------------------------+----------+
        [DevAddr(4)|FCtrl(1)|FCnt(2)|FOpts]
```
- **Overhead fisso minimo**: **13 byte** di header/MIC per ogni pacchetto LoRaWAN (da sommare al payload applicativo).
- **MIC (Message Integrity Code, 4 byte)**: calcolato con AES-CMAC usando `NwkSKey`; previene la manomissione in transito.
- **FCnt (Frame Counter)**: contatore incrementale anti-replay; se un nodo ABP si riavvia azzerando `FCnt = 0`, il Network Server scarterà tutti i pacchetti fino al superamento dell'ultimo contatore visto!

### Comandi AT Reali per Modem NB-IoT / LTE-M (es. Quectel BG95 / u-blox SARA)
```text
# Verifica registrazione rete e qualità segnale (RSSI, RSRP, RSRQ)
AT+CEREG?
AT+CSQ
AT+QCSQ

# Abilita Power Saving Mode (PSM): T3412 (TAU) = 24 ore, T3324 (Active Time) = 20 secondi
AT+CPSMS=1,,,"00111000","00001010"

# Abilita eDRX su NB-IoT (ciclo 81.92 secondi)
AT+CEDRXS=1,5,"0101"

# Verifica stato PDP context e IP assegnato
AT+CGPADDR
```

### Matrice Decisionale Rapida ("Quando usare X vs Y")
- **Sensori in campo agricolo 10 km senza rete elettrica, 20 byte/ora** $\rightarrow$ **LoRaWAN Class A (OTAA)**.
- **Lampioni stradali 230 V su 8 km con accensione istantanea** $\rightarrow$ **LoRaWAN Class C**.
- **Contatore acqua in cantina sotterranea, 50 byte/giorno** $\rightarrow$ **NB-IoT (con PSM)**.
- **Tracker GPS su camion in autostrada con chiamate di emergenza** $\rightarrow$ **LTE-M (Cat-M1)**.
- **Lampadine e termostati smart home multi-ecosistema** $\rightarrow$ **Matter over Thread (+ BLE commissioning)**.
- **Sensore cardiaco indossabile collegato allo smartphone** $\rightarrow$ **BLE GATT (Indicate per allarmi, Notify per stream)**.
