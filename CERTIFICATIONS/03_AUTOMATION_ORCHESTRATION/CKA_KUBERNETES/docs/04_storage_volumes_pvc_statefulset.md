# Capitolo 04 — Storage: Volumi, PV/PVC, StorageClass, CSI, Snapshots & StatefulSet

> **Peso Ufficiale d'Esame (Dominio 4 — Storage): 10%**

---

## 1. Volumi Effimeri e Speciali (Legati al Ciclo di Vita del Pod)

I container hanno un filesystem effimero: se un container crasha e viene ricreato da `kubelet`, tutti i file scritti nel suo layer scrivibile vanno persi. I **Volumi Kubernetes** risolvono questo problema a livello di Pod (o oltre, con PV/PVC).

| Tipo di Volume | Ciclo di Vita | Caso d'Uso Tipico |
| :--- | :--- | :--- |
| **`emptyDir`** | Vive finché esiste il **Pod** (sopravvive ai restart dei container). Può usare `medium: Memory` (tmpfs RAM). | Condivisione file/log tra container principali, InitContainer e Sidecar. |
| **`hostPath`** | Persiste sul filesystem locale di **quel singolo nodo**. | DaemonSet di sistema, Static Pod (`etcd`, certificati `/etc/kubernetes/pki`), test single-node. *Mai in produzione multi-nodo per app.* |
| **`configMap` / `secret`** | Read-only (gestito dal control plane). | Montare file di configurazione o certificati TLS nel Pod. |
| **`downwardAPI`** | Effimero, generato da `kubelet`. | Esporre metadati del Pod (`metadata.name`, `status.podIP`, `metadata.labels`) come file. |
| **`projected`** | Effimero, combina più sorgenti. | Unire `secret`, `configMap`, `downwardAPI` e `serviceAccountToken` in un'unica directory. |

Esempio rapido `emptyDir` in RAM + `hostPath`:
```yaml
volumes:
- name: cache-vol
  emptyDir:
    medium: Memory
    sizeLimit: 128Mi
- name: host-logs
  hostPath:
    path: /var/log/app
    type: DirectoryOrCreate
```

---

## 2. PersistentVolume (PV) e PersistentVolumeClaim (PVC)

Kubernetes disaccoppia il provisioning dello storage (amministratore di infrastruttura → **`PV`**, risorsa **cluster-scoped**) dalla richiesta di storage da parte dell'applicazione (sviluppatore → **`PVC`**, risorsa **namespace-scoped**).

### 2.1 Ciclo di Vita (Lifecycle) di un PV

```
[Available] ---> (Binding 1:1 con PVC) ---> [Bound] ---> (Eliminazione PVC) ---> [Released] / [Deleted]
```

- **`Available`**: volume libero, pronto a essere legato a un PVC compatibile.
- **`Bound`**: legato in modo esclusivo (relazione **1-a-1**) a uno specifico PVC.
- **`Released`**: il PVC è stato eliminato, ma i dati sul PV sono ancora presenti (quando `reclaimPolicy: Retain`). Il PV **NON** può essere riutilizzato automaticamente finché un admin non pulisce i dati e rimuove `spec.claimRef` dal PV!
- **`Failed`**: il reclaim automatico è fallito.

### 2.2 Access Modes

| Access Mode | Sigla | Significato |
| :--- | :---: | :--- |
| **`ReadWriteOnce`** | `RWO` | Montabile in lettura/scrittura da **un solo nodo** alla volta (più Pod sullo stesso nodo possono condividerlo). |
| **`ReadOnlyMany`** | `ROX` | Montabile in sola lettura da **più nodi** contemporaneamente. |
| **`ReadWriteMany`** | `RWX` | Montabile in lettura/scrittura da **più nodi** contemporaneamente (es. NFS, CephFS, EFS). |
| **`ReadWriteOncePod`** | `RWOP` | Montabile in lettura/scrittura da **un solo Pod** nell'intero cluster (supportato da CSI moderni). |

### 2.3 `persistentVolumeReclaimPolicy`

Determina cosa accade al PV e allo storage fisico sottostante quando il PVC viene eliminato:
- **`Retain`** (default per PV statici): mantiene il PV in stato `Released` e conserva i dati. Richiede intervento manuale per il recupero.
- **`Delete`** (default per StorageClass dinamiche): elimina automaticamente sia l'oggetto PV sia il disco fisico sul provider (es. AWS EBS, GCE PD).
- **`Recycle`** (*deprecato*): eseguiva un semplice `rm -rf /volume/*` per rendere il PV di nuovo `Available`.

---

## 3. Static Provisioning vs Dynamic Provisioning & `StorageClass`

### 3.1 Binding Statico (PV creato manualmente → PVC lo richiede)

Affinché un PVC si leghi a un PV statico, devono coincidere:
1. **`storageClassName`** (identico su PV e PVC; se omesso su PVC usa la StorageClass di default del cluster! Per forzare il binding a un PV senza StorageClass imposta `storageClassName: ""` su entrambi).
2. **`accessModes`** (il PV deve supportare almeno gli access mode richiesti dal PVC).
3. **`capacity.storage`** del PV >= `resources.requests.storage` del PVC (il control plane sceglie il PV più piccolo che soddisfa la richiesta).
4. Opzionale: `selector.matchLabels` sul PVC che matcha le label del PV.

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv-data-01
  labels:
    tier: fast
spec:
  capacity:
    storage: 5Gi
  volumeMode: Filesystem
  accessModes:
  - ReadWriteOnce
  persistentVolumeReclaimPolicy: Retain
  storageClassName: manual
  hostPath:
    path: /mnt/data
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: pvc-data-01
  namespace: prod
spec:
  accessModes:
  - ReadWriteOnce
  storageClassName: manual
  resources:
    requests:
      storage: 2Gi
  selector:
    matchLabels:
      tier: fast
```

### 3.2 `StorageClass` e Dynamic Provisioning

Con il provisioning dinamico, l'amministratore definisce una **`StorageClass`** (`storage.k8s.io/v1`, cluster-scoped). Quando un utente crea un PVC che referenzia quella StorageClass, il **CSI provisioner** crea automaticamente il disco fisico e l'oggetto PV.

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-local-csi
  annotations:
    # Rende questa StorageClass quella di DEFAULT del cluster!
    storageclass.kubernetes.io/is-default-class: "true"
provisioner: rancher.io/local-path       # oppure ebs.csi.aws.com, pd.csi.storage.gke.io, kubernetes.io/no-provisioner
reclaimPolicy: Delete                    # Delete o Retain
volumeBindingMode: WaitForFirstConsumer  # FONDAMENTALE per volumi zonali/locali!
allowVolumeExpansion: true               # Abilita l'espansione live del PVC!
```

### 3.3 `volumeBindingMode`: `Immediate` vs `WaitForFirstConsumer`
- **`Immediate`** (default): il PV viene creato e legato al PVC **subito** alla creazione del PVC. Problema: su cluster multi-zona o con local storage, il disco potrebbe essere creato in `zone-a` mentre il Pod ha un `nodeAffinity` per `zone-b` → Pod bloccato in `Pending`!
- **`WaitForFirstConsumer`** (best practice e frequentissimo all'esame!): il PVC rimane in stato **`Pending`** fino a quando non viene creato un Pod che lo usa. Lo scheduler sceglie prima il nodo ideale per il Pod e **poi** il provisioner crea il PV nella stessa zona/nodo.

### 3.4 Cambiare la StorageClass di Default ed Espandere un PVC

```bash
# Rimuovere l'annotazione default dalla vecchia StorageClass
kubectl patch storageclass standard \
  -p '{"metadata": {"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'

# Impostare la nuova StorageClass come default
kubectl patch storageclass fast-local-csi \
  -p '{"metadata": {"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'

# Espandere un PVC esistente (richiede allowVolumeExpansion: true sulla StorageClass)
kubectl patch pvc my-pvc -n prod -p '{"spec":{"resources":{"requests":{"storage":"10Gi"}}}}'
# Oppure: kubectl edit pvc my-pvc -n prod
```
*(Nota: è possibile solo **aumentare** la dimensione di un PVC, mai ridurla!)*

---

## 4. CSI (Container Storage Interface) e Volume Snapshots

### 4.1 Architettura CSI
CSI è lo standard che sostituisce i vecchi driver "in-tree" (compilati dentro Kubernetes). Un driver CSI gira come workload nel cluster:
- **Controller Plugin** (Deployment): esegue operazioni control-plane (CreateVolume, DeleteVolume, Attach/Detach, CreateSnapshot).
- **Node Plugin** (DaemonSet): gira su ogni worker node per formattare e montare (`mount`) il volume nel filesystem del Pod comunicando con `kubelet` via Unix domain socket.

### 4.2 Volume Snapshots (`snapshot.storage.k8s.io/v1`)

Funzionano con la stessa filosofia di `StorageClass` / `PVC` / `PV`:
- **`VolumeSnapshotClass`** (cluster-scoped): definisce il `driver` CSI e `deletionPolicy` (`Delete` o `Retain`).
- **`VolumeSnapshot`** (namespace-scoped): richiesta di snapshot di un PVC esistente (`source.persistentVolumeClaimName`).
- **`VolumeSnapshotContent`** (cluster-scoped): lo snapshot fisico reale sul backend storage.
- **Restore**: si crea un nuovo PVC specificando `spec.dataSource` che punta al `VolumeSnapshot`!

```yaml
apiVersion: snapshot.storage.k8s.io/v1
kind: VolumeSnapshot
metadata:
  name: db-snap-01
  namespace: prod
spec:
  volumeSnapshotClassName: csi-snapclass
  source:
    persistentVolumeClaimName: data-postgres-0
---
# Ripristino dello snapshot in un nuovo PVC
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: db-restored-pvc
  namespace: prod
spec:
  storageClassName: fast-local-csi
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
  dataSource:
    name: db-snap-01
    kind: VolumeSnapshot
    apiGroup: snapshot.storage.k8s.io
```

---

## 5. `StatefulSet` con `volumeClaimTemplates`

Quando un'applicazione stateful (es. PostgreSQL, Redis, Elasticsearch) viene scalata a 3 repliche, ogni Pod deve avere il **proprio disco dedicato** (`data-db-0`, `data-db-1`, `data-db-2`). Un `Deployment` con un PVC normale montato condividerebbe lo stesso PVC tra tutte le repliche (fallendo con `RWO` su nodi diversi).

```yaml
apiVersion: v1
kind: Service
metadata:
  name: db-headless
  namespace: prod
spec:
  clusterIP: None          # Headless Service obbligatorio per identita DNS stabile
  selector:
    app: db
  ports:
  - port: 5432
    name: postgres
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: db
  namespace: prod
spec:
  serviceName: "db-headless"
  replicas: 3
  selector:
    matchLabels:
      app: db
  template:
    metadata:
      labels:
        app: db
    spec:
      containers:
      - name: db
        image: nginx:1.27-alpine
        ports:
        - containerPort: 80
        volumeMounts:
        - name: data
          mountPath: /usr/share/nginx/html
  volumeClaimTemplates:
  - metadata:
      name: data
    spec:
      accessModes: ["ReadWriteOnce"]
      storageClassName: fast-local-csi
      resources:
        requests:
          storage: 1Gi
```

> **Comportamento alla cancellazione**: Eliminare o fare scale-down di un `StatefulSet` **NON elimina automaticamente i PVC** creati da `volumeClaimTemplates` (per sicurezza dati), a meno che non sia configurato `persistentVolumeClaimRetentionPolicy`.

---

## 6. Trappole d'Esame (Dominio 4)

1. **PVC bloccato in `Pending` con `WaitForFirstConsumer`**: NON è un errore! Finché non crei un Pod che monta quel PVC, il PVC resterà correttamente in `Pending` (verificalo con `kubectl describe pvc`, vedrai l'evento `WaitForFirstConsumer: waiting for first consumer to be created before binding`).
2. **PVC non si lega al PV statico per mismatch di `storageClassName`**: Se il PV ha `storageClassName: ""` e il PVC non specifica `storageClassName`, Kubernetes inietta la StorageClass di default del cluster nel PVC, impedendo il binding! Specifica sempre esplicitamente `storageClassName` su entrambi.
3. **Impossibile modificare un PVC o un PV dopo il binding**: Non puoi ridurre la capacità di un PVC, né cambiare `accessModes` o `storageClassName` di un PVC esistente. Per cambiare tali parametri bisogna ricreare il PVC.
4. **Due StorageClass marcate come default**: Se aggiungi l'annotazione `is-default-class: "true"` a una nuova StorageClass senza impostare `"false"` sulla vecchia, i PVC senza `storageClassName` potrebbero comportarsi in modo imprevedibile o fallire la validazione.
5. **Eliminazione di un PVC bloccata in stato `Terminating`**: Kubernetes ha un finalizer `kubernetes.io/pvc-protection` che impedisce l'eliminazione di un PVC mentre è ancora montato da un Pod attivo. Elimina prima il Pod!
