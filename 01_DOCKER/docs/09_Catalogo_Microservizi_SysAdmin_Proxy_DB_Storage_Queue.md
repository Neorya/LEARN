# Modulo 09: Catalogo Microservizi SysAdmin su Docker (Parte I) — Reverse Proxy, Database, Storage & Message Brokers

> **Obiettivo del System Administrator**: Conoscere **quali container infrastrutturali** compongono il "coltellino svizzero" di un SysAdmin moderno, **quando scegliere uno rispetto a un altro** (es. Nginx vs Traefik vs HAProxy, RabbitMQ vs Kafka, MinIO vs NFS), quali porte/volumi richiedono e **quali parametri di hardening e tuning** servono in produzione su Docker.

---

## 🗺️ Mappa Completa dei Microservizi Infrastrutturali di un SysAdmin

```mermaid
flowchart TB
    Internet(("Utenti / Internet")) ==> Edge

    subgraph Edge["1. Edge / Ingress & Load Balancing"]
        T["Traefik / Nginx / Caddy / HAProxy"]
    end

    subgraph Security_Net["2. Identità, Segreti, DNS & VPN (Modulo 10)"]
        IAM["Keycloak (OIDC/SSO) • HashiCorp Vault\nCoreDNS / Pi-hole • WireGuard VPN • Socket Proxy"]
    end

    subgraph Data["3. Data, Cache & Object Storage"]
        DB["PostgreSQL (+ PgBouncer) • MariaDB\nRedis / Valkey • MinIO (S3) • OpenSearch"]
    end

    subgraph Async["4. Message Brokers & Event Streaming"]
        MQ["RabbitMQ (AMQP) • Apache Kafka (KRaft) • NATS"]
    end

    subgraph Obs["5. Observability & Ops (Modulo 10)"]
        MON["Prometheus + cAdvisor + Grafana + Loki\nUptime Kuma • Dozzle • Private Registry • Backup Sidecar"]
    end

    Edge --> Data & Async
    Security_Net -.-> Edge & Data
    Obs -.-> Edge & Data & Async
```

---

## 1. Famiglia 1: Reverse Proxy, Ingress, Load Balancing & TLS Automatico

Un System Administrator **non espone mai direttamente le porte dei microservizi applicativi sull'host**: mette sempre un **Reverse Proxy** davanti per terminare HTTPS/TLS, fare routing per dominio/path, applicare Rate Limiting e bilanciare il carico.

| Microservizio | Immagine Ufficiale | Porte | Punto di Forza & Quando Sceglierlo |
| :--- | :--- | :---: | :--- |
| **Nginx** | `nginx:1.27-alpine` | `80`, `443` | **Standard universale**: velocissimo nel servire file statici, reverse proxy L7, caching HTTP e rate limiting. Configurazione statica (`nginx.conf`). |
| **Traefik** | `traefik:v3.2` | `80`, `443`, `8080` | **Nativo per Docker!** Scopre automaticamente i nuovi container leggendo le **Docker Labels** (zero riavvii!), gestisce **Let's Encrypt HTTPS automatico** e middleware (BasicAuth, RateLimit, StripPrefix). |
| **HAProxy** | `haproxy:3.0-alpine` | `80`, `443`, `8404` | **Re del Load Balancing L4 & L7 ad altissimo throughput**: insuperabile per bilanciare connessioni TCP stateful (es. pool di database PostgreSQL/Galera), healthcheck avanzati e statistiche live. |
| **Caddy** | `caddy:2-alpine` | `80`, `443` | **Semplicità estrema**: `Caddyfile` da 4 righe con **HTTPS automatico di default** (Let's Encrypt / ZeroSSL) e supporto HTTP/3 QUIC out-of-the-box. |

### Configurazione Production-Ready: Traefik v3 con Discovery Dinamico via Labels
```yaml
services:
  traefik:
    image: traefik:v3.2
    command:
      - "--providers.docker=true"
      - "--providers.docker.exposedbydefault=false"   # Zero-Trust: espone SOLO container con enable=true!
      - "--entrypoints.web.address=:80"
    ports:
      - "80:80"
    volumes:
      # In produzione usa un Docker Socket Proxy (vedi Modulo 10) invece di montare il socket diretto!
      - /var/run/docker.sock:/var/run/docker.sock:ro
    networks:
      - proxy_net

  whoami-app:
    image: traefik/whoami:v1.10
    networks:
      - proxy_net
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.whoami.rule=Host(`app.localhost`)"
      - "traefik.http.services.whoami.loadbalancer.server.port=80"
```

---

## 2. Famiglia 2: Database Relazionali, Connection Pooler, Cache & Object Storage

### 2.1 PostgreSQL + PgBouncer (Ambassador Pattern)
* **Immagine**: `postgres:16-alpine` (porta interna `5432`) + `edoburu/pgbouncer:latest` (porta `6432`).
* **Volume Critico**: `/var/lib/postgresql/data` *(SEMPRE Named Volume, mai OverlayFS!)*.
* **Healthcheck**: `["CMD-SHELL", "pg_isready -U $POSTGRES_USER -d $POSTGRES_DB"]`.
* **Trappole di Produzione SysAdmin**:
  1. Imposta sempre **`shm_size: 256mb`** (o `1gb+` su DB grandi) per evitare crash delle query parallele sul `/dev/shm` di default da 64 MB!
  2. Imposta **`stop_grace_period: 30s`** per dare a Postgres il tempo di fare il checkpoint WAL su `SIGTERM`.
  3. Metti davanti **`PgBouncer`** (`POOL_MODE=transaction`) quando decine di microservizi o serverless worker aprono centinaia di connessioni simultanee.

### 2.2 MariaDB / MySQL
* **Immagine**: `mariadb:11.4` (porta `3306`).
* **Volume Critico**: `/var/lib/mysql`.
* **Healthcheck**: `["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]`.
* **Tuning chiave**: Passa `--character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci --innodb-buffer-pool-size=512M` (allinea il buffer pool al ~60-70% del limite RAM del container!).

### 2.3 Redis / Valkey (In-Memory Cache, Session Store, Rate Limiting & Queue)
* **Immagine**: `redis:7.4-alpine` oppure il fork open-source della Linux Foundation **`valkey/valkey:8-alpine`** (porta `6379`).
* **Healthcheck**: `["CMD", "redis-cli", "ping"]`.
* **Due Modalità Architetturali da SysAdmin**:
  * **Come Cache pura**: disabilita la persistenza su disco (`--save "" --appendonly no`) e imposta un tetto rigido di memoria con eviction policy LRU (`--maxmemory 256mb --maxmemory-policy allkeys-lru`), altrimenti Redis va in OOM Kill (`Exit 137`)!
  * **Come Store Persistente / Code**: attiva **AOF** (`--appendonly yes --appendfsync everysec`) su un Named Volume `/data` e imposta `--requirepass` (o file `users.acl`).

### 2.4 MinIO (Object Storage S3-Compatible Self-Hosted)
* **Perché ogni SysAdmin deve conoscerlo**: Ti dà un vero **Amazon S3 privato** sul tuo server o in laboratorio per salvare upload utenti, backup di PostgreSQL, log archiviati, o il **Remote State di Terraform**!
* **Immagine**: `minio/minio:latest` | **Porte**: `9000` (API S3) e `9001` (Console Web).
* **Volume Critico**: `/data` | **Command**: `server /data --console-address ":9001"`.
* **Healthcheck**: `["CMD", "mc", "ready", "local"]`.

---

## 3. Famiglia 3: Message Brokers & Event Streaming (Disaccoppiamento Asincrono)

| Microservizio | Immagine | Porte | Modello & Quando Sceglierlo |
| :--- | :--- | :---: | :--- |
| **RabbitMQ** | `rabbitmq:4.0-management-alpine` | `5672` (AMQP), `15672` (UI) | **Smart Broker / Dumb Consumer**: routing complesso tramite *Exchanges* (Direct, Topic, Fanout), retry con Dead-Letter Queues, code di task per worker. |
| **Apache Kafka (KRaft)** | `apache/kafka:3.8.0` *(o `redpandadata/redpanda`)* | `9092` | **Distributed Commit Log (Event Streaming)**: milioni di eventi/sec, **retention persistente** (puoi rileggere gli eventi di 3 giorni fa!), più Consumer Group indipendenti sullo stesso topic. *(In Kafka 3.8+ usa **KRaft mode**: non serve più ZooKeeper!)*. |
| **NATS** | `nats:2.10-alpine` | `4222`, `8222` (Mon) | **Ultra-leggero (~15 MB RAM!)**: latenza sub-millisecondo, Pub/Sub + Request/Reply + persistenza **JetStream**; perfetto per microservizi Go/Rust/IoT! |

> **Trappola di Produzione su RabbitMQ / Kafka**:
> * Su **RabbitMQ** imposta sempre **`hostname: rabbitmq`** esplicito nel `compose.yaml`! Perché RabbitMQ usa l'`hostname` del container come nome del proprio nodo Erlang (`rabbit@<hostname>`) per salvare il database Mnesia in `/var/lib/rabbitmq`: se l'hostname cambia al riavvio del container, perdi l'accesso alle tue code e agli utenti salvati nel volume!
> * Su **Kafka** in Docker, il 90% degli errori di connessione nasce da **`KAFKA_ADVERTISED_LISTENERS`**: devi configurare **due listener separati** (es. `INTERNAL://kafka:29092` per gli altri container sulla rete Docker e `EXTERNAL://localhost:9092` per i client sull'host!).
