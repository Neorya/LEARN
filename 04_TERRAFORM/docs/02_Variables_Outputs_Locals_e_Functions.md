# Modulo 02: Sistema dei Tipi, Variables, Validation Rules, Locals, Outputs e Funzioni Built-in

> **Obiettivo per il System Designer**: Scrivere codice Infrastructure-as-Code **tipizzato, auto-validante e DRY (Don't Repeat Yourself)**. Un modulo Terraform ben progettato non accetta input spazzatura che falliscono dopo 15 minuti di chiamate alle API cloud: intercetta gli errori in **0.1 secondi** tramite il type system di HCL e i blocchi **`validation`**.

---

## 1. Il Type System di HCL: Tipi Primitivi, Collezioni e Tipi Strutturali

In Terraform ogni `variable` dovrebbe dichiarare esplicitamente il proprio `type`:

| Categoria | Tipo HCL | Descrizione ed Esempio Architetturale |
| :--- | :--- | :--- |
| **Primitivi** | `string`, `number`, `bool` | Valori singoli (`"eu-west-1"`, `8080`, `true`). Terraform converte automaticamente `"8080"` $\leftrightarrow$ `8080` se necessario, ma è buona pratica usare il tipo esatto. |
| **Collezioni Omogenee** | **`list(<type>)`** | Sequenza ordinata indicizzata per posizione (`0, 1, 2...`), es. `list(string)` per `["10.0.1.0/24", "10.0.2.0/24"]`. |
| **Collezioni Omogenee** | **`set(<type>)`** | Collezione **senza duplicati e senza ordine posizionale** — **fondamentale per `for_each`**! |
| **Collezioni Omogenee** | **`map(<type>)`** | Dizionario chiave-valore in cui tutte le chiavi sono stringhe e tutti i valori hanno lo stesso tipo, es. `map(string)` per i tag/labels. |
| **Strutturali (Tipi Forti)** | **`object({ ... })`** | Schema rigoroso con attributi nominati di tipi diversi (e campi opzionali con default tramite `optional(type, default)`!). **Lo standard aureo per configurare microservizi o subnet in modo strutturato.** |

### Esempio Enterprise: Variabile Strutturata `object` + Blocco `validation` (Fail-Fast!)

```hcl
variable "service_config" {
  description = "Configurazione architetturale del microservizio"
  type = object({
    environment = string
    replicas    = number
    memory_mb   = number
    expose_port = optional(number, 8000)
  })

  # Regola 1: Impedisce nomi di ambiente inventati o errati!
  validation {
    condition     = contains(["dev", "staging", "prod"], var.service_config.environment)
    error_message = "L'ambiente deve essere rigorosamente uno tra: 'dev', 'staging' o 'prod'."
  }

  # Regola 2: Impone i requisiti di High Availability in Produzione!
  validation {
    condition     = var.service_config.environment != "prod" || var.service_config.replicas >= 2
    error_message = "ERRORE DI SYSTEM DESIGN: In produzione ('prod') il servizio deve avere almeno 2 repliche per evitare Single Point of Failure!"
  }
}
```
> **Perché quella seconda regola `validation` è straordinaria?**
> Hai codificato un **requisito di System Design (No SPOF in Produzione)** direttamente nel compilatore Terraform! Se uno sviluppatore prova a fare un deploy in `prod` con `replicas = 1`, `terraform plan` e `terraform validate` bloccano subito il deploy con il tuo messaggio esplicativo senza nemmeno contattare il Cloud!

---

## 2. Ordine di Precedenza delle Variabili (Chi Vince?)

In Terraform puoi passare il valore di una variabile `var.x` in 5 modi diversi. Terraform li valuta dal meno prioritario al **più prioritario (il numero 5 vince su tutti)**:

1. **`default`** dentro il blocco `variable "x" {}` (priorità minima).
2. **Variabile d'ambiente del terminale `TF_VAR_<nome>`** (es. `export TF_VAR_external_port=9090` — comodissima nelle pipeline CI/CD!).
3. Il file **`terraform.tfvars`** (letto e caricato **automaticamente** da Terraform se presente nella cartella!).
4. Qualsiasi file **`*.auto.tfvars`** (anch'esso caricato automaticamente in ordine alfabetico).
5. Flag espliciti da riga di comando **`-var="x=val"`** o **`-var-file="prod.tfvars"`** (priorità **massima**: vince sempre su tutto!).

---

## 3. `variable` vs `locals`: Quando Usare l'Uno e Quando l'Altro?

* **`variable` (`var.<nome>`)**: Sono gli **Input esterni** che chi usa il tuo progetto/modulo può cambiare da fuori (tramite `.tfvars` o `-var`). Non possono contenere riferimenti ad altre variabili o risorse nel proprio `default`.
* **`locals` (`local.<nome>`)** *(nota: il blocco si dichiara al plurale `locals {}`, ma si legge al singolare `local.x`!)*: Sono le **costanti e formule interne** calcolate a partire da `var.*`, `data.*` o `resource.*`. Chi usa il modulo dall'esterno **non può sovrascriverle**, garantendo che le convenzioni di naming aziendali non vengano violate.

---

## 4. Espressioni `for`, Splat `[*]` e le 8 Funzioni Built-in Indispensabili

In Terraform non puoi installare librerie esterne per manipolare stringhe, JSON o reti IP: tutte le funzioni sono **built-in** nel motore Core (puoi provarle tutte dal vivo aprendo `terraform console`!):

| Funzione Built-in | Esempio in HCL | Perché è indispensabile nel System Design |
| :--- | :--- | :--- |
| **`cidrsubnet(prefix, newbits, netnum)`** | `cidrsubnet("10.0.0.0/16", 8, 2)` $\rightarrow$ `"10.0.2.0/24"` | Calcola matematicamente le subnet di una rete VPC senza dover fare calcoli binari IP a mano o rischiare sovrapposizioni! |
| **`merge(map1, map2)`** | `merge(local.common_tags, var.custom_tags)` | Unisce i tag aziendali obbligatori (`Environment`, `CostCenter`) con quelli specifici della singola risorsa. |
| **`lookup(map, key, default)`** / **`try(expr, fallback)`** | `try(var.config.optional_key, "default")` | Evita crash se una chiave annidata in una mappa o JSON non è presente. |
| **`templatefile(path, vars_map)`** | `templatefile("${path.module}/nginx.tftpl", { backends = local.ips })` | **Generazione dinamica di file di configurazione**: inietta gli IP o le porte calcolate da Terraform dentro un template `nginx.conf`, `cloud-init.yaml` o script Bash! |
| **`jsonencode(val)` / `yamlencode(val)`** | `jsonencode({ Version = "2012-10-17", Statement = [...] })` | Scrive policy IAM, payload JSON o file di configurazione partendo da strutture dati HCL native (niente più errori di virgole o virgolette nei JSON multiline!). |
| **`toset(list)`** | `for_each = toset(["api", "worker", "cron"])` | Converte una lista `["a", "b"]` in un `set` per poterla iterare con `for_each`. |
| **`flatten(list_of_lists)`** | `flatten([["a", "b"], ["c"]])` $\rightarrow$ `["a", "b", "c"]` | Appiattisce strutture annidate generate da doppi cicli `for`. |
| **`file(path)` / `filesha256(path)`** | `triggers = { config_hash = filesha256("nginx.conf") }` | Legge il contenuto o calcola l'hash SHA-256 di un file locale: così se il file `nginx.conf` cambia, l'hash cambia e Terraform sa che deve ricreare o ricaricare il container! |
