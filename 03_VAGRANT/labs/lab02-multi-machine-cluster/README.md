# 🧪 Lab 02 (Tutorial Guidato): System Design Multi-Macchina — Cluster Load Balancer + 2 App Nodes con Ciclo Ruby

> **Modulo di riferimento**: [Modulo 05 — Multi-Machine System Design](../../docs/05_Multi_Machine_Clusters_e_System_Design.md).
> **Modalità**: *Learn by Doing* — Progetterai in un unico `Vagrantfile` un cluster di **3 Macchine Virtuali** (`lb`, `app-1`, `app-2`) collegate da una rete privata `192.168.56.0/24`, usando un **ciclo Ruby** per generare i nodi applicativi senza duplicare codice.

---

## 🎯 Topologia Architetturale da Costruire

```mermaid
flowchart LR
    Host(("Il Tuo PC\n127.0.0.1:8090\no 192.168.56.10")) ==> LB["VM 1: lb (Nginx Reverse Proxy)\nIP Privato: 192.168.56.10\n512 MB RAM, 1 vCPU"]
    
    subgraph Cluster_LAN["Rete Privata L2: 192.168.56.0/24"]
        LB -- "Round-Robin :8000" --> App1["VM 2: app-1\nIP Privato: 192.168.56.11\n512 MB RAM, 1 vCPU"]
        LB -- "Round-Robin :8000" --> App2["VM 3: app-2\nIP Privato: 192.168.56.12\n512 MB RAM, 1 vCPU"]
    end
```

---

## 🛠️ Passo 1: Progetta il `Vagrantfile` Multi-Macchina con Ciclo Ruby

Nella cartella corrente (`03_VAGRANT/labs/lab02-multi-machine-cluster`), crea il file **`Vagrantfile`** seguendo questa struttura architetturale:

1. **Crea un ciclo Ruby `(1..2).each do |i|`** per definire dinamicamente `app-1` e `app-2`:
   * Nome della macchina: `config.vm.define "app-#{i}" do |app|`
   * Hostname: `app.vm.hostname = "app-#{i}"`
   * IP sulla rete privata: `app.vm.network "private_network", ip: "192.168.56.1#{i}"` (che diventa `.11` e `.12`!)
   * Provisioner Shell che crea una risposta JSON con il nome del nodo (`app-1` o `app-2`) e avvia un servizio web sulla porta `8000` (o Nginx sulla porta `8000`).
2. **Definisci la macchina `lb` (`config.vm.define "lb" do |lb|`)**:
   * Hostname: `lb-gateway`
   * IP sulla rete privata: `192.168.56.10`
   * Port forwarding verso l'host: `guest: 80, host: 8090, host_ip: "127.0.0.1"`
   * Provisioner Shell che installa Nginx e configura `/etc/nginx/sites-available/default` con un blocco `upstream backend_cluster` che bilancia il traffico su **`192.168.56.11:8000`** e **`192.168.56.12:8000`**!

<details>
<summary>💡 <b>Clicca qui per verificare il tuo <code>Vagrantfile</code> Multi-Macchina dopo averlo scritto</b></summary>

```ruby
# -*- mode: ruby -*-
# vi: set ft=ruby :

Vagrant.configure("2") do |config|
  config.vm.box = "debian/bookworm64"
  config.vm.box_check_update = false
  config.vm.synced_folder ".", "/vagrant", disabled: true

  config.vm.provider "virtualbox" do |vb|
    vb.memory = 512
    vb.cpus = 1
  end

  config.vm.provider "libvirt" do |lv|
    lv.memory = 512
    lv.cpus = 1
  end

  # 1. Generazione dinamica dei 2 Nodi Applicativi (app-1 e app-2)
  (1..2).each do |i|
    config.vm.define "app-#{i}" do |app|
      app.vm.hostname = "app-#{i}"
      app.vm.network "private_network", ip: "192.168.56.1#{i}"

      app.vm.provision "shell", inline: <<-SHELL
        set -euo pipefail
        if ! command -v nginx >/dev/null 2>&1; then
          export DEBIAN_FRONTEND=noninteractive
          apt-get update -y && apt-get install -y nginx
        fi
        sed -i 's/listen 80 default_server;/listen 8000 default_server;/g' /etc/nginx/sites-available/default
        sed -i 's/listen \\[::\\]:80 default_server;/listen [::]:8000 default_server;/g' /etc/nginx/sites-available/default
        echo '{"status":"ok","served_by_vm":"'$(hostname)'","ip":"192.168.56.1'#{i}'"}' > /var/www/html/index.html
        systemctl restart nginx
      SHELL
    end
  end

  # 2. Nodo Load Balancer (lb)
  config.vm.define "lb" do |lb|
    lb.vm.hostname = "lb-gateway"
    lb.vm.network "private_network", ip: "192.168.56.10"
    lb.vm.network "forwarded_port", guest: 80, host: 8090, host_ip: "127.0.0.1", auto_correct: true

    lb.vm.provision "shell", inline: <<-SHELL
      set -euo pipefail
      if ! command -v nginx >/dev/null 2>&1; then
        export DEBIAN_FRONTEND=noninteractive
        apt-get update -y && apt-get install -y nginx
      fi
      cat <<'EOF' > /etc/nginx/sites-available/default
upstream backend_vms {
    server 192.168.56.11:8000 max_fails=2 fail_timeout=5s;
    server 192.168.56.12:8000 max_fails=2 fail_timeout=5s;
}
server {
    listen 80;
    location / {
        proxy_pass http://backend_vms;
        proxy_next_upstream error timeout http_502;
    }
}
EOF
      systemctl restart nginx
    SHELL
  end
end
```
</details>

---

## 🛠️ Passo 2: Avvia il Cluster e Testa il Load Balancing e il Failover Hardware!

```bash
# 1. Controlla che le 3 macchine siano riconosciute da Vagrant
vagrant status

# 2. Avvia l'intero cluster di 3 VM
vagrant up

# 3. Invia 4 richieste al Load Balancer e osserva l'alternanza Round-Robin tra "app-1" e "app-2"!
curl -s http://127.0.0.1:8090
curl -s http://127.0.0.1:8090
curl -s http://127.0.0.1:8090
curl -s http://127.0.0.1:8090

# 4. SIMULA UN GUASTO HARDWARE: spegni improvvisamente la VM "app-1"!
vagrant halt app-1

# 5. Invia altre richieste al Load Balancer: grazie a proxy_next_upstream,
#    il cluster continua a rispondere al 100% servendo tutto da "app-2"!
curl -s http://127.0.0.1:8090
curl -s http://127.0.0.1:8090
```

## 🧹 Pulizia
```bash
vagrant destroy -f
```
