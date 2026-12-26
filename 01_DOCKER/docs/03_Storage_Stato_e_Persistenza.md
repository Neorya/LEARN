# Modulo 03: Storage, Gestione dello Stato e Persistenza I/O

> **Obiettivo per il System Designer**: Uno dei principi cardine del Cloud-Native System Design è che **i container sono unità di calcolo effimere e sostituibili, ma lo stato (i dati) ha una gravità propria**. Capire come il kernel gestisce l'I/O su disco nei container è essenziale per evitare perdite di dati, colli di bottiglia prestazionali del Copy-on-Write e problemi di permessi (UID/GID) su database e storage condivisi.

---

## 1. Perché non devi MAI scrivere dati importanti nel Layer del Container

Come abbiamo visto nel [Modulo 01](./docs/01_Fondamenti_e_Linux_Internals.md), ogni container dispone di un layer scrivibile (`upperdir` di `overlay2`). Perché scrivere database, log pesanti o upload degli utenti in questo layer è un **grave anti-pattern architetturale**?

1. **Ciclo di vita accoppiato al container (Ephemerality)**:
   Quando aggiorni l'applicazione in produzione, il pattern corretto è **distruggere il vecchio container (`docker rm`) e avviarne uno nuovo** dalla nuova immagine. Tutto ciò che si trovava nell'`upperdir` viene **eliminato per sempre**.
2. **Penalità di Performance I/O del Copy-on-Write (`copy_up` & Metadata Overhead)**:
   `overlay2` è un filesystem *unione* progettato per leggere file statici, non per carichi di lavoro transazionali intensivi (come i file WAL di PostgreSQL o gli SSTable di RocksDB/Cassandra). Ogni volta che modifichi per la prima volta un file preesistente, il kernel esegue `copy_up` dell'intero file. Inoltre, le chiamate `fsync()` e la gestione degli inode su un UnionFS introducono latenza aggiuntiva rispetto al filesystem nativo (`ext4` o `xfs`) dell'host.
3. **Saturazione del Disco Host (`/var/lib/docker`)**:
   Se un container scrive gigabyte di file temporanei o log nell'`upperdir`, consuma lo spazio della partizione di root dell'host (`/var/lib/docker/overlay2`), rischiando di mandare in crash l'intero nodo (**Disk Pressure Eviction**).

---

## 2. Le Tre Astrazioni di Storage in Docker: Volumes vs Bind Mounts vs `tmpfs`

Per bypassare completamente `overlay2` e ottenere prestazioni I/O **native (identiche al bare-metal)**, Docker offre tre meccanismi di mount che iniettano una directory o una porzione di RAM direttamente nel mount namespace del container:

```mermaid
flowchart TB
    subgraph Container["Mount Namespace del Container"]
        App["Processo Applicativo / Database"]
        PathVol["/var/lib/postgresql/data"]
        PathBind["/app/config.yaml"]
        PathTmp["/app/cache-secrets"]
        PathOverlay["/usr/bin, /app/bin (OverlayFS)"]
        
        App --> PathVol
        App --> PathBind
        App --> PathTmp
        App --> PathOverlay
    end

    subgraph Host["Sistema Host Linux (Kernel & Hardware)"]
        DockerArea["Docker Managed Area\n/var/lib/docker/volumes/pg_data/_data\n(Named Volume - ext4/xfs nativo)"]
        HostFS["Qualsiasi Path dell'Host\n/home/user/project/config.yaml\n(Bind Mount - ext4/xfs nativo)"]
        HostRAM["Memoria RAM dell'Host\n(tmpfs Mount - Zero scritture su disco)"]
        OverlayArea["/var/lib/docker/overlay2/...\n(Copy-on-Write Layers)"]
    end

    PathVol ===|"Bypass OverlayFS\nI/O Nativo"| DockerArea
    PathBind ===|"Bypass OverlayFS\nI/O Nativo"| HostFS
    PathTmp ===|"In-Memory\nLatenza ~ns"| HostRAM
    PathOverlay -.->|"UnionFS"| OverlayArea
```

### Matrice Decisionale per System Designer

| Caratteristica | Named Volumes (`type=volume`) | Bind Mounts (`type=bind`) | `tmpfs` Mounts (`type=tmpfs`) |
| :--- | :--- | :--- | :--- |
| **Dove risiedono i dati sull'host** | Gestiti da Docker in `/var/lib/docker/volumes/<name>/_data` (o su storage remoto via Volume Plugin CSI/NFS/EBS). | Un percorso arbitrario specifico del filesystem host (es. `/etc/nginx/nginx.conf` o `./src`). | **Solo nella RAM dell'host** (non tocca mai l'SSD/disco fisico). |
| **Accoppiamento con l'Host** | **Disaccoppiato**: il manifesto non dipende dalla struttura delle directory dell'host. | **Fortemente accoppiato**: richiede che quel path esista e abbia la struttura attesa sull'host. | Nessun accoppiamento col disco; consuma RAM del nodo. |
| **Comportamento su Directory Pre-popolata nell'Immagine** | Se monti un **nuovo volume vuoto** su una directory dell'immagine che contiene già file, Docker **copia automaticamente** quei file nel volume! | **Sovrascrive/nasconde** sempre il contenuto della directory dell'immagine con quello della cartella host (anche se vuota!). | Nasconde sempre la directory sottostante con una cartella vuota in RAM. |
| **Supporto Driver Remoti / Cloud** | **Sì** (driver per NFS, AWS EBS/EFS, Ceph, GlusterFS). | **No** (solo a livello di mount OS dell'host). | **No**. |
| **Casi d'Uso Ideali in System Design** | **Database in produzione/staging** (`Postgres`, `MySQL`, `Redis`, `Kafka`), stato applicativo persistente, condivisione dati tra container (es. Sidecar). | **Sviluppo locale** (live-reload del codice sorgente), iniezione di singoli file di configurazione dall'host, accesso a socket specifici (`/var/run/docker.sock` con estrema cautela!). | **Segreti in memoria**, chiavi crittografiche temporanee, file `.pid`, socket Unix, scratch space ad altissima velocità, directory `/tmp` quando il container ha `--read-only`. |

> [!TIP]
> **Sintassi CLI/Compose Raccomandata (`--mount` vs `-v`)**:
> Usa sempre la sintassi esplicita `--mount` (o la sintassi estesa in Compose) invece del vecchio `-v`.
> Perché? Se fai un errore di battitura con `-v /percorso/sbagliato:/app/config`, Docker **crea silenziosamente una directory vuota** `/percorso/sbagliato` sull'host (come utente `root`!) e la monta sopra `/app/config`, facendoti perdere ore di debugging. Con `--mount type=bind,source=/percorso/sbagliato,target=/app/config`, Docker restituisce immediatamente un errore chiaro se il file sorgente non esiste.

---

## 3. Il Problema Critico dei Permessi (UID / GID Mismatch)

Uno dei problemi più frequenti quando si passa dallo sviluppo alla produzione riguarda i permessi sui volumi e sui bind mounts.

**Come funziona sotto il cofano**:
Il kernel Linux **non conosce i nomi utente** (`postgres`, `node`, `appuser`); il kernel controlla i permessi sui file esclusivamente tramite i numeri interi **UID (User ID)** e **GID (Group ID)** salvati nell'inode del file.
* Se dentro il container la tua applicazione gira per sicurezza come utente non-root con `UID 1001` (`USER 1001:1001`),
* Ma la directory montata dall'host (o il volume) appartiene a `root` (`UID 0:0`) con permessi `0755` (`rwxr-xr-x`),
* Quando il container tenta di scrivere nel volume, il kernel restituisce **`EACCES: Permission denied`**!

### 3 Soluzioni Architetturali per Risolvere i Permessi

1. **Inizializzazione tramite `chown` nel `Dockerfile` (Per Named Volumes)**:
   Ricorda che quando un Named Volume nuovo viene montato per la prima volta su una directory del container, eredita proprietario e permessi di quella directory nell'immagine!
   ```dockerfile
   RUN groupadd -g 10001 appgroup && useradd -u 10001 -g appgroup -m appuser \
       && mkdir -p /var/lib/myapp/data \
       && chown -R 10001:10001 /var/lib/myapp/data
   USER 10001:10001
   ```
2. **Pattern *Init Container* (Il pattern standard in Docker Compose e Kubernetes)**:
   Prima di avviare il servizio principale (che gira come utente non privilegiato `10001:10001`), un piccolo container effimero `init-permissions` monta lo stesso volume, imposta `chown -R 10001:10001 /data` ed esce con codice `0`. Il servizio principale parte solo dopo che l'init container ha completato (`condition: service_completed_successfully`).
3. **Allineamento UID/GID nei Bind Mounts di Sviluppo**:
   Passare `user: "${UID:-1000}:${GID:-1000}"` in `docker-compose.yml` durante lo sviluppo locale in modo che i file creati dal container nella cartella del progetto appartengano al tuo utente Linux locale e non a `root`.

---

## 4. Progettare Workload Stateful (Database) in Container

Una domanda classica nelle **System Design Interviews**: *"Dobbiamo eseguire il nostro database PostgreSQL/MySQL dentro un container Docker o su un servizio gestito / VM dedicata?"*

### Quando ha senso e come farlo correttamente
I database in container funzionano a prestazioni quasi identiche al bare-metal **a condizione di rispettare 5 regole ferree**:

1. **Volume Dedicato Obbligatorio (Mai su OverlayFS)**:
   La `PGDATA` (`/var/lib/postgresql/data`) deve sempre risiedere su un Named Volume o Block Storage montato direttamente (`ext4` o `xfs` con `noatime`).
2. **Allineamento della Record Size / Block Size e Shared Memory (`/dev/shm`)**:
   Di default, Docker assegna solo **64 MB** alla partizione di memoria condivisa `/dev/shm` di ogni container!
   PostgreSQL utilizza intensivamente `/dev/shm` per le query parallele (*Parallel Hash Join*, *Parallel Seq Scan*). Se una query complessa richiede più di 64 MB di shared memory in un container Docker con impostazioni di default, PostgreSQL fallisce con:
   `ERROR: could not resize shared memory segment "/PostgreSQL.xxx" to ...: No space left on device`.
   * **Fix Architetturale**: In produzione per container Postgres, imposta sempre `shm_size: '512mb'` (o superiore, in base a `shared_buffers` e `work_mem`) in Docker Compose / `docker run --shm-size=512m`!
3. **Gestione dei Segnali e Graceful Shutdown (`STOPSIGNAL`)**:
   Un database deve effettuare il flush dei buffer in memoria e scrivere un checkpoint nel Write-Ahead Log (WAL) prima di chiudersi. Assicurati che `stop_grace_period` nel `docker-compose.yml` sia sufficientemente lungo (es. `30s` o `60s`) per evitare che Docker invii `SIGKILL` dopo 10 secondi durante un checkpoint pesante, costringendo il database a un lungo *crash recovery* al riavvio.
4. **Concorrenza e Lock Exclusivo sul Volume**:
   I file di dati di un RDBMS (Postgres, MySQL) **non possono essere montati contemporaneamente in scrittura da due container diversi** (corruzione immediata del database!). Se vuoi scalare le letture, non avviare due container sullo stesso volume: avvia un secondo container con il **proprio volume separato** configurato in **Streaming Replication** (Primary -> Read Replica).
5. **Backup Atomici (Mai copiare i file grezzi a caldo!)**:
   Copiare i file di `/var/lib/docker/volumes/pg_data/_data` mentre il database è attivo produce un backup corrotto e inutilizzabile (perché parte delle transazioni è in RAM e nel WAL).
   * **Come fare backup corretti**:
     * *Logico*: `docker exec db-postgres pg_dump -U postgres -Fc mydb > backup.dump`
     * *Fisico a caldo*: `pg_basebackup` o snapshot atomico a livello di Block Storage / LVM / ZFS.

---

## 5. Architettura Stateless vs Stateful: La Regola della Scalabilità Orizzontale

In qualità di System Designer, il tuo obiettivo è **spingere lo stato ai confini dell'architettura** (nei nodi Database, Object Storage compatibile S3 e Cache distribuita Redis), mantenendo i tuoi **container applicativi 100% Stateless**.

```mermaid
flowchart LR
    LB["Reverse Proxy / Load Balancer\n(Nginx / Traefik / Envoy)"]
    
    subgraph Stateless_Tier["Tier Applicativo Stateless (Scalabile 1 -> N istanze in <1s)"]
        API1["Container API #1\n(Zero stato locale)"]
        API2["Container API #2\n(Zero stato locale)"]
        API3["Container API #3\n(Zero stato locale)"]
    end

    subgraph Stateful_Tier["Tier Stateful (Volumi Persistenti / Storage Dedicato)"]
        Redis[("Redis Cluster\n(Sessioni, Cache, Rate Limit)")]
        PG[("PostgreSQL\n(Volume Dedicato + shm_size)")]
        S3[("MinIO / Object Storage S3\n(Upload File, Media, PDF)")]
    end

    LB --> API1 & API2 & API3
    API1 & API2 & API3 --> Redis
    API1 & API2 & API3 --> PG
    API1 & API2 & API3 --> S3
```

### Checklist "Stateless Container" per il System Designer
* ❌ **Dove salvi le sessioni utente?** Non in memoria locale del processo o in `/tmp/sessions` del container (altrimenti se il load balancer manda la seconda richiesta al Container #2, l'utente viene sloggato!). -> ✅ Salvale in **Redis** o usa token **JWT stateless**.
* ❌ **Dove salvi i file caricati dagli utenti (avatar, fatture PDF)?** Non in una cartella `./uploads` dentro il container! -> ✅ Inviali tramite API a un **Object Storage (S3 / MinIO)** o, su singolo nodo, monta un **Named Volume condiviso** dedicato solo agli upload.
* ❌ **Dove scrivi i log applicativi?** Non su file `/var/log/app.log` dentro il container! -> ✅ Scrivi log strutturati (JSON) direttamente su **`stdout` / `stderr`** (principio XI della *12-Factor App*), lasciando al logging driver o a un collector Sidecar/Daemon il compito di raccoglierli e ruotarli.
