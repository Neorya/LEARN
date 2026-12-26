# Capitolo 02 — Workloads, Scheduling Avanzato, Configurazione & Autoscaling

> **Peso Ufficiale d'Esame (Dominio 2 — Workloads & Scheduling): 15%**

---

## 1. Pod e Pattern Multi-Container

Il **Pod** è l'unità minima schedulabile in Kubernetes. Tutti i container all'interno dello stesso Pod condividono:
- lo stesso **Network Namespace** (stesso IP, comunicano tra loro su `localhost`, non possono fare bind sulla stessa porta);
- gli stessi **Volumi** (`spec.volumes` montati nei singoli `volumeMounts`);
- opzionalmente lo stesso IPC e PID namespace (`shareProcessNamespace: true`).

### 1.1 Pattern Multi-Container Principali

| Pattern | Descrizione | Caso d'Uso Tipico |
| :--- | :--- | :--- |
| **InitContainer** | Eseguito **prima** dei container principali, in sequenza, fino al completamento (`exit 0`). | Attendere un DB, scaricare config, impostare permessi su un volume condiviso. |
| **Sidecar** | Container ausiliario che gira in parallelo al container principale condividendo un volume. | Log shipper (`busybox` / Fluentd che legge `/var/log` da un `emptyDir`), proxy Envoy/Istio. |
| **Native Sidecar (K8s 1.29+)** | Definito in `initContainers` con **`restartPolicy: Always`**. Si avvia prima del main container, resta attivo per tutta la vita del Pod e termina per ultimo (risolve il problema dei Job bloccati dai sidecar!). | Proxy di rete o log agent in un `Job` o `Deployment`. |
| **Adapter** | Trasforma/normalizza l'output del container principale. | Esporta metriche proprietarie in formato Prometheus. |
| **Ambassador** | Fa da proxy per connessioni in uscita verso servizi esterni. | Instrada chiamate su `localhost:6379` verso un cluster Redis sharded. |

### 1.2 Manifest Esempio: InitContainer + Native Sidecar + Main Container

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: webapp-with-sidecar
  labels:
    app: webapp
spec:
  volumes:
  - name: shared-logs
    emptyDir: {}
  initContainers:
  # InitContainer classico: esegue e termina
  - name: init-setup
    image: busybox:1.36
    command: ["sh", "-c", "echo 'App initialized' > /var/log/app/init.log"]
    volumeMounts:
    - name: shared-logs
      mountPath: /var/log/app
  # Native Sidecar (restartPolicy: Always in initContainers)
  - name: log-sidecar
    image: busybox:1.36
    restartPolicy: Always
    command: ["sh", "-c", "tail -n+1 -F /var/log/app/app.log"]
    volumeMounts:
    - name: shared-logs
      mountPath: /var/log/app
  containers:
  - name: main-app
    image: busybox:1.36
    command: ["sh", "-c", "while true; do date >> /var/log/app/app.log; sleep 5; done"]
    volumeMounts:
    - name: shared-logs
      mountPath: /var/log/app
```

---

## 2. Controller di Workload: Deployment, DaemonSet, StatefulSet, Job & CronJob

### 2.1 Deployment e Gestione Rollout

Il `Deployment` gestisce `ReplicaSet` per garantire aggiornamenti dichiarativi senza downtime.
Parametri chiave della strategia `RollingUpdate`:
- `maxSurge`: numero (o %) massimo di Pod extra creabili temporaneamente oltre `replicas` (default `25%`).
- `maxUnavailable`: numero (o %) massimo di Pod che possono essere non disponibili durante l'aggiornamento (default `25%`).

```bash
# Creazione imperativa veloce
kubectl create deployment web --image=nginx:1.26 --replicas=4 $do > deploy.yaml

# Aggiornamento immagine con registrazione della causa
kubectl set image deployment/web nginx=nginx:1.27 --record
# oppure: kubectl annotate deployment/web kubernetes.io/change-cause="Upgrade to nginx 1.27"

# Controllo stato, cronologia e rollback
kubectl rollout status deployment/web
kubectl rollout history deployment/web
kubectl rollout history deployment/web --revision=2
kubectl rollout undo deployment/web                    # torna alla revisione precedente
kubectl rollout undo deployment/web --to-revision=1    # torna a una revisione specifica
kubectl rollout restart deployment/web                 # riavvio controllato (es. dopo cambio ConfigMap)
kubectl scale deployment/web --replicas=6
```

### 2.2 DaemonSet

Assicura che **una copia di un Pod** giri su tutti i nodi (o su un sottoinsieme selezionato da `nodeSelector`/`nodeAffinity`). Non ha campo `replicas`.
Usato per: log collector (`fluent-bit`), monitoring (`node-exporter`), CNI (`calico-node`), `kube-proxy`.
*(Suggerimento esame: per creare un DaemonSet velocemente, genera un Deployment con `$do`, cambia `kind: DaemonSet`, rimuovi `replicas` e `strategy`!)*

### 2.3 StatefulSet

Progettato per applicazioni stateful (database, Kafka, ZooKeeper). Garantisce:
- **Identità di rete stabile**: nomi ordinati `app-0`, `app-1`, `app-2` + record DNS stabili tramite un **Headless Service** (`clusterIP: None`): `app-0.<svc>.<ns>.svc.cluster.local`.
- **Storage persistente dedicato**: ogni replica ottiene il proprio PVC tramite `volumeClaimTemplates`.
- **Scaling e rollout ordinati**: crea `0 → 1 → 2` e termina `2 → 1 → 0`.

### 2.4 Job e CronJob

```bash
# Creazione imperativa Job
kubectl create job pi-calc --image=perl:5.34 -- perl -Mbignum=bpi -wle 'print bpi(100)'

# Creazione imperativa CronJob (ogni 5 minuti)
kubectl create cronjob db-backup --image=busybox:1.36 --schedule="*/5 * * * *" -- sh -c "echo backup ok"
```

Campi d'esame fondamentali per **Job**:
- `completions`: quanti Pod devono completare con successo (default `1`).
- `parallelism`: quanti Pod possono girare contemporaneamente.
- `backoffLimit`: numero massimo di retry prima di marcare il Job come `Failed` (default `6`).
- `activeDeadlineSeconds`: timeout globale del Job.
- `ttlSecondsAfterFinished`: pulizia automatica del Job terminato.
- `restartPolicy` del PodSpec: deve essere **`Never`** o **`OnFailure`** (mai `Always`).

Campi chiave per **CronJob**: `concurrencyPolicy` (`Allow`, `Forbid`, `Replace`), `successfulJobsHistoryLimit` (default 3), `failedJobsHistoryLimit` (default 1), `startingDeadlineSeconds`.

---

## 3. Scheduling Avanzato

### 3.1 `nodeName` e `nodeSelector`
- **`spec.nodeName`**: bypassa completamente `kube-scheduler` e forza il Pod su quel nodo (anche se il nodo ha Taints, purché `kubelet` sia attivo).
- **`spec.nodeSelector`**: matching esatto (AND) su label del nodo (`kubectl label nodes worker01 disktype=ssd`).

### 3.2 Taints e Tolerations

I **Taints** si applicano ai **Nodi** per *respingere* i Pod; le **Tolerations** si applicano ai **Pod** per *tollerare* i taint.
> **Attenzione**: Una Toleration **NON garantisce** che il Pod venga schedulato su quel nodo, ma solo che *può* finirci! Per forzare il Pod su un nodo specifico, combina Taint/Toleration + `nodeAffinity` (o `nodeSelector`).

Tre effetti possibili:
1. **`NoSchedule`**: nessun nuovo Pod senza toleration verrà schedulato (i Pod già presenti restano).
2. **`PreferNoSchedule`**: soft constraint; lo scheduler evita il nodo se possibile.
3. **`NoExecute`**: nessun nuovo Pod viene schedulato **E** i Pod già in esecuzione senza toleration vengono **evictati** immediatamente (o dopo `tolerationSeconds`).

```bash
# Applicare un taint a un nodo
kubectl taint nodes worker01 env=prod:NoSchedule

# Rimuovere un taint (aggiungi il segno meno "-" alla fine!)
kubectl taint nodes worker01 env=prod:NoSchedule-
```

```yaml
tolerations:
- key: "env"
  operator: "Equal"       # "Equal" (richiede value) oppure "Exists" (ignora value)
  value: "prod"
  effect: "NoSchedule"
```

### 3.3 Node Affinity, Pod Affinity e Pod Anti-Affinity

| Tipo | Regola Hard (obbligatoria) | Regola Soft (preferita con peso 1–100) |
| :--- | :--- | :--- |
| **Node Affinity** | `requiredDuringSchedulingIgnoredDuringExecution` | `preferredDuringSchedulingIgnoredDuringExecution` |
| **Pod Affinity / Anti-Affinity** | `requiredDuringSchedulingIgnoredDuringExecution` | `preferredDuringSchedulingIgnoredDuringExecution` |

Operatori supportati in `matchExpressions`: `In`, `NotIn`, `Exists`, `DoesNotExist`, `Gt`, `Lt` (gli ultimi due solo per Node Affinity).

```yaml
spec:
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
        - matchExpressions:
          - key: topology.kubernetes.io/zone
            operator: In
            values: ["eu-west-1a", "eu-west-1b"]
    podAntiAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
      - labelSelector:
          matchLabels:
            app: redis-cache
        topologyKey: kubernetes.io/hostname   # Max 1 replica per nodo
```

### 3.4 `TopologySpreadConstraints`

Distribuisce uniformemente i Pod attraverso domini di guasto (zone, nodi) controllando lo sbilanciamento massimo (`maxSkew`):
```yaml
topologySpreadConstraints:
- maxSkew: 1
  topologyKey: topology.kubernetes.io/zone
  whenUnsatisfiable: DoNotSchedule   # oppure ScheduleAnyway
  labelSelector:
    matchLabels:
      app: web
```

### 3.5 Static Pods e `PriorityClass`

- **Static Pods**: gestiti direttamente da `kubelet` (non dal control plane) leggendo i file YAML nella cartella configurata da `staticPodPath` in `/var/lib/kubelet/config.yaml` (default `/etc/kubernetes/manifests`). Il loro nome ha il suffisso `-<nodename>`. Per eliminarli bisogna rimuovere il file YAML dal nodo, non fare `kubectl delete pod` (che viene ricreato come mirror pod!).
- **`PriorityClass`**: definisce la priorità di scheduling e preemption (es. `system-cluster-critical`). Valori più alti = priorità maggiore.

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: high-priority
value: 1000000
globalDefault: false
preemptionPolicy: PreemptLowerPriority
description: "Priorita alta per servizi critici"
```

---

## 4. ConfigMap e Secret

```bash
# Creazione imperativa ConfigMap
kubectl create configmap app-cfg --from-literal=ENV=prod --from-literal=LOG_LEVEL=info
kubectl create configmap nginx-conf --from-file=default.conf=./nginx.conf

# Creazione imperativa Secret
kubectl create secret generic db-creds --from-literal=user=admin --from-literal=pass='S3cr3t!'
kubectl create secret tls web-tls --cert=tls.crt --key=tls.key
kubectl create secret docker-registry regcred --docker-server=... --docker-username=... --docker-password=...
```

Modalità di consumo in un Pod:
1. **Singola variabile d'ambiente**: `env[].valueFrom.configMapKeyRef` / `secretKeyRef`.
2. **Tutte le chiavi come variabili d'ambiente**: `envFrom[].configMapRef` / `secretRef`.
3. **Volume Mount**: monta ogni chiave come file nella directory `mountPath` (aggiornato automaticamente da `kubelet` entro ~1 minuto, tranne se si usa `subPath`!).

---

## 5. Risorse, QoS Classes, `LimitRange` e `ResourceQuota`

### 5.1 Requests, Limits e Comportamento Kernel
- **CPU** (risorsa comprimibile, misurata in millicores: `1000m = 1 vCPU`): se un container supera il `limit`, viene **throttled** (rallentato), ma NON ucciso.
- **Memory** (risorsa non comprimibile, `Mi`/`Gi`): se un container supera il `limit`, il kernel Linux invoca l'**OOM Killer** → stato **`OOMKilled`** (`Exit Code 137`).

### 5.2 Quality of Service (QoS) Classes

| QoS Class | Condizione | Ordine di Eviction (Memory Pressure) |
| :--- | :--- | :--- |
| **`Guaranteed`** | Ogni container ha `requests == limits` sia per CPU che per Memory. | Ultimi a essere evictati. |
| **`Burstable`** | Almeno un container ha `request` o `limit` (non soddisfa `Guaranteed`). | Evictati dopo i `BestEffort`. |
| **`BestEffort`** | Nessun container specifica `requests` o `limits`. | **Primi a essere evictati**. |

### 5.3 `LimitRange` vs `ResourceQuota`
- **`LimitRange`** (namespace-scoped): imposta valori **default** (`default` = limits, `defaultRequest` = requests) e vincoli `min`/`max` per **singolo container/Pod** nel namespace.
- **`ResourceQuota`** (namespace-scoped): imposta un tetto **aggregato totale** per tutte le risorse del namespace (es. `requests.cpu: "4"`, `limits.memory: 8Gi`, `pods: "20"`). Se presente una `ResourceQuota` su CPU/RAM, ogni Pod creato nel namespace **deve** specificare requests/limits (o avere un `LimitRange` che li inietta).

---

## 6. Autoscaling (HPA, VPA, KEDA) & CRD / Operator Pattern

### 6.1 HorizontalPodAutoscaler (`autoscaling/v2`)

Scala orizzontalmente il numero di repliche di un Deployment/StatefulSet basandosi su metriche (richiede **`metrics-server`** attivo e **`resources.requests`** definiti sui container!).

```bash
# Creazione imperativa veloce
kubectl autoscale deployment web --cpu-percent=50 --min=2 --max=10
```

Manifest YAML completo `autoscaling/v2` (CPU + Memory + `behavior` per stabilizzazione):
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web-hpa
  namespace: prod
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 60
  - type: Resource
    resource:
      name: memory
      target:
        type: AverageValue
        averageValue: 256Mi
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
```

### 6.2 VerticalPodAutoscaler (VPA) e KEDA (Curriculum 2025/2026)

- **VPA**: regola automaticamente `requests` e `limits` di CPU/RAM dei container (`updateMode`: `Off` per sole raccomandazioni, `Initial`, `Auto`/`Recreate`). *Non combinare HPA e VPA sulla stessa metrica CPU/Memory!*
- **KEDA (Kubernetes Event-Driven Autoscaling)**: estende Kubernetes tramite CRD (`ScaledObject`, `ScaledJob`) per scalare i workload in base a **eventi esterni** (code RabbitMQ/Kafka, messaggi SQS, query Prometheus, cron) supportando anche lo **scale-to-zero** (`minReplicaCount: 0`), cosa che HPA standard non fa.

### 6.3 CustomResourceDefinitions (CRD) e Operator Pattern

- Una **CRD** (`apiextensions.k8s.io/v1`) estende l'API Server con nuovi tipi di risorse (es. `Certificate`, `ScaledObject`, `HTTPRoute`).
- Un **Operator** = **CRD + Custom Controller** che incapsula la conoscenza operativa umana (backup, failover, upgrade) in un control loop automatico.
- Comandi d'esame utili:
  ```bash
  kubectl get crd
  kubectl explain <crd-resource>.spec --recursive
  ```

---

## 7. Trappole d'Esame (Dominio 2)

1. **HPA mostra `<unknown>/50%`**: quasi sempre manca `resources.requests.cpu` nel Deployment target, oppure `metrics-server` non è in esecuzione in `kube-system`.
2. **Volume Mount con `subPath`**: se monti una ConfigMap/Secret usando `subPath`, gli aggiornamenti alla ConfigMap **non vengono propagati** al container finché il Pod non viene ricreato.
3. **Static Pod non si cancella con `kubectl delete`**: se il nome del Pod finisce con `-<nome-nodo>`, controlla `/etc/kubernetes/manifests` su quel nodo (o verifica `staticPodPath` in `/var/lib/kubelet/config.yaml`).
4. **Job bloccato in stato `Running` con Sidecar**: un sidecar tradizionale in `spec.containers` non termina mai, impedendo al Job di diventare `Completed`. Usa un **Native Sidecar** (`initContainers` + `restartPolicy: Always`).
5. **Taint `NoSchedule` sul Control Plane**: `node-role.kubernetes.io/control-plane:NoSchedule`. Se un task chiede di schedulare un Pod sul control plane, aggiungi la toleration corrispondente (`operator: Exists` o `effect: NoSchedule`).
