# Capitolo 05 — Troubleshooting Sistematico: Control Plane, Nodi, Pod, Storage & Rete

> **Peso Ufficiale d'Esame (Dominio 5 — Troubleshooting): 30% — IL DOMINIO PIÙ PESANTE DELL'INTERO ESAME!**

---

## 1. Metodologia Sistematica di Troubleshooting (Top-Down)

All'esame CKA non tirare a indovinare. Segui sempre questa catena diagnostica ordinata in meno di 2 minuti per isolare la root cause:

1. **`kubectl` funziona?**
   - **NO** (`The connection to the server ... was refused`) → Problema sul **Control Plane** (`kube-apiserver`, `etcd`, `kubelet` sul master, certificati o `~/.kube/config`).
   - **SÌ** → Passa allo step 2.
2. **I Nodi sono tutti `Ready`?** (`kubectl get nodes`)
   - **NO** (`NotReady`) → SSH sul nodo → controlla `kubelet`, `containerd`, CNI, spazio disco/memoria.
   - **SÌ** → Passa allo step 3.
3. **I Pod di sistema in `kube-system` sono `Running`?** (`kubectl get pods -n kube-system`)
   - Controlla `kube-scheduler`, `kube-controller-manager`, `coredns`, `kube-proxy`, CNI pods.
4. **I Pod applicativi sono `Running` e `Ready`?** (`kubectl get pods -A`)
   - Usa `kubectl describe pod` (Eventi in fondo!) e `kubectl logs <pod> [-c <container>] [--previous]`.
5. **Il traffico di rete / Service / DNS funziona?**
   - Controlla `kubectl get svc,ep,netpol,ingress,httproute` e testa con un pod effimero (`busybox` / `curl`).

---

## 2. Troubleshooting del Control Plane

Nei cluster `kubeadm`, `kube-apiserver`, `etcd`, `kube-scheduler` e `kube-controller-manager` sono **Static Pods** gestiti da `kubelet` tramite i file in **`/etc/kubernetes/manifests/`**.

### 2.1 Diagnosi quando `kubectl` non risponde

Poiché `kube-apiserver` è giù, `kubectl` non funziona. Devi operare sul nodo Control Plane tramite **`crictl`**, **`journalctl`** e i manifest statici:

```bash
# 1. Verifica che kubelet e containerd siano attivi sul Control Plane
sudo systemctl status containerd kubelet

# 2. Lista TUTTI i container (anche quelli exited/crashati!) tramite CRI
sudo crictl ps -a

# 3. Leggi i log del container crashato (es. kube-apiserver o etcd)
sudo crictl logs <CONTAINER_ID>

# 4. In alternativa leggi i log direttamente da disco o systemd
sudo ls -la /var/log/pods/kube-system_kube-apiserver*/kube-apiserver/
sudo tail -n 50 /var/log/pods/kube-system_kube-apiserver*/kube-apiserver/0.log
sudo journalctl -u kubelet -n 50 --no-pager
```

### 2.2 Guasti Tipici del Control Plane all'Esame

| Sintomo | Causa Comune in `/etc/kubernetes/manifests/*.yaml` | Come Risolvere |
| :--- | :--- | :--- |
| `kubectl` restituisce `connection refused :6443` | Typo in un flag di `kube-apiserver.yaml` (es. `--etcd-servers=https://127.0.0.1:2380` invece di `2379`, `--client-ca-file` errato, certificato mancante). | Controlla `crictl logs` del container `kube-apiserver` exited, correggi `/etc/kubernetes/manifests/kube-apiserver.yaml`. `kubelet` ricrea il pod in ~10s. |
| `kube-apiserver` crasha con `x509: certificate has expired` | Certificati del control plane scaduti. | `sudo kubeadm certs check-expiration` → `sudo kubeadm certs renew all` → riavvia static pod e `kubelet`. |
| Tutti i nuovi Pod restano in stato `Pending` (anche con nodi `Ready`) | `kube-scheduler` è fermo o crashato (`command: kube-schedulerr` typo, porta sbagliata, `--kubeconfig` errato). | `kubectl -n kube-system get pods`, `kubectl -n kube-system logs kube-scheduler-<node>` e correggi `/etc/kubernetes/manifests/kube-scheduler.yaml`. |
| I Deployment non creano ReplicaSet / i ReplicaSet non creano Pod | `kube-controller-manager` è in crash (`--kubeconfig` sbagliato, path certificati `/etc/kubernetes/pki` errato nei `volumes`). | Ispeziona `/etc/kubernetes/manifests/kube-controller-manager.yaml` e i suoi log. |
| `etcd` in CrashLoop | `--data-dir` errato dopo restore, certificati errati (`--cert-file`/`--key-file`), porta `2379` occupata o permessi directory `/var/lib/etcd`. | Controlla `crictl logs <etcd-id>` e `/etc/kubernetes/manifests/etcd.yaml`. |

> **Trucco Salva-Vita**: Quando modifichi un manifest in `/etc/kubernetes/manifests/`, se `kubelet` sembra non ricaricarlo subito, sposta temporaneamente il file in `/tmp/`, attendi 5 secondi e rispostalo in `/etc/kubernetes/manifests/`. **Non lasciare MAI file di backup (`.bak`, `.yaml.old`) dentro `/etc/kubernetes/manifests/`**, perché `kubelet` proverà a eseguirli come Pod!

---

## 3. Troubleshooting dei Worker Nodes (`NotReady`)

Quando `kubectl get nodes` mostra un nodo in stato **`NotReady`**:

```bash
# 1. Dal control plane, guarda le Conditions del nodo (Ready, MemoryPressure, DiskPressure, PIDPressure)
kubectl describe node <worker-node>

# 2. SSH sul worker node
ssh <worker-node>

# 3. Controlla lo stato dei servizi systemd
sudo systemctl status kubelet
sudo systemctl status containerd

# 4. Se kubelet è inactive/failed/restarting, leggi i log dettagliati!
sudo journalctl -u kubelet -xe --no-pager | tail -n 60
```

### 3.1 Guasti Tipici sui Worker Nodes all'Esame

1. **`kubelet` fermo o disabilitato**:
   ```bash
   sudo systemctl enable --now kubelet
   ```
2. **File di configurazione `kubelet` errato**:
   - Controlla il file di drop-in systemd: `/usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf` (o `/etc/systemd/system/kubelet.service.d/10-kubeadm.conf`).
   - Controlla `/var/lib/kubelet/config.yaml` (es. `cgroupDriver: systemd`, `clientCAFile: /etc/kubernetes/pki/ca.crt`, `staticPodPath`).
   - Controlla `/etc/kubernetes/kubelet.conf`: verifica che `server: https://<controlplane-ip>:6443` abbia l'IP e la porta **6443** corretti!
   - Dopo ogni modifica: `sudo systemctl daemon-reload && sudo systemctl restart kubelet`.
3. **`containerd` fermo o socket CRI errato**:
   ```bash
   sudo systemctl enable --now containerd
   sudo ls -la /run/containerd/containerd.sock
   ```
4. **DiskPressure / MemoryPressure / Swap attiva**:
   ```bash
   df -h          # Disco pieno al 100%? Pulisci immagini/log inutili con `crictl rmi --prune`
   free -m        # Verifica che Swap sia 0 (`sudo swapoff -a`)
   ```
5. **CNI non installato o rotto**:
   - Se `kubectl describe node` mostra `NetworkPluginNotReady: cni plugin not initialized`, controlla i Pod CNI in `kube-system` (es. `calico-node`, `kube-flannel`) e `/etc/cni/net.d/`.

---

## 4. Troubleshooting di Applicazioni e Pod

### 4.1 Tabella Rapida degli Stati di Errore dei Pod

| Stato del Pod | Significato | Comandi Diagnostici & Fix Tipici |
| :--- | :--- | :--- |
| **`Pending`** | Lo scheduler non riesce a posizionare il Pod su alcun nodo. | `kubectl describe pod <pod>` → leggi `Events`: CPU/RAM insufficienti, Taint senza Toleration, `nodeSelector`/`nodeAffinity` non soddisfatto, PVC non `Bound`, oppure `kube-scheduler` down. |
| **`ImagePullBackOff` / `ErrImagePull`** | `kubelet` non riesce a scaricare l'immagine. | Typo nel nome/tag dell'immagine, registry privato senza `imagePullSecrets`, o assenza di rete. |
| **`CrashLoopBackOff`** | Il container si avvia e termina subito con errore in loop. | `kubectl logs <pod> --previous` (log dell'istanza precedente crashata!), `kubectl describe pod` (Exit Code: `1` errore app, `127` comando non trovato, `137` OOMKilled). |
| **`OOMKilled`** | Il container ha superato `resources.limits.memory` (Exit Code 137). | Aumenta `limits.memory` nel Deployment/Pod (verifica eventuali `LimitRange` / `ResourceQuota`). |
| **`CreateContainerConfigError`** | ConfigMap o Secret referenziato (come `envFrom` o `env`) non esiste nel namespace. | `kubectl describe pod <pod>` → crea la ConfigMap/Secret mancante o correggi il nome nel manifest. |
| **`ContainerCreating` (bloccato)** | `kubelet` non riesce a montare volumi o configurare la rete CNI. | `kubectl describe pod` → controlla `FailedMount` (Secret/ConfigMap volume mancante, PVC su altro nodo) o errori CNI. |
| **`Running` ma `0/1 Ready`** | Il container gira ma la **Readiness Probe** sta fallendo. | `kubectl describe pod` → controlla porta/path/comando della `readinessProbe` (e `livenessProbe` se causa continui restart). |

### 4.2 Comandi Diagnostici Essenziali per Pod

```bash
# Eventi ordinati cronologicamente nel namespace
kubectl get events -n <ns> --sort-by='.lastTimestamp'

# Log del container corrente e del container precedente crashato
kubectl logs <pod> -c <container> -n <ns>
kubectl logs <pod> -c <container> -n <ns> --previous

# Debug interattivo con Ephemeral Container (utile per immagini distroless senza shell!)
kubectl debug -it <pod> -n <ns> --image=busybox:1.36 --target=<container>

# Debug di un nodo tramite container privilegiato (alternativa se SSH non è comodo)
kubectl debug node/<worker-node> -it --image=ubuntu
```

---

## 5. Troubleshooting di Networking, Services e DNS

### 5.1 Service Irraggiungibile (Checklist in 4 Passi)

1. **Il Service ha Endpoints?**
   ```bash
   kubectl get endpoints <svc-name> -n <ns>
   ```
   - Se `<none>` → **Label mismatch** tra `svc.spec.selector` e `pod.metadata.labels` (oppure i Pod non sono `Ready` a causa di una Readiness Probe fallita!).
2. **Le porte coincidono?**
   - Confronta `svc.spec.ports[].targetPort` con `pod.spec.containers[].ports[].containerPort` (e con la porta su cui ascolta davvero il processo dentro il container).
3. **C'è una `NetworkPolicy` che blocca il traffico?**
   ```bash
   kubectl get netpol -n <ns>
   kubectl describe netpol -n <ns>
   ```
   - Controlla sia Ingress sul Pod destinazione sia Egress sul Pod sorgente (inclusa porta 53 UDP/TCP per DNS!).
4. **`kube-proxy` è sano?**
   ```bash
   kubectl -n kube-system get pods -l k8s-app=kube-proxy
   kubectl -n kube-system logs -l k8s-app=kube-proxy --tail=30
   ```

### 5.2 Test Rapido di Rete e DNS da Pod Effimero

All'esame, usa questo one-liner per testare connettività TCP, HTTP e risoluzione DNS in 5 secondi:

```bash
# Test DNS e TCP con busybox
kubectl run net-debug --rm -it --image=busybox:1.36 -n <ns> -- sh
# Dentro il pod:
nslookup kubernetes.default.svc.cluster.local
nslookup <svc-name>.<ns>.svc.cluster.local
wget -qO- --timeout=3 http://<svc-name>:<port>
nc -zv -w 3 <svc-ip> <port>
```

### 5.3 Troubleshooting CoreDNS

Se `nslookup` va in timeout da tutti i Pod:
```bash
# 1. Verifica stato Pod CoreDNS e Service kube-dns
kubectl -n kube-system get pods -l k8s-app=kube-dns
kubectl -n kube-system get svc kube-dns
kubectl -n kube-system get ep kube-dns

# 2. Controlla i log di CoreDNS (cerca errori "loop" o "i/o timeout")
kubectl -n kube-system logs -l k8s-app=kube-dns

# 3. Controlla il Corefile nella ConfigMap
kubectl -n kube-system get cm coredns -o yaml
```

---

## 6. Troubleshooting Storage, Ingress & Gateway API

### 6.1 Troubleshooting Storage (PV / PVC / `FailedMount`)
- **PVC bloccato in `Pending`**:
  1. Esegui `kubectl describe pvc <pvc> -n <ns>`.
  2. Se vedi `waiting for first consumer to be created before binding`, è normale (`WaitForFirstConsumer`): crea il Pod consumer.
  3. Se vedi `no persistent volumes available for this claim and no storage class is set`, verifica che `storageClassName`, `accessModes` e `capacity` corrispondano al PV statico o che esista una StorageClass di default.
- **Pod bloccato in `ContainerCreating` con `Multi-Attach error`**:
  - Un volume `ReadWriteOnce` (`RWO`) è già montato su un altro nodo (es. durante un `RollingUpdate` di un Deployment con PVC `RWO`). Usa `strategy.type: Recreate` oppure `StatefulSet`.
- **PVC bloccato in `Terminating`**:
  - Un Pod sta ancora referenziando il PVC (`kubernetes.io/pvc-protection` finalizer). Individua e rimuovi prima il Pod (`kubectl get pods -n <ns> -o json | grep <pvc-name>`).

### 6.2 Troubleshooting Ingress e Gateway API
- **Ingress restituisce `404` o `503`**:
  - `404`: controlla `host` (header `Host:` nella richiesta `curl -H "Host: shop.example.com" ...`), `path`, `pathType` e `ingressClassName`.
  - `503 Service Temporarily Unavailable`: il Service backend non ha Endpoints sani (`kubectl get ep <svc>`).
- **Gateway API `HTTPRoute` non funziona**:
  - Controlla `kubectl describe httproute <route> -n <ns>` → sezione `Status.Parents.Conditions`:
    - `Accepted: False` → controlla `parentRefs` (nome/namespace del Gateway), `hostnames` e `allowedRoutes.namespaces.from` nel `Gateway`.
    - `ResolvedRefs: False` → il Service backend non esiste, ha porta errata, oppure manca un `ReferenceGrant` per backend in un altro namespace.

---

## 7. Comandi `kubectl` Avanzati: Metriche, Sorting & `jsonpath`

Molti task CKA chiedono di estrarre informazioni specifiche dal cluster e salvarle in un file (es. `/opt/high-cpu-pod.txt`).

```bash
# Trovare il Pod con più consumo di CPU in un namespace (richiede metrics-server)
kubectl top pods -n prod --sort-by=cpu --no-headers | head -n 1

# Trovare i nodi con più uso di memoria
kubectl top nodes --sort-by=memory

# Ordinare PV per capacità crescente
kubectl get pv --sort-by=.spec.capacity.storage

# Estrarre nomi e IP interni dei nodi con jsonpath
kubectl get nodes -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.status.addresses[?(@.type=="InternalIP")].address}{"\n"}{end}'

# Estrarre la versione OS di tutti i nodi con custom-columns (spesso più leggibile di jsonpath!)
kubectl get nodes -o custom-columns=NAME:.metadata.name,OS:.status.nodeInfo.osImage,STATUS:.status.conditions[-1].type

# Trovare nodi senza taint NoSchedule (schedulabili)
kubectl get nodes -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.taints}{"\n"}{end}'
```

---

## 8. Trappole d'Esame (Dominio 5)

1. **Modificare il file sbagliato sul nodo**: Se un task dice di riparare `worker01`, assicurati di fare `ssh worker01` prima di eseguire `systemctl status kubelet` — non riavviare per sbaglio il `kubelet` del control plane! E ricordati di fare `exit` per tornare alla workstation al termine.
2. **Dimenticare `systemctl daemon-reload`**: Se modifichi un file unit di systemd (es. `/usr/lib/systemd/system/kubelet.service.d/10-kubeadm.conf`), `systemctl restart kubelet` **ignora** le modifiche finché non lanci `sudo systemctl daemon-reload`.
3. **Readiness Probe vs Liveness Probe**: Una `readinessProbe` fallita **NON riavvia** il container, ma rimuove il Pod dagli `Endpoints` del Service! Una `livenessProbe` fallita **uccide e riavvia** il container causando `CrashLoopBackOff`.
4. **Cercare i log sbagliati in un Pod multi-container**: Se il Pod ha 2 container, `kubectl logs <pod>` fallisce chiedendo `-c <container>`. Usa `kubectl describe pod <pod>` o `kubectl get pod <pod> -o jsonpath='{.spec.containers[*].name}'`.
5. **Non controllare `~/.kube/config` o i context**: A volte un task di troubleshooting rompe intenzionalmente la porta o il percorso certificato nel file kubeconfig fornito, oppure ti trovi ancora nel context della domanda precedente!
