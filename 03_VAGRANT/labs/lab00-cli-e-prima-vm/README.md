# 🧪 Lab 00 (Tutorial Guidato): Padronanza della CLI di Vagrant, Ciclo di Vita VM e Snapshot

> **Modulo di riferimento**: [Modulo 00 — Comandi CLI di Vagrant e Primo `Vagrantfile`](../../docs/00_Comandi_CLI_e_Vagrantfile_Base.md).
> **Modalità**: *Learn by Doing* — Costruirai il tuo primo `Vagrantfile` da zero e sperimenterai il ciclo di vita completo di una Macchina Virtuale e la "macchina del tempo" degli Snapshot.

---

## 🛠️ Passo 1: Verifica l'Ambiente Vagrant e il Provider (Hypervisor)

Apri il terminale in questa cartella (`03_VAGRANT/labs/lab00-cli-e-prima-vm`) e verifica quale Hypervisor hai installato (`libvirt`/KVM o `virtualbox`):
```bash
vagrant --version
which virsh VBoxManage 2>&1 || true
```

---

## 🛠️ Passo 2: Scrivi il tuo Primo `Vagrantfile` Dichiarativo

Invece di usare `vagrant init` (che genera un file pieno di centinaia di righe di commenti), crea tu a mano un file pulito chiamato esattamente **`Vagrantfile`** (con la `V` maiuscola) nella cartella corrente.

### Specifiche per il tuo `Vagrantfile`:
1. Apri il blocco `Vagrant.configure("2") do |config|`.
2. Imposta l'immagine base Debian leggera: `config.vm.box = "debian/bookworm64"`.
3. Imposta l'hostname della macchina: `config.vm.hostname = "lab00-sandbox"`.
4. Imposta `config.vm.box_check_update = false` per velocizzare l'avvio.
5. Configura `512` MB di RAM e `1` vCPU sia per il provider `"virtualbox"` che per `"libvirt"`.
6. Chiudi il blocco con `end`.

<details>
<summary>💡 <b>Clicca qui per verificare il tuo <code>Vagrantfile</code> dopo averlo scritto</b></summary>

```ruby
# -*- mode: ruby -*-
# vi: set ft=ruby :

Vagrant.configure("2") do |config|
  config.vm.box = "debian/bookworm64"
  config.vm.hostname = "lab00-sandbox"
  config.vm.box_check_update = false

  config.vm.provider "virtualbox" do |vb|
    vb.memory = 512
    vb.cpus = 1
  end

  config.vm.provider "libvirt" do |lv|
    lv.memory = 512
    lv.cpus = 1
  end
end
```
</details>

---

## 🛠️ Passo 3: Avvia la VM (`vagrant up`) ed Esplora il Kernel Isolato (`vagrant ssh`)

1. **Valida la sintassi Ruby del tuo `Vagrantfile` prima di avviare**:
   ```bash
   vagrant validate
   ```
2. **Accendi la Macchina Virtuale**:
   ```bash
   vagrant up
   vagrant status
   ```
3. **Entra nella VM via SSH ed esplora la differenza rispetto a un Container Docker**:
   ```bash
   vagrant ssh
   ```
   Dentro la VM, esegui questi comandi:
   ```bash
   # 1. Guarda l'hostname e il Kernel: questa VM ha un PROPRIO Kernel e un vero systemd come PID 1!
   hostname
   uname -a
   ps -p 1 -o comm=

   # 2. Guarda la RAM totale vista dal kernel Guest (circa 512 MB, non la RAM del tuo PC Host!):
   free -m

   # 3. Guarda la cartella condivisa /vagrant (contiene esattamente il tuo Vagrantfile sull'Host!):
   ls -la /vagrant

   # 4. Esci dalla sessione SSH
   exit
   ```

---

## 🛠️ Passo 4: Usa gli Snapshot come "Macchina del Tempo"

Uno dei superpoteri degli Hypervisor rispetto al bare-metal è poter salvare lo stato dell'intero sistema operativo prima di un'operazione pericolosa e ripristinarlo in 3 secondi.

```bash
# 1. Scatta uno snapshot della VM pulita
vagrant snapshot save stato_pulito
vagrant snapshot list

# 2. Simula un errore catastrofico dentro la VM (es. creiamo file spazzatura e rompiamo una config)
vagrant ssh -c "sudo touch /etc/ERRORE_CRITICO && ls -l /etc/ERRORE_CRITICO"

# 3. Torna indietro nel tempo in 3 secondi con snapshot restore!
vagrant snapshot restore stato_pulito

# 4. Verifica che /etc/ERRORE_CRITICO non è mai esistito!
vagrant ssh -c "ls -l /etc/ERRORE_CRITICO || echo '✅ Sistema ripristinato allo stato pulito!'"
```

---

## 🛠️ Passo 5: `halt` vs `destroy` e Pulizia

```bash
# 1. Spegni il sistema operativo della VM (conservando il disco)
vagrant halt
vagrant status

# 2. Ora distruggi completamente la VM e libera il disco e la RAM
vagrant destroy -f
```
