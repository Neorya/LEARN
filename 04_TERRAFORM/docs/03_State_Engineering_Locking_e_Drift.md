# Modulo 03: State Engineering — `terraform.tfstate`, Remote Backends, State Locking, Drift e Import

> **Obiettivo per il System Designer**: Lo **State (`terraform.tfstate`)** è il cuore pulsante — e anche il componente più delicato — di qualsiasi architettura Terraform. In questo modulo capiamo perché Terraform non può funzionare senza uno State, **perché committare `terraform.tfstate` su Git è una grave vulnerabilità di sicurezza**, come progettare un **Remote Backend con State Locking**, come funziona la **Drift Detection** e come importare infrastruttura preesistente con i blocchi **`import {}`**.

---

## 1. Perché Terraform Ha Bisogno del File `terraform.tfstate`?

Quando nel tuo file `main.tf` scrivi:
```hcl
resource "docker_network" "backend" {
  name = "prod-backend-net"
}
```
 e lanci `terraform apply`, il Docker Daemon (o AWS) crea la rete e le assegna un ID univoco reale (es. `id = "7f83b1657ff1..."`).
La prossima volta che lanci `terraform plan`, **come fa Terraform a sapere che il blocco HCL `docker_network.backend` corrisponde esattamente alla rete con ID `"7f83b1657ff1..."` nel mondo reale?**

Grazie al file JSON **`terraform.tfstate`**!
Il file di stato svolge **3 funzioni vitali**:
1. **Mapping Codice HCL $\leftrightarrow$ Mondo Reale**: Associa il nome logico `docker_network.backend` all'ID fisico `"7f83b1657ff1..."`.
2. **Tracciamento dei Metadati e delle Dipendenze**: Ricorda l'ordine di distruzione delle risorse anche dopo che hai rimosso il blocco dal file `.tf`!
3. **Performance & Caching su Larga Scala**: In un cluster con 2.000 risorse cloud, permette di conoscere gli attributi senza dover attendere minuti di rate-limiting API (o con `terraform plan -refresh=false`).

---

## 2. Le 2 Regole d'Oro di Sicurezza dello State File

> [!CAUTION]
> **REGOLA 1: Non committare MAI `terraform.tfstate` o `terraform.tfstate.backup` su Git!**
> Perché? Perché **Terraform salva tutti gli attributi delle risorse in chiaro (Plaintext JSON) dentro `terraform.tfstate`**!
> Anche se hai marcato una variabile o un output con `sensitive = true` (che la nasconde con `(sensitive value)` sul terminale), la password del database generata, il certificato TLS privato o il token creato da una risorsa **sono scritti in chiaro dentro `terraform.tfstate`**!
> Aggiungi sempre nel tuo `.gitignore`:
> ```gitignore
> .terraform/
> *.tfstate
> *.tfstate.*
> *.tfvars
> tfplan
> ```
>
> **REGOLA 2: Non modificare MAI `terraform.tfstate` a mano con un editor di testo!**
> Un singolo errore di sintassi JSON o numero `serial` errato corrompe lo stato dell'intera infrastruttura. Usa sempre i comandi ufficiali `terraform state mv` / `terraform state rm` o i blocchi dichiarativi `moved {}` e `removed {}`.

---

## 3. Architettura di Produzione per Team: Remote Backend + State Locking

Se lavori in un team di 3 System Designer e il file `terraform.tfstate` si trova solo sul laptop dello Sviluppatore A:
1. Lo Sviluppatore B non può lanciare `terraform plan` perché non ha il file di stato aggiornato.
2. Se lo Sviluppatore A e la pipeline CI/CD lanciano `terraform apply` **nello stesso secondo**, entrambi leggono il vecchio stato e sovrascrivono le modifiche l'uno dell'altro, corrompendo l'infrastruttura!

### ✅ La Soluzione: Remote State Backend con Distributed Locking e Encryption at Rest

```mermaid
flowchart LR
    DevA["Sviluppatore A\n(terraform plan)"]
    CICD["GitOps CI/CD Pipeline\n(terraform apply)"]

    subgraph Remote_Backend["Remote State Backend (es. AWS S3 / GCS / Consul / Postgres)"]
        Lock[("1. State Lock Table\n(DynamoDB / GCS Lock)\nMutex Distribuito:\nSolo 1 processo alla volta!")]
        Bucket[("2. Encrypted State Store\n(S3 Bucket + KMS Encryption\n+ Object Versioning attivo!)")]
    end

    CICD == "1. Acquisisce Lock (ID: 8f9a...)" ==> Lock
    CICD == "2. Legge & Aggiorna tfstate\n(Cifrato AES-256 KMS)" ==> Bucket
    DevA -. "3. Tenta operazione simultanea ->\n⏳ Attende o Riceve Error: State Locked!" .-> Lock
```

Configurando un blocco `backend` dentro `terraform {}`:
1. **Condivisione Automatica**: Prima di ogni `plan` o `apply`, Terraform scarica in memoria l'ultima versione di `tfstate` dal bucket remoto (senza mai salvarla su disco locale!).
2. **State Locking Atomico**: Prima di iniziare, Terraform acquisisce un **Lock distribuito**. Se un collega o un'altra pipeline tenta di lanciare `apply` mentre il tuo è in corso, Terraform lo blocca dicendogli *chi* detiene il lock e da quando!
3. **Object Versioning per Disaster Recovery**: Abilitando il *Versioning* sul bucket S3/GCS dello stato, se un'operazione corrompe lo stato puoi ripristinare la versione di 5 minuti prima in 1 clic.

---

## 4. Drift Detection e Auto-Healing: Cosa Succede se Qualcuno Modifica le Risorse Fuori da Terraform?

Il **Configuration Drift** si verifica quando qualcuno modifica o cancella manualmente una risorsa gestita da Terraform (ad esempio eseguendo `docker rm -f <container>` a mano o modificando una porta dalla console web AWS).

Come reagisce Terraform durante il successivo **`terraform plan`**?

```mermaid
sequenceDiagram
    participant Code as 1. Codice HCL (.tf)
    participant State as 2. terraform.tfstate
    participant Real as 3. Infrastruttura Reale (API)

    Note over Real: Qualcuno uccide manualmente il container "api" fuori da Terraform!
    Code->>State: terraform plan (Fase 1: Legge che "api" dovrebbe avere ID=9a2f...)
    State->>Real: Fase 2 (Refresh): Chiede all'API "Come sta il container ID=9a2f?"
    Real-->>State: Risposta API: "404 Not Found! Quel container non esiste più!"
    State->>Code: Fase 3 (Diff): Nel codice HCL "api" è richiesto, ma nel mondo reale non c'è!
    Note over Code,Real: Risultato del Plan: "+ create docker_container.api" (Auto-Healing!)
```

* **`terraform plan -refresh-only`**: Comando utilissimo in produzione per **rilevare il Drift senza modificare alcuna risorsa reale**: ti mostra semplicemente se qualcuno ha toccato manualmente qualcosa sul cloud rispetto all'ultimo `terraform apply`!

---

## 5. Portare Risorse Preesistenti Sotto il Controllo di Terraform: Il Blocco Dichiarativo `import {}`

Cosa fai se in azienda esistono già 20 server o container creati a mano anni fa e vuoi iniziare a gestirli con Terraform **senza spegnerli né ricrearli**?

Nelle versioni moderne di Terraform ($\ge 1.5$), non serve più usare solo il vecchio comando imperativo `terraform import`: puoi usare il blocco dichiarativo **`import {}`** (che può persino generare il codice HCL per te!):

```hcl
# 1. Dichiari quale oggetto reale esistente (id) vuoi importare e a quale blocco resource associarlo:
import {
  id = "id-reale-della-risorsa-esistente"
  to = docker_network.legacy_net
}

# 2. Scrivi (o fai generare a Terraform con: terraform plan -generate-config-out=generated.tf)
#    il blocco resource corrispondente:
resource "docker_network" "legacy_net" {
  name   = "rete-creata-a-mano"
  driver = "bridge"
}
```
Quando esegui `terraform plan` e `terraform apply`, Terraform **importa la risorsa esistente nel file `terraform.tfstate` a caldo, con zero downtime e zero distruzioni**!
