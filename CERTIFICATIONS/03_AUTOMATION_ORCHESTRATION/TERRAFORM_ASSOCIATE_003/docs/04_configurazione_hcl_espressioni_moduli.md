# Capitolo 04 — Configurazione HCL, Espressioni Avanzate, Meta-Arguments e Moduli

> **Domini Ufficiali Coperti:**
> - **Dominio 5:** Interact with Terraform modules
> - **Dominio 8:** Read, generate, and modify configuration

---

## 1. Blocchi Fondamentali HCL: `resource`, `data`, `variable`, `locals`, `output`

### 1.1 `resource` vs `data`
- **`resource "<TYPE>" "<LOCAL_NAME>"`**: Dichiara un oggetto infrastrutturale **gestito da Terraform** (CRUD completo: creazione, lettura, aggiornamento, distruzione). L'indirizzo è `<TYPE>.<LOCAL_NAME>` (es. `aws_vpc.main`).
- **`data "<TYPE>" "<LOCAL_NAME>"`**: Esegue una **query in sola lettura** verso il provider per recuperare informazioni su risorse già esistenti (es. ultima AMI Ubuntu, Availability Zones della regione, VPC creata da un altro team). L'indirizzo inizia sempre con **`data.`** (es. `data.aws_ami.ubuntu.id`).

```hcl
# Data source: legge l'ultima AMI Ubuntu 22.04 senza crearla
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
}

# Resource: crea una nuova istanza EC2 referenziando il data source
resource "aws_instance" "app" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = var.instance_type
}
```

### 1.2 Input Variables (`variable`) e Sistema dei Tipi

#### Tipi Primitivi
- `string` (es. `"eu-west-1"`)
- `number` (es. `42`, `3.14`)
- `bool` (es. `true`, `false`)

#### Tipi Complessi (Collection Types vs Structural Types)
- **Collection Types** (tutti gli elementi hanno lo **stesso tipo**):
  - `list(<TYPE>)`: sequenza ordinata con indice numerico, ammette duplicati (`["a", "b", "a"]`).
  - `set(<TYPE>)`: collezione **non ordinata** di elementi **univoci**, senza indice numerico (`toset(["a", "b"])`).
  - `map(<TYPE>)`: coppia chiave-valore dove le chiavi sono stringhe e tutti i valori hanno lo stesso tipo (`{ dev = "t3.micro", prod = "t3.large" }`).
- **Structural Types** (gli elementi possono avere **tipi diversi**):
  - `object({ key1 = type1, key2 = optional(type2, default) })`: schema fisso con attributi tipizzati diversi.
  - `tuple([string, number, bool])`: sequenza ordinata di lunghezza fissa con tipi diversi per posizione.
- `any`: disabilita il vincolo di tipo esplicito.

#### Blocco `variable` Completo con `validation`, `sensitive` e `nullable`
```hcl
variable "environment" {
  description = "Ambiente di deploy consentito (dev, staging, prod)"
  type        = string
  default     = "dev"
  nullable    = false # Impedisce di passare null esplicitamente

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Il valore di environment deve essere uno tra: dev, staging, prod."
  }
}

variable "db_password" {
  description = "Password del database (mascherata in CLI)"
  type        = string
  sensitive   = true # Nasconde il valore in plan/apply CLI (ma resta nello state!)
}

variable "server_config" {
  type = object({
    name          = string
    cpu_count     = number
    enable_backup = optional(bool, true)
  })
}
```

### 1.3 Ordine di Precedenza delle Variabili (DOMANDA D'ESAME GARANTITA!)

Quando una stessa variabile viene valorizzata in più posti, Terraform applica questa **gerarchia rigorosa** (dal **più basso** al **più alto** — l'ultimo vince!):

| Priorità | Fonte | Note |
| :-: | :--- | :--- |
| **1 (Più bassa)** | `default` nel blocco `variable` | Usato solo se nessun altro valore è fornito. |
| **2** | Variabili d'ambiente `TF_VAR_<name>` | Es. `export TF_VAR_environment="staging"`. |
| **3** | File `terraform.tfvars` (se presente) | Caricato **automaticamente** da Terraform. |
| **4** | File `terraform.tfvars.json` (se presente) | Caricato **automaticamente** da Terraform. |
| **5** | File `*.auto.tfvars` o `*.auto.tfvars.json` | Caricati **automaticamente** in ordine lessicografico (alfabetico). |
| **6 (Più alta)** | Flag CLI `-var="k=v"` e `-var-file="custom.tfvars"` | Valutati nell'ordine in cui compaiono sulla riga di comando (l'ultimo vince!). |

> **Nota:** Se una variabile **non ha `default`** e non è fornita da nessuna delle fonti sopra, Terraform chiede il valore **interattivamente** nel terminale (o fallisce se eseguito con `-input=false` in CI/CD).

### 1.4 `locals` e `output`

- **`locals`**: Valori calcolati interni al modulo (come variabili locali/costanti derivate). Non possono essere sovrascritti da CLI o `.tfvars`. Si referenziano con `local.<nome>` (al **singolare**!).
- **`output`**: Espongono valori al termine di `terraform apply`, permettono di estrarre dati con `terraform output <name>` (o `-raw`, `-json`), passano valori da un **child module** al **root module** e pubblicano dati per `terraform_remote_state`.

```hcl
locals {
  name_prefix = "${var.environment}-payments"
  common_tags = {
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

output "app_endpoint" {
  description = "URL dell'applicazione"
  value       = "https://${aws_instance.app.public_dns}"
  sensitive   = false
  depends_on  = [aws_instance.app] # Raro, usato solo per forzare l'ordine di valutazione
}
```
> **Attenzione d'esame:** Se un `output` referenzia una variabile o un attributo `sensitive = true`, Terraform **obbliga** a marcare anche l'`output` con `sensitive = true`, altrimenti restituisce un errore!

---

## 2. Meta-Arguments: `depends_on`, `count`, `for_each`, `lifecycle`

I meta-arguments sono argomenti speciali gestiti da Terraform Core disponibili su qualsiasi blocco `resource` (e molti anche su `module` e `data`).

### 2.1 `depends_on`
Crea una **dipendenza esplicita** nel DAG quando non esiste un riferimento diretto tra attributi. Accetta una **lista di riferimenti a risorse o moduli** (non espressioni arbitrarie).
```hcl
resource "aws_instance" "worker" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = "t3.micro"
  depends_on    = [aws_iam_role_policy.s3_read_access]
}
```

### 2.2 `count` vs `for_each` (UNO DEGLI ARGOMENTI PIÙ TESTATI ALL'ESAME!)

#### `count` (Indicizzazione Numerica)
Accetta un numero intero (`0`, `1`, `2`, ...). Ogni istanza è identificata da un **indice numerico** (`aws_iam_user.users[0]`, `aws_iam_user.users[1]`).

```hcl
variable "user_names" {
  type    = list(string)
  default = ["alice", "bob", "charlie"]
}

resource "aws_iam_user" "users" {
  count = length(var.user_names)
  name  = var.user_names[count.index]
}
```

**IL PROBLEMA DELLO SHIFT CON `count`:**
Se rimuovi `"alice"` (indice `0`) dalla lista `["alice", "bob", "charlie"]` -> `["bob", "charlie"]`:
- Indice `[0]` diventa `"bob"` (prima era `"alice"`) -> **modifica/ricrea**
- Indice `[1]` diventa `"charlie"` (prima era `"bob"`) -> **modifica/ricrea**
- Indice `[2]` sparisce -> **distrugge `"charlie"`!**
Rimuovere un elemento in testa alla lista causa un effetto domino distruttivo su tutte le risorse successive!

**Quando usare `count`?**
1. **Creazione condizionale** (pattern classico: `count = var.enable_monitoring ? 1 : 0`).
2. Risorse **identiche e intercambiabili** (es. N istanze stateless identiche).

#### `for_each` (Indicizzazione per Chiave — Best Practice!)
Accetta **solo una `map` o un `set` di stringhe** (NON accetta direttamente una `list`: devi prima convertirla con `toset(var.lista)`!). Ogni istanza è identificata dalla propria **chiave stringa** (`aws_iam_user.users["bob"]`).

```hcl
variable "users" {
  type = map(object({
    role = string
  }))
  default = {
    alice   = { role = "admin" }
    bob     = { role = "developer" }
    charlie = { role = "auditor" }
  }
}

resource "aws_iam_user" "users" {
  for_each = var.users
  name     = each.key

  tags = {
    Role = each.value.role
  }
}
```
Se ora rimuovi `alice` dalla mappa, Terraform distrugge **SOLO** `aws_iam_user.users["alice"]` senza toccare `bob` né `charlie`!

> **Regola fondamentale:** Non puoi usare `count` e `for_each` insieme nello stesso blocco `resource` o `module`. Inoltre, le chiavi di `for_each` (e il numero di `count`) **devono essere noti al momento del `plan`** (non possono dipendere da attributi calcolati solo durante `apply`, come un ID generato dal cloud).

### 2.3 Il Blocco `lifecycle`

Personalizza il comportamento di creazione, aggiornamento e distruzione di una risorsa:

```hcl
resource "aws_instance" "web" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = "t3.micro"

  lifecycle {
    # 1. Crea la nuova istanza PRIMA di distruggere la vecchia (zero-downtime replacement)
    create_before_destroy = true

    # 2. Impedisce a Terraform di distruggere la risorsa (genera un errore in plan/apply)
    #    ATTENZIONE: vale solo finché il blocco resource resta nel codice!
    prevent_destroy = true

    # 3. Ignora le modifiche esterne (drift) su specifici attributi (o `all`)
    ignore_changes = [
      tags["LastPatched"],
      ami,
    ]

    # 4. Forza la sostituzione di questa risorsa quando cambia un'altra risorsa/attributo
    replace_triggered_by = [
      aws_security_group.web.id
    ]

    # 5. Precondition (valutata PRIMA di creare/modificare) e Postcondition (DOPO)
    precondition {
      condition     = data.aws_ami.ubuntu.architecture == "x86_64"
      error_message = "L'AMI selezionata deve avere architettura x86_64."
    }

    postcondition {
      condition     = self.public_ip != ""
      error_message = "L'istanza deve avere un IP pubblico assegnato."
    }
  }
}
```

---

## 3. Blocchi Avanzati HCL: `dynamic`, `moved`, `removed`, `check`

### 3.1 Blocchi `dynamic` (Generare Blocchi Annidati Ripetibili)
Quando una risorsa ha blocchi annidati ripetibili (come `ingress` in un `aws_security_group`), il blocco `dynamic` li genera dinamicamente iterando su una collezione:

```hcl
variable "ingress_ports" {
  type    = list(number)
  default = [80, 443, 8080]
}

resource "aws_security_group" "web" {
  name = "web-sg"

  dynamic "ingress" {
    for_each = var.ingress_ports
    iterator = port # Opzionale: rinomina la variabile temporanea (default: nome del blocco = ingress)

    content {
      from_port   = port.value
      to_port     = port.value
      protocol    = "tcp"
      cidr_blocks = ["0.0.0.0/0"]
    }
  }
}
```
> **Nota:** Non abusare dei blocchi `dynamic`: HashiCorp raccomanda di usarli solo per moduli riutilizzabili dove il numero di blocchi annidati varia dinamicamente, perché riducono la leggibilità.

### 3.2 Blocco `moved` (Refactoring Dichiarativo Senza Distruzione — Terraform 1.1+)
Quando rinomini una risorsa o la sposti dentro un modulo, normalmente Terraform pianificherebbe `destroy` della vecchia + `create` della nuova. Il blocco `moved` dice a Terraform di aggiornare lo state **in-place senza distruggere nulla** (sostituendo il comando imperativo `terraform state mv` nei team!):

```hcl
# Sposta una risorsa rinominata o migrata da count a for_each senza ricrearla
moved {
  from = aws_instance.web_old
  to   = module.compute.aws_instance.web["primary"]
}
```

### 3.3 Blocco `removed` (Terraform 1.7+) e Blocco `check` (Terraform 1.5+)
- **`removed`**: Versione dichiarativa di `terraform state rm`. Rimuove la risorsa dallo state senza distruggere l'oggetto reale nel cloud:
  ```hcl
  removed {
    from = aws_s3_bucket.legacy
    lifecycle {
      destroy = false
    }
  }
  ```
- **`check`**: Esegue asserzioni continue di validazione infrastrutturale (es. verificare con un `data "http"` che un sito risponda `200 OK`) generando **warning** non bloccanti se la condizione fallisce, senza interrompere l'apply.

---

## 4. Espressioni Avanzate, Built-in Functions e `terraform console`

### 4.1 `for` Expressions, Splat (`[*]`), Ternario e Heredoc

```hcl
locals {
  names = ["alice", "bob", "charlie"]

  # for -> restituisce una LIST [...] con filtro if
  upper_long_names = [for n in local.names : upper(n) if length(n) > 3]
  # Risultato: ["ALICE", "CHARLIE"]

  # for -> restituisce una MAP {...}
  name_lengths = { for n in local.names : n => length(n) }
  # Risultato: { alice = 5, bob = 3, charlie = 7 }

  # Operatore ternario: condition ? true_val : false_val
  is_prod       = var.environment == "prod"
  instance_size = local.is_prod ? "t3.large" : "t3.micro"

  # Splat expression [*] su liste di oggetti (equivale a [for i in aws_instance.web : i.id])
  # Nota: funziona su LISTE (es. risorse con count), NON direttamente su mappe for_each
  #       (per for_each usa: values(aws_instance.web)[*].id)
  all_instance_ids = aws_instance.web[*].id

  # Heredoc standard (<<EOF) vs Indented Heredoc (<<-EOF che rimuove l'indentazione iniziale)
  startup_script = <<-EOF
    #!/bin/bash
    echo "Environment: ${var.environment}"
  EOF
}
```

### 4.2 Funzioni Built-in Fondamentali per l'Esame
Terraform **non supporta funzioni custom definite dall'utente in HCL** (esistono solo le **built-in functions** di Terraform Core e le provider-defined functions in 1.8+).

| Categoria | Funzioni Principali | Esempio & Risultato |
| :--- | :--- | :--- |
| **Stringhe** | `join`, `split`, `format`, `upper`, `lower`, `replace`, `trimspace` | `join("-", ["a", "b"])` -> `"a-b"`<br>`format("web-%02d", 3)` -> `"web-03"` |
| **Collezioni** | `length`, `lookup`, `merge`, `flatten`, `coalesce`, `concat`, `distinct`, `contains`, `keys`, `values`, `zipmap` | `lookup({a=1}, "b", 99)` -> `99`<br>`merge({a=1}, {b=2})` -> `{a=1, b=2}`<br>`flatten([["a"], ["b", "c"]])` -> `["a", "b", "c"]`<br>`coalesce("", "fallback")` -> `"fallback"` |
| **Conversione** | `toset`, `tolist`, `tomap`, `tonumber`, `tostring` | `toset(["a", "b", "a"])` -> set `["a", "b"]` |
| **Filesystem** | `file`, `templatefile`, `abspath`, `dirname` | `file("${path.module}/init.sh")`<br>`templatefile("tpl.tftpl", { port = 80 })` |
| **Encoding** | `jsonencode`, `jsondecode`, `yamldecode`, `base64encode` | `jsonencode({ Version = "2012-10-17" })` |
| **Rete** | `cidrsubnet(prefix, newbits, netnum)`, `cidrhost` | `cidrsubnet("10.0.0.0/16", 8, 2)` -> `"10.0.2.0/24"` |
| **Numeriche** | `max`, `min`, `abs`, `ceil`, `floor` | `max(10, 25, 5)` -> `25` |
| **Error Handling** | `try`, `can` | `try(var.obj.opt, "default")`<br>`can(regex("^[a-z]+$", var.name))` |

### 4.3 `terraform console`
Apre una **REPL interattiva** per testare espressioni HCL, funzioni built-in, variabili, `locals` e valori presenti nello state corrente senza modificare nulla:
```bash
$ terraform console
> cidrsubnet("10.0.0.0/16", 8, 5)
"10.0.5.0/24"
> [for x in ["dev", "prod"] : upper(x)]
[
  "DEV",
  "PROD",
]
> exit
```

---

## 5. Moduli Terraform (Dominio 5)

Un **Modulo** è un contenitore per più risorse utilizzate insieme. Ogni configurazione Terraform ha almeno un modulo: il **Root Module** (i file `.tf` nella directory di lavoro principale). Un modulo richiamato da un altro modulo tramite un blocco `module` è detto **Child Module**.

### 5.1 Chiamare un Modulo e Tipi di `source`

```hcl
# 1. Modulo dal Terraform Registry pubblico (sintassi: <NAMESPACE>/<NAME>/<PROVIDER>)
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.8.0" # Pinning consigliato! Funziona SOLO per Registry (pubblico/privato)!

  name = "prod-vpc"
  cidr = "10.0.0.0/16"
}

# 2. Modulo locale (inizia SEMPRE con ./ o ../)
module "app_service" {
  source      = "./modules/app_service"
  vpc_id      = module.vpc.vpc_id       # Accesso a un output di un altro modulo!
  environment = var.environment
}

# 3. Modulo da repository Git (versioning tramite query parameter ?ref=...)
module "security_baseline" {
  source = "git::https://github.com/acme/tf-modules.git//modules/security?ref=v1.4.0"
  # Nota il doppio slash `//` per indicare una sottodirectory dentro il repository!
}

# 4. Modulo da S3 o GCS bucket
module "archive_mod" {
  source = "s3::https://s3-eu-west-1.amazonaws.com/my-modules-bucket/vpc.zip"
}
```

### 5.2 Regole Fondamentali sui Moduli (Spesso Oggetto di Domande d'Esame!)
1. **Variable Scope (Incapsulamento):** I **child module NON ereditano** automaticamente le variabili, i `locals` o le risorse del root module! Ogni valore necessario deve essere **passato esplicitamente** come argomento nel blocco `module { ... }` e dichiarato come `variable` dentro il child module.
2. **Accesso agli Output:** Il root module può accedere ai valori di un child module **solo se il child module li esporta con un blocco `output`**, usando la sintassi **`module.<MODULE_NAME>.<OUTPUT_NAME>`**.
3. **Argomento `version`:** L'attributo `version = "~> 5.0"` nel blocco `module` è supportato **esclusivamente** per moduli provenienti da un **Terraform Registry** (pubblico o privato). Per moduli Git si usa `?ref=v1.2.0`; per moduli locali non esiste `version`.
4. **Quando esegui `terraform init` / `terraform get`:** Ogni volta che aggiungi un nuovo blocco `module` o cambi il suo `source`/`version`, devi eseguire `terraform init` (o `terraform get -update`) per scaricare il modulo in `.terraform/modules/`.
5. **Standard Module Structure (Best Practice HashiCorp):**
   ```text
   modules/vpc/
   ├── README.md          # Documentazione input/output/esempi
   ├── main.tf            # Risorse principali del modulo
   ├── variables.tf       # Input variables con type e description
   ├── outputs.tf         # Output esposti al chiamante
   └── versions.tf        # Vincoli required_version e required_providers
   ```
6. **Public vs Private Registry:**
   - **Public Terraform Registry (`registry.terraform.io`):** Gratuito, aperto alla community, integra moduli verificati (badge blu) e non verificati.
   - **Private Registry (HCP Terraform / Terraform Enterprise):** Consente alle aziende di pubblicare, versionare e condividere moduli e provider interni approvati con controllo accessi RBAC (`app.terraform.io/<ORG>/<NAME>/<PROVIDER>`).

---

## 6. Trappole d'Esame (Exam Traps — Domini 5, 8)

1. **"Se definisco `terraform.tfvars`, `prod.auto.tfvars` e passo `-var=\"env=dev\"` da CLI, quale valore vince?"** -> Vince **`-var="env=dev"`** (precedenza massima!).
2. **"Puoi passare direttamente una `list(string)` a `for_each`?"** -> **NO!** `for_each` accetta solo `map` o `set`. Devi convertire la lista con `toset(var.my_list)`.
3. **"Se un `variable` ha `sensitive = true` e lo esponi in un `output` senza `sensitive = true`, cosa succede?"** -> Terraform restituisce un **errore**! Anche l'output deve dichiarare `sensitive = true`.
4. **"Un child module può accedere direttamente a `var.region` definita nel root module?"** -> **NO!** Le variabili hanno scope locale al modulo; devono essere passate esplicitamente nel blocco `module`.
5. **"L'attributo `version` dentro un blocco `module` funziona anche per `source = \"./modules/vpc\"` o `source = \"git::...\"`?"** -> **NO!** `version` funziona **solo** per moduli scaricati da un Terraform Registry.
6. **"Cosa fa `prevent_destroy = true` se cancelli l'intero blocco `resource` dal file `.tf` ed esegui `terraform apply`?"** -> **ATTENZIONE!** Se rimuovi completamente il blocco `resource` dal codice, sparisce anche il blocco `lifecycle { prevent_destroy = true }`, quindi Terraform **distruggerà comunque la risorsa**! `prevent_destroy` protegge solo mentre il blocco rimane nel codice (es. contro `terraform destroy` o ricreazioni forzate).
7. **"Come accedi all'output `vpc_id` di un child module chiamato `network`?"** -> `module.network.vpc_id`.
8. **"Puoi scrivere funzioni personalizzate in HCL?"** -> **NO!** Terraform supporta solo le built-in functions (e funzioni esposte dai provider nelle versioni più recenti).
9. **"Qual è la differenza tra `<<EOF` e `<<-EOF`?"** -> `<<-EOF` (*indented heredoc*) rimuove automaticamente gli spazi di indentazione comuni a sinistra di tutte le righe.
