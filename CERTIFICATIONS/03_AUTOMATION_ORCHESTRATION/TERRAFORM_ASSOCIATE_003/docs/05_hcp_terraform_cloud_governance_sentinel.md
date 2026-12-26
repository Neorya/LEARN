# Capitolo 05 — HCP Terraform (Terraform Cloud), Governance, Sentinel e OPA

> **Dominio Ufficiale Coperto:**
> - **Dominio 9:** Understand Terraform Cloud (HCP Terraform) capabilities

> **Nota Terminologica:** HashiCorp ha rinominato **Terraform Cloud** in **HCP Terraform**. Nell'esame 003 potresti incontrare entrambi i nomi (spesso ancora "Terraform Cloud"): si riferiscono alla stessa piattaforma SaaS gestita da HashiCorp (`app.terraform.io`).

---

## 1. Terraform Community Edition vs HCP Terraform vs Terraform Enterprise

| Caratteristica | Terraform Community Edition (CLI / OSS) | HCP Terraform (ex Terraform Cloud) | Terraform Enterprise (TFE) |
| :--- | :--- | :--- | :--- |
| **Deployment** | Binario CLI eseguito localmente o nella propria CI | **SaaS gestito** da HashiCorp (`app.terraform.io`) | **Self-hosted** (installato nei propri datacenter, VPC privata o air-gapped) |
| **State Management** | Locale o backend configurato manualmente (S3, GCS, ecc.) | **Remote State & Locking gestiti**, versionati e cifrati nativamente | Come HCP Terraform, ma storage completamente on-prem / proprio cloud |
| **Esecuzione** | Solo locale / propria CI | **Remote Execution** (worker HashiCorp), Local o **HCP Agents** | Remote Execution su propri nodi / cluster Kubernetes / Agents |
| **Collaborazione & RBAC** | Nessuno nativo (delegato a Git + IAM) | Organizzazioni, Progetti, Teams, RBAC, UI Web, Cronologia Run | Tutto HCP Terraform + limiti personalizzabili, clustering HA, audit log completi |
| **Governance & Policy** | Nessuno nativo | **Sentinel**, **OPA**, Cost Estimation, Drift Detection, Run Tasks | Tutto HCP Terraform + compliance stringenti (banche, difesa, dati sovrani) |
| **Private Registry** | No (richiede server esterno) | **Incluso** (moduli e provider privati) | **Incluso** (privato nella propria rete) |

---

## 2. Modalità di Esecuzione (Execution Modes) in HCP Terraform

Ogni workspace in HCP Terraform può essere configurato con una di **3 modalità di esecuzione**:

1. **Remote Execution (Default):** I `plan` e gli `apply` vengono eseguiti su **ambienti Linux effimeri e isolati gestiti da HCP Terraform**. I log vengono mostrati in streaming sia sulla Web UI che sul terminale CLI locale.
2. **Local Execution:** HCP Terraform viene usato **solo per archiviare e bloccare lo state file remoto** (come un backend S3 avanzato), mentre `plan` e `apply` girano fisicamente sulla macchina dello sviluppatore o sul runner CI. *(Nota: in modalità Local non si possono usare Sentinel/OPA remoti né Cost Estimation).*
3. **Agent Execution (HCP Terraform Agents):** Le esecuzioni girano su **agent leggeri self-hosted** installati dentro la rete privata aziendale (VPC privata, on-premise) che eseguono polling sicuro in uscita verso HCP Terraform. Permette di gestire risorse interne **non esposte su Internet** senza aprire porte firewall in ingresso!

---

## 3. I 3 Workflow di HCP Terraform

HCP Terraform supporta tre modalità operative per avviare i run (`plan`/`apply`):

### 3.1 VCS-Driven Workflow (Il più usato nei team!)
Colleghi un workspace a un repository Git (GitHub, GitLab, Bitbucket, Azure DevOps):
- **Pull Request -> Speculative Plan:** Quando apri una PR, HCP Terraform esegue automaticamente un **Speculative Plan** (un `plan` in sola lettura che **non può mai essere applicato** e non modifica lo state) e posta il risultato come check sulla PR per la code review.
- **Merge sul branch principale -> Run effettivo:** Quando la PR viene approvata e mergiata, HCP Terraform avvia automaticamente un nuovo `plan` e (a seconda dell'impostazione del workspace) attende conferma manuale sulla UI (**Manual Apply**) oppure applica automaticamente (**Auto Apply**).

### 3.2 CLI-Driven Workflow (Blocco `cloud`)
Consente di continuare a usare i comandi locali (`terraform plan`, `terraform apply`) eseguendoli in remoto su HCP Terraform:

```hcl
# backend.tf
terraform {
  cloud {
    organization = "acme-corp"

    workspaces {
      # Opzione A: collega un singolo workspace specifico
      name = "payments-prod"

      # Opzione B (alternativa a `name`): collega un gruppo di workspace tramite tag
      # tags = ["app:payments", "region:eu"]
    }
  }
}
```

Per autenticarsi dalla CLI verso HCP Terraform:
```bash
# Apre il browser per generare un API token e lo salva in ~/.terraform.d/credentials.tfrc.json
terraform login

# Inizializza la connessione al workspace remoto (e migra lo state se presente)
terraform init
```
> **Nota:** Il blocco `cloud { ... }` sostituisce il vecchio `backend "remote" { ... }` (ancora supportato ma legacy) e non può coesistere con un altro blocco `backend`.

### 3.3 API-Driven Workflow
Utilizza le **REST API di HCP Terraform** per caricare archivi di configurazione e orchestrare run da pipeline CI/CD esistenti (Jenkins, GitHub Actions, GitLab CI, CircleCI) o portali interni self-service.

---

## 4. HCP Terraform Workspaces vs CLI Workspaces (DOMANDA CLASSICA D'ESAME!)

Questa è una delle distinzioni più importanti dell'intero esame Terraform Associate (003):

| Aspetto | CLI Workspaces (`terraform workspace ...`) | HCP Terraform Workspaces |
| :--- | :--- | :--- |
| **Cosa sono** | Più state file alternativi associati alla **stessa directory locale / backend**. | **Unità complete e indipendenti** di gestione infrastrutturale nella piattaforma SaaS. |
| **Variabili & Credenziali** | Condivise nella stessa directory locale (alto rischio di mischiare `dev` e `prod`). | **Isolate per workspace** (o condivise in modo controllato tramite **Variable Sets**). |
| **RBAC / Permessi** | Nessun controllo accessi granulare per workspace. | **RBAC completo** per team/utente (Read, Plan, Write, Admin) per singolo workspace o Project. |
| **Connessione VCS** | Nessuna (gestita manualmente via Git locale). | Ogni workspace può puntare a un **repository, branch e working directory** diversi. |
| **Cronologia & Audit** | Solo ultimo state + `.backup` locale. | **Cronologia completa** di ogni Run, log, diff dello state e utente che ha approvato. |
| **Consigliati per separare Dev/Staging/Prod?** | **NO** (sconsigliato da HashiCorp per isolamento forte). | **SÌ** (pattern ufficiale raccomandato: un workspace per ambiente/componente). |

---

## 5. Gestione Variabili, Variable Sets, Private Registry e Funzionalità Avanzate

### 5.1 Variabili e Variable Sets in HCP Terraform
In HCP Terraform esistono due categorie di variabili configurabili per workspace:
1. **Terraform Variables:** Valorizzano i blocchi `variable "..." {}` nel codice HCL (equivalenti a `-var` o `.tfvars`).
2. **Environment Variables:** Iniettate nell'ambiente shell del runner (es. `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `TF_LOG`, `CONFIRM_DESTROY=1`).

- **Sensitive Variables (Write-Only):** Una volta marcata `Sensitive` nella UI di HCP Terraform, il valore viene **cifrato a riposo** e diventa **write-only**: nessuno (neanche gli admin) può rileggerlo nella UI o via API; può solo essere sovrascritto o eliminato!
- **Variable Sets:** Consentono di definire un insieme di variabili (es. credenziali AWS di un account o tag aziendali) una sola volta a livello di **Organization** e applicarlo automaticamente a **tutti i workspace** o a specifici **Projects/Workspaces**, evitando duplicazioni.
- **Dynamic Provider Credentials (OIDC):** HCP Terraform può autenticarsi dinamicamente verso AWS, Azure, GCP e Vault tramite **Workload Identity / OIDC** con token a breve scadenza, eliminando completamente le chiavi statiche!

### 5.2 Private Registry & No-Code Provisioning
- **Private Registry:** Permette all'organizzazione di pubblicare **moduli privati** (collegati a repo Git versionati con tag semver `v1.0.0`) e **provider privati**, accessibili solo ai membri dell'organizzazione.
- **No-Code Provisioning (Plus/Enterprise):** Permette ai team di piattaforma di esporre moduli approvati del Private Registry tramite un semplice form web, consentendo agli sviluppatori di deployare infrastruttura conforme **senza scrivere una sola riga di HCL**.

### 5.3 Run Triggers, Cost Estimation e Drift Detection
- **Run Triggers:** Collegano un *source workspace* (es. `networking-prod`) a uno o più *downstream workspaces* (es. `app-prod`). Quando un `apply` termina con successo sul source workspace, HCP Terraform avvia automaticamente un run sui downstream workspaces!
- **Cost Estimation:** Eseguita **dopo il `plan` e prima di Policy Check / `apply`**, stima il costo mensile stimato e il delta di spesa delle risorse cloud pianificate (AWS, Azure, GCP). I risultati possono essere usati nelle policy Sentinel (es. *"blocca il deploy se il delta mensile supera \$500"*).
- **Health Assessments (Drift Detection & Continuous Validation):** Esegue periodicamente controlli automatici in background sui workspace per rilevare **configuration drift** (modifiche manuali fuori da Terraform) e verificare i blocchi `check` in continuo, notificando via Slack/webhook/email.

---

## 6. Policy as Code: Sentinel e OPA (Open Policy Agent)

La **Policy as Code** permette di applicare guardrail di sicurezza, compliance e costi **automaticamente prima che qualsiasi infrastruttura venga creata o modificata**.

### 6.1 Quando Vengono Eseguiti i Policy Check? (DOMANDA D'ESAME GARANTITA!)

```text
  [ 1. PLAN ]  --->  [ 2. COST ESTIMATION ]  --->  [ 3. POLICY CHECK (Sentinel/OPA) ]  --->  [ 4. APPLY ]
```
> **RICORDA PER L'ESAME:** Sentinel (e OPA) vengono eseguiti **TRA `terraform plan` e `terraform apply`** (subito dopo `plan` e l'eventuale `Cost Estimation`, e **PRIMA** di `apply`). Analizzano il piano generato (non il codice grezzo prima del plan), quindi conoscono tutti i valori risolti!

### 6.2 HashiCorp Sentinel: I 3 Enforcement Levels

**Sentinel** è il framework proprietario Policy-as-Code di HashiCorp integrato in HCP Terraform e Terraform Enterprise. Supporta **3 livelli di enforcement**:

| Livello di Enforcement | Comportamento quando la Policy FALLISCE | Può essere sovrascritto (Override)? |
| :--- | :--- | :--- |
| **`advisory`** | Mostra un **warning** informativo; il run **prosegue normalmente** verso `apply`. | Non necessario (non blocca). |
| **`soft-mandatory`** | **Blocca** il run, MA un utente con permessi specifici (Organization Owner / team autorizzato) può eseguire un **Override** manuale motivato (registrato nell'audit log) per proseguire con `apply`. | **SÌ** (solo utenti autorizzati). |
| **`hard-mandatory`** | **Blocca definitivamente** il run. Nessuno può fare override: il codice HCL deve essere corretto affinché la policy passi. | **NO** (mai sovrascrivibile!). |

Esempio concettuale di policy Sentinel (che impone che ogni istanza EC2 abbia il tag `Owner`):
```sentinel
import "tfplan/v2" as tfplan

ec2_instances = filter tfplan.resource_changes as _, rc {
    rc.type is "aws_instance" and
    (rc.change.actions contains "create" or rc.change.actions contains "update")
}

main = rule {
    all ec2_instances as _, instance {
        instance.change.after.tags contains "Owner"
    }
}
```

### 6.3 OPA (Open Policy Agent) e Run Tasks
- **OPA (Open Policy Agent):** HCP Terraform supporta nativamente anche policy scritte in linguaggio **Rego** tramite OPA (alternativa open-source a Sentinel), con livelli `advisory` e `mandatory`. Le policy OPA vengono organizzate in **Policy Sets** esattamente come Sentinel e collegate globalmente o a specifici Projects/Workspaces.

Esempio pratico di policy OPA (Rego) che vieta istanze EC2 di tipo troppo costoso in `dev`:
```rego
package terraform.policies.instance_size

import input.plan as tfplan

allowed_types := {"t3.micro", "t3.small", "t3.medium"}

deny[msg] {
  resource := tfplan.resource_changes[_]
  resource.type == "aws_instance"
  action := resource.change.actions[_]
  action == "create"
  instance_type := resource.change.after.instance_type
  not allowed_types[instance_type]
  msg := sprintf("Instance type '%s' non consentito in dev per '%s'", [instance_type, resource.address])
}
```

- **Run Tasks:** Consentono di integrare tool di sicurezza, compliance e FinOps di terze parti (es. **Snyk**, **Infracost**, **Checkov**, **Datadog**, **Bridgecrew**) tramite webhook HMAC-firmati in 4 stage del ciclo di vita del run:
  1. `pre-plan`: prima che Terraform calcoli il piano.
  2. `post-plan`: dopo il piano e prima dell'apply (stadio più usato per analisi di sicurezza/costi sul plan JSON).
  3. `pre-apply`: subito prima dell'esecuzione delle modifiche.
  4. `post-apply`: dopo l'apply, per audit, inventario CMDB o notifiche.

### 6.4 Gestire HCP Terraform come Codice (`tfe` Provider)
Uno dei pattern più maturi in azienda (e apprezzato nei contesti enterprise) è gestire gli stessi workspace, team, policy set e variable set di HCP Terraform tramite il provider ufficiale **`hashicorp/tfe`**:

```hcl
terraform {
  required_providers {
    tfe = {
      source  = "hashicorp/tfe"
      version = "~> 0.58.0"
    }
  }
}

resource "tfe_project" "payments" {
  organization = "acme-corp"
  name         = "payments-platform"
}

resource "tfe_workspace" "payments_prod" {
  name           = "payments-prod"
  organization   = "acme-corp"
  project_id     = tfe_project.payments.id
  execution_mode = "remote"
  auto_apply     = false
}

resource "tfe_variable" "env_name" {
  key          = "environment"
  value        = "prod"
  category     = "terraform" # oppure "env" per Environment Variable
  workspace_id = tfe_workspace.payments_prod.id
  sensitive    = false
}
```

---

## 7. Governance, RBAC, Autenticazione e Piani HCP Terraform

### 7.1 Gerarchia Organizzativa in HCP Terraform
```text
Organization (es. acme-corp)
 ├── Teams & RBAC (es. platform-admins, dev-team, security-auditors)
 ├── Variable Sets & Policy Sets (Sentinel / OPA)
 ├── Private Registry (moduli e provider privati: app.terraform.io/<ORG>/<NAME>/<PROVIDER>)
 └── Projects (raggruppamenti logici di workspace con permessi condivisi)
      ├── Workspace: app-dev     (branch: develop, auto-apply: ON)
      ├── Workspace: app-staging (branch: staging, auto-apply: ON)
      └── Workspace: app-prod    (branch: main,    auto-apply: OFF, Sentinel: hard-mandatory)
```

### 7.2 Livelli di Permesso RBAC su Workspace e Projects
In HCP Terraform i permessi vengono assegnati ai **Teams** (non direttamente ai singoli utenti, per facilitare l'audit e la scalabilità):

| Livello RBAC | Lettura State / Run | Esecuzione Plan (Speculative) | Esecuzione Apply / Lock | Modifica Variabili / Impostazioni / Delete |
| :--- | :---: | :---: | :---: | :---: |
| **`Read`** | Sì | No | No | No |
| **`Plan`** | Sì | Sì | No | No |
| **`Write`** | Sì | Sì | Sì (e gestione variabili) | No (non può eliminare workspace) |
| **`Admin`** | Sì | Sì | Sì | Sì (controllo completo) |

Esistono inoltre permessi **Custom** granulari (es. consentire solo `Download Sentinel mocks` o `Override soft-mandatory policies`).

### 7.3 Convenzione di Naming per il Private Registry
Quando pubblichi un modulo nel **Private Registry** di HCP Terraform da un repository Git, il nome del repository deve seguire la convenzione standard:
- `terraform-<PROVIDER>-<NAME>` (es. `terraform-aws-vpc`, `terraform-azurerm-aks`).
- I tag Git devono seguire il **Semantic Versioning** (es. `v1.0.0`, `v1.2.3`).
- Il blocco `module` lo referenzia con: `source = "app.terraform.io/<ORG>/<NAME>/<PROVIDER>"` e supporta `version = "~> 1.2"`.

### 7.4 Differenze Chiave tra i Piani (Free, Standard, Plus, Enterprise — Livello Esame 003)
- **Free:** Fino a 500 risorse gestite gratuitamente; include Remote State & Locking, Remote Execution, VCS integration, Private Registry, CLI/API workflows. Ideale per singoli e piccoli team.
- **Standard:** Aggiunge **Teams & RBAC avanzato**, **Policy as Code (Sentinel / OPA)**, Cost Estimation, Run Tasks, più esecuzioni concorrenti.
- **Plus:** Aggiunge **SSO / SAML**, **Audit Logging**, **Drift Detection / Health Assessments**, **HCP Terraform Agents** (per reti private), **No-Code Provisioning**.
- **Enterprise (Self-Hosted):** Installazione privata on-premise / VPC isolata (Kubernetes / Docker / Nomad), supporto air-gapped, clustering HA, limiti scalabili dedicati e conformità normativa massima (dati mai fuori dal perimetro aziendale).

---

## 8. Trappole d'Esame (Exam Traps — Dominio 9)

1. **"In quale fase del workflow vengono eseguite le policy Sentinel?"** -> **Tra `plan` e `apply`** (dopo `plan` e prima di `apply`). MAI prima di `plan` e MAI dopo `apply`!
2. **"Quale enforcement level di Sentinel permette a un amministratore di forzare l'apply nonostante il fallimento della policy?"** -> **`soft-mandatory`**. (`hard-mandatory` non può MAI essere scavalcato; `advisory` non blocca affatto).
3. **"Qual è la differenza tra un Speculative Plan e un normale Plan in HCP Terraform?"** -> Uno **Speculative Plan** (tipicamente su una Pull Request VCS) mostra cosa cambierebbe ma **non può essere applicato** e non acquisisce lock distruttivi sullo state.
4. **"Un amministratore può leggere il valore in chiaro di una variabile marcata `Sensitive` nella UI di HCP Terraform?"** -> **NO!** Le variabili `Sensitive` in HCP Terraform sono **write-only**: possono solo essere sovrascritte o rimosse, mai rilette.
5. **"Cosa serve per collegare un workspace HCP Terraform a risorse in una rete aziendale privata non raggiungibile da Internet?"** -> **HCP Terraform Agents** (modalità Agent Execution).
6. **"Cosa fa un Run Trigger in HCP Terraform?"** -> Avvia automaticamente un run in un workspace *downstream* quando termina con successo un `apply` in un workspace *upstream* (source).
7. **"Quale comando CLI configura le credenziali locali per autenticarsi con HCP Terraform?"** -> **`terraform login`** (salva il token in `~/.terraform.d/credentials.tfrc.json`).
8. **"Quale vantaggio offre `Terraform Enterprise` rispetto a `HCP Terraform`?"** -> È **self-hosted** (gira nell'infrastruttura privata/on-premise del cliente per requisiti di sovranità dei dati, compliance o ambienti air-gapped).
