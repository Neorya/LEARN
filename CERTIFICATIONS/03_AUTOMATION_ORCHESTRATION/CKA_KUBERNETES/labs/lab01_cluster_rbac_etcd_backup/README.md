# Lab 01 — Cluster Administration, RBAC, CSR, Helm/Kustomize & `etcd` Backup/Restore

> **Obiettivo**: Praticare dal vivo il Dominio 1 (25% dell'esame CKA) su un cluster locale (`kind`, `minikube` o VM `kubeadm`).

---

## Prerequisiti
- Un cluster Kubernetes locale avviato (es. `kind create cluster --name cka-lab` oppure `minikube start`).
- Tool installati: `kubectl`, `openssl`, `helm` (opzionale per la sezione Helm).

---

## Esercizio 1 — RBAC Completo: ServiceAccount, Role, ClusterRole e Verifica `auth can-i`

1. Crea il namespace `finance` e un `ServiceAccount` chiamato `auditor`:
   ```bash
   kubectl create ns finance
   kubectl create sa auditor -n finance
   ```
2. Crea un `Role` chiamato `finance-reader` in `finance` che consenta `get`, `list`, `watch` su `pods`, `services` e `deployments`:
   ```bash
   kubectl create role finance-reader \
     --verb=get,list,watch \
     --resource=pods,services,deployments \
     -n finance
   ```
3. Collega `finance-reader` al ServiceAccount `auditor`:
   ```bash
   kubectl create rolebinding finance-reader-rb \
     --role=finance-reader \
     --serviceaccount=finance:auditor \
     -n finance
   ```
4. **Verifica** con `kubectl auth can-i`:
   ```bash
   kubectl auth can-i list pods -n finance --as=system:serviceaccount:finance:auditor        # Atteso: yes
   kubectl auth can-i delete pods -n finance --as=system:serviceaccount:finance:auditor      # Atteso: no
   kubectl auth can-i list pods -n default --as=system:serviceaccount:finance:auditor        # Atteso: no
   ```
5. Crea un `ClusterRole` `node-viewer` (`get,list` su `nodes`) e un `ClusterRoleBinding` verso `auditor`, poi verifica:
   ```bash
   kubectl create clusterrole node-viewer --verb=get,list --resource=nodes
   kubectl create clusterrolebinding node-viewer-crb --clusterrole=node-viewer --serviceaccount=finance:auditor
   kubectl auth can-i list nodes --as=system:serviceaccount:finance:auditor                  # Atteso: yes
   ```

---

## Esercizio 2 — Creazione Utente X.509 tramite `CertificateSigningRequest` (CSR)

1. Genera chiave privata e CSR per l'utente `luca` nel gruppo `dev`:
   ```bash
   mkdir -p /tmp/cka-csr && cd /tmp/cka-csr
   openssl genrsa -out luca.key 2048
   openssl req -new -key luca.key -out luca.csr -subj "/CN=luca/O=dev"
   ```
2. Invia il CSR al cluster Kubernetes:
   ```bash
   CSR_B64=$(cat luca.csr | base64 | tr -d '\n')
   cat <<EOF | kubectl apply -f -
   apiVersion: certificates.k8s.io/v1
   kind: CertificateSigningRequest
   metadata:
     name: luca-csr
   spec:
     request: ${CSR_B64}
     signerName: kubernetes.io/kube-apiserver-client
     usages:
     - client auth
   EOF
   ```
3. Approva il CSR ed estrai il certificato firmato:
   ```bash
   kubectl get csr
   kubectl certificate approve luca-csr
   kubectl get csr luca-csr -o jsonpath='{.status.certificate}' | base64 -d > luca.crt
   openssl x509 -in luca.crt -text -noout | grep -E "Subject:|Issuer:|Not After"
   ```
4. Assegna permessi RBAC al gruppo `dev` in `finance` e testa:
   ```bash
   kubectl create rolebinding dev-group-rb --role=finance-reader --group=dev -n finance
   kubectl auth can-i get pods -n finance --as=luca --as-group=dev    # Atteso: yes
   ```

---

## Esercizio 3 — Kustomize (Base + Overlay `prod`)

1. Crea una struttura `base` e `overlays/prod` in `/tmp/cka-kustomize`:
   ```bash
   mkdir -p /tmp/cka-kustomize/base /tmp/cka-kustomize/overlays/prod

   cat <<EOF > /tmp/cka-kustomize/base/deployment.yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web-app
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: web-app
     template:
       metadata:
         labels:
           app: web-app
       spec:
         containers:
         - name: nginx
           image: nginx:1.26-alpine
   EOF

   cat <<EOF > /tmp/cka-kustomize/base/kustomization.yaml
   apiVersion: kustomize.config.k8s.io/v1beta1
   kind: Kustomization
   resources:
   - deployment.yaml
   EOF

   cat <<EOF > /tmp/cka-kustomize/overlays/prod/kustomization.yaml
   apiVersion: kustomize.config.k8s.io/v1beta1
   kind: Kustomization
   namespace: finance
   namePrefix: prod-
   replicas:
   - name: web-app
     count: 3
   images:
   - name: nginx
     newTag: "1.27-alpine"
   resources:
   - ../../base
   EOF
   ```
2. Anteprima e applicazione:
   ```bash
   kubectl kustomize /tmp/cka-kustomize/overlays/prod
   kubectl apply -k /tmp/cka-kustomize/overlays/prod
   kubectl get deploy -n finance
   ```

---

## Esercizio 4 — Backup e Restore di `etcd` (su `kind` Control Plane o VM `kubeadm`)

> Se usi **`kind`**, puoi entrare nel nodo control plane con `docker exec -it cka-lab-control-plane bash`. Se usi una VM `kubeadm`, esegui direttamente sul control plane.

1. Verifica i parametri nel manifest `/etc/kubernetes/manifests/etcd.yaml`:
   ```bash
   grep -E "listen-client-urls|trusted-ca-file|cert-file|key-file|data-dir" /etc/kubernetes/manifests/etcd.yaml
   ```
2. Crea una ConfigMap "sentinella" **prima** del backup:
   ```bash
   kubectl create configmap before-backup --from-literal=state=saved -n finance
   ```
3. Esegui il backup di `etcd` (se `etcdctl` non è nel container `kind`, puoi eseguirlo dentro il pod `etcd-*` con `kubectl -n kube-system exec`):
   ```bash
   kubectl -n kube-system exec etcd-cka-lab-control-plane -- sh -c \
     "ETCDCTL_API=3 etcdctl \
       --endpoints=https://127.0.0.1:2379 \
       --cacert=/etc/kubernetes/pki/etcd/ca.crt \
       --cert=/etc/kubernetes/pki/etcd/server.crt \
       --key=/etc/kubernetes/pki/etcd/server.key \
       snapshot save /var/lib/etcd/backup.db"
   ```
4. Crea una seconda ConfigMap **dopo** il backup (che scomparirà dopo il restore):
   ```bash
   kubectl create configmap after-backup --from-literal=state=ephemeral -n finance
   ```
5. Ripristina lo snapshot in una nuova directory `/var/lib/etcd-restored` sul nodo control plane (`etcdutl snapshot restore ... --data-dir=/var/lib/etcd-restored`), aggiorna il volume `hostPath` in `/etc/kubernetes/manifests/etcd.yaml` a `/var/lib/etcd-restored` e attendi 30 secondi.
6. **Verifica finale**: `kubectl get cm -n finance` deve mostrare `before-backup` ma **NON** `after-backup`!

---

## Pulizia del Lab
```bash
kubectl delete ns finance
kubectl delete csr luca-csr
kubectl delete clusterrole node-viewer
kubectl delete clusterrolebinding node-viewer-crb
rm -rf /tmp/cka-csr /tmp/cka-kustomize
```
