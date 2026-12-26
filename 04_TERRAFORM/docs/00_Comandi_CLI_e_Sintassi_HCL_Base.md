# Modulo 00: Guida Completa ai Comandi CLI di Terraform e alla Sintassi HCL Base

> **Obiettivo del Modulo**: Capire perché l'**Infrastructure as Code (IaC)** ha sostituito la configurazione manuale dei server (*ClickOps*), padroneggiare il ciclo di vita fondamentale in 5 passi di Terraform (**`Write` → `init` → `plan` → `apply` → `destroy`**) e imparare a leggere e scrivere tutti gli 8 blocchi fondamentali del linguaggio **HCL (HashiCorp Configuration Language)**.

---

## 1. Perché Esiste Terraform? Il Disastro del "ClickOps" vs Infrastructure as Code

Immagina di dover creare un'architettura su AWS, Google Cloud o sul tuo data center: 1 rete VPC, 4 subnet, 3 regole firewall, 1 database PostgreSQL, 1 bucket S3 e 1 cluster Kubernetes.

* **Approccio Manuale (*ClickOps*)**: Entri nella console web col browser e clicchi 50 bottoni.
  * *Problemi*: Nessuno sa esattamente cosa hai cliccato (zero Audit Trail / Code Review); se devi ricreare un ambiente di `Staging` identico a `Production`, sbagli sicuramente qualche spunta; se cancelli per errore una risorsa, ci vogliono ore per ricostruirla.
* **Approccio Dichiarativo con Terraform (*Infrastructure as Code*)**:
  Scrivi in file `.tf` (versionati su Git e revisionati con Pull Request) **lo Stato Finale Desiderato** della tua infrastruttura. Terraform calcola automaticamente **la differenza (il `plan`)** tra ciò che esiste già e ciò che hai scritto nel codice, e chiama le API per creare, modificare o eliminare solo ciò che serve!

```mermaid
flowchart LR
    Code["1. WRITE\nFile .tf in HCL\n(Stato Desiderato su Git)"] --> Init["2. terraform init\nScarica i plugin Provider\n& inizializza il Backend State"]
    Init --> Plan["3. terraform plan\nConfronta Codice vs State vs Reale\nMostra preview: +Create ~Update -Destroy"]
    Plan == "Revisione Umana / PR" ==> Apply["4. terraform apply\nChiama le API Cloud/Docker in parallelo\ne aggiorna terraform.tfstate"]
    Apply -. "Fine ciclo di vita" .-> Destroy["5. terraform destroy\nSmantella tutte le risorse\nin ordine inverso sicuro!"]
```

---

## 2. Gli 8 Blocchi Fondamentali del Linguaggio HCL

Ogni progetto Terraform è composto da uno o più file con estensione **`.tf`** nella stessa cartella (Terraform legge e unisce automaticamente tutti i file `.tf` presenti nella directory corrente).
Per convenzione industriale, i file si dividono in:
* `versions.tf` (o `providers.tf`)
* `variables.tf`
* `main.tf`
* `outputs.tf`

Vediamo tutti gli **8 blocchi fondamentali di HCL** in un unico esempio commentato:

```hcl
# ------------------------------------------------------------------------------
# 1. Blocco TERRAFORM: Versione richiesta e quali Provider (Plugin) scaricare
# ------------------------------------------------------------------------------
terraform {
  required_version = ">= 1.5.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# ------------------------------------------------------------------------------
# 2. Blocco PROVIDER: Configura la connessione all'API bersaglio (Cloud / Docker)
# ------------------------------------------------------------------------------
provider "docker" {
  host = "unix:///var/run/docker.sock"
}

# ------------------------------------------------------------------------------
# 3. Blocco VARIABLE: Parametri di input del progetto (come gli argomenti di funzione)
# ------------------------------------------------------------------------------
variable "external_port" {
  description = "Porta esposta sull'host per il gateway Nginx"
  type        = number
  default     = 8085
}

# ------------------------------------------------------------------------------
# 4. Blocco LOCALS: Costanti ed espressioni calcolate internamente (DRY)
# ------------------------------------------------------------------------------
locals {
  project_prefix = "ecommerce-prod"
  common_labels = {
    managed_by = "terraform"
    project    = local.project_prefix
  }
}

# ------------------------------------------------------------------------------
# 5. Blocco DATA (Data Source): LEGGE una risorsa che esiste già (Sola Lettura!)
# ------------------------------------------------------------------------------
data "docker_registry_image" "nginx_meta" {
  name = "nginx:1.27-alpine"
}

# ------------------------------------------------------------------------------
# 6. Blocco RESOURCE: CREA e GESTISCE un oggetto infrastrutturale reale!
#    Sintassi: resource "<TIPO_RISORSA>" "<NOME_LOCALE_HCL>" { ... }
# ------------------------------------------------------------------------------
resource "docker_network" "app_net" {
  name   = "${local.project_prefix}-network"
  driver = "bridge"
}

resource "docker_container" "gateway" {
  name  = "${local.project_prefix}-gateway"
  image = "nginx:1.27-alpine"

  # Riferimento a una VARIABLE: var.<nome>
  ports {
    internal = 80
    external = var.external_port
  }

  # Riferimento a un'altra RESOURCE: <tipo>.<nome_locale>.<attributo>
  # (Questo crea automaticamente una freccia di dipendenza nel grafo DAG!)
  networks_advanced {
    name = docker_network.app_net.name
  }
}

# ------------------------------------------------------------------------------
# 7. Blocco MODULE: Richiama un pacchetto riutilizzabile di risorse Terraform
# ------------------------------------------------------------------------------
# module "cache_cluster" {
#   source = "./modules/redis"
#   network_name = docker_network.app_net.name
# }

# ------------------------------------------------------------------------------
# 8. Blocco OUTPUT: Stampa valori utili a fine apply (es. IP pubblici, URL)
# ------------------------------------------------------------------------------
output "gateway_url" {
  description = "URL per contattare il gateway"
  value       = "http://127.0.0.1:${var.external_port}"
}
```

### Differenza Chiave: `resource` vs `data`
* **`resource "tipo" "nome"`**: Dice a Terraform di **creare, modificare ed eliminare** quell'oggetto. Terraform ne diventa il proprietario nel file di stato.
* **`data "tipo" "nome"` (*Data Source*)**: È **100% in Sola Lettura (`Read-Only`)**! Dice a Terraform: *"Questa cosa esiste già (è stata creata da un altro team o è un'immagine ufficiale); interrogala via API solo per leggerne l'ID o l'IP così posso usarla nel mio codice!"* (Si referenzia con `data.<tipo>.<nome>.<attributo>`).

---

## 3. Tutti i Comandi della CLI `terraform` Spiegati

### 3.1 Preparazione, Formattazione e Validazione
| Comando | Cosa fa e perché usarlo sempre |
| :--- | :--- |
| **`terraform init`** | **Il primo comando obbligatorio** in ogni nuovo progetto: legge il blocco `required_providers`, scarica i binari dei plugin nella cartella `.terraform/`, crea il file `.terraform.lock.hcl` e inizializza il backend dello stato. |
| **`terraform fmt -recursive`** | Formatta automaticamente tutti i tuoi file `.tf` secondo lo stile canonico ufficiale (allinea tutti i segni `=` e l'indentazione!). |
| **`terraform validate`** | Controlla offline (senza chiamare alcuna API esterna) che la sintassi HCL, i tipi delle variabili e i riferimenti tra risorse siano tutti corretti. |

### 3.2 Pianificazione ed Esecuzione (`plan`, `apply`, `destroy`)
| Comando | Cosa fa |
| :--- | :--- |
| **`terraform plan`** | **Non modifica nulla!** Chiama le API in sola lettura per fare il refresh dello stato reale, lo confronta col tuo codice `.tf` e ti mostra l'anteprima esatta:<br>• **`+` Verde (`create`)**: risorsa che verrà creata.<br>• **`~` Giallo (`update in-place`)**: risorsa che verrà modificata senza spegnerla.<br>• **`-/+` Rosso/Verde (`replace`)**: **Attenzione!** La modifica richiede di **distruggere e ricreare** la risorsa! |
| **`terraform plan -out=tfplan`** | Salva il piano calcolato in un file binario immutabile `tfplan`. **È lo standard in produzione/CI-CD** perché garantisce che il successivo `terraform apply tfplan` eseguirà *esattamente* ciò che hai approvato nel plan! |
| **`terraform apply`** | Calcola il plan, ti chiede conferma (`yes`) ed esegue le chiamate API per allineare l'infrastruttura reale al codice, aggiornando `terraform.tfstate`. |
| **`terraform apply -replace="<risorsa>"`** | Forza la distruzione e ricreazione di una singola risorsa specifica che si è corrotta (sostituisce il vecchio comando deprecato `terraform taint`). |
| **`terraform destroy`** | Calcola il grafo inverso delle dipendenze ed elimina ordinatamente tutte le risorse gestite da questo progetto. |

### 3.3 Ispezione dello Stato e Debugging (`output`, `state`, `console`, `graph`)
| Comando | Cosa fa |
| :--- | :--- |
| **`terraform output`** | Ristampa tutti gli `output` del progetto (usa `terraform output -raw <nome>` negli script Bash per ottenere il valore puro senza virgolette). |
| **`terraform show`** | Mostra in formato leggibile l'intero stato attuale (`terraform.tfstate`) o il contenuto di un file `tfplan`. |
| **`terraform state list`** | Elenca tutti gli indirizzi delle risorse attualmente registrate nel file di stato (es. `docker_network.app_net`). |
| **`terraform state show <indirizzo>`** | Mostra tutti gli attributi reali (ID, IP, MAC, ARN) di una singola risorsa salvata nello stato. |
| **`terraform console`** | Apre una shell interattiva (REPL) dove puoi testare al volo espressioni, variabili e funzioni Terraform (es. `cidrsubnet("10.0.0.0/16", 8, 1)`). |

> 👉 **Prossimo Passo Pratico**: Vai nel **[Lab 00 (`labs/lab00-workflow-base-e-hcl/README.md`)](./labs/lab00-workflow-base-e-hcl/README.md)** per provare con mano `init`, `fmt`, `validate`, `plan`, `apply` e vedere come Terraform ripara automaticamente una modifica manuale non autorizzata (*Drift Detection*)!
