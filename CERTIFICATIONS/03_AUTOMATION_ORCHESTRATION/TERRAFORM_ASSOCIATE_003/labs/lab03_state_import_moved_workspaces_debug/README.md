# Lab 03 — State Surgery, Blocco `import` (1.5+), `moved`, CLI Workspaces e Debugging `TF_LOG`

> **Domini praticati:** Dominio 4 (Use Terraform outside of core workflow), Dominio 7 (State & Workspaces)
> **Prerequisiti:** Terraform CLI `>= 1.5.0`. **100% locale** (usa `hashicorp/local` e `hashicorp/random`).

---

## Obiettivi del Laboratorio
1. Ispezionare `terraform.tfstate` (`serial`, `lineage`) e usare `terraform state list`, `show`, `rm` e `pull`.
2. Usare `terraform apply -replace` (sostituto moderno di `terraform taint`) e `terraform apply -refresh-only` (sostituto moderno di `terraform refresh`).
3. Rinominare una risorsa senza distruggerla usando il blocco dichiarativo **`moved`** (Terraform 1.1+).
4. Importare una risorsa esistente (simulata con `random_string` o `local_file` / sintassi blocco `import` 1.5+) e usare `-generate-config-out`.
5. Creare e gestire **CLI Workspaces** (`default`, `dev`, `staging`) osservando la directory `terraform.tfstate.d/`.
6. Catturare log diagnostici granulari con `TF_LOG_CORE`, `TF_LOG_PROVIDER` e `TF_LOG_PATH`.

---

## Passo 1 — Inizializza la Configurazione Base

```bash
mkdir -p ~/tf-lab03 && cd ~/tf-lab03
```

Crea `main.tf`:
```hcl
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6.0"
    }
  }
}

resource "random_pet" "server_name" {
  prefix = terraform.workspace
  length = 2
}

resource "local_file" "server_info" {
  filename = "${path.module}/servers/${terraform.workspace}-${random_pet.server_name.id}.txt"
  content  = "Workspace=${terraform.workspace}\nServer=${random_pet.server_name.id}\n"
}

output "workspace_active" {
  value = terraform.workspace
}

output "server_file" {
  value = local_file.server_info.filename
}
```

Esegui `init` e `apply`:
```bash
terraform init
terraform apply -auto-approve
```

Ispeziona lo state con `terraform state`:
```bash
terraform state list
terraform state show random_pet.server_name
terraform state pull | grep -E '"(version|serial|lineage)"'
```

---

## Passo 2 — `-replace` e `-refresh-only` (Fuori dal Core Workflow)

### 2.1 Sostituzione forzata con `-replace` (al posto del deprecato `terraform taint`)
Forza la generazione di un nuovo nome `random_pet` e osserva come Terraform pianifica la sostituzione sia di `random_pet.server_name` sia del file dipendente `local_file.server_info`:
```bash
terraform plan -replace="random_pet.server_name"
terraform apply -replace="random_pet.server_name" -auto-approve
```

### 2.2 Rilevamento Drift e `-refresh-only` (al posto del deprecato `terraform refresh`)
Simula un **drift manuale** cancellando il file generato fuori da Terraform:
```bash
rm -f servers/default-*.txt
```
1. Esegui un normale `terraform plan`: Terraform rileva che il file non esiste più e propone `+ create` per ripristinarlo.
2. Esegui invece `terraform plan -refresh-only`:
   ```bash
   terraform plan -refresh-only
   ```
   Osserva che Terraform **NON propone di ricreare il file**, ma mostra solo l'aggiornamento che applicherebbe allo state file per rispecchiare la realtà.
3. Ripristina ora il file con `terraform apply -auto-approve`.

---

## Passo 3 — Refactoring Senza Distruzione con il Blocco `moved`

Supponi di voler rinominare `random_pet.server_name` in `random_pet.node_hostname` **senza generare un nuovo nome né ricreare il file**.

Modifica `main.tf` rinominando la risorsa e aggiungendo un blocco `moved`:
```hcl
resource "random_pet" "node_hostname" {
  prefix = terraform.workspace
  length = 2
}

moved {
  from = random_pet.server_name
  to   = random_pet.node_hostname
}

resource "local_file" "server_info" {
  filename = "${path.module}/servers/${terraform.workspace}-${random_pet.node_hostname.id}.txt"
  content  = "Workspace=${terraform.workspace}\nServer=${random_pet.node_hostname.id}\n"
}
```

Esegui `terraform plan`:
```bash
terraform plan
```
**Risultato atteso:**
`# random_pet.server_name has moved to random_pet.node_hostname`
`No changes. Your infrastructure matches the configuration.` (0 to add, 0 to change, 0 to destroy!).
Applica il refactoring allo state con `terraform apply -auto-approve` e verifica con `terraform state list`.

---

## Passo 4 — State Removal (`terraform state rm`) e Blocco Dichiarativo `import` (1.5+)

### 4.1 "Dimentica" una risorsa senza distruggerla
```bash
terraform state rm local_file.server_info
```
Verifica che:
1. `terraform state list` non elenca più `local_file.server_info`.
2. Il file fisico in `servers/default-*.txt` **esiste ancora** su disco! (`ls -la servers/`)

### 4.2 Import Dichiarativo con Blocco `import` (Terraform 1.5+)
Il provider `random` supporta l'import di `random_string` tramite il valore stesso. Aggiungi un blocco `import` in un file `imports.tf`:
```hcl
# imports.tf
import {
  to = random_string.imported_token
  id = "legacy-token-2026"
}
```
Fai generare automaticamente il codice HCL a Terraform:
```bash
terraform plan -generate-config-out=generated.tf
```
Ispeziona il file `generated.tf` appena creato da Terraform:
```bash
cat generated.tf
```
Noterai che Terraform ha generato il blocco `resource "random_string" "imported_token"` completo!
Per pulire questo esperimento, rimuovi `imports.tf` e `generated.tf` e riesegui `terraform apply -auto-approve` (che ricreerà/riallineerà `local_file.server_info`).

---

## Passo 5 — CLI Workspaces e `terraform.tfstate.d/`

```bash
# Mostra il workspace attivo (default)
terraform workspace show

# Crea e seleziona il workspace "staging"
terraform workspace new staging
terraform apply -auto-approve

# Crea e seleziona il workspace "prod"
terraform workspace new prod
terraform apply -auto-approve

# Elenca tutti i workspace
terraform workspace list

# Osserva dove Terraform ha salvato i 3 state file indipendenti!
ls -la terraform.tfstate*
ls -la terraform.tfstate.d/*/
ls -la servers/
```
Prova a eliminare il workspace `default` per verificare la regola d'esame:
```bash
terraform workspace delete default
# Errore atteso: Workspace "default" cannot be deleted!
```

---

## Passo 6 — Debugging Avanzato con `TF_LOG`

Cattura i log separati per Core e Provider dentro un file:
```bash
export TF_LOG_CORE=INFO
export TF_LOG_PROVIDER=TRACE
export TF_LOG_PATH="./tf-debug.log"

terraform plan

# Esamina le prime 30 righe del file di log (noterai le chiamate gRPC al provider!)
head -n 30 tf-debug.log

# Disabilita le variabili d'ambiente
unset TF_LOG_CORE TF_LOG_PROVIDER TF_LOG_PATH
```

---

## Passo 7 — Pulizia Completa di Tutti i Workspaces

Ricorda che un workspace non può essere eliminato finché ha risorse nello state o è selezionato:
```bash
terraform workspace select prod && terraform destroy -auto-approve
terraform workspace select staging && terraform destroy -auto-approve
terraform workspace select default && terraform destroy -auto-approve

terraform workspace delete prod
terraform workspace delete staging
rm -f tf-debug.log
```
