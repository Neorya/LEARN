# Modulo 04: Meta-Argomenti — Perché `for_each` Batte `count`, `lifecycle` e Refactoring con `moved`

> **Obiettivo per il System Designer**: Padroneggiare i **Meta-Argomenti** di Terraform (`for_each`, `count`, `lifecycle`, `depends_on`, `provider`) e capire uno dei tranelli più famosi in assoluto nelle architetture Infrastructure-as-Code: **perché usare `count` su una lista di risorse causa la distruzione accidentale della produzione quando rimuovi un elemento a metà lista, e come `for_each` risolve il problema alla radice**.

---

## 1. `count` vs `for_each`: Il Pericolo Mortale dell'Indicizzazione Posizionale

Immagina di dover creare 3 container o 3 subnet per i tuoi servizi: `["auth", "orders", "payments"]`.

### ❌ L'Anti-Pattern: Usare `count` su una Lista (`[0]`, `[1]`, `[2]`)
```hcl
variable "services" {
  default = ["auth", "orders", "payments"]
}

resource "docker_container" "app" {
  count = length(var.services)
  name  = "svc-${var.services[count.index]}"
  image = "nginx:1.27-alpine"
}
```
Come vengono salvate queste 3 risorse nel file `terraform.tfstate`? **Per indice numerico posizionale**:
* `docker_container.app[0]` $\rightarrow$ `"svc-auth"`
* `docker_container.app[1]` $\rightarrow$ `"svc-orders"`
* `docker_container.app[2]` $\rightarrow$ `"svc-payments"`

**Cosa succede se domani decidi di dismettere il primo servizio `"auth"`** e cambi la lista in `["orders", "payments"]`?
* L'indice `[0]` ora vale `"svc-orders"` (prima era `"svc-auth"`!).
* L'indice `[1]` ora vale `"svc-payments"` (prima era `"svc-orders"`!).
* L'indice `[2]` non esiste più!
**Risultato Catastrofico**: Invece di eliminare solo `"svc-auth"`, Terraform **distrugge e ricrea anche `"svc-orders"` e `"svc-payments"`** perché tutti gli indici numerici della lista sono scalati di 1 posizione a sinistra! Se erano 2 database o 2 server di produzione, hai appena causato un blackout totale!

---

### ✅ Il Pattern del System Designer: Usare SEMPRE `for_each` (Indicizzato per Chiave Stabile!)

Con **`for_each`** (che accetta una `map` o un `set` di stringhe), ogni risorsa viene salvata nello State file con **la sua chiave testuale immutabile** anziché un numero posizionale:

```hcl
variable "services" {
  type = map(object({
    port   = number
    memory = number
  }))
  default = {
    auth     = { port = 8081, memory = 256 }
    orders   = { port = 8082, memory = 512 }
    payments = { port = 8083, memory = 512 }
  }
}

resource "docker_container" "app" {
  for_each = var.services

  name   = "svc-${each.key}"
  image  = "nginx:1.27-alpine"
  memory = each.value.memory

  ports {
    internal = 80
    external = each.value.port
  }
}
```
Come vengono salvate ora le risorse in `terraform.tfstate`?
* `docker_container.app["auth"]`
* `docker_container.app["orders"]`
* `docker_container.app["payments"]`

Se domani rimuovi `"auth"` dalla mappa, Terraform elimina **esclusivamente `docker_container.app["auth"]`**, lasciando `"orders"` e `"payments"` completamente intatti e accesi!

> **Quando allora è giusto usare `count`?**
> Solo in **2 casi**:
> 1. **Feature Flag Booleano (`0` oppure `1`)**: per attivare o disattivare opzionalmente una risorsa:
>    `count = var.enable_monitoring ? 1 : 0`
> 2. **Repliche 100% identiche senza identità propria** dove aggiungi o togli solo dalla coda.

---

## 2. Il Blocco `lifecycle`: Governare il Zero-Downtime e Proteggere i Dati

Di default, quando una modifica a una risorsa non può essere fatta "a caldo" (*in-place*), Terraform:
1. **Prima distrugge** la vecchia risorsa (`- destroy`),
2. **Poi crea** la nuova risorsa (`+ create`).
Durante l'intervallo tra la distruzione e la creazione, il tuo servizio è **offline**!

Il meta-argomento **`lifecycle {}`** dentro qualsiasi blocco `resource` ti permette di cambiare questo comportamento con **4 direttive architetturali**:

```hcl
resource "docker_container" "critical_api" {
  name  = "prod-api-v2"
  image = "nginx:1.27-alpine"

  lifecycle {
    # 1. ZERO-DOWNTIME REPLACEMENT: Crea PRIMA la nuova risorsa, e distruggi la vecchia SOLO dopo!
    create_before_destroy = true

    # 2. PROTEZIONE ANTI-CANCELLAZIONE: Blocca qualsiasi 'terraform apply' o 'destroy'
    #    che tenterebbe di eliminare questa risorsa (vitale per Database e Bucket S3 di produzione!)
    prevent_destroy = false

    # 3. IGNORA MODIFICHE ESTERNE: Utile se un Autoscaler esterno (es. Kubernetes HPA)
    #    o un controller modifica dinamicamente un tag o il numero di repliche a runtime!
    ignore_changes = [
      labels,
    ]

    # 4. CONTRATTO DI ARCHITETTURA (Precondition / Postcondition):
    precondition {
      condition     = var.environment != "prod" || var.enable_backups == true
      error_message = "Non è permesso creare questa risorsa in produzione senza enable_backups = true!"
    }
  }
}
```

---

## 3. Refactoring Senza Distruzione: Il Blocco Dichiarativo `moved {}`

Cosa succede se dopo 6 mesi di progetto vuoi **rinominare** una risorsa nel tuo file `.tf` (ad esempio da `resource "docker_network" "old_name"` a `resource "docker_network" "zero_trust_net"`, oppure spostarla dentro un `module`)?

* **Senza `moved {}`**: Terraform pensa che tu abbia cancellato `old_name` e creato una nuova rete `zero_trust_net`, quindi **distrugge la rete esistente e ne crea una nuova**!
* **Con il blocco `moved {}` (Terraform $\ge 1.1$)**:
  Aggiungi nel tuo file `.tf`:
  ```hcl
  moved {
    from = docker_network.old_name
    to   = docker_network.zero_trust_net
  }
  ```
  Al successivo `terraform plan` e `apply`, Terraform **aggiorna semplicemente il nome dentro `terraform.tfstate` senza toccare, spegnere o ricreare la risorsa reale** (`0 added, 0 changed, 0 destroyed`)!
