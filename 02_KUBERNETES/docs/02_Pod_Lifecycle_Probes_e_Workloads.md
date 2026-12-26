# Modulo 02: Pod Design, Container `pause`, Health Probes e Workload Controllers

> **Obiettivo per il System Designer**: Capire perché Kubernetes non schedula singoli container ma **Pod**, cosa accade a livello di kernel Linux dentro un Pod (il container invisibile `pause`), come progettare le tre sonde di salute (**`startupProbe`**, **`livenessProbe`**, **`readinessProbe`**) senza causare cascate di riavvii che abbattono l'intero sistema, e quale Workload Controller scegliere tra **`Deployment`**, **`StatefulSet`**, **`DaemonSet`**, **`Job`** e **`CronJob`**.

---

## 1. Perché l'Unità Atomica è il Pod (e cos'è il Container `pause`)?

In Docker l'unità base è il singolo container. In Kubernetes l'unità atomica più piccola che può essere schedulata è il **Pod** (un "baccello" che contiene **1 o più container fortemente accoppiati**).

### Cosa condividono tutti i container dentro lo stesso Pod a livello di Kernel Linux?

Quando il `kubelet` avvia un Pod su un nodo, la prima cosa che chiede a `containerd` non è avviare la tua applicazione, ma avviare un minuscolo container infrastrutturale nascosto chiamato **`pause` (`registry.k8s.io/pause:3.9`, ~300 KB scritto in C)**!

```mermaid
flowchart TB
    subgraph Pod_Sandbox["POD SANDBOX (IP Unico del Pod: 10.244.1.45)"]
        direction TB
        Pause["Container Infrastrutturale: 'pause'\n(Detiene il Network Namespace eth0,\nIPC Namespace e UTS Hostname del Pod!)"]
        
        subgraph Shared_NS["Condividono Network (127.0.0.1) + IPC + Volumi del Pod"]
            Init["1. Init Container (Opzionale)\nEsegue setup/wait -> Termina con Exit 0\nPRIMA che partano i container App!"]
            App["2. Main App Container\n(Mount Namespace & PID isolati)\nAscolta su :8000"]
            Sidecar["3. Sidecar Container (Envoy / FluentBit)\n(Mount Namespace & PID isolati)\nChiama l'App su http://127.0.0.1:8000!"]
        end

        Pause === Shared_NS
    end
```

* **Perché esiste il container `pause`?**
  Ricordi dal corso Docker (`Lab 04`) che due container possono condividere lo stesso Network Namespace (`--network container:<id>`)?
  Se il container della tua applicazione detenesse direttamente il Network Namespace e andasse in crash, il kernel Linux distruggerebbe il Network Namespace, facendo perdere l'indirizzo IP e rompendo la rete anche per il container Sidecar!
  Invece, in Kubernetes è il container **`pause`** (che fa solo la syscall `pause()` in un loop infinito e non crasha mai!) a detenere il **Network Namespace (`eth0` e `lo` `127.0.0.1`)** e l'**IPC Namespace**. Tutti i container del Pod si agganciano ai namespace di `pause`:
  1. Tutti i container dello stesso Pod hanno **lo stesso identico indirizzo IP** e parlano tra loro su **`localhost` (`127.0.0.1`)** senza passare dalla rete esterna!
  2. Se il container della tua app va in crash e viene riavviato dal `kubelet`, il container `pause` rimane vivo: **il Pod conserva il proprio IP e le connessioni del Sidecar non cadono!**

> [!IMPORTANT]
> **Domanda di System Design: *"Quando metto due container nello stesso Pod e quando in due Pod separati?"***
> Poniti queste 3 domande:
> 1. *I due container devono funzionare anche se si trovano su due server fisici diversi?* → Se **SÌ**, devono essere **due Pod separati** (es. `Frontend` + `Backend API` + `Database` non vanno **MAI** nello stesso Pod!).
> 2. *I due container devono scalare insieme 1:1 (ogni istanza dell'app ha bisogno del proprio agente locale)?* → Se **SÌ**, vanno nello **stesso Pod** (pattern **Sidecar**, **Ambassador**, **Adapter**).
> 3. *Uno dei due deve essere eseguito e terminare prima che l'app parta?* → Usa un **`initContainers:`** nello stesso Pod!

---

## 2. Le Tre Health Probes: `startupProbe` vs `livenessProbe` vs `readinessProbe`

Uno degli errori più disastrosi in produzione è confondere **Liveness** e **Readiness**, o non configurare la **Startup Probe** per applicazioni lente ad avviarsi.

```mermaid
flowchart LR
    Start(("Pod Avviato")) --> SP["1. startupProbe\n'L'app ha finito di avviarsi?'\nDisabilita Liveness/Readiness\nfinché non ha successo!"]
    
    SP -- "Fallisce oltre\nfailureThreshold" --> Kill1["🔄 Kubelet UCCIDE e\nRIAVVIA il Container"]
    
    SP -- "Successo (1 volta)!\nPassa il testimone a..." --> LP & RP

    subgraph Runtime_Loop["Ciclo Continuo durante tutta la vita del Pod"]
        LP["2. livenessProbe\n'Il processo è in Deadlock?'\nControlla che il processo\nsia vivo internamente"]
        RP["3. readinessProbe\n'Può ricevere traffico ORA?'\nControlla che il Pod sia pronto\na servire richieste HTTP"]
    end

    LP -- "Fallisce" --> Kill2["🔄 Kubelet UCCIDE e\nRIAVVIA il Container"]
    RP -- "Fallisce" --> Unready["🚦 Rimuove l'IP del Pod\ndal Service (Load Balancer)\nSENZA riavviare il container!"]
    RP -- "Torna OK" --> Ready["🟢 Riaggiunge l'IP del Pod\nal Service Load Balancer"]
```

### Matrice Decisionale e Regole d'Oro per il System Designer

| Tipo di Sonda | Domanda a cui risponde | Azione di Kubernetes se fallisce | Come progettare l'endpoint nell'App |
| :--- | :--- | :--- | :--- |
| **`startupProbe`** | *"Il processo ha terminato il bootstrap iniziale?"* | **Uccide e riavvia** il container. Finché la `startupProbe` non passa per la prima volta, `liveness` e `readiness` sono **sospese**. | Essenziale per app Java/Spring, ML model loading o migrazioni che possono impiegare 30–120s all'avvio senza dover alzare i timeout della `livenessProbe`. |
| **`livenessProbe`** | *"Il processo è bloccato in un deadlock irreversibile che solo un riavvio può risolvere?"* | **Uccide e riavvia** il container (`SIGKILL`/`SIGTERM`). | Endpoint `/healthz/live` **100% locale e leggerissimo**: verifica solo che l'event loop HTTP del processo risponda. **NON deve MAI interrogare il Database o servizi esterni!** |
| **`readinessProbe`** | *"Questa istanza è pronta a ricevere nuovo traffico dagli utenti in questo secondo?"* | **NON riavvia il Pod!** Rimuove temporaneamente l'IP del Pod dagli `EndpointSlices` del `Service` (il Load Balancer smette di mandargli traffico finché non torna `200 OK`). | Endpoint `/healthz/ready`: verifica che la cache locale sia calda, che il pool di connessioni al DB sia attivo e che il Pod non sia in fase di Graceful Shutdown. |

> [!CAUTION]
> **L'Anti-Pattern Mortale: Mettere il check del Database nella `livenessProbe`!**
> Immagina di avere 20 Pod `api` la cui `livenessProbe` esegue `SELECT 1` su PostgreSQL ogni 5 secondi.
> Se PostgreSQL ha un picco di carico o un failover che dura 15 secondi, **tutte e 20 le `livenessProbe` falliscono contemporaneamente**. Il `kubelet` **uccide e riavvia tutti e 20 i Pod `api` nello stesso istante**! Quando i 20 Pod ripartono insieme, aprono 200 nuove connessioni TCP simultanee contro il database appena ripresosi (*Thundering Herd*), abbattendolo di nuovo in un loop infinito!
> **Regola**: La `livenessProbe` non deve **MAI** dipendere da fattori esterni al Pod.

---

## 3. Il Segreto del Zero-Downtime Rollout: Il Lifecycle Hook `preStop`

Quando Kubernetes termina un Pod (durante un Rolling Update o uno scale-down), **due eventi accadono in parallelo (in modo asincrono!)**:
1. Il `kubelet` sul nodo del Pod invia **`SIGTERM`** al processo del container per fermarlo.
2. L'`EndpointSlice Controller` nel Control Plane notifica a tutti i `kube-proxy` e agli Ingress Controller del cluster di **rimuovere l'IP del Pod dalle regole `iptables`/Nginx**.

**Il Problema della Race Condition**:
Propagare la rimozione dell'IP a tutti i nodi del cluster e a Nginx richiede **1–3 secondi**. Ma se la tua applicazione riceve `SIGTERM` e chiude il socket HTTP in **50 millisecondi**, per i successivi 2 secondi Nginx continuerà a inviare nuove richieste HTTP a un Pod che ha già chiuso la porta, causando errori **`502 Bad Gateway`** agli utenti!

### ✅ La Soluzione del System Designer: `preStop` Sleep + Graceful Drain

```yaml
spec:
  terminationGracePeriodSeconds: 30
  containers:
    - name: api
      image: myorg/orders-api:1.4.0
      lifecycle:
        preStop:
          exec:
            # Attende 5 secondi PRIMA che il kubelet invii SIGTERM all'app!
            # In questi 5s l'IP del Pod viene già rimosso da tutti i Load Balancer/iptables,
            # mentre l'app continua a rispondere senza errori alle ultime richieste in arrivo!
            command: ["sh", "-c", "sleep 5"]
```

---

## 4. I 5 Workload Controllers di Kubernetes: Quale Scegliere?

Non si crea **mai** un `Pod` nudo ("naked Pod") in produzione, perché se il nodo su cui gira muore, un Pod nudo non viene ricreato da nessuno. Si usa sempre un **Controller**:

| Controller (`kind`) | Caso d'Uso nel System Design | Caratteristiche Architetturali Chiave |
| :--- | :--- | :--- |
| **`Deployment`** *(gestisce un `ReplicaSet`)* | **Microservizi Stateless** (API web, frontend, worker code, gateway). | I Pod sono **intercambiabili** (nomi casuali `api-7d8f9-x9k2p`). Supporta RollingUpdate (`maxSurge`, `maxUnavailable`), Pause/Resume e Rollback istantaneo alle revisioni precedenti. |
| **`StatefulSet`** | **Sistemi Distribuiti Stateful** (PostgreSQL, MySQL, Redis Cluster, Kafka, Elasticsearch, ZooKeeper). | Ogni Pod ha un'**identità di rete e di storage fissa e ordinata** (`db-0`, `db-1`, `db-2`). Ogni Pod ottiene il **proprio volume PVC dedicato** (`data-db-0`, `data-db-1`) che non viene mai condiviso e viene riagganciato allo stesso Pod `db-0` anche se rischedulato su un altro nodo! |
| **`DaemonSet`** | **Agenti Infrastrutturali di Nodo** (Log collectors FluentBit/Promtail, Node Exporter Prometheus, CNI Calico/Cilium, CSI Storage drivers). | Garantisce che giri **esattamente 1 Pod su ciascun Worker Node** del cluster. Quando un nuovo server viene aggiunto al cluster, il DaemonSet vi avvia automaticamente il Pod! |
| **`Job`** | **Task Batch One-Shot** (Migrazioni database `alembic`/`flyway`, elaborazione batch, calcolo report). | Avvia 1 o $N$ Pod in parallelo (`parallelism`, `completions`) e garantisce che vengano rieseguiti in caso di errore (`backoffLimit`) finché non terminano con `Exit Code 0`. |
| **`CronJob`** | **Task Pianificati Ricorrenti** (Backup notturni, pulizia cache, report periodici). | Crea automaticamente un oggetto `Job` secondo una schedulazione cron (es. `"0 3 * * *"`). Configura sempre `concurrencyPolicy: Forbid` per evitare che due backup si sovrappongano! |
