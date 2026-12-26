# Modulo 07: System Design Patterns Cloud-Native, GitOps, High Availability e Case Studies

> **Obiettivo per il System Designer**: Completare la visione architetturale di Kubernetes affrontando come si progetta la sopravvivenza ai guasti e alle manutenzioni dei server (**`PodDisruptionBudget`**), come funziona il pattern **Operator + CRD** per automatizzare database complessi, come si gestiscono i rilasci **GitOps (ArgoCD) e Canary**, e come rispondere a **3 Case Studies di System Design su Kubernetes**.

---

## 1. Sopravvivere alle Manutenzioni del Cluster: `PodDisruptionBudget` (PDB)

In Kubernetes esistono due tipi di interruzioni (*Disruptions*):
1. **Involuntary Disruptions**: Un cavo di rete si rompe, un server fisico va in kernel panic, un alimentatore brucia. Contro questi guasti ti difendi avendo `replicas >= 3` distribuite su 3 Availability Zones (`topologySpreadConstraints`).
2. **Voluntary Disruptions**: L'amministratore del cluster esegue **`kubectl drain <node>`** per aggiornare il kernel Linux dei nodi, oppure il **Cluster Autoscaler** spegne due nodi sottoutilizzati per risparmiare costi cloud e sposta i Pod.

**Cosa succede senza un `PodDisruptionBudget`?**
Se per caso tutte e 3 le repliche di `orders-api` si trovano su due nodi che vengono svuotati (`kubectl drain`) contemporaneamente, Kubernetes può terminare tutte e 3 le repliche nello stesso istante per ricrearle altrove, causando un **downtime di 20 secondi** mentre le nuove repliche si avviano!

### ✅ La Soluzione: `PodDisruptionBudget` (PDB)
Un `PDB` impone un contratto inviolabile all'API Server durante qualsiasi operazione volontaria (`drain` / downscaling nodi):

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: orders-api-pdb
  namespace: production
spec:
  minAvailable: 2          # Oppure: maxUnavailable: 1 (o "25%")
  selector:
    matchLabels:
      app: orders-api
```
Con `minAvailable: 2` su 3 repliche, quando viene eseguito `kubectl drain`, Kubernetes evacua **un solo Pod alla volta** e **blocca lo svuotamento del nodo** finché la nuova replica sul nuovo nodo non ha superato la `readinessProbe`!

---

## 2. Il Pattern `Operator` + `CRD` (Custom Resource Definition)

Un **`StatefulSet`** fornisce dischi dedicati (`db-0`, `db-1`, `db-2`) e nomi DNS stabili, ma **non conosce la logica interna di PostgreSQL, Kafka o Redis**!
Uno `StatefulSet` da solo non sa:
* Come promuovere automaticamente la replica `db-1` a *Primary* se `db-0` muore (*Automated Failover*),
* Come riconfigurare `db-2` per replicare dal nuovo Primary,
* Come eseguire backup incrementali del WAL su S3 o Point-In-Time Recovery.

### Come funziona un Kubernetes Operator?
Il pattern **Operator** estende il cervello di Kubernetes aggiungendo:
1. **`CRD` (*Custom Resource Definition*)**: Insegna all'API Server un nuovo tipo di oggetto YAML (es. `kind: Cluster` di **CloudNativePG** per PostgreSQL, o `kind: Kafka` di **Strimzi**).
2. **Custom Controller (Il Pod dell'Operator)**: Un controller specializzato che gira nel cluster ed esegue un **Control Loop** con l'intelligenza operativa di un Senior DBA umano!

```mermaid
flowchart LR
    YAML["Sviluppatore applica:\nkind: Cluster (CloudNativePG)\nspec:\n  instances: 3\n  storage: 100Gi\n  backup: s3://..."] == "kubectl apply" ==> API["kube-apiserver\n(Valida la CRD)"]
    
    API <== "Watch & Reconcile" ==> Op["CloudNativePG Operator\n(Il 'DBA Automatico' nel cluster)"]
    
    Op == "Crea e Governa:\n- Primary Pod + Replicas\n- Streaming Replication\n- Automatic Failover in <5s\n- Continuous WAL Backup S3" ==> Pods["Pod Postgres-1 (Primary)\nPod Postgres-2 (Replica)\nPod Postgres-3 (Replica)"]
```

---

## 3. GitOps Architecture (ArgoCD / Flux): Addio a `kubectl apply` Manuale

In un'architettura di produzione moderna, **nessun essere umano (e nemmeno la pipeline CI di GitHub Actions/GitLab) dovrebbe avere le credenziali `cluster-admin` per lanciare `kubectl apply` dall'esterno verso il cluster di produzione**!

### Il Modello Push-Based (CI tradizionale) vs Pull-Based (GitOps)

```mermaid
flowchart LR
    subgraph CI_Pipeline["1. CI Pipeline (GitHub Actions / GitLab CI)"]
        Code["Codice App\n(Repo App)"] --> Build["Test + Build Multi-Stage\nPush myorg/api:1.4.2"]
        Build -- "Commit nuovo tag 1.4.2\nnel Repo Git Infrastruttura" --> GitRepo[("Git Repo: k8s-manifests\n(Unica Source of Truth!)")]
    end

    subgraph K8s_Cluster["2. Cluster Kubernetes di Produzione (Nessuna porta API esposta alla CI!)"]
        Argo["ArgoCD / Flux Controller\n(Gira DENTRO il cluster)"]
        Workloads["Deployments, Services,\nNetworkPolicies, HPA"]
        
        Argo -- "Pull continuo da Git:\nGit State == Cluster State?" --> GitRepo
        Argo == "Auto-Sync & Drift Healing!" ==> Workloads
    end
```

**I 4 Vantaggi di System Design di GitOps**:
1. **Sicurezza Zero-Trust**: Le chiavi di amministrazione del cluster non escono mai dal cluster. È **ArgoCD** (dall'interno del cluster) a fare `git pull` dal repository dei manifesti YAML.
2. **Auto-Healing contro il Configuration Drift**: Se qualcuno modifica manualmente un oggetto nel cluster (`kubectl edit`), ArgoCD rileva immediatamente la divergenza rispetto a Git (`OutOfSync`) e ripristina lo stato dichiarato su Git!
3. **Audit Trail & Rollback con `git revert`**: Ogni modifica in produzione è un commit Git firmato. Per fare un rollback dell'intera architettura a ieri sera basta fare `git revert`!

---

## 4. Tre Case Studies di System Design su Kubernetes

### Case Study 1: Architettura FinTech Multi-AZ a Zero-Downtime (99.99% SLA)
* **Problema**: Progettare su Kubernetes il backend core di una banca digitale che deve tollerare la perdita completa di un intero data center (Availability Zone), fare 20 deploy al giorno senza perdere una sola richiesta HTTP e garantire la massima sicurezza.
* **Architettura**:
  1. **Control Plane & Nodi Multi-AZ**: Cluster distribuito su 3 Availability Zones (`az-a`, `az-b`, `az-c`) con `etcd` a 3 nodi.
  2. **Pod Topology & QoS**: Il `Deployment` `payments-api` ha `replicas: 6` (minimo), classe QoS **`Guaranteed`** (`requests == limits`), `topologySpreadConstraints` su `topology.kubernetes.io/zone` (`maxSkew: 1` → esattamente 2 Pod per AZ) e **`PodDisruptionBudget`** con `minAvailable: 4`.
  3. **Zero-Downtime Lifecycle**: `readinessProbe` HTTP + hook `lifecycle.preStop: ["sh", "-c", "sleep 5"]` + gestione `SIGTERM` nel codice (`terminationGracePeriodSeconds: 30`).
  4. **Zero-Trust Security**: Namespace con Pod Security Standard `enforce=restricted`, `automountServiceAccountToken: false`, `NetworkPolicy` `default-deny-all` + whitelist esplicita L4/L7 e mTLS automatico tramite **Cilium / Linkerd**.

### Case Study 2: Sistema Event-Driven di Elaborazione Ordini con Picchi 50x (Black Friday)
* **Problema**: Durante i flash-sale il traffico passa da 100 ordini/minuto a 5.000 ordini/minuto in 10 secondi.
* **Architettura**:
  1. **Tier Sincrono (`checkout-api`)**: `Deployment` leggero che valida la richiesta, scrive l'evento su **Kafka / Redis Streams** e restituisce `202 Accepted`. Scalato da un **`HPA`** basato su CPU (60%) e RPS custom (`minReplicas: 3`, `maxReplicas: 40`).
  2. **Tier Asincrono (`fulfillment-worker`)**: `Deployment` scalato da **KEDA (`ScaledObject`)** collegato direttamente al *Consumer Lag* del topic Kafka / lunghezza coda Redis (`minReplicas: 2`, `maxReplicas: 100`).
  3. **Node Autoscaling Rapido**: **Karpenter** configurato sul cluster: quando KEDA scala i worker da 2 a 80 Pod in 15 secondi e i nodi esistenti si riempiono, Karpenter provisiona nuove VM worker ottimizzate in ~40 secondi (usando istanze **Spot** per i worker stateless idempotenti, risparmiando il 70% sui costi cloud!) e le spegne appena la coda torna a zero.

### Case Study 3: Architettura Multi-Tenant SaaS Isolata nello Stesso Cluster
* **Problema**: Ospitare 50 aziende clienti (Tenant) sullo stesso cluster Kubernetes evitando che il Tenant A possa mai leggere i dati, rubare risorse o contattare i Pod del Tenant B.
* **Architettura (*Namespace-per-Tenant Isolation*)**:
  1. Ogni cliente ottiene un Namespace dedicato (`tenant-acme`, `tenant-globex`).
  2. **`ResourceQuota` & `LimitRange` per Namespace**: Impone un tetto massimo aggregato per l'intero namespace del cliente (es. max `16 vCPU`, `32Gi RAM`, `10 PVC`), impedendo a un singolo cliente di monopolizzare il cluster (*Noisy Neighbor a livello Tenant*).
  3. **`NetworkPolicy` di Isolamento Cross-Namespace**: Ogni namespace nasce con una `NetworkPolicy` che blocca tutto il traffico proveniente da altri namespace (eccetto dal namespace `ingress-nginx` e verso `kube-system` CoreDNS).
  4. **RBAC Isolato**: Il team o i workload del `tenant-acme` hanno solo `Role` e `RoleBinding` confinati al proprio namespace.

---

## 5. Checklist Finale di Produzione Kubernetes (12 Punti per il System Designer)

- [ ] **Mai Pod nudi**: Tutti i carichi sono gestiti da `Deployment`, `StatefulSet`, `DaemonSet` o `Job`.
- [ ] **Tre Probes distinte**: `startupProbe` (per avvii lenti), `livenessProbe` (solo check locale, **mai** DB esterni!), `readinessProbe` (rimuove dal Service LB).
- [ ] **Zero-Downtime Shutdown**: Hook `lifecycle.preStop` (`sleep 5`) + handler `SIGTERM` + `RollingUpdate` (`maxUnavailable: 0`).
- [ ] **Resources & QoS**: Tutti i container hanno `requests` e `limits` definiti (`requests.memory == limits.memory`).
- [ ] **Anti-SPOF Topologico**: `replicas >= 2`, `topologySpreadConstraints` o `podAntiAffinity` tra nodi/zone, e **`PodDisruptionBudget` (PDB)** configurato.
- [ ] **Security Context (`Restricted`)**: `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, `seccompProfile: RuntimeDefault`.
- [ ] **RBAC & ServiceAccount**: `automountServiceAccountToken: false` sui Pod normali; niente permessi `cluster-admin` alle app.
- [ ] **Network Segmentation**: `NetworkPolicy` `default-deny-all` su ogni namespace di produzione + whitelist esplicite (ricordando la porta `53` verso CoreDNS!).
- [ ] **Storage & Stateful**: `StorageClass` con `WaitForFirstConsumer` e `reclaimPolicy: Retain` per database; Operator certificato (es. CloudNativePG) per DB critici.
- [ ] **Namespace Quotas**: `ResourceQuota` e `LimitRange` configurati su ogni namespace per prevenire l'esaurimento del cluster.
- [ ] **Segreti Sicuri**: Nessun `Secret` in chiaro su Git (`ExternalSecrets` / `SealedSecrets`) + Encryption at Rest in `etcd`.
- [ ] **GitOps Delivery**: Tutte le modifiche al cluster passano per Pull Request su Git sincronizzate da ArgoCD / Flux.
