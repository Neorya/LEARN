# Lab 02 — Workloads, Scheduling, HPA, Ingress, Gateway API & NetworkPolicy

> **Obiettivo**: Praticare i Domini 2 (15%) e 3 (20%) dell'esame CKA: Multi-Container Pods, Taints/Affinity, HPA, Gateway API e NetworkPolicy con test live di rete.

---

## Prerequisiti
- Un cluster Kubernetes locale (`kind`, `minikube` o `k3s`).
- Per testare **realmente** il blocco delle `NetworkPolicy`, il cluster deve usare un CNI che le supporta (es. Calico o Cilium; `kind` con Calico o `minikube start --cni=calico`).

---

## Esercizio 1 — Multi-Container Pod: InitContainer + Native Sidecar

1. Crea il namespace `lab02`:
   ```bash
   kubectl create ns lab02
   ```
2. Applica un Pod con un `initContainer` classico che genera un file di configurazione, un **Native Sidecar** (`restartPolicy: Always`) che legge i log e un container principale che scrive log:
   ```bash
   cat <<EOF | kubectl apply -n lab02 -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: multi-app
     labels:
       app: multi-app
   spec:
     volumes:
     - name: logs
       emptyDir: {}
     initContainers:
     - name: init-banner
       image: busybox:1.36
       command: ["sh", "-c", "echo '=== STARTUP OK ===' > /var/log/app.log"]
       volumeMounts:
       - name: logs
         mountPath: /var/log
     - name: log-shipper
       image: busybox:1.36
       restartPolicy: Always
       command: ["sh", "-c", "tail -n+1 -F /var/log/app.log"]
       volumeMounts:
       - name: logs
         mountPath: /var/log
     containers:
     - name: main
       image: busybox:1.36
       command: ["sh", "-c", "i=1; while true; do echo \"log line \$i\" >> /var/log/app.log; i=\$((i+1)); sleep 3; done"]
       volumeMounts:
       - name: logs
         mountPath: /var/log
   EOF
   ```
3. Verifica i log dal Native Sidecar:
   ```bash
   kubectl get pod multi-app -n lab02
   kubectl logs multi-app -c log-shipper -n lab02
   ```

---

## Esercizio 2 — Scheduling Avanzato: Taints, Tolerations & Node Affinity

1. Individua il nome di un tuo nodo (`NODE=$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')`):
   ```bash
   NODE=$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')
   kubectl label node "$NODE" workload=critical
   kubectl taint node "$NODE" dedicated=critical:NoSchedule
   ```
2. Prova a creare un Pod **senza** toleration e osserva che resta in stato `Pending`:
   ```bash
   kubectl run test-blocked --image=nginx:1.27-alpine -n lab02
   kubectl describe pod test-blocked -n lab02 | tail -n 10
   ```
3. Crea ora un Pod con **Toleration + Node Affinity** e verifica che vada in `Running`:
   ```bash
   cat <<EOF | kubectl apply -n lab02 -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: test-allowed
   spec:
     tolerations:
     - key: "dedicated"
       operator: "Equal"
       value: "critical"
       effect: "NoSchedule"
     affinity:
       nodeAffinity:
         requiredDuringSchedulingIgnoredDuringExecution:
           nodeSelectorTerms:
           - matchExpressions:
             - key: workload
               operator: In
               values: ["critical"]
     containers:
     - name: nginx
       image: nginx:1.27-alpine
   EOF

   kubectl get pods -n lab02 -o wide
   ```
4. **Rimuovi il taint** prima di proseguire (nota il trattino `-` finale!):
   ```bash
   kubectl taint node "$NODE" dedicated=critical:NoSchedule-
   kubectl label node "$NODE" workload-
   ```

---

## Esercizio 3 — `NetworkPolicy` End-to-End (Ingress + Egress + DNS)

1. Crea tre Pod (`frontend`, `backend`, `intruder`) ed esponi `backend` su porta `80`:
   ```bash
   kubectl run frontend --image=busybox:1.36 -l role=frontend -n lab02 -- sleep 3600
   kubectl run intruder --image=busybox:1.36 -l role=intruder -n lab02 -- sleep 3600
   kubectl run backend --image=nginx:1.27-alpine -l role=backend --port=80 -n lab02
   kubectl expose pod backend --name=backend-svc --port=80 --target-port=80 -n lab02
   ```
2. Verifica che inizialmente sia `frontend` che `intruder` raggiungano `backend-svc`:
   ```bash
   kubectl exec frontend -n lab02 -- wget -qO- --timeout=2 http://backend-svc | head -n 4
   kubectl exec intruder -n lab02 -- wget -qO- --timeout=2 http://backend-svc | head -n 4
   ```
3. Applica una `NetworkPolicy` che permetta l'accesso a `role=backend` **solo** da `role=frontend`:
   ```bash
   cat <<EOF | kubectl apply -n lab02 -f -
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: allow-only-frontend
   spec:
     podSelector:
       matchLabels:
         role: backend
     policyTypes:
     - Ingress
     ingress:
     - from:
       - podSelector:
           matchLabels:
             role: frontend
       ports:
       - protocol: TCP
         port: 80
   EOF
   ```
4. Ripeti i test (su un cluster con Calico/Cilium, `frontend` riesce mentre `intruder` va in timeout!):
   ```bash
   kubectl exec frontend -n lab02 -- wget -qO- --timeout=2 http://backend-svc | head -n 4
   kubectl exec intruder -n lab02 -- wget -qO- --timeout=2 http://backend-svc || echo "BLOCCATO COME PREVISTO!"
   ```

---

## Esercizio 4 — Gateway API (Installazione CRD e Manifest `Gateway` + `HTTPRoute`)

1. Installa le CRD ufficiali standard della Gateway API (v1.2):
   ```bash
   kubectl apply -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.2.0/standard-install.yaml
   kubectl get crd | grep gateway
   ```
2. Crea una `GatewayClass`, un `Gateway` e una `HTTPRoute` che instradi `/api` verso `backend-svc:80` e ispeziona lo schema con `kubectl explain`:
   ```bash
   cat <<EOF | kubectl apply -n lab02 -f -
   apiVersion: gateway.networking.k8s.io/v1
   kind: GatewayClass
   metadata:
     name: demo-gw-class
   spec:
     controllerName: example.com/gateway-controller
   ---
   apiVersion: gateway.networking.k8s.io/v1
   kind: Gateway
   metadata:
     name: demo-gw
   spec:
     gatewayClassName: demo-gw-class
     listeners:
     - name: http
       protocol: HTTP
       port: 80
       hostname: "demo.local"
   ---
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: demo-route
   spec:
     parentRefs:
     - name: demo-gw
     hostnames:
     - "demo.local"
     rules:
     - matches:
       - path:
           type: PathPrefix
           value: /api
       backendRefs:
       - name: backend-svc
         port: 80
   EOF

   kubectl get gatewayclass,gateway,httproute -n lab02
   kubectl explain httproute.spec.rules.backendRefs
   ```

---

## Pulizia del Lab
```bash
kubectl delete ns lab02
kubectl delete gatewayclass demo-gw-class
```
