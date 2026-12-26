# 🧪 Lab 03 (Tutorial Guidato): Architettura Microservizi Completa con Zero-Trust Networking e Code Asincrone

> **Moduli di riferimento**: [Modulo 03 (Storage)](./docs/03_Storage_Stato_e_Persistenza.md), [Modulo 04 (Networking Zero-Trust)](./docs/04_Networking_e_Service_Discovery.md), [Modulo 05 (Docker Compose DAG)](./docs/05_Docker_Compose_e_Local_Topology.md) e [Modulo 06 (System Design Patterns)](./docs/06_System_Design_Patterns.md).
> **Modalità**: *Learn by Doing* — Costruirai da zero un intero sistema distribuito multi-tier seguendo le specifiche architetturali passo dopo passo.

---

## 🎯 Brief Architetturale (Cosa devi progettare)

Devi progettare e mettere in funzione una piattaforma di elaborazione ordini composta da **5 componenti** distribuiti su **2 reti isolate (Zero-Trust)**:

```mermaid
flowchart LR
    User(("Client Esterno\n127.0.0.1:8080")) ==> GW["1. gateway (Nginx)\nSolo rete: frontend_dmz"]

    subgraph Net_DMZ["Rete 1: frontend_dmz (bridge)"]
        GW
        API_FE["2. api (eth0)"]
    end

    subgraph Net_Int["Rete 2: backend_internal (bridge, internal: true -> NO Internet!)"]
        API_BE["2. api (eth1)"]
        Redis[("3. redis\n(Message Queue)")]
        PG[("4. postgres\n(Volume + shm_size)")]
        Worker["5. worker\n(Async Consumer)"]
    end

    GW -- "http://api:8000" --> API_FE
    API_BE -- "LPUSH job" --> Redis
    API_BE --> PG
    Worker -- "RPOP job" --> Redis
    Worker --> PG
```

### Requisiti non negoziabili del System Designer:
1. **Unica porta esposta sull'host**: solo `gateway` può pubblicare `127.0.0.1:8080:8080`. Né `api`, né `postgres`, né `redis` devono avere `ports:`.
2. **Isolamento L3 (`internal: true`)**: `gateway` non deve poter pingare o vedere `postgres` o `redis`. Inoltre, `postgres`, `redis` e `worker` devono trovarsi su una rete con `internal: true` (nessun accesso a Internet).
3. **Pattern *Single Image, Multiple Roles***: `api` e `worker` devono condividere lo **stesso codice e la stessa immagine Docker**, differenziandosi solo per il parametro passato in `command:` (`--role=api` vs `--role=worker`).
4. **Grafo di Avvio Deterministico (DAG)**: `api` e `worker` non devono partire finché gli `healthcheck` di `postgres` e `redis` non sono `healthy`; `gateway` non deve partire finché `api` non è `healthy`.
5. **Security Hardening**: filesystem `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `init: true` e limiti `cgroups` (`cpus` e `memory`) su ogni servizio.

---

## 🛠️ Passo 1: Prepara la Struttura delle Directory

Dentro questa cartella (`labs/lab03-microservices-system-design`), crea due sottocartelle:
```bash
mkdir -p app gateway
```
Alla fine del tutorial avrai costruito questa struttura:
```
lab03-microservices-system-design/
├── README.md
├── compose.yaml
├── gateway/
│   └── nginx.conf
└── app/
    ├── Dockerfile
    └── server.py
```

---

## 🛠️ Passo 2: Costruisci il Microservizio Polimorfico (`app/server.py` e `app/Dockerfile`)

### 2.1 — Cosa scrivere in `app/server.py`
Crea `app/server.py` (usando solo la libreria standard Python così il build è istantaneo e non richiede dipendenze esterne).
Lo script deve accettare un argomento da riga di comando `--role` (`api` oppure `worker`):
* **Quando gira con `--role=api`**:
  * Avvia un `HTTPServer` in ascolto su **`0.0.0.0:8000`** *(Attenzione: perché `0.0.0.0` e non `127.0.0.1`? Perché se ascoltasse su `127.0.0.1`, il container `gateway` non potrebbe mai raggiungerlo!)*.
  * Risponde a `GET /health` con `HTTP 200` e JSON `{"status": "healthy"}`.
  * Risponde a `POST /jobs` generando un ID job, inviandolo nella lista `jobs_queue` di Redis (`LPUSH`) sulla porta `6379`, stampando un log strutturato JSON su `stdout` e rispondendo subito al client con **`HTTP 202 Accepted`**.
* **Quando gira con `--role=worker`**:
  * Entra in un ciclo continuo che interroga Redis (`RPOP jobs_queue`) ogni secondo. Quando trova un job nella coda, lo elabora e stampa su `stdout` un log JSON `{"level": "INFO", "service": "async-worker", "msg": "job_processed", ...}`.
* In entrambi i ruoli, registra un handler per **`SIGTERM`** per spegnersi immediatamente con `sys.exit(0)`.

<details>
<summary>💡 <b>Template pronto per <code>app/server.py</code> (clicca per espandere dopo aver progettato la logica)</b></summary>

```python
import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import signal
import socket
import sys
import time
import uuid


def log_json(level, msg, **extra):
    print(
        json.dumps({
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "service": os.environ.get("SERVICE_NAME", "app"),
            "host": socket.gethostname(),
            "msg": msg,
            **extra,
        }),
        flush=True,
    )


def redis_cmd(host, port, *args):
    with socket.create_connection((host, port), timeout=5) as s:
        parts = [f"*{len(args)}\r\n"] + [
            f"${len(str(a).encode())}\r\n{a}\r\n" for a in args
        ]
        s.sendall("".join(parts).encode())
        return s.recv(4096).decode(errors="replace").strip()


class Handler(BaseHTTPRequestHandler):

    def log_message(self, *args):
        pass

    def _json(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._json(
            200, {"status": "healthy", "node": socket.gethostname()}
        )

    def do_POST(self):
        if self.path == "/jobs":
            jid = str(uuid.uuid4())[:8]
            redis_cmd(
                os.environ.get("REDIS_HOST", "redis"),
                6379,
                "LPUSH",
                "jobs_queue",
                jid,
            )
            log_json("INFO", "job_enqueued", job_id=jid)
            self._json(202, {"status": "accepted", "job_id": jid})
        else:
            self._json(404, {"error": "not_found"})


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda s, f: sys.exit(0))
    p = argparse.ArgumentParser()
    p.add_argument("--role", choices=["api", "worker"], default="api")
    args = p.parse_args()

    if args.role == "api":
        log_json("INFO", "api_listening", port=8000)
        HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
    else:
        rhost = os.environ.get("REDIS_HOST", "redis")
        log_json("INFO", "worker_started", redis=rhost)
        while True:
            resp = redis_cmd(rhost, 6379, "RPOP", "jobs_queue")
            if resp and not resp.startswith("$-1"):
                log_json("INFO", "job_completed_by_worker", payload=resp)
            else:
                time.sleep(1)
```
</details>

### 2.2 — Cosa scrivere in `app/Dockerfile`
Scrivi tu `app/Dockerfile` applicando ciò che hai imparato nel Lab 01 e Lab 02:
1. Base `python:3.12-slim`, `WORKDIR /app`, `ENV PYTHONUNBUFFERED=1`.
2. Crea l'utente non-root `10001:10001`.
3. Copia `server.py` con `--chown=10001:10001`.
4. Imposta `USER 10001:10001`.
5. Usa `ENTRYPOINT ["python3", "/app/server.py"]` e `CMD ["--role=api"]`.

---

## 🛠️ Passo 3: Configura l'API Gateway Reverse Proxy (`gateway/nginx.conf`)

Crea il file **`gateway/nginx.conf`**.
Come fa Nginx a sapere qual è l'indirizzo IP del container `api`?
Grazie al **DNS Embedded di Docker (`127.0.0.11`)**: nella configurazione `upstream` di Nginx userai semplicemente il nome DNS **`api:8000`**!

### Requisiti per `gateway/nginx.conf`
1. Imposta `pid /var/run/nginx.pid;` in cima (così possiamo montare `/var/run` in `tmpfs` e tenere il root filesystem di Nginx in modalità **`read_only: true`**!).
2. Nel blocco `http`, definisci un blocco `upstream api_backend { server api:8000; }`.
3. Crea un blocco `server` che ascolta sulla porta `8080` (`listen 8080;`) e inoltra tutto (`location /`) a `proxy_pass http://api_backend;`.

<details>
<summary>💡 <b>Verifica il tuo <code>gateway/nginx.conf</code></b></summary>

```nginx
worker_processes auto;
pid /var/run/nginx.pid;
events { worker_connections 1024; }

http {
    upstream api_backend {
        server api:8000;
    }
    server {
        listen 8080;
        location / {
            proxy_pass http://api_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
```
</details>

---

## 🛠️ Passo 4: Scrivi la Topologia Dichiarativa (`compose.yaml`)

Ora sei pronto per scrivere il cuore del System Design: il file **`compose.yaml`** nella cartella `labs/lab03-microservices-system-design/`.

### Guida Passo-Passo per scrivere `compose.yaml`

1. **Definisci le 2 Reti (`networks:`) in fondo al file**:
   * `frontend_dmz`: `driver: bridge`
   * `backend_internal`: `driver: bridge` con **`internal: true`** (isola completamente il backend da Internet!).
2. **Definisci il Volume (`volumes:`)**:
   * `pg_data:` per la persistenza di PostgreSQL.
3. **Servizio 1 — `postgres`**:
   * Immagine: `postgres:16-alpine`
   * Tuning memoria condivisa: **`shm_size: 128mb`**
   * Variabili: `POSTGRES_USER: appuser`, `POSTGRES_PASSWORD: secret`, `POSTGRES_DB: orders_db`
   * Volume: `pg_data:/var/lib/postgresql/data`
   * Rete: **solo** `backend_internal` (nessuna porta `ports:`!)
   * `healthcheck`: `test: ["CMD-SHELL", "pg_isready -U appuser -d orders_db"]`, `interval: 5s`, `timeout: 3s`, `retries: 5`.
4. **Servizio 2 — `redis`**:
   * Immagine: `redis:7.2-alpine`
   * Hardening: `read_only: true`, `tmpfs: ["/data:size=32M"]`, `cap_drop: [ALL]`, `security_opt: ["no-new-privileges:true"]`
   * Rete: **solo** `backend_internal`
   * `healthcheck`: `test: ["CMD", "redis-cli", "ping"]`, `interval: 5s`, `timeout: 3s`, `retries: 5`.
5. **Servizio 3 — `api` (Il ponte Dual-Homed)**:
   * `build: ./app`, `command: ["--role=api"]`
   * Hardening: `init: true`, `read_only: true`, `tmpfs: ["/tmp:size=16M,noexec,nosuid"]`, `cap_drop: [ALL]`, `security_opt: ["no-new-privileges:true"]`
   * Reti: **entrambe** (`frontend_dmz` e `backend_internal`!)
   * `depends_on`: attende `postgres` (`condition: service_healthy`) e `redis` (`condition: service_healthy`).
   * `healthcheck`:
     `test: ["CMD", "python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]`
6. **Servizio 4 — `worker` (Il consumatore asincrono)**:
   * Stesso `build: ./app`, ma con `command: ["--role=worker"]`!
   * Stesso hardening di `api`, ma collegato **solo** alla rete `backend_internal`!
   * `depends_on`: `postgres` e `redis` con `condition: service_healthy`.
7. **Servizio 5 — `gateway` (L'unico punto d'ingresso)**:
   * Immagine: `nginx:1.27-alpine`
   * `ports: ["127.0.0.1:8080:8080"]`
   * `volumes: ["./gateway/nginx.conf:/etc/nginx/nginx.conf:ro"]`
   * Hardening: `read_only: true`, `tmpfs: ["/var/cache/nginx:size=16M", "/var/run:size=8M", "/tmp:size=8M"]`
   * Rete: **solo** `frontend_dmz`
   * `depends_on`: `api` con `condition: service_healthy`.

---

## 🛠️ Passo 5: Avvia, Testa e Verifica l'Architettura!

Una volta scritto il tuo `compose.yaml`, esegui questi test di validazione da System Designer:

### Test 1 — Verifica il DAG di avvio e gli Healthchecks
```bash
docker compose up -d --build
docker compose ps
```
Verifica che tutti i servizi passino da `health: starting` a **`healthy`**.

### Test 2 — Testa il flusso Asincrono End-to-End (Gateway -> API -> Redis -> Worker)
```bash
# Invia 3 ordini all'API passando attraverso il Reverse Proxy Nginx (:8080)
curl -i -X POST http://127.0.0.1:8080/jobs
curl -i -X POST http://127.0.0.1:8080/jobs
curl -i -X POST http://127.0.0.1:8080/jobs

# Controlla che il Worker li abbia prelevati da Redis ed elaborati in background:
docker compose logs worker
```

### Test 3 — Pentest della Topologia Zero-Trust (Isolamento L3 & Air-Gap)
1. **Simula un attaccante che ha compromesso il container `gateway` (DMZ) e cerca di raggiungere il database `postgres` o `redis`**:
   ```bash
   docker compose exec gateway wget -qO- --timeout=2 http://postgres:5432 || echo "✅ SUCCESSO: Il Gateway non può risolvere né raggiungere Postgres!"
   ```
2. **Simula un attaccante dentro `worker` o `postgres` che tenta di esfiltrare dati verso Internet (`8.8.8.8` o `example.com`)**:
   ```bash
   docker compose exec worker python3 -c "import urllib.request; urllib.request.urlopen('http://1.1.1.1', timeout=2)" || echo "✅ SUCCESSO: La rete internal:true blocca ogni esfiltrazione verso Internet!"
   ```
3. **Simula un attaccante dentro `api` che tenta di modificare il codice sorgente o creare una backdoor sul filesystem**:
   ```bash
   docker compose exec api sh -c "touch /app/hack.py" || echo "✅ SUCCESSO: Read-only file system impedisce qualsiasi modifica!"
   ```

---

## 🏆 Sfida Extra da System Designer: Horizontal Scaling & Load Balancing

Cosa succede se il traffico aumenta di 3 volte e hai bisogno di **3 repliche di `api`** e **2 repliche di `worker`**?
1. Esegui:
   ```bash
   docker compose up -d --scale api=3 --scale worker=2 --no-recreate
   ```
2. Invia 6 richieste con `curl -s http://127.0.0.1:8080/health` e guarda il campo `"node"` (l'hostname del container) nella risposta JSON: come viene distribuito il traffico tra le 3 repliche di `api` grazie al DNS Round-Robin (`127.0.0.11`)?
3. Al termine, spegni e pulisci l'ambiente con `docker compose down -v`.
