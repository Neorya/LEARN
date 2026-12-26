# Capitolo 02 — AZ-800: Hyper-V, Container, Networking Ibrido e Storage/File Services

> **Copertura d'Esame AZ-800:** Dominio 3 (*Manage virtual machines and containers*, **15–20%**) + Dominio 4 (*Implement and manage an on-premises and hybrid networking infrastructure*, **10–15%**) + Dominio 5 (*Manage storage and file services*, **15–20%**). Insieme costituiscono il **50–55% dell'esame AZ-800**.

---

## 1. Hyper-V su Windows Server 2022

Hyper-V è un hypervisor **Type-1 (bare-metal)** basato su microkernel. La partizione *Parent* (Host Windows Server) gestisce i driver fisici e lo stack di virtualizzazione (**VSP** — Virtualization Service Provider), comunicando tramite **VMBus** ad alte prestazioni con le partizioni *Child* (VM guest) dotate di **VSC** (Virtualization Service Client).

### 1.1 Virtual Machine Generation 1 vs Generation 2

| Caratteristica | Generation 1 | Generation 2 |
| :--- | :--- | :--- |
| **Firmware** | BIOS legacy | **UEFI** |
| **Secure Boot** | Non supportato | **Supportato** (Windows e Linux firmati) |
| **vTPM e Shielded VM / BitLocker** | Non supportato | **Supportato** |
| **Avvio da disco** | Solo controller **IDE** (VHD/VHDX) | Controller **SCSI** sintetico (solo VHDX) |
| **Dimensione massima disco di boot** | 2 TB (MBR) | **64 TB** (GPT su VHDX) |
| **Avvio PXE di rete** | Solo Legacy Network Adapter (emulato) | Network Adapter sintetico (VMBus) |
| **OS Guest supportati** | 32-bit e 64-bit legacy | Solo 64-bit moderni (Windows 8/Server 2012+, Linux moderni) |

> **Regola d'esame:** Non è possibile convertire in-place una VM da Generation 1 a Generation 2; occorre creare una nuova VM Gen 2 e convertire il disco da MBR a GPT (o ricreare l'OS).

### 1.2 Nested Virtualization, Dynamic Memory e Dischi Virtuali

- **Nested Virtualization (Virtualizzazione Annidata):** Permette di eseguire Hyper-V (o container con Hyper-V isolation) **all'interno di una VM Hyper-V** (o su Azure VM serie Dv3/Ev3/Dv4/Ev4/Dv5).
  - **Requisiti:** CPU Intel VT-x o **AMD-V** (Windows Server 2022 supporta finalmente AMD EPYC/Ryzen per Nested Virtualization!), VM spenta per l'abilitazione, **Dynamic Memory disabilitato** (o Startup = Minimum), **MAC Address Spoofing abilitato** sulla vNIC della VM host se le VM interne devono comunicare con la rete esterna.
- **Dynamic Memory:** Alloca RAM su richiesta tra *Minimum RAM*, *Startup RAM* e *Maximum RAM*, governata dal *Memory Buffer* (%) e dal *Memory Weight* (priorità). *Attenzione:* Alcuni workload (es. SQL Server con Lock Pages in Memory, Nested Virtualization, Linux con kernel non ballooning) richiedono memoria statica.
- **Formati Disco:**
  - **VHD:** Legacy, limite massimo **2040 GB (2 TB)**, non protetto da corruzione in caso di blackout.
  - **VHDX:** Standard moderno, fino a **64 TB**, blocchi da 4 KB allineati (migliori IOPS), log interno anti-corruzione, supporta **Online Resize** (espansione/riduzione a caldo su controller SCSI) e **VHD Set (`.vhds`)** per dischi condivisi nei Guest Cluster.
  - **Tipi:** *Fixed* (migliori prestazioni, spazio preallocato), *Dynamically Expanding* (cresce su richiesta), *Differencing* (disco figlio legato a un disco padre read-only — usato in lab/VDI, sconsigliato in produzione per performance e catena di dipendenze).

```powershell
# Abilitazione Nested Virtualization su VM "HyperV-Nested-Host"
Stop-VM -Name "HyperV-Nested-Host"
Set-VMProcessor -VMName "HyperV-Nested-Host" -ExposeVirtualizationExtensions $true
Set-VMMemory -VMName "HyperV-Nested-Host" -DynamicMemoryEnabled $false -StartupBytes 8GB
Get-VMNetworkAdapter -VMName "HyperV-Nested-Host" | Set-VMNetworkAdapter -MacAddressSpoofing On
Start-VM -Name "HyperV-Nested-Host"
```

### 1.3 Virtual Switch e Switch Embedded Teaming (SET)

| Tipo Virtual Switch | VM <-> VM | VM <-> Host | VM <-> Rete Fisica Esterna |
| :--- | :---: | :---: | :---: |
| **External** | Sì | Sì (se *Allow Management OS* è attivo) | **Sì** (legato a NIC fisica o SET) |
| **Internal** | Sì | **Sì** | No (richiede NAT/Routing su Host per uscire) |
| **Private** | **Sì** | No | No |

- **Switch Embedded Teaming (SET) vs LBFO (NIC Teaming tradizionale):**
  - Su **Windows Server 2022**, **LBFO NIC Teaming collegato a un Hyper-V Virtual Switch è deprecato/rimosso**! La tecnologia obbligatoria è **SET (Switch Embedded Teaming)**, integrata direttamente nel vSwitch Hyper-V.
  - **Requisiti SET:** Da 1 a 8 schede di rete fisiche **identiche** (stesso produttore, modello, driver e firmware); supporta **RDMA (RoCE/iWARP)**, **VMMQ**, **SR-IOV** e **SDN**. Modalità di teaming: solo *Switch Independent*; bilanciamento: *Hyper-V Port* o *Dynamic* (raccomandato).

```powershell
# Creazione vSwitch Hyper-V con Switch Embedded Teaming (SET)
New-VMSwitch -Name "vSwitch-SET" -NetAdapterName "NIC1","NIC2" `
    -EnableEmbeddedTeaming $true -AllowManagementOS $true

# Impostazione algoritmo di load balancing Dynamic
Set-VMSwitchTeam -Name "vSwitch-SET" -LoadBalancingAlgorithm Dynamic
```

### 1.4 Hyper-V Replica

Replica asincrona a livello di VM da un host Hyper-V primario a un host Replica (anche non in cluster e con storage completamente eterogeneo).
- **Frequenza di replica (RPO):** **30 secondi**, **5 minuti** o **15 minuti**.
- **Autenticazione:** **Kerberos (HTTP porta 80)** se entrambi gli host sono nello stesso dominio/foresta AD; **Certificato (HTTPS porta 443)** per host in workgroup, domini non in trust o siti remoti su Internet.
- **Extended Replication:** Permette di replicare una VM dall'host primario -> host Replica 1 -> host Replica 2 (catena a 3 siti).
- **Tipi di Failover:** *Planned Failover* (a VM spenta, zero data loss, inverte la replica), *Unplanned Failover* (disastro sul primario, avvia l'ultimo recovery point sul secondario), *Test Failover* (crea una copia isolata della VM per validazione senza toccare la produzione).

---

## 2. Windows Containers

I container su Windows Server isolano le applicazioni in user-mode condividendo o isolando il kernel Windows.

| Caratteristica | Process Isolation (Default su Windows Server) | Hyper-V Isolation |
| :--- | :--- | :--- |
| **Architettura** | Più container condividono **lo stesso kernel** dell'host Windows Server | Ogni container gira dentro una **Utility VM** ultraleggera con un proprio kernel dedicato |
| **Compatibilità versione OS** | La build del container deve **corrispondere** a quella dell'host (su WS 2022 esiste maggiore compatibilità verso il basso per immagini WS 2022) | **Maggiore flessibilità:** un host Windows Server 2022 può eseguire immagini container basate su Windows Server 2019 |
| **Sicurezza / Multi-tenancy** | Isolamento di processo/namespace (meno stretto) | **Isolamento hardware** (confine di sicurezza hypervisor) |
| **Overhead RAM/CPU** | Minimo | Moderato (avvio micro-VM) |
| **Flag Docker / containerd** | `--isolation=process` | `--isolation=hyperv` |

- **Immagini base Windows (dalla più leggera alla più completa):**
  1. **Nano Server** (~100 MB): Solo .NET Core / app moderne cloud-native, nessuna API Win32 completa, nessuna GUI.
  2. **Server Core** (~1.5 GB): Supporta .NET Framework tradizionale, IIS, PowerShell, gran parte delle API Win32.
  3. **Windows** (~3+ GB): API grafiche/multimediali aggiuntive (GDI/DirectX) rispetto a Server Core.
- **Networking container Windows:** Driver `nat` (default, usa WinNAT interno), `transparent` (collegamento diretto alla rete fisica via vSwitch), `l2bridge` / `l2tunnel` (usati da Kubernetes/AKS), `overlay` (VXLAN per Docker Swarm).

---

## 3. Networking Ibrido On-Premises e Azure

### 3.1 DNS Avanzato: AD-Integrated Zones e DNS Policies

- **AD-Integrated Zones:** I record DNS sono salvati come oggetti nella partizione applicativa di AD (`DomainDnsZones` o `ForestDnsZones`), garantendo **replica multi-master crittografata** e **Secure Dynamic Updates** (solo i computer autenticati possono aggiornare i propri record A/AAAA).
- **DNS Policies (Windows Server 2016+):** Permettono di modificare le risposte DNS in base a criteri come subnet client (**Geo-Location / Split-Brain DNS**), ora del giorno o interfaccia di ricezione.
  - Componenti: `Client Subnet` -> `Zone Scope` -> `DNS Policy` (`Add-DnsServerQueryResolutionPolicy`).
- **GlobalNames Zone (GNZ):** Risolve nomi single-label (es. `intranet`) nell'intera foresta senza ricorrere al protocollo legacy WINS.

```powershell
# Esempio Split-Brain / Geo-Location DNS Policy
Add-DnsServerClientSubnet -Name "MilanSubnet" -IPv4Subnet "10.10.0.0/16"
Add-DnsServerZoneScope -ZoneName "contoso.com" -Name "MilanScope"
Add-DnsServerResourceRecord -ZoneName "contoso.com" -A -Name "app" `
    -IPv4Address "10.10.5.50" -ZoneScope "MilanScope"
Add-DnsServerQueryResolutionPolicy -Name "MilanAppPolicy" -Action ALLOW `
    -ClientSubnet "eq,MilanSubnet" -ZoneScope "MilanScope,1" -ZoneName "contoso.com"
```

### 3.2 DHCP Failover e IPAM

#### DHCP Failover (Solo IPv4 — fino a 2 server DHCP per relazione)
| Modalità | Funzionamento | Caso d'Uso Tipico |
| :--- | :--- | :--- |
| **Load Balance** (Default) | Entrambi i server rilasciano lease contemporaneamente dividendo lo scope (es. 50%/50% o 80%/20%). | Due server DHCP nello **stesso sito/datacenter** (Active-Active). |
| **Hot Standby** | Il server Active rilascia il 100% dei lease; il server Standby riserva una piccola quota (default 5%) e interviene solo se l'Active va giù. | Un server DHCP nella sede periferica (Active) e uno nel datacenter centrale (Standby). |

- **Parametro MCLT (Maximum Client Lead Time):** Default **1 ora**. È il tempo aggiuntivo concesso a un client oltre la scadenza del lease quando un partner DHCP perde il contatto con l'altro (stato *Communication Interrupted*), impedendo conflitti IP.

#### IPAM (IP Address Management)
Strumento integrato in Windows Server per scoprire, monitorare, auditare e gestire centralmente server **DHCP** e **DNS** (e DC/NPS) in una foresta AD.
- **Metodi di provisioning:** *Manual* oppure **Group Policy Based** (raccomandato: si esegue `Invoke-IpamGpoProvisioning -Domain contoso.com -GpoPrefixName IPAM -IpamServerFqdn ipam01.contoso.com` per creare automaticamente le 3 GPO che configurano firewall, permessi event log e condivisioni sui server gestiti).
- **Database:** Windows Internal Database (WID) locale o SQL Server remoto (supporta fino a 150 server DHCP e 500 server DNS).

### 3.3 Azure Virtual Network, Site-to-Site VPN e Azure Extended Network

- **Azure Virtual Network (VNet) & S2S VPN:** Collega il datacenter on-premises ad Azure tramite un **Azure VPN Gateway** (richiede una subnet dedicata chiamata esattamente `GatewaySubnet`, consigliata `/27`), un **Local Network Gateway** (rappresenta il firewall/router on-prem e gli address space locali) e una **Connection** IPsec/IKEv2. Per routing dinamico multi-sito e failover attivo-attivo si abilita **BGP** (ASN di default Azure: `65515`).
- **DNS Ibrido tra On-Prem e Azure:**
  - **Azure DNS Private Resolver:** Servizio PaaS gestito con *Inbound Endpoint* (permette ai DNS on-prem di risolvere le Azure Private DNS Zones tramite Conditional Forwarder) e *Outbound Endpoint* con *Forwarding Ruleset* (permette alle VM Azure di risolvere i domini AD on-prem). Elimina la necessità di mantenere VM DNS forwarder IaaS.
- **Azure Extended Network (estensione Layer 2 via WAC):** Permette di estendere una **subnet on-premises in Azure mantenendo gli stessi indirizzi IP privati** durante la migrazione di applicazioni legacy con IP hardcoded. Utilizza un tunnel **VXLAN** (UDP 4789) tra due appliance virtuali (una on-prem su Hyper-V e una in Azure) orchestrate da **Windows Admin Center**. *Nota:* È una soluzione transitoria di migrazione, non un'architettura permanente.

---

## 4. Storage e File Services Ibridi

### 4.1 Storage Spaces Direct (S2D)

**S2D** aggrega i dischi locali (NVMe, SSD, HDD — **mai SAN/RAID hardware**, solo controller HBA pass-through) di **2–16 nodi Windows Server Datacenter** in un unico pool di storage software-defined resiliente, sfruttando **SMB 3.0 / SMB Direct (RDMA)** per il traffico est-ovest.

- **Cache automatica (Software Storage Bus):** I drive più veloci (es. NVMe/SSD) fungono automaticamente da cache di lettura/scrittura per i drive di capacità (HDD/SSD).
- **Livelli di resilienza:**
  - **2 nodi:** Two-Way Mirror (tollera 1 guasto).
  - **3 nodi:** Three-Way Mirror (tollera 2 guasti simultanei).
  - **4+ nodi:** Three-Way Mirror, Dual Parity (Erasure Coding — più efficiente in spazio) o **Mirror-Accelerated Parity** (scritture veloci su tier Mirror, dati freddi spostati in background su tier Parity).

### 4.2 Data Deduplication

Riduce lo spazio occupato su volumi **NTFS** o **ReFS** suddividendo i file in chunk variabili (32–128 KB), memorizzando una sola copia di ciascun chunk univoco nel `System Volume Information\Dedup\ChunkStore` e sostituendo i duplicati con reparse point.
- **Profili di utilizzo:** *General Purpose File Server* (default: file più vecchi di 3 giorni), *Virtual Desktop Infrastructure (VDI)* (deduplica file VHDX aperti in esecuzione!), *Virtualized Backup Server*.
- **Limitazioni d'esame:** **Non supportata** su volumi di sistema/boot (`C:\`), su volumi FAT/FAT32 o su file crittografati con EFS.

### 4.3 DFS Namespaces (DFS-N) e DFS Replication (DFS-R)

- **DFS Namespaces (DFS-N):** Astrarre i percorsi UNC fisici (`\\FS01\Dati`, `\\FS02\Dati`) dietro un unico namespace logico.
  - **Domain-based Namespace** (`\\contoso.com\Dati`): Metadati in AD DS, supporta **più Namespace Server** per alta disponibilità e **Access-Based Enumeration (ABE)** (gli utenti vedono solo le cartelle su cui hanno almeno permesso Read).
  - **Standalone Namespace** (`\\FS01\Dati`): Metadati nel registro locale del singolo server (HA solo tramite Failover Cluster).
- **DFS Replication (DFS-R):** Motore di replica multi-master basato su **RDC (Remote Differential Compression)** che trasferisce solo i blocchi modificati dei file.
  - *Limite noto:* Non adatto a file aperti contemporaneamente da più sedi (es. database Access, file PST) perché non implementa distributed file locking (vince l'ultima scrittura, spostando il file in conflitto nella cartella `ConflictAndDeleted`).

### 4.4 Azure File Sync

**Azure File Sync** trasforma i Windows File Server on-premises in una **cache locale ad alte prestazioni** di una **Azure File Share** (SMB 3.0 nel cloud), centralizzando i dati su Azure Storage e mantenendo la compatibilità con protocolli locali (SMB, NFS, FTPS) e ACL NTFS.

```mermaid
flowchart TB
    subgraph Azure["Azure Storage & File Sync"]
        AFS["Azure File Share (Cloud Endpoint)"]
        SSS["Storage Sync Service"]
        SG["Sync Group"]
        SSS --> SG
        SG --- AFS
    end
    subgraph Branch1["Sede Milano (Server Endpoint 1)"]
        FS1["FS-MIL01 (D:\Shares - Cloud Tiering ON: 20% Free)"]
    end
    subgraph Branch2["Sede Roma (Server Endpoint 2)"]
        FS2["FS-ROM01 (E:\Shares - Cloud Tiering OFF)"]
    end
    AFS <-->|"HTTPS 443 (Sync Continua)"| FS1
    AFS <-->|"HTTPS 443 (Sync Continua)"| FS2
```

#### Concetti Architetturali Chiave (Testati Frequentemente su AZ-800)
1. **Storage Sync Service:** Risorsa top-level in Azure; ogni Windows Server può essere registrato in **un solo** Storage Sync Service alla volta.
2. **Sync Group:** Definisce una topologia di sincronizzazione. Contiene esattamente **1 Cloud Endpoint** (una Azure File Share) e **1 o più Server Endpoints** (percorso su un volume NTFS di un Windows Server registrato, es. `D:\Shares` — mai il volume di sistema `C:\` per il Cloud Tiering).
3. **Cloud Tiering:** Funzionalità opzionale configurabile **per singolo Server Endpoint**. Trasforma automaticamente i file acceduti meno frequentemente in **reparse point (stub)** locali, liberando spazio su disco pur mantenendo i file visibili in Esplora Risorse (vengono scaricati on-demand al primo accesso).
   - **Volume Free Space Policy:** Es. `20%` -> garantisce sempre almeno il 20% di spazio libero sul volume (se più Server Endpoint condividono lo stesso volume, vince la percentuale più alta).
   - **Date Policy:** Mantiene in locale solo i file acceduti/modificati negli ultimi $N$ giorni (es. 30 giorni).
4. **Integrazione con DFS-N e DFS-R:**
   - **DFS-N + Azure File Sync:** Perfettamente compatibili e **raccomandati** (utenti accedono via `\\contoso.com\Shares`).
   - **DFS-R + Azure File Sync:** **NON** vanno usati contemporaneamente sulla stessa cartella (conflitti di replica). Azure File Sync sostituisce DFS-R; prima di abilitare Azure File Sync occorre dismettere DFS-R.
5. **Cloud Change Detection:** Le modifiche eseguite **direttamente** sulla Azure File Share (via portale o SMB cloud) non vengono notificate istantaneamente ai Server Endpoint, ma rilevate da un job di enumerazione ogni **24 ore** (forzabile via PowerShell con `Invoke-AzStorageSyncChangeDetection`). Al contrario, le modifiche su un Server Endpoint vengono sincronizzate quasi istantaneamente verso il cloud e gli altri server.

---

## 5. Trappole d'Esame AZ-800 (Capitolo 02)

1. **LBFO NIC Teaming su Hyper-V in Windows Server 2022:** Se una domanda chiede come configurare il teaming di due NIC fisiche per un Virtual Switch Hyper-V su Windows Server 2022, la risposta è **Switch Embedded Teaming (SET)** (`New-VMSwitch -EnableEmbeddedTeaming $true`), **MAI** LBFO.
2. **Nested Virtualization su VM Hyper-V:** Se le VM annidate ottengono un IP ma non riescono a comunicare con l'esterno, manca **`-MacAddressSpoofing On`** sulla vNIC della VM host (oppure Dynamic Memory è ancora attivo).
3. **Container Windows su host con versione diversa:** Se un host Windows Server 2022 deve eseguire un'immagine container Windows Server 2019 senza errori di incompatibilità del kernel, bisogna usare **`--isolation=hyperv`**.
4. **DHCP Failover su IPv6:** DHCP Failover in Windows Server supporta **solo IPv4**. Per l'alta disponibilità DHCPv6 occorre usare Failover Clustering o Split Scope.
5. **Azure File Sync — Limiti di Registrazione:** Un Windows Server può essere registrato in **un solo** Storage Sync Service; un Sync Group può avere **un solo** Cloud Endpoint (Azure File Share); il **Cloud Tiering** non è supportato sul volume di sistema (`C:\`).
6. **Azure File Sync — Modifiche dirette sul Cloud:** Se un file caricato direttamente nella Azure File Share dal portale Azure non appare subito sul file server locale, è comportamento normale (rilevazione ogni 24 ore); per forzare la sync immediata usare `Invoke-AzStorageSyncChangeDetection`.
7. **Azure Extended Network vs S2S VPN:** Se lo scenario richiede di migrare VM in Azure **mantenendo gli stessi indirizzi IP della subnet on-premises** senza cambiare configurazione IP delle app, la risposta è **Azure Extended Network** (via Windows Admin Center), non una semplice S2S VPN (che richiede subnet IP distinte e non sovrapposte).

---

## 6. Riferimento Rapido CLI Avanzato (DHCP Failover, S2D, Data Deduplication)

```powershell
# 1. Configurazione DHCP Failover Load Balance (50/50, MCLT 1 ora) su IPv4
Add-DhcpServerv4Failover -ComputerName "DHCP01.contoso.com" -Name "FO-Milan-LB" `
    -PartnerServer "DHCP02.contoso.com" -ScopeId 10.10.10.0 `
    -LoadBalancePercent 50 -MaxClientLeadTime 01:00:00 -SharedSecret "Str0ngDHCPKey!"

# 2. Abilitazione Storage Spaces Direct (S2D) su Failover Cluster e creazione volume ReFS CSV
Enable-ClusterStorageSpacesDirect -CimSession "CLU-S2D01" -Confirm:$false
New-Volume -FriendlyName "Vol-VM-Prod" -FileSystem CSVFS_ReFS `
    -StoragePoolFriendlyName "S2D*" -Size 2TB -ResiliencySettingName Mirror

# 3. Abilitazione Data Deduplication su volume dati D:\ (profilo General Purpose / HyperV)
Install-WindowsFeature -Name FS-Data-Deduplication
Enable-DedupVolume -Volume "D:" -UsageType Default
Set-DedupVolume -Volume "D:" -MinimumFileAgeDays 3
Start-DedupJob -Volume "D:" -Type Optimization
Get-DedupStatus | Format-Table Volume, SavedSpace, SavingsRate -AutoSize
```

> **Approfondimento:** Per matrici decisionali S2D vs Storage Replica vs Azure File Sync ed edge-case Cloud Tiering + Dedup consulta il [Deep Dive Tecnico Avanzato](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
