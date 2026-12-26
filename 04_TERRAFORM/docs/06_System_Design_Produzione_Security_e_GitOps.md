# Modulo 06: System Design IaC in Produzione — Security, Policy-as-Code, Testing e GitOps CI/CD

> **Obiettivo per il System Designer**: Portare Terraform in produzione a livello Enterprise: eliminare le chiavi segrete statiche tramite **OIDC Federation**, proteggere i dati sensibili con **Ephemeral Resources / Write-Only Arguments**, bloccare configurazioni insicure prima del deploy con **Policy-as-Code (`OPA` / `Checkov`)**, e progettare una pipeline **GitOps Pull-Request Driven (`Atlantis` / GitHub Actions)**.

---

## 1. Gestione dei Segreti in Terraform: Evitare che Finiscano nel `tfstate`

Come abbiamo visto nel Modulo 03, qualsiasi password generata da `resource "random_password"` o letta da un `data` source normale viene salvata in chiaro dentro `terraform.tfstate`. Come progetta i segreti un Senior System Designer?

1. **Zero Chiavi Statiche per i Provider (Usa OIDC Workload Identity!)**:
   Non salvare **mai** `AWS_SECRET_ACCESS_KEY` statiche a lunga scadenza dentro i segreti di GitHub Actions / GitLab CI. Configura la federazione **OpenID Connect (OIDC)** tra la tua pipeline CI/CD e il Cloud Provider: a ogni `terraform plan`/`apply`, la pipeline ottiene un token temporaneo valido solo 15 minuti!
2. **Non passare password in chiaro nei `.tfvars` su Git**:
   Genera i segreti direttamente nel Secret Manager del Cloud (AWS Secrets Manager / HashiCorp Vault) o iniettali a runtime tramite variabili d'ambiente effimere (`TF_VAR_db_password`) lette da Vault, oppure usa le nuove **Ephemeral Resources (`ephemeral` blocks in Terraform $\ge 1.10$)** che non vengono **mai scritte nel file `terraform.tfstate`**!
3. **Blocco del Backend State**:
   Restringi tramite IAM l'accesso in lettura al bucket remoto che custodisce `terraform.tfstate` esclusivamente al ruolo della pipeline CI/CD e agli amministratori SRE, con **KMS Encryption at Rest** abilitata.

---

## 2. Piramide del Testing e Policy-as-Code (`Checkov`, `tfsec`, `OPA`, `terraform test`)

Come testi il codice dell'infrastruttura *prima* di applicarlo sulla produzione?

```mermaid
flowchart TB
    L1["1. Static Analysis & Formatting (< 1 secondo, Gratis, Offline)\nterraform fmt -check && terraform validate && tflint"]
    L2["2. Security & Policy-as-Code (< 3 secondi, Offline sul file JSON del Plan)\nCheckov / Trivy / OPA Conftest (Blocca porte 0.0.0.0/0, bucket pubblici, dischi non cifrati!)"]
    L3["3. Native Unit/Integration Tests (< 30 secondi, Ambiente Sandbox)\nterraform test (File *.tftest.hcl con blocchi run e assert!)"]
    L4["4. Plan Review in Pull Request + Apply su Merge"]

    L1 --> L2 --> L3 --> L4
```

### Esempio di Test Nativo con `terraform test` (`tests/stack.tftest.hcl`)
Nelle versioni moderne di Terraform è integrato un vero framework di test (`terraform test`) che non richiede Go/Terratest:
```hcl
# tests/validation.tftest.hcl
run "verify_naming_and_ports" {
  command = plan

  variables {
    environment = "prod"
    replicas    = 3
  }

  assert {
    condition     = docker_network.app_net.driver == "bridge"
    error_message = "La rete del microservizio deve usare il driver bridge!"
  }
}
```

---

## 3. Pipeline GitOps CI/CD per Terraform (Pattern PR-Driven / Atlantis)

In produzione, **nessuno lancia mai `terraform apply` dal proprio laptop**! Tutta l'infrastruttura segue un workflow GitOps rigoroso in **4 passi**:

```mermaid
sequenceDiagram
    participant Dev as Sviluppatore
    participant Git as GitHub / GitLab PR
    participant CI as CI Runner + Policy Engine (OPA/Checkov)
    participant Cloud as Infrastruttura Produzione + Remote State

    Dev->>Git: 1. Apre Pull Request (modifica environments/prod/main.tf)
    Git->>CI: 2. Trigger automatico su PR
    CI->>Cloud: Acquisisce State Lock -> Esegue fmt, validate, Checkov, 'terraform plan -out=tfplan'
    CI-->>Git: 3. Posta l'output completo del PLAN come commento nella Pull Request!
    Note over Dev,Git: Team SRE legge il commento del Plan (+2 create, 0 destroy) e approva la PR
    Dev->>Git: 4. Merge sulla branch 'main' (o commenta 'atlantis apply')
    Git->>CI: Esegue 'terraform apply tfplan' usando il piano firmato e rilascia il Lock!
```

---

## 4. Tre Case Studies Completi di System Design con Terraform

### Case Study 1: Lo Stack Completo End-to-End (Terraform + Kubernetes + Docker)
* **Domanda classica di System Design**: *"Come devono collaborare Terraform, Kubernetes e Docker nella stessa azienda senza pestarsi i piedi?"*
* **La Regola della Separazione dei Confini (Layered Ownership)**:
  1. **Livello 1 — Terraform (`01-cloud-foundation` & `02-k8s-cluster`)**:
     Terraform crea le reti VPC, i database gestiti esterni, i bucket S3, il Container Registry, il **Cluster Kubernetes** (i Worker Nodes VM) e installa **un solo componente di bootstrap** dentro Kubernetes: **ArgoCD** (più i controller infrastrutturali base come Cilium e cert-manager).
  2. **Livello 2 — Kubernetes & GitOps (ArgoCD)**:
     **Non usare Terraform per fare il deploy dei singoli microservizi applicativi (`Deployment` che cambiano 20 volte al giorno)**! Quelli sono gestiti da Kubernetes + ArgoCD.
  3. **Livello 3 — Docker**:
     Compila e impacchetta i microservizi in immagini OCI immutabili distribuite da Kubernetes sui nodi provisionati da Terraform!

### Case Study 2: Scomposizione di un Monolite Terraform ("Terralith") senza Downtime
* **Scenario**: Un'azienda ha un unico `terraform.tfstate` con 500 risorse (Rete + Database + 30 Microservizi) e vuole dividerlo in 3 stati separati (`01-network`, `02-database`, `03-apps`) senza distruggere né riavviare un singolo server in produzione.
* **Procedura Chirurgica del System Designer**:
  1. Si effettua un backup completo del file `terraform.tfstate` originale.
  2. Si creano le 3 nuove cartelle (`01-network/`, `02-database/`, `03-apps/`) copiando i rispettivi blocchi `.tf`.
  3. Per ogni risorsa spostata, si rimuove dallo stato vecchio senza distruggerla nel mondo reale (`terraform state rm <risorsa>` o blocco dichiarativo `removed { from = ... lifecycle { destroy = false } }`) e la si importa nel nuovo stato con il blocco **`import { to = ... id = ... }`**.
  4. Si verifica che in tutte e 3 le nuove cartelle `terraform plan` restituisca **`No changes. Your infrastructure matches the configuration.`**!
  5. Si collegano i layer usando `terraform_remote_state` o `data` sources (es. `03-apps` legge in sola lettura l'ID della rete creata da `01-network` tramite `data "docker_network"`).

### Case Study 3: Disaster Recovery Multi-Region / Multi-Environment Istantaneo
* **Scenario**: Garantire che in caso di perdita completa della Region Primaria (`eu-west-1`), l'azienda possa accendere l'intera infrastruttura identica nella Region Secondaria (`eu-central-1`) in meno di 15 minuti.
* **Soluzione con Moduli Terraform**:
  Poiché l'intera architettura è incapsulata in un modulo parametrizzato `modules/platform-stack`, il file `environments/dr-frankfurt/main.tf` contiene solo 15 righe che richiamano lo stesso identico modulo cambiando `region = "eu-central-1"` e puntando all'ultimo backup S3 replicato del database!
