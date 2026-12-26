# Capitolo 03 — State Management, Backend Remoti, Locking, Workspaces e Segreti

> **Dominio Ufficiale Coperto:**
> - **Dominio 7:** Implement and maintain state

---

## 1. Perché Esiste il State File (`terraform.tfstate`)?

Il file di stato (`terraform.tfstate`) è il cuore operativo di Terraform. Senza stato, Terraform non saprebbe quali risorse reali appartengono alla configurazione corrente. Svolge **4 funzioni essenziali**:

1. **Mapping al Mondo Reale:** Collega gli indirizzi simbolici del tuo codice HCL (es. `aws_vpc.main`) agli ID reali generati dalle API cloud (es. `vpc-0a1b2c3d4e5f67890`).
2. **Tracciamento di Metadati e Dipendenze:** Memorizza dipendenze tra risorse, provider associati e ordine di distruzione. Ad esempio, se rimuovi un blocco `resource` dal file `.tf`, Terraform sa come distruggerlo nel giusto ordine solo grazie alle dipendenze salvate nello state!
3. **Performance (Caching degli Attributi):** In infrastrutture con migliaia di risorse, Terraform può usare gli attributi memorizzati nello state come cache (es. con `-refresh=false` o per ridurre chiamate superflue).
4. **Collaborazione di Team (Syncing):** Quando lo state è archiviato in un **Remote Backend** condiviso con **State Locking**, più ingegneri e pipeline CI/CD lavorano su un'unica fonte di verità sincronizzata senza sovrascriversi a vicenda.

---

## 2. Anatomia Interna di `terraform.tfstate`

Lo state file è un documento **JSON** strutturato. Ecco un esempio realistico annotato:

```json
{
  "version": 4,
  "terraform_version": "1.9.5",
  "serial": 14,
  "lineage": "a8c3f1d2-9b44-4e11-8c7a-2f019d3e5b12",
  "outputs": {
    "db_endpoint": {
      "value": "prod-db.abc123.eu-west-1.rds.amazonaws.com:5432",
      "type": "string",
      "sensitive": false
    }
  },
  "resources": [
    {
      "mode": "managed",
      "type": "random_password",
      "name": "db_pass",
      "provider": "provider[\"registry.terraform.io/hashicorp/random\"]",
      "instances": [
        {
          "schema_version": 3,
          "attributes": {
            "id": "none",
            "length": 24,
            "result": "S3cr3t!P@ssw0rdInPlainText!"
          },
          "sensitive_attributes": [
            [
              { "type": "get_attr", "value": "result" }
            ]
          ]
        }
      ]
    }
  ]
}
```

### Campi Critici da Conoscere per l'Esame
- **`version`**: Versione dello schema del formato state (attualmente `4`).
- **`terraform_version`**: Ultima versione di Terraform che ha scritto questo state.
- **`serial`**: Contatore intero monotonicamente crescente (`1`, `2`, `3`, ...). Viene incrementato a ogni scrittura dello state per prevenire conflitti e sovrascritture accidentali (optimistic concurrency control).
- **`lineage`**: UUID univoco generato alla creazione iniziale dello state. Impedisce di sovrascrivere accidentalmente lo state di un progetto con quello di un altro progetto diverso.
- **`resources`**: Elenco di tutte le risorse `managed` (blocchi `resource`) e `data` (blocchi `data`) con i relativi attributi.
- **CRITICO PER LA SICUREZZA — Dati Sensibili in Chiaro!** Nota il campo `"result": "S3cr3t!P@ssw0rdInPlainText!"` nell'esempio sopra! Anche se una variabile, un attributo di risorsa o un output è marcato `sensitive = true`, **Terraform salva comunque il valore in chiaro (plaintext) dentro `terraform.tfstate`**! Il flag `sensitive = true` si limita a **mascherare l'output nel terminale CLI** (`(sensitive value)`).

---

## 3. Local Backend vs Remote Backends

Un **Backend** definisce **dove viene memorizzato lo state file** (e, per alcuni backend speciali come `remote` / `cloud`, dove vengono eseguite le operazioni Terraform).

### 3.1 Local Backend (Default)
Se non dichiari alcun blocco `backend` o `cloud`, Terraform usa automaticamente il **Local Backend**:
- Salva lo state localmente in `./terraform.tfstate` e il backup precedente in `./terraform.tfstate.backup`.
- **Pro:** Zero setup iniziale, perfetto per test e laboratori individuali.
- **Contro (inadatto per team/produzione):**
  - Nessuna condivisione sicura (MAI committare `terraform.tfstate` su Git!).
  - Nessun locking distribuito tra macchine diverse.
  - Dati sensibili salvati in chiaro sul disco locale dello sviluppatore.

### 3.2 Remote Backends (Best Practice per Team e Produzione)
I backend remoti memorizzano lo state in uno storage centralizzato, cifrato (at-rest e in-transit), versionato e con **State Locking**.

#### 1. Backend AWS S3 (Il più chiesto all'esame!)
```hcl
# backend.tf
terraform {
  backend "s3" {
    bucket         = "my-company-tfstate-prod"
    key            = "network/vpc/terraform.tfstate"
    region         = "eu-west-1"
    encrypt        = true                       # Crittografia at-rest (SSE-S3 o KMS)
    kms_key_id     = "alias/terraform-state"    # Opzionale: chiave KMS dedicata
    dynamodb_table = "terraform-state-locks"    # State Locking classico (Partition Key: LockID String)
    # Nota Terraform 1.10+: supporta anche locking nativo S3 con `use_lockfile = true`!
  }
}
```
> **Attenzione esame 003:** Per il backend `s3`, la crittografia **in-transit** usa HTTPS/TLS, la crittografia **at-rest** si abilita con `encrypt = true` (o bucket default encryption), e lo **state locking** classico richiede una tabella **DynamoDB** con chiave primaria `LockID` di tipo `String` (mentre le versioni più recenti supportano anche il lockfile nativo S3). Abilitare sempre **S3 Versioning** sul bucket per poter recuperare versioni precedenti dello state!

#### 2. Backend Azure Blob Storage (`azurerm`)
```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "sttfstateprod001"
    container_name       = "tfstate"
    key                  = "prod.terraform.tfstate"
  }
}
# Locking nativo integrato tramite Azure Blob Leases! Crittografia nativa Azure Storage.
```

#### 3. Backend Google Cloud Storage (`gcs`)
```hcl
terraform {
  backend "gcs" {
    bucket = "my-gcp-tfstate-bucket"
    prefix = "terraform/prod"
  }
}
# Locking nativo integrato tramite GCS object generation preconditions!
```

#### 4. Backend Consul (`consul`)
Supporta state storage distribuito nel KV store di HashiCorp Consul con locking nativo tramite sessioni Consul.

#### 5. HCP Terraform / Terraform Enterprise (`cloud` block — Enhanced Backend)
```hcl
terraform {
  cloud {
    organization = "acme-corp"

    workspaces {
      name = "networking-prod"
    }
  }
}
```
> **Differenza fondamentale:** I backend come `s3`, `azurerm`, `gcs`, `consul` sono **Standard Backends** (gestiscono solo lo storage e il locking dello state; l'esecuzione avviene sulla tua macchina o CI). Il blocco `cloud` (e il precedente `backend "remote"`) è un **Enhanced Backend** che offre sia state management remoto sia **Remote Execution** su HCP Terraform!

### 3.3 Regole di Configurazione del Blocco `backend`
- **Una configurazione può avere al massimo UN solo blocco `backend` (o un blocco `cloud`).**
- **Nel blocco `backend` NON sono ammesse variabili, locals o interpolazioni!** (Perché il backend viene inizializzato *prima* che Terraform carichi variabili ed espressioni).
- Per parametrizzare un backend tra ambienti diversi, si usa la **Partial Configuration**:
  ```hcl
  terraform {
    backend "s3" {
      encrypt = true
    }
  }
  ```
  Passando i parametri a `terraform init`:
  ```bash
  terraform init \
    -backend-config="bucket=my-tfstate-staging" \
    -backend-config="key=app/terraform.tfstate" \
    -backend-config="region=eu-west-1"
  # Oppure da file dedicato:
  terraform init -backend-config=backend-staging.hcl
  ```
- **Ogni volta che modifichi la configurazione del blocco `backend`**, devi rieseguire `terraform init` (con `-migrate-state` per spostare lo state esistente nel nuovo backend, oppure `-reconfigure` per partire da zero sul nuovo backend).

---

## 4. State Locking e Risoluzione dei Blocchi Orfani

Lo **State Locking** impedisce che due operazioni che scrivono sullo state (es. due `terraform apply` simultanei) corrano in parallelo causando corruzione o race condition.

- **Quando si attiva:** Automaticamente su tutte le operazioni che potrebbero scrivere lo state (`plan`, `apply`, `destroy`, `state mv`, `state rm`, `import`), se supportato dal backend.
- **Se lo state è già bloccato:** Terraform fallisce immediatamente (o attende se specificato `-lock-timeout=5m`) mostrando l'errore `Error acquiring the state lock` insieme al **Lock ID**, utente e timestamp.

### Comandi di Emergenza per il Locking
```bash
# Attende fino a 5 minuti che un altro processo rilasci il lock
terraform apply -lock-timeout=5m

# Forza lo sblocco di un lock orfano (es. dopo un crash improvviso di una pipeline CI)
# VERIFICA PRIMA che nessun altro processo Terraform stia realmente girando!
terraform force-unlock 3f7a2c1b-8d4e-4910-a123-9876543210ab

# Disabilita il locking per una singola operazione (SOLO emergenze/read-only, ALTAMENTE SCONSIGLIATO!)
terraform plan -lock=false
```

> **Attenzione d'esame:** `terraform force-unlock` rimuove solo il lock dello state, **non modifica la tua infrastruttura** e richiede il `LOCK_ID` esatto (non sblocca automaticamente senza ID per evitare errori umani).

---

## 5. Condividere Dati tra Configurazioni: `terraform_remote_state` Data Source

In architetture modulari multi-livello (es. un team gestisce la rete `networking`, un altro gestisce le applicazioni `app`), il progetto `app` può leggere gli **output root-level** pubblicati nello state del progetto `networking` tramite il data source `terraform_remote_state`:

```hcl
# Legge lo state remoto del progetto networking (SOLA LETTURA!)
data "terraform_remote_state" "network" {
  backend = "s3"

  config = {
    bucket = "my-company-tfstate-prod"
    key    = "network/vpc/terraform.tfstate"
    region = "eu-west-1"
  }
}

# Utilizzo degli output esposti dal progetto network
resource "aws_instance" "app" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"
  subnet_id     = data.terraform_remote_state.network.outputs.private_subnet_ids[0]
}
```

### Limitazioni e Considerazioni di Sicurezza (Domanda d'Esame!)
1. **Solo Root-Level Outputs:** `terraform_remote_state` può leggere **esclusivamente** gli `output` definiti nel root module del progetto remoto (non può accedere direttamente alle risorse interne).
2. **Accesso Completo allo State File (Rischio Sicurezza!):** Per leggere anche un solo output, il chiamante deve avere permessi di **lettura sull'intero file `terraform.tfstate` remoto**, che potrebbe contenere password o segreti di altre risorse!
3. **Alternative Best Practice:**
   - Usare **Data Sources nativi del provider** (es. `data "aws_vpc"`, `data "aws_subnet"`, `data "aws_ssm_parameter"`) che interrogano direttamente le API cloud con permessi granulari (least privilege).
   - Usare **HCP Terraform Remote State Sharing** o la risorsa/data source `tfe_outputs` (che espone solo gli output senza dare accesso all'intero file JSON dello state).

---

## 6. CLI Workspaces

I **CLI Workspaces** permettono di associare **più state file indipendenti** alla **stessa directory di configurazione HCL**.

- Ogni configurazione Terraform inizia automaticamente con un workspace chiamato **`default`**.
- Il workspace `default` **non può mai essere eliminato**.
- Con il Local Backend:
  - Il workspace `default` salva lo state in `./terraform.tfstate`.
  - Tutti gli altri workspace (es. `dev`, `staging`) salvano lo state in `./terraform.tfstate.d/<WORKSPACE_NAME>/terraform.tfstate`.
- Con i Remote Backend (es. S3), i workspace usano prefissi separati nello stesso bucket (es. `env:/dev/key`).

### Comandi CLI per i Workspaces
```bash
# Mostra tutti i workspace (quello attivo ha un asterisco *)
terraform workspace list

# Mostra il nome del workspace attualmente selezionato
terraform workspace show

# Crea un nuovo workspace E lo seleziona automaticamente
terraform workspace new staging

# Cambia workspace attivo
terraform workspace select default

# Elimina un workspace (DEVE essere vuoto/distrutto e NON può essere quello attivo né "default")
terraform workspace delete staging
# (Esiste -force per forzare l'eliminazione anche con risorse nello state, ma lascia risorse orfane nel cloud!)
```

### Usare `terraform.workspace` dentro HCL
```hcl
locals {
  instance_type_by_env = {
    default = "t3.micro"
    staging = "t3.small"
    prod    = "t3.large"
  }

  current_instance_type = lookup(local.instance_type_by_env, terraform.workspace, "t3.micro")
}

resource "aws_instance" "web" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = local.current_instance_type

  tags = {
    Name        = "web-${terraform.workspace}"
    Environment = terraform.workspace
  }
}
```

### Quando Usare CLI Workspaces e Quando NO? (Domanda Classica d'Esame!)
- **Quando SÌ:** Per creare ambienti temporanei o copie parallele **identiche nella struttura** per testare un branch feature senza toccare l'ambiente principale, mantenendo le stesse credenziali e lo stesso backend.
- **Quando NO (Limitazioni di Isolamento):** HashiCorp sconsiglia i CLI Workspaces come unico meccanismo per separare `dev` e `prod` in azienda, perché:
  - Tutti i CLI Workspaces condividono **lo stesso backend, le stesse credenziali e la stessa configurazione HCL** (rischio di errore umano: applicare in `prod` pensando di essere in `dev`).
  - Non permettono versioni diverse del codice o credenziali/account completamente isolati per ambiente.
- **Soluzioni raccomandate per isolamento forte:** Directory separate con moduli condivisi (es. `envs/dev/`, `envs/prod/` con backend/credenziali diversi) oppure **HCP Terraform Workspaces** (che offrono RBAC, variabili, credenziali e VCS branch completamente isolati per ogni workspace — vedi Capitolo 05).

---

## 7. Secret Management Best Practices

1. **MAI committare segreti in Git:** Aggiungi sempre al `.gitignore`:
   ```gitignore
   .terraform/
   *.tfstate
   *.tfstate.*
   *.tfvars
   *.tfvars.json
   crash.log
   override.tf
   *.tfplan
   ```
   *(Ricorda: NON ignorare `.terraform.lock.hcl`!)*
2. **Proteggi lo State File come un database di segreti:** Usa sempre un Remote Backend con **crittografia at-rest** (KMS/AES-256), **in-transit** (TLS), **versioning**, e **controllo accessi IAM rigoroso (least privilege)**.
3. **Usa un Secrets Manager esterno:** Recupera segreti dinamicamente a runtime da **HashiCorp Vault**, **AWS Secrets Manager**, **Azure Key Vault** o **GCP Secret Manager** tramite data source o provider dedicati (es. `vault_generic_secret`), evitando di passarli staticamente in file `.tfvars`.
4. **Usa `sensitive = true` su variabili e output:** Impedisce la stampa accidentale nei log CI/CD e nel terminale CLI (ricordando però che **non cifra** il dato dentro `terraform.tfstate`).
5. **Ephemeral Values & Write-Only Arguments (Terraform 1.10+ / 1.11+):** Le versioni più recenti di Terraform hanno introdotto risorse `ephemeral` e argomenti write-only (`*_wo`) che esistono solo in memoria durante `plan`/`apply` e **non vengono mai scritti nello state file** — un'evoluzione importante oltre il classico `sensitive = true`.

---

## 8. Trappole d'Esame (Exam Traps — Dominio 7)

1. **"Impostare `sensitive = true` su una variabile o un output cifra il valore dentro `terraform.tfstate`."** -> **FALSO!** `sensitive = true` nasconde il valore solo nell'output CLI (`(sensitive value)`). Il valore rimane in chiaro nello state file!
2. **"Quale meccanismo garantisce lo state locking nel backend `s3`?"** -> Tradizionalmente **Amazon DynamoDB** (`dynamodb_table`, con chiave primaria `LockID` di tipo `String`). *(In Terraform 1.10+ esiste anche `use_lockfile = true` nativo su S3, ma all'esame 003 DynamoDB resta la risposta canonica standard).*
3. **"Puoi usare una variabile `${var.bucket_name}` all'interno del blocco `backend \"s3\" { ... }`?"** -> **FALSO!** Il blocco `backend` non ammette variabili, locals o funzioni; usa la **partial configuration** (`-backend-config`).
4. **"Dopo aver modificato il blocco `backend` in `main.tf`, basta eseguire `terraform apply` per spostare lo state."** -> **FALSO!** Devi eseguire **`terraform init`** (con `-migrate-state` o `-reconfigure`).
5. **"Il comando `terraform workspace delete default` elimina il workspace di default."** -> **FALSO!** Il workspace `default` non può mai essere eliminato.
6. **"Il data source `terraform_remote_state` può leggere qualsiasi risorsa definita nello state di un altro progetto."** -> **FALSO!** Può accedere **solo ai root-level `output`** esposti dallo state remoto (anche se tecnicamente scarica l'intero file di stato).
7. **"Quali due campi del JSON di `terraform.tfstate` proteggono da sovrascritture accidentali e mescolamenti tra progetti diversi?"** -> **`serial`** (contatore crescente delle versioni) e **`lineage`** (UUID univoco dello state).
8. **"CLI Workspaces e HCP Terraform Workspaces sono esattamente la stessa cosa."** -> **FALSO!** I CLI Workspaces sono solo state file alternativi nella stessa directory locale/backend; gli HCP Terraform Workspaces sono unità complete di gestione con RBAC, variabili, credenziali, cronologia run e connessione VCS indipendenti.
