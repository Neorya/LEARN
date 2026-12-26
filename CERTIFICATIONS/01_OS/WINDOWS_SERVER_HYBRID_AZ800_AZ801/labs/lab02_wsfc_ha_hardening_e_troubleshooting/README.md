# Lab 02 — Failover Clustering (WSFC) con Cloud Witness, Hardening JEA/IPsec e Troubleshooting AD/Cluster

> **Modalità:** *Learn by Doing* — Nessuno script pre-confezionato. Tutti i comandi PowerShell e CLI vanno digitati ed eseguiti manualmente passo dopo passo in un ambiente di laboratorio.
> **Copertura d'Esame:** AZ-801 (Domini 1, 2 e 5).

---

## Topologia di Laboratorio

| Server | Ruolo | Indirizzo IP (Produzione / Heartbeat) | OS |
| :--- | :--- | :--- | :--- |
| **`DC01`** | Domain Controller + iSCSI Target Server (per dischi condivisi di lab) | `10.10.1.10/24` | Windows Server 2022 |
| **`NODE01`** | Nodo 1 del Failover Cluster `CLU-LAB01` + Endpoint JEA + IPsec | `10.10.1.41/24` / `192.168.99.41/24` | Windows Server 2022 |
| **`NODE02`** | Nodo 2 del Failover Cluster `CLU-LAB01` | `10.10.1.42/24` / `192.168.99.42/24` | Windows Server 2022 |

*Prerequisiti:*
- Un disco condiviso (es. LUN iSCSI da 20 GB esposto da `DC01` o disco VHD Set condiviso in Hyper-V) visibile su entrambi `NODE01` e `NODE02`, inizializzato GPT e formattato NTFS.
- Un **Azure Storage Account** (es. `stwitnesslab01`) con chiave di accesso per configurare il **Cloud Witness**.

---

## Fase 1 — Validazione e Creazione del Failover Cluster (WSFC) con Cloud Witness e CSV

### Passo 1.1: Installare la feature Failover Clustering su entrambi i nodi
Esegui su **`NODE01`** e **`NODE02`**:

```powershell
Install-WindowsFeature -Name Failover-Clustering -IncludeManagementTools
```

### Passo 1.2: Validare i nodi e creare il cluster da `NODE01`
```powershell
# 1. Validazione completa obbligatoria (genera report HTML in C:\Windows\Cluster\Reports\)
Test-Cluster -Node "NODE01", "NODE02" -Include "Inventory","Network","System Configuration","Storage"

# 2. Creazione del Failover Cluster CLU-LAB01 con IP statico
New-Cluster -Name "CLU-LAB01" -Node "NODE01", "NODE02" -StaticAddress "10.10.1.50"

# 3. Configurazione di Azure Cloud Witness (raccomandato per cluster a 2 nodi)
Set-ClusterQuorum -Cluster "CLU-LAB01" `
    -CloudWitness `
    -AccountName "stwitnesslab01" `
    -AccessKey "<INSERIRE_STORAGE_ACCOUNT_KEY>"

# 4. Verifica configurazione Quorum e Dynamic Witness
Get-ClusterQuorum -Cluster "CLU-LAB01"
(Get-Cluster -Name "CLU-LAB01") | Select-Object Name, DynamicQuorum, WitnessDynamicWeight
```

**Output atteso:**
```text
Cluster   QuorumResource
-------   --------------
CLU-LAB01 Cloud Witness

Name      DynamicQuorum WitnessDynamicWeight
----      ------------- --------------------
CLU-LAB01             1                    1
```

### Passo 1.3: Aggiungere il disco condiviso come Cluster Shared Volume (CSV)
```powershell
# Verifica dei dischi disponibili nel cluster
Get-ClusterResource | Where-Object {$_.ResourceType -eq "Physical Disk"}

# Promozione del disco condiviso (es. "Cluster Disk 1") a Cluster Shared Volume
Add-ClusterSharedVolume -Name "Cluster Disk 1"

# Verifica mount point CSV (C:\ClusterStorage\Volume1) e Coordinator Node
Get-ClusterSharedVolume | Select-Object Name, State, OwnerNode
```

**Output atteso:** `Cluster Disk 1` in stato `Online`, accessibile simultaneamente in lettura/scrittura da entrambi i nodi sotto `C:\ClusterStorage\Volume1`.

---

## Fase 2 — Hardening: Just Enough Administration (JEA) su `NODE01`

Obiettivo: Consentire al gruppo AD `CONTOSO\Cluster_Operators` di eseguire **solo** `Get-ClusterNode`, `Get-ClusterResource` e `Restart-Service` (limitato al servizio `Spooler` per test) su `NODE01`, senza concedere privilegi `Local Administrator` e trascrivendo ogni sessione.

### Passo 2.1: Creare il modulo, il Role Capability File (`.psrc`) e il Session Configuration File (`.pssc`)
Esegui su **`NODE01`**:

```powershell
# 1. Creazione struttura modulo PowerShell per JEA
$modulePath = "C:\Program Files\WindowsPowerShell\Modules\ClusterJEA"
New-Item -Path "$modulePath\RoleCapabilities" -ItemType Directory -Force
New-ModuleManifest -Path "$modulePath\ClusterJEA.psd1" -RootModule "ClusterJEA.psm1"
New-Item -Path "$modulePath\ClusterJEA.psm1" -ItemType File -Force

# 2. Creazione Role Capability File (.psrc) -> COSA può fare l'operatore
New-PSRoleCapabilityFile -Path "$modulePath\RoleCapabilities\ClusterOps.psrc" `
    -ModulesToImport "FailoverClusters" `
    -VisibleCmdlets 'Get-ClusterNode', 'Get-ClusterResource', @{
        Name = 'Restart-Service'
        Parameters = @{ Name = 'Name'; ValidateSet = 'Spooler' }
    }

# 3. Creazione Session Configuration File (.pssc) -> CHI può connettersi
New-Item -Path "C:\JEA\Transcripts" -ItemType Directory -Force
New-PSSessionConfigurationFile -Path "C:\JEA\ClusterJEA.pssc" `
    -SessionType RestrictedRemoteServer `
    -RunAsVirtualAccount `
    -TranscriptDirectory "C:\JEA\Transcripts" `
    -RoleDefinitions @{ 'CONTOSO\Cluster_Operators' = @{ RoleCapabilities = 'ClusterOps' } }

# 4. Registrazione dell'endpoint JEA (riavvia automaticamente WinRM)
Register-PSSessionConfiguration -Name "ClusterOpsEndpoint" -Path "C:\JEA\ClusterJEA.pssc" -Force
```

### Passo 2.2: Testare l'endpoint JEA da un'altra macchina (`NODE02`) come utente non-admin membro di `Cluster_Operators`
```powershell
$cred = Get-Credential "CONTOSO\operatore1"
$session = New-PSSession -ComputerName "NODE01.contoso.local" -ConfigurationName "ClusterOpsEndpoint" -Credential $cred

# Verificare quali comandi sono visibili (devono apparire solo i 3 consentiti + 7 utility base JEA)
Invoke-Command -Session $session -ScriptBlock { Get-Command }

# Test permesso: riavvio Spooler (deve avere successo grazie al Virtual Account!)
Invoke-Command -Session $session -ScriptBlock { Restart-Service -Name Spooler }

# Test negato: tentativo di riavviare un servizio non autorizzato (deve fallire!)
Invoke-Command -Session $session -ScriptBlock { Restart-Service -Name WinRM }

Remove-PSSession $session
```

**Output atteso:** `Restart-Service -Name Spooler` riesce; `Restart-Service -Name WinRM` restituisce `Cannot validate argument on parameter 'Name'`. In `C:\JEA\Transcripts` su `NODE01` appare il file di log completo della sessione.

---

## Fase 3 — Hardening di Rete: Windows Defender Firewall con IPsec Connection Security Rule

Obiettivo: Richiedere autenticazione Kerberos reciproca (IPsec) per tutte le connessioni in ingresso verso `NODE01` provenienti dalla subnet del cluster `10.10.1.0/24` (Server Isolation).

Esegui su **`NODE01`** (e in modalità *Request/Request* su `NODE02` per stabilire la Security Association IPsec):

```powershell
# 1. Creazione Authentication Set basato su autenticazione computer Kerberos V5
$authProposal = New-NetIPsecAuthProposal -Machine -Kerberos
$phase1Auth = New-NetIPsecPhase1AuthSet -DisplayName "AD-Kerberos-Machine" -Proposal $authProposal

# 2. Creazione Connection Security Rule su NODE01 (Require Inbound, Request Outbound)
New-NetIPsecRule -DisplayName "Isolate-NODE01-SMB-IPsec" `
    -InboundSecurity Require `
    -OutboundSecurity Request `
    -Protocol TCP -LocalPort 445 `
    -RemoteAddress "10.10.1.0/24" `
    -Phase1AuthSet $phase1Auth.InstanceID

# 3. Verifica delle regole IPsec attive e delle Security Associations (Main Mode / Quick Mode)
Get-NetIPsecRule -DisplayName "Isolate-NODE01-SMB-IPsec" | Select-Object DisplayName, InboundSecurity, OutboundSecurity, Enabled
Get-NetIPsecMainModeSA
```

**Output atteso:** Dopo aver eseguito una connessione SMB da `NODE02` verso `\\NODE01\C$` (con regola IPsec Request su `NODE02`), `Get-NetIPsecMainModeSA` mostra una Security Association attiva negoziata via Kerberos tra `10.10.1.41` e `10.10.1.42`, mentre un host non-domain nella stessa subnet viene bloccato.

---

## Fase 4 — Troubleshooting Completo AD Replication (`repadmin`/`dcdiag`) e Cluster Logs

### Passo 4.1: Diagnostica completa Active Directory su `DC01`
```powershell
# 1. Riepilogo errori di replica sull'intera foresta
repadmin /replsummary

# 2. Dettaglio partner di replica e ultimo tentativo per partizione
repadmin /showrepl * /errorsonly

# 3. Forzare sincronizzazione immediata di tutte le partizioni
repadmin /syncall /AdeP

# 4. Diagnostica completa Domain Controller + test specifico DNS e SYSVOL
dcdiag /v /c /e /s:DC01.contoso.local
dcdiag /test:DNS /test:Advertising /test:SysVolCheck

# 5. Verifica stato migrazione SYSVOL DFSR (deve essere "Eliminated" per WS 2022)
dfsrmig /getglobalstate
```

**Output atteso:** `0` errori in `repadmin /replsummary`; tutti i test critici di `dcdiag` (`Advertising`, `Replications`, `SysVolCheck`, `DNS`) riportano `passed test`.

### Passo 4.2: Raccolta e analisi dei Cluster Logs su `NODE01`
```powershell
# 1. Generazione Cluster.log consolidato degli ultimi 30 minuti in orario locale
New-Item -Path "C:\Temp\ClusterLogs" -ItemType Directory -Force
Get-ClusterLog -Cluster "CLU-LAB01" -Destination "C:\Temp\ClusterLogs" -TimeSpan 30 -UseLocalTime

# 2. Ricerca rapida di errori o eventi critici nei log generati
Select-String -Path "C:\Temp\ClusterLogs\*.log" -Pattern " ERR | WARN " | Select-Object -First 20

# 3. Verifica salute generale di nodi, reti e risorse cluster
Get-ClusterNode | Format-Table Name, State, NodeWeight, DynamicWeight -AutoSize
Get-ClusterNetwork | Format-Table Name, State, Role, Address -AutoSize
Get-ClusterResource | Format-Table Name, State, OwnerGroup, ResourceType -AutoSize
```

**Output atteso:** Vengono creati i file `NODE01_cluster.log` e `NODE02_cluster.log` in `C:\Temp\ClusterLogs`, e tutti i nodi, reti e risorse risultano in stato `Up`/`Online`.
