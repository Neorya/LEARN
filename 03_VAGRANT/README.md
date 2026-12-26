# 📦 Vagrant & Hypervisors per System Designer: Corso Completo di Virtualizzazione Hardware

Benvenuto nel corso **Vagrant & Hardware Virtualization: Dagli Hypervisor ai Cluster Multi-Macchina**.
Mentre **Docker** virtualizza lo spazio utente condividendo il kernel dell'Host, **Vagrant** orchestra veri **Hypervisor (KVM/QEMU/libvirt, VirtualBox, VMware)** per creare e configurare **Macchine Virtuali complete con Kernel dedicato** a partire da un singolo file dichiarativo in codice (**`Vagrantfile`**).

Per un **System Designer**, padroneggiare Vagrant e gli Hypervisor significa:
1. Capire la differenza profonda tra **Hypervisor di Tipo 1 (Bare-Metal: KVM, Xen, ESXi)** e **Tipo 2 (Hosted: VirtualBox)**, l'accelerazione hardware CPU (`Intel VT-x` / `AMD-V`) e i driver paravirtualizzati **`virtio`**.
2. Simulare sul proprio PC un **intero Data Center Multi-Nodo** (es. 1 Load Balancer VM + 2 Application Server VM + 1 Database VM, oppure un cluster Kubernetes multi-nodo con 1 Control Plane e 2 Worker Nodes) collegati da reti private L2/L3 isolate.
3. Progettare pipeline di **Provisioning Idempotente** (Shell, Ansible, Docker) e creare **Golden Images immutabili (Vagrant Boxes)**.

---

## 📚 Materiali PDF Pronti per lo Studio

1. 📘 **[`Vagrant_System_Design_Masterbook.pdf`](./Vagrant_System_Design_Masterbook.pdf)**
   *Manuale completo di Virtualizzazione Hardware & Vagrant*: architettura degli Hypervisor (`KVM/libvirt` vs `VirtualBox`), ciclo di vita delle VM, `Vagrantfile` Ruby DSL, performance delle Synced Folders (`virtiofs`/`NFS`/`rsync`), topologie di rete virtuale (`NAT`, `Host-Only`, `Bridged`), Provisioning idempotente e architetture Multi-Macchina.
2. ⚡ **[`Vagrant_Architecture_CheatSheet.pdf`](./Vagrant_Architecture_CheatSheet.pdf)**
   *Riferimento rapido 1-pagina landscape*: comandi CLI Vagrant, template `Vagrantfile` multi-macchina, matrici decisionali (KVM vs VirtualBox, NAT vs Private vs Public Network, Shared Folders vs NFS vs rsync) e troubleshooting.

---

## 🗺️ Mappa del Corso (`docs/`)

```mermaid
flowchart LR
    M0["00. Comandi CLI &\nVagrantfile Base"] --> M1["01. Hypervisors:\nKVM vs VirtualBox"]
    M1 --> M2["02. Vagrantfile DSL,\nBoxes & Synced Folders"]
    M2 --> M3["03. Networking Virtuale\nNAT, Host-Only, Bridge"]
    M3 --> M4["04. Provisioning:\nShell, Ansible, Docker"]
    M4 --> M5["05. Multi-Machine\nCluster System Design"]
```

* **[Modulo 00 — Guida Completa ai Comandi CLI di Vagrant e al tuo Primo `Vagrantfile`](./docs/00_Comandi_CLI_e_Vagrantfile_Base.md)**
  * *Cosa imparerai*: Il modello mentale di Vagrant (`Box` → `Vagrantfile` → `Provider` → `Provisioner`); tutti i comandi quotidiani (`init`, `up`, `ssh`, `status`, `halt`, `suspend`, `resume`, `reload`, `provision`, `destroy`, `snapshot`, `global-status`, `box`).
* **[Modulo 01 — Hypervisor Internals: Tipo 1 vs Tipo 2, KVM/QEMU/libvirt vs VirtualBox](./docs/01_Hypervisor_Internals_KVM_vs_VirtualBox.md)**
  * *Cosa imparerai*: Come funziona la virtualizzazione hardware (`VT-x`/`AMD-V`, EPT/RVI memory paging, paravirtualizzazione `virtio-net` e `virtio-blk`); architettura di **KVM + QEMU + `libvirt`** su Linux rispetto a VirtualBox; quando nel System Design devi scegliere una **VM** invece di un **Container** (e cosa sono le MicroVM come *AWS Firecracker*).
* **[Modulo 02 — Ingegneria del `Vagrantfile`, Gestione delle Box e Performance delle Synced Folders](./docs/02_Vagrantfile_DSL_Boxes_e_Synced_Folders.md)**
  * *Cosa imparerai*: Perché il `Vagrantfile` è vero codice **Ruby** (loop, dizionari, variabili); anatomia di una `.box` e versioning; il collo di bottiglia I/O delle cartelle condivise e la matrice decisionale **`vboxsf` vs `NFS` vs `rsync` vs `virtiofs` (`9p`)**; tuning di CPU, RAM e dischi virtuali.
* **[Modulo 03 — Networking Virtuale: NAT Engine, Port Forwarding, Host-Only Private Networks e Bridged](./docs/03_Networking_Virtuale_e_Topologie_Rete.md)**
  * *Cosa imparerai*: Perché **ogni VM Vagrant ha sempre `eth0` in modalità NAT** (per scaricare pacchetti e permettere `vagrant ssh` sull'interfaccia di loopback); come funziona `forwarded_port`; come creare **Reti Private L2 (`private_network`)** tra più VM e **Reti Bridged (`public_network`)** sulla LAN fisica.
* **[Modulo 04 — Provisioning Idempotente: Automatizzare la Configurazione con Shell, Ansible e Docker](./docs/04_Provisioning_Idempotente_Ansible_e_Docker.md)**
  * *Cosa imparerai*: Il concetto fondamentale di **Idempotenza** (eseguire `vagrant provision` 10 volte deve produrre sempre lo stesso stato senza errori o duplicazioni!); Shell Provisioning professionale (`set -euo pipefail`), **Ansible Provisioner** (`ansible` vs `ansible_local`) e **Docker Provisioner**.
* **[Modulo 05 — Multi-Machine System Design: Cluster Distribuiti, Simulazione Data Center e Golden Images](./docs/05_Multi_Machine_Clusters_e_System_Design.md)**
  * *Cosa imparerai*: Modellare un intero cluster multi-tier con un ciclo Ruby in un singolo `Vagrantfile`; pattern **Immutable Infrastructure (Packer + Vagrant Golden Boxes)** vs Mutable Provisioning; **3 Case Studies di System Design con Vagrant** (Cluster HA Load Balanced, Lab Kubernetes Multi-Nodo K3s/Kubeadm, Sandbox di Sicurezza Air-Gapped).

---

## 🧪 Laboratori Pratici Guidati Passo-Passo (`labs/`)

| Laboratorio | Tutorial Passo-Passo | Concetto Architetturale che Costruirai |
| :--- | :--- | :--- |
| **Lab 00: Padronanza della CLI Vagrant & Prima VM** | [`labs/lab00-cli-e-prima-vm/README.md`](./labs/lab00-cli-e-prima-vm/README.md) | Scrivere il tuo primo `Vagrantfile`, avviare una VM Linux, esplorare il kernel isolato via `vagrant ssh`, usare gli **Snapshot** (`save`/`restore`) per tornare indietro nel tempo in 2 secondi e gestire il ciclo di vita. |
| **Lab 01: Networking Privato, Synced Folders & Provisioning Idempotente** | [`labs/lab01-provisioning-e-networking/README.md`](./labs/lab01-provisioning-e-networking/README.md) | Configurare CPU/RAM, Port Forwarding, IP statico su rete privata, Synced Folder e scrivere uno script di **Provisioning Idempotente** che installa e configura un web server senza rompersi se rieseguito. |
| **Lab 02: Architettura Multi-Macchina (Load Balancer VM + 2 App VM + DB VM)** | [`labs/lab02-multi-machine-cluster/README.md`](./labs/lab02-multi-machine-cluster/README.md) | Progettare in un unico `Vagrantfile` (usando un loop Ruby!) un intero mini-datacenter di **4 Macchine Virtuali** su rete privata `192.168.56.0/24` con bilanciamento del carico e isolamento del database. |

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 00: Guida Completa ai Comandi CLI di Vagrant e al tuo Primo `Vagrantfile` | [MD](./docs/00_Comandi_CLI_e_Vagrantfile_Base.md) | [Dispensa PDF](./lezioni/00_Comandi_CLI_e_Vagrantfile_Base/dispensa_00_Comandi_CLI_e_Vagrantfile_Base.pdf) | [Slide PDF](./lezioni/00_Comandi_CLI_e_Vagrantfile_Base/slide_00_Comandi_CLI_e_Vagrantfile_Base.pdf) |
| **02** | Modulo 01: Hypervisor Internals — Tipo 1 vs Tipo 2, KVM/QEMU/libvirt vs VirtualBox e MicroVMs | [MD](./docs/01_Hypervisor_Internals_KVM_vs_VirtualBox.md) | [Dispensa PDF](./lezioni/01_Hypervisor_Internals_KVM_vs_VirtualBox/dispensa_01_Hypervisor_Internals_KVM_vs_VirtualBox.pdf) | [Slide PDF](./lezioni/01_Hypervisor_Internals_KVM_vs_VirtualBox/slide_01_Hypervisor_Internals_KVM_vs_VirtualBox.pdf) |
| **03** | Modulo 02: Ingegneria del `Vagrantfile` (Ruby DSL), Gestione Box e Performance delle Synced Folders | [MD](./docs/02_Vagrantfile_DSL_Boxes_e_Synced_Folders.md) | [Dispensa PDF](./lezioni/02_Vagrantfile_DSL_Boxes_e_Synced_Folders/dispensa_02_Vagrantfile_DSL_Boxes_e_Synced_Folders.pdf) | [Slide PDF](./lezioni/02_Vagrantfile_DSL_Boxes_e_Synced_Folders/slide_02_Vagrantfile_DSL_Boxes_e_Synced_Folders.pdf) |
| **04** | Modulo 03: Networking Virtuale — NAT Engine, Port Forwarding, Host-Only Private Networks e Bridged | [MD](./docs/03_Networking_Virtuale_e_Topologie_Rete.md) | [Dispensa PDF](./lezioni/03_Networking_Virtuale_e_Topologie_Rete/dispensa_03_Networking_Virtuale_e_Topologie_Rete.pdf) | [Slide PDF](./lezioni/03_Networking_Virtuale_e_Topologie_Rete/slide_03_Networking_Virtuale_e_Topologie_Rete.pdf) |
| **05** | Modulo 04: Provisioning Idempotente — Automatizzare la Configurazione con Shell, Ansible e Docker | [MD](./docs/04_Provisioning_Idempotente_Ansible_e_Docker.md) | [Dispensa PDF](./lezioni/04_Provisioning_Idempotente_Ansible_e_Docker/dispensa_04_Provisioning_Idempotente_Ansible_e_Docker.pdf) | [Slide PDF](./lezioni/04_Provisioning_Idempotente_Ansible_e_Docker/slide_04_Provisioning_Idempotente_Ansible_e_Docker.pdf) |
| **06** | Modulo 05: Multi-Machine System Design, Simulazione Data Center e Golden Images (Packer) | [MD](./docs/05_Multi_Machine_Clusters_e_System_Design.md) | [Dispensa PDF](./lezioni/05_Multi_Machine_Clusters_e_System_Design/dispensa_05_Multi_Machine_Clusters_e_System_Design.pdf) | [Slide PDF](./lezioni/05_Multi_Machine_Clusters_e_System_Design/slide_05_Multi_Machine_Clusters_e_System_Design.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
