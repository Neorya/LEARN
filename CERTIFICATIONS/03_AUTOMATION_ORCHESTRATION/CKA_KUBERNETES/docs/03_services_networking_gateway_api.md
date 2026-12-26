# Capitolo 03 — Services, Networking, CoreDNS, Ingress, Gateway API & NetworkPolicy

> **Peso Ufficiale d'Esame (Dominio 3 — Services & Networking): 20%**

---

## 1. Modello di Rete Kubernetes, CNI e `kube-proxy`

### 1.1 I 3 Assiomi del Networking Kubernetes
1. Ogni Pod riceve un proprio **IP univoco** e ruotabile all'interno del cluster.
2. Tutti i Pod possono comunicare con tutti gli altri Pod su qualsiasi nodo **senza NAT** (salvo restrizioni di `NetworkPolicy`).
3. Gli agenti su un nodo (es. `kubelet`) possono comunicare con tutti i Pod su quel nodo.

### 1.2 Plugin CNI (Container Network Interface)

`kubelet` invoca i binari CNI (`/opt/cni/bin`) leggendo le configurazioni in `/etc/cni/net.d/` per collegare il network namespace del Pod alla rete del cluster.
- **Flannel**: semplice overlay VXLAN; **NON supporta `NetworkPolicy`**.
- **Calico**: supporta BGP routing (senza overlay) o IP-in-IP/VXLAN; pieno supporto a `NetworkPolicy` (anche GlobalNetworkPolicy).
- **Cilium**: basato su **eBPF** direttamente nel kernel Linux; alte prestazioni, osservabilità L3–L7 (Hubble), pieno supporto `NetworkPolicy`, Gateway API e sostituzione di `kube-proxy`.

### 1.3 `kube-proxy` (iptables vs IPVS)
- **`iptables` mode** (storico default): crea catene di regole sequenziali `O(n)` per ogni Service/Endpoint; load balancing casuale.
- **`IPVS` mode**: usa hash table kernel `O(1)` per migliaia di Service; supporta algoritmi di bilanciamento (`rr`, `lc`, `sh`).

---

## 2. Services, `Endpoints` e `EndpointSlices`

Un `Service` fornisce un IP virtuale stabile (`ClusterIP`) e un nome DNS davanti a un insieme dinamico di Pod selezionati tramite `spec.selector`.

| Tipo di Service | Scope / Accesso | Dettagli Chiave |
| :--- | :--- | :--- |
| **`ClusterIP`** (default) | Solo interno al cluster | Assegna un IP virtuale dal `--service-cluster-ip-range`. |
| **`NodePort`** | Esterno su `<NodeIP>:<NodePort>` | Espone una porta tra **`30000–32767`** su **tutti** i nodi del cluster (crea automaticamente anche un `ClusterIP`). |
| **`LoadBalancer`** | Esterno tramite Cloud LB | Crea un Load Balancer cloud (o MetalLB on-prem) che inoltra traffico al `NodePort`/`ClusterIP`. |
| **`ExternalName`** | Alias DNS (CNAME) | Mappa il Service a un nome DNS esterno (`externalName: db.example.com`) senza `selector` né `ClusterIP`. |
| **Headless (`clusterIP: None`)** | Discovery diretto dei Pod | Nessun IP virtuale né load balancing; CoreDNS restituisce direttamente i record `A` di tutti i Pod (usato dagli `StatefulSet`). |

### 2.1 Comandi Imperativi Veloci per Services

```bash
# Esporre un Deployment come ClusterIP
kubectl expose deployment web --name=web-svc --port=80 --target-port=8080 --type=ClusterIP

# Esporre come NodePort
kubectl expose deployment web --name=web-np --port=80 --target-port=8080 --type=NodePort

# Creare un Service ClusterIP da zero senza selettore (dry-run per editare selector/nodePort)
kubectl create service nodeport my-svc --tcp=80:8080 --node-port=30080 $do > svc.yaml

# Verifica SEMPRE che il Service abbia popolato gli Endpoints / EndpointSlices!
kubectl get endpoints web-svc
kubectl get endpointslices -l kubernetes.io/service-name=web-svc
```

> **Nota Interna**: `port` è la porta esposta dal Service; `targetPort` è la porta su cui ascolta il container nel Pod (può essere un numero o il *nome* di una `containerPort`); `nodePort` è la porta sull'host (30000–32767).

---

## 3. CoreDNS e Risoluzione DNS Interna

CoreDNS gira come Deployment (`coredns`) nel namespace `kube-system`, esposto dal Service `kube-dns` (di solito `10.96.0.10:53` UDP/TCP).

### 3.1 Formato dei Record DNS
- **Service**: `<service-name>.<namespace>.svc.cluster.local`
  - Esempio: `db-svc.prod.svc.cluster.local`
  - Nello stesso namespace basta `db-svc`; da un altro namespace basta `db-svc.prod` (grazie a `search` e `ndots:5` in `/etc/resolv.conf` del Pod).
- **Pod**: `<pod-ip-con-trattini>.<namespace>.pod.cluster.local`
  - Esempio per IP `10.244.1.15` in `default`: `10-244-1-15.default.pod.cluster.local`.
- **StatefulSet Pod (Headless Service)**: `<pod-name>.<headless-svc>.<namespace>.svc.cluster.local`.

### 3.2 Configurazione CoreDNS (`ConfigMap coredns`)

```bash
kubectl -n kube-system get configmap coredns -o yaml
```
Contiene il `Corefile` (con plugin `kubernetes cluster.local`, `forward . /etc/resolv.conf`, `cache 30`, `loop`, `reload`). Se modifichi il Corefile, CoreDNS ricarica la config entro ~30s o puoi forzare `kubectl -n kube-system rollout restart deploy coredns`.

---

## 4. Ingress (Routing HTTP/HTTPS L7 Tradizionale)

Un **Ingress** espone rotte HTTP/HTTPS dall'esterno verso Service interni basandosi su **host** e **path**. Richiede un **Ingress Controller** (es. `ingress-nginx`, Traefik, HAProxy) e una **`IngressClass`**.

### 4.1 `pathType` in Ingress (`networking.k8s.io/v1`)
- **`Prefix`**: matcha per prefisso di segmento URL (es. `/api` matcha `/api` e `/api/v1`, ma NON `/apiv2`).
- **`Exact`**: matcha solo la stringa esatta (case-sensitive).
- **`ImplementationSpecific`**: delegato all'Ingress Controller.

### 4.2 Comando Imperativo e Manifest YAML Completo (Host + Path + TLS)

```bash
# Creazione imperativa velocissima all'esame!
kubectl create ingress app-ing \
  --class=nginx \
  --rule="shop.example.com/pay=pay-svc:8080,tls=shop-tls" \
  --rule="shop.example.com/cart=cart-svc:80,tls=shop-tls" \
  $do > ingress.yaml
```

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop-ingress
  namespace: prod
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - shop.example.com
    secretName: shop-tls       # Secret di tipo kubernetes.io/tls nel namespace prod
  rules:
  - host: shop.example.com
    http:
      paths:
      - path: /pay
        pathType: Prefix
        backend:
          service:
            name: pay-svc
            port:
              number: 8080
      - path: /cart
        pathType: Prefix
        backend:
          service:
            name: cart-svc
            port:
              number: 80
```

---

## 5. Gateway API (Nuovo Obiettivo Chiave CKA 2025/2026!)

La **Gateway API** (`gateway.networking.k8s.io/v1`) è il successore moderno, role-oriented ed estensibile di Ingress. Supera i limiti delle annotazioni proprietarie degli Ingress Controller introducendo risorse tipizzate e separazione dei ruoli:

```
[Infrastructure Provider] ---> GatewayClass (es. nginx, cilium, envoy)
                                    |
[Cluster Operator]        ---> Gateway (listeners: HTTP :80, HTTPS :443 + TLS)
                                    |
[Application Developer]   ---> HTTPRoute / TCPRoute / GRPCRoute (rules, weights, headers)
                                    |
                               Service (backendRefs)
```

### 5.1 Confronto Rapido: Ingress vs Gateway API

| Funzionalità | Ingress (`networking.k8s.io/v1`) | Gateway API (`gateway.networking.k8s.io/v1`) |
| :--- | :--- | :--- |
| **Separazione ruoli** | Unica risorsa `Ingress` per tutto | `GatewayClass` → `Gateway` → `HTTPRoute` |
| **Traffic Splitting (Canary)** | Solo tramite annotazioni vendor-specific | Nativo (`backendRefs[].weight`) |
| **Header / Query matching** | Solo annotazioni | Nativo (`matches[].headers`, `queryParams`) |
| **Cross-namespace backend** | Non supportato nativamente | Nativo e sicuro tramite **`ReferenceGrant`** |
| **Protocolli** | Solo HTTP/HTTPS | HTTP, HTTPS, gRPC, TCP, TLS, UDP |

### 5.2 Manifest Completi: Migrazione da Ingress a Gateway API (TLS + Canary + Cross-Namespace)

```yaml
# 1. GatewayClass (di solito già preinstallata dal controller, es. envoy/nginx/cilium)
apiVersion: gateway.networking.k8s.io/v1
kind: GatewayClass
metadata:
  name: nginx-gw-class
spec:
  controllerName: gateway.nginx.org/nginx-gateway-controller
---
# 2. Gateway (gestito dal Cluster Operator: definisce porte, hostname e TLS)
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: main-gateway
  namespace: prod
spec:
  gatewayClassName: nginx-gw-class
  listeners:
  - name: https-web
    protocol: HTTPS
    port: 443
    hostname: "app.example.com"
    tls:
      mode: Terminate
      certificateRefs:
      - kind: Secret
        name: app-tls-secret
    allowedRoutes:
      namespaces:
        from: Same          # Oppure "All" o "Selector"
---
# 3. HTTPRoute (gestito dal Developer: path routing + canary 80/20)
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: app-route
  namespace: prod
spec:
  parentRefs:
  - name: main-gateway
    namespace: prod
  hostnames:
  - "app.example.com"
  rules:
  - matches:
    - path:
        type: PathPrefix
        value: /api
    backendRefs:
    - name: api-v1-svc
      port: 8080
      weight: 80
    - name: api-v2-svc
      port: 8080
      weight: 20
  - matches:
    - path:
        type: Exact
        value: /health
    backendRefs:
    - name: health-svc
      port: 80
```

### 5.3 Cross-Namespace Routing con `ReferenceGrant`

Se una `HTTPRoute` nel namespace `frontend` vuole puntare a un `Service` nel namespace `backend`, il namespace `backend` deve autorizzarlo esplicitamente tramite un `ReferenceGrant`:

```yaml
apiVersion: gateway.networking.k8s.io/v1beta1
kind: ReferenceGrant
metadata:
  name: allow-frontend-to-backend
  namespace: backend
spec:
  from:
  - group: gateway.networking.k8s.io
    kind: HTTPRoute
    namespace: frontend
  to:
  - group: ""
    kind: Service
    name: backend-api-svc   # Opzionale: se omesso consente tutti i Service in backend
```

Comandi di verifica Gateway API:
```bash
kubectl get gatewayclass,gateway,httproute -A
kubectl describe gateway main-gateway -n prod
kubectl describe httproute app-route -n prod   # Controlla Status -> Parents -> Conditions: Accepted & ResolvedRefs!
```

---

## 6. NetworkPolicy (Firewall L3/L4 tra Pod)

Le `NetworkPolicy` (`networking.k8s.io/v1`) sono **namespace-scoped** e **additive** (unione logica di tutte le policy che selezionano un Pod).
- Per default, in assenza di NetworkPolicy, **tutto il traffico è consentito**.
- Appena una NetworkPolicy seleziona un Pod e dichiara `policyTypes: [Ingress]`, **tutto l'Ingress non esplicitamente permesso viene bloccato** (stesso discorso per `Egress`).
- Sono **stateful**: se consenti una richiesta in ingresso, la risposta è automaticamente consentita.

### 6.1 Default Deny All (Ingress + Egress)

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: prod
spec:
  podSelector: {}          # Seleziona TUTTI i Pod nel namespace prod
  policyTypes:
  - Ingress
  - Egress
```

### 6.2 Trappola Critica: Lista `- from:` (OR) vs Blocco Unico (AND)

**CASO A — AND logico** (un solo trattino `-`: traffico ammesso SOLO dai Pod con label `role: frontend` **E** che si trovano in un namespace con label `env: web`):
```yaml
ingress:
- from:
  - namespaceSelector:
      matchLabels:
        env: web
    podSelector:           # <--- SENZA trattino: AND con namespaceSelector!
      matchLabels:
        role: frontend
```

**CASO B — OR logico** (due trattini `-`: traffico ammesso da QUALSIASI Pod nei namespace `env: web` **OPPURE** da Pod `role: frontend` nello stesso namespace della policy):
```yaml
ingress:
- from:
  - namespaceSelector:
      matchLabels:
        env: web
  - podSelector:           # <--- CON trattino: OR! (Completamente diverso!)
      matchLabels:
        role: frontend
```

### 6.3 Policy Completa: Ingress da Frontend + Egress verso DB e DNS (Porta 53!)

> **REGOLA D'ORO EGRESS**: Ogni volta che limiti l'`Egress` di un Pod, se quel Pod deve risolvere nomi DNS (es. `db-svc`), **DEVI consentire esplicitamente la porta `53/UDP` e `53/TCP`**!

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: api-netpol
  namespace: prod
spec:
  podSelector:
    matchLabels:
      app: api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: frontend
    ports:
    - protocol: TCP
      port: 8080
  egress:
  # 1. Consenti traffico verso il database su porta 5432
  - to:
    - podSelector:
        matchLabels:
          app: postgres
    ports:
    - protocol: TCP
      port: 5432
  # 2. Consenti risoluzione DNS verso CoreDNS (UDP e TCP 53)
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

---

## 7. Trappole d'Esame (Dominio 3)

1. **`NetworkPolicy` — Dimenticare DNS (porta 53 UDP/TCP) nelle policy Egress**: Il tuo Pod riesce a pingare l'IP del DB ma fallisce `curl http://db-svc:5432` con timeout DNS.
2. **`NetworkPolicy` — Confondere AND e OR tra `namespaceSelector` e `podSelector`**: Ricontrolla sempre l'indentazione del trattino `-`! Inoltre ricorda che Kubernetes assegna automaticamente a ogni namespace la label `kubernetes.io/metadata.name: <nome-ns>`.
3. **Gateway API — `HTTPRoute` non attaccata (`Accepted: False`)**: Controlla `allowedRoutes.namespaces.from` nel `Gateway` e assicurati che il `hostname` dell'`HTTPRoute` corrisponda al `hostname` del listener nel `Gateway`.
4. **Ingress — Dimenticare `ingressClassName`**: Se nel cluster non c'è una `IngressClass` marcata come default, l'Ingress senza `ingressClassName` verrà ignorato dal controller (nessun indirizzo assegnato).
5. **Service `targetPort` vs `port`**: `targetPort` deve corrispondere alla porta reale su cui il processo nel container è in ascolto (non alla porta del Service). Verifica con `kubectl get ep <svc>`.
