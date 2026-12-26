# Modulo 03: Kubernetes Networking — CNI, Services, CoreDNS, Ingress e Gateway API

> **Obiettivo per il System Designer**: In Docker su singolo nodo i container usano porte mappate con NAT (`-p 8080:80`). Su un cluster di 100 server, il port mapping con NAT su ogni nodo è un incubo di conflitti di porte. Kubernetes adotta un modello radicalmente diverso: il modello **Flat Network "IP-per-Pod"** tramite plugin **CNI**, accoppiato a IP virtuali stabili (**Services**), Service Discovery DNS (**CoreDNS**) e routing L7 (**Ingress / Gateway API**).

---

## 1. I 3 Assiomi del Modello di Rete Kubernetes e la CNI

Kubernetes impone **3 regole fondamentali** che ogni rete cluster deve soddisfare:
1. **Ogni Pod ottiene il proprio indirizzo IP unico nel cluster** (condiviso da tutti i container dentro quel Pod).
2. **Qualsiasi Pod può comunicare direttamente con qualsiasi altro Pod** su qualsiasi nodo del cluster usando quell'IP **senza NAT** (il Pod A vede come IP sorgente il vero IP del Pod B!).
3. **Qualsiasi Agente su un Nodo (`kubelet`) può comunicare con tutti i Pod** su quel nodo.

### Chi realizza questa rete cross-node? La CNI (Container Network Interface)
Kubernetes non implementa da solo la rete tra nodi: delega a un plugin **CNI** installato come `DaemonSet`:

| Plugin CNI | Come funziona sotto il cofano | Quando sceglierlo (Lente del System Designer) |
| :--- | :--- | :--- |
| **Flannel** | Crea una semplice rete Overlay Layer-3 incapsulata in pacchetti UDP **VXLAN** tra i nodi. | Semplice e leggero per piccoli cluster o lab, ma **NON supporta le `NetworkPolicy`** (nessun firewall tra Pod!). |
| **Calico** | Usa routing **BGP Layer-3 puro** (senza overhead VXLAN se i nodi sono sulla stessa rete L2) o IP-in-IP/VXLAN + `iptables`/`eBPF` per la sicurezza. | **Standard enterprise storico**: altissime prestazioni e supporto avanzato alle `NetworkPolicy`. |
| **Cilium (eBPF)** | Sostituisce completamente `iptables` e `kube-proxy` iniettando bytecode **eBPF direttamente nel kernel Linux** a livello socket/XDP! | **Lo stato dell'arte Cloud-Native moderno**: throughput elevatissimo, `NetworkPolicy` fino al Layer-7 (filtra per metodo HTTP/path/gRPC!), osservabilità **Hubble** e crittografia WireGuard trasparente. |

---

## 2. Perché Servono i `Services`? L'Astrazione dell'IP Stabile (L4 Load Balancing)

I Pod sono **mortali ed effimeri**: ogni volta che fai un nuovo deploy o che un Pod muore e viene ricreato da un `Deployment`, il nuovo Pod nasce con un **indirizzo IP completamente diverso**!
Se il frontend chiamasse direttamente l'IP del Pod backend (`10.244.2.18`), al primo deploy il sistema smetterebbe di funzionare.

Un **`Service`** risolve questo problema creando:
1. Un **Indirizzo IP Virtuale Stabile (`ClusterIP`)** e un **Nome DNS fisso** che non cambiano mai per tutta la vita del servizio.
2. Un **Load Balancer L4 distribuito** nel kernel di ogni nodo che seleziona dinamicamente tutti i Pod `Ready` che corrispondono al `selector` di etichette (`app: orders-api`).

```mermaid
flowchart LR
    ClientPod["Pod Client\n(chiama http://orders-svc:80)"] --> CoreDNS["1. CoreDNS\nRisolve 'orders-svc' ->\nClusterIP 10.96.45.12"]
    ClientPod == "2. Pacchetto TCP verso\n10.96.45.12:80" ==> Kernel["Kernel del Nodo Client\n(kube-proxy IPVS / Cilium eBPF)\nLoad Balancing Round-Robin\nsugli EndpointSlices Ready"]
    
    Kernel == "DNAT -> 10.244.1.10:8000" ==> Pod1["🟢 Pod orders-api #1\n(Node 1 - Ready ✅)"]
    Kernel == "DNAT -> 10.244.2.55:8000" ==> Pod2["🟢 Pod orders-api #2\n(Node 2 - Ready ✅)"]
    Kernel -. "Escluso perché\nreadinessProbe fallita!" .-> Pod3["🔴 Pod orders-api #3\n(Node 3 - NotReady ❌)"]
```

---

## 3. I 4 Tipi di `Service` (+ `Headless Service`): Matrice Decisionale

| Tipo di Service | Visibilità | Come funziona | Quando usarlo nel System Design |
| :--- | :--- | :--- | :--- |
| **`ClusterIP`** *(Default)* | **Solo Interna al Cluster** | Assegna un IP virtuale interno (es. `10.96.x.x`) raggiungibile solo dagli altri Pod del cluster. | **Il 90% dei tuoi microservizi**: API backend interne, cache Redis, code RabbitMQ, servizi che ricevono traffico solo dall'Ingress Gateway. |
| **`NodePort`** | **Esterna** su `<Qualsiasi_Node_IP>:<30000-32767>` | Apre una porta statica nel range `30000-32767` su **tutti i Worker Nodes** del cluster e inoltra il traffico al `ClusterIP`. | Test rapidi, integrazione con un Load Balancer hardware on-premise esterno, mai da esporre direttamente agli utenti finali in produzione. |
| **`LoadBalancer`** | **Esterna tramite Cloud Provider** (AWS NLB/ALB, GCP, MetalLB) | Estende `NodePort` chiedendo automaticamente via API al Cloud Provider di provisionare un Load Balancer pubblico con IP dedicato. | Esporre **un singolo Ingress Controller / API Gateway** (altrimenti usare 50 Service `LoadBalancer` per 50 microservizi ti costerebbe 50 Load Balancer cloud fatturati separatamente!). |
| **`Headless Service`** (`clusterIP: None`) | **Solo Interna (Accesso diretto ai singoli Pod)** | Non assegna alcun IP virtuale di load balancing! Quando interroghi il DNS del Service, **CoreDNS restituisce direttamente gli IP individuali dei singoli Pod** (e crea record DNS dedicati `db-0.db-svc`, `db-1.db-svc`). | **Obbligatorio per gli `StatefulSet`** (database clustered dove il client deve distinguere il nodo Primary `db-0` dalle Read Replicas `db-1` e `db-2`!). |

---

## 4. Service Discovery con CoreDNS: L'Anatomia del FQDN

Ogni Pod ha `/etc/resolv.conf` configurato per interrogare **CoreDNS**, il server DNS interno del cluster.
Ogni `Service` creato in Kubernetes ottiene automaticamente un record DNS completo (**FQDN**):

$$\texttt{<service-name>.\textbf{<namespace>}.svc.cluster.local}$$

* **Se due servizi sono nello STESSO Namespace (`production`)**:
  Basta chiamare il nome breve: `http://orders-service:8000` (grazie ai `search` domains in `/etc/resolv.conf`).
* **Se il servizio si trova in un ALTRO Namespace (`shared-infra`)**:
  Basta aggiungere il nome del namespace: `http://redis-cache.shared-infra:6379` (o il FQDN completo `redis-cache.shared-infra.svc.cluster.local`).

---

## 5. Routing Layer-7 (HTTP/HTTPS): `Ingress` vs `Gateway API`

Un `Service` di tipo `LoadBalancer` lavora a **Layer-4 (TCP/UDP)**: non capisce gli URL HTTP (`/api/users` vs `/api/orders`), non legge gli Host header (`api.miosito.it` vs `app.miosito.it`) e non gestisce certificati TLS Let's Encrypt automatici (`cert-manager`).

Per gestire il traffico HTTP/HTTPS dall'esterno verso decine di microservizi interni usando **un solo indirizzo IP pubblico**, si usa un **Reverse Proxy Layer-7** dentro il cluster (**Ingress Controller** come Nginx, Traefik, Envoy):

```mermaid
flowchart LR
    Internet(("Utenti Internet\nHTTPS :443")) ==> CloudLB["Unico Cloud LoadBalancer\n(1 solo IP Pubblico)"]
    CloudLB ==> IngressPod["Ingress Controller / Gateway Pod\n(Nginx / Envoy / Traefik)\nTerminazione TLS & Routing L7"]

    IngressPod -- "Host: api.shop.com\nPath: /users/*" --> SvcUsers["Service: users-svc\n(ClusterIP)"] --> PodU["Pods: users-api"]
    IngressPod -- "Host: api.shop.com\nPath: /orders/*" --> SvcOrders["Service: orders-svc\n(ClusterIP)"] --> PodO["Pods: orders-api"]
    IngressPod -- "Host: www.shop.com\nPath: /*" --> SvcWeb["Service: frontend-svc\n(ClusterIP)"] --> PodW["Pods: web-ui"]
```

### Esempio di Manifesto `Ingress` con TLS
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ecommerce-ingress
  namespace: production
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  ingressClassName: nginx
  tls:
    - hosts:
        - api.shop.com
      secretName: api-shop-tls-cert
  rules:
    - host: api.shop.com
      http:
        paths:
          - path: /orders
            pathType: Prefix
            backend:
              service:
                name: orders-svc
                port:
                  number: 8000
          - path: /users
            pathType: Prefix
            backend:
              service:
                name: users-svc
                port:
                  number: 8000
```

> [!NOTE]
> **L'Evoluzione Moderna: Da `Ingress` alla `Gateway API`**
> L'oggetto `Ingress` storico è semplice ma limitato (richiede decine di `annotations` proprietarie diverse tra Nginx, Traefik o AWS ALB per fare canary traffic splitting, header manipulation o mTLS).
> La nuova specifica ufficiale **`Gateway API`** di Kubernetes separa i ruoli organizzativi in oggetti distinti e tipizzati:
> * **`GatewayClass` & `Gateway`** (gestiti dal team Platform/Infra: definiscono le porte, gli IP e i certificati TLS).
> * **`HTTPRoute` / `GRPCRoute`** (gestiti dai singoli team di sviluppo: definiscono le rotte dei propri microservizi, i pesi Canary `90% v1 / 10% v2`, i retry e gli header, senza bisogno di annotations proprietarie!).
