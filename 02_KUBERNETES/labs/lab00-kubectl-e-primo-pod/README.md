# 🧪 Lab 00 (Tutorial Guidato): Padronanza di `kubectl`, Namespaces e il tuo Primo Pod YAML

> **Modulo di riferimento**: [Modulo 00 — Comandi `kubectl` e Manifest YAML Base](../../docs/00_Comandi_kubectl_e_Manifest_YAML_Base.md).
> **Modalità**: *Learn by Doing* — Segui i passi nel terminale e scrivi tu stesso i file YAML nella cartella di questo laboratorio.

---

## 🛠️ Passo 1: Verifica o Avvia il tuo Cluster Locale

Prima di iniziare, verifica se hai un cluster Kubernetes locale attivo (`kind`, `minikube` o `k3s`):
```bash
kubectl cluster-info
kubectl get nodes -o wide
```
*(Se non hai ancora un cluster attivo ma hai Docker installato, puoi installare `kind` o `minikube` con un singolo binario ed eseguire `kind create cluster --name learn-k8s` oppure `minikube start --driver=docker`).*

---

## 🛠️ Passo 2: Crea un Namespace Isolato per il Laboratorio

Un System Designer non lavora mai nel namespace `default`.
1. Crea un namespace dedicato chiamato `lab00-sandbox`:
   ```bash
   kubectl create namespace lab00-sandbox
   kubectl get namespaces
   ```
2. Imposta `lab00-sandbox` come namespace predefinito del tuo contesto corrente (così non dovrai digitare `-n lab00-sandbox` a ogni comando!):
   ```bash
   kubectl config set-context --current --namespace=lab00-sandbox
   ```

---

## 🛠️ Passo 3: Scrivi il tuo Primo Manifesto `Pod` YAML da Zero

Nella cartella corrente (`02_KUBERNETES/labs/lab00-kubectl-e-primo-pod`), crea un file chiamato **`primo-pod.yaml`**.

### Specifiche Architetturali per `primo-pod.yaml`:
Scrivi il manifesto rispettando i **4 campi radice obbligatori** di Kubernetes:
1. `apiVersion: v1`
2. `kind: Pod`
3. `metadata`:
   * `name: web-probe`
   * `labels`: aggiungi `app: web-probe`, `tier: frontend`, `owner: system-designer`
4. `spec`:
   * Definisci la lista `containers:` con un container chiamato `nginx` che usa l'immagine `nginx:1.27-alpine`, espone `containerPort: 80` e definisce `resources.requests` (`cpu: "50m"`, `memory: "64Mi"`) e `resources.limits` (`cpu: "100m"`, `memory: "64Mi"`).

<details>
<summary>💡 <b>Clicca qui solo per verificare il tuo <code>primo-pod.yaml</code> dopo averlo scritto</b></summary>

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web-probe
  labels:
    app: web-probe
    tier: frontend
    owner: system-designer
spec:
  containers:
    - name: nginx
      image: nginx:1.27-alpine
      ports:
        - containerPort: 80
      resources:
        requests:
          cpu: "50m"
          memory: "64Mi"
        limits:
          cpu: "100m"
          memory: "64Mi"
```
</details>

---

## 🛠️ Passo 4: Applica, Ispeziona e Interagisci col Pod

Esegui questi comandi uno alla volta osservando attentamente l'output:

```bash
# 1. Invia lo Stato Desiderato all'API Server
kubectl apply -f primo-pod.yaml

# 2. Controlla lo stato e scopri l'IP interno assegnato dalla CNI e il Nodo scelto dallo Scheduler!
kubectl get pods -o wide

# 3. Filtra i Pod usando una Label Selector (-l)
kubectl get pods -l tier=frontend

# 4. Ispeziona gli Eventi di Scheduling e Avvio del Pod (Fondamentale per il Debugging!)
kubectl describe pod web-probe
```
> **Cosa osservare in `kubectl describe pod web-probe`?**
> * Cerca la riga **`QoS Class:`**: vedrai **`Burstable`** (o `Guaranteed` se hai messo `requests == limits` sia su CPU che su RAM!).
> * Guarda in fondo la tabella **`Events:`**: vedrai l'intera catena che abbiamo studiato nel Modulo 01 (`Scheduled` da `default-scheduler` → `Pulled` → `Created` → `Started` da `kubelet`)!

---

## 🛠️ Passo 5: `exec`, `logs` e `port-forward`

1. **Apri un tunnel sicuro dal tuo PC al Pod privato con `port-forward`**:
   ```bash
   kubectl port-forward pod/web-probe 8888:80 &
   PF_PID=$!
   sleep 1
   curl -I http://127.0.0.1:8888
   kill $PF_PID
   ```
2. **Leggi i log del container del Pod**:
   ```bash
   kubectl logs web-probe
   ```
3. **Entra nel container con `kubectl exec` e verifica il Network Namespace del Pod**:
   ```bash
   kubectl exec -it web-probe -- sh -c "hostname && ip addr"
   ```

---

## 🧹 Pulizia Finale
```bash
kubectl delete -f primo-pod.yaml
kubectl config set-context --current --namespace=default
kubectl delete namespace lab00-sandbox
```
