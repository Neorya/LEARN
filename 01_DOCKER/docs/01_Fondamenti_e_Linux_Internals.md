# Modulo 01: Fondamenti e Linux Internals — Dal Kernel all'Architettura OCI

> **Obiettivo per il System Designer**: Smettere di pensare ai container come "macchine virtuali leggere". In realtà, **in Linux non esiste un oggetto del kernel chiamato "container"**. Un container è semplicemente un normale processo Linux (o gruppo di processi) a cui il kernel applica tre meccanismi ortogonali: **isolamento della visibilità** (`namespaces`), **limitazione e accounting delle risorse** (`cgroups`), e **filesystem stratificato Copy-on-Write** (`Union/OverlayFS`), più un profilo di sicurezza (`seccomp`, `capabilities`, `AppArmor`/`SELinux`).

---

## 1. Macchine Virtuali vs Container: Il Vero Trade-off Architetturale

Quando progetti un sistema distribuito, la prima scelta infrastrutturale riguarda l'unità di deployment: **Virtual Machine (VM)** o **Container** (spesso eseguiti *dentro* VM nei cloud provider moderni).

```mermaid
flowchart TB
    subgraph VM_Arch["Architettura Virtual Machine (Hardware Virtualization)"]
        direction TB
        AppA["App A + Bin/Libs"] --> GuestA["Guest OS Kernel A\n(GBs di RAM/Disco)"]
        AppB["App B + Bin/Libs"] --> GuestB["Guest OS Kernel B\n(GBs di RAM/Disco)"]
        GuestA --> Hypervisor["Hypervisor (KVM / Xen / ESXi)"]
        GuestB --> Hypervisor
        Hypervisor --> HostOS1["Host OS / Hardware"]
    end

    subgraph Container_Arch["Architettura Container (OS-Level Virtualization)"]
        direction TB
        CAppA["Processo App A\n+ Bin/Libs (Immagine)"] --> Kernel["Host Linux Kernel Condiviso\n(Namespaces + cgroups + OverlayFS)"]
        CAppB["Processo App B\n+ Bin/Libs (Immagine)"] --> Kernel
        Kernel --> Host HW["Hardware"]
    end
```

### Confronto Quantitativo e Qualitativo

| Dimensione di System Design | Virtual Machine (VM) | Container (Docker / OCI) | Implicazione Architetturale |
| :--- | :--- | :--- | :--- |
| **Livello di astrazione** | Hardware virtualizzato (vCPU, vRAM, vNIC via Hypervisor) | Spazio utente isolato su **Kernel condiviso** (System Calls dirette) | Un container non esegue il boot di un kernel: avvia direttamente l'eseguibile (`execve`). |
| **Tempo di Cold Start** | 20 – 90 secondi | **50 – 500 millisecondi** | I container abilitano l'autoscaling reattivo su picchi di traffico improvvisi e architetture Serverless/FaaS. |
| **Overhead di Memoria/CPU** | Alto (ogni VM ha il proprio kernel, daemon di sistema, page cache separata) | **Quasi zero** (nessuna traduzione di istruzioni CPU, page cache del kernel condivisa per i layer comuni) | Densità fino a 5x–10x superiore sullo stesso nodo fisico. |
| **Confine di Sicurezza (Blast Radius)** | **Forte** (isolamento hardware VT-x/AMD-V; un bug nel kernel guest raramente compromette l'host) | **Moderato** (superficie d'attacco = tutte le syscall del kernel host condiviso) | Per carichi multi-tenant non fidati (es. eseguire codice arbitrario degli utenti), i container standard non bastano: servono MicroVM (*Firecracker*, *Kata Containers*) o sandbox di syscall (*gVisor*). |

> [!IMPORTANT]
> **Regola di System Design**: In produzione (AWS ECS/EKS, GCP GKE, Azure AKS), **VM e Container non sono alternativi ma complementari**: usi le **VM** per definire i confini di isolamento hardware, sicurezza multi-tenant e capacità del cluster, e usi i **Container** dentro quelle VM per massimizzare la velocità di deploy, la densità di utilizzo delle risorse e la portabilità degli artefatti.

---

## 2. I Tre Pilastri del Kernel Linux dietro un Container

Per diagnosticare problemi in produzione (es. un container ucciso improvvisamente con `Exit Code 137`, un conflitto di rete o una saturazione degli inode), un System Designer deve padroneggiare i tre sottosistemi del kernel Linux che compongono un container.

### 2.1 Linux Namespaces: *"Cosa il processo può VEDERE"*

I **Namespaces** partizionano le risorse globali del kernel in modo che un gruppo di processi veda una propria istanza isolata di quella risorsa. Quando avvii un container, il runtime invoca la system call `clone()` (o `unshare()`) passando i seguenti flag:

1. **`pid` (`CLONE_NEWPID`) — Process IDs**:
   Il processo principale del container diventa **PID 1** all'interno del proprio namespace, anche se sul sistema host ha, ad esempio, il PID `28451`.
   * *Cosa vede l'host*: vede tutti i processi di tutti i container.
   * *Cosa vede il container*: vede solo i propri processi (a meno che non sia avviato con `--pid=host`).
2. **`net` (`CLONE_NEWNET`) — Network Stack**:
   Ogni container ottiene il proprio stack di rete indipendente: interfacce di rete (`eth0`, `lo`), tabella di routing, regole `iptables`, e spazio delle porte TCP/UDP. Ecco perché 10 container diversi sullo stesso host possono tutti mettersi in ascolto sulla porta `8080` interna senza conflitti.
3. **`mnt` (`CLONE_NEWNS`) — Mount Points**:
   Isola la tabella dei punti di mount del filesystem (evoluzione moderna e sicura di `chroot` tramite `pivot_root`). Il container vede il proprio root filesystem (`/`) costruito dall'immagine Docker.
4. **`uts` (`CLONE_NEWUTS`) — Hostname & Domain**:
   Permette a ogni container di avere il proprio `hostname` (che di default corrisponde all'ID breve del container o al nome del servizio).
5. **`ipc` (`CLONE_NEWIPC`) — Inter-Process Communication**:
   Isola la memoria condivisa System V e le code di messaggi POSIX. Due container possono condividere la memoria ad altissima velocità solo se condividono esplicitamente lo stesso namespace IPC (`--ipc=container:<id>`).
6. **`user` (`CLONE_NEWUSER`) — User & Group IDs**:
   Permette di mappare l'UID `0` (`root`) *dentro* il container a un UID non privilegiato (es. `165536`) *sull'host*. È il fondamento di **Rootless Docker**.
7. **`cgroup` (`CLONE_NEWCGROUP`) — Cgroup Root Directory**:
   Nasconde al container la gerarchia globale dei cgroup dell'host, mostrandogli solo la propria vista relativa in `/sys/fs/cgroup`.

### 2.2 Control Groups (`cgroups v2`): *"Quanto il processo può CONSUMARE"*

Se i namespaces impediscono a un container di *vedere* gli altri processi, senza i **cgroups** un singolo container con un memory leak o un ciclo infinito (`while(true)`) potrebbe consumare il 100% della RAM o della CPU dell'intero server host, causando la caduta di tutti gli altri servizi sul nodo (**Noisy Neighbor Problem**).

I **cgroups** (oggi standardizzati in `cgroups v2` con gerarchia unificata in `/sys/fs/cgroup`) governano:

* **Memory Controller**:
  * `memory.max` (`--memory` in Docker): limite rigido (Hard Limit). Se il container tenta di allocare memoria oltre questa soglia e non è possibile liberare page cache, il kernel invoca l'**OOM Killer (Out-Of-Memory Killer)** sul processo del container, inviando `SIGKILL` (che si traduce in **Exit Code 137** = `128 + 9`).
  * `memory.high` / `memory.low` (`--memory-reservation`): Soft Limit usato per applicare backpressure e throttling della memoria prima di arrivare all'OOM kill.
* **CPU Controller**:
  * **Quota / Period (Hard Ceiling)**: con `--cpus="1.5"`, il kernel imposta `cpu.max` a `150000 100000` (150ms di tempo CPU ogni periodo di 100ms attraverso i core disponibili). Anche se il server è completamente scarico, il container non supererà mai 1.5 core: se sfora nel periodo di 100ms, viene **throttlato** (messo in pausa fino al periodo successivo).
  * **CPU Shares / Weight (Soft Proportional)**: con `--cpu-shares=512`, il limite entra in gioco **solo quando c'è contesa (CPU contention)**. Se il nodo è libero, il container può usare tutta la CPU; se due container competono al 100%, il tempo CPU viene ripartito in proporzione ai rispettivi pesi.
* **I/O Controller (`io.max`, `io.weight`)**:
  Limita gli IOPS (operazioni I/O al secondo) e il throughput (MB/s) in lettura/scrittura verso specifici block device, fondamentale per evitare che un job batch di backup saturi il disco a scapito del database.
* **PIDs Controller (`pids.max` / `--pids-limit`)**:
  Limita il numero massimo di processi/thread creabili dal container. È la difesa primaria contro le **Fork Bomb** (o leak di thread in applicazioni Java/Go/Node).

> [!CAUTION]
> **La Trappola dei Runtime "Host-Unaware" in Contesti Containerizzati**
> Se non imposti un limite di memoria al container, oppure usi un vecchio runtime (es. vecchie JVM pre-Java 10 o script che leggono `/proc/meminfo`), l'applicazione legge la RAM totale dell'**Host** (es. 64 GB) invece del limite del **cgroup** del container (es. 512 MB). Di conseguenza, il runtime dimensiona l'Heap o il numero di worker thread per 64 GB e viene immediatamente ucciso dall'OOM Killer appena supera i 512 MB!
> *Soluzione*: Imposta sempre i limiti del cgroup (`deploy.resources.limits`) e assicurati che il runtime sia *cgroup-aware* (es. `JVM -XX:+UseContainerSupport`, abilitato di default nelle JVM moderne, o `GOMEMLIMIT` in Go).

### 2.3 Union Filesystem (`OverlayFS`): *"Come i file vengono Stratificati"*

Come fa Docker ad avviare 50 container basati su un'immagine Ubuntu di 80 MB senza occupare $50 \times 80\text{ MB} = 4\text{ GB}$ su disco e in page cache?
Grazie a **`overlay2`**, il driver di storage basato su **OverlayFS** nel kernel Linux:

```
+-------------------------------------------------------------------+
|                   Merged View (Mount Point `/`)                   |  <-- Vista unificata vista dal container
+-------------------------------------------------------------------+
                                 ^
                                 | (Unione trasparente)
+-------------------------------------------------------------------+
|      UpperDir (Container Writable Layer - Read/Write)             |  <-- Modifiche effimere (Copy-on-Write)
+-------------------------------------------------------------------+
|      LowerDir 3: App Code Layer (`COPY . /app`)      [Read-Only]  |  \
|      LowerDir 2: Runtime Layer (`apt install python`)[Read-Only]  |   |-- Condivisi tra TUTTI i container
|      LowerDir 1: Base OS Layer (`debian:bookworm`)   [Read-Only]  |  /    (e condivisi nella Page Cache RAM!)
+-------------------------------------------------------------------+
```

* **`lowerdir` (Image Layers — Read-Only & Immutabili)**: I layer dell'immagine sono in sola lettura. Se avvii 100 container dalla stessa immagine, tutti puntano agli **stessi identici blocchi su disco**. Inoltre, il kernel Linux carica le librerie condivise (`.so`) e i binari in RAM (**Page Cache**) **una sola volta** per tutti i 100 container.
* **`upperdir` (Container Layer — Read-Write & Effimero)**: Ogni container riceve un sottile layer scrivibile vuoto sopra i `lowerdir`.
* **Meccanismo Copy-on-Write (`copy_up`)**:
  * **Lettura**: Se il container legge un file che non è stato modificato, lo legge direttamente dal `lowerdir` senza alcun overhead.
  * **Creazione**: Un nuovo file viene scritto direttamente nell'`upperdir`.
  * **Modifica di un file esistente**: Se il container modifica anche **1 solo byte** di un file da 500 MB presente in un `lowerdir`, il kernel deve prima bloccare la scrittura, **copiare l'intero file da 500 MB** dal `lowerdir` all'`upperdir` (operazione di `copy_up`), e poi applicare la modifica!
  * **Cancellazione**: Il file nel `lowerdir` non viene toccato (è immutabile); nell'`upperdir` viene creato uno speciale file **whiteout** che "maschera" il file sottostante nella vista `merged`.

---

## 3. L'Architettura Interna del Motore Docker (Standard OCI)

Un errore comune è pensare che Docker sia un singolo programma monolitico. Nelle versioni moderne, Docker è stato scomposto in componenti modulari conformi agli standard della **Open Container Initiative (OCI)** (*Image Spec* e *Runtime Spec*).

```mermaid
flowchart TD
    CLI["docker CLI\n(Client)"] -- "REST API su UNIX Socket\n(/var/run/docker.sock)" --> Dockerd["dockerd\n(Docker Engine Daemon:\nBuild, Immagini, Volumi, Reti)"]
    Dockerd -- "gRPC API" --> Containerd["containerd\n(High-Level Container Runtime:\nLifecycle, Pull/Push, Snapshotter)"]
    
    Containerd -- "Forks per ogni container" --> Shim1["containerd-shim-runc-v2\n(Container 1 Parent Process)"]
    Containerd -- "Forks per ogni container" --> Shim2["containerd-shim-runc-v2\n(Container 2 Parent Process)"]
    
    Shim1 -- "Invoca e poi esce" --> Runc1["runc\n(Low-Level OCI Runtime:\ncrea namespaces & cgroups)"]
    Runc1 -. "execve() e muore" .-> App1["Processo Container 1\n(PID 1 nel namespace)"]
    Shim1 ===|"Resta padre del processo,\ngestisce stdio, exit code"| App1
    Shim2 ===|"Resta padre del processo,\ngestisce stdio, exit code"| App2["Processo Container 2\n(PID 1 nel namespace)"]
```

### Perché questa architettura disaccoppiata è geniale (Vista System Designer)

1. **`docker` (CLI)**: È solo un client stateless che parla HTTP/REST sul socket Unix `/var/run/docker.sock` (o via TCP con TLS).
2. **`dockerd` (Docker Daemon)**: Gestisce l'esperienza ad alto livello (orchestrare il networking locale, i volumi, l'API compatibile con Docker, l'integrazione con BuildKit).
3. **`containerd`**: È il vero gestore del ciclo di vita dei container (lo stesso identico demone usato direttamente da **Kubernetes** tramite l'interfaccia CRI, senza passare per `dockerd`!).
4. **`runc` (Low-level OCI Runtime)**: È un binario CLI leggero scritto in Go che legge un file `config.json` (la specifica OCI del container), configura con il kernel Linux i `namespaces`, i `cgroups`, le `capabilities` e `pivot_root`, avvia il processo del container, **e poi termina (`runc` non resta in esecuzione!)**.
5. **`containerd-shim` (Il pezzo chiave per l'affidabilità)**:
   Quando `runc` termina dopo aver avviato il tuo container, chi diventa il processo padre (parent process) del tuo container sull'host? **`containerd-shim`**!
   * **Perché esiste lo shim?**
     * Mantiene aperti i file descriptor `stdin`/`stdout`/`stderr` del container anche se `dockerd` o `containerd` vengono riavviati.
     * Raccoglie l'exit status del processo PID 1 del container e fa il *reaping* di eventuali processi se necessario.
     * **Daemonless Container Execution (`live-restore`)**: Puoi aggiornare o riavviare `dockerd` e `containerd` sul server di produzione **senza uccidere i container in esecuzione**, perché i container sono figli dei rispettivi processi `containerd-shim`, non di `dockerd`!

---

## 4. Ciclo di Vita di un Container e Anatomia di una Chiamata `docker run`

Cosa succede esattamente, passo dopo passo, quando esegui:
```bash
docker run -d --name api-server -p 8080:8000 --memory="512m" --cpus="1.0" myorg/api:1.2.0
```

1. **Parsing & API Call**: La CLI `docker` traduce i flag in un payload JSON e invia `POST /containers/create` seguito da `POST /containers/{id}/start` a `/var/run/docker.sock`.
2. **Image Resolution & Snapshot**: `dockerd` chiede a `containerd` se i layer dell'immagine `myorg/api:1.2.0` (identificati da hash crittografici immutabili `sha256:...`) sono presenti localmente. Se mancano, vengono scaricati dal Registry, decompressi e montati come `lowerdir` tramite lo snapshotter `overlay2`, aggiungendo un nuovo `upperdir` scrivibile.
3. **Network Sandbox Setup (`libnetwork`)**: `dockerd` crea un network namespace, istanzia una coppia di cavi virtuali (`veth pair`), collega un capo al bridge `docker0` sull'host e l'altro dentro il container come `eth0`, assegna un IP dalla subnet privata (es. `172.17.0.2`) e inserisce una regola `DNAT` in `iptables` per redirigere la porta `8080` dell'host verso `172.17.0.2:8000`.
4. **OCI Bundle Generation**: Viene generato un file `config.json` conforme alla specifica OCI che descrive il comando da lanciare, le variabili d'ambiente, i mount point, i namespaces, e i limiti del cgroup (`memory.max = 536870912`, `cpu.max = 100000 100000`).
5. **Shim & `runc` Execution**: `containerd` avvia `containerd-shim`, che invoca `runc`. `runc` chiama le syscall del kernel Linux, esegue `execve()` sul binario dell'applicazione e termina, lasciando il processo sotto il controllo dello shim.

---

## 5. Laboratorio Rapido di Verifica (Da eseguire nel Terminale)

Puoi toccare con mano questi concetti eseguendo questi comandi di ispezione:

```bash
# 1. Avvia un container leggero con limiti cgroup espliciti
docker run -d --name test-internals --memory="128m" --cpus="0.5" alpine sleep 3600

# 2. Trova il vero PID del processo sull'HOST Linux
HOST_PID=$(docker inspect --format '{{.State.Pid}}' test-internals)
echo "PID sull'host: $HOST_PID (dentro il container è PID 1!)"

# 3. Ispeziona i namespaces assegnati dal kernel a questo processo sull'host
ls -l /proc/$HOST_PID/ns

# 4. Verifica i limiti cgroup v2 applicati dentro il container
docker exec test-internals cat /sys/fs/cgroup/memory.max
# Output atteso: 134217728 (esattamente 128 * 1024 * 1024 byte!)

docker exec test-internals cat /sys/fs/cgroup/cpu.max
# Output atteso: 50000 100000 (50ms ogni 100ms = 0.5 CPU)

# 5. Ispeziona i layer OverlayFS montati sull'host
docker inspect --format '{{json .GraphDriver.Data}}' test-internals

# Pulizia
docker rm -f test-internals
```

> 👉 **Prossimo Passo Pratico**: Vai anche a esplorare il **[Lab 01 (`labs/lab01-internals-and-pid1/`)](./labs/lab01-internals-and-pid1)** per vedere cosa succede al processo PID 1 quando riceve i segnali del kernel e come implementare il Graceful Shutdown.
