# 🧪 Lab 04 (Tutorial Guidato): Pattern Sidecar, Condivisione Namespace e Observability

> **Moduli di riferimento**: [Modulo 06 (System Design Patterns: Sidecar/Adapter)](./docs/06_System_Design_Patterns.md) e [Modulo 08 (Observability)](./docs/08_Produzione_Scaling_e_Case_Studies.md).
> **Modalità**: *Learn by Doing* — Costruirai passo dopo passo un'architettura basata sul **Sidecar Pattern** (sia a livello di Volume sia a livello di Network Namespace, esattamente come funziona un **Pod in Kubernetes**).

---

## 🎯 Scenario di System Design

Hai un'applicazione legacy o critica per la sicurezza (`primary-app`) che:
1. Per motivi di sicurezza **ascolta esclusivamente sull'interfaccia di loopback locale `127.0.0.1:9000`** (non su `0.0.0.0`!) per esporre le proprie metriche interne.
2. Scrive un file di audit locale `/var/log/app/audit.jsonl`.

Come System Designer **non vuoi modificare il codice dell'applicazione** e non vuoi appesantire il container dell'app installandoci dentro agenti di log shipping o proxy esterni.
Progetterai invece **due Container Sidecar** affiancati a `primary-app`:

```mermaid
flowchart LR
    subgraph Pod_Like_Unit["Unità Co-Locata (Come un Pod Kubernetes!)"]
        direction TB
        App["1. primary-app\n- Ascolta SOLO su 127.0.0.1:9000\n- Scrive /var/log/app/audit.jsonl (rw)"]
        
        NetSidecar["2. net-sidecar\nnetwork_mode: 'service:primary-app'\nCondivide lo STESSO 127.0.0.1 di primary-app!"]
        
        LogSidecar["3. log-shipper-sidecar\nMonta il volume audit_logs in SOLA LETTURA (:ro)\nTail & Ship verso sistema centrale"]

        Vol[("Named Volume: audit_logs")]

        NetSidecar -- "GET http://127.0.0.1:9000\n(Stesso Network Namespace!)" --> App
        App -- "Write (:rw)" --> Vol
        Vol -- "Read-Only (:ro)" --> LogSidecar
    end
```

---

## 🛠️ Passo 1: Progetta il Container Primario in `compose.yaml`

Nella cartella corrente (`labs/lab04-observability-and-sidecar`), crea un file **`compose.yaml`**.

### Specifiche per il servizio `primary-app`
1. Usa `image: python:3.12-alpine`.
2. Applica l'hardening: `init: true`, `read_only: true`, `user: "10001:10001"`, `cap_drop: [ALL]`, `security_opt: ["no-new-privileges:true"]`.
3. Monta un Named Volume `audit_logs` su `/var/log/app:rw`. *(Nota: poiché `primary-app` gira come `10001:10001`, come ti assicuri che possa scrivere in `/var/log/app`? Puoi usare un mini servizio `init-volume` che fa `chown 10001:10001 /var/log/app` prima che parta `primary-app`! Ecco il pattern **Init Container** in azione!)*.
4. Nel `command:`, fai eseguire a Python uno script inline (`python3 -c "..."`) che:
   * Ogni 2 secondi aggiunge una riga JSON (`{"event": "tx_approved", "ts": ...}`) al file `/var/log/app/audit.jsonl`.
   * Avvia un server HTTP vincolato **esclusivamente a `("127.0.0.1", 9000)`** (loopback!) che restituisce `{"internal_metrics": "ok", "bound_to": "127.0.0.1:9000"}`.

---

## 🛠️ Passo 2: Aggiungi l'Init Container (`init-permissions`)

Come abbiamo studiato nel [Modulo 03](./docs/03_Storage_Stato_e_Persistenza.md), un nuovo volume Docker appartiene di default a `root:root` (`0:0`). Poiché `primary-app` gira come utente non-root `10001:10001`, creiamo un **Init Container** nel `compose.yaml`:

1. Aggiungi il servizio `init-permissions`:
   * `image: alpine:3.20`
   * `command: ["chown", "-R", "10001:10001", "/var/log/app"]`
   * `volumes: ["audit_logs:/var/log/app:rw"]`
   * `restart: "no"`
2. In `primary-app`, aggiungi:
   ```yaml
   depends_on:
     init-permissions:
       condition: service_completed_successfully
   ```
> **Cosa hai appena imparato**: Hai risolto il problema dei permessi UID/GID sui volumi senza dover mai far girare `primary-app` come `root`!

---

## 🛠️ Passo 3: Aggiungi il Sidecar #1 — Volume Log Shipper (`:ro`)

Nello stesso `compose.yaml`, aggiungi il servizio **`log-shipper-sidecar`**:
1. Usa `image: alpine:3.20`, `init: true`, `read_only: true`, `user: "10001:10001"`, `cap_drop: [ALL]`.
2. **Monta lo stesso volume `audit_logs`, ma con il flag `:ro` (Read-Only!)**:
   `volumes: ["audit_logs:/var/log/app:ro"]`
   *Perché `:ro` è fondamentale nel System Design?* Perché secondo il **Principio del Minimo Privilegio**, un agente che legge i log non deve mai avere il permesso di modificare o cancellare i log di audit scritti dall'applicazione!
3. Nel `command:`, esegui uno script shell che attende la comparsa di `/var/log/app/audit.jsonl` e poi esegue `tail -f /var/log/app/audit.jsonl`, prefissando ogni riga letta con `[SIDECAR -> SHIPPED TO LOKI]`.
4. Imposta `depends_on: [primary-app]` e un limite di memoria dedicato (`deploy.resources.limits.memory: 32M`).

---

## 🛠️ Passo 4: Aggiungi il Sidecar #2 — Network Namespace Sharing (`network_mode`)

Se un normale container sulla stessa rete `bridge` provasse a chiamare `http://primary-app:9000`, riceverebbe **`Connection Refused`** perché `primary-app` ascolta solo sulla propria interfaccia di loopback `127.0.0.1:9000` (e non su `eth0`!).

Come fa un Sidecar (es. un proxy Envoy o un metrics scraper) ad accedere al `127.0.0.1` di `primary-app`?
Condividendo lo **stesso identico Network Namespace del kernel Linux**!

Aggiungi a `compose.yaml` il servizio **`net-sidecar`**:
1. Usa `image: alpine:3.20`, `init: true`, `read_only: true`, `cap_drop: [ALL]`.
2. Aggiungi la direttiva chiave:
   ```yaml
   network_mode: "service:primary-app"
   ```
3. Nel `command:`, esegui un ciclo che ogni 3 secondi chiama:
   `wget -qO- http://127.0.0.1:9000` e stampa la risposta!

<details>
<summary>💡 <b>Clicca qui per confrontare il tuo <code>compose.yaml</code> completo dopo averlo scritto</b></summary>

```yaml
name: lab04-sidecar

services:
  init-permissions:
    image: alpine:3.20
    command: ["chown", "-R", "10001:10001", "/var/log/app"]
    volumes:
      - audit_logs:/var/log/app:rw
    restart: "no"

  primary-app:
    image: python:3.12-alpine
    init: true
    read_only: true
    user: "10001:10001"
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    depends_on:
      init-permissions:
        condition: service_completed_successfully
    volumes:
      - audit_logs:/var/log/app:rw
    command:
      - python3
      - -c
      - |
        import http.server, json, time, threading

        def write_audit():
            seq = 0
            while True:
                seq += 1
                with open("/var/log/app/audit.jsonl", "a") as f:
                    f.write(json.dumps({"seq": seq, "event": "tx_approved", "ts": time.time()}) + "\n")
                time.sleep(2)

        threading.Thread(target=write_audit, daemon=True).start()

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"internal_metrics": "ok", "bound_to": "127.0.0.1:9000"}\n')
            def log_message(self, *a): pass

        print("[PRIMARY-APP] Ascolto SOLO su 127.0.0.1:9000...", flush=True)
        http.server.HTTPServer(("127.0.0.1", 9000), H).serve_forever()

  log-shipper-sidecar:
    image: alpine:3.20
    init: true
    read_only: true
    user: "10001:10001"
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    depends_on:
      - primary-app
    volumes:
      - audit_logs:/var/log/app:ro
    command:
      - sh
      - -c
      - |
        while [ ! -f /var/log/app/audit.jsonl ]; do sleep 0.5; done
        tail -f /var/log/app/audit.jsonl | while read -r line; do
          echo "[SIDECAR -> SHIPPED TO LOKI] $$line"
        done

  net-sidecar:
    image: alpine:3.20
    init: true
    read_only: true
    user: "10001:10001"
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    network_mode: "service:primary-app"
    depends_on:
      - primary-app
    command:
      - sh
      - -c
      - |
        sleep 2
        while true; do
          echo "[NET-SIDECAR via 127.0.0.1:9000] $$(wget -qO- http://127.0.0.1:9000)"
          sleep 3
        done

volumes:
  audit_logs:
```
</details>

---

## 🛠️ Passo 5: Esegui e Verifica a Livello Kernel

Avvia la tua topologia e verifica il comportamento dei due Sidecar:

```bash
# 1. Avvia lo stack
docker compose up -d

# 2. Guarda i log di entrambi i Sidecar in tempo reale
docker compose logs -f log-shipper-sidecar net-sidecar
```
*(Premi `Ctrl+C` per uscire dalla visualizzazione dei log).*

### Verifica finale del Kernel Linux (Prova che è un vero "Pod"!)
1. Verifica che `log-shipper-sidecar` **non può manomettere** i log di audit:
   ```bash
   docker compose exec log-shipper-sidecar sh -c "rm /var/log/app/audit.jsonl" || echo "✅ SUCCESSO: Il Sidecar ha accesso solo Read-Only al volume!"
   ```
2. Verifica che `primary-app` e `net-sidecar` hanno **lo stesso identico ID di Network Namespace nel kernel Linux**:
   ```bash
   PID_APP=$(docker inspect -f '{{.State.Pid}}' $(docker compose ps -q primary-app))
   PID_NET=$(docker inspect -f '{{.State.Pid}}' $(docker compose ps -q net-sidecar))
   ls -l /proc/$PID_APP/ns/net /proc/$PID_NET/ns/net
   ```
   Guarda il numero tra parentesi quadre `net:[402653...]`: **è identico per entrambi i container**! Hai appena costruito a mano l'esatta architettura di un **Pod Kubernetes** usando i mattoni fondamentali di Docker.

3. Quando hai finito, pulisci l'ambiente:
   ```bash
   docker compose down -v
   ```
