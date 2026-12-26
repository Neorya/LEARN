# Capitolo 02 — Core Workflow, Uso Fuori dal Core Workflow e Debugging CLI

> **Domini Ufficiali Coperti:**
> - **Dominio 4:** Use Terraform outside of core workflow
> - **Dominio 6:** Use the core Terraform workflow

---

## 1. Il Core Terraform Workflow (Dominio 6)

HashiCorp definisce il **Core Terraform Workflow** in tre fasi fondamentali (più la fase opzionale di `Destroy`):

```text
   +---------+         +---------+         +---------+         +-----------+
   |  WRITE  | ------> |  PLAN   | ------> |  APPLY  | ------> | (DESTROY) |
   +---------+         +---------+         +---------+         +-----------+
   Scrivi HCL          Calcola diff        Applica sul         Rimuove le
   (init, fmt,         (refresh state      cloud e aggiorna    risorse nello
   validate)           + execution plan)   terraform.tfstate   state file
```

### 1.1 Come Funziona Internamente il Grafo delle Dipendenze (DAG)
Prima di eseguire qualsiasi chiamata API di modifica, Terraform Core analizza tutti i file `.tf` nella directory corrente e costruisce un **DAG (Directed Acyclic Graph)** — un grafo diretto aciclico che rappresenta ogni risorsa, data source, provider, modulo e output come un nodo, e le loro dipendenze come archi.

- **Dipendenze Implicite (Preferite):** Quando la risorsa `B` referenzia un attributo della risorsa `A` (es. `vpc_id = aws_vpc.main.id`), Terraform crea automaticamente un arco `B -> A`. `A` viene creata **prima** di `B` e distrutta **dopo** `B`.
- **Dipendenze Esplicite (`depends_on`):** Quando esiste una dipendenza logica o comportamentale invisibile nel codice (es. una policy IAM che deve essere attiva prima che una EC2 si avvii e legga da S3), si usa `depends_on = [aws_iam_role_policy.app]`.
- **Parallelismo:** I nodi indipendenti nel DAG vengono eseguiti **in parallelo** (default: `-parallelism=10` operazioni concorrenti).
- **Ispezione del DAG:** Il comando `terraform graph` esporta il grafo in formato DOT (visualizzabile con Graphviz):
  ```bash
  terraform graph | dot -Tsvg > graph.svg
  ```

---

## 2. I Comandi del Core Workflow in Dettaglio

### 2.1 `terraform init`
Prepara la working directory eseguendo **tre operazioni** in sequenza:
1. Inizializza la configurazione del **Backend** (locale o remoto) e prepara il collegamento allo state.
2. Scarica/installa tutti i **Child Modules** referenziati (in `.terraform/modules/`).
3. Scarica/installa tutti i **Provider Plugins** (in `.terraform/providers/`) rispettando `.terraform.lock.hcl` o creandolo se assente.

> **Importante:** `terraform init` è **idempotente** (può essere rieseguito in sicurezza quante volte vuoi) e **non modifica mai** l'infrastruttura reale né crea risorse.

**Flag fondamentali per l'esame:**
```bash
# Inizializzazione standard
terraform init

# Aggiorna moduli e provider alle ultime versioni consentite dai vincoli in required_providers
# e aggiorna .terraform.lock.hcl
terraform init -upgrade

# Riconfigura il backend IGNORANDO qualsiasi stato esistente (nessuna migrazione dello state)
terraform init -reconfigure

# Cambia backend MIGRANDO lo state file esistente dal vecchio backend al nuovo
terraform init -migrate-state

# Utile in CI per eseguire terraform validate senza accesso al backend remoto
terraform init -backend=false
```

### 2.2 `terraform fmt` (Formatting)
Riscrive i file `.tf` e `.tfvars` secondo lo stile canonico HCL (indentazione 2 spazi, allineamento degli `=`). È un comando puramente estetico/stilistico: non controlla errori di logica né contatta i provider.

```bash
# Formatta i file nella directory corrente
terraform fmt

# Formatta ricorsivamente tutte le sottodirectory (es. moduli locali)
terraform fmt -recursive

# Modalità CI/CD: NON modifica i file, restituisce exit code 0 se formattati, 3 se servono modifiche
terraform fmt -check

# Mostra le differenze riga per riga di cosa verrebbe modificato
terraform fmt -diff -check -recursive
```

### 2.3 `terraform validate`
Verifica che la configurazione sia **sintatticamente valida e internamente coerente** (tipi degli argomenti, nomi dei riferimenti, attributi obbligatori dei provider, assenza di cicli nelle dipendenze).
- **Richiede `terraform init`** prima di funzionare (perché legge gli schemi dei provider scaricati).
- **NON accede al backend remoto, NON legge lo state file e NON contatta le API cloud.**
- Può restituire output strutturato con `terraform validate -json`.

### 2.4 `terraform plan`
Crea un **Execution Plan** confrontando 3 fonti di verità:
1. **Configurazione desiderata** (file `.tf` + variabili).
2. **State file corrente** (`terraform.tfstate`).
3. **Infrastruttura reale** (interrogata tramite API durante la fase di *in-memory refresh*, a meno che non si passi `-refresh=false`).

**Simboli dell'output di `plan`:**
- `+` create (crea una nuova risorsa)
- `-` destroy (distrugge una risorsa esistente)
- `~` update in-place (modifica la risorsa senza distruggerla)
- `-/+` destroy and then create replacement (forza ricreazione perché un attributo immutabile è cambiato)
- `+/-` create and then destroy replacement (ricreazione con `lifecycle { create_before_destroy = true }`)
- `<=` read (data source letta durante l'apply)

**Flag essenziali di `terraform plan`:**
```bash
# Salva il piano binario su disco per garantire che apply esegua ESATTAMENTE quel piano
terraform plan -out=tfplan

# Mostra il piano di distruzione senza eseguire ancora nulla (equivalente a plan per destroy)
terraform plan -destroy -out=destroy.tfplan

# Controlla SOLO il drift reale rispetto allo state senza proporre modifiche alle risorse
terraform plan -refresh-only

# Salta la fase di refresh sulle API cloud (più veloce, usa solo lo state locale; rischioso se c'è drift!)
terraform plan -refresh=false

# Pianifica la sostituzione forzata di una specifica risorsa (sostituisce il vecchio `terraform taint`)
terraform plan -replace="aws_instance.web[0]"

# Limita l'operazione a una singola risorsa e alle sue dipendenze (SOLO emergenze/debugging!)
terraform plan -target="module.network.aws_vpc.main"

# Utile in CI/CD: exit code 0 = no changes, 1 = errore, 2 = changes presenti
terraform plan -detailed-exitcode
```

> **Attenzione al file `tfplan`:** Il file generato da `-out=tfplan` è un archivio binario che **contiene i valori risolti di tutte le variabili e degli attributi, inclusi i segreti in chiaro**! Non va mai committato in Git e va eliminato subito dopo l'apply. Per ispezionarlo in formato leggibile si usa `terraform show tfplan` o `terraform show -json tfplan`.

### 2.5 `terraform apply`
Applica le modifiche necessarie per raggiungere lo stato desiderato e aggiorna lo state file.

```bash
# Flusso interattivo: genera un plan e chiede conferma ("yes")
terraform apply

# Applica un plan file salvato in precedenza: NON chiede conferma interattiva
# e NON ricalcola il plan (garantisce coerenza al 100% in CI/CD!)
terraform apply tfplan

# Salta la richiesta di conferma interattiva (usato in automazione/lab, rischioso in prod senza plan salvato)
terraform apply -auto-approve

# Forza la sostituzione (destroy + create) di una risorsa specifica in modo sicuro e trasparente
terraform apply -replace="aws_instance.web"

# Aggiorna lo state file per riflettere il drift rilevato senza modificare l'infrastruttura reale
terraform apply -refresh-only
```

### 2.6 `terraform destroy`
Distrugge **tutte** le risorse gestite nello state file del workspace corrente (seguendo l'ordine inverso del DAG).
- `terraform destroy` è tecnicamente un alias comodo per `terraform apply -destroy`.
- Prima di distruggere in produzione, la best practice è generare prima il piano con `terraform plan -destroy -out=destroy.tfplan`, revisionarlo e applicarlo con `terraform apply destroy.tfplan`.

---

## 3. Uso di Terraform Fuori dal Core Workflow (Dominio 4)

Nella pratica quotidiana (e in una quota molto alta delle domande dell'esame 003), è necessario eseguire operazioni che esulano dal normale ciclo `Write -> Plan -> Apply`: importare risorse preesistenti, manipolare lo state, forzare sostituzioni, riallineare drift e fare debugging profondo.

### 3.1 Importare Risorse Esistenti: CLI vs Blocco Dichiarativo `import` (Terraform 1.5+)

Quando una risorsa è stata creata manualmente via console o con un altro tool e vuoi portarla sotto gestione Terraform **senza distruggerla**, usi l'**import**.

#### Metodo 1: Comando CLI `terraform import` (Legacy / Imperativo)
1. Scrivi prima manualmente il blocco `resource` corrispondente nel file `.tf`.
2. Esegui il comando imperativo:
   ```bash
   terraform import aws_s3_bucket.legacy my-existing-bucket-name
   ```
3. **Limiti del metodo CLI:**
   - Modifica **immediatamente** lo state file senza fase di `plan` o anteprima.
   - Non genera codice HCL: devi scrivere manualmente la risorsa e poi iterare `terraform plan` finché non ottieni `No changes`.
   - Importa una sola risorsa alla volta.

#### Metodo 2: Blocco Dichiarativo `import` + Generazione Codice (Terraform 1.5+ — Raccomandato!)
A partire da Terraform 1.5, l'import è diventato **plan-driven, dichiarativo e versionabile in Git**:

```hcl
# imports.tf
import {
  to = aws_s3_bucket.legacy
  id = "my-existing-bucket-name"
}

# Supporta anche for_each (Terraform 1.7+) per import massivi!
```

E puoi addirittura far **generare automaticamente il codice HCL** a Terraform:
```bash
# Genera automaticamente il file generated.tf con la configurazione HCL della risorsa importata!
terraform plan -generate-config-out=generated.tf

# Dopo aver revisionato generated.tf e verificato il plan ("1 to import, 0 to add, 0 to change, 0 to destroy"):
terraform apply
```
Una volta completato l'import nell'apply, il blocco `import { ... }` può essere rimosso (è idempotente: se la risorsa è già nello state, viene ignorato) oppure lasciato temporaneamente per documentazione.

### 3.2 Manipolazione dello State: `terraform state` Subcommands

**REGOLA D'ORO:** Non modificare **MAI** manualmente il file `terraform.tfstate` con un editor di testo (rischi di corrompere JSON, `serial` e dipendenze). Usa sempre i subcommand `terraform state`, che creano automaticamente un backup locale (`terraform.tfstate.backup`) e rispettano lo state locking sul backend remoto.

| Comando | Cosa fa | Modifica Infrastruttura Reale? | Caso d'Uso Tipico |
| :--- | :--- | :---: | :--- |
| `terraform state list` | Elenca gli indirizzi di tutte le risorse tracciate nello state (supporta filtri). | No | Audit rapido delle risorse gestite. |
| `terraform state show <ADDR>` | Mostra tutti gli attributi dettagliati di una singola risorsa nello state. | No | Ispezionare ID, ARN, IP o configurazione salvata. |
| `terraform state mv <SRC> <DST>` | Rinomina o sposta una risorsa nello state (es. dentro un modulo) **senza distruggerla**. | **No** | Refactoring (oggi preferito il blocco dichiarativo `moved` in HCL!). |
| `terraform state rm <ADDR>` | Rimuove la risorsa dallo state file ("dimentica" la risorsa). | **No** | Abbandonare la gestione Terraform di una risorsa che deve continuare a esistere nel cloud. |
| `terraform state pull` | Scarica lo state remoto e lo stampa su `stdout` in formato JSON. | No | Backup manuale o ispezione con `jq`. |
| `terraform state push <FILE>` | Carica forzatamente uno state locale sul backend remoto (estrema cautela!). | No | Disaster recovery dopo corruzione dello state. |
| `terraform state replace-provider <OLD> <NEW>` | Aggiorna il riferimento del provider nello state (es. migrazione da community a partner). | No | Cambio namespace di un provider. |

**Esempi pratici:**
```bash
# Elenca tutte le risorse nel modulo network
terraform state list module.network

# Mostra gli attributi di una risorsa specifica (attenzione agli apici per chiavi for_each!)
terraform state show 'aws_instance.app["web-1"]'

# Sposta una risorsa dentro un modulo senza ricrearla
terraform state mv aws_s3_bucket.logs module.logging.aws_s3_bucket.logs

# Rimuovi una risorsa dallo state (la risorsa resta viva su AWS!)
terraform state rm aws_db_instance.critical_prod

# Scarica lo state remoto e ispeziona serial e lineage
terraform state pull | jq '{version, serial, lineage}'
```

### 3.3 `terraform taint` (Deprecato!) vs `terraform apply -replace`

In passato, se una VM era corrotta e volevi forzarne la ricreazione al prossimo apply, eseguivi `terraform taint <ADDR>` (e `terraform untaint <ADDR>` per annullare).

**Perché `terraform taint` è stato DEPRECATO (da Terraform 0.15.2+):**
1. Modificava direttamente lo state file marcando la risorsa come *tainted* senza mostrare un plan.
2. In un team collaborativo, un altro collega poteva eseguire un `apply` e distruggere inaspettatamente la risorsa marcata da te!

**Metodo moderno raccomandato (e risposta corretta all'esame 003):**
Usa il flag **`-replace`** direttamente su `plan` e `apply`:
```bash
# Verifica prima cosa comporta sostituire la risorsa (es. eventuali dipendenze impattate)
terraform plan -replace="aws_instance.web"

# Esegui la sostituzione in un'unica operazione sicura e visibile nel plan
terraform apply -replace="aws_instance.web"
```
> **Nota:** `-replace` non altera lo state prima dell'apply e rispetta `lifecycle { create_before_destroy = true }` se configurato!

### 3.4 `terraform refresh` (Deprecato!) vs `terraform apply -refresh-only`

In passato, `terraform refresh` interrogava le API reali e **sovrascriveva immediatamente** lo state file senza chiedere conferma. Se le credenziali erano errate o un'API restituiva temporaneamente vuoto, `terraform refresh` poteva **cancellare l'intero state file** in un secondo!

**Metodo moderno raccomandato (Terraform 0.15.4+):**
```bash
# Passo 1: Ispeziona in sicurezza quali differenze (drift) verrebbero aggiornate nello state
terraform plan -refresh-only

# Passo 2: Conferma interattivamente l'aggiornamento del solo state file (NON modifica risorse cloud!)
terraform apply -refresh-only
```

---

## 4. Debugging Avanzato e Logging (`TF_LOG`)

Quando un provider si blocca, restituisce errori API oscuri o Terraform Core ha un comportamento anomalo, puoi abilitare i log dettagliati tramite variabili d'ambiente.

### 4.1 Livelli di Log (`TF_LOG`)
In ordine dal **più verboso** al **meno verboso**:
1. **`TRACE`** *(massima verbosità — consigliato per bug report; include ogni chiamata gRPC e payload HTTP!)*
2. **`DEBUG`**
3. **`INFO`**
4. **`WARN`**
5. **`ERROR`**
6. **`JSON`** *(formato strutturato JSON equivalente a livello TRACE)*
7. **`OFF`** *(disabilita il logging)*

> **Attenzione sicurezza:** I log a livello `TRACE` e `DEBUG` possono contenere token API, credenziali o segreti in chiaro. Non allegarli mai a ticket pubblici senza sanitizzarli!

### 4.2 Separare i Log di Core e Provider e Salvarli su File
A partire da Terraform 0.15+, puoi controllare indipendentemente la verbosità del Core rispetto ai Provider (fondamentale per non annegare nel rumore):

```bash
# Abilita log TRACE solo per il provider e WARN per Terraform Core
export TF_LOG_CORE=WARN
export TF_LOG_PROVIDER=TRACE

# Salva i log in un file specifico invece di inondare stderr
export TF_LOG_PATH="./terraform-debug.log"

terraform plan

# Disabilita tutto al termine del debugging
unset TF_LOG TF_LOG_CORE TF_LOG_PROVIDER TF_LOG_PATH
```

### 4.3 `crash.log`
Se Terraform Core o un provider subisce un **panic** (errore interno imprevisto di Go), Terraform genera automaticamente un file **`crash.log`** nella working directory contenente lo stack trace e il contesto del crash, pensato per essere allegato a una issue su GitHub (dopo aver rimosso eventuali dati sensibili).

---

## 5. Trappole d'Esame (Exam Traps — Domini 4, 6)

1. **"Eseguire `terraform state rm aws_instance.web` distrugge l'istanza EC2 su AWS."** -> **FALSO!** Rimuove **solo** il record dallo state file. La risorsa continua a esistere su AWS (diventa *unmanaged*).
2. **"Qual è il comando raccomandato per forzare la ricreazione di una risorsa esistente in Terraform 1.x?"** -> `terraform apply -replace=<ADDR>` (o `terraform plan -replace=<ADDR>`). `terraform taint` è deprecato!
3. **"Qual è il modo sicuro e raccomandato per sincronizzare lo state con modifiche manuali fatte sulla console cloud senza toccare le risorse?"** -> `terraform apply -refresh-only` (dopo `terraform plan -refresh-only`). `terraform refresh` è deprecato!
4. **"`terraform validate` verifica anche che le credenziali AWS siano valide e che le risorse esistano nel cloud."** -> **FALSO!** `terraform validate` è completamente locale/offline (non accede allo state né alle API remote), ma richiede che `terraform init` sia stato eseguito.
5. **"`terraform fmt` trova errori di sintassi o tipi di variabili errati."** -> **FALSO!** `terraform fmt` sistema solo la formattazione/stile canonico del codice HCL.
6. **"Se esegui `terraform apply tfplan` (passando un plan salvato), Terraform chiede comunque di digitare `yes`?"** -> **FALSO!** Applicare un plan file salvato esegue l'apply **senza prompt interattivo** e senza ricalcolare il plan.
7. **"Quale livello di `TF_LOG` fornisce il massimo dettaglio diagnostico?"** -> **`TRACE`** (non `DEBUG`!).
8. **"Il comando `terraform import` CLI genera automaticamente il codice HCL nel file `.tf`?"** -> **FALSO!** Solo il blocco dichiarativo `import { ... }` (Terraform 1.5+) usato con `terraform plan -generate-config-out=file.tf` genera automaticamente il codice HCL.
9. **"Qual è la differenza tra `terraform init -reconfigure` e `terraform init -migrate-state`?"** -> `-migrate-state` copia lo state esistente dal vecchio backend al nuovo; `-reconfigure` inizializza il nuovo backend ignorando lo state precedente (nessuna copia).
