# Lab 01 — Core Workflow, Variabili, Precedenza, Espressioni e `terraform console`

> **Domini praticati:** Dominio 3 (Basics & Providers), Dominio 6 (Core Workflow), Dominio 8 (Variables, Expressions, Functions)
> **Prerequisiti:** Terraform CLI `>= 1.5.0` installato localmente. **Nessun account cloud richiesto** (usa solo i provider `hashicorp/local` e `hashicorp/random`).

---

## Obiettivi del Laboratorio
1. Inizializzare un progetto Terraform, ispezionare `.terraform.lock.hcl` e capire i vincoli di versione `~>`.
2. Eseguire il Core Workflow completo: `fmt`, `validate`, `plan -out=tfplan`, `apply tfplan`, `output`, `destroy`.
3. Dimostrare sperimentalmente la **gerarchia di precedenza delle variabili** (`default` < `TF_VAR_` < `terraform.tfvars` < `*.auto.tfvars` < `-var`).
4. Testare espressioni `for`, funzioni built-in (`templatefile`, `cidrsubnet`, `merge`, `upper`, `try`) e `terraform console`.
5. Verificare il comportamento di `sensitive = true` in CLI vs nel file `terraform.tfstate`.

---

## Passo 1 — Setup della Directory e dei File HCL

Crea una directory di lavoro temporanea:
```bash
mkdir -p ~/tf-lab01 && cd ~/tf-lab01
```

### 1.1 Crea `versions.tf`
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
```

### 1.2 Crea `variables.tf`
```hcl
variable "environment" {
  description = "Nome dell'ambiente (dev, staging, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Valori consentiti per environment: dev, staging, prod."
  }
}

variable "services" {
  description = "Elenco dei microservizi da configurare"
  type        = list(string)
  default     = ["auth", "billing", "catalog", "db"]
}

variable "vpc_cidr" {
  description = "CIDR di base della rete simulata"
  type        = string
  default     = "10.20.0.0/16"
}

variable "api_secret" {
  description = "Segreto di test per verificare sensitive = true"
  type        = string
  default     = "SuperSecretToken123!"
  sensitive   = true
}
```

### 1.3 Crea `main.tf`
```hcl
locals {
  # Espressione for con filtro if: solo servizi con lunghezza > 2, in maiuscolo
  active_services = [for s in var.services : upper(s) if length(s) > 2]

  # Mappa servizio -> subnet CIDR calcolata con cidrsubnet()
  service_subnets = {
    for idx, s in var.services : s => cidrsubnet(var.vpc_cidr, 8, idx + 1)
  }

  banner = <<-EOF
    ========================================
    App Config Generata da Terraform
    Environment : ${var.environment}
    Servizi     : ${join(", ", local.active_services)}
    ========================================
  EOF
}

resource "random_id" "deployment" {
  byte_length = 4
}

resource "random_password" "db_pass" {
  length  = 16
  special = true
}

resource "local_file" "app_config" {
  filename = "${path.module}/output/config-${var.environment}.json"
  content = jsonencode({
    deployment_id   = random_id.deployment.hex
    environment     = var.environment
    active_services = local.active_services
    service_subnets = local.service_subnets
  })
}

resource "local_file" "banner_txt" {
  filename = "${path.module}/output/banner.txt"
  content  = local.banner
}
```

### 1.4 Crea `outputs.tf`
```hcl
output "deployment_id" {
  description = "ID esadecimale generato per il deploy"
  value       = random_id.deployment.hex
}

output "service_subnets" {
  description = "Mappa delle subnet calcolate per ogni servizio"
  value       = local.service_subnets
}

output "generated_db_password" {
  description = "Password generata (deve essere sensitive = true!)"
  value       = random_password.db_pass.result
  sensitive   = true
}
```

---

## Passo 2 — Esegui il Core Workflow (`init`, `fmt`, `validate`, `plan`, `apply`)

```bash
# 1. Inizializza e scarica i provider
terraform init

# Osserva il file .terraform.lock.hcl appena creato:
cat .terraform.lock.hcl

# 2. Controlla la formattazione canonica e valida la sintassi
terraform fmt -check -diff
terraform validate

# 3. Genera un execution plan salvato su disco
terraform plan -out=tfplan

# 4. Applica il plan salvato (nota: NON chiede conferma "yes"!)
terraform apply tfplan
rm -f tfplan
```

Ispeziona i file generati e gli output:
```bash
cat output/banner.txt
cat output/config-dev.json
terraform output
terraform output -raw generated_db_password
```

---

## Passo 3 — Verifica la Trappola d'Esame di `sensitive = true`

Nota che `terraform output` ha mostrato `generated_db_password = <sensitive>`. Ora controlla il file `terraform.tfstate`!
```bash
grep -n -C 2 "result" terraform.tfstate
```
**Osservazione chiave:** La password generata è **visibile in chiaro** dentro `terraform.tfstate`! Ecco perché lo state file non va mai committato su Git e va protetto con un remote backend cifrato.

---

## Passo 4 — Dimostra la Precedenza delle Variabili

Esegui questi comandi in sequenza osservando il valore pianificato di `filename`:

```bash
# Livello 2: variabile d'ambiente TF_VAR_ (batte default = "dev")
export TF_VAR_environment="staging"
terraform plan | grep filename

# Livello 3: terraform.tfvars (batte TF_VAR_)
echo 'environment = "prod"' > terraform.tfvars
terraform plan | grep filename

# Livello 5: *.auto.tfvars (batte terraform.tfvars)
echo 'environment = "dev"' > override.auto.tfvars
terraform plan | grep filename

# Livello 6: flag CLI -var (batte tutto!)
terraform plan -var="environment=prod" | grep filename

# Prova la validazione fallita (deve restituire errore!)
terraform plan -var="environment=invalid_env"
```

Pulisci la variabile d'ambiente e i file `.tfvars` temporanei:
```bash
unset TF_VAR_environment
rm -f terraform.tfvars override.auto.tfvars
```

---

## Passo 5 — Sperimenta con `terraform console`

Avvia la REPL interattiva e prova queste espressioni:
```bash
terraform console
```
Dentro la console digita:
```hcl
local.service_subnets
cidrsubnet("192.168.0.0/16", 8, 10)
lookup(local.service_subnets, "redis", "10.20.99.0/24")
merge({ env = "dev" }, { owner = "platform" })
try(local.service_subnets["inesistente"], "fallback")
exit
```

---

## Passo 6 — Pulizia (`destroy`)

```bash
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
rm -f destroy.tfplan
```
Verifica che la cartella `output/` non contenga più i file gestiti da Terraform.
