# Lab 04 — Architettura Multi-Stack (`terraform_remote_state`), Blocchi `removed` e `check`, Provisioners e Pipeline CI/CD

> **Domini praticati:** Dominio 4 (Outside Core Workflow), Dominio 6 (Core Workflow & CI/CD), Dominio 7 (State Sharing & Partial Backend), Dominio 8 (Advanced HCL: `removed`, `check`, `nullable`, `terraform_data`, Provisioners)
> **Prerequisiti:** Terraform CLI `>= 1.7.0` (per il blocco `removed`; i passi 1, 2, 4, 5 funzionano anche da `1.5.0+`). **100% locale in `/tmp/tf-lab04`** (nessun account cloud richiesto: usa solo `hashicorp/local`, `hashicorp/random` e la risorsa nativa `terraform_data`).

---

## Obiettivi del Laboratorio

1. Costruire un'architettura **multi-stack a 2 livelli** (`01-network-stack` -> `02-app-stack`) in `/tmp/tf-lab04` collegati tramite `data "terraform_remote_state"` e **Partial Backend Configuration** (`-backend-config`).
2. Dimostrare sul campo la differenza tra **errore bloccante (`precondition`)** e **warning non bloccante (`check` block, Terraform 1.5+)**.
3. Eseguire una rimozione dichiarativa dallo state **senza distruggere il file su disco** usando il blocco **`removed`** (Terraform 1.7+) con `lifecycle { destroy = false }`.
4. Sperimentare i **Provisioners (`local-exec`)** in modalità *creation-time*, *destroy-time* (`when = destroy`) e verificare il comportamento di **tainting automatico** su fallimento (`on_failure = fail` vs `continue`).
5. Simulare una **pipeline CI/CD realistica** con `TF_IN_AUTOMATION=1`, `TF_INPUT=0`, `terraform fmt -check -recursive`, `terraform validate -json`, `terraform plan -detailed-exitcode` (verificando exit code `2` e `0`) e `terraform providers lock` multi-piattaforma.

---

## Passo 1 — Setup Multi-Stack in `/tmp/tf-lab04`

Crea l'albero delle directory per i due stack e lo storage simulato dello state condiviso:

```bash
rm -rf /tmp/tf-lab04
mkdir -p /tmp/tf-lab04/{state-store,01-network-stack,02-app-stack}
```

### 1.1 Stack 1 (`01-network-stack`): Backend Parziale e Root-Level Outputs

Crea `/tmp/tf-lab04/01-network-stack/versions.tf` con **Partial Backend Configuration** (il percorso reale dello state verrà passato a `terraform init` con `-backend-config`!):

```bash
cat <<'EOF' > /tmp/tf-lab04/01-network-stack/versions.tf
terraform {
  required_version = ">= 1.5.0"

  # Partial configuration: path passato via -backend-config a init time!
  backend "local" {}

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
EOF
```

Crea `/tmp/tf-lab04/01-network-stack/main.tf`:

```bash
cat <<'EOF' > /tmp/tf-lab04/01-network-stack/main.tf
variable "vpc_cidr" {
  type     = string
  default  = "10.50.0.0/16"
  nullable = false
}

resource "random_id" "vpc_suffix" {
  byte_length = 4
}

locals {
  vpc_id = "vpc-${random_id.vpc_suffix.hex}"
  subnets = {
    app_a = cidrsubnet(var.vpc_cidr, 8, 10)
    app_b = cidrsubnet(var.vpc_cidr, 8, 11)
    db_a  = cidrsubnet(var.vpc_cidr, 8, 20)
  }
}

# Risorsa interna NON esposta come output (verifica che remote_state NON può leggerla)
resource "random_password" "internal_bgp_key" {
  length  = 20
  special = false
}

resource "local_file" "network_topology" {
  filename = "/tmp/tf-lab04/network-topology.json"
  content = jsonencode({
    vpc_id  = local.vpc_id
    cidr    = var.vpc_cidr
    subnets = local.subnets
  })
}

# Solo questi root-level output saranno leggibili da 02-app-stack!
output "vpc_id" {
  description = "ID della VPC simulata"
  value       = local.vpc_id
}

output "subnet_cidrs" {
  description = "Mappa delle subnet generate"
  value       = local.subnets
}
EOF
```

Inizializza e applica lo Stack 1 usando `-backend-config`:

```bash
cd /tmp/tf-lab04/01-network-stack

terraform init -backend-config="path=/tmp/tf-lab04/state-store/network.tfstate"
terraform apply -auto-approve
terraform output
```

Verifica che lo state sia stato scritto in `/tmp/tf-lab04/state-store/network.tfstate`:
```bash
ls -la /tmp/tf-lab04/state-store/network.tfstate
```

---

## Passo 2 — Stack 2 (`02-app-stack`): `terraform_remote_state`, Blocco `check` e Provisioners

Crea `/tmp/tf-lab04/02-app-stack/versions.tf`:

```bash
cat <<'EOF' > /tmp/tf-lab04/02-app-stack/versions.tf
terraform {
  required_version = ">= 1.5.0"

  backend "local" {
    path = "/tmp/tf-lab04/state-store/app.tfstate"
  }

  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5.0"
    }
  }
}
EOF
```

Crea `/tmp/tf-lab04/02-app-stack/main.tf` con:
- `data "terraform_remote_state" "network"` per leggere gli output dello Stack 1;
- una risorsa `local_file.legacy_audit` che poi "dimenticheremo" con il blocco `removed`;
- un `terraform_data` con **provisioner `local-exec`** (creation-time e destroy-time);
- un blocco **`check`** (Terraform 1.5+) che emette un **warning non bloccante** se `var.expected_env != "prod"`.

```bash
cat <<'EOF' > /tmp/tf-lab04/02-app-stack/main.tf
variable "expected_env" {
  type     = string
  default  = "staging"
  nullable = false
}

# Legge in sola lettura gli output root-level dello Stack 1
data "terraform_remote_state" "network" {
  backend = "local"

  config = {
    path = "/tmp/tf-lab04/state-store/network.tfstate"
  }
}

resource "local_file" "app_deployment" {
  filename = "/tmp/tf-lab04/app-deployment.json"
  content = jsonencode({
    environment = var.expected_env
    vpc_id      = data.terraform_remote_state.network.outputs.vpc_id
    app_subnet  = data.terraform_remote_state.network.outputs.subnet_cidrs["app_a"]
  })
}

# File che rimuoveremo dallo state con il blocco `removed` nel Passo 3
resource "local_file" "legacy_audit" {
  filename = "/tmp/tf-lab04/legacy-audit.txt"
  content  = "Audit record creato da Terraform per VPC ${data.terraform_remote_state.network.outputs.vpc_id}\n"
}

# Risorsa built-in `terraform_data` (sostituto moderno di null_resource) con provisioner
resource "terraform_data" "deploy_hook" {
  input = data.terraform_remote_state.network.outputs.vpc_id

  provisioner "local-exec" {
    command = "echo \"[CREATE] Deploy registrato per VPC=${self.output}\" >> /tmp/tf-lab04/provisioner.log"
  }

  provisioner "local-exec" {
    when    = destroy
    command = "echo \"[DESTROY] Deregistrazione VPC=${self.output}\" >> /tmp/tf-lab04/provisioner.log"
  }
}

# Blocco `check` (Terraform 1.5+): emette WARNING ma NON blocca l'apply!
check "production_readiness" {
  assert {
    condition     = var.expected_env == "prod"
    error_message = "Attenzione: lo stack applicativo non è in ambiente 'prod' (attuale: ${var.expected_env})."
  }
}

output "linked_vpc_id" {
  value = data.terraform_remote_state.network.outputs.vpc_id
}
EOF
```

Esegui `init` e `apply` sullo Stack 2:

```bash
cd /tmp/tf-lab04/02-app-stack
terraform init
terraform apply -auto-approve
```

**Osserva due cose fondamentali nell'output:**
1. Il blocco `check "production_readiness"` ha stampato un **`Warning: Check block assertion failed`**, ma **`apply` è comunque andato a buon fine** (a differenza di `precondition`/`postcondition` che fallirebbero con errore bloccante!).
2. Il provisioner `local-exec` ha scritto il log in `/tmp/tf-lab04/provisioner.log`:
   ```bash
   cat /tmp/tf-lab04/provisioner.log
   cat /tmp/tf-lab04/app-deployment.json
   ```

---

## Passo 3 — Rimozione Dichiarativa dallo State con il Blocco `removed` (Terraform 1.7+)

Vogliamo che Terraform **smetta di gestire** `local_file.legacy_audit`, lasciando però intatto il file `/tmp/tf-lab04/legacy-audit.txt` su disco — **senza usare il comando imperativo `terraform state rm`**.

1. Rimuovi il blocco `resource "local_file" "legacy_audit"` da `/tmp/tf-lab04/02-app-stack/main.tf` e sostituiscilo con un blocco `removed`:

```bash
cat <<'EOF' > /tmp/tf-lab04/02-app-stack/removed.tf
removed {
  from = local_file.legacy_audit

  lifecycle {
    destroy = false
  }
}
EOF
```

Rimuovi la risorsa `local_file.legacy_audit` da `main.tf`:
```bash
python3 -c '
p = "/tmp/tf-lab04/02-app-stack/main.tf"
txt = open(p).read()
start = txt.index("# File che rimuoveremo")
end = txt.index("# Risorsa built-in")
open(p, "w").write(txt[:start] + txt[end:])
'
```

2. Esegui `terraform plan` e poi `terraform apply -auto-approve`:
```bash
cd /tmp/tf-lab04/02-app-stack
terraform plan
terraform apply -auto-approve
```

**Verifica il risultato:**
```bash
# 1. La risorsa NON è più nello state
terraform state list

# 2. Il file fisico ESISTE ANCORA su disco!
cat /tmp/tf-lab04/legacy-audit.txt
```

---

## Passo 4 — Simulazione Pipeline CI/CD (Exit Codes, `TF_IN_AUTOMATION`, Multi-Platform Lock)

Esegui una sequenza identica a una vera pipeline GitHub Actions / GitLab CI:

```bash
cd /tmp/tf-lab04/02-app-stack

# Modalità CI/CD ufficiale
export TF_IN_AUTOMATION=1
export TF_INPUT=0

# 1. Controllo stile senza modificare file (exit 0 = ok, exit 3 = da formattare)
terraform fmt -check -recursive
echo "fmt exit code: $?"

# 2. Validazione strutturata JSON
terraform validate -json | grep -E '"valid"|"error_count"'

# 3. Detailed exitcode con NESSUNA modifica attesa (exit code atteso: 0)
terraform plan -detailed-exitcode -out=/tmp/tf-lab04/ci.tfplan
echo "plan (no-op) exit code: $?"

# 4. Detailed exitcode con MODIFICA presente (exit code atteso: 2)
terraform plan -detailed-exitcode -var="expected_env=prod" -out=/tmp/tf-lab04/ci-prod.tfplan
echo "plan (changes) exit code: $?"

# 5. Ispezione JSON del plan binario (come fanno Sentinel, OPA e Infracost!)
terraform show -json /tmp/tf-lab04/ci-prod.tfplan | grep -o '"actions":\[[^]]*\]'

# 6. Applica il plan salvato (nessuna conferma richiesta!)
terraform apply /tmp/tf-lab04/ci-prod.tfplan
rm -f /tmp/tf-lab04/ci.tfplan /tmp/tf-lab04/ci-prod.tfplan

# 7. Blocca hash multi-piattaforma in .terraform.lock.hcl per team macOS + CI Linux
terraform providers lock -platform=linux_amd64 -platform=darwin_arm64
grep -A 5 'hashicorp/local' .terraform.lock.hcl

unset TF_IN_AUTOMATION TF_INPUT
```

> **Osservazione:** Dopo l'apply con `expected_env=prod`, il blocco `check "production_readiness"` ora passa senza warning!

---

## Passo 5 — Verifica Destroy-Time Provisioner e Pulizia Completa

Distruggi prima lo Stack 2 (downstream) e poi lo Stack 1 (upstream):

```bash
cd /tmp/tf-lab04/02-app-stack
terraform destroy -auto-approve

# Verifica che il provisioner `when = destroy` sia stato eseguito!
cat /tmp/tf-lab04/provisioner.log

cd /tmp/tf-lab04/01-network-stack
terraform destroy -auto-approve

# Pulizia finale di /tmp/tf-lab04
rm -rf /tmp/tf-lab04
```

---

## Checklist di Verifica Finale

| # | Verifica | Comandi / Evidenza Attesa | Completato |
| :-: | :--- | :--- | :---: |
| 1 | Partial backend inizializzato senza variabili in `backend "local" {}` | `terraform init -backend-config="path=..."` ha creato `/tmp/tf-lab04/state-store/network.tfstate` | [ ] |
| 2 | `terraform_remote_state` legge solo i root-level outputs | `app-deployment.json` contiene `vpc_id` e `app_subnet` dallo Stack 1 | [ ] |
| 3 | Blocco `check` genera warning non bloccante | `apply` riuscito con `Warning: Check block assertion failed` quando `expected_env="staging"`, pulito con `"prod"` | [ ] |
| 4 | Blocco `removed` con `destroy = false` dimentica la risorsa | `local_file.legacy_audit` assente in `terraform state list`, ma `/tmp/tf-lab04/legacy-audit.txt` presente su disco | [ ] |
| 5 | Exit codes CI/CD verificati | `terraform plan -detailed-exitcode` restituisce `0` (no changes) e `2` (changes present) | [ ] |
| 6 | Multi-platform lock file aggiornato | `.terraform.lock.hcl` contiene gli hash per `linux_amd64` e `darwin_arm64` | [ ] |
| 7 | Provisioner creation-time e destroy-time eseguiti | `/tmp/tf-lab04/provisioner.log` contiene sia `[CREATE]` sia `[DESTROY]` | [ ] |
