# 🧪 Lab 01 (Tutorial Guidato): `Deployment`, Health Probes (`Readiness` vs `Liveness`), Self-Healing e Zero-Downtime Rollout

> **Modulo di riferimento**: [Modulo 02 — Pod Lifecycle, Probes e Workload Controllers](../../docs/02_Pod_Lifecycle_Probes_e_Workloads.md).
> **Modalità**: *Learn by Doing* — Costruirai un `Deployment` resiliente a 3 repliche e sperimenterai il Self-Healing, la differenza tra Readiness e Liveness, i Rolling Updates e il Rollback istantaneo.

---

## 🎯 Scenario di System Design

Un `Pod` singolo ("naked Pod" come quello del Lab 00) **non ha Self-Healing**: se lo cancelli o se il nodo su cui gira muore, il servizio sparisce.
In questo laboratorio progetterai un **`Deployment`** con 3 repliche dotato di:
1. **`readinessProbe`** (per non ricevere traffico finché non è pronto),
2. **`livenessProbe`** (per essere riavviato se si blocca),
3. **`lifecycle.preStop`** (per il Graceful Shutdown senza errori `502`),
4. Strategia **`RollingUpdate`** con **`maxUnavailable: 0` e `maxSurge: 1`** (garanzia matematica che durante l'aggiornamento ci siano sempre almeno 3 Pod attivi!).

---

## 🛠️ Passo 1: Scrivi il Manifesto `deployment.yaml`

Nella cartella corrente (`02_KUBERNETES/labs/lab01-deployments-probes-rollout`), crea il file **`deployment.yaml`** con queste specifiche:
1. `apiVersion: apps/v1`, `kind: Deployment`, `metadata.name: orders-api`.
2. `spec.replicas: 3`.
3. `spec.strategy`:
   * `type: RollingUpdate`
   * `rollingUpdate`: `maxSurge: 1`, `maxUnavailable: 0`
4. `spec.selector.matchLabels`: `app: orders-api`.
5. Nel `template.spec.containers`:
   * `name: api`, `image: nginx:1.26-alpine` (usiamo `1.26` così tra poco faremo un Rolling Update alla `1.27`!).
   * `readinessProbe`: `httpGet` su `path: /`, `port: 80`, `initialDelaySeconds: 2`, `periodSeconds: 3`.
   * `livenessProbe`: `httpGet` su `path: /`, `port: 80`, `initialDelaySeconds: 5`, `periodSeconds: 5`.
   * `lifecycle.preStop.exec.command: ["sh", "-c", "sleep 3"]`.

<details>
<summary>💡 <b>Clicca qui per confrontare il tuo <code>deployment.yaml</code> dopo averlo scritto</b></summary>

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: orders-api
  template:
    metadata:
      labels:
        app: orders-api
    spec:
      terminationGracePeriodSeconds: 15
      containers:
        - name: api
          image: nginx:1.26-alpine
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 2
            periodSeconds: 3
          livenessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 5
            periodSeconds: 5
          lifecycle:
            preStop:
              exec:
                command: ["sh", "-c", "sleep 3"]
```
</details>

---

## 🛠️ Passo 2: Testa il Reconciliation Loop (Self-Healing Automatico!)

```bash
# 1. Applica il Deployment
kubectl apply -f deployment.yaml

# 2. Osserva la gerarchia Deployment -> ReplicaSet -> 3 Pods:
kubectl get deploy,rs,pods -l app=orders-api

# 3. Simula la morte improvvisa di uno dei 3 Pod!
POD_VITTIMA=$(kubectl get pods -l app=orders-api -o jsonpath='{.items[0].metadata.name}')
echo "Uccido il Pod: $POD_VITTIMA"
kubectl delete pod $POD_VITTIMA --wait=false

# 4. Guarda IMMEDIATAMENTE cosa fa il ReplicaSet Controller!
kubectl get pods -l app=orders-api
```
Vedrai che nello stesso millisecondo in cui `$POD_VITTIMA` entra in stato `Terminating`, il Controller ha **già creato un nuovo Pod sostitutivo** per mantenere `Current State == Desired State (3)`!

---

## 🛠️ Passo 3: Simula il Fallimento della `readinessProbe` vs `livenessProbe`

Se cancelliamo il file `/usr/share/nginx/html/index.html` dentro uno dei 3 Pod, Nginx restituirà `403 Forbidden` (o `404`) su `GET /`, facendo fallire le sonde HTTP!
Proviamo:
```bash
POD_TEST=$(kubectl get pods -l app=orders-api -o jsonpath='{.items[0].metadata.name}')
kubectl exec $POD_TEST -- rm /usr/share/nginx/html/index.html

# Osserva cosa succede nei prossimi 15 secondi con --watch (premi Ctrl+C dopo aver visto il riavvio):
kubectl get pods -l app=orders-api -w
```
**Cosa hai visto accadere in sequenza?**
1. Dopo ~3 secondi, la **`readinessProbe`** è fallita per prima: la colonna `READY` del Pod è passata da `1/1` a **`0/1`** (il Pod è stato rimosso dal Load Balancer senza ancora essere ucciso!).
2. Poco dopo, anche la **`livenessProbe`** ha raggiunto i fallimenti consecutivi: il `kubelet` ha **ucciso e ricreato il container** (la colonna `RESTARTS` è salita a **`1`**, il file `index.html` è tornato pulito dall'immagine originale e `READY` è tornato `1/1`)!

---

## 🛠️ Passo 4: Zero-Downtime Rolling Update & Instant Rollback

1. **Aggiorna l'immagine** da `nginx:1.26-alpine` a `nginx:1.27-alpine` nel tuo file `deployment.yaml` e applica:
   ```bash
   kubectl apply -f deployment.yaml
   kubectl rollout status deployment/orders-api
   ```
   Grazie a `maxSurge: 1` e `maxUnavailable: 0`, Kubernetes ha prima avviato un **4° Pod** con la `1.27`, ha atteso che la sua `readinessProbe` diventasse `1/1`, e **solo allora** ha terminato il primo vecchio Pod `1.26`!
2. **Simula un deploy difettoso e fai Rollback in 1 secondo**:
   ```bash
   # Imposta per errore un tag di immagine inesistente:
   kubectl set image deployment/orders-api api=nginx:versione-rotta-999

   # Guarda cosa fa Kubernetes: il nuovo Pod va in ErrImagePull, ma i 3 Pod vecchi restano VIVI al 100%!
   kubectl get pods -l app=orders-api

   # Controlla la storia delle revisioni ed esegui il Rollback immediato!
   kubectl rollout history deployment/orders-api
   kubectl rollout undo deployment/orders-api
   kubectl rollout status deployment/orders-api
   ```

## 🧹 Pulizia
```bash
kubectl delete -f deployment.yaml
```
