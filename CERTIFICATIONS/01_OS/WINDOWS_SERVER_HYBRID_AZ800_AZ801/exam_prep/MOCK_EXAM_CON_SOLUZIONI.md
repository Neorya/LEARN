# Mock Exam Completo AZ-800 & AZ-801 con Soluzioni Commentate

Simulazione realistica in stile esame ufficiale Microsoft composta da **23 scenari pratici** (**11 domande AZ-800** + **12 domande AZ-801**), inclusi mini Case Study aziendali ibridi, PBQ/Drag-and-Drop di sequenze operative, scelte architetturali, cmdlet PowerShell/Azure CLI e troubleshooting avanzato.

> **Istruzioni:** Leggi attentamente ogni scenario e i vincoli (requisiti tecnici, costi minimi, zero downtime), seleziona la tua risposta, quindi espandi il blocco `<details>` per verificare la soluzione e il razionale completo.

---

## Parte I — Esame AZ-800 (Domande 1–7)

### Domanda 1 (AZ-800 — Case Study: AD DS FSMO & Global Catalog)
**Contesto Aziendale (Contoso Ltd.):** La foresta Active Directory `contoso.com` è composta da due domini: il dominio root `contoso.com` e il dominio figlio `eu.contoso.com`. Nel dominio `eu.contoso.com` sono presenti tre Domain Controller Windows Server 2022:
- `EU-DC01`: Global Catalog, detiene i ruoli PDC Emulator e RID Master.
- `EU-DC02`: Global Catalog, detiene il ruolo Infrastructure Master.
- `EU-DC03`: **Non** è Global Catalog, non detiene alcun ruolo FSMO.

Gli amministratori segnalano che quando un utente di `contoso.com` viene rinominato o spostato, il suo riferimento all'interno dei gruppi Domain Local di `eu.contoso.com` non viene mai aggiornato su `EU-DC03`. Quale azione risolve il problema nel modo più pulito e conforme alle best practice Microsoft?

- **A)** Eseguire `Move-ADDirectoryServerOperationMasterRole -Identity EU-DC03 -OperationMasterRole InfrastructureMaster`
- **B)** Eseguire `Move-ADDirectoryServerOperationMasterRole -Identity EU-DC01 -OperationMasterRole InfrastructureMaster -Force`
- **C)** Disabilitare il Global Catalog su `EU-DC01` e `EU-DC02`
- **D)** Abilitare Universal Group Membership Caching (UGMC) nel sito di `eu.contoso.com`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** In una foresta **multi-dominio**, il ruolo **Infrastructure Master** ha il compito di aggiornare i riferimenti *phantom* (oggetti di altri domini membri di gruppi locali). Se l'Infrastructure Master risiede su un **Global Catalog** (`EU-DC02`), non rileva mai oggetti phantom perché il GC possiede già una copia parziale locale di tutti gli oggetti della foresta; di conseguenza, smette di replicare gli aggiornamenti verso i DC non-GC (`EU-DC03`). Trasferire l'Infrastructure Master su `EU-DC03` (che non è GC) — oppure promuovere anche `EU-DC03` a GC rendendo *tutti* i DC del dominio Global Catalog — risolve il problema.
- **Perché le altre sono errate:**
  - **B:** `EU-DC01` è anch'esso un Global Catalog (stesso problema) e `-Force` esegue un *Seize* non necessario visto che `EU-DC02` è online.
  - **C:** Rimuovere il GC da tutti i DC impedirebbe il logon tramite UPN e la risoluzione dei gruppi universali.
  - **D:** UGMC serve solo per la cache dei gruppi universali al logon in siti senza GC, non risolve l'aggiornamento dei riferimenti phantom.
</details>

---

### Domanda 2 (AZ-800 — Identità Ibrida & Microsoft Entra Connect)
Un'azienda ha acquisito una società controllata. Ora dispone di **due foreste Active Directory on-premises separate (`alpha.local` e `beta.local`)** situate in due reti fisicamente isolate **senza alcuna connettività di rete né trust tra loro**. Entrambe le foreste devono sincronizzare i propri utenti verso un **unico tenant Microsoft Entra ID** minimizzando l'infrastruttura server e i costi operativi. Quale soluzione devi implementare?

- **A)** Un singolo server Microsoft Entra Connect Sync nella foresta `alpha.local` configurato per raggiungere `beta.local`
- **B)** Due istanze separate di Microsoft Entra Connect Sync (una in `alpha.local` e una in `beta.local`) in modalità Staging Mode
- **C)** **Microsoft Entra Connect Cloud Sync** con almeno un Provisioning Agent installato in ciascuna foresta (`alpha.local` e `beta.local`)
- **D)** Microsoft Entra Domain Services con trust bidirezionale verso entrambe le foreste

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: C**

- **Spiegazione:** **Microsoft Entra Connect Cloud Sync** è progettato esattamente per sincronizzare **foreste AD disconnesse** (senza connettività di rete tra loro) verso lo stesso tenant Entra ID. I Provisioning Agent leggeri comunicano solo in uscita (HTTPS 443) verso Entra ID, dove risiede il motore di orchestrazione.
- **Perché le altre sono errate:**
  - **A:** Entra Connect Sync classico richiede raggiungibilità di rete diretta dal server di sync verso tutti i DC delle foreste da sincronizzare.
  - **B:** Un server in *Staging Mode* non esporta alcuna modifica verso Entra ID; inoltre, due server Entra Connect Sync attivi verso lo stesso tenant sono supportati solo in topologie molto specifiche con partizionamento rigido, non come soluzione più leggera rispetto a Cloud Sync.
  - **D:** Entra Domain Services non sincronizza utenti da AD DS verso Entra ID (fa il contrario: da Entra ID verso Entra DS) e non supporta trust bidirezionali.
</details>

---

### Domanda 3 (AZ-800 — Group Policy Loopback & Security Filtering)
Hai configurato una GPO chiamata `RDS-Lockdown` collegata alla OU `OU=RDSH-Servers` che contiene i server Remote Desktop Session Host. Nella GPO hai configurato diverse restrizioni sotto **User Configuration** (es. blocco Pannello di Controllo). Vuoi che **solo** queste restrizioni vengano applicate agli utenti quando accedono ai server RDSH, ignorando completamente le GPO utente della loro OU di origine, e vuoi limitare la GPO solo al gruppo AD `RDS_Users`. Dopo aver rimosso `Authenticated Users` dal Security Filtering e aggiunto `RDS_Users`, la GPO non viene applicata a nessuno. Quali **due** configurazioni sono necessarie?

- **A)** Impostare *User Group Policy loopback processing mode* su **Replace** nella GPO `RDS-Lockdown`
- **B)** Impostare *User Group Policy loopback processing mode* su **Merge** nella GPO `RDS-Lockdown`
- **C)** Aggiungere `Domain Computers` (o `Authenticated Users`) con permesso **Read** (senza *Apply Group Policy*) nella scheda *Delegation* della GPO
- **D)** Abilitare *Block Inheritance* sulla OU degli utenti

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A e C**

- **Spiegazione:**
  1. Per ignorare le GPO utente originarie e applicare solo le *User Configuration* legate alla OU del computer RDSH, occorre **Loopback Processing in modalità Replace** (**A**).
  2. Dalla patch di sicurezza **MS16-072**, Windows scarica anche le User GPO utilizzando il contesto di sicurezza dell'account **Computer**. Rimuovendo `Authenticated Users` dal Security Filtering si toglie al computer il permesso di leggere la GPO: occorre riaggiungere `Domain Computers` (o `Authenticated Users`) con permesso **Read** nella scheda *Delegation* (**C**).
- **Perché le altre sono errate:**
  - **B:** *Merge* combina le GPO dell'utente con quelle del computer, violando il requisito di ignorare le GPO utente originarie.
  - **D:** *Block Inheritance* sulla OU utenti bloccherebbe le GPO ereditate dal dominio, non le GPO collegate direttamente alla OU utenti stessa, e non applica le GPO dei server RDSH.
</details>

---

### Domanda 4 (AZ-800 — Hyper-V Nested Virtualization & SET)
Stai distribuendo un host Hyper-V Windows Server 2022 (`HV01`) dotato di due schede di rete fisiche identiche da 10 GbE (`NIC1` e `NIC2`). Devi:
1. Aggregare `NIC1` e `NIC2` in un Virtual Switch External supportato su Windows Server 2022.
2. Configurare una VM `LAB-HOST` su `HV01` affinché possa ospitare a sua volta VM Hyper-V annidate capaci di comunicare con la rete fisica aziendale.

Quale sequenza di cmdlet PowerShell soddisfa entrambi i requisiti?

- **A)** Creare un team LBFO con `New-NetLbfoTeam`, collegarlo a `New-VMSwitch`, e abilitare `Set-VMProcessor -ExposeVirtualizationExtensions $true`
- **B)** Creare un vSwitch con `New-VMSwitch -Name "vSwitch-SET" -NetAdapterName "NIC1","NIC2" -EnableEmbeddedTeaming $true`, disabilitare Dynamic Memory su `LAB-HOST`, eseguire `Set-VMProcessor -VMName "LAB-HOST" -ExposeVirtualizationExtensions $true` e `Set-VMNetworkAdapter -VMName "LAB-HOST" -MacAddressSpoofing On`
- **C)** Creare un vSwitch Private con `-EnableEmbeddedTeaming $true` e abilitare SR-IOV sulla VM `LAB-HOST`
- **D)** Abilitare Dynamic Memory su `LAB-HOST` e impostare `-EnableIov $true` sul Virtual Switch

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione:** Su Windows Server 2022 il teaming LBFO collegato a un Hyper-V Virtual Switch non è più supportato: si deve usare **Switch Embedded Teaming (SET)** (`-EnableEmbeddedTeaming $true`). Per la **Nested Virtualization** con comunicazione esterna delle VM interne sono obbligatori: esporre le estensioni CPU (`-ExposeVirtualizationExtensions $true`), disabilitare Dynamic Memory (o Startup = Minimum) e abilitare **`-MacAddressSpoofing On`** sulla vNIC della VM host (altrimenti il vSwitch esterno blocca i pacchetti con MAC sorgente delle VM interne).
- **Perché le altre sono errate:**
  - **A:** LBFO su Hyper-V vSwitch è deprecato/rimosso in WS 2022 e manca `MacAddressSpoofing On`.
  - **C:** Un vSwitch Private non permette comunicazione con la rete fisica.
  - **D:** Dynamic Memory va disabilitato per Nested Virtualization.
</details>

---

### Domanda 5 (AZ-800 — Windows Containers Isolation)
Il tuo host container esegue **Windows Server 2022 (Build 20348)**. Il team di sviluppo ti consegna un'immagine container legacy basata su **Windows Server 2019 (LTSC2019)** che non può essere ricompilata. Quando provi ad avviarla con `docker run`, ottieni un errore di incompatibilità della versione del sistema operativo. Come risolvi il problema sull'host esistente?

- **A)** Avviare il container aggiungendo il parametro `--isolation=process`
- **B)** Avviare il container aggiungendo il parametro `--isolation=hyperv` (dopo aver installato il ruolo Hyper-V sull'host)
- **C)** Cambiare il driver di rete del container da `nat` a `transparent`
- **D)** Eseguire il downgrade dell'host a Windows Server 2016

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione:** In modalità **Process Isolation** (default su Windows Server), il container condivide il kernel dell'host e richiede compatibilità stretta di build. Con **Hyper-V Isolation** (`--isolation=hyperv`), il container viene eseguito dentro una Utility VM isolata con un proprio kernel compatibile, consentendo a un host **Windows Server 2022** di eseguire senza problemi immagini **Windows Server 2019**.
- **Perché le altre sono errate:**
  - **A:** `process` è già il default e causa l'errore di mismatch kernel.
  - **C:** Il driver di rete non ha alcun effetto sulla compatibilità del kernel.
  - **D:** Non necessario e controproducente (e un host 2016 non eseguirebbe comunque immagini 2019).
</details>

---

### Domanda 6 (AZ-800 — Networking Ibrido: Azure Extended Network)
Stai migrando in Azure un'applicazione ERP legacy ospitata su 3 VM on-premises nella subnet `192.168.50.0/24`. L'applicazione ha gli indirizzi IP statici codificati (*hardcoded*) nel binario compilato e nei file di configurazione di decine di partner esterni, quindi durante la fase di migrazione **le VM spostate in Azure devono mantenere esattamente gli stessi IP della subnet `192.168.50.0/24`** mentre altri server rimangono nella stessa subnet on-premises. Quale tecnologia Microsoft devi configurare?

- **A)** Azure Site-to-Site VPN con BGP abilitato
- **B)** Azure ExpressRoute con Private Peering
- **C)** **Azure Extended Network** orchestrata tramite Windows Admin Center
- **D)** Azure DNS Private Resolver con Forwarding Ruleset

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: C**

- **Spiegazione:** **Azure Extended Network** (configurabile da Windows Admin Center) crea un tunnel **VXLAN Layer 2** tra on-premises e Azure, permettendo di estendere una subnet IP esistente nel cloud e mantenere **gli stessi indirizzi IP privati** durante la migrazione graduale di workload con IP hardcoded.
- **Perché le altre sono errate:**
  - **A e B:** Sia S2S VPN che ExpressRoute operano a Layer 3 e **vietano** la sovrapposizione di indirizzi IP tra subnet on-premises e VNet Azure.
  - **D:** Risolve nomi DNS, non indirizzi IP hardcoded.
</details>

---

### Domanda 7 (AZ-800 — Azure File Sync & Cloud Tiering)
Un File Server on-premises (`FS01`) ha un volume `D:\` da 2 TB quasi pieno (95% utilizzato). Hai configurato **Azure File Sync** registrando `FS01` in un Storage Sync Service e creando un Sync Group con Cloud Endpoint `share-dati` e Server Endpoint `D:\Dati`. Hai abilitato **Cloud Tiering** con *Volume Free Space Policy = 25%*. Due eventi si verificano:
1. Un amministratore carica un nuovo file `budget.xlsx` direttamente nella Azure File Share dal portale Azure e si lamenta che dopo 10 minuti il file non è ancora visibile su `FS01`.
2. Vuoi aggiungere un secondo Server Endpoint su `FS01` puntando a `C:\Archivio` con Cloud Tiering attivo.

Quale affermazione è **corretta** riguardo a questi due punti?

- **A)** 1) Eseguire `Invoke-AzStorageSyncChangeDetection` per rilevare subito il file dal cloud (altrimenti avviene ogni 24 ore); 2) Cloud Tiering **non è supportato** sul volume di sistema `C:\`
- **B)** 1) Riavviare il servizio DFS-R su `FS01`; 2) Cloud Tiering su `C:\` richiede solo l'installazione di Data Deduplication
- **C)** 1) Il file apparirà automaticamente entro 15 minuti; 2) Un server può avere al massimo 1 Server Endpoint per Storage Sync Service
- **D)** 1) Caricare file direttamente su Azure File Share non è supportato con Azure File Sync; 2) Spostare il volume di sistema su ReFS

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** Le modifiche fatte **direttamente** sulla Azure File Share (bypassando i Server Endpoint) vengono rilevate dal job *Cloud Change Detection* una volta ogni **24 ore**; per forzare la sincronizzazione immediata si esegue il cmdlet PowerShell **`Invoke-AzStorageSyncChangeDetection`**. Inoltre, **Cloud Tiering non è supportato sul volume di sistema (`C:\`)** (e Azure File Sync richiede NTFS, non ReFS).
- **Perché le altre sono errate:**
  - **B:** DFS-R non c'entra con Azure File Sync (anzi è incompatibile sulla stessa cartella).
  - **C:** Il polling cloud è 24 ore (non 15 min) e un server può ospitare fino a 30 Server Endpoint (in Sync Group diversi).
  - **D:** Il caricamento diretto sulla Azure File Share è supportato, e Azure File Sync non supporta ReFS sui Server Endpoint.
</details>

---

## Parte II — Esame AZ-801 (Domande 8–15)

### Domanda 8 (AZ-801 — Windows LAPS & Protected Users)
Devi mettere in sicurezza gli account amministrativi di un dominio Active Directory (DFL **Windows Server 2016**):
- Requisito 1: Gestire automaticamente password univoche per l'account `Administrator` locale su 400 server membri, salvandole **crittografate in Active Directory** e permettendone la lettura solo al gruppo `Server_Admins`.
- Requisito 2: Impedire che gli account dei `Domain Admins` possano autenticarsi tramite NTLM, delegare credenziali Kerberos o mantenere TGT rinnovabili oltre le 4 ore.

Quale combinazione di soluzioni devi implementare?

- **A)** Legacy Microsoft LAPS + inserire `Domain Admins` in `Protected Users`
- **B)** **Windows LAPS** (con `Update-LapsADSchema` e policy *Enable password encryption* abilitata) + inserire gli account dei Domain Admin nel gruppo **`Protected Users`**
- **C)** Group Managed Service Account (gMSA) per gli Administrator locali + Authentication Policy Silo
- **D)** Windows LAPS su Entra ID + disabilitare Kerberos sui Domain Controller

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione:** **Windows LAPS** (nativo) supporta la **crittografia delle password in AD DS** (`msLAPS-EncryptedPassword`) quando il DFL è almeno **Windows Server 2016** (a differenza del vecchio Microsoft LAPS legacy che salvava la password in chiaro in `ms-Mcs-AdmPwd`). L'inserimento degli utenti umani Domain Admin nel gruppo **`Protected Users`** applica esattamente tutte le restrizioni richieste (blocco NTLM, blocco Kerberos delegation, TGT max 4 ore non rinnovabile, solo AES).
- **Perché le altre sono errate:**
  - **A:** Legacy Microsoft LAPS non supporta la crittografia delle password in AD DS.
  - **C:** I gMSA sono account di servizio di dominio, non gestiscono la password dell'account `Administrator` locale.
  - **D:** Disabilitare Kerberos romperebbe AD DS.
</details>

---

### Domanda 9 (AZ-801 — Just Enough Administration / JEA)
Devi delegare agli operatori del gruppo `CONTOSO\IIS_Operators` la possibilità di eseguire **esclusivamente** il cmdlet `Restart-WebAppPool` su un server IIS Windows Server 2022 (`WEB01`), senza renderli membri del gruppo `Administrators` locale e registrando tutti i comandi eseguiti. Quali file devi creare su `WEB01` prima di eseguire `Register-PSSessionConfiguration`?

- **A)** Un file `.psrc` con `VisibleCmdlets = 'Restart-WebAppPool'` e un file `.pssc` con `SessionType = 'RestrictedRemoteServer'`, `RunAsVirtualAccount = $true`, `TranscriptDirectory` e `RoleDefinitions` mappato su `CONTOSO\IIS_Operators`
- **B)** Solo un file `.pssc` contenente `VisibleCmdlets = 'Restart-WebAppPool'` e `SessionType = 'Default'`
- **C)** Una policy WDAC (`.cip`) collegata a una GPO utente per `CONTOSO\IIS_Operators`
- **D)** Una regola AppLocker per PowerShell + delega `Log on as a service`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** **JEA** richiede la coppia: **Role Capability File (`.psrc`)** per definire i cmdlet visibili (`VisibleCmdlets`) e **Session Configuration File (`.pssc`)** con `SessionType = 'RestrictedRemoteServer'`, `RunAsVirtualAccount = $true` (per elevare temporaneamente i privilegi senza dare Local Admin), `TranscriptDirectory` (per audit) e `RoleDefinitions` (mapping gruppo AD -> ruolo `.psrc`).
- **Perché le altre sono errate:**
  - **B:** `VisibleCmdlets` appartiene al `.psrc` (non al `.pssc`), e `SessionType = 'Default'` espone tutti i cmdlet PowerShell.
  - **C e D:** WDAC e AppLocker non concedono privilegi elevati a utenti non amministratori per riavviare Application Pool IIS.
</details>

---

### Domanda 10 (AZ-801 — WDAC vs AppLocker & Defender for Cloud)
Un'azienda gestisce 50 server Windows Server 2022 on-premises collegati ad **Azure Arc** e 20 VM Windows su Azure. Ha due esigenze distinte:
1. Sui server on-premises critici Tier 0 vuole bloccare qualsiasi binario o **driver kernel non firmato**, impedendo anche a un eventuale **Local Administrator compromesso** di aggirare il blocco.
2. Sulle 20 VM Azure vuole abilitare **Just-In-Time (JIT) VM Access** e **File Integrity Monitoring (FIM)**.

Quali tecnologie soddisfano esattamente i due requisiti?

- **A)** 1) AppLocker in modalità Enforce; 2) Microsoft Defender for Servers Plan 1
- **B)** 1) **Windows Defender Application Control (WDAC)**; 2) **Microsoft Defender for Servers Plan 2**
- **C)** 1) Controlled Folder Access; 2) Microsoft Sentinel
- **D)** 1) BitLocker con TPM 2.0; 2) Azure Bastion

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione:** Solo **WDAC** opera in **kernel-mode** (bloccando driver non firmati) e non è aggirabile da un Local Administrator (a differenza di AppLocker che opera in user-mode). Per **JIT VM Access** e **File Integrity Monitoring (FIM)** è obbligatorio **Microsoft Defender for Servers Plan 2** (Plan 1 include solo Defender for Endpoint e vulnerability management).
- **Perché le altre sono errate:**
  - **A:** AppLocker non controlla driver kernel e Plan 1 non include JIT né FIM.
  - **C:** Controlled Folder Access protegge cartelle da modifiche ransomware, non blocca driver kernel; Sentinel è un SIEM, non fornisce JIT VM Access.
  - **D:** BitLocker crittografa i dischi a riposo, non fa application control; Azure Bastion non fornisce FIM.
</details>

---

### Domanda 11 (AZ-801 — WSFC Quorum, Stretch Cluster e Storage Replica)
**Case Study (Fabrikam):** Devi progettare un **Stretch Failover Cluster** di 4 nodi Windows Server 2022 Datacenter distribuiti equamente tra due datacenter: **Sito A** (2 nodi) e **Sito B** (2 nodi). La connessione dedicata tra Sito A e Sito B ha una latenza RTT costante di **2,4 ms** e banda 10 Gbps. L'azienda **non possiede un terzo datacenter on-premises**, ma ha una sottoscrizione Azure raggiungibile da entrambi i siti. Requisiti:
- Zero perdita di dati (**RPO = 0**) e **failover automatico** in caso di perdita completa del Sito A.
- Costo minimo per il Witness del Quorum.

Quale architettura devi configurare?

- **A)** Storage Replica **sincrona** + **Azure Cloud Witness**
- **B)** Storage Replica **asincrona** + Disk Witness su SAN nel Sito A
- **C)** Storage Replica **sincrona** + File Share Witness su un server nel Sito B
- **D)** DFS Replication (DFS-R) + Node Majority senza Witness

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** Poiché la latenza RTT è **2,4 ms (<= 5 ms)**, è supportata **Storage Replica sincrona**, che garantisce **RPO = 0** e **failover automatico** in uno Stretch Cluster. Avendo un numero pari di nodi equamente divisi (2 + 2) senza un 3° sito on-prem, l'**Azure Cloud Witness** funge da terzo sito imparziale a costo quasi zero (un piccolo Azure Blob Storage), permettendo al Sito B di raggiungere 3 voti su 5 (maggioranza) se il Sito A muore.
- **Perché le altre sono errate:**
  - **B:** La replica asincrona non garantisce RPO = 0 né failover automatico; inoltre un Disk Witness nel Sito A morirebbe insieme al Sito A.
  - **C:** Mettere il File Share Witness nel Sito B darebbe al Sito B 3 voti: se cadesse il Sito B, il Sito A (solo 2 voti) si spegnerebbe comunque (single point of failure asimmetrico).
  - **D:** DFS-R non è supportato per failover cluster storage né garantisce RPO = 0; Node Majority 2+2 senza Witness non sopravvive alla perdita di un sito (2 su 4 non è maggioranza!).
</details>

---

### Domanda 12 (AZ-801 — Disaster Recovery: Azure Backup & Azure Site Recovery)
Nel tuo datacenter on-premises hai:
- 10 VM **VMware vSphere** che eseguono applicazioni critiche e devono poter fare failover verso Azure in caso di disastro del datacenter con un **RPO inferiore a 5 minuti** e ordine di avvio automatizzato (prima DC, poi DB, poi App).
- 1 server fisico Windows Server 2022 con **SQL Server 2022** che richiede backup giornalieri application-aware con retention di 5 anni in Azure e ripristino rapido locale (D2D2C).

Quale combinazione di componenti devi distribuire?

- **A)** ASR Provider sugli host ESXi + MARS Agent sul server SQL
- **B)** **Azure Site Recovery (ASR) con Replication Appliance + Mobility Service** nelle 10 VM VMware e un **Recovery Plan**; **Microsoft Azure Backup Server (MABS)** per il server SQL Server
- **C)** Hyper-V Replica verso Azure + Azure VM Backup
- **D)** Storage Migration Service + Azure File Sync

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione:** Per replicare VM **VMware** con ASR verso Azure sono obbligatori la **ASR Replication Appliance** on-premises e il **Mobility Service** installato nei guest VMware; l'ordine di avvio (DC -> DB -> App) è gestito tramite **Recovery Plan**. Per il backup application-aware di **SQL Server on-premises** con copia locale + retention cloud a lungo termine (D2D2C) serve **MABS (Microsoft Azure Backup Server)** (MARS Agent non supporta SQL Server!).
- **Perché le altre sono errate:**
  - **A:** L'ASR Provider si installa solo su host Hyper-V (non su ESXi), e MARS Agent non supporta backup application-aware di SQL Server.
  - **C:** Hyper-V Replica non funziona su VMware e Azure VM Backup protegge solo VM già in Azure.
  - **D:** Sono strumenti di migrazione e file caching, non soluzioni di DR/Backup SQL.
</details>

---

### Domanda 13 (AZ-801 — Migrazione File Server & Azure Migrate)
Devi eseguire due progetti di migrazione:
1. Migrare un File Server Windows Server 2012 R2 (`FS-LEGACY`, IP `10.1.2.10`) verso un nuovo Windows Server 2022 (`FS-NEW`) **senza modificare il nome UNC (`\\FS-LEGACY\Share`) né l'indirizzo IP** utilizzato da script legacy.
2. Valutare e migrare 40 VM **Hyper-V** on-premises verso Azure IaaS calcolando le dimensioni delle Azure VM in base al consumo reale di CPU/RAM degli ultimi 14 giorni, **senza installare agenti all'interno delle 40 VM**.

Quali strumenti utilizzi?

- **A)** 1) Robocopy + cambio manuale record DNS; 2) Azure Site Recovery con Mobility Service
- **B)** 1) **Storage Migration Service (SMS)** con fase di **Cutover**; 2) **Azure Migrate** con **Azure Migrate Appliance (agentless)** e Assessment **Performance-based**
- **C)** 1) Azure File Sync; 2) Azure Migrate Agent-based
- **D)** 1) DFS-R; 2) Web Deploy (`msdeploy.exe`)

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione:** **Storage Migration Service (SMS)** automatizza inventario, copia dati/ACL/share e **Cutover** (trasferendo automaticamente nome AD e IP dal vecchio al nuovo server). **Azure Migrate** per Hyper-V utilizza l'**Azure Migrate Appliance** in modalità **agentless** (comunica con gli host Hyper-V, nessun agente nei guest) e l'assessment **Performance-based** dimensiona le VM Azure sull'utilizzo effettivo raccolto nel periodo di osservazione.
- **Perché le altre sono errate:**
  - **A:** Robocopy non trasferisce l'identità IP/nome del server né le share SMB; ASR Mobility Service è agent-based e non fa sizing assessment.
  - **C:** Azure File Sync non esegue il cutover dell'identità/IP del vecchio server; l'approccio agent-based viola il vincolo "senza installare agenti nei guest".
  - **D:** Web Deploy migra siti IIS, non VM Hyper-V.
</details>

---

### Domanda 14 (AZ-801 — Monitoraggio Ibrido: AMA, DCR e KQL)
Hai eseguito l'onboarding di 60 server Windows Server 2022 on-premises su **Azure Arc**. Devi raccogliere **solo** gli eventi di sicurezza critici (`EventID == 4625` e `EventID == 4740`) in un Log Analytics Workspace per ridurre al minimo i costi di ingestione, e creare una query per individuare gli account con più di 5 tentativi di logon falliti nell'ultima ora. Quale architettura e query KQL devi usare?

- **A)** Installare il Log Analytics Agent (MMA) e raccogliere tutto il log Security; query `Event | where EventID == 4625`
- **B)** Installare l'**Azure Monitor Agent (AMA)** tramite estensione Azure Arc, creare una **Data Collection Rule (DCR)** con filtro **XPath** per gli Event ID `4625` e `4740`, e interrogare la tabella **`SecurityEvent`** con `summarize count() by TargetAccount | where count_ > 5`
- **C)** Abilitare solo Boot Diagnostics su Azure Arc e interrogare la tabella `Heartbeat`
- **D)** Configurare Performance Monitor (PerfMon) con Data Collector Set locale su ciascun server

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: B**

- **Spiegazione:** **Azure Monitor Agent (AMA)** combinato con **Data Collection Rules (DCR)** consente il filtraggio lato agente tramite **XPath queries** (es. `Security!*[System[(EventID=4625 or EventID=4740)]]`), evitando di pagare per l'ingestione di milioni di eventi inutili. Gli eventi del Windows Security Event Log vengono scritti nella tabella **`SecurityEvent`** in Log Analytics.
- **Perché le altre sono errate:**
  - **A:** MMA è deprecato e non supporta il filtraggio granulare XPath per DCR; inoltre gli eventi di sicurezza stanno in `SecurityEvent`, non in `Event`.
  - **C:** Boot Diagnostics è per VM Azure (non Azure Arc) e `Heartbeat` traccia solo la disponibilità dell'agente.
  - **D:** PerfMon raccoglie contatori prestazionali locali, non eventi di sicurezza centralizzati in Log Analytics.
</details>

---

### Domanda 15 (AZ-801 — Troubleshooting AD Replication & Failover Cluster)
Un amministratore segnala due incidenti distinti:
1. Dopo un'interruzione di rete tra due sedi, alcuni nuovi utenti creati su `DC01` non compaiono su `DC02`. Devi ottenere immediatamente un riepilogo dello stato di replica dell'intera foresta e poi forzare la sincronizzazione di tutte le partizioni tra i DC.
2. Un nodo di un Failover Cluster (`NODE02`) è andato improvvisamente in stato *Down* 20 minuti fa e devi estrarre i log diagnostici consolidati dell'ultima ora in formato orario locale per l'analisi della causa radice.

Quali comandi esatti devi eseguire?

- **A)** 1) `repadmin /replsummary` e `repadmin /syncall /AdeP`; 2) `Get-ClusterLog -TimeSpan 60 -UseLocalTime`
- **B)** 1) `gpresult /r` e `gpupdate /force`; 2) `Test-Cluster -Node NODE02`
- **C)** 1) `netdom query fsmo`; 2) `Get-EventLog -LogName Cluster`
- **D)** 1) `bcdedit /enum all`; 2) `Repair-ClusterSharedVolume`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:**
  1. **`repadmin /replsummary`** fornisce il riepilogo immediato degli errori e dei ritardi di replica su tutti i DC della foresta; **`repadmin /syncall /AdeP`** forza la sincronizzazione di tutte le partizioni (`A`), identificando i server per DN (`d`), attraversando i confini di sito (`e`) in modalità Push (`P`).
  2. **`Get-ClusterLog -TimeSpan 60 -UseLocalTime`** genera il file `Cluster.log` diagnostico per gli ultimi 60 minuti convertendo i timestamp da UTC all'orario locale del server.
- **Perché le altre sono errate:**
  - **B:** `gpresult`/`gpupdate` riguardano le GPO; `Test-Cluster` esegue validazione hardware/rete, non estrae i log di un incidente passato.
  - **C:** `netdom query fsmo` elenca solo i ruoli FSMO; non esiste un Event Log classico chiamato semplicemente `Cluster` (si usa `Microsoft-Windows-FailoverClustering/Operational` o `Get-ClusterLog`).
  - **D:** `bcdedit` riguarda il boot OS, non la replica AD.
</details>

---

## Parte III — Scenari Avanzati, PBQ e Troubleshooting (Domande 16–23)

### Domanda 16 (AZ-800 — PBQ Sequenza Operativa: Migrazione SYSVOL da FRS a DFSR)
Stai aggiornando un'infrastruttura Active Directory legacy composta da Domain Controller Windows Server 2012 R2. Quando esegui `Install-ADDSDomainController` su un nuovo server **Windows Server 2022**, il controllo prerequisiti fallisce segnalando che il dominio utilizza ancora **File Replication Service (FRS)** per la replica di SYSVOL. Devi migrare SYSVOL a **DFSR** senza downtime. Quale sequenza esatta di comandi/stati devi eseguire sul PDC Emulator (verificando la convergenza con `dfsrmig /getmigrationstate` dopo ogni passaggio)?

- **A)** `dfsrmig /setglobalstate 1` (Prepared) -> `dfsrmig /setglobalstate 2` (Redirected) -> `dfsrmig /setglobalstate 3` (Eliminated)
- **B)** `dfsrmig /setglobalstate 3` (Eliminated) direttamente per accelerare la migrazione
- **C)** `adprep /forestprep` -> `adprep /domainprep` -> `repadmin /syncall /AdeP`
- **D)** Arrestare il servizio `NtFrs` su tutti i DC e avviare `DFSR` tramite `Set-Service`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** Windows Server 2019 e 2022 **non supportano più FRS** per SYSVOL. La migrazione a DFSR tramite `dfsrmig` deve seguire rigorosamente la macchina a stati: `0` (Start) -> **`1` (Prepared)** -> **`2` (Redirected)** -> **`3` (Eliminated)**, attendendo dopo ogni transizione che `dfsrmig /getmigrationstate` confermi che tutti i DC hanno raggiunto lo stato target.
- **Perché le altre sono errate:**
  - **B:** Non è consigliato/supportato saltare gli stati intermedi in produzione senza verificare la convergenza (lo stato 3 è irreversibile!).
  - **C:** `adprep` prepara lo schema/dominio ma non migra SYSVOL da FRS a DFSR.
  - **D:** Modificare manualmente i servizi corrompe la replica SYSVOL e blocca le GPO.
</details>

---

### Domanda 17 (AZ-800 — Case Study: AD Sites, DC Locator e RODC PRP)
Una filiale remota utilizza la subnet `10.50.0.0/24` e ospita un **Read-Only Domain Controller (`BR-RODC01`)**. Gli amministratori rilevano due problemi:
1. Nel file `%SystemRoot%\debug\netlogon.log` dei DC della sede centrale compaiono centinaia di righe `NO_CLIENT_SITE` per IP in `10.50.0.0/24` e i client della filiale si autenticano lentamente sulla WAN.
2. Durante una breve caduta del link WAN, gli utenti del gruppo `Branch_Users` non riescono ad autenticarsi su `BR-RODC01`, sebbene abbiano già effettuato il logon in precedenza.

Quale combinazione di azioni risolve entrambi i problemi rispettando il principio del minimo privilegio?

- **A)** 1) Creare l'oggetto Subnet `10.50.0.0/24` in *AD Sites and Services* e associarlo al sito della filiale; 2) Aggiungere `Branch_Users` alla lista **Allowed** della *Password Replication Policy (PRP)* di `BR-RODC01` (e fare pre-populate delle credenziali)
- **B)** 1) Disabilitare il servizio Netlogon sui DC centrali; 2) Aggiungere `Domain Users` e `Domain Admins` alla lista Allowed della PRP di `BR-RODC01`
- **C)** 1) Creare una zona DNS Secondaria su `BR-RODC01`; 2) Convertire `BR-RODC01` in Global Catalog senza modificare la PRP
- **D)** 1) Aumentare il costo del Site Link; 2) Abilitare Universal Group Membership Caching (UGMC)

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** L'evento `NO_CLIENT_SITE` indica che la subnet `10.50.0.0/24` non è mappata ad alcun Sito AD, quindi il **DC Locator** indirizza i client a DC casuali sulla WAN. Per il secondo problema, un RODC di default **non mette in cache alcuna password**: occorre aggiungere esplicitamente `Branch_Users` alla lista *Allowed* della **Password Replication Policy (PRP)** (mantenendo gli account privilegiati nella lista *Denied*).
- **Perché le altre sono errate:**
  - **B:** Aggiungere `Domain Admins` alla lista Allowed della PRP viola gravemente la sicurezza (compromissione totale in caso di furto dell'RODC).
  - **C:** Il Global Catalog non memorizza in cache le password degli utenti su un RODC.
  - **D:** UGMC memorizza solo l'appartenenza ai gruppi universali, non le credenziali/hash delle password; il costo del Site Link non risolve una subnet mancante.
</details>

---

### Domanda 18 (AZ-800 — Storage Spaces Direct S2D & SOFS vs General-Use File Server)
Devi progettare due soluzioni storage su Windows Server 2022:
1. Un cluster iperconvergente **Storage Spaces Direct (S2D)** a **3 nodi** che tolleri fino a **2 guasti simultanei** (es. 1 nodo + 1 disco).
2. Un File Server in alta disponibilità su Failover Cluster dedicato alle **home directory aziendali di 1.200 utenti**, con obbligo di applicare **FSRM File Screening** (blocco file `.mp3`/`.exe`) e **FSRM Quotas**.

Quale architettura soddisfa entrambi i requisiti?

- **A)** 1) Cluster S2D a 3 nodi Windows Server **Datacenter** con controller **HBA pass-through** (no RAID hardware) e volume **Three-Way Mirror**; 2) **File Server for General Use** (Active-Passive)
- **B)** 1) Cluster S2D a 3 nodi Windows Server Standard con RAID-5 hardware e Dual Parity; 2) Scale-Out File Server (SOFS) su CSV
- **C)** 1) Cluster S2D a 3 nodi Datacenter con Two-Way Mirror; 2) Scale-Out File Server (SOFS) con FSRM abilitato
- **D)** 1) Cluster S2D a 3 nodi con Disk Witness su SAN; 2) DFS-R su SOFS

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** **S2D** richiede **Windows Server Datacenter**, dischi locali su controller **HBA pass-through** (mai RAID hardware), e su **3 nodi** usa **Three-Way Mirror** per sopravvivere a 2 guasti simultanei (Dual Parity richiede almeno 4 nodi). Per le home directory con **FSRM Quotas/File Screening**, occorre obbligatoriamente **File Server for General Use** (Active-Passive), perché **SOFS non supporta FSRM né DFS-R**.
- **Perché le altre sono errate:**
  - **B:** S2D non è disponibile in Windows Server Standard, non supporta RAID hardware, Dual Parity richiede 4+ nodi, e SOFS non supporta FSRM.
  - **C:** Two-Way Mirror tollera solo 1 guasto (non 2) e SOFS non supporta FSRM.
  - **D:** S2D non usa Disk Witness su SAN (usa File Share Witness o Cloud Witness) e DFS-R non è supportato su SOFS.
</details>

---

### Domanda 19 (AZ-800 — Hybrid DNS Private Resolver & Seamless SSO)
La tua azienda ha una VNet Azure connessa al datacenter on-premises tramite S2S VPN. Devi soddisfare due requisiti:
1. Permettere sia alle VM Azure di risolvere il dominio AD on-prem `corp.contoso.com`, sia ai server on-prem di risolvere le **Azure Private DNS Zones** (`privatelink.blob.core.windows.net`), **senza distribuire né mantenere VM DNS IaaS in Azure**.
2. Abilitare l'accesso trasparente (SSO) verso Microsoft Entra ID dai PC aziendali in intranet utilizzando Microsoft Entra Connect con **PHS**, senza distribuire AD FS.

Quali componenti devi configurare?

- **A)** 1) **Azure DNS Private Resolver** con **Inbound Endpoint** (target dei Conditional Forwarder on-prem) e **Outbound Endpoint + DNS Forwarding Ruleset** (verso i DNS AD on-prem); 2) **Seamless Single Sign-On (Seamless SSO)** con GPO *Intranet Zone* per `https://autologon.microsoftazuread-sso.com`
- **B)** 1) Due VM Windows Server DNS su Azure in Availability Set; 2) Pass-Through Authentication senza Seamless SSO
- **C)** 1) Azure Extended Network; 2) Microsoft Entra Domain Services
- **D)** 1) Solo Azure Private DNS Zone linkata alla VNet; 2) GlobalNames Zone in AD DS

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** **Azure DNS Private Resolver** è il servizio PaaS gestito (zero VM da patchare) che risolve il DNS ibrido bidirezionale tramite *Inbound Endpoint* (on-prem -> Azure Private DNS) e *Outbound Endpoint + Forwarding Ruleset* (Azure -> DNS AD on-prem). **Seamless SSO** funziona con PHS (o PTA) tramite l'account computer `AZUREADSSOACC$` e richiede che i browser client considerino `https://autologon.microsoftazuread-sso.com` nella zona *Local Intranet* (valore GPO `1`) per inviare il ticket Kerberos automaticamente.
- **Perché le altre sono errate:**
  - **B:** Viola il vincolo "senza mantenere VM DNS IaaS" e PTA da solo non fornisce SSO trasparente sul browser.
  - **C:** Azure Extended Network estende subnet L2, non risolve DNS; Entra DS non fornisce Seamless SSO verso Entra ID.
  - **D:** Una Private DNS Zone linkata alla VNet non è interrogabile direttamente da on-premises senza un Inbound Endpoint/forwarder.
</details>

---

### Domanda 20 (AZ-801 — Troubleshooting PBQ: JEA Double-Hop & RBCD Cross-Domain)
Devi risolvere due problemi di delega e amministrazione sicura:
1. Hai creato un endpoint **JEA** su `MGMT01` con `RunAsVirtualAccount = $true` per permettere agli operatori `HelpDesk` di eseguire `Unlock-ADAccount` verso Active Directory. Quando gli operatori si connettono e lanciano il cmdlet, ricevono **Access Denied** perché il Virtual Account locale non ha permessi di rete in AD DS.
2. Un server web `WEB01` (nel dominio `app.contoso.com`) deve delegare l'identità Kerberos degli utenti verso `SQL01` (nel dominio `data.contoso.com`), ma il team DBA non possiede privilegi di `Domain Admin` in `app.contoso.com`.

Quali **due** soluzioni risolutive devi implementare?

- **A)** 1) Sostituire `RunAsVirtualAccount` nel file `.pssc` con un **Group Managed Service Account (`GroupManagedServiceAccount`)** autorizzato in AD DS; 2) Configurare **Resource-Based Constrained Delegation (RBCD)** sull'oggetto computer **`SQL01`** (`Set-ADComputer -Identity SQL01 -PrincipalsAllowedToDelegateToAccount`)
- **B)** 1) Aggiungere gli operatori `HelpDesk` a `Domain Admins`; 2) Abilitare Unconstrained Delegation su `WEB01`
- **C)** 1) Aggiungere `VisibleExternalCommands = 'ntdsutil.exe'` nel file `.psrc`; 2) Configurare Constrained Delegation (KCD) classica su `WEB01`
- **D)** 1) Impostare `SessionType = 'Default'` nel file `.pssc`; 2) Inserire `SQL01$` nel gruppo `Protected Users`

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:**
  1. Un *Virtual Account* JEA ha privilegi locali su `MGMT01`, ma quando contatta risorse di rete remote (come AD DS) si presenta come account computer `MGMT01$` (che non ha deleghe di sblocco utenti). Configurando **`GroupManagedServiceAccount`** nel file `.pssc` (al posto di `RunAsVirtualAccount`), la sessione JEA si autentica in rete con un'identità gMSA di dominio con i soli permessi delegati necessari.
  2. **RBCD** è l'unica delega Kerberos che funziona **cross-domain** e si configura sull'oggetto computer **destinazione (`SQL01`)**, senza richiedere privilegi di `Domain Admin` sul dominio del front-end.
- **Perché le altre sono errate:**
  - **B:** Viola il minimo privilegio e Unconstrained Delegation è una vulnerabilità critica.
  - **C:** KCD classica non funziona cross-domain e richiede `Domain Admin` nel dominio del front-end.
  - **D:** `SessionType = 'Default'` rompe il confinamento JEA; mai inserire account computer o di servizio in `Protected Users`.
</details>

---

### Domanda 21 (AZ-801 — Disaster Recovery PBQ: Stretch Cluster Force Quorum)
Un **Stretch Failover Cluster** a 4 nodi (`NODE-A1`, `NODE-A2` nel Sito A; `NODE-B1`, `NODE-B2` nel Sito B) utilizza **Azure Cloud Witness** (totale 5 voti). Un grave incidente interrompe simultaneamente l'alimentazione del **Sito A** e la connettività Internet verso **Azure Cloud Witness**. I due nodi superstiti nel Sito B hanno solo **2 voti su 5**, quindi il servizio `ClusSvc` si arresta per mancanza di quorum. Hai confermato che il Sito A resterà spento per almeno 24 ore e devi ripristinare immediatamente i servizi nel Sito B. Quale sequenza PowerShell esegui su `NODE-B1`?

- **A)** `Stop-Service ClusSvc -Force` -> `Start-ClusterNode -Name NODE-B1 -FixQuorum` -> impostare `(Get-ClusterNode NODE-A1).NodeWeight = 0` e `(Get-ClusterNode NODE-A2).NodeWeight = 0` -> `Start-ClusterNode -Name NODE-B2`
- **B)** `Repair-ClusterSharedVolume -Force` -> `Restart-Computer -Force` su entrambi i nodi del Sito B
- **C)** `Remove-Cluster -Force` su `NODE-B1` e ricreazione completa del cluster con `New-Cluster`
- **D)** `Set-ClusterQuorum -NoWitness` mentre `ClusSvc` è spento

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** In una perdita catastrofica di quorum (2 voti su 5), la procedura ufficiale Microsoft è **Force Quorum**: si avvia un singolo nodo sano con **`Start-ClusterNode -Name NODE-B1 -FixQuorum`** (equivalente a `net start clussvc /fq`), si azzerano i voti (`NodeWeight = 0`) dei nodi del sito distrutto per prevenire conflitti e stabilizzare la nuova maggioranza, e infine si avvia `NODE-B2`.
- **Perché le altre sono errate:**
  - **B:** Un riavvio normale non fa raggiungere la maggioranza dei voti (resta 2 su 5 -> servizio arrestato).
  - **C:** Distruggere il cluster cancellerebbe tutta la configurazione di ruoli, reti e CSV.
  - **D:** `Set-ClusterQuorum` richiede che il servizio cluster sia già online con quorum attivo.
</details>

---

### Domanda 22 (AZ-801 — Troubleshooting AD Replication: Error 8614 & USN Rollback Event 2095)
Durante un'ispezione di emergenza sulla foresta Active Directory riscontri due problemi simultanei:
- `DC03` (virtualizzato su un hypervisor legacy privo di VM-GenerationID) è stato ripristinato da una vecchia snapshot di 10 giorni fa; ora registra **Event ID 2095 (USN Rollback)** e ha sospeso la replica in ingresso/uscita.
- `DC04` è rimasto spento in un datacenter secondario per **210 giorni** (oltre il *Tombstone Lifetime* di 180 giorni); al riavvio `repadmin /showrepl` riporta **Error 8614**.

Qual è l'unica procedura di ripristino supportata da Microsoft per entrambi i Domain Controller?

- **A)** Eseguire **demote forzato** (`Uninstall-ADDSDomainController -ForceRemoval`) su `DC03` e `DC04`, completare il **Metadata Cleanup** in AD DS, e ri-promuoverli come nuovi DC puliti
- **B)** Eseguire `repadmin /syncall /AdeP` seguito da `dcdiag /fix` su `DC03` e `DC04`
- **C)** Trasferire tutti i ruoli FSMO su `DC03` e riavviare il servizio `NTDS`
- **D)** Impostare il valore di registro `Strict Replication Consistency = 0` su tutti gli altri DC sani della foresta

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:** Sia l'**USN Rollback (Event ID 2095)** sia il superamento del **Tombstone Lifetime (Error 8614)** indicano che il database `ntds.dit` di quei DC è divergente e può introdurre **lingering objects** o buchi di replica permanenti. L'unica remediation pulita e supportata è rimuoverli forzatamente (`Uninstall-ADDSDomainController -ForceRemoval`), eseguire il **Metadata Cleanup** (rimozione oggetti NTDS/computer residui) e ri-promuoverli (o ripristinare `DC03` da un **System State Backup** valido invece che da snapshot).
- **Perché le altre sono errate:**
  - **B:** `repadmin /syncall` fallirà sempre finché il DC è in quarantena USN Rollback o oltre TSL.
  - **C:** Spostare i ruoli FSMO su un DC corrotto aggraverebbe il disastro.
  - **D:** Disabilitare `Strict Replication Consistency` sui DC sani causerebbe la propagazione di oggetti fantasma (*lingering objects*) nell'intera foresta.
</details>

---

### Domanda 23 (AZ-801 — Troubleshooting PBQ: Azure VM Repair BCD & Windows LAPS DSRM)
Devi affrontare due attività critiche:
1. Una VM Windows Server 2022 su Azure (`VM-ERP01` nel resource group `RG-Prod`) fallisce il boot dopo una manutenzione; lo screenshot di **Boot Diagnostics** mostra l'errore **`0xc000000f` (Boot Configuration Data corrotto)** e RDP è irraggiungibile. Devi riparare il BCD offline nel modo più automatizzato possibile via Azure CLI.
2. Il CISO richiede che le password **DSRM (Directory Services Restore Mode)** di tutti i Domain Controller scrivibili (DFL Windows Server 2016) siano ruotate periodicamente e salvate **crittografate** in Active Directory.

Quale combinazione di strumenti/comandi devi usare?

- **A)** 1) `az vm repair create -g RG-Prod -n VM-ERP01` -> `az vm repair run --run-id win-fix-bcd --run-on-repair` -> `az vm repair restore`; 2) **Windows LAPS** con policy GPO *Enable password encryption* + *Enable password backup for DSRM accounts* e `Set-LapsADComputerSelfPermission` sulla OU `Domain Controllers`
- **B)** 1) Eseguire `bcdboot` direttamente tramite Azure Run Command sulla VM spenta; 2) Legacy Microsoft LAPS su `OU=Domain Controllers`
- **C)** 1) Ridimensionare la VM Azure a uno SKU più grande; 2) Inserire l'account DSRM nel gruppo `Protected Users`
- **D)** 1) Abilitare JIT VM Access su `VM-ERP01`; 2) Configurare un gMSA come password DSRM

<details>
<summary>Mostra Soluzione e Spiegazione</summary>

**Risposta Corretta: A**

- **Spiegazione:**
  1. Quando una Azure VM non completa il boot OS (errore BCD `0xc000000f`), l'agente VM non parte (quindi Run Command non funziona). Il flusso ufficiale automatizzato è **`az vm repair create`** (crea una Repair VM montando lo snapshot del disco OS guasto), **`az vm repair run --run-id win-fix-bcd`** (ricostruisce il BCD offline) e **`az vm repair restore`** (scambia il disco riparato).
  2. **Windows LAPS** (nativo) supporta il backup e la rotazione crittografata della password **DSRM** sui DC scrivibili (con DFL >= 2016), previa delega `Set-LapsADComputerSelfPermission` sulla OU `Domain Controllers`.
- **Perché le altre sono errate:**
  - **B:** Azure Run Command richiede che l'OS e l'Azure VM Agent siano avviati; Legacy LAPS non supporta DSRM né encryption AD DS.
  - **C:** Il resize della VM non ripara un file BCD corrotto; DSRM è un account SAM locale del DC, non un account di dominio inseribile in `Protected Users`.
  - **D:** JIT apre porte NSG (inutile se l'OS non fa boot); un gMSA non può sostituire la password DSRM locale.
</details>
