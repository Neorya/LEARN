# 🖥️ 01. Evoluzione di Infrastruttura, OS & Virtualizzazione (TL;DR)

> **In una frase:** Si è passati dall'isolare **interi computer** (VM) all'isolare **processi** (Container), fino a combinarli con **MicroVM, OS immutabili ed eBPF** per avere velocità, sicurezza e gestione dichiarativa.

---

## 1. La Linea Temporale del Compute

```text
Bare Metal ──▶ Virtual Machines ──▶ Container (OCI) ──▶ Kubernetes ──▶ MicroVM & Wasm
 (1 app =       (Hypervisor:         (Linux namespaces   (Orchestrazione (Isolamento HW +
  1 server)      VMware, KVM)         + cgroups)          distribuita)    avvio in ms)
```

| Modello | Isolamento | Tempo avvio | Overhead | Caso d'uso tipico oggi |
| :--- | :--- | :--- | :--- | :--- |
| **Bare Metal** | Fisico (massimo) | Minuti | Zero | Database enormi, nodi GPU/AI, hypervisor, storage Ceph |
| **VM (Hypervisor)** | Kernel separato (Hardware VT-x/AMD-V) | 10–60 sec | Medio | Workload legacy, Windows Server, multi-tenancy forte |
| **Container (OCI)** | Kernel condiviso (namespaces/cgroups) | < 1 sec | Minimo | Standard de facto per microservizi, app web, CI/CD |
| **MicroVM (Firecracker / Kata)** | Kernel separato leggero | ~125 ms | Basso | Serverless (AWS Lambda), sandbox AI/codice non fidato |
| **WebAssembly (Wasm)** | Sandbox di memoria | < 1 ms | Quasi zero | Edge computing, plugin estensibili, funzioni leggere |

---

## 2. Come si Sta Muovendo Questo Mondo Oggi

### 🔄 A. Il Terremoto Post-VMware (Hypervisor & Virtualizzazione)
Dopo l'acquisizione di VMware da parte di Broadcom e il forte aumento dei costi di licenza, molte aziende stanno migrando o diversificando verso:
* **Proxmox VE** (basato su KVM/QEMU + LXC + Ceph): diventato lo standard open-source per PMI, homelab e sempre più anche in ambito enterprise.
* **KubeVirt / OpenShift Virtualization / Harvester**: far girare **VM direttamente dentro Kubernetes**, gestendo VM e container con la stessa API e gli stessi flussi GitOps.
* **Nutanix AHV & XCP-ng**: alternative iperconvergenti o basate su Xen.

### 🐳 B. Container: Oltre il Solo "Docker"
* **Docker** resta il riferimento per lo sviluppo locale e il formato delle immagini, ma in produzione l'ecosistema è standardizzato su **OCI (Open Container Initiative)**.
* **containerd** e **CRI-O** sono i runtime reali sotto Kubernetes.
* **Podman** (daemonless e *rootless* di default) è molto cresciuto in ambiente enterprise Linux (soprattutto RHEL/Fedora) per motivi di sicurezza.
* **Immagini minimali & Distroless**: si abbandonano immagini piene di shell/tool (`ubuntu`, `alpine` non hardenate) a favore di immagini **distroless**, **Chainguard/Wolfi** o multi-stage minimali per ridurre le CVE a quasi zero.

### ☸️ C. Kubernetes: Da "Nuovo Trend" a "Linux del Cloud"
* Kubernetes non è più una novità sperimentale: è diventato il **sistema operativo distribuito standard** per infrastrutture medio-grandi.
* **Trend chiave**: cluster più piccoli ma gestiti in flotta, **Gateway API** che sostituisce il vecchio Ingress, **autoscaling intelligente** (Karpenter su cloud), e Kubernetes come *control plane universale* (es. Crossplane per gestire risorse cloud, KubeVirt per le VM).
* **Realismo operativo**: per team piccoli o app semplici, oggi c'è meno "hype cieco" verso K8s — se bastano 2 container su Docker Compose, Podman Quadlet o un PaaS gestito, si evita complessità inutile.

### 🐧 D. L'Evoluzione di Linux: Immutable OS ed eBPF
Due cambiamenti enormi nel mondo Linux sistemistico:
1. **Sistemi Operativi Immutabili / Image-Based** (*Talos Linux, Fedora CoreOS, Flatcar, RHEL Image Mode / bootc*):
   * Invece di fare `apt upgrade` o `dnf update` su 500 server sperando che restino identici, il sistema operativo viene distribuito come **immagine atomica in sola lettura** (simile a un container). Se un aggiornamento fallisce, si fa rollback istantaneo al boot precedente.
   * **Talos Linux**, ad esempio, è un OS minimalissimo per Kubernetes senza nemmeno SSH o shell: si gestisce solo via API dichiarativa.
2. **eBPF (Extended Berkeley Packet Filter)**:
   * Permette di eseguire programmi sicuri e velocissimi **direttamente dentro il kernel Linux** senza scrivere moduli kernel rischiosi.
   * È il motore dietro la nuova generazione di networking (**Cilium**), sicurezza runtime (**Falco**, **Tetragon**) e osservabilità a bassissimo overhead.

---

## 🔗 Dove Approfondire in Questo Repo
* Container e internals Linux: [`01_DOCKER/README.md`](../01_DOCKER/README.md)
* Orchestrazione cloud-native: [`02_KUBERNETES/README.md`](../02_KUBERNETES/README.md)
* Hypervisor e VM riproducibili: [`03_VAGRANT/README.md`](../03_VAGRANT/README.md)
* Amministrazione Linux moderna: [`06_LINUX_SYSADMIN/README.md`](../06_LINUX_SYSADMIN/README.md)
