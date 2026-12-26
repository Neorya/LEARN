# Modulo 00: Guida Completa ai Comandi CLI di Vagrant e al tuo Primo `Vagrantfile`

> **Obiettivo del Modulo**: Capire cos'è Vagrant, perché risolve il problema della creazione manuale di Macchine Virtuali tramite interfaccia grafica, e padroneggiare tutti i comandi della CLI **`vagrant`** e la struttura base di un **`Vagrantfile`**.

---

## 1. Il Modello Mentale di Vagrant: "Docker Compose, ma per intere Macchine Virtuali!"

Se hai già visto Docker, ecco il parallelo perfetto per capire istantaneamente Vagrant:

| Concetto in Docker (Container) | Equivalente in Vagrant (Macchine Virtuali) | Cosa rappresenta |
| :--- | :--- | :--- |
| **`Dockerfile` / `compose.yaml`** | **`Vagrantfile`** | Il file di testo (versionato su Git) che descrive quante VM creare, con quanta RAM/CPU, quali schede di rete e quali software installare. |
| **Immagine Base (`ubuntu:24.04`)** | **Vagrant Box (`generic/ubuntu2204`, `debian/bookworm64`)** | L'immagine base preinstallata del sistema operativo Guest (disco virtuale `.vmdk`/`.qcow2` + metadati). |
| **Runtime (`containerd` / `runc`)** | **Provider (`libvirt`/KVM, `virtualbox`, `vmware`)** | L'Hypervisor reale che accende la Macchina Virtuale dietro le quinte. |
| **Istruzioni `RUN` nel Dockerfile** | **Provisioner (`shell`, `ansible`, `docker`)** | Gli script o playbook eseguiti automaticamente per installare e configurare i software dentro la VM appena accesa. |

```mermaid
flowchart LR
    VF["📄 Vagrantfile\n(Codice Dichiarativo Ruby)"] == "vagrant up" ==> VCore["⚙️ Vagrant Engine"]
    Box[("📦 Vagrant Box\n(es. debian/bookworm64)")] --> VCore
    VCore == "1. Clona disco & Configura\nvCPU, vRAM, vNIC" ==> Prov["🖥️ Provider (Hypervisor)\nKVM/libvirt o VirtualBox"]
    Prov == "2. Boot Kernel Guest &\nConnessione SSH" ==> Provision["🚀 Provisioners\n(Shell / Ansible / Docker)\nConfigurano il Server!"]
```

---

## 2. Anatomia di un `Vagrantfile` Base Spiegato Riga per Riga

Un `Vagrantfile` è scritto usando una sintassi pulitissima basata sul linguaggio **Ruby** (ma non serve conoscere Ruby per iniziare!). Vediamo le istruzioni fondamentali:

```ruby
# -*- mode: ruby -*-
# vi: set ft=ruby :

# "2" indica la versione della configurazione di Vagrant (Vagrant 2.x)
Vagrant.configure("2") do |config|

  # 1. BOX: Quale Sistema Operativo base vogliamo installare nella VM?
  config.vm.box = "debian/bookworm64"

  # 2. HOSTNAME: Come si chiamerà la macchina Linux quando ci entriamo?
  config.vm.hostname = "api-node-01"

  # 3. NETWORKING:
  # a) Port Forwarding: collega la porta 8080 del tuo PC alla porta 80 della VM
  config.vm.network "forwarded_port", guest: 80, host: 8080, host_ip: "127.0.0.1"
  # b) Private Network: assegna un IP fisso dedicato raggiungibile dal tuo PC e da altre VM
  config.vm.network "private_network", ip: "192.168.56.10"

  # 4. SYNCED FOLDER: Condivide una cartella del tuo PC dentro la VM
  config.vm.synced_folder "./src", "/var/www/html"

  # 5. PROVIDER (Risorse Hardware della VM: RAM e Core CPU)
  config.vm.provider "virtualbox" do |vb|
    vb.memory = "1024"   # 1 GB di RAM
    vb.cpus = 2          # 2 vCPU Core
  end

  config.vm.provider "libvirt" do |lv|
    lv.memory = 1024
    lv.cpus = 2
  end

  # 6. PROVISIONING: Script eseguito automaticamente (come root) al primo "vagrant up"
  config.vm.provision "shell", inline: <<-SHELL
    apt-get update -y
    apt-get install -y nginx curl
    systemctl enable --now nginx
  SHELL

end
```

---

## 3. Tutti i Comandi della CLI `vagrant` per Categoria

### 3.1 Ciclo di Vita della Macchina Virtuale

```mermaid
stateDiagram-v2
    [*] --> NotCreated
    NotCreated --> Running: vagrant up (Clona Box + Boot + Provision)
    Running --> Saved_RAM: vagrant suspend (Congela la RAM su disco in 3s)
    Saved_RAM --> Running: vagrant resume (Riprende istantaneamente)
    Running --> PowerOff: vagrant halt (Shutdown gentile ACPI dell'OS)
    PowerOff --> Running: vagrant up (Riaccende senza ri-provisionare)
    Running --> Running: vagrant reload (Riavvia la VM e applica modifiche al Vagrantfile)
    Running --> NotCreated: vagrant destroy -f (Elimina la VM e il suo disco virtuale!)
    PowerOff --> NotCreated: vagrant destroy -f
```

| Comando | Cosa fa esattamente e quando usarlo |
| :--- | :--- |
| **`vagrant init <nome_box>`** | Genera un nuovo `Vagrantfile` nella cartella corrente preconfigurato per la Box indicata (es. `vagrant init debian/bookworm64`). |
| **`vagrant up`** | **Il comando principale**: se la VM non esiste, scarica la Box, crea la VM nell'Hypervisor, configura le schede di rete, avvia il kernel ed esegue i `provisioner`. Se la VM esiste già ed era spenta (`halt`), la riaccende semplicemente! |
| **`vagrant up --provider=libvirt`** | Specifica esplicitamente quale Hypervisor usare (`libvirt` per KVM su Linux, oppure `virtualbox`). |
| **`vagrant ssh`** | **Entra istantaneamente via SSH dentro la VM** senza dover ricordare indirizzi IP, porte o password! (In un ambiente con più VM: `vagrant ssh <nome_vm>`). |
| **`vagrant ssh -c "<comando>"`** | Esegue un singolo comando Linux dentro la VM e stampa l'output sul tuo terminale senza restare dentro (es. `vagrant ssh -c "uptime"`). |
| **`vagrant status`** | Mostra lo stato attuale delle VM definite nel `Vagrantfile` della cartella corrente (`running`, `poweroff`, `saved`, `not created`). |
| **`vagrant global-status --prune`** | **Comando salvavita!** Mostra **TUTTE le VM Vagrant attive su tutto il tuo computer** (anche in altre cartelle che avevi dimenticato aperte e che ti stanno consumando GB di RAM!). |
| **`vagrant halt`** | Spegne la VM in modo pulito (invia il comando di shutdown al sistema operativo Guest). I tutti i file e dati dentro il disco della VM **rimangono salvati**; la RAM viene liberata. |
| **`vagrant suspend`** / **`vagrant resume`** | **Ibernazione rapida**: congela lo stato esatto della RAM della VM su disco in 2 secondi (`suspend`) e lo riprende esattamente da dove eri rimasto (`resume`). |
| **`vagrant reload`** | Riavvia la VM (equivalente a `vagrant halt` + `vagrant up`) **applicando eventuali modifiche fatte al `Vagrantfile`** (es. cambio di RAM, nuove porte o nuove schede di rete!). |
| **`vagrant provision`** | Riesegue **solo gli script di provisioning** su una VM che è già accesa, senza doverla riavviare! (Ottimo mentre stai sviluppando uno script Bash o un playbook Ansible). |
| **`vagrant reload --provision`** | Riavvia la VM apliccando le modifiche hardware/rete del `Vagrantfile` **E** forza anche la riesecuzione dei provisioner. |
| **`vagrant destroy -f`** | **Distrugge completamente la VM** e cancella il suo disco virtuale dall'Hypervisor, liberando il 100% dello spazio su disco e della RAM. *(Il tuo `Vagrantfile` e i file sul tuo PC restano intatti: con `vagrant up` puoi ricrearla identica da zero in 1 minuto!)*. |

---

### 3.2 Gestione degli Snapshot (La "Macchina del Tempo" per i tuoi Test!)

Prima di testare un comando rischioso (es. modificare il firewall `iptables`, aggiornare un database o testare un exploit), non serve clonare l'intera VM: usa **`vagrant snapshot`**!

| Comando Snapshot | Cosa fa |
| :--- | :--- |
| **`vagrant snapshot save <nome>`** | Scatta una fotografia istantanea del disco e della RAM della VM (es. `vagrant snapshot save prima_del_firewall`). |
| **`vagrant snapshot list`** | Elenca tutti gli snapshot salvati per la VM corrente. |
| **`vagrant snapshot restore <nome>`** | **Torna indietro nel tempo in 3 secondi** riportando la VM esattamente allo stato in cui era quando hai fatto `save`! |
| **`vagrant snapshot delete <nome>`** | Elimina uno snapshot quando non ti serve più. |

---

### 3.3 Gestione delle Immagini Base (`vagrant box ...`)

| Comando Box | Cosa fa |
| :--- | :--- |
| **`vagrant box list`** | Mostra tutte le Box base scaricate nella cache del tuo utente (`~/.vagrant.d/boxes/`). |
| **`vagrant box add <nome>`** | Scarica una Box in anticipo senza avviare una VM. |
| **`vagrant box outdated`** / **`vagrant box update`** | Controlla se esiste una versione più recente della Box con patch di sicurezza e la scarica. |
| **`vagrant box prune`** | Elimina le vecchie versioni non più utilizzate delle Box per liberare gigabyte sul tuo SSD. |

> 👉 **Prossimo Passo Pratico**: Vai nel **[Lab 00 (`labs/lab00-cli-e-prima-vm/README.md`)](./labs/lab00-cli-e-prima-vm/README.md)** per provare questi comandi e creare la tua prima Macchina Virtuale dichiarativa!
