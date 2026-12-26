# Capitolo 01 — Concetti IaC, Scopo di Terraform, Architettura e Providers

> **Domini Ufficiali Coperti:**
> - **Dominio 1:** Understand Infrastructure as Code (IaC) concepts
> - **Dominio 2:** Understand the purpose of Terraform (vs other IaC)
> - **Dominio 3:** Understand Terraform basics

---

## 1. Infrastructure as Code (IaC): Fondamenti Teorici (Dominio 1)

**Infrastructure as Code (IaC)** è la pratica di gestire, provisionare e configurare l'infrastruttura IT (reti, virtual machine, cluster Kubernetes, record DNS, regole IAM, database gestiti, bucket di storage) attraverso **file di definizione leggibili sia da esseri umani che da macchine**, invece di processi manuali tramite console web ("ClickOps") o script ad hoc non versionati.

### 1.1 I Vantaggi Chiave dell'IaC (Richiesti all'Esame)
1. **Riproducibilità e Coerenza tra Ambienti:** Lo stesso codice produce ambienti `dev`, `staging` e `prod` identici nella struttura, eliminando il classico problema del *"snowflake server"* (server configurati a mano in modi unici e irripetibili).
2. **Controllo di Versione (VCS / Git):** L'infrastruttura beneficia di tutto il ciclo di sviluppo software: Pull Request, Code Review, cronologia immutabile dei commit, rollback rapido, branch per feature.
3. **Automazione e Velocità (CI/CD):** Il provisioning può essere eseguito automaticamente in pipeline CI/CD, riducendo i tempi di rilascio da giorni a minuti.
4. **Documentazione Vivente (Self-Documenting):** Il codice HCL è la *source of truth* dell'architettura reale; non esistono wiki obsolete disallineate dalla produzione.
5. **Riduzione degli Errori Umani e Gestione del Drift:** Applicazioni ripetibili e piani di esecuzione ispezionabili prima delle modifiche prevengono configurazioni errate.

### 1.2 Approccio Dichiarativo vs Imperativo

| Caratteristica | Approccio Dichiarativo (Terraform) | Approccio Imperativo (Bash, CLI, Python SDK) |
| :--- | :--- | :--- |
| **Cosa specifichi** | Lo **stato finale desiderato** (*"voglio 3 istanze EC2 con questo security group"*). | La **sequenza esatta di comandi/passi** per raggiungere lo stato (*"crea 1 istanza, aspetta, creane una seconda..."*). |
| **Calcolo del delta** | Lo strumento confronta stato desiderato (codice) e stato attuale (state/cloud) e calcola autonomamente le azioni. | Lo sviluppatore deve scrivere logica `if/else` per controllare cosa esiste già. |
| **Ordine di esecuzione** | Determinato automaticamente tramite grafo delle dipendenze (DAG). | Determinato manualmente dall'ordine delle istruzioni nello script. |
| **Idempotenza** | **Nativa**: eseguire `terraform apply` 10 volte senza modifiche non altera nulla. | Difficile da garantire senza codice difensivo esplicito. |
| **Gestione del Drift** | Rileva e riconcilia automaticamente divergenze tra infrastruttura reale e codice. | Generalmente non rileva il drift a meno di controlli personalizzati. |

### 1.3 Idempotenza, Infrastruttura Immutabile vs Mutabile e Drift

- **Idempotenza:** Proprietà per cui l'applicazione ripetuta della stessa configurazione produce sempre lo stesso risultato finale senza effetti collaterali indesiderati. Se la risorsa esiste già nello stato desiderato, Terraform esegue un *no-op* (`No changes. Your infrastructure matches the configuration.`).
- **Infrastruttura Mutabile:** Le risorse esistenti vengono modificate *in-place* (es. aggiornare un pacchetto su una VM tramite SSH/Ansible). Con il tempo introduce *configuration drift* e discrepanze difficili da tracciare.
- **Infrastruttura Immutabile (preferita con Terraform):** Quando cambia un parametro fondamentale (es. `ami` di una EC2 o subnet di una risorsa), Terraform **distrugge la vecchia risorsa e ne crea una nuova** (`-/+ destroy and then create replacement`), garantendo che ogni istanza sia nata pulita da una definizione nota. In combinazione con `create_before_destroy = true`, questo abilita rilasci zero-downtime.
- **Configuration Drift:** È la divergenza tra lo stato reale dell'infrastruttura nel cloud e quanto dichiarato nel codice/state file (tipicamente causata da modifiche manuali d'emergenza via console web o da processi esterni). Terraform rileva il drift durante la fase di *refresh* del `plan` e propone le azioni per riallineare l'infrastruttura.

---

## 2. Scopo di Terraform e Confronto con Altri Strumenti IaC (Dominio 2)

### 2.1 Perché Terraform? I 3 Pilastri di HashiCorp
1. **Multi-Cloud e Platform-Agnostic:** A differenza di strumenti proprietari legati a un solo vendor, Terraform usa un unico linguaggio (**HCL — HashiCorp Configuration Language**) e un unico workflow (`init -> plan -> apply`) per gestire AWS, Azure, GCP, Kubernetes, Cloudflare, GitHub, Datadog, VMware, database SQL e SaaS, anche **nella stessa configurazione**.
2. **Gestione dello Stato (State Management):** Terraform mantiene una mappatura esplicita (`terraform.tfstate`) tra le risorse logiche nel codice e gli oggetti reali nelle API remote, permettendo calcoli rapidi delle modifiche, rilevamento del drift e collaborazione tramite backend remoti con locking.
3. **Ecosistema Estensibile a Plugin:** Qualsiasi servizio dotato di un'API può essere gestito tramite un **Terraform Provider**, senza modificare il binario di Terraform Core.

### 2.2 Confronto Ufficiale con Altri Strumenti IaC / Configuration Management

| Strumento | Categoria | Vendor Lock-in | Linguaggio | Stato | Differenza chiave rispetto a Terraform |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Terraform** | Provisioning IaC dichiarativo | **No (Multi-Cloud / SaaS)** | HCL (o JSON) | Esplicito (`tfstate`, locale o remoto) | Standard de-facto multi-cloud, grafo DAG, workflow unificato. |
| **AWS CloudFormation** | Provisioning IaC dichiarativo | **Sì (solo AWS)** | YAML / JSON | Gestito internamente da AWS (Stack) | Ottimo su AWS puro, ma non gestisce Azure/GCP/GitHub/Datadog nativamente. |
| **Azure ARM / Bicep** | Provisioning IaC dichiarativo | **Sì (solo Azure)** | JSON / Bicep | Gestito da Azure Resource Manager | Vincolato all'ecosistema Microsoft Azure. |
| **Ansible** | Configuration Management (prevalentemente procedurale) | No | YAML (Playbooks) | **Stateless** (nessun file di stato nativo) | Eccellente per configurare il SO *dentro* le VM (pacchetti, file, servizi); meno adatto al lifecycle completo di risorse cloud complesse rispetto a Terraform. Spesso usati **insieme** (Terraform crea la VM, Ansible la configura). |
| **Pulumi** | Provisioning IaC (General Purpose Languages) | No (Multi-Cloud) | TypeScript, Python, Go, C# | Esplicito (Pulumi Service / S3) | Usa linguaggi di programmazione completi invece di un DSL come HCL; sfrutta spesso i provider Terraform tramite bridge. |
| **Packer** | Machine Image Builder (HashiCorp) | No | HCL | Stateless | Crea immagini immutabili (AMI, VHD, Docker) che poi Terraform deploya. |

> **Nota d'Esame:** Terraform è un tool di **provisioning dell'infrastruttura** (*orchestration*), non un tool di configuration management dei sistemi operativi. Non è **cloud-agnostic** nel senso di *"scrivi un solo codice e funziona identico su AWS e Azure"* (ogni provider ha le sue risorse: `aws_instance` != `azurerm_linux_virtual_machine`), bensì **workflow-agnostic / platform-agnostic**: usi lo **stesso workflow e linguaggio** per gestire qualsiasi piattaforma! Questa è una delle trappole più famose dell'esame 003.

---

## 3. Architettura Interna di Terraform: Core vs Provider Plugins (Dominio 3)

Comprendere come Terraform funziona "sotto il cofano" è essenziale sia per l'esame che per il debugging reale. Terraform è composto da **due livelli disaccoppiati** che comunicano tramite **gRPC** su socket locale (using `hashicorp/go-plugin`):

```text
+-----------------------------------------------------------------------+
|                           TERRAFORM CORE                              |
|  - Parsing HCL & validazione sintattica                               |
|  - Costruzione del Resource Graph (DAG - Directed Acyclic Graph)      |
|  - Calcolo del Plan (diff tra Config, State e Infrastruttura Reale)   |
|  - Gestione State & Backend Locking                                   |
|  - Interpolazione espressioni, variabili, moduli, funzioni built-in   |
+----------------------------------+------------------------------------+
                                   |
                        Protocollo gRPC (IPC locale)
                       (Terraform Plugin Protocol v5/v6)
                                   |
          +------------------------+------------------------+
          v                                                 v
+-----------------------+                         +-----------------------+
|  Provider Plugin AWS  |                         | Provider Plugin Local |
| (binario separato Go) |                         | (binario separato Go) |
| - Traduce HCL in API  |                         | - Gestisce file       |
| - Autenticazione AWS  |                         |   su filesystem       |
| - CRUD su risorse AWS |                         |   locale              |
+-----------+-----------+                         +-----------+-----------+
            | HTTPS / REST API                                | Syscall OS
            v                                                 v
     [ AWS Cloud API ]                               [ Filesystem Locale ]
```

### 3.1 Come Funziona la Comunicazione Core <-> Provider
1. Quando esegui `terraform init`, Terraform Core legge il blocco `required_providers`, interroga il **Terraform Registry** (o un registry privato/mirror locale), scarica i binari dei provider corrispondenti a OS e architettura (`linux_amd64`, `darwin_arm64`, ecc.) nella cartella `.terraform/providers/` e genera/aggiorna il file `.terraform.lock.hcl`.
2. Durante `plan` o `apply`, Terraform Core avvia ciascun provider come **processo figlio separato** e apre un canale **gRPC**.
3. Terraform Core invia richieste RPC strutturate (`ValidateResourceConfig`, `ReadResource`, `PlanResourceChange`, `ApplyResourceChange`) al provider.
4. Il provider gestisce l'autenticazione verso l'API upstream, esegue le chiamate CRUD e restituisce lo stato aggiornato al Core, che lo salva nel file di stato.

### 3.2 Tipologie di Provider nel Terraform Registry (Tier)
- **Official:** Sviluppati e mantenuti direttamente da **HashiCorp** (es. `hashicorp/aws`, `hashicorp/azurerm`, `hashicorp/google`, `hashicorp/local`, `hashicorp/random`, `hashicorp/kubernetes`).
- **Partner:** Sviluppati da aziende terze verificate nel programma HashiCorp Technology Partner (es. `datadog/datadog`, `cloudflare/cloudflare`, `mongodb/mongodbatlas`).
- **Community:** Sviluppati e mantenuti da singoli contributori o organizzazioni open-source della community.
- **Archived:** Provider ufficiali o partner non più mantenuti.

---

## 4. Configurazione del Blocco `terraform`, Version Constraints e Dependency Lock File

### 4.1 Il Blocco `terraform { ... }`
Il blocco `terraform` controlla le impostazioni globali di Terraform Core, i vincoli di versione, i provider richiesti e la configurazione del backend. **Non può contenere interpolazioni o variabili** (accetta solo valori costanti letterali).

```hcl
# versions.tf
terraform {
  # Vincolo sulla versione del binario Terraform CLI
  required_version = ">= 1.5.0, < 2.0.0"

  # Dichiarazione dei provider necessari (best practice obbligatoria in Terraform 1.x)
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40" # Equivalente a >= 5.40, < 6.0 (ma attenzione: dipende dai segmenti!)
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6.0" # Equivalente a >= 3.6.0, < 3.7.0
    }
    local = {
      source  = "hashicorp/local"
      version = ">= 2.4.0, != 2.4.1"
    }
  }
}
```

> **Sintassi completa di `source`:** `[HOSTNAME/]NAMESPACE/TYPE`. Se `HOSTNAME` è omesso, il default è `registry.terraform.io`. Quindi `hashicorp/aws` equivale a `registry.terraform.io/hashicorp/aws`.

### 4.2 Version Constraints — La Regola d'Oro del Pessimistic Constraint (`~>`)

I vincoli di versione seguono il **Semantic Versioning (`MAJOR.MINOR.PATCH`)** e si applicano sia a `required_version`, sia ai `required_providers`, sia ai `module` provenienti da un Registry:

| Operatore | Significato | Esempio | Versioni Ammesse |
| :--- | :--- | :--- | :--- |
| `=` (o nessun operatore) | Versione esatta | `= 1.5.2` o `1.5.2` | Solo `1.5.2` |
| `!=` | Esclude una versione specifica | `!= 1.5.3` | Qualsiasi tranne `1.5.3` |
| `>`, `>=`, `<`, `<=` | Confronto relazionale | `>= 1.5.0, < 2.0.0` | Dalla `1.5.0` inclusa fino alla `2.0.0` esclusa |
| `~>` (**Pessimistic Constraint**) | Consente l'incremento **solo dell'ultimo segmento specificato** | `~> 1.5` | `>= 1.5, < 2.0` (incrementa MINOR: `1.5`, `1.6`, `1.99`) |
| `~>` (con 3 segmenti) | Consente l'incremento solo della PATCH | `~> 1.5.2` | `>= 1.5.2, < 1.6.0` (incrementa PATCH: `1.5.2`, `1.5.9`) |

**ATTENZIONE ALL'ESAME:** La differenza tra `~> 1.5` (`< 2.0`) e `~> 1.5.0` (`< 1.6.0`) è una domanda ricorrente! Conta sempre quanti numeri ci sono dopo `~>`: l'unico numero che può salire è **l'ultimo a destra**.

### 4.3 Il Dependency Lock File (`.terraform.lock.hcl`)
Introdotto in Terraform 0.14+, `.terraform.lock.hcl` è creato e aggiornato automaticamente da `terraform init` nella directory del root module.

**Cosa fa:**
- Registra la **versione esatta** selezionata per ogni provider (es. `5.46.0`), il vincolo richiesto e gli **hash crittografici** (`h1:` e `zh:`) per verificare l'integrità dei pacchetti scaricati contro attacchi supply-chain.
- Garantisce che tutti i membri del team e le pipeline CI/CD utilizzino **esattamente la stessa versione del provider**, anche quando `required_providers` usa un range come `>= 5.0`.
- **NON traccia i moduli** (i moduli non sono nel `.terraform.lock.hcl`, solo i provider!).

**Best Practice Obbligatoria (e Domanda d'Esame):**
- **`.terraform.lock.hcl` DEVE ESSERE COMMITTATO in Git / VCS!**
- La directory **`.terraform/`** (che contiene i binari scaricati e i moduli clonati) **NON deve essere committata** in Git (va inserita in `.gitignore`).

**Comandi correlati al lock file:**
```bash
# Scarica le versioni esatte bloccate in .terraform.lock.hcl
terraform init

# Aggiorna i provider alle versioni più recenti compatibili con i vincoli
# e aggiorna .terraform.lock.hcl
terraform init -upgrade

# Genera hash multi-piattaforma (es. sviluppi su macOS ma la CI gira su Linux)
terraform providers lock \
  -platform=linux_amd64 \
  -platform=darwin_arm64 \
  -platform=windows_amd64
```

---

## 5. Configurazione dei Provider, Multi-Region/Multi-Account (`alias`) e Plugin Cache

### 5.1 Blocco `provider` e Autenticazione
Il blocco `provider` configura un provider dichiarato in `required_providers` (regione, endpoint, credenziali, default tags).

> **Best Practice Sicurezza:** **Non hardcodare mai** `access_key`, `secret_key` o token nei file `.tf`! Usa variabili d'ambiente (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `ARM_CLIENT_SECRET`, `GOOGLE_CREDENTIALS`), profili condivisi, ruoli IAM / OIDC o HashiCorp Vault.

```hcl
# providers.tf

# Provider di default (senza alias)
provider "aws" {
  region = "eu-west-1"

  default_tags {
    tags = {
      ManagedBy   = "Terraform"
      Environment = "production"
    }
  }
}

# Provider secondario con alias per multi-region (es. certificati ACM su us-east-1 o replica DR)
provider "aws" {
  alias  = "us_east"
  region = "us-east-1"
}

# Provider secondario per multi-account tramite AssumeRole
provider "aws" {
  alias  = "security_account"
  region = "eu-west-1"

  assume_role {
    role_arn     = "arn:aws:iam::123456789012:role/TerraformAdmin"
    session_name = "terraform-security-audit"
  }
}
```

### 5.2 Associare una Risorsa o un Modulo a un Provider con `alias`
Per usare un provider non di default su una risorsa o data source si utilizza il meta-argument `provider = <TYPE>.<ALIAS>` (riferimento **non tra virgolette**!).

```hcl
# Risorsa che usa il provider di default (eu-west-1)
resource "aws_s3_bucket" "primary" {
  bucket = "my-app-primary-eu-west-1"
}

# Risorsa che usa il provider con alias "us_east"
resource "aws_s3_bucket" "replica_dr" {
  provider = aws.us_east
  bucket   = "my-app-replica-us-east-1"
}

# Passaggio di provider alias a un child module tramite mappa `providers`
module "dr_network" {
  source = "./modules/vpc"

  providers = {
    aws = aws.us_east
  }
}
```

> **Regola fondamentale per i moduli riutilizzabili:** Un **child module** non dovrebbe quasi mai contenere blocchi `provider` configurati al suo interno, perché altrimenti impedisce l'uso di `count`, `for_each` e `depends_on` sul blocco `module`. I provider vanno configurati nel **root module** e passati tramite `providers = { ... }` (dichiarando `configuration_aliases` nel `required_providers` del child module).

### 5.3 Plugin Cache Locale
Per evitare che ogni progetto Terraform riscarichi centinaia di MB di binari provider durante `terraform init` (specialmente in ambienti CI/CD o con molti repository), si può abilitare la **Plugin Cache** tramite variabile d'ambiente o file `~/.terraformrc`:

```bash
# Via variabile d'ambiente (la directory deve già esistere!)
mkdir -p "$HOME/.terraform.d/plugin-cache"
export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"
```

Oppure nel file CLI config `~/.terraformrc` (Linux/macOS) o `%APPDATA%\terraform.rc` (Windows):
```hcl
plugin_cache_dir = "$HOME/.terraform.d/plugin-cache"
```

> **Nota:** La plugin cache non è concurrency-safe se più `terraform init` girano in parallelo scrivendo contemporaneamente nella stessa directory di cache senza un meccanismo di sincronizzazione.

---

## 6. Ispezionare i Provider con la CLI

```bash
# Mostra l'albero dei provider richiesti dal root module e da tutti i child module
terraform providers

# Esporta lo schema completo JSON di tutti i provider inizializzati
terraform providers schema -json | jq '.provider_schemas | keys'

# Crea un mirror locale dei provider per ambienti air-gapped (senza accesso internet)
terraform providers mirror /opt/terraform-mirror
```

---

## 7. Trappole d'Esame (Exam Traps — Domini 1, 2, 3)

1. **"Terraform è cloud-agnostic, quindi lo stesso codice deploya identicamente su AWS e Azure."** -> **FALSO!** Terraform è *multi-cloud / platform-agnostic* nel **workflow e linguaggio**, ma ogni cloud richiede le risorse del proprio provider (`aws_instance` vs `azurerm_virtual_machine`). Non esiste una traduzione magica automatica tra cloud.
2. **"Il file `.terraform.lock.hcl` deve essere escluso da Git (`.gitignore`)."** -> **FALSO!** `.terraform.lock.hcl` **va sempre committato** in Git; è la cartella `.terraform/` che va ignorata.
3. **"`.terraform.lock.hcl` blocca anche le versioni dei moduli."** -> **FALSO!** Blocca esclusivamente i **provider plugins**.
4. **"Quali versioni accetta `~> 2.3` vs `~> 2.3.0`?"** -> `~> 2.3` accetta `2.3`, `2.4`, `2.99` (fino a `< 3.0`), mentre `~> 2.3.0` accetta solo patch `2.3.x` (fino a `< 2.4.0`).
5. **"Se aggiungo un nuovo provider al codice ma non eseguo `terraform init`, `terraform plan` lo scarica automaticamente."** -> **FALSO!** `terraform plan` fallirà segnalando un'inconsistenza dei plugin e richiedendo `terraform init`.
6. **"Terraform installa e aggiorna i pacchetti software dentro le VM meglio di Ansible."** -> **FALSO!** Terraform è pensato per il **provisioning dell'infrastruttura**; per il configuration management interno al sistema operativo si usano strumenti dedicati come Ansible, Chef, Puppet o immagini pre-baked con Packer.
7. **"Posso usare una variabile dentro `required_providers` o `required_version`?"** -> **FALSO!** Il blocco `terraform { ... }` accetta solo valori costanti letterali, mai variabili o funzioni.
8. **"Come si referenzia un provider con `alias = \"west\"` su una risorsa?"** -> `provider = aws.west` (senza virgolette e senza ripetere la parola `alias`).
