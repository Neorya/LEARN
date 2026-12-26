# Deep Dive Tecnico Avanzato e Scenari d'Esame — AZ-800 & AZ-801

Questo documento integra i Capitoli 01–05 con **internals di protocollo**, **diagrammi architetturali ASCII**, **sintassi CLI/PowerShell/JSON/XML esatte**, **matrici decisionali complete**, **edge-case ad alta difficoltà** e **playbook operativi di troubleshooting** mirati ai case study e alle domande *Performance-Based / Active Screen* degli esami **AZ-800** e **AZ-801**.

---

## 1. Internals di Protocollo e Architetture (Diagrammi ASCII)

### 1.1 Active Directory: DC Locator, Replica Multi-Master (USN/UTDV) e Kerberos S4U

#### Flusso DC Locator (Come un client trova il Domain Controller ottimale)
```text
Client (10.20.5.42)
  │
  ├─ 1. DNS SRV Query: _ldap._tcp.dc._msdcs.contoso.com (o _sites.<CachedSite>)
  │     └──> DNS Server restituisce lista DC (Priority/Weight) -> es. DC01, DC02
  │
  ├─ 2. CLDAP Ping (UDP 389, filtro Netlogon) verso DC01
  │     └──> DC01 confronta IP client (10.20.5.42) con CN=Subnets,CN=Sites,CN=Configuration
  │          Risposta CLDAP: ClientSiteName = "Site-Milan", DcSiteName = "Site-Rome"
  │
  ├─ 3. Se ClientSiteName != DcSiteName:
  │     └──> Client esegue nuova DNS SRV Query:
  │          _ldap._tcp.Site-Milan._sites.dc._msdcs.contoso.com
  │          └──> Contatta MIL-DC01 (CLDAP Ping -> Match! Cache Site in Registry)
  │
  └─ 4. Autenticazione Kerberos (TCP/UDP 88) + LDAP Bind (TCP 389 / 636)
```
> **Dettaglio d'esame:** Se una subnet IP aziendale **non** è definita in *AD Sites and Services*, i client finiscono nel sito casuale del primo DC che risponde (generando traffico WAN e logon lenti). Verificare sempre il log `%SystemRoot%\debug\netlogon.log` per eventi `NO_CLIENT_SITE`.

#### Internals della Replica AD DS: USN, InvocationID, HWMV e UTDV
Ogni Domain Controller mantiene un contatore locale monotono a 64 bit chiamato **USN (Update Sequence Number)** (`uSNChanged` su ogni oggetto modificato). Gli USN **non sono sincronizzati tra DC diversi**; per tracciare cosa è già stato replicato senza loop, AD DS usa tre metadati chiave:
- **`invocationId`:** GUID univoco dell'istanza del database `ntds.dit` di un DC. Cambia ogni volta che il DC viene ripristinato da un backup System State (o tramite **VM-GenerationID** su Hyper-V) per prevenire **USN Rollback**.
- **High-Watermark Vector (HWMV):** Tabella per-partner (`repadmin /showrepl`) che registra l'ultimo USN ricevuto direttamente dal partner diretto.
- **Up-to-Dateness Vector (UTDV):** Tabella per-partizione (`repadmin /showutdvec`) che registra l'USN più alto conosciuto per **ogni DC della foresta** (anche transitivo), impedendo la propagazione ridondante in topologie ad anello.
- **Tombstone Lifetime (TSL) vs AD Recycle Bin:**
  - Default TSL (foreste create su WS 2003 SP1+): **180 giorni**. Un DC offline per > TSL non può più replicare (**Error 8614**) per evitare la reintroduzione di *lingering objects*.
  - Con **AD Recycle Bin** abilitato (`Enable-ADOptionalFeature`), un oggetto eliminato passa prima in stato **Deleted** (`msDS-DeletedObjectLifetime`, default 180 giorni — ripristinabile con tutti gli attributi e appartenenze ai gruppi tramite `Restore-ADObject`), poi in stato **Recycled** (tombstone, attributi rimossi) per altri `tombstoneLifetime` giorni prima della garbage collection definitiva.

#### Kerberos Delegation: KCD (`S4U2Self`/`S4U2Proxy`) vs RBCD
```text
[1] Constrained Delegation (KCD) — Configurata sul FRONT-END (WEB01$)
    Attributo AD su WEB01$: msDS-AllowedToDelegateTo = MSSQLSvc/SQL01.contoso.com:1433
    Richiede: Domain Admin (SeEnableDelegationPrivilege) | Ambito: Stesso Dominio

    Utente ──(TGS per HTTP/WEB01)──> WEB01$
                                       │ (S4U2Proxy: presenta TGS utente + proprio TGT)
                                       ▼
                                     KDC (DC) ── verifica WEB01$.msDS-AllowedToDelegateTo
                                       │ (rilascia TGS per MSSQLSvc/SQL01 a nome Utente)
                                       ▼
                                     WEB01$ ──(TGS Utente)──> SQL01$

[2] Resource-Based Constrained Delegation (RBCD) — Configurata sul BACK-END (SQL01$)
    Attributo AD su SQL01$: msDS-AllowedToActOnBehalfOfOtherIdentity = SID(WEB01$)
    Richiede: Owner dell'oggetto SQL01$ (NO Domain Admin!) | Ambito: Cross-Domain / Cross-Forest
```

---

### 1.2 Hybrid Identity Internals: PHS, Seamless SSO e Entra Connect Cloud Sync

```text
Password Hash Sync (PHS) — Catena Crittografica (la password in chiaro NON lascia mai AD)
┌───────────────────────────┐
│ AD DS (ntds.dit)          │  unicodePwd = MD4(UTF16-LE(password))  [NT Hash]
└─────────────┬─────────────┘
              │ DC Replication API (MS-DRSR: GetNCChanges) ogni 2 minuti
              ▼
┌───────────────────────────┐
│ Entra Connect Sync Server │  Converte NT Hash -> esadecimale -> aggiunge Salt random (10 byte)
│                           │  Applica PBKDF2-HMAC-SHA256 (1.000 iterazioni) -> Hash-of-Hash
└─────────────┬─────────────┘
              │ HTTPS TLS 1.2 (TCP 443)
              ▼
┌───────────────────────────┐
│ Microsoft Entra ID        │  Memorizza (Salt + PBKDF2-SHA256(NT Hash))
└───────────────────────────┘
```
- **Cicli di sincronizzazione Microsoft Entra Connect Sync:**
  - **Object Delta Sync:** ogni **30 minuti** (`Get-ADSyncScheduler`, forzabile con `Start-ADSyncSyncCycle -PolicyType Delta`).
  - **Password Hash Sync:** ogni **2 minuti** (indipendente dal ciclo oggetti di 30 minuti!).
  - **Staging Mode:** Il server esegue Import e Synchronization ma **sopprime l'Export** verso Entra ID e AD DS; permette failover manuale rapido (`Set-ADSyncScheduler -SyncCycleEnabled $true` dopo disabilitazione Staging Mode dal wizard).
- **Seamless Single Sign-On (Seamless SSO):** Crea un account computer in AD DS chiamato **`AZUREADSSOACC$`** la cui chiave di decrittazione Kerberos è condivisa con Microsoft Entra ID. I browser intranet (tramite GPO *Site to Zone Assignment List*: `https://autologon.microsoftazuread-sso.com` in zona *Intranet Locale = 1*) inviano automaticamente un ticket Kerberos a Entra ID senza prompt password. **Best practice sicurezza:** Ruotare la chiave Kerberos di `AZUREADSSOACC$` ogni 30 giorni tramite `Update-AzureADSSOForest`.

---

### 1.3 WSFC Heartbeat, Quorum Dynamic Weight e Storage Replica Write Path

#### Soglie Heartbeat WSFC (Default Windows Server 2016/2019/2022)
| Parametro Cluster | Default Same-Subnet | Default Cross-Subnet (Stretch Cluster) | Significato Operativo |
| :--- | :---: | :---: | :--- |
| **`SameSubnetDelay` / `CrossSubnetDelay`** | `1000 ms` (1 sec) | `1000 ms` (1 sec) | Intervallo tra pacchetti heartbeat UDP 3343 |
| **`SameSubnetThreshold` / `CrossSubnetThreshold`** | `10` heartbeat | `20` heartbeat | Heartbeat mancati prima di dichiarare il nodo `Down` |
| **Tempo totale prima di eviction** | **10 secondi** | **20 secondi** | Su VM Azure / Stretch Cluster spesso alzato a 20–40s per tollerare micro-jitter |

> **Comandi di tuning:** `(Get-Cluster).CrossSubnetThreshold = 20` e `(Get-Cluster).SameSubnetThreshold = 10` (su Azure VMWSFC Microsoft raccomanda `SameSubnetThreshold = 20` o `40` per tollerare host freeze durante manutenzione Azure).

#### Storage Replica: Percorso di Scrittura Sincrona vs Asincrona
```text
[MODO SINCRONO — RPO = 0 | RTT <= 5 ms | Stretch Cluster Automatic Failover]
App ──1. Write──> Volume Dati (Sito A) ──2. Log──> Log Volume A
                                                        │
                                              3. SMB 3.0 (TCP 445)
                                                        ▼
App <─6. ACK─── Volume Dati (Sito A) <──5. ACK─── Log Volume B (Sito B)
                                                        │
                                              4. Flush su Volume Dati B (background)

[MODO ASINCRONO — RPO > 0 | Qualsiasi RTT WAN | Failover Manuale]
App ──1. Write──> Volume Dati (Sito A) ──2. Log──> Log Volume A
App <─3. ACK immediato!                                 │ (Replica differita)
                                                        ▼
                                                   Log Volume B ──> Volume Dati B
```

#### CSV: Modalità di Accesso I/O
1. **Direct I/O (Ottimale):** Ogni nodo scrive/legge direttamente sui blocchi del LUN condiviso (SAN/iSCSI/FC/SMB3); solo i metadati NTFS/ReFS passano dal *Coordinator Node*.
2. **File System Redirected Mode:** Attivo temporaneamente durante backup VSS, chkdsk o operazioni su file system (es. Data Deduplication / BitLocker su ReFS in certe configurazioni). Tutto l'I/O passa attraverso il Coordinator Node via rete cluster.
3. **Block-Level Redirected Access (Degradato):** Un nodo ha perso la connettività diretta SAN/storage; l'I/O viene incapsulato via SMB 3.0 sulla rete cluster verso il Coordinator Node (verifica con `Get-ClusterSharedVolumeState`).

---

### 1.4 Azure Arc (`azcmagent`) & Azure Monitor Agent (AMA) Pipeline

```text
Windows Server On-Premises (Azure Arc-enabled)
├── himds (Hybrid Instance Metadata Service) -> HTTP localhost:40342 (Managed Identity Token)
├── gc_service (Guest Configuration)         -> Azure Policy Audit / Remediation OS
└── extension_service                        -> Gestisce AzureMonitorWindowsAgent (AMA)
                                                │
                                                ▼
                                     Data Collection Rule (DCR)
                                     ├── DataSources: WindowsEventLogs (XPath!) + PerfCounters
                                     ├── TransformKql (opzionale: filtra/arricchisce in ingestione)
                                     └── Destinations: Log Analytics Workspace (HTTPS 443)
```

---

## 2. Sintassi CLI Esatta e File di Configurazione Completi

### 2.1 Data Collection Rule (DCR) JSON con Filtro XPath per AZ-801

Per raccogliere **solo** eventi critici di sicurezza (`4625`, `4740`, `4720`, `4688`) e contatori CPU/RAM su server Azure Arc minimizzando i costi Log Analytics:

```json
{
  "location": "westeurope",
  "properties": {
    "description": "DCR-AZ801-SecurityAndPerf-Hybrid",
    "dataSources": {
      "windowsEventLogs": [
        {
          "name": "secEventsCritical",
          "streams": ["Microsoft-SecurityEvent"],
          "xPathQueries": [
            "Security!*[System[(EventID=4625 or EventID=4740 or EventID=4720 or EventID=4688)]]"
          ]
        },
        {
          "name": "clusterAndDfsrErrors",
          "streams": ["Microsoft-Event"],
          "xPathQueries": [
            "Microsoft-Windows-FailoverClustering/Operational!*[System[(Level=1 or Level=2)]]",
            "DFS Replication!*[System[(Level=1 or Level=2)]]"
          ]
        }
      ],
      "performanceCounters": [
        {
          "name": "perfCoreMetrics",
          "streams": ["Microsoft-Perf"],
          "samplingFrequencyInSeconds": 60,
          "counterSpecifiers": [
            "\\Processor(_Total)\\% Processor Time",
            "\\Memory\\Available MBytes",
            "\\LogicalDisk(*)\\% Free Space",
            "\\LogicalDisk(*)\\Avg. Disk sec/Read"
          ]
        }
      ]
    },
    "destinations": {
      "logAnalytics": [
        {
          "workspaceResourceId": "/subscriptions/<SUB_ID>/resourceGroups/RG-Monitor/providers/Microsoft.OperationalInsights/workspaces/LAW-Hybrid-Prod",
          "name": "law-dest-01"
        }
      ]
    },
    "dataFlows": [
      {
        "streams": ["Microsoft-SecurityEvent", "Microsoft-Event", "Microsoft-Perf"],
        "destinations": ["law-dest-01"]
      }
    ]
  }
}
```

**Deployment e associazione tramite Azure CLI (`az`):**
```bash
# 1. Creazione della DCR dal file JSON
az monitor data-collection rule create \
  --name "DCR-AZ801-SecurityAndPerf" \
  --resource-group "RG-Monitor" \
  --location "westeurope" \
  --rule-file "/tmp/dcr_az801.json"

# 2. Associazione della DCR a un server Windows Azure Arc-enabled
az monitor data-collection rule association create \
  --name "assoc-fs01-dcr" \
  --rule-id "/subscriptions/<SUB_ID>/resourceGroups/RG-Monitor/providers/Microsoft.Insights/dataCollectionRules/DCR-AZ801-SecurityAndPerf" \
  --resource "/subscriptions/<SUB_ID>/resourceGroups/RG-Hybrid/providers/Microsoft.HybridCompute/machines/FS01"
```

---

### 2.2 Windows LAPS Completo (Schema, Encryption AD DS, DSRM Backup)

```powershell
# 1. Estensione Schema AD (eseguire una sola volta come Schema Admin)
Import-Module LAPS
Update-LapsADSchema

# 2. Autorizzare i computer nella OU "OU=Servers,DC=contoso,DC=com" a salvare la propria password
Set-LapsADComputerSelfPermission -Identity "OU=Servers,DC=contoso,DC=com"

# 3. Delegare la lettura della password crittografata (e il reset) al gruppo AD "Tier1_Admins"
Set-LapsADReadPasswordPermission -Identity "OU=Servers,DC=contoso,DC=com" -AllowedPrincipals "CONTOSO\Tier1_Admins"
Set-LapsADResetPasswordPermission -Identity "OU=Servers,DC=contoso,DC=com" -AllowedPrincipals "CONTOSO\Tier1_Admins"

# 4. Autorizzare i Domain Controller al backup automatico della password DSRM (in OU Domain Controllers)
Set-LapsADComputerSelfPermission -Identity "OU=Domain Controllers,DC=contoso,DC=com"

# 5. Recupero password decifrata (richiede DFL >= 2016 per AD DS Password Encryption)
Get-LapsADPassword -Identity "FS01" -AsPlainText

# 6. Forza rotazione immediata della password LAPS su un server remoto
Invoke-LapsPolicyProcessing
```
> **Chiavi di Registro GPO Windows LAPS** (`HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\LAPS`):
> - `BackupDirectory` = `2` (Active Directory) oppure `1` (Microsoft Entra ID)
> - `ADPasswordEncryptionEnabled` = `1` (abilita crittografia DPAPI-NG su `msLAPS-EncryptedPassword`)
> - `ADBackupDSRMPassword` = `1` (solo su GPO collegata a `OU=Domain Controllers`)
> - `PasswordComplexity` = `4` (maiuscole + minuscole + numeri + simboli), `PasswordLength` = `16`, `PasswordAgeDays` = `30`

---

### 2.3 WDAC (Windows Defender Application Control) — Generazione, Merge e Deployment

```powershell
# 1. Creare una policy base da un server di riferimento ("Golden Image") basata su Publisher/FilePublisher
New-CIPolicy -Level FilePublisher -Fallback Hash -FilePath "C:\WDAC\BasePolicy.xml" -UserPEs

# 2. Abilitare Audit Mode (Option 3) durante il test iniziale e Unsigned System Integrity (rimuovere in prod!)
Set-RuleOption -FilePath "C:\WDAC\BasePolicy.xml" -Option 3   # Enabled:Audit Mode
Set-RuleOption -FilePath "C:\WDAC\BasePolicy.xml" -Option 0   # Enabled:UMCI (User Mode Code Integrity)

# 3. Generare policy supplementare dagli eventi di Audit (CodeIntegrity/Operational Event ID 3076)
New-CIPolicy -Audit -Level Publisher -Fallback Hash -FilePath "C:\WDAC\AuditAddons.xml" -UserPEs
Merge-CIPolicy -PolicyPaths "C:\WDAC\BasePolicy.xml","C:\WDAC\AuditAddons.xml" -OutputFilePath "C:\WDAC\MergedPolicy.xml"

# 4. Rimuovere Audit Mode (passare a Enforce) e convertire in binario .cip
Set-RuleOption -FilePath "C:\WDAC\MergedPolicy.xml" -Option 3 -Delete
ConvertFrom-CIPolicy -XmlFilePath "C:\WDAC\MergedPolicy.xml" -BinaryFilePath "C:\WDAC\{PolicyGUID}.cip"

# 5. Applicazione immediata su Windows Server 2022 (senza riavvio per policy multiple)
CiTool.exe --update-policy "C:\WDAC\{PolicyGUID}.cip"
CiTool.exe --list-policies
```

---

### 2.4 Storage Replica & Stretch Cluster — Sintassi Completa

```powershell
# 1. Test topologia, latenza RTT (<= 5 ms per sync) e throughput PRIMA del deployment
Test-SRTopology -SourceComputerName "NODE-A1" -SourceVolumeName "F:" -SourceLogVolumeName "L:" `
    -DestinationComputerName "NODE-B1" -DestinationVolumeName "F:" -DestinationLogVolumeName "L:" `
    -DurationInMinutes 5 -ResultPath "C:\Temp\SRReport"

# 2. Creazione partnership sincrona Server-to-Server o Cluster-to-Cluster
New-SRPartnership -SourceComputerName "NODE-A1" -SourceRGName "RG-SiteA" `
    -SourceVolumeName "F:" -SourceLogVolumeName "L:" `
    -DestinationComputerName "NODE-B1" -DestinationRGName "RG-SiteB" `
    -DestinationVolumeName "F:" -DestinationLogVolumeName "L:" `
    -ReplicationMode Synchronous -LogSizeInBytes 8GB

# 3. Verifica stato replica (InitialBlockCopy -> ContinuouslyReplicating)
Get-SRGroup -ComputerName "NODE-A1" | Select-Object Name, ReplicationStatus, ReplicationMode
Get-SRPartnership | Select-Object SourceComputerName, DestinationComputerName, ReplicationMode

# 4. Inversione controllata (Switchover / Planned Failover) della direzione di replica
Set-SRPartnership -NewSourceComputerName "NODE-B1" -SourceRGName "RG-SiteB" `
    -DestinationComputerName "NODE-A1" -DestinationRGName "RG-SiteA" -Confirm:$false
```

---

## 3. Matrici Decisionali Definitive ("Quando usare X vs Y")

### 3.1 Identità Ibrida e AD DS su Azure
| Requisito dello Scenario d'Esame | Soluzione Corretta | Perché scartare le alternative |
| :--- | :--- | :--- |
| Due foreste AD on-prem **isolate senza routing/trust** verso un solo tenant Entra ID | **Entra Connect Cloud Sync** | Entra Connect Sync classico richiede connettività diretta verso tutti i DC delle foreste. |
| **Device Writeback** o filtri attributi complessi su foresta >150.000 oggetti | **Entra Connect Sync** (con 2° server in *Staging Mode*) | Cloud Sync ha limiti su alcuni scenari Device Writeback / custom sync rules. |
| App legacy in Azure necessita **LDAP/Kerberos/NTLM** senza gestire OS/patching DC | **Microsoft Entra Domain Services** | AD DS su Azure VM richiede gestione OS, backup e patching; Entra ID nativo non parla LDAP/Kerberos. |
| App in Azure richiede **estensione Schema AD**, **Domain Admin** o **two-way trust** con on-prem | **AD DS su Azure VM (IaaS)** | Entra Domain Services blocca Schema Admin, Domain Admin e two-way forest trust. |
| Validazione password real-time contro AD (logon hours) senza esporre AD FS in DMZ | **Pass-Through Authentication (PTA)** (+ PHS backup) | PHS non applica logon hours; AD FS richiede farm complessa + WAP in DMZ. |

### 3.2 Storage, File Services e Migrazione Dati
| Requisito dello Scenario d'Esame | Soluzione Corretta | Perché scartare le alternative |
| :--- | :--- | :--- |
| Migrare File Server WS 2012 R2 -> WS 2022 **mantenendo stesso nome UNC e IP** | **Storage Migration Service (SMS)** con Cutover | Robocopy/Azure File Sync non trasferiscono identità AD e IP del vecchio server. |
| Trasformare File Server di sede in **cache locale** di una Azure File Share liberando disco | **Azure File Sync** con **Cloud Tiering** | DFS-R replica tutto in locale senza liberare spazio; SMS è una migrazione one-shot. |
| File Server HA per **VHDX Hyper-V** o **database SQL Server** (Active-Active) | **Scale-Out File Server (SOFS)** su CSV | General-Use File Server è Active-Passive e non ottimizzato per SMB Transparent Failover su VHDX. |
| File Server HA per **home folder utenti** con **FSRM Quotas / File Screening** | **File Server for General Use** (Active-Passive) | SOFS **non supporta** FSRM, DFS-R né Data Deduplication per workload generici. |
| Replica storage a livello di blocco con **RPO = 0** tra due siti a **3 ms RTT** | **Storage Replica (Sincrona)** in Stretch Cluster | DFS-R è a livello di file e asincrono; Hyper-V Replica ha RPO minimo 30s. |

### 3.3 Sicurezza, Hardening e Delega
| Requisito dello Scenario d'Esame | Soluzione Corretta | Perché scartare le alternative |
| :--- | :--- | :--- |
| Bloccare **driver kernel non firmati** e impedire bypass anche da **Local Administrator** | **WDAC (Windows Defender Application Control)** | AppLocker opera in user-mode ed è aggirabile da Local Admin. |
| Consentire `powershell.exe` a `Admins` ma bloccarlo al gruppo AD `HelpDesk` | **AppLocker** | WDAC si applica machine-wide e non supporta regole per utente/gruppo. |
| Delegare solo 2 cmdlet su un server senza concedere `Local Administrator` | **Just Enough Administration (JEA)** | GPO/RBAC standard concedono troppi privilegi; PAW non delega singoli cmdlet. |
| Kerberos delegation **cross-domain** senza privilegi `Domain Admin` | **Resource-Based Constrained Delegation (RBCD)** | KCD classica richiede `Domain Admin` e non funziona cross-domain. |
| **JIT VM Access** + **File Integrity Monitoring (FIM)** su VM Azure / Arc | **Defender for Servers Plan 2** | Plan 1 include solo Defender for Endpoint (EDR) e Vulnerability Management. |

### 3.4 Backup, Disaster Recovery e Monitoraggio
| Requisito dello Scenario d'Esame | Soluzione Corretta | Perché scartare le alternative |
| :--- | :--- | :--- |
| Backup application-aware di **SQL Server on-prem** o **BMR** con copia locale + Azure | **MABS (Microsoft Azure Backup Server)** | MARS Agent supporta solo file, cartelle e System State (NO SQL, NO VM, NO BMR). |
| Replica DR verso Azure di VM **Hyper-V** senza installare agenti nei guest | **ASR** con **ASR Provider** sugli host Hyper-V | Mobility Service è richiesto solo per VMware e server fisici. |
| Discovery/Assessment **Performance-based** di VM VMware/Hyper-V verso Azure | **Azure Migrate** (Appliance agentless) | ASR fa DR/failover, non esegue sizing assessment basato su performance storiche. |
| Raccogliere **solo Event ID 4625/4740** da server Azure Arc minimizzando costi | **Azure Monitor Agent (AMA)** + **DCR (XPath)** | MMA è deprecato e non filtra per singolo Event ID lato agente. |

---

## 4. Edge-Case e Trappole d'Esame Avanzate (AZ-800 & AZ-801)

1. **JEA `RunAsVirtualAccount` e accesso a risorse di rete remote (Double-Hop):**
   Un Virtual Account locale (`WinRM Virtual Users\...`) viene autenticato sulla rete usando l'**account computer** del server JEA (`SERVER01$`), **non** le credenziali dell'operatore. Se lo script dentro l'endpoint JEA deve interrogare AD DS o un altro server con un'identità di dominio dedicata, occorre configurare **`GroupManagedServiceAccount`** nel file `.pssc` (al posto di `RunAsVirtualAccount`)!
2. **Clonazione VM con Azure Arc (`azcmagent`) già installato:**
   Se si clona una VM Windows con `azcmagent` già connesso senza eseguire `azcmagent disconnect` prima del Sysprep, le macchine clonate condividono lo stesso **Resource ID** e **Managed Identity** sovrascrivendosi a vicenda in Azure.
3. **Windows LAPS su RODC:**
   Windows LAPS **non supporta** il backup della password DSRM sui Read-Only Domain Controller (RODC) perché l'RODC non può scrivere direttamente in `ntds.dit`.
4. **Rotazione della password `krbtgt` in caso di compromissione AD (Golden Ticket):**
   Per invalidare tutti i TGT esistenti occorre reimpostare la password dell'account `krbtgt` **due volte** (perché AD DS mantiene la password corrente `n` e la precedente `n-1`), attendendo almeno **10 ore** (durata massima di un TGT standard) e verificando la replica completa tra le due rotazioni.
5. **SID Filtering sui Forest Trust durante migrazione ADMT:**
   Di default i Forest Trust hanno **SID Filtering** abilitato (che rimuove i SID di altri domini dal token di sicurezza, rendendo inutile `sIDHistory`). Per far funzionare `sIDHistory` cross-forest durante una migrazione ADMT occorre abilitare temporaneamente `netdom trust <Dest> /domain:<Src> /enablesidhistory:yes`.
6. **Azure File Sync Cloud Tiering + Data Deduplication:**
   Sono compatibili sullo stesso volume NTFS **solo da Windows Server 2016/2019/2022 in poi**, ma il Cloud Tiering non è mai supportato su `C:\` né su volumi **ReFS**. Inoltre, se un file è tiered (stub), gli antivirus legacy che leggono l'intero file durante le scansioni possono causare un **recall storm** (download massivo dal cloud): verificare che l'AV rispetti l'attributo NTFS `FILE_ATTRIBUTE_OFFLINE` / `O` (`L` reparse point).
7. **Cluster a 2 nodi + Dynamic Quorum quando il Witness è offline:**
   Con 2 nodi (1+1) + Cloud Witness (1) = 3 voti. Se il Cloud Witness diventa irraggiungibile per blackout Internet, il cluster resta **online** (2 voti su 3). Se successivamente **1 nodo si spegne in modo ordinato** (*graceful shutdown*), Dynamic Quorum rimuove il voto del nodo spento e l'ultimo nodo sopravvive (1 su 1). Se invece il nodo **crasha improvvisamente** mentre il Witness è offline, il nodo superstite ha solo 1 voto su 3 e **si spegne** per prevenire Split-Brain!
8. **Azure Extended Network — Prerequisiti Hyper-V:**
   L'appliance on-premises di Azure Extended Network richiede un host **Hyper-V** con almeno due schede/vSwitch (o VLAN) e connettività IP esistente (S2S VPN o ExpressRoute) verso Azure per incapsulare il tunnel **VXLAN (UDP 4789)**; inoltre non supporta IP sovrapposti con risorse già esistenti nella stessa VNet Azure.
9. **DFS-R Dirty Shutdown (Event ID 2213) su SYSVOL:**
   Dopo un blackout improvviso di un DC, il database JET di DFS-R può entrare in stato *Dirty Shutdown* bloccando la replica delle GPO (`Event ID 2213`). Su Windows Server 2012 R2+ l'auto-recovery è attivo di default (`StopReplicationOnAutoRecovery = 0`), ma se disabilitato occorre eseguire il comando `wmic /namespace:\\root\microsoftdfs path dfsrVolumeConfig where volumeGuid="<GUID>" call ResumeReplication`.

---

## 5. Playbook Operativi di Troubleshooting Passo-Passo

### Playbook 1 — Active Directory Replication Failure & SYSVOL Non Sincronizzato
1. **Triage rapido della foresta:**
   ```powershell
   repadmin /replsummary
   repadmin /showrepl * /errorsonly
   ```
2. **Classificazione dell'errore:**
   - **Error 1722 (RPC Server Unavailable):** Verifica firewall (TCP 135 + porte dinamiche RPC 49152–65535), risoluzione DNS SRV (`dcdiag /test:DNS`) e servizio `NTDS` / `RpcSs`.
   - **Error 8453 (Replication access denied):** Permessi mancanti sulla partizione o oggetto computer DC non membro di `Enterprise Domain Controllers`.
   - **Error 8614 (Tombstone Lifetime exceeded) / Event ID 2095 (USN Rollback):** **Non** forzare la replica con `allow replication with divergent partner` se non in casi estremi. Procedura corretta: demote forzato (`Uninstall-ADDSDomainController -ForceRemoval`), **Metadata Cleanup**, ri-promozione pulita.
   - **Kerberos Skew (`KRB_AP_ERR_SKEW`):** Controlla drift orario > 5 min (`w32tm /monitor`, `w32tm /query /status`).
3. **Verifica SYSVOL / DFSR e sincronizzazione forzata:**
   ```powershell
   dfsrmig /getglobalstate
   dcdiag /test:SysVolCheck /test:Advertising /v
   repadmin /kcc
   repadmin /syncall /AdeP
   ```

### Playbook 2 — WSFC Quorum Loss (Disaster Recovery Force Quorum) & CSV Redirected
1. **Scenario:** Un Stretch Cluster (2 nodi Sito A + 2 nodi Sito B + Witness) ha perso il Sito A **e** il Witness contemporaneamente. I 2 nodi nel Sito B hanno solo 2 voti su 5 e il servizio `ClusSvc` non parte.
2. **Ripristino forzato del Quorum sul nodo sano del Sito B (`NODE-B1`):**
   ```powershell
   # Arresto preventivo del servizio cluster su NODE-B1 (se in stato starting/failed)
   Stop-Service -Name ClusSvc -Force

   # Avvio forzato del nodo ignorando la mancanza di maggioranza (Force Quorum)
   Start-ClusterNode -Name "NODE-B1" -FixQuorum

   # Impostazione temporanea a 0 dei voti dei nodi morti del Sito A per stabilizzare il quorum
   (Get-ClusterNode -Name "NODE-A1").NodeWeight = 0
   (Get-ClusterNode -Name "NODE-A2").NodeWeight = 0

   # Avvio normale del secondo nodo del Sito B
   Start-ClusterNode -Name "NODE-B2"
   ```
3. **Verifica CSV e raccolta log diagnostici:**
   ```powershell
   Get-ClusterSharedVolumeState | Format-Table Name, Node, StateInfo, FileSystemRedirectedIOReason
   Get-ClusterLog -Destination "C:\Temp\ClusterLogs" -TimeSpan 60 -UseLocalTime
   ```

### Playbook 3 — Azure VM Windows Non Avviabile (BSOD / BCD Corrotto / RDP Irraggiungibile)
1. **Ispezione senza downtime:** Nel portale Azure aprire **Boot Diagnostics -> Screenshot** (identifica BSOD, `0xc000000f` BCD mancante, o schermata di login bloccata).
2. **Accesso console di emergenza (Serial Console / SAC):**
   ```text
   SAC> cmd
   SAC> ch -si 1          # Entra nel canale CMD (richiede credenziali Local Admin)
   C:\> bcdedit /enum all
   C:\> netsh advfirewall show allprofiles
   ```
3. **Riparazione offline automatizzata del disco OS con Azure VM Repair CLI:**
   ```bash
   # 1. Crea una Repair VM temporanea e monta lo snapshot del disco OS guasto come disco dati
   az vm repair create -g RG-Prod -n VM-Broken --repair-username repairadmin --repair-password 'ComplexP@ss123!' --verbose

   # 2. Esegue uno script di riparazione integrato (es. win-fix-bcd o win-enable-nested-hyperv)
   az vm repair run -g RG-Prod -n VM-Broken --run-id win-fix-bcd --run-on-repair --verbose

   # 3. Scambia il disco OS riparato sulla VM originale e rimuove la Repair VM
   az vm repair restore -g RG-Prod -n VM-Broken --verbose
   ```

### Playbook 4 — Azure Arc (`azcmagent`) Disconnected & AMA DCR Silenziosa
1. **Controllo stato e connettività agente Azure Arc:**
   ```powershell
   azcmagent show                                    # Verifica Agent Status (Connected vs Disconnected/Expired)
   azcmagent check --location westeurope             # Verifica TLS 1.2 / Proxy verso *.his.arc.azure.com, login.microsoftonline.com
   Get-Service himds, GCArcService, ExtensionService
   ```
2. **Verifica Azure Monitor Agent (AMA) e DCR scaricata localmente:**
   - Controllare la presenza dei file JSON DCR applicati in:
     `C:\Resources\Directory\AMADataStore.<ComputerName>\mcs\configchunks\`
   - Verificare gli errori nell'Event Log: `Applications and Services Logs -> Microsoft -> AzureMonitorAgent -> Operational`.
   - Verificare in Log Analytics con KQL:
     ```kql
     Heartbeat | where Computer has "FS01" | summarize LastSeen = max(TimeGenerated), Category = any(Category) by Computer
     ```

### Playbook 5 — Kerberos Authentication Failure & Duplicate SPN
```powershell
# 1. Verificare il ticket Kerberos corrente e purgarlo se corrotto/obsoleto
klist
klist purge
klist -li 0x3e7 purge    # Purga i ticket dell'account COMPUTER (SYSTEM) — utile dopo aggiunta a gruppi AD/gMSA!

# 2. Cercare SPN duplicati nella foresta (causa classica di fallback NTLM o errori Kerberos su SQL/IIS)
setspn -X -F

# 3. Verificare gli SPN registrati per un servizio specifico
setspn -L CONTOSO\svc_sql

# 4. Riparare il canale sicuro del computer verso AD DS senza disjoin/rejoin
Test-ComputerSecureChannel -Repair -Credential (Get-Credential "CONTOSO\Administrator")
```
