# Modulo 01 — Fondamenti ICS/SCADA/DCS, Purdue Model & Standard

Questo modulo copre i concetti architetturali fondativi dei sistemi di controllo industriale (**ICS — Industrial Control Systems**), le differenze critiche tra IT e OT, il modello di riferimento **Purdue (PERA / ISA-95)** e i principali standard di sicurezza (**IEC 62443**, **NIST SP 800-82**, **NERC CIP**).

---

## 1. IT vs OT: Triade di Sicurezza e Vincoli Operativi

In ambiente **IT (Information Technology)** la priorità classica è **CIA** (*Confidentiality, Integrity, Availability*). In ambiente **OT (Operational Technology)** la priorità si ribalta in **Safety > Availability > Integrity > Confidentiality** (spesso sintetizzato come **AIC** con **Safety** al vertice assoluto).

| Caratteristica | Ambiente IT Aziendale | Ambiente OT / ICS |
| :--- | :--- | :--- |
| **Priorità di Sicurezza** | Confidentiality > Integrity > Availability | **Safety** > Availability > Integrity > Confidentiality |
| **Ciclo di Vita Asset** | 3 – 5 anni | **15 – 25+ anni** (sistemi legacy spesso fuori supporto) |
| **Determinismo / Latenza** | Tollerante a jitter e latenze di decine/centinaia di ms | **Real-time / Deterministico** (ms o microsecondi per loop critici) |
| **Gestione Patch** | Mensile / automatica (es. Patch Tuesday) | Solo in **finestre di manutenzione programmate** (turnaround/outage) dopo test di laboratorio |
| **Conseguenze di un Guasto** | Perdita dati, danno reputazionale/finanziario | **Danni fisici, incidenti ambientali, perdita di vite umane**, fermo impianto |
| **Antivirus / Scansioni Attive** | Standard e frequenti | Rischiosi; preferire **Application Allowlisting** e **monitoraggio passivo** |
| **Supporto OS / Hardware** | Standard x86/ARM moderni | Embedded RTOS (VxWorks, QNX, FreeRTOS), Windows legacy (Win7/Server 2012), firmware proprietari |

> **Trappola d'esame**: Se una domanda chiede qual è la priorità assoluta durante un incidente o una modifica architetturale in un impianto chimico o energetico, la risposta corretta è sempre **Safety (sicurezza delle persone e del processo fisico)**, anche sopra la disponibilità e la riservatezza.

---

## 2. Tipologie di Sistemi di Controllo: PLC, RTU, DCS, SCADA e SIS

### Componenti Principali
- **PLC (Programmable Logic Controller)**: calcolatore industriale ruggedized che esegue ciclicamente un **Scan Cycle** deterministico:
  1. *Input Scan*: legge lo stato dei sensori fisici (ingressi digitali/analogici).
  2. *Program Execution*: esegue la logica di controllo (linguaggi IEC 61131-3: Ladder Logic, Function Block Diagram, Structured Text, SFC).
  3. *Output Scan*: aggiorna gli attuatori (valvole, motori, relè).
  4. *Housekeeping*: diagnostica e comunicazioni.
- **RTU (Remote Terminal Unit)**: simile a un PLC ma ottimizzato per siti remoti e geograficamente distribuiti (oleodotti, sottostazioni elettriche), spesso alimentato a batteria/solare, con supporto nativo a comunicazioni WAN/radio/seriali (es. DNP3, IEC 60870-5-104) e buffering locale degli eventi con timestamp.
- **IED (Intelligent Electronic Device)**: dispositivo a microprocessore tipico del settore elettrico (relè di protezione, contatori intelligenti) capace di acquisire misure e comandare interruttori di circuito.
- **HMI (Human-Machine Interface)**: interfaccia grafica locale o di sala controllo per consentire agli operatori di visualizzare lo stato del processo, gestire allarmi e inviare comandi.
- **EWS (Engineering Workstation)**: postazione ad alto privilegio usata dagli ingegneri per programmare PLC/RTU, modificare logiche e aggiornare firmware. È uno dei target più critici.
- **Data Historian**: database time-series ad alte prestazioni (es. AVEVA PI System) che raccoglie e archivia dati storici di processo dal Livello 3 per analisi e reporting aziendale.
- **SIS (Safety Instrumented System)**: sistema di sicurezza funzionale indipendente (es. Triconex, HIMA) progettato per portare l'impianto in uno **stato sicuro (fail-safe)** se il sistema di controllo primario (BPCS — Basic Process Control System) fallisce.

### Confronto: Quando usare DCS vs SCADA

| Criterio | DCS (Distributed Control System) | SCADA (Supervisory Control and Data Acquisition) |
| :--- | :--- | :--- |
| **Estensione Geografica** | Singolo sito / impianto concentrato (raffineria, stabilimento chimico) | Ampia area geografica (reti elettriche, acquedotti, gasdotti) |
| **Tipo di Processo** | Processi continui ad alta densità di loop analogici (pressione, temperatura, portata) | Supervisione distribuita basata su eventi/telemetria |
| **Comunicazioni** | Rete LAN locale affidabile, bassa latenza, alta banda | Collegamenti WAN/radio/cellulari/satellitari spesso a bassa banda o intermittenti |
| **Architettura** | Orientata al processo; controller distribuiti ma integrati in un unico database/HMI | Orientata agli eventi; MTU (Master Terminal Unit) interroga RTU/PLC remoti |
| **Esempio Tipico** | Controllo reattore chimico o centrale termoelettrica | Monitoraggio 200 stazioni di pompaggio lungo 500 km di pipeline |

> **Trappola d'esame**: Un **SIS (Safety Instrumented System)** deve essere **fisicamente e logicamente separato** dal BPCS (DCS/PLC di controllo normale). Collegare direttamente il SIS alla rete aziendale o gestirlo dalla stessa workstation non segregata del BPCS viola il principio fondamentale di indipendenza della sicurezza funzionale (IEC 61511 / IEC 62443).

---

## 3. Il Modello Purdue (PERA — Purdue Enterprise Reference Architecture)

Il **Purdue Model** (adottato in ISA-95 e IEC 62443) suddivide l'architettura industriale in livelli gerarchici per imporre il principio del **Defense-in-Depth** e impedire comunicazioni dirette tra Internet/IT e dispositivi di campo.

```text
+-------------------------------------------------------------------------+
| LIV. 5 | Enterprise Network (Internet, WAN, Cloud, VPN aziendali)       |
+-------------------------------------------------------------------------+
| LIV. 4 | Enterprise IT / Business Logistics (ERP, Email, AD Corporate)  |
+=========================================================================+
| LIV. 3.5 | INDUSTRIAL DMZ (IDMZ) — Jump Host, Patch Server, Historian   |
|          | Mirror, AV Update Relay, Reverse Proxy (TERMINAZIONE FLUSSI) |
+=========================================================================+
| LIV. 3 | Site Operations & Control (SCADA Server, Historian primario,   |
|        | EWS, AD OT dedicato, Domain Controller OT, Patch Repo locale)  |
+-------------------------------------------------------------------------+
| LIV. 2 | Area Supervisory Control (HMI locali, SCADA locali, Alarming)  |
+-------------------------------------------------------------------------+
| LIV. 1 | Basic Control (PLC, RTU, DCS Controllers, IED)                 |
+-------------------------------------------------------------------------+
| LIV. 0 | Physical Process (Sensori, Attuatori, Valvole, Motori, Pompe)  |
+-------------------------------------------------------------------------+
  [ SIS / Safety Zone: Isolata lateralmente tra Livello 0 e Livello 1 ]
```

### Regole d'Oro del Purdue Model
1. **Nessuna comunicazione diretta IT (Liv. 4/5) <-> OT (Liv. 0-3)**: ogni flusso deve essere **terminato** all'interno della **IDMZ (Livello 3.5)**.
2. **Active Directory separato**: il dominio AD del Livello 3 (OT) non deve avere trust bidirezionali con l'AD aziendale (Livello 4).
3. **Riduzione della superficie tra Livello 3 e Livello 1**: i PLC al Livello 1 comunicano con HMI/SCADA (Livello 2/3) su porte e protocolli strettamente autorizzati.

---

## 4. Standard e Framework di Riferimento per GICSP

### 4.1 IEC 62443 (ex ISA-99)
È lo standard internazionale di riferimento per la sicurezza dei sistemi **IACS (Industrial Automation and Control Systems)**. È strutturato in 4 gruppi principali:
- **62443-1-x (General)**: terminologia, concetti e modelli.
- **62443-2-x (Policies & Procedures)**: rivolto ad *Asset Owner* (es. 62443-2-1 CSMS) e *Service Provider* (62443-2-4).
- **62443-3-x (System)**: rivolto a *System Integrator* (62443-3-2 Risk Assessment & Zone/Conduit; 62443-3-3 System Security Requirements e Security Levels).
- **62443-4-x (Component)**: rivolto ai *Vendor/Product Supplier* (62443-4-1 Secure Development Lifecycle; 62443-4-2 Requisiti tecnici dei componenti).

#### Concetti Chiave IEC 62443: Zones, Conduits e Security Levels (SL)
- **Zone**: raggruppamento di asset fisici o logici che condividono gli **stessi requisiti di sicurezza** (non necessariamente la stessa posizione fisica).
- **Conduit**: canale di comunicazione logico o fisico che collega due o più Zone e applica controlli di sicurezza sul traffico in transito (es. firewall industriale, data diode, VPN cifrata).
- **Tipi di Security Level (SL)**:
  - **SL-T (Target)**: livello di sicurezza richiesto in base all'analisi del rischio.
  - **SL-C (Capability)**: livello di sicurezza nativo che un prodotto/sistema può supportare.
  - **SL-A (Achieved)**: livello effettivamente raggiunto e verificato in esercizio.

| Security Level | Protezione contro (Profilo di Minaccia) | Risorse e Competenze dell'Attaccante |
| :---: | :--- | :--- |
| **SL 1** | Violazione casuale o accidentale | Errore umano, nessuna intenzionalità malevola |
| **SL 2** | Violazione intenzionale con mezzi semplici | Risorse basse, competenze generiche, bassa motivazione |
| **SL 3** | Violazione intenzionale con mezzi sofisticati | Risorse moderate, **competenze specifiche ICS/OT**, motivazione moderata |
| **SL 4** | Violazione intenzionale con mezzi altamente sofisticati | Risorse estese (es. attori avanzati/nation-state), competenze ICS specifiche, alta motivazione |

#### I 7 Foundational Requirements (FR) di IEC 62443-3-3
1. **FR 1 — IAC**: Identification and Authentication Control
2. **FR 2 — UC**: Use Control (autorizzazione e least privilege)
3. **FR 3 — SI**: System Integrity
4. **FR 4 — DC**: Data Confidentiality
5. **FR 5 — RDF**: Restricted Data Flow (segmentazione zone/conduit)
6. **FR 6 — TRE**: Timely Response to Events (logging/audit)
7. **FR 7 — RA**: Resource Availability (resilienza e DoS protection)

### 4.2 NIST SP 800-82 (Guide to Operational Technology Security)
- Pubblicato dal NIST (Rev. 3 aggiornata a OT Security), fornisce linee guida pratiche e non prescrittive per progettare, segmentare e proteggere ICS/OT.
- Introduce **OT Overlays** rispetto ai controlli di **NIST SP 800-53**, spiegando come adattare controlli IT (es. MFA, patching, cifratura) tramite **controlli compensativi** quando un dispositivo OT non li supporta nativamente.

### 4.3 NERC CIP (Critical Infrastructure Protection)
- Standard **obbligatorio** (con sanzioni economiche) per il settore elettrico nordamericano (*Bulk Electric System — BES*).
- Introduce concetti fondamentali spesso testati in GICSP:
  - **ESP (Electronic Security Perimeter)**: perimetro logico che delimita i BES Cyber Systems; ogni punto di accesso esterno (**EAP — Electronic Access Point**) deve essere controllato e monitorato.
  - **PSP (Physical Security Perimeter)**: barriera fisica (almeno 6 pareti/punti di controllo) a protezione degli asset critici.
  - **CIP-002** (categorizzazione asset High/Medium/Low Impact), **CIP-005** (ESP), **CIP-007** (System Security Management), **CIP-010** (Configuration Change Management & Vulnerability Assessments), **CIP-013** (Supply Chain Risk Management).

---

## 5. Confronto Rapido: Quando usare quale Standard

| Scenario | Standard / Framework Primario | Motivo |
| :--- | :--- | :--- |
| Progettazione di un nuovo impianto manifatturiero con zone, conduit e requisiti per vendor | **IEC 62443** | Copre l'intero ecosistema (Asset Owner, Integrator, Vendor) e definisce SL 1-4 e Zones/Conduits |
| Utility elettrica soggetta a compliance obbligatoria sul Bulk Electric System | **NERC CIP** | Normativa vincolante con requisiti espliciti su ESP, PSP, categorizzazione BES |
| Linee guida generali di architettura OT e adattamento controlli NIST 800-53 | **NIST SP 800-82** | Best practice dettagliate, gratuite e trasversali a tutti i settori industriali |
| Sicurezza funzionale dei sistemi SIS / riduzione del rischio fisico | **IEC 61508 / IEC 61511** | Standard di *Functional Safety* (SIL 1–4), complementari alla cybersecurity |

---

## 6. Verifica Pratica: Censimento Asset e Documentazione Zone

In un audit GICSP, il primo passo di sicurezza OT è sempre l'**Asset Inventory** (non puoi proteggere ciò che non conosci). Esempio di struttura YAML/CSV standard per censire un asset OT secondo IEC 62443:

```yaml
asset_id: PLC-LINEA01-04
purdue_level: 1
iec62443_zone: Zone-L1-Packaging
sl_target: SL-3
vendor: Siemens
model: S7-1500
firmware_version: V2.9.4
ip_address: 10.20.11.14
protocols:
  - Profinet (UDP/34964, EtherType 0x8892)
  - S7commPlus (TCP/102)
safety_critical: false
maintenance_window: "Quarterly Turnaround (Q1/Q2/Q3/Q4)"
backup_verified_sha256: "e3b0c44298fc1c149afbf4c8996fb924..."
```

> **Trappola d'esame**: Non confondere **SIL (Safety Integrity Level, IEC 61508/61511)** con **SL (Security Level, IEC 62443)**. Entrambi vanno da 1 a 4, ma **SIL** misura l'affidabilità della riduzione del rischio *fisico/funzionale* (guasti casuali o sistematici), mentre **SL** misura la resistenza del sistema a *minacce cyber intenzionali o accidentali*.
