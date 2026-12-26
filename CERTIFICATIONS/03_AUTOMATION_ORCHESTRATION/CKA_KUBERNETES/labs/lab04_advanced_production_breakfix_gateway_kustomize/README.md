# Lab 04 — Scenari Avanzati di Produzione: Kustomize, Native Sidecar Job, Gateway API Cross-Namespace, Zero-Trust NetworkPolicy, PDB Drain & Recovery PV `Released`

> **Obiettivo**: Esercitarsi sugli scenari ad alta difficoltà del curriculum CKA 2025/2026 integrando tutti i 5 domini d'esame in un workspace riproducibile in `/tmp/cka-lab04/`, completo di script di bootstrap e script di verifica automatica.

---

## Prerequisiti

- Un cluster Kubernetes funzionante (`kind`, `minikube`, `k3s` o `kubeadm` v1.29+ per il supporto ai Native Sidecar).
- `kubectl` configurato e funzionante (`kubectl get nodes`).
- Un CNI che supporti `NetworkPolicy` (es. Calico o Cilium) per verificare il blocco effettivo nell'Esercizio 4 (su `kind` senza Calico la policy viene comunque creata e validata sintatticamente).
- Per l'Esercizio 3 (Gateway API), se le CRD Gateway API non sono ancora presenti nel cluster, il comando di setup le installa direttamente (`standard-install.yaml`).

---

## Step 0 — Bootstrap del Workspace Riproducibile in `/tmp/cka-lab04`

Esegui questo blocco per creare la struttura di directory e i manifest di base in `/tmp/cka-lab04/`:

```bash
rm -rf /tmp/cka-lab04
mkdir -p /tmp/cka-lab04/{kustomize/base,kustomize/overlays/prod,gateway,netpol,pdb,storage}

# Crea i namespace isolati per il lab
kubectl create ns lab04-frontend --dry-run=client -o yaml | kubectl apply -f -
kubectl create ns lab04-backend  --dry-run=client -o yaml | kubectl apply -f -
kubectl create ns lab04-ops      --dry-run=client -o yaml | kubectl apply -f -
```

---

## Esercizio 1 — Kustomize Base + Overlay di Produzione (ConfigMapGenerator, Image Override & JSON6902 Patch)

**Scenario**: Devi distribuire un'applicazione `orders-api` nel namespace `lab04-backend` usando Kustomize (`kubectl apply -k`), applicando un overlay `prod` che:
1. Aggiunga il prefisso `prod-` a tutte le risorse e la label `env: prod`.
2. Generi una `ConfigMap` immutabile `orders-cfg` (con hash automatico!) da un file properties.
3. Cambi il tag dell'immagine da `nginx:1.26-alpine` a `nginx:1.27-alpine` e porti le repliche da `1` a `3`.
4. Aggiunga `resources.requests` e `resources.limits` tramite una patch YAML.

### 1.1 Crea i file Base e Overlay in `/tmp/cka-lab04/kustomize/`

```bash
cat <<'EOF' > /tmp/cka-lab04/kustomize/base/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
spec:
  replicas: 1
  selector:
    matchLabels:
      app: orders-api
  template:
    metadata:
      labels:
        app: orders-api
    spec:
      containers:
      - name: api
        image: nginx:1.26-alpine
        ports:
        - containerPort: 80
EOF

cat <<'EOF' > /tmp/cka-lab04/kustomize/base/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: orders-svc
spec:
  selector:
    app: orders-api
  ports:
  - port: 8080
    targetPort: 80
EOF

cat <<'EOF' > /tmp/cka-lab04/kustomize/base/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- deployment.yaml
- service.yaml
EOF

# File properties per configMapGenerator nell'overlay prod
cat <<'EOF' > /tmp/cka-lab04/kustomize/overlays/prod/app.properties
LOG_LEVEL=warn
CACHE_TTL=300
FEATURE_CANARY=enabled
EOF

# Strategic Merge Patch per risorse e envFrom
cat <<'EOF' > /tmp/cka-lab04/kustomize/overlays/prod/patch-resources.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
spec:
  template:
    spec:
      containers:
      - name: api
        envFrom:
        - configMapRef:
            name: orders-cfg
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
          limits:
            cpu: "200m"
            memory: "128Mi"
EOF

cat <<'EOF' > /tmp/cka-lab04/kustomize/overlays/prod/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: lab04-backend
namePrefix: prod-
labels:
- pairs:
    env: prod
  includeSelectors: false
resources:
- ../../base
configMapGenerator:
- name: orders-cfg
  envs:
  - app.properties
images:
- name: nginx
  newTag: "1.27-alpine"
replicas:
- name: orders-api
  count: 3
patches:
- path: patch-resources.yaml
EOF
```

### 1.2 Anteprima e Applicazione

```bash
# Verifica il rendering completo prima di applicare (controlla il suffisso hash della ConfigMap!)
kubectl kustomize /tmp/cka-lab04/kustomize/overlays/prod/

# Applica l'overlay
kubectl apply -k /tmp/cka-lab04/kustomize/overlays/prod/

# Verifica rollout, immagine e ConfigMap generata
kubectl rollout status deploy/prod-orders-api -n lab04-backend
kubectl get deploy,svc,cm -n lab04-backend
kubectl get deploy prod-orders-api -n lab04-backend -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

---

## Esercizio 2 — Native Sidecar (`restartPolicy: Always`) in un `Job` Kubernetes

**Scenario**: Un `Job` batch deve eseguire un calcolo di 5 secondi scrivendo log in `/var/log/batch/run.log`, mentre un sidecar raccoglie i log con `tail -F`. Con un sidecar tradizionale in `spec.containers`, il `Job` non completerebbe mai! Usiamo un **Native Sidecar** (`initContainers` + `restartPolicy: Always`).

```bash
cat <<'EOF' > /tmp/cka-lab04/native-sidecar-job.yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: etl-batch-job
  namespace: lab04-ops
spec:
  backoffLimit: 2
  template:
    spec:
      restartPolicy: Never
      volumes:
      - name: logs
        emptyDir: {}
      initContainers:
      - name: log-shipper
        image: busybox:1.36
        restartPolicy: Always        # <--- Native Sidecar! Termina automaticamente quando main finisce
        command: ["sh", "-c", "touch /var/log/batch/run.log && tail -n+1 -F /var/log/batch/run.log"]
        volumeMounts:
        - name: logs
          mountPath: /var/log/batch
      containers:
      - name: etl-worker
        image: busybox:1.36
        command: ["sh", "-c", "for i in 1 2 3 4 5; do echo \"[ETL] step $i done\" >> /var/log/batch/run.log; sleep 1; done"]
        volumeMounts:
        - name: logs
          mountPath: /var/log/batch
EOF

kubectl apply -f /tmp/cka-lab04/native-sidecar-job.yaml
kubectl wait --for=condition=complete --timeout=60s job/etl-batch-job -n lab04-ops
kubectl get job,pods -n lab04-ops
kubectl logs -n lab04-ops job/etl-batch-job -c log-shipper
```

---

## Esercizio 3 — Gateway API Cross-Namespace Routing (`Gateway` + `HTTPRoute` + `ReferenceGrant`)

**Scenario**: Esporre il Service `prod-orders-svc` (porta `8080`, nel namespace **`lab04-backend`**) attraverso una `HTTPRoute` creata nel namespace **`lab04-frontend`**, con `URLRewrite` da `/orders` a `/` e autorizzazione cross-namespace tramite `ReferenceGrant`.

### 3.1 Installa le CRD Gateway API (se non già presenti)

```bash
kubectl get crd httproutes.gateway.networking.k8s.io >/dev/null 2>&1 || \
  kubectl apply -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.2.1/standard-install.yaml
```

### 3.2 Crea `GatewayClass`, `Gateway`, `HTTPRoute` e `ReferenceGrant`

```bash
cat <<'EOF' > /tmp/cka-lab04/gateway/gateway-stack.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: GatewayClass
metadata:
  name: lab04-gw-class
spec:
  controllerName: example.net/lab04-gateway-controller
---
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: edge-gateway
  namespace: lab04-frontend
spec:
  gatewayClassName: lab04-gw-class
  listeners:
  - name: http
    protocol: HTTP
    port: 80
    hostname: "orders.lab04.local"
    allowedRoutes:
      namespaces:
        from: Same
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: orders-route
  namespace: lab04-frontend
spec:
  parentRefs:
  - name: edge-gateway
  hostnames:
  - "orders.lab04.local"
  rules:
  - matches:
    - path:
        type: PathPrefix
        value: /orders
    filters:
    - type: URLRewrite
      urlRewrite:
        path:
          type: ReplacePrefixMatch
          replacePrefixMatch: /
    backendRefs:
    - name: prod-orders-svc
      namespace: lab04-backend
      port: 8080
---
apiVersion: gateway.networking.k8s.io/v1beta1
kind: ReferenceGrant
metadata:
  name: allow-frontend-orders
  namespace: lab04-backend
spec:
  from:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    namespace: lab04-frontend
  to:
  - group: ""
    kind: Service
    name: prod-orders-svc
EOF

kubectl apply -f /tmp/cka-lab04/gateway/gateway-stack.yaml
kubectl get gatewayclass,gateway,httproute,referencegrant -A
```

---

## Esercizio 4 — Zero-Trust `NetworkPolicy` (AND vs OR + Egress DNS Porta 53) & RBAC Matrix

### 4.1 `NetworkPolicy` restrittiva su `prod-orders-api` in `lab04-backend`

Consente Ingress sulla porta `80/TCP` **solo** ai Pod con label `role=web` **E** situati nel namespace `lab04-frontend`, ed Egress **solo** per DNS (`53` UDP/TCP verso `kube-system`).

```bash
cat <<'EOF' > /tmp/cka-lab04/netpol/orders-netpol.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: orders-zero-trust
  namespace: lab04-backend
spec:
  podSelector:
    matchLabels:
      app: orders-api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: lab04-frontend
      podSelector:
        matchLabels:
          role: web
    ports:
    - protocol: TCP
      port: 80
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
      podSelector:
        matchLabels:
          k8s-app: kube-dns
    ports:
    - protocol: UDP
      port: 53
    - protocol: TCP
      port: 53
EOF

kubectl apply -f /tmp/cka-lab04/netpol/orders-netpol.yaml
kubectl describe netpol orders-zero-trust -n lab04-backend
```

### 4.2 RBAC Least-Privilege: `ServiceAccount` + `Role` + `RoleBinding` + Verifica `can-i`

```bash
kubectl create sa auditor-sa -n lab04-backend
kubectl create role backend-auditor \
  --verb=get,list,watch \
  --resource=pods,pods/log,services,deployments.apps \
  -n lab04-backend
kubectl create rolebinding backend-auditor-rb \
  --role=backend-auditor \
  --serviceaccount=lab04-backend:auditor-sa \
  -n lab04-backend

# Matrice di verifica permessi
kubectl auth can-i list pods -n lab04-backend --as=system:serviceaccount:lab04-backend:auditor-sa         # yes
kubectl auth can-i get pods/log -n lab04-backend --as=system:serviceaccount:lab04-backend:auditor-sa      # yes
kubectl auth can-i delete pods -n lab04-backend --as=system:serviceaccount:lab04-backend:auditor-sa       # no
kubectl auth can-i list secrets -n lab04-backend --as=system:serviceaccount:lab04-backend:auditor-sa      # no
kubectl auth can-i list pods -n lab04-frontend --as=system:serviceaccount:lab04-backend:auditor-sa        # no
```

---

## Esercizio 5 — Break-Fix: `PodDisruptionBudget` Bloccante & Recovery di un `PersistentVolume` `Released`

### 5.1 Scenario A: PDB mal configurato (`ALLOWED DISRUPTIONS = 0`)

```bash
cat <<'EOF' > /tmp/cka-lab04/pdb/broken-pdb.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: critical-api
  namespace: lab04-ops
spec:
  replicas: 1
  selector:
    matchLabels:
      app: critical-api
  template:
    metadata:
      labels:
        app: critical-api
    spec:
      containers:
      - name: nginx
        image: nginx:1.27-alpine
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: critical-api-pdb
  namespace: lab04-ops
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: critical-api
EOF

kubectl apply -f /tmp/cka-lab04/pdb/broken-pdb.yaml
kubectl rollout status deploy/critical-api -n lab04-ops
kubectl get pdb -n lab04-ops
# Osserva: ALLOWED DISRUPTIONS = 0! Un `kubectl drain` sul nodo di questo Pod rimarrebbe bloccato!

# Fix: scala il Deployment a 2 repliche così che 1 disruption sia consentita mantenendo alta disponibilità
kubectl scale deploy/critical-api -n lab04-ops --replicas=2
kubectl rollout status deploy/critical-api -n lab04-ops
kubectl get pdb -n lab04-ops   # Ora ALLOWED DISRUPTIONS = 1!
```

### 5.2 Scenario B: Recovery di un PV in Stato `Released` (`claimRef`)

```bash
cat <<'EOF' > /tmp/cka-lab04/storage/retain-pv.yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv-lab04-retain
spec:
  capacity:
    storage: 1Gi
  accessModes: ["ReadWriteOnce"]
  persistentVolumeReclaimPolicy: Retain
  storageClassName: lab04-manual
  hostPath:
    path: /tmp/cka-lab04-pvdata
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: pvc-lab04-old
  namespace: lab04-ops
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: lab04-manual
  resources:
    requests:
      storage: 512Mi
EOF

kubectl apply -f /tmp/cka-lab04/storage/retain-pv.yaml
kubectl get pv pv-lab04-retain   # STATUS: Bound

# Elimina il PVC -> il PV passa a "Released" e NON può più essere riutilizzato!
kubectl delete pvc pvc-lab04-old -n lab04-ops
kubectl get pv pv-lab04-retain   # STATUS: Released

# Recovery: rimuovi spec.claimRef con JSON Patch
kubectl patch pv pv-lab04-retain --type=json -p='[{"op":"remove","path":"/spec/claimRef"}]'
kubectl get pv pv-lab04-retain   # STATUS: Available!
```

---

## Checklist di Verifica Automatica (`/tmp/cka-lab04/verify.sh`)

Genera ed esegui questo script per verificare in automatico tutti i 5 esercizi del lab:

```bash
cat <<'EOF' > /tmp/cka-lab04/verify.sh
#!/usr/bin/env bash
set -euo pipefail

PASS=0; FAIL=0
check() {
  local desc="$1"; shift
  if "$@" >/dev/null 2>&1; then
    echo "[PASS] $desc"; PASS=$((PASS+1))
  else
    echo "[FAIL] $desc"; FAIL=$((FAIL+1))
  fi
}

check "Esercizio 1: Deployment prod-orders-api con 3 repliche ready" \
  bash -c '[ "$(kubectl get deploy prod-orders-api -n lab04-backend -o jsonpath="{.status.readyReplicas}")" = "3" ]'

check "Esercizio 1: Immagine aggiornata a nginx:1.27-alpine" \
  bash -c '[ "$(kubectl get deploy prod-orders-api -n lab04-backend -o jsonpath="{.spec.template.spec.containers[0].image}")" = "nginx:1.27-alpine" ]'

check "Esercizio 2: Job etl-batch-job con Native Sidecar completato (succeeded=1)" \
  bash -c '[ "$(kubectl get job etl-batch-job -n lab04-ops -o jsonpath="{.status.succeeded}")" = "1" ]'

check "Esercizio 3: Gateway, HTTPRoute e ReferenceGrant presenti" \
  bash -c 'kubectl get gateway edge-gateway -n lab04-frontend && kubectl get httproute orders-route -n lab04-frontend && kubectl get referencegrant allow-frontend-orders -n lab04-backend'

check "Esercizio 4: NetworkPolicy orders-zero-trust presente in lab04-backend" \
  kubectl get netpol orders-zero-trust -n lab04-backend

check "Esercizio 4: RBAC auditor-sa può leggere pods/log ma NON eliminare pods" \
  bash -c '[ "$(kubectl auth can-i get pods/log -n lab04-backend --as=system:serviceaccount:lab04-backend:auditor-sa)" = "yes" ] && [ "$(kubectl auth can-i delete pods -n lab04-backend --as=system:serviceaccount:lab04-backend:auditor-sa)" = "no" ]'

check "Esercizio 5a: PDB critical-api-pdb consente almeno 1 disruption" \
  bash -c '[ "$(kubectl get pdb critical-api-pdb -n lab04-ops -o jsonpath="{.status.disruptionsAllowed}")" -ge 1 ]'

check "Esercizio 5b: PV pv-lab04-retain recuperato in stato Available" \
  bash -c '[ "$(kubectl get pv pv-lab04-retain -o jsonpath="{.status.phase}")" = "Available" ]'

echo "-----------------------------------------"
echo "Risultato finale: PASS=$PASS | FAIL=$FAIL"
[ "$FAIL" -eq 0 ]
EOF

chmod +x /tmp/cka-lab04/verify.sh
/tmp/cka-lab04/verify.sh
```

---

## Pulizia del Lab

```bash
kubectl delete ns lab04-frontend lab04-backend lab04-ops
kubectl delete pv pv-lab04-retain
kubectl delete gatewayclass lab04-gw-class --ignore-not-found
rm -rf /tmp/cka-lab04
```
