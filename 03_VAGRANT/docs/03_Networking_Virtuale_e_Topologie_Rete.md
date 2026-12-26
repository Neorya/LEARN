# Modulo 03: Networking Virtuale — NAT Engine, Port Forwarding, Host-Only Private Networks e Bridged

> **Obiettivo per il System Designer**: Progettare la topologia di rete virtuale tra l'Host, le Macchine Virtuali e la rete esterna. Capire perché **ogni VM Vagrant possiede sempre `eth0` in NAT**, come funzionano gli switch virtuali **Host-Only (`private_network`)** per isolare il traffico backend tra VM, e quando usare **`public_network` (Bridged)**.

---

## 1. La Prima Regola di Vagrant Networking: Il Ruolo Sacro di `eth0` (NAT)

Quando entri in qualsiasi Macchina Virtuale creata da Vagrant ed esegui `ip addr`, noterai che la **prima scheda di rete (`eth0` / `enp0s3`)** ha sempre un IP del tipo `10.0.2.15/24` (VirtualBox) o `192.168.121.x/24` (libvirt) collegato a un **NAT Engine**.

> **Perché Vagrant impone che `eth0` sia SEMPRE una scheda NAT?**
> 1. **Accesso a Internet per i pacchetti (`apt`/`dnf`)**: Permette alla VM di scaricare aggiornamenti in uscita usando la connessione del tuo PC senza bisogno di configurare la rete aziendale.
> 2. **Il canale di controllo `vagrant ssh`**: Vagrant crea automaticamente un port forwarding sul loopback dell'Host (`127.0.0.1:2222 -> eth0:22`) attraverso cui `vagrant ssh` e i `provisioner` (Ansible/Shell) entrano nella VM!
> * **Regola**: Non disabilitare e non sovrascrivere mai `eth0`! Tutte le reti aggiuntive che dichiari nel `Vagrantfile` verranno aggiunte da Vagrant come **seconde o terze schede di rete (`eth1`, `eth2`)**!

---

## 2. Le 3 Modalità di Rete Dichiarabili nel `Vagrantfile`

```mermaid
flowchart TB
    Internet(("Internet / LAN Aziendale\nRouter Fisico 192.168.1.1"))
    
    subgraph Host_Machine["Sistema Host Fisico (Il tuo PC)"]
        direction TB
        HostLoop["Loopback Host\n127.0.0.1:8080"]
        NAT["1. Hypervisor NAT Engine\n(eth0: 10.0.2.15)\nUscita Internet + vagrant ssh :2222"]
        HostOnly["2. Virtual Switch Host-Only (vboxnet0 / virbr1)\nRete Privata Isolata: 192.168.56.0/24\n(Host = 192.168.56.1)"]
        PhysNIC["3. Scheda Fisica Host (wlan0 / eth0)\nBridge L2 Diretto sulla LAN"]

        subgraph VMs["Macchine Virtuali nel Cluster Vagrant"]
            VM1["VM 1: web-lb\neth0: 10.0.2.15 (NAT)\neth1: 192.168.56.10 (Private)\neth2: 192.168.1.200 (Bridged)"]
            VM2["VM 2: db-primary\neth0: 10.0.2.15 (NAT)\neth1: 192.168.56.20 (Private)"]
        end

        HostLoop -- "forwarded_port\n8080 -> 80" --> NAT
        NAT --- VM1 & VM2
        HostOnly ===|"Comunicazione diretta L2/L3\ntra VM1, VM2 e Host!"| VM1 & VM2
        PhysNIC -. "public_network (Bridged)" .-> VM1
    end

    NAT --> Internet
    PhysNIC <--> Internet
```

### Matrice Decisionale delle 3 Reti Vagrant

| Tipo di Rete nel `Vagrantfile` | Chi può raggiungere la VM? | Caso d'Uso nel System Design |
| :--- | :--- | :--- |
| **1. `forwarded_port`**<br>`config.vm.network "forwarded_port", guest: 80, host: 8080, host_ip: "127.0.0.1"` | Solo il tuo PC su `localhost:8080` (a meno che non ometti `host_ip: "127.0.0.1"`, esponendo la porta sulla LAN!). | Esporre velocemente la porta di una singola VM (es. una dashboard web o API) sul browser del tuo PC. **Aggiungi sempre `host_ip: "127.0.0.1"` per sicurezza** e `auto_correct: true` per evitare conflitti di porta tra più VM! |
| **2. `private_network` (Host-Only)**<br>`config.vm.network "private_network", ip: "192.168.56.10"` | **Solo il tuo PC Host (`192.168.56.1`) e le altre VM collegate alla stessa subnet**. Invisibile dall'esterno del tuo PC! | **Lo standard per tutte le architetture Multi-Macchina**: permette al Load Balancer (`192.168.56.10`), agli App Server (`.11`, `.12`) e al Database (`.20`) di comunicare su tutte le porte con IP fissi e predicibili in totale isolamento! |
| **3. `public_network` (Bridged)**<br>`config.vm.network "public_network"` | **Tutti i computer, telefoni e dispositivi collegati alla tua stessa rete Wi-Fi / LAN fisica aziendale!** (La VM richiede un IP direttamente al router DHCP della tua casa/ufficio). | Testare un servizio con colleghi sulla stessa LAN, testare PXE boot o appliance di rete che devono apparire come macchine fisiche reali sullo switch. |

---

## 3. Pattern di System Design: Segmentazione Multi-Subnet (Frontend Subnet vs Backend Subnet)

Proprio come abbiamo visto con le reti Docker e le `NetworkPolicy` di Kubernetes, anche con Vagrant puoi creare **due switch virtuali Layer-2 completamente separati** in un cluster Multi-Macchina per simulare una vera architettura **DMZ + Rete Dati Interna**:

```ruby
Vagrant.configure("2") do |config|
  config.vm.box = "debian/bookworm64"

  # 1. Nodo Bastion / Load Balancer (Dual-Homed: collegato a ENTRAMBE le subnet!)
  config.vm.define "gateway" do |gw|
    gw.vm.hostname = "gateway"
    gw.vm.network "private_network", ip: "192.168.56.10"  # eth1: Subnet DMZ (56.0/24)
    gw.vm.network "private_network", ip: "192.168.57.10"  # eth2: Subnet Backend (57.0/24)
  end

  # 2. Nodo Database (Collegato SOLO alla Subnet Backend 192.168.57.0/24!)
  config.vm.define "database" do |db|
    db.vm.hostname = "database"
    db.vm.network "private_network", ip: "192.168.57.20"  # eth1: Subnet Backend (57.0/24)
  end
end
```
Con questa configurazione, `gateway` e `database` possono comunicare sulla rete `192.168.57.0/24`, mentre qualsiasi macchina che si trovi solo nella rete DMZ `192.168.56.0/24` è isolata a livello Layer-2/Layer-3 dal database!
