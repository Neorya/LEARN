# 03 — Network Security Monitoring (NSM) & Protocolli Industriali

## 1. Principi di Network Security Monitoring in Ambienti OT

Il **Network Security Monitoring (NSM)** è la colonna vertebrale della visibilità in OT. Poiché molti dispositivi di Level 1–2 (PLC, RTU, HMI legacy) non supportano agenti EDR né generano log dettagliati, il traffico di rete rappresenta la fonte più affidabile e **non invasiva** per capire cosa accade nell'impianto.

### Architettura di Cattura Passiva: SPAN vs Network TAP

```
               [ PLC / HMI ] <=====> [ Core OT Switch ] <=====> [ Historian ]
                                            |
                          +-----------------+-----------------+
                          | (SPAN / Port Mirror)              | (Hardware TAP in-line)
                          v                                   v
                   [ NSM Sensor ]                      [ NSM Sensor ]
                 (Zeek / Suricata)                  (Full-duplex, zero drop)
```

| Criterio | SPAN / Port Mirroring (Switch) | Network TAP (Hardware) |
| :--- | :--- | :--- |
| **Impatto sullo switch OT** | Usa CPU/backplane dello switch; sotto carico può droppare pacchetti di mirror | **Nullo** sul piano di controllo; copia fisica del segnale elettrico/ottico |
| **Integrità della cattura** | Può perdere frame corrotti o burst full-duplex | Cattura completa 100% full-duplex (TX e RX separati) |
| **Isolamento di sicurezza** | Configurabile via CLI, rischio errore umano in configurazione | Fisicamente solo in lettura (receive-only), il sensore non può iniettare traffico |
| **Quando usarlo** | Soluzione rapida per visibilità immediata senza staccare cavi in produzione | Scelta gold standard durante fermi impianto programmati per collegamenti critici |

> **Trappola d'esame**: Installare un TAP hardware richiede una breve interruzione fisica del cavo (da pianificare in finestra di manutenzione). Per ottenere visibilità immediata durante un incidente attivo senza fermare l'impianto, si configura una porta **SPAN** (o si utilizza un TAP già predisposto).

---

## 2. Protocolli Industriali Principali (Esame GIAC GRID)

I protocolli OT storici sono stati progettati per affidabilità e determinismo, spesso **privi di autenticazione e cifratura nativa**.

| Protocollo | Porta Default | Settore / Uso Tipico | Modello Comunicativo | Note Critiche di Sicurezza |
| :--- | :---: | :--- | :--- | :--- |
| **Modbus/TCP** | TCP `502` | Trasversale (manifattura, acqua, energia) | Client/Server (Master/Slave) su registri e coil | Nessuna autenticazione nativa; chiunque raggiunga la porta 502 può leggere/scrivere registri. |
| **DNP3** | TCP/UDP `20000` | Elettrico, acqua, gas (Nord America) | Master / Outstation, eventi con timestamp | Supporta *Secure Authentication* (DNP3-SA), ma spesso disabilitata su impianti legacy. |
| **IEC 60870-5-104** | TCP `2404` | Trasmissione e distribuzione elettrica (Europa/Asia) | Controlling Station / Controlled Station | Spesso privo di cifratura; richiede attenzione ai comandi di controllo (*ASDU Type ID*). |
| **Siemens S7comm** | TCP `102` (ISO-TSAP) | PLC Siemens S7-300/400/1200/1500 | Client/Server proprietario su COTP/TPKT | Gestisce lettura/scrittura memoria, start/stop CPU e download blocchi logici. |
| **EtherNet/IP (CIP)** | TCP `44818` / UDP `2222` | Automazione industriale (Rockwell / Allen-Bradley) | Explicit messaging (TCP) e Implicit I/O (UDP) | Incapsula il Common Industrial Protocol (CIP) per configurazione e controllo real-time. |
| **OPC UA** | TCP `4840` | Interoperabilità moderna HMI/SCADA/Historian | Client/Server o Pub/Sub | Supporta cifratura e certificati X.509, ma spesso configurato in modalità `None` per comodità. |

---

## 3. Struttura Essenziale dei Protocolli Chiave

### Modbus/TCP (TCP 502)
Ogni richiesta contiene un header **MBAP** (7 byte: Transaction ID, Protocol ID = `0x0000`, Length, Unit ID) seguito dal **PDU** (`Function Code` + dati).
- **Function Code di lettura comuni**:
  - `FC 01`: Read Coils
  - `FC 02`: Read Discrete Inputs
  - `FC 03`: Read Holding Registers
  - `FC 04`: Read Input Registers
- **Function Code di scrittura (alta priorità NSM)**:
  - `FC 05`: Write Single Coil
  - `FC 06`: Write Single Register
  - `FC 15 (0x0F)`: Write Multiple Coils
  - `FC 16 (0x10)`: Write Multiple Registers

### DNP3 (TCP 20000)
Utilizza un modello **Select-Before-Operate (SBO)** per comandi critici (es. apertura interruttori), per ridurre il rischio di azionamenti accidentali:
- `FC 01`: Read
- `FC 02`: Write
- `FC 03`: Select
- `FC 04`: Operate
- `FC 05`: Direct Operate (esegue senza Select preliminare — da monitorare strettamente)
- `FC 13`: Cold Restart / `FC 14`: Warm Restart (riavvio outstation — evento critico in NSM).

### IEC 60870-5-104 (TCP 2404)
Le trame APCI gestiscono la sessione (`STARTDT`, `STOPDT`, `TESTFR`), mentre l'**ASDU** trasporta misure o comandi. Una sequenza inattesa di comandi di controllo (Single/Double Command) da un IP non censito come SCADA Master è un forte indicatore di anomalia.

---

## 4. Strumenti NSM e Analisi del Traffico OT

### Confronto tra Strumenti Open-Source e Piattaforme OT Dedicate
| Strumento | Categoria | Punti di Forza in OT |
| :--- | :--- | :--- |
| **Zeek** (ex Bro) | NSM / Metadata Logging | Genera log strutturati ad alto valore (`conn.log`, `modbus.log`, `dnp3.log`, `s7comm.log`) ideali per baseline e hunting. |
| **Suricata** | IDS passivo basato su firme/protocolli | Supporta parser nativi per Modbus, DNP3, ENIP; utile per alert mirati su violazioni di policy (es. scrittura da IP non autorizzato). |
| **Wireshark / tshark** | Deep Packet Inspection manuale | Indispensabile per validare un alert, ispezionare payload proprietari e verificare l'esatto stato dei registri. |
| **Nozomi / Claroty / Dragos** | Piattaforme OT NSM commerciali | Asset discovery passivo automatico, mappatura Purdue, baseline comportamentale dei processi e threat intelligence ICS integrata. |

### Comandi Pratici di Analisi (`tshark` e `zeek`)
```bash
# 1. Estrarre tutte le operazioni di scrittura Modbus/TCP da un PCAP
tshark -r plant.pcap -Y "modbus.func_code in {5,6,15,16}" \
  -T fields -e frame.time -e ip.src -e ip.dst -e modbus.func_code -e modbus.reference

# 2. Identificare riavvii o comandi diretti DNP3
tshark -r substation.pcap -Y "dnp3.al.func in {4,5,13,14}" \
  -T fields -e frame.time -e ip.src -e ip.dst -e dnp3.al.func

# 3. Generare log strutturati con Zeek da un PCAP offline (zero impatto sulla rete)
zeek -r plant.pcap local
# Analizzare le comunicazioni Modbus estratte da Zeek
cat modbus.log | zeek-cut ts id.orig_h id.resp_h func exception
```

### Esempio Concettuale di Policy di Rilevamento (Suricata)
In OT le regole più efficaci non cercano "signature generiche", ma **violazioni della baseline deterministica** (es. un host diverso dalla EWS o dallo SCADA Master autorizzato che invia una scrittura Modbus):

```text
alert tcp !$AUTHORIZED_SCADA_MASTERS any -> $PLC_SUBNET 502 (msg:"OT POLICY Unauthorized Modbus Write Attempt"; flow:to_server,established; modbus:function 6; classtype:attempted-admin; sid:900001; rev:1;)
```

> **Trappola d'esame**: In rete OT le comunicazioni sono altamente **ripetitive e deterministiche**. Una piccola anomalia (un nuovo indirizzo IP, un function code di scrittura mai visto prima, una sessione EWS→PLC fuori finestra di manutenzione) ha un rapporto segnale/rumore molto più alto rispetto a una rete IT.
