# ☸️ Kubernetes per System Designer: Corso Completo & Laboratorio Cloud-Native

Benvenuto nel corso **Kubernetes (`K8s`): Dall'Orchestrazione Base al Cloud-Native System Design**.
Se con **Docker** hai imparato a progettare e isolare il singolo container su un singolo nodo, con **Kubernetes** impari a progettare un **Sistema Operativo Distribuito per il Data Center**: orchestrare centinaia di container su decine di macchine virtuali/fisiche, garantendo **Self-Healing**, **Zero-Downtime Rollout**, **Auto-Scaling orizzontale e verticale**, **Service Discovery L4/L7** e **Zero-Trust Security**.

---

## 📚 Materiali PDF Pronti per lo Studio

In questa directory trovi due documenti PDF tipografici pronti da studiare o stampare:

1. 📘 **[`Kubernetes_System_Design_Masterbook.pdf`](./Kubernetes_System_Design_Masterbook.pdf)**
   *Il manuale completo di Kubernetes System Design*: dall'architettura interna del Control Plane (`etcd`, `kube-apiserver`, `kube-scheduler`, `kubelet`, Reconciliation Loop) fino a Probes, CNI Networking, Storage CSI, StatefulSets, Autoscaling (HPA/VPA/KEDA), Security (RBAC/NetworkPolicies) e Case Studies di produzione.
2. ⚡ **[`Kubernetes_Architecture_CheatSheet.pdf`](./Kubernetes_Architecture_CheatSheet.pdf)**
   *Riferimento rapido 1-pagina landscape*: comandi `kubectl` essenziali, anatomia dei manifest YAML, matrici decisionali (`Deployment` vs `StatefulSet` vs `DaemonSet`, `ClusterIP` vs `NodePort` vs `LoadBalancer` vs `Ingress`), QoS Classes (`Guaranteed`, `Burstable`, `BestEffort`) e Troubleshooting.

---

## 🗺️ Mappa del Corso (`docs/`)

```mermaid
flowchart LR
    M0["00. Comandi kubectl\n& YAML Base"] --> M1["01. Control Plane\n& Internals (etcd)"]
    M1 --> M2["02. Pod Design, Probes\n& Workloads"]
    M2 --> M3["03. Networking, CNI,\nServices & Ingress"]
    M3 --> M4["04. Storage CSI, Config\n& StatefulSets"]
    M4 --> M5["05. Scheduling, QoS\n& Autoscaling HPA"]
    M5 --> M6["06. Security: RBAC,\nNetPol & PSS"]
    M6 --> M7["07. System Design\n& Produzione K8s"]
```

### Elenco dei Moduli Teorico-Architetturali
* **[Modulo 00 — Guida Completa ai Comandi `kubectl` e ai Manifest YAML Base](./docs/00_Comandi_kubectl_e_Manifest_YAML_Base.md)**
  * *Cosa imparerai*: L'approccio Imperativo vs Dichiarativo (`kubectl apply -f`), i 4 campi obbligatori di ogni YAML (`apiVersion`, `kind`, `metadata`, `spec`), i comandi quotidiani (`get`, `describe`, `logs`, `exec`, `port-forward`, `rollout`, `top`, `explain`, `diff`), Labels & Selectors e Namespaces.
* **[Modulo 01 — Architettura Interna: Control Plane, Worker Nodes e Reconciliation Loop](./docs/01_Architettura_Control_Plane_e_Internals.md)**
  * *Cosa imparerai*: Perché Kubernetes è un motore *level-triggered* basato sul **Control Loop**; anatomia del Control Plane (`kube-apiserver`, consenso Raft in `etcd`, `kube-scheduler`, `kube-controller-manager`) e dei Worker Nodes (`kubelet`, `kube-proxy` iptables vs IPVS/eBPF, CRI `containerd`).
* **[Modulo 02 — Pod Lifecycle, Health Probes e Workload Controllers](./docs/02_Pod_Lifecycle_Probes_e_Workloads.md)**
  * *Cosa imparerai*: Perché l'unità atomica è il **Pod** e non il singolo container (il container `pause` che detiene il Network/IPC namespace); **Startup vs Liveness vs Readiness Probes** (e come evitare cascate di riavvii in produzione); `Deployment` vs `StatefulSet` vs `DaemonSet` vs `Job`/`CronJob`; lifecycle hook `preStop` per il **Zero-Downtime Shutdown**.
* **[Modulo 03 — Kubernetes Networking: CNI, Services, DNS CoreDNS, Ingress & Gateway API](./docs/03_Networking_CNI_Services_e_Ingress.md)**
  * *Cosa imparerai*: Il modello di rete piatto (*IP-per-Pod*) e i plugin CNI (Calico, Cilium eBPF, Flannel); perché gli IP dei Pod sono effimeri e come funzionano i **Services** (`ClusterIP`, `NodePort`, `LoadBalancer`, `Headless Service`); **CoreDNS** (`<svc>.<ns>.svc.cluster.local`); **Ingress Controller** vs moderna **Gateway API**.
* **[Modulo 04 — Configurazione, Segreti, Storage CSI e Workload Stateful (`StatefulSet`)](./docs/04_Storage_CSI_Config_e_StatefulSets.md)**
  * *Cosa imparerai*: `ConfigMap` e `Secret` (iniezione via Env vs Volume Mount con auto-reload e cifratura KMS in `etcd`); architettura **CSI (`PersistentVolume`, `PersistentVolumeClaim`, `StorageClass`)** e Dynamic Provisioning; `AccessModes` (`RWO`, `RWX`, `ROX`); anatomia di uno **`StatefulSet`** (identità stabile `db-0`, `volumeClaimTemplates`, Headless Service).
* **[Modulo 05 — Scheduling Avanzato, Classi QoS, Resource Requests/Limits e Autoscaling](./docs/05_Scheduling_QoS_e_Autoscaling_HPA_KEDA.md)**
  * *Cosa imparerai*: Differenza critica tra **`requests`** (usate dallo Scheduler) e **`limits`** (applicate dai `cgroups` del kernel); le 3 classi di **Quality of Service (`Guaranteed`, `Burstable`, `BestEffort`)**; Taints & Tolerations, Node Affinity e **Pod Anti-Affinity** / **Topology Spread Constraints**; **HPA**, **VPA**, **KEDA** e **Cluster Autoscaler / Karpenter**.
* **[Modulo 06 — Security Hardening: RBAC, Pod Security Standards, NetworkPolicies e Service Mesh](./docs/06_Security_RBAC_NetworkPolicy_e_PSS.md)**
  * *Cosa imparerai*: Autenticazione (`ServiceAccount`) e Autorizzazione **RBAC** (`Role`/`ClusterRole` + `RoleBinding`); **Pod Security Standards (`Restricted`)** e `securityContext`; perché di default in Kubernetes "tutti i Pod parlano con tutti" e come blindare il cluster con una **Default-Deny `NetworkPolicy`**; mTLS con Service Mesh / Cilium.
* **[Modulo 07 — System Design Patterns Cloud-Native, GitOps e Case Studies di Produzione](./docs/07_System_Design_Patterns_e_Produzione_K8s.md)**
  * *Cosa imparerai*: Pattern **Operator / CRD**, **GitOps (ArgoCD / Flux)**, **Blue/Green & Canary Deployments (Argo Rollouts)**, **`PodDisruptionBudget` (PDB)** per sopravvivere alla manutenzione dei nodi, e **3 Case Studies completi di System Design su Kubernetes**.

---

## 🧪 Laboratori Pratici Guidati Passo-Passo (`labs/`)

Tutti i laboratori sono progettati in modalità **Tutorial Passo-Passo (*Learn by Doing*)** ed eseguibili sul tuo PC usando un cluster locale leggero (**Minikube**, **Kind** — *Kubernetes IN Docker* — o **k3s**):

| Laboratorio | Tutorial Passo-Passo | Concetto Architetturale che Costruirai |
| :--- | :--- | :--- |
| **Lab 00: Padronanza di `kubectl` & Il tuo Primo Pod** | [`labs/lab00-kubectl-e-primo-pod/README.md`](./labs/lab00-kubectl-e-primo-pod/README.md) | Avviare un cluster locale (Kind/Minikube), esplorare nodi e namespaces, scrivere il tuo primo manifest `Pod` YAML, usare `describe`, `logs`, `exec`, `port-forward` e Labels. |
| **Lab 01: Deployments, Probes & Zero-Downtime Rollout** | [`labs/lab01-deployments-probes-rollout/README.md`](./labs/lab01-deployments-probes-rollout/README.md) | Progettare un `Deployment` ad alta affidabilità con `readinessProbe`, `livenessProbe`, hook `preStop`, simulare un crash (Self-Healing), eseguire un Rolling Update e un Rollback istantaneo. |
| **Lab 02: Services, ConfigMap, PVC & `StatefulSet`** | [`labs/lab02-networking-storage-statefulset/README.md`](./labs/lab02-networking-storage-statefulset/README.md) | Esporre servizi con `ClusterIP` e `Headless Service`, iniettare configurazioni con `ConfigMap`/`Secret` e costruire un database **`StatefulSet`** con storage persistente dinamico (`volumeClaimTemplates`). |
| **Lab 03: Architettura Microservizi, HPA & `NetworkPolicy`** | [`labs/lab03-microservices-hpa-netpol/README.md`](./labs/lab03-microservices-hpa-netpol/README.md) | Progettare una topologia microservizi completa in un namespace isolato con quote risorse (`QoS Guaranteed`), **Horizontal Pod Autoscaler (HPA)**, **`PodDisruptionBudget`** e isolamento Zero-Trust con **`NetworkPolicy`**. |

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 00: Guida Completa ai Comandi `kubectl` e ai Manifest YAML Base | [MD](./docs/00_Comandi_kubectl_e_Manifest_YAML_Base.md) | [Dispensa PDF](./lezioni/00_Comandi_kubectl_e_Manifest_YAML_Base/dispensa_00_Comandi_kubectl_e_Manifest_YAML_Base.pdf) | [Slide PDF](./lezioni/00_Comandi_kubectl_e_Manifest_YAML_Base/slide_00_Comandi_kubectl_e_Manifest_YAML_Base.pdf) |
| **02** | Modulo 01: Architettura del Control Plane, Worker Nodes e il Reconciliation Loop | [MD](./docs/01_Architettura_Control_Plane_e_Internals.md) | [Dispensa PDF](./lezioni/01_Architettura_Control_Plane_e_Internals/dispensa_01_Architettura_Control_Plane_e_Internals.pdf) | [Slide PDF](./lezioni/01_Architettura_Control_Plane_e_Internals/slide_01_Architettura_Control_Plane_e_Internals.pdf) |
| **03** | Modulo 02: Pod Design, Container `pause`, Health Probes e Workload Controllers | [MD](./docs/02_Pod_Lifecycle_Probes_e_Workloads.md) | [Dispensa PDF](./lezioni/02_Pod_Lifecycle_Probes_e_Workloads/dispensa_02_Pod_Lifecycle_Probes_e_Workloads.pdf) | [Slide PDF](./lezioni/02_Pod_Lifecycle_Probes_e_Workloads/slide_02_Pod_Lifecycle_Probes_e_Workloads.pdf) |
| **04** | Modulo 03: Kubernetes Networking — CNI, Services, CoreDNS, Ingress e Gateway API | [MD](./docs/03_Networking_CNI_Services_e_Ingress.md) | [Dispensa PDF](./lezioni/03_Networking_CNI_Services_e_Ingress/dispensa_03_Networking_CNI_Services_e_Ingress.pdf) | [Slide PDF](./lezioni/03_Networking_CNI_Services_e_Ingress/slide_03_Networking_CNI_Services_e_Ingress.pdf) |
| **05** | Modulo 04: Configurazione (`ConfigMap`/`Secret`), Storage CSI e `StatefulSets` | [MD](./docs/04_Storage_CSI_Config_e_StatefulSets.md) | [Dispensa PDF](./lezioni/04_Storage_CSI_Config_e_StatefulSets/dispensa_04_Storage_CSI_Config_e_StatefulSets.pdf) | [Slide PDF](./lezioni/04_Storage_CSI_Config_e_StatefulSets/slide_04_Storage_CSI_Config_e_StatefulSets.pdf) |
| **06** | Modulo 05: Resource Management (`requests` vs `limits`), Classi QoS, Scheduling Avanzato e Autoscaling | [MD](./docs/05_Scheduling_QoS_e_Autoscaling_HPA_KEDA.md) | [Dispensa PDF](./lezioni/05_Scheduling_QoS_e_Autoscaling_HPA_KEDA/dispensa_05_Scheduling_QoS_e_Autoscaling_HPA_KEDA.pdf) | [Slide PDF](./lezioni/05_Scheduling_QoS_e_Autoscaling_HPA_KEDA/slide_05_Scheduling_QoS_e_Autoscaling_HPA_KEDA.pdf) |
| **07** | Modulo 06: Security Hardening in Kubernetes — RBAC, Pod Security Standards e `NetworkPolicy` | [MD](./docs/06_Security_RBAC_NetworkPolicy_e_PSS.md) | [Dispensa PDF](./lezioni/06_Security_RBAC_NetworkPolicy_e_PSS/dispensa_06_Security_RBAC_NetworkPolicy_e_PSS.pdf) | [Slide PDF](./lezioni/06_Security_RBAC_NetworkPolicy_e_PSS/slide_06_Security_RBAC_NetworkPolicy_e_PSS.pdf) |
| **08** | Modulo 07: System Design Patterns Cloud-Native, GitOps, High Availability e Case Studies | [MD](./docs/07_System_Design_Patterns_e_Produzione_K8s.md) | [Dispensa PDF](./lezioni/07_System_Design_Patterns_e_Produzione_K8s/dispensa_07_System_Design_Patterns_e_Produzione_K8s.pdf) | [Slide PDF](./lezioni/07_System_Design_Patterns_e_Produzione_K8s/slide_07_System_Design_Patterns_e_Produzione_K8s.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
