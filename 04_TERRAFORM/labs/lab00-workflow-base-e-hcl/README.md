# 🧪 Lab 00 (Tutorial Guidato): Workflow Base `init / plan / apply`, Sintassi HCL e Drift Auto-Healing

> **Moduli di riferimento**: [Modulo 00 (CLI & HCL Base)](../../docs/00_Comandi_CLI_e_Sintassi_HCL_Base.md) e [Modulo 03 (State & Drift Detection)](../../docs/03_State_Engineering_Locking_e_Drift.md).
> **Modalità**: *Learn by Doing* (100% Eseguibile in Locale, zero account Cloud richiesti!).

---

## 🎯 Obiettivo Architetturale

In questo primo laboratorio imparerai il ciclo di vita fondamentale di Terraform (`init` → `fmt` → `validate` → `plan` → `apply` → `destroy`) creando un generatore di configurazione infrastrutturale con i provider ufficiali **`local`** e **`random`**, e vedrai con i tuoi occhi come Terraform **rileva e ripara automaticamente una manomissione manuale (*Configuration Drift*)** grazie al file `terraform.tfstate`!

---

## 🛠️ Passo 1: Verifica o Installa il Binario `terraform` (o `tofu`)

Verifica nel terminale se hai `terraform` (o `tofu`, il fork open-source OpenTofu 100% compatibile):
```bash
which terraform tofu 2>&1 || true
```
*(Suggerimento: se non hai ancora il binario `terraform` sul tuo PC, puoi eseguirlo istantaneamente anche tramite il container ufficiale Docker con `alias terraform='docker run --rm -it -v "$PWD:/workspace" -w /workspace -v /var/run/docker.sock:/var/run/docker.sock hashicorp/terraform:1.9'`!).*

---

## 🛠️ Passo 2: Scrivi il tuo Primo File HCL (`main.tf`)

Nella cartella corrente (`04_TERRAFORM/labs/lab00-workflow-base-e-hcl`), crea un file chiamato **`main.tf`** con questi 5 blocchi:

1. **Blocco `terraform`**: dichiara i provider `local` (`hashicorp/local`, versione `~> 2.5`) e `random` (`hashicorp/random`, versione `~> 3.6`).
2. **Blocco `variable "cluster_name"`**: tipo `string`, con `default = "alpha-prod-cluster"`.
3. **Blocco `resource "random_id" "cluster_suffix"`**: genera un suffisso esadecimale unico da `byte_length = 4`.
4. **Blocco `resource "local_file" "cluster_manifest"`**:
   * Crea un file chiamato `"${path.module}/generated_cluster.json"`.
   * Nel `content`, usa `jsonencode({...})` per salvare `"cluster_id" = "${var.cluster_name}-${random_id.cluster_suffix.hex}"`, `"managed_by" = "terraform"` e `"zero_trust" = true`.
   * *(Nota da System Designer: poiché `local_file` usa un attributo di `random_id`, Terraform traccerà automaticamente una freccia di dipendenza nel grafo DAG: `random_id` verrà creato PRIMA di `local_file`!)*
5. **Blocco `output "generated_cluster_id"`**: stampa il valore dell'ID generato.

<details>
<summary>💡 <b>Clicca qui per verificare il tuo <code>main.tf</code> dopo averlo scritto</b></summary>

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}

variable "cluster_name" {
  description = "Nome base del cluster"
  type        = string
  default     = "alpha-prod-cluster"
}

resource "random_id" "cluster_suffix" {
  byte_length = 4
}

resource "local_file" "cluster_manifest" {
  filename        = "${path.module}/generated_cluster.json"
  file_permission = "0640"
  content = jsonencode({
    cluster_id = "${var.cluster_name}-${random_id.cluster_suffix.hex}"
    managed_by = "terraform"
    zero_trust = true
  })
}

output "generated_cluster_id" {
  value = "${var.cluster_name}-${random_id.cluster_suffix.hex}"
}
```
</details>

---

## 🛠️ Passo 3: Esegui il Ciclo `init` → `fmt` → `validate` → `plan` → `apply`

Esegui questi comandi uno dopo l'altro osservando cosa crea Terraform:

```bash
# 1. Scarica i plugin Provider e crea .terraform.lock.hcl
terraform init

# 2. Formatta il codice e valida la sintassi HCL
terraform fmt
terraform validate

# 3. Calcola e salva il piano di esecuzione (noterai: "Plan: 2 to add, 0 to change, 0 to destroy")
terraform plan -out=tfplan

# 4. Applica il piano firmato!
terraform apply tfplan
rm -f tfplan

# 5. Verifica il file creato e lo stato interno di Terraform!
cat generated_cluster.json && echo ""
terraform state list
terraform output
```

---

## 🛠️ Passo 4: Simula un "Configuration Drift" (Manomissione Manuale) e Osserva l'Auto-Healing!

Cosa succede se un amministratore indisciplinato cancella o modifica manualmente `generated_cluster.json` fuori da Terraform?

```bash
# 1. Sabotiamo manualmente l'infrastruttura cancellando il file!
rm -f generated_cluster.json

# 2. Chiediamo a Terraform di controllare lo stato reale con "terraform plan":
terraform plan
```
**Guarda l'output di `terraform plan`!**
Terraform ha confrontato `terraform.tfstate` con il mondo reale, si è accorto che `local_file.cluster_manifest` è sparito (**Drift rilevato!**), ma `random_id.cluster_suffix` esiste ancora nello stato! Quindi propone di **ricreare solo il file mancante conservando lo stesso identico `cluster_id` esadecimale**:
```bash
# 3. Ripara il Drift con apply:
terraform apply -auto-approve
cat generated_cluster.json && echo ""
```

## 🧹 Passo 5: Smantellamento Pulito (`terraform destroy`)
```bash
terraform destroy -auto-approve
```
