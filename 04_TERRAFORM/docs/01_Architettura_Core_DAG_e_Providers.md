# Modulo 01: Architettura Interna — Core Engine, Grafo DAG e Provider Plugins (gRPC)

> **Obiettivo per il System Designer**: Capire come funziona Terraform sotto il cofano: la separazione netta tra **Terraform Core** e i **Provider Plugins (via gRPC)**, come l'engine costruisce il **Directed Acyclic Graph (DAG)** per parallelizzare la creazione dell'infrastruttura nell'ordine esatto, e il ruolo critico di sicurezza del file **`.terraform.lock.hcl`**.

---

## 1. L'Architettura Disaccoppiata: Terraform Core vs Provider Plugins

Terraform non contiene nel proprio binario principale il codice per parlare con AWS, Google Cloud, Azure, Kubernetes o Docker!
L'architettura è divisa in **due processi separati** che comunicano tramite **gRPC su loopback locale**:

```mermaid
flowchart LR
    HCL["File .tf (HCL)\n+ Variabili"] --> Core
    State[("terraform.tfstate\n(Stato Attuale)")] <--> Core

    subgraph TF_Arch["Architettura di Esecuzione Terraform"]
        direction LR
        Core["1. TERRAFORM CORE\n- Lexer & Parser HCL\n- Calcolo del Grafo DAG\n- State Management\n- Diff Engine (Plan)\n- Parallel Execution (10 worker)"]
        
        P_AWS["Plugin: terraform-provider-aws\n(Processo binario Go separato)"]
        P_K8S["Plugin: terraform-provider-kubernetes\n(Processo binario Go separato)"]
        P_DK["Plugin: terraform-provider-docker\n(Processo binario Go separato)"]

        Core <== "gRPC su Unix Socket\n(CRUD: Create, Read,\nUpdate, Delete)" ==> P_AWS & P_K8S & P_DK
    end

    P_AWS == "HTTPS API" ==> AWS(("AWS Cloud API"))
    P_K8S == "HTTPS API" ==> K8S(("kube-apiserver"))
    P_DK == "Unix Socket" ==> DK(("Docker Daemon"))
```

### Cosa fa `Terraform Core` vs Cosa fa un `Provider`
1. **`Terraform Core`**:
   * Legge e valida i file `.tf` e i moduli.
   * Legge il file `terraform.tfstate` (tramite il **State Backend**).
   * Costruisce il **Grafo delle Dipendenze (DAG)**.
   * Non sa *come* si crea una rete o un server: sa solo *in quale ordine* chiedere ai Provider di eseguire le operazioni CRUD (`PlanResourceChange`, `ApplyResourceChange`, `ReadResource`).
2. **`Provider Plugin`** (scaricato durante `terraform init` in `.terraform/providers/`):
   * È un eseguibile indipendente (es. `terraform-provider-aws_v5.70.0`) avviato da Terraform Core come sottoprocesso.
   * Gestisce l'autenticazione con l'API remota, traduce le operazioni CRUD di Terraform nelle chiamate HTTP/REST specifiche di quel servizio, gestisce i rate-limit e i retry HTTP.

---

## 2. Come Funziona il Motore DAG (Directed Acyclic Graph) e il Parallelismo

Quando hai un progetto con 100 risorse, come fa Terraform a sapere quali risorse può creare **contemporaneamente in parallelo** (di default fino a **10 operazioni simultanee**, configurabile con `-parallelism=N`) e quali invece devono **attendere** il completamento di un'altra risorsa?

### Dipendenze Implicite (Automatiche) vs Dipendenze Esplicite (`depends_on`)

* **99% dei casi: Dipendenza Implicita tramite Riferimento (`Reference`)**:
  Ogni volta che dentro la Risorsa B usi un attributo della Risorsa A (es. `network_id = docker_network.backend.id`), il parser HCL di Terraform Core traccia automaticamente un **arco orientato** nel grafo DAG:
  $$\texttt{docker\_network.backend} \longrightarrow \texttt{docker\_container.api}$$

```mermaid
flowchart TD
    Net["Livello 1 (Parallelo):\ndocker_network.backend"]
    Vol["Livello 1 (Parallelo):\ndocker_volume.pg_data"]
    
    DB["Livello 2:\ndocker_container.postgres\n(Usa backend.name + pg_data.name)"]
    Redis["Livello 2 (Parallelo a DB!):\ndocker_container.redis\n(Usa solo backend.name)"]
    
    API["Livello 3:\ndocker_container.api\n(Usa backend.name + postgres.name + redis.name)"]

    Net --> DB & Redis & API
    Vol --> DB
    DB --> API
    Redis --> API
```

Nell'esempio qui sopra:
1. Al **Secondo 0 (`apply`)**: Terraform crea `docker_network.backend` e `docker_volume.pg_data` **in parallelo nello stesso istante** (perché non dipendono da nulla!).
2. Non appena `backend` e `pg_data` sono pronti, Terraform avvia `postgres` e `redis` **in parallelo**!
3. Solo quando sia `postgres` che `redis` sono stati creati, Terraform avvia `api`.
4. **Durante `terraform destroy`, Terraform inverte la direzione di tutte le frecce del DAG!** Elimina prima `api`, poi in parallelo `postgres` e `redis`, e solo alla fine (quando nessun container li sta più usando!) elimina la rete `backend` e il volume `pg_data`!

* **1% dei casi: Dipendenza Esplicita (`depends_on`)**:
  Si usa **solo** quando esiste una dipendenza nascosta a runtime che Terraform non può vedere dai riferimenti HCL (ad esempio: il container `api` non usa alcun attributo HCL di una regola IAM/Firewall, ma fallisce all'avvio se la regola IAM non è già attiva sul cloud).

---

## 3. Sicurezza della Supply Chain: Perché `.terraform.lock.hcl` va SEMPRE su Git!

Quando esegui `terraform init`, Terraform crea due cose nella tua cartella:
1. La directory **`.terraform/`** (che contiene i pesanti binari scaricati dei provider, da 100–500 MB) → **Questa directory va SEMPRE messa nel `.gitignore`!**
2. Il file **`.terraform.lock.hcl`** → **Questo file DEVE SEMPRE essere committato su Git!**

### Perché `.terraform.lock.hcl` è vitale per un System Designer?
Se nel tuo codice scrivi `version = "~> 3.0"`, oggi sul tuo PC `terraform init` scarica la versione `3.0.2`. Se non committi `.terraform.lock.hcl` su Git, tra due settimane la pipeline CI/CD eseguirà `terraform init` e scaricherà la versione `3.5.0` appena uscita (che potrebbe contenere un bug o un breaking change!).
Inoltre, `.terraform.lock.hcl` salva gli **hash crittografici SHA-256** del binario del provider: se un attaccante compromettesse un mirror di download sostituendo il plugin del provider, Terraform rileverebbe la discrepanza dell'hash SHA-256 in `.terraform.lock.hcl` e **bloccherebbe immediatamente l'esecuzione**!
