# Dominio 1 — Security Operations (33%)

Il Dominio 1 è il più pesante dell'esame **CompTIA CySA+ (CS0-003)** con il **33%** del punteggio totale. Valuta la capacità dell'analista SOC di comprendere architetture di monitoraggio, correlare telemetria eterogenea, eseguire threat hunting proattivo, applicare framework di threat intelligence e migliorare continuamente la postura di sicurezza tramite automazione e controlli tecnici.

---

## 1.1 Architettura di Sicurezza e Telemetria (SIEM, EDR/XDR, SOAR, NDR)

Un moderno Security Operations Center (SOC) si basa sull'integrazione di più piattaforme specializzate:

```
  [Endpoints: Sysmon/Auditd/EDR] ──┐
  [Network: NetFlow/Zeek/IDS/FW]  ──┼──► [SIEM: Ingestion, Parsing, Normalization, Correlation]
  [Cloud/SaaS: CloudTrail/Entra]  ──┤              │
  [Identity/Email: AD/SPF/DMARC]  ──┘              ▼
                                          [Alert / Incident]
                                                   │
                                                   ▼
                                     [SOAR: Playbook & Orchestration]
                                      ├── Enrichment (VirusTotal, AbuseIPDB, TIP)
                                      ├── Containment (EDR Isolate Host, FW Block)
                                      └── Ticketing (Jira, ServiceNow, TheHive)
```

### Confronto tra Tecnologie Core del SOC

| Tecnologia | Funzione Principale | Telemetria / Fonti | Quando usarla |
| :--- | :--- | :--- | :--- |
| **SIEM** (Splunk, Microsoft Sentinel, QRadar, Elastic) | Aggregazione centralizzata, normalizzazione, correlazione storica e compliance logging. | Tutti i log (OS, FW, Proxy, Cloud, IAM, DB, App). | Correlazione multi-sorgente, retention normativa, audit, detection trasversale. |
| **EDR** (CrowdStrike Falcon, Defender for Endpoint, SentinelOne) | Visibilità profonda su endpoint: alberi di processi, iniezione di memoria, registry, isolamento remoto. | Kernel/User-mode agent su workstation e server. | Contenimento rapido di un host, indagine su malware fileless, blocco comportamentale. |
| **XDR** (Extended Detection & Response) | Estende l'EDR correlando nativamente endpoint, rete, identità, email e cloud in un'unica console. | Telemetria nativa multi-layer (spesso vendor-integrated). | Riduzione dell'alert fatigue e correlazione automatica di attacchi cross-domain senza tuning SIEM estremo. |
| **NDR** (Darktrace, Vectra, Zeek/Suricata) | Analisi del traffico di rete est-ovest e nord-sud (metadati, TLS JA3/JA3S, DNS, anomaly ML). | SPAN/TAP mirror port, NetFlow/IPFIX, sFlow. | Rilevamento C2, lateral movement, dispositivi IoT/OT su cui non si può installare un agente EDR. |
| **SOAR** (Splunk SOAR, Cortex XSOAR, Sentinel Logic Apps) | Automazione ripetibile di triage, enrichment e risposta tramite **Playbook** (eseguibili) e **Runbook** (procedure documentate). | API di SIEM, EDR, Firewall, TIP, ITSM. | Riduzione del **MTTR**, gestione alert ad alto volume (es. phishing, brute-force, blocco hash). |
| **UEBA** (User & Entity Behavior Analytics) | Baseline statistica/ML del comportamento di utenti e host per rilevare anomalie. | Log IAM, VPN, accessi file, orari e geolocalizzazione. | Rilevamento di **Insider Threat**, credenziali compromesse (*impossible travel*) e privilege abuse. |

> **Trappola d'esame**: All'esame distingui bene tra **Runbook** e **Playbook**. In ottica CompTIA, un **Playbook** è spesso associato a un workflow automatizzato/semi-automatizzato in un **SOAR** (o una guida strategica per un tipo di incidente), mentre un **Runbook** è la sequenza dettagliata, passo-passo e operativa (spesso manuale o tecnica) per eseguire un task specifico. Inoltre, ricorda che il SIEM *raccoglie e correla* i log ma **non blocca** nativamente il traffico senza un'integrazione SOAR/EDR/IPS.

---

## 1.2 Analisi delle Indicatori di Compromissione (IoC) e Indicatori di Attacco (IoA)

| Categoria | Definizione | Esempi Concreti | Persistenza / Valore |
| :--- | :--- | :--- | :--- |
| **IoC (Indicator of Compromise)** | Artefatto forense **reattivo** che prova un'avvenuta compromissione. | Hash SHA-256, IP C2, dominio DGA, nome file malevolo, chiave di registro `Run`. | Basso-medio nella *Pyramid of Pain*: facilmente modificabile dall'attaccante. |
| **IoA (Indicator of Attack)** | Comportamento **proattivo** che indica l'intento dell'attaccante mentre l'attacco è in corso. | `winword.exe` che spawna `powershell.exe -enc`, accessi a LSASS, beaconing periodico con jitter. | Altissimo: rileva anche malware zero-day e tecniche *Living off the Land (LotL)*. |

### La Pyramid of Pain (David Bianco)

```
              /\          [TTPs]           <- Tough! (Obiettivo primario del Threat Hunting)
             /  \         [Tools]          <- Challenging (Mimikatz, Cobalt Strike, Sliver)
            /    \        [Host Artifacts] <- Annoying (Mutex, Registry keys, Scheduled tasks)
           /      \       [Domain Names]   <- Simple (Domini C2, DGA)
          /        \      [IP Addresses]   <- Easy (VPS usa e getta, proxy)
         /__________\     [Hash Values]    <- Trivial (Basta cambiare 1 byte)
```

---

## 1.3 Framework di Threat Intelligence e Modellazione delle Minacce

### 1. Cyber Kill Chain (Lockheed Martin)
Modello lineare in 7 fasi, ideale per attacchi perimetrali esterni:
1. **Reconnaissance**: OSINT, scanning passivo/attivo, harvesting email.
2. **Weaponization**: Creazione payload (es. macro Office + exploit).
3. **Delivery**: Invio tramite phishing, USB, watering hole, exploit web.
4. **Exploitation**: Esecuzione della vulnerabilità sul target.
5. **Installation**: Drop di backdoor/webshell, persistenza.
6. **Command & Control (C2)**: Canale bidirezionale verso l'infrastruttura dell'attaccante (HTTP/S, DNS tunneling).
7. **Actions on Objectives**: Esfiltrazione dati, ransomware, sabotaggio.

### 2. Diamond Model of Intrusion Analysis
Analizza ogni evento di intrusione attraverso **4 vertici core** interconnessi e **meta-feature** (Timestamp, Phase, Result, Direction, Methodology, Resources):
- **Adversary**: Chi attacca (APT, cybercrime, insider; operator vs customer).
- **Capability**: Strumenti, exploit, TTPs usati.
- **Infrastructure**: IP, domini, botnet, account compromessi usati per consegnare/controllare l'attacco.
- **Victim**: Organizzazione, persona o asset colpito.
- **Assi**: Asse Socio-Politico (*Adversary <-> Victim*) e Asse Tecnologico (*Capability <-> Infrastructure*).

### 3. MITRE ATT&CK Framework
Matrice basata su osservazioni reali di **Tactics** (il *perché*, es. `TA0006 Credential Access`), **Techniques** (il *come*, es. `T1003 OS Credential Dumping`) e **Sub-techniques** (dettaglio specifico, es. `T1003.001 LSASS Memory`).
- **Differenza chiave**: A differenza della Kill Chain (lineare), ATT&CK è una matrice non lineare che copre approfonditamente le fasi post-compromissione (Lateral Movement, Persistence, Defense Evasion, Discovery).

### 4. Standard di Condivisione Threat Intelligence: STIX e TAXII
- **STIX (Structured Threat Information Expression)**: Formato JSON standardizzato per descrivere oggetti CTI (*Indicator, Malware, Threat Actor, Campaign, Attack Pattern, Relationship*).
- **TAXII (Trusted Automated Exchange of Indicator Information)**: Protocollo di trasporto HTTPS/RESTful usato per scambiare pacchetti STIX tra server e client (modelli *Collection* pull/push e *Channel* pub/sub).

> **Trappola d'esame**: Non confondere STIX e TAXII! **STIX** è il *linguaggio/formato dati* (JSON), mentre **TAXII** è il *protocollo di trasporto* (HTTP/TLS) che trasporta STIX. Analogamente, **AIS** (Automated Indicator Sharing) di CISA utilizza STIX/TAXII.

---

## 1.4 Threat Hunting Proattivo

Il Threat Hunting parte dal presupposto dell'**Assume Breach**: gli attaccanti sono già dentro la rete e hanno aggirato le firme preventive.

### Ciclo di Threat Hunting (4 Fasi)
1. **Hypothesis Generation (Creazione dell'ipotesi)**:
   - *Intelligence-driven*: Basata su report CTI/CERT (es. nuova campagna ransomware usa `T1053.005 Scheduled Task`).
   - *Situational-awareness / Crown Jewels*: Focalizzata sugli asset più critici (Domain Controller, DB pagamenti).
   - *Domain / Behavioral*: Basata su anomalie (es. processi firmati che caricano DLL non firmate).
2. **Investigation via Tools & Techniques**: Query SIEM/EDR, analisi di stack counting (*frequency analysis* / *least frequency of occurrence* — LFO), ricerca di beaconing e anomalie parent-child.
3. **Uncover New Patterns & TTPs**: Identificazione di attività malevole precedentemente sconosciute o conferma dell'assenza dell'attacco.
4. **Inform & Enrich Analytics**: Conversione della query di hunting in una **regola di detection automatizzata** (SIEM/Sigma/EDR) per chiudere il gap in modo permanente.

---

## 1.5 Sicurezza di Rete, Email e Identità nelle Operazioni SOC

### Protezione Email: SPF, DKIM, DMARC
- **SPF (Sender Policy Framework)**: Record DNS `TXT` che elenca gli IP autorizzati a inviare email per un dominio. Valida il campo `Envelope From` (`Return-Path`).
  ```text
  v=spf1 ip4:198.51.100.25 include:_spf.google.com -all
  ```
  (`-all` = HardFail, `~all` = SoftFail, `?all` = Neutral).
- **DKIM (DomainKeys Identified Mail)**: Firma crittografica asimmetrica degli header e del body; chiave pubblica pubblicata nel record DNS `selector._domainkey.example.com`. Garantisce integrità e autenticità anche dopo forwarding.
- **DMARC**: Record `_dmarc.example.com` che impone l'allineamento tra `Header From` e SPF/DKIM, definendo la policy (`p=none`, `p=quarantine`, `p=reject`) e gli indirizzi per i report aggregati (`rua=`) e forensi (`ruf=`).

### Hardening Operativo e Segmentazione
- **Zero Trust Architecture (NIST SP 800-207)**: Policy Engine (PE), Policy Administrator (PA) e Policy Enforcement Point (PEP). Nessuna fiducia implicita basata sulla posizione di rete; verifica continua di identità, postura del dispositivo e contesto.
- **Controlli di Rete**: 802.1X / NAC, micro-segmentazione, VLAN/VRF, ACL, Jump Box / Bastion Host, DNS Sinkholing (reindirizza domini malevoli verso un IP controllato internamente per identificare gli host infetti senza allertare il C2).
- **Controlli Endpoint**: Application Allowlisting (AppLocker / WDAC), Disabilitazione macro Office, Credential Guard (VBS), LAPS (Local Administrator Password Solution), FIM (File Integrity Monitoring, es. AIDE, OSSEC, Wazuh).

### Comandi Reali di Verifica Operativa (Linux & Network)

```bash
# Verifica record SPF, DMARC e DKIM di un dominio
dig +short TXT example.com | grep spf
dig +short TXT _dmarc.example.com
dig +short TXT selector1._domainkey.example.com

# Ispezione rapida di connessioni attive e processi associati (Linux)
ss -tunap | grep ESTAB

# Controllo integrità file critici con SHA-256
sha256sum /etc/passwd /etc/shadow /usr/bin/ssh

# Analisi basica di traffico sospetto con tcpdump (es. DNS tunneling)
tcpdump -i eth0 -nn port 53 -c 50
```

---

## 1.6 Threat Intelligence Lifecycle

1. **Direction / Requirements**: Definire gli obiettivi degli stakeholder (PIR — *Priority Intelligence Requirements*).
2. **Collection**: Raccolta da fonti OSINT, HUMINT, feed commerciali, ISAC/ISAO, telemetria interna.
3. **Processing**: Normalizzazione, deduplicazione, parsing in STIX, traduzione.
4. **Analysis**: Contestualizzazione, valutazione affidabilità della fonte e credibilità del dato (es. Admiralty Scale `A1`–`F6`), rimozione falsi positivi.
5. **Dissemination**: Distribuzione nel formato adeguato al destinatario (Tactical/Technical al SOC, Operational al CSIRT, Strategic al CISO/Board) rispettando il **TLP (Traffic Light Protocol)**:
   - `TLP:RED`: Solo destinatari diretti, nessuna condivisione.
   - `TLP:AMBER+STRICT`: Solo all'interno della propria organizzazione.
   - `TLP:AMBER`: Organizzazione e clienti/partner che necessitano di agire.
   - `TLP:GREEN`: Comunità di sicurezza, non su canali pubblici.
   - `TLP:CLEAR`: Condivisione pubblica illimitata.
6. **Feedback**: Revisione continua dell'utilità dell'intelligence prodotta.

---

## 1.7 Scenario d'Esame Risolto

**Scenario**: Un analista SOC rileva che 15 workstation stanno eseguendo query DNS ogni 60 secondi verso sottodomini casuali lunghi 48 caratteri di `cdn-update-check[.]xyz`. Il firewall perimetrale blocca il traffico HTTP diretto verso quel dominio, ma le query DNS continuano a passare tramite il resolver interno. Qual è la migliore azione di contenimento/rilevamento immediata a livello DNS per identificare tutti gli host compromessi?

**Analisi**:
- Il pattern (intervallo regolare + sottodomini ad alta entropia) è tipico di **DNS Tunneling / C2 Beaconing** (MITRE `T1071.004`).
- Implementare un **DNS Sinkhole** sul resolver interno per `cdn-update-check[.]xyz` risponde con un IP interno monitorato (es. `10.10.254.254`), interrompendo la comunicazione con il C2 reale e registrando con precisione l'IP sorgente di ogni host infetto.

> **Trappola d'esame**: Bloccare semplicemente la porta UDP 53 sul firewall perimetrale interromperebbe la risoluzione DNS aziendale (impatto sulla disponibilità), mentre il **DNS Sinkholing** blocca selettivamente il dominio malevolo e permette di censire gli endpoint infetti.
