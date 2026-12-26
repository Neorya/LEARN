# Modulo 08: Produzione, Observability, Scaling e Case Studies di System Design

> **Obiettivo per il System Designer**: Nell'ultimo modulo uniamo tutti i pezzi per progettare sistemi containerizzati pronti per la produzione: costruiamo lo stack di **Observability** (Logging, Metriche, Tracing), comprendiamo esattamente dove finisce il compito di Docker su singolo nodo e dove inizia quello degli orchestratori distribuiti (**Docker Swarm**, **Kubernetes**, **Serverless Containers**), e risolviamo **3 Case Studies completi di System Design** come in un colloquio di architettura senior.

---

## 1. Observability Architecture per Sistemi Containerizzati

In un sistema a microservizi con decine di container effimeri che nascono e muoiono, non puoi fare SSH sul server ed eseguire `tail -f /var/log/syslog`. L'osservabilità si fonda su **tre pilastri disaccoppiati dai container applicativi**:

```mermaid
flowchart TB
    subgraph Containers["Container Applicativi (Stateless)"]
        App1["API Container #1"]
        App2["API Container #2"]
        Worker["Worker Container"]
    end

    subgraph Collection_Layer["Layer di Raccolta (Node-Level Daemons / Sidecars)"]
        DockerLogs["Docker Logging Driver\n(stdout/stderr JSON)"]
        Promtail["Log Shipper\n(Fluent Bit / Vector / Promtail)"]
        cAdvisor["cAdvisor\n(Legge metriche cgroups v2:\nCPU Throttling, RAM, Network I/O)"]
        OTel["OpenTelemetry Collector\n(Riceve Traces gRPC :4317)"]
    end

    subgraph Storage_Viz["Backend di Observability"]
        Loki[("Loki / OpenSearch\n(Log Aggregation)")]
        Prom[("Prometheus\n(Time-Series Metrics :\nApp /metrics + cAdvisor)")]
        Tempo[("Jaeger / Tempo\n(Distributed Tracing)")]
        Grafana["Grafana Dashboard &\nAlertmanager"]
    end

    App1 & App2 & Worker -- "1. JSON su stdout/stderr" --> DockerLogs --> Promtail --> Loki
    App1 & App2 & Worker -- "2. Espone /metrics" --> Prom
    cAdvisor -- "Metriche Kernel cgroup" --> Prom
    App1 & App2 & Worker -- "3. OTLP Spans (TraceID)" --> OTel --> Tempo
    Loki & Prom & Tempo --> Grafana
```

### 1.1 Pillar 1: Structured Logging (Perché il testo libero è inutile su larga scala)
* **Anti-Pattern**: Stampare stringhe non strutturate come `print(f"User {uid} failed payment for order {oid}")`. Quando hai 50 container che scrivono 10.000 righe al secondo, cercare e aggregare con regex è lentissimo e fragile.
* **Best Practice**: Emettere **1 riga JSON per evento su `stdout`** con campi standardizzati:
  ```json
  {"ts":"2026-11-28T20:15:02Z","level":"ERROR","service":"orders-api","trace_id":"4bf92f3577b34da6","user_id":841,"order_id":9921,"msg":"payment_declined","latency_ms":142}
  ```
  Grazie al campo `trace_id` comune a tutti i container attraversati dalla richiesta, puoi ricostruire in 1 secondo l'intero flusso attraverso API Gateway -> Orders API -> Payment Worker!

### 1.2 Pillar 2: Metriche di Sistema (`cAdvisor`) + Metriche Applicative (`Prometheus`)
Un System Designer monitora due livelli distinti di metriche:
1. **Metriche del Kernel / Cgroup (via `cAdvisor`)**:
   * `container_memory_working_set_bytes` rispetto a `container_spec_memory_limit_bytes` (quanto siamo vicini all'OOM Kill a 137?).
   * `container_cpu_cfs_throttled_periods_total` (**Metrica d'oro spesso ignorata!**): indica quante volte il kernel ha bloccato il tuo container perché ha saturato la quota `--cpus` nel periodo di 100ms. Un container può avere un utilizzo CPU medio del 60%, ma soffrire di latenze `p99` altissime perché ha micro-picchi che vengono throttlati dal cgroup!
2. **Metriche RED dell'Applicazione (via endpoint `/metrics`)**:
   * **R**ate (richieste al secondo),
   * **E**rrors (tasso di errori HTTP `5xx` o job falliti),
   * **D**uration (istogramma delle latenze: `p50`, `p95`, `p99`).

---

## 2. Dal Singolo Nodo al Cluster: Quando Docker Compose Basta e Quando Serve Kubernetes?

Una delle domande più importanti per un System Designer è: **"Qual è la complessità infrastrutturale minima necessaria per soddisfare i nostri SLA?"**

Non tutti i sistemi hanno bisogno di Kubernetes dal Giorno 1. Tuttavia, Docker Compose su singolo nodo ha limiti fisici invalicabili:

### Cosa Docker Compose su Singolo Nodo NON può fare da solo:
1. **Single Point of Failure (SPOF) Hardware**: Se l'unico server fisico/VM su cui gira Docker Compose ha un guasto hardware o viene riavviato per un aggiornamento del kernel host, l'intero sistema va offline.
2. **Self-Healing Multi-Nodo**: Se un nodo muore, Docker Compose non può riprogrammare automaticamente i container su un altro server.
3. **Horizontal Auto-Scaling Multi-Nodo**: Puoi scalare i container solo fino al limite di RAM/CPU dell'unico server host.
4. **Zero-Downtime Rolling Updates Nativi con Traffic Shifting**: Docker Compose non ha un control plane integrato per fare canary deployments o drainage graduale del traffico L7 tra versioni diverse.

### Matrice di Evoluzione Architetturale (Decision Framework)

```mermaid
flowchart LR
    S1["Fase 1: Singolo Nodo\nDocker Compose +\nReverse Proxy (Traefik/Nginx)\n< 5.000 req/min\n1-5 Sviluppatori"]
    S2["Fase 2: Multi-Nodo Semplice\nDocker Swarm oppure\nManaged Containers\n(AWS ECS / Cloud Run / Fly.io)\nAlta Affidabilità senza K8s tax"]
    S3["Fase 3: Enterprise Cluster\nKubernetes (EKS / GKE / AKS)\n20+ Microservizi, Multi-Team,\nAuto-scaling complesso,\nService Mesh & Operator"]

    S1 -- "Serve High Availability\n(Zero SPOF) o più RAM/CPU" --> S2
    S2 -- "Servono CRD, Multi-Tenancy,\nScheduling avanzato, >20 servizi" --> S3
```

| Criterio | Docker Compose (1 Nodo) | Docker Swarm / AWS ECS | Kubernetes (K8s) |
| :--- | :--- | :--- | :--- |
| **Complessità Operativa** | **Minima** (1 file `compose.yaml`) | **Bassa** (usa la stessa sintassi `compose.yaml` con `docker stack deploy`!) | **Molto Alta** (Control Plane, CNI, CSI, Ingress, RBAC, Helm, Upgrades) |
| **Tolleranza al Guasto di un Nodo (HA)** | ❌ No (1 nodo = SPOF) | ✅ Sì (Raft Consensus tra Manager nodes, rischedulazione automatica) | ✅ Sì (etcd + Scheduler avanzato con Pod Anti-Affinity e Topology Spread) |
| **Zero-Downtime Rolling Updates** | Limitato (richiede script/proxy) | ✅ Nativo (`update_config`: `parallelism`, `delay`, `order: start-first`, `failure_action: rollback`) | ✅ Nativo e avanzato (RollingUpdate, Argo Rollouts Canary / Blue-Green) |
| **Networking Multi-Host** | ❌ Solo locale (`bridge`) | ✅ Rete `overlay` VXLAN integrata (con opzione `encrypted` IPsec in 1 flag) | ✅ CNI Plugin avanzati (Cilium eBPF, Calico, NetworkPolicies granulari) |

> [!TIP]
> **La Lezione per il System Designer**:
> Tutto ciò che hai imparato in questo corso (**Immagini Multi-Stage OCI, PID 1 & Graceful Shutdown su `SIGTERM`, Healthchecks Readiness/Liveness, Statelessness, Volumi, Cgroup limits, Security Hardening non-root/read-only, Pattern Sidecar/Ambassador**) si trasferisce **1:1 senza modifiche a Kubernetes, AWS ECS, Nomad o Cloud Run**! Kubernetes non esegue altro che gli stessi container OCI tramite `containerd` e `runc`.

---

## 3. Tre Case Studies Completi di System Design (Pronti per Colloquio / Produzione)

Vediamo come combinare tutti i moduli del corso per rispondere a tre scenari classici di progettazione architetturale.

---

### Case Study 1: Piattaforma E-Commerce / SaaS su Singolo Nodo Robusto (Budget-Conscious, High Throughput)

* **Requisito**: Progettare l'infrastruttura containerizzata per una startup B2B SaaS con 2.000 utenti attivi simultanei, budget contenuto (1 server dedicato da 16 vCPU, 64 GB RAM, NVMe in RAID-1), garantendo sicurezza, zero perdita dati e deploy senza interruzioni.
* **Soluzione Architetturale del System Designer**:
  1. **Topologia di Rete Dual-Tier**:
     * `dmz_net` (`bridge`): ospita un reverse proxy **Traefik** o **Nginx** (unico container con porte `80`/`443` esposte sull'host, gestisce TLS Let's Encrypt e HTTP/2).
     * `core_internal_net` (`bridge`, `internal: true`): ospita le repliche dell'API, i worker, PostgreSQL e Redis. Nessun accesso diretto da o verso Internet.
  2. **Compute & Zero-Downtime Deploy**:
     * L'API stateless gira con **4 repliche container** (`cpus: 2.0, memory: 2G` ciascuna), `init: true`, `read_only: true`, e handler `SIGTERM` (`stop_grace_period: 20s`).
     * Durante il deploy di una nuova versione, si avviano prima i nuovi container (`--scale api=8`), si attende che il loro `healthcheck` diventi `healthy`, Traefik li aggiunge automaticamente al pool di load balancing, e poi si invia `SIGTERM` ai 4 vecchi container (**Pattern `start-first` / Rolling Replacement**).
  3. **Data Layer & Backup**:
     * PostgreSQL gira con Named Volume su disco NVMe (`shm_size: 2gb`, `cpus: 4.0`, `memory: 16G`).
     * Un container **Sidecar di Backup (`pg-backup-worker`)** sulla rete `backup_egress_net` esegue ogni ora `pg_dump` compresso + shipping continuo dei file WAL verso un bucket S3/Backblaze esterno cifrato (garantendo Point-In-Time Recovery se l'intero server andasse distrutto).

---

### Case Study 2: Pipeline di Elaborazione Video / Documenti ad Alto Carico CPU/RAM (Protection from Noisy Neighbors & OOM)

* **Requisito**: Gli utenti caricano file PDF o video che devono essere convertiti/analizzati con OCR/AI. Ogni elaborazione consuma 100% di 2 core CPU per 30 secondi e fino a 1.5 GB di RAM. Se 50 utenti caricano un file contemporaneamente, l'API web non deve rallentare né andare in crash per esaurimento memoria (OOM).
* **Soluzione Architetturale del System Designer**:
  1. **Disaccoppiamento Totale con Coda e Object Storage**:
     * Il container `upload-api` non elabora mai il file in memoria: streamma il file direttamente su un container **MinIO (S3-compatible)** o volume condiviso, pubblica un messaggio JSON `{job_id, file_key}` su **Redis / RabbitMQ** e restituisce subito `202 Accepted` con un endpoint di polling/WebSocket.
  2. **Isolamento Cgroup Rigido tra API e Worker**:
     * `upload-api` ha una **prenotazione garantita** (`reservations: cpus: 2.0, memory: 1G`).
     * I container `ocr-worker` hanno un **tetto rigido** (`limits: cpus: 2.0, memory: 2G`, `pids_limit: 128`) e girano con un numero fisso di repliche (es. 4 worker che processano 1 messaggio alla volta dalla coda = concorrenza massima controllata di 4 job pesanti in parallelo!).
  3. **Sicurezza Air-Gapped per il Parsing di File Untrusted**:
     * Poiché i parser PDF/Video (`ffmpeg`, `ghostscript`, `ImageMagick`) sono storicamente soggetti a vulnerabilità RCE nei file caricati dagli utenti, i container `ocr-worker` vengono eseguiti su una rete **`internal: true`**, con **`read_only: true`**, **`cap_drop: [ALL]`**, **`security_opt: [no-new-privileges:true]`** e utente non-root (`USER 10001`). Anche se un PDF malevolo sfruttasse un bug nel parser C, l'attaccante si troverebbe intrappolato in un container senza rete Internet, senza permessi di root, con filesystem in sola lettura e senza shell!

---

### Case Study 3: Migrazione Graduale di un Monolite Legacy verso Microservizi (*Strangler Fig Pattern*)

* **Requisito**: Un'azienda ha un vecchio monolite PHP/Java di 10 anni fa che deve essere progressivamente sostituito da nuovi microservizi in Go/Python senza mai spegnere il sistema e mantenendo lo stesso dominio `api.company.com`.
* **Soluzione Architetturale del System Designer (*Strangler Fig con Container Gateway*)**:

```mermaid
flowchart LR
    Clients(("Client\napi.company.com")) ==> Gateway["Container: API Gateway\n(Nginx / Envoy / Traefik)\nRouting L7 per Path"]

    Gateway -- "/api/v1/auth/* (Nuovo!)\n/api/v1/payments/* (Nuovo!)" --> NewAuth["Container: auth-service\n(Go Distroless)"] & NewPay["Container: payment-service\n(Python Slim)"]
    Gateway -- "/* (Fallback: tutto il resto)" --> Monolith["Container: legacy-monolith\n(Immagine incapsulata)"]

    NewAuth & NewPay --> NewDB[("Nuovi DB Isolati")]
    Monolith --> LegacyDB[("Legacy DB")]
```

  1. **Fase 1 (Containerize the Monolith & Put a Gateway in Front)**: Si incapsula il monolite in un'immagine Docker e si posiziona davanti un container **API Gateway** (Nginx/Envoy). Inizialmente il 100% delle rotte (`/*`) viene inoltrato al container `legacy-monolith`.
  2. **Fase 2 (Extract & Intercept per Bounded Context)**: Si estrae il primo dominio (es. `/api/v1/payments`), lo si distribuisce come nuovo container `payment-service` sulla stessa rete Docker del Gateway, e si aggiorna la regola di routing L7 del Gateway per inviare `/api/v1/payments/*` al nuovo container mentre tutte le altre rotte continuano ad andare al monolite.
  3. **Fase 3 (Canary & Rollback Istantaneo)**: Grazie al Gateway containerizzato, se il nuovo `payment-service` mostra errori, basta cambiare il peso nel Gateway (o ripristinare la rotta verso `legacy-monolith`) in meno di 1 secondo senza toccare il DNS dei clienti!

---

## 4. Checklist Finale di Produzione del System Designer

Prima di portare qualsiasi architettura Docker in produzione, verifica questi **12 punti**:

- [ ] **Immagine**: Multi-stage build, base image minimale (`slim`/`alpine`/`distroless`), tag immutabile (mai `:latest`), `.dockerignore` presente.
- [ ] **Processo PID 1**: `ENTRYPOINT` in *Exec Form* (`["cmd", "arg"]`), `init: true` abilitato, gestione di `SIGTERM` per il Graceful Shutdown testata.
- [ ] **Sicurezza Utente**: Il container gira come utente non-root (`USER 10001:10001`), `cap_drop: [ALL]` e `no-new-privileges:true`.
- [ ] **Filesystem**: `read_only: true` sui servizi stateless con `tmpfs` su `/tmp` (`noexec,nosuid,nodev`).
- [ ] **Stato & Storage**: Nessun dato persistente scritto nell'OverlayFS; Named Volumes dedicati per i DB; `shm_size` adeguato per PostgreSQL.
- [ ] **Networking**: Reti segmentate (`frontend_dmz` vs `backend_internal` con `internal: true`); nessuna porta `-p` esposta sull'host per DB, cache o code.
- [ ] **Ordine di Avvio**: `healthcheck` configurato su ogni servizio + `depends_on` con `service_healthy` / `service_completed_successfully`.
- [ ] **Risorse (`cgroups`)**: Limiti `memory` e `cpus` impostati su ogni singolo container per prevenire il problema del *Noisy Neighbor*.
- [ ] **Segreti**: Password e chiavi montate tramite `secrets:` (`/run/secrets/*`) e non esposte in chiaro nelle variabili d'ambiente o nei layer dell'immagine.
- [ ] **Log Management**: Log strutturati JSON su `stdout`/`stderr` + rotazione obbligatoria configurata (`max-size: "10m"`, `max-file: "3"`).
- [ ] **Restart Policy**: `restart: unless-stopped` (o `on-failure`) sui servizi long-running; `restart: "no"` sui job di migrazione one-shot.
- [ ] **Backup & Disaster Recovery**: Procedura testata di dump atomico (`pg_dump` / snapshot) dei volumi stateful e test di restore su un container pulito.
