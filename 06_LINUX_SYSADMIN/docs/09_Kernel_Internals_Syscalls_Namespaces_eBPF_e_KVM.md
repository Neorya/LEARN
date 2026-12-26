# Modulo 09: Kernel Internals — Ring 3/0, Syscalls & vDSO, 8 Namespaces, Seccomp-BPF, eBPF & KVM

> **Livello:** Principal Linux Systems Engineer / OS & Security Bridge
> **Obiettivo:** Comprendere le fondamenta a basso livello su cui poggiano sia l'amministrazione Linux sia Docker, Kubernetes, la sicurezza moderna e la virtualizzazione: **User vs Kernel Space (Ring 3/0)**, anatomia di una **System Call** e del **vDSO**, gli **8 Linux Namespaces** (costruire un mini-container da zero con `unshare` e debuggare container distroless con `nsenter`), **Seccomp-BPF**, architettura **eBPF** (Verifier, JIT, Maps, XDP, LSM) e hypervisor **KVM/QEMU/VirtIO/`libvirt`**.

---

## 1. User Space vs Kernel Space (Ring 3 vs Ring 0), System Calls & vDSO

Le architetture CPU moderne impongono l'isolamento dei privilegi in hardware:
* **User Space (x86_64 `Ring 3` / ARM64 `EL0`)**: applicazioni, shell, Nginx, PostgreSQL. Ogni processo vede il proprio spazio di indirizzi virtuale isolato dalla **MMU**; non può eseguire istruzioni privilegiate né toccare direttamente I/O/RAM altrui (pena eccezione hardware → `SIGSEGV`).
* **Kernel Space (x86_64 `Ring 0` / ARM64 `EL1`)**: kernel Linux, scheduler, VFS, Netfilter, driver hardware.

### 1.1 Viaggio Esatto di una System Call (es. `read(fd, buf, 4096)` su x86_64)
1. Il programma chiama il wrapper C `read()` in `glibc`.
2. `glibc` inserisce il numero di syscall (`0` = `sys_read`) nel registro **`RAX`** e gli argomenti nei registri **`RDI`, `RSI`, `RDX`, `R10`, `R8`, `R9`**, poi esegue l'istruzione hardware **`syscall`**.
3. La CPU commuta **Ring 3 → Ring 0**, salva `RIP`/`RFLAGS`, cambia stack sullo **kernel stack** del thread e salta a `entry_SYSCALL_64`.
4. Il kernel esegue i controlli **Seccomp-BPF → Capabilities/DAC → LSM (SELinux/AppArmor)**, esegue `sys_read()`, mette il risultato (o `-errno`, es. `-EACCES`) in **`RAX`** e ritorna in User Space con **`sysret`**.

### 1.2 Il Trucco del **vDSO** (*Virtual Dynamic Shared Object*)
Chiamate come `clock_gettime()`, `gettimeofday()` e `getcpu()` vengono eseguite milioni di volte al secondo (es. per log, metriche, TLS). Fare un context switch Ring 3 ↔ Ring 0 ogni volta sarebbe troppo costoso!
Il kernel risolve il problema mappando una piccola libreria ELF virtuale (**`linux-vdso.so.1`**, visibile in `ldd /bin/ls`!) in sola lettura nello spazio di indirizzi di ogni processo, esponendo variabili aggiornate dal kernel (come l'orologio di sistema): la lettura avviene **interamente in User Space in ~15 nanosecondi senza mai invocare `syscall`!**

---

## 2. Gli 8 Linux Namespaces: Come Funziona Davvero un Container

Un container Linux **non è una macchina virtuale**: è un normale processo sull'host visto da `ps aux`, ma avvolto in 4 primitive del kernel:
1. **Namespaces** → isolano *cosa il processo può vedere* (PID, rete, filesystem, utenti).
2. **cgroups v2** → limitano *quante risorse può consumare* (CPU, RAM, I/O, PID).
3. **Capabilities + Seccomp-BPF** → limitano *quali syscall e privilegi può usare*.
4. **MAC (SELinux MCS / AppArmor)** → confinano l'accesso a file e socket.

### Mappa Completa degli 8 Namespaces

| Namespace | Flag `clone()` | Cosa Isola Esattamente |
| :---: | :--- | :--- |
| **`mnt`** | `CLONE_NEWNS` | Tabella dei mount point (`/`, `/proc`, filesystem privato via `pivot_root`). |
| **`pid`** | `CLONE_NEWPID` | Albero dei PID: il primo processo dentro si vede come **PID 1** (e deve fare reaping degli zombie!). |
| **`net`** | `CLONE_NEWNET` | Interfacce NIC, IP, tabelle `ip route`, porte TCP/UDP, socket Unix astratti, regole `nftables`. |
| **`uts`** | `CLONE_NEWUTS` | Hostname e NIS domain name indipendenti. |
| **`ipc`** | `CLONE_NEWIPC` | Shared memory System V, semafori e POSIX message queues. |
| **`user`** | `CLONE_NEWUSER` | Mappatura UID/GID (**Rootless containers**: `UID 0` nel namespace = `UID 1000` non privilegiato sull'host!). |
| **`cgroup`** | `CLONE_NEWCGROUP` | Vista virtualizzata della radice `/sys/fs/cgroup`. |
| **`time`** | `CLONE_NEWTIME` | Offset indipendenti per `CLOCK_MONOTONIC` e `CLOCK_BOOTTIME` (utile per migrazione/restore container). |

### Laboratorio Live: Crea un Mini-Container da Zero (`unshare`) & Debugga Distroless (`nsenter`)
```bash
# 1. Lancia una shell isolata in nuovi User, PID, UTS e Mount namespace (senza nemmeno essere root sull'host!)
unshare --user --map-root-user --pid --uts --mount --fork --mount-proc /bin/bash

# Verifica l'isolamento dentro il mini-container:
id                                     # uid=0(root) dentro, ma fuori sei un utente normale senza privilegi!
ps aux                                 # Vedi SOLO te stesso come PID 1!
hostname isolated-box && hostname      # Non tocca l'hostname dell'host!
exit

# 2. Ispeziona tutti i namespace attivi sul server:
lsns
ls -l /proc/<PID>/ns/                  # Ogni namespace ha un inode univoco (es. net:[4026532198])

# 3. SUPERPOTERE SRE: Entra nel namespace di rete di un container Kubernetes/Docker 'distroless'
#    (che non ha bash, curl, ss né tcpdump!) usando i tool installati sull'HOST:
sudo nsenter -t <CONTAINER_PID> -n ss -tulpn
sudo nsenter -t <CONTAINER_PID> -n tcpdump -i any -nn -c 30
```
*(Differenza `chroot` vs `pivot_root`: `chroot` cambia solo la root logica del processo ma può essere aggirato da `root`; i runtime container reali come `runc`/`crun` usano **`pivot_root()`** dentro un Mount Namespace per sostituire completamente `/` e smontare il vecchio filesystem dell'host!)*

---

## 3. Seccomp-BPF: Ridurre la Superficie di Attacco del Kernel

Il kernel Linux espone **> 400 syscall**, ma un normale web server ne usa meno di 60. Molte vulnerability di *kernel privilege escalation* colpiscono syscall oscure (`io_uring`, `keyctl`, `unshare`, `bpf`, `ptrace`, `kexec_load`).
**Seccomp-BPF** aggancia al processo un programma BPF eseguito dal kernel prima di ogni syscall, che decide:
* **`SECCOMP_RET_ALLOW`**: esegui normalmente.
* **`SECCOMP_RET_ERRNO`**: nega restituendo `EPERM` (gestibile pulitamente dall'app).
* **`SECCOMP_RET_LOG`**: consenti ma logga in `auditd`/`dmesg` (ottimo per creare profili!).
* **`SECCOMP_RET_KILL_PROCESS`**: uccidi immediatamente l'intero processo con `SIGSYS`!

```bash
# Verifica se un processo è protetto da Seccomp (0=Off, 1=Strict, 2=Filter BPF):
grep Seccomp /proc/<PID>/status
```
In `systemd` puoi attivarlo su qualsiasi servizio con `SystemCallFilter=@system-service` e `SystemCallFilter=~@privileged @mount @raw-io`.

---

## 4. Architettura eBPF (Extended Berkeley Packet Filter)

**eBPF** permette di estendere dinamicamente il comportamento del kernel Linux **senza scrivere né caricare moduli `.ko` pericolosi** (dove un puntatore nullo causa un Kernel Panic immediato!).

```mermaid
flowchart LR
    SRC["Codice C / Rust / bpftrace\n(User Space)"] --> CLANG["Clang/LLVM\nBytecode eBPF\n(CO-RE: Compile Once Run Everywhere)"]
    CLANG --> VER["eBPF Verifier (Kernel)\nAnalisi statica obbligatoria:\n- Zero loop infiniti\n- Zero dereference NULL/out-of-bounds\n- Stack max 512 byte"]
    VER --> JIT["JIT Compiler\nCodice macchina nativo\nx86_64 / ARM64"]
    JIT --> HOOK["Hook Points nel Kernel\nXDP | TC | kprobes | tracepoints | LSM"]
    HOOK <--> MAPS["eBPF Maps\n(Hash, Array, RingBuf)\nScambio dati Kernel <-> User Space"]
```

### I 3 Domini Rivoluzionati da eBPF
1. **Networking Ultra-Veloce (XDP & Cilium)**: **XDP (*eXpress Data Path*)** esegue codice eBPF direttamente nel driver della NIC *prima ancora che il kernel allochi `sk_buff`*, permettendo di droppare **decine di milioni di pacchetti DDoS al secondo per singolo core**! **Cilium** sostituisce le lente catene `iptables` di Kubernetes con routing e NetworkPolicy in eBPF.
2. **Osservabilità a Basso Overhead**: `bpftrace`, `bcc`, `Pixie`, `Parca` (istogrammi di latenza disco/TCP/syscall live in produzione).
3. **Runtime Security (eBPF LSM)**: **Falco** e **Cilium Tetragon** possono intercettare e **bloccare in tempo reale** un `execve()` o l'apertura di `/etc/shadow` da un container compromesso direttamente dentro il kernel!

```bash
# Ispeziona tutti i programmi e le mappe eBPF attualmente caricati nel tuo kernel:
sudo bpftool prog list
sudo bpftool map list
sudo bpftool net list                  # Mostra programmi XDP/TC agganciati alle schede di rete!
```

---

## 5. Virtualizzazione Hardware su Linux: KVM, QEMU, VirtIO & `libvirt`

A differenza dei container (kernel condiviso), **KVM (*Kernel-based Virtual Machine*)** trasforma Linux in un **Hypervisor Type-1** sfruttando le estensioni hardware **Intel VT-x** / **AMD-V** (e **EPT/NPT** per traduzione memoria a due livelli): ogni VM gira con il **proprio kernel completamente isolato**.

* **KVM** (`kvm_intel` / `kvm_amd` via `/dev/kvm`): gestisce l'esecuzione diretta delle vCPU sull'hardware fisico.
* **QEMU**: processo userspace che emula il chipset della VM (UEFI **OVMF**, bus PCI) e fornisce driver **paravirtualizzati `virtio`** (`virtio-blk`, `virtio-scsi`, `virtio-net`, `virtio-balloon`) che comunicano tramite ring buffer condivisi in memoria per prestazioni quasi native!
* **`libvirt` (`libvirtd` + CLI `virsh`)**: API e daemon di gestione enterprise (usato da RHEL, OpenStack, Vagrant-libvirt).

```bash
# 1. Verifica supporto hardware virtualizzazione (vmx = Intel VT-x, svm = AMD-V) e device /dev/kvm
grep -E -c '(vmx|svm)' /proc/cpuinfo
ls -l /dev/kvm

# 2. Comandi essenziali virsh (gestione ciclo di vita VM KVM)
virsh list --all                       # Elenca VM attive e spente
virsh dominfo vm-prod-01               # vCPU, RAM, autostart, stato
virsh console vm-prod-01               # Console seriale diretta (esci con Ctrl+])
virsh domifaddr vm-prod-01             # IP DHCP/ARP della VM
virsh snapshot-create-as vm-prod-01 pre-upgrade --description "Snapshot prima di patching"
virsh dumpxml vm-prod-01 > /backup/vm-prod-01.xml
```
