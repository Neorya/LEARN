# 🧪 Lab 01 (Tutorial Guidato): Provisionare Infrastruttura Docker Reale con Terraform (`for_each`, Validation e State)

> **Moduli di riferimento**: [Modulo 01 (DAG & Providers)](../../docs/01_Architettura_Core_DAG_e_Providers.md), [Modulo 02 (Variables & Validation)](../../docs/02_Variables_Outputs_Locals_e_Functions.md) e [Modulo 04 (`for_each` vs `count`)](../../docs/04_Meta_Arguments_ForEach_e_Lifecycle.md).
> **Modalità**: *Learn by Doing* — Userai Terraform e il provider **`kreuzwerker/docker`** per creare e governare sul tuo Docker Engine locale una rete bridge isolata e un cluster di container generati dinamicamente con **`for_each`**!

---

## 🎯 Topologia Architetturale da Provisionare con Terraform

```mermaid
flowchart TB
    TF["Terraform Core + Provider kreuzwerker/docker"]
    
    subgraph Docker_Engine["Infrastruttura Reale Creata nel tuo Docker Engine"]
        Net["docker_network.zero_trust_net\n(driver: bridge)"]
        Img["docker_image.nginx\n(nginx:1.27-alpine)"]
        
        subgraph ForEach_Pool["docker_container.microservices (for_each = var.services)"]
            C1["docker_container.microservices['auth']\nPorta Host: 8091 -> 80 | RAM: 64MB"]
            C2["docker_container.microservices['orders']\nPorta Host: 8092 -> 80 | RAM: 128MB"]
            C3["docker_container.microservices['payments']\nPorta Host: 8093 -> 80 | RAM: 128MB"]
        end

        Net & Img --> C1 & C2 & C3
    end

    TF == "gRPC -> Docker Socket API" ==> Docker_Engine
```

---

## 🛠️ Passo 1: Scrivi `variables.tf` con Mappa Tipizzata e Blocco `validation`

Nella cartella corrente (`04_TERRAFORM/labs/lab01-terraform-docker-provider-state`), crea il file **`variables.tf`**:
1. Definisci `variable "environment"` (`type = string`, `default = "dev"`) con un blocco **`validation`** che accetta solo `"dev"`, `"staging"` o `"prod"`.
2. Definisci `variable "services"` con tipo **`map(object({ external_port = number, memory_mb = number }))`** e un `default` con 3 microservizi:
   * `auth = { external_port = 8091, memory_mb = 64 }`
   * `orders = { external_port = 8092, memory_mb = 128 }`
   * `payments = { external_port = 8093, memory_mb = 128 }`

---

## 🛠️ Passo 2: Scrivi `main.tf` con Provider Docker e `for_each`

Crea il file **`main.tf`** nella stessa cartella:
1. Dichiara il provider `docker` (`source = "kreuzwerker/docker"`, `version = "~> 3.0"`).
2. Crea `resource "docker_network" "zero_trust_net"` con `name = "tf-${var.environment}-net"`.
3. Crea `resource "docker_image" "nginx"` con `name = "nginx:1.27-alpine"` e `keep_locally = true`.
4. Crea `resource "docker_container" "microservices"` usando **`for_each = var.services`**:
   * `name = "tf-${var.environment}-${each.key}"`
   * `image = docker_image.nginx.image_id`
   * `memory = each.value.memory_mb`
   * `ports { internal = 80, external = each.value.external_port, ip = "127.0.0.1" }`
   * `networks_advanced { name = docker_network.zero_trust_net.name }`
5. Aggiungi un **`output "service_urls"`** che usa un'espressione `for` per stampare la mappa `{ for k, v in var.services : k => "http://127.0.0.1:${v.external_port}" }`.

<details>
<summary>💡 <b>Clicca qui per verificare <code>variables.tf</code> e <code>main.tf</code> dopo averli scritti</b></summary>

```hcl
# variables.tf
variable "environment" {
  type    = string
  default = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "L'ambiente deve essere 'dev', 'staging' o 'prod'."
  }
}

variable "services" {
  type = map(object({
    external_port = number
    memory_mb     = number
  }))
  default = {
    auth     = { external_port = 8091, memory_mb = 64 }
    orders   = { external_port = 8092, memory_mb = 128 }
    payments = { external_port = 8093, memory_mb = 128 }
  }
}
```

```hcl
# main.tf
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "zero_trust_net" {
  name   = "tf-${var.environment}-net"
  driver = "bridge"
}

resource "docker_image" "nginx" {
  name         = "nginx:1.27-alpine"
  keep_locally = true
}

resource "docker_container" "microservices" {
  for_each = var.services

  name   = "tf-${var.environment}-${each.key}"
  image  = docker_image.nginx.image_id
  memory = each.value.memory_mb

  ports {
    internal = 80
    external = each.value.external_port
    ip       = "127.0.0.1"
  }

  networks_advanced {
    name = docker_network.zero_trust_net.name
  }
}

output "service_urls" {
  value = {
    for k, v in var.services : k => "http://127.0.0.1:${v.external_port}"
  }
}
```
</details>

---

## 🛠️ Passo 3: Provisiona l'Infrastruttura e Testa la Superiorità di `for_each`!

```bash
# 1. Inizializza e verifica che la regola validation blocchi un ambiente invalido!
terraform init
terraform plan -var="environment=ambiente_inventato" || echo "✅ Bloccato dal blocco validation!"

# 2. Ora provisiona l'intero cluster Docker con apply!
terraform apply -auto-approve

# 3. Verifica con "docker ps" e "terraform state list" come sono indicizzate le risorse!
docker ps --filter "name=tf-dev-"
terraform state list
```
Guarda l'output di `terraform state list`:
* `docker_container.microservices["auth"]`
* `docker_container.microservices["orders"]`
* `docker_container.microservices["payments"]`

### La Prova del 9 di `for_each`: Rimuovi `"auth"` e verifica che `"orders"` e `"payments"` non vengano toccati!
1. Commenta o rimuovi la riga `auth = { ... }` in `variables.tf`.
2. Esegui `terraform plan`:
   Noterai **`Plan: 0 to add, 0 to change, 1 to destroy`** (viene distrutto **solo** `microservices["auth"]`, mentre `orders` e `payments` non subiscono nemmeno 1 millisecondo di interruzione!).

## 🧹 Pulizia
```bash
terraform destroy -auto-approve
```
