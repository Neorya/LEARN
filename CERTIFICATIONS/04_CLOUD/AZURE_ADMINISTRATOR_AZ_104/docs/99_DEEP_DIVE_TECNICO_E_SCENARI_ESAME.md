# Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting (AZ-104)

> **Scopo del documento**: Questo manuale avanzato raccoglie i dettagli tecnici di alto livello, le architetture interne, le configurazioni JSON/Bicep complete, i comandi Azure CLI/PowerShell esatti, le matrici decisionali *"Quando usare X vs Y"* e i playbook di troubleshooting passo-passo necessari per superare le domande più difficili (Case Study, Hot Area, Drag & Drop, Build List e Troubleshooting) dell'esame **Microsoft Certified: Azure Administrator Associate (AZ-104)**.

---

## 1. Architettura Enterprise Hub-and-Spoke AZ-104 (Diagramma ASCII)

Lo scenario più frequente nei **Case Study** AZ-104 combina rete Hub-and-Spoke, sicurezza Zero Trust (Private Endpoints + Private DNS), identità (Managed Identities), compute (VMSS/AKS/App Service) e continuità operativa (Backup + ASR).

```text
                       [ On-Premises Data Center ]
                            192.168.0.0/16
                                  │
                     IPsec S2S VPN / ExpressRoute
                                  │
                                  ▼
+===========================================================================+
|  VNet-Hub (10.0.0.0/16) — Region: westeurope                              |
|                                                                           |
|  +-----------------------+  +-----------------------+  +----------------+ |
|  | GatewaySubnet (/27)   |  | AzureFirewallSubnet   |  | AzureBastion   | |
|  | 10.0.0.0/27           |  | 10.0.1.0/26 (min /26) |  | Subnet (/26)   | |
|  | VPN/ER Gateway        |  | AzFW Private:10.0.1.4 |  | 10.0.2.0/26    | |
|  +-----------+-----------+  +-----------+-----------+  +----------------+ |
+==============|==========================|=================================+
               │  VNet Peering            │  VNet Peering
               │  Hub: AllowGatewayTransit│  Hub: AllowGatewayTransit
               │  Spoke: UseRemoteGateways│  Spoke: UseRemoteGateways
        ┌──────┴──────────────────────────┴──────┐
        ▼                                        ▼
+-------------------------------+    +-------------------------------------+
| VNet-Spoke1-App (10.10.0.0/16)|    | VNet-Spoke2-Data (10.20.0.0/16)     |
|                               |    |                                     |
| snet-agw (10.10.0.0/24)       |    | snet-pe (10.20.1.0/24)              |
|  └─ Application Gateway v2+WAF|    |  ├─ PE Storage (10.20.1.4)          |
|                               |    |  └─ PE KeyVault (10.20.1.5)         |
| snet-aks (10.10.1.0/24)       |    |                                     |
|  └─ AKS (Azure CNI, 3 AZ)     |    | snet-db (10.20.2.0/24)              |
|  └─ UDR: 0.0.0.0/0 ->10.0.1.4 |    |  └─ VM SQL (ASG-DB + NSG-DB)        |
|                               |    |  └─ UDR: 10.10.0.0/16 -> 10.0.1.4   |
| snet-appsvc (10.10.2.0/24)    |    |                                     |
|  └─ App Service VNet Integr.  |    | Private DNS Zones (VNet Linked):    |
|     (Delegation: ServerFarms) |    |  - privatelink.blob.core.windows.net|
+-------------------------------+    |  - privatelink.vaultcore.azure.net  |
                                     +-------------------------------------+
```

### Punti Architetturali Chiave da Ricordare all'Esame
1. **Spoke1 ↔ Spoke2 non comunicano tramite il solo peering**: servono **UDR** sulle subnet degli Spoke che puntano all'IP privato del Firewall (`10.0.1.4`, `NextHopType: VirtualAppliance`) e `Allow Forwarded Traffic` abilitato sui peering.
2. **Subnet Delegation per App Service VNet Integration**: richiede una subnet dedicata delegata a `Microsoft.Web/serverFarms` (almeno `/26` consigliato, `/28` minimo).
3. **Private Endpoint Subnet**: le regole NSG sulla subnet del Private Endpoint non vengono valutate di default a meno di abilitare `PrivateEndpointNetworkPolicies = Enabled` (e `PrivateLinkServiceNetworkPolicies` per i Private Link Services).

---

## 2. Internals e Protocolli Critici d'Esame

### 2.1 Managed Identity & Azure Instance Metadata Service (IMDS)
Come fa una Azure VM o un App Service a ottenere un token OAuth2 Entra ID senza segreti nel codice?

```text
[App su Azure VM]
       │  1. HTTP GET http://169.254.169.254/metadata/identity/oauth2/token
       │     ?api-version=2018-02-01&resource=https://storage.azure.com/
       │     Header: Metadata: true
       ▼
[IMDS Endpoint locale non instradabile (169.254.169.254)]
       │  2. Richiede token firmato a Microsoft Entra ID usando il certificato
       │     gestito internamente dalla piattaforma Azure per la Managed Identity
       ▼
[Microsoft Entra ID] ──► 3. Restituisce JWT Access Token (valido ~24h)
       │
       ▼
[App su Azure VM] ──► 4. Chiamata HTTPS a Storage/KeyVault con Bearer Token
                         (valutato da Azure RBAC DataActions!)
```

- **Verifica rapida da dentro una VM Linux**:
```bash
curl -s -H "Metadata:true" \
  "http://169.254.169.254/metadata/identity/oauth2/token?api-version=2018-02-01&resource=https://vault.azure.net" | jq .
```
- **Edge Case d'Esame**: Se una VM ha sia una **System-Assigned** sia una o più **User-Assigned Managed Identities**, la chiamata a IMDS **fallisce** se non specifichi esplicitamente `&client_id=<USER_ASSIGNED_CLIENT_ID>` (o `object_id` / `msi_res_id`)!

---

### 2.2 Azure Policy: Ordine di Valutazione Effetti e JSON Completo (`Modify` & `DeployIfNotExists`)

Quando una richiesta di creazione/aggiornamento risorsa arriva ad ARM, Azure Policy valuta gli effetti in questo **ordine rigoroso**:
1. **`Disabled`** (policy ignorata)
2. **`Append`** / **`Modify`** (modificano il payload della richiesta *prima* del salvataggio; `Modify` può anche aggiungere/rimuovere/aggiornare tag e proprietà su risorse esistenti tramite Remediation Task)
3. **`Deny`** (blocca immediatamente la richiesta con HTTP 403 se non conforme)
4. **`Audit`** (consente la richiesta ma registra un evento di non conformità nell'Activity Log / Policy Compliance)
5. **`AuditIfNotExists`** / **`DeployIfNotExists` (DINE)** (valutati *dopo* il completamento del deploy della risorsa principale; DINE esegue un template ARM secondario usando la **Managed Identity** dell'assegnazione della Policy!)

#### Esempio JSON Reale — Policy `Modify` (Ereditarietà Tag dal Resource Group)
```json
{
  "mode": "Indexed",
  "parameters": {
    "tagName": {
      "type": "String",
      "metadata": { "displayName": "Tag Name" }
    }
  },
  "policyRule": {
    "if": {
      "allOf": [
        {
          "field": "[concat('tags[', parameters('tagName'), ']')]",
          "exists": "false"
        },
        {
          "value": "[resourceGroup().tags[parameters('tagName')]]",
          "notEquals": ""
        }
      ]
    },
    "then": {
      "effect": "modify",
      "details": {
        "roleDefinitionIds": [
          "/providers/microsoft.authorization/roleDefinitions/4a9ae827-6dc8-4573-8ac7-8239d42aa03f"
        ],
        "operations": [
          {
            "operation": "add",
            "field": "[concat('tags[', parameters('tagName'), ']')]",
            "value": "[resourceGroup().tags[parameters('tagName')]]"
          }
        ]
      }
    }
  }
}
```
> **Nota critica su `mode`**:
> - `mode: "All"` valuta Resource Groups, Subscriptions e **tutti** i tipi di risorse.
> - `mode: "Indexed"` valuta **solo** i tipi di risorse che supportano **tags e location** (es. VM, Storage, VNet — consigliato per policy su tag e location).

---

### 2.3 Anatomia di un Token SAS (Shared Access Signature)

Un URL con token SAS contiene parametri specifici che spesso compaiono nelle domande di troubleshooting AZ-104:

```text
https://stprod001.blob.core.windows.net/invoices/2026.pdf
  ?sv=2022-11-02          <- Storage API Version
  &ss=b                   <- Services (Account SAS: b=blob, f=file, q=queue, t=table)
  &srt=o                  <- Resource Types (Account SAS: s=service, c=container, o=object)
  &sp=r                   <- Permissions (r=read, w=write, d=delete, l=list, a=add, c=create)
  &se=2026-12-31T23:59:59Z<- Expiry Time (UTC!)
  &st=2026-12-01T00:00:00Z<- Start Time (UTC! Attenzione al clock skew: anticipare di 15 min)
  &sip=203.0.113.10-203.0.113.20 <- IP Range consentito (opzionale)
  &spr=https              <- Protocollo consentito (https vs https,http)
  &si=partner-read-policy <- Stored Access Policy ID (presente solo se legato a policy!)
  &sig=aBcDeFgH...%3D     <- Firma crittografica HMAC-SHA256
```

- **Come riconoscere una User Delegation SAS a colpo d'occhio**: contiene i parametri `skoid` (Object ID Entra ID), `sktid` (Tenant ID), `skt` (key start), `ske` (key expiry), `sks=b` e `skv`. Non è firmata con l'Account Key!

---

### 2.4 Outbound Connectivity & SNAT Port Exhaustion su Azure

Uno degli scenari più insidiosi di networking AZ-104 riguarda le connessioni in uscita verso Internet da VM dietro uno **Standard Load Balancer** (senza IP pubblici sulle VM):

**Ordine di precedenza del traffico Outbound su Azure (dal più prioritario al meno prioritario):**
1. **Azure NAT Gateway** associato alla subnet *(Best practice Microsoft! Fornisce fino a **64.512 porte SNAT per ogni IP pubblico**, fino a 16 IP = >1 milione di porte; elimina SNAT exhaustion; risolve il traffico outbound prima di qualsiasi Load Balancer).*
2. **Standard Load Balancer Outbound Rules** (allocazione esplicita porte SNAT per istanza).
3. **Instance-Level Public IP** (IP pubblico associato direttamente alla NIC della VM).
4. **Default Outbound Access** (IP implicito Azure — **disabilitato di default** su VM dietro Standard Load Balancer interno/pubblico senza regole outbound e deprecato sulle nuove subnet private!).

> **Trappola d'esame**: Se le VM in una subnet privata dietro uno Standard Internal Load Balancer non riescono a scaricare patch da Internet (o vanno in SNAT port exhaustion sotto carico), la soluzione raccomandata a minima manutenzione è associare un **Azure NAT Gateway** alla subnet!

---

### 2.5 Azure Monitor Agent (AMA) e Data Collection Rules (DCR)

Con la dismissione del vecchio Log Analytics Agent (MMA/OMS), AZ-104 testa l'architettura **AMA + DCR**:
- Una **DCR** è una risorsa ARM che separa *cosa raccogliere* (`dataSources`: Windows Event Logs XPath, Syslog facilities, Performance Counters) da *dove inviarlo* (`destinations`: Log Analytics Workspace, Azure Monitor Metrics) tramite `dataFlows`.
- Una singola VM può essere associata a **più DCR** (relazione molti-a-molti) tramite `Data Collection Rule Associations (DCRA)`.

#### Query KQL Avanzate da Padroneggiare
```kusto
// 1. Correlare eventi di arresto/riavvio VM con chi li ha eseguiti (AzureActivity)
AzureActivity
| where TimeGenerated > ago(7d)
| where OperationNameValue has_any ("MICROSOFT.COMPUTE/VIRTUALMACHINES/DEALLOCATE/ACTION", "MICROSOFT.COMPUTE/VIRTUALMACHINES/DELETE")
| where ActivityStatusValue == "Success"
| project TimeGenerated, Caller, OperationNameValue, ResourceGroup, _ResourceId
| order by TimeGenerated desc

// 2. Trovare l'ultimo Heartbeat per ciascuna VM e segnalarne lo stato (arg_max)
Heartbeat
| summarize arg_max(TimeGenerated, ComputerIP, OSType, Version) by Computer
| extend MinutesSinceLastHB = datetime_diff('minute', now(), TimeGenerated)
| where MinutesSinceLastHB > 15
| project Computer, ComputerIP, OSType, MinutesSinceLastHB

// 3. Calcolare il 95° percentile di memoria libera per VM in blocchi da 15 minuti
Perf
| where TimeGenerated > ago(4h)
| where ObjectName == "Memory" and CounterName == "% Committed Bytes In Use"
| summarize P95_Mem = percentile(CounterValue, 95) by Computer, bin(TimeGenerated, 15m)
| where P95_Mem > 85
```

---

## 3. Matrici Decisionali "Quando usare X vs Y"

### 3.1 Governance: RBAC vs Entra ID Roles vs Azure Policy vs Resource Locks

| Requisito di Scenario | Soluzione Corretta | Perché NON le alternative |
| :--- | :--- | :--- |
| Consentire a un team di gestire VM in `rg-app` ma **non** assegnare permessi | **Azure RBAC: `Contributor`** (o `Virtual Machine Contributor`) | `Owner` permetterebbe di assegnare RBAC; Entra ID Roles non governano risorse Azure |
| Delegare il reset password solo per gli utenti della filiale Milano | **Entra ID Administrative Unit** + `User Administrator` / `Helpdesk Administrator` | Azure RBAC non gestisce gli utenti Entra ID |
| Impedire la creazione di VM di serie G/M costose **anche agli Owner** | **Azure Policy (`Allowed virtual machine size SKUs`, effetto `Deny`)** | RBAC non filtra per SKU; i Locks bloccano tutte le modifiche |
| Impedire l'eliminazione accidentale di una VNet di produzione anche agli Owner | **Resource Lock: `CanNotDelete`** | `ReadOnly` impedirebbe di aggiungere subnet o peerings |
| Applicare automaticamente tag `Env=Prod` a risorse esistenti e future | **Azure Policy (`Modify`) + Managed Identity + Remediation Task** | I tag su RG non si ereditano nativamente |

### 3.2 Storage Authentication: Quale Metodo Scegliere?

| Scenario | Metodo Migliore | Note Critiche |
| :--- | :--- | :--- |
| App su Azure VM / App Service / AKS accede a Blob/Queue | **Managed Identity + Azure RBAC** (`Storage Blob Data Reader/Contributor`) | Zero segreti, audit per identità Entra ID |
| Partner esterno necessita accesso temporaneo in lettura a 1 blob (massima sicurezza) | **User Delegation SAS** (firmato con credenziali Entra ID) | Non espone Account Key; revocabile revocando la delegation key |
| App legacy usa Service SAS su un container e deve poter essere revocato subito | **Service SAS + Stored Access Policy** (max 5 policy per container) | Modificare/eliminare la policy revoca il SAS all'istante |
| Condivisione file SMB 3.0 per server Windows/Linux domain-joined | **Azure Files + Identity-based auth (AD DS / Entra Kerberos)** | Permessi NTFS + Azure RBAC a livello share (`Storage File Data SMB Share Contributor`) |

### 3.3 Compute & Container: Quando Scegliere Cosa

| Requisito | Servizio Corretto | Dettaglio Chiave d'Esame |
| :--- | :--- | :--- |
| Singolo container batch/script per pochi minuti, fatturazione al secondo, zero gestione | **Azure Container Instances (ACI)** | Supporta Container Groups (sidecar) + mount Azure Files; no autoscaling nativo |
| Microservizi containerizzati event-driven con **scale-to-zero**, Dapr, KEDA, HTTPS ingress | **Azure Container Apps (ACA)** | Serverless su K8s gestito; ideale se NON serve accesso diretto alle API Kubernetes |
| Controllo completo Kubernetes, Helm, DaemonSet, StatefulSet, CRD, Network Policies | **Azure Kubernetes Service (AKS)** | Control plane gratuito (Standard tier per SLA uptime); scegli **Azure CNI** se i Pod necessitano IP della VNet |
| Web App PaaS con zero-downtime swap, custom domain e autoscale integrato | **Azure App Service (minimo Standard S1)** | Deployment Slots da S1 in su; Private Endpoint e VNet Integration per isolamento |
| Centinaia di VM identiche o miste con autoscaling su metrica/schedule | **VM Scale Sets (VMSS) — Flexible Orchestration** | Combina Availability Zones, Spot VM e gestione standard delle singole VM |

### 3.4 Networking & Load Balancing

| Requisito | Servizio Corretto | Dettaglio Chiave d'Esame |
| :--- | :--- | :--- |
| Bilanciamento TCP/UDP Layer 4 regionale a bassissima latenza (es. SQL, LDAP, custom TCP) | **Azure Load Balancer (Standard SKU)** | Richiede NSG esplicito (*secure by default*); supporta HA Ports per NVA |
| Routing HTTP/S basato su URL path (`/api/*`) o Hostname + SSL Offloading + **WAF** regionale | **Azure Application Gateway (v2 + WAF)** | Richiede subnet dedicata (no altre risorse nella subnet); supporta Autoscaling e AZ |
| Failover **globale** HTTP/S con CDN caching, Anycast Edge e WAF globale | **Azure Front Door** | Opera sui PoP edge globali Microsoft a Layer 7 |
| Failover **globale** per protocolli **non-HTTP** (es. SMTP, TCP custom) o routing DNS geografico | **Azure Traffic Manager** | Basato su DNS (TTL influenza il tempo di failover); non fa da proxy |
| Accesso privato a Storage/SQL da **on-premises via VPN/ExpressRoute** senza IP pubblici | **Private Endpoint (Azure Private Link)** | Service Endpoint NON è raggiungibile da on-premises! |

### 3.5 Backup vs Disaster Recovery (RPO / RTO)

| Requisito | Servizio Corretto | Parametri Chiave |
| :--- | :--- | :--- |
| Recuperare file/VM cancellati o corrotti da ransomware fino a 90 giorni prima | **Azure Backup (Recovery Services Vault + Soft Delete)** | RPO tipico 24h (o fino a 4h con Enhanced Policy); Instant Restore 1–5 giorni |
| Proteggere Azure Blobs, Managed Disks standalone, AKS o PostgreSQL PaaS | **Azure Backup (Backup Vault)** | Diverso dal Recovery Services Vault! |
| Failover rapido di VM critiche in un'altra Region con **RPO < 5 minuti e RTO < 15 minuti** | **Azure Site Recovery (ASR)** | Replica continua a livello blocco; validare con **Test Failover** in VNet isolata |
| Backup file/cartelle da Windows Server on-premises senza installare un server di backup dedicato | **Agente MARS** (registrato su Recovery Services Vault) | Solo file/cartelle/System State Windows (no Linux, no Hyper-V/VMware VM intere → usa MABS) |

---

## 4. Playbook di Troubleshooting Passo-Passo (Scenari d'Esame)

### Playbook 1 — Connettività Fallita tra VM (Same VNet o Hub-and-Spoke)
1. **Verifica NSG con Network Watcher → `IP Flow Verify`**: controlla sia `Outbound` sulla VM sorgente sia `Inbound` sulla VM destinazione. Se `Denied`, leggi il nome esatto della regola (ricorda: **Subnet NSG + NIC NSG** devono entrambi fare `Allow`!).
2. **Verifica Routing con `Next Hop` ed `Effective Routes` sulla NIC**:
   - In Hub-and-Spoke, verifica che la route verso lo Spoke remoto abbia `NextHopType = VirtualAppliance` e punti all'IP privato dell'Azure Firewall / NVA.
   - Verifica che sulla NIC della NVA sia abilitato **`Enable IP Forwarding = True`** (e nel Guest OS della NVA il forwarding sia attivo).
   - Controlla se c'è **routing asimmetrico** (andata via NVA, ritorno diretto via System Route → aggiungi UDR speculare sulla subnet di ritorno).
3. **Verifica Peering State**: lo stato deve essere `Connected` su **entrambi** i lati; verifica `Allow Forwarded Traffic` (e `Allow Gateway Transit` / `Use Remote Gateways` se coinvolge VPN/ER).
4. **Verifica Guest OS Firewall & Servizio in ascolto**: usa `Connection Troubleshoot` di Network Watcher o `Run Command` sulla VM (`ss -tulpn` / `Get-NetTCPConnection`) se NSG e UDR risultano corretti.

### Playbook 2 — Errore `403 AuthorizationFailure` o `403 AuthorizationPermissionMismatch` su Storage Account
1. **Distingui il codice errore**:
   - `AuthorizationPermissionMismatch` → L'identità Entra ID è autenticata ma **manca il ruolo Data Plane**! Ricorda: `Owner` e `Contributor` hanno solo permessi Control Plane e **NON** possono leggere i dati dei Blob via Entra ID! Assegna **`Storage Blob Data Reader`** o **`Storage Blob Data Contributor`**.
   - `AuthorizationFailure` (con Firewall abilitato) → Il client è bloccato dal **Storage Firewall** (*Selected networks*).
2. **Se usi Private Endpoint**: esegui `nslookup <account>.blob.core.windows.net` dalla VM/client.
   - Se risolve un **IP pubblico** invece dell'IP privato (`10.x.x.x`), manca il **Virtual Network Link** alla Private DNS Zone `privatelink.blob.core.windows.net` (oppure da on-premises manca il Conditional Forwarder verso Azure DNS Private Resolver).
3. **Se usi SAS Token**: verifica `st`/`se` (fuso orario UTC e clock skew), `spr=https` (chiamata HTTP rifiutata), `sip` (IP del client fuori range) e se la **Stored Access Policy** (`si`) è stata modificata o eliminata.

### Playbook 3 — App Service Deployment Slot Swap Fallito o Bug Post-Swap
1. **Controlla le Slot Settings**: se dopo lo swap la produzione punta al database di staging, la connection string `SQL_CONN` **non** era marcata come **`Deployment slot setting`** (sticky to slot)!
2. **Verifica il Warm-up**: durante lo swap Azure applica le impostazioni di produzione allo slot di staging, riavvia lo slot e invia una richiesta HTTP `/` per riscaldarlo. Se `/` restituisce 500 o timeout, lo swap fallisce (configura `WEBSITE_SWAP_WARMUP_PING_PATH` e `WEBSITE_SWAP_WARMUP_PING_STATUSES`).
3. **Controlla lo SKU dell'App Service Plan**: se *Add Slot* è disabilitato, lo SKU è `Free`, `Shared` o `Basic` → esegui **Scale-Up** almeno a **`Standard (S1)`**.

### Playbook 4 — Azure Policy `DeployIfNotExists` / `Modify` Non Corregge Risorse Esistenti
1. **Verifica la Managed Identity dell'assegnazione**: gli effetti `Modify` e `DeployIfNotExists` richiedono obbligatoriamente una Managed Identity (System o User-Assigned) con il **ruolo RBAC appropriato** sullo scope target (es. `Tag Contributor` o `Log Analytics Contributor`).
2. **Lancia un Remediation Task**: Azure Policy corregge automaticamente le *nuove* risorse al momento della creazione/modifica, ma le risorse **già esistenti** restano `Non-compliant` finché non crei ed esegui manualmente un **Remediation Task**!

### Playbook 5 — Backup VM Fallito o VM Non Selezionabile nel Recovery Services Vault
1. **VM non appare nella lista del Vault**:
   - Il Recovery Services Vault è in una **Region diversa** dalla VM (devono coincidere!).
   - La VM è già protetta da un altro Recovery Services Vault (una VM può appartenere a un solo Vault alla volta).
2. **Job di backup in errore (`UserErrorVmProvisioningStateFailed` / `ExtensionSnapshotFailed`)**:
   - Verifica che l'**Azure VM Agent** (Windows Guest Agent / `waagent` su Linux) sia in esecuzione e aggiornato.
   - Controlla se c'è un **Resource Lock `ReadOnly`** sul Resource Group della VM o dello Storage Account (può bloccare la creazione degli snapshot/tag di backup!).
   - Verifica che l'NSG Outbound consenta traffico HTTPS (443) verso i Service Tags `AzureBackup`, `AzureActiveDirectory` e `Storage`.

---

## 5. Tabella Edge-Case e Limiti Numerici d'Esame AZ-104

| Voce / Servizio | Valore / Limite Esatto da Sapere |
| :--- | :--- |
| **IP riservati per ogni subnet Azure** | **5 IP** (`.0`, `.1`, `.2`, `.3`, ultimo IP broadcast) |
| **Dimensione minima `AzureBastionSubnet` / `AzureFirewallSubnet`** | **`/26`** (64 IP totali, 59 utilizzabili) |
| **Dimensione consigliata `GatewaySubnet`** | **`/27`** (minimo `/29`, sconsigliato per ExpressRoute+VPN coexist) |
| **Priorità regole NSG personalizzate** | Da **100** a **4096** (default Azure: 65000, 65001, 65500) |
| **Max Stored Access Policies per Container/Share** | **5** |
| **Early Deletion Blob Tiers** | Cool: **30g** \| Cold: **90g** \| Archive: **180g** |
| **Tempo Rehydration Archive Blob** | Standard: fino a **15 ore** \| High Priority: **< 1 ora** (blob < 10 GB) |
| **Retention Azure Monitor Metrics / Activity Log** | Metrics: **93 giorni** \| Activity Log: **90 giorni** (gratis) |
| **Soft Delete Recovery Services Vault** | Minimo **14 giorni** (gratuito, estendibile fino a 180 giorni) |
| **Instant Restore Snapshot Backup VM** | **1–5 giorni** (default: **2 giorni**; Enhanced Policy fino a 30 giorni) |
| **SLA VM (Single Premium / AvSet / AvZones)** | **99.9%** / **99.95%** / **99.99%** |
| **Fault Domains / Update Domains (Availability Set)** | Max **3 FD** (default 2) / Max **20 UD** (default 5) |
| **Deployment Slots App Service** | Free/Shared/Basic: **0** \| Standard: **5** \| Premium/Isolated: **20** |
| **Max Custom RBAC Roles per Tenant Entra ID** | **5.000** |
| **Private DNS Zone Auto-Registration per VNet** | Max **1** zona con auto-registration per VNet (fino a 1.000 zone in sola risoluzione) |
