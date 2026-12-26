# 🧪 Lab 05 (Tutorial Guidato): Edge Stack di Produzione Zero-Trust — Traefik v3 + Docker Socket Proxy + Dozzle

> **Moduli di riferimento**: [Modulo 09 (Reverse Proxy & Traefik)](../../docs/09_Catalogo_Microservizi_SysAdmin_Proxy_DB_Storage_Queue.md) e [Modulo 10 (Docker Socket Proxy & Dozzle)](../../docs/10_Catalogo_Microservizi_SysAdmin_Observability_IAM_Security_Ops.md).
> **Modalità**: *Learn by Doing* — Costruirai da zero l'architettura Edge che ogni Senior SysAdmin usa su un server Docker di produzione: **Traefik** (Ingress con discovery automatico via Labels) + **Docker Socket Proxy** (così Traefik non ha MAI accesso diretto a `/var/run/docker.sock`!) + **Dozzle** (live log viewer) + 2 servizi web instradati per hostname!

---

## 🎯 Topologia Architetturale che Costruirai

```mermaid
flowchart LR
    User(("Browser / curl\n127.0.0.1:8080")) ==> Traefik["1. traefik (Reverse Proxy)\nUnica porta esposta :8080\nReti: proxy_net + socket_net"]
    
    subgraph Socket_Net["Rete Isolata: socket_net (internal: true)"]
        Proxy["2. docker-socket-proxy\nUnico container con\n/var/run/docker.sock:ro\nPermette SOLO GET Containers!"]
    end

    subgraph Proxy_Net["Rete Applicativa: proxy_net"]
        Traefik -- "Host: app1.localhost" --> App1["3. whoami-1\n(Label: traefik.enable=true)"]
        Traefik -- "Host: app2.localhost" --> App2["4. whoami-2\n(Label: traefik.enable=true)"]
        Traefik -- "Host: logs.localhost" --> Dozzle["5. dozzle\n(Live Log Viewer UI)"]
    end

    Traefik & Dozzle -- "TCP :2375 (Read-Only!)" --> Proxy
```

---

## 🛠️ Passo 1: Scrivi il `compose.yaml` Zero-Trust

Nella cartella corrente (`01_DOCKER/labs/lab05-sysadmin-edge-stack-traefik-socketproxy`), crea il file **`compose.yaml`** con questi 5 servizi e 2 reti:

1. **Reti (`networks:`)**:
   * `proxy_net`: `driver: bridge`
   * `socket_net`: `driver: bridge`, **`internal: true`**
2. **Servizio `socket-proxy`**:
   * Immagine: `tecnativa/docker-socket-proxy:latest`
   * `environment`: `CONTAINERS=1`, `NETWORKS=1`, `EVENTS=1`, `POST=0`, `EXEC=0` *(blocca creazione/exec di container!)*
   * `volumes`: `["/var/run/docker.sock:/var/run/docker.sock:ro"]`
   * `networks`: `[socket_net]` (nessuna porta pubblicata sull'host!).
3. **Servizio `traefik`**:
   * Immagine: `traefik:v3.2`
   * `command`:
     * `--providers.docker=true`
     * `--providers.docker.endpoint=tcp://socket-proxy:2375` *(Ecco la magia Zero-Trust!)*
     * `--providers.docker.exposedbydefault=false`
     * `--providers.docker.network=lab05_proxy_net` (oppure `name: lab05` in cima al file)
     * `--entrypoints.web.address=:80`
   * `ports`: `["127.0.0.1:8080:80"]`
   * `networks`: `[proxy_net, socket_net]`
   * `depends_on`: `[socket-proxy]`.
4. **Servizi `app1` e `app2`** (`image: traefik/whoami:v1.10`):
   * Connessi **solo** a `proxy_net` (zero porte sull'host!).
   * `labels` per `app1`: `traefik.enable=true`, `traefik.http.routers.app1.rule=Host(\`app1.localhost\`)`.
   * `labels` per `app2`: `traefik.enable=true`, `traefik.http.routers.app2.rule=Host(\`app2.localhost\`)`.
5. **Servizio `dozzle`** (`image: amir20/dozzle:latest`):
   * `environment`: `DOZZLE_REMOTE_HOST=tcp://socket-proxy:2375`
   * `networks`: `[proxy_net, socket_net]`
   * `labels`: `traefik.enable=true`, `traefik.http.routers.dozzle.rule=Host(\`logs.localhost\`)`, `traefik.http.services.dozzle.loadbalancer.server.port=8080`.

<details>
<summary>💡 <b>Clicca qui per verificare il tuo <code>compose.yaml</code> dopo averlo scritto</b></summary>

```yaml
name: lab05

services:
  socket-proxy:
    image: tecnativa/docker-socket-proxy:latest
    restart: unless-stopped
    environment:
      CONTAINERS: 1
      NETWORKS: 1
      EVENTS: 1
      INFO: 1
      POST: 0
      EXEC: 0
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    networks:
      - socket_net

  traefik:
    image: traefik:v3.2
    restart: unless-stopped
    command:
      - "--providers.docker=true"
      - "--providers.docker.endpoint=tcp://socket-proxy:2375"
      - "--providers.docker.exposedbydefault=false"
      - "--providers.docker.network=lab05_proxy_net"
      - "--entrypoints.web.address=:80"
    ports:
      - "127.0.0.1:8080:80"
    networks:
      - proxy_net
      - socket_net
    depends_on:
      - socket-proxy

  app1:
    image: traefik/whoami:v1.10
    networks:
      - proxy_net
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.app1.rule=Host(`app1.localhost`)"

  app2:
    image: traefik/whoami:v1.10
    networks:
      - proxy_net
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.app2.rule=Host(`app2.localhost`)"

  dozzle:
    image: amir20/dozzle:latest
    environment:
      DOZZLE_REMOTE_HOST: "tcp://socket-proxy:2375"
    networks:
      - proxy_net
      - socket_net
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.dozzle.rule=Host(`logs.localhost`)"
      - "traefik.http.services.dozzle.loadbalancer.server.port=8080"
    depends_on:
      - socket-proxy

networks:
  proxy_net:
    driver: bridge
  socket_net:
    driver: bridge
    internal: true
```
</details>

---

## 🛠️ Passo 2: Avvia e Testa il Routing Dinamico e la Sicurezza del Socket Proxy!

```bash
# 1. Avvia lo stack Edge Zero-Trust
docker compose up -d

# 2. Testa il routing Layer-7 per Hostname tramite Traefik sulla stessa porta 8080!
curl -s -H "Host: app1.localhost" http://127.0.0.1:8080 | grep -E "Hostname|Host:"
curl -s -H "Host: app2.localhost" http://127.0.0.1:8080 | grep -E "Hostname|Host:"

# 3. Apri nel browser http://logs.localhost:8080 per vedere i log live di tutti i container in Dozzle!

# 4. VERIFICA ZERO-TRUST: Controlla che Traefik NON ha alcun accesso a /var/run/docker.sock!
docker compose exec traefik ls /var/run/docker.sock 2>&1 || echo "✅ Confermato: Traefik non tocca mai il socket dell'host!"

# 5. Pulizia
docker compose down
```
