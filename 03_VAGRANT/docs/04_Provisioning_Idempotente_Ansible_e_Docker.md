# Modulo 04: Provisioning Idempotente — Automatizzare la Configurazione con Shell, Ansible e Docker

> **Obiettivo per il System Designer**: Una Macchina Virtuale appena accesa da una Box base è un sistema operativo vuoto. Il **Provisioning** è il processo automatico che trasforma quella VM generica in un Load Balancer, un nodo Kubernetes o un server PostgreSQL configurato e pronto all'uso. Il principio ingegneristico più importante del provisioning è l'**Idempotenza**: poter eseguire `vagrant provision` 1, 5 o 50 volte ottenendo sempre lo stesso stato finale pulito senza errori o righe duplicate!

---

## 1. Che Cos'è l'Idempotenza (e Perché gli Script Bash Ingenui Falliscono)?

In matematica e in System Design, un'operazione $f$ è **idempotente** se applicarla più volte produce lo stesso risultato dell'applicarla una sola volta:
$$f(f(x)) = f(x)$$

### ❌ Esempio di Script di Provisioning NON Idempotente (Pericoloso!)
```bash
# Se esegui "vagrant provision" 3 volte, questo script:
# 1) Aggiunge 3 volte la stessa riga a /etc/hosts!
echo "192.168.56.20 db-primary" >> /etc/hosts

# 2) Fallisce con "mkdir: cannot create directory '/var/data': File exists"!
mkdir /var/data
```

### ✅ Come Scrivere uno Script Shell 100% Idempotente e Robusto
```bash
#!/usr/bin/env bash
# Fail-fast: ferma subito lo script se un comando fallisce (-e),
# se una variabile non è definita (-u) o se fallisce una pipe (-o pipefail)
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

# 1. mkdir con -p è idempotente (non fallisce se la cartella esiste già!)
mkdir -p /var/data

# 2. Controlla con grep prima di aggiungere una riga a un file di configurazione!
grep -qF "192.168.56.20 db-primary" /etc/hosts || echo "192.168.56.20 db-primary" >> /etc/hosts

# 3. Installa i pacchetti solo se non sono già installati
if ! command -v nginx >/dev/null 2>&1; then
    apt-get update -y
    apt-get install -y nginx
fi

systemctl enable --now nginx
```

---

## 2. Quando Vengono Eseguiti i Provisioner? (`run: "once"` vs `run: "always"`)

Di default, Vagrant esegue i blocchi `config.vm.provision` **solo la prima volta che la VM viene creata con `vagrant up`** (o quando chiedi esplicitamente `vagrant provision` / `vagrant reload --provision`).
Puoi però controllare la frequenza con l'opzione `run`:
* **Default (`run: "once"`)**: Eseguito solo al primo `vagrant up` (ideale per installare pacchetti pesanti come Docker, Postgres, Nginx).
* **`run: "always"`**: Eseguito **a ogni singolo avvio o `vagrant reload`** della VM (utilissimo per script leggeri di verifica stato, montaggio dischi temporanei o stampa dell'indirizzo IP a fine boot!).
* **`run: "never"`**: Non viene eseguito automaticamente a `vagrant up`, ma solo quando lo chiami per nome con `vagrant provision --provision-with <nome>` (perfetto per job di backup o reset del database su richiesta!).

---

## 3. I 3 Provisioner Principali in Vagrant: Matrice Decisionale

| Provisioner | Come funziona | Quando sceglierlo nel System Design |
| :--- | :--- | :--- |
| **1. `shell`**<br>(Inline o script `.sh` esterno) | Copia lo script nella VM in `/tmp/vagrant-shell` e lo esegue via SSH con `sudo` (`privileged: true` di default). | Bootstrap rapido, installazione di pacchetti base, tuning del kernel (`sysctl`, `swapoff`), o per installare Docker/K3s in poche righe. |
| **2. `ansible` vs `ansible_local`** | Applica un **Playbook YAML dichiarativo di Ansible** (nativamente idempotente tramite moduli come `apt`, `template`, `systemd`, `lineinfile`). | **Standard enterprise per configurazioni complesse multi-macchina**. Usa **`ansible_local`** se non vuoi dover installare Ansible sul tuo PC Host (Vagrant installa ed esegue Ansible *dentro* la VM stessa!). |
| **3. `docker` & `docker_compose`** | Installa automaticamente il Docker Engine dentro la VM Linux, fa il pull delle immagini e avvia i container dichiarati nel `Vagrantfile`! | **Architettura Ibrida VM + Container**: usi Vagrant per creare una VM Linux con kernel isolato e quote RAM/CPU fisse, e usi il provisioner `docker` per farci girare dentro i tuoi microservizi containerizzati! |

### Esempio del Provisioner `ansible_local` e `docker` nel `Vagrantfile`

```ruby
Vagrant.configure("2") do |config|
  config.vm.box = "debian/bookworm64"

  # A) Provisioner Docker: installa Docker nella VM e avvia Redis + Nginx!
  config.vm.provision "docker" do |d|
    d.pull_images "redis:7.2-alpine"
    d.run "redis-cache",
      image: "redis:7.2-alpine",
      args: "-p 6379:6379 --read-only"
  end

  # B) Provisioner Ansible Local: esegue playbook.yml direttamente dentro la VM!
  config.vm.provision "ansible_local" do |ansible|
    ansible.playbook = "provisioning/playbook.yml"
  end
end
```
