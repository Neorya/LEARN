# 🧪 Lab 02 (Tutorial Guidato): `Service`, `ConfigMap`, Storage `PVC` e Database `StatefulSet`

> **Moduli di riferimento**: [Modulo 03 (Networking & Services)](../../docs/03_Networking_CNI_Services_e_Ingress.md) e [Modulo 04 (Config, CSI Storage & StatefulSets)](../../docs/04_Storage_CSI_Config_e_StatefulSets.md).
> **Modalità**: *Learn by Doing* — Costruirai un cluster Stateful con `ConfigMap`, `Headless Service` e `StatefulSet` con `volumeClaimTemplates` per verificare l'identità DNS stabile (`db-0`, `db-1`) e la persistenza dei dischi dedicati.

---

## 🎯 Obiettivo Architetturale

Progettare e testare un livello dati Stateful composto da:
1. Una **`ConfigMap`** (`db-config`) montata come file di configurazione.
2. Un **`Headless Service`** (`clusterIP: None`) chiamato `db-hl` per fornire un record DNS dedicato a ciascuna replica dello StatefulSet.
3. Uno **`StatefulSet`** (`db`) con 2 repliche (`db-0` e `db-1`), dove ciascuna replica richiede automaticamente il proprio disco persistente tramite `volumeClaimTemplates` (`data-db-0` e `data-db-1`).

---

## 🛠️ Passo 1: Scrivi la `ConfigMap` e l'`Headless Service` (`01-config-and-service.yaml`)

Nella cartella corrente (`02_KUBERNETES/labs/lab02-networking-storage-statefulset`), crea il file **`01-config-and-service.yaml`** contenente due oggetti YAML separati da `---`:

1. **`kind: ConfigMap`** (`name: db-config`):
   * `data:` con una chiave `custom.conf` contenente `max_connections = 200` e `shared_buffers = 128MB`.
2. **`kind: Service`** (`name: db-hl`):
   * **`spec.clusterIP: None`** (questo lo rende un *Headless Service*!).
   * `spec.selector`: `app: stateful-db`.
   * `spec.ports`: `port: 80`.

<details>
<summary>💡 <b>Verifica il tuo <code>01-config-and-service.yaml</code></b></summary>

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: db-config
data:
  custom.conf: |
    max_connections = 200
    shared_buffers = 128MB
---
apiVersion: v1
kind: Service
metadata:
  name: db-hl
spec:
  clusterIP: None
  selector:
    app: stateful-db
  ports:
    - port: 80
      name: web
```
</details>

---

## 🛠️ Passo 2: Scrivi lo `StatefulSet` con `volumeClaimTemplates` (`02-statefulset.yaml`)

Crea il file **`02-statefulset.yaml`** con queste specifiche:
1. `apiVersion: apps/v1`, `kind: StatefulSet`, `metadata.name: db`.
2. `spec.serviceName: "db-hl"` (collega lo StatefulSet all'Headless Service!).
3. `spec.replicas: 2`.
4. Nel `template.spec`:
   * Monta la `ConfigMap` `db-config` su `/etc/db-config` (`readOnly: true`).
   * Monta il volume `db-storage` su `/data`.
5. In fondo a `spec:`, aggiungi **`volumeClaimTemplates:`** che richiede `100Mi` in modalità `ReadWriteOnce` per `metadata.name: db-storage`.

<details>
<summary>💡 <b>Verifica il tuo <code>02-statefulset.yaml</code></b></summary>

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: db
spec:
  serviceName: "db-hl"
  replicas: 2
  selector:
    matchLabels:
      app: stateful-db
  template:
    metadata:
      labels:
        app: stateful-db
    spec:
      containers:
        - name: db-engine
          image: alpine:3.20
          command: ["sh", "-c", "echo \"Nodo $(hostname) avviato\" >> /data/node.log && sleep 3600"]
          volumeMounts:
            - name: config-vol
              mountPath: /etc/db-config
              readOnly: true
            - name: db-storage
              mountPath: /data
      volumes:
        - name: config-vol
          configMap:
            name: db-config
  volumeClaimTemplates:
    - metadata:
        name: db-storage
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 100Mi
```
</details>

---

## 🛠️ Passo 3: Applica e Verifica le 3 Garanzie dello `StatefulSet`

```bash
# 1. Applica ConfigMap, Headless Service e StatefulSet
kubectl apply -f 01-config-and-service.yaml
kubectl apply -f 02-statefulset.yaml

# 2. Osserva l'avvio ORDINATO: db-1 parte solo dopo che db-0 è Running!
kubectl get pods -l app=stateful-db -w
```
*(Premi `Ctrl+C` quando entrambi `db-0` e `db-1` sono `Running`).*

### Test 1 — Verifica che ogni Pod ha il PROPRIO Disco Persistente (`PVC`) separato!
```bash
kubectl get pvc
```
Noterai due dischi distinti creati automaticamente: **`db-storage-db-0`** e **`db-storage-db-1`**!

### Test 2 — Verifica che i Dati di `db-0` non sono visibili a `db-1` e Sopravvivono alla Morte del Pod!
```bash
# 1. Scrivi un dato esclusivo sul disco di db-0:
kubectl exec db-0 -- sh -c 'echo "TRANSAZIONE_PRIMARIA_SOLO_SU_DB0" > /data/primary.txt'

# 2. Verifica che su db-1 quel file NON esiste (i dischi sono isolati!):
kubectl exec db-1 -- ls -la /data

# 3. Ora distruggi brutalmente il Pod db-0!
kubectl delete pod db-0

# 4. Attendi 3 secondi che lo StatefulSet ricrei db-0 e verifica che abbia ritrovato il SUO disco!
kubectl wait --for=condition=Ready pod/db-0 --timeout=30s
kubectl exec db-0 -- cat /data/primary.txt
```

### Test 3 — Verifica il Service Discovery DNS Individuale di CoreDNS
```bash
# Risolvi i nomi DNS individuali di db-0 e db-1 tramite l'Headless Service db-hl:
kubectl exec db-0 -- nslookup db-0.db-hl
kubectl exec db-0 -- nslookup db-1.db-hl
```

## 🧹 Pulizia
*(Nota da System Designer: cancellare uno `StatefulSet` NON cancella automaticamente i suoi `PVC` per proteggere i dati in produzione! Devi cancellare i `PVC` esplicitamente).*
```bash
kubectl delete -f 02-statefulset.yaml -f 01-config-and-service.yaml
kubectl delete pvc db-storage-db-0 db-storage-db-1
```
