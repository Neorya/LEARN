# 03 — OT/SCADA & ICS Security Architecture

## 1. Obiettivi del Dominio CPENT

Il terzo dominio dell'esame CPENT riguarda gli ambienti **OT (Operational Technology)**, **SCADA** e **ICS (Industrial Control Systems)**. A differenza dell'IT tradizionale, nei sistemi industriali le priorità sono invertite: **Sicurezza Fisica (Safety)** e **Disponibilità (Availability)** precedono Integrità e Riservatezza.

---

## 2. Architettura Industriale: Il Modello Purdue (ISA-95 / IEC 62443)

La segmentazione corretta di un impianto industriale segue il modello gerarchico **Purdue**, con una **IDMZ (Industrial DMZ)** che separa la rete aziendale IT dalla rete di controllo OT.

```text
+-------------------------------------------------------+
| Livello 4/5 : Rete Enterprise IT (ERP, Email, Office) |
+---------------------------+---------------------------+
                            |
+---------------------------v---------------------------+
| Livello 3.5 : IDMZ (Jump Host, Historian Replica, AV) |
+---------------------------+---------------------------+
                            |
+---------------------------v---------------------------+
| Livello 3   : Site Operations (SCADA, Historian, EWS) |
+---------------------------+---------------------------+
                            |
+---------------------------v---------------------------+
| Livello 2   : Area Supervisory Control (HMI, Server)  |
+---------------------------+---------------------------+
                            |
+---------------------------v---------------------------+
| Livello 1   : Basic Control (PLC, RTU, IED)           |
+---------------------------+---------------------------+
                            |
+---------------------------v---------------------------+
| Livello 0   : Processo Fisico (Sensori, Attuatori)    |
+-------------------------------------------------------+
```

### Componenti Principali
- **PLC (Programmable Logic Controller)**: controllore industriale real-time che legge sensori e comanda attuatori tramite logica ciclica (scan cycle).
- **HMI (Human-Machine Interface)**: interfaccia grafica utilizzata dagli operatori per monitorare lo stato del processo e regolare i setpoint.
- **EWS (Engineering Workstation)**: stazione di ingegneria usata per configurare e aggiornare i progetti sui PLC.
- **Historian**: database time-series che archivia i dati di telemetria di processo.

---

## 3. Protocolli Industriali Principali

Molti protocolli industriali legacy sono stati progettati in decenni passati privilegiando determinismo e bassa latenza rispetto alla crittografia nativa.

| Protocollo | Porta Default | Ambito Tipico | Caratteristiche di Sicurezza |
| :--- | :---: | :--- | :--- |
| **Modbus TCP** | 502/TCP | Manifatturiero, building automation | In chiaro senza autenticazione nativa (esiste estensione Modbus/TCP Security con TLS su porta 802) |
| **DNP3** | 20000/TCP | Energia elettrica, distribuzione idrica | Supporta **Secure Authentication (DNP3-SA)** nelle versioni moderne per integrità e autenticazione |
| **S7comm / S7commPlus** | 102/TCP | Automazione Siemens (S7-300/400/1200/1500) | S7comm legacy privo di cifratura; **S7commPlus** introduce protezione anti-replay e cifratura TLS sulle serie moderne |
| **OPC-UA** | 4840/TCP | Interoperabilità moderna IT/OT | Progettato *secure-by-design*: supporta certificati X.509, firma e cifratura (`SignAndEncrypt`) |

### Struttura Logica di Modbus TCP (Riferimento Architetturale)
Un frame Modbus TCP incapsula un header **MBAP** (7 byte: Transaction ID, Protocol ID, Length, Unit ID) seguito dalla **PDU** (Function Code + Data). I dati sono organizzati in quattro aree di memoria logiche:
- **Coils** (1 bit, lettura/scrittura)
- **Discrete Inputs** (1 bit, sola lettura)
- **Input Registers** (16 bit, sola lettura)
- **Holding Registers** (16 bit, lettura/scrittura)

---

## 4. Sicurezza Fisica (Safety) e Approccio Passivo nelle Verifiche OT

In un ambiente industriale reale, i dispositivi PLC/RTU hanno risorse di calcolo limitate e stack di rete sensibili: anche una scansione attiva convenzionale può provocare latenze critiche, riavvii imprevisti o interruzioni del processo fisico.

### Regole Fondamentali di Governance e Valutazione OT
1. **Preferenza per l'Analisi Passiva**: acquisizione del traffico tramite **SPAN port** o **network TAP** hardware (analisi di file PCAP con Wireshark/tshark) per mappare asset, protocolli e flussi senza inviare pacchetti sulla rete di processo.
2. **Test Attivi Solo in Laboratorio / Digital Twin**: qualsiasi verifica attiva o validazione di configurazione deve essere condotta su repliche di laboratorio (FAT/SAT testbed) o durante finestre di manutenzione programmate con supervisione degli ingegneri di impianto.
3. **Analisi delle Configurazioni Offline**: revisione delle regole firewall IDMZ, dei progetti PLC esportati e delle configurazioni HMI senza interagire con i controllori in esercizio.

### Comandi di Analisi Passiva su Catture PCAP

```bash
# Filtrare traffico Modbus TCP da una cattura passiva di rete
tshark -r ot_capture.pcap -Y "modbus" -T fields -e ip.src -e ip.dst -e modbus.func_code | sort | uniq -c

# Identificare comunicazioni OPC-UA o DNP3 in un PCAP
tshark -r ot_capture.pcap -Y "opcua || dnp3" -q -z io,phs
```

---

## 5. Controlli Difensivi e Hardening (IEC 62443)

Per proteggere le infrastrutture OT/ICS si adottano strategie di **Defense-in-Depth**:
- **Segmentazione in Zone e Conduit**: isolare i livelli del modello Purdue tramite firewall industriali con Deep Packet Inspection (DPI) capace di validare i function code consentiti (es. consentire solo letture dallo Historian verso i PLC).
- **Data Diode (Gateway Unidirezionali)**: utilizzare dispositivi hardware unidirezionali per esportare la telemetria dalla rete OT verso l'IT senza alcun percorso fisico di ritorno.
- **Hardening PLC/HMI**: impostare i selettori fisici dei PLC in modalità `RUN` (non `REMOTE`/`PROGRAM`) durante l'esercizio ordinario, abilitare le protezioni di accesso su EWS e aggiornare a protocolli cifrati come **OPC-UA (`SignAndEncrypt`)**.
- **Monitoraggio Continuo**: impiegare sensori IDS/NSM passivi specifici per OT in grado di rilevare nuovi host, cambi di stato PLC o comunicazioni non previste tra livelli.

> **Trappola d'esame**: In uno scenario OT/ICS, la risposta corretta a una domanda di discovery su una rete di produzione attiva privilegia **sempre** il monitoraggio passivo (SPAN/TAP, analisi PCAP, inventario configurazioni) rispetto a scansioni attive aggressive, poiché la priorità assoluta in OT è preservare la **Safety** e la continuità operativa dell'impianto.

---

## 6. Checklist Rapida del Capitolo

- [ ] Conoscere i livelli del modello Purdue (0-5) e il ruolo della IDMZ (3.5).
- [ ] Distinguere porte e caratteristiche di sicurezza di Modbus TCP (502), DNP3 (20000), S7comm (102) e OPC-UA (4840).
- [ ] Applicare l'analisi passiva del traffico come tecnica primaria di assessment in ambienti di produzione OT.
- [ ] Raccomandare controlli IEC 62443 (zone/conduit, DPI industriale, data diode, modalità `RUN` sui PLC).
