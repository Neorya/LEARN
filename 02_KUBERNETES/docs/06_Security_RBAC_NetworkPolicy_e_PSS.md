# Modulo 06: Security Hardening in Kubernetes — RBAC, Pod Security Standards e `NetworkPolicy`

> **Obiettivo per il System Designer**: Di default, un cluster Kubernetes appena installato è progettato per la **massima apertura**:
> 1. **Qualsiasi Pod in qualsiasi Namespace può aprire connessioni TCP verso qualsiasi altro Pod** in qualsiasi altro Namespace (nessun isolamento di rete!).
> 2. Ogni Pod riceve automaticamente montato un token **`ServiceAccount`** per parlare con l'API Server.
> 3. I container possono girare come `root` se non bloccati da una policy.
>
> In questo modulo blindiamo l'architettura sui 3 pilastri della sicurezza Kubernetes (**4C of Cloud-Native Security**: *Cloud -> Cluster -> Container -> Code*).

---

## 1. Identità e Autorizzazione: `ServiceAccount` e RBAC (Role-Based Access Control)

In Kubernetes esistono due tipi di identità:
* **Users (Umani)**: Sviluppatori e SRE autenticati tramite certificati X.509 o token OIDC aziendali (Okta, Google, Azure AD).
* **`ServiceAccounts` (Macchine / Pod)**: Identità create dentro Kubernetes (`kind: ServiceAccount`) e assegnate ai Pod (`spec.serviceAccountName`).

### La Regola del Minimo Privilegio con RBAC
L'autorizzazione **RBAC** si basa su **4 oggetti** accoppiati a due a due:

```mermaid
flowchart LR
    subgraph Scope_NS["1. Permessi Limitati a UN Singolo Namespace"]
        SA1["ServiceAccount:\norders-api-sa\n(ns: production)"]
        RB1["RoleBinding:\nbind-orders-reader\n(ns: production)"]
        R1["Role:\nconfigmap-reader\nresources: ['configmaps']\nverbs: ['get', 'list']"]
        SA1 --- RB1 --> R1
    end

    subgraph Scope_Cluster["2. Permessi Globali su TUTTO il Cluster"]
        SA2["ServiceAccount:\nprometheus-sa\n(ns: monitoring)"]
        CRB["ClusterRoleBinding:\nbind-prom-global"]
        CR["ClusterRole:\nmetrics-scraper\nresources: ['nodes', 'pods']\nverbs: ['get', 'list', 'watch']"]
        SA2 --- CRB --> CR
    end
```

* **`Role` + `RoleBinding`**: Concede permessi **esclusivamente dentro un singolo Namespace**.
* **`ClusterRole` + `ClusterRoleBinding`**: Concede permessi **su tutti i Namespace** o su risorse cluster-wide (come `Nodes` o `PersistentVolumes`).

> [!SECURITY]
> **Hardening Obbligatorio del `ServiceAccount` nei Pod Applicativi**:
> Il 99% dei normali microservizi web (es. `orders-api`, `nginx`, `redis`) **non ha alcun bisogno di chiamare l'API Server di Kubernetes**!
> Eppure, di default, Kubernetes monta in ogni Pod il token JWT del `ServiceAccount` `default` in `/var/run/secrets/kubernetes.io/serviceaccount/token`. Se un attaccante compromette il Pod, usa subito quel token per interrogare `kube-apiserver`!
> * **Fix**: Disabilita sempre il montaggio automatico del token nei Pod che non sono Operator/Controller:
>   ```yaml
>   spec:
>     automountServiceAccountToken: false
>   ```

---

## 2. Sicurezza del Container e del Pod: `securityContext` e Pod Security Standards (PSS)

Come applichiamo in Kubernetes tutti i principi di hardening del kernel Linux che abbiamo imparato nel Modulo 07 di Docker (`non-root`, `read_only`, `cap_drop: ALL`, `seccomp`)? Tramite il blocco **`securityContext`** (a livello di Pod e a livello di Container):

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: hardened-api
spec:
  automountServiceAccountToken: false
  # 1. SecurityContext a livello di POD (vale per tutti i container e i volumi!)
  securityContext:
    runAsNonRoot: true
    runAsUser: 10001
    runAsGroup: 10001
    fsGroup: 10001                # Kubernetes imposta automaticamente GID 10001 sui volumi PVC montati!
    seccompProfile:
      type: RuntimeDefault        # Attiva il filtro Seccomp delle syscall del kernel!

  containers:
    - name: api
      image: myorg/api:1.4.0
      # 2. SecurityContext a livello di singolo CONTAINER
      securityContext:
        allowPrivilegeEscalation: false   # Equivalente a no-new-privileges:true in Docker!
        readOnlyRootFilesystem: true      # Equivalente a --read-only in Docker!
        capabilities:
          drop: ["ALL"]                   # Equivalente a --cap-drop=ALL!
      volumeMounts:
        - name: tmp-vol
          mountPath: /tmp
  volumes:
    - name: tmp-vol
      emptyDir:
        medium: Memory                    # Equivalente a tmpfs in RAM!
        sizeLimit: 32Mi
```

> [!TIP]
> **La magia di `fsGroup: 10001`**:
> Ricordi nel corso Docker quanto era scomodo risolvere i permessi `UID/GID` quando montavi un volume nuovo su un container non-root?
> In Kubernetes basta aggiungere **`fsGroup: 10001`** nel `securityContext` del Pod: il `kubelet` cambia automaticamente il gruppo proprietario del volume `PVC` montato in `10001` prima di avviare il container!

### Imporre lo Standard a Livello di Namespace: Pod Security Admission (`PSS`)
Per impedire a chiunque di distribuire un Pod non sicuro, basta aggiungere una **Label nativa** al Namespace per attivare il profilo **`restricted`** del Pod Security Admission Controller integrato nell'API Server:
```bash
kubectl label namespace production pod-security.kubernetes.io/enforce=restricted
```
Qualsiasi `Deployment` o `Pod` che non rispetti i requisiti `restricted` (`runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `drop: ["ALL"]`, `seccompProfile`) verrà **rifiutato immediatamente dall'API Server**!

---

## 3. Segmentazione di Rete Zero-Trust: `NetworkPolicy` (Il Firewall L3/L4 dei Pod)

> **Regola fondamentale**: In Kubernetes, **finché non crei almeno una `NetworkPolicy` in un Namespace, TUTTO il traffico in entrata (Ingress) e in uscita (Egress) da e verso qualsiasi Pod del cluster è PERMESSO!**
> Non appena una `NetworkPolicy` seleziona un Pod (`podSelector`), quel Pod passa in modalità **Whitelist**: tutto ciò che non è esplicitamente permesso dalle policy viene **bloccato (DROP)** dal plugin CNI (Calico / Cilium)!

### Il Pattern Architetturale in 2 Passi per Blindare un Namespace di Produzione

#### Passo 1: Applica la Policy "Default Deny All" sul Namespace
Questa policy seleziona **tutti i Pod** del namespace (`podSelector: {}`) e non elenca alcuna regola di permesso, bloccando quindi ogni connessione non autorizzata in entrata e in uscita:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: production
spec:
  podSelector: {}                 # {} = Seleziona TUTTI i Pod nel namespace "production"
  policyTypes:
    - Ingress
    - Egress
```

#### Passo 2: Apri Solo i Canali Strettamente Necessari (Micro-Segmentation)
Ad esempio, permettiamo al database **`postgres`** (`role: db`) di ricevere connessioni sulla porta `5432` **esclusivamente** dai Pod che hanno l'etichetta **`app: orders-api`** nello stesso namespace:

```mermaid
flowchart LR
    Attacker["🔴 Pod Compromesso\n(app: frontend-ui)"] -- "TCP :5432\n❌ DROP by CNI!" --> PG[("Pod: postgres\n(role: db)")]
    API["🟢 Pod Autorizzato\n(app: orders-api)"] == "TCP :5432\n✅ ALLOW!" ==> PG
```

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-api-to-postgres
  namespace: production
spec:
  podSelector:
    matchLabels:
      role: db                    # Questa regola protegge i Pod "role: db"
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: orders-api     # Solo i Pod con label "app: orders-api" possono entrare...
      ports:
        - protocol: TCP
          port: 5432              # ...e SOLO sulla porta TCP 5432!
```

> [!WARNING]
> **La Trappola di CoreDNS (Porta `53` UDP/TCP) quando blocchi `Egress`!**
> Se attivi una `NetworkPolicy` che blocca il traffico in uscita (`policyTypes: [Egress]`), ricorda che i tuoi Pod devono poter interrogare **CoreDNS** (`kube-dns` nel namespace `kube-system` sulla porta `53` UDP/TCP) per risolvere i nomi dei servizi! Se non aggiungi una regola `egress` che permette la porta `53` verso `kube-system`, nessun Pod riuscirà più a risolvere i nomi DNS!
