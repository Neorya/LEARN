# Modulo 05: Multi-Machine System Design, Simulazione Data Center e Golden Images (Packer)

> **Obiettivo per il System Designer**: Usare Vagrant al suo massimo potenziale architetturale: definire un **intero cluster distribuito multi-nodo** in un singolo `Vagrantfile` (tramite strutture dati Ruby), comprendere la differenza tra **Mutable Infrastructure** (provisionare al boot) e **Immutable Infrastructure** (pre-compilare una **Golden Box** con **HashiCorp Packer**), e analizzare **3 Case Studies di System Design**.

---

## 1. Architettura Multi-Macchina Dichiarativa in un Singolo `Vagrantfile`

Quando progetti un sistema distribuito (es. 1 Load Balancer + 2 App Servers + 1 Database, oppure 1 Control Plane Kubernetes + 2 Worker Nodes), usa il blocco **`config.vm.define "<nome_nodo>"`** combinato con un array o dizionario Ruby.

```mermaid
flowchart LR
    Host(("Browser Host\nlocalhost:8080")) == "forwarded_port\n8080 -> 80" ==> LB["VM 1: lb-node\n192.168.56.10\n(Nginx Reverse Proxy)\n512 MB RAM, 1 vCPU"]

    subgraph Private_LAN["Rete Privata Host-Only: 192.168.56.0/24"]
        LB -- "Round-Robin HTTP :8000" --> App1["VM 2: app-1\n192.168.56.11\n1024 MB RAM, 2 vCPU"]
        LB -- "Round-Robin HTTP :8000" --> App2["VM 3: app-2\n192.168.56.12\n1024 MB RAM, 2 vCPU"]
        App1 & App2 -- "TCP :5432" --> DB[("VM 4: db-node\n192.168.56.20\n(PostgreSQL)\n2048 MB RAM, 2 vCPU")]
    end
```

### Come governare selettivamente un Cluster Multi-Macchina dalla CLI
Quando un `Vagrantfile` definisce 4 macchine (`lb`, `app-1`, `app-2`, `db`), tutti i comandi Vagrant accettano il **nome della singola macchina** (o una espressione regolare!):
* `vagrant up` → Avvia tutte e 4 le VM nell'ordine definito.
* `vagrant up db app-1` → Avvia **solo** il database e il primo app server!
* `vagrant ssh lb` → Entra via SSH nella VM `lb`.
* `vagrant reload /app-[12]/ --provision` → Riavvia e ri-provisiona solo le VM il cui nome fa match con la regex `/app-[12]/`!

---

## 2. Mutable Provisioning vs Immutable Infrastructure (Golden Boxes con Packer)

Un System Designer deve conoscere il trade-off fondamentale nel tempo di avvio e nella riproducibilità delle Macchine Virtuali:

```mermaid
flowchart TB
    subgraph Mutable["Approccio 1: Mutable Provisioning (Box Base + Provisioning a ogni primo 'vagrant up')"]
        B1["Box Base Vuota\n(debian/bookworm64)"] --> Up1["vagrant up\n(Scarica 500MB di apt packages,\ncompila, configura: ~5-10 minuti!)"] --> Risk["Rischio Configuration Drift:\nSe domani un repo apt cambia versione,\nla VM creata domani sarà diversa da oggi!"]
    end

    subgraph Immutable["Approccio 2: Immutable Infrastructure (Packer + Golden Vagrant Box)"]
        Packer["HashiCorp Packer + Ansible\n(In Pipeline CI/CD)"] --> Golden["Golden Box Pre-Bollita\n(myorg-k8s-node-v1.4.box)\nTutti i pacchetti già installati!"] --> Up2["vagrant up\n(Zero apt-get al boot!\nPronta in ~15 secondi e 100% immutabile!)"]
    end
```

### Come creare una tua Golden Box a partire da una VM configurata (`vagrant package`)
Dopo aver configurato e ottimizzato una VM con tutti i pacchetti pesanti (es. Docker, Kubeadm, database engine):
1. Pulisci la cache dei pacchetti e la history dentro la VM (`apt-get clean && rm -rf /var/lib/apt/lists/*`).
2. Dal tuo PC Host, impacchetta l'intera VM in un file `.box` riutilizzabile con un solo comando:
   ```bash
   vagrant package --output mia-golden-box-v1.box
   vagrant box add myorg/golden-node mia-golden-box-v1.box
   ```
3. Ora qualsiasi altro `Vagrantfile` sul tuo PC (o nel tuo team) può usare `config.vm.box = "myorg/golden-node"` e avviare nuovi nodi pre-configurati in **15 secondi** senza dover scaricare nulla da Internet!

---

## 3. Tre Case Studies di System Design con Vagrant

### Case Study 1: Laboratorio Cluster Kubernetes Multi-Nodo (1 Control Plane + 2 Worker Nodes)
* **Perché usare Vagrant per Kubernetes?**
  Con `Kind` o `Minikube` su Docker condividi lo stesso kernel dell'host. Quando invece devi progettare e testare l'installazione reale di un cluster Kubernetes di produzione (**`kubeadm` o `k3s`**), testare il failover quando un Worker Node subisce un kernel panic, testare **Cilium eBPF** o lo storage distribuito **Longhorn / Rook-Ceph** (che richiede veri block device `/dev/sdb` dedicati su ogni VM!), hai bisogno di **vere Macchine Virtuali con kernel e dischi indipendenti**.
* **Design nel `Vagrantfile`**:
  * Un ciclo Ruby crea `k8s-cp` (`192.168.56.10`, 2 vCPU, 2048 MB RAM) e `k8s-worker-1`, `k8s-worker-2` (`.11`, `.12`, ciascuno con un secondo disco virtuale raw da 20 GB per Ceph/Longhorn!).
  * Uno script di provisioning comune disabilita lo swap (`swapoff -a`), carica i moduli del kernel `overlay` e `br_netfilter`, abilita `net.ipv4.ip_forward = 1` e installa `containerd` + `kubeadm`/`k3s`.

### Case Study 2: Test di Alta Affidabilità Database (PostgreSQL Primary + Streaming Replica + Keepalived VIP)
* **Scenario**: Prima di andare in produzione su bare-metal/VM, devi verificare che se il nodo database Primario muore, il Virtual IP (`192.168.56.100`) passi in meno di 2 secondi al nodo Replica tramite **Keepalived (VRRP)** e **Patroni**.
* **Vantaggio di Vagrant**: I container standard spesso limitano il multicast VRRP e la manipolazione delle interfacce kernel a basso livello; con due VM Vagrant su una `private_network` L2 hai uno switch Ethernet virtuale fedele al 100% in cui puoi simulare lo strappo del cavo di alimentazione del Primary (`vagrant halt db-primary`) e cronometrare il failover VRRP!

### Case Study 3: Sandbox di Sicurezza Isolata per Analisi Malware / Pentesting
* **Scenario**: Testare il comportamento di un binario sospetto o esercitarsi nel pentesting di un server vulnerabile senza alcun rischio per il proprio PC o per la rete di casa.
* **Design nel `Vagrantfile`**:
  * Due VM (`attacker-kali` e `target-server`) collegate a una `private_network` con `vagrant snapshot save clean_state` subito dopo il boot.
  * Dopo ogni test distruttivo sul `target-server`, basta eseguire `vagrant snapshot restore target-server clean_state` per riportare l'intero sistema operativo e il kernel della vittima allo stato immacolato in **3 secondi**!
