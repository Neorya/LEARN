# 01 — Architettura ICS/OT & Purdue Model

## 1. Introduzione agli Ambienti ICS/OT

Gli **Industrial Control Systems (ICS)** e la **Operational Technology (OT)** gestiscono processi fisici critici: generazione e distribuzione elettrica, trattamento acque, petrolchimico, manifattura e trasporti. A differenza dell'IT aziendale, dove i dati rappresentano il bene primario, in OT un'anomalia informatica può produrre conseguenze fisiche dirette su persone, ambiente e macchinari.

### Differenze Chiave: IT vs OT

| Dimensione | Ambiente IT (Enterprise) | Ambiente OT / ICS |
| :--- | :--- | :--- |
| **Priorità CIA / Safety** | Confidentiality > Integrity > Availability | **Safety** > **Availability / Reliability** > Integrity > Confidentiality |
| **Ciclo di vita asset** | 3–5 anni | 15–30 anni (sistemi legacy spesso non patchabili) |
| **Tolleranza a latenza / jitter** | Moderata (ritrasmissioni accettabili) | Critica (controllo real-time deterministico) |
| **Finestre di manutenzione** | Mensili o settimanali | Annuali o pluriennali (fermi impianto programmati) |
| **Scansioni attive (es. nmap)** | Pratica standard | **Rischiose**: possono bloccare PLC/RTU con stack TCP/IP fragili |
| **Impatto di un incidente** | Perdita dati, fermo applicativo | Danni fisici, interruzione servizi essenziali, rischi per la vita |

> **Trappola d'esame**: Se una domanda propone di eseguire immediatamente una scansione attiva delle vulnerabilità o di applicare patch di emergenza su un PLC in produzione, la risposta è quasi sempre errata. In OT la continuità e la sicurezza fisica prevalgono sempre.

---

## 2. Il Purdue Enterprise Reference Architecture (PERA / Purdue Model)

Il **Purdue Model** (standardizzato in ISA-99 / IEC 62443) segmenta la rete industriale in livelli gerarchici per isolare il controllo di processo dalla rete aziendale.

```
+-------------------------------------------------------------------+
| LEVEL 5: Enterprise Network (Internet, Email, ERP Corporate)      |
+-------------------------------------------------------------------+
| LEVEL 4: Site Business Planning & Logistics (IT locale, MES/ERP)  |
+===================================================================+
| LEVEL 3.5: Industrial DMZ (IDMZ) — Jump Host, Historian Mirror,   |
|            Patch Server, AV Relay, Broker di dati unidirezionale  |
+===================================================================+
| LEVEL 3: Site Operations & Control (Historian primario, AD OT,    |
|          Engineering Workstations, Asset Management, NSM Sensor)  |
+-------------------------------------------------------------------+
| LEVEL 2: Area Supervisory Control (HMI, SCADA Server, OPC Server) |
+-------------------------------------------------------------------+
| LEVEL 1: Basic Control (PLC, RTU, DCS Controller, IED)            |
+-------------------------------------------------------------------+
| LEVEL 0: Physical Process (Sensori, Attuatori, Valvole, Motori)   |
+-------------------------------------------------------------------+
   [ SIS — Safety Instrumented System: isolato tra Level 0 e 1 ]
```

### Ruolo dei Livelli e Zone di Fiducia
- **Level 0 (Process)**: trasduttori, sensori di temperatura/pressione, pompe, valvole e motori. Comunicano via segnali analogici (4–20 mA), discreti o bus di campo (PROFIBUS, HART).
- **Level 1 (Basic Control)**: dispositivi che leggono gli input dal Level 0 ed eseguono logica deterministica (es. Ladder Logic, Structured Text) per pilotare gli attuatori.
- **Level 2 (Supervisory Control)**: interfacce operatore (**HMI**) e server **SCADA** che aggregano telemetria, mostrano allarmi e inviano setpoint ai controller di Level 1.
- **Level 3 (Operations)**: servizi centralizzati di impianto — **Historian** (archivio time-series), **Engineering Workstations (EWS)** usate per programmare i PLC, server di autenticazione OT e sensori di monitoraggio.
- **Level 3.5 (Industrial DMZ / IDMZ)**: barriera architettonica fondamentale. Nessuna connessione diretta deve attraversare l'IDMZ da Level 4 a Level 2/1; ogni flusso (es. replica dello Historian o trasferimento patch) deve terminare su un intermediario nella DMZ.
- **Level 4–5 (Enterprise)**: infrastruttura IT classica. È il punto d'ingresso più comune negli incidenti ICS.

---

## 3. Componenti Core ICS/OT

### PLC, RTU, DCS e IED
| Componente | Ambito Tipico | Caratteristiche Principali |
| :--- | :--- | :--- |
| **PLC** (Programmable Logic Controller) | Manifattura, impianti locali | Ciclo di scansione deterministico (Read Input → Execute Logic → Write Output). |
| **RTU** (Remote Terminal Unit) | Reti geografiche (elettrico, acqua, gas) | Progettato per siti remoti, comunicazioni a bassa banda (radio, cellulare, seriale), tollerante a disconnessioni. |
| **DCS** (Distributed Control System) | Impianti continui complessi (chimico, raffinerie) | Controllori distribuiti gestiti da un'architettura integrata di supervisione. |
| **IED** (Intelligent Electronic Device) | Sottostazioni elettriche | Relè di protezione e misura che operano su protocolli dedicati (IEC 61850, DNP3). |

### HMI, Historian ed Engineering Workstation (EWS)
- **HMI (Human-Machine Interface)**: pannello o workstation Windows/Linux che traduce i registri dei PLC in schermate grafiche per gli operatori. Un'HMI compromessa può mostrare valori falsificati ("blindness") mentre il processo reale deriva fuori specifica.
- **Historian**: database ottimizzato per serie temporali (es. OSIsoft PI). Rappresenta una fonte preziosa per l'analisi forense OT perché registra lo storico delle variabili fisiche (pressione, giri motore, stato valvole).
- **Engineering Workstation (EWS)**: l'asset ad alto valore critico per eccellenza. Contiene il software proprietario di programmazione (es. TIA Portal, Studio 5000), i file di progetto originali e spesso credenziali o accesso diretto a tutti i PLC di impianto.

### SIS — Safety Instrumented Systems
Il **SIS** è un sistema di sicurezza indipendente progettato per riportare l'impianto in **stato sicuro** (fail-safe shutdown) quando il sistema di controllo primario (**BPCS — Basic Process Control System**) fallisce o viene manipolato.
- **Principio di indipendenza**: sensori, logica (Safety PLC) e attuatori finali del SIS dovrebbero essere fisicamente e logicamente separati dal BPCS.
- **Chiave fisica (Run / Program / Remote)**: molti controller di sicurezza e PLC dispongono di un selettore fisico. In produzione normale deve rimanere in posizione **RUN** (sola esecuzione), impedendo modifiche remote alla logica.

> **Trappola d'esame**: La condivisione della rete o della EWS tra BPCS e SIS viola il principio di indipendenza della sicurezza funzionale. In uno scenario d'esame, lasciare la chiave del SIS in modalità `PROGRAM` o `REMOTE` è una criticità di massima priorità.

---

## 4. Architetture Difensive e Controlli di Rete OT

### Data Diodes vs Firewall Industriali
| Tecnologia | Funzionamento | Quando Usarla |
| :--- | :--- | :--- |
| **Data Diode (Unidirectional Gateway)** | Trasmissione fisica a senso unico (LED → fotodiodo in fibra, assenza di canale di ritorno). | Esportazione telemetria/log da Level 3 a Level 4 senza alcuna possibilità di traffico entrante verso l'OT. |
| **Industrial Firewall (DPI-aware)** | Filtraggio stateful e ispezione applicativa (es. bloccare function code di scrittura Modbus da host non autorizzati). | Segmentazione tra zone interne (Level 3 ↔ Level 2) dove serve comunicazione bidirezionale controllata. |

### Verifica della Segmentazione (Approccio Passivo)
Per verificare l'architettura senza impattare la produzione, gli analisti GRID usano raccolta passiva di configurazioni firewall, tabelle ARP/routing dagli switch gestiti e catture passive su porte SPAN:

```bash
# Esportare l'elenco delle conversazioni IP/porte da una cattura passiva (PCAP)
tshark -r ot_capture.pcap -q -z conv,tcp

# Identificare traffico inatteso che attraversa la subnet OT (es. SMB o RDP)
tshark -r ot_capture.pcap -Y "tcp.port == 445 or tcp.port == 3389" -T fields -e ip.src -e ip.dst -e tcp.dstport | sort -u
```

### Checklist Architetturale per l'Analista GRID
1. **Conoscere il processo fisico**: identificare i *Crown Jewels* (processi il cui fermo o danneggiamento causa impatto grave).
2. **Mappare i confini IT/OT**: verificare l'esistenza di connessioni dual-homed, modem cellulari non censiti o accessi remoti vendor che bypassano l'IDMZ.
3. **Verificare l'indipendenza del SIS**: confermare separazione di rete, stato del selettore fisico e procedure di gestione modifiche (Management of Change — MoC).
4. **Collaborare con gli ingegneri di processo**: nessuna azione di contenimento in rete OT va eseguita senza validazione congiunta con l'Operations Manager.
