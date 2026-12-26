# Lab 01 — AD DS, Ruoli FSMO, gMSA, GPO Loopback, DFS-N e Azure File Sync

> **Modalità:** *Learn by Doing* — Nessuno script pre-confezionato. Tutti i comandi PowerShell vanno digitati, compresi ed eseguiti manualmente passo dopo passo in un ambiente di laboratorio (Hyper-V locale o Azure VM).
> **Copertura d'Esame:** AZ-800 (Domini 1, 2 e 5).

---

## Topologia di Laboratorio

| Server | Ruolo | Indirizzo IP | OS |
| :--- | :--- | :--- | :--- |
| **`DC01`** | Domain Controller primario (foresta `contoso.local`) | `10.10.1.10/24` | Windows Server 2022 |
| **`DC02`** | Domain Controller secondario (target trasferimento FSMO) | `10.10.1.11/24` | Windows Server 2022 |
| **`FS01`** | File Server + DFS Namespace + Azure File Sync Endpoint (`D:\Shares`) | `10.10.1.20/24` | Windows Server 2022 |
| **`RDS01`** | Server membro per test GPO Loopback Processing & gMSA | `10.10.1.30/24` | Windows Server 2022 |

*Prerequisiti Azure (per la Fase 5):* Una sottoscrizione Azure attiva con un Resource Group (`RG-AZ800-Lab`), uno Storage Account con una Azure File Share (`fs-dati`) e un **Storage Sync Service** (`sss-az800-lab`).

---

## Fase 1 — Promozione di `DC02` e Verifica/Trasferimento dei Ruoli FSMO

### Passo 1.1: Installare il ruolo AD DS su `DC02` e promuoverlo a Domain Controller
Esegui i seguenti comandi in una console PowerShell elevata su **`DC02`** (già configurato con DNS primario `10.10.1.10`):

```powershell
# Installazione binari AD DS e strumenti di gestione
Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools

# Promozione di DC02 come Domain Controller aggiuntivo nel dominio contoso.local
Install-ADDSDomainController `
    -DomainName "contoso.local" `
    -Credential (Get-Credential "CONTOSO\Administrator") `
    -InstallDns:$true `
    -SiteName "Default-First-Site-Name" `
    -SafeModeAdministratorPassword (ConvertTo-SecureString "P@ssw0rdDSRM2024!" -AsPlainText -Force) `
    -Force
```

**Output atteso:** Il server completa i prerequisiti (`All prerequisite checks passed successfully`), replica le partizioni AD DS / SYSVOL da `DC01` e si riavvia automaticamente come Domain Controller.

### Passo 1.2: Verificare e trasferire i ruoli FSMO su `DC02`
Dopo il riavvio, accedi a **`DC02`** ed esegui:

```powershell
# Verifica detentori attuali dei 5 ruoli FSMO
netdom query fsmo

# Alternativa PowerShell dettagliata
Get-ADForest | Select-Object DomainNamingMaster, SchemaMaster
Get-ADDomain | Select-Object PDCEmulator, RIDMaster, InfrastructureMaster

# Trasferimento ordinato (Transfer) dei 3 ruoli di dominio su DC02
Move-ADDirectoryServerOperationMasterRole -Identity "DC02.contoso.local" `
    -OperationMasterRole PDCEmulator, RIDMaster, InfrastructureMaster -Confirm:$false

# Verifica del trasferimento avvenuto
Get-ADDomain | Select-Object PDCEmulator, RIDMaster, InfrastructureMaster
```

**Output atteso:**
```text
PDCEmulator          : DC02.contoso.local
RIDMaster            : DC02.contoso.local
InfrastructureMaster : DC02.contoso.local
```

---

## Fase 2 — Creazione della KDS Root Key e di un Group Managed Service Account (gMSA)

### Passo 2.1: Creare KDS Root Key e gMSA su `DC01`
```powershell
# 1. Creazione KDS Root Key (con -EffectiveTime retroattivo di 10 ore per uso immediato in lab)
Add-KdsRootKey -EffectiveTime ((Get-Date).AddHours(-10))

# 2. Creazione gruppo di sicurezza per i server autorizzati a leggere la password del gMSA
New-ADGroup -Name "GMSA_AppServers" -GroupScope Global -GroupCategory Security
Add-ADGroupMember -Identity "GMSA_AppServers" -Members "RDS01$", "FS01$"

# 3. Creazione del gMSA "svc_backup"
New-ADServiceAccount -Name "svc_backup" `
    -DNSHostName "svc_backup.contoso.local" `
    -PrincipalsAllowedToRetrieveManagedPassword "GMSA_AppServers" `
    -KerberosEncryptionType AES128, AES256
```

### Passo 2.2: Installare e verificare il gMSA su `RDS01`
Accedi a **`RDS01`** (dopo un riavvio o `klist -li 0x3e7 purge` per aggiornare il token Kerberos della macchina nel gruppo `GMSA_AppServers`):

```powershell
# Installazione modulo AD (se non presente)
Install-WindowsFeature RSAT-AD-PowerShell

# Installazione e test del gMSA
Install-ADServiceAccount -Identity "svc_backup"
Test-ADServiceAccount -Identity "svc_backup"
```

**Output atteso:** `True` (conferma che `RDS01` è in grado di derivare e recuperare crittograficamente la password gestita dal servizio KDS sui DC).

---

## Fase 3 — Configurazione GPO con Loopback Processing (Modalità Replace) e Security Filtering

### Passo 3.1: Creare OU, spostare `RDS01` e creare la GPO su `DC01`
```powershell
# Creazione OU dedicata ai server RDS e spostamento di RDS01
New-ADOrganizationalUnit -Name "RDS_Servers" -Path "DC=contoso,DC=local"
Get-ADComputer -Identity "RDS01" | Move-ADObject -TargetPath "OU=RDS_Servers,DC=contoso,DC=local"

# Creazione gruppo utenti target per Security Filtering
New-ADGroup -Name "RDS_Users" -GroupScope Global -GroupCategory Security

# Creazione e collegamento della GPO
New-GPO -Name "GPO-RDS-Loopback-Lockdown" | New-GPLink -Target "OU=RDS_Servers,DC=contoso,DC=local"

# Abilitazione Loopback Processing in modalità Replace (valore REG_DWORD = 1 per Replace, 2 per Merge)
Set-GPRegistryValue -Name "GPO-RDS-Loopback-Lockdown" `
    -Key "HKLM\Software\Policies\Microsoft\Windows\System" `
    -ValueName "UserPolicyMode" -Type DWord -Value 1

# Configurazione Security Filtering (rispettando MS16-072!)
Set-GPPermission -Name "GPO-RDS-Loopback-Lockdown" -TargetName "Authenticated Users" -TargetType Group -PermissionLevel GpoRead -Replace
Set-GPPermission -Name "GPO-RDS-Loopback-Lockdown" -TargetName "RDS_Users" -TargetType Group -PermissionLevel GpoApply
```

### Passo 3.2: Verifica su `RDS01`
```powershell
gpupdate /force
gpresult /r /scope:computer
```

**Output atteso:** `GPO-RDS-Loopback-Lockdown` appare sotto *Applied Group Policy Objects* nel contesto Computer di `RDS01`, e la chiave `HKLM\Software\Policies\Microsoft\Windows\System\UserPolicyMode` risulta impostata a `1`.

---

## Fase 4 — Configurazione DFS Namespace Domain-Based su `FS01`

### Passo 4.1: Installare File Server & DFS-N e creare la condivisione su `FS01`
```powershell
# Installazione ruoli File Server e DFS Namespaces
Install-WindowsFeature -Name FS-FileServer, FS-DFS-Namespace -IncludeManagementTools

# Creazione cartelle locali sul volume dati D:\
New-Item -Path "D:\DFSRoots\Azienda" -ItemType Directory -Force
New-Item -Path "D:\Shares\Finanza" -ItemType Directory -Force

# Creazione share SMB con Access-Based Enumeration abilitata
New-SmbShare -Name "Azienda" -Path "D:\DFSRoots\Azienda" -FullAccess "Everyone" -FolderEnumerationMode AccessBased
New-SmbShare -Name "Finanza" -Path "D:\Shares\Finanza" -FullAccess "CONTOSO\Domain Admins" -ChangeAccess "Authenticated Users" -FolderEnumerationMode AccessBased

# Creazione DFS Namespace Domain-Based v2 (\\contoso.local\Azienda)
New-DfsnRoot -TargetPath "\\FS01\Azienda" -Type DomainV2 -Path "\\contoso.local\Azienda" -EnableAccessBasedEnumeration $true

# Aggiunta della cartella Finanza nel Namespace
New-DfsnFolder -Path "\\contoso.local\Azienda\Finanza" -TargetPath "\\FS01\Finanza"

# Verifica della configurazione DFS-N
Get-DfsnRoot -Domain "contoso.local"
Get-DfsnFolderTarget -Path "\\contoso.local\Azienda\Finanza"
```

**Output atteso:** Lo stato del Namespace `\\contoso.local\Azienda` è `Online` con `State = Online` per il target `\\FS01\Finanza`.

---

## Fase 5 — Integrazione di `FS01` con Azure File Sync e Cloud Tiering

### Passo 5.1: Installare il modulo Az, scaricare l'Azure File Sync Agent e registrare `FS01`
Su **`FS01`** (assicurandosi che il traffico outbound HTTPS 443 verso Azure sia consentito):

```powershell
# 1. Installazione modulo PowerShell Az.StorageSync (se non già presente)
Install-PackageProvider -Name NuGet -MinimumVersion 2.8.5.201 -Force
Install-Module -Name Az.Accounts, Az.StorageSync -Force -AllowClobber

# 2. Download e installazione silente dell'Azure File Sync Agent per Windows Server 2022
# (Scaricare il file StorageSyncAgent_WS2022.msi dal Microsoft Download Center in C:\Temp)
Start-Process msiexec.exe -Wait -ArgumentList '/i C:\Temp\StorageSyncAgent_WS2022.msi /qn /l*v C:\Temp\afs_install.log'

# 3. Autenticazione su Azure e registrazione di FS01 nello Storage Sync Service
Connect-AzAccount
$registeredServer = Register-AzStorageSyncServer `
    -ResourceGroupName "RG-AZ800-Lab" `
    -StorageSyncServiceName "sss-az800-lab"

# 4. Creazione Sync Group e Cloud Endpoint (Azure File Share "fs-dati")
$syncGroup = New-AzStorageSyncGroup `
    -ResourceGroupName "RG-AZ800-Lab" `
    -StorageSyncServiceName "sss-az800-lab" `
    -Name "SG-Finanza"

New-AzStorageSyncCloudEndpoint `
    -ResourceGroupName "RG-AZ800-Lab" `
    -StorageSyncServiceName "sss-az800-lab" `
    -SyncGroupName "SG-Finanza" `
    -Name "CE-Finanza" `
    -StorageAccountResourceId "/subscriptions/<SUB_ID>/resourceGroups/RG-AZ800-Lab/providers/Microsoft.Storage/storageAccounts/<ST_ACCOUNT>" `
    -AzureFileShareName "fs-dati"

# 5. Creazione Server Endpoint su D:\Shares\Finanza con Cloud Tiering attivo (30% spazio libero + 14 giorni)
New-AzStorageSyncServerEndpoint `
    -ResourceGroupName "RG-AZ800-Lab" `
    -StorageSyncServiceName "sss-az800-lab" `
    -SyncGroupName "SG-Finanza" `
    -Name "SE-FS01-Finanza" `
    -ServerResourceId $registeredServer.ResourceId `
    -ServerLocalPath "D:\Shares\Finanza" `
    -CloudTiering `
    -VolumeFreeSpacePercent 30 `
    -TierFilesOlderThanDays 14
```

### Passo 5.2: Verificare lo stato di sincronizzazione e testare Cloud Change Detection
```powershell
# Verifica stato Server Endpoint e stato Cloud Tiering
Get-AzStorageSyncServerEndpoint -ResourceGroupName "RG-AZ800-Lab" `
    -StorageSyncServiceName "sss-az800-lab" -SyncGroupName "SG-Finanza" |
    Select-Object FriendlyName, ServerLocalPath, ProvisioningState, CloudTiering, VolumeFreeSpacePercent

# Forzare la rilevazione immediata di un file caricato direttamente sul portale Azure
Invoke-AzStorageSyncChangeDetection `
    -ResourceGroupName "RG-AZ800-Lab" `
    -StorageSyncServiceName "sss-az800-lab" `
    -SyncGroupName "SG-Finanza" `
    -Name "CE-Finanza" `
    -DirectoryPath "/"
```

**Output atteso:** `ProvisioningState` è `Succeeded`, `CloudTiering` è `on` e `VolumeFreeSpacePercent` è `30`. I file creati in `D:\Shares\Finanza` appaiono entro pochi secondi nella Azure File Share `fs-dati`, e i file caricati dal portale vengono sincronizzati su `FS01` dopo `Invoke-AzStorageSyncChangeDetection`.
