# Capitolo 03 — AZ-801: Sicurezza, Hardening OS, AD DS Security e Microsoft Defender

> **Copertura d'Esame AZ-801:** Dominio 1 (*Secure Windows Server on-premises and hybrid infrastructures*, **25–30%**). È il dominio con il **peso più elevato** dell'intero esame AZ-801.

---

## 1. Hardening del Sistema Operativo Windows Server

### 1.1 Virtualization-Based Security (VBS) e Windows Defender Credential Guard

**Credential Guard** utilizza la **Virtualization-Based Security (VBS)** (un micro-hypervisor isolato in hardware tramite Intel VT-x/AMD-V, IOMMU/SLAT, UEFI Secure Boot e TPM 2.0) per spostare il processo responsabile della custodia dei segreti di autenticazione (`LsaIso.exe`) in un contenitore isolato (**VTL1 — Virtual Trust Level 1**), separato dal normale sistema operativo (**VTL0**).

- **Cosa protegge:** Impedisce attacchi di furto credenziali in memoria come **Pass-the-Hash (PtH)** e **Pass-the-Ticket (PtT)** (es. tramite Mimikatz su `lsass.exe`), proteggendo hash NTLM, Kerberos TGT e credenziali salvate da Credential Manager.
- **Cosa NON protegge:** Non protegge credenziali Kerberos non vincolate (*Unconstrained Delegation*), NTLMv1, Digest o CredSSP; non protegge account locali o applicazioni che gestiscono password fuori da LSASS.
- **Requisiti hardware/VM:** UEFI + Secure Boot, estensioni di virtualizzazione CPU, SLAT (EPT/RVI), **TPM 2.0** (raccomandato per binding hardware delle chiavi; su VM Hyper-V richiede **Generation 2** con vTPM).

### 1.2 Microsoft Defender Exploit Guard

Suite composta da quattro sottosistemi di protezione proattiva gestibili via GPO, PowerShell (`Set-MpPreference`) o Microsoft Intune/Defender for Endpoint:
1. **Attack Surface Reduction (ASR):** Blocca comportamenti tipici dei malware (es. macro Office che lanciano processi figli, furto credenziali da LSASS, esecuzione script offuscati). Modalità: *Audit*, *Block*, *Warn*.
2. **Exploit Protection:** Sostituisce il vecchio EMET; applica mitigazioni a livello di sistema e singola app (DEP, ASLR, CFG, ACG, Block Untrusted Fonts). Configurabile tramite file XML (`Set-ProcessMitigation -PolicyFilePath`).
3. **Network Protection:** Estende SmartScreen a tutto il traffico outbound HTTP/HTTPS/TCP/UDP bloccando domini phishing, C2 e IP malevoli (`Set-MpPreference -EnableNetworkProtection Enabled`).
4. **Controlled Folder Access:** Protegge cartelle critiche da ransomware consentendo la modifica dei file **solo ad applicazioni affidabili** (`Set-MpPreference -EnableControlledFolderAccess Enabled`).

### 1.3 Application Control: WDAC vs AppLocker

Entrambi applicano il principio di *allow-listing* (solo codice autorizzato può girare), ma operano a livelli radicalmente diversi.

| Caratteristica | Windows Defender Application Control (WDAC) | AppLocker |
| :--- | :--- | :--- |
| **Livello di enforcement** | **Kernel-mode** (inclusi driver, codice OS, DLL, script) + HVCI (Hypervisor-Protected Code Integrity) | **User-mode** (exe, msi, dll, script, Appx) |
| **Granularità per Utente/Gruppo** | **No** (si applica all'intera macchina, inclusi gli Administrator!) | **Sì** (regole applicabili a specifici utenti o gruppi AD) |
| **Aggirabilità da Local Admin** | **No** (protetto da UEFI Secure Boot e firme digitali firmate) | Sì (un Local Admin può arrestare il servizio `AppIDSvc` o modificare le policy) |
| **Gestione e formato** | File binari `.cip` generati da XML con modulo `ConfigCI` (`New-CIPolicy`, `ConvertFrom-CIPolicy`) | GPO (*Computer Configuration -> Windows Settings -> Security Settings -> Application Control Policies*) |
| **Modalità di test** | Audit Mode (Event Log `CodeIntegrity/Operational`) | Audit Only (Event Log `AppLocker/EXE and DLL`) |

> **Regola d'esame:** Se lo scenario richiede di **bloccare driver non firmati** o impedire che anche un **Local Administrator** esegua binari non autorizzati -> **WDAC**. Se lo scenario richiede regole **differenziate per gruppi di utenti** (es. "bloccare `powershell.exe` per il gruppo `HelpDesk` ma consentirlo a `ServerAdmins`") -> **AppLocker**.

### 1.4 Just Enough Administration (JEA)

**JEA** implementa il **Role-Based Access Control (RBAC)** per **PowerShell Remoting (WinRM)**, permettendo a utenti non amministratori di eseguire **solo specifici cmdlet, funzioni e parametri** su un server, utilizzando un **account virtuale temporaneo** con privilegi elevati che viene distrutto al termine della sessione.

JEA si basa su **due file** fondamentali:
1. **Role Capability File (`.psrc`):** Definisce **COSA** può fare un ruolo (`VisibleCmdlets`, `VisibleFunctions`, `VisibleExternalCommands`, `VisibleProviders`). Creato con `New-PSRoleCapabilityFile` e posizionato nella cartella `RoleCapabilities` di un modulo PowerShell (es. `C:\Program Files\WindowsPowerShell\Modules\DnsOps\RoleCapabilities\DnsAdmin.psrc`).
2. **Session Configuration File (`.pssc`):** Definisce **CHI** può connettersi (`RoleDefinitions` che mappa gruppi AD ai ruoli `.psrc`), se eseguire con account virtuale (`RunAsVirtualAccount = $true`), `SessionType = 'RestrictedRemoteServer'` e la cartella dei log trascritti (`TranscriptDirectory`). Creato con `New-PSSessionConfigurationFile` e registrato con `Register-PSSessionConfiguration`.

```powershell
# 1. Creazione Role Capability File (.psrc)
New-PSRoleCapabilityFile -Path "C:\Program Files\WindowsPowerShell\Modules\DnsJEA\RoleCapabilities\DnsOperators.psrc" `
    -VisibleCmdlets 'Restart-Service', @{ Name = 'Get-DnsServerResourceRecord'; Parameters = @{ Name = 'ZoneName'; ValidateSet = 'contoso.com' } }

# 2. Creazione Session Configuration File (.pssc)
New-PSSessionConfigurationFile -Path "C:\JEA\DnsJEA.pssc" `
    -SessionType RestrictedRemoteServer `
    -RunAsVirtualAccount `
    -TranscriptDirectory "C:\JEA\Transcripts" `
    -RoleDefinitions @{ 'CONTOSO\DNS_HelpDesk' = @{ RoleCapabilities = 'DnsOperators' } }

# 3. Registrazione dell'endpoint JEA
Register-PSSessionConfiguration -Name "DnsJEAEndpoint" -Path "C:\JEA\DnsJEA.pssc" -Force

# 4. Connessione da parte dell'operatore HelpDesk (senza essere Local Admin!)
Enter-PSSession -ComputerName "DNS01.contoso.com" -ConfigurationName "DnsJEAEndpoint"
```

### 1.5 Just-In-Time (JIT) VM Access e Privileged Access Workstations (PAW)

- **JIT VM Access (Microsoft Defender for Cloud):** Chiude permanentemente le porte di management (RDP 3389, WinRM 5985/5986, SSH 22) sui Network Security Group (NSG) o Azure Firewall delle VM Azure. Quando un amministratore necessita di accesso, richiede l'apertura temporanea (es. 1–3 ore) da un IP sorgente specifico; l'accesso è regolato da Azure RBAC e tracciato nell'Activity Log.
- **PAW (Privileged Access Workstations):** Workstation fisiche dedicate e blindate (senza email, senza browser Internet, WDAC attivo, Credential Guard attivo) usate esclusivamente per amministrare asset Tier 0 (Domain Controller, PKI, Entra ID).

---

## 2. Sicurezza Avanzata di Active Directory (AD DS Security)

### 2.1 Gruppo Protected Users

Gruppo di sicurezza globale integrato (introdotto in Windows Server 2012 R2) progettato per account altamente privilegiati (es. `Domain Admins`, `Enterprise Admins`). **Non aggiungere mai account di servizio o computer a `Protected Users`!**
Quando un utente è membro di `Protected Users` (in un dominio con DFL >= 2012 R2):
- **NTLM è completamente bloccato** (impossibile autenticarsi via NTLM).
- **DES e RC4 sono disabilitati** nella pre-autenticazione Kerberos (ammesso solo **AES128/AES256**).
- **Kerberos Unconstrained e Constrained Delegation sono vietati** (l'account non può essere delegato).
- Il **Kerberos TGT** dura al massimo **4 ore** e **non è rinnovabile** (alla scadenza richiede nuova autenticazione).
- Nessuna credenziale in cache (disabilitato cached logon, CredSSP, Digest).

### 2.2 Authentication Policies e Authentication Policy Silos

Richiedono **Domain Functional Level (DFL) Windows Server 2012 R2+** e supporto **Kerberos Armoring (FAST / Claims)** sui DC e client.
- **Authentication Policy:** Definisce regole restrittive per la durata del TGT (es. 2 ore) e condizioni di accesso (*Access Control Conditions*) su quali dispositivi un account può richiedere un TGT (es. `Device.MemberOf == PAW_Computers`).
- **Authentication Policy Silo:** Un contenitore logico che lega insieme **utenti privilegiati**, **account di servizio** e **computer autorizzati** (es. solo i `Domain Admins` possono autenticarsi sui `DC` e dalle `PAW` appartenenti allo stesso Silo). Impedisce il movimento laterale (*lateral movement*) su workstation utente compromesse.

```powershell
# Creazione di un Authentication Policy Silo in modalità Enforce
New-ADAuthenticationPolicySilo -Name "Tier0-Silo" -Enforce $true `
    -UserAuthenticationPolicy "Tier0-UserPolicy" `
    -ComputerAuthenticationPolicy "Tier0-ComputerPolicy"

# Assegnazione di un utente e di una PAW al Silo
Grant-ADAuthenticationPolicySiloAccess -Identity "Tier0-Silo" -Account "adm_mario"
Set-ADUser -Identity "adm_mario" -AuthenticationPolicySilo "Tier0-Silo"
```

### 2.3 Windows LAPS (Local Administrator Password Solution)

**Windows LAPS** (integrato nativamente in Windows Server 2022/2019 aggiornati e Windows 10/11, sostituto del vecchio Microsoft LAPS legacy) genera, ruota periodicamente e memorizza automaticamente una password **univoca e complessa** per l'account `Administrator` locale (o un account locale custom) su ogni macchina unita a dominio o a Microsoft Entra ID.

- **Dove salva la password:**
  - In **AD DS:** negli attributi `msLAPS-EncryptedPassword` (crittografata tramite **AD DS Password Encryption / DPAPI-NG** legata a un gruppo AD autorizzato a decifrarla!) o `msLAPS-Password` (in chiaro, solo se encryption non abilitata). Richiede l'aggiornamento dello schema AD tramite `Update-LapsADSchema`.
  - In **Microsoft Entra ID:** direttamente sull'oggetto dispositivo in Entra ID (gestito tramite Intune).
- **Supporto DSRM (Directory Services Restore Mode):** Windows LAPS permette persino di ruotare e fare backup automatico della password **DSRM** dei Domain Controller!
- **Configurazione:** Tramite GPO (*Computer Configuration -> Policies -> Administrative Templates -> System -> LAPS*) e delega permessi su OU con `Set-LapsADComputerSelfPermission` (per permettere ai computer di aggiornare la propria password) e `Set-LapsADReadPasswordPermission` (per delegare la lettura a un gruppo HelpDesk).

### 2.4 Modello di Tiering AD e Kerberos Delegation

#### Modello di Tiering (Active Directory Administrative Tier Model)
- **Tier 0 (Control Plane):** Domain Controller, AD FS, Entra Connect, PKI, PAW Tier 0, Hyper-V Host che ospitano DC. *Regola:* Un account Tier 0 non deve MAI fare logon su un server Tier 1 o workstation Tier 2.
- **Tier 1 (Enterprise Servers & Apps):** File Server, SQL Server, IIS, Exchange, Application Server.
- **Tier 2 (Workstations & Devices):** PC degli utenti finali, stampanti, chioschi.

#### Tipologie di Kerberos Delegation (dalla meno sicura alla più sicura)
1. **Unconstrained Delegation (PERICOLOSA — evitare sempre!):** Il server front-end riceve il TGT completo dell'utente e può impersonarlo verso **qualsiasi servizio nel dominio**. Se il front-end è compromesso, l'attaccante ruba i TGT di tutti gli utenti connessi (inclusi Domain Admin).
2. **Constrained Delegation (KCD — `msDS-AllowedToDelegateTo`):** Configurata sull'account del **server front-end**; elenca esplicitamente gli **SPN** dei servizi back-end verso cui può delegare (es. `MSSQLSvc/sql01.contoso.com:1433`). Richiede `Domain Admin` per la configurazione. Variante *Protocol Transition* (`S4U2Self`) permette di delegare anche utenti autenticati non via Kerberos.
3. **Resource-Based Constrained Delegation (RBCD — `msDS-AllowedToActOnBehalfOfOtherIdentity`):** Configurata sull'account del **server back-end (la risorsa)**, specificando quali front-end sono autorizzati a delegare verso di esso. Funziona **cross-domain e cross-forest** e non richiede privilegi di `Domain Admin` (basta avere il controllo sull'oggetto computer della risorsa back-end).

---

## 3. Sicurezza di Rete: Windows Defender Firewall con IPsec e Domain Isolation

Oltre alle classiche regole di filtro pacchetti (*Inbound/Outbound Rules*), **Windows Defender Firewall with Advanced Security** supporta le **Connection Security Rules (IPsec)** per implementare autenticazione reciproca e crittografia del traffico est-ovest tra server.

- **Domain Isolation:** Consente ai server del dominio di comunicare **solo con altri computer autenticati del dominio** (usando Kerberos V5 o certificati X.509), bloccando macchine non autorizzate/rogue collegate alla stessa LAN.
- **Server Isolation:** Restringe l'accesso a un server sensibile (es. SQL Server) solo a computer appartenenti a uno specifico gruppo di sicurezza AD (es. `AppServers_Authorized`).
- **Modalità di autenticazione IPsec (per migrazione graduale senza downtime):**
  1. *Request authentication for inbound and outbound connections* (fase iniziale/coexist: autentica se il peer supporta IPsec, altrimenti consente traffico in chiaro).
  2. *Require authentication for inbound connections and request authentication for outbound connections* (fase enforcement sui server isolati).
  3. *Require authentication for inbound and outbound connections* (isolamento totale).

```powershell
# Esempio: Creazione di una Connection Security Rule IPsec per autenticare traffico verso SQL (TCP 1433)
New-NetIPsecRule -DisplayName "Require-IPsec-SQL-Inbound" `
    -InboundSecurity Require -OutboundSecurity Request `
    -Protocol TCP -LocalPort 1433 `
    -Phase1AuthSet (New-NetIPsecPhase1AuthSet -DisplayName "KerberosComputer" `
        -Proposal (New-NetIPsecAuthProposal -Machine -Kerberos))
```

---

## 4. Sicurezza Ibrida: Microsoft Defender for Cloud, Microsoft Sentinel, BitLocker e Shielded VMs

```mermaid
flowchart LR
    subgraph OnPrem["Server On-Premises / Multi-Cloud"]
        WS["Windows Server 2022"]
        ARC["Azure Arc Agent (azcmagent)"]
        MDE["Microsoft Defender for Endpoint"]
        AMA["Azure Monitor Agent (AMA)"]
        WS --- ARC
        ARC --- MDE
        ARC --- AMA
    end
    subgraph AzureSec["Azure Security Stack"]
        MDC["Microsoft Defender for Cloud (CSPM + Defender for Servers P1/P2)"]
        LAW["Log Analytics Workspace"]
        SEN["Microsoft Sentinel (SIEM + SOAR)"]
    end
    MDE --> MDC
    AMA -->|"SecurityEvent / Event / Sysmon"| LAW
    MDC -->|"Security Alerts"| SEN
    LAW --> SEN
```

### 4.1 Microsoft Defender for Cloud e Defender for Servers

Estende **CSPM** (Cloud Security Posture Management — *Secure Score*, raccomandazioni di hardening) e **CWPP** (Cloud Workload Protection Platform) sia alle VM Azure sia ai server on-premises collegati tramite **Azure Arc**.
- **Defender for Servers Plan 1:** Include **Microsoft Defender for Endpoint (EDR)**, valutazione vulnerabilità (Defender Vulnerability Management) e alert di sicurezza.
- **Defender for Servers Plan 2:** Include tutto il Plan 1 **più**: **Just-In-Time (JIT) VM Access**, **File Integrity Monitoring (FIM)**, **Adaptive Application Controls**, **Adaptive Network Hardening**, **Agentless Scanning** (per VM Azure) e **500 MB/giorno gratuiti** di ingestione log di sicurezza per server in Log Analytics.

### 4.2 Microsoft Sentinel

È il **SIEM (Security Information and Event Management)** e **SOAR (Security Orchestration, Automated Response)** cloud-native basato su **Log Analytics Workspace**.
- **Raccolta log da Windows Server:** Utilizza **Azure Monitor Agent (AMA)** con **Data Collection Rules (DCR)** tramite il connettore *Windows Security Events via AMA* (raccoglie Event ID critici come `4624` Logon, `4625` Failed Logon, `4688` Process Creation, `4720` User Created, `4740` Account Lockout) o *Windows Forwarded Events* (WEF).
- **Automazione SOAR:** Le **Analytics Rules** (query KQL schedulate) generano **Incidents**, che possono attivare **Automation Rules** e **Playbooks** (basati su **Azure Logic Apps**) per azioni automatiche (es. isolare la macchina via Defender for Endpoint, disabilitare l'utente in Entra ID, aprire ticket).

### 4.3 BitLocker e Shielded Virtual Machines

- **BitLocker Drive Encryption:** Crittografia full-volume (XTS-AES 128/256) su Windows Server (`Install-WindowsFeature BitLocker`). Su server senza TPM hardware è possibile sbloccare i volumi dati automaticamente tramite *Auto-Unlock* (dopo sblocco del volume OS) oppure usando **BitLocker Network Unlock** (sblocco automatico al boot via WDS server sulla LAN aziendale per macchine UEFI). Le chiavi di ripristino vanno salvate in AD DS (`Backup-BitLockerKeyProtector`) o Entra ID.
- **Shielded VMs (Hyper-V):** Proteggono le VM Generation 2 anche da **amministratori malevoli dell'host Hyper-V** (*Host Fabric Admins*).
  - **Architettura:** Richiede un **Host Guardian Service (HGS)** (cluster separato di 3 nodi che valida l'integrità degli host Hyper-V tramite *TPM-trusted attestation* o *Admin-trusted/AD attestation*).
  - **Protezione:** Disabilita la console VMConnect, PowerShell Direct, live migration non crittografata e accesso ai dischi VHDX (crittografati con BitLocker legato al vTPM della VM). Le chiavi di sblocco sono contenute in un file `.pdk` (*Shielding Data File*).

---

## 5. Trappole d'Esame AZ-801 (Capitolo 03)

1. **Account di servizio nel gruppo `Protected Users`:** Mai inserire account di servizio o computer in `Protected Users`! Poiché i TGT non sono rinnovabili (max 4h) e NTLM/delegation sono bloccati, i servizi si interromperebbero.
2. **WDAC vs AppLocker per requisiti per-utente:** Se la domanda dice *"impedire agli utenti del gruppo Sales di eseguire app non approvate, consentendole agli amministratori"*, la risposta è **AppLocker** (WDAC non distingue gli utenti!). Se dice *"impedire l'esecuzione di driver kernel non firmati e bloccare anche i Local Admin"*, è **WDAC**.
3. **JEA — Due file obbligatori:** Ricordare la distinzione esatta: **`.psrc` (Role Capability)** = *COSA* si può eseguire (`VisibleCmdlets`); **`.pssc` (Session Configuration)** = *CHI* si può connettere (`RoleDefinitions` + `RunAsVirtualAccount`).
4. **Windows LAPS — Encryption in AD DS:** Per crittografare le password LAPS in AD DS (`msLAPS-EncryptedPassword`) il **Domain Functional Level (DFL)** deve essere almeno **Windows Server 2016** (perché usa DPAPI-NG che richiede KDS/DFL 2016).
5. **Resource-Based Constrained Delegation (RBCD) vs KCD:** Se due servizi si trovano in **domini/foreste diverse** o l'amministratore dell'app non è `Domain Admin`, usare **RBCD** configurata sull'oggetto computer **destinazione (back-end)**, non sul front-end!
6. **Defender for Servers Plan 1 vs Plan 2:** Se lo scenario chiede **JIT VM Access** o **File Integrity Monitoring (FIM)**, serve **Defender for Servers Plan 2** (non Plan 1).
7. **Shielded VMs — Requisito Generation:** Le Shielded VMs (e vTPM / Credential Guard su guest) richiedono obbligatoriamente **Hyper-V Generation 2** con Secure Boot attivo.

---

## 6. Riferimento Rapido CLI Avanzato (RBCD, Windows LAPS, ASR Rules)

```powershell
# 1. Configurazione Resource-Based Constrained Delegation (RBCD) sul server BACK-END (SQL01)
$frontend = Get-ADComputer -Identity "WEB01"
Set-ADComputer -Identity "SQL01" -PrincipalsAllowedToDelegateToAccount $frontend

# 2. Setup rapido Windows LAPS con AD DS Password Encryption (richiede DFL >= 2016)
Update-LapsADSchema
Set-LapsADComputerSelfPermission -Identity "OU=Servers,DC=contoso,DC=com"
Set-LapsADReadPasswordPermission -Identity "OU=Servers,DC=contoso,DC=com" -AllowedPrincipals "CONTOSO\ServerAdmins"
Get-LapsADPassword -Identity "WEB01" -AsPlainText

# 3. Abilitazione regola Exploit Guard ASR: Block credential stealing from LSASS (GUID ufficiale)
Add-MpPreference -AttackSurfaceReductionRules_Ids 9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2 `
    -AttackSurfaceReductionRules_Actions Enabled
```

> **Approfondimento:** Per workflow completo WDAC XML/CIP (`ConfigCI` + `CiTool.exe`), flusso Kerberos S4U2Proxy/RBCD e edge-case JEA con gMSA consulta il [Deep Dive Tecnico Avanzato](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
