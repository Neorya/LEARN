# Capitolo 04 — AZ-801: Alta Disponibilità (WSFC) e Disaster Recovery Ibrido

> **Copertura d'Esame AZ-801:** Dominio 2 (*Implement and manage Windows Server high availability*, **10–15%**) + Dominio 3 (*Implement disaster recovery*, **10–15%**). Insieme rappresentano il **20–30% dell'esame AZ-801**.

---

## 1. Windows Server Failover Clustering (WSFC)

**WSFC** raggruppa fino a **64 nodi Windows Server** (tutti con la stessa versione principale di OS, ad esempio Windows Server 2022, eccetto durante un *Cluster OS Rolling Upgrade*) per garantire continuità operativa a ruoli stateful (Hyper-V VM, SQL Server FCI/AG, File Server, DHCP, ecc.).

### 1.1 Prerequisiti e Validazione

Prima di creare un cluster supportato da Microsoft è **obbligatorio** eseguire la validazione (`Test-Cluster`), che verifica configurazione di rete, storage (SCSI-3 Persistent Reservations), hardware e configurazione OS.
- **Tipologie di cluster per AD:**
  - **Single-domain cluster:** Tutti i nodi nello stesso dominio AD (default). Crea il **CNO (Cluster Name Object)** e i **VCO (Virtual Computer Object)** in AD DS.
  - **Multi-domain / Workgroup cluster:** Nodi in domini diversi o in workgroup; usa certificati o DNS suffisso comune e un punto di accesso amministrativo *DNS-only* (`-AdministrativeAccessPoint DNS`). Ideale per SQL Server Always On Availability Groups senza dipendenza AD.
- **Reti del Cluster:**
  - *Cluster and Client network:* Traffico client + heartbeat cluster.
  - *Cluster Only (Private):* Heartbeat, Live Migration, traffico CSV / S2D (isolato dai client).

### 1.2 Architettura del Quorum e Tipologie di Witness

Il **Quorum** previene lo **Split-Brain** (due partizioni di rete del cluster che tentano simultaneamente di scrivere sugli stessi dischi condivisi, corrompendo i dati). Per rimanere online, una partizione del cluster deve ottenere la **maggioranza stretta dei voti**: $\lfloor V/2 \rfloor + 1$.

#### Dynamic Quorum e Dynamic Witness (Default su WS 2012 R2+)
- **Dynamic Quorum:** Quando un nodo viene spento o fallisce in modo sequenziale, il cluster ricalcola dinamicamente il totale dei voti rimuovendo il voto del nodo offline. In questo modo un cluster può sopravvivere fino a **Last-Man-Standing** (1 solo nodo rimasto online, purché i guasti non siano simultanei!).
- **Dynamic Witness:** Il cluster assegna automaticamente il voto al Witness (`1`) quando il numero di nodi online è **pari**, e lo imposta a `0` quando il numero di nodi online è **dispari**, mantenendo sempre un totale di voti dispari.

#### Confronto delle Modalità Witness

| Tipo di Witness | Requisiti e Funzionamento | Quando Sceglierlo (Scenari d'Esame) |
| :--- | :--- | :--- |
| **Disk Witness** | Piccolo LUN condiviso (~512 MB–1 GB) formattato NTFS/ReFS visibile a tutti i nodi via SAN (FC/iSCSI/SAS). Contiene copia del database del cluster. | Cluster tradizionale su SAN condivisa in un singolo sito. **NON** utilizzabile con Storage Spaces Direct (S2D) o stretch cluster senza replica storage sincrona. |
| **File Share Witness (FSW)** | Una condivisione SMB su un server terzo (esterno al cluster, es. un File Server o DC). **Non** contiene copia del DB cluster, solo un file di lock (`witness.log`). Richiede permessi Full Control per il **CNO** (`ClusterName$`). | Cluster **S2D**, cluster multi-sito (Stretch Cluster) con un terzo sito on-prem, o cluster senza storage condiviso (es. SQL Always On AG). |
| **Cloud Witness (Azure)** | Un **Azure Storage Account (Blob Storage)** con container dedicato; usa HTTPS 443 con chiave di accesso (o SAS) per acquisire un lease su un piccolo blob (`0 byte` / costo trascurabile). | **Raccomandato Microsoft** per Stretch Cluster a 2 siti senza un 3° datacenter on-prem, per cluster in branch office, o cluster ibridi connessi a Internet. |
| **USB File Share Witness** | Condivisione SMB esposta da un router/NAS con porta USB (supportato da WS 2019+). | Piccoli cluster ROBO (2 nodi) senza Azure e senza un 3° server. |

```powershell
# 1. Validazione prerequisiti del cluster
Test-Cluster -Node "NODE01", "NODE02" -Include "Inventory","Network","System Configuration","Storage"

# 2. Creazione del Failover Cluster
New-Cluster -Name "CLU-PROD01" -Node "NODE01", "NODE02" -StaticAddress "10.10.1.50"

# 3. Configurazione Cloud Witness su Azure Storage Account
Set-ClusterQuorum -Cluster "CLU-PROD01" `
    -CloudWitness -AccountName "stwitnessprod01" -AccessKey "<STORAGE_ACCOUNT_KEY>"

# Verifica stato Quorum e Dynamic Witness
Get-ClusterQuorum -Cluster "CLU-PROD01"
```

### 1.3 Cluster Shared Volumes (CSV) e Scale-Out File Server (SOFS)

- **Cluster Shared Volumes (CSV):** Permettono a **tutti i nodi del cluster di accedere contemporaneamente in lettura/scrittura** allo stesso volume NTFS o ReFS, montato sotto `C:\ClusterStorage\Volume1`.
  - Un nodo funge da **Coordinator Node** per i metadati (creazione/rinomina file), mentre l'I/O diretto verso i blocchi avviene in parallelo da ogni nodo (*Direct I/O*). Se un nodo perde la connettività diretta allo storage, l'I/O viene reindirizzato trasparentemente via rete cluster attraverso il Coordinator Node (*Redirected Access*).
  - Indispensabile per **Hyper-V Live Migration** (spostamento di VM senza disconnessione storage) e **SOFS**.
- **General-Use File Server vs Scale-Out File Server (SOFS):**
  - **File Server for General Use:** Architettura **Active-Passive**; usa dischi clustered standard; supporta **DFS-R**, **FSRM** (File Server Resource Manager) e **Data Deduplication** su workload generici (home directory, file aziendali degli utenti).
  - **Scale-Out File Server (SOFS):** Architettura **Active-Active** su tutti i nodi tramite **CSV** e **SMB 3.0 Transparent Failover / Continuous Availability**; progettato esclusivamente per **application data** (file `.vhdx` di VM Hyper-V, database SQL Server su SMB). **NON** supporta DFS-R né FSRM!

### 1.4 Stretch Clusters e Storage Replica

Un **Stretch Cluster** estende un singolo WSFC tra due siti geografici (es. Datacenter A e Datacenter B) per ottenere failover automatico a livello di sito utilizzando **Storage Replica** (replica a livello di **blocco**, indipendente da file e applicazioni, basata su SMB 3.0).

| Caratteristica | Replica Sincrona | Replica Asincrona |
| :--- | :--- | :--- |
| **RPO (Perdita Dati)** | **Zero (RPO = 0)** — la scrittura sul primario viene confermata all'app solo dopo il commit sul log del secondario | **Non-zero (RPO > 0)** — la scrittura viene confermata subito sul primario e replicata in seguito |
| **Latenza RTT massima** | **<= 5 ms** (tipicamente MAN / fibra scura entro ~50-100 km) | Qualsiasi latenza WAN (anche intercontinentale) |
| **Failover automatico in Stretch Cluster** | **Sì** (richiede un Witness in un 3° sito o **Cloud Witness**) | **No** (solo failover manuale o Server-to-Server / Cluster-to-Cluster DR) |
| **Requisiti di Edizione** | Windows Server **Datacenter** (Standard limitato a 1 singolo volume <= 2 TB e 1 sola partnership) | Windows Server **Datacenter** (o Standard con limite 2 TB) |

> **Requisito tecnico Storage Replica:** Ogni sito richiede due volumi distinti: un **Data Volume** (NTFS o ReFS, stessa dimensione su sorgente e destinazione) e un **Log Volume** dedicato su dischi veloci SSD/NVMe (dimensione minima raccomandata >= 8 GB) per il journaling delle scritture. Per validare la topologia prima del deployment si usa `Test-SRTopology`.

### 1.5 Cluster-Aware Updating (CAU)

**CAU** automatizza l'installazione di aggiornamenti Windows, driver e firmware su tutti i nodi di un Failover Cluster con **zero downtime** per i workload:
1. Mette il Nodo 1 in **Maintenance Mode** (*Drain Roles* -> Live Migration delle VM verso gli altri nodi).
2. Installa gli aggiornamenti e riavvia il Nodo 1.
3. Ripristina il Nodo 1 (*Resume*) e ribilancia i ruoli, passando poi al Nodo 2.
- **Modalità:** *Remote-Updating Mode* (orchestrato da un server esterno al cluster) oppure **Self-Updating Mode** (un ruolo CAU gira internamente al cluster stesso; richiede la creazione dell'oggetto computer CAU in AD o il permesso `Create Computer Objects` per il CNO).

---

## 2. Disaster Recovery Ibrido: Azure Backup e Azure Site Recovery (ASR)

```mermaid
flowchart TB
    subgraph OnPrem["Datacenter On-Premises"]
        VM1["VM Hyper-V / VMware"]
        FS["Windows File Server"]
        MARS["MARS Agent (File/Folder/System State)"]
        MABS["MABS / Azure Backup Server (VM/SQL/App)"]
        ASR_A["ASR Provider / Mobility Service"]
        FS --- MARS
        VM1 --- MABS
        VM1 --- ASR_A
    end
    subgraph AzureDR["Azure Recovery Services Vault"]
        BK["Azure Backup (Backup Long-Term / LRS / GRS)"]
        ASR["Azure Site Recovery (Replica Continua -> Failover IaaS)"]
    end
    MARS -->|"HTTPS 443"| BK
    MABS -->|"HTTPS 443"| BK
    ASR_A -->|"Replica Differenziale Continua"| ASR
```

### 2.1 Azure Backup: MARS vs MABS vs Azure VM Backup

| Strumento | Cosa Protegge | Caratteristiche & Limiti Chiave |
| :--- | :--- | :--- |
| **MARS Agent** (Microsoft Azure Recovery Services Agent) | File, cartelle e **System State** (AD DS, IIS, Registro) di Windows Server on-prem o Azure VM | Leggero, nessun server intermedio, invia direttamente al Recovery Services Vault. **NON** supporta backup application-aware di SQL/Exchange/SharePoint né backup a livello di VM/Bare-Metal. Massimo 3 backup al giorno. |
| **MABS** (Microsoft Azure Backup Server) / **SCDPM** | VM Hyper-V, VM VMware, **SQL Server**, Exchange, SharePoint, System State, **Bare Metal Recovery (BMR)**, File/Folder | Gratuito con sottoscrizione Azure Backup; richiede un server Windows dedicato on-prem (architettura **Disk-to-Disk-to-Cloud / D2D2C**: ripristino rapido da disco locale + retention a lungo termine in Azure). Non supporta backup su nastro (a differenza di SCDPM). |
| **Azure VM Backup** | Intere Azure IaaS VM (Windows/Linux) tramite estensione `VMSnapshot` | Agentless (usa VSS per coerenza applicativa su Windows), snapshot istantanei (*Instant Restore* 1–5 giorni), ripristino singola VM, dischi o file singoli (*File Recovery*). |

- **Ridondanza del Recovery Services Vault:** Impostabile **prima** di configurare il primo backup: **LRS** (3 copie nella stessa region), **ZRS** (3 Availability Zones), **GRS** (replica asincrona in region paired — default) o **GRS con Cross-Region Restore (CRR)**.
- **Soft Delete:** Attivo di default; i dati eliminati vengono conservati per **14 giorni** gratuiti (protezione da ransomware / cancellazioni accidentali). Con **Multi-User Authorization (MUA)** via Resource Guard si richiede l'approvazione di un secondo amministratore per azioni critiche.

### 2.2 Azure Site Recovery (ASR)

**ASR** orchestra la **replica continua** e il **failover automatizzato** di macchine fisiche, VM Hyper-V, VM VMware e Azure VM verso una region Azure secondaria per garantire bassi **RPO** (Recovery Point Objective) e **RTO** (Recovery Time Objective).

#### Architettura ASR per Hyper-V vs VMware/Fisici
- **Hyper-V -> Azure:** Installazione dell'**Azure Site Recovery Provider** e del MARS agent **direttamente sugli host Hyper-V** (o su SCVMM). Nessuna appliance aggiuntiva richiesta; nessuna installazione dentro le VM guest!
  - **RPO:** **30 secondi**, **5 minuti** o **15 minuti** (basato su Hyper-V Replica verso Azure Storage).
- **VMware / Server Fisici -> Azure:** Richiede una **Azure Site Recovery Replication Appliance** (server Windows dedicato on-prem) e l'installazione del **Mobility Service** dentro ogni VM guest/server fisico.
  - **RPO:** Quasi continuo (tipicamente **< 30 secondi**, basato su intercettazione continua delle scritture in memoria/disco).

#### Concetti Chiave di Operatività ASR
- **Recovery Point Types:**
  - *Crash-consistent:* Cattura i dati presenti su disco in quell'istante (default ogni 5 min).
  - *App-consistent:* Usa **VSS (Volume Shadow Copy Service)** per svuotare i buffer in memoria di SQL/AD/app prima dello snapshot (intervallo configurabile 1–12 ore).
- **Recovery Plans:** Definiscono l'**ordine di avvio** delle VM in caso di failover tramite gruppi sequenziali (es. Gruppo 1: Domain Controller -> Gruppo 2: SQL Server -> Gruppo 3: Web/App Server) e possono includere **Azure Automation Runbooks** (script pre/post-azione) o azioni manuali.
- **Test Failover:** Crea copie temporanee delle VM in una **VNet isolata di test** in Azure **senza interrompere la replica né l'ambiente di produzione**. Obbligatorio eseguire *Cleanup Test Failover* al termine.
- **Failover -> Reprotect -> Failback:**
  1. *Failover* (Planned o Unplanned): Avvia le VM in Azure.
  2. *Commit:* Conferma il recovery point scelto.
  3. *Reprotect:* Inverte la direzione della replica (da Azure verso on-premises).
  4. *Failback:* Riporta il workload on-premises una volta ripristinato il datacenter primario.

---

## 3. Trappole d'Esame AZ-801 (Capitolo 04)

1. **Cluster a 2 nodi senza terzo datacenter on-prem:** La scelta di Witness migliore (più economica e resiliente) è sempre **Azure Cloud Witness** (richiede solo un Azure Storage Account con costi di pochi centesimi al mese).
2. **SOFS vs General-Use File Server:** Se la domanda menziona **DFS-R**, **FSRM (File Screening/Quotas)** o **home folder/file degli utenti**, scegliere **File Server for General Use** (Active-Passive), **MAI** Scale-Out File Server (SOFS). SOFS è solo per Hyper-V VHDX e SQL Server.
3. **Storage Replica — Latenza 5 ms:** Se i due siti hanno una latenza WAN di **20 ms** (o > 5 ms), **NON** si può usare replica sincrona né failover automatico di uno Stretch Cluster; occorre replica **asincrona** (con failover manuale).
4. **Storage Replica — Edizione Windows Server:** Se lo scenario prevede di replicare volumi superiori a **2 TB** o più di una partnership di replica, serve **Windows Server Datacenter** (Windows Server Standard ha il limite rigido di 1 volume <= 2 TB).
5. **MARS Agent vs MABS:** Se la domanda richiede backup di **database SQL Server**, **Bare Metal Recovery (BMR)** o intere **VM Hyper-V/VMware**, il **MARS agent da solo NON basta** -> serve **Microsoft Azure Backup Server (MABS)**.
6. **ASR Hyper-V vs VMware:** Per replicare VM **Hyper-V** verso Azure **NON** serve il Mobility Service dentro le VM né una Replication Appliance separata: basta l'ASR Provider sugli host Hyper-V. Per **VMware o server fisici**, invece, servono sia la **Replication Appliance** sia il **Mobility Service** nei guest.
7. **Test Failover ASR:** Per verificare il Recovery Plan senza impattare la produzione né fermare la replica, usare sempre **Test Failover** collegato a una **VNet di test isolata** (mai la VNet di produzione).

---

## 4. Riferimento Rapido CLI Avanzato (CAU, Storage Replica, Quorum Tuning)

```powershell
# 1. Abilitazione Cluster-Aware Updating (CAU) in modalita Self-Updating sul cluster
Add-CauClusterRole -ClusterName "CLU-PROD01" -Force -CauPluginName "Microsoft.WindowsUpdatePlugin" `
    -MaxRetriesPerNode 3 -MaxFailedNodes 0 -EnableFirewallRules
Invoke-CauRun -ClusterName "CLU-PROD01" -Force

# 2. Validazione latenza (<= 5 ms per sync) e creazione partnership Storage Replica
Test-SRTopology -SourceComputerName "NODE-A1" -SourceVolumeName "F:" -SourceLogVolumeName "L:" `
    -DestinationComputerName "NODE-B1" -DestinationVolumeName "F:" -DestinationLogVolumeName "L:" -DurationInMinutes 5
New-SRPartnership -SourceComputerName "NODE-A1" -SourceRGName "RG-A" -SourceVolumeName "F:" -SourceLogVolumeName "L:" `
    -DestinationComputerName "NODE-B1" -DestinationRGName "RG-B" -DestinationVolumeName "F:" -DestinationLogVolumeName "L:" `
    -ReplicationMode Synchronous

# 3. Tuning Heartbeat Cross-Subnet per Stretch Cluster / Azure VM WSFC
(Get-Cluster).CrossSubnetDelay = 1000
(Get-Cluster).CrossSubnetThreshold = 20
```

> **Approfondimento:** Per il write-path ASCII di Storage Replica, la procedura di Force Quorum (`Start-ClusterNode -FixQuorum`) e la diagnostica CSV Redirected Access consulta il [Deep Dive Tecnico Avanzato](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
