# 99 — Deep Dive Tecnico CKA: Internals, Configurazioni Complete, Matrici Decisionali & Playbook di Troubleshooting

> **Scopo del documento**: Questo capitolo raccoglie gli **internals architetturali**, i **file di configurazione completi**, le **sintassi CLI esatte con flag reali**, le **matrici decisionali ("Quando usare X vs Y")**, gli **edge-case / trappole d'esame** e i **playbook passo-passo di troubleshooting** per affrontare gli scenari più difficili dell'esame **Certified Kubernetes Administrator (CKA — Curriculum 2025/2026)**.

---

## 1. Internals del Control Plane: API Server Pipeline, `kube-scheduler`, `etcd` & PKI

### 1.1 Pipeline Interna di `kube-apiserver`

Ogni richiesta HTTP/HTTPS (`kubectl`, `kubelet`, controller) attraversa una pipeline rigorosa prima di essere persistita in `etcd`:

```
[Client / kubectl / kubelet]
            |
            |  HTTPS :6443 (TLS 1.3 / mTLS)
            v
+-------------------------------------------------------------------+
| 1. AUTHENTICATION (AuthN) — Chi sei?                              |
|    X.509 Client Cert (CN=user, O=group) | ServiceAccount JWT      |
|    Bootstrap Token | OIDC | Webhook Token                         |
|    -> Fallimento: HTTP 401 Unauthorized                           |
+-------------------------------------------------------------------+
            |
            v
+-------------------------------------------------------------------+
| 2. AUTHORIZATION (AuthZ) — Puoi eseguire questo verb?             |
|    Modi: --authorization-mode=Node,RBAC (valutati in ordine)      |
|    Node Authorizer (solo kubelet) | RBAC | ABAC | Webhook         |
|    -> Fallimento: HTTP 403 Forbidden                              |
+-------------------------------------------------------------------+
            |
            v
+-------------------------------------------------------------------+
| 3. ADMISSION CONTROL (due fasi sequenziali)                       |
|    a) Mutating Admission (può modificare l'oggetto):              |
|       DefaultStorageClass, LimitRanger, ServiceAccount,           |
|       MutatingWebhookConfiguration                                |
|    b) Object Schema Validation (OpenAPI / CRD validation)         |
|    c) Validating Admission (solo sola lettura, approva/rifiuta):  |
|       ResourceQuota, PodSecurity, ValidatingAdmissionPolicy (CEL),|
|       ValidatingWebhookConfiguration                              |
|    -> Fallimento: HTTP 403 / 422 Unprocessable Entity             |
+-------------------------------------------------------------------+
            |
            v
+-------------------------------------------------------------------+
| 4. PERSISTENZA SU ETCD (gRPC/TLS :2379)                           |
|    Serializzazione (Protobuf/JSON) -> Encryption at Rest (se      |
|    configurata con --encryption-provider-config) -> Raft Commit   |
+-------------------------------------------------------------------+
```

### 1.2 Mappa Completa della PKI di un Cluster `kubeadm` (`/etc/kubernetes/pki/`)

Conoscere a memoria chi firma cosa ti permette di risolvere in 60 secondi i task di troubleshooting sui certificati e su `etcd`:

| Percorso File | Ruolo / Utilizzo | Firmato da |
| :--- | :--- | :--- |
| `/etc/kubernetes/pki/ca.crt` + `ca.key` | Root CA del cluster Kubernetes (valida 10 anni). | Self-signed |
| `/etc/kubernetes/pki/apiserver.crt` + `.key` | Certificato server di `kube-apiserver` (contiene SAN IP/DNS del control plane e `kubernetes.default.svc`). | `ca.crt` |
| `/etc/kubernetes/pki/apiserver-kubelet-client.crt` | Certificato client usato da `kube-apiserver` per chiamare `kubelet` (`:10250`, es. `kubectl logs`/`exec`). | `ca.crt` |
| `/etc/kubernetes/pki/front-proxy-ca.crt` | CA separata per Aggregation Layer (es. `metrics-server`, API estese). | Self-signed |
| `/etc/kubernetes/pki/etcd/ca.crt` + `.key` | Root CA dedicata esclusivamente al cluster `etcd`. | Self-signed |
| `/etc/kubernetes/pki/etcd/server.crt` + `.key` | Certificato server di `etcd` (`:2379`) — usato anche da `etcdctl` locale. | `etcd/ca.crt` |
| `/etc/kubernetes/pki/etcd/peer.crt` + `.key` | Autenticazione mTLS peer-to-peer tra membri `etcd` (`:2380`). | `etcd/ca.crt` |
| `/etc/kubernetes/pki/apiserver-etcd-client.crt` | Certificato client usato da `kube-apiserver` per autenticarsi su `etcd`. | `etcd/ca.crt` |
| `/etc/kubernetes/pki/sa.pub` + `sa.key` | Coppia di chiavi RSA per firmare e verificare i **ServiceAccount JWT Token**. | N/A |

Comandi `openssl` e `kubeadm` essenziali per verificare certificati all'esame:
```bash
# Verifica scadenza di tutti i certificati gestiti da kubeadm
sudo kubeadm certs check-expiration

# Ispeziona Subject, Issuer, SAN e date di validità di un certificato specifico
openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -text | grep -E "Subject:|Issuer:|Not Before|Not After|DNS:|IP Address:"

# Verifica se un certificato client è firmato dalla CA del cluster
openssl verify -CAfile /etc/kubernetes/pki/ca.crt /etc/kubernetes/pki/apiserver.crt

# Rinnova tutti i certificati (o uno solo, es. apiserver) e rigenera kubeconfig
sudo kubeadm certs renew all
# Nota: dopo il rinnovo, riavvia gli static pods del control plane (sposta/rimetti /etc/kubernetes/manifests/*.yaml o crictl stop)
```

### 1.3 `kubeadm` Configurazione Completa (`kubeadm-config.yaml`) — Stacked HA vs External `etcd`

All'esame può essere fornito (o richiesto di modificare) un file di configurazione dichiarativo `kubeadm`:

```yaml
apiVersion: kubeadm.k8s.io/v1beta4
kind: InitConfiguration
localAPIEndpoint:
  advertiseAddress: "10.0.0.10"
  bindPort: 6443
nodeRegistration:
  criSocket: "unix:///run/containerd/containerd.sock"
  kubeletExtraArgs:
  - name: cgroup-driver
    value: systemd
---
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
kubernetesVersion: "v1.32.0"
controlPlaneEndpoint: "lb.k8s.local:6443"   # Obbligatorio per HA multi-control-plane
networking:
  podSubnet: "192.168.0.0/16"               # Calico default (Flannel usa 10.244.0.0/16)
  serviceSubnet: "10.96.0.0/12"
  dnsDomain: "cluster.local"
etcd:
  local:
    dataDir: "/var/lib/etcd"
---
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
cgroupDriver: systemd
staticPodPath: /etc/kubernetes/manifests
```

Comandi `kubeadm` con flag reali:
```bash
# Inizializzazione da file config con upload certificati per nodi control plane HA secondari
sudo kubeadm init --config=kubeadm-config.yaml --upload-certs

# Rigenerare la certificate-key per unire un altro control plane in HA
sudo kubeadm init phase upload-certs --upload-certs

# Unire un control plane secondario in HA
sudo kubeadm join lb.k8s.local:6443 --token <token> \
  --discovery-token-ca-cert-hash sha256:<hash> \
  --control-plane --certificate-key <cert-key>

# Verificare configurazione attuale del cluster salvata in ConfigMap
kubectl -n kube-system get cm kubeadm-config -o yaml
```

### 1.4 `etcd` Internals: Quorum Raft, Healthcheck, Restore Multi-Membro & Trappole

Formula di tolleranza ai guasti di Raft: con $N$ nodi, il quorum è $\lfloor N/2 \rfloor + 1$ e i guasti tollerati sono $\lfloor (N-1)/2 \rfloor$:
- **1 nodo**: quorum 1, tollera **0** guasti.
- **2 nodi**: quorum 2, tollera **0** guasti (peggio di 1 nodo!).
- **3 nodi**: quorum 2, tollera **1** guasto.
- **5 nodi**: quorum 3, tollera **2** guasti.

Comandi CLI reali `etcdctl` / `etcdutl` (verifica sempre i flag nel manifest `/etc/kubernetes/manifests/etcd.yaml`):
```bash
# Variabili d'ambiente per evitare di ripetere i flag ad ogni comando!
export ETCDCTL_API=3
export ETCDCTL_ENDPOINTS="https://127.0.0.1:2379"
export ETCDCTL_CACERT="/etc/kubernetes/pki/etcd/ca.crt"
export ETCDCTL_CERT="/etc/kubernetes/pki/etcd/server.crt"
export ETCDCTL_KEY="/etc/kubernetes/pki/etcd/server.key"

# Verifica salute, leader e lista membri
etcdctl endpoint health --write-out=table
etcdctl endpoint status --write-out=table
etcdctl member list --write-out=table

# Backup snapshot
etcdctl snapshot save /tmp/etcd-snap.db

# Verifica integrità snapshot (etcdutl non richiede connessione al server)
etcdutl snapshot status /tmp/etcd-snap.db --write-out=table

# Restore snapshot su singolo nodo (nuova data-dir!)
sudo etcdutl snapshot restore /tmp/etcd-snap.db \
  --data-dir=/var/lib/etcd-restored

# Restore esplicito preservando nome/token/peer-urls (richiesto su cluster HA o se specificato nel task)
sudo etcdutl snapshot restore /tmp/etcd-snap.db \
  --data-dir=/var/lib/etcd-restored \
  --name=controlplane \
  --initial-cluster="controlplane=https://10.0.0.10:2380" \
  --initial-cluster-token=etcd-cluster-1 \
  --initial-advertise-peer-urls="https://10.0.0.10:2380"
```

> **Trappola d'Esame `etcd` Restore**:
> 1. Se il cluster usa `etcd` come **servizio systemd esterno** (non Static Pod!), devi: fermare `systemctl stop etcd`, ripristinare lo snapshot, verificare ownership (`chown -R etcd:etcd /var/lib/etcd-restored`), aggiornare `--data-dir` nel file `/etc/systemd/system/etcd.service`, eseguire `systemctl daemon-reload && systemctl start etcd`.
> 2. Se `etcd` è uno **Static Pod**, controlla SEMPRE sia `volumes[].hostPath.path` sia (eventualmente) `--data-dir` in `/etc/kubernetes/manifests/etcd.yaml`. Cambiare solo `hostPath.path` (lasciando `mountPath: /var/lib/etcd` e `--data-dir=/var/lib/etcd` invariati) è il metodo più pulito e meno soggetto a errori.

---

## 2. Internals dello Scheduling & Workloads

### 2.1 Ciclo Interno di `kube-scheduler`

```
[Pod creato con spec.nodeName == ""]
            |
            v
+-------------------------------------------------------------------+
| SCHEDULING CYCLE (seriale, uno alla volta)                        |
|  1. QueueSort: ordina i Pod Pending per PriorityClass.value       |
|  2. PreFilter / Filter (ex Predicates):                           |
|     - NodeResourcesFit (CPU/RAM requests <= Allocatable)          |
|     - TaintToleration (taint NoSchedule/NoExecute tollerati?)     |
|     - NodeAffinity / NodeSelector / NodeName                      |
|     - PodTopologySpread / InterPodAffinity                        |
|     - VolumeBinding (PVC WaitForFirstConsumer / zona disco)       |
|     -> Se 0 nodi idonei: entra in PostFilter (Preemption di Pod   |
|        con PriorityClass inferiore, se preemptionPolicy lo consente)|
|  3. PreScore / Score (ex Priorities, punteggio 0..100 per nodo):  |
|     - LeastAllocated / BalancedAllocation                         |
|     - ImageLocality (immagine già presente sul nodo)              |
|     - InterPodAffinity / NodeAffinity (preferred...)              |
|  4. Reserve: riserva temporaneamente le risorse in cache          |
+-------------------------------------------------------------------+
            |
            v
+-------------------------------------------------------------------+
| BINDING CYCLE (asincrono / concorrente)                           |
|  5. Permit / PreBind (es. provisioning dinamico volume CSI)       |
|  6. Bind: POST /api/v1/namespaces/<ns>/pods/<pod>/binding         |
+-------------------------------------------------------------------+
```

### 2.2 `PodDisruptionBudget` (PDB) e Impatto su `kubectl drain`

Un **PDB** (`policy/v1`) limita il numero di Pod di un'applicazione che possono essere temporaneamente indisponibili durante **interruzioni volontarie** (`kubectl drain`, autoscaler scale-down, eviction API). *Non protegge da crash hardware involontari.*

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web-pdb
  namespace: prod
spec:
  minAvailable: 2          # Mutuamente esclusivo con maxUnavailable! (può essere intero o %)
  selector:
    matchLabels:
      app: web
```

> **Trappola d'Esame `kubectl drain` bloccato**:
> Se `kubectl drain worker01 --ignore-daemonsets --delete-emptydir-data` resta appeso con `error when evicting pods/"web-xyz": Cannot evict pod as it would violate the pod's disruption budget`:
> 1. Controlla `kubectl get pdb -A` (guarda la colonna `ALLOWED DISRUPTIONS`: se è `0`, il drain è bloccato!).
> 2. Cause tipiche: il Deployment ha `replicas: 1` e il PDB ha `minAvailable: 1` (oppure `maxUnavailable: 0`), oppure gli altri Pod non sono `Ready`.
> 3. Fix: scala temporaneamente il Deployment (`kubectl scale deploy web --replicas=2`) o correggi il PDB, **non** usare `--disable-eviction` a meno che non sia esplicitamente richiesto (perché bypassa tutti i PDB!).

### 2.3 Matrice Decisionale: Workloads & Scheduling

| Esigenza Operativa | Risorsa / Meccanismo Corretto | Perché NON l'alternativa |
| :--- | :--- | :--- |
| App stateless con rollout zero-downtime | **`Deployment`** | `StatefulSet` aggiunge complessità superflua; un Pod standalone non si ricrea se il nodo muore. |
| Database / Broker con identità DNS e disco per replica | **`StatefulSet`** + Headless Service | Un `Deployment` conchiuso su PVC `RWO` condivide lo stesso PVC tra tutte le repliche → `Multi-Attach error` su nodi diversi. |
| Agente di logging / monitoring / CNI su ogni nodo | **`DaemonSet`** | Un `Deployment` non garantisce esattamente 1 Pod per nodo (inclusi nuovi nodi futuri). |
| Log shipper / proxy in un **`Job`** | **Native Sidecar** (`initContainers` + `restartPolicy: Always`) | Un sidecar classico in `spec.containers` non esce mai → il `Job` resta bloccato in `Running` per sempre! |
| Riservare un nodo solo a carichi GPU | **Taint** sul nodo + **Toleration** + **`nodeAffinity`** sul Pod | La sola Toleration non impedisce al Pod GPU di finire su nodi CPU; la sola `nodeAffinity` non impedisce ai Pod normali di finire sul nodo GPU! |
| Bilanciare repliche tra Availability Zones | **`TopologySpreadConstraints`** (`maxSkew: 1`) | `podAntiAffinity` hard permette al massimo 1 Pod per zona (blocca la 4ª replica se hai 3 zone). |
| Autoscaling su CPU/RAM | **`HPA` (`autoscaling/v2`)** | Richiede `metrics-server` e `resources.requests`. Non scala a 0. |
| Autoscaling su coda Kafka/RabbitMQ + scale-to-zero | **`KEDA` (`ScaledObject`)** | HPA nativo non supporta `minReplicas: 0` né trigger event-driven esterni out-of-the-box. |
| Ridimensionare CPU/RAM dei container esistenti | **`VPA`** | HPA aggiunge repliche orizzontalmente; VPA modifica requests/limits verticalmente (mai usare entrambi su CPU/RAM insieme). |

---

## 3. Internals del Networking: Flusso Pacchetti, CoreDNS, Gateway API & NetworkPolicy

### 3.1 Flusso di un Pacchetto verso un `Service` (Pod A → Service → Pod B)

```
[Pod A: 10.244.1.10] ---> curl http://web-svc.prod.svc.cluster.local:80
        |
        | 1. Query DNS UDP :53 -> CoreDNS (10.96.0.10) -> risponde ClusterIP 10.96.45.20
        v
   eth0 (Pod A) <=== veth pair ===> vethXXXX (Host Node 1)
                                          |
        | 2. PREROUTING / OUTPUT iptables (KUBE-SERVICES -> KUBE-SVC-XXX -> KUBE-SEP-YYY)
        |    oppure IPVS hash table / eBPF Cilium:
        |    DNAT: 10.96.45.20:80 ---> 10.244.2.15:8080 (IP reale di Pod B su Node 2!)
        v
   [CNI Overlay VXLAN / Geneve / BGP Route] ===> Rete Fisica ===> [Host Node 2]
                                                                        |
                                                                   vethYYYY
                                                                        |
                                                                [Pod B: 10.244.2.15:8080]
```

### 3.2 Matrice Decisionale: `kube-proxy` Modes & CNI

| Modalità / CNI | Complessità Lookup | Supporto `NetworkPolicy` | Quando sceglierlo |
| :--- | :---: | :---: | :--- |
| `kube-proxy` **`iptables`** | $O(N)$ lineare | Dipende dal CNI | Cluster piccoli (< 1000 Service), default storico. |
| `kube-proxy` **`IPVS`** | $O(1)$ hash table | Dipende dal CNI | Cluster grandi (> 1000 Service), algoritmi LB (`rr`, `lc`, `sh`). |
| `kube-proxy` **`nftables`** | $O(1)$ map/set | Dipende dal CNI | Alternativa moderna a `iptables` su kernel Linux recenti (K8s 1.31+ GA). |
| **Flannel** (CNI) | VXLAN overlay | **NO** | Solo lab semplici; **NON** applica le `NetworkPolicy` (le ignora silenziosamente!). |
| **Calico** (CNI) | BGP / IP-in-IP / VXLAN | **SÌ** (L3/L4 + Global) | Produzione standard on-prem/cloud, pieno supporto `NetworkPolicy`. |
| **Cilium** (CNI) | **eBPF** kernel-native | **SÌ** (L3/L4/L7 + Hubble) | Alte prestazioni, sostituzione di `kube-proxy`, osservabilità L7, Gateway API integrato. |

### 3.3 CoreDNS `Corefile` Reale e Problema `ndots:5`

Configurazione tipica in `kubectl -n kube-system get cm coredns -o yaml`:
```
.:53 {
    errors
    health {
       lameduck 5s
    }
    ready
    kubernetes cluster.local in-addr.arpa ip6.arpa {
       pods insecure
       fallthrough in-addr.arpa ip6.arpa
       ttl 30
    }
    prometheus :9153
    forward . /etc/resolv.conf {
       max_concurrent 1000
    }
    cache 30
    loop
    reload
    loadbalance
}
```
- **Plugin `loop`**: se CoreDNS rileva un loop di forwarding (es. `/etc/resolv.conf` del nodo punta a `127.0.0.53` di `systemd-resolved` che rimanda a se stesso), CoreDNS **va in CrashLoopBackOff** con errore `plugin/loop: Loop (127.0.0.1:xxxxx -> :53) detected`! Fix: cambiare `forward . /etc/resolv.conf` in `forward . 8.8.8.8` (o upstream DNS reale) oppure configurare `--resolv-conf=/run/systemd/resolve/resolv.conf` su `kubelet`.
- **`ndots:5` in `/etc/resolv.conf` del Pod**: qualsiasi nome con meno di 5 punti (es. `api.github.com` = 2 punti) viene cercato prima nei domini `search` (`<ns>.svc.cluster.local`, `svc.cluster.local`, `cluster.local`). Un punto finale (`api.github.com.`) forza la query FQDN diretta!

### 3.4 Gateway API Avanzata: Filtri (`URLRewrite`, `RequestRedirect`, `RequestHeaderModifier`) e `ReferenceGrant`

Esempio completo di `HTTPRoute` con **HTTP→HTTPS Redirect**, **Header-based Canary** e **Path Rewrite**:
```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: advanced-routing
  namespace: frontend
spec:
  parentRefs:
  - name: main-gateway
    namespace: infra
    sectionName: https-listener     # Lega la route a uno specifico listener del Gateway!
  hostnames:
  - "api.example.com"
  rules:
  # Regola 1: se presente header X-Canary: true -> manda 100% a v2 nel namespace backend (richiede ReferenceGrant!)
  - matches:
    - headers:
      - type: Exact
        name: X-Canary
        value: "true"
      path:
        type: PathPrefix
        value: /v1
    filters:
    - type: URLRewrite
      urlRewrite:
        path:
          type: ReplacePrefixMatch
          replacePrefixMatch: /
    backendRefs:
    - name: api-v2-svc
      namespace: backend            # Cross-namespace! Richiede ReferenceGrant in namespace "backend"
      port: 8080
  # Regola 2: traffico standard -> v1 nello stesso namespace
  - matches:
    - path:
        type: PathPrefix
        value: /v1
    backendRefs:
    - name: api-v1-svc
      port: 8080
```

> **Checklist Debug Gateway API in 30 Secondi**:
> 1. `kubectl get gatewayclass` → `ACCEPTED: True`?
> 2. `kubectl describe gateway <gw> -n <ns>` → verifica `Programmed: True`, `Addresses` assegnati, `AttachedRoutes` > 0 e `allowedRoutes.namespaces.from` (`Same`, `All`, `Selector`).
> 3. `kubectl describe httproute <route> -n <ns>` → controlla `Status.Parents[].Conditions`:
>    - `Accepted: False` (`Reason: NotAllowedByListeners` o `NoMatchingListenerHostname`) → controlla `allowedRoutes` e `hostnames`.
>    - `ResolvedRefs: False` (`Reason: RefNotPermitted`) → **manca un `ReferenceGrant`** nel namespace del `Service` destinazione!
>    - `ResolvedRefs: False` (`Reason: BackendNotFound`) → nome/namespace/porta del `Service` errati.

---

## 4. Internals dello Storage: Flusso CSI, Recovery PV `Released` & Finalizers

### 4.1 Ciclo di Vita di un Volume CSI (Provision → Attach → Mount)

```
1. PROVISION (Controller Plugin) : PVC creato -> CreateVolume() -> disco creato + PV bound
2. ATTACH    (AD Controller)     : Pod schedulato su Node X -> ControllerPublishVolume() -> disco collegato a Node X (crea VolumeAttachment)
3. MOUNT     (Node Plugin)       : kubelet su Node X -> NodeStageVolume() (mkfs + global mount) -> NodePublishVolume() (bind mount nel Pod)
```

### 4.2 Procedura Reale di Recovery di un PV in Stato `Released`

Quando un PVC legato a un PV con `persistentVolumeReclaimPolicy: Retain` viene cancellato, il PV passa a **`Released`** e **nessun nuovo PVC può legarsi ad esso** perché `spec.claimRef` punta ancora al vecchio PVC!
Per renderlo nuovamente **`Available`** (conservando i dati sul disco):
```bash
# 1. Ispeziona spec.claimRef
kubectl get pv pv-data-01 -o jsonpath='{.spec.claimRef}'

# 2. Rimuovi spec.claimRef tramite JSON Patch (più veloce e sicuro di kubectl edit!)
kubectl patch pv pv-data-01 --type=json -p='[{"op": "remove", "path": "/spec/claimRef"}]'

# 3. Verifica che lo stato torni immediatamente "Available"
kubectl get pv pv-data-01
```

### 4.3 Matrice Decisionale: Storage & Volumi

| Scenario | Scelta Corretta | Nota / Edge-Case d'Esame |
| :--- | :--- | :--- |
| Condividere file tra container nello stesso Pod | `emptyDir` | Sopravvive ai restart del container, distrutto con il Pod. |
| Volume locale o cloud multi-AZ | `StorageClass` con `volumeBindingMode: WaitForFirstConsumer` | Il PVC resta `Pending` finché non esiste un Pod consumer (comportamento atteso!). |
| Ridimensionare un PVC a caldo | `allowVolumeExpansion: true` sulla `StorageClass` + `kubectl patch pvc` | Solo espansione (mai shrink!). Alcuni filesystem richiedono il riavvio del Pod per `resize2fs`. |
| Deployment con PVC `RWO` che blocca il RollingUpdate (`Multi-Attach`) | Imposta `spec.strategy.type: Recreate` (o migra a `StatefulSet`) | Con `RollingUpdate`, il nuovo Pod su un altro nodo non può montare il disco `RWO` ancora attaccato al vecchio Pod. |
| Più Pod su nodi diversi devono scrivere sugli stessi file | PVC con `accessModes: [ReadWriteMany]` (`RWX`, es. NFS/CephFS/EFS) | I dischi a blocchi (`EBS`, `PD`, `local-path`) supportano solo `RWO`/`RWOP`. |
| Aggiornamenti live di una ConfigMap montata come file | Volume mount **senza** `subPath` | Con `subPath`, `kubelet` NON aggiorna mai il file quando la ConfigMap cambia! |

---

## 5. Playbook di Troubleshooting Passo-Passo (Alberi Decisionali CKA)

### 5.1 Playbook A — `kubectl` Restituisce `connection refused :6443` o `Unable to connect to the server`

1. **Verifica `~/.kube/config`**:
   ```bash
   kubectl config current-context
   grep -E "server:|certificate-authority|client-certificate" ~/.kube/config
   ```
   *(Controlla porta `6443`, IP del control plane, file certificati validi).*
2. **Accedi al Control Plane e controlla `kubelet` + `containerd`**:
   ```bash
   sudo systemctl status containerd kubelet --no-pager
   ```
   Se fermi: `sudo systemctl enable --now containerd kubelet`.
3. **Ispeziona i container statici via CRI (`crictl`)**:
   ```bash
   sudo crictl ps -a | grep -E "kube-apiserver|etcd"
   sudo crictl logs <CONTAINER_ID_EXITED>
   ```
4. **Controlla i manifest in `/etc/kubernetes/manifests/`**:
   - `kube-apiserver.yaml`: verifica `--etcd-servers=https://127.0.0.1:2379` (non `2380`!), `--client-ca-file=/etc/kubernetes/pki/ca.crt`, `--etcd-cafile`, `--etcd-certfile`, `--etcd-keyfile`, `--authorization-mode=Node,RBAC`, typo nei flag.
   - `etcd.yaml`: verifica `--data-dir`, `volumes[].hostPath.path`, certificati `/etc/kubernetes/pki/etcd/*`.
   - Verifica che non ci siano file `.bak` o YAML invalidi in `/etc/kubernetes/manifests/`.
5. **Controlla i certificati**:
   ```bash
   sudo kubeadm certs check-expiration
   ```

### 5.2 Playbook B — Worker Node in Stato `NotReady`

1. Dal Control Plane: `kubectl describe node <worker>` → controlla sezione `Conditions` (`Ready`, `DiskPressure`, `MemoryPressure`, `NetworkUnavailable`) e `Events`.
2. `ssh <worker>` e controlla i servizi:
   ```bash
   sudo systemctl status kubelet containerd --no-pager
   sudo journalctl -u kubelet -n 80 --no-pager
   ```
3. **Mappa dei file di configurazione `kubelet` da verificare nell'ordine**:
   - `/usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf` (flag `--kubeconfig`, `--config`, `--bootstrap-kubeconfig`).
   - `/etc/kubernetes/kubelet.conf` (campo `server: https://<CP-IP>:6443`, certificato `client-certificate: /var/lib/kubelet/pki/kubelet-client-current.pem`).
   - `/var/lib/kubelet/config.yaml` (`cgroupDriver: systemd`, `authentication.x509.clientCAFile: /etc/kubernetes/pki/ca.crt`).
   - `/etc/containerd/config.toml` (`SystemdCgroup = true`, plugin `cri` non disabilitato in `disabled_plugins`).
4. **Controlla risorse di sistema**:
   ```bash
   free -h        # Swap deve essere 0 (altrimenti: sudo swapoff -a)
   df -h          # Disco root / /var/lib/containerd < 85%
   ls /etc/cni/net.d/   # Configurazione CNI presente?
   ```
5. Applica e verifica:
   ```bash
   sudo systemctl daemon-reload && sudo systemctl restart containerd kubelet
   ```

### 5.3 Playbook C — Exit Code Linux dei Container in `CrashLoopBackOff`

| Exit Code | Segnale / Significato | Causa Tipica in Kubernetes |
| :---: | :--- | :--- |
| **`0`** | Completato con successo | Il processo termina subito (es. `busybox` senza comando persistente) e `restartPolicy: Always` lo riavvia in loop. |
| **`1`** | Errore generico applicativo | Eccezione app, file di config mancante, variabile d'ambiente errata (`kubectl logs <pod> --previous`). |
| **`126`** | Comando non eseguibile | Permessi mancanti (`chmod +x`) sullo script montato da ConfigMap (`defaultMode: 0755`). |
| **`127`** | Comando non trovato | Typo in `command:`/`args:` o binario assente nell'immagine. |
| **`137`** | `SIGKILL` (`128 + 9`) | **`OOMKilled`** (superato `limits.memory`) oppure container non ha gestito `SIGTERM` entro `terminationGracePeriodSeconds` (o `livenessProbe` fallita). |
| **`143`** | `SIGTERM` (`128 + 15`) | Terminazione graziosa richiesta da `kubelet` (eviction, rollout, `livenessProbe` fallita). |

---

## 6. Tabella Riassuntiva: Le 12 Trappole Mortali dell'Esame CKA

1. **Dimenticare `kubectl config use-context <ctx>`**: risolvi perfettamente il task ma sul cluster sbagliato → **0 punti**.
2. **Dimenticare il namespace (`-n <ns>`)**: crei la risorsa in `default` invece che nel namespace richiesto.
3. **File di backup dentro `/etc/kubernetes/manifests/`**: `kubelet` tenta di eseguire `kube-apiserver.yaml.bak` causando conflitti di porta! Salva i backup sempre in `/tmp/`.
4. **Dimenticare `systemctl daemon-reload`** dopo aver editato `/usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf`.
5. **NetworkPolicy Egress senza porta 53 UDP/TCP**: qualsiasi risoluzione DNS interna fallisce silenziosamente.
6. **NetworkPolicy `namespaceSelector` + `podSelector` con trattino `-` extra**: trasforma un `AND` (restrittivo) in un `OR` (permissivo).
7. **Gateway API cross-namespace senza `ReferenceGrant`**: `HTTPRoute` resta con `ResolvedRefs: False`.
8. **HPA senza `resources.requests.cpu`**: HPA mostra `<unknown>/50%` e non scala mai.
9. **Static PV senza `storageClassName` vs PVC senza `storageClassName`**: il PVC eredita la StorageClass di default e non si lega al PV statico (`storageClassName: ""` esplicito su entrambi!).
10. **PVC `Pending` con `WaitForFirstConsumer`**: non è rotto, aspetta solo che un Pod lo monti.
11. **`kubectl drain` senza `--ignore-daemonsets --delete-emptydir-data`** (o bloccato da un PDB con `ALLOWED DISRUPTIONS = 0`).
12. **Lasciare un `ssh worker01` aperto**: esegui il task successivo sul worker node invece che sulla workstation/control-plane! Verifica sempre il prompt bash (`exit` a fine task).
