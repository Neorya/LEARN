# Modulo 01: Architettura del Control Plane, Worker Nodes e il Reconciliation Loop

> **Obiettivo per il System Designer**: Per progettare sistemi ad alta affidabilità su Kubernetes e diagnosticare guasti complessi, non basta sapere scrivere un file YAML: devi capire **come funziona il cervello distribuito di Kubernetes**. In questo modulo analizziamo l'architettura disaccoppiata tra **Control Plane** e **Worker Nodes**, il ruolo di **`etcd` (consenso Raft)**, perché **nessun componente parla mai direttamente con `etcd` tranne l'API Server**, e la teoria cibernetica del **Reconciliation Control Loop**.

---

## 1. Vista Architetturale Completa di un Cluster Kubernetes

Un cluster Kubernetes è diviso in due piani nettamente separati:
1. **Il Control Plane (Il Cervello)**: Prende decisioni globali sul cluster (dove schedulare i Pod, come reagire alla morte di un nodo, dove salvare lo stato), ma **non esegue i container delle tue applicazioni**.
2. **I Worker Nodes / Data Plane (I Muscoli)**: Macchine virtuali o fisiche che eseguono effettivamente i tuoi Pod applicativi e inoltrano il traffico di rete degli utenti.

```mermaid
flowchart TB
    Dev(("kubectl /\nCI-CD / GitOps")) == "HTTPS REST API\n(JSON / Protobuf)" ==> APIServer

    subgraph Control_Plane["CONTROL PLANE (In Produzione: 3 o 5 Nodi in High Availability)"]
        direction TB
        APIServer["kube-apiserver\n(Unico Gatekeeper Stateless:\nAuthN, AuthZ RBAC, Admission, Validation)"]
        Etcd[("etcd Cluster (Raft Consensus)\nUnico componente Stateful!\nSource of Truth di tutto il cluster")]
        Scheduler["kube-scheduler\n(Watch Pods 'Pending' ->\nFiltering & Scoring -> Bind Node)"]
        CM["kube-controller-manager\n(Loop di Riconciliazione:\nNode, ReplicaSet, Endpoint, Job...)"]

        APIServer <== "gRPC (mTLS)\nUnico autorizzato a leggere/scrivere!" ==> Etcd
        Scheduler <-- "Watch & Update\nvia API Server" --> APIServer
        CM <-- "Watch & Reconcile\nvia API Server" --> APIServer
    end

    subgraph Worker_Node["WORKER NODE (Data Plane - Scalabile da 1 a 5.000 Nodi)"]
        direction TB
        Kubelet["kubelet\n(Agente di Nodo: parla con API Server,\ngestisce Pod lifecycle & Probes)"]
        KubeProxy["kube-proxy\n(Programma iptables / IPVS / eBPF\nper il routing dei Services)"]
        Containerd["containerd + runc (CRI Runtime)\n(Crea Namespaces & cgroups nel Kernel)"]
        
        subgraph Pods["Pod Eseguiti sul Nodo"]
            Pod1["Pod A\n(pause + App Container)"]
            Pod2["Pod B\n(pause + App + Sidecar)"]
        end

        Kubelet -- "gRPC (CRI - Container Runtime Interface)" --> Containerd
        Containerd --> Pod1 & Pod2
    end

    Kubelet <== "Watch PodSpecs assegnati\n& Report Node/Pod Status" ==> APIServer
    KubeProxy <-- "Watch Services & EndpointSlices" --> APIServer
```

---

## 2. Anatomia del Control Plane: I 4 Componenti Core

### 2.1 `kube-apiserver` — L'Unico Hub Centrale (Stateless)
In Kubernetes vige una regola architetturale ferrea: **nessun componente del cluster (`kubelet`, `kube-scheduler`, `controller-manager`, `kube-proxy`) parla mai direttamente con `etcd` o con gli altri componenti**. Tutti parlano **esclusivamente con `kube-apiserver`**!

Ogni richiesta (es. `kubectl apply -f pod.yaml`) attraversa una pipeline rigorosa dentro l'API Server prima di essere salvata in `etcd`:

```mermaid
flowchart LR
    Req["Richiesta HTTPS\n(YAML/JSON)"] --> AuthN["1. Authentication\n(Chi sei? X.509, OIDC, Token)"]
    AuthN --> AuthZ["2. Authorization (RBAC)\n(Puoi fare CREATE su Pods?)"]
    AuthZ --> Mut["3. Mutating Admission\n(Inietta default, Sidecar Istio/Vault)"]
    Mut --> Schema["4. Schema Validation\n(Il YAML è valido?)"]
    Schema --> Val["5. Validating Admission\n(Rispetta le policy OPA/Kyverno?)"]
    Val --> Etcd[("6. Persist in etcd\n& Notifica Watchers!")]
```

* **Perché questa scelta è geniale per il System Design?**
  Poiché `kube-apiserver` è **100% Stateless** (tutto lo stato è in `etcd`), puoi scalare orizzontalmente l'API Server mettendone 3 o 5 istanze dietro un Load Balancer TCP. Inoltre, il meccanismo **`Watch` (HTTP/2 Streaming)** permette a `kubelet` e `scheduler` di ricevere notifiche push in pochi millisecondi appena un oggetto cambia, senza dover fare un costoso polling continuo sul database!

### 2.2 `etcd` — La Memoria Distribuita (Consenso Raft)
`etcd` è un key-value store distribuito fortemente consistente (**CP** nel teorema CAP) basato sull'algoritmo di consenso **Raft**.
* Ogni oggetto del tuo cluster (Pod, Secret, ConfigMap, Deployment) è salvato come documento sotto `/registry/<resource>/<namespace>/<name>`.
* **La Regola del Quorum ($N/2 + 1$) per il System Designer**:
  In Raft, una scrittura ha successo solo se viene confermata dalla **maggioranza assoluta (Quorum)** dei nodi `etcd`:
  $$\text{Quorum} = \lfloor N / 2 \rfloor + 1$$

| Numero Nodi `etcd` ($N$) | Quorum Richiesto | Nodi che possono morire senza bloccare il cluster | Giudizio Architetturale |
| :---: | :---: | :---: | :--- |
| **1** | 1 | **0** (SPOF totale!) | Solo per sviluppo locale (`Kind` / `Minikube`). |
| **2** | 2 | **0** (Peggio di 1! Hai raddoppiato la probabilità di guasto senza tollerare alcun nodo morto!) | **Anti-Pattern grave: MAI usare un numero pari di nodi `etcd`!** |
| **3** | 2 | **1 nodo può morire** | **Standard aureo di produzione** (3 Availability Zones diverse). |
| **5** | 3 | **2 nodi possono morire** | Per cluster mission-critical su larga scala. |

> [!WARNING]
> **Perché `etcd` è sensibilissimo alla latenza del disco (IOPS)?**
> Prima di confermare una scrittura Raft, `etcd` deve chiamare `fsync()` sul proprio Write-Ahead Log (WAL) su disco. Se il disco su cui gira `etcd` è lento (latenza `fsync p99 > 10ms`), i battiti cardiaci (heartbeat) di Raft scadono, il leader perde l'elezione e **l'intero Control Plane di Kubernetes si congela**! In produzione, `etcd` richiede dischi SSD/NVMe dedicati ad bassa latenza.

### 2.3 `kube-scheduler` — L'Algoritmo di Piazzamento a Due Fasi
Il compito dello Scheduler è uno solo: osservare (`Watch`) tutti i Pod appena creati che hanno il campo **`spec.nodeName == ""` (vuoto, stato `Pending`)**, scegliere il Worker Node migliore e scrivere il nome del nodo scelto nel campo `spec.nodeName` (**Binding**).
*(Attenzione: lo Scheduler NON avvia il Pod! Si limita a scrivere `nodeName: worker-03` sull'API Server!)*

Come sceglie il nodo migliore? Attraverso una pipeline in **2 fasi**:
1. **Fase 1: Filtering (Predicates — *"Quali nodi POSSONO ospitare questo Pod?"*)**:
   Scarta tutti i nodi che non hanno abbastanza CPU/RAM libera per soddisfare le `requests` del Pod, che hanno un `Taint` non tollerato, che non soddisfano i `nodeSelector` o che hanno problemi di disco/rete.
2. **Fase 2: Scoring (Priorities — *"Tra i nodi rimasti, qual è il MIGLIORE da 0 a 100?"*)**:
   Assegna un punteggio ai nodi candidati (es. il nodo ha già in cache l'immagine Docker del Pod? Il Pod viene distribuito su una Availability Zone diversa dalle altre repliche per massimizzare l'alta affidabilità?). Il nodo col punteggio più alto vince.

### 2.4 `kube-controller-manager` — Il Motore Cibernetico dei Control Loop
È un singolo binario che esegue decine di **Controller** indipendenti (`ReplicaSet Controller`, `Deployment Controller`, `StatefulSet Controller`, `Node Controller`, `EndpointSlice Controller`, `Job Controller`).
Ogni controller esegue all'infinito la stessa equazione cibernetica (**Level-Triggered Reconciliation Loop**):

```python
while True:
    desired_state = api_server.get_desired_spec()      # Es: Deployment dice replicas = 3
    current_state = api_server.get_actual_status()     # Es: Ci sono solo 2 Pod vivi
    if current_state != desired_state:
        reconcile(desired_state - current_state)       # Crea 1 nuovo oggetto Pod!
```

---

## 3. Anatomia di un Worker Node: `kubelet`, `CRI` e `kube-proxy`

1. **`kubelet` (L'Agente di Nodo)**:
   È un demone `systemd` che gira direttamente sull'OS di ogni Worker Node.
   * Rimane in ascolto (`Watch`) sull'API Server cercando tutti i Pod che hanno `spec.nodeName == <questo_nodo>`.
   * Quando vede un nuovo Pod assegnato al suo nodo, **non chiama Docker** (`dockershim` è stato rimosso da Kubernetes 1.24!): parla via gRPC usando lo standard **CRI (Container Runtime Interface)** direttamente con **`containerd`** (o `CRI-O`) per scaricare le immagini e avviare i container tramite `runc`.
   * Esegue periodicamente le **Liveness, Readiness e Startup Probes** sui container e aggiorna il campo `status` del Pod sull'API Server.
2. **`kube-proxy` (Il Programmatore di Rete del Nodo)**:
   Attenzione al nome ingannevole: nelle architetture moderne `kube-proxy` **non è un proxy attraverso cui passano i pacchetti dati**! È un controller che gira su ogni nodo, osserva i `Services` e gli `EndpointSlices` sull'API Server e **programma le regole `iptables` o le tabelle hash kernel `IPVS`** (o nei cluster moderni con **Cilium**, viene sostituito del tutto da programmi **eBPF** nel kernel!) per tradurre gli IP virtuali dei `Service` negli IP reali dei Pod in tempo $O(1)$.

---

## 4. Cosa Succede Dietro le Quinte Quando Esegui `kubectl apply -f deployment.yaml`?

Questa è **la domanda regina dei colloqui di System Design su Kubernetes**. Segui la catena completa di eventi asincroni:

```mermaid
sequenceDiagram
    participant User as 1. kubectl
    participant API as 2. kube-apiserver
    participant Etcd as 3. etcd
    participant DepC as 4. Deployment Controller
    participant RSC as 5. ReplicaSet Controller
    participant Sched as 6. kube-scheduler
    participant Kubelet as 7. kubelet (Node 2)
    participant CRI as 8. containerd + CNI

    User->>API: POST /apis/apps/v1/deployments
    API->>Etcd: AuthN/AuthZ/Validate -> Salva Deployment
    API-->>DepC: Watch Event: Nuovo Deployment!
    DepC->>API: Crea oggetto ReplicaSet (replicas: 3)
    API->>Etcd: Salva ReplicaSet
    API-->>RSC: Watch Event: Nuovo ReplicaSet (0/3 Pod)!
    RSC->>API: Crea 3 oggetti Pod (status: Pending, nodeName: "")
    API->>Etcd: Salva i 3 Pod
    API-->>Sched: Watch Event: Pod con nodeName == ""!
    Sched->>Sched: Filtering & Scoring dei Worker Nodes -> Vince Node 2
    Sched->>API: Binding: aggiorna Pod.spec.nodeName = "node-2"
    API->>Etcd: Salva Binding
    API-->>Kubelet: Watch Event (Node 2): Nuovo Pod assegnato a te!
    Kubelet->>CRI: CRI RunPodSandbox (crea container "pause" + CNI IP)
    Kubelet->>CRI: CRI PullImage & StartContainer (avvia la tua App)
    Kubelet->>API: Aggiorna Pod.status.phase = "Running" & PodIP
```

### Perché questo design completamente asincrono ("Choreography via API Server") è così resiliente?
Nota che il `Deployment Controller` non chiama mai il `ReplicaSet Controller`, il `ReplicaSet Controller` non chiama mai lo `Scheduler`, e lo `Scheduler` non chiama mai il `kubelet`!
Ogni componente si limita a **osservare lo stato in `etcd` (tramite l'API Server) e fare il proprio piccolo passo**.
* Se lo `Scheduler` è momentaneamente in riavvio mentre crei un Deployment, la richiesta **non fallisce**: i Pod vengono comunque creati e salvati in `etcd` con `nodeName: ""`. Non appena lo `Scheduler` torna online 3 secondi dopo, vede i Pod senza `nodeName` e li assegna ai nodi!

---

## 5. Cosa Succede se l'Intero Control Plane Muore? (Distinzione Control Plane vs Data Plane)

> **Domanda da Colloquio di System Design**: *"Se tutti i nodi del Control Plane (`kube-apiserver`, `etcd`, `scheduler`) vanno improvvisamente offline per 10 minuti, le applicazioni che stanno girando sui Worker Nodes smettono di rispondere agli utenti?"*
>
> **Risposta**: **NO! I container sui Worker Nodes continuano a girare e a servire il traffico degli utenti senza alcuna interruzione!**
> * *Perché?* Perché i container sono processi Linux figli di `containerd-shim` sui Worker Nodes, e le regole di routing di rete (`iptables` / `IPVS` / `eBPF`) sono già programmate nel kernel dei Worker Nodes.
> * *Cosa smette di funzionare durante quei 10 minuti?* Non puoi fare nuovi deploy (`kubectl`), l'autoscaler (HPA) non può aggiungere nuove repliche e se un Worker Node muore i suoi Pod non possono essere rischedulati su altri nodi finché il Control Plane non torna online.
