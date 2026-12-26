# 🌍 Terraform & Infrastructure as Code (IaC) per System Designer: Corso Completo

Benvenuto nel corso **Terraform / OpenTofu: Dall'HCL Base al Cloud Infrastructure System Design**.
Se **Docker**, **Vagrant** e **Kubernetes** gestiscono container, macchine virtuali e workload, **Terraform** è il direttore d'orchestra che **crea e governa come codice versionato su Git (`Infrastructure as Code`) l'intera infrastruttura sottostante**: reti VPC, subnet, regole firewall, DNS, bucket Object Storage S3, database gestiti, cluster Kubernetes (EKS/GKE/AKS) e persino container Docker locali!

---

## 📚 Materiali PDF Pronti per lo Studio

1. 📘 **[`Terraform_System_Design_Masterbook.pdf`](./Terraform_System_Design_Masterbook.pdf)**
   *Il manuale completo di Terraform & IaC System Design*: comandi CLI e sintassi **HCL**, architettura interna del motore **DAG (Directed Acyclic Graph)** e dei **Provider gRPC**, **State Engineering (`terraform.tfstate`, Remote Backends, State Locking, Drift Detection)**, meta-argomenti (`for_each` vs `count`, `lifecycle`), progettazione di **Moduli Riutilizzabili Multi-Ambiente** e **GitOps CI/CD in Produzione**.
2. ⚡ **[`Terraform_Architecture_CheatSheet.pdf`](./Terraform_Architecture_CheatSheet.pdf)**
   *Riferimento rapido 1-pagina landscape*: workflow CLI, blocchi HCL, confronto `for_each` vs `count`, regole di sicurezza dello State file, `moved`/`import` blocks e struttura di repository enterprise.

---

## 🗺️ Mappa del Corso (`docs/`)

```mermaid
flowchart LR
    M0["00. Comandi CLI &\nSintassi HCL Base"] --> M1["01. Core Engine,\nDAG & Providers"]
    M1 --> M2["02. Variables, Locals,\nOutputs & Functions"]
    M2 --> M3["03. State Engineering,\nLocking & Drift"]
    M3 --> M4["04. Meta-Arguments:\nfor_each & lifecycle"]
    M4 --> M5["05. Moduli Riutilizzabili\n& Multi-Environment"]
    M5 --> M6["06. Produzione, Security,\nPolicy & GitOps CI/CD"]
```

* **[Modulo 00 — Guida Completa ai Comandi CLI di Terraform e alla Sintassi HCL Base](./docs/00_Comandi_CLI_e_Sintassi_HCL_Base.md)**
  * *Cosa imparerai*: Perché il *ClickOps* (cliccare nella console web del cloud) è un disastro architetturale; il ciclo di vita in 4 fasi (**`Write` → `init` → `plan` → `apply` → `destroy`**); tutti i blocchi fondamentali di **HCL** (`terraform`, `provider`, `resource`, `data`, `variable`, `locals`, `output`, `module`) e i comandi CLI (`fmt`, `validate`, `plan -out`, `state`, `console`).
* **[Modulo 01 — Architettura Interna: Core Engine, Grafo DAG e Architettura Plugin (Providers gRPC)](./docs/01_Architettura_Core_DAG_e_Providers.md)**
  * *Cosa imparerai*: Come sono separati **Terraform Core** e i **Provider Plugins** (processi binari indipendenti che comunicano con Core via **gRPC**); come Terraform costruisce il **Directed Acyclic Graph (DAG)** dalle dipendenze implicite per creare 10 risorse in parallelo (`-parallelism=10`); perché il file **`.terraform.lock.hcl`** deve sempre essere committato su Git.
* **[Modulo 02 — Sistema dei Tipi, Variables, Validation Rules, Locals, Outputs e Funzioni Built-in](./docs/02_Variables_Outputs_Locals_e_Functions.md)**
  * *Cosa imparerai*: Tipi primitivi e complessi (`list`, `map`, `set`, `object({...})`); ordine di precedenza delle variabili (`-var`, `terraform.tfvars`, `TF_VAR_*`); blocchi `validation` per bloccare input errati prima ancora di chiamare le API cloud; `locals` vs `variable`; funzioni essenziali (`merge`, `lookup`, `cidrsubnet`, `templatefile`, `jsonencode`, `try`).
* **[Modulo 03 — State Engineering: `terraform.tfstate`, Remote Backends, State Locking, Drift e Import](./docs/03_State_Engineering_Locking_e_Drift.md)**
  * *Cosa imparerai*: Perché Terraform ha bisogno di un file di Stato (`terraform.tfstate`) per mappare il codice HCL agli ID reali del cloud; **perché non devi MAI committare `terraform.tfstate` su Git** (contiene segreti in chiaro!); architettura dei **Remote Backends** (S3 + DynamoDB / GCS / Consul) con **State Locking** e cifratura KMS; come gestire il **Configuration Drift** e importare risorse esistenti con il blocco dichiarativo `import {}`.
* **[Modulo 04 — Meta-Argomenti: Perché `for_each` Batte `count`, `dynamic` Blocks e `lifecycle`](./docs/04_Meta_Arguments_ForEach_e_Lifecycle.md)**
  * *Cosa imparerai*: Il pericolo mortale di usare `count` su una lista (rimuovere l'elemento `[0]` fa **distruggere e ricreare** tutti gli elementi successivi!) e perché **`for_each`** (indicizzato per chiave univoca) è la scelta corretta nel System Design; `lifecycle` (`create_before_destroy` per Zero-Downtime, `prevent_destroy` per i database, `ignore_changes`, `precondition`/`postcondition`) e refactoring senza distruzione con il blocco **`moved {}`**.
* **[Modulo 05 — Architettura a Moduli Riutilizzabili e Topologie Multi-Ambiente (`dev` / `stage` / `prod`)](./docs/05_Moduli_Riutilizzabili_e_Multi_Environment.md)**
  * *Cosa imparerai*: Anatomia di un Modulo Terraform ben progettato (Root Module vs Child Modules, incapsulamento, versionamento semantico); perché un gigantesco stato monolitico ("Terralith") è un anti-pattern (Blast Radius enorme e `plan` lentissimi) e come scomporre l'architettura in **Layered States (`01-network`, `02-database`, `03-compute`)** per ambiente (`environments/dev/`, `environments/prod/`) rispetto ai `terraform workspace`.
* **[Modulo 06 — System Design IaC in Produzione: Gestione Segreti, Policy-as-Code (`OPA`), Testing e GitOps CI/CD](./docs/06_System_Design_Produzione_Security_e_GitOps.md)**
  * *Cosa imparerai*: Come evitare credenziali statiche usando **OIDC Workload Identity**; perché `sensitive = true` nasconde l'output sul terminale ma **non cifra il valore nello State file**; **Policy-as-Code** (`OPA` / `Checkov` / `tfsec`); pipeline **Atlantis / GitOps PR Automation** (`plan` automatico sulla Pull Request + `apply` solo al merge) e **3 Case Studies completi di System Design con Terraform**.

---

## 🧪 Laboratori Pratici Guidati Passo-Passo (`labs/`) — 100% Eseguibili in Locale!

> 💡 **Nessun account AWS/GCP o carta di credito richiesta!**
> Poiché Terraform funziona con qualsiasi API tramite i suoi **Provider**, nei nostri laboratori useremo i provider ufficiali **`local`**, **`random`/`tls`** e **`kreuzwerker/docker`**: piloterai il tuo **Docker Engine locale** direttamente con Terraform per creare reti, volumi e cluster di container, sperimentando il 100% del motore DAG, dello State (`terraform.tfstate`), di `for_each` e dei Moduli a costo zero!

| Laboratorio | Tutorial Passo-Passo | Concetto Architetturale che Costruirai |
| :--- | :--- | :--- |
| **Lab 00: Workflow Base `init/plan/apply` & Sintassi HCL** | [`labs/lab00-workflow-base-e-hcl/README.md`](./labs/lab00-workflow-base-e-hcl/README.md) | Scrivere il tuo primo progetto HCL, capire il grafo delle dipendenze tra risorse, usare `init`, `fmt`, `validate`, `plan -out`, `apply`, testare la **Self-Healing Drift Detection** e `destroy`. |
| **Lab 01: Orchestrare Infrastruttura Docker con Terraform (`for_each` & State)** | [`labs/lab01-terraform-docker-provider-state/README.md`](./labs/lab01-terraform-docker-provider-state/README.md) | Usare il Provider Docker per provisionare una rete isolata e un cluster di container con **`for_each`**, Variables con blocchi `validation`, Outputs e ispezionare/manipolare `terraform.tfstate`. |
| **Lab 02: Progettare un Modulo Riutilizzabile Multi-Ambiente (`dev` vs `prod`)** | [`labs/lab02-moduli-e-multi-environment/README.md`](./labs/lab02-moduli-e-multi-environment/README.md) | Costruire un **Child Module** riutilizzabile (`modules/microservice-stack/`) e istanziarlo in due ambienti isolati (`envs/dev` e `envs/prod`) con stati e parametrizzazioni completamente separati! |

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 00: Guida Completa ai Comandi CLI di Terraform e alla Sintassi HCL Base | [MD](./docs/00_Comandi_CLI_e_Sintassi_HCL_Base.md) | [Dispensa PDF](./lezioni/00_Comandi_CLI_e_Sintassi_HCL_Base/dispensa_00_Comandi_CLI_e_Sintassi_HCL_Base.pdf) | [Slide PDF](./lezioni/00_Comandi_CLI_e_Sintassi_HCL_Base/slide_00_Comandi_CLI_e_Sintassi_HCL_Base.pdf) |
| **02** | Modulo 01: Architettura Interna — Core Engine, Grafo DAG e Provider Plugins (gRPC) | [MD](./docs/01_Architettura_Core_DAG_e_Providers.md) | [Dispensa PDF](./lezioni/01_Architettura_Core_DAG_e_Providers/dispensa_01_Architettura_Core_DAG_e_Providers.pdf) | [Slide PDF](./lezioni/01_Architettura_Core_DAG_e_Providers/slide_01_Architettura_Core_DAG_e_Providers.pdf) |
| **03** | Modulo 02: Sistema dei Tipi, Variables, Validation Rules, Locals, Outputs e Funzioni Built-in | [MD](./docs/02_Variables_Outputs_Locals_e_Functions.md) | [Dispensa PDF](./lezioni/02_Variables_Outputs_Locals_e_Functions/dispensa_02_Variables_Outputs_Locals_e_Functions.pdf) | [Slide PDF](./lezioni/02_Variables_Outputs_Locals_e_Functions/slide_02_Variables_Outputs_Locals_e_Functions.pdf) |
| **04** | Modulo 03: State Engineering — `terraform.tfstate`, Remote Backends, State Locking, Drift e Import | [MD](./docs/03_State_Engineering_Locking_e_Drift.md) | [Dispensa PDF](./lezioni/03_State_Engineering_Locking_e_Drift/dispensa_03_State_Engineering_Locking_e_Drift.pdf) | [Slide PDF](./lezioni/03_State_Engineering_Locking_e_Drift/slide_03_State_Engineering_Locking_e_Drift.pdf) |
| **05** | Modulo 04: Meta-Argomenti — Perché `for_each` Batte `count`, `lifecycle` e Refactoring con `moved` | [MD](./docs/04_Meta_Arguments_ForEach_e_Lifecycle.md) | [Dispensa PDF](./lezioni/04_Meta_Arguments_ForEach_e_Lifecycle/dispensa_04_Meta_Arguments_ForEach_e_Lifecycle.pdf) | [Slide PDF](./lezioni/04_Meta_Arguments_ForEach_e_Lifecycle/slide_04_Meta_Arguments_ForEach_e_Lifecycle.pdf) |
| **06** | Modulo 05: Architettura a Moduli Riutilizzabili e Topologie Multi-Ambiente (`dev` / `stage` / `prod`) | [MD](./docs/05_Moduli_Riutilizzabili_e_Multi_Environment.md) | [Dispensa PDF](./lezioni/05_Moduli_Riutilizzabili_e_Multi_Environment/dispensa_05_Moduli_Riutilizzabili_e_Multi_Environment.pdf) | [Slide PDF](./lezioni/05_Moduli_Riutilizzabili_e_Multi_Environment/slide_05_Moduli_Riutilizzabili_e_Multi_Environment.pdf) |
| **07** | Modulo 06: System Design IaC in Produzione — Security, Policy-as-Code, Testing e GitOps CI/CD | [MD](./docs/06_System_Design_Produzione_Security_e_GitOps.md) | [Dispensa PDF](./lezioni/06_System_Design_Produzione_Security_e_GitOps/dispensa_06_System_Design_Produzione_Security_e_GitOps.pdf) | [Slide PDF](./lezioni/06_System_Design_Produzione_Security_e_GitOps/slide_06_System_Design_Produzione_Security_e_GitOps.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
