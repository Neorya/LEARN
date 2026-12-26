# 🐳 Docker per System Designer: Corso Completo & Laboratorio Architetturale

Benvenuto nel corso **Docker: Dai Fondamenti al System Design**.
Questa directory è organizzata come un **percorso ingegneristico completo** pensato non solo per insegnarti i comandi della CLI di Docker, ma per farti ragionare come un **System Designer / Cloud Architect**: comprendere cosa accade nel kernel Linux, progettare topologie di rete isolate, gestire lo stato e la persistenza senza colli di bottiglia I/O, applicare pattern architetturali (Sidecar, API Gateway, 12-Factor, Outbox/Worker) e mettere in sicurezza un'infrastruttura containerizzata in produzione.

---

## 📚 Materiali PDF Pronti per lo Studio

Nella root del progetto trovi due documenti PDF tipografici pronti da leggere su tablet, stampare o tenere come manuale di riferimento:

1. 📘 **[Docker_System_Design_Masterbook.pdf](./Docker_System_Design_Masterbook.pdf)**
   *Il manuale completo (da zero ad architetture distribuite)*: include diagrammi architetturali vettoriali, analisi dei trade-off, internals del kernel Linux, pattern di System Design, sicurezza e casi studio reali.
2. ⚡ **[Docker_Architecture_CheatSheet.pdf](./Docker_Architecture_CheatSheet.pdf)**
   *Riferimento rapido per System Designer*: matrici decisionali (Volumes vs Bind vs tmpfs, Bridge vs Host vs Overlay), anatomia di un `Dockerfile` e `docker-compose.yml` enterprise, comandi di debugging avanzato e checklist di produzione.
3. 🛠️ **[Docker_SysAdmin_Microservices_Catalog.pdf](./Docker_SysAdmin_Microservices_Catalog.pdf)**
   *Catalogo operativo dei 20+ microservizi infrastrutturali SysAdmin su Docker*: Reverse Proxy (Nginx/Traefik/HAProxy/Caddy), DB & Storage (PostgreSQL+PgBouncer, Redis/Valkey, MinIO), Message Brokers (RabbitMQ, Kafka KRaft, NATS), Observability (Prometheus, cAdvisor, Grafana, Loki, Uptime Kuma, Dozzle) e Sicurezza/Ops (Docker Socket Proxy, Vault, Keycloak, WireGuard, Registry).

*(I sorgenti LaTeX sono disponibili in [`src_pdf/`](./src_pdf) per qualsiasi personalizzazione).*

---

## 🗺️ Mappa del Corso (Moduli Markdown)

Ogni modulo in [`docs/`](./docs) affronta la teoria, l'architettura sotto il cofano ("Under the Hood"), i **Trade-off di System Design** e gli esercizi pratici.

```mermaid
flowchart LR
    M0["00. Comandi CLI &\nIstruzioni Base"] --> M1["01. Fondamenti &\nLinux Internals"]
    M1 --> M2["02. Image Engineering\n& Multi-Stage"]
    M2 --> M3["03. Storage, Stato\n& Persistenza I/O"]
    M3 --> M4["04. Networking &\nService Discovery"]
    M4 --> M5["05. Docker Compose &\nTopologie Locali"]
    M5 --> M6["06. System Design\nContainer Patterns"]
    M6 --> M7["07. Security Hardening,\nPID 1 & Resilienza"]
    M7 --> M8["08. Produzione, Scaling\n& Case Studies"]
```

### Parte 0 — Basi Pratiche: Comandi CLI e Istruzioni `Dockerfile`
* **[Modulo 00 — Guida Completa ai Comandi CLI e alle Istruzioni Base di Docker](./docs/00_Comandi_e_Istruzioni_Base_Docker.md)**
  * *Cosa imparerai*: Differenza pratica tra `Dockerfile`, Immagine e Container; tutti i comandi CLI (`docker pull`, `build`, `run`, `ps`, `logs`, `exec`, `cp`, `stop`, `rm`, `stats`, `inspect`, `prune`) e i loro flag (`-d`, `-it`, `-p`, `-e`, `-v`, `--rm`); tutte le istruzioni del `Dockerfile` (`FROM`, `WORKDIR`, `RUN` vs `CMD` vs `ENTRYPOINT`, `COPY` vs `ADD`, `ARG` vs `ENV`, `EXPOSE`, `USER`) e i comandi base di `docker compose`.

### Parte I — Fondamenti & Internals del Kernel
* **[Modulo 01 — Fondamenti e Linux Internals](./docs/01_Fondamenti_e_Linux_Internals.md)**
  * *Cosa imparerai*: Perché i container **non** sono mini-VM; `namespaces` (isolamento della vista), `cgroups v2` (controllo delle risorse), `OverlayFS` (Copy-on-Write); architettura disaccoppiata `dockerd` → `containerd` → `containerd-shim` → `runc` (OCI).
  * *Focus System Design*: Overhead di virtualizzazione vs containerizzazione, densità di calcolo, noisy neighbor problem, live daemon upgrades senza downtime.

* **[Modulo 02 — Image Engineering & Multi-Stage Builds](./docs/02_Image_Engineering_e_MultiStage.md)**
  * *Cosa imparerai*: Anatomia di un'immagine OCI (Manifest, Config JSON, Tarball Layers), determinismo del layer caching, **Multi-stage builds**, BuildKit (cache mounts, secret mounts), Base Images (`alpine` musl vs `debian-slim` glibc vs `distroless` vs `scratch`).
  * *Focus System Design*: Impatto della dimensione dell'immagine sul **Cold Start** e sull'autoscaling, Supply Chain Security e immutabilità degli artefatti.

### Parte II — Stato, Rete e Topologie Multi-Container
* **[Modulo 03 — Storage, Stato e Persistenza](./docs/03_Storage_Stato_e_Persistenza.md)**
  * *Cosa imparerai*: Perché il layer scrivibile del container è un anti-pattern per i dati; penalità prestazionali del Copy-on-Write (`copy_up`); **Named Volumes** vs **Bind Mounts** vs **tmpfs**; eseguire Database (PostgreSQL, Redis) in container in modo sicuro.
  * *Focus System Design*: Separazione tra servizi *Stateless* (scalabili orizzontalmente) e *Stateful*, IOPS tuning, atomicità dei backup e strategie di migrazione dello schema.

* **[Modulo 04 — Networking, Topologie e Service Discovery](./docs/04_Networking_e_Service_Discovery.md)**
  * *Cosa imparerai*: Come funziona il networking Linux sotto Docker (`veth` pairs, bridge virtuale `docker0`, `iptables`/NAT, server DNS embedded `127.0.0.11`); driver `bridge`, `host`, `none`, `macvlan`, `overlay`.
  * *Focus System Design*: Segmentazione di rete **Zero-Trust** (DMZ / Frontend Network vs Backend Data Network), Service Discovery basato su DNS, eliminazione delle porte esposte inutilmente.

* **[Modulo 05 — Docker Compose e Orchestrazione di Topologie](./docs/05_Docker_Compose_e_Local_Topology.md)**
  * *Cosa imparerai*: Modellare un intero sistema distribuito come codice dichiarativo (`compose.yaml`); grafo delle dipendenze con `depends_on` e `healthcheck` (Readiness vs Liveness); `profiles`, `secrets`, `configs`, e limiti di risorse (`cpus`, `mem_limit`).
  * *Focus System Design*: Prevenire le cascate di fallimento all'avvio (*Startup Race Conditions*), parità Dev/Stage/Prod (12-Factor App), simulazione locale di topologie cloud.

### Parte III — System Design, Sicurezza e Produzione
* **[Modulo 06 — System Design Patterns per Container](./docs/06_System_Design_Patterns.md)**
  * *Cosa imparerai*: I pattern fondamentali dell'architettura a microservizi containerizzata: **Sidecar Pattern** (logging, proxy, mTLS), **Ambassador Pattern**, **Adapter Pattern**, **API Gateway / BFF**, **Async Worker + Message Queue**, **Init Container**.
  * *Focus System Design*: Coesione del singolo processo vs responsabilità trasversali (cross-cutting concerns), disaccoppiamento temporale e spaziale.

* **[Modulo 07 — Security Hardening, PID 1 e Resilienza](./docs/07_Security_Hardening_e_Resilienza.md)**
  * *Cosa imparerai*: Il problema del **PID 1** (processi zombie, gestione di `SIGTERM` per il **Graceful Shutdown**, `tini` / `--init`); Linux Capabilities (`cap_drop: ALL`), `no-new-privileges`, `read_only` root filesystem, profili `seccomp`, **OOM Killer** e exit codes (`137`, `143`, `126`, `127`).
  * *Focus System Design*: Defense-in-Depth, Zero-Downtime Deployments (drain delle connessioni HTTP/DB prima della terminazione), prevenzione della Container Escape.

* **[Modulo 08 — Produzione, Scaling e Case Studies di System Design](./docs/08_Produzione_Scaling_e_Case_Studies.md)**
  * *Cosa imparerai*: I tre pilastri dell'Observability in Docker (Structured Logging su `stdout`/`stderr`, metriche cAdvisor/Prometheus, Distributed Tracing); quando basta un singolo nodo Docker Compose e quando passare a un orchestratore cluster (**Docker Swarm** vs **Kubernetes** vs **Managed Serverless Containers**); **3 Case Studies completi di System Design**.
  * *Focus System Design*: Capacity planning, High Availability, SPOF (Single Point of Failure), e risposte strutturate da colloquio di System Design.

### Parte IV — Il Coltellino Svizzero del System Administrator su Docker
* **[Modulo 09 — Catalogo Microservizi SysAdmin (Parte I): Reverse Proxy, Database, Storage S3 & Message Brokers](./docs/09_Catalogo_Microservizi_SysAdmin_Proxy_DB_Storage_Queue.md)**
  * *Cosa imparerai*: Nginx, Traefik v3 (discovery via labels), HAProxy, Caddy; PostgreSQL + PgBouncer, MariaDB, Redis/Valkey, MinIO (S3 self-hosted); RabbitMQ, Apache Kafka (KRaft) e NATS con configurazioni di produzione, volumi, healthcheck e trappole comuni.
* **[Modulo 10 — Catalogo Microservizi SysAdmin (Parte II): Observability, IAM, Segreti, VPN, Socket Proxy & Ops](./docs/10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops.md)**
  * *Cosa imparerai*: Prometheus, cAdvisor, Node Exporter, Grafana, Loki/Promtail, Uptime Kuma, Dozzle; **Docker Socket Proxy** (Zero-Trust su `/var/run/docker.sock`), HashiCorp Vault, Keycloak (SSO/OIDC), CoreDNS/Pi-hole, WireGuard VPN, Private Registry/Harbor, Gitea, Mailpit e Backup Sidecar.

---

## 🧪 Laboratori Pratici Guidati Passo-Passo (`labs/`)

Nella cartella [`labs/`](./labs) trovi **4 laboratori interattivi (*Learn by Doing*)**: ogni cartella contiene **solo il tutorial `README.md` passo-passo** (senza file di codice già pronti), così potrai progettare, scrivere ed eseguire tu stesso i `Dockerfile`, gli script e i `compose.yaml`, con suggerimenti a scomparsa (`<details>`) per verificare la tua soluzione:

| Laboratorio | Tutorial Passo-Passo | Concetto Architetturale che Costruirai |
| :--- | :--- | :--- |
| **Lab 00A: Padronanza della CLI di Docker** | [`labs/lab00a-comandi-cli-base/README.md`](./labs/lab00a-comandi-cli-base/README.md) | Eseguire container usa-e-getta (`--rm`), interattivi (`-it`), in background (`-d`), mappare porte (`-p`), usare `logs`, `exec`, `cp`, `stats`, variabili `-e` e volumi `-v`. |
| **Lab 00B: Il tuo Primo `Dockerfile` da Zero** | [`labs/lab00b-primo-dockerfile-da-zero/README.md`](./labs/lab00b-primo-dockerfile-da-zero/README.md) | Scrivere un `Dockerfile` riga per riga e toccare con mano la differenza tra `ARG` ed `ENV`, tra `RUN` (build-time) e `ENTRYPOINT`/`CMD` (run-time), `WORKDIR` e `USER`. |
| **Lab 01: PID 1, Segnali & Graceful Shutdown** | [`labs/lab01-internals-and-pid1/README.md`](./labs/lab01-internals-and-pid1/README.md) | Ispezionare `/proc/<pid>/ns` e `cgroups v2`, riprodurre il blocco di 10s (`Exit Code 137`) della *Shell Form* e scrivere un container con **Graceful Shutdown** su `SIGTERM` (`Exit Code 0`). |
| **Lab 02: Multi-Stage & Hardening Estremo** | [`labs/lab02-multistage-optimization/README.md`](./labs/lab02-multistage-optimization/README.md) | Scrivere un Dockerfile Multi-Stage + `.dockerignore` per ridurre un microservizio da ~450 MB (con compilatori ed esecuzione `root`) a ~7 MB (o 20 KB con `FROM scratch`). |
| **Lab 03: Architettura Microservizi 3-Tier + Worker** | [`labs/lab03-microservices-system-design/README.md`](./labs/lab03-microservices-system-design/README.md) | Progettare da zero **Nginx API Gateway + API + Redis Queue + Async Worker + Postgres** su due reti Zero-Trust (`frontend_dmz` e `backend_internal` con `internal: true`), healthchecks e scaling. |
| **Lab 04: Pattern Sidecar & Observability** | [`labs/lab04-observability-and-sidecar/README.md`](./labs/lab04-observability-and-sidecar/README.md) | Costruire un **Init Container** per i permessi dei volumi, un **Volume Sidecar (`:ro`)** per il log shipping e un **Network Sidecar (`network_mode: "service:..."`)** che condivide il loopback `127.0.0.1` come un Pod Kubernetes. |
| **Lab 05: Edge Stack Zero-Trust (Traefik + Socket Proxy + Dozzle)** | [`labs/lab05-sysadmin-edge-stack-traefik-socketproxy/README.md`](./labs/lab05-sysadmin-edge-stack-traefik-socketproxy/README.md) | Costruire un Ingress dinamico con **Traefik v3** e **Dozzle** senza mai montare `/var/run/docker.sock` direttamente nei servizi esposti grazie a **`docker-socket-proxy`** su rete `internal: true`. |
| **Lab 06: Observability Stack (Prometheus + cAdvisor + Grafana)** | [`labs/lab06-sysadmin-observability-prometheus-cadvisor-grafana/README.md`](./labs/lab06-sysadmin-observability-prometheus-cadvisor-grafana/README.md) | Distribuire lo stack di monitoraggio standard SysAdmin per raccogliere metriche kernel `cgroups` (`CPU throttling`, `Working Set RAM`) con **cAdvisor**, interrogarle in **PromQL** e visualizzarle su **Grafana**. |

---

## 🚀 Come Studiare con Questo Repository

1. **Inizia dal PDF Masterbook o dal Modulo 01**:
   Apri [Docker_System_Design_Masterbook.pdf](./Docker_System_Design_Masterbook.pdf) oppure leggi [docs/01_Fondamenti_e_Linux_Internals.md](./docs/01_Fondamenti_e_Linux_Internals.md).
2. **Sperimenta nei Laboratori**:
   Dopo i moduli 1-2, entra in `labs/lab01-internals-and-pid1` e `labs/lab02-multistage-optimization`.
   Dopo i moduli 3-7, esplora ed esegui `labs/lab03-microservices-system-design` e `labs/lab04-observability-and-sidecar`.
3. **Usa il Cheat Sheet durante la progettazione**:
   Tieni aperto [Docker_Architecture_CheatSheet.pdf](./Docker_Architecture_CheatSheet.pdf) quando devi scegliere il driver di rete, il tipo di storage o scrivere un `docker-compose.yml` di produzione.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 00: Guida Completa ai Comandi CLI e alle Istruzioni Base di Docker | [MD](./docs/00_Comandi_e_Istruzioni_Base_Docker.md) | [Dispensa PDF](./lezioni/00_Comandi_e_Istruzioni_Base_Docker/dispensa_00_Comandi_e_Istruzioni_Base_Docker.pdf) | [Slide PDF](./lezioni/00_Comandi_e_Istruzioni_Base_Docker/slide_00_Comandi_e_Istruzioni_Base_Docker.pdf) |
| **02** | Modulo 01: Fondamenti e Linux Internals — Dal Kernel all'Architettura OCI | [MD](./docs/01_Fondamenti_e_Linux_Internals.md) | [Dispensa PDF](./lezioni/01_Fondamenti_e_Linux_Internals/dispensa_01_Fondamenti_e_Linux_Internals.pdf) | [Slide PDF](./lezioni/01_Fondamenti_e_Linux_Internals/slide_01_Fondamenti_e_Linux_Internals.pdf) |
| **03** | Modulo 02: Image Engineering, BuildKit e Multi-Stage Builds | [MD](./docs/02_Image_Engineering_e_MultiStage.md) | [Dispensa PDF](./lezioni/02_Image_Engineering_e_MultiStage/dispensa_02_Image_Engineering_e_MultiStage.pdf) | [Slide PDF](./lezioni/02_Image_Engineering_e_MultiStage/slide_02_Image_Engineering_e_MultiStage.pdf) |
| **04** | Modulo 03: Storage, Gestione dello Stato e Persistenza I/O | [MD](./docs/03_Storage_Stato_e_Persistenza.md) | [Dispensa PDF](./lezioni/03_Storage_Stato_e_Persistenza/dispensa_03_Storage_Stato_e_Persistenza.pdf) | [Slide PDF](./lezioni/03_Storage_Stato_e_Persistenza/slide_03_Storage_Stato_e_Persistenza.pdf) |
| **05** | Modulo 04: Networking, Service Discovery e Segmentazione Zero-Trust | [MD](./docs/04_Networking_e_Service_Discovery.md) | [Dispensa PDF](./lezioni/04_Networking_e_Service_Discovery/dispensa_04_Networking_e_Service_Discovery.pdf) | [Slide PDF](./lezioni/04_Networking_e_Service_Discovery/slide_04_Networking_e_Service_Discovery.pdf) |
| **06** | Modulo 05: Docker Compose, Grafo delle Dipendenze e Topologie Multi-Container | [MD](./docs/05_Docker_Compose_e_Local_Topology.md) | [Dispensa PDF](./lezioni/05_Docker_Compose_e_Local_Topology/dispensa_05_Docker_Compose_e_Local_Topology.pdf) | [Slide PDF](./lezioni/05_Docker_Compose_e_Local_Topology/slide_05_Docker_Compose_e_Local_Topology.pdf) |
| **07** | Modulo 06: System Design Patterns per Architetture Containerizzate | [MD](./docs/06_System_Design_Patterns.md) | [Dispensa PDF](./lezioni/06_System_Design_Patterns/dispensa_06_System_Design_Patterns.pdf) | [Slide PDF](./lezioni/06_System_Design_Patterns/slide_06_System_Design_Patterns.pdf) |
| **08** | Modulo 07: Security Hardening, Il Problema del PID 1, Segnali e Resilienza | [MD](./docs/07_Security_Hardening_e_Resilienza.md) | [Dispensa PDF](./lezioni/07_Security_Hardening_e_Resilienza/dispensa_07_Security_Hardening_e_Resilienza.pdf) | [Slide PDF](./lezioni/07_Security_Hardening_e_Resilienza/slide_07_Security_Hardening_e_Resilienza.pdf) |
| **09** | Modulo 08: Produzione, Observability, Scaling e Case Studies di System Design | [MD](./docs/08_Produzione_Scaling_e_Case_Studies.md) | [Dispensa PDF](./lezioni/08_Produzione_Scaling_e_Case_Studies/dispensa_08_Produzione_Scaling_e_Case_Studies.pdf) | [Slide PDF](./lezioni/08_Produzione_Scaling_e_Case_Studies/slide_08_Produzione_Scaling_e_Case_Studies.pdf) |
| **10** | Modulo 09: Catalogo Microservizi SysAdmin su Docker (Parte I) — Reverse Proxy, Database, Storage & Message Brokers | [MD](./docs/09_Catalogo_Microservizi_SysAdmin_Proxy_DB_Storage_Queue.md) | [Dispensa PDF](./lezioni/09_Catalogo_Microservizi_SysAdmin_Proxy_DB_Storage_Queue/dispensa_09_Catalogo_Microservizi_SysAdmin_Proxy_DB_Storage_Queue.pdf) | [Slide PDF](./lezioni/09_Catalogo_Microservizi_SysAdmin_Proxy_DB_Storage_Queue/slide_09_Catalogo_Microservizi_SysAdmin_Proxy_DB_Storage_Queue.pdf) |
| **11** | Modulo 10: Catalogo Microservizi SysAdmin su Docker (Parte II) — Observability, Identità, Sicurezza, Rete & Ops | [MD](./docs/10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops.md) | [Dispensa PDF](./lezioni/10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops/dispensa_10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops.pdf) | [Slide PDF](./lezioni/10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops/slide_10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
