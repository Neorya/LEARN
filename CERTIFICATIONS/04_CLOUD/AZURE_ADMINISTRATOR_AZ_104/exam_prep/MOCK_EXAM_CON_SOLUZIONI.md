# Mock Exam — Microsoft Certified: Azure Administrator Associate (AZ-104)

> **Istruzioni**: 26 domande a scenario realistiche in stile AZ-104 distribuite su tutti i 5 domini ufficiali (incluse 8 domande avanzate PBQ/Troubleshooting/Case Study dalla 19 alla 26). Tempo consigliato: **50 minuti**. Apri `<details>` dopo aver scelto la tua risposta per leggere l'analisi completa di tutte le 4 opzioni.

---

### Domanda 1 — Impedire la Creazione di Risorse Fuori dall'UE Anche agli Owner
Un'azienda con 5 Subscription Azure deve impedire che **chiunque — inclusi gli utenti con ruolo `Owner`** — possa distribuire risorse al di fuori delle Region `westeurope` e `northeurope`. Quale soluzione applicare a livello di Management Group?

- **A)** Rimuovere il ruolo `Owner` a tutti gli utenti e assegnare `Contributor`.
- **B)** Assegnare una **Azure Policy** built-in (*Allowed locations*) con effetto `Deny` sul Management Group padre.
- **C)** Applicare un Resource Lock di tipo `ReadOnly` su ogni Subscription.
- **D)** Creare un ruolo Custom RBAC con `NotActions` sulle altre Region.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **Azure Policy** con effetto `Deny` valuta le proprietà delle risorse (come `location`) e si applica a **tutti gli utenti, inclusi gli Owner**, ereditandosi dal Management Group a tutte le 5 Subscription.
  - **Perché A è sbagliata**: Anche `Contributor` può creare risorse in qualsiasi Region.
  - **Perché C è sbagliata**: Un Lock `ReadOnly` bloccherebbe qualsiasi creazione o modifica in *tutte* le Region (incluse quelle europee).
  - **Perché D è sbagliata**: Azure RBAC controlla le *azioni* (es. creare VM), non le proprietà specifiche come la Region geografica.

</details>

---

### Domanda 2 — Ereditarietà Automatica dei Tag dal Resource Group
Un amministratore applica il tag `CostCenter: IT-01` al Resource Group `rg-prod`, ma nota che le nuove VM e gli Storage Account creati al suo interno **non** ricevono automaticamente il tag. Come forzare l'ereditarietà automatica del tag?

- **A)** Abilitare l'opzione *Tag Inheritance* nelle proprietà del Resource Group.
- **B)** Assegnare la **Azure Policy** built-in **`Inherit a tag from the resource group`** (effetto `Modify`) con una Managed Identity e lanciare un Remediation Task per le risorse esistenti.
- **C)** Applicare un Resource Lock `CanNotDelete` sul Resource Group.
- **D)** Spostare le risorse in un altro Resource Group.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: In Azure i tag **non vengono mai ereditati automaticamente** dal Resource Group alle risorse figlie. L'unico modo nativo per automatizzare l'ereditarietà è tramite **Azure Policy** con effetto `Modify` (`Inherit a tag from the resource group`).
  - **Perché A è sbagliata**: Non esiste alcuna opzione nativa di *Tag Inheritance* sul Resource Group.
  - **Perché C e D sono sbagliate**: Lock e spostamento risorse non propagano i tag.

</details>

---

### Domanda 3 — Licenza per Gruppi Dinamici in Microsoft Entra ID
Un amministratore vuole creare un Security Group in Microsoft Entra ID che aggiunga automaticamente tutti gli utenti con attributo `Department = "Sales"` (*Dynamic User membership*). Nel portale l'opzione `Dynamic User` risulta disabilitata. Qual è il prerequisito mancante?

- **A)** Licenza **Microsoft Entra ID P1** (o P2).
- **B)** Ruolo Azure RBAC `Owner` sulla Subscription.
- **C)** Un Azure Key Vault nella stessa Region.
- **D)** Abilitare Azure Bastion sul Tenant.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Le regole di appartenenza dinamica (*Dynamic User / Dynamic Device groups*) in Microsoft Entra ID richiedono una licenza **Entra ID P1 o P2** (non disponibili nel tier Free).
  - **Perché B, C e D sono sbagliate**: I gruppi sono oggetti della directory Entra ID, indipendenti da RBAC di Subscription, Key Vault o Bastion.

</details>

---

### Domanda 4 — Revocare un Token SAS Prima della Scadenza
Un'applicazione partner accede temporaneamente a un container Blob tramite un **Service SAS** con validità 30 giorni. Dopo 5 giorni la collaborazione termina e devi **revocare immediatamente quel singolo SAS** senza impattare altri partner che usano altri SAS generati dallo stesso Storage Account. Cosa avresti dovuto configurare alla creazione?

- **A)** Generare un Account SAS invece di un Service SAS.
- **B)** Associare il Service SAS a una **Stored Access Policy** sul container (per poter eliminare o modificare la policy revocando istantaneamente solo quel SAS).
- **C)** Cambiare il tier dei blob da Hot a Cool.
- **D)** Abilitare Soft Delete per i Blob.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Un token SAS ad-hoc firmato con Account Key non è revocabile singolarmente senza rigenerare l'Account Key (che invaliderebbe tutti gli altri SAS). Associandolo a una **Stored Access Policy**, puoi revocarlo istantaneamente modificando o cancellando la policy.
  - **Perché A è sbagliata**: Gli Account SAS non supportano nemmeno le Stored Access Policies.
  - **Perché C e D sono sbagliate**: Non influenzano la validità di un token SAS.

</details>

---

### Domanda 5 — Ripristino Rapido di un Blob in Archive Tier
Un file critico da 4 GB si trova nel tier **Archive** di Azure Blob Storage e deve essere scaricato con urgenza entro 1 ora. Cosa deve fare l'amministratore?

- **A)** Scaricare direttamente il file con AzCopy.
- **B)** Avviare la **Rehydration** cambiando il tier del blob da Archive a Hot o Cool selezionando la priorità **`High`** (completamento tipico < 1 ora per blob < 10 GB).
- **C)** Cambiare la ridondanza dello Storage Account da LRS a RA-GRS.
- **D)** Copiare il blob in un altro container mantenendo il tier Archive.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: I blob in **Archive** sono **offline** e non leggibili direttamente. Devono essere prima sottoposti a **Rehydration** verso un tier online (Hot/Cool). Con priorità **High**, i blob < 10 GB vengono reidratati in meno di 1 ora (Standard richiede fino a 15 ore).
  - **Perché A è sbagliata**: Tentare di scaricare un blob in Archive restituisce errore `BlobArchived`.
  - **Perché C e D sono sbagliate**: Non portano il blob in stato online.

</details>

---

### Domanda 6 — Ridondanza Storage con Protezione AZ + Lettura Secondaria DR
Un'applicazione finanziaria richiede che lo Storage Account tolleri il guasto di un'intera Availability Zone nella Region primaria e consenta all'applicazione di **continuare a leggere i dati dalla Paired Region secondaria** anche prima di un failover formale. Quale ridondanza scegliere?

- **A)** LRS
- **B)** ZRS
- **C)** GZRS
- **D)** **RA-GZRS** (Read-Access Geo-Zone-Redundant Storage)

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: D**
  - **Perché D è corretta**: **RA-GZRS** combina protezione su **3 Availability Zones** nella Region primaria (Zone-Redundant) + replica geografica nella Paired Region + **accesso in lettura** tramite endpoint secondario (`-secondary`) anche senza failover.
  - **Perché A e B sono sbagliate**: Non hanno alcuna replica in una Region secondaria.
  - **Perché C è sbagliata**: GZRS replica nella Region secondaria ma **non** consente letture dall'endpoint secondario finché non viene eseguito un failover.

</details>

---

### Domanda 7 — Deployment Slots su Azure App Service
Un team gestisce una Web App su un **Azure App Service Plan Basic (B1)** e vuole creare uno slot di `staging` per fare deploy blue/green a zero downtime. Nel portale il pulsante *Add Slot* è disabilitato. Come risolvere al minor costo?

- **A)** Effettuare lo **Scale-Up** dell'App Service Plan da Basic (B1) a **Standard (S1)**.
- **B)** Effettuare lo **Scale-Out** dell'App Service Plan B1 da 1 a 3 istanze.
- **C)** Abilitare *Always On* sull'App Service Plan B1.
- **D)** Migrare la Web App su un App Service Plan Free (F1).

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: I **Deployment Slots** sono supportati solo a partire dal tier **Standard (S1)** (fino a 5 slot), Premium (fino a 20) e Isolated. Occorre quindi fare **Scale-Up** (cambio tier) a S1.
  - **Perché B è sbagliata**: Scale-Out aumenta solo il numero di istanze sullo stesso tier B1, che continua a non supportare gli slot.
  - **Perché C e D sono sbagliate**: Non abilitano i Deployment Slots.

</details>

---

### Domanda 8 — ARM Template Deployment Mode `Complete`
Un Resource Group `rg-app` contiene già una VNet (`vnet-prod`) e una VM (`vm-db`). Un amministratore esegue un deployment ARM Template in modalità **`Complete`** che dichiara *solo* un nuovo Storage Account (`stapp01`). Cosa succede alle risorse nel Resource Group?

- **A)** Viene creato `stapp01` e `vnet-prod` e `vm-db` rimangono intatti.
- **B)** Viene creato `stapp01` e sia **`vnet-prod` sia `vm-db` vengono eliminati**.
- **C)** Il deployment fallisce perché il Resource Group non è vuoto.
- **D)** `vnet-prod` e `vm-db` vengono messi in stato `ReadOnly`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: In modalità **`Complete`**, Azure Resource Manager **elimina tutte le risorse esistenti nel Resource Group che non sono specificate nel template**. La modalità sicura di default è `Incremental`.
  - **Perché A è sbagliata**: Descrive la modalità `Incremental`, non `Complete`.
  - **Perché C e D sono sbagliate**: Il deployment procede e cancella le risorse non dichiarate.

</details>

---

### Domanda 9 — Accesso RDP/SSH Privato Senza IP Pubblici
Un'azienda ha 15 VM Windows e Linux nella VNet `vnet-prod` senza indirizzi IP pubblici e vuole permettere agli amministratori di collegarsi via RDP/SSH direttamente dal browser del Portale Azure tramite HTTPS (443). Quale subnet è obbligatoria per distribuire **Azure Bastion**?

- **A)** Una subnet chiamata esattamente **`AzureBastionSubnet`** con prefisso minimo **`/26`**.
- **B)** Una subnet chiamata `GatewaySubnet` con prefisso `/29`.
- **C)** Qualsiasi subnet esistente con almeno `/28`.
- **D)** Una subnet chiamata `BastionSubnet` con prefisso `/27`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Azure Bastion richiede obbligatoriamente una subnet dedicata nella VNet chiamata esattamente **`AzureBastionSubnet`** con dimensione minima **`/26`** (64 indirizzi IP).
  - **Perché B è sbagliata**: `GatewaySubnet` è riservata a VPN Gateway ed ExpressRoute Gateway.
  - **Perché C e D sono sbagliate**: Nome o prefisso errati impediscono la creazione di Azure Bastion.

</details>

---

### Domanda 10 — Routing Transitivo Hub-and-Spoke in Azure
Hai tre VNet: `VNet-Hub`, `VNet-Spoke1` e `VNet-Spoke2`. Hai configurato il VNet Peering tra Hub↔Spoke1 e Hub↔Spoke2, ma le VM in Spoke1 non riescono a raggiungere le VM in Spoke2. Perché e come risolvere mantenendo l'ispezione del traffico nell'Hub?

- **A)** Il VNet Peering **non è transitivo**; distribuire **Azure Firewall** (o NVA con **IP Forwarding** abilitato) in `VNet-Hub` e associare **User-Defined Routes (UDR)** alle subnet degli Spoke con Next Hop verso l'IP privato del firewall.
- **B)** Abilitare *Allow Forwarded Traffic* senza firewall né UDR.
- **C)** Spostare le tre VNet nello stesso Resource Group.
- **D)** Creare una Private DNS Zone collegata a `VNet-Hub`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Il VNet Peering in Azure **non è transitivo**. Per instradare traffico Spoke1 ↔ Spoke2 passando dall'Hub servono un **Azure Firewall / NVA** (con IP Forwarding sulla NIC) nell'Hub e **UDR (Route Tables)** sulle subnet degli Spoke che instradano il CIDR dell'altro Spoke verso l'IP del firewall.
  - **Perché B è sbagliata**: Senza UDR e senza NVA/Firewall nell'Hub, il traffico non viene instradato tra gli Spoke.
  - **Perché C e D sono sbagliate**: Resource Group e DNS non abilitano il routing L3 transitivo.

</details>

---

### Domanda 11 — Standard Load Balancer Non Instrada Traffico
Un amministratore distribuisce un **Azure Load Balancer (Standard SKU)** pubblico davanti a 2 VM Linux con Nginx funzionante sulla porta 80. La Health Probe è configurata su HTTP 80, ma il Load Balancer non inoltra alcun traffico e le probe risultano fallite. Le VM non hanno alcun NSG associato. Qual è la causa?

- **A)** Lo **Standard Load Balancer è *secure by default***: richiede obbligatoriamente un **NSG** associato alle NIC o alla subnet delle VM backend con una regola Inbound Allow per la porta 80 (e AzureLoadBalancer).
- **B)** Standard Load Balancer supporta solo HTTPS porta 443.
- **C)** Le VM devono avere ciascuna un IP pubblico di tipo Basic.
- **D)** Bisogna passare allo SKU Basic Load Balancer.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: A differenza del vecchio Basic SKU, lo **Standard Load Balancer** è chiuso per default (*secure by default*). Senza un **NSG** che consenta esplicitamente il traffico verso le porte backend, tutto il traffico in ingresso viene bloccato.
  - **Perché B è sbagliata**: Standard LB è Layer 4 (TCP/UDP) e supporta qualunque porta, inclusa la 80.
  - **Perché C e D sono sbagliate**: Le VM dietro Standard LB non richiedono IP pubblici (e Basic LB è deprecato).

</details>

---

### Domanda 12 — Scelta del Load Balancer per Path-Based Routing + WAF
Un'applicazione web regionale in `westeurope` richiede il routing basato sul path URL (`/api/*` verso il pool API, `/images/*` verso il pool Media), terminazione SSL/TLS e protezione **Web Application Firewall (WAF)** contro SQL Injection. Quale servizio scegliere?

- **A)** Azure Load Balancer (Standard).
- **B)** **Azure Application Gateway (v2 con WAF)**.
- **C)** Azure Traffic Manager.
- **D)** Azure Bastion.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **Azure Application Gateway** è il bilanciatore regionale **Layer 7 (HTTP/HTTPS)** con supporto nativo per URL path-based routing, SSL offloading e **WAF integrato**.
  - **Perché A è sbagliata**: Azure Load Balancer opera a Layer 4 (TCP/UDP) e non ispeziona path URL né offre WAF.
  - **Perché C è sbagliata**: Traffic Manager è un servizio DNS globale, non un reverse proxy L7 con path routing e WAF.
  - **Perché D è sbagliata**: Bastion serve solo per accesso RDP/SSH amministrativo.

</details>

---

### Domanda 13 — Backup di una VM in Un'Altra Region
Hai una VM `vm-erp-01` nella Region `westeurope` e un Recovery Services Vault `rsv-north` nella Region `northeurope`. Quando provi ad abilitare il backup di `vm-erp-01` dentro `rsv-north`, la VM non compare nell'elenco. Perché?

- **A)** Un **Recovery Services Vault deve trovarsi nella stessa Region** della VM da proteggere (`westeurope`).
- **B)** Manca una Managed Identity sulla VM.
- **C)** Bisogna prima installare l'agente MARS sulla VM Azure.
- **D)** La VM deve essere spenta (*Deallocated*) per apparire nel Vault.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Azure Backup impone che il **Recovery Services Vault sia nella stessa Region** della VM Azure da sottoporre a backup. Per avere copie nella Paired Region (`northeurope`), abilita la ridondanza **GRS** sul Vault in `westeurope`.
  - **Perché B, C e D sono sbagliate**: Le VM Azure usano l'estensione VM Snapshot nativa (non MARS) e possono essere protette a caldo da un Vault nella stessa Region.

</details>

---

### Domanda 14 — Ridondanza Recovery Services Vault Non Modificabile
Dopo aver configurato il backup di 10 VM in un Recovery Services Vault con ridondanza **GRS**, il management chiede di cambiare lo storage del Vault in **LRS** per risparmiare sui costi. Nel portale l'opzione di modifica è disabilitata (*grigia*). Qual è la procedura corretta?

- **A)** La ridondanza del Vault può essere modificata **solo prima** di registrare qualsiasi elemento di backup; creare un **nuovo Recovery Services Vault** impostato subito su **LRS** e spostarvi i nuovi backup (oppure arrestare/rimuovere tutti gli item e disabilitare Soft Delete prima di cambiare).
- **B)** Eseguire il resize delle 10 VM.
- **C)** Abilitare Cross-Region Restore sul Vault esistente.
- **D)** Applicare una Azure Policy di tipo `Modify` sul Vault.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Una volta protetto anche un solo elemento in un Recovery Services Vault, l'impostazione di ridondanza (LRS/ZRS/GRS) viene bloccata. La pratica pulita è creare un nuovo Vault configurato subito su **LRS**.
  - **Perché B, C e D sono sbagliate**: Non sbloccano la modifica della ridondanza su un Vault già popolato.

</details>

---

### Domanda 15 — Test di Disaster Recovery con Azure Site Recovery
Un'azienda usa **Azure Site Recovery (ASR)** per replicare 12 VM critiche da `westeurope` a `northeurope`. Il team deve eseguire un'esercitazione trimestrale di Disaster Recovery per verificare l'avvio delle applicazioni **senza interrompere la produzione né impattare la replica in corso**. Quale operazione eseguire?

- **A)** Eseguire un **Test Failover** in ASR selezionando una **VNet di test isolata** in `northeurope`, verificare le VM e poi eseguire *Cleanup test failover*.
- **B)** Eseguire un Planned Failover in produzione e poi fare Failback la sera.
- **C)** Eliminare la replica e ripristinare un backup di Azure Backup.
- **D)** Spegnere le 12 VM in `westeurope` per forzare un failover automatico.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **Test Failover** in ASR crea copie temporanee delle VM nella Region secondaria collegate a una VNet isolata di test, permettendo la validazione completa del DR con **zero downtime** e **zero impatto** sulla replica attiva.
  - **Perché B, C e D sono sbagliate**: Causano downtime in produzione o distruggono la replica continua.

</details>

---

### Domanda 16 — Accesso Sicuro da VM a Key Vault Senza Password
Un'applicazione .NET in esecuzione su una singola Azure VM deve leggere certificati e stringhe di connessione da **Azure Key Vault**. Il team di sicurezza vieta di salvare Client Secret o password nei file di configurazione. Qual è la soluzione migliore?

- **A)** Abilitare una **System-Assigned Managed Identity** sulla VM e assegnarle il ruolo RBAC **`Key Vault Secrets User`** sul Key Vault.
- **B)** Salvare il Client Secret in un Azure Storage Account con Access Key.
- **C)** Assegnare il ruolo `Owner` all'utente che ha creato la VM.
- **D)** Abilitare Azure Disk Encryption sul disco OS.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Una **System-Assigned Managed Identity** autentica la VM verso Key Vault tramite token Entra ID gestiti automaticamente da Azure (zero segreti nel codice) e viene rimossa automaticamente se la VM viene eliminata; il ruolo `Key Vault Secrets User` applica il principio del privilegio minimo.
  - **Perché B è sbagliata**: Sposta semplicemente il segreto altrove con un'Access Key statica.
  - **Perché C e D sono sbagliate**: Non forniscono identità applicativa alla VM per leggere i segreti del Key Vault.

</details>

---

### Domanda 17 — Indirizzi IP Privati per Pod su AKS
Un team deve distribuire un cluster **Azure Kubernetes Service (AKS)** dove ogni singolo Pod deve ricevere un **indirizzo IP direttamente dalla subnet della VNet aziendale** affinché i firewall on-premises possano identificare e filtrare i singoli Pod senza NAT. Quale plugin di rete scegliere?

- **A)** Kubenet.
- **B)** **Azure CNI** (dimensionando opportunamente il CIDR della subnet per nodi + pod).
- **C)** Azure Bastion.
- **D)** Azure Traffic Manager.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Con **Azure CNI**, ogni Pod riceve un indirizzo IP reale della subnet della VNet, risultando direttamente instradabile da altre risorse VNet e on-premises senza NAT (a differenza di Kubenet che usa un CIDR overlay separato + UDR/NAT).
  - **Perché A è sbagliata**: Kubenet assegna IP da un range logico separato non visibile direttamente nella VNet senza NAT.
  - **Perché C e D sono sbagliate**: Non sono plugin di rete CNI per AKS.

</details>

---

### Domanda 18 — Diagnostica NSG su Pacchetto Bloccato
Una VM `vm-web-01` non riesce a connettersi sulla porta TCP 1433 a `vm-sql-01` nella stessa VNet. Vuoi sapere in pochi secondi quale specifica regola NSG (tra Subnet NSG e NIC NSG) sta bloccando il traffico. Quale strumento di **Azure Network Watcher** utilizzare?

- **A)** **IP Flow Verify**.
- **B)** Packet Capture.
- **C)** Azure Advisor.
- **D)** Activity Log.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **IP Flow Verify** di Network Watcher simula un pacchetto (IP sorgente, IP destinazione, porta, protocollo, direzione) e restituisce istantaneamente `Allowed` o `Denied` indicando **esattamente il nome della regola NSG** responsabile.
  - **Perché B è sbagliata**: Packet Capture cattura i pacchetti grezzi sull'interfaccia della VM (richiede estensione), molto più lento e non indica il nome della regola NSG.
  - **Perché C e D sono sbagliate**: Non diagnosticano regole NSG sui pacchetti di rete.

</details>

---

## Sezione Avanzata — Scenari Complessi, PBQ e Troubleshooting (Domande 19–26)

### Domanda 19 — Errore `403 AuthorizationPermissionMismatch` con Ruolo `Contributor` su Storage
Un amministratore con ruolo **`Contributor`** sull'intero Resource Group `rg-data` prova a elencare e scaricare i blob dello Storage Account `stprod01` tramite Azure CLI usando `az storage blob list --account-name stprod01 --container-name logs --auth-mode login`. Il comando fallisce con errore **`403 AuthorizationPermissionMismatch`**. Perché e come risolvere applicando il principio del privilegio minimo?

- **A)** `Contributor` concede solo permessi **Control Plane** (gestione risorsa) e non **Data Plane** sui blob via Entra ID; assegnare il ruolo **`Storage Blob Data Reader`** sullo Storage Account o sul container `logs`.
- **B)** Promuovere l'amministratore a `Owner` sullo Storage Account.
- **C)** Abilitare *Allow Blob anonymous access* sullo Storage Account.
- **D)** Cambiare la ridondanza dello Storage Account da LRS a ZRS.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: In Azure Storage i ruoli generici Control Plane (`Owner`, `Contributor`, `Reader`) **non includono `DataActions`** per accedere ai dati dei blob tramite Microsoft Entra ID (`--auth-mode login`). Per leggere i dati con privilegio minimo occorre assegnare **`Storage Blob Data Reader`**.
  - **Perché B è sbagliata**: Anche `Owner` non include `DataActions` sui blob (può solo assegnarsi un ruolo dati o leggere le Account Keys).
  - **Perché C è sbagliata**: Esporrebbe i dati pubblicamente violando il principio del privilegio minimo.
  - **Perché D è sbagliata**: La ridondanza non ha alcun effetto sulle autorizzazioni RBAC.

</details>

---

### Domanda 20 — PBQ: Fallimento Creazione Custom RBAC Role con `DataActions` su Management Group
Stai creando un Custom RBAC Role JSON per consentire a un team di sicurezza di leggere sia le configurazioni delle risorse (`Actions`) sia i contenuti dei blob (`DataActions`) in tutte le Subscription sotto il Management Group `mg-production`. Imposti:
```json
"DataActions": ["Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read"],
"AssignableScopes": ["/providers/Microsoft.Management/managementGroups/mg-production"]
```
Quando esegui `az role definition create`, Azure restituisce errore. Qual è la causa esatta?

- **A)** Un ruolo Custom RBAC che contiene **`DataActions`** non può avere un **Management Group** in `AssignableScopes`; devi elencare invece gli ID delle singole **Subscription** (o Resource Group).
- **B)** Il limite di ruoli custom per Tenant è 100 ed è stato superato.
- **C)** `Actions` e `DataActions` non possono mai coesistere nello stesso ruolo custom.
- **D)** Manca la proprietà `NotDataActions` obbligatoria con almeno una voce.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: È una limitazione esplicita e molto testata di Azure RBAC: se un ruolo custom definisce **`DataActions`** (o `NotDataActions`), **`AssignableScopes` non può includere un Management Group** (può includere solo Subscription, Resource Group o singole risorse).
  - **Perché B è sbagliata**: Il limite è **5.000** ruoli custom per Tenant Entra ID.
  - **Perché C è sbagliata**: `Actions` e `DataActions` possono tranquillamente coesistere nello stesso ruolo custom (purché lo scope non sia un Management Group).
  - **Perché D è sbagliata**: `NotDataActions` può essere una lista vuota `[]`.

</details>

---

### Domanda 21 — Case Study: Private Endpoint Storage Non Raggiungibile da On-Premises
Un'azienda ha configurato uno Storage Account `stfin01` con **`Public network access: Disabled`** e un **Private Endpoint** (`10.20.1.4`) nella VNet `vnet-hub`, collegata al datacenter on-premises tramite ExpressRoute. Le VM dentro `vnet-hub` accedono correttamente a `stfin01`, ma i server on-premises ricevono errore **HTTP 403** e `nslookup stfin01.blob.core.windows.net` da on-premises restituisce un **indirizzo IP pubblico**. Cosa manca?

- **A)** Configurare un **Conditional Forwarder** sul DNS on-premises per la zona `blob.core.windows.net` che inoltri le query verso un **Azure DNS Private Resolver** (o DNS forwarder) in `vnet-hub` collegata alla Private DNS Zone `privatelink.blob.core.windows.net`.
- **B)** Abilitare un **Service Endpoint** `Microsoft.Storage` su `GatewaySubnet`.
- **C)** Aggiungere gli IP privati on-premises nel Storage Firewall (*Selected networks*).
- **D)** Creare una Azure Policy `Deny` sui record DNS pubblici.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Le VM in `vnet-hub` usano Azure DNS (`168.63.129.16`) che risolve il CNAME `privatelink.blob.core.windows.net` sull'IP privato `10.20.1.4`. I server on-premises invece interrogano il DNS locale, che risolve l'IP pubblico dello Storage Account (bloccato da `Public network access: Disabled`). Serve inoltrare le query DNS da on-premises verso un **Azure DNS Private Resolver** (Inbound Endpoint) o DNS Forwarder in Azure.
  - **Perché B è sbagliata**: I Service Endpoints non funzionano da on-premises (né si configurano su `GatewaySubnet`).
  - **Perché C è sbagliata**: Lo Storage Firewall accetta solo IP pubblici o subnet Azure con Service Endpoint, e comunque l'accesso pubblico è completamente disabilitato.
  - **Perché D è sbagliata**: Azure Policy non modifica la risoluzione DNS on-premises.

</details>

---

### Domanda 22 — Troubleshooting: App Service Deployment Slot Swap Punta al Database Sbagliato
Un'applicazione web gira su **Azure App Service (Standard S1)** con uno slot `production` e uno slot `staging`. Dopo aver eseguito uno **Swap** da `staging` a `production`, gli utenti in produzione iniziano a vedere i dati di test del database di staging! Quale errore di configurazione ha causato il problema e come prevenirlo?

- **A)** La connection string del database non era contrassegnata come **`Deployment slot setting`** (sticky to slot): durante lo swap è stata quindi scambiata insieme al codice. Devi marcare la connection string come **Deployment slot setting** su entrambi gli slot.
- **B)** Lo SKU Standard S1 non supporta lo scambio atomico delle connection strings; occorre passare a Premium P1v3.
- **C)** Bisogna disabilitare *Always On* prima di eseguire lo swap.
- **D)** Occorre eseguire il deploy su due App Service Plan separati per evitare lo swap delle impostazioni.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Durante uno Swap su App Service, tutte le Application Settings e Connection Strings vengono **scambiate** tra gli slot *a meno che* non siano esplicitamente marcate come **`Deployment slot setting`** (impostazione *sticky* che rimane ancorata allo slot).
  - **Perché B è sbagliata**: Le Slot Settings funzionano identicamente su Standard, Premium e Isolated.
  - **Perché C e D sono sbagliate**: *Always On* aiuta il warm-up e i Deployment Slots appartengono sempre allo stesso App Service Plan.

</details>

---

### Domanda 23 — PBQ Calcolo CIDR: Subnet Exhaustion su AKS con Azure CNI
Devi distribuire un cluster **AKS** usando il plugin di rete **Azure CNI** con **5 nodi** e il valore predefinito di **`maxPods = 30`** per nodo (più 1 nodo di upgrade surge di default). Qual è la **subnet minima** necessaria per evitare errori di esaurimento IP durante gli upgrade del cluster?

- **A)** `/25` (128 IP totali)
- **B)** **`/24` (256 IP totali, 251 utilizzabili)**
- **C)** `/26` (64 IP totali)
- **D)** `/27` (32 IP totali)

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Con **Azure CNI**, la formula ufficiale Microsoft è `(N_nodi + 1 surge) * (1 + maxPods) + 5 IP riservati Azure`. Qui: `(5 + 1) * (1 + 30) = 6 * 31 = 186 IP` necessari (+ 5 riservati = **191 IP**). Una `/25` offre solo 123 IP utilizzabili (insufficiente!), quindi la subnet minima valida è una **`/24`** (251 IP utilizzabili).
  - **Perché A, C e D sono sbagliate**: Offrono rispettivamente 123, 59 e 27 IP utilizzabili, tutti insufficienti per 186 IP di nodi+pod.

</details>

---

### Domanda 24 — Troubleshooting: VM Dietro Standard Internal Load Balancer Senza Accesso Outbound
Un pool di 15 VM Linux si trova in una subnet privata dietro uno **Standard Internal Load Balancer** e nessuna VM ha un Public IP associato alla NIC. Le VM devono scaricare aggiornamenti di sicurezza da repository HTTPS su Internet ed effettuare migliaia di chiamate API esterne concorrenti senza incorrere in **SNAT port exhaustion**. Qual è la soluzione raccomandata da Microsoft?

- **A)** Associare un **Azure NAT Gateway** (con uno o più Standard Public IP) alla subnet delle VM.
- **B)** Assegnare un Basic Public IP a ciascuna delle 15 VM.
- **C)** Abilitare un Service Endpoint `Microsoft.Web` sulla subnet.
- **D)** Configurare un VNet Peering verso un'altra VNet vuota.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **Azure NAT Gateway** è la soluzione raccomandata per la connettività Outbound su Azure: ha la **massima precedenza** per il traffico in uscita della subnet, assegna dinamicamente fino a **64.512 porte SNAT per IP pubblico** (eliminando SNAT exhaustion) e mantiene le VM prive di IP pubblici esposti in ingresso.
  - **Perché B è sbagliata**: I Basic Public IP sono deprecati/incompatibili con Standard Load Balancer ed esporrebbero le VM in ingresso con scarsa gestibilità.
  - **Perché C e D sono sbagliate**: Non forniscono connettività Internet outbound né porte SNAT.

</details>

---

### Domanda 25 — Troubleshooting: Backup VM Fallito Dopo Lock `ReadOnly` + Soppressione Alert Notturni
Due problemi operativi si verificano nello stesso ambiente:
1. I backup notturni di Azure Backup sulle VM di `rg-erp` hanno iniziato a fallire subito dopo che un amministratore ha applicato un Resource Lock **`ReadOnly`** su `rg-erp`.
2. Durante la finestra di manutenzione domenicale (02:00–04:00), il team vuole silenziare le email degli alert di Azure Monitor senza disabilitare manualmente le 25 Alert Rules.

Quale combinazione risolve entrambi i problemi?

- **A)** Sostituire il Lock `ReadOnly` su `rg-erp` con **`CanNotDelete`** e creare una **Alert Processing Rule** con azione *Suppress notifications* schedulata domenica 02:00–04:00.
- **B)** Spostare le VM in un Recovery Services Vault in un'altra Region ed eliminare l'Action Group.
- **C)** Lasciare il Lock `ReadOnly` e installare l'agente MARS sulle VM Azure.
- **D)** Creare una Azure Policy `Deny` sugli Action Groups durante la domenica.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Un Resource Lock **`ReadOnly`** impedisce qualsiasi operazione `POST`/scrittura sulle risorse, rompendo gli snapshot/estensioni di Azure Backup; **`CanNotDelete`** protegge dalla cancellazione consentendo i backup. Le **Alert Processing Rules** sono lo strumento nativo di Azure Monitor per sopprimere notifiche in finestre di manutenzione pianificate senza toccare le singole Alert Rules.
  - **Perché B è sbagliata**: Il Vault deve stare nella stessa Region delle VM ed eliminare l'Action Group disattiverebbe gli alert per tutta la settimana.
  - **Perché C e D sono sbagliate**: MARS non sostituisce il backup IaaS VM nativo (né aggira un Lock `ReadOnly`) e Azure Policy non sopprime le notifiche di alert in runtime.

</details>

---

### Domanda 26 — PBQ: Raccolta Log Ibrida (AMA + DCR) e Query KQL per VM Silenti
Devi raccogliere Windows Event Logs specifici e contatori CPU da 40 Azure VM e 15 server on-premises gestiti con Azure Arc, inviando gli eventi di sicurezza a `law-sec` e le metriche performance a `law-ops`. Inoltre devi scrivere una query KQL per elencare solo le VM il cui **ultimo Heartbeat** risale a più di 15 minuti fa. Quale configurazione e query scegliere?

- **A)** Distribuire **Azure Monitor Agent (AMA)** + **Data Collection Rules (DCR)** multi-destinazione e usare la query:
  `Heartbeat | summarize LastHB = max(TimeGenerated) by Computer | where LastHB < ago(15m)`
- **B)** Installare il vecchio agente MMA/OMS (legacy) e usare `Perf | where TimeGenerated > ago(15m)`.
- **C)** Abilitare Activity Log Diagnostic Settings sulla Subscription e interrogare la tabella `AzureActivity`.
- **D)** Configurare Network Watcher IP Flow Verify con export su Log Analytics.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **AMA + DCR** è l'architettura moderna (obbligatoria in AZ-104) che supporta Azure VM e server Azure Arc permettendo di filtrare e instradare flussi diversi verso **più Log Analytics Workspace** (multi-homing granulare). La query KQL aggrega correttamente il `max(TimeGenerated)` per `Computer` sulla tabella `Heartbeat` e filtra quelli più vecchi di 15 minuti.
  - **Perché B è sbagliata**: MMA/OMS è deprecato/ritirato e `Perf | where TimeGenerated > ago(15m)` mostra le VM *attive*, non quelle silenti.
  - **Perché C e D sono sbagliate**: `AzureActivity` registra solo eventi Control Plane (non Heartbeat/EventLog del Guest OS) e IP Flow Verify diagnostica solo regole NSG.

</details>
