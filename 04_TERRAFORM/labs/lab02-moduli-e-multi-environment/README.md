# 🧪 Lab 02 (Tutorial Guidato): Progettare un Modulo Riutilizzabile e Topologia Multi-Ambiente (`dev` vs `prod`)

> **Modulo di riferimento**: [Modulo 05 — Architettura a Moduli Riutilizzabili e Multi-Environment](../../docs/05_Moduli_Riutilizzabili_e_Multi_Environment.md).
> **Modalità**: *Learn by Doing* — Costruirai la vera architettura enterprise usata nelle grandi aziende Cloud: un **Child Module** riutilizzabile (`modules/app-tier/`) istanziato da due ambienti completamente isolati (`environments/dev/` e `environments/prod/`), ciascuno con il **proprio file `terraform.tfstate` indipendente** (Blast Radius zero!).

---

## 🎯 Struttura Enterprise che Costruirai

Crea subito l'albero delle directory dentro `04_TERRAFORM/labs/lab02-moduli-e-multi-environment`:
```bash
mkdir -p modules/app-tier environments/dev environments/prod
```
Ecco come apparirà il tuo progetto completato:
```
lab02-moduli-e-multi-environment/
├── README.md
├── modules/
│   └── app-tier/               # <-- Il Child Module Riutilizzabile (scritto 1 sola volta!)
│       ├── versions.tf
│       ├── variables.tf
│       ├── main.tf
│       └── outputs.tf
└── environments/
    ├── dev/                    # <-- Stato Isolato #1 (1 replica, 64MB RAM, porta 8100)
    │   └── main.tf
    └── prod/                   # <-- Stato Isolato #2 (2 repliche HA, 128MB RAM, porta 8200)
        └── main.tf
```

---

## 🛠️ Passo 1: Costruisci il Child Module (`modules/app-tier/`)

Ricorda la regola d'oro del Modulo 05: **un Child Module NON contiene mai `provider "docker" {}`**, ma solo `required_providers`, `variables`, `resources` e `outputs`!

### Cosa scrivere nei file dentro `modules/app-tier/`:
1. **`modules/app-tier/versions.tf`**: dichiara `required_providers` per `kreuzwerker/docker` (`~> 3.0`).
2. **`modules/app-tier/variables.tf`**: dichiara 4 variabili di input:
   * `env_name` (`string`)
   * `replicas` (`number`)
   * `base_port` (`number`)
   * `memory_mb` (`number`)
3. **`modules/app-tier/main.tf`**:
   * Crea una rete dedicata `docker_network.tier_net` chiamata `"${var.env_name}-tier-net"`.
   * Crea `var.replicas` container Nginx (`docker_container.nodes`) collegati a quella rete, esponendo la porta `var.base_port + count.index` su `127.0.0.1` e impostando `read_only = true` + `tmpfs = { "/var/cache/nginx" = "", "/var/run" = "", "/tmp" = "" }`!
4. **`modules/app-tier/outputs.tf`**:
   * Espone `network_name` e la lista `endpoints` dei container creati.

<details>
<summary>💡 <b>Clicca qui per verificare i file del tuo Child Module <code>modules/app-tier/</code></b></summary>

```hcl
# modules/app-tier/versions.tf
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# modules/app-tier/variables.tf
variable "env_name"  { type = string }
variable "replicas"  { type = number }
variable "base_port" { type = number }
variable "memory_mb" { type = number }

# modules/app-tier/main.tf
resource "docker_network" "tier_net" {
  name   = "${var.env_name}-tier-net"
  driver = "bridge"
}

resource "docker_container" "nodes" {
  count     = var.replicas
  name      = "${var.env_name}-api-node-${count.index + 1}"
  image     = "nginx:1.27-alpine"
  memory    = var.memory_mb
  read_only = true

  tmpfs = {
    "/var/cache/nginx" = "size=16m"
    "/var/run"         = "size=8m"
    "/tmp"             = "size=8m"
  }

  ports {
    internal = 80
    external = var.base_port + count.index
    ip       = "127.0.0.1"
  }

  networks_advanced {
    name = docker_network.tier_net.name
  }
}

# modules/app-tier/outputs.tf
output "network_name" {
  value = docker_network.tier_net.name
}

output "endpoints" {
  value = [for i in range(var.replicas) : "http://127.0.0.1:${var.base_port + i}"]
}
```
</details>

---

## 🛠️ Passo 2: Istanzia il Modulo in `environments/dev/main.tf` e `environments/prod/main.tf`

Ora guarda quanto diventano semplici, leggibili e sicuri i file dei singoli ambienti!

1. **In `environments/dev/main.tf`**:
   Dichiara il provider `docker`, poi richiama il modulo con `source = "../../modules/app-tier"` passando:
   * `env_name = "dev"`, `replicas = 1`, `base_port = 8100`, `memory_mb = 64`.
   * Aggiungi un `output "dev_endpoints" { value = module.api_stack.endpoints }`.
2. **In `environments/prod/main.tf`**:
   Richiama lo **stesso identico modulo** `source = "../../modules/app-tier"`, ma con i parametri di Produzione (Alta Affidabilità!):
   * `env_name = "prod"`, `replicas = 2`, `base_port = 8200`, `memory_mb = 128`.
   * Aggiungi un `output "prod_endpoints" { value = module.api_stack.endpoints }`.

<details>
<summary>💡 <b>Verifica <code>environments/dev/main.tf</code> e <code>environments/prod/main.tf</code></b></summary>

```hcl
# environments/dev/main.tf
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}
provider "docker" {}

module "api_stack" {
  source    = "../../modules/app-tier"
  env_name  = "dev"
  replicas  = 1
  base_port = 8100
  memory_mb = 64
}

output "dev_endpoints" {
  value = module.api_stack.endpoints
}
```

```hcl
# environments/prod/main.tf
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}
provider "docker" {}

module "api_stack" {
  source    = "../../modules/app-tier"
  env_name  = "prod"
  replicas  = 2
  base_port = 8200
  memory_mb = 128
}

output "prod_endpoints" {
  value = module.api_stack.endpoints
}
```
</details>

---

## 🛠️ Passo 3: Verifica l'Isolamento del Blast Radius tra `dev` e `prod`!

```bash
# 1. Entra in DEV e fai il deploy dell'ambiente di sviluppo:
cd environments/dev
terraform init && terraform apply -auto-approve

# 2. Entra in PROD e fai il deploy dell'ambiente di produzione in Alta Affidabilità:
cd ../prod
terraform init && terraform apply -auto-approve

# 3. Guarda tutti i container e le due reti isolate create:
docker ps --format "table {{.Names}}\t{{.Ports}}"

# 4. LA PROVA DEL BLAST RADIUS ZERO:
#    Torna in DEV e distruggi completamente l'intero ambiente di sviluppo!
cd ../dev
terraform destroy -auto-approve

# 5. Controlla i container di PROD: sono al 100% VIVI e INTATTI perché hanno un tfstate separato!
docker ps --filter "name=prod-"
```

## 🧹 Pulizia Finale
```bash
cd ../prod && terraform destroy -auto-approve
```
