# Modulo 04: Networking, Service Discovery e Segmentazione Zero-Trust

> **Obiettivo per il System Designer**: Il networking è il sistema nervoso di qualsiasi architettura a microservizi. Un System Designer non collega mai tutti i container a una singola rete piatta ("flat network") e non espone mai le porte dei database sull'host pubblico. In questo modulo esploriamo cosa costruisce il kernel Linux dietro le quinte (`veth`, `bridge`, `iptables`, embedded DNS) e come progettare topologie di rete **Zero-Trust** multi-tier.

---

## 1. Sotto il Cofano del Networking Linux in Docker

Quando avvii due container sulla stessa rete `bridge`, come fanno i pacchetti IP a viaggiare dal Container A al Container B o verso Internet? Non c'è nessuna "magia Docker": Docker programma lo stack di rete nativo del kernel Linux tramite `libnetwork` e **CNI (Container Network Interface)** concepts.

```mermaid
flowchart TB
    subgraph Host["Linux Host Network Namespace (eth0: 192.168.1.50)"]
        direction TB
        
        subgraph NetNS_A["Container A Net Namespace"]
            EthA["eth0\n172.18.0.2/16"]
        end

        subgraph NetNS_B["Container B Net Namespace"]
            EthB["eth0\n172.18.0.3/16"]
        end

        VethA["veth3a91f (Host end)"]
        VethB["veth8b20c (Host end)"]
        Bridge["Linux Virtual Bridge (br-appnet)\nGateway: 172.18.0.1/16"]
        IPTables["iptables / nftables\n- NAT (MASQUERADE in uscita)\n- DNAT (Port Forwarding -p in ingresso)\n- DOCKER-ISOLATION-STAGE (Isolamento tra reti)"]
        PhysNIC["Interfaccia Fisica Host (eth0)\n192.168.1.50"]

        EthA <==>|"veth pair\n(Cavo virtuale nel kernel)"| VethA
        EthB <==>|"veth pair\n(Cavo virtuale nel kernel)"| VethB
        VethA & VethB --- Bridge
        Bridge <--> IPTables
        IPTables <--> PhysNIC
    end
```

### I 4 Componenti del Kernel Coinvolti

1. **Network Namespace (`netns`)**: Ogni container ha la propria interfaccia di loopback (`lo`: `127.0.0.1`), la propria scheda virtuale `eth0`, la propria tabella di routing e il proprio spazio di porte.
   > **Attenzione a `localhost` (`127.0.0.1`)!**
   > Dentro il Container A, `127.0.0.1` si riferisce **esclusivamente al Container A stesso**, MAI al sistema Host e MAI al Container B! Se la tua applicazione dentro il container si mette in ascolto su `127.0.0.1:8000` invece che su `0.0.0.0:8000`, nessun altro container e nemmeno il port mapping `-p 8000:8000` dell'host potrà raggiungerla!
2. **`veth` Pair (Virtual Ethernet Pair)**: È un cavo ethernet virtuale creato nel kernel con due estremità: un capo viene inserito dentro il namespace del container (e rinominato `eth0`), mentre l'altro capo rimane nel namespace dell'host (con un nome tipo `veth3a91f`). Tutto ciò che entra da un capo esce istantaneamente dall'altro.
3. **Linux Bridge (`docker0` o `br-<network_id>`)**: È uno switch L2 virtuale dentro il kernel dell'host a cui vengono collegate tutte le estremità `veth` dei container appartenenti alla stessa rete. I container sullo stesso bridge comunicano direttamente a livello L2/L3 senza passare per il NAT dell'host.
4. **`iptables` / `nftables` (NAT & Port Forwarding)**:
   * **Traffico in uscita (Egress -> Internet)**: Quando il container (`172.18.0.2`) contatta un server esterno, il kernel esegue **Source NAT (`MASQUERADE`)**, sostituendo l'IP privato del container con l'IP dell'host.
   * **Traffico in ingresso (`-p 8080:80`)**: Docker inserisce una regola **`DNAT` (Destination NAT)** nella catena `PREROUTING`/`DOCKER` di `iptables`: qualsiasi pacchetto che arriva sulla porta `8080` dell'host viene riscritto e inoltrato direttamente a `172.18.0.2:80`.

> [!WARNING]
> **La Trappola di Sicurezza di `iptables` e `ufw` / `firewalld`!**
> Quando pubblichi una porta con `-p 5432:5432` (che equivale a `-p 0.0.0.0:5432:5432`), Docker modifica direttamente la catena `PREROUTING` di `iptables`, **scavalcando le regole di blocco predefinite di `ufw` (Uncomplicated Firewall)** su Ubuntu/Debian! Anche se hai fatto `ufw deny 5432`, la porta `5432` del container sarà **esposta a tutto il mondo** sull'IP pubblico del server!
> * **Soluzione 1 (Migliore)**: Non usare **mai** `-p` per i database o servizi interni! I container sulla stessa rete Docker comunicano tra loro **senza bisogno di pubblicare alcuna porta (`-p`) sull'host**.
> * **Soluzione 2**: Se devi accedere a una porta di debug solo dall'host locale (o tramite tunnel SSH), vincolala esplicitamente all'interfaccia di loopback dell'host:
>   `-p 127.0.0.1:5432:5432`!

---

## 2. Service Discovery & il Server DNS Embedded (`127.0.0.11`)

In un sistema distribuito i container sono effimeri: se un container muore e viene ricreato, il suo indirizzo IP interno (`172.18.0.x`) può cambiare. **Hardcodare indirizzi IP nei file di configurazione è un anti-pattern assoluto.**

Come fa il servizio `api-backend` a trovare `postgres-db` o `redis-cache`?

### Differenza Cruciale: Default `docker0` Bridge vs User-Defined Bridge
* **Sul bridge di default (`docker0`)**: **NON c'è risoluzione DNS automatica per nome container!** I container possono pingarsi solo per indirizzo IP (il vecchio flag `--link` è deprecato).
* **Sulle reti User-Defined (`docker network create` o qualsiasi rete creata da Docker Compose)**: Docker inietta in ogni container un `/etc/resolv.conf` che punta a **`127.0.0.11`**, un **Server DNS Embedded** ad alte prestazioni integrato nel Docker Engine!

```
Dentro il container "api-backend":
$ cat /etc/resolv.conf
nameserver 127.0.0.11
options ndots:0

1. L'app chiama: connect("postgres-db:5432")
2. La libreria C interroga il DNS locale del container -> 127.0.0.11:53
3. Il Docker Embedded DNS controlla se "postgres-db" è un container/servizio
   nella STESSA rete condivisa:
   - Se SÌ -> Restituisce immediatamente l'IP interno (es. 172.18.0.4) [Service Discovery!]
   - Se NO -> Inoltra la query DNS ai server DNS esterni dell'Host (es. 8.8.8.8 / CoreDNS)
```

> [!TIP]
> **DNS Round-Robin e Network Aliases**:
> Se in Docker Compose avvii 3 repliche di un servizio (`docker compose up --scale api=3`), una query DNS per il nome `api` verso `127.0.0.11` restituirà un **DNS Record A multiplo (Round-Robin)** con tutti e 3 gli indirizzi IP delle repliche! Un Reverse Proxy come Nginx o Envoy nella stessa rete può così bilanciare il carico sulle repliche interne usando semplicemente il nome DNS del servizio.

---

## 3. I Driver di Rete Docker: Matrice Decisionale

| Network Driver | Isolamento Stack Rete | Latenza / Overhead | Caso d'Uso nel System Design |
| :--- | :--- | :--- | :--- |
| **`bridge` (User-Defined)** | Completo (`netns` dedicato + DNS `127.0.0.11`) | Minimo (~microsecondi per `veth` + bridge) | **Standard per il 95% delle architetture**: microservizi su singolo nodo, isolamento multi-tier (Frontend vs Backend network). |
| **`host` (`--network host`)** | **Nessuno** (condivide direttamente il namespace di rete dell'Host!) | **Zero overhead** (prestazioni bare-metal pure, nessun NAT) | Carichi ad altissimo throughput di rete (>100k req/s), proxy edge (es. Envoy/HAProxy dedicati), o software che deve gestire un range enorme di porte dinamiche (es. server WebRTC/VoIP) o fare network monitoring (`tcpdump`, Prometheus `node-exporter`). |
| **`none` (`--network none`)** | Totale (solo `lo` `127.0.0.1`, nessuna scheda `eth0`) | N/A | **Massima sicurezza (Air-Gapped Containers)**: worker batch che elaborano file sensibili da un volume locale senza dover mai comunicare con la rete, o esecuzione di codice untrusted. |
| **`overlay`** | Multi-Host Virtual Network (incapsulamento **VXLAN** UDP porta `4789`) | Moderato (incapsulamento/decapsulamento VXLAN + eventuale cifratura IPsec) | **Cluster Multi-Nodo** (Docker Swarm): permette a due container su due server fisici diversi di comunicare come se fossero sulla stessa LAN Layer-2 virtuale. |
| **`macvlan` / `ipvlan`** | Il container ottiene un proprio MAC/IP direttamente sulla rete fisica aziendale (VLAN) | Quasi zero (bypassa il bridge Linux e il NAT) | Integrazione con reti enterprise legacy, appliance di rete che devono apparire come dispositivi fisici distinti sul router/switch aziendale. |

---

## 4. Pattern di System Design: Segmentazione di Rete Zero-Trust (DMZ vs Internal Backend)

Immagina un'architettura classica a 3 livelli:
1. **Reverse Proxy / API Gateway (`nginx`)** — esposto a Internet sulla porta `80`/`443`.
2. **Application Server (`api-service`)** — contiene la logica di business.
3. **Database (`postgres`) & Cache (`redis`)** — contengono tutti i dati critici dell'azienda.

### ❌ L'Anti-Pattern: La "Flat Network"
Se metti `nginx`, `api-service`, `postgres` e `redis` tutti sulla stessa rete `default`, nel momento in cui un attaccante trova una vulnerabilità in `nginx` (o in un container frontend statico), dalla shell di `nginx` **può connettersi direttamente a `postgres:5432` e `redis:6379`!** Inoltre, il database ha accesso a Internet in uscita (permettendo una facile *data exfiltration* verso server esterni).

### ✅ Il Pattern Architetturale Corretto: Multi-Network Segmentation + `internal: true`

Un container Docker può essere connesso a **più reti contemporaneamente** (avrà due interfacce virtuali: `eth0` sulla prima rete ed `eth1` sulla seconda!).

```mermaid
flowchart LR
    Internet(("Internet\nUtenti")) == "Porta 443\n(Unica porta pubblicata!)" ==> Nginx

    subgraph Frontend_Net["Rete: frontend_dmz_net (driver: bridge)"]
        Nginx["Nginx Reverse Proxy\n(API Gateway)"]
        API_FE["eth0"]
    end

    subgraph API_Box["Container: api-service (Dual-Homed)"]
        API_FE --- AppProc["Processo API\n:8000"] --- API_BE
    end

    subgraph Backend_Net["Rete: backend_data_net (driver: bridge, internal: true)"]
        API_BE["eth1"]
        PG[("PostgreSQL\n:5432\n(Zero porte sull'host!)")]
        Redis[("Redis\n:6379\n(Zero porte sull'host!)")]
    end

    Nginx -- "http://api-service:8000" --> API_FE
    API_BE -- "postgres:5432" --> PG
    API_BE -- "redis:6379" --> Redis
```

#### Cosa garantisce questa topologia a livello di Kernel Linux:
1. **Isolamento L3 tra `nginx` e `postgres`**: Poiché `nginx` si trova solo su `frontend_dmz_net` e `postgres` si trova solo su `backend_data_net`, il kernel Linux (`DOCKER-ISOLATION-STAGE` in `iptables`) **scarta (DROP)** qualsiasi pacchetto diretto tra `nginx` e `postgres`, e il DNS di `nginx` non risolve nemmeno il nome `postgres`!
2. **`api-service` come unico Bastion/Bridge logico**: Solo `api-service`, essendo collegato a entrambe le reti, può ricevere richieste HTTP da `nginx` su `eth0` e interrogare `postgres`/`redis` su `eth1`.
3. **`internal: true` sulla rete Backend (Zero Data Exfiltration)**: Impostando `internal: true` su `backend_data_net`, Docker **non configura alcun gateway NAT verso Internet** su quella rete. Anche se qualcuno compromettesse il container del database, il database **non può aprire connessioni verso Internet** per esfiltrare i dati!
4. **Superficie d'attacco dell'Host ridotta al minimo**: Solo `nginx` usa `ports: ["443:443"]`. Né `api-service`, né `postgres`, né `redis` pubblicano porte sull'host (`ports:` è assente).

---

## 5. Comandi di Debugging di Rete per System Designer

Quando in produzione un container non riesce a contattare un altro servizio ("Connection Refused", "Connection Timed Out", "Temporary failure in name resolution"), ecco il protocollo diagnostico in 4 passi:

```bash
# 1. Verifica a quali reti è connesso il container e quali IP/Alias possiede
docker inspect --format '{{json .NetworkSettings.Networks}}' <container_name>

# 2. Se il container di produzione è Distroless/Minimal (senza ping, dig, curl, ss),
#    NON installare tool nel container di produzione!
#    Avvia un container diagnostico "netshoot" agganciato allo STESSO network namespace!
docker run --rm -it --network container:<container_name> nicolaka/netshoot

# Dentro netshoot (che vede esattamente le stesse interfacce, porte e DNS del tuo container!):
# -> Controlla su quali porte e IP il tuo processo è davvero in ascolto (0.0.0.0 vs 127.0.0.1!)
ss -tulpn

# -> Testa il server DNS Embedded di Docker (127.0.0.11)
dig @127.0.0.11 postgres-db

# -> Traccia il percorso e cattura i pacchetti TCP in tempo reale
tcpdump -i eth0 port 5432 -nn
```

> [!IMPORTANT]
> **Il trucco `--network container:<target>`**:
> Questo comando è un superpotere per i System Designer: ti permette di mantenere le tue immagini di produzione **100% Distroless / Hardened** (senza `curl`, `bash`, `tcpdump` o `netstat`), ma di poter comunque ispezionare lo stack di rete live di qualsiasi container in difficoltà condividendone il network namespace al volo con un container di debug effimero!
