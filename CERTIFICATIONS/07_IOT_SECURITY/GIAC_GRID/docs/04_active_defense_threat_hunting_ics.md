# 04 — Active Defense & Threat Hunting in Ambienti ICS

## 1. La Sliding Scale of Cyber Security (SANS / Robert M. Lee)

La **Sliding Scale of Cyber Security** definisce cinque categorie di investimenti difensivi. La sicurezza efficace nasce dalla progressione ordinata da sinistra verso destra:

```
+--------------+   +---------------+   +---------------+   +--------------+   +-----------+
| Architecture |-->| Passive       |-->| Active        |-->| Intelligence |-->| Offense   |
| (Progettaz.) |   | Defense       |   | Defense       |   | (CTI)        |   | (Solo     |
|              |   | (Controlli)   |   | (Analisti)    |   |              |   |  Stati)   |
+--------------+   +---------------+   +---------------+   +--------------+   +-----------+
  Purdue, IDMZ       Firewall, AV,       NSM, Hunting,       Sfruttare CTI      Fuori scope
  Data Diodes        Whitelisting        IR, Asset Vis.      per guidare AD     aziendale
```

### Cosa significa "Active Defense" in GIAC GRID?
In ambito SANS ICS515 / GIAC GRID, **Active Defense** **NON** significa "hack-back" o contrattacco. Significa avere **analisti umani** che monitorano attivamente la rete, formulano ipotesi di minaccia, rispondono agli incidenti e imparano dall'avversario per migliorare continuamente l'architettura.

> **Trappola d'esame**: Se un'opzione definisce Active Defense come "contrattaccare l'infrastruttura dell'attaccante", è certamente errata. L'Active Defense è il ciclo continuo svolto dai difensori all'interno del proprio perimetro.

---

## 2. L'Active Cyber Defense Cycle (ACDC)

L'**Active Cyber Defense Cycle** descrive il ciclo operativo continuo del team di difesa OT:

1. **Threat Intelligence Consumption**: comprendere quali avversari e capacità minacciano il proprio settore e i propri vendor.
2. **Asset Identification & Network Security Monitoring**: conoscere cosa è presente in impianto (IP, firmware, ruoli, relazioni) e monitorarne il traffico.
3. **Incident Response**: contenere ed eradicare le anomalie identificate con sicurezza operativa.
4. **Threat & Environment Manipulation**: modificare l'architettura o i controlli difensivi (es. segmentazione aggiuntiva, honeypot OT in IDMZ, rimozione di percorsi superflui) per aumentare il costo per l'avversario.

---

## 3. Threat Hunting in Ambienti OT

Il **Threat Hunting** è la ricerca proattiva di attività anomale che non hanno generato alert automatici. In OT si basa su **ipotesi concrete** legate al processo industriale:

### Esempi di Ipotesi di Hunting ICS
- *Ipotesi 1 (Accesso Remoto)*: "Esistono connessioni RDP, VNC o VPN verso workstation di Level 3/2 al di fuori delle finestre di manutenzione approvate?"
- *Ipotesi 2 (Modifica Logica)*: "Qualche host diverso dalla Engineering Workstation autorizzata ha instaurato sessioni verso la porta di programmazione dei PLC?"
- *Ipotesi 3 (Falsificazione / Disallineamento)*: "I valori visualizzati sull'HMI coincidono con lo storico dello Historian e con le letture dirette di campo?"

### Metodologia di Hunting Non Invasivo
1. **Partire dai dati passivi**: log Zeek, PCAP storici, log firewall IDMZ, log Historian.
2. **Correlare con il calendario operativo (MoC)**: molte "anomalie" in OT sono interventi legittimi di manutenzione non comunicati al SOC; verificare sempre con gli ingegneri di impianto.
3. **Passare all'endpoint solo se necessario**: se un host Windows (HMI, EWS, Jump Host) mostra traffico sospetto, raccogliere artefatti live con strumenti leggeri e testati.

---

## 4. Raccolta Artefatti su HMI, EWS e PLC Senza Fermare l'Impianto

A differenza dell'IT, spegnere un'HMI o scollegare un PLC per acquisire un'immagine disco può compromettere la visibilità degli operatori o arrestare il processo.

### Tabella di Raccolta Sicura per Tipo di Asset

| Asset OT | Impatto Operativo | Artefatti Prioritari da Raccogliere | Precauzioni Critiche |
| :--- | :--- | :--- | :--- |
| **Jump Host / IDMZ (Level 3.5)** | Basso / Ridondato | Log autenticazione, processi attivi, connessioni di rete, cronologia sessioni RDP/SSH. | Verificare presenza di sessioni vendor attive prima di isolare. |
| **Engineering Workstation (Level 3)** | Medio (spesso non in ciclo real-time) | File di progetto PLC (hash e timestamp), log software di programmazione, dispositivi USB collegati, servizi/task pianificati. | Non modificare i progetti; conservare una copia read-only per il confronto con i PLC. |
| **HMI / SCADA Server (Level 2)** | Alto (visibilità operatore) | Connessioni di rete, processi in memoria, log applicativi SCADA/allarmi, file di configurazione schermate. | Verificare se esiste un'HMI ridondante prima di qualsiasi operazione che consumi CPU/I/O. |
| **PLC / RTU / SIS (Level 1)** | **Critico** (controllo fisico diretto) | Diagnostica buffer PLC (via software vendor autorizzato), confronto checksum logica in esecuzione vs backup offline, traffico NSM. | **Mai** eseguire scansioni attive, riavvii non pianificati o dump non supportati dal vendor. |

### Raccolta Triage Leggera su Host Windows/Linux (Simulazione Comandi)
Su una EWS o un Jump Host, raccogliere informazioni volatili con comandi nativi a bassissimo impatto (senza installare software pesanti):

```bash
# Linux (es. NSM sensor, gateway OT, Linux HMI) — raccolta volatile read-only
mkdir -p /tmp/ot_triage_$(date +%Y%m%d)
ss -tunap > /tmp/ot_triage_$(date +%Y%m%d)/network_sockets.txt
ps -eo pid,ppid,user,lstart,cmd > /tmp/ot_triage_$(date +%Y%m%d)/processes.txt
last -a > /tmp/ot_triage_$(date +%Y%m%d)/logins.txt
sha256sum /opt/ics_projects/* > /tmp/ot_triage_$(date +%Y%m%d)/project_hashes.txt 2>/dev/null
```

Su workstation Windows (EWS/HMI) si utilizzano utility leggere eseguite da supporto fidato o script PowerShell read-only (`Get-NetTCPConnection`, `Get-Process`, `Get-FileHash` sui file di progetto PLC) evitando operazioni ad alto carico di disco durante fasi critiche di produzione.

### Confronto Integrità Logica PLC (Upload vs Offline Golden Backup)
Una tecnica cardine di GRID consiste nel verificare se la logica attualmente in esecuzione sul PLC corrisponde al **Golden Backup** approvato:
- Con il supporto dell'ingegnere di processo, si esegue un **Upload** (lettura dal PLC verso una EWS pulita — attenzione: in terminologia PLC, *Upload* = dal PLC al PC; *Download* = dal PC al PLC!).
- Si confrontano i blocchi logici e gli hash rispetto alla copia archiviata offline.

> **Trappola d'esame**: In ambito PLC/automazione, **Upload** significa leggere la logica *dal* PLC *verso* la workstation, mentre **Download** significa scrivere la logica *dalla* workstation *verso* il PLC. Confondere i due termini può portare a sovrascrivere un controller in produzione!
