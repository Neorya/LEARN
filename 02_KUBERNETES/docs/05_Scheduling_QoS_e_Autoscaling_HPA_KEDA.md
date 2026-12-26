# Modulo 05: Resource Management (`requests` vs `limits`), Classi QoS, Scheduling Avanzato e Autoscaling

> **Obiettivo per il System Designer**: In un cluster condiviso da 50 microservizi, come garantisci che un job di reportistica non rubi CPU e RAM al servizio di pagamento? E come fai scalare automaticamente sia il numero di Pod (**HPA / KEDA**) sia il numero di Server del cluster (**Cluster Autoscaler / Karpenter**)?

---

## 1. `requests` vs `limits`: La Differenza più Importante dello Scheduling

In ogni container di un Pod puoi dichiarare due soglie per `cpu` (misurata in **millicores**, dove `1000m = 1 vCPU core`) e `memory` (misurata in **`Mi`** o **`Gi`**):

```yaml
resources:
  requests:
    cpu: "250m"       # 0.25 vCPU garantiti
    memory: "512Mi"   # 512 MB di RAM garantiti
  limits:
    cpu: "1000m"      # Tetto massimo: 1 vCPU
    memory: "512Mi"   # Tetto massimo: 512 MB
```

### Chi usa `requests` e chi usa `limits`?

```mermaid
flowchart LR
    subgraph ControlPlane["Al momento del Piazzamento (Scheduling)"]
        Req["resources.requests\n(La prenotazione minima garantita)"] --> Sched["kube-scheduler\nSomma le requests sul Nodo:\nNon schedula il Pod se il Nodo\nnon ha almeno 250m CPU e 512Mi liberi!"]
    end

    subgraph KernelLevel["A Runtime sul Worker Node (Kernel Linux cgroups v2)"]
        Lim["resources.limits\n(Il tetto massimo invalicabile)"] --> Cgroup["Kernel Linux cgroups\n- Se CPU > limit -> CPU Throttling (cpu.max)\n- Se RAM > limit -> OOM Killer (Exit Code 137 / OOMKilled)!"]
    end
```

* **La differenza tra CPU (Risorsa Comprimibile) e RAM (Risorsa Incomprimibile)**:
  * **CPU**: Se il tuo Pod tenta di usare più CPU del suo `limit`, **non muore**: il kernel Linux semplicemente lo rallenta (**CPU Throttling**).
  * **Memoria RAM**: Il kernel non può "rallentare" la RAM. Se il tuo Pod alloca 1 solo megabyte oltre `limits.memory`, il kernel Linux invoca l'**OOM Killer (`SIGKILL`)** e Kubernetes segna il container come **`OOMKilled` (`Exit Code 137`)** e lo riavvia!

---

## 2. Le 3 Classi di Quality of Service (QoS): Chi Muore per Primo se il Nodo Esaurisce la RAM?

In base a come configuri `requests` e `limits`, Kubernetes assegna automaticamente a ogni Pod una delle **3 Classi QoS**. Quando un Worker Node va sotto pressione di memoria (*Node Memory Pressure*), il `kubelet` deve **sacrificare (Evict/Kill)** dei Pod per salvare il server. L'ordine di sacrificio è determinato dalla classe QoS:

| Classe QoS | Come si ottiene nel YAML | Priorità di Sopravvivenza | Quando usarla nel System Design |
| :--- | :--- | :--- | :--- |
| **1. `Guaranteed`** *(Intoccabile)* | Per ogni container del Pod, **`requests == limits`** sia per `cpu` sia per `memory` (o per `memory` e `requests == limits`). | **Massima (Ultimi a essere uccisi!)**: Non vengono mai uccisi per la memoria consumata da altri Pod. | **Database (`StatefulSet`), Pagamenti, API Core mission-critical**. *(Best practice moderna: per la memoria imposta sempre `requests.memory == limits.memory`!)*. |
| **2. `Burstable`** *(Intermedia)* | Almeno un container ha `requests < limits` (o ha definito solo `requests`). | **Media**: Uccisi se non ci sono più Pod `BestEffort` e se stanno superando la propria `request` di memoria. | **Il 70% dei microservizi web standard**, che hanno un consumo medio basso ma picchi temporanei di CPU. |
| **3. `BestEffort`** *(Carne da cannone)* | **Nessuna** `request` e **nessun** `limit` specificato su alcun container. | **Minima (I PRIMI a essere uccisi istantaneamente!)** non appena il nodo ha bisogno di RAM. | Solo per job batch sacrificabili e non critici in ambienti di sviluppo. **Vietato in produzione!** |

---

## 3. Controllare Dove Vengono Piazzati i Pod: Taints, Affinity e Topology Spread

Come fa un System Designer a imporre regole topologiche come:
* *"I 3 Pod del database devono finire su 3 Server diversi in 3 Availability Zones diverse (così se cade un rack o un data center il servizio resta online)"*?
* *"Nessun microservizio normale deve finire sui costosi nodi con GPU NVIDIA riservati ai modelli AI"*?

### I 3 Strumenti di Piazzamento Topologico

1. **`Taints` (sul Nodo) & `Tolerations` (sul Pod) — *"Esclusione / Nodi Riservati"***:
   * Applichi un **Taint ("repellente")** sul nodo GPU: `kubectl taint nodes gpu-node-1 hardware=gpu:NoSchedule`.
   * Ora **nessun Pod del cluster** potrà essere piazzato su `gpu-node-1`, **a meno che** il Pod non dichiari nel proprio YAML la corrispondente **`toleration`**!
2. **`Node Affinity` — *"Attrazione verso specifici Nodi"***:
   Dice allo Scheduler: *"Piazza questo Pod solo su nodi che hanno l'etichetta `node.kubernetes.io/instance-type: c6i.2xlarge` o che si trovano nella zona `eu-west-1a`"*.
3. **`Pod Anti-Affinity` & `topologySpreadConstraints` — *"High Availability & Anti-SPOF"***:
   Impedisce allo Scheduler di mettere tutte le repliche dello stesso servizio sullo stesso server o nella stessa Availability Zone!
   ```yaml
   topologySpreadConstraints:
     - maxSkew: 1
       topologyKey: topology.kubernetes.io/zone   # Distribuisci equamente tra le Availability Zones!
       whenUnsatisfiable: DoNotSchedule
       labelSelector:
         matchLabels:
           app: orders-api
   ```

---

## 4. L'Architettura Completa di Autoscaling a 3 Dimensioni

In Kubernetes lo scaling automatico avviene su **tre assi coordinati**:

```mermaid
flowchart TB
    Traffic(("Picco di Traffico HTTP\no Messaggi in Coda Kafka/Redis"))
    
    subgraph Pod_Scaling["1. Scaling Orizzontale dei Pod (HPA / KEDA)"]
        HPA["HorizontalPodAutoscaler (HPA)\nLegge CPU/RAM da metrics-server\no RPS custom: aumenta replicas da 3 a 15!"]
        KEDA["KEDA (Event-Driven Autoscaler)\nScala i Worker in base alla lunghezza\ndella coda Redis/Kafka/SQS (anche 0 -> N!)"]
    end

    Pending["Nuovi Pod creati da HPA,\nma i Worker Nodes attuali sono PIENI!\nI nuovi Pod vanno in stato 'Pending'"]

    subgraph Node_Scaling["2. Scaling dell'Infrastruttura (Cluster Autoscaler / Karpenter)"]
        CA["Cluster Autoscaler / Karpenter\nVede i Pod 'Pending' per mancanza di CPU/RAM ->\nChiama le API Cloud (AWS/GCP) e accende nuove VM Worker!"]
    end

    Traffic --> HPA & KEDA
    HPA & KEDA --> Pending --> CA
    CA == "Nuovi Nodi Ready in ~45s" ==> Sched["kube-scheduler piazza i Pod Pending!"]
```

1. **HPA (`HorizontalPodAutoscaler`)**:
   Controlla ogni 15 secondi il consumo medio dei Pod rispetto alla `targetAverageUtilization` (es. 70% delle `requests.cpu`) usando la formula:
   $$\text{DesiredReplicas} = \lceil \text{CurrentReplicas} \times \frac{\text{CurrentMetricValue}}{\text{DesiredMetricValue}} \rceil$$
   > **Regola fondamentale**: L'HPA calcola la percentuale CPU dividendo il consumo reale per **`resources.requests.cpu`**! **Se dimentichi di impostare `resources.requests.cpu` nel Deployment, l'HPA NON può funzionare!**
2. **KEDA (*Kubernetes Event-Driven Autoscaling*)**:
   Per i worker asincroni (che consumano code Kafka, RabbitMQ, Redis, AWS SQS), scalare sulla CPU è sbagliato (un worker bloccato su I/O di rete consuma poca CPU anche con 50.000 messaggi in coda!). **KEDA** interroga direttamente la lunghezza della coda (`queue_length`) e può scalare i Pod anche **da 0 a $N$** (risparmiando il 100% delle risorse quando la coda è vuota!).
3. **VPA (`VerticalPodAutoscaler`)**:
   Invece di cambiare il *numero* di Pod, analizza lo storico dei consumi e regola automaticamente le `requests` e i `limits` di CPU/RAM del singolo Pod (ottimo per database o servizi non scalabili orizzontalmente; **non usare VPA sulla CPU/RAM contemporaneamente a un HPA sulla stessa metrica CPU/RAM** per evitare conflitti di oscillazione!).
