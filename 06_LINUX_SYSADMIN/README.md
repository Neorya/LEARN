# 🐧 Linux System Administration & SRE Engineering: Corso Completo

Benvenuto nel corso **Linux System Administration: Dal Filesystem e `systemd` al Kernel Boot, Sicurezza MAC (SELinux/AppArmor), Performance eBPF & Incident Response**.
Docker, Kubernetes, Vagrant e Terraform girano tutti sopra un **Sistema Operativo Linux**. Conoscere davvero Linux da **System Administrator / SRE** è il vero "superpotere" che ti permette di capire cosa accade sotto la superficie quando un disco si riempie di inode, un servizio non si avvia, SELinux blocca un proxy, un server non fa più boot o il Load Average schizza alle stelle.

---

## 📚 Materiali PDF Pronti per lo Studio

1. 📘 **[`Linux_SysAdmin_Masterbook.pdf`](./Linux_SysAdmin_Masterbook.pdf)**
   *Manuale di riferimento di Amministrazione di Sistema Linux* (moduli base 00–05).
2. ⚡ **[`Linux_SysAdmin_CheatSheet.pdf`](./Linux_SysAdmin_CheatSheet.pdf)**
   *Riferimento rapido 1-pagina landscape*: i 60 secondi di Performance Audit (Metodo USE), tabella permessi ottali & speciali, comandi `systemctl`/`journalctl`, `ss`/`ip`/`dig`, LVM resize, SSH Tunneling (`-L`, `-R`, `-D`) e diagnosi emergenze.

---

## 🗺️ Mappa del Corso Completo (`docs/`, Moduli 00 → 09)

```mermaid
flowchart LR
    M0["00. FHS, VFS/Inode,\nIdentità & DAC/ACL"] --> M1["01. Processi, Scheduler,\nsystemd & journald"]
    M1 --> M2["02. Storage I/O Stack,\nLVM, RAID & SMART"]
    M2 --> M3["03. Packet Flow, Conntrack,\nVLAN/Netns, WireGuard & SSH"]
    M3 --> M4["04. Performance USE,\nSlab/THP, perf & eBPF"]
    M4 --> M5["05. Hardening CIS, Backup\n& Forensics Playbooks"]
    M5 --> M6["06. UEFI/Secure Boot,\nGRUB2, Kernel & Pacchetti"]
    M6 --> M7["07. PAM, Capabilities,\nSELinux, Auditd & LUKS2"]
    M7 --> M8["08. Chrony/PTP, Logrotate,\nNginx, Cgroups v2 & NFSv4"]
    M8 --> M9["09. Kernel Internals,\nSyscalls, Namespaces & KVM"]
```

### Parte I — Fondamenta Operative del SysAdmin
* **[Modulo 00 — Filesystem FHS, Inode & Link, Utenti/Sudoers, Permessi POSIX, Special Bits e ACL](./docs/00_Filesystem_FHS_Permessi_ACL_e_Utenti.md)**
  * *Cosa imparerai*: FHS completo (`/boot`, `/etc`, `/var`, `/proc`, `/sys`, `/run`, `/dev`), **inode, hard link vs symlink**, `/etc/passwd` & `/etc/shadow`, `useradd`/`usermod`/`chage`, **`visudo`** e trappole privilege escalation, permessi `rwx` (file vs directory), **SUID/SGID/Sticky Bit**, `umask`, **ACL (`setfacl`)** e attributi estesi (`chattr +i/+a`).
* **[Modulo 01 — Processi, `/proc`, Segnali POSIX, `lsof`/`strace`, `systemd` e `journald`](./docs/01_Processi_Segnali_Systemd_e_Journald.md)**
  * *Cosa imparerai*: Ciclo di vita `fork`/`exec`/`wait`, stati (`R`, `S`, **`D`**, **`Z`**), radiografia `/proc/<PID>/`, `pstree`, `pgrep`, **`lsof +L1`**, **`strace`**, segnali POSIX e priorità (`nice`/`ionice`), **`systemd` drop-in override (`systemctl edit`)**, unit `.service` con sandboxing del kernel, `systemd.timer` e **`journalctl`**.
* **[Modulo 02 — Storage, Partizioni, Filesystem, Inode, `/etc/fstab`, LVM, RAID e Salute Dischi](./docs/02_Storage_Dischi_Partizioni_LVM_RAID_e_Mount.md)**
  * *Cosa imparerai*: `lsblk`, `blkid`, **esaurimento degli Inode (`df -i`)**, GPT vs MBR, confronto reale **`ext4` / `XFS` / `Btrfs` / `ZFS`**, montaggio sicuro in **`/etc/fstab` (`UUID`, `nofail`, `noatime`, `findmnt --verify`)**, **LVM completo (`PV` → `VG` → `LV`, resize a caldo `-r`, snapshot CoW)**, **RAID `mdadm`**, **SMART (`smartctl`/`nvme`)** e Swapfile.
* **[Modulo 03 — Linux Networking (`iproute2`), Configurazione Persistente, DNS, `tcpdump`, Firewall (`nftables`) e SSH](./docs/03_Linux_Networking_DNS_Firewall_e_SSH_Hardening.md)**
  * *Cosa imparerai*: `iproute2` e `ss -tulpn` (stati `CLOSE-WAIT`/`SYN-RECV`), config persistente **`nmcli`** e **`netplan try`**, troubleshooting L2 → L7 (`dig`, `mtr`, `nc`, `tcpdump`, `curl`), **`nftables`** nativo + `ufw`/`firewalld`, **SSH Hardening**, `~/.ssh/config` e **SSH Tunneling (`-L`, `-R`, `-D`, `-J`)**.

### Parte II — SRE, Performance, Hardening & Incident Response
* **[Modulo 04 — Performance Troubleshooting (Metodo USE, Profiling & eBPF), Memoria Linux, OOM e `sysctl`](./docs/04_Performance_Troubleshooting_Kernel_Sysctl_e_USE_Method.md)**
  * *Cosa imparerai*: Checklist SRE 60 secondi (10 comandi USE), `vmstat` e **CPU Steal (`st`)**, memoria Linux (**Page Cache**, `free` vs `available`, `RSS` vs `VSZ`), **PSI (`/proc/pressure/*`)**, **OOM Killer (`oom_score_adj`)**, Load Average reale, profiling moderno (**`perf` ed eBPF/bcc**), `ulimit -n` e tuning **`sysctl`** (incluso TCP BBR).
* **[Modulo 05 — Server Hardening, Strategia Backup 3-2-1-1-0 e Incident Response Playbooks](./docs/05_Security_Hardening_Backup_Incident_Response_e_Case_Studies.md)**
  * *Cosa imparerai*: Baseline di hardening (incluso `sysctl` security e `lynis`), strategia Backup **3-2-1-1-0** (`rsync`, **`restic`** cifrato/deduplicato), e **6 Playbook di Incident Response** (file cancellato ancora aperto, esaurimento inode, High Load I/O Wait, OOM Killer, **triage di sospetta compromissione**, servizio `systemd` in crash).

### Parte III — Internals, Sicurezza Enterprise & Servizi Core
* **[Modulo 06 — Boot Process (UEFI, GRUB2, `initramfs`), Moduli Kernel, Recovery & Package Management](./docs/06_Boot_Process_GRUB_Initramfs_Kernel_e_Package_Management.md)**
  * *Cosa imparerai*: Sequenza di boot completa UEFI → GRUB2 → Kernel → `initramfs` → `systemd`, `systemd-analyze blame`, **recovery password `root` (`rd.break`/`init=/bin/bash`) e `chroot` da Live ISO**, moduli kernel (`lsmod`, `modprobe`, blacklist), **APT/dpkg vs DNF/RPM** (verifica integrità `rpm -Va`, rollback `dnf history`, pinning) e librerie dinamiche (`ldd`/`ldconfig`).
* **[Modulo 07 — Sicurezza Avanzata Linux: PAM, Capabilities, SELinux, AppArmor, `auditd`, LUKS e TLS](./docs/07_Linux_Security_MAC_SELinux_AppArmor_PAM_Auditd_e_Capabilities.md)**
  * *Cosa imparerai*: Architettura **PAM** (`/etc/pam.d/`), **Linux Capabilities** (`setcap`/`getcap`), **SELinux** (contesti `-Z`, `semanage`, `restorecon`, booleani, `ausearch | audit2why`), **AppArmor**, **Linux Audit Framework (`auditd`)**, cifratura dischi **LUKS (`cryptsetup`)** e gestione certificati **TLS/OpenSSL**.
* **[Modulo 08 — Servizi Core di Produzione: Chrony/PTP, `logrotate`, Nginx Internals, Cgroups v2 & NFSv4/Samba](./docs/08_Servizi_Core_NTP_Logrotate_Nginx_Cgroups_v2_e_File_Sharing.md)**
  * *Cosa imparerai*: Sincronizzazione temporale (**Chrony *slew* vs *step* & PTP**), **`logrotate`** (`postrotate` vs `copytruncate`), **Nginx Internals** (`epoll`, calcolo worker, rate limiting, `502`/`504`/`499`), **cgroups v2 grezzi (`/sys/fs/cgroup/`)**, **NFSv4 (`hard` vs `soft`, `root_squash`)** e **Samba/SMB3 (`seal`)**.
* **[Modulo 09 — Kernel Internals: User/Kernel Space, Syscalls, Namespaces, Seccomp-BPF, eBPF & KVM](./docs/09_Kernel_Internals_Syscalls_Namespaces_eBPF_e_KVM.md)**
  * *Cosa imparerai*: **Ring 3 vs Ring 0**, meccanismo syscall & **vDSO**, gli **8 Linux Namespaces** (creare un mini-container con **`unshare`** e debuggare container distroless con **`nsenter`**), **Seccomp-BPF**, architettura **eBPF** (Verifier, JIT, XDP, Maps, `bpftool`) e virtualizzazione hardware **KVM/QEMU/`virsh`**.

---

## 🧪 Laboratori Pratici Guidati Passo-Passo (`labs/`)

Tutti i laboratori sono sicuri ed eseguibili nella tua directory utente (senza rischiare di danneggiare il sistema operativo!):

| Laboratorio | Tutorial Passo-Passo | Competenze da SysAdmin che Praticherai |
| :--- | :--- | :--- |
| **Lab 00: Permessi, SGID, Sticky Bit, Segnali & File Fantasma (`lsof`)** | [`labs/lab00-permessi-utenti-e-processi/README.md`](./labs/lab00-permessi-utenti-e-processi/README.md) | Calcolare e applicare permessi ottali, testare `umask`, ispezionare `/proc/<pid>`, inviare segnali POSIX e **riprodurre il famoso bug del "file cancellato ma ancora aperto che riempie il disco"** trovandolo con `lsof`! |
| **Lab 01: Scrivere un Servizio `systemd` Hardened & un `systemd.timer`** | [`labs/lab01-systemd-service-e-timers/README.md`](./labs/lab01-systemd-service-e-timers/README.md) | Creare un vero servizio gestito da `systemd` (`--user`) con auto-restart (`Restart=on-failure`), limiti memoria, `systemd.timer` e ispezionarne i log in `journalctl`! |
| **Lab 02: Audit SRE di 60 Secondi (Rete, DNS, Performance & `sysctl`)** | [`labs/lab02-troubleshooting-networking-e-performance/README.md`](./labs/lab02-troubleshooting-networking-e-performance/README.md) | Eseguire un check-up completo del tuo sistema Linux (`ss -tulpn`, `ip route`, `dig`, `free -h`, `vmstat`, `df -i`, `ulimit -n`, parametri `sysctl`) imparando a leggere ogni metrica come un Senior SRE. |
