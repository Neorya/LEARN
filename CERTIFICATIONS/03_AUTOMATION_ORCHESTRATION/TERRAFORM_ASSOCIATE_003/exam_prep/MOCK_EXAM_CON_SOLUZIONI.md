# Simulazione d'Esame — HashiCorp Certified: Terraform Associate (003)

> **Istruzioni:**
> - **28 domande** realistiche in stile ufficiale HashiCorp (Multiple Choice, Multiple Answer, True/False, Fill-in-the-Blank, scenari pratici / PBQ e troubleshooting avanzato).
> - **Tempo consigliato:** 35 minuti (senza consultare appunti o terminale).
> - **Soglia obiettivo:** almeno **23/28 (~82%)** per affrontare l'esame ufficiale con margine di sicurezza (passing score ufficiale ~70%).
> - Copertura completa di **tutti i 9 domini ufficiali**, inclusi edge-case e scenari di produzione (Domande 21–28).

---

### Domanda 1 *(Dominio 1 & 2 — True/False)*
**Vero o Falso:** Poiché Terraform è uno strumento multi-cloud e platform-agnostic, una singola definizione HCL scritta per creare una virtual machine su AWS (`aws_instance`) può essere applicata senza modifiche per creare una virtual machine equivalente su Microsoft Azure.

- A) Vero
- B) Falso

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Falso**

**Spiegazione:**
- Terraform è **platform-agnostic nel workflow e nel linguaggio (HCL)**, ma **non** traduce automaticamente risorse di un cloud provider in quelle di un altro. Ogni cloud ha le proprie API e i propri tipi di risorsa (`aws_instance` per AWS vs `azurerm_linux_virtual_machine` per Azure).
- **Perché A è errata:** Confonde *workflow unificato multi-cloud* con una presunta astrazione universale delle risorse cloud (che Terraform intenzionalmente non fa, per esporre tutte le funzionalità native di ciascun provider).

</details>

---

### Domanda 2 *(Dominio 3 — Multiple Choice)*
Un team dichiara il seguente vincolo nel blocco `required_providers`:
```hcl
required_providers {
  aws = {
    source  = "hashicorp/aws"
    version = "~> 5.40.0"
  }
}
```
Quali versioni del provider `hashicorp/aws` soddisfano questo vincolo?

- A) `5.40.0`, `5.41.0`, `5.99.0` (fino a `< 6.0.0`)
- B) `5.40.0`, `5.40.1`, `5.40.12` (fino a `< 5.41.0`)
- C) Esattamente e solo `5.40.0`
- D) Qualsiasi versione `>= 5.40.0` inclusa la `6.0.0`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) `5.40.0`, `5.40.1`, `5.40.12` (fino a `< 5.41.0`)**

**Spiegazione:**
- L'operatore **pessimistic constraint (`~>`)** permette l'incremento **solo dell'ultimo segmento numerico a destra**.
- Con 3 segmenti (`~> 5.40.0`), può salire solo la **PATCH**: equivale a `>= 5.40.0, < 5.41.0`.
- **Perché le altre sono errate:**
  - **A** corrisponderebbe a `~> 5.40` (solo 2 segmenti!).
  - **C** corrisponderebbe a `= 5.40.0`.
  - **D** corrisponderebbe a `>= 5.40.0`.

</details>

---

### Domanda 3 *(Dominio 3 — Multiple Answer: seleziona 2 risposte)*
Quali affermazioni sul file `.terraform.lock.hcl` sono **CORRETTE**? *(Seleziona 2)*

- A) Deve essere committato nel sistema di controllo versione (Git) insieme ai file `.tf`.
- B) Blocca le versioni esatte sia dei Provider Plugins sia dei Child Modules.
- C) Contiene gli hash crittografici dei provider selezionati per garantirne l'integrità.
- D) Deve essere inserito in `.gitignore` insieme alla cartella `.terraform/`.

<details><summary>Mostra Soluzione</summary>

**Risposte Esatte: A e C**

**Spiegazione:**
- **A (Corretta):** HashiCorp raccomanda esplicitamente di **committare `.terraform.lock.hcl` in Git** affinché tutti gli sviluppatori e le pipeline CI/CD usino la stessa identica versione dei provider.
- **C (Corretta):** Il lock file registra la versione esatta e i checksum crittografici (`h1:` / `zh:`) dei provider per la verifica di integrità.
- **Perché le altre sono errate:**
  - **B (Errata):** `.terraform.lock.hcl` traccia **solo i provider**, mai i moduli!
  - **D (Errata):** Solo la directory `.terraform/` va in `.gitignore`, NON `.terraform.lock.hcl`.

</details>

---

### Domanda 4 *(Dominio 6 — Multiple Choice)*
In una pipeline CI/CD vuoi verificare che tutti i file `.tf` (anche nelle sottodirectory dei moduli) rispettino lo stile canonico HCL, facendo fallire la build con exit code diverso da zero se qualche file non è formattato, **senza modificare i file su disco**. Quale comando esegui?

- A) `terraform validate -recursive`
- B) `terraform fmt -check -recursive`
- C) `terraform fmt -verify -all`
- D) `terraform plan -fmt-check`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) `terraform fmt -check -recursive`**

**Spiegazione:**
- `terraform fmt -check` controlla se i file sono formattati senza modificarli (restituisce exit code `0` se tutto ok, `3` se sono necessarie modifiche). `-recursive` estende il controllo alle sottodirectory.
- **Perché le altre sono errate:**
  - **A:** `terraform validate` verifica sintassi/tipi, non la formattazione, e non ha il flag `-recursive`.
  - **C e D:** Flag inesistenti in Terraform CLI.

</details>

---

### Domanda 5 *(Dominio 6 — Multiple Choice)*
Hai eseguito `terraform plan -out=prod.tfplan` e successivamente esegui `terraform apply prod.tfplan`. Cosa accade?

- A) Terraform ricalcola un nuovo plan per verificare il drift recente e poi chiede conferma digitando `yes`.
- B) Terraform applica esattamente le modifiche salvate in `prod.tfplan` **senza** chiedere conferma interattiva.
- C) Terraform fallisce perché manca il flag `-auto-approve`.
- D) Terraform converte `prod.tfplan` in codice HCL prima di applicarlo.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Terraform applica esattamente le modifiche salvate in `prod.tfplan` senza chiedere conferma interattiva.**

**Spiegazione:**
- Passare un file di piano salvato a `terraform apply <PLAN_FILE>` garantisce che vengano eseguite **esattamente** le azioni revisionate durante il plan, senza ricalcolo e senza prompt interattivo (`yes`). È il pattern standard per pipeline CI/CD sicure.
- **Perché le altre sono errate:** **A** descrive `terraform apply` senza plan file; **C** è falsa perché `-auto-approve` non è necessario quando si passa un plan file; **D** è completamente falsa.

</details>

---

### Domanda 6 *(Dominio 4 — Multiple Choice)*
Un'istanza EC2 gestita da Terraform (`aws_instance.api`) ha il filesystem corrotto e vuoi forzarne la ricreazione completa durante il prossimo ciclo, seguendo la **best practice moderna di Terraform 1.x**. Quale comando devi usare?

- A) `terraform taint aws_instance.api && terraform apply`
- B) `terraform destroy -target=aws_instance.api`
- C) `terraform apply -replace="aws_instance.api"`
- D) `terraform state replace aws_instance.api`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: C) `terraform apply -replace="aws_instance.api"`**

**Spiegazione:**
- **`-replace`** (introdotto in Terraform 0.15.2) è il metodo ufficiale raccomandato per sostituire una risorsa: mostra l'impatto completo nel plan e non sporca lo state file prima dell'apply.
- **Perché le altre sono errate:**
  - **A:** `terraform taint` è **deprecato** (modifica subito lo state file creando rischi nei team collaborativi).
  - **B:** Distrugge la risorsa ma non la ricrea in un'unica operazione atomica e non rispetta `create_before_destroy`.
  - **D:** Sottocomando inesistente.

</details>

---

### Domanda 7 *(Dominio 4 — Multiple Choice)*
Un collega ha aggiunto manualmente un tag su un bucket S3 dalla console AWS. Vuoi aggiornare il solo **state file** di Terraform affinché rifletta questo cambiamento reale, **senza modificare il bucket su AWS** e potendo prima revisionare le differenze in sicurezza. Quale comando usi?

- A) `terraform refresh`
- B) `terraform apply -refresh-only`
- C) `terraform plan -refresh=false`
- D) `terraform state pull -refresh`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) `terraform apply -refresh-only`**

**Spiegazione:**
- `terraform apply -refresh-only` (preceduto opzionalmente da `terraform plan -refresh-only`) mostra le differenze rilevate tra infrastruttura reale e state, chiede conferma e aggiorna **solo lo state file** senza toccare le risorse cloud.
- **Perché le altre sono errate:**
  - **A:** `terraform refresh` è **deprecato** perché sovrascrive immediatamente lo state senza anteprima né conferma.
  - **C:** `-refresh=false` fa l'opposto: salta completamente il controllo dello stato reale.
  - **D:** Flag inesistente.

</details>

---

### Domanda 8 *(Dominio 4 — Multiple Choice)*
Esegui il comando `terraform state rm aws_db_instance.orders` su un database PostgreSQL RDS in produzione. Cosa succede al database su AWS?

- A) Il database viene immediatamente eliminato su AWS.
- B) Il database viene marcato come *tainted* e distrutto al prossimo `terraform apply`.
- C) Il database continua a esistere normalmente su AWS, ma Terraform non lo gestisce più nello state file.
- D) Terraform genera un errore perché i database non possono essere rimossi dallo state.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: C) Il database continua a esistere normalmente su AWS, ma Terraform non lo gestisce più nello state file.**

**Spiegazione:**
- `terraform state rm` rimuove **esclusivamente** il record della risorsa dal file `terraform.tfstate`. Non esegue alcuna chiamata distruttiva verso le API cloud. *(Nota: se lasci il blocco `resource "aws_db_instance" "orders"` nel codice `.tf`, al prossimo `apply` Terraform tenterà di creare un nuovo database!)*
- **Perché le altre sono errate:** Nessun comando `terraform state *` distrugge mai infrastruttura reale nel cloud.

</details>

---

### Domanda 9 *(Dominio 4 — Fill-in-the-Blank)*
Quale valore devi assegnare alla variabile d'ambiente `TF_LOG` per ottenere il **massimo livello di dettaglio diagnostico** (il più verboso possibile, includendo tutte le chiamate gRPC interne)?

> Risposta: `___________`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: `TRACE`**

**Spiegazione:**
- I livelli di `TF_LOG` dal più verboso al meno verboso sono: **`TRACE`** > `DEBUG` > `INFO` > `WARN` > `ERROR` (oltre a `JSON` e `OFF`).
- `TRACE` è il livello più dettagliato e raccomandato da HashiCorp per i bug report (spesso abbinato a `TF_LOG_PATH` e `TF_LOG_PROVIDER`).

</details>

---

### Domanda 10 *(Dominio 4 — Multiple Choice)*
In Terraform 1.5+, hai aggiunto un blocco dichiarativo `import { to = aws_s3_bucket.legacy id = "my-bucket" }` ma non hai ancora scritto il blocco `resource "aws_s3_bucket" "legacy"`. Quale comando ti permette di far **generare automaticamente il codice HCL** della risorsa?

- A) `terraform import -generate-hcl=generated.tf`
- B) `terraform plan -generate-config-out=generated.tf`
- C) `terraform apply -auto-generate=generated.tf`
- D) `terraform state import -out=generated.tf`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) `terraform plan -generate-config-out=generated.tf`**

**Spiegazione:**
- A partire da Terraform 1.5, il blocco dichiarativo `import` combinato con `terraform plan -generate-config-out=<FILE>` genera automaticamente la configurazione HCL iniziale della risorsa importata in un nuovo file, permettendoti di revisionarla prima dell'apply.
- **Perché le altre sono errate:** I comandi/flag in A, C e D non esistono.

</details>

---

### Domanda 11 *(Dominio 7 — True/False)*
**Vero o Falso:** Dichiarare `sensitive = true` su una `variable` e sul relativo `output` garantisce che il valore venga cifrato prima di essere salvato dentro il file `terraform.tfstate`.

- A) Vero
- B) Falso

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Falso**

**Spiegazione:**
- Una delle trappole più famose dell'esame! `sensitive = true` **maschera il valore solo nell'output CLI** (`(sensitive value)`), ma **NON cifra nulla nel file `terraform.tfstate`**, dove il valore resta in chiaro (plaintext).
- Per proteggere lo state file è indispensabile usare un **Remote Backend cifrato at-rest e in-transit** (es. S3 con KMS, HCP Terraform) con accesso IAM ristretto.

</details>

---

### Domanda 12 *(Dominio 7 — Multiple Choice)*
Configuri un backend remoto `s3` su AWS per il tuo team. Quale affermazione è **CORRETTA**?

- A) Puoi parametrizzare il nome del bucket scrivendo `bucket = var.state_bucket` dentro il blocco `backend "s3"`.
- B) Per cambiare dal backend `local` al backend `s3` trasferendo lo state esistente, devi eseguire `terraform init -migrate-state`.
- C) Il backend `s3` non supporta mai la crittografia at-rest.
- D) Per sbloccare uno state bloccato da un crash, devi eseguire `terraform unlock --all`.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Per cambiare dal backend `local` al backend `s3` trasferendo lo state esistente, devi eseguire `terraform init -migrate-state`.**

**Spiegazione:**
- Ogni modifica al blocco `backend` richiede `terraform init`; `-migrate-state` copia lo state esistente nel nuovo backend (mentre `-reconfigure` lo ignora).
- **Perché le altre sono errate:**
  - **A:** Il blocco `backend` **non accetta variabili o interpolazioni** (usa invece `-backend-config`).
  - **C:** `s3` supporta crittografia at-rest con `encrypt = true` e `kms_key_id`.
  - **D:** Il comando corretto è `terraform force-unlock <LOCK_ID>` (richiede sempre il `LOCK_ID`).

</details>

---

### Domanda 13 *(Dominio 7 — Multiple Choice)*
Quali dati può leggere il data source `terraform_remote_state` dallo state file di un altro progetto Terraform?

- A) Tutti gli attributi di tutte le risorse interne e dei `locals` del progetto remoto.
- B) Solo i **root-level `output`** esposti dal progetto remoto.
- C) Solo le `variable` dichiarate nel file `variables.tf` del progetto remoto.
- D) Solo gli output dei child module, non del root module.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Solo i root-level `output` esposti dal progetto remoto.**

**Spiegazione:**
- `terraform_remote_state` espone tramite `data.terraform_remote_state.<name>.outputs.<output_name>` **esclusivamente gli `output` definiti nel root module** dello state remoto.
- **Nota sicurezza:** Nonostante legga solo gli output, il chiamante necessita di permessi di lettura sull'intero file JSON dello state remoto (motivo per cui spesso si preferiscono data source nativi del provider o HCP Terraform output sharing).

</details>

---

### Domanda 14 *(Dominio 8 — Multiple Choice)*
Hai la seguente configurazione e lanci il comando indicato:
- `variables.tf`: `variable "env" { default = "dev" }`
- Variabile d'ambiente: `export TF_VAR_env="qa"`
- File `terraform.tfvars`: `env = "staging"`
- File `override.auto.tfvars`: `env = "uat"`
- Comando: `terraform apply -var="env=prod"`

Quale valore assumerà `var.env`?

- A) `"dev"`
- B) `"staging"`
- C) `"uat"`
- D) `"prod"`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: D) `"prod"`**

**Spiegazione:**
- Ordine di precedenza (dal più basso al più alto):
  1. `default` (`"dev"`)
  2. `TF_VAR_env` (`"qa"`)
  3. `terraform.tfvars` (`"staging"`)
  4. `terraform.tfvars.json`
  5. `*.auto.tfvars` (`"uat"`)
  6. **`-var` / `-var-file` da CLI (`"prod"`)** -> **Vince sempre!**

</details>

---

### Domanda 15 *(Dominio 8 — Multiple Choice)*
Osserva lo snippet seguente:
```hcl
variable "buckets" {
  type    = list(string)
  default = ["logs", "backups", "assets"]
}

resource "aws_s3_bucket" "this" {
  for_each = var.buckets
  bucket   = "acme-${each.value}"
}
```
Cosa succede quando esegui `terraform validate` / `terraform plan`?

- A) Crea correttamente 3 bucket (`acme-logs`, `acme-backups`, `acme-assets`).
- B) Fallisce con errore perché `for_each` non accetta una `list(string)` direttamente: deve essere convertita con `toset(var.buckets)`.
- C) Crea 1 solo bucket chiamato `acme-logs`.
- D) Funziona ma converte automaticamente `for_each` in `count`.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Fallisce con errore perché `for_each` non accetta una `list(string)` direttamente: deve essere convertita con `toset(var.buckets)`.**

**Spiegazione:**
- `for_each` accetta **esclusivamente una `map` o un `set` di stringhe**, mai una `list` direttamente (perché le liste ammettono duplicati e hanno chiavi posizionali). Convertendo `for_each = toset(var.buckets)`, `each.key` ed `each.value` assumono il valore stringa di ciascun elemento.

</details>

---

### Domanda 16 *(Dominio 8 — Multiple Choice)*
Hai rinominato la risorsa `aws_instance.app_old` in `aws_instance.app_new` nel tuo codice HCL. Come puoi evitare che Terraform distrugga e ricrei l'istanza EC2 in produzione usando l'approccio **dichiarativo** raccomandato nei team?

- A) Aggiungendo `lifecycle { prevent_destroy = true }` su `aws_instance.app_new`.
- B) Aggiungendo un blocco `moved { from = aws_instance.app_old  to = aws_instance.app_new }`.
- C) Eseguendo `terraform apply -refresh-only`.
- D) Impostando `lifecycle { ignore_changes = all }`.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Aggiungendo un blocco `moved { from = aws_instance.app_old  to = aws_instance.app_new }`.**

**Spiegazione:**
- Il blocco **`moved`** (introdotto in Terraform 1.1+) istruisce Terraform ad aggiornare l'indirizzo della risorsa nello state **in-place senza distruzione né ricreazione**, in modo dichiarativo, revisionabile via Pull Request e sicuro per i team (superando il comando imperativo `terraform state mv`).
- **Perché le altre sono errate:** **A** causerebbe solo un errore di plan (o non proteggerebbe la risorsa rimossa `app_old`); **C** non rinomina indirizzi; **D** non impedisce la distruzione di una risorsa rinominata.

</details>

---

### Domanda 17 *(Dominio 5 — Multiple Answer: seleziona 2 risposte)*
Quali affermazioni sui **Terraform Modules** sono **CORRETTE**? *(Seleziona 2)*

- A) Un child module eredita automaticamente tutte le variabili (`var.*`) definite nel root module.
- B) L'argomento `version` dentro un blocco `module` è supportato solo per moduli provenienti da un Terraform Registry (pubblico o privato).
- C) Per leggere un output `subnet_id` esposto da un child module chiamato `vpc`, il root module usa `module.vpc.subnet_id`.
- D) Per modificare il codice di un modulo locale (`source = "./modules/vpc"`), devi sempre pubblicarlo prima sul Terraform Registry.

<details><summary>Mostra Soluzione</summary>

**Risposte Esatte: B e C**

**Spiegazione:**
- **B (Corretta):** `version = "~> 5.0"` funziona esclusivamente con moduli di un Registry; per sorgenti Git si usa `?ref=tag`, per moduli locali non si usa `version`.
- **C (Corretta):** La sintassi esatta per referenziare un output di un child module è `module.<MODULE_NAME>.<OUTPUT_NAME>`.
- **Perché le altre sono errate:**
  - **A (Errata):** I child module hanno **variable scope isolato**: ogni variabile va passata esplicitamente come argomento nel blocco `module`.
  - **D (Errata):** I moduli locali sono letti direttamente dal filesystem relativo.

</details>

---

### Domanda 18 *(Dominio 9 — Multiple Choice)*
In **HCP Terraform (Terraform Cloud)**, in quale momento esatto del ciclo di esecuzione vengono valutate le policy **Sentinel**?

- A) Prima di `terraform init`.
- B) Tra `terraform init` e `terraform plan`.
- C) Tra `terraform plan` e `terraform apply`.
- D) Dopo `terraform apply`, come controllo di audit post-deploy.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: C) Tra `terraform plan` e `terraform apply`.**

**Spiegazione:**
- La pipeline di un run in HCP Terraform è: **`Plan` -> `Cost Estimation` -> `Policy Check (Sentinel / OPA)` -> `Apply`**.
- Eseguendo Sentinel *dopo* `plan` e *prima* di `apply`, le policy possono ispezionare tutti i valori risolti del piano (inclusi i costi stimati) e bloccare modifiche non conformi prima che tocchino l'infrastruttura reale!

</details>

---

### Domanda 19 *(Dominio 9 — Multiple Choice)*
Una policy Sentinel fallisce durante un run in HCP Terraform, bloccando l'apply. Tuttavia, l'Organization Owner può inserire una motivazione e forzare comunque l'esecuzione dell'apply (override). Quale **enforcement level** è configurato su questa policy?

- A) `advisory`
- B) `soft-mandatory`
- C) `hard-mandatory`
- D) `strict-override`

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) `soft-mandatory`**

**Spiegazione:**
- **`advisory`**: mostra solo un warning, non blocca il run.
- **`soft-mandatory`**: blocca il run, ma consente un **override manuale** da parte di utenti autorizzati (registrato nell'audit log).
- **`hard-mandatory`**: blocca definitivamente il run **senza alcuna possibilità di override**.
- **`strict-override`**: non esiste.

</details>

---

### Domanda 20 *(Dominio 7 & 9 — Multiple Choice)*
Qual è una differenza fondamentale tra i **CLI Workspaces** (`terraform workspace new`) e gli **HCP Terraform Workspaces**?

- A) I CLI Workspaces offrono RBAC granulare e variabili isolate per ogni ambiente, mentre gli HCP Terraform Workspaces condividono sempre le stesse variabili.
- B) Gli HCP Terraform Workspaces offrono variabili isolate, credenziali, RBAC, connessione VCS e cronologia run indipendenti per ciascun workspace; i CLI Workspaces sono invece solo state file alternativi associati alla stessa directory locale/backend.
- C) I CLI Workspaces possono eliminare il workspace `default`, mentre HCP Terraform no.
- D) Non esiste alcuna differenza tecnica; cambia solo il nome nell'interfaccia web.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Gli HCP Terraform Workspaces offrono variabili isolate, credenziali, RBAC, connessione VCS e cronologia run indipendenti per ciascun workspace; i CLI Workspaces sono invece solo state file alternativi associati alla stessa directory locale/backend.**

**Spiegazione:**
- **B** riassume esattamente la distinzione ufficiale HashiCorp (molto frequente all'esame 003).
- **Perché le altre sono errate:** **A** inverte i concetti; **C** è falsa perché il workspace `default` della CLI non può mai essere eliminato; **D** è falsa perché hanno architetture e casi d'uso radicalmente diversi.

</details>

---

## Sezione Avanzata — Scenari Pratici, PBQ e Troubleshooting (Domande 21–28)

### Domanda 21 *(Dominio 8 — Troubleshooting / Edge-Case `for_each`)*
Durante `terraform plan` su un'infrastruttura AWS appena scritta, ricevi il seguente errore:
```text
Error: Invalid for_each argument
  The "for_each" set includes values derived from resource attributes that
  cannot be determined until apply, and so Terraform cannot determine the full
  set of keys that will identify the instances of this resource.
```
Il codice incriminato è:
```hcl
resource "aws_route_table_association" "private" {
  for_each       = toset(aws_subnet.private[*].id)
  subnet_id      = each.value
  route_table_id = aws_route_table.private.id
}
```
Qual è la **soluzione architetturale corretta** per risolvere l'errore in modo pulito e ripetibile in un unico `terraform apply`?

- A) Convertire `toset(...)` in `tolist(...)` perché le liste supportano valori sconosciuti al `plan`.
- B) Usare una mappa con **chiavi statiche note a `plan` time** (es. `for_each = aws_subnet.private` se `aws_subnet.private` usa già `for_each = var.subnets`) e referenziare `subnet_id = each.value.id` dentro la risorsa.
- C) Aggiungere `depends_on = [aws_subnet.private]` dentro `aws_route_table_association.private`.
- D) Eseguire `terraform plan -refresh=false` per ignorare gli attributi non ancora noti.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Usare una mappa con chiavi statiche note a `plan` time (es. `for_each = aws_subnet.private`) e referenziare `subnet_id = each.value.id` dentro la risorsa.**

**Spiegazione:**
- Le **chiavi** di `for_each` (che formano gli indirizzi nello state) devono essere sempre note durante il `plan`, mentre i **valori** associati alle chiavi possono essere `(known after apply)`.
- Usando chiavi statiche (es. `az_a`, `az_b` provenienti dalla variabile `var.subnets`) come chiavi di `for_each` e leggendo `.id` nel valore (`each.value.id`), Terraform conosce subito il numero e gli indirizzi dei nodi del DAG in un solo `apply`.
- **Perché le altre sono errate:**
  - **A:** `for_each` non accetta `list` (genera un errore di tipo).
  - **C:** `depends_on` non rende noto un ID cloud prima che la risorsa sia creata su AWS.
  - **D:** `-refresh=false` non risolve attributi di risorse non ancora esistenti.

</details>

---

### Domanda 22 *(Dominio 8 — Trappola `lifecycle { prevent_destroy = true }`)*
Una risorsa critica `aws_db_instance.prod` è stata creata con `lifecycle { prevent_destroy = true }`. Uno sviluppatore rimuove per errore **l'intero blocco `resource "aws_db_instance" "prod" { ... }`** dal file `database.tf`, fa commit e lancia `terraform apply -auto-approve`. Cosa succede?

- A) Terraform blocca l'esecuzione con errore perché `prevent_destroy = true` è salvato permanentemente nel file `terraform.tfstate`.
- B) Terraform **distrugge comunque il database RDS**, perché rimuovendo il blocco `resource` dal codice HCL è stato rimosso anche il blocco `lifecycle { prevent_destroy = true }`.
- C) Terraform rimuove la risorsa solo dallo state file lasciando il database attivo su AWS (come `terraform state rm`).
- D) Terraform chiede conferma doppia digitando il nome del database.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Terraform distrugge comunque il database RDS, perché rimuovendo il blocco `resource` dal codice HCL è stato rimosso anche il blocco `lifecycle { prevent_destroy = true }`.**

**Spiegazione:**
- `prevent_destroy` è una direttiva di configurazione HCL e **non viene salvata nello state file**. Protegge la risorsa da `terraform destroy` o da sostituzioni forzate (`-/+`) **solo finché il blocco `resource` rimane presente nel codice**.
- Per una protezione reale su risorse critiche in produzione bisogna affiancare protezioni a livello cloud (es. `deletion_protection = true` su AWS RDS) e policy Sentinel/OPA che vietino azioni `delete` su risorse DB.
- **Perché le altre sono errate:** **A** è la convinzione errata più diffusa all'esame; **C** descrive il blocco `removed { lifecycle { destroy = false } }`; **D** non esiste in Terraform CLI.

</details>

---

### Domanda 23 *(Dominio 3 & 6 — Troubleshooting CI/CD Multi-Piattaforma)*
Un ingegnere sviluppa su macOS Apple Silicon (`darwin_arm64`) usando un mirror locale aziendale, esegue `terraform init` e committa `.terraform.lock.hcl` su Git. Quando la pipeline GitHub Actions su Linux (`linux_amd64`) esegue `terraform init`, fallisce con:
```text
Error: Failed to install provider
The current package for registry.terraform.io/hashicorp/aws 5.46.0 does not match
any of the checksums recorded in the dependency lock file.
```
Quale comando risolve definitivamente il problema **senza rimuovere `.terraform.lock.hcl` da Git**?

- A) `terraform init -reconfigure -upgrade`
- B) `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` seguito dal commit del file `.terraform.lock.hcl` aggiornato.
- C) `terraform validate -lock=false`
- D) Aggiungere `.terraform.lock.hcl` in `.gitignore` così la CI lo rigenera ogni volta.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` seguito dal commit del file `.terraform.lock.hcl` aggiornato.**

**Spiegazione:**
- Quando un provider viene inizializzato da un mirror locale o cache su macOS, `.terraform.lock.hcl` registra solo l'hash `h1:` per `darwin_arm64`. Il comando `terraform providers lock -platform=...` interroga il Registry (o mirror) per calcolare e aggiungere gli hash crittografici di tutte le piattaforme target nello stesso lock file.
- **Perché le altre sono errate:**
  - **A:** `-reconfigure` riguarda il backend, non gli hash multi-piattaforma.
  - **C:** `terraform validate` non ha il flag `-lock=false` né gestisce i checksum dei provider.
  - **D:** Viola la best practice fondamentale di HashiCorp (`.terraform.lock.hcl` va sempre committato!).

</details>

---

### Domanda 24 *(Dominio 5 — Moduli, `for_each` e Provider `alias`)*
Vuoi istanziare un child module `./modules/s3_replica` più volte usando `for_each = var.buckets`. Tuttavia, quando esegui `terraform validate`, ottieni un errore che ti impedisce di usare `for_each` sul blocco `module` perché il child module contiene un blocco `provider "aws" { region = var.region }` al suo interno. Qual è il refactor conforme alle best practice di Terraform 1.x?

- A) Sostituire `for_each` con `count`, perché `count` funziona anche se il child module contiene blocchi `provider`.
- B) Rimuovere il blocco `provider` dal child module, dichiarare `configuration_aliases = [aws.replica]` in `required_providers` del child module e passare il provider configurato dal root module tramite `providers = { aws.replica = aws.us_east }`.
- C) Spostare il blocco `provider` dentro `variables.tf` del child module.
- D) Usare `terraform init -migrate-state` per abilitare i provider nei moduli.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Rimuovere il blocco `provider` dal child module, dichiarare `configuration_aliases = [aws.replica]` in `required_providers` del child module e passare il provider configurato dal root module tramite `providers = { aws.replica = aws.us_east }`.**

**Spiegazione:**
- I child module che contengono blocchi `provider` configurati internamente sono considerati *legacy modules* e **non supportano `count`, `for_each` né `depends_on`** sul blocco `module` chiamante (perché Terraform non può rimuovere un'istanza del modulo e il suo provider in modo sicuro).
- I provider vanno sempre configurati nel **root module** e iniettati nei child module via mappa `providers = { ... }`.
- **Perché le altre sono errate:** **A** è falsa (anche `count` è bloccato sui legacy modules); **C** è sintatticamente invalida/non risolve nulla (i file `.tf` vengono fusi insieme); **D** riguarda i backend.

</details>

---

### Domanda 25 *(Dominio 4 & 8 — Provisioners "Last Resort" e Fallimento)*
Una risorsa `aws_instance.app` contiene un `creation-time` provisioner `remote-exec` con configurazione di default (`on_failure` non specificato). Durante `terraform apply`, l'istanza EC2 viene creata correttamente su AWS, ma lo script `remote-exec` fallisce per un timeout SSH. Qual è lo stato risultante della risorsa?

- A) Terraform esegue automaticamente il rollback e distrugge immediatamente l'istanza EC2 nello stesso `apply`.
- B) L'istanza EC2 rimane esistente su AWS ma viene marcata come **tainted** nello state file: al successivo `terraform apply`, Terraform pianificherà di distruggerla e ricrearla.
- C) Terraform ignora l'errore del provisioner e marca l'apply come completato con successo.
- D) L'istanza EC2 non viene scritta nello state file (diventa una risorsa orfana).

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) L'istanza EC2 rimane esistente su AWS ma viene marcata come tainted nello state file: al successivo `terraform apply`, Terraform pianificherà di distruggerla e ricrearla.**

**Spiegazione:**
- Un provisioner di creazione ha come comportamento predefinito `on_failure = fail`. Poiché la risorsa cloud è già stata creata ma la sua inizializzazione potrebbe essere in uno stato parziale/inconsistente, Terraform la registra nello state marcandola come **tainted**, così il prossimo `plan`/`apply` la sostituirà (`-/+`).
- Solo impostando esplicitamente `on_failure = continue` Terraform ignora l'errore senza marcare la risorsa come tainted.
- **Perché le altre sono errate:** **A** è falsa (Terraform non fa rollback transazionali automatici); **C** vale solo con `on_failure = continue`; **D** è falsa (la risorsa viene sempre registrata nello state per evitarne l'abbandono).

</details>

---

### Domanda 26 *(Dominio 7 — Troubleshooting State Locking)*
Un job GitLab CI che stava eseguendo `terraform apply` su un backend `s3` con locking DynamoDB è stato terminato bruscamente (runner OOM-killed). Ora tutti i `plan` successivi falliscono con `Error acquiring the state lock` riportando `ID: 9f4e1a2b-3c4d-5e6f-7a8b-9c0d1e2f3a4b`. Qual è la sequenza operativa corretta e sicura?

- A) Eseguire `terraform apply -lock=false` per ignorare permanentemente il lock e applicare le modifiche.
- B) Verificare che nessun altro job/utente stia davvero eseguendo Terraform su quello state, eseguire `terraform force-unlock 9f4e1a2b-3c4d-5e6f-7a8b-9c0d1e2f3a4b` e poi verificare l'allineamento con `terraform plan -refresh-only`.
- C) Cancellare il file `terraform.tfstate` dal bucket S3 e rieseguire `terraform init`.
- D) Eseguire `terraform state push -force` per resettare la tabella DynamoDB.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) Verificare che nessun altro job/utente stia davvero eseguendo Terraform su quello state, eseguire `terraform force-unlock 9f4e1a2b-3c4d-5e6f-7a8b-9c0d1e2f3a4b` e poi verificare l'allineamento con `terraform plan -refresh-only`.**

**Spiegazione:**
- Dopo un crash improvviso, il lock resta orfano su DynamoDB. Prima di forzare lo sblocco è **obbligatorio** assicurarsi che nessun altro processo sia attivo, poi usare `terraform force-unlock <LOCK_ID>` (che rimuove solo il lock) e controllare eventuali risorse create a metà con `terraform plan -refresh-only`.
- **Perché le altre sono errate:** **A** è pericolosissima (permette scritture concorrenti e corruzione dello state); **C** distruggerebbe tutta la memoria dell'infrastruttura gestita; **D** non sblocca DynamoDB e rischia di sovrascrivere lo state con una versione obsoleta.

</details>

---

### Domanda 27 *(Dominio 8 — Variabili `nullable`, Blocco `removed` e `check`)*
Osserva i due snippet HCL seguenti (Terraform 1.7+):
```hcl
variable "tier" {
  type     = string
  default  = "standard"
  nullable = true
}

check "ha_check" {
  assert {
    condition     = var.tier == "enterprise"
    error_message = "Tier non enterprise rilevato."
  }
}
```
Se l'utente passa esplicitamente `tier = null` in un file `.tfvars` ed esegui `terraform apply`, cosa succede?

- A) `var.tier` assume il valore `"standard"` (il `default`), e il blocco `check` interrompe l'`apply` con un errore bloccante.
- B) `var.tier` assume il valore `null`, il blocco `check` emette un **warning** (senza bloccare l'`apply`), e l'`apply` si conclude con successo.
- C) `terraform validate` fallisce perché `nullable = true` è incompatibile con `default`.
- D) Il blocco `check` viene eseguito solo durante `terraform destroy`.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: B) `var.tier` assume il valore `null`, il blocco `check` emette un warning (senza bloccare l'`apply`), e l'`apply` si conclude con successo.**

**Spiegazione:**
- Quando `nullable = true` (valore di default in Terraform), passare esplicitamente `null` imposta la variabile a **`null`** (NON scatta il `default`; il `default` scatta su `null` **solo** se `nullable = false`!).
- Inoltre, i blocchi **`check`** (Terraform 1.5+) sono pensati per *continuous validation*: se l'`assert` fallisce generano un **warning non bloccante** (a differenza di `precondition` e `postcondition` dentro `lifecycle`, che generano un **errore bloccante**).
- **Perché le altre sono errate:** **A** sbaglia sia la semantica di `nullable = true` sia quella di `check`; **C** e **D** sono false.

</details>

---

### Domanda 28 *(Dominio 6 & 9 — CI/CD Exit Codes e HCP Terraform Run Tasks)*
Devi integrare Terraform in una pipeline CI/CD automatizzata che deve:
1. Rilevare automaticamente se ci sono modifiche infrastrutturali pendenti (drift o nuovo codice) senza applicarle ancora, distinguendo via exit code tra *"nessuna modifica"*, *"errore"* e *"modifiche presenti"*.
2. In HCP Terraform, integrare uno scanner di sicurezza di terze parti (es. Snyk o Checkov) affinché ispezioni il piano JSON **dopo il `plan` e prima dell'`apply`**.

Quale combinazione soddisfa entrambi i requisiti?

- A) `terraform plan -detailed-exitcode` (exit `0` = no changes, `1` = errore, `2` = changes presenti) + HCP Terraform **Run Task** nello stage **`post-plan`**.
- B) `terraform plan -check` (exit `0` = no changes, `3` = changes presenti) + HCP Terraform **Run Trigger** nello stage `pre-apply`.
- C) `terraform validate -detailed-exitcode` + HCP Terraform **Variable Set**.
- D) `terraform apply -refresh-only` + HCP Terraform **Speculative Plan** nello stage `post-apply`.

<details><summary>Mostra Soluzione</summary>

**Risposta Esatta: A) `terraform plan -detailed-exitcode` (exit `0` = no changes, `1` = errore, `2` = changes presenti) + HCP Terraform Run Task nello stage `post-plan`.**

**Spiegazione:**
- `terraform plan -detailed-exitcode` è il flag ufficiale per pipeline CI/CD: restituisce `0` (nessun diff), `1` (errore) o `2` (diff presente).
- In HCP Terraform, i **Run Tasks** integrano tool di terze parti (Snyk, Checkov, Infracost, Datadog) tramite webhook; lo stage **`post-plan`** gira esattamente dopo `plan` e prima di `apply` per analizzare il piano JSON generato.
- **Perché le altre sono errate:**
  - **B:** `-check` con exit code `3` è di `terraform fmt`, non di `terraform plan`; inoltre i Run Trigger collegano workspace, non scanner di terze parti.
  - **C e D:** Flag/meccanismi inesistenti o completamente fuori contesto.

</details>
