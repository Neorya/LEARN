# Modulo 02 — Architettura di Rete Industriale, Protocolli & Segmentazione

Questo modulo affronta i livelli fisici e applicativi delle reti OT: interfacce seriali (**RS-232/485**), protocolli industriali (**Modbus RTU/TCP, DNP3, Profinet, OPC-UA, BACnet**), progettazione della **IDMZ (Industrial DMZ)**, **Data Diodes** e monitoraggio passivo.

---

## 1. Comunicazioni Seriali Industriali: RS-232 vs RS-485

Molti impianti utilizzano ancora bus seriali ai Livelli 0 e 1, spesso convertiti su Ethernet tramite **Serial-to-Ethernet Gateway** (punti critici da proteggere).

| Parametro | RS-232 | RS-485 (TIA/EIA-485) |
| :--- | :--- | :--- |
| **Topologia** | Point-to-Point (1 trasmettitore, 1 ricevitore) | **Multi-drop / Bus** (fino a 32 unità standard, estendibile con repeater) |
| **Segnalazione** | Single-ended (riferita a massa) | **Differenziale** (coppia intrecciata A/B: elevata immunità ai disturbi EMI) |
| **Distanza Massima** | ~15 metri (50 ft) | Fino a **1.200 metri** (4.000 ft) a bassi baud rate |
| **Modalità** | Full-Duplex | Half-Duplex (2 fili) o Full-Duplex (4 fili) |
| **Sicurezza Nativa** | Nessuna (in chiaro, nessuna autenticazione) | Nessuna (in chiaro, vulnerabile a tap fisico sul bus) |

> **Trappola d'esame**: I convertitori Serial-to-Ethernet (es. Moxa NPort) spesso espongono una porta TCP raw (es. 4001) o un'interfaccia web con credenziali di default. Se posizionati senza firewall, consentono a un host in rete Ethernet di inviare comandi seriali non autenticati direttamente a un RTU/PLC legacy.

---

## 2. Protocolli Industriali Fondamentali

La maggior parte dei protocolli OT storici è stata progettata per affidabilità e semplicità, **senza autenticazione né cifratura**.

### 2.1 Modbus (RTU / ASCII / TCP)
- **Porta standard**: **TCP/502** (Modbus TCP).
- **Architettura**: Client/Server (storicamente Master/Slave). Il client invia richieste; il server (PLC/RTU) risponde.
- **Modello Dati (4 tabelle)**:
  1. *Coils* (0xxxx): 1 bit, Read/Write (uscite digitali).
  2. *Discrete Inputs* (1xxxx): 1 bit, Read-Only (ingressi digitali).
  3. *Input Registers* (3xxxx): 16 bit, Read-Only (ingressi analogici).
  4. *Holding Registers* (4xxxx): 16 bit, Read/Write (setpoint, parametri).
- **Struttura Frame Modbus TCP (MBAP Header + PDU)**:
  ```text
  +----------------+-------------+--------+---------+---------------+--------------+
  | Transaction ID | Protocol ID | Length | Unit ID | Function Code | Data Payload |
  |    (2 byte)    |  (0x0000)   | (2 B)  | (1 B)   |    (1 byte)   |   (N byte)   |
  +----------------+-------------+--------+---------+---------------+--------------+
  |<----------------- MBAP Header (7 byte) -------->|<--------- PDU -------------->|
  ```
- **Function Codes (FC) Critici da Monitorare**:
  - `FC 01` (Read Coils), `FC 02` (Read Discrete Inputs), `FC 03` (Read Holding Registers), `FC 04` (Read Input Registers) -> **Sola lettura**.
  - `FC 05` (Write Single Coil), `FC 06` (Write Single Register), `FC 15 / 0x0F` (Write Multiple Coils), `FC 16 / 0x10` (Write Multiple Registers) -> **Scrittura critica** (modifica fisica del processo).
  - `FC 08` (Diagnostics) e `FC 43` (Read Device Identification) -> spesso usati in ricognizione.
- **Sicurezza**: Modbus TCP standard è **in chiaro e privo di autenticazione**. Esiste l'estensione **Modbus/TCP Security (TCP/802)** basata su TLS 1.2+ con autenticazione mutua X.509, ma la diffusione sul campo è ancora limitata.

### 2.2 DNP3 (Distributed Network Protocol v3 — IEEE 1815)
- **Settore tipico**: Reti elettriche (SCADA/sottostazioni), acqua e gas (soprattutto Nord America).
- **Porta standard**: **TCP/UDP 20000**.
- **Caratteristiche distintive**:
  - Supporta **Unsolicited Responses** (l'Outstation/RTU può inviare allarmi al Master senza attendere polling).
  - Supporta **Time Synchronization** e buffering degli eventi con timestamp preciso (fondamentale per l'analisi *Sequence of Events* in sottostazione).
  - Operazione sicura in due fasi per comandi critici: **Select-Before-Operate (SBO)** (`FC 03 Select` seguito da `FC 04 Operate`), alternativa a `Direct Operate` (`FC 05`).
- **Sicurezza**: **DNP3 Secure Authentication (SAv5 / SAv6)** utilizza HMAC challenge-response (autenticazione a livello applicativo, non cifratura) per proteggere i comandi critici. Per la confidenzialità si incapsula su TLS (TCP/19999) o tunnel VPN IPSec.

### 2.3 Profinet (PROFINET IO)
- **Settore tipico**: Automazione manifatturiera e di fabbrica (molto diffuso con Siemens).
- **Architettura**: Basato su Ethernet standard con profili real-time:
  - **PROFINET NRT** (Non-Real-Time): TCP/UDP IP standard per configurazione e diagnostica (es. UDP/34964).
  - **PROFINET RT** (Real-Time): bypassa lo stack TCP/IP operando direttamente a **Layer 2** con **EtherType `0x8892`** e VLAN priority tagging (802.1Q) per latenze di 1–10 ms.
  - **PROFINET IRT** (Isochronous Real-Time): richiede switch hardware dedicati per sincronizzazione sub-millisecondo (< 1 ms, es. motion control).
- **Protocollo ausiliario**: **DCP (Discovery and Configuration Protocol)** a Layer 2 per assegnare nomi e IP ai dispositivi (privo di autenticazione -> rischio di spoofing/riconfigurazione se il Layer 2 non è segregato).

### 2.4 OPC Classic vs OPC-UA (Unified Architecture — IEC 62541)
- **OPC Classic (OPC DA/HDA/A&E)**: basato su **Microsoft DCOM/RPC**. Estremamente difficile da proteggere con firewall perché apre dinamicamente porte effimere alte (TCP 135 + range 49152–65535) ed è vincolato a Windows.
- **OPC-UA**: moderno, multipiattaforma (Linux/Windows/embedded), usa **una singola porta TCP** (default **TCP/4840**).
  - **Sicurezza nativa**: supporta certificati **X.509** per autenticazione applicativa mutua, modalità `Sign` e `SignAndEncrypt` (es. profilo `Basic256Sha256` o `Aes128_Sha256_RsaOaep`).
  - **Attenzione**: OPC-UA consente anche la modalità `SecurityPolicy: None`, che va disabilitata in produzione.

### 2.5 BACnet (Building Automation and Control Networks)
- **Settore tipico**: BMS (Building Management Systems — HVAC, illuminazione, controllo accessi, antincendio).
- **Porta standard**: **UDP/47808** (`0xBAC0`) per BACnet/IP.
- **Sicurezza**: BACnet/IP storico è privo di cifratura e autenticazione; spesso usa broadcast UDP (`Who-Is` / `I-Am`). La versione moderna **BACnet/SC (Secure Connect)** introduce TLS 1.3 su WebSockets con PKI X.509.

---

## 3. Tabella Comparativa Rapida dei Protocolli

| Protocollo | Porta / Layer | Settore Principale | Sicurezza Nativa | Controllo Compensativo Tipico |
| :--- | :--- | :--- | :--- | :--- |
| **Modbus TCP** | TCP/502 (TLS: 802) | Trasversale (PLC/RTU) | Nessuna (in chiaro) | Firewall DPI (blocco FC scrittura da IP non autorizzati) |
| **DNP3** | TCP/UDP 20000 | Energia, Acqua/Gas | SAv5/v6 (HMAC), TLS (19999) | VPN IPSec tra sottostazione e centro controllo + SBO |
| **Profinet** | Layer 2 (`0x8892`), UDP/34964 | Manifatturiero | Minima (Class 1/2/3 recenti) | Segregazione VLAN/L2, Port Security (802.1X/MAC binding) |
| **OPC-UA** | TCP/4840 | Scambio dati L2/L3/L4 | Forte (X.509 + TLS/Sign&Encrypt) | Disabilitare policy `None`, gestire PKI dedicata |
| **BACnet/IP** | UDP/47808 | Building Automation | Nessuna (BACnet/SC usa TLS 1.3) | VLAN BMS isolata dalla rete corporate e OT critica |

---

## 4. Segmentazione Avanzata: IDMZ e Data Diodes

### 4.1 Architettura IDMZ (Industrial DMZ — Purdue Level 3.5)
La IDMZ agisce come zona cuscinetto (**buffer zone**) tra IT (Livello 4) e OT (Livello 3). **Nessun pacchetto può attraversare direttamente entrambi i firewall** (no pass-through).

```text
  [ Livello 4: IT ] ---> [ Firewall Esterno (IT) ] ---> [ IDMZ (Liv. 3.5) ]
                                                        | - Historian Mirror (Push/Pull)
                                                        | - Patch Staging Server
                                                        | - Remote Access Jump Host
                                                        | - AV Update Relay
  [ Livello 3: OT ] <--- [ Firewall Interno (OT) ] <----+
```

**Principio chiave (Dual-Homed Firewall vs Dual-Firewall)**: in ambienti critici si preferiscono **due firewall distinti** (spesso di vendor diversi per evitare vulnerabilità comuni) che separano IT-IDMZ e IDMZ-OT.

### 4.2 Data Diodes (Unidirectional Security Gateways)
Un **Data Diode** è un dispositivo hardware che garantisce fisicamente il flusso dati in **una sola direzione** (es. da OT Livello 3 verso IT Livello 4):
- **Meccanismo fisico**: il lato sorgente (OT) contiene solo un **LED/Laser trasmettitore (TX)**; il lato destinazione (IT) contiene solo un **fotodiodo ricevitore (RX)**. Non esiste alcun percorso fisico di ritorno (impossibile stabilire TCP 3-way handshake nativo).
- **Funzionamento applicativo**: richiede due server proxy (uno sul lato OT che incapsula i dati su UDP con Forward Error Correction, e uno sul lato IT che ricostruisce il flusso per l'Historian aziendale o il SIEM).
- **Quando usarlo**: invio di telemetria, log SIEM o replica Historian da reti ad altissima criticità (centrali nucleari, raffinerie, reti di trasmissione) verso la rete corporate.

> **Trappola d'esame**: Un Data Diode hardware garantisce l'impossibilità fisica di attacchi di ritorno dalla rete IT alla rete OT, ma **non** ispeziona i contenuti in uscita e **non** può essere usato direttamente per protocolli che richiedono ACK bidirezionali (come TCP puro o Modbus richiesta/risposta) senza appositi proxy applicativi ai due estremi.

---

## 5. Monitoraggio Passivo e Comandi CLI Operativi

In OT il monitoraggio di rete deve essere **passivo** tramite **Network TAP** (preferito per zero impatto e cattura di errori fisici) o **SPAN / Mirror Port** su switch gestiti.

### Comandi `tcpdump` e `tshark` per Analisi ICS

```bash
# 1. Cattura passiva di traffico Modbus TCP su interfaccia collegata a TAP/SPAN
sudo tcpdump -i eth1 -nn -s 0 'tcp port 502' -w /tmp/modbus_baseline.pcap

# 2. Analisi con tshark: estrazione di IP sorgente, destinazione e Modbus Function Code
tshark -r /tmp/modbus_baseline.pcap -Y "modbus" \
  -T fields -e frame.time_relative -e ip.src -e ip.dst -e modbus.func_code -e modbus.reference_num

# 3. Individuare esclusivamente comandi di SCRITTURA Modbus (FC 05, 06, 15, 16)
tshark -r /tmp/modbus_baseline.pcap \
  -Y "modbus.func_code in {5 6 15 16}" \
  -T fields -e ip.src -e ip.dst -e modbus.func_code

# 4. Verifica di eventuali pacchetti DNP3 con comandi Operate/Direct Operate
tshark -r /tmp/dnp3_capture.pcap -Y "dnp3.al.func == 4 || dnp3.al.func == 5" \
  -T fields -e ip.src -e ip.dst -e dnp3.al.func
```

### Regola IDS Passiva (Suricata / Snort) — Concetto di Baseline
Un IDS industriale (es. Nozomi, Claroty, Dragos, Zeek/Suricata) segnala deviazioni dalla baseline, come un IP non autorizzato (es. una workstation diversa dall'HMI) che tenta una scrittura Modbus:

```text
alert tcp !$AUTHORIZED_HMI any -> $PLC_NET 502 (
    msg:"ICS-ALERT: Unauthorized Modbus Write Single Register (FC 06)";
    flow:to_server,established;
    content:"|00 00|"; offset:2; depth:2;
    content:"|06|"; offset:7; depth:1;
    sid:1005021; rev:1;
)
```

> **Trappola d'esame**: Collegare un IPS in modalità **inline blocking** tra un HMI e un PLC critico è generalmente **sconsigliato** in OT: un falso positivo potrebbe bloccare un comando di emergenza o interrompere il loop di controllo causando un arresto impianto (trip). Preferire sempre **IDS passivo su TAP** con alerting al SOC OT.
