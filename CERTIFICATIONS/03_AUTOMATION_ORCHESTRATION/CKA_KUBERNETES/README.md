# Certified Kubernetes Administrator (CKA) — Manuale Completo d'Esame (Curriculum 2025/2026)

Questo repository contiene un corso **completamente indipendente, approfondito e autosufficiente** in italiano per superare l'esame **Certified Kubernetes Administrator (CKA)** della **Cloud Native Computing Foundation (CNCF)** e **Linux Foundation**, aggiornato al curriculum **2025/2026** (inclusi **Gateway API**, **KEDA/Autoscaling**, **Helm/Kustomize**, **CRDs/Operators**, `etcdutl` e troubleshooting avanzato).

---

## Blueprint Ufficiale d'Esame (CKA)

| Parametro | Dettaglio Ufficiale |
| :--- | :--- |
| **Codice Esame** | `CKA` (Certified Kubernetes Administrator) |
| **Ente Certificatore** | CNCF (Cloud Native Computing Foundation) / The Linux Foundation |
| **Formato** | **100% Performance-Based (Pratico)** in ambiente remoto proctored PSI Bridge (desktop XFCE Linux con terminale + browser Chromium integrato) |
| **Durata** | **2 ore (120 minuti)** |
| **Numero di Task** | ~15–17 task pratici su più cluster Kubernetes reali (con switching di context `kubectl config use-context ...`) |
| **Punteggio Minimo (Passing Score)** | **66%** |
| **Validità Certificazione** | **2 anni** |
| **Risorse Consentite all'Esame** | Documentazione ufficiale `https://kubernetes.io/docs/`, `https://kubernetes.io/blog/`, `https://gateway-api.sigs.k8s.io/`, `https://helm.sh/docs/` (solo all'interno del browser dell'ambiente PSI) |
| **Retake** | 1 retake gratuito incluso nell'acquisto dell'esame |

---

## Domini Ufficiali CNCF e Pesi d'Esame (Curriculum 2025/2026)

| # | Dominio Ufficiale CNCF | Peso % | Copertura nel Corso |
| :-: | :--- | :-: | :--- |
| **1** | **Cluster Architecture, Installation & Configuration** | **25%** | [Capitolo 01](./docs/01_architettura_installazione_rbac_etcd.md) + [Lab 01](./labs/lab01_cluster_rbac_etcd_backup/README.md) |
| **2** | **Workloads & Scheduling** | **15%** | [Capitolo 02](./docs/02_workloads_scheduling_autoscaling.md) + [Lab 02](./labs/lab02_workloads_networking_gateway_netpol/README.md) |
| **3** | **Services & Networking** | **20%** | [Capitolo 03](./docs/03_services_networking_gateway_api.md) + [Lab 02](./labs/lab02_workloads_networking_gateway_netpol/README.md) |
| **4** | **Storage** | **10%** | [Capitolo 04](./docs/04_storage_volumes_pvc_statefulset.md) + [Lab 03](./labs/lab03_storage_troubleshooting_break_fix/README.md) |
| **5** | **Troubleshooting** | **30%** | [Capitolo 05](./docs/05_troubleshooting_cluster_nodi_pod_rete.md) + [Lab 03](./labs/lab03_storage_troubleshooting_break_fix/README.md) |

> **Nota Strategica**: I domini **Troubleshooting (30%)** e **Cluster Architecture, Installation & Configuration (25%)** costituiscono da soli il **55% del punteggio totale**. Padroneggiare `etcd` backup/restore, `kubeadm` upgrade, RBAC e la diagnosi rapida di `kubelet` e static pods è determinante per superare l'esame con ampio margine.

---

## Indice del Corso

### Manuale Teorico-Pratico (`docs/`)
1. **[01 — Architettura del Cluster, Installazione `kubeadm`, RBAC, PKI, `etcd`, Helm & Kustomize](./docs/01_architettura_installazione_rbac_etcd.md)**
   - Control Plane (`kube-apiserver`, `etcd`, `kube-scheduler`, `kube-controller-manager`) e Worker Node (`kubelet`, `kube-proxy`, `containerd`).
   - Installazione e upgrade cluster con `kubeadm`, backup/restore `etcd` (`etcdctl` / `etcdutl`), certificati PKI & CSR, RBAC completo, Helm e Kustomize.
2. **[02 — Workloads, Scheduling Avanzato, Configurazione & Autoscaling](./docs/02_workloads_scheduling_autoscaling.md)**
   - Pod, Multi-Container (Sidecar, Native Sidecar, InitContainer, Adapter, Ambassador), Deployment, DaemonSet, StatefulSet, Job/CronJob.
   - `Taints`/`Tolerations`, `Node/Pod Affinity`, `TopologySpreadConstraints`, Static Pods, `PriorityClass`, ConfigMap/Secret, QoS, `LimitRange`, `ResourceQuota`, HPA v2, VPA, KEDA e CRD/Operator.
3. **[03 — Services, Networking, CoreDNS, Ingress, Gateway API & NetworkPolicy](./docs/03_services_networking_gateway_api.md)**
   - Modello di rete Kubernetes, CNI (Calico, Cilium, Flannel), `kube-proxy` (iptables/IPVS), Services (`ClusterIP`, `NodePort`, `LoadBalancer`, `ExternalName`, Headless), `EndpointSlices`.
   - CoreDNS, Ingress, **Gateway API** (`GatewayClass`, `Gateway`, `HTTPRoute`, `ReferenceGrant`) e **NetworkPolicy** (Ingress/Egress, DNS port 53, trappole OR/AND).
4. **[04 — Storage: Volumi, PV/PVC, StorageClass, CSI, Snapshots & StatefulSet](./docs/04_storage_volumes_pvc_statefulset.md)**
   - Volumi effimeri e proiettati, ciclo di vita PV/PVC, Access Modes, Reclaim Policies, Binding Statico vs Dinamico.
   - `StorageClass` (`WaitForFirstConsumer`, `allowVolumeExpansion`, default annotation), CSI, `VolumeSnapshot` e `StatefulSet` con `volumeClaimTemplates`.
5. **[05 — Troubleshooting Sistematico: Control Plane, Nodi, Pod, Storage & Rete](./docs/05_troubleshooting_cluster_nodi_pod_rete.md)**
   - Metodologia strutturata per il 30% dell'esame: diagnosi Control Plane (`/etc/kubernetes/manifests`, `crictl`), Worker Node `NotReady` (`kubelet`, `journalctl`, `containerd`), Pod (`ImagePullBackOff`, `CrashLoopBackOff`, `OOMKilled`, `Pending`, Probes) e Networking/DNS.
6. **[99 — Deep Dive Tecnico CKA: Internals, Configurazioni Complete, Matrici Decisionali & Playbook di Troubleshooting](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**
   - Pipeline interna `kube-apiserver` (AuthN → AuthZ → Admission → `etcd`), mappa completa PKI `/etc/kubernetes/pki/`, `kubeadm-config.yaml` HA, quorum Raft `etcd`, ciclo interno `kube-scheduler`, `PodDisruptionBudget` & `drain`, flusso pacchetti Service/CNI, CoreDNS `Corefile`/`ndots:5`, Gateway API avanzata (`URLRewrite`, `ReferenceGrant`), recovery PV `Released`, matrici decisionali e 12 trappole mortali d'esame.

### Laboratori Pratici *Learn by Doing* (`labs/`)
- **[Lab 01 — Cluster Administration, RBAC, CSR, Helm/Kustomize & `etcd` Backup/Restore](./labs/lab01_cluster_rbac_etcd_backup/README.md)**
- **[Lab 02 — Workloads, Scheduling, HPA, Ingress, Gateway API & NetworkPolicy](./labs/lab02_workloads_networking_gateway_netpol/README.md)**
- **[Lab 03 — Storage Dinamico, StatefulSet & Scenari Break-Fix di Troubleshooting](./labs/lab03_storage_troubleshooting_break_fix/README.md)**
- **[Lab 04 — Scenari Avanzati di Produzione: Kustomize, Native Sidecar Job, Gateway API Cross-Namespace, Zero-Trust NetworkPolicy, PDB Drain & Recovery PV `Released`](./labs/lab04_advanced_production_breakfix_gateway_kustomize/README.md)** *(con workspace riproducibile in `/tmp/cka-lab04/` e script `verify.sh`)*

### Simulazione d'Esame (`exam_prep/`)
- **[Mock Exam CKA Completo — 24 Task Pratici (18 Core + 6 Scenari Avanzati) con Soluzioni Dettagliate](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)**
  - Simulazione realistica cronometrata (120 minuti) con pesi percentuali, context multi-cluster, 6 scenari PBQ/troubleshooting ad alta difficoltà, analisi dei distrattori e soluzioni passo-passo collassabili.

### Guida PDF Stampabile
- **[CKA_Kubernetes_Study_Guide.pdf](./CKA_Kubernetes_Study_Guide.pdf)** — Manuale compatto di riferimento rapido, cheat-sheet imperativo `kubectl`, checklist di troubleshooting e tabelle comparative (sorgente LaTeX in [src_pdf/study_guide.tex](./src_pdf/study_guide.tex)).

---

## Setup Iniziale del Terminale all'Esame (Primi 60 Secondi)

Appena inizia l'esame PSI, imposta immediatamente questi alias e variabili d'ambiente nel tuo `.bashrc` (o sessione corrente) per risparmiare 15–20 minuti complessivi:

```bash
source <(kubectl completion bash)
alias k=kubectl
complete -o default -F __start_kubectl k

export do="--dry-run=client -o yaml"
export now="--force --grace-period=0"

# Configurazione vim per YAML pulito (2 spazi, niente tab)
cat << 'EOF' >> ~/.vimrc
set tabstop=2
set expandtab
set shiftwidth=2
set autoindent
EOF
```

### Regole d'Oro durante l'Esame
1. **Esegui SEMPRE il comando di cambio context** all'inizio di ogni domanda (`kubectl config use-context ...`).
2. **Controlla sempre il namespace** (`-n <ns>` o `k config set-context --current --namespace=<ns>`).
3. **Usa comandi imperativi** per generare YAML scheletro (`k run ... $do > pod.yaml`, `k create deploy ... $do > deploy.yaml`) invece di scrivere YAML da zero.
4. **Non fissarti su un task bloccato**: se superi 8 minuti su una domanda, flaggala, vai avanti e torna alla fine.
5. **Verifica sempre il risultato**: `k get`, `k describe`, `k logs`, `curl`/`nslookup` da un pod temporaneo.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Architettura del Cluster, Installazione `kubeadm`, RBAC, PKI, `etcd`, Helm & Kustomize | [MD](./docs/01_architettura_installazione_rbac_etcd.md) | [Dispensa PDF](./lezioni/01_architettura_installazione_rbac_etcd/dispensa_01_architettura_installazione_rbac_etcd.pdf) | [Slide PDF](./lezioni/01_architettura_installazione_rbac_etcd/slide_01_architettura_installazione_rbac_etcd.pdf) |
| **02** | Capitolo 02 — Workloads, Scheduling Avanzato, Configurazione & Autoscaling | [MD](./docs/02_workloads_scheduling_autoscaling.md) | [Dispensa PDF](./lezioni/02_workloads_scheduling_autoscaling/dispensa_02_workloads_scheduling_autoscaling.pdf) | [Slide PDF](./lezioni/02_workloads_scheduling_autoscaling/slide_02_workloads_scheduling_autoscaling.pdf) |
| **03** | Capitolo 03 — Services, Networking, CoreDNS, Ingress, Gateway API & NetworkPolicy | [MD](./docs/03_services_networking_gateway_api.md) | [Dispensa PDF](./lezioni/03_services_networking_gateway_api/dispensa_03_services_networking_gateway_api.pdf) | [Slide PDF](./lezioni/03_services_networking_gateway_api/slide_03_services_networking_gateway_api.pdf) |
| **04** | Capitolo 04 — Storage: Volumi, PV/PVC, StorageClass, CSI, Snapshots & StatefulSet | [MD](./docs/04_storage_volumes_pvc_statefulset.md) | [Dispensa PDF](./lezioni/04_storage_volumes_pvc_statefulset/dispensa_04_storage_volumes_pvc_statefulset.pdf) | [Slide PDF](./lezioni/04_storage_volumes_pvc_statefulset/slide_04_storage_volumes_pvc_statefulset.pdf) |
| **05** | Capitolo 05 — Troubleshooting Sistematico: Control Plane, Nodi, Pod, Storage & Rete | [MD](./docs/05_troubleshooting_cluster_nodi_pod_rete.md) | [Dispensa PDF](./lezioni/05_troubleshooting_cluster_nodi_pod_rete/dispensa_05_troubleshooting_cluster_nodi_pod_rete.pdf) | [Slide PDF](./lezioni/05_troubleshooting_cluster_nodi_pod_rete/slide_05_troubleshooting_cluster_nodi_pod_rete.pdf) |
| **06** | 99 — Deep Dive Tecnico CKA: Internals, Configurazioni Complete, Matrici Decisionali & Playbook di Troubleshooting | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
