# Capitolo 01 — AZ-800: Active Directory Domain Services, Identità Ibrida e Microsoft Entra ID

> **Copertura d'Esame AZ-800:** Dominio 1 (*Deploy and manage AD DS in on-premises and cloud environments*, **30–35%**) + Dominio 2 (*Manage Windows Servers and workloads in a hybrid environment*, **10–15%**). Questo capitolo copre circa il **45% del peso totale dell'esame AZ-800**.

---

## 1. Architettura Interna di Active Directory Domain Services (AD DS)

Active Directory Domain Services (AD DS) è un database gerarchico distribuito basato sul motore **Extensible Storage Engine (ESE / JET Blue)**, salvato fisicamente nel file `%SystemRoot%\NTDS\ntds.dit`, affiancato dai transaction log (`edb*.log`, `edb.chk`, `res1.log`, `res2.log`). Ogni Domain Controller (DC) scrivibile ospita una copia della directory e replica le modifiche secondo un modello **multi-master** (fatta eccezione per le 5 operazioni *Single Master* note come ruoli **FSMO**).

### 1.1 Struttura Logica: Forest, Tree, Domain, OU e Partizioni

- **Forest (Foresta):** È il **confine di sicurezza (security boundary)** e di replicazione dello Schema e della Configuration. Contiene uno o più alberi di domini che condividono:
  - Uno **Schema** unico (definizione di classi e attributi di tutti gli oggetti).
  - Una partizione di **Configurazione (Configuration Partition)** che descrive topologia, siti, subnet e servizi enterprise.
  - Relazioni di trust **transitive e bidirezionali** automatiche tra tutti i domini della foresta.
- **Tree (Albero):** Insieme gerarchico di domini che condividono un namespace DNS contiguo (es. `contoso.com`, `emea.contoso.com`, `apac.contoso.com`).
- **Domain (Dominio):** È il **confine di replicazione (replication boundary)** per gli oggetti di dominio (utenti, gruppi, computer) e il confine delle policy di password/account a livello di dominio (salvo utilizzo di *Fine-Grained Password Policies* / PSO).
- **Organizational Unit (OU):** Contenitore logico all'interno di un dominio usato esclusivamente per due scopi: **delegare il controllo amministrativo** e **applicare Group Policy Object (GPO)**. Le OU **non** sono security principal (non hanno SID e non possono ricevere permessi NTFS o Share).

#### Le 4 Partizioni (Naming Contexts) del Database `ntds.dit`

| Partizione (Naming Context) | Contenuto | Ambito di Replicazione |
| :--- | :--- | :--- |
| **Schema Partition** (`CN=Schema,CN=Configuration,...`) | Definizioni di tutte le classi di oggetti e attributi | Tutti i DC della **Foresta** |
| **Configuration Partition** (`CN=Configuration,...`) | Topologia AD, Sites, Subnets, Site Links, servizi (PKI, Exchange) | Tutti i DC della **Foresta** |
| **Domain Partition** (`DC=contoso,DC=com`) | Utenti, gruppi, computer, OU, GPO metadata del singolo dominio | Tutti i DC del **singolo Dominio** (sottoinsieme parziale sui Global Catalog) |
| **Application Partition** (`DC=DomainDnsZones,...`, `DC=ForestDnsZones,...`) | Dati specifici di applicazioni (principalmente zone DNS AD-Integrated) | Configurabile (tutti i DNS server nel dominio o nella foresta) |

---

### 1.2 Architettura Fisica: Sites, Subnets, Site Links e Global Catalog

Mentre la struttura logica organizza le risorse, la struttura fisica governa **il traffico di autenticazione e la topologia di replicazione**.

- **Site (Sito AD):** Rappresenta una o più subnet IP ben connesse (alta banda, bassa latenza, tipicamente LAN/MAN). I client utilizzano il **DC Locator** (query DNS SRV come `_ldap._tcp.<SiteName>._sites.dc._msdcs.contoso.com`) per autenticarsi sul DC del proprio sito.
- **Replicazione Intra-Site (nello stesso sito):** Avviene **senza compressione**, attivata da notifiche di cambiamento (*Change Notification*): dopo una modifica, il DC attende 15 secondi (default) prima di notificare il primo partner, e 3 secondi per ciascun partner successivo. Il **KCC (Knowledge Consistency Checker)** genera automaticamente una topologia ad anello con al massimo 3 hop.
- **Replicazione Inter-Site (tra siti diversi):** È **compressa** (riduce il traffico WAN dell'80-90%), **schedulata** (intervallo di default: 180 minuti, minimo 15 minuti) e utilizza **Bridgehead Server** eletti dall'**ISTG (Inter-Site Topology Generator)** di ciascun sito. I Site Link hanno attributi fondamentali:
  - **Cost:** Valore numerico (più basso = preferito).
  - **Replication Frequency:** Intervallo in minuti.
  - **Schedule:** Finestre orarie in cui la replica è consentita.
  - *Nota:* Se si desidera attivare la replica immediata (change notification) anche su un Site Link WAN veloce, si imposta il bit `0x1` (`USE_NOTIFY`) sull'attributo `options` del Site Link.

#### Global Catalog (GC) e Universal Group Membership Caching (UGMC)

Il **Global Catalog** è un DC che ospita una copia completa e scrivibile della propria partizione di dominio e una **copia parziale di sola lettura (PAS — Partial Attribute Set)** di tutti gli altri domini della foresta.
Il GC è indispensabile per:
1. Risoluzione dei login tramite **UPN** (`utente@contoso.com`) in foreste multi-dominio.
2. Valutazione dell'appartenenza ai **Universal Groups** durante il logon (se il GC non è raggiungibile e UGMC non è attivo, gli utenti non possono fare logon in ambienti multi-dominio, ad eccezione dei membri di `Domain Admins`).
3. Ricerche rapide sull'intera foresta tramite porta TCP **3268** (LDAP GC) e **3269** (LDAPS GC).

> **Best Practice Microsoft:** In siti remoti senza un GC locale (ad esempio un piccolo ufficio con un singolo DC di un dominio figlio o un RODC su link WAN lento), abilitare **Universal Group Membership Caching (UGMC)** nelle proprietà `NTDS Site Settings` del sito. Il DC locale interroga un GC al primo logon dell'utente e mantiene in cache l'appartenenza ai gruppi universali per **8 ore** (refresh automatico ogni 8 ore).

---

### 1.3 I 5 Ruoli FSMO (Flexible Single Master Operations)

Per evitare conflitti irreparabili in operazioni critiche, AD DS assegna 5 ruoli esclusivi a singoli DC.

| Ruolo FSMO | Ambito | Funzione Critica | Impatto in caso di Downtime |
| :--- | :--- | :--- | :--- |
| **Schema Master** | Foresta (1 per foresta) | Gestisce tutte le modifiche allo Schema AD (`adprep /forestprep`, estensioni Exchange/SCCM). | Impossibile estendere lo schema; nessun impatto su logon o operazioni quotidiane. |
| **Domain Naming Master** | Foresta (1 per foresta) | Controlla l'aggiunta/rimozione di domini e partizioni applicative nella foresta. | Impossibile aggiungere/rimuovere domini o partizioni DNS applicative. |
| **PDC Emulator (PDCE)** | Dominio (1 per dominio) | Sincronizzazione oraria della gerarchia dominio (NTP), elaborazione prioritaria cambi password e account lockout, editing predefinito delle GPO (evita conflitti), master per compatibilità NTLM. | **Impatto immediato:** problemi di autenticazione dopo cambi password, drift dell'orologio (errori Kerberos > 5 min), errori di editing GPO. |
| **RID Master** | Dominio (1 per dominio) | Alloca pool di 500 Relative ID (RID) a ciascun DC scrivibile del dominio per costruire SID univoci alla creazione di oggetti. | I DC continuano a creare oggetti finché non esauriscono il proprio pool locale di 500 RID (soglia di richiesta rinnovo: 50% consumato). |
| **Infrastructure Master** | Dominio (1 per dominio) | Aggiorna i riferimenti **phantom** (SID/DN) di oggetti appartenenti ad altri domini (es. un utente del Dominio B membro di un gruppo nel Dominio A). | **Regola d'oro:** In foreste multi-dominio, NON collocare l'Infrastructure Master su un Global Catalog, a meno che **tutti** i DC del dominio non siano GC (o esista un solo dominio nella foresta). Se è su un GC, non vede oggetti phantom perché ha già una copia locale e smette di aggiornare i riferimenti. |

#### Verifica, Trasferimento (Transfer) e Forzatura (Seize) dei Ruoli FSMO

- **Transfer (Trasferimento ordinato):** Entrambi i DC (vecchio e nuovo detentore) sono online e raggiungibili. Nessuna perdita di dati.
- **Seize (Forzatura):** Il vecchio detentore è irrimediabilmente distrutto/offline. **Regola critica:** Un DC a cui sono stati *seized* i ruoli Schema Master, Domain Naming Master o RID Master **non deve mai più essere riacceso in rete** (rischio di divergenza SID / corruzione schema).

```powershell
# 1. Ispezione rapida di tutti i ruoli FSMO (Foresta e Dominio)
Get-ADForest | Select-Object DomainNamingMaster, SchemaMaster
Get-ADDomain | Select-Object InfrastructureMaster, PDCEmulator, RIDMaster

# Equivalente CLI legacy (sempre testato all'esame)
netdom query fsmo

# 2. Trasferimento ordinato (Transfer) tramite PowerShell
# Codici numerici: 0=PDCEmulator, 1=RIDMaster, 2=InfrastructureMaster, 3=SchemaMaster, 4=DomainNamingMaster
Move-ADDirectoryServerOperationMasterRole -Identity "DC02.contoso.com" `
    -OperationMasterRole PDCEmulator, RIDMaster, InfrastructureMaster

# 3. Forzatura (Seize) in caso di DC morto (aggiungere -Force)
Move-ADDirectoryServerOperationMasterRole -Identity "DC02.contoso.com" `
    -OperationMasterRole SchemaMaster, DomainNamingMaster -Force

# 4. Procedura classica con ntdsutil (esempio Seize RID Master)
# ntdsutil -> roles -> connections -> connect to server DC02 -> quit
# -> seize rid master -> quit -> quit
```

---

### 1.4 Read-Only Domain Controllers (RODC)

Un **RODC** è progettato per sedi periferiche (branch office) prive di sicurezza fisica adeguata.

- **Database Read-Only:** Ospita una copia di sola lettura di `ntds.dit` (nessuna replica in uscita verso DC scrivibili — replica **unidirezionale**).
- **Password Replication Policy (PRP):** Di default, l'RODC **non memorizza alcuna password**. Tramite due liste (`Allowed RODC Password Replication Group` e `Denied RODC Password Replication Group`) si definisce quali credenziali possono essere messe in cache localmente per garantire la sopravvivenza in caso di caduta della WAN. Gli account privilegiati (`Domain Admins`, `Enterprise Admins`, `krbtgt`) sono esplicitamente nella lista *Denied*.
- **Account `krbtgt` dedicato:** Ogni RODC possiede un proprio account `krbtgt_<numero>` distinto da quello del dominio. Se l'RODC viene rubato fisicamente, si revocano solo le password in cache su quell'RODC e si reimposta il suo `krbtgt_<numero>`, senza compromettere l'intero dominio.
- **Administrator Role Separation:** È possibile delegare l'amministrazione locale del server RODC a un utente standard del dominio (`ManagedBy` / `dsmgmt`) senza concedergli alcun privilegio di `Domain Admin`.
- **Requisiti:** Almeno un DC scrivibile Windows Server 2008+ nel dominio, livello funzionale foresta almeno 2003, esecuzione di `adprep /rodcprep` (eseguito automaticamente nei domini moderni).

---

### 1.5 Group Managed Service Accounts (gMSA) e sMSA

Gli account di servizio tradizionali soffrono di password statiche (rischio sicurezza) o scadenze che interrompono i servizi in produzione.

- **sMSA (Standalone Managed Service Account):** Legato a **un singolo server**. Gestione automatica della password (120 caratteri complessi, rotazione ogni 30 giorni) e degli SPN.
- **gMSA (Group Managed Service Account):** Utilizzabile simultaneamente su **più server** (es. nodi IIS in NLB, nodi Failover Cluster, servizi distribuiti). Sfrutta il servizio **KDS (Key Distribution Service)** sui DC Windows Server 2012+ per derivare crittograficamente la stessa password su tutti i server autorizzati.

```powershell
# 1. Creare la KDS Root Key (una volta per foresta).
# In produzione attendere 10 ore per la replica su tutti i DC; in lab usare -EffectiveTime retroattivo:
Add-KdsRootKey -EffectiveTime ((Get-Date).AddHours(-10))

# 2. Creare un gruppo di sicurezza contenente gli account computer autorizzati (es. WEB01$, WEB02$)
New-ADGroup -Name "GMSA_WebServers" -GroupScope Global -GroupCategory Security
Add-ADGroupMember -Identity "GMSA_WebServers" -Members "WEB01$", "WEB02$"

# 3. Creare il gMSA specificando PrincipalsAllowedToRetrieveManagedPassword
New-ADServiceAccount -Name "svc_webapp" `
    -DNSHostName "svc_webapp.contoso.com" `
    -PrincipalsAllowedToRetrieveManagedPassword "GMSA_WebServers" `
    -KerberosEncryptionType AES128, AES256

# 4. Sui server membri (WEB01 e WEB02): installare e testare il gMSA
Install-ADServiceAccount -Identity "svc_webapp"
Test-ADServiceAccount -Identity "svc_webapp"  # Deve restituire True
```

> **Nota fondamentale per IIS / Scheduled Tasks:** Quando si configura un servizio con un gMSA, il nome utente termina sempre con il simbolo `$` (es. `CONTOSO\svc_webapp$`) e il campo password viene lasciato vuoto.

---

### 1.6 Group Policy (GPO): Elaborazione, Filtri, Loopback e Modello AGDLP/IGDLA

#### Ordine di Elaborazione: **LSDOU**
Le GPO vengono applicate in sequenza; **l'ultima impostazione applicata vince** in caso di conflitto:
1. **L**ocal Group Policy (policy locale della macchina)
2. **S**ite (GPO collegate al Sito AD)
3. **D**omain (GPO collegate al Dominio)
4. **OU** (GPO collegate alle OU, dalla parent OU fino alla child OU più vicina all'oggetto)

#### Eccezioni all'ordine LSDOU
- **Block Inheritance (Blocca ereditarietà):** Impostato su una OU; impedisce l'applicazione delle GPO ereditate da livelli superiori (Sito, Dominio, Parent OU).
- **Enforced (Imposto / No Override):** Impostato su un **link GPO**; impedisce che la GPO venga bloccata da *Block Inheritance* e le assegna la **massima precedenza** (vince anche sulle GPO della child OU).
- **Security Filtering:** Modifica le ACL della GPO; di default `Authenticated Users` ha permessi `Read` e `Apply Group Policy`. **Attenzione (MS16-072):** Anche se si rimuove `Authenticated Users` per filtrare su un gruppo utenti specifico, è **obbligatorio** concedere almeno il permesso `Read` a `Authenticated Users` o `Domain Computers`, altrimenti il computer (che scarica le User GPO nel proprio contesto di sicurezza) non riuscirà a leggere la GPO!
- **WMI Filtering:** Query WQL (es. `SELECT * FROM Win32_OperatingSystem WHERE Version LIKE "10.0%" AND ProductType="3"`) valutata dal client; se restituisce `False`, la GPO viene saltata.

#### Group Policy Loopback Processing
Normalmente, le impostazioni *User Configuration* provengono esclusivamente dalle GPO collegate alle OU in cui risiede l'**oggetto Utente**. In scenari come **Remote Desktop Session Host (RDSH)**, **Azure Virtual Desktop (AVD)** o chioschi, si vuole applicare impostazioni utente basate sul **computer** su cui l'utente effettua il logon.
Il **Loopback Processing** (configurato in *Computer Configuration -> Policies -> Administrative Templates -> System -> Group Policy -> Configure user Group Policy loopback processing mode*) offre due modalità:
- **Merge:** Applica prima le GPO normali dell'utente, poi le *User Configuration* delle GPO del computer (in caso di conflitto, **vince il computer**).
- **Replace:** Ignora completamente le GPO dell'utente e applica **solo** le *User Configuration* delle GPO collegate alla OU del computer.

#### Modello di Gestione Gruppi: AGDLP / IGDLA
- **A**ccounts (Utenti) -> inseriti in **G**lobal Groups (rappresentano ruoli aziendali) -> inseriti in **D**omain **L**ocal Groups (rappresentano permessi su una risorsa specifica, es. `DL_FS01_Finance_RW`) -> assegnati ai **P**ermissions (ACL NTFS/Share).
- In ambienti multi-dominio si usa **AGUDLP** (aggiungendo **U**niversal Groups tra Global e Domain Local). Microsoft usa spesso l'acronimo **IGDLA** (*Identities -> Global -> Domain Local -> Access*).

---

## 2. Identità Ibrida: Microsoft Entra ID e Microsoft Entra Connect

La gestione delle identità ibride collega l'AD DS on-premises con **Microsoft Entra ID** (precedentemente *Azure AD*), permettendo agli utenti di accedere con le stesse credenziali alle risorse on-premises (Kerberos/NTLM) e SaaS/Azure (OAuth 2.0, OpenID Connect, SAML).

```mermaid
flowchart LR
    subgraph OnPrem["On-Premises Datacenter"]
        AD["AD DS (ntds.dit)"]
        EC["Microsoft Entra Connect Sync / Cloud Sync"]
        AD --> EC
    end
    subgraph Cloud["Microsoft Azure / Entra ID"]
        EID["Microsoft Entra ID"]
        SaaS["Microsoft 365 & Azure Resources"]
        EID --> SaaS
    end
    EC -->|"PHS (Hash di Hash SHA-256) / Sync Oggetti"| EID
    EC -.->|"PTA Agent (Outbound HTTPS 443)"| EID
```

### 2.1 Confronto Metodi di Autenticazione Ibrida

| Caratteristica | Password Hash Sync (PHS) | Pass-Through Authentication (PTA) | Federation (AD FS) |
| :--- | :--- | :--- | :--- |
| **Dove avviene la validazione password?** | Nel cloud (Entra ID confronta l'hash dell'hash PBKDF2-SHA256) | On-premises (tramite PTA Agent leggero verso i DC locali) | On-premises (server AD FS rilascia token SAML/WS-Fed) |
| **Sopravvive a downtime on-premises?** | **Sì** (massima resilienza) | **No** (richiede almeno 1 PTA Agent + DC raggiungibili) | **No** (richiede farm AD FS + WAP online) |
| **Rispetta policy AD immediate (es. logon hours, account disabilitato subito)?** | No per logon hours; disabilitazione sincronizzata ogni 30 min (o immediata su richiesta) | **Sì** (controllo real-time contro AD DS) | **Sì** (controllo real-time + MFA on-prem/smart card) |
| **Supporta Entra ID Protection (Leaked Credentials)?** | **Sì** (richiede PHS attivo) | Solo se PHS è abilitato come backup | Solo se PHS è abilitato come backup |
| **Complessità infrastrutturale** | Minima (nessun server esposto) | Bassa (solo traffico outbound HTTPS 443, consigliati 3 agent) | Alta (farm AD FS + Web Application Proxy in DMZ + certificati) |
| **Seamless Single Sign-On (Seamless SSO)** | Supportato (con Kerberos verso `AZUREADSSOACC$`) | Supportato | Non necessario (AD FS fornisce già SSO via IWA) |

> **Entra Connect Sync vs Entra Connect Cloud Sync:**
> - **Entra Connect Sync** (classico): installato su un server Windows on-premises (database SQL Express/SQL Server); supporta **Device Writeback**, sincronizzazione di foreste enormi (>150.000 oggetti), filtro per attributi personalizzati e **Staging Mode** (server passivo caldo per DR: importa e sincronizza localmente ma non esporta verso Entra ID finché non si disabilita lo Staging Mode).
> - **Entra Connect Cloud Sync:** utilizza un **Provisioning Agent** ultraleggero on-premises; tutta la configurazione e il motore di sync risiedono nel cloud; supporta foreste disconnesse (anche senza trust tra foreste on-prem) e alta disponibilità nativa installando più agent (active-active). *Limite chiave:* non supporta ancora tutti gli scenari avanzati come Device Writeback completo per dispositivi Hybrid Joined legacy in certe configurazioni (verificare sempre se lo scenario d'esame richiede foreste disconnesse senza connettività tra loro -> **Cloud Sync**!).

### 2.2 Microsoft Entra Domain Services (ex Azure AD Domain Services)

È un servizio **PaaS gestito da Microsoft** che espone due Domain Controller gestiti all'interno di una Azure Virtual Network, offrendo Domain Join, LDAP/LDAPS, Kerberos, NTLM e Group Policy **senza dover gestire server DC IaaS**.

| Aspetto | AD DS su Azure VM (IaaS) | Microsoft Entra Domain Services (PaaS) |
| :--- | :--- | :--- |
| **Gestione OS, patching, backup DC** | A carico del cliente | Completamente gestito da Microsoft |
| **Privilegi Domain Admin / Enterprise Admin** | **Sì** (controllo totale) | **No** (solo membro di `AAD DC Administrators`) |
| **Estensione dello Schema AD** | **Sì** | **No** |
| **Replica verso AD DS on-premises** | **Sì** (estensione della foresta esistente) | **No** (sync unidirezionale da Entra ID verso Entra DS; foresta separata; supporta solo one-way outbound forest trust in SKU Enterprise/Premium) |
| **Caso d'uso tipico** | Estensione AD enterprise esistente, applicazioni che richiedono schema custom | Lift-and-shift di app legacy in Azure che necessitano di LDAP/Kerberos/NTLM senza gestire DC |

---

## 3. Gestione Ibrida: Azure Arc per Windows Server e Windows Admin Center

### 3.1 Azure Arc-Enabled Servers

**Azure Arc** estende il piano di controllo **Azure Resource Manager (ARM)** ai server Windows e Linux fisici o virtuali ospitati on-premises o su altri cloud (AWS, GCP).

- **Componente tecnico:** Installa l'**Azure Connected Machine Agent** (`azcmagent.exe`), composto da tre servizi principali:
  1. **Hybrid Instance Metadata Service (HIMDS):** gestisce identità gestita (Managed Identity) e connessione verso Azure.
  2. **Guest Configuration Agent:** applica e verifica le **Azure Policy Guest Configuration** (audit/compliance OS).
  3. **Extension Agent:** installa e aggiorna le estensioni Azure (Azure Monitor Agent, Microsoft Defender for Endpoint, Custom Script Extension, Windows Admin Center extension).
- **Onboarding su larga scala:** Utilizza un **Service Principal** con ruolo `Azure Connected Machine Onboarding` combinato con GPO, Configuration Manager (MECM) o Ansible/PowerShell.
- **Connettività:** Solo outbound HTTPS (TCP **443**); supporta proxy aziendali e **Azure Arc Private Link Scope (AMPLS)** per instradare tutto il traffico tramite ExpressRoute o S2S VPN su IP privato.
- **Servizi abilitati:** Azure Policy, Azure Update Manager (patching centralizzato), Microsoft Defender for Cloud, Azure Monitor (AMA + VM Insights), Azure Automation Change Tracking & Inventory, RBAC e Tagging ARM.

```powershell
# Verifica stato agente Azure Arc su un server Windows
azcmagent show

# Verifica connettività verso gli endpoint Azure Arc
azcmagent check

# Onboarding non interattivo tramite Service Principal (esempio)
azcmagent connect `
    --service-principal-id "<APP_ID>" `
    --service-principal-secret "<SECRET>" `
    --resource-group "RG-Hybrid-Servers" `
    --tenant-id "<TENANT_ID>" `
    --location "westeurope" `
    --subscription-id "<SUBSCRIPTION_ID>" `
    --tags "Environment=Production,Datacenter=Milan"
```

### 3.2 Windows Admin Center (WAC)

**Windows Admin Center** è una console di gestione web-based, agentless, progettata per amministrare server Windows (incluso **Server Core**), Failover Cluster, cluster HCI (Azure Stack HCI / S2D) e VM Azure.

- **Architettura:** Composto da un **Web Server** (UI HTML5) e un **Gateway** che traduce le richieste HTTPS in chiamate **PowerShell Remoting (WinRM)** e **WMI over WinRM** verso i nodi gestiti (porte TCP **5985** HTTP / **5986** HTTPS).
- **Modalità di deployment:**
  1. **Local Client (Windows 10/11):** Per singoli amministratori.
  2. **Gateway Server (Windows Server):** Accesso multi-amministratore centralizzato, integrabile con Entra ID per MFA/Conditional Access e RBAC.
  3. **In Azure Portal:** Integrato nativamente nel blade delle Azure VM e dei server Azure Arc-enabled (nessuna apertura di porte in ingresso richiesta grazie al relay di Azure Arc).
- **Servizi ibridi integrabili direttamente da WAC:** Azure Backup, Azure Site Recovery, Azure File Sync, Azure Monitor, Azure Extended Network, Azure Arc onboarding, Microsoft Defender for Cloud.

---

## 4. Trappole d'Esame AZ-800 (Capitolo 01)

1. **Infrastructure Master su un Global Catalog:** Se una domanda descrive una foresta **multi-dominio** dove solo alcuni DC sono Global Catalog e i riferimenti a utenti di altri domini non si aggiornano, il colpevole è l'Infrastructure Master posizionato su un GC. Soluzione: spostare l'Infrastructure Master su un DC non-GC, oppure promuovere **tutti** i DC del dominio a Global Catalog.
2. **Seize vs Transfer FSMO:** Non usare mai `Seize` se il vecchio DC è ancora online; viceversa, se il DC è distrutto permanentemente, usare `Move-ADDirectoryServerOperationMasterRole ... -Force` e **non ricollegare mai più il vecchio DC** alla rete (eseguire *Metadata Cleanup* tramite `ntdsutil` o AD Sites and Services).
3. **GPO Security Filtering dopo MS16-072:** Se una GPO utente filtrata per un gruppo specifico smette di applicarsi dopo la rimozione di `Authenticated Users`, è perché manca il permesso **Read** per `Domain Computers` o `Authenticated Users` nella scheda *Delegation* della GPO.
4. **Loopback Processing Merge vs Replace:** Se un utente su un server RDSH/AVD eredita ancora le proprie GPO personali indesiderate, la modalità è impostata su *Merge* invece di *Replace*.
5. **Foreste on-premises disconnesse verso un singolo tenant Entra ID:** Se esistono due foreste AD DS senza connettività di rete tra loro (nessun trust, nessun routing) che devono sincronizzarsi con lo stesso tenant Entra ID, **non** si possono usare due server Entra Connect Sync verso lo stesso tenant per gli stessi oggetti, ma **Microsoft Entra Connect Cloud Sync** è la soluzione supportata e consigliata.
6. **Entra Domain Services vs AD DS IaaS:** Se lo scenario richiede **estensione dello schema AD**, **Domain Admin / Enterprise Admin**, o **two-way trust** con AD on-premises, la risposta è **AD DS su Azure VM (IaaS)**, MAI Microsoft Entra Domain Services.
7. **Azure Arc vs Entra Join:** Un Windows Server on-premises **non** può essere *Microsoft Entra Joined* (solo client Windows 10/11 o Azure VM con estensione AADLoginForWindows); per gestirlo da Azure ARM si usa **Azure Arc**.

---

## 5. Riferimento Rapido CLI Avanzato (FGPP, AD Recycle Bin, Entra Connect)

```powershell
# 1. Abilitazione AD Recycle Bin (irreversibile, richiede FFL >= 2008 R2) e ripristino oggetto
Enable-ADOptionalFeature -Identity 'Recycle Bin Feature' `
    -Scope ForestOrConfigurationSet -Target 'contoso.com'
Get-ADObject -Filter 'isDeleted -eq $true -and Name -like "*mario*"' -IncludeDeletedObjects | Restore-ADObject

# 2. Fine-Grained Password Policy (PSO) — Precedence piu bassa vince (es. 10 prevale su 20)
New-ADFineGrainedPasswordPolicy -Name "PSO-Admins" -Precedence 10 `
    -MinPasswordLength 16 -ComplexityEnabled $true -LockoutThreshold 5 `
    -LockoutDuration "00:30:00" -PasswordHistoryCount 24
Add-ADFineGrainedPasswordPolicySubject -Identity "PSO-Admins" -Subjects "Tier0_Admins"

# 3. Gestione cicli Microsoft Entra Connect Sync (Delta ogni 30m, PHS ogni 2m)
Import-Module ADSync
Get-ADSyncScheduler
Start-ADSyncSyncCycle -PolicyType Delta      # oppure Initial per full sync
```

> **Approfondimento:** Per internals DC Locator, USN/UTDV, catena crittografica PHS e playbook di troubleshooting AD DS consulta il [Deep Dive Tecnico Avanzato](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
