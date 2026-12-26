# Modulo 04 — Cloud Game Backend: Dedicated Game Servers con Agones & Matchmaking con Open Match

Orchestrare **Dedicated Game Servers (DGS)** nel cloud è radicalmente diverso dal deployare microservizi web stateless: un Game Server tiene **stato in RAM** per 10–45 minuti, comunica su **porte UDP dirette** senza load balancer L7 e **non può mai essere ucciso** a metà partita da uno scale-down o da un rolling update!

---

## 1. Perché Kubernetes `Deployment` standard non basta per i Game Server

| Requisito Game Server | Kubernetes `Deployment` Standard | **Agones** (CNCF / Google + Ubisoft) |
|---|---|---|
| **Kill Protection** | Lo scale-down termina pod arbitrari (distruggendo partite live!) | I pod in stato `Allocated` sono **protetti** dallo scale-down e dagli upgrade |
| **Networking** | Service/Ingress HTTP(S) L7 (overhead + no UDP stateful diretto) | Espone direttamente **IP Pubblico del Nodo + HostPort UDP** dinamica |
| **Warm Pool** | Cold start di 20–60 s al picco di traffico | **Fleet** mantiene un buffer caldo di pod in stato `Ready` (allocazione < 50 ms) |
| **Bin-Packing** | Spread uniforme sui nodi (difficile liberare VM cloud!) | Strategia `Packed` concentra i pod su pochi nodi per massimizzare il **Cluster Autoscaler** downscale |

---

## 2. Architettura e Lifecycle di Agones

Agones estende Kubernetes tramite Custom Resource Definitions (**CRD**): `GameServer`, `Fleet`, `FleetAutoscaler` e `GameServerAllocation`.

Ogni Pod esegue il binario del Game Server affiancato da un **Agones SDK Sidecar** (gRPC/HTTP su `localhost:9357`):

```mermaid
stateDiagram-v2
    [*] --> Creating: Fleet crea Pod
    Creating --> Starting: Container avviato
    Starting --> Ready: GameServer chiama sdk.Ready()
    Ready --> Allocated: Matchmaker richiede GameServerAllocation
    Allocated --> Shutdown: Fine match -> sdk.Shutdown()
    Ready --> Unhealthy: Health check fallito
    Allocated --> Unhealthy: Crash / Freeze
    Shutdown --> [*]
    Unhealthy --> [*]
```

### 2.1 Manifest YAML di Produzione: `Fleet` + `FleetAutoscaler`

```yaml
apiVersion: "agones.dev/v1"
kind: Fleet
metadata:
  name: fps-arena-fleet
  namespace: gameservers
spec:
  replicas: 20
  scheduling: Packed # Concentra i server su meno nodi -> risparmio VM Cloud!
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 0 # Non uccide mai server Allocated!
  template:
    spec:
      ports:
        - name: game-udp
          containerPort: 7777
          protocol: UDP
      health:
        initialDelaySeconds: 10
        periodSeconds: 5
        failureThreshold: 3
      template:
        spec:
          containers:
            - name: game-server
              image: registry.example.com/fps-server:v2.4.0
              resources:
                requests:
                  memory: "512Mi"
                  cpu: "500m"
                limits:
                  memory: "1Gi"
                  cpu: "1000m"
---
apiVersion: "autoscaling.agones.dev/v1"
kind: FleetAutoscaler
metadata:
  name: fps-arena-autoscaler
  namespace: gameservers
spec:
  fleetName: fps-arena-fleet
  policy:
    type: Buffer
    buffer:
      bufferSize: 15      # Mantieni sempre 15 GameServer Ready caldi
      minReplicas: 20
      maxReplicas: 500
```

> **Integration Pattern nel Game Server (C++/Go)**:
> 1. All'avvio carica la mappa in RAM -> chiama `sdk.Ready()`.
> 2. Avvia un timer periodico ogni 2–3 secondi -> chiama `sdk.Health()`.
> 3. Quando il match finisce e i giocatori si disconnettono -> salva le statistiche e chiama `sdk.Shutdown()` (il pod muore pulito, zero memory leak accumulati tra match!).

---

## 3. Matchmaking Distribuito con Open Match

**Open Match** (Google + Unity) è un framework open-source modulare per costruire matchmaker su misura ad alta scala, disaccoppiando completamente l'infrastruttura (code di ticket in Redis, concurrency, deduplicazione) dalla **logica di gioco** (MMR/Elo, ruoli, latenza regionale).

### 3.1 Architettura End-to-End (Open Match + Agones)

```mermaid
sequenceDiagram
    participant C as Game Client
    participant FE as Game Frontend (Auth/API)
    participant OM as Open Match Core (Redis State)
    participant DIR as Director (Custom)
    participant MMF as Match Function (Custom)
    participant EV as Evaluator
    participant AG as Agones Allocator

    C->>FE: JoinQueue(MMR=1850, Region=eu-west, Role=Support)
    FE->>OM: CreateTicket()
    loop Ogni 1-2 secondi
        DIR->>OM: FetchMatches(MatchProfile)
        OM->>MMF: Run(Profile + Pool Tickets)
        MMF-->>OM: Proposte Match (overlapping possibili)
        OM->>EV: Deduplica & risolvi conflitti Ticket
        EV-->>DIR: Match Confermati!
        DIR->>AG: GameServerAllocation(fleet=fps-arena)
        AG-->>DIR: IP:Port (es. 34.110.22.5:7341)
        DIR->>OM: AssignTickets(IP:Port)
    end
    OM-->>FE: WatchAssignments -> 34.110.22.5:7341
    FE-->>C: Connettiti via UDP a 34.110.22.5:7341
```

### 3.2 Componenti Chiave di Open Match
1. **Frontend**: crea/cancella `Ticket` (contenenti `SearchFields`: `doubleArgs` per MMR/latency, `stringArgs` per modalità, `tags` per regione) e osserva le `Assignment`.
2. **State Storage (Redis)**: indicizza i ticket attivi per query rapide da parte dei `MatchProfile`.
3. **Director** *(scritto dal team di gioco)*: invoca periodicamente `FetchMatches` per ogni profilo (es. `Ranked-5v5-EU`), riceve i match approvati, alloca un Dedicated Game Server tramite **Agones**, e chiama `AssignTickets`.
4. **Match Function (MMF)** *(scritto dal team di gioco)*: microservizio stateless che implementa l'algoritmo di abbinamento (es. *Skill-Based Matchmaking* con **finestra MMR espansiva**: `±50 MMR` nei primi 15 s, `±150` dopo 30 s, `±300` dopo 60 s per bilanciare qualità del match e tempo di attesa).
5. **Evaluator**: se due `MatchProfile` sovrapposti propongono entrambi lo stesso giocatore in due match diversi, l'Evaluator sceglie la proposta con **score di qualità più alto** e scarta le collisioni, garantendo atomicità.

---

## 4. Anti-Pattern nel Cloud Game Backend

- **Riutilizzare all'infinito lo stesso processo GameServer tra 500 partite senza riavvio**: Memory leak, frammentazione heap e drift di stato si accumulano fino a crash in partita. Con Agones, il pattern standard è **1 Match = 1 Lifecycle (`Shutdown` a fine partita)**, oppure al massimo `N` match con reset completo.
- **Usare `ClusterIP` + `kube-proxy` iptables per migliaia di porte UDP**: L'overhead di `conntrack` su Linux per traffico UDP ad alto pps causa packet drop silenziosi! Agones usa **HostPort** dirette bypassando `kube-proxy`.
- **Assenza di *Backfill* nel Matchmaking**: Se un giocatore abbandona una partita casual 10v10 a metà, il Director deve poter creare un *Backfill Ticket* su Open Match per inserire un sostituto senza allocare un nuovo server.
