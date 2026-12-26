# Modulo 05: Docker Compose, Grafo delle Dipendenze e Topologie Multi-Container

> **Obiettivo per il System Designer**: `docker compose` (la specifica **Compose Specification** moderna) non è solo una scorciatoia per evitare lunghi comandi `docker run`. È un **linguaggio dichiarativo di modellazione topologica** (Infrastructure-as-Code su singolo nodo): ti permette di definire il grafo di avvio basato sullo stato di salute reale dei servizi (*Readiness*), iniettare segreti senza esporli nelle variabili d'ambiente, applicare quote di risorse (`cgroups`) e attivare sottosistemi opzionali tramite `profiles`.

---

## 1. Il Problema dell'Ordine di Avvio: *Process Started* $\neq$ *Service Ready*

Uno degli errori più comuni nei sistemi distribuiti containerizzati è confondere l'**avvio del container** con la **prontezza del servizio (Readiness)**.

Se nel tuo `compose.yaml` scrivi semplicemente:
```yaml
services:
  api:
    depends_on:
      - db
```
Cosa fa Docker? Avvia il processo del container `db` (es. `postgres`) e **un millisecondo dopo** avvia `api`.
Ma PostgreSQL impiega 1–4 secondi per inizializzare la memoria condivisa, controllare il WAL e aprire il socket TCP sulla porta `5432`. Di conseguenza, `api` tenta di connettersi a `db:5432`, riceve `ECONNREFUSED` e **va in crash all'avvio**!

### Il Pattern Architetturale del Grafo delle Dipendenze DAG (Directed Acyclic Graph)

Un System Designer risolve questo problema combinando **tre livelli di difesa**:
1. **`healthcheck`** su ogni servizio stateful o infrastrutturale (`postgres`, `redis`, `rabbitmq`).
2. **`depends_on` con condizioni esplicite**:
   * `condition: service_healthy`: attendi che l'healthcheck del database passi davvero.
   * `condition: service_completed_successfully`: attendi che un job one-shot (es. **Database Migrations** o **Init Permissions**) abbia terminato con `exit code 0`!
3. **Retry con Exponential Backoff + Jitter nel codice applicativo**: perché anche se il DB era `healthy` all'avvio, in produzione può riavviarsi 3 settimane dopo per manutenzione o failover!

```mermaid
flowchart TD
    DB[("1a. postgres-db\n(healthcheck: pg_isready)")]
    Redis[("1b. redis-cache\n(healthcheck: redis-cli ping)")]
    
    Migrate["2. db-migrations (One-Shot Job)\ndepends_on: postgres-db (service_healthy)\nEsegue: alembic/prisma/flyway migrate -> Exit 0"]
    
    API["3a. api-backend\ndepends_on:\n- postgres-db (service_healthy)\n- redis-cache (service_healthy)\n- db-migrations (service_completed_successfully)"]
    
    Worker["3b. async-worker\ndepends_on:\n- postgres-db (service_healthy)\n- redis-cache (service_healthy)\n- db-migrations (service_completed_successfully)"]
    
    Gateway["4. nginx-gateway\ndepends_on:\n- api-backend (service_healthy)"]

    DB -->|"service_healthy"| Migrate
    DB -->|"service_healthy"| API & Worker
    Redis -->|"service_healthy"| API & Worker
    Migrate -->|"service_completed_successfully"| API & Worker
    API -->|"service_healthy"| Gateway
```

---

## 2. Anatomia di un `compose.yaml` Enterprise-Grade

Analizziamo un manifesto `compose.yaml` progettato secondo le best practice di System Design (usando **YAML Anchors `x-*`** per evitare duplicazioni DRY, healthcheck realistici, reti segmentate, segreti e quote risorse):

```yaml
name: ecommerce-platform

# ------------------------------------------------------------------------------
# Extension Fields (YAML Anchors): Configurazione comune riutilizzabile (DRY)
# ------------------------------------------------------------------------------
x-common-hardening: &common-hardening
  restart: unless-stopped
  init: true                        # Inietta tini come PID 1 (evita zombie, gestisce segnali)
  security_opt:
    - no-new-privileges:true        # Impedisce privilege escalation via setuid
  cap_drop:
    - ALL                           # Rimuove tutte le Linux capabilities superflue
  logging:
    driver: "json-file"
    options:
      max-size: "10m"               # Evita che i log riempiano il disco dell'host!
      max-file: "3"

services:
  # ----------------------------------------------------------------------------
  # 1. Database Relazionale (Stateful, Rete Interna Isolata)
  # ----------------------------------------------------------------------------
  postgres:
    <<: *common-hardening
    image: postgres:16.4-alpine
    shm_size: 256mb                 # Critico per query parallele di Postgres!
    environment:
      POSTGRES_USER: app_user
      POSTGRES_DB: core_db
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password  # Legge da file tmpfs, non da ENV!
    secrets:
      - db_password
    volumes:
      - pg_data:/var/lib/postgresql/data
    networks:
      - backend_internal
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app_user -d core_db -h 127.0.0.1"]
      interval: 5s
      timeout: 3s
      retries: 5
      start_period: 10s
    deploy:
      resources:
        limits:
          cpus: "1.50"
          memory: 1024M
        reservations:
          cpus: "0.50"
          memory: 512M

  # ----------------------------------------------------------------------------
  # 2. Job One-Shot: Migrazione Schema Database (Init Container Pattern)
  # ----------------------------------------------------------------------------
  db-migrate:
    image: myorg/ecommerce-api:1.4.0
    command: ["python", "-m", "alembic", "upgrade", "head"]
    restart: "no"                   # Deve girare una sola volta e terminare con Exit 0
    secrets:
      - db_password
    networks:
      - backend_internal
    depends_on:
      postgres:
        condition: service_healthy

  # ----------------------------------------------------------------------------
  # 3. Backend API Stateless (Dual-Homed: Frontend + Backend Network)
  # ----------------------------------------------------------------------------
  api:
    <<: *common-hardening
    image: myorg/ecommerce-api:1.4.0
    read_only: true                 # Filesystem del container immutabile!
    tmpfs:
      - /tmp:size=64M,mode=1777     # Unica area scrivibile in RAM
    environment:
      DB_HOST: postgres
      DB_PORT: "5432"
      DB_PASSWORD_FILE: /run/secrets/db_password
      LOG_LEVEL: info
    secrets:
      - db_password
    networks:
      - frontend_dmz
      - backend_internal
    depends_on:
      postgres:
        condition: service_healthy
      db-migrate:
        condition: service_completed_successfully
    healthcheck:
      test: ["CMD", "/app/healthcheck-cli", "--port=8000"]
      interval: 10s
      timeout: 3s
      retries: 3
      start_period: 5s
    stop_grace_period: 25s          # Tempo per chiudere le richieste in volo su SIGTERM
    deploy:
      resources:
        limits:
          cpus: "1.00"
          memory: 512M

  # ----------------------------------------------------------------------------
  # 4. API Gateway / Reverse Proxy (Unico punto d'ingresso dall'esterno)
  # ----------------------------------------------------------------------------
  gateway:
    <<: *common-hardening
    image: nginx:1.27-alpine
    ports:
      - "8080:8080"                 # Unica porta esposta sull'Host
    networks:
      - frontend_dmz
    depends_on:
      api:
        condition: service_healthy

  # ----------------------------------------------------------------------------
  # 5. Strumenti di Debug/Observability Opzionali (Attivati solo con --profile)
  # ----------------------------------------------------------------------------
  pgadmin:
    image: dpage/pgadmin4:8
    profiles: ["debug", "observability"]
    ports:
      - "127.0.0.1:5050:80"         # Esposto SOLO su localhost!
    networks:
      - backend_internal

networks:
  frontend_dmz:
    driver: bridge
  backend_internal:
    driver: bridge
    internal: true                  # Blocca qualsiasi accesso a Internet per DB e Backend!

volumes:
  pg_data:
    driver: local

secrets:
  db_password:
    file: ./secrets/db_password.txt
```

---

## 3. Cinque Dettagli Architetturali del `compose.yaml` che Fanno la Differenza

### 3.1 `secrets` vs `environment` (Perché le variabili d'ambiente sono pericolose per i segreti)
Passare password e chiavi API in `environment: DB_PASSWORD=supersecret` presenta tre rischi di sicurezza:
1. Qualsiasi comando `docker inspect <container>` mostra tutte le variabili d'ambiente in chiaro.
2. Molti framework web e crash reporter (es. Sentry, pagine d'errore di debug, dump di stato) stampano l'intero dizionario `os.environ` / `process.env` nei log quando si verifica un'eccezione!
3. Tutte le variabili d'ambiente vengono ereditate automaticamente da qualsiasi sottoprocesso invocato dall'applicazione.

**La soluzione `secrets:`**: Docker monta il segreto come un file in memoria (`tmpfs`) dentro `/run/secrets/<secret_name>` con permessi ristretti (`0400`). Le immagini ufficiali (`postgres`, `mysql`, `redis`, `wordpress`) supportano nativamente la convenzione `*_FILE` (es. `POSTGRES_PASSWORD_FILE=/run/secrets/db_password`), leggendo la password direttamente dal file in RAM senza mai metterla nelle variabili d'ambiente!

### 3.2 La Trappola della Log Rotation (`logging.options.max-size`)
Di default, Docker usa il driver `json-file` e salva ogni riga scritta su `stdout`/`stderr` in `/var/lib/docker/containers/<id>/<id>-json.log` **senza alcun limite massimo di dimensione**!
In produzione, un servizio ad alto traffico può generare un file `.log` da **50+ GB in pochi giorni**, saturando al 100% il disco dell'host e causando il crash del database e del Docker daemon.
* **Regola obbligatoria**: Configura sempre `max-size: "10m"` e `max-file: "3"` nel blocco `logging:` (o globalmente in `/etc/docker/daemon.json`).

### 3.3 Progettare un `healthcheck` Intelligente (Liveness vs Readiness)
Un healthcheck deve verificare che il processo sia vivo e in grado di rispondere, ma **attenzione alle cascate di fallimento (Cascading Failures)**:
* **Errore**: Configurare l'healthcheck di `api` in modo che a ogni check (ogni 5 secondi) esegua una query pesante sul database o chiami un servizio esterno (es. Stripe API). Se il servizio esterno rallenta per 15 secondi, tutti i tuoi container `api` diventano `unhealthy` contemporaneamente e l'orchestratore li uccide o li rimuove tutti dal load balancer (**Total Blackout autoinflitto**!).
* **Best Practice**: L'healthcheck locale del container (**Liveness**) deve essere leggerissimo (<10ms) e testare che l'event-loop / web server interno del container risponda (es. `/health/live`), mentre la verifica delle dipendenze (**Readiness**, `/health/ready`) serve al Load Balancer per decidere se inviare nuovo traffico senza uccidere il processo.

### 3.4 Multi-Environment Architecture: Override & Profiles
Come gestire **Sviluppo Locale**, **Test CI** e **Staging/Produzione** senza duplicare il file `compose.yaml`?
1. **Compose Profiles (`profiles: ["debug"]`)**: I servizi con un profilo non partono con `docker compose up`, ma solo quando richiesti esplicitamente:
   `docker compose --profile debug up -d` (perfetto per `pgadmin`, `redis-insight`, `mailhog`, `prometheus`).
2. **Layered Compose Files (`compose.yaml` + `compose.override.yaml` + `compose.prod.yaml`)**:
   * `compose.yaml`: contiene la topologia base comune a tutti gli ambienti (servizi, reti, volumi).
   * `compose.override.yaml` (letto automaticamente in locale): aggiunge i bind mounts del codice sorgente (`./src:/app/src`), il comando di live-reload (`--reload`) e le porte di debug su `127.0.0.1`.
   * `compose.prod.yaml` (usato con `docker compose -f compose.yaml -f compose.prod.yaml up -d`): rimuove i bind mounts, imposta `read_only: true`, le policy di restart e i limiti rigorosi di risorse.

### 3.5 `docker compose watch` per Sviluppo Moderno
Invece di montare l'intera directory del progetto come bind mount (che su macOS/Windows può essere lento su migliaia di piccoli file come `node_modules` e può sovrascrivere file compilati nell'immagine), la Compose Specification moderna offre la sezione `develop.watch`:
* **`action: sync`**: sincronizza istantaneamente solo i file sorgente modificati dentro il container in esecuzione.
* **`action: sync+restart`**: sincronizza un file di configurazione e riavvia il servizio.
* **`action: rebuild`**: se viene modificato `package.json` o `pyproject.toml`, ricompila automaticamente l'immagine e sostituisce il container!
