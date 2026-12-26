# Modulo 00: Guida Completa ai Comandi `kubectl` e ai Manifest YAML Base

> **Obiettivo del Modulo**: Costruire fondamenta solide sull'utilizzo quotidiano di Kubernetes: capire la filosofia **Dichiarativa ("Stato Desiderato")** rispetto a quella Imperativa, imparare la struttura universale dei 4 campi di ogni file YAML di Kubernetes (`apiVersion`, `kind`, `metadata`, `spec`) e padroneggiare tutti i comandi fondamentali della CLI **`kubectl`**.

---

## 1. Il Modello Mentale di Kubernetes: Imperativo vs Dichiarativo

Quando usi Docker da riga di comando (`docker run -d -p 8080:80 nginx`), stai dando un ordine **Imperativo**: *"Avvia adesso questo container"*. Se 3 ore dopo quel container o quel server muore, nessuno lo ricrea su un altro server.

In **Kubernetes**, invece, lavori in modo **Dichiarativo**:
1. Scrivi in un file **YAML** il tuo **Stato Desiderato (*Desired State*)**: *"Voglio che nel cluster ci siano sempre 3 repliche del servizio `orders-api` con versione `1.4.0` e 512MB di RAM ciascuna"*.
2. Invii il file all'API Server di Kubernetes con **`kubectl apply -f deployment.yaml`**.
3. Kubernetes confronta continuamente lo **Stato Attuale (*Current State*)** con il tuo **Stato Desiderato**: se una replica muore (stato attuale = 2, desiderato = 3), Kubernetes crea automaticamente una nuova replica in pochi millisecondi!

```mermaid
flowchart LR
    Dev["Sviluppatore / GitOps\n(File YAML)"] == "kubectl apply -f" ==> APIServer["Kubernetes API Server\n(Salva Desired State in etcd)"]
    APIServer <== "Controlla ogni secondo:\nDesired State (3) == Current State (2)?" ==> Controller["Control Loop\n(ReplicaSet / Deployment Controller)"]
    Controller == "Avvia 1 nuovo Pod!" ==> Cluster["Worker Nodes\n(Ora Current State = 3 ✅)"]
```

---

## 2. L'Anatomia Universale di Qualsiasi File YAML di Kubernetes

Che tu stia creando un semplice `Pod`, un `Deployment`, un `Service`, una `NetworkPolicy` o un `Ingress`, **ogni singolo oggetto in Kubernetes ha sempre gli stessi 4 campi radice obbligatori**:

```yaml
# 1. Quale gruppo e versione dell'API di Kubernetes stiamo usando?
apiVersion: apps/v1

# 2. Che tipo di oggetto vogliamo creare? (Pod, Deployment, Service, ConfigMap...)
kind: Deployment

# 3. Come si chiama questo oggetto, in quale Namespace vive e quali etichette (labels) ha?
metadata:
  name: orders-api
  namespace: production
  labels:
    app: orders
    tier: backend

# 4. Qual è lo STATO DESIDERATO specifico di questo oggetto?
spec:
  replicas: 3
  selector:
    matchLabels:
      app: orders
  template:
    metadata:
      labels:
        app: orders
    spec:
      containers:
        - name: api
          image: myorg/orders-api:1.4.0
          ports:
            - containerPort: 8000
```

> [!TIP]
> **Il comando segreto quando non ricordi i campi YAML: `kubectl explain`!**
> Non serve imparare a memoria tutta la documentazione YAML: Kubernetes ha un manuale interattivo integrato nella CLI!
> Prova in qualsiasi momento:
> * `kubectl explain pod.spec.containers` (mostra tutti i campi accettati dentro `containers`)
> * `kubectl explain deployment.spec.strategy --recursive` (mostra l'intero albero dei campi!)
> * `kubectl api-resources` (elenca tutti i `kind` e le rispettive `apiVersion` e abbreviazioni come `po`, `svc`, `deploy`, `sts`, `cm`, `ns`, `netpol`).

---

## 3. Labels, Selectors e Namespaces: Come Kubernetes Organizza gli Oggetti

In un cluster con 2.000 Pod, come fa un Load Balancer (`Service`) a sapere quali Pod fanno parte del backend dei pagamenti? E come separiamo l'ambiente di `staging` da quello di `production`?

### 3.1 `Namespaces` (Partizionamento Logico / Virtual Clusters)
Un **Namespace** è una cartella logica (un "cluster virtuale") dentro lo stesso cluster fisico.
* Di default Kubernetes ha:
  * `default` (dove finiscono gli oggetti se non specifichi `-n <namespace>`).
  * `kube-system` (dove girano i componenti vitali di Kubernetes: `coredns`, `etcd`, `kube-apiserver`, `calico`/`cilium`).
  * `kube-public` e `kube-node-lease`.
* **Regola d'oro**: In progetti reali non mettere mai le tue applicazioni nel namespace `default`! Crea sempre un namespace dedicato (es. `kubectl create namespace ecommerce-prod`).

### 3.2 `Labels` e `Selectors` (Il "Collante" di Kubernetes)
In Kubernetes gli oggetti **non sono collegati per nome o per indirizzo IP**, ma tramite **Etichette chiave-valore (`labels`)**:
* I Pod portano delle etichette: `labels: { app: orders, env: prod }`.
* Un `Service` o un `Deployment` usa un **`selector`** (`app: orders`) per trovare dinamicamente tutti i Pod che indossano quell'etichetta!

---

## 4. Tutti i Comandi `kubectl` Essenziali per Categoria

### 4.1 Contesto, Cluster e Configurazione (`kubeconfig`)
`kubectl` legge il file `~/.kube/config` per sapere a quale cluster connettersi e con quali credenziali.

| Comando | Cosa fa |
| :--- | :--- |
| **`kubectl config get-contexts`** | Elenca tutti i cluster configurati sul tuo PC (es. `minikube`, `kind-dev`, `aws-prod`). |
| **`kubectl config use-context <nome>`** | Cambia il cluster attivo su cui verranno eseguiti i comandi `kubectl`. |
| **`kubectl config set-context --current --namespace=<ns>`** | Imposta il namespace predefinito così non devi scrivere `-n <ns>` a ogni comando! |
| **`kubectl cluster-info`** / **`kubectl get nodes -o wide`** | Mostra lo stato del Control Plane e l'elenco dei server (Worker Nodes) del cluster con IP, OS e versione kernel. |

### 4.2 Creare, Applicare ed Eliminare Risorse (Il Ciclo Dichiarativo)

| Comando | Cosa fa e perché usarlo |
| :--- | :--- |
| **`kubectl apply -f <file_o_cartella/>`** | **Il comando #1 di Kubernetes**: crea o aggiorna le risorse dichiarate nel file YAML. È **idempotente** (puoi lanciarlo 100 volte e applica solo le modifiche!). |
| **`kubectl diff -f <file.yaml>`** | **Best practice da Senior**: ti mostra esattamente quali righe cambieranno nel cluster *prima* di eseguire `kubectl apply`! |
| **`kubectl delete -f <file.yaml>`** *(o `kubectl delete pod <nome>`)* | Elimina le risorse specificate nel file YAML (o una singola risorsa per tipo e nome). |
| **`kubectl run <nome> --image=<img> --dry-run=client -o yaml > pod.yaml`** | **Trucco di produttività**: non crea nulla nel cluster (`--dry-run=client`), ma genera istantaneamente uno scheletro YAML pulito pronto da modificare! |

### 4.3 Ispezionare e Cercare Risorse (`get` e `describe`)

| Comando | Cosa fa |
| :--- | :--- |
| **`kubectl get pods`** *(o `po`)* | Elenca i Pod nel namespace corrente (aggiungi **`-A`** per vedere *tutti* i namespace del cluster!). |
| **`kubectl get pods -o wide`** | Mostra anche su quale **Nodo fisico/VM** sta girando ogni Pod e qual è il suo **IP interno**. |
| **`kubectl get pods -w`** (`--watch`) | Rimane in ascolto e aggiorna lo schermo in tempo reale man mano che i Pod cambiano stato (`Pending` → `ContainerCreating` → `Running`). |
| **`kubectl get all -n <ns>`** | Mostra in un colpo solo Pod, Services, Deployments, ReplicaSets e StatefulSets del namespace. |
| **`kubectl get pods -l app=orders`** | Filtra solo i Pod che hanno la label `app=orders`. |
| **`kubectl get pod <nome> -o yaml`** | Stampa l'intero manifesto YAML vivo del Pod così come è salvato nel database `etcd` del cluster. |
| **`kubectl describe pod <nome>`** | **Il comando #1 per il Debugging**: mostra tutti i dettagli del Pod e, in fondo, la tabella **`Events`** (perché un Pod è bloccato in `Pending`, `ImagePullBackOff` o `CrashLoopBackOff`). |

### 4.4 Debugging Live: Logs, Shell (`exec`), Port-Forward e Consumi (`top`)

| Comando | Cosa fa |
| :--- | :--- |
| **`kubectl logs -f <pod>`** | Stampa e segue in tempo reale i log del Pod. |
| **`kubectl logs <pod> -c <nome_container>`** | Se un Pod ha più container (es. App + Sidecar), specifica di quale container vuoi leggere i log. |
| **`kubectl logs <pod> --previous`** *(o `-p`)* | **Fondamentale per `CrashLoopBackOff`**: mostra i log dell'istanza *precedente* del container che è appena andata in crash prima del riavvio! |
| **`kubectl exec -it <pod> -- sh`** | Apre una shell interattiva dentro il container del Pod (nota il `--` che separa i flag di `kubectl` dal comando `sh` da eseguire nel container). |
| **`kubectl port-forward pod/<nome> 8080:8000`** *(o `svc/<nome>`)* | Crea un **tunnel sicuro diretto** dalla porta `8080` del tuo PC (`localhost:8080`) alla porta `8000` di un Pod o Service privato nel cluster, senza doverlo esporre su Internet! |
| **`kubectl top nodes`** / **`kubectl top pods`** | Mostra il consumo reale di CPU (in millicores `m`) e RAM (in `Mi`) di ogni nodo e di ogni Pod (richiede `metrics-server`). |

### 4.5 Gestire Aggiornamenti e Rollback (`rollout` & `scale`)

| Comando | Cosa fa |
| :--- | :--- |
| **`kubectl rollout status deployment/<nome>`** | Segue in tempo reale l'avanzamento di un aggiornamento Zero-Downtime finché tutte le nuove repliche non sono pronte. |
| **`kubectl rollout history deployment/<nome>`** | Mostra la cronologia delle revisioni precedenti del Deployment. |
| **`kubectl rollout undo deployment/<nome>`** | **Pulsante di emergenza**: annulla l'ultimo deploy difettoso e riporta istantaneamente il servizio alla versione precedente funzionante! |
| **`kubectl rollout restart deployment/<nome>`** | Riavvia gradualmente tutti i Pod del Deployment uno alla volta senza downtime (utile dopo aver ruotato una configurazione). |
| **`kubectl scale deployment/<nome> --replicas=5`** | Scala immediatamente il numero di Pod a 5 (in produzione preferisci aggiornare `replicas: 5` nel file YAML o usare un `HorizontalPodAutoscaler`). |

---

## 5. Come Creare un Cluster Kubernetes Locale Leggero sul tuo PC

Per eseguire i laboratori di questo corso sul tuo PC Linux (dove hai già Docker installato!) hai due opzioni leggerissime:

1. **Kind (*Kubernetes IN Docker* — Consigliatissimo, avvia un cluster in 15 secondi usando container Docker come "nodi"!)**:
   ```bash
   # Crea un cluster Kubernetes completo dentro un container Docker:
   kind create cluster --name learn-k8s
   # Quando hai finito di studiare, lo elimini in 2 secondi:
   kind delete cluster --name learn-k8s
   ```
2. **Minikube**:
   ```bash
   minikube start --driver=docker
   ```

> 👉 **Prossimo Passo Pratico**: Vai subito nel **[Lab 00 (`labs/lab00-kubectl-e-primo-pod/README.md`)](./labs/lab00-kubectl-e-primo-pod/README.md)** per mettere le mani su `kubectl` e scrivere il tuo primo Pod YAML da zero!
