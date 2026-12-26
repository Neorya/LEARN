# Mock Exam CKA Completo — 24 Task Pratici (18 Core + 6 Scenari Avanzati) con Soluzioni Dettagliate

- **Tempo consigliato**: 120 minuti (2 ore)
- **Passing Score target**: >= 70% (esame reale: 66%)
- **Regola**: Prima di ogni task, esegui mentalmente (o nel tuo lab) il cambio context indicato (`kubectl config use-context ...`). Prova a risolvere ogni task autonomamente prima di espandere la soluzione.

---

## Task 01 — RBAC + CertificateSigningRequest (CSR) `(Peso: 7%)`
**Context**: `kubectl config use-context k8s-c1`

Un nuovo sviluppatore di nome `elena` ha generato un CSR nel file `/root/elena.csr`.
1. Crea un oggetto `CertificateSigningRequest` chiamato `elena-csr` usando il file `/root/elena.csr` con `signerName: kubernetes.io/kube-apiserver-client` e usage `client auth`.
2. Approva il CSR e salva il certificato firmato decodificato in `/root/elena.crt`.
3. Nel namespace `dev-team`, crea un `Role` chiamato `dev-role` che permetta `get`, `list`, `watch`, `create`, `update` su `pods` e `deployments`.
4. Crea un `RoleBinding` chiamato `dev-role-binding` nel namespace `dev-team` per assegnare `dev-role` all'utente `elena`.
5. Verifica con `kubectl auth can-i` che `elena` possa creare `deployments` in `dev-team` ma non eliminarli.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl config use-context k8s-c1

# 1. Codifica base64 su singola riga e crea il CSR
CSR_B64=$(cat /root/elena.csr | base64 | tr -d '\n')

cat <<EOF | kubectl apply -f -
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: elena-csr
spec:
  request: ${CSR_B64}
  signerName: kubernetes.io/kube-apiserver-client
  usages:
  - client auth
EOF

# 2. Approva ed estrai il certificato
kubectl certificate approve elena-csr
kubectl get csr elena-csr -o jsonpath='{.status.certificate}' | base64 -d > /root/elena.crt

# 3. Crea Role (pods è in "", deployments è in "apps" — kubectl gestisce entrambi automaticamente!)
kubectl create role dev-role \
  --verb=get,list,watch,create,update \
  --resource=pods,deployments \
  -n dev-team

# 4. Crea RoleBinding
kubectl create rolebinding dev-role-binding \
  --role=dev-role \
  --user=elena \
  -n dev-team

# 5. Verifica
kubectl auth can-i create deployments -n dev-team --as=elena   # yes
kubectl auth can-i delete deployments -n dev-team --as=elena   # no
```
</details>

---

## Task 02 — Backup e Restore Completo di `etcd` `(Peso: 7%)`
**Context**: `kubectl config use-context k8s-c1`

1. Esegui uno snapshot di `etcd` attivo sul control plane (`https://127.0.0.1:2379`) e salvalo in `/opt/backup/etcd-snap.db`.
2. Successivamente, simula un ripristino dallo snapshot `/opt/backup/etcd-snap.db` nella nuova directory dati `/var/lib/etcd-restored` e riconfigura lo static pod `etcd` affinché utilizzi la nuova directory. Verifica che il cluster torni operativo.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl config use-context k8s-c1
# Ispeziona i percorsi certificati in /etc/kubernetes/manifests/etcd.yaml
grep -E "trusted-ca-file|cert-file|key-file" /etc/kubernetes/manifests/etcd.yaml

# 1. Backup
mkdir -p /opt/backup
ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /opt/backup/etcd-snap.db

etcdutl snapshot status /opt/backup/etcd-snap.db --write-out=table

# 2. Restore in nuova directory
sudo etcdutl snapshot restore /opt/backup/etcd-snap.db \
  --data-dir=/var/lib/etcd-restored

# 3. Aggiorna hostPath di etcd-data in /etc/kubernetes/manifests/etcd.yaml
# Cambia:
#   volumes:
#   - hostPath:
#       path: /var/lib/etcd-restored
#     name: etcd-data
sudo sed -i 's|path: /var/lib/etcd$|path: /var/lib/etcd-restored|' /etc/kubernetes/manifests/etcd.yaml

# 4. Attendi riavvio static pod e verifica
sleep 25
sudo crictl ps | grep etcd
kubectl get pods -A
```
</details>

---

## Task 03 — Upgrade di un Nodo Worker con `kubeadm` `(Peso: 7%)`
**Context**: `kubectl config use-context k8s-c2`

Il control plane di `k8s-c2` è già stato aggiornato alla versione `v1.32.0`, mentre il worker node `k8s-c2-worker1` è ancora alla `v1.31.2`.
1. Metti in drain `k8s-c2-worker1` in sicurezza.
2. Accedi via SSH a `k8s-c2-worker1` e aggiorna `kubeadm`, `kubelet` e `kubectl` alla versione `1.32.0-1.1` eseguendo `kubeadm upgrade node`.
3. Riavvia `kubelet` e riporta il nodo in stato `Ready` e schedulabile (`uncordon`).

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl config use-context k8s-c2

# 1. Drain del worker node
kubectl drain k8s-c2-worker1 --ignore-daemonsets --delete-emptydir-data

# 2. SSH sul worker node
ssh k8s-c2-worker1

# Aggiorna repo apt se necessario (da v1.31 a v1.32)
sudo sed -i 's/v1.31/v1.32/g' /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update

# Aggiorna kubeadm prima di tutto
sudo apt-mark unhold kubeadm
sudo apt-get install -y kubeadm=1.32.0-1.1
sudo apt-mark hold kubeadm

# Applica upgrade configurazione nodo
sudo kubeadm upgrade node

# Aggiorna kubelet e kubectl
sudo apt-mark unhold kubelet kubectl
sudo apt-get install -y kubelet=1.32.0-1.1 kubectl=1.32.0-1.1
sudo apt-mark hold kubelet kubectl

# Riavvia kubelet
sudo systemctl daemon-reload
sudo systemctl restart kubelet
exit

# 3. Torna al control plane: uncordon e verifica versione
kubectl uncordon k8s-c2-worker1
kubectl get nodes
```
</details>

---

## Task 04 — `NetworkPolicy` Ingress + Egress + DNS `(Peso: 7%)`
**Context**: `kubectl config use-context k8s-c1`

Nel namespace `payments`, esiste un Pod con label `app=checkout`. Crea una `NetworkPolicy` chiamata `checkout-policy` che:
1. Permetta traffico **Ingress** sulla porta `8080/TCP` **solo** dai Pod con label `role=frontend` situati nel namespace `web` (che ha label `kubernetes.io/metadata.name=web`).
2. Permetta traffico **Egress** **solo** verso i Pod con label `app=ledger-db` nello stesso namespace `payments` sulla porta `5432/TCP`, **oltre** alla risoluzione DNS verso `kube-system` (porta `53` UDP e TCP).
3. Blocca qualsiasi altro traffico in ingresso e in uscita per `app=checkout`.

<details>
<summary>Mostra Soluzione</summary>

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: checkout-policy
  namespace: payments
spec:
  podSelector:
    matchLabels:
      app: checkout
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: web
      podSelector:          # ATTENZIONE: stesso elemento di lista = AND logico!
        matchLabels:
          role: frontend
    ports:
    - protocol: TCP
      port: 8080
  egress:
  - to:
    - podSelector:
        matchLabels:
          app: ledger-db
    ports:
    - protocol: TCP
      port: 5432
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
```
Applica con `kubectl apply -f checkout-policy.yaml` e verifica con `kubectl describe netpol checkout-policy -n payments`.
</details>

---

## Task 05 — Gateway API: Migrazione da Ingress a `Gateway` + `HTTPRoute` `(Peso: 7%)`
**Context**: `kubectl config use-context k8s-c1`

Nel namespace `shop` esiste già una `GatewayClass` chiamata `nginx-gw` e un Secret TLS chiamato `shop-tls`. Esistono inoltre due Service: `web-v1` (porta 80) e `web-v2` (porta 80).
1. Crea un `Gateway` chiamato `shop-gateway` nel namespace `shop` che usi `gatewayClassName: nginx-gw`, in ascolto su HTTPS porta `443` per hostname `shop.k8s.local`, con TLS `Terminate` usando il Secret `shop-tls`.
2. Crea una `HTTPRoute` chiamata `shop-route` nel namespace `shop` collegata a `shop-gateway` per hostname `shop.k8s.local`, che instradi il path `PathPrefix: /` con traffic splitting **80%** verso `web-v1:80` e **20%** verso `web-v2:80`.

<details>
<summary>Mostra Soluzione</summary>

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: shop-gateway
  namespace: shop
spec:
  gatewayClassName: nginx-gw
  listeners:
  - name: https
    protocol: HTTPS
    port: 443
    hostname: "shop.k8s.local"
    tls:
      mode: Terminate
      certificateRefs:
      - kind: Secret
        name: shop-tls
    allowedRoutes:
      namespaces:
        from: Same
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: shop-route
  namespace: shop
spec:
  parentRefs:
  - name: shop-gateway
  hostnames:
  - "shop.k8s.local"
  rules:
  - matches:
    - path:
        type: PathPrefix
        value: /
    backendRefs:
    - name: web-v1
      port: 80
      weight: 80
    - name: web-v2
      port: 80
      weight: 20
```
Verifica: `kubectl describe gateway shop-gateway -n shop` e `kubectl describe httproute shop-route -n shop` (controlla `Accepted: True` e `ResolvedRefs: True`).
</details>

---

## Task 06 — Ingress con Path-Based Routing e TLS `(Peso: 5%)`
**Context**: `kubectl config use-context k8s-c1`

Nel namespace `portal`, crea una risorsa `Ingress` chiamata `portal-ingress` con `ingressClassName: nginx` per l'host `portal.example.com` con terminazione TLS usando il Secret `portal-tls`:
- `/users` (`Prefix`) → Service `users-svc` porta `8080`
- `/orders` (`Prefix`) → Service `orders-svc` porta `8081`

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl create ingress portal-ingress -n portal \
  --class=nginx \
  --rule="portal.example.com/users=users-svc:8080,tls=portal-tls" \
  --rule="portal.example.com/orders=orders-svc:8081,tls=portal-tls"

kubectl describe ingress portal-ingress -n portal
```
</details>

---

## Task 07 — `StorageClass` `WaitForFirstConsumer`, PVC ed Espansione Volume `(Peso: 6%)`
**Context**: `kubectl config use-context k8s-c2`

1. Crea una `StorageClass` chiamata `local-fast` con provisioner `rancher.io/local-path`, `volumeBindingMode: WaitForFirstConsumer`, `reclaimPolicy: Retain` e `allowVolumeExpansion: true`.
2. Imposta `local-fast` come StorageClass di **default** del cluster (rimuovendo il default da eventuali altre StorageClass).
3. Nel namespace `storage-lab`, crea un PVC chiamato `app-data` di dimensione `1Gi` (`ReadWriteOnce`) che usi `local-fast`, e un Pod `writer-pod` (`nginx:1.27-alpine`) che lo monti in `/data`.
4. Una volta `Bound`, espandi `app-data` a `2Gi`.

<details>
<summary>Mostra Soluzione</summary>

```bash
# 1 & 2. Crea StorageClass e rimuovi vecchio default
kubectl get sc
# Supponendo che 'standard' fosse default:
kubectl patch sc standard -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'

cat <<EOF | kubectl apply -f -
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: local-fast
  annotations:
    storageclass.kubernetes.io/is-default-class: "true"
provisioner: rancher.io/local-path
volumeBindingMode: WaitForFirstConsumer
reclaimPolicy: Retain
allowVolumeExpansion: true
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-data
  namespace: storage-lab
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: local-fast
  resources:
    requests:
      storage: 1Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: writer-pod
  namespace: storage-lab
spec:
  containers:
  - name: nginx
    image: nginx:1.27-alpine
    volumeMounts:
    - name: vol
      mountPath: /data
  volumes:
  - name: vol
    persistentVolumeClaim:
      claimName: app-data
EOF

# 4. Attendi Bound ed espandi a 2Gi
kubectl get pvc app-data -n storage-lab
kubectl patch pvc app-data -n storage-lab -p '{"spec":{"resources":{"requests":{"storage":"2Gi"}}}}'
```
</details>

---

## Task 08 — Multi-Container Pod: Sidecar Logging con `emptyDir` `(Peso: 5%)`
**Context**: `kubectl config use-context k8s-c1`

Nel namespace `default` esiste già un Pod chiamato `legacy-app` (definito in `/root/legacy-app.yaml`) che scrive log nel file `/var/log/legacy.log`.
Modifica il Pod aggiungendo un volume `emptyDir` montato su `/var/log` in entrambi i container e un sidecar container chiamato `sidecar` con immagine `busybox:1.36` che esegua `sh -c "tail -n+1 -F /var/log/legacy.log"`. Verifica con `kubectl logs legacy-app -c sidecar`.

<details>
<summary>Mostra Soluzione</summary>

```bash
# Esporta il manifest esistente o modifica /root/legacy-app.yaml
kubectl get pod legacy-app -o yaml > /tmp/legacy-app.yaml
```
Modifica `/tmp/legacy-app.yaml` aggiungendo il volume e il container `sidecar`:
```yaml
spec:
  volumes:
  - name: log-vol
    emptyDir: {}
  containers:
  - name: legacy-app
    image: busybox:1.36
    # ... comando esistente che scrive in /var/log/legacy.log ...
    volumeMounts:
    - name: log-vol
      mountPath: /var/log
  - name: sidecar
    image: busybox:1.36
    command: ["sh", "-c", "tail -n+1 -F /var/log/legacy.log"]
    volumeMounts:
    - name: log-vol
      mountPath: /var/log
```
```bash
kubectl replace --force -f /tmp/legacy-app.yaml
kubectl logs legacy-app -c sidecar
```
</details>

---

## Task 09 — InitContainer per Pre-Popolamento Dati `(Peso: 4%)`
**Context**: `kubectl config use-context k8s-c1`

Crea un Pod `web-init` nel namespace `default` con un `emptyDir` condiviso su `/work-dir` (nell'InitContainer) e `/usr/share/nginx/html` (nel container principale `nginx:1.27-alpine`). L'InitContainer `init-html` (`busybox:1.36`) deve creare il file `/work-dir/index.html` contenente `CKA Ready`.

<details>
<summary>Mostra Soluzione</summary>

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web-init
spec:
  volumes:
  - name: workdir
    emptyDir: {}
  initContainers:
  - name: init-html
    image: busybox:1.36
    command: ["sh", "-c", "echo 'CKA Ready' > /work-dir/index.html"]
    volumeMounts:
    - name: workdir
      mountPath: /work-dir
  containers:
  - name: nginx
    image: nginx:1.27-alpine
    volumeMounts:
    - name: workdir
      mountPath: /usr/share/nginx/html
```
Verifica: `kubectl exec web-init -- curl -s localhost` → `CKA Ready`.
</details>

---

## Task 10 — Scheduling: Taint, Toleration & Node Affinity `(Peso: 5%)`
**Context**: `kubectl config use-context k8s-c1`

1. Applica al nodo `worker02` il taint `gpu=true:NoSchedule` e la label `accelerator=nvidia`.
2. Crea un Deployment `ml-worker` (`replicas: 2`, immagine `nginx:1.27-alpine`) che **possa** tollerare il taint `gpu=true:NoSchedule` e **debba** essere schedulato esclusivamente sui nodi con label `accelerator=nvidia`.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl taint nodes worker02 gpu=true:NoSchedule
kubectl label nodes worker02 accelerator=nvidia

cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ml-worker
spec:
  replicas: 2
  selector:
    matchLabels:
      app: ml-worker
  template:
    metadata:
      labels:
        app: ml-worker
    spec:
      tolerations:
      - key: "gpu"
        operator: "Equal"
        value: "true"
        effect: "NoSchedule"
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: accelerator
                operator: In
                values: ["nvidia"]
      containers:
      - name: nginx
        image: nginx:1.27-alpine
EOF

kubectl get pods -l app=ml-worker -o wide
```
</details>

---

## Task 11 — HorizontalPodAutoscaler (`autoscaling/v2`) + Resource Requests `(Peso: 5%)`
**Context**: `kubectl config use-context k8s-c1`

Nel namespace `autoscale`, esiste un Deployment chiamato `api-server` privo di richieste risorse.
1. Imposta su `api-server` `resources.requests.cpu: 100m`, `resources.requests.memory: 128Mi` e `resources.limits.cpu: 300m`, `resources.limits.memory: 256Mi`.
2. Crea un `HorizontalPodAutoscaler` (`autoscaling/v2`) chiamato `api-server-hpa` nel namespace `autoscale` che scali `api-server` da minimo `2` a massimo `6` repliche con target CPU `averageUtilization: 50` e `scaleDown.stabilizationWindowSeconds: 60`.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl set resources deployment/api-server -n autoscale \
  --requests=cpu=100m,memory=128Mi \
  --limits=cpu=300m,memory=256Mi

cat <<EOF | kubectl apply -f -
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-server-hpa
  namespace: autoscale
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api-server
  minReplicas: 2
  maxReplicas: 6
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 60
EOF

kubectl get hpa -n autoscale
```
</details>

---

## Task 12 — StatefulSet con `volumeClaimTemplates` e Headless Service `(Peso: 5%)`
**Context**: `kubectl config use-context k8s-c2`

Nel namespace `stateful-ns`, crea un Headless Service chiamato `cache-hs` (porta `6379`) e uno `StatefulSet` chiamato `redis-sts` con `2` repliche (`image: redis:7-alpine`), `serviceName: cache-hs`, che monti in `/data` un volume `redis-data` creato tramite `volumeClaimTemplates` (`ReadWriteOnce`, `500Mi`).

<details>
<summary>Mostra Soluzione</summary>

```yaml
apiVersion: v1
kind: Service
metadata:
  name: cache-hs
  namespace: stateful-ns
spec:
  clusterIP: None
  selector:
    app: redis-sts
  ports:
  - port: 6379
    name: redis
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: redis-sts
  namespace: stateful-ns
spec:
  serviceName: cache-hs
  replicas: 2
  selector:
    matchLabels:
      app: redis-sts
  template:
    metadata:
      labels:
        app: redis-sts
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        ports:
        - containerPort: 6379
        volumeMounts:
        - name: redis-data
          mountPath: /data
  volumeClaimTemplates:
  - metadata:
      name: redis-data
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 500Mi
```
Verifica: `kubectl get sts,pods,pvc -n stateful-ns` (devono esistere `redis-sts-0` e `redis-sts-1` con i rispettivi PVC).
</details>

---

## Task 13 — Troubleshooting: Worker Node in Stato `NotReady` `(Peso: 8%)`
**Context**: `kubectl config use-context k8s-c3`

Il worker node `k8s-c3-worker2` risulta in stato `NotReady`. Diagnostica il problema e riporta il nodo in stato `Ready`.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl config use-context k8s-c3
kubectl get nodes
kubectl describe node k8s-c3-worker2

ssh k8s-c3-worker2
sudo systemctl status kubelet
sudo systemctl status containerd
sudo journalctl -u kubelet -xe --no-pager | tail -n 50

# Cause tipiche da controllare e riparare:
# 1) kubelet fermo/disabilitato -> sudo systemctl enable --now kubelet
# 2) /etc/kubernetes/kubelet.conf punta a porta errata (es. 6444 invece di 6443) -> correggi porta
# 3) /var/lib/kubelet/config.yaml ha clientCAFile o cgroupDriver errato -> correggi
# 4) containerd fermo -> sudo systemctl enable --now containerd
# 5) swap attiva -> sudo swapoff -a

sudo systemctl daemon-reload
sudo systemctl restart kubelet
sudo systemctl status kubelet
exit

kubectl get nodes   # Verifica k8s-c3-worker2 = Ready
```
</details>

---

## Task 14 — Troubleshooting: Control Plane `kube-apiserver` Rotto `(Peso: 8%)`
**Context**: `kubectl config use-context k8s-c3`

Sul cluster `k8s-c3`, i comandi `kubectl` falliscono con `The connection to the server 10.0.0.30:6443 was refused`. Accedi al nodo `k8s-c3-master`, individua l'errore nello static pod `kube-apiserver` e ripristina la funzionalità del cluster.

<details>
<summary>Mostra Soluzione</summary>

```bash
ssh k8s-c3-master
sudo crictl ps -a | grep kube-apiserver
# Prendi l'ID del container Exited più recente e leggi i log:
sudo crictl logs <EXITED_APISERVER_CONTAINER_ID>

# Esempi classici d'errore visibili nei log:
# - "unknown flag: --authorizaton-mode" (typo)
# - "connection refused 127.0.0.1:2380" (--etcd-servers deve puntare a :2379!)
# - "open /etc/kubernetes/pki/apiserver-etcd-client.crt: no such file" (path errato)

sudo vim /etc/kubernetes/manifests/kube-apiserver.yaml
# Salva la correzione e attendi 15-20s che kubelet riavvii il pod
sleep 20
sudo crictl ps | grep kube-apiserver
exit

kubectl get nodes
kubectl get pods -n kube-system
```
</details>

---

## Task 15 — Troubleshooting: Service senza Endpoints / Port Mismatch `(Peso: 5%)`
**Context**: `kubectl config use-context k8s-c1`

Nel namespace `broken-net`, il Service `frontend-svc` (porta `80`) non riesce a instradare il traffico verso il Deployment `frontend` (che ascolta sulla porta `8080`). Diagnostica e risolvi il problema, verificando con `curl` da un pod temporaneo.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl get deploy,pods,svc,ep -n broken-net --show-labels
# 1. Controlla se `ep` è <none>: confronta selector del Service con label dei Pod
kubectl describe svc frontend-svc -n broken-net
kubectl get pods -n broken-net --show-labels

# 2. Modifica il Service per allineare `spec.selector` alle label del Deployment
#    e imposta `targetPort: 8080`
kubectl edit svc frontend-svc -n broken-net

# 3. Verifica che Endpoints ora mostri gli IP dei Pod con porta :8080
kubectl get ep frontend-svc -n broken-net

# 4. Test end-to-end
kubectl run tmp-test --rm -it --image=busybox:1.36 -n broken-net -- wget -qO- --timeout=3 http://frontend-svc:80
```
</details>

---

## Task 16 — Troubleshooting: Pod `OOMKilled` / `CrashLoopBackOff` `(Peso: 5%)`
**Context**: `kubectl config use-context k8s-c1`

Nel namespace `prod-apps`, il Deployment `report-gen` è in stato `CrashLoopBackOff`. Verifica la causa, risolvi il problema affinché i Pod rimangano stabili in stato `Running` (senza errori) e registra il motivo originale in `/opt/report-gen-cause.txt`.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl get pods -n prod-apps
kubectl describe pod -l app=report-gen -n prod-apps
# Controlla Last State: Terminated -> Reason: OOMKilled, Exit Code: 137
# Controlla anche eventuali LimitRange nel namespace:
kubectl get limitrange -n prod-apps -o yaml

echo "OOMKilled" > /opt/report-gen-cause.txt

# Aumenta il memory limit (es. da 32Mi a 256Mi)
kubectl set resources deployment/report-gen -n prod-apps --limits=memory=256Mi --requests=memory=128Mi
kubectl rollout status deployment/report-gen -n prod-apps
```
</details>

---

## Task 17 — Identificazione Pod con Maggior Consumo CPU (`kubectl top`) `(Peso: 3%)`
**Context**: `kubectl config use-context k8s-c1`

Trova il Pod nel namespace `analytics` con label `tier=compute` che consuma più **CPU** in questo momento e scrivi il suo nome nel file `/opt/top-cpu-pod.txt`.

<details>
<summary>Mostra Soluzione</summary>

```bash
kubectl top pods -n analytics -l tier=compute --sort-by=cpu --no-headers
kubectl top pods -n analytics -l tier=compute --sort-by=cpu --no-headers | head -n 1 | awk '{print $1}' > /opt/top-cpu-pod.txt
cat /opt/top-cpu-pod.txt
```
</details>

---

## Task 18 — Query Avanzate con `jsonpath` e Sorting `(Peso: 3%)`
**Context**: `kubectl config use-context k8s-c1`

1. Estrai tutti i `PersistentVolume` ordinati per capacità (`.spec.capacity.storage`) e salva l'output di `kubectl get pv` in `/opt/pv-sorted.txt`.
2. Estrai i nomi e gli `InternalIP` di tutti i nodi del cluster (uno per riga, separati da uno spazio) nel file `/opt/nodes-ips.txt`.

<details>
<summary>Mostra Soluzione</summary>

```bash
# 1. Sorting PV per capacità
kubectl get pv --sort-by=.spec.capacity.storage > /opt/pv-sorted.txt

# 2. Nomi e InternalIP dei nodi via jsonpath
kubectl get nodes -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.addresses[?(@.type=="InternalIP")].address}{"\n"}{end}' > /opt/nodes-ips.txt

cat /opt/nodes-ips.txt
```
</details>

---

## Sezione Avanzata — 6 Scenari d'Esame ad Alta Difficoltà (PBQ & Troubleshooting)

> I 6 task seguenti simulano gli scenari più insidiosi e multi-step del curriculum CKA 2025/2026 (PDB/Drain, Gateway API cross-namespace con `ReferenceGrant` e `URLRewrite`, PKI/Control Plane, Kustomize + Native Sidecar, Storage Finalizer/Multi-Attach/PV `Released`, CoreDNS + NetworkPolicy). Ogni soluzione include la sezione **Errori Comuni & Distrattori da Evitare**.

---

## Task 19 — Troubleshooting Avanzato: `kubectl drain` Bloccato da `PodDisruptionBudget` e `emptyDir` `(Peso: 6%)`
**Context**: `kubectl config use-context k8s-c2`

Devi mettere in manutenzione il worker node `k8s-c2-worker1` eseguendo un `kubectl drain` sicuro, ma il comando fallisce ripetutamente. Nel cluster sono presenti:
- un `DaemonSet` di monitoring (`node-exporter`);
- un Deployment `billing-api` nel namespace `finance` (attualmente a `replicas: 1`) protetto da un `PodDisruptionBudget` (`billing-pdb` con `minAvailable: 1`);
- un Pod che monta un volume `emptyDir`.

1. Diagnostica tutti i motivi che impediscono il `drain` di `k8s-c2-worker1`.
2. Risolvi il blocco del PDB **senza eliminare il PDB** e **senza usare `--disable-eviction`** (mantieni l'alta disponibilità di `billing-api` portandolo temporaneamente a 2 repliche).
3. Completa il `drain` di `k8s-c2-worker1` verificando che il nodo risulti `Ready,SchedulingDisabled` e che nessun Pod non-DaemonSet rimanga su `k8s-c2-worker1`.

<details>
<summary>Mostra Soluzione e Analisi Distrattori</summary>

```bash
kubectl config use-context k8s-c2

# 1. Prova il drain standard per leggere i messaggi di errore esatti
kubectl drain k8s-c2-worker1 --ignore-daemonsets --delete-emptydir-data
# Output atteso:
# error when evicting pods/"billing-api-xxxx" -n "finance":
#   Cannot evict pod as it would violate the pod's disruption budget.

# 2. Ispeziona i PDB in tutti i namespace (controlla ALLOWED DISRUPTIONS = 0)
kubectl get pdb -A
kubectl describe pdb billing-pdb -n finance

# 3. Scala billing-api a 2 repliche (assicurandoti che il nuovo Pod venga schedulato su un altro nodo)
kubectl cordon k8s-c2-worker1
kubectl scale deploy/billing-api -n finance --replicas=2
kubectl rollout status deploy/billing-api -n finance
kubectl get pdb billing-pdb -n finance   # Ora ALLOWED DISRUPTIONS = 1!

# 4. Esegui nuovamente il drain
kubectl drain k8s-c2-worker1 --ignore-daemonsets --delete-emptydir-data

# 5. Verifica finale
kubectl get nodes k8s-c2-worker1
kubectl get pods -A --field-selector spec.nodeName=k8s-c2-worker1
```

**Errori Comuni & Distrattori da Evitare**:
- **Distrattore 1 (`--disable-eviction` o `--force`)**: `--disable-eviction` cancella direttamente i Pod bypassando tutti i PDB (causando downtime a `billing-api` e violando il requisito del task!). `--force` invece serve solo per eliminare Pod standalone non gestiti da alcun controller.
- **Distrattore 2 (Non fare `cordon` prima di scalare)**: se non fai prima `kubectl cordon k8s-c2-worker1`, lo scheduler potrebbe posizionare la 2ª replica sullo stesso nodo che stai cercando di svuotare.
- **Distrattore 3 (Dimenticare `--delete-emptydir-data`)**: il `drain` si blocca comunque sui Pod con volumi `emptyDir` locali se non specifichi esplicitamente questo flag.
</details>

---

## Task 20 — Gateway API Cross-Namespace: `ReferenceGrant`, Header Canary & `URLRewrite` `(Peso: 7%)`
**Context**: `kubectl config use-context k8s-c1`

Nel cluster esiste già un `Gateway` chiamato `corp-gw` nel namespace `gateway-infra` (in ascolto HTTP porta `80` per hostname `api.corp.local`, con `allowedRoutes.namespaces.from: All`).
Esistono inoltre:
- `orders-v1` (porta `8080`) nel namespace `frontend`;
- `orders-v2` (porta `8080`) nel namespace `backend`.

1. Crea una `HTTPRoute` chiamata `orders-canary-route` nel namespace `frontend` collegata a `corp-gw` (namespace `gateway-infra`) per hostname `api.corp.local`:
   - Le richieste verso `PathPrefix: /api/orders` con header esatto `X-Release: canary` devono essere riscritte da `/api/orders` a `/` (`URLRewrite` → `ReplacePrefixMatch`) e inviate a `orders-v2:8080` nel namespace **`backend`**.
   - Tutte le altre richieste verso `PathPrefix: /api/orders` devono essere inviate a `orders-v1:8080` nel namespace `frontend`.
2. Crea la risorsa necessaria nel namespace `backend` affinché la `HTTPRoute` in `frontend` sia autorizzata a referenziare `orders-v2`.
3. Verifica con `kubectl describe httproute` che `Accepted` e `ResolvedRefs` siano entrambi `True`.

<details>
<summary>Mostra Soluzione e Analisi Distrattori</summary>

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: orders-canary-route
  namespace: frontend
spec:
  parentRefs:
  - name: corp-gw
    namespace: gateway-infra       # Obbligatorio perché il Gateway è in un altro namespace!
  hostnames:
  - "api.corp.local"
  rules:
  - matches:
    - path:
        type: PathPrefix
        value: /api/orders
      headers:
      - type: Exact
        name: X-Release
        value: canary
    filters:
    - type: URLRewrite
      urlRewrite:
        path:
          type: ReplacePrefixMatch
          replacePrefixMatch: /
    backendRefs:
    - name: orders-v2
      namespace: backend
      port: 8080
  - matches:
    - path:
        type: PathPrefix
        value: /api/orders
    backendRefs:
    - name: orders-v1
      port: 8080
---
apiVersion: gateway.networking.k8s.io/v1beta1
kind: ReferenceGrant
metadata:
  name: allow-frontend-to-orders-v2
  namespace: backend               # DEVE risiedere nel namespace del TARGET (backend)!
spec:
  from:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    namespace: frontend
  to:
  - group: ""                      # Core API group per Service è stringa vuota ""
    kind: Service
    name: orders-v2
```

```bash
kubectl apply -f orders-gateway-crossns.yaml
kubectl describe httproute orders-canary-route -n frontend
```

**Errori Comuni & Distrattori da Evitare**:
- **Distrattore 1 (Creare `ReferenceGrant` nel namespace `frontend` invece di `backend`)**: Il `ReferenceGrant` appartiene sempre al namespace **destinazione** (quello che concede fiducia). Se lo metti in `frontend`, `ResolvedRefs` resta `False` (`RefNotPermitted`).
- **Distrattore 2 (Omettere `namespace: gateway-infra` in `parentRefs`)**: Senza `namespace`, Kubernetes cerca `corp-gw` in `frontend` e la route non si attacca mai (`Accepted: False`).
- **Distrattore 3 (Usare `ReplaceFullPath` invece di `ReplacePrefixMatch`)**: `ReplaceFullPath` sostituisce l'intero URL (distruggendo sottopercorsi come `/api/orders/123`), mentre `ReplacePrefixMatch` riscrive solo il prefisso `/api/orders` → `/123`.
</details>

---

## Task 21 — Troubleshooting Control Plane & PKI: Certificati, `kube-controller-manager` & `kubeconfig` `(Peso: 8%)`
**Context**: `kubectl config use-context k8s-c3`

Sul cluster `k8s-c3` si verificano due anomalie simultanee:
1. I nuovi Deployment creati non generano alcun `ReplicaSet` e i `ServiceAccount` di default non vengono creati nei nuovi namespace.
2. Il file `/root/ops.kubeconfig` (usato da un team operativo) restituisce `x509: certificate signed by unknown authority` o `connection refused`.

Diagnostica e risolvi entrambi i problemi sul control plane `k8s-c3-master`:
- Ripristina `kube-controller-manager` verificando il manifest `/etc/kubernetes/manifests/kube-controller-manager.yaml` e i relativi certificati/kubeconfig.
- Verifica lo stato di scadenza dei certificati del cluster con `kubeadm certs check-expiration` e correggi il campo `server` / `certificate-authority` in `/root/ops.kubeconfig` affinché `kubectl --kubeconfig=/root/ops.kubeconfig get nodes` funzioni correttamente.

<details>
<summary>Mostra Soluzione e Analisi Distrattori</summary>

```bash
kubectl config use-context k8s-c3

# 1. Controlla lo stato dei pod di sistema
kubectl -n kube-system get pods
# Se kube-controller-manager è CrashLoopBackOff o assente:
ssh k8s-c3-master

# 2. Ispeziona container exited e log via crictl
sudo crictl ps -a | grep kube-controller-manager
sudo crictl logs <EXITED_CONTAINER_ID>
# Cause classiche nei log:
# - "stat /etc/kubernetes/controller-manager.conf: no such file" (volumeMount mancante o path typo)
# - "unable to load client CA file" o "--cluster-signing-cert-file=/etc/kubernetes/pki/ca.crt" errato
# - "--kubeconfig=/etc/kubernetes/controller-manager.conf" con typo

# 3. Controlla manifest e certificati
sudo grep -E "kubeconfig|cluster-signing|service-account-private-key|root-ca-file" /etc/kubernetes/manifests/kube-controller-manager.yaml
sudo kubeadm certs check-expiration
# Se un certificato è scaduto:
# sudo kubeadm certs renew all

# 4. Correggi il manifest /etc/kubernetes/manifests/kube-controller-manager.yaml
sudo vim /etc/kubernetes/manifests/kube-controller-manager.yaml
# Verifica che il pod torni Running
sleep 15
sudo crictl ps | grep kube-controller-manager
exit

# 5. Ripara /root/ops.kubeconfig confrontando server e CA con /etc/kubernetes/admin.conf (o ~/.kube/config)
grep -E "server:|certificate-authority" /root/ops.kubeconfig
grep -E "server:|certificate-authority" ~/.kube/config
# Aggiorna porta (:6443) e certificate-authority-data / percorso CA corretti, poi testa:
kubectl --kubeconfig=/root/ops.kubeconfig get nodes
```

**Errori Comuni & Distrattori da Evitare**:
- **Distrattore 1 (Confondere `kube-scheduler` con `kube-controller-manager`)**: Se un Deployment non crea il `ReplicaSet` è sempre colpa di **`kube-controller-manager`**; se il Pod viene creato ma resta `Pending` senza nodo è colpa di **`kube-scheduler`**.
- **Distrattore 2 (Lasciare file `.bak` in `/etc/kubernetes/manifests/`)**: Se copi `kube-controller-manager.yaml` in `kube-controller-manager.yaml.bak` nella stessa directory, `kubelet` avvia due controller-manager in conflitto!
- **Distrattore 3 (Dimenticare di fare `exit` dalla sessione SSH)** prima di testare `/root/ops.kubeconfig` sulla workstation.
</details>

---

## Task 22 — Kustomize Overlay di Produzione + `Job` con Native Sidecar `(Peso: 6%)`
**Context**: `kubectl config use-context k8s-c1`

1. In `/opt/kustomize-app/base/` esistono `deployment.yaml` (nome `web-app`, `replicas: 1`, immagine `nginx:1.25`) e `kustomization.yaml`. Crea un overlay in `/opt/kustomize-app/overlays/prod/kustomization.yaml` che distribuisca nel namespace `prod-kustomize` con `namePrefix: prod-`, `replicas: 3` per `web-app`, override immagine a `nginx:1.27-alpine` e applicalo con `kubectl apply -k`.
2. Nel namespace `prod-kustomize`, crea un `Job` chiamato `audit-job` con un **Native Sidecar** chiamato `collector` (`busybox:1.36`, `tail -n+1 -F /logs/audit.log`) e un container principale `runner` (`busybox:1.36`) che scriva `AUDIT_OK` in `/logs/audit.log`, attenda 3 secondi ed esca con codice `0`. Verifica che il `Job` raggiunga lo stato `Complete` (`1/1`).

<details>
<summary>Mostra Soluzione e Analisi Distrattori</summary>

```bash
kubectl config use-context k8s-c1
kubectl create ns prod-kustomize --dry-run=client -o yaml | kubectl apply -f -

# 1. Crea l'overlay Kustomize
mkdir -p /opt/kustomize-app/overlays/prod
cat <<'EOF' > /opt/kustomize-app/overlays/prod/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: prod-kustomize
namePrefix: prod-
resources:
- ../../base
images:
- name: nginx
  newTag: "1.27-alpine"
replicas:
- name: web-app
  count: 3
EOF

kubectl kustomize /opt/kustomize-app/overlays/prod
kubectl apply -k /opt/kustomize-app/overlays/prod
kubectl get deploy -n prod-kustomize

# 2. Crea il Job con Native Sidecar
cat <<'EOF' | kubectl apply -f -
apiVersion: batch/v1
kind: Job
metadata:
  name: audit-job
  namespace: prod-kustomize
spec:
  template:
    spec:
      restartPolicy: Never
      volumes:
      - name: log-dir
        emptyDir: {}
      initContainers:
      - name: collector
        image: busybox:1.36
        restartPolicy: Always
        command: ["sh", "-c", "touch /logs/audit.log && tail -n+1 -F /logs/audit.log"]
        volumeMounts:
        - name: log-dir
          mountPath: /logs
      containers:
      - name: runner
        image: busybox:1.36
        command: ["sh", "-c", "echo AUDIT_OK >> /logs/audit.log && sleep 3"]
        volumeMounts:
        - name: log-dir
          mountPath: /logs
EOF

kubectl wait --for=condition=complete --timeout=60s job/audit-job -n prod-kustomize
kubectl get job audit-job -n prod-kustomize
```

**Errori Comuni & Distrattori da Evitare**:
- **Distrattore 1 (Mettere `collector` in `spec.containers` invece di `spec.initContainers` con `restartPolicy: Always`)**: Un sidecar classico in `spec.containers` non termina mai quando `runner` finisce, lasciando il `Job` bloccato in `0/1` `Running` all'infinito!
- **Distrattore 2 (Usare `kubectl apply -f` invece di `kubectl apply -k`)**: `-f` tenta di applicare `kustomization.yaml` come risorsa Kubernetes e fallisce; per Kustomize serve sempre `-k`.
- **Distrattore 3 (Usare `prod-web-app` dentro `replicas[].name` nell'overlay)**: In Kustomize, il campo `replicas[].name` deve fare riferimento al **nome base** (`web-app`), prima che venga applicato `namePrefix: prod-`.
</details>

---

## Task 23 — Troubleshooting Storage: PVC `Terminating`, `Multi-Attach` & Recovery PV `Released` `(Peso: 7%)`
**Context**: `kubectl config use-context k8s-c2`

Nel namespace `storage-fix` si presentano tre problemi di storage:
1. Il PVC `old-logs-pvc` è bloccato in stato `Terminating` da 10 minuti. Identifica cosa lo sta bloccando e completane l'eliminazione pulita.
2. Il Deployment `cms-app` (che monta un PVC `ReadWriteOnce` chiamato `cms-pvc`) è bloccato durante un aggiornamento immagine con il nuovo Pod in `ContainerCreating` (`Multi-Attach error for volume`). Risolvi il blocco modificando la strategia di rollout del Deployment in modo che l'aggiornamento si completi senza errori.
3. Il PV `pv-archive` (`reclaimPolicy: Retain`) è rimasto in stato `Released` dopo la cancellazione del suo vecchio PVC. Rendilo nuovamente `Available` conservando i dati, così che un nuovo PVC possa legarsi ad esso.

<details>
<summary>Mostra Soluzione e Analisi Distrattori</summary>

```bash
kubectl config use-context k8s-c2

# 1. PVC bloccato in Terminating (finalizer kubernetes.io/pvc-protection)
# Trova il Pod che sta ancora montando old-logs-pvc:
kubectl get pods -n storage-fix -o json | grep -B 5 -A 5 "old-logs-pvc"
# Oppure con jsonpath:
kubectl get pods -n storage-fix -o jsonpath='{range .items[*]}{.metadata.name}{": "}{.spec.volumes[*].persistentVolumeClaim.claimName}{"\n"}{end}'
# Elimina il Pod consumer -> il PVC scomparirà automaticamente in pochi secondi!
kubectl delete pod <POD_USING_PVC> -n storage-fix
kubectl get pvc old-logs-pvc -n storage-fix

# 2. Deployment con PVC RWO bloccato in Multi-Attach durante RollingUpdate
# Cambia spec.strategy.type da RollingUpdate a Recreate (rimuovendo rollingUpdate):
kubectl patch deploy cms-app -n storage-fix --type=json -p='[
  {"op": "replace", "path": "/spec/strategy", "value": {"type": "Recreate"}}
]'
kubectl rollout status deploy/cms-app -n storage-fix

# 3. Recovery PV in stato Released -> Available rimuovendo spec.claimRef
kubectl get pv pv-archive
kubectl patch pv pv-archive --type=json -p='[{"op": "remove", "path": "/spec/claimRef"}]'
kubectl get pv pv-archive   # Verifica STATUS: Available
```

**Errori Comuni & Distrattori da Evitare**:
- **Distrattore 1 (Rimuovere forzatamente il finalizer `pvc-protection` mentre il Pod è ancora attivo)**: Rischia corruzione del filesystem; la procedura corretta e sicura è rimuovere il Pod che usa il PVC!
- **Distrattore 2 (Provare a cambiare `accessModes` del PVC `cms-pvc` da `RWO` a `RWX`)**: I campi `spec.accessModes` di un PVC sono immutabili e i volumi a blocchi (EBS/PD/local-path) non supportano comunque `RWX`. La soluzione corretta per un Deployment single-replica su `RWO` è `strategy.type: Recreate`.
- **Distrattore 3 (Cambiare `reclaimPolicy` del PV `pv-archive` da `Retain` a `Delete`)**: Questo eliminerebbe il PV e i dati sottostanti invece di renderlo `Available`!
</details>

---

## Task 24 — Troubleshooting Networking Avanzato: CoreDNS `Corefile`, `NetworkPolicy` AND/OR & `EndpointSlice` `(Peso: 8%)`
**Context**: `kubectl config use-context k8s-c3`

Nel cluster `k8s-c3`, i Pod nel namespace `mesh-app` segnalano due problemi critici:
1. Qualsiasi query DNS verso nomi interni o esterni va in timeout: i Pod di CoreDNS in `kube-system` sono in `CrashLoopBackOff`.
2. Anche dopo aver ripristinato CoreDNS, il Pod `client` (label `role=client`, namespace `mesh-app`) non riesce a raggiungere il Service `backend-svc` (porta `8080`, Pod con label `app=backend` in `mesh-app`). È presente una `NetworkPolicy` chiamata `strict-backend` e un Service `backend-svc`.

Diagnostica e risolvi entrambi i problemi, verificando infine che `client` risolva `backend-svc.mesh-app.svc.cluster.local` e riceva risposta HTTP 200 su porta `8080`.

<details>
<summary>Mostra Soluzione e Analisi Distrattori</summary>

```bash
kubectl config use-context k8s-c3

# === PARTE 1: Ripristino CoreDNS ===
kubectl -n kube-system get pods -l k8s-app=kube-dns
kubectl -n kube-system logs -l k8s-app=kube-dns --previous
# Errori tipici nei log di CoreDNS:
# a) "plugin/loop: Loop (127.0.0.1:...) detected" -> `forward . /etc/resolv.conf` punta in loop
# b) Syntax error nel Corefile (es. plugin typo "kubernetess" o porta errata)

kubectl -n kube-system edit cm coredns
# Correggi il typo o sostituisci `forward . /etc/resolv.conf` con un upstream valido (es. `forward . 8.8.8.8` o DNS aziendale)
kubectl -n kube-system rollout restart deploy/coredns
kubectl -n kube-system rollout status deploy/coredns

# === PARTE 2: Diagnosi Service + NetworkPolicy in mesh-app ===
kubectl get pods,svc,ep,endpointslices,netpol -n mesh-app --show-labels
kubectl describe netpol strict-backend -n mesh-app

# Controlla 3 punti critici:
# 1. `kubectl get ep backend-svc -n mesh-app` -> verifica che gli endpoint non siano vuoti e che targetPort corrisponda alla containerPort!
# 2. Nella NetworkPolicy `strict-backend`:
#    - Verifica che `ingress[].from` permetta `podSelector: {matchLabels: {role: client}}` sulla porta `8080` (o sulla containerPort reale del Pod!).
#    - Verifica che se esiste una policy Egress su `client`, siano consentite sia porta 8080 verso `backend` sia porta `53` UDP/TCP verso `kube-system` (`k8s-app: kube-dns`)!
kubectl edit netpol strict-backend -n mesh-app

# === VERIFICA END-TO-END ===
kubectl exec -n mesh-app client -- nslookup backend-svc.mesh-app.svc.cluster.local
kubectl exec -n mesh-app client -- wget -qO- --timeout=3 http://backend-svc:8080
```

**Errori Comuni & Distrattori da Evitare**:
- **Distrattore 1 (Specifica della porta del Service invece della `targetPort` del Pod nella NetworkPolicy)**: Le `NetworkPolicy` valutano il traffico **dopo il DNAT** di `kube-proxy` (direttamente sul Pod destinazione)! Se il Service espone porta `8080` ma il container ascolta su `80` (`targetPort: 80`), la `NetworkPolicy` Ingress sul Pod deve consentire porta **`80`**, NON `8080`!
- **Distrattore 2 (Dimenticare il restart di CoreDNS dopo aver editato la ConfigMap)**: Anche se il plugin `reload` ricarica dopo ~30s, se CoreDNS è in `CrashLoopBackOff` il processo non è attivo per ricaricare → fai sempre `kubectl -n kube-system rollout restart deploy/coredns`.
- **Distrattore 3 (Confondere `namespaceSelector` + `podSelector` in AND vs OR)**: Controlla sempre se il trattino `-` divide i due selettori o li unisce nello stesso blocco.
</details>
