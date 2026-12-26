# Modulo 05: Architettura a Moduli Riutilizzabili e Topologie Multi-Ambiente (`dev` / `stage` / `prod`)

> **Obiettivo per il System Designer**: Evitare l'anti-pattern del **"Terralith"** (un unico gigantesco file `main.tf` con 3.000 righe e un unico file `terraform.tfstate` per tutta l'azienda) scomponendo l'infrastruttura in **Moduli Riutilizzabili Versionati** e **Ambienti Isolati (`dev`, `staging`, `prod`) con Blast Radius confinato**.

---

## 1. Che Cos'è un Modulo in Terraform? (Root Module vs Child Modules)

Se una `resource` è una singola variabile e un blocco `variable` è un parametro, un **Modulo Terraform** è una **Funzione / Classe riutilizzabile**:
* Prende in ingresso delle **`variables`** (l'interfaccia pubblica di input),
* Crea internamente un insieme coerente di risorse collegate tra loro (es. Rete + Container + Volume + Healthcheck),
* Restituisce all'esterno degli **`outputs`** (l'interfaccia pubblica di output, come l'ID della rete o l'URL del servizio).

```mermaid
flowchart LR
    Inputs["Input Variables\n(env, app_name, port,\nreplicas, memory_mb)"] ==> Mod

    subgraph Mod["Child Module: modules/microservice-stack/"]
        direction TB
        Net["docker_network.svc_net"]
        Vol["docker_volume.svc_data"]
        Cont["docker_container.app\n(for_each = replicas)"]
        Net & Vol --> Cont
    end

    Mod ==> Outputs["Outputs\n(network_id, container_ips,\nservice_endpoint)"]
```

### Anatomia Standard di un Modulo Certificato
Ogni modulo è semplicemente una cartella che contiene almeno questi **4 file**:
```
modules/microservice-stack/
├── README.md        # Documentazione degli input e degli output del modulo
├── versions.tf      # Versioni minime richieste dei provider
├── variables.tf     # Tutti gli input (con type, description e validation!)
├── main.tf          # Le risorse interne incapsulate dal modulo
└── outputs.tf       # I valori restituiti al chiamante (es. module.orders.network_id)
```

> [!IMPORTANT]
> **Regola Architetturale: Un Child Module NON deve mai dichiarare il blocco `provider {}`!**
> I blocchi `provider "aws" {}` o `provider "docker" {}` (con le credenziali o gli endpoint) vanno dichiarati **esclusivamente nel Root Module** (il progetto principale che invoca il modulo). Il Child Module deve contenere solo `terraform { required_providers { ... } }` in `versions.tf`, così può essere riutilizzato su account, regioni o server diversi!

---

## 2. Perché il "Terralith" (Unico Stato Monolitico) è un Grave Anti-Pattern

All'inizio molti team mettono Rete, Database, Cluster Kubernetes, DNS e Microservizi di tutti gli ambienti dentro un'unica cartella con un unico `terraform.tfstate` (**"Terralith"**).
Perché questo crolla in produzione?
1. **Blast Radius Totale**: Un errore in una singola variabile di un microservizio di `dev` può causare una modifica accidentale alla rete o al database di `prod`!
2. **Lentezza di `terraform plan`**: Ogni volta che lanci `terraform plan`, Terraform deve fare il refresh via API di 2.000 risorse (impiegando 10–15 minuti per cambiare una sola porta!).
3. **Contesa sul Lock dello Stato**: Solo 1 persona in tutta l'azienda può lanciare `apply` alla volta perché c'è un solo lock globale!

---

## 3. Come Strutturare gli Ambienti (`dev`, `stage`, `prod`): Directory-per-Environment vs Workspaces

Un System Designer ha due modi per separare `dev`, `staging` e `prod`. Vediamo perché **la separazione per Directory (`environments/dev/`, `environments/prod/`) vince quasi sempre sui `terraform workspace` CLI**:

| Criterio | `terraform workspace select prod` (CLI Workspaces) | Directory Separate (`environments/dev/` e `environments/prod/`) |
| :--- | :--- | :--- |
| **Visibilità dell'ambiente attivo** | **Nascosta nello stato del terminale!** È facilissimo dimenticarsi di essere sul workspace `prod` e lanciare `terraform destroy` pensando di essere in `dev`! | **Esplicita nel filesystem (`cd environments/prod`)**: impossibile confondersi o sbagliare cartella in una Pull Request su Git! |
| **Isolamento di Credenziali e Backend** | Tutti i workspace condividono lo **stesso blocco `backend`**. | Ogni cartella ambiente ha il **proprio `backend.tf` separato** (anche su account Cloud fisicamente diversi per `dev` e `prod`!). |
| **Promozione Graduale delle Versioni dei Moduli** | Tutti i workspace usano esattamente la stessa versione del codice `.tf`. | `dev` può testare la versione `v2.0.0` di un modulo (`source = "...?ref=v2.0.0"`) mentre `prod` rimane stabile sulla `v1.4.0`! |

### La Struttura Repository Enterprise di Riferimento (Layered + Multi-Env)

```
infrastructure-repo/
├── modules/                          # <-- Componenti Riutilizzabili (DRY)
│   ├── zero-trust-network/
│   │   ├── variables.tf
│   │   ├── main.tf
│   │   └── outputs.tf
│   └── stateless-microservice/
│       ├── variables.tf
│       ├── main.tf
│       └── outputs.tf
└── environments/                     # <-- Stati Isolati per Ambiente (Blast Radius ridotto!)
    ├── dev/
    │   ├── main.tf                   # Chiama: module "net" { env = "dev", ... }
    │   └── outputs.tf
    └── prod/
        ├── main.tf                   # Chiama: module "net" { env = "prod", replicas = 3, ... }
        └── outputs.tf
```

> 👉 **Prossimo Passo Pratico**: Nel **[Lab 02 (`labs/lab02-moduli-e-multi-environment/README.md`)](./labs/lab02-moduli-e-multi-environment/README.md)** costruirai esattamente questa architettura con `modules/` ed `environments/dev` vs `environments/prod`!
