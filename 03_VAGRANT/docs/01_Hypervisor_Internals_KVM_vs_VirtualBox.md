# Modulo 01: Hypervisor Internals — Tipo 1 vs Tipo 2, KVM/QEMU/libvirt vs VirtualBox e MicroVMs

> **Obiettivo per il System Designer**: Capire cosa accade a livello di CPU, MMU (Memory Management Unit) e I/O quando avvii una Macchina Virtuale rispetto a un Container Docker. In questo modulo analizziamo l'architettura degli **Hypervisor di Tipo 1 e Tipo 2**, il funzionamento di **KVM + QEMU + `libvirt`** nel kernel Linux, la paravirtualizzazione **`virtio`** e il criterio architetturale per scegliere tra **VM tradizionali, MicroVM (Firecracker) e Container**.

---

## 1. Come Funziona Davvero la Virtualizzazione Hardware (CPU Rings, VT-x/AMD-V, EPT)

Una CPU moderna (x86_64 o ARM64) possiede livelli di privilegio hardware (su x86 chiamati **Protection Rings**, da `Ring 0` — il più privilegiato, dove gira il Kernel del sistema operativo — a `Ring 3`, dove girano le applicazioni utente).

Quando esegui un sistema operativo Guest dentro una Macchina Virtuale, anche il **Kernel Guest** si aspetta di girare in `Ring 0` per eseguire istruzioni privilegiate (configurare le tabelle delle pagine di memoria, parlare coi controller PCI, gestire gli interrupt).
Come fanno le CPU moderne a eseguire un Kernel Guest isolato a velocità quasi nativa (**~98–99% della velocità bare-metal**)?

Grazie a **tre tecnologie hardware** che un System Designer deve conoscere:

1. **Estensioni CPU `Intel VT-x` / `AMD-V` (`VMX Root` vs `VMX Non-Root`)**:
   La CPU divide fisicamente la modalità di esecuzione in due mondi:
   * **`VMX Root Mode`**: dove gira l'**Hypervisor (Host)**.
   * **`VMX Non-Root Mode`**: dove gira la **Macchina Virtuale (Guest)**. Dentro il mondo `Non-Root`, il Kernel Guest gira felicemente nel *proprio* `Ring 0` alla massima velocità della CPU fisica! Solo quando il Guest tenta di accedere a una risorsa hardware globale critica si verifica una transizione hardware (**`VM Exit`**) che passa temporaneamente il controllo all'Hypervisor (`VMX Root`), il quale emula o valida l'operazione e restituisce il controllo con una **`VM Entry`**.
2. **SLAT (*Second Level Address Translation* — Intel `EPT` / AMD `RVI`)**:
   Traduce in hardware (direttamente nella MMU del processore, senza intervento software dell'Hypervisor!) gli indirizzi di memoria **Guest Virtual $\rightarrow$ Guest Physical $\rightarrow$ Host Physical**.
3. **Paravirtualizzazione I/O (`virtio-blk` e `virtio-net`)**:
   Se l'Hypervisor dovesse *emulare via software* una vecchia scheda di rete fisica Intel e1000 o un controller SATA fisico, ogni pacchetto di rete causerebbe decine di costosi `VM Exit`!
   Con i driver **`virtio`**, il Kernel Linux Guest *sa* di essere una VM e comunica con l'Hypervisor attraverso una coda circolare in memoria condivisa ad altissima velocità (**`virtqueue` / `vhost-net`** nel kernel host), raggiungendo throughput di **10–40 Gbps** e centinaia di migliaia di IOPS!

---

## 2. Hypervisor di Tipo 1 (Bare-Metal) vs Tipo 2 (Hosted): Il Caso Speciale di KVM

```mermaid
flowchart TB
    subgraph Type1["Hypervisor Tipo 1 (Bare-Metal & Kernel-Integrated)"]
        direction TB
        VM1["VM 1 (Guest Kernel)"] & VM2["VM 2 (Guest Kernel)"] --> Hyp1["Hypervisor Diretto sull'Hardware\n(VMware ESXi / Xen / Linux KVM Kernel Module)"]
        Hyp1 --> HW1["Hardware Fisico (CPU VT-x/AMD-V, RAM, NVMe)"]
    end

    subgraph Type2["Hypervisor Tipo 2 (Hosted Application)"]
        direction TB
        VM3["VM 1 (Guest Kernel)"] & VM4["VM 2 (Guest Kernel)"] --> Hyp2["Applicazione Hypervisor\n(Oracle VirtualBox / VMware Workstation)"]
        Hyp2 --> HostOS["Sistema Operativo Host (Windows / macOS / Linux)"]
        HostOS --> HW2["Hardware Fisico"]
    end
```

### L'Architettura di KVM + QEMU + `libvirt` su Linux (Perché è superiore a VirtualBox)

Quando sei su un sistema **Linux**, hai già integrato nel tuo kernel uno degli Hypervisor più potenti del pianeta (lo stesso usato da **AWS EC2**, **Google Compute Engine** e **OpenStack**): **KVM (*Kernel-based Virtual Machine*)**!

Come lavorano insieme i 3 componenti quando usi Vagrant con il provider **`vagrant-libvirt`**?
1. **`KVM` (`/dev/kvm` — Dentro il Kernel Linux)**:
   È un modulo del kernel Linux che trasforma il kernel stesso in un **Hypervisor di Tipo 1**! Gestisce l'esecuzione diretta sulla CPU (`VT-x`/`AMD-V`) e la memoria RAM della VM. Ogni vCPU della VM è schedulata dal kernel Linux come un normale thread POSIX!
2. **`QEMU` (In User-Space)**:
   Fornisce l'emulazione dei dispositivi periferici della VM (BIOS/UEFI, bus PCI, controller `virtio`, disco `.qcow2` Copy-on-Write).
3. **`libvirt` (`libvirtd` API & CLI `virsh`)**:
   È il demone di gestione standardizzato che orchestra QEMU/KVM, i bridge di rete virtuali (`virbr0`), i firewall e i pool di storage. Il plugin **`vagrant-libvirt`** traduce il tuo `Vagrantfile` in chiamate API a `libvirtd`!

### Confronto per il System Designer: Provider `libvirt` (KVM) vs `virtualbox`

| Criterio | `libvirt` (KVM + QEMU su Linux) | `virtualbox` (Cross-Platform) |
| :--- | :--- | :--- |
| **Performance CPU & I/O Disco** | **Eccellente (~Nativa)** grazie a `vhost-net`, `virtio-blk` e immagini `.qcow2` Copy-on-Write. | **Buona**, ma con overhead maggiore su I/O disco e rete rispetto a KVM nativo. |
| **Avvio Parallelo delle VM (`vagrant up`)** | **Sì!** Può avviare 4 VM contemporaneamente in parallelo! | **Sequenziale** (avvia una VM alla volta). |
| **Clonazione Disco Base Box** | **Istantanea (<1 secondo)** tramite backing file Copy-on-Write `.qcow2`! | Copia l'intero file disco `.vmdk` (impiega 15–40 secondi per VM). |
| **Portabilità tra OS** | **Solo Linux** (o macOS via conversione QEMU). | **Universale** (funziona identico su Linux, macOS Intel e Windows). |

---

## 3. VM vs Container vs MicroVM: Quando un System Designer Sceglie una VM?

Se i container Docker sono così veloci e leggeri, **perché nel 2026 continuiamo a usare le Macchine Virtuali?**

Ecco i **4 scenari architetturali** in cui i container **non bastano** e devi progettare con Macchine Virtuali (o MicroVM):

1. **Isolamento Multi-Tenant Ostile (Esecuzione di Codice Non Fidato)**:
   Se progetti una piattaforma che esegue codice scritto dai tuoi clienti (es. AWS Lambda, GitHub Actions Runners, piattaforme di coding online), eseguire due clienti diversi in due container Docker sullo stesso kernel Linux è **troppo rischioso**: una singola vulnerabilità *zero-day* nelle ~350 system call del kernel Linux permetterebbe una *Container Escape*.
   Con una **VM (o una MicroVM come AWS Firecracker o Kata Containers)**, ogni tenant ha il **proprio Kernel Linux isolato in hardware via `VT-x`/`KVM`**.
2. **Test e Tuning a Livello di Kernel, Rete L2/L3 e Storage**:
   Un container non ha un proprio kernel: non puoi caricare moduli del kernel (`insmod`), non puoi testare versioni diverse del kernel Linux, non puoi formattare partizioni LVM/ZFS reali o testare il bootstrap di un nodo Kubernetes (`kubeadm init` con `swapoff`, `sysctl`, CNI e CSI). Con **Vagrant** puoi farlo in totale sicurezza!
3. **Sistemi Operativi Eterogenei**:
   Un container Linux può girare solo su un kernel Linux. Un Hypervisor può eseguire sullo stesso host una VM FreeBSD (es. firewall pfSense/OPNsense), una VM Windows Server e tre VM Linux con kernel diversi.
4. **Simulazione Fedele di Architetture Bare-Metal / Cloud Ibride**:
   Prima di applicare un playbook Ansible distruttivo su 20 server di produzione, un System Designer usa Vagrant per tirare su 4 VM identiche alla produzione, testa il playbook Ansible, verifica l'idempotenza e distrugge il laboratorio con `vagrant destroy -f`.
