# Modulo 02: Ingegneria del `Vagrantfile` (Ruby DSL), Gestione Box e Performance delle Synced Folders

> **Obiettivo per il System Designer**: Sfruttare il fatto che un `Vagrantfile` non è un file statico JSON/YAML ma un vero **programma Ruby eseguibile** (permettendo parametrizzazione, cicli e caricamento dinamico), comprendere l'architettura interna delle **Vagrant Boxes** e risolvere il **collo di bottiglia I/O delle Synced Folders** scegliendo il driver giusto (`virtiofs`/`9p`, `NFS`, `rsync`, `vboxsf`).

---

## 1. L'Ordine di Caricamento e Merge dei `Vagrantfile`

Quando esegui `vagrant up`, Vagrant non legge un solo `Vagrantfile`, ma **unisce (merge) fino a 4 `Vagrantfile` in cascata** (l'ultimo sovrascrive i precedenti):

1. **Il `Vagrantfile` impacchettato dentro la `.box`** (definisce i default del creatore della Box, es. MAC address o user `vagrant`).
2. **Il `Vagrantfile` globale del tuo utente** (`~/.vagrant.d/Vagrantfile` — utilissimo per impostare plugin, proxy aziendali o chiavi SSH comuni a tutti i tuoi progetti!).
3. **Il `Vagrantfile` della directory del tuo progetto** (quello che committi su Git).
4. **Eventuali configurazioni Provider-Specific** dentro il blocco `config.vm.provider`.

---

## 2. Scrivere `Vagrantfile` Dinamici e Parametrizzati (Ruby DSL Pattern)

Poiché il `Vagrantfile` è codice Ruby, un System Designer evita di copiare-incollare blocchi ripetitivi e separa i **Dati della Topologia** dalla **Logica di Creazione**:

```ruby
# -*- mode: ruby -*-
# vi: set ft=ruby :

# Possiamo leggere variabili d'ambiente dal terminale (es: VM_RAM=2048 vagrant up)!
DEFAULT_RAM  = ENV.fetch("VM_RAM", "1024").to_i
DEFAULT_CPUS = ENV.fetch("VM_CPUS", "2").to_i
BOX_IMAGE    = "debian/bookworm64"

Vagrant.configure("2") do |config|
  config.vm.box = BOX_IMAGE
  # Disabilita il check di aggiornamento a ogni avvio per velocizzare i lab offline:
  config.vm.box_check_update = false

  # Supporto simultaneo Multi-Provider (funziona sia su VirtualBox che su KVM/libvirt!)
  config.vm.provider "virtualbox" do |vb|
    vb.memory = DEFAULT_RAM
    vb.cpus   = DEFAULT_CPUS
    vb.customize ["modifyvm", :id, "--natdnshostresolver1", "on"]
  end

  config.vm.provider "libvirt" do |lv|
    lv.memory = DEFAULT_RAM
    lv.cpus   = DEFAULT_CPUS
  end
end
```

---

## 3. Il Collo di Bottiglia delle `Synced Folders`: Matrice delle Performance I/O

Di default, Vagrant monta automaticamente la cartella del tuo progetto (dove si trova il `Vagrantfile`, cioè `.`) dentro la Macchina Virtuale sul percorso **`/vagrant`**:
```ruby
config.vm.synced_folder ".", "/vagrant"
```
**Il Problema Architetturale**:
Se dentro `/vagrant` esegui un'applicazione con **migliaia di piccoli file** (es. `node_modules` di Node.js, `vendor/` di PHP/Composer, `.venv` di Python, o un build `cargo`/`webpack`), con il driver di default di VirtualBox (`vboxsf`) le prestazioni di lettura/scrittura possono crollare di **10x–50x** rispetto al disco nativo della VM!

### Matrice Decisionale dei Driver `synced_folder`

```mermaid
flowchart LR
    Host["Cartella Host\n(./progetto)"]
    
    Host -- "1. Default (vboxsf)\nFacile ma LENTO su 10.000 file" --> VM1["VM (/vagrant)"]
    Host -- "2. virtiofs / 9p (KVM)\nVelocità quasi nativa in memoria!" --> VM2["VM (/vagrant)"]
    Host -- "3. NFS (Network File System)\nOttimo su Linux/macOS per Web Dev" --> VM3["VM (/vagrant)"]
    Host -- "4. rsync (Unidirezionale Host->VM)\nMassima velocità I/O disco nativo VM!" --> VM4["VM (/vagrant)"]
```

| Tipo di Synced Folder | Direzione Sincronizzazione | Performance su Migliaia di File | Configurazione & Quando Sceglierla |
| :--- | :--- | :--- | :--- |
| **Default (`vboxsf`)** | Bidirezionale in tempo reale | **Bassa** (elevato overhead per ogni syscall `stat()`/`open()`). | Va bene per script di configurazione, pochi file sorgente o log. **Evitare per `node_modules` o database!** |
| **`virtiofs` / `9p`** *(KVM / `libvirt`)* | Bidirezionale in tempo reale | **Molto Alta** (usa la memoria condivisa dell'Hypervisor KVM). | `type: "virtiofs"` o `type: "9p"`: la scelta migliore su Linux con `vagrant-libvirt`. |
| **`nfs`** | Bidirezionale in tempo reale | **Alta** (caching del protocollo NFS nel kernel Linux). | `type: "nfs"`: richiede una `private_network` e `nfs-kernel-server` sull'host. |
| **`rsync`** | **Unidirezionale (`Host -> Guest`)** (al boot o con `vagrant rsync-auto`) | **Massima (100% Nativa!)** perché i file vengono copiati sul vero disco `ext4`/`xfs` interno della VM! | `type: "rsync"`, `rsync__exclude: [".git/", "node_modules/"]`. Ideale quando vuoi zero penalità I/O dentro la VM. |
| **Disabilitata (`disabled: true`)** | Nessuna | N/A | `config.vm.synced_folder ".", "/vagrant", disabled: true` — **Best practice per VM di database o nodi cluster puri** che non devono accedere ai file dell'Host! |

> [!CAUTION]
> **Non mettere MAI la directory dati di un Database (`/var/lib/postgresql/data` o `/var/lib/mysql`) dentro `/vagrant` (Synced Folder)!**
> I database richiedono lock atomici sugli inode, `fsync()` diretti e permessi `UID/GID` precisi che i filesystem condivisi (`vboxsf`/`NFS`) non supportano correttamente, portando a corruzione del database o errori `Operation not permitted`. I dati del database devono risiedere **sempre sul disco virtuale interno nativo della VM**!
