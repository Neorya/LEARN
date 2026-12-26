# Modulo 06: System Design Patterns per Architetture Containerizzate

> **Obiettivo per il System Designer**: Quando progetti un sistema distribuito basato su container, l'errore da principiante è trattare un container come una macchina virtuale in cui infilare applicazione, agente di logging, proxy SSL, cron job e script di backup tutti insieme.
> La regola fondamentale del Container System Design è: **Un Container = Una Responsabilità con lo stesso Ciclo di Vita (Single Responsibility & Single Lifecycle Principle)**. Quando hai bisogno di funzionalità ausiliarie (logging, mTLS, caching, traduzione di protocollo), non gonfiare il container applicativo: **componi più container** usando i pattern architetturali standard (resi celebri dal paper di Brendan Burns, co-fondatore di Kubernetes: *Design Patterns for Container-Based Distributed Systems*).

---

## 1. Pattern Single-Node Multi-Container (Co-Located Patterns)

Questi tre pattern accoppiano un **Container Applicativo Primario** con un **Container Ausiliario** che condivide con esso un Volume o lo stesso Network Namespace (`network_mode: "service:app"` in Docker Compose, o un *Pod* in Kubernetes).

### 1.1 Il Pattern Sidecar (Estensione delle Funzionalità)

Un **Sidecar** è un container affiancato al container principale che ne **estende o migliora** le funzionalità senza che il codice dell'applicazione debba saperlo. Condivide il ciclo di vita, i volumi (es. cartella log o configurazioni) o il network namespace dell'app.

```mermaid
flowchart LR
    Client(("Client\nEsterno")) -- "HTTPS / mTLS\n:8443" --> Envoy

    subgraph Shared_Net_Vol["Unità Logica (Network / Volume Condiviso)"]
        direction LR
        Envoy["Sidecar 1: Envoy Proxy\n- Terminazione TLS / mTLS\n- Rate Limiting & Retries\n- Access Logs"]
        App["Container Primario: App API\n- Solo logica di business!\n- Ascolta su 127.0.0.1:8000"]
        FluentBit["Sidecar 2: Fluent Bit / Vector\n- Legge /var/log/app (ro)\n- Arricchisce & invia a Loki/ELK"]
        Vol[("Volume Condiviso\n/var/log/app\n(App: rw, Sidecar: ro)")]

        Envoy -- "HTTP su loopback\n127.0.0.1:8000" --> App
        App -- "Scrive log" --> Vol
        Vol -- "Tail & Ship (Read-Only)" --> FluentBit
    end

    FluentBit -- "Batch Compressi" --> LogCluster[("Central Log Store\n(Loki / OpenSearch)")]
```

#### Perché il System Designer usa il Sidecar Pattern?
1. **Polyglot Microservices (Indipendenza dal Linguaggio)**: Se hai 15 microservizi scritti in Go, Python, Rust, Java e Node.js, non vuoi implementare e mantenere 5 librerie diverse per mTLS, circuit breaking, log shipping o rotazione dei certificati Vault. Li implementi **una sola volta** in un Sidecar (Envoy, Fluent Bit, Vault Agent) e lo affianchi a qualsiasi container!
2. **Isolamento delle Risorse (Fault Isolation)**: Se l'agente che comprime e invia i log ha un picco di memoria o un memory leak, puoi limitare il Sidecar a `--memory=64m`. Se va in OOM, muore e si riavvia solo il Sidecar in 100ms, mentre **il container dell'applicazione principale continua a servire gli utenti senza alcuna interruzione**!
3. **Aggiornamenti Indipendenti**: Puoi aggiornare la versione di Envoy o dell'agente di sicurezza senza dover ricompilare l'immagine dell'applicazione.

---

### 1.2 Il Pattern Ambassador (Proxy per le Connessioni in Uscita)

Mentre un Reverse Proxy / Sidecar Ingress gestisce il traffico *in entrata*, un **Ambassador Container** agisce come un **proxy locale per il traffico in uscita (Egress)**: l'applicazione principale si connette semplicemente a `localhost:6379` (o `redis-ambassador:6379`) pensando di parlare con un singolo server Redis locale, mentre il container Ambassador nasconde tutta la complessità della topologia esterna (sharding su un cluster Redis a 12 nodi, discovery dinamico, connection pooling con `PgBouncer`, firma crittografica AWS SigV4 o failover automatico tra Primary e Replica).

```mermaid
flowchart LR
    subgraph Local_Boundary["Confine Locale dell'Applicazione"]
        App["Container App\n(Codice semplice:\nconnect('ambassador:5432'))"]
        Amb["Container Ambassador\n(es. PgBouncer / Twemproxy)\n- Connection Pooling\n- Read/Write Splitting\n- TLS Wrapping"]
        App -- "Connessione TCP Locale\nSenza TLS / Pool" --> Amb
    end

    Amb == "Connessioni Pooled + TLS\nScritture (INSERT/UPDATE)" ==> Primary[("DB Primary\n(Cloud Region A)")]
    Amb == "Connessioni Pooled + TLS\nLetture (SELECT)" ==> Replica1[("DB Read Replica 1")]
    Amb == "Connessioni Pooled + TLS\nLetture (SELECT)" ==> Replica2[("DB Read Replica 2")]
```

* **Esempio Reale**: Un'applicazione legacy o serverless (o in PHP/Python sincrono) che apre e chiude una connessione PostgreSQL a ogni richiesta HTTP saturerebbe `max_connections` del database in pochi secondi. Affiancandole un container **Ambassador `PgBouncer`**, l'applicazione apre 500 connessioni locali leggere verso `PgBouncer`, che le multiplexa su sole **20 connessioni persistenti** verso PostgreSQL!

---

### 1.3 Il Pattern Adapter (Normalizzazione dell'Interfaccia)

In un sistema complesso convivono servizi moderni e componenti legacy o terze parti (es. Redis, PostgreSQL, un motore C++ proprietario), ciascuno con un formato di metriche o di stato completamente diverso.
Un **Adapter Container** espone all'esterno un'**interfaccia standardizzata e uniforme** (es. endpoint HTTP `/metrics` nel formato **Prometheus OpenMetrics**), traducendo al volo l'interfaccia nativa del container primario.

```mermaid
flowchart RL
    Prom["Prometheus Server\n(Si aspetta sempre\nGET /metrics:91xx)"]
    
    subgraph DB_Unit["Servizio Database"]
        PG[("Container PostgreSQL\n(Espone solo tabelle interne\npg_stat_activity :5432)")]
        PGExp["Adapter: postgres-exporter\n(Interroga :5432 e traduce\nin formato Prometheus :9187)"]
        PGExp -- "SQL Query locale" --> PG
    end

    subgraph Cache_Unit["Servizio Cache"]
        Redis[("Container Redis\n(Espone comando INFO :6379)")]
        RedisExp["Adapter: redis-exporter\n(Esegue INFO su :6379 e traduce\nin formato Prometheus :9121)"]
        RedisExp -- "RESP Protocol" --> Redis
    end

    Prom -- "GET :9187/metrics" --> PGExp
    Prom -- "GET :9121/metrics" --> RedisExp
```

---

## 2. Pattern Architetturali di Sistema (Multi-Tier & Distributed Patterns)

Allargando lo zoom dal singolo servizio all'intera topologia del sistema, ecco i pattern fondamentali che un System Designer progetta con i container.

### 2.1 API Gateway & Backend-For-Frontend (BFF)

Non esporre mai decine di microservizi direttamente ai client esterni (browser, app mobile). Un container **API Gateway** (Nginx, Envoy, Traefik, Kong) funge da **Single Entry Point (Reverse Proxy)** nella rete DMZ:

* **Responsabilità centralizzate nel Gateway**:
  1. Terminazione TLS/SSL e HTTP/2 o HTTP/3.
  2. Rate Limiting, IP Blocking e protezione DDoS di base.
  3. Autenticazione/Verifica del token JWT (prima ancora che la richiesta tocchi i microservizi interni).
  4. Routing basato sul path (`/api/v1/users` -> `users-service:8000`, `/api/v1/orders` -> `orders-service:8000`).
  5. Load Balancing e Health Checking attivo dei backend.

---

### 2.2 Disaccoppiamento Asincrono: Producer API + Message Broker + Worker Pool

Cosa succede se un utente chiama `POST /api/orders` e il tuo container API deve:
1. Salvare l'ordine su Postgres (5ms),
2. Generare una fattura PDF (800ms),
3. Ridimensionare un'immagine allegata (1200ms),
4. Inviare un'email tramite SMTP esterno (1500ms)?

Se esegui tutto in modo **sincrono** dentro il container `api`, la richiesta HTTP dura **3.5 secondi**, i worker thread del container `api` si saturano con poche decine di utenti contemporanei, e se il server SMTP esterno è lento, l'intero sito web si blocca!

#### ✅ La Soluzione di System Design: Split Sincrono / Asincrono

```mermaid
flowchart LR
    User(("Utente")) -- "1. POST /orders" --> API["Container: api-service\n(Stateless, CPU leggera)\nScala in base a RPS HTTP"]
    API -- "2. INSERT order (PENDING)\n(5 ms)" --> DB[("PostgreSQL")]
    API -- "3. LPUSH / Publish Event\n{order_id: 9481} (1 ms)" --> Queue[("Redis / RabbitMQ / Kafka\n(Message Broker Buffer)")]
    API -- "4. HTTP 202 Accepted\nLatenza totale: < 10 ms!" --> User

    subgraph Worker_Pool["Pool di Container: async-worker (Scalabile indipendentemente!)"]
        W1["Container Worker #1\n(CPU/RAM ottimizzate per PDF/Jobs)"]
        W2["Container Worker #2"]
        W3["Container Worker #3"]
    end

    Queue == "5. BRPOP / Consume\n(Pull al proprio ritmo)" ==> W1 & W2 & W3
    W1 & W2 & W3 -- "6. Genera PDF + Email +\nUPDATE order = COMPLETED" --> DB
```

**I 4 Vantaggi Architetturali**:
1. **Esperienza Utente Istantanea**: L'API risponde `HTTP 202 Accepted` in meno di 10 millisecondi.
2. **Peak Shaving (Assorbimento dei Picchi)**: Se durante il Black Friday arrivano 10.000 ordini in un minuto, la coda Redis/RabbitMQ fa da **ammortizzatore (buffer)**. I container `worker` smaltiscono la coda al massimo della loro velocità senza mandare in crash il database.
3. **Scaling Indipendente e Asimmetrico**: Puoi scalare `api-service` in base alla latenza HTTP e scalare `async-worker` in base alla lunghezza della coda (`queue_depth`), assegnando limiti CPU/RAM (`cgroups`) diversi ai due tipi di container (spesso usando persino la **stessa immagine Docker** ma con un `command:` diverso!).
4. **Resilienza e Automatic Retry**: Se il server email esterno è giù per 5 minuti, il messaggio resta nella coda e il container `worker` riprova con *exponential backoff* (o lo sposta in una *Dead-Letter Queue - DLQ*) senza perdere l'ordine dell'utente.

---

### 2.3 La Metodologia *Twelve-Factor App* Applicata ai Container

Ogni System Designer valuta la "Container-Readiness" di un'applicazione attraverso i principi **12-Factor**:

| Fattore | Anti-Pattern Legacy | Pattern Container-Native (System Design) |
| :--- | :--- | :--- |
| **III. Config** | File `config.prod.ini` compilati *dentro* l'immagine Docker (richiede un nuovo `docker build` per cambiare un URL!). | **Una sola immagine immutabile** promossa da Dev -> Stage -> Prod; la configurazione viene iniettata a runtime tramite Variabili d'Ambiente e Mounted Secrets/Configs. |
| **IV. Backing Services** | Distinguere tra un DB locale su disco e un DB cloud nel codice. | Qualsiasi database, cache o coda è trattato come una **risorsa collegata via URL/DNS** (`DATABASE_URL=postgresql://postgres:5432/db`), sostituibile senza toccare il codice. |
| **VI. Processes** | Salvare stato in memoria o sul filesystem locale tra due richieste. | I container sono **Stateless e Share-Nothing**; ogni stato che deve sopravvivere va in un Backing Service (DB/Redis/S3). |
| **VII. Port Binding** | Dipendere da un web server esterno preinstallato sull'host (Apache/Tomcat). | Il container è **auto-contenuto**: include la propria libreria HTTP (Uvicorn, Gunicorn, Go `net/http`, Node) ed espone il servizio facendo binding su una porta (`0.0.0.0:8000`). |
| **VIII. Concurrency** | Scalare solo verticalmente aumentando i thread in un enorme processo monolitico. | **Scale out via the process model**: dimensiona il singolo container per 1-2 vCPU e scala orizzontalmente il numero di repliche container (`--scale api=5`). |
| **IX. Disposability** | Tempi di avvio di 3 minuti e perdita di dati se il processo viene fermato. | **Fast Startup** (<2 secondi) e **Graceful Shutdown** su `SIGTERM` (smette di accettare nuove connessioni, completa quelle in volo, chiude il pool DB ed esce con `0`). |
| **XI. Logs** | L'app gestisce file `/var/log/app.log`, logrotate e compressione su disco. | L'app scrive un **flusso continuo di eventi JSON su `stdout`/`stderr`** senza preoccuparsi dello storage; l'infrastruttura container cattura e instrada lo stream. |

> 👉 **Dove vedere tutti questi pattern in azione nel codice?**
> * Il pattern **API Gateway + Backend + Redis Queue + Async Worker + Postgres + Reti Zero-Trust** è implementato e pronto da eseguire nel **[Lab 03 (`labs/lab03-microservices-system-design/`)](./labs/lab03-microservices-system-design)**.
> * Il pattern **Sidecar Log/Metrics Collector + Read-Only Root FS** è implementato nel **[Lab 04 (`labs/lab04-observability-and-sidecar/`)](./labs/lab04-observability-and-sidecar)**.
