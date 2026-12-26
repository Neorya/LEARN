# 🐧 Linux System Administration & SRE Engineering: Corso Universitario Completo

Benvenuto nel corso **Linux System Administration & SRE Engineering: Dal Filesystem e VFS al Kernel Boot, Sicurezza MAC (SELinux/AppArmor), Performance eBPF & Kernel Internals**.
Ogni modulo è strutturato come una vera unità didattica universitaria con **Appunti Markdown (`docs/`)**, **Dispensa Universitaria LaTeX→PDF (`lezioni/`)**, **Slide Beamer 16:9→PDF (`lezioni/`)** e **Laboratori Pratici (`labs/`)**.

---

## 📚 Materiali Generali del Corso

1. 📘 **[`Linux_SysAdmin_Masterbook.pdf`](./Linux_SysAdmin_Masterbook.pdf)** — Manuale compatto di riferimento rapido.
2. ⚡ **[`Linux_SysAdmin_CheatSheet.pdf`](./Linux_SysAdmin_CheatSheet.pdf)** — CheatSheet 1-pagina landscape per audit SRE 60s ed emergenze.
3. 🎓 **[Manifesto degli Studi Universitario](../00_TLDR_MONDO_IT_E_TREND_SISTEMISTICI/MANIFESTO_UNIVERSITARIO/Manifesto_degli_Studi_LEARN.pdf)** • **[Slide Prolusione](../00_TLDR_MONDO_IT_E_TREND_SISTEMISTICI/MANIFESTO_UNIVERSITARIO/Slide_Presentazione_Corso_di_Laurea_LEARN.pdf)**
4. 📖 **Biblioteca Esterna Integrata (`BOOKS_FREE_PDF/`)**: *The Linux Command Line* (Shotts), *OSTEP* (68 cap.), *xv6 MIT*, *Computer Networks* (Dordal), *Beej's C & Network*, *Modern C*.

---

## 🗺️ Programma del Corso (`docs/` + `lezioni/` — Moduli 00 → 09)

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

| Mod. | Argomento del Corso | Appunti MD (`docs/`) | Dispensa PDF (`lezioni/`) | Slide Beamer 16:9 (`lezioni/`) |
| :---: | :--- | :--- | :--- | :--- |
| **00** | **FHS, Layer VFS, Inode, Identità/NSS, DAC, ACL Mask & `xattr`** | [MD](./docs/00_Filesystem_FHS_Permessi_ACL_e_Utenti.md) | [Dispensa PDF](./lezioni/00_FHS_VFS_Inode_Identita_Permessi/Dispensa_Lezione_01_VFS_Inode_Identita_Permessi.pdf) | [Slide PDF](./lezioni/00_FHS_VFS_Inode_Identita_Permessi/Slide_Lezione_01_VFS_Inode_Identita_Permessi.pdf) |
| **01** | **Processi, `task_struct`, Scheduler CFS/EEVDF, `/proc`, `systemd` & `journald`** | [MD](./docs/01_Processi_Segnali_Systemd_e_Journald.md) | [Dispensa PDF](./lezioni/01_Processi_Scheduler_Systemd_Journald/dispensa_lezione_02.pdf) | [Slide PDF](./lezioni/01_Processi_Scheduler_Systemd_Journald/slide_lezione_02.pdf) |
| **02** | **Storage I/O Stack, Filesystem, `/etc/fstab`, LVM, RAID & SMART** | [MD](./docs/02_Storage_Dischi_Partizioni_LVM_RAID_e_Mount.md) | [Dispensa PDF](./lezioni/02_Storage_IO_LVM_RAID_SMART/dispensa_lezione_03.pdf) | [Slide PDF](./lezioni/02_Storage_IO_LVM_RAID_SMART/slide_lezione_03.pdf) |
| **03** | **Packet Flow, `iproute2`, Conntrack, TCP/PMTUD, VLAN/Netns, `nftables`, WireGuard & SSH** | [MD](./docs/03_Linux_Networking_DNS_Firewall_e_SSH_Hardening.md) | [Dispensa PDF](./lezioni/03_Networking_Conntrack_Nftables_WireGuard_SSH/dispensa_lezione_04.pdf) | [Slide PDF](./lezioni/03_Networking_Conntrack_Nftables_WireGuard_SSH/slide_lezione_04.pdf) |
| **04** | **Performance USE, Memoria Virtuale/Slab/THP, `perf`/Flame Graphs, eBPF & `sysctl`** | [MD](./docs/04_Performance_Troubleshooting_Kernel_Sysctl_e_USE_Method.md) | [Dispensa PDF](./lezioni/04_Performance_USE_Memoria_eBPF_Sysctl/dispensa_lezione_05.pdf) | [Slide PDF](./lezioni/04_Performance_USE_Memoria_eBPF_Sysctl/slide_lezione_05.pdf) |
| **05** | **CIS Hardening, Backup 3-2-1-1-0 (`restic`/PITR) & Incident Response Forense** | [MD](./docs/05_Security_Hardening_Backup_Incident_Response_e_Case_Studies.md) | [Dispensa PDF](./lezioni/05_Hardening_Backup_Incident_Response/dispensa_lezione_06.pdf) | [Slide PDF](./lezioni/05_Hardening_Backup_Incident_Response/slide_lezione_06.pdf) |
| **06** | **Boot UEFI/Secure Boot/GRUB2/`initramfs`, Moduli Kernel/DKMS & Package Internals** | [MD](./docs/06_Boot_Process_GRUB_Initramfs_Kernel_e_Package_Management.md) | [Dispensa PDF](./lezioni/06_Boot_GRUB2_Kernel_Pacchetti/dispensa_lezione_07.pdf) | [Slide PDF](./lezioni/06_Boot_GRUB2_Kernel_Pacchetti/slide_lezione_07.pdf) |
| **07** | **Sicurezza Enterprise: PAM, 5 Set Capabilities, SELinux/AppArmor, `auditd`, LUKS2 & PKI** | [MD](./docs/07_Linux_Security_MAC_SELinux_AppArmor_PAM_Auditd_e_Capabilities.md) | [Dispensa PDF](./lezioni/07_Sicurezza_PAM_Capabilities_SELinux_LUKS2/dispensa_lezione_08.pdf) | [Slide PDF](./lezioni/07_Sicurezza_PAM_Capabilities_SELinux_LUKS2/slide_lezione_08.pdf) |
| **08** | **Servizi Core: Chrony/PTP, `logrotate`, Nginx `epoll`, Cgroups v2 & NFSv4/Samba** | [MD](./docs/08_Servizi_Core_NTP_Logrotate_Nginx_Cgroups_v2_e_File_Sharing.md) | [Dispensa PDF](./lezioni/08_Servizi_Core_Chrony_Nginx_Cgroups_NFS/dispensa_lezione_09.pdf) | [Slide PDF](./lezioni/08_Servizi_Core_Chrony_Nginx_Cgroups_NFS/slide_lezione_09.pdf) |
| **09** | **Kernel Internals: Ring 3/0, Syscalls/vDSO, 8 Namespaces, Seccomp-BPF, eBPF & KVM** | [MD](./docs/09_Kernel_Internals_Syscalls_Namespaces_eBPF_e_KVM.md) | [Dispensa PDF](./lezioni/09_Kernel_Internals_Namespaces_eBPF_KVM/dispensa_lezione_10.pdf) | [Slide PDF](./lezioni/09_Kernel_Internals_Namespaces_eBPF_KVM/slide_lezione_10.pdf) |

---

## 🧪 Laboratori Pratici Guidati Passo-Passo (`labs/`)

| Laboratorio | Tutorial Passo-Passo | Competenze Praticate |
| :--- | :--- | :--- |
| **Lab 00: Permessi, SGID, Sticky Bit, Segnali & File Fantasma (`lsof`)** | [`labs/lab00-permessi-utenti-e-processi/README.md`](./labs/lab00-permessi-utenti-e-processi/README.md) | Permessi ottali, `umask`, `/proc/<pid>`, segnali POSIX e bug del file cancellato ancora aperto (`lsof +L1`). |
| **Lab 01: Servizio `systemd` Hardened & `systemd.timer`** | [`labs/lab01-systemd-service-e-timers/README.md`](./labs/lab01-systemd-service-e-timers/README.md) | Servizio `systemd` con `Restart=on-failure`, limiti memoria, `systemd.timer` e `journalctl`. |
| **Lab 02: Audit SRE di 60 Secondi (Rete, DNS, Performance & `sysctl`)** | [`labs/lab02-troubleshooting-networking-e-performance/README.md`](./labs/lab02-troubleshooting-networking-e-performance/README.md) | Check-up completo (`ss -tulpn`, `ip route`, `dig`, `free -h`, `vmstat`, `df -i`, `ulimit -n`, `sysctl`). |
