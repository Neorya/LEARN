# 🎓 UNIVERSITY_COURSES — Corsi Universitari, Dispense LaTeX/PDF & Slide Beamer

Questa cartella raccoglie il percorso accademico strutturato sull'intera Accademia **LEARN**, organizzato come un vero **Corso di Laurea Universitario** con **Dispense LaTeX→PDF** (con quesiti d'esame svolti e rimandi ai capitoli esatti in [`BOOKS_FREE_PDF/`](../BOOKS_FREE_PDF/README.md)) e **Slide Beamer 16:9→PDF**.

---

## 📚 00 — Manifesto degli Studi & Lezione Introduttiva (`00_MANIFESTO_DEGLI_STUDI/`)

| Materiale | File PDF | Sorgente LaTeX | Descrizione |
| :--- | :--- | :--- | :--- |
| 📘 **Manifesto degli Studi & Sillabo Completo** | [`Manifesto_degli_Studi_LEARN.pdf`](./00_MANIFESTO_DEGLI_STUDI/Manifesto_degli_Studi_LEARN.pdf) | [`manifesto_studi.tex`](./00_MANIFESTO_DEGLI_STUDI/src_latex/manifesto_studi.tex) | Spiegazione accademica di **tutti i 6 corsi Core, tutti i 10 indirizzi di certificazione (36+ percorsi), Scienze (Chimica & Fisica)**, CFU, propedeuticità, 3 Curriculum Tipo e bibliografia. |
| 🎞️ **Slide Beamer — Lezione Introduttiva (16:9)** | [`Slide_Presentazione_Corso_di_Laurea_LEARN.pdf`](./00_MANIFESTO_DEGLI_STUDI/Slide_Presentazione_Corso_di_Laurea_LEARN.pdf) | [`slide_manifesto.tex`](./00_MANIFESTO_DEGLI_STUDI/src_latex/slide_manifesto.tex) | 10 slide universitarie della prolusione del professore. |

---

## 🐧 01 — Corso Universitario di Sistemi Operativi & Amministrazione Linux/SRE (`01_LINUX_SYSADMIN_SRE/` — Completo: 10 Lezioni, 20 PDF!)

| Lezione | Dispensa LaTeX→PDF | Slide Beamer 16:9→PDF | Risorse Collegate (Workspace & `BOOKS_FREE_PDF/`) |
| :--- | :--- | :--- | :--- |
| **Lez. 01** — FHS, Layer VFS, Inode, Identità/NSS, DAC, ACL Mask & `xattr` | [`Dispensa_Lezione_01`](01_LINUX_SYSADMIN_SRE/Lezione_01_FHS_VFS_Inode_Identita_e_Permessi/Dispensa_Lezione_01_VFS_Inode_Identita_Permessi.pdf) | [`Slide_Lezione_01`](01_LINUX_SYSADMIN_SRE/Lezione_01_FHS_VFS_Inode_Identita_e_Permessi/Slide_Lezione_01_VFS_Inode_Identita_Permessi.pdf) | `06_LINUX/docs/00`, `labs/lab00`, *Shotts* Cap. 1–4/9, *OSTEP* `29`/`34` |
| **Lez. 02** — Processi, `task_struct`, Scheduler CFS/EEVDF, `/proc`, `systemd` & `journald` | [`dispensa_lezione_02.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_02_Processi_Scheduler_Systemd_e_Journald/dispensa_lezione_02.pdf) | [`slide_lezione_02.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_02_Processi_Scheduler_Systemd_e_Journald/slide_lezione_02.pdf) | `06_LINUX/docs/01`, `labs/lab01`, *OSTEP* `08`/`14`/`26`/`31`, *Shotts* Cap. 10 |
| **Lez. 03** — Storage I/O Stack, Filesystem, `/etc/fstab`, LVM, RAID & SMART | [`dispensa_lezione_03.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_03_Storage_IO_LVM_RAID_e_SMART/dispensa_lezione_03.pdf) | [`slide_lezione_03.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_03_Storage_IO_LVM_RAID_e_SMART/slide_lezione_03.pdf) | `06_LINUX/docs/02`, *OSTEP* `17`/`23`/`43`/`51` |
| **Lez. 04** — Packet Flow, `iproute2`, `nf_conntrack`, TCP/PMTUD, VLAN/Netns, `nftables`, WireGuard & SSH | [`dispensa_lezione_04.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_04_Networking_Conntrack_Nftables_WireGuard_e_SSH/dispensa_lezione_04.pdf) | [`slide_lezione_04.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_04_Networking_Conntrack_Nftables_WireGuard_e_SSH/slide_lezione_04.pdf) | `06_LINUX/docs/03`, `labs/lab02`, *Dordal*, *Beej Network* |
| **Lez. 05** — Performance USE, Memoria Virtuale/Slab/THP, `perf`/Flame Graphs, eBPF & `sysctl` | [`dispensa_lezione_05.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_05_Performance_USE_Memoria_eBPF_e_Sysctl/dispensa_lezione_05.pdf) | [`slide_lezione_05.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_05_Performance_USE_Memoria_eBPF_e_Sysctl/slide_lezione_05.pdf) | `06_LINUX/docs/04`, `labs/lab02`, *OSTEP* `09`/`37`/`41`/`49` |
| **Lez. 06** — CIS Hardening, Backup 3-2-1-1-0 (`restic`/PITR) & Incident Response Forense | [`dispensa_lezione_06.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_06_Hardening_Backup_e_Incident_Response/dispensa_lezione_06.pdf) | [`slide_lezione_06.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_06_Hardening_Backup_e_Incident_Response/slide_lezione_06.pdf) | `06_LINUX/docs/05`, `Security+`, `Digital Forensics` |
| **Lez. 07** — Boot UEFI/Secure Boot/GRUB2/`initramfs`, Moduli Kernel/DKMS & Package Internals | [`dispensa_lezione_07.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_07_Boot_GRUB2_Kernel_e_Pacchetti/dispensa_lezione_07.pdf) | [`slide_lezione_07.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_07_Boot_GRUB2_Kernel_e_Pacchetti/slide_lezione_07.pdf) | `06_LINUX/docs/06`, `RHCSA`, `LPIC-1/2` |
| **Lez. 08** — Sicurezza Enterprise: PAM, 5 Set Capabilities, SELinux/AppArmor, `auditd`, LUKS2 & PKI/mTLS | [`dispensa_lezione_08.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_08_Sicurezza_PAM_Capabilities_SELinux_Auditd_e_LUKS2/dispensa_lezione_08.pdf) | [`slide_lezione_08.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_08_Sicurezza_PAM_Capabilities_SELinux_Auditd_e_LUKS2/slide_lezione_08.pdf) | `06_LINUX/docs/07`, `RHCSA`, `Security+`, `OSCP` |
| **Lez. 09** — Servizi Core: Chrony/PTP, `logrotate`, Nginx `epoll`, Cgroups v2 & NFSv4/Samba | [`dispensa_lezione_09.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_09_Servizi_Core_Chrony_Logrotate_Nginx_Cgroups_NFS/dispensa_lezione_09.pdf) | [`slide_lezione_09.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_09_Servizi_Core_Chrony_Logrotate_Nginx_Cgroups_NFS/slide_lezione_09.pdf) | `06_LINUX/docs/08`, `LPIC-2` |
| **Lez. 10** — Kernel Internals: Ring 3/0, Syscalls/vDSO, 8 Namespaces, Seccomp-BPF, eBPF & KVM | [`dispensa_lezione_10.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_10_Kernel_Internals_Namespaces_eBPF_e_KVM/dispensa_lezione_10.pdf) | [`slide_lezione_10.pdf`](01_LINUX_SYSADMIN_SRE/Lezione_10_Kernel_Internals_Namespaces_eBPF_e_KVM/slide_lezione_10.pdf) | `06_LINUX/docs/09`, `01_DOCKER`, *xv6 MIT*, *OSTEP* `20`/`52` |
