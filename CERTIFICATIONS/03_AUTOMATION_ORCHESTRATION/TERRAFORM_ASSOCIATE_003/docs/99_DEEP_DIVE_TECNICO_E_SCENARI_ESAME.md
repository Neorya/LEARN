# 99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting

> **Scopo di questo capitolo:** Portare la preparazione per **HashiCorp Certified: Terraform Associate (003)** dal livello "teorico" al livello **operativo e di padronanza d'esame**. Qui trovi gli internals del motore Terraform (gRPC, DAG, state locking), tutte le **matrici decisionali ("Quando usare X vs Y")**, la **referenza CLI completa con exit code e variabili d'ambiente**, gli **edge-case più subdoli dell'esame** e **5 playbook di troubleshooting passo-passo**.

---

## 1. Internals e Architettura di Terraform Core

### 1.1 Plugin Protocol (gRPC v5 / v6) e Ciclo di Vita dei Provider

Terraform Core e ciascun Provider comunicano attraverso **`hashicorp/go-plugin`** su socket IPC locale usando **gRPC** (Terraform Plugin Protocol v5 per SDKv2 e v6 per il moderno Terraform Plugin Framework).

```text
+-------------------------------------------------------------------------+
|                            TERRAFORM CORE                               |
|  1. Loader: legge *.tf, *.tf.json, override.tf, *.tfvars                |
|  2. Graph Builder: costruisce il DAG (risorse, data, moduli, provider)  |
|  3. Graph Walker: attraversa i nodi in parallelo (-parallelism=10)      |
+------------------------------------+------------------------------------+
                                     |
          Avvia sottoprocesso binario: .terraform/providers/.../terraform-provider-*
          Handshake gRPC (magic cookie + versione protocollo v5/v6)
                                     |
          +--------------------------+--------------------------+
          |  Chiamate RPC in sequenza durante Plan / Apply:     |
          |  1. GetProviderSchema()    -> scarica schema tipi   |
          |  2. ConfigureProvider()    -> auth (IAM/OIDC/env)   |
          |  3. ReadResource()         -> refresh stato reale   |
          |  4. PlanResourceChange()   -> calcola diff / force  |
          |  5. ApplyResourceChange()  -> CRUD effettivo API    |
          +--------------------------+--------------------------+
                                     v
                         [ Cloud / SaaS / Local API ]
```

**Dettagli chiave per l'esame e il troubleshooting:**
- **`UpgradeResourceState`**: Se aggiorni un provider a una versione più recente il cui schema di una risorsa è cambiato (`schema_version` incrementato nello state), il provider esegue automaticamente una migrazione in memoria dello state tramite questa RPC prima di `ReadResource()`.
- **Concorrenza (`-parallelism=N`)**: Il Graph Walker elabora fino a **10 nodi indipendenti contemporaneamente** (default `10`). Ridurlo (es. `-parallelism=2`) è utile quando un'API cloud applica *rate limiting* aggressivo (HTTP 429).
- **Ordine di distruzione (`ReverseDepthFirst`)**: Durante `terraform destroy`, Terraform percorre il DAG **in senso esattamente inverso** rispetto alla creazione, garantendo che le risorse dipendenti (es. EC2 / Subnet) vengano rimosse prima delle risorse padre (es. VPC).

---

### 1.2 State Locking Flow e Concurrency Control (`serial` & `lineage`)

Quando un backend remoto supporta lo State Locking (es. S3 + DynamoDB, Azure Blob Lease, GCS, HCP Terraform), ogni operazione di scrittura segue questo protocollo rigoroso:

```text
  [ Terraform CLI / CI ]          [ Lock Store (es. DynamoDB) ]          [ State Store (es. S3) ]
            |                                   |                                   |
            |-- 1. PutItem(LockID, Who, Info) ->|                                   |
            |      (Condition: attribute_not_exists(LockID))                        |
            |<-- 2. Lock Acquired (OK) ---------|                                   |
            |                                   |                                   |
            |-- 3. GetObject(terraform.tfstate) ----------------------------------->|
            |<-- 4. JSON State (serial=14, lineage="a8c3...") ----------------------|
            |                                   |                                   |
            |   [ 5. Refresh + Plan + Apply su API Cloud ]                          |
            |                                   |                                   |
            |-- 6. PutObject(new state: serial=15, stessa lineage) ---------------->|
            |<-- 7. 200 OK (S3 Versioning salva vecchia versione) ------------------|
            |                                   |                                   |
            |-- 8. DeleteItem(LockID) --------->|                                   |
            |<-- 9. Lock Released --------------|                                   |
```

**Cosa succede in caso di anomalia:**
- Se un secondo operatore lancia `terraform apply` tra i passi 2 e 8, il passo 1 fallisce immediatamente con `Error acquiring the state lock` (a meno di usare `-lock-timeout=5m`, che ritenta periodicamente fino al timeout).
- Se il processo al passo 5 viene ucciso brutalmente (`SIGKILL` / crash runner CI), il passo 8 non viene eseguito -> **Lock Orfano** -> serve `terraform force-unlock <LOCK_ID>` (dopo aver verificato che nessun processo sia davvero attivo!).
- **Protezione `serial` / `lineage`**: Se qualcuno tenta `terraform state push` con un `serial` inferiore o una `lineage` diversa da quella sul backend remoto, Terraform **rifiuta l'operazione** per impedire la perdita di stato (a meno del flag distruttivo `-force`, da usare solo in disaster recovery controllato).

---

### 1.3 Anatomia di `.terraform.lock.hcl` e Mirror per Ambienti Air-Gapped

Un file `.terraform.lock.hcl` reale ha questa struttura:

```hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/aws" {
  version     = "5.46.0"
  constraints = "~> 5.40"
  hashes = [
    "h1:aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789+/abcd=",
    "zh:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  ]
}
```

- **`h1:` (Hash v1)**: Calcolato sul **contenuto estratto** del pacchetto provider per una specifica combinazione OS/Architettura (es. `darwin_arm64`).
- **`zh:` (Zip Hash)**: Calcolato sul file `.zip` ufficiale distribuito dal Terraform Registry (include tutti gli hash delle piattaforme ufficiali solo quando scaricato direttamente dal Registry, NON se scaricato da mirror locale!).
- **Trappola multi-piattaforma**: Se sviluppi su macOS (`darwin_arm64`) usando un mirror locale o una plugin cache, `.terraform.lock.hcl` potrebbe contenere solo l'hash `h1:` per macOS. Quando la pipeline CI gira su Linux (`linux_amd64`), `terraform init` fallirà! Soluzione ufficiale:
  ```bash
  terraform providers lock \
    -platform=linux_amd64 \
    -platform=darwin_arm64 \
    -platform=windows_amd64
  ```

#### Configurazione CLI (`~/.terraformrc`) per Ambienti Aziendali / Air-Gapped

```hcl
# ~/.terraformrc (Linux/macOS) o %APPDATA%\terraform.rc (Windows)
plugin_cache_dir = "$HOME/.terraform.d/plugin-cache"

credentials "app.terraform.io" {
  token = "xxxxxx.atlasv1.zzzzzzzzzzzzz"
}

provider_installation {
  # Cerca prima i provider nel mirror locale su filesystem (es. creato con `terraform providers mirror`)
  filesystem_mirror {
    path    = "/opt/terraform/providers"
    include = ["registry.terraform.io/*/*"]
  }
  # Fallback diretto al Registry solo per provider non presenti nel mirror
  direct {
    exclude = ["registry.terraform.io/internal/*"]
  }
}
```

---

### 1.4 Pipeline Interna di un Run su HCP Terraform (Ex Terraform Cloud)

```text
  [ VCS Push / PR ]  oppure  [ CLI `terraform apply` ]  oppure  [ API / Run Trigger ]
          |
          v
  +------------------+     (Se PR: si ferma qui come SPECULATIVE PLAN!)
  |  1. PRE-PLAN     | --> Run Tasks (stage: pre-plan)
  |  2. PLAN         | --> Worker remoto / HCP Agent genera tfplan
  +--------+---------+
           |
           v
  +------------------+
  |  3. POST-PLAN    | --> Cost Estimation (delta $/mese)
  |                  | --> Run Tasks (stage: post-plan: Snyk, Checkov, Infracost)
  |                  | --> Policy Checks: Sentinel (advisory / soft / hard) & OPA
  +--------+---------+
           |  (Tutti i check passati o soft-mandatory overridden)
           v
  +------------------+
  |  4. CONFIRMATION | --> Auto Apply (immediato) oppure Manual Apply (approvazione UI)
  +--------+---------+
           |
           v
  +------------------+
  |  5. PRE-APPLY    | --> Run Tasks (stage: pre-apply)
  |  6. APPLY        | --> Applica modifiche + salva nuova State Version cifrata
  |  7. POST-APPLY   | --> Run Tasks (stage: post-apply) + attiva Run Triggers downstream
  +------------------+
```

---

## 2. Matrici Decisionali ("Quando Usare X vs Y")

### 2.1 Iterazione e Condizionali: `count` vs `for_each` vs `dynamic`

| Criterio | `count` | `for_each` | `dynamic` |
| :--- | :--- | :--- | :--- |
| **Livello** | Meta-argument su `resource` / `module` / `data` | Meta-argument su `resource` / `module` / `data` | Blocco interno dentro una `resource` / `data` |
| **Input accettato** | Intero (`number`) noto a `plan` time | `map(...)` o `set(string)` (MAI `list` diretta -> usa `toset()`) | Qualsiasi collezione (`list`, `set`, `map`) |
| **Indirizzo nello state** | Posizionale: `res[0]`, `res[1]` | Nominale: `res["chiave"]` | Nessun indirizzo separato (fa parte della risorsa padre) |
| **Rimozione di un elemento** | **Shift distruttivo** sugli indici successivi | Distrugge **solo** l'istanza della chiave rimossa | Aggiorna in-place (o ricrea secondo schema) la risorsa padre |
| **Quando usarlo** | Toggle booleano (`var.enabled ? 1 : 0`) o N risorse identiche | **Sempre** per collezioni di risorse distinte/nominali | Generare blocchi annidati ripetibili (es. `ingress`, `tag`) in moduli riutilizzabili |

### 2.2 Refactoring e State Surgery: Imperativo vs Dichiarativo

| Operazione | Approccio Imperativo (CLI) | Approccio Dichiarativo (HCL — Raccomandato in Team) | Note d'Esame |
| :--- | :--- | :--- | :--- |
| **Rinominare / spostare risorsa nello state** | `terraform state mv SRC DST` | Blocco `moved { from = ... to = ... }` (TF 1.1+) | `moved` è versionato in Git, visibile nel `plan` e funziona in CI/CD senza accesso manuale allo state. |
| **Importare risorsa esistente** | `terraform import ADDR ID` | Blocco `import { to = ... id = ... }` (TF 1.5+) | Il blocco `import` è plan-driven e supporta `-generate-config-out=file.tf` (e `for_each` da TF 1.7+). |
| **Dimenticare risorsa senza distruggerla** | `terraform state rm ADDR` | Blocco `removed { from = ... lifecycle { destroy = false } }` (TF 1.7+) | Nessuno dei due distrugge la risorsa nel cloud (se `destroy = false`). |
| **Forzare ricreazione risorsa** | `terraform taint` (**DEPRECATO!**) | `terraform apply -replace="ADDR"` oppure `lifecycle { replace_triggered_by = [...] }` | `-replace` è il sostituto ufficiale di `taint`; `replace_triggered_by` lega la ricreazione a un'altra risorsa/attributo. |
| **Riallineare drift nel solo state** | `terraform refresh` (**DEPRECATO!**) | `terraform apply -refresh-only` | `-refresh-only` mostra sempre l'anteprima prima di modificare lo state. |

### 2.3 Condivisione Dati tra Stack: `terraform_remote_state` vs Data Sources Nativi vs `tfe_outputs`

| Meccanismo | Come Funziona | Sicurezza (Least Privilege) | Accoppiamento | Quando Sceglierlo |
| :--- | :--- | :--- | :--- | :--- |
| **`data "terraform_remote_state"`** | Scarica l'intero file JSON dello state remoto e legge solo i **root-level outputs**. | **Bassa:** richiede permessi di lettura sull'intero state (che può contenere segreti!). | Alto (dipende da backend, bucket e key esatti). | Solo quando i dati non esistono nelle API cloud o in ambienti semplici/omogenei. |
| **Native Provider Data Sources** (es. `data "aws_vpc"`, `data "aws_ssm_parameter"`) | Interroga direttamente le API cloud / SSM / Consul per tag o nome. | **Alta:** permessi IAM granulari solo sulla specifica risorsa/parametro. | Basso (disaccoppiato da come è stato creato l'oggetto). | **Best practice generale** in architetture multi-team su cloud pubblico. |
| **HCP Terraform `tfe_outputs`** | Legge solo gli output autorizzati tramite API HCP Terraform (Remote State Sharing). | **Alta:** non espone mai l'intero file JSON dello state al chiamante. | Medio (richiede HCP Terraform). | **Best practice** se usi HCP Terraform / Terraform Enterprise. |

### 2.4 Provisioners ("Last Resort") vs Alternative Native

All'esame 003 è frequente una domanda sui **Provisioners** (`local-exec`, `remote-exec`, `file`). HashiCorp li classifica ufficialmente come **"Last Resort"** (ultima risorsa):

| Aspetto | Provisioners (`local-exec`, `remote-exec`, `file`) | Alternative Raccomandate |
| :--- | :--- | :--- |
| **Modellazione nello state** | Terraform **non può modellare né verificare** il risultato di uno script arbitrario (perde dichiaratività e idempotenza). | **`user_data` / `cloud-init`** per bootstrap VM; **Packer** per immagini immutabili (AMI/VHD); **Ansible** per configuration management. |
| **Quando girano** | Default: **creation-time** (solo alla creazione della risorsa). Con `when = destroy`: **destroy-time** (prima della distruzione). | Gestiti nativamente dal ciclo di vita del provider o da pipeline dedicate. |
| **Se un creation-time provisioner fallisce** | La risorsa viene marcata come **tainted** nello state! Al prossimo `apply`, Terraform la distruggerà e ricreerà (a meno di `on_failure = continue`). | Errori gestiti nativamente con retry/stato coerente. |
| **Riferimento alla risorsa padre** | Nei provisioner si usa l'oggetto speciale **`self`** (es. `self.public_ip`) per evitare dipendenze circolari. | Riferimenti standard tra risorse. |

```hcl
resource "aws_instance" "web" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = "t3.micro"

  # Creation-time provisioner (eseguito sulla macchina che lancia Terraform)
  provisioner "local-exec" {
    command    = "echo ${self.private_ip} >> private_ips.txt"
    on_failure = continue # Default è "fail" (che marca la risorsa come tainted!)
  }

  # Destroy-time provisioner (eseguito PRIMA di distruggere la risorsa)
  provisioner "local-exec" {
    when    = destroy
    command = "echo 'Rimozione istanza ${self.id}' >> audit.log"
  }
}
```
> **Nota d'Esame sui Provisioner:** Per eseguire un provisioner senza legarlo a una risorsa cloud specifica, in passato si usava `null_resource` (provider `hashicorp/null`). Da Terraform 1.4+, la risorsa nativa built-in raccomandata è **`terraform_data`** (non richiede alcun provider esterno!).

---

## 3. Referenza Rapida CLI: Variabili d'Ambiente e Exit Codes (CI/CD)

### 3.1 Variabili d'Ambiente Ufficiali Terraform CLI

| Variabile d'Ambiente | Effetto | Uso Tipico |
| :--- | :--- | :--- |
| **`TF_VAR_<name>`** | Imposta il valore della `variable "<name>"` (priorità 2, sopra `default`, sotto `terraform.tfvars`). | Passare segreti/parametri in CI senza file su disco. |
| **`TF_LOG`** | Livello di log globale: `TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`, `JSON`, `OFF`. | Debugging rapido (`TRACE` = massima verbosità). |
| **`TF_LOG_CORE`** / **`TF_LOG_PROVIDER`** | Livelli di log indipendenti per Terraform Core e per i Provider Plugins. | Isolare errori di un provider (`TF_LOG_PROVIDER=TRACE`, `TF_LOG_CORE=WARN`). |
| **`TF_LOG_PATH`** | Scrive i log nel file specificato invece che su `stderr`. | Analisi post-mortem con `grep`/`jq`. |
| **`TF_IN_AUTOMATION`** | Se impostata a qualsiasi valore non vuoto (es. `1` o `true`), rimuove i suggerimenti interattivi dall'output CLI. | **Best practice in tutte le pipeline CI/CD.** |
| **`TF_INPUT`** | Impostata a `0` o `false` equivale a passare `-input=false` (impedisce prompt interattivi). | Evitare blocchi infiniti in CI se manca una variabile. |
| **`TF_CLI_ARGS`** / **`TF_CLI_ARGS_<cmd>`** | Aggiunge flag CLI di default a tutti i comandi o a un comando specifico (es. `TF_CLI_ARGS_plan="-parallelism=5"`). | Standardizzare flag aziendali in CI. |
| **`TF_DATA_DIR`** | Cambia il percorso della directory `.terraform/` (default `./.terraform`). | Ambienti con filesystem read-only o multi-run isolati. |
| **`TF_WORKSPACE`** | Seleziona un CLI workspace senza eseguire `terraform workspace select` (usato in automazione). | Pipeline multi-workspace. |
| **`TF_PLUGIN_CACHE_DIR`** | Directory locale di cache dei binari provider per velocizzare `terraform init`. | Ridurre traffico di rete e tempi di build in CI. |

### 3.2 Exit Codes Critici per CI/CD

| Comando | Exit Code `0` | Exit Code `1` | Exit Code `2` | Exit Code `3` |
| :--- | :--- | :--- | :--- | :--- |
| **`terraform fmt -check`** | Tutti i file sono formattati correttamente. | Errore di parsing / I/O. | — | **Uno o più file necessitano formattazione.** |
| **`terraform plan -detailed-exitcode`** | Successo, **nessuna modifica** (no-op / no drift). | **Errore** nel plan. | Successo, **modifiche presenti** (diff non vuoto). | — |
| **`terraform validate`** | Configurazione valida. | Configurazione invalida (errori sintassi/tipi). | — | — |

---

## 4. Edge-Case e Trappole d'Esame Avanzate (Livello 003+)

Queste sono le situazioni sottili che separano un punteggio del 70% da un punteggio > 90%:

1. **`for_each` / `count` con valori "known after apply"**:
   - **Errore:** `The "for_each" map includes keys derived from resource attributes that cannot be determined until apply`.
   - **Causa:** Le chiavi di `for_each` (e il valore numerico di `count`) **devono essere note durante il `plan`**. Se passi un attributo generato solo durante `apply` (es. `aws_subnet.main[*].id`), Terraform non può calcolare il numero di nodi del DAG.
   - **Soluzione:** Usa chiavi statiche note a priori (es. nomi logici dalla variabile `var.subnets` invece degli ID generati dal cloud) oppure applica in due fasi con `-target` (solo come workaround temporaneo).
2. **Chiavi `sensitive` in `for_each`**:
   - **Errore:** `Sensitive values, or values derived from sensitive values, cannot be used as for_each arguments.`
   - **Motivo:** Le chiavi di `for_each` diventano parte degli **indirizzi delle risorse nello state e nell'output di `plan`**, quindi non possono essere mascherate! Se necessario (e solo se la chiave non è davvero un segreto), si usa `nonsensitive()`.
3. **`depends_on` su un `data` source**:
   - **Effetto collaterale subdolo:** Normalmente Terraform legge i `data` source durante la fase di **`plan`**. Se però metti `depends_on` su un `data` source (puntando a una risorsa che ha modifiche pianificate), Terraform **rimanda la lettura del `data` source alla fase di `apply`** (`<= read during apply`), rendendo `(known after apply)` tutti gli attributi che dipendono da quel `data` source!
4. **`nullable = true` (default) vs `default` nelle variabili**:
   - Se una variabile ha `default = "dev"` e `nullable = true` (il default di Terraform), e l'utente passa esplicitamente `env = null`, il valore di `var.env` diventa **`null`** (NON `"dev"`!).
   - Se invece imposti **`nullable = false`**, passare `null` fa scattare il valore di **`default`** (`"dev"`), oppure genera errore se non esiste un `default`.
5. **`prevent_destroy = true` non protegge se elimini il blocco dal `.tf`**:
   - `prevent_destroy` è un attributo della configurazione HCL, **non** un flag persistito nello state file. Se cancelli il blocco `resource` dal file `.tf` ed esegui `apply`, Terraform distruggerà la risorsa senza errori!
6. **`create_before_destroy = true` si propaga alle dipendenze**:
   - Se la risorsa `A` ha `create_before_destroy = true` e dipende dalla risorsa `B`, Terraform impone `create_before_destroy` anche su `B` per evitare cicli nel DAG. Inoltre, le risorse con nomi globalmente/regionalmente univoci (es. `aws_security_group` con `name = "web"`) **falliranno** alla creazione del sostituto perché il nome esiste già -> usa sempre **`name_prefix`** invece di `name`!
7. **Blocco `provider` dentro un Child Module**:
   - Un child module con un proprio blocco `provider "aws" { ... }` è considerato un *legacy module* e **impedisce** di usare `count`, `for_each` o `depends_on` sul blocco `module` chiamante!
   - **Soluzione:** Dichiarare `configuration_aliases = [aws.replica]` dentro `required_providers` nel child module e passare il provider dal root module via `providers = { aws.replica = aws.us_east }`.
8. **Override Files (`override.tf` e `*_override.tf`)**:
   - Terraform carica i file `.tf` in ordine alfabetico, ma i file chiamati esattamente `override.tf` o che terminano con `_override.tf` vengono caricati **per ultimi** e eseguono il **merge/sovrascrittura** degli attributi dei blocchi esistenti con lo stesso nome (usati raramente, es. da strumenti di automazione; sconsigliati per codice umano perché riducono la leggibilità).
9. **Provisioner fallito = risorsa *tainted***:
   - Se una risorsa cloud viene creata con successo ma il suo `creation-time` provisioner fallisce (con il default `on_failure = fail`), Terraform lascia la risorsa nel cloud ma la marca come **tainted** nello state: al prossimo `apply` la distruggerà e ricreerà!
10. **Costanti nel blocco `terraform { ... }`**:
    - Né `required_version`, né `required_providers`, né `backend`, né `cloud` accettano `var.*`, `local.*` o funzioni. Solo valori letterali costanti.

---

## 5. Playbook di Troubleshooting Passo-Passo (5 Scenari Reali)

### Playbook 1 — `Error acquiring the state lock` (Lock Orfano su Backend Remoto)
1. **Leggi attentamente l'errore:** Annota `ID` (UUID del lock), `Who` (utente/runner CI), `Created` (timestamp) e `Operation`.
2. **Verifica che NON ci sia un'esecuzione attiva:** Controlla le pipeline CI/CD (GitHub Actions / GitLab / HCP Terraform) e chiedi al collega indicato in `Who`. **Mai** fare `force-unlock` mentre un altro `apply` è davvero in corso (corromperesti lo state!).
3. **Se il processo è effettivamente morto/crashato:**
   ```bash
   terraform force-unlock <LOCK_ID>
   ```
4. **Verifica integrità post-sblocco:**
   ```bash
   terraform plan -refresh-only
   ```
   Se l'apply precedente si era interrotto a metà, `-refresh-only` ti mostra esattamente cosa è stato creato nel cloud ma non ancora salvato nello state.

---

### Playbook 2 — Drift Critico / Risorsa Eliminata Manualmente Fuori da Terraform
1. **Diagnosi non distruttiva:**
   ```bash
   terraform plan -refresh-only
   ```
   Mostra tutte le differenze tra stato reale e `terraform.tfstate` senza proporre modifiche alle risorse.
2. **Scegli la strategia di riconciliazione:**
   - **Caso A — Vuoi ripristinare l'infrastruttura come da codice HCL:** Esegui un normale `terraform plan -out=fix.tfplan`, verifica le azioni e applica con `terraform apply fix.tfplan`.
   - **Caso B — La modifica manuale in console è voluta e vuoi accettarla:** Prima aggiorna i file `.tf` per farli coincidere con la realtà, poi esegui `terraform plan` fino a ottenere `No changes` (oppure `terraform apply -refresh-only` se vuoi solo aggiornare lo state).
   - **Caso C — Una risorsa è stata rimpiazzata manualmente con un nuovo ID:** Usa `terraform state rm <ADDR>` (o blocco `removed`) seguito da blocco `import { to = <ADDR> id = "<NEW_ID>" }` + `terraform apply`.

---

### Playbook 3 — `Failed to query available provider packages` / Checksum Mismatch in CI
**Sintomo:** Funziona sul laptop macOS (`darwin_arm64`), ma fallisce in CI Linux (`linux_amd64`) con `does not match any of the checksums recorded in the dependency lock file`.
1. **Causa:** `.terraform.lock.hcl` contiene solo gli hash per `darwin_arm64`.
2. **Fix dal terminale locale:**
   ```bash
   terraform providers lock \
     -platform=linux_amd64 \
     -platform=linux_arm64 \
     -platform=darwin_arm64
   ```
3. **Verifica e commit:** Controlla con `git diff .terraform.lock.hcl` che siano stati aggiunti i nuovi hash `h1:` / `zh:` e committa `.terraform.lock.hcl` su Git.

---

### Playbook 4 — `Invalid for_each argument` (Valori Unknown at Plan Time)
**Sintomo:** `The "for_each" set includes values derived from resource attributes that cannot be determined until apply.`
1. **Identifica la sorgente unknown:** Di solito è un attributo computato di una risorsa non ancora creata (es. `aws_subnet.private[*].id` o `random_id.x.hex`).
2. **Fix architetturale (Raccomandato):** Usa una mappa indicizzata da **chiavi statiche note nel plan** (es. `for_each = var.subnet_configs` invece di `for_each = toset(aws_subnet.private[*].id)`), e referenzia l'ID computato *dentro* il corpo della risorsa (`subnet_id = aws_subnet.private[each.key].id`).
3. **Workaround di emergenza (solo se il refactor non è immediato):** Applica prima il livello padre con `-target`:
   ```bash
   terraform apply -target="aws_subnet.private"
   terraform apply
   ```

---

### Playbook 5 — Provider Crash, Timeout o Errore API Oscuro
1. **Isola il rumore separando Core e Provider e salva su file:**
   ```bash
   export TF_LOG_CORE=WARN
   export TF_LOG_PROVIDER=TRACE
   export TF_LOG_PATH="./tf-provider-trace.log"
   terraform plan -no-color
   ```
2. **Ispeziona le chiamate HTTP/gRPC e gli errori nel log:**
   ```bash
   grep -iE "error|status|403|429|500|grpc" tf-provider-trace.log | tail -n 40
   ```
3. **Se c'è rate limiting (HTTP 429):** Riduci il parallelismo:
   ```bash
   terraform plan -parallelism=3
   ```
4. **Se Terraform o il provider ha subito un panic Go:** Ispeziona `crash.log` generato nella working directory, verifica la versione con `terraform version` e `terraform providers`, e prova un aggiornamento patch con `terraform init -upgrade`.
5. **Pulizia obbligatoria (Sicurezza!):**
   ```bash
   unset TF_LOG TF_LOG_CORE TF_LOG_PROVIDER TF_LOG_PATH
   rm -f tf-provider-trace.log crash.log
   ```
