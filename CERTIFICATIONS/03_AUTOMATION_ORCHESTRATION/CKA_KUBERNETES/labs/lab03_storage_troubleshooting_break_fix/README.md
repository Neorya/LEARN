# Lab 03 — Storage Dinamico, StatefulSet & Scenari Break-Fix di Troubleshooting

> **Obiettivo**: Praticare i Domini 4 (10%) e 5 (30%) dell'esame CKA: PV/PVC, StorageClass, StatefulSet e 4 scenari realistici di *Break-Fix Troubleshooting* (Pod, Probes, Service/Endpoints e Resource Limits).

---

## Esercizio 1 — Static PV/PVC Binding e `StatefulSet` con `volumeClaimTemplates`

1. Crea il namespace `lab03`:
   ```bash
   kubectl create ns lab03
   ```
2. Crea un `PersistentVolume` statico (`storageClassName: manual`, `2Gi`) e un `PersistentVolumeClaim` (`1Gi`) e verifica che il binding avvenga correttamente:
   ```bash
   cat <<EOF | kubectl apply -f -
   apiVersion: v1
   kind: PersistentVolume
   metadata:
     name: pv-lab03
   spec:
     capacity:
       storage: 2Gi
     accessModes: ["ReadWriteOnce"]
     persistentVolumeReclaimPolicy: Retain
     storageClassName: manual
     hostPath:
       path: /tmp/pv-lab03
   ---
   apiVersion: v1
   kind: PersistentVolumeClaim
   metadata:
     name: pvc-lab03
     namespace: lab03
   spec:
     accessModes: ["ReadWriteOnce"]
     storageClassName: manual
     resources:
       requests:
         storage: 1Gi
   EOF

   kubectl get pv,pvc -n lab03
   ```
3. Crea un Headless Service e uno `StatefulSet` a 2 repliche (usa la StorageClass di default del tuo cluster `kind`/`minikube`):
   ```bash
   cat <<EOF | kubectl apply -n lab03 -f -
   apiVersion: v1
   kind: Service
   metadata:
     name: web-hs
   spec:
     clusterIP: None
     selector:
       app: web-sts
     ports:
     - port: 80
   ---
   apiVersion: apps/v1
   kind: StatefulSet
   metadata:
     name: web-sts
   spec:
     serviceName: web-hs
     replicas: 2
     selector:
       matchLabels:
         app: web-sts
     template:
       metadata:
         labels:
           app: web-sts
       spec:
         containers:
         - name: nginx
           image: nginx:1.27-alpine
           ports:
           - containerPort: 80
           volumeMounts:
           - name: www
             mountPath: /usr/share/nginx/html
     volumeClaimTemplates:
     - metadata:
         name: www
       spec:
         accessModes: ["ReadWriteOnce"]
         resources:
           requests:
             storage: 256Mi
   EOF

   kubectl get sts,pods,pvc -n lab03
   # Testa la risoluzione DNS del singolo Pod web-sts-0:
   kubectl run dns-check --rm -it --image=busybox:1.36 -n lab03 -- nslookup web-sts-0.web-hs.lab03.svc.cluster.local
   ```

---

## Esercizio 2 — Break-Fix Scenario A: Pod `CreateContainerConfigError` & `OOMKilled`

1. **Inietta il guasto** applicando questo manifest rotto:
   ```bash
   cat <<EOF | kubectl apply -n lab03 -f -
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: broken-app
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: broken-app
     template:
       metadata:
         labels:
           app: broken-app
       spec:
         containers:
         - name: worker
           image: busybox:1.36
           command: ["sh", "-c", "echo Config=\$APP_MODE && dd if=/dev/zero of=/dev/shm/fill bs=1M count=40 && sleep 3600"]
           envFrom:
           - configMapRef:
               name: missing-cfg
           resources:
             limits:
               memory: "16Mi"
   EOF
   ```
2. **Diagnostica**:
   ```bash
   kubectl get pods -n lab03 -l app=broken-app
   kubectl describe pod -n lab03 -l app=broken-app
   ```
   - **Errore 1**: `CreateContainerConfigError` perché la ConfigMap `missing-cfg` non esiste.
   - **Ripara Errore 1**: `kubectl create cm missing-cfg --from-literal=APP_MODE=prod -n lab03`.
   - **Errore 2**: Ora il Pod si avvia ma crasha con **`OOMKilled` (Exit Code 137)** perché tenta di allocare 40MB con limite `16Mi`!
   - **Ripara Errore 2**:
     ```bash
     kubectl set resources deployment/broken-app -n lab03 --limits=memory=128Mi --requests=memory=64Mi
     kubectl rollout status deployment/broken-app -n lab03
     ```

---

## Esercizio 3 — Break-Fix Scenario B: Service Irraggiungibile (Label Mismatch + Readiness Probe Fallita)

1. **Inietta il guasto**:
   ```bash
   cat <<EOF | kubectl apply -n lab03 -f -
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: api-broken
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: api-v1
     template:
       metadata:
         labels:
           app: api-v1
       spec:
         containers:
         - name: nginx
           image: nginx:1.27-alpine
           ports:
           - containerPort: 80
           readinessProbe:
             httpGet:
               path: /non-existent-healthz
               port: 80
             initialDelaySeconds: 2
             periodSeconds: 3
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: api-broken-svc
   spec:
     selector:
       app: api-wrong-label
     ports:
     - port: 8080
       targetPort: 8080
   EOF
   ```
2. **Diagnostica sistematica**:
   ```bash
   kubectl get pods,svc,ep -n lab03
   # Noterai 3 problemi contemporanei:
   # 1. I Pod sono Running ma 0/1 Ready -> `kubectl describe pod` mostra Readiness probe failed (HTTP 404 su /non-existent-healthz)
   # 2. `api-broken-svc` ha selector `app: api-wrong-label` invece di `app: api-v1`
   # 3. `api-broken-svc` ha `targetPort: 8080` invece di `80`!
   ```
3. **Ripara tutti e 3 i problemi**:
   - Modifica il Deployment (`kubectl edit deploy api-broken -n lab03`): cambia `readinessProbe.httpGet.path` da `/non-existent-healthz` a `/`.
   - Modifica il Service (`kubectl edit svc api-broken-svc -n lab03`): imposta `selector.app: api-v1` e `targetPort: 80`.
4. **Verifica finale**:
   ```bash
   kubectl get ep api-broken-svc -n lab03
   kubectl run test-http --rm -it --image=busybox:1.36 -n lab03 -- wget -qO- --timeout=3 http://api-broken-svc:8080 | head -n 5
   ```

---

## Pulizia del Lab
```bash
kubectl delete ns lab03
kubectl delete pv pv-lab03
```
