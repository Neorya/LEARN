# Capitolo 01 — Architettura del Cluster, Installazione `kubeadm`, RBAC, PKI, `etcd`, Helm & Kustomize

> **Peso Ufficiale d'Esame (Dominio 1 — Cluster Architecture, Installation & Configuration): 25%**

---

## 1. Architettura Interna di Kubernetes

Un cluster Kubernetes segue un'architettura distribuita basata su stato dichiarativo (*desired state* vs *actual state*) divisa in **Control Plane** (gestione e orchestrazione) e **Data Plane / Worker Nodes** (esecuzione dei workload).

```
+-----------------------------------------------------------------------+
|                           CONTROL PLANE                               |
|                                                                       |
|  [kubectl] ---> [kube-apiserver :6443] <---> [etcd :2379/:2380]       |
|                        ^         ^                                    |
|                        |         |                                    |
|         [kube-scheduler]         [kube-controller-manager]            |
|                                  [cloud-controller-manager]           |
+-----------------------------------------------------------------------+
                                   ^
                                   | (TLS / HTTPS :6443)
+-----------------------------------------------------------------------+
|                           WORKER NODE                                 |
|                                                                       |
|  [kubelet :10250] <---> [CRI: containerd] ---> [Pod / Container]      |
|  [kube-proxy]     <---> [iptables / IPVS]                             |
|  [CNI Plugin]     <---> [Pod Network / veth]                          |
+-----------------------------------------------------------------------+
```

### 1.1 Componenti del Control Plane

1. **`kube-apiserver`** (Porta `6443/TCP`):
   - È l'**unico componente che comunica direttamente con `etcd`**. Tutti gli altri componenti (`kubelet`, `kube-scheduler`, `kube-controller-manager`, `kubectl`) parlano esclusivamente con l'API Server via REST/HTTPS.
   - Esegue in sequenza la pipeline delle richieste: **Authentication** (certificati X.509, Bearer Token, OIDC) → **Authorization** (RBAC, Node, Webhook) → **Admission Control** (Mutating Admission Webhooks → Validating Admission Webhooks) → **Persistenza su `etcd`**.
   - È stateless e scalabile orizzontalmente dietro un load balancer (es. HAProxy/Keepalived).
2. **`etcd`** (Porte `2379/TCP` client, `2380/TCP` peer-to-peer):
   - Key-value store distribuito, consistente e persistente basato sull'algoritmo di consenso **Raft**.
   - Memorizza l'intero stato del cluster (Pod, Secret, ConfigMap, RBAC, Endpoints, ecc.).
   - In alta affidabilità richiede un numero dispari di membri (`2n+1`: 3, 5 o 7 nodi) per tollerare `n` guasti mantenendo il quorum (`(N/2)+1`).
3. **`kube-scheduler`** (Porta `10259/TCP` metrics):
   - Osserva (*watch*) i Pod appena creati senza `spec.nodeName` assegnato.
   - Esegue un processo in due fasi: **Filtering** (scarta i nodi che non soddisfano richieste CPU/RAM, Taints, NodeAffinity, PVC zone) e **Scoring** (assegna un punteggio ai nodi idonei per bilanciare il carico) e infine esegue il **Binding** scrivendo `nodeName` tramite `kube-apiserver`.
4. **`kube-controller-manager`** (Porta `10257/TCP` metrics):
   - Esegue i loop di riconciliazione (*control loops*) integrati: Node Controller (rileva nodi offline dopo `node-monitor-grace-period`), ReplicaSet Controller, Deployment Controller, EndpointSlice Controller, ServiceAccount & Token Controller, Job Controller.
5. **`cloud-controller-manager`** (opzionale su cloud provider):
   - Separa la logica specifica del cloud (LoadBalancer, Node lifecycle su AWS/GCP/Azure, Route controller).

### 1.2 Componenti dei Worker Nodes

1. **`kubelet`** (Porta `10250/TCP`, demone `systemd` — **NON è un Pod!**):
   - Agente eseguito su ogni nodo. Legge i `PodSpec` dall'API Server (o dalla directory locale degli Static Pod `/etc/kubernetes/manifests`) e assicura che i container siano in esecuzione e sani (*probes*).
   - Comunica con il container runtime attraverso **CRI** (Container Runtime Interface, es. `unix:///run/containerd/containerd.sock`), con la rete tramite **CNI** e con lo storage tramite **CSI**.
2. **`kube-proxy`** (DaemonSet in `kube-system`):
   - Mantiene le regole di rete sui nodi (`iptables`, `IPVS` o `nftables`) per tradurre il traffico destinato ai Virtual IP dei `Service` verso gli IP reali dei Pod backend.
   - Nota: in cluster con **Cilium** in modalità `kube-proxy-replacement`, Cilium sostituisce `kube-proxy` usando eBPF.
3. **Container Runtime (CRI — `containerd` / `CRI-O`)**:
   - Gestisce download delle immagini OCI, creazione dei namespace Linux/cgroups e ciclo di vita dei container.
   - Tool CLI di ispezione compatibile CRI all'esame: **`crictl`** (configurato via `/etc/crictl.yaml`).

---

## 2. Installazione Cluster da Zero con `kubeadm`

All'esame CKA potrebbe essere richiesto di inizializzare un control plane, unire un worker node, o correggere prerequisiti mancanti su un nodo Linux.

### 2.1 Prerequisiti di Sistema (su TUTTI i nodi)

```bash
# 1. Disabilitare la swap (obbligatorio per kubelet salvo configurazioni specifiche)
sudo swapoff -a
sudo sed -i '/ swap / s/^\(.*\)$/#\1/g' /etc/fstab

# 2. Caricare i moduli kernel per containerd e bridging di rete
cat <<EOF | sudo tee /etc/modules-load.d/k8s.conf
overlay
br_netfilter
EOF

sudo modprobe overlay
sudo modprobe br_netfilter

# 3. Parametri sysctl per IP forwarding e bridge iptables
cat <<EOF | sudo tee /etc/sysctl.d/k8s.conf
net.bridge.bridge-nf-call-iptables  = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward                 = 1
EOF

sudo sysctl --system
```

### 2.2 Configurazione di `containerd` (`SystemdCgroup = true`)

Una delle configurazioni più critiche (e frequente fonte di errore) è abilitare `SystemdCgroup = true` in `containerd` affinché coincida con il driver cgroup di `kubelet`:

```bash
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml > /dev/null
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/g' /etc/containerd/config.toml
sudo systemctl restart containerd
sudo systemctl enable containerd
```

### 2.3 Installazione Pacchetti `kubeadm`, `kubelet`, `kubectl` (Ubuntu/Debian — repository `pkgs.k8s.io`)

```bash
sudo apt-get update
sudo apt-get install -y apt-transport-https ca-certificates curl gpg

# Aggiungi chiave GPG e repository per la versione desiderata (es. v1.32)
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.32/deb/Release.key | \
  sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg

echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.32/deb/ /' | \
  sudo tee /etc/apt/sources.list.d/kubernetes.list

sudo apt-get update
sudo apt-get install -y kubelet kubeadm kubectl
# Blocca gli aggiornamenti automatici accidentali!
sudo apt-mark hold kubelet kubeadm kubectl
sudo systemctl enable --now kubelet
```

### 2.4 Inizializzazione Control Plane e Join Worker Node

```bash
# Sul Control Plane
sudo kubeadm init \
  --pod-network-cidr=192.168.0.0/16 \
  --apiserver-advertise-address=10.0.0.10 \
  --kubernetes-version=v1.32.0

# Configurare kubeconfig per l'utente corrente
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config

# Installare un plugin CNI (es. Calico o Flannel) — senza CNI i nodi restano NotReady!
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.28.0/manifests/calico.yaml
```

Per rigenerare il comando di join se il token è scaduto (validità default: 24h):
```bash
kubeadm token create --print-join-command
# Output tipico da eseguire sul worker node:
# sudo kubeadm join 10.0.0.10:6443 --token <token> --discovery-token-ca-cert-hash sha256:<hash>
```

---

## 3. Upgrade del Cluster con `kubeadm` (Task Classico CKA!)

Kubernetes supporta l'upgrade **di una sola minor version alla volta** (es. `1.31.x` → `1.32.x`; mai saltare da `1.30` direttamente a `1.32`).

### 3.1 Procedura sul Control Plane

```bash
# 1. Verifica versione attuale e nodi
kubectl get nodes

# 2. (Se nuova minor version) Aggiorna il file repo apt da v1.31 a v1.32
sudo sed -i 's/v1.31/v1.32/g' /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
apt-cache madison kubeadm | head -n 5

# 3. Aggiorna PRIMA solo kubeadm
sudo apt-mark unhold kubeadm
sudo apt-get install -y kubeadm=1.32.0-1.1
sudo apt-mark hold kubeadm

# 4. Verifica il piano di upgrade
sudo kubeadm upgrade plan

# 5. Applica l'upgrade ai componenti del control plane (API server, etcd, controller, scheduler)
sudo kubeadm upgrade apply v1.32.0
# (Nota: su control plane secondari in HA si usa `sudo kubeadm upgrade node`)

# 6. Drain del nodo control plane (dalla workstation o dal control plane stesso)
kubectl drain <controlplane-node> --ignore-daemonsets --delete-emptydir-data

# 7. Aggiorna kubelet e kubectl
sudo apt-mark unhold kubelet kubectl
sudo apt-get install -y kubelet=1.32.0-1.1 kubectl=1.32.0-1.1
sudo apt-mark hold kubelet kubectl

# 8. Riavvia kubelet
sudo systemctl daemon-reload
sudo systemctl restart kubelet

# 9. Riporta il nodo schedulabile
kubectl uncordon <controlplane-node>
```

### 3.2 Procedura sui Worker Nodes

```bash
# 1. Dal control plane: esegui drain del worker node
kubectl drain <worker-node> --ignore-daemonsets --delete-emptydir-data

# 2. SSH sul worker node e aggiorna repo apt se cambio minor version
ssh <worker-node>
sudo sed -i 's/v1.31/v1.32/g' /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update

# 3. Aggiorna kubeadm
sudo apt-mark unhold kubeadm
sudo apt-get install -y kubeadm=1.32.0-1.1
sudo apt-mark hold kubeadm

# 4. Aggiorna la configurazione kubelet del nodo
sudo kubeadm upgrade node

# 5. Aggiorna kubelet e kubectl e riavvia kubelet
sudo apt-mark unhold kubelet kubectl
sudo apt-get install -y kubelet=1.32.0-1.1 kubectl=1.32.0-1.1
sudo apt-mark hold kubelet kubectl
sudo systemctl daemon-reload
sudo systemctl restart kubelet

# 6. Dal control plane: uncordon del worker node
kubectl uncordon <worker-node>
```

---

## 4. Backup e Restore di `etcd` (Garantito quasi al 100% all'Esame!)

### 4.1 Come trovare rapidamente endpoint e certificati di `etcd`

Leggi il manifest dello static pod di `etcd` in `/etc/kubernetes/manifests/etcd.yaml` (oppure `kubectl -n kube-system describe pod etcd-<controlplane>`):

```bash
grep -E "listen-client-urls|trusted-ca-file|cert-file|key-file|data-dir" /etc/kubernetes/manifests/etcd.yaml
```
Percorsi standard in cluster `kubeadm`:
- `--endpoints=https://127.0.0.1:2379`
- `--cacert=/etc/kubernetes/pki/etcd/ca.crt`
- `--cert=/etc/kubernetes/pki/etcd/server.crt`
- `--key=/etc/kubernetes/pki/etcd/server.key`

### 4.2 Eseguire il Backup (Snapshot)

```bash
ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /opt/etcd-backup.db

# Verifica l'integrità dello snapshot (etcdutl è lo strumento moderno; in alternativa etcdctl snapshot status)
etcdutl snapshot status /opt/etcd-backup.db --write-out=table
```

### 4.3 Eseguire il Restore di `etcd`

> **IMPORTANTE**: Ripristina SEMPRE lo snapshot in una **nuova directory** (`--data-dir=/var/lib/etcd-from-backup`), poi aggiorna `/etc/kubernetes/manifests/etcd.yaml` per puntare a quella nuova directory. Non sovrascrivere `/var/lib/etcd` mentre `etcd` è attivo!

```bash
# 1. Ripristina lo snapshot in una nuova directory dati (non servono certificati per il restore locale)
sudo etcdutl snapshot restore /opt/etcd-backup.db \
  --data-dir=/var/lib/etcd-from-backup
# (Se etcdutl non è installato, usa: ETCDCTL_API=3 etcdctl snapshot restore /opt/etcd-backup.db --data-dir=/var/lib/etcd-from-backup)

# 2. Modifica /etc/kubernetes/manifests/etcd.yaml:
#    Aggiorna il volume hostPath "etcd-data" da /var/lib/etcd a /var/lib/etcd-from-backup
sudo vim /etc/kubernetes/manifests/etcd.yaml
```

In `/etc/kubernetes/manifests/etcd.yaml`, cerca la sezione `volumes:` in fondo al file:
```yaml
  volumes:
  - hostPath:
      path: /etc/kubernetes/pki/etcd
      type: DirectoryOrCreate
    name: etcd-certs
  - hostPath:
      path: /var/lib/etcd-from-backup   # <--- MODIFICATO QUI!
      type: DirectoryOrCreate
    name: etcd-data
```
*(Nota: il `mountPath` dentro il container rimane `/var/lib/etcd`, così come `--data-dir=/var/lib/etcd`, perché il volume hostPath monta `/var/lib/etcd-from-backup` dell'host dentro `/var/lib/etcd` del container!)*

```bash
# 3. Attendi 20-40 secondi che kubelet ricrei lo static pod etcd e che kube-apiserver si riconnetta
sudo crictl ps | grep etcd
kubectl get pods -A
```

---

## 5. PKI, Certificati e `CertificateSigningRequest` (CSR)

Tutti i certificati in un cluster `kubeadm` si trovano in `/etc/kubernetes/pki/`.

### 5.1 Verifica e Rinnovo Certificati con `kubeadm`

```bash
# Controlla la scadenza di tutti i certificati del control plane
sudo kubeadm certs check-expiration

# Rinnova tutti i certificati (o uno specifico es. apiserver)
sudo kubeadm certs renew all
# Dopo il rinnovo, riavvia i pod statici del control plane o sposta/rimetti i manifest, e riavvia kubelet
sudo systemctl restart kubelet
```

### 5.2 Creazione di un Nuovo Utente tramite CSR API

Kubernetes **non** ha un oggetto `User` nativo; identifica gli utenti umani tramite il campo `CN` (Common Name = username) e `O` (Organization = group) di un certificato client firmato dalla CA del cluster.

```bash
# 1. Genera chiave privata e CSR con OpenSSL (utente "marco", gruppo "developers")
openssl genrsa -out marco.key 2048
openssl req -new -key marco.key -out marco.csr -subj "/CN=marco/O=developers"

# 2. Codifica il CSR in base64 su una singola riga
CSR_B64=$(cat marco.csr | base64 | tr -d '\n')

# 3. Crea l'oggetto CertificateSigningRequest in Kubernetes
cat <<EOF | kubectl apply -f -
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: marco-csr
spec:
  request: ${CSR_B64}
  signerName: kubernetes.io/kube-apiserver-client
  expirationSeconds: 86400  # opzionale (es. 24 ore)
  usages:
  - client auth
EOF

# 4. Approva il CSR
kubectl get csr
kubectl certificate approve marco-csr

# 5. Estrai il certificato firmato
kubectl get csr marco-csr -o jsonpath='{.status.certificate}' | base64 -d > marco.crt

# 6. Configura kubeconfig per l'utente marco
kubectl config set-credentials marco \
  --client-certificate=marco.crt \
  --client-key=marco.key \
  --embed-certs=true

kubectl config set-context marco-context \
  --cluster=kubernetes \
  --user=marco
```

---

## 6. RBAC (Role-Based Access Control)

RBAC controlla **chi** (`Subject`: User, Group, ServiceAccount) può fare **cosa** (`verbs`: get, list, watch, create, update, patch, delete) su **quali risorse** (`resources` e `apiGroups`).

| Oggetto | Scope | Descrizione |
| :--- | :--- | :--- |
| **`Role`** | Namespace | Definisce permessi all'interno di uno specifico namespace. |
| **`ClusterRole`** | Cluster | Definisce permessi su risorse cluster-wide (`nodes`, `pv`, `namespaces`) oppure riutilizzabili su tutti i namespace. |
| **`RoleBinding`** | Namespace | Associa un `Role` **oppure un `ClusterRole`** a un Subject **limitatamente a quel namespace**. |
| **`ClusterRoleBinding`** | Cluster | Associa un `ClusterRole` a un Subject **su tutto il cluster**. |

### 6.1 Comandi Imperativi Ultra-Veloci per l'Esame

```bash
# Creare un ServiceAccount
kubectl create sa app-sa -n prod

# Creare un Role imperativamente
kubectl create role pod-reader \
  --verb=get,list,watch \
  --resource=pods,pods/log \
  -n prod

# Creare un RoleBinding associando il Role al ServiceAccount
kubectl create rolebinding pod-reader-binding \
  --role=pod-reader \
  --serviceaccount=prod:app-sa \
  -n prod

# Creare un ClusterRole per gestire PersistentVolumes e Nodes
kubectl create clusterrole storage-admin \
  --verb=get,list,watch,create,delete \
  --resource=persistentvolumes,nodes

# Creare un ClusterRoleBinding per un utente e un gruppo
kubectl create clusterrolebinding storage-admin-binding \
  --clusterrole=storage-admin \
  --user=marco \
  --group=ops-team

# VERIFICA SEMPRE I PERMESSI con `kubectl auth can-i`!
kubectl auth can-i list pods -n prod --as=system:serviceaccount:prod:app-sa
kubectl auth can-i delete nodes --as=marco
kubectl auth can-i create deployments -n dev --as=marco --as-group=developers
```

### 6.2 Manifest YAML Completo (RBAC + Pod con ServiceAccount)

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: deploy-manager
  namespace: staging
rules:
- apiGroups: ["apps"]          # Deployment è nel gruppo "apps" (core API è "")
  resources: ["deployments", "replicasets"]
  verbs: ["get", "list", "watch", "create", "update", "patch"]
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: deploy-manager-rb
  namespace: staging
subjects:
- kind: ServiceAccount
  name: ci-bot
  namespace: staging
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: deploy-manager
```

> **Tip**: Se non ricordi l'`apiGroup` di una risorsa all'esame, usa: `kubectl api-resources | grep -i <risorsa>`.

---

## 7. Helm e Kustomize (Obiettivi Aggiornati Curriculum 2025/2026)

### 7.1 Helm (Package Manager per Kubernetes)

Helm gestisce applicazioni pacchettizzate come **Chart** e installate come **Release**.

```bash
# Gestione repository
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update
helm search repo nginx

# Installazione con override dei valori
helm install my-web bitnami/nginx \
  --namespace web --create-namespace \
  --set replicaCount=3 \
  -f custom-values.yaml

# Ispezione dei valori di default di un chart prima di installarlo
helm show values bitnami/nginx > values.yaml

# Upgrade, History e Rollback
helm list -A
helm upgrade my-web bitnami/nginx -n web --set replicaCount=5
helm history my-web -n web
helm rollback my-web 1 -n web

# Rendering dei manifest senza installare (utile per debug o ispezione)
helm template my-web bitnami/nginx -f custom-values.yaml

# Disinstallazione
helm uninstall my-web -n web
```

### 7.2 Kustomize (Gestione Dichiarativa senza Template)

Kustomize è integrato nativamente in `kubectl` (`kubectl apply -k <dir>` e `kubectl kustomize <dir>`). Utilizza una struttura **Base + Overlays** (es. `dev`, `prod`).

Esempio `overlays/prod/kustomization.yaml`:
```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: production
namePrefix: prod-
commonLabels:
  env: prod
resources:
- ../../base
images:
- name: nginx
  newTag: "1.27-alpine"
replicas:
- name: web-deploy
  count: 4
patches:
- path: patch-resources.yaml
```

```bash
# Anteprima YAML generato
kubectl kustomize overlays/prod/

# Applicazione diretta al cluster
kubectl apply -k overlays/prod/
```

---

## 8. Trappole d'Esame (Dominio 1)

1. **`kubeadm` Upgrade — Ordine sbagliato dei pacchetti**: Aggiornare `kubelet` prima di `kubeadm upgrade apply` può causare instabilità. L'ordine rigoroso è sempre: `kubeadm` → `kubeadm upgrade apply/node` → `drain` → `kubelet` & `kubectl` → `systemctl daemon-reload && systemctl restart kubelet` → `uncordon`.
2. **Dimenticare `--ignore-daemonsets` nel `kubectl drain`**: Il comando fallisce se ci sono DaemonSet (come `kube-proxy` o Calico) sul nodo. Usa sempre `kubectl drain <node> --ignore-daemonsets --delete-emptydir-data`.
3. **`etcd` Restore — `ETCDCTL_API=3` e nuova `--data-dir`**: Dimenticare di aggiornare il `hostPath` in `/etc/kubernetes/manifests/etcd.yaml` fa ripartire `etcd` con i vecchi dati. Inoltre, verifica che `etcd` sia effettivamente risorto controllando `crictl ps` e `kubectl get pods -A`.
4. **RBAC — `apiGroups` errato**: `pods`, `services`, `configmaps`, `secrets` sono nel core group `""`, mentre `deployments`, `daemonsets`, `statefulsets` sono in `"apps"`, `ingresses`/`networkpolicies` in `"networking.k8s.io"`, `jobs`/`cronjobs` in `"batch"`.
5. **RBAC — `RoleBinding` con `ClusterRole`**: Se leghi un `ClusterRole` tramite un `RoleBinding` in namespace `alpha`, i permessi valgono **solo** nel namespace `alpha` (pattern molto usato in esame per riutilizzare il ClusterRole built-in `view` o `edit`).
6. **CSR — `signerName` e `usages`**: Per utenti client Kubernetes, `signerName` deve essere `kubernetes.io/kube-apiserver-client` e `usages` deve contenere `client auth`.
