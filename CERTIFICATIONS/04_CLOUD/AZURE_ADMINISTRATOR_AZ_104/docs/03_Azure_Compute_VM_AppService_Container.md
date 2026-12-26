# Capitolo 03 — Azure Compute: VM, VMSS, App Service, Container e IaC

> **Dominio coperto**: Dominio 3 – *Deploy and Manage Azure Compute Resources* (**20–25%** dell'esame).

---

## 1. Azure Virtual Machines: Alta Disponibilità, Dischi ed Estensioni

### SLA e Opzioni di Disponibilità VM (Tabella d'Esame!)

| Configurazione VM | SLA Garantito | Protezione da |
| :--- | :---: | :--- |
| Singola VM con Standard HDD | 95% | Nessuna HA |
| Singola VM con **Premium SSD / Ultra Disk** | **99.9%** | Guasto storage locale |
| **Availability Set** (≥ 2 VM) | **99.95%** | Guasto rack/alimentazione (**Fault Domain**, max 3) e manutenzione host (**Update Domain**, max 20) nello stesso datacenter |
| **Availability Zones** (≥ 2 VM in AZ diverse) | **99.99%** | Guasto di un **intero datacenter** fisico nella stessa Region |

> **Trappola d'esame**: Non puoi aggiungere una VM *esistente* a un Availability Set o spostarla in un'altra Availability Zone: devi ricrearla (usando il suo disco OS gestito o uno snapshot).
> **VM Resize**: Cambiare taglia a una VM è possibile se la nuova SKU è supportata dal cluster fisico; altrimenti la VM va prima **Deallocated** (in stato *Stopped (Deallocated)* non paghi il compute, ma continui a pagare i Managed Disks e l'IP pubblico statico!).

### Managed Disks & Crittografia
- **Standard HDD** (backup/dev), **Standard SSD** (web/test), **Premium SSD / Premium SSD v2** (produzione, alto IOPS), **Ultra Disk** (latenza sub-millisecondo, SAP HANA, IOPS configurabili a caldo; richiede AZ abilitate).
- **Server-Side Encryption (SSE)**: Attiva di default con Platform-Managed Keys (PMK) o Customer-Managed Keys (CMK in Azure Key Vault).
- **Azure Disk Encryption (ADE)**: Cifra il disco a livello OS (BitLocker per Windows, DM-Crypt per Linux) usando chiavi in **Azure Key Vault** (richiede Key Vault nella stessa Region).

### Automazione Configurazione VM
- **Custom Script Extension**: Scarica ed esegue script PowerShell/Bash su VM Windows/Linux al provisioning o post-deploy.
- **Cloud-init**: Standard Linux per configurazione iniziale al primo avvio (installazione pacchetti, utenti, file).
- **Desired State Configuration (DSC)**: Configurazione dichiarativa idempotente per Windows.

---

## 2. Virtual Machine Scale Sets (VMSS)

Gestisce e scala automaticamente centinaia di VM identiche (o eterogenee con *Flexible Orchestration*) dietro un Load Balancer o Application Gateway.

- **Orchestration Modes**:
  - **Uniform**: VM identiche generate da un unico modello (ottimo per workload stateless classici).
  - **Flexible** (consigliato): Combina l'alta disponibilità delle Availability Zones con la flessibilità di gestire singole VM standard e Spot.
- **Scaling**:
  - **Orizzontale (Scale-out / Scale-in)**: Aggiunge/rimuove istanze VM in base a regole di metrica (es. `CPU > 75% per 10 min -> +2 istanze`) o scheduling (es. lunedì 08:00).
  - **Verticale (Scale-up / Scale-down)**: Cambia la taglia (SKU) delle VM (richiede riavvio).

---

## 3. Infrastructure as Code: ARM Templates e Azure Bicep

- **ARM Templates (JSON)**: Dichiarativi, idempotenti. Sezioni principali: `$schema`, `contentVersion`, `parameters`, `variables`, `functions`, `resources`, `outputs`.
- **Azure Bicep**: DSL moderno più leggibile che si compila automaticamente in ARM JSON (`az bicep build`).
- **Modalità di Deployment**:
  - **Incremental** (default): Aggiunge/aggiorna le risorse definite nel template, **lasciando intatte** le altre risorse presenti nel Resource Group.
  - **Complete**: **Elimina** qualsiasi risorsa nel Resource Group che *non* è dichiarata nel template! (Attenzione: trappola d'esame frequente!).
- **`What-If` (`az deployment group what-if`)**: Simula e mostra in anteprima le risorse che verranno create, modificate o eliminate prima di eseguire il deploy reale.

---

## 4. Azure App Service (PaaS Web Apps)

Piattaforma PaaS completamente gestita per applicazioni web e API (.NET, Java, Node.js, Python, PHP, Docker).

### App Service Plan Tiers (Cosa Sblocca Ogni Tier!)

| Tier | Custom Domains | Autoscale | Deployment Slots | VNet Integration / Isolated |
| :--- | :---: | :---: | :---: | :--- |
| **Free / Shared** | Shared sì (no SSL) | No | 0 | No |
| **Basic (B1–B3)** | Sì + SSL | Solo manuale (max 3) | 0 | No |
| **Standard (S1–S3)** | Sì + SSL | **Sì** (max 10) | **Fino a 5** | VNet Integration sì |
| **Premium (P1v3–P3v3)** | Sì + SSL | **Sì** (max 30) | **Fino a 20** | VNet Integration + AZ |
| **Isolated (ASE v3)** | Sì + SSL | **Sì** (max 100) | **Fino a 20** | **Single-tenant in VNet privata** |

- **Deployment Slots**: Ambienti separati (es. `staging`) sullo stesso App Service Plan che permettono test pre-produzione e **Swap a zero downtime** (con warm-up automatico!). Le *Slot Settings* (es. connection string del DB Prod) restano fisse sullo slot durante lo swap!
- **Custom Domains**: Per collegare un dominio personalizzato su App Service servono un record DNS **CNAME** (o **A** per root domain) + un record **TXT** (`asuid.<dominio>`) per la verifica di proprietà.

---

## 5. Container su Azure: ACI vs Container Apps vs AKS

```mermaid
flowchart TD
    C{Requisito Container?} -->|Singolo container rapido / batch\nsenza orchestratore| ACI[Azure Container Instances\nServerless, per secondo]
    C -->|Microservizi serverless,\nevent-driven KEDA, HTTP scale-to-zero| ACA[Azure Container Apps\nBasato su K8s gestito]
    C -->|Controllo completo Kubernetes,\nHelm, CRD, StatefulSet| AKS[Azure Kubernetes Service\nControl plane gestito gratuito]
```

| Caratteristica | ACI (Container Instances) | ACA (Container Apps) | AKS (Kubernetes Service) |
| :--- | :--- | :--- | :--- |
| **Orchestrazione / Scaling** | Nessun orchestratore (singoli Container Groups) | **Serverless + KEDA** (scale to zero, HTTP, Queue) | Kubernetes completo (HPA + Cluster Autoscaler) |
| **Networking** | IP pubblico o VNet delegation | VNet integrata, Ingress HTTPS nativo | **Kubenet** vs **Azure CNI** (ogni Pod ha IP della VNet!) |
| **Storage persistente** | Monta **Azure Files** | Azure Files / Ephemeral | Persistent Volumes (Azure Disk / Azure Files) |
| **Registry privato** | **Azure Container Registry (ACR)** (abilita `AcrPull` RBAC con Managed Identity!) | ACR | ACR (integrabile con `az aks update --attach-acr`) |

---

## 6. Comandi CLI Essenziali e Trappole d'Esame (Dominio 3)

### Comandi Operativi Azure CLI (VM, VMSS, App Service, AKS)
```bash
# 1. Creare una VM in Availability Zone 1 con System-Assigned Managed Identity e Accelerated Networking
az vm create \
  --resource-group rg-compute \
  --name vm-web-01 \
  --image Ubuntu2204 \
  --size Standard_D2s_v5 \
  --zone 1 \
  --assign-identity \
  --accelerated-networking true \
  --public-ip-address "" \
  --admin-username azureuser --generate-ssh-keys

# 2. Ridimensionare una VM (se la nuova SKU non è sul cluster fisico, prima deallocare!)
az vm deallocate --resource-group rg-compute --name vm-web-01
az vm resize --resource-group rg-compute --name vm-web-01 --size Standard_D4s_v5
az vm start --resource-group rg-compute --name vm-web-01

# 3. App Service: Scale-Up a S1, creazione Deployment Slot e Swap con Slot Setting sticky
az appservice plan update --name asp-prod --resource-group rg-web --sku S1
az webapp deployment slot create --name webapp-prod-01 --resource-group rg-web --slot staging
az webapp config appsettings set --name webapp-prod-01 --resource-group rg-web \
  --slot staging --slot-settings "DB_ENV=STAGING"
az webapp deployment slot swap --name webapp-prod-01 --resource-group rg-web \
  --slot staging --target-slot production

# 4. AKS con Azure CNI, Managed Identity e integrazione ACR (assegna automaticamente AcrPull!)
az aks create \
  --resource-group rg-aks \
  --name aks-prod-01 \
  --network-plugin azure \
  --vnet-subnet-id "/subscriptions/<SUB>/resourceGroups/rg-net/providers/Microsoft.Network/virtualNetworks/vnet-prod/subnets/snet-aks" \
  --service-cidr 172.16.0.0/16 \
  --dns-service-ip 172.16.0.10 \
  --enable-managed-identity \
  --attach-acr acrprod001 \
  --node-count 3 --zones 1 2 3
```

### Formula Calcolo IP per AKS con Azure CNI (Domanda Frequente!)
```text
IP necessari nella subnet AKS = (N_nodi + 1 nodo di upgrade surge) * (1 + maxPods_per_nodo)
Esempio: 3 nodi + 1 surge = 4 nodi; maxPods default Azure CNI = 30
  -> 4 * (1 + 30) = 124 IP necessari (+ 5 riservati Azure = 129 IP) -> serve almeno una /24 (251 IP)!
  Una /25 (123 IP utilizzabili) NON basta e fallirebbe durante l'upgrade del cluster!
```

### Trappole d'Esame Frequenti (Dominio 3)

1. **Deployment Slots non disponibili**: Lo scenario ha un App Service Plan su tier **Basic (B1)** e chiede di configurare uno slot di staging → devi prima fare **Scale-Up almeno al tier Standard (S1)**!
2. **Slot Settings durante lo Swap**: Le *Application Settings* e *Connection Strings* marcate come **Deployment slot setting** restano ancorate allo slot (non vengono scambiate); tutte le altre impostazioni, il codice e i certificati vengono scambiati.
3. **AKS Networking (Azure CNI vs Kubenet)**: Se ogni Pod deve ricevere un **indirizzo IP diretto dalla subnet della VNet** (per comunicare direttamente con risorse VNet senza NAT), scegli **Azure CNI** (calcola bene la subnet con la formula sopra!).
4. **ARM Deployment Mode `Complete`**: Cancella tutte le risorse nel Resource Group non elencate nel template.
5. **Concedere a AKS o ACI di scaricare immagini da ACR senza password**: Assegna il ruolo RBAC **`AcrPull`** alla Managed Identity del cluster/istanza.
6. **App Service Regional VNet Integration vs Private Endpoint**: *VNet Integration* controlla solo il traffico **Outbound** dall'App Service verso la VNet (es. verso un DB privato); per rendere l'App Service raggiungibile privatamente in **Inbound**, serve un **Private Endpoint** (o ASE v3).
