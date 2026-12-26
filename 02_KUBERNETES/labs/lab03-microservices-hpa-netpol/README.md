# 🧪 Lab 03 (Tutorial Guidato): System Design Completo in Kubernetes — Microservizi, QoS `Guaranteed`, `HPA`, `PDB` e `NetworkPolicy` Zero-Trust

> **Moduli di riferimento**: [Modulo 05 (QoS, Scheduling & HPA)](../../docs/05_Scheduling_QoS_e_Autoscaling_HPA_KEDA.md), [Modulo 06 (Security, PSS & NetworkPolicy)](../../docs/06_Security_RBAC_NetworkPolicy_e_PSS.md) e [Modulo 07 (PDB & System Design in Produzione)](../../docs/07_System_Design_Patterns_e_Produzione_K8s.md).
> **Modalità**: *Learn by Doing* — Il laboratorio finale di sintesi architetturale su Kubernetes.

---

## 🎯 Brief Architetturale (Cosa devi progettare)

Devi progettare il manifesto di produzione per il servizio critico `payments-api` e il suo database `payments-redis` dentro un namespace blindato `fintech-prod`:

```mermaid
flowchart LR
    Frontend["🟢 Pod: checkout-gateway\n(label: role=gateway)"] == "TCP :8080\n✅ Permesso da NetPol" ==> SvcAPI["Service: payments-api\n(ClusterIP :8080)"]
    Hacker["🔴 Pod Non Autorizzato\n(label: role=intruder)"] -. "TCP :8080 / :6379\n❌ DROP by NetworkPolicy!" .-> SvcAPI & SvcDB
    
    SvcAPI ==> PodAPI["Deployment: payments-api\n- QoS: Guaranteed (requests == limits)\n- SecurityContext: Restricted (NonRoot + ReadOnly)\n- HPA (min 2, max 6) + PDB (minAvailable: 1)"]
    
    PodAPI == "TCP :6379\n✅ Permesso da NetPol" ==> SvcDB["Service: payments-redis\n(:6379)"]
```

---

## 🛠️ Passo 1: Crea il Namespace Blindato con Pod Security Standard `restricted`

Crea un file **`01-namespace.yaml`** che definisce il Namespace `fintech-prod` con le label del **Pod Security Admission Controller**:
* `pod-security.kubernetes.io/enforce: restricted`
* `pod-security.kubernetes.io/warn: restricted`

Applica il file con `kubectl apply -f 01-namespace.yaml`.
*(Da questo momento in poi, se provi a creare in `fintech-prod` un Pod che gira come `root` o senza `seccompProfile` e `drop: ["ALL"]`, l'API Server di Kubernetes lo rifiuterà!)*

---

## 🛠️ Passo 2: Progetta il Deployment Hardened (`02-payments-api.yaml`)

Crea il file **`02-payments-api.yaml`** nel namespace `fintech-prod` includendo:
1. **`Deployment` (`payments-api`)**:
   * `replicas: 2`
   * `automountServiceAccountToken: false`
   * `securityContext` del Pod: `runAsNonRoot: true`, `runAsUser: 10001`, `runAsGroup: 10001`, `seccompProfile.type: RuntimeDefault`.
   * Container `api` (`image: python:3.12-alpine`, `command: ["python3", "-m", "http.server", "8080"]`):
     * `securityContext`: `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`.
     * **Classe QoS `Guaranteed`**: imposta sia `requests` che `limits` esattamente a `cpu: "100m"` e `memory: "64Mi"`.
2. **`Service` (`payments-api`)**: `ClusterIP` sulla porta `8080`.
3. **`PodDisruptionBudget` (`payments-api-pdb`)**: `minAvailable: 1` per `app: payments-api`.
4. **`HorizontalPodAutoscaler` (`payments-api-hpa`)**: `minReplicas: 2`, `maxReplicas: 6`, target CPU `70%`.

<details>
<summary>💡 <b>Clicca qui per verificare <code>01-namespace.yaml</code> e <code>02-payments-api.yaml</code></b></summary>

```yaml
# 01-namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: fintech-prod
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/warn: restricted
---
# 02-payments-api.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payments-api
  namespace: fintech-prod
spec:
  replicas: 2
  selector:
    matchLabels:
      app: payments-api
  template:
    metadata:
      labels:
        app: payments-api
    spec:
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: python:3.12-alpine
          command: ["python3", "-m", "http.server", "8080"]
          ports:
            - containerPort: 8080
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          resources:
            requests:
              cpu: "100m"
              memory: "64Mi"
            limits:
              cpu: "100m"
              memory: "64Mi"
---
apiVersion: v1
kind: Service
metadata:
  name: payments-api
  namespace: fintech-prod
spec:
  selector:
    app: payments-api
  ports:
    - port: 8080
      targetPort: 8080
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: payments-api-pdb
  namespace: fintech-prod
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: payments-api
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: payments-api-hpa
  namespace: fintech-prod
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: payments-api
  minReplicas: 2
  maxReplicas: 6
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```
</details>

---

## 🛠️ Passo 3: Scrivi le `NetworkPolicy` Zero-Trust (`03-network-policies.yaml`)

Crea il file **`03-network-policies.yaml`** nel namespace `fintech-prod` con due policy:
1. **`default-deny-ingress`**: seleziona tutti i Pod del namespace (`podSelector: {}`) e blocca tutto il traffico `Ingress`.
2. **`allow-gateway-to-payments`**: seleziona i Pod `app: payments-api` e permette `Ingress` sulla porta TCP `8080` **esclusivamente** dai Pod che hanno l'etichetta `role: gateway`.

<details>
<summary>💡 <b>Verifica il tuo <code>03-network-policies.yaml</code></b></summary>

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: fintech-prod
spec:
  podSelector: {}
  policyTypes:
    - Ingress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-gateway-to-payments
  namespace: fintech-prod
spec:
  podSelector:
    matchLabels:
      app: payments-api
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              role: gateway
      ports:
        - protocol: TCP
          port: 8080
```
</details>

---

## 🛠️ Passo 4: Verifica Architetturale Completa

```bash
# 1. Applica tutti i manifesti
kubectl apply -f 01-namespace.yaml -f 02-payments-api.yaml -f 03-network-policies.yaml

# 2. Verifica che la QoS Class assegnata da Kubernetes ai Pod sia davvero "Guaranteed"!
kubectl describe pods -n fintech-prod -l app=payments-api | grep "QoS Class"

# 3. Verifica lo stato del PodDisruptionBudget e dell'HPA:
kubectl get pdb,hpa,netpol -n fintech-prod

# 4. Prova a creare un Pod NON conforme (che gira come root) in fintech-prod:
#    Vedrai che il Pod Security Admission Controller lo BLOCCA istantaneamente!
kubectl run hack-root --image=alpine:3.20 -n fintech-prod -- sleep 3600 || echo "✅ BLOCCATO dal Pod Security Standard Restricted!"
```

## 🧹 Pulizia
```bash
kubectl delete namespace fintech-prod
```
