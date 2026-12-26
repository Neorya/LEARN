# Lab 02 — Moduli Riutilizzabili, `count` vs `for_each`, Blocchi `dynamic` e `lifecycle`

> **Domini praticati:** Dominio 5 (Interact with Terraform modules), Dominio 8 (Meta-arguments, `lifecycle`, `dynamic`, expressions)
> **Prerequisiti:** Terraform CLI `>= 1.5.0`. **100% locale** (usa `hashicorp/local`, `hashicorp/random` e la risorsa nativa `terraform_data`).

---

## Obiettivi del Laboratorio
1. Costruire un **Child Module** riutilizzabile seguendo la *Standard Module Structure* (`main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`).
2. Sperimentare dal vivo il **problema dello shift di `count`** e verificare come **`for_each`** lo risolva completamente.
3. Scrivere un blocco `lifecycle` con `create_before_destroy`, `prevent_destroy`, `ignore_changes`, `replace_triggered_by` e `precondition`.
4. Comprendere la sintassi e l'uso di un blocco `dynamic` su blocchi annidati ripetibili (con provider `hashicorp/tls` o simulazione strutturata locale).

---

## Passo 1 — Crea la Struttura del Progetto e del Child Module

```bash
mkdir -p ~/tf-lab02/modules/service_manifest && cd ~/tf-lab02
```

### 1.1 Child Module: `modules/service_manifest/versions.tf`
```hcl
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    local = {
      source  = "hashicorp/local"
      version = ">= 2.4.0"
    }
    random = {
      source  = "hashicorp/random"
      version = ">= 3.5.0"
    }
  }
}
```

### 1.2 Child Module: `modules/service_manifest/variables.tf`
```hcl
variable "service_name" {
  description = "Nome univoco del microservizio"
  type        = string
}

variable "port" {
  description = "Porta TCP di ascolto del servizio"
  type        = number

  validation {
    condition     = var.port >= 1024 && var.port <= 65535
    error_message = "La porta deve essere compresa tra 1024 e 65535."
  }
}

variable "replicas" {
  description = "Numero di repliche desiderate"
  type        = number
  default     = 2
}

variable "output_dir" {
  description = "Directory in cui scrivere i manifest"
  type        = string
}
```

### 1.3 Child Module: `modules/service_manifest/main.tf`
```hcl
resource "random_uuid" "service_uid" {}

resource "local_file" "manifest" {
  filename = "${var.output_dir}/${var.service_name}.json"
  content = jsonencode({
    uid      = random_uuid.service_uid.result
    service  = var.service_name
    port     = var.port
    replicas = var.replicas
  })

  lifecycle {
    create_before_destroy = true

    precondition {
      condition     = var.replicas >= 1
      error_message = "Ogni servizio deve avere almeno 1 replica."
    }
  }
}
```

### 1.4 Child Module: `modules/service_manifest/outputs.tf`
```hcl
output "manifest_path" {
  description = "Percorso completo del file manifest generato"
  value       = local_file.manifest.filename
}

output "service_uid" {
  description = "UUID generato per il servizio"
  value       = random_uuid.service_uid.result
}
```

---

## Passo 2 — Crea il Root Module per Confrontare `count` vs `for_each`

### 2.1 Root Module: `main.tf`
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

# --- ESPERIMENTO A: Lista con `count` (mostrerà il problema dello shift!) ---
variable "count_users" {
  type    = list(string)
  default = ["alice", "bob", "charlie"]
}

resource "local_file" "user_by_count" {
  count    = length(var.count_users)
  filename = "${path.module}/generated/count_${var.count_users[count.index]}.txt"
  content  = "User=${var.count_users[count.index]} Index=${count.index}"
}

# --- ESPERIMENTO B: Mappa con `for_each` su un Child Module (Best Practice!) ---
variable "microservices" {
  type = map(object({
    port     = number
    replicas = number
  }))
  default = {
    auth    = { port = 8081, replicas = 2 }
    billing = { port = 8082, replicas = 3 }
    catalog = { port = 8083, replicas = 2 }
  }
}

module "services" {
  source   = "./modules/service_manifest"
  for_each = var.microservices

  service_name = each.key
  port         = each.value.port
  replicas     = each.value.replicas
  output_dir   = "${path.module}/generated/services"
}

# --- ESPERIMENTO C: `lifecycle` con `replace_triggered_by` e `prevent_destroy` ---
resource "terraform_data" "config_version" {
  input = "v1"
}

resource "local_file" "critical_config" {
  filename = "${path.module}/generated/critical.conf"
  content  = "ConfigVersion=${terraform_data.config_version.output}"

  lifecycle {
    # Se cambia config_version, forza la ricreazione di critical_config
    replace_triggered_by = [terraform_data.config_version]

    # Scommenta la riga sotto al Passo 4 per testare il blocco contro destroy!
    # prevent_destroy = true
  }
}

output "service_manifests" {
  description = "Mappa servizio -> percorso manifest generato dal child module"
  value       = { for k, m in module.services : k => m.manifest_path }
}
```

---

## Passo 3 — Applica e Osserva la Differenza tra `count` e `for_each`

```bash
terraform init
terraform apply -auto-approve

# Osserva gli indirizzi nello state: indici numerici [0],[1],[2] vs chiavi ["auth"], ["billing"]!
terraform state list
```

### Ora rimuovi il PRIMO elemento in entrambi!
1. Rimuovi `"alice"` da `count_users` (`["bob", "charlie"]`) e rimuovi `auth` da `microservices` passando `-var` al `plan`:
```bash
terraform plan \
  -var='count_users=["bob","charlie"]' \
  -var='microservices={"billing"={"port"=8082,"replicas"=3},"catalog"={"port"=8083,"replicas"=2}}'
```

**Analizza attentamente l'output del `plan`:**
- Con **`count`**:
  - `local_file.user_by_count[0]` viene **ricreato** (era `alice`, ora diventa `bob`)!
  - `local_file.user_by_count[1]` viene **ricreato** (era `bob`, ora diventa `charlie`)!
  - `local_file.user_by_count[2]` viene **distrutto**!
  -> **3 operazioni distruttive** per rimuovere 1 solo utente!
- Con **`for_each`**:
  - Solo `module.services["auth"]` viene distrutto!
  - `module.services["billing"]` e `module.services["catalog"]` **NON vengono nemmeno toccati!**

---

## Passo 4 — Testa `lifecycle { prevent_destroy = true }` e `replace_triggered_by`

1. In `main.tf`, scommenta `# prevent_destroy = true` dentro `local_file.critical_config`.
2. Prova a eseguire `terraform destroy`:
   ```bash
   terraform destroy
   ```
   Osserva l'errore: `Error: Instance cannot be destroyed: Resource local_file.critical_config has lifecycle.prevent_destroy set...`
3. Ora cambia `input = "v2"` in `terraform_data.config_version` (dopo aver ricommentato `prevent_destroy = true`) ed esegui `terraform plan`: noterai che `local_file.critical_config` viene marcato `-/+ must be replaced` grazie a `replace_triggered_by`!

---

## Passo 5 — Esempio di Blocco `dynamic` (Ripasso Sintassi Esame)

Anche se `local_file` non ha blocchi annidati ripetibili, memorizza questo pattern standard (es. usato nei provider `aws`, `azurerm`, `google`, `docker`):
```hcl
dynamic "ingress" {
  for_each = var.allowed_ports
  iterator = rule

  content {
    from_port   = rule.value.from
    to_port     = rule.value.to
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]
  }
}
```
Ricorda i 3 elementi chiave: `dynamic "<BLOCK_LABEL>"`, `for_each` (obbligatorio), `iterator` (opzionale, default = `<BLOCK_LABEL>`), e `content { ... }` (obbligatorio).

---

## Passo 6 — Pulizia

Ricorda di ricommentare `prevent_destroy = true` se era ancora attivo, poi esegui:
```bash
terraform destroy -auto-approve
```
