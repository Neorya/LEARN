# Dominio 3 — Security Architecture (18%)

Il Dominio 3 affronta la progettazione sicura delle infrastrutture moderne: cloud, container, microservizi, reti aziendali, protezione dei dati, alta disponibilità e resilienza.

---

## 3.1 Modelli Architetturali e Sicurezza Cloud

### Modello di Responsabilità Condivisa (Shared Responsibility Model)

| Livello | On-Premises | IaaS (es. EC2, Azure VM) | PaaS (es. App Service, RDS) | SaaS (es. M365, Salesforce) |
| :--- | :---: | :---: | :---: | :---: |
| **Dati, Classificazione e Identità (IAM)** | Cliente | Cliente | Cliente | Cliente |
| **Applicazioni e Configurazione** | Cliente | Cliente | Cliente (App) / CSP (Platform) | CSP (Config: Cliente) |
| **Sistema Operativo e Patching OS** | Cliente | Cliente | CSP | CSP |
| **Rete Virtuale / Firewall OS** | Cliente | Cliente | CSP / Condivisa | CSP |
| **Hypervisor, Hardware e Sicurezza Fisica** | Cliente | CSP | CSP | CSP |

> **Regola d'oro per l'esame**: Indipendentemente dal modello (IaaS, PaaS, SaaS), **il cliente è sempre responsabile dei propri dati, degli endpoint e della gestione delle identità/accessi (IAM)**.

### Architetture Moderne
- **Serverless (FaaS)**: esecuzione di codice on-demand (AWS Lambda, Azure Functions) senza gestire server. Riduce il patching OS, ma richiede forte sicurezza su IAM least privilege, API Gateway e dipendenze applicative.
- **Microservices**: decomposizione di un monolite in servizi indipendenti comunicanti via API. Richiede **mTLS** (es. Service Mesh), autenticazione API (OAuth 2.0/JWT) e gestione centralizzata dei segreti.
- **Containerization (Docker / Kubernetes)**: condivisione del kernel host tra container isolati tramite namespace e cgroups. *Rischi*: immagini vulnerabili, container eseguiti come `root`, fuga dal container. *Mitigazioni*: immagini minimali/distroless, scanning CI/CD, NetworkPolicy, non-root user.
- **Infrastructure as Code (IaC)**: Terraform, CloudFormation, Ansible. Garantisce ripetibilità e auditabilità, ma un errore in un template si propaga massivamente (*misconfiguration at scale*). *Mitigazione*: static scanning dei template IaC (Checkov, tfsec).
- **Virtualization**: hypervisor Type 1 (Bare Metal: ESXi, KVM, Hyper-V) più sicuro del Type 2 (Hosted: VirtualBox).
- **IoT / Embedded / ICS / SCADA (OT)**: dispositivi con risorse limitate e cicli di vita decennali. Priorità: **Availability e Safety** prima della Confidentiality; mitigazione tramite **air-gapping**, segmentazione rigorosa (Purdue Model) e firewall industriali.
- **Centralized vs Decentralized**: architetture centralizzate facilitano governance e patching, ma creano *Single Point of Failure (SPOF)*; architetture decentralizzate/distribuite migliorano la resilienza ma complicano la gestione uniforme.

---

## 3.2 Principi di Sicurezza nell'Infrastruttura di Rete

### Posizionamento e Dispositivi di Sicurezza

```
[Internet]
    |
[Border Router / Anti-DDoS]
    |
[External Firewall / NGFW] ---+---> [DMZ / Screened Subnet: Web Server, Reverse Proxy, WAF, Mail Relay]
    |                         |
[Internal Firewall] <---------+
    |
[Core Switch / NAC / 802.1X]
    |--- VLAN 10: Utenti Corporate (EDR, Proxy)
    |--- VLAN 20: Server Interni & DB (Microsegmentazione)
    |--- VLAN 30: Management / Out-of-Band (Jump Server / Bastion)
    |--- VLAN 40: IoT / Guest (Isolamento totale)
```

- **Firewall**:
  - *Stateless (Packet Filter)*: filtra su IP/porta senza tracciare sessioni.
  - *Stateful*: mantiene la tabella delle connessioni attive.
  - *NGFW (Next-Generation Firewall)*: Deep Packet Inspection (DPI), consapevolezza Layer 7 (applicazioni), IPS integrato, ispezione TLS.
  - *WAF (Web Application Firewall)*: protegge app HTTP/HTTPS da OWASP Top 10 (SQLi, XSS, bot).
  - *UTM (Unified Threat Management)*: appliance all-in-one (firewall + AV + IPS + web filter) tipica delle PMI.
- **IDS vs IPS**:
  - **IDS (Intrusion Detection System)**: passivo (*out-of-band*, porta SPAN/TAP), rileva e genera alert.
  - **IPS (Intrusion Prevention System)**: attivo (*inline*), rileva e **blocca** il traffico malevolo in tempo reale.
  - *Metodi di rilevamento*: Signature-based (attacchi noti), Anomaly/Heuristic-based (comportamenti anomali, zero-day).
- **Proxy**:
  - *Forward Proxy*: media le richieste in uscita dei client verso Internet (caching, content filtering, TLS inspection).
  - *Reverse Proxy*: media le richieste in entrata da Internet verso i server interni (nasconde l'infrastruttura interna, SSL offloading, load balancing).
- **Jump Server (Bastion Host)**: host altamente indurito usato come unico punto di accesso amministrativo verso reti sensibili o DMZ.
- **VPN Concentrator**: termina tunnel cifrati **IPsec** (Layer 3, site-to-site o remote access) o **TLS/SSL VPN** (clientless o client-based).
- **SDN (Software-Defined Networking)** & **SD-WAN**: separazione tra *Control Plane* e *Data Plane* per orchestrazione programmabile e routing sicuro multi-sede.
- **SASE (Secure Access Service Edge)** & **SSE (Security Service Edge)**: convergenza cloud-native di SD-WAN, SWG (*Secure Web Gateway*), CASB (*Cloud Access Security Broker*), ZTNA (*Zero Trust Network Access*) e FWaaS.
- **Port Security & NAC (802.1X)**: autenticazione dei dispositivi prima di concedere l'accesso alla rete LAN/Wi-Fi, verificando la postura di sicurezza (*posture assessment*: AV attivo, patch aggiornate).

### Implicazioni di Sicurezza delle Zone
- **Physical Isolation / Air-Gapping**: separazione fisica totale (nessun cavo/Wi-Fi condiviso) per sistemi classificati o critici.
- **Logical Segmentation**: VLAN, subnetting, VRF, microsegmentazione software.
- **East-West vs North-South Traffic**:
  - *North-South*: traffico tra esterno e data center.
  - *East-West*: traffico laterale tra server/workload interni (protetto con microsegmentazione e Zero Trust).

---

## 3.3 Protezione dei Dati

### Stati dei Dati
1. **Data at Rest**: archiviati su dischi, DB, backup, SAN. *Protezione*: FDE (AES-256), TDE, controlli d'accesso fisici e logici.
2. **Data in Transit (in Motion)**: in movimento su rete. *Protezione*: TLS 1.3, IPsec, SSH, WPA3, SFTP.
3. **Data in Use**: caricati in RAM/CPU durante l'elaborazione. *Protezione*: Confidential Computing / Secure Enclaves (Intel SGX, AMD SEV), access control di processo.

### Classificazione, Sovranità e Tecniche di Protezione
- **Classificazione**: *Public*, *Internal/Private*, *Confidential/Sensitive*, *Restricted/Critical* (in ambito governativo: Unclassified, Confidential, Secret, Top Secret).
- **Data Types**: **PII** (*Personally Identifiable Information*), **PHI** (*Protected Health Information* — HIPAA), **PCI/CHD** (*Cardholder Data*), **IP** (*Intellectual Property*).
- **Data Sovereignty & Geographic Restrictions**: i dati sono soggetti alle leggi del Paese in cui sono fisicamente archiviati o elaborati (es. requisiti di residenza dati GDPR).
- **DLP (Data Loss Prevention)**: rileva e blocca l'esfiltrazione non autorizzata di dati sensibili (Network DLP, Endpoint DLP, Cloud DLP) tramite pattern matching (es. numeri di carta, codici fiscali) o fingerprinting.
- **Masking / Tokenization / Obfuscation / Anonymization**: riducono l'esposizione dei dati reali in ambienti di test, analytics o pagamenti.

---

## 3.4 Resilienza e Recovery nell'Architettura di Sicurezza

### Alta Disponibilità (High Availability)
- **Load Balancing**: distribuisce il traffico su più nodi (Active-Active o Active-Passive) eliminando i SPOF e gestendo il failover automatico.
- **Clustering**: più server cooperano come un'unica risorsa logica.
- **Multi-Cloud / Multi-Region / Availability Zones**: protezione da guasti a livello di singolo data center o provider.
- **RAID (Redundant Array of Independent Disks)**:
  - *RAID 0*: striping (prestazioni, **nessuna ridondanza**).
  - *RAID 1*: mirroring (tollera 1 guasto disco, 50% capacità).
  - *RAID 5*: striping con parità distribuita (min 3 dischi, tollera 1 guasto).
  - *RAID 6*: doppia parità (min 4 dischi, tollera 2 guasti).
  - *RAID 10 (1+0)*: mirroring + striping (min 4 dischi, alte prestazioni e alta tolleranza ai guasti).

### Tipologie di Recovery Site

| Tipo di Sito | Costo | Tempo di Ripristino | Descrizione |
| :--- | :---: | :---: | :--- |
| **Hot Site** | Molto Alto | Minuti / Ore | Replica completa e sincronizzata quasi in tempo reale di hardware, rete e dati |
| **Warm Site** | Medio | Ore / Giorni | Infrastruttura e hardware presenti, ma i dati devono essere ripristinati dai backup |
| **Cold Site** | Basso | Giorni / Settimane | Solo locale con energia, HVAC e connettività; hardware e dati vanno portati e configurati |
| **Cloud / Mobile Site** | Variabile | Minuti / Ore | Ripristino elastico su cloud (DRaaS — *Disaster Recovery as a Service*) o container mobili |

### Strategia di Backup e Continuità Elettrica
- **Regola 3-2-1**: almeno **3** copie dei dati, su **2** supporti diversi, **1** copia *offsite* (e idealmente **immutable / air-gapped** contro il ransomware!).
- **Tipi di Backup**:
  - *Full*: copia tutto (ripristino veloce, backup lento/pesante).
  - *Incremental*: copia solo ciò che è cambiato dall'ultimo backup (full o incremental). Backup velocissimo, ripristino più lento (serve l'ultimo full + tutti gli incrementali).
  - *Differential*: copia tutto ciò che è cambiato dall'ultimo **Full**. Ripristino richiede solo l'ultimo full + l'ultimo differential.
  - *Snapshot / Replication / Journaling*: copie istantanee point-in-time su storage/VM.
- **Power Resilience**: **UPS** (*Uninterruptible Power Supply* — batteria per breve durata / shutdown pulito), **Generatore** (diesel/gas per blackout prolungati), **PDU** ridondanti e doppia alimentazione (*Dual Power Supply*).
- **Testing della Resilienza**: **Tabletop Exercise** (discussione teorica di uno scenario), **Walkthrough**, **Simulation**, **Failover Test**, **Parallel Processing** (test senza interrompere la produzione).
