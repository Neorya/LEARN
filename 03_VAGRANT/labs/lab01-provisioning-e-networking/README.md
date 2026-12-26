# 🧪 Lab 01 (Tutorial Guidato): Networking Privato, Port Forwarding e Script di Provisioning Idempotente

> **Moduli di riferimento**: [Modulo 02 (`Vagrantfile` & Synced Folders)](../../docs/02_Vagrantfile_DSL_Boxes_e_Synced_Folders.md), [Modulo 03 (Networking Virtuale)](../../docs/03_Networking_Virtuale_e_Topologie_Rete.md) e [Modulo 04 (Provisioning Idempotente)](../../docs/04_Provisioning_Idempotente_Ansible_e_Docker.md).
> **Modalità**: *Learn by Doing* — Progetterai una VM Web Server configurata automaticamente tramite uno script di provisioning idempotente esterno (`provision.sh`) ed esposta sia tramite Port Forwarding (`127.0.0.1:8089`) sia su una Rete Privata Host-Only (`192.168.56.15`).

---

## 🛠️ Passo 1: Scrivi lo Script di Provisioning Idempotente (`provision.sh`)

Nella cartella corrente (`03_VAGRANT/labs/lab01-provisioning-e-networking`), crea un file chiamato **`provision.sh`**.

### Requisiti di System Design per `provision.sh`:
Lo script verrà eseguito come `root` dentro la VM. Deve essere **100% Idempotente** (se lanci `vagrant provision` 5 volte di seguito, non deve mai fallire né duplicare configurazioni):
1. Inizia con `#!/usr/bin/env bash` e `set -euo pipefail`.
2. Controlla se `nginx` è già installato (`if ! command -v nginx >/dev/null 2>&1; then ...`). Solo se manca, esegue `apt-get update -y && DEBIAN_FRONTEND=noninteractive apt-get install -y nginx`.
3. Genera una pagina `/var/www/html/index.html` che riporta l'`hostname` della VM e tutti i suoi indirizzi IP (`hostname -I`).
4. Assicura che il servizio `nginx` sia abilitato e avviato (`systemctl enable --now nginx`).

<details>
<summary>💡 <b>Verifica il tuo <code>provision.sh</code></b></summary>

```bash
#!/usr/bin/env bash
set -euo pipefail

echo "[PROVISION] Verifica installazione Nginx..."
if ! command -v nginx >/dev/null 2>&1; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -y
    apt-get install -y nginx
fi

cat <<EOF > /var/www/html/index.html
<h1>Vagrant Provisioned Web Node</h1>
<p>Hostname: $(hostname)</p>
<p>IPs: $(hostname -I)</p>
EOF

systemctl enable --now nginx
echo "[PROVISION] Configurazione completata con successo (Idempotente)!"
```
</details>

---

## 🛠️ Passo 2: Scrivi il `Vagrantfile` con Doppia Rete e Provisioner Esterno

Crea il file **`Vagrantfile`** con queste direttive:
1. Box: `debian/bookworm64`, Hostname: `web-provisioned`.
2. **Rete 1 (Port Forwarding sicuro su loopback)**:
   `config.vm.network "forwarded_port", guest: 80, host: 8089, host_ip: "127.0.0.1", auto_correct: true`
3. **Rete 2 (Host-Only Private Network)**:
   `config.vm.network "private_network", ip: "192.168.56.15"`
4. **Provisioner Shell che richiama il tuo file `provision.sh`**:
   `config.vm.provision "shell", path: "provision.sh"`

<details>
<summary>💡 <b>Verifica il tuo <code>Vagrantfile</code></b></summary>

```ruby
Vagrant.configure("2") do |config|
  config.vm.box = "debian/bookworm64"
  config.vm.hostname = "web-provisioned"
  config.vm.box_check_update = false

  config.vm.network "forwarded_port", guest: 80, host: 8089, host_ip: "127.0.0.1", auto_correct: true
  config.vm.network "private_network", ip: "192.168.56.15"

  config.vm.provider "virtualbox" do |vb|
    vb.memory = 512
    vb.cpus = 1
  end

  config.vm.provider "libvirt" do |lv|
    lv.memory = 512
    lv.cpus = 1
  end

  config.vm.provision "shell", path: "provision.sh"
end
```
</details>

---

## 🛠️ Passo 3: Avvia e Testa Entrambi i Canali di Rete e l'Idempotenza!

```bash
# 1. Avvia e provisiona la VM
vagrant up

# 2. Testa l'accesso tramite Port Forwarding sul loopback dell'Host (127.0.0.1:8089):
curl http://127.0.0.1:8089

# 3. Testa l'accesso diretto tramite lo Switch Virtuale Host-Only (192.168.56.15:80):
curl http://192.168.56.15

# 4. Verifica le due schede di rete dentro la VM (eth0 NAT + eth1 Private Network):
vagrant ssh -c "ip -br addr"

# 5. Testa l'IDEMPOTENZA: riesegui il provisioning 2 volte su VM accesa!
#    La seconda esecuzione deve impiegare <1 secondo perché salta apt-get install!
time vagrant provision
```

## 🧹 Pulizia
```bash
vagrant destroy -f
```
