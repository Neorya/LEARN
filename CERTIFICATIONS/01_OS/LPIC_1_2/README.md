# Corso Completo LPIC-1 (101-500 & 102-500) e LPIC-2 (201-450 & 202-450)

Benvenuto nel percorso completo, indipendente e autosufficiente di preparazione alle certificazioni **Linux Professional Institute (LPI)** di livello **LPIC-1 (Linux Administrator)** e **LPIC-2 (Linux Engineer)**. Questo corso è progettato a livello di manuale universitario e preparazione d'esame reale: ogni argomento viene trattato dal funzionamento interno del kernel e dei demoni fino alla sintassi esatta dei file di configurazione, ai flag critici dei comandi e alle tipiche domande *fill-in-the-blank* degli esami LPI.

---

## Struttura e Blueprint Ufficiale degli Esami LPI

Per ottenere ciascuna certificazione è necessario superare **entrambi** gli esami corrispondenti. Per conseguire **LPIC-2** è inoltre obbligatorio possedere una certificazione **LPIC-1 attiva** (gli esami possono essere sostenuti in qualsiasi ordine, ma LPIC-2 viene rilasciata solo al completamento di LPIC-1).

| Certificazione | Esami Richiesti | Durata per Esame | Numero Domande | Formato Domande | Passing Score | Validità |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **LPIC-1** (Versione 5.0) | `101-500` e `102-500` | 90 minuti ciascuno | 60 domande | Scelta multipla (singola/multipla) e *fill-in-the-blank* | **500 / 800** (scala 200–800) | 5 anni (stato *Active*) |
| **LPIC-2** (Versione 4.5) | `201-450` e `202-450` | 90 minuti ciascuno | 60 domande | Scelta multipla (singola/multipla) e *fill-in-the-blank* | **500 / 800** (scala 200–800) | 5 anni (stato *Active*) |

> **Nota sul sistema dei pesi LPI:** Ogni obiettivo (*objective*) ha un peso numerico (generalmente da 1 a 8). Il peso indica approssimativamente quante domande sull'argomento compariranno all'esame reale (es. peso 4 ≈ 4 domande). Gli argomenti ad alto peso richiedono padronanza assoluta anche dei dettagli minori (path esatti, opzioni senza manpage).

---

### Blueprint LPIC-1 — Esame 101-500

| Topic | Titolo Ufficiale | Obiettivi Principali | Peso Totale | Capitolo di Riferimento |
| :--- | :--- | :--- | :---: | :--- |
| **Topic 101** | System Architecture | 101.1 Hardware (`2`), 101.2 Boot (`3`), 101.3 Runlevels / Boot Targets (`3`) | **8** | [Capitolo 01](./docs/01_lpic1_architettura_boot_package_e_gnu.md) |
| **Topic 102** | Linux Installation and Package Management | 102.1 Hard disk layout (`2`), 102.2 Boot manager (`2`), 102.3 Shared libraries (`1`), 102.4 Debian package management (`3`), 102.5 RPM & YUM/DNF (`3`), 102.6 Linux as a virtualization guest (`1`) | **12** | [Capitolo 01](./docs/01_lpic1_architettura_boot_package_e_gnu.md) |
| **Topic 103** | GNU and Unix Commands | 103.1 Command line (`4`), 103.2 Text streams (`2`), 103.3 File management (`4`), 103.4 Streams, pipes & redirects (`4`), 103.5 Processes (`4`), 103.6 Priorities (`2`), 103.7 Regex (`3`), 103.8 Basic file editing (`vi`) (`3`) | **26** | [Capitolo 01](./docs/01_lpic1_architettura_boot_package_e_gnu.md) |
| **Topic 104** | Devices, Linux Filesystems, Filesystem Hierarchy Standard | 104.1 Partitions & filesystems (`2`), 104.2 Integrity (`2`), 104.3 Mounting (`3`), 104.5 Permissions & ownership (`3`), 104.6 Hard & symbolic links (`2`), 104.7 FHS & find (`2`) | **14** | [Capitolo 01](./docs/01_lpic1_architettura_boot_package_e_gnu.md) |

### Blueprint LPIC-1 — Esame 102-500

| Topic | Titolo Ufficiale | Obiettivi Principali | Peso Totale | Capitolo di Riferimento |
| :--- | :--- | :--- | :---: | :--- |
| **Topic 105** | Shells and Shell Scripting | 105.1 Customize shell environment (`4`), 105.2 Customize or write simple scripts (`4`), 105.3 SQL data management (`2`) *(storicamente 105.3 in 102-400, ripreso in ambito scripting/dati)* | **10** | [Capitolo 02](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md) |
| **Topic 106** | User Interfaces and Desktops | 106.1 Install and configure X11 (`2`), 106.2 Graphical desktops (`1`), 106.3 Accessibility (`1`) | **4** | [Capitolo 02](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md) |
| **Topic 107** | Administrative Tasks | 107.1 Users, groups & system files (`5`), 107.2 Automate tasks (`cron`, `at`, `systemd.timer`) (`4`), 107.3 Localisation & internationalisation (`3`) | **12** | [Capitolo 02](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md) |
| **Topic 108** | Essential System Services | 108.1 System time (`NTP`/`chrony`) (`3`), 108.2 System logging (`rsyslog`/`journald`) (`4`), 108.3 Mail Transfer Agent basics (`3`), 108.4 Printers and printing (`CUPS`) (`2`) | **12** | [Capitolo 02](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md) |
| **Topic 109** | Networking Fundamentals | 109.1 Fundamentals of internet protocols (`4`), 109.2 Persistent network configuration (`4`), 109.3 Basic network troubleshooting (`4`), 109.4 Client side DNS (`2`) | **14** | [Capitolo 02](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md) |
| **Topic 110** | Security | 110.1 Perform security administration tasks (`3`), 110.2 Setup host security (`3`), 110.3 Securing data with encryption (`SSH`, `GPG`) (`4`) | **10** | [Capitolo 02](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md) |

---

### Blueprint LPIC-2 — Esame 201-450

| Topic | Titolo Ufficiale | Obiettivi Principali | Peso Totale | Capitolo di Riferimento |
| :--- | :--- | :--- | :---: | :--- |
| **Topic 200** | Capacity Planning | 200.1 Measure and Troubleshoot Resource Usage (`6`), 200.2 Predict Future Resource Needs (`2`) | **8** | [Capitolo 03](./docs/03_lpic2_capacity_kernel_startup_e_storage.md) |
| **Topic 201** | Linux Kernel | 201.1 Kernel Components (`2`), 201.2 Compiling a Linux Kernel (`3`), 201.3 Kernel Runtime Management and Troubleshooting (`4`) | **9** | [Capitolo 03](./docs/03_lpic2_capacity_kernel_startup_e_storage.md) |
| **Topic 202** | System Startup | 202.1 Customizing SysV-init Startup (`3`), 202.2 System Recovery (`4`), 202.3 Alternate Bootloaders (`GRUB Legacy`, `extlinux`, `PXE`) (`2`) | **9** | [Capitolo 03](./docs/03_lpic2_capacity_kernel_startup_e_storage.md) |
| **Topic 203** | Filesystem and Devices | 203.1 Operating the Linux Filesystem (`4`), 203.2 Maintaining a Linux Filesystem (`3`), 203.3 Creating and Configuring Filesystem Options (`autofs`, `Btrfs`, `XFS`, `SMART`) (`2`) | **9** | [Capitolo 03](./docs/03_lpic2_capacity_kernel_startup_e_storage.md) |
| **Topic 204** | Advanced Storage Device Administration | 204.1 Configuring RAID (`mdadm`) (`3`), 204.2 Adjusting Storage Device Access (`hdparm`, `sdparm`, `iSCSI`, `NVMe`, `sysctl`) (`3`), 204.3 Logical Volume Manager (`LVM`) (`3`) | **9** | [Capitolo 03](./docs/03_lpic2_capacity_kernel_startup_e_storage.md) |
| **Topic 205** | Networking Configuration | 205.1 Basic Networking Configuration (`3`), 205.2 Advanced Network Configuration and Troubleshooting (`4`), 205.3 Troubleshooting Network Issues (`4`) | **11** | [Capitolo 04](./docs/04_lpic2_networking_dns_web_e_file_sharing.md) |
| **Topic 206** | System Maintenance | 206.1 Make and install programs from source (`2`), 206.2 Backup operations (`3`), 206.3 Notify users on system-related issues (`1`) | **6** | [Capitolo 03](./docs/03_lpic2_capacity_kernel_startup_e_storage.md) & [Capitolo 04](./docs/04_lpic2_networking_dns_web_e_file_sharing.md) |

### Blueprint LPIC-2 — Esame 202-450

| Topic | Titolo Ufficiale | Obiettivi Principali | Peso Totale | Capitolo di Riferimento |
| :--- | :--- | :--- | :---: | :--- |
| **Topic 207** | Domain Name Server | 207.1 Basic DNS Server Configuration (`3`), 207.2 Create and Maintain DNS Zones (`3`), 207.3 Securing a DNS Server (`DNSSEC`, `TSIG`, `chroot`) (`2`) | **8** | [Capitolo 04](./docs/04_lpic2_networking_dns_web_e_file_sharing.md) |
| **Topic 208** | Web Services | 208.1 Implementing a Web Server (`Apache`) (`4`), 208.2 Apache Configuration for HTTPS (`3`), 208.3 Implementing a Proxy Server (`Squid`) (`2`), 208.4 Implementing Nginx as a Web Server and a Reverse Proxy (`2`) | **11** | [Capitolo 04](./docs/04_lpic2_networking_dns_web_e_file_sharing.md) |
| **Topic 209** | File Sharing | 209.1 Samba Server Configuration (`5`), 209.2 NFS Server Configuration (`3`) | **8** | [Capitolo 04](./docs/04_lpic2_networking_dns_web_e_file_sharing.md) |
| **Topic 210** | Network Client Management | 210.1 DHCP Configuration (`2`), 210.2 PAM Authentication (`3`), 210.3 LDAP Client Usage (`2`), 210.4 Configuring an OpenLDAP Server (`4`) | **11** | [Capitolo 05](./docs/05_lpic2_client_management_mail_e_sicurezza.md) |
| **Topic 211** | E-Mail Services | 211.1 Using E-Mail Servers (`Postfix`) (`4`), 211.2 Managing E-Mail Delivery (`Sieve`, `Procmail`) (`2`), 211.3 Managing Mailbox Access (`Dovecot IMAP/POP3`) (`2`) | **8** | [Capitolo 05](./docs/05_lpic2_client_management_mail_e_sicurezza.md) |
| **Topic 212** | System Security | 212.1 Configuring a Router (`iptables`, `ip6tables`, `nftables`, NAT) (`3`), 212.2 Managing FTP Servers (`vsftpd`, `Pure-FTPd`) (`2`), 212.3 Secure Shell (`OpenSSH`) (`4`), 212.4 Security Tasks (`Fail2ban`, `OpenVAS`, `Nmap`, `Snort`) (`3`), 212.5 OpenVPN (`2`) | **14** | [Capitolo 05](./docs/05_lpic2_client_management_mail_e_sicurezza.md) |

---

## Indice del Corso

### Manuali Teorici e Tecnici (`docs/`)

1. **[01 — LPIC-1 (101-500): Architettura di Sistema, Boot, Pacchetti, GNU/Unix e Filesystem](./docs/01_lpic1_architettura_boot_package_e_gnu.md)**
   - Pseudo-filesystem (`/sys`, `/proc`, `/dev`), moduli del kernel, UEFI/BIOS, GRUB2, SysVinit vs `systemd`, gestione pacchetti Debian (`dpkg`/`apt`) e RPM (`rpm`/`dnf`/`zypper`), librerie condivise, stream GNU/Unix, regex, partizionamento MBR/GPT, filesystem, permessi, link e FHS.
2. **[02 — LPIC-1 (102-500): Shell, Scripting, SQL, Servizi di Sistema, Rete e Sicurezza](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md)**
   - Ambiente shell e file di avvio Bash, scripting avanzato, fondamenti SQL (`SELECT`, `JOIN`, `GROUP BY`), X11/Wayland e accessibilità, utenti/gruppi, scheduling (`cron`, `at`, `systemd.timer`), localizzazione, `NTP`/`chrony`, `rsyslog`/`journald`, MTA, CUPS, TCP/IP e subnetting IPv4/IPv6, sicurezza host, SSH e GPG.
3. **[03 — LPIC-2 (201-450): Capacity Planning, Kernel Linux, System Startup e Storage Avanzato](./docs/03_lpic2_capacity_kernel_startup_e_storage.md)**
   - Analisi performance (`vmstat`, `iostat`, `mpstat`, `sar`, `iotop`, `collectd`, `rrdtool`), compilazione del kernel Linux (`make menuconfig`, `bzImage`, `initramfs`, `dkms`), regole `udev`, avvio avanzato e PXE/recovery, filesystem avanzati (`ext4`, `XFS`, `Btrfs`, `autofs`, SMART), RAID software (`mdadm`), LVM, iSCSI, NVMe e tuning dischi (`hdparm`/`sdparm`).
4. **[04 — LPIC-2 (201/202-450): Networking Avanzato, DNS (BIND 9), Web Services e File Sharing](./docs/04_lpic2_networking_dns_web_e_file_sharing.md)**
   - Networking avanzato (`ip`, `arp`, `nmap`, `tcpdump`, VLAN, bonding, wireless), DNS autorevole e caching con BIND 9 (file di zona, AXFR/IXFR, TSIG, DNSSEC, `dig`, `rndc`), Apache HTTP Server, Nginx reverse proxy/load balancer, Squid proxy, Samba 4 e NFSv3/NFSv4.
5. **[05 — LPIC-2 (202-450): Network Client Management, E-Mail Services e System Security](./docs/05_lpic2_client_management_mail_e_sicurezza.md)**
   - DHCP (`dhcpd`, `radvd`), PAM (`/etc/pam.d/`, control flags, moduli), OpenLDAP (LDIF, `slapd`, `ldapsearch`, SSSD), Postfix (`main.cf`, `master.cf`, code), Dovecot IMAP/POP3 e Sieve, firewalling e routing (`iptables`/`nftables`), OpenVPN, Fail2ban, OpenSSH avanzato e PKI/OpenSSL.
6. **[99 — Deep Dive Tecnico, Architetture, Matrici Decisionali e Playbook di Troubleshooting](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**
   - Diagrammi ASCII degli internals (Netfilter, NSS+PAM+SSSD, Postfix+Dovecot, UEFI+GRUB2+initramfs), matrici decisionali ("Quando usare X vs Y"), file di configurazione completi *production-ready* (BIND Split-Horizon+TSIG, Postfix Submission 587, OpenVPN `tls-crypt`, `nftables` dual-stack), 5 playbook di incident response e compendio delle 20 trappole *fill-in-the-blank*.

### Laboratori Pratici (*Learn by Doing*) (`labs/`)

- **[Lab 01 — Server DNS Autorevole BIND 9 e Reverse Proxy Nginx con TLS](./labs/lab01_bind9_dns_e_nginx_reverse_proxy/README.md)**
  - Configurazione completa passo-passo di BIND 9 (zona diretta, zona inversa, validazione con `named-checkconf`/`named-checkzone`, query `dig`) e deploy di un reverse proxy Nginx con certificato TLS generato tramite OpenSSL.
- **[Lab 02 — Capacity Planning, Regole `udev`, Stack PAM e Audit Firewall](./labs/lab02_pam_udev_e_capacity_planning/README.md)**
  - Analisi dei colli di bottiglia di sistema (`vmstat`, `iostat`, `sar`), scrittura e verifica di regole `udev` personalizzate (`udevadm`), configurazione di sicurezza PAM e audit di rete/firewall con `ss` e `iptables`/`nftables`.
- **[Lab 03 — Storage Avanzato (RAID 5 `mdadm`, LVM2, Snapshot CoW), Inode Troubleshooting e Pipeline GNU](./labs/lab03_storage_lvm_raid_e_troubleshooting_avanzato/README.md)**
  - Laboratorio riproducibile in `/tmp/` con loop devices (`losetup`): RAID 5 con hot spare e failover, LVM2 + espansione online `ext4`/`XFS` + snapshot CoW, simulazione guasto inode (`df -i`) e file eliminati aperti (`lsof +L1`), analisi log con pipeline GNU/Regex.

### Preparazione Esame e Guida Stampabile

- **[Mock Exam LPIC-1 & LPIC-2 con Soluzioni Dettagliate](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)** — 23 domande a scenario realistiche (scelta multipla, PBQ/troubleshooting e *fill-in-the-blank*) con spiegazioni approfondite di risposte corrette e distrattori.
- **[LPIC-1 & LPIC-2 Study Guide (PDF)](./LPIC_1_2_Study_Guide.pdf)** — Guida di studio impaginata in LaTeX pronta per la stampa e il ripasso rapido pre-esame.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — LPIC-1 (101-500): Architettura di Sistema, Boot, Pacchetti, GNU/Unix e Filesystem | [MD](./docs/01_lpic1_architettura_boot_package_e_gnu.md) | [Dispensa PDF](./lezioni/01_lpic1_architettura_boot_package_e_gnu/dispensa_01_lpic1_architettura_boot_package_e_gnu.pdf) | [Slide PDF](./lezioni/01_lpic1_architettura_boot_package_e_gnu/slide_01_lpic1_architettura_boot_package_e_gnu.pdf) |
| **02** | 02 — LPIC-1 (102-500): Shell, Scripting, SQL, Servizi di Sistema, Rete e Sicurezza | [MD](./docs/02_lpic1_shell_servizi_rete_e_sicurezza.md) | [Dispensa PDF](./lezioni/02_lpic1_shell_servizi_rete_e_sicurezza/dispensa_02_lpic1_shell_servizi_rete_e_sicurezza.pdf) | [Slide PDF](./lezioni/02_lpic1_shell_servizi_rete_e_sicurezza/slide_02_lpic1_shell_servizi_rete_e_sicurezza.pdf) |
| **03** | 03 — LPIC-2 (201-450): Capacity Planning, Kernel Linux, System Startup e Storage Avanzato | [MD](./docs/03_lpic2_capacity_kernel_startup_e_storage.md) | [Dispensa PDF](./lezioni/03_lpic2_capacity_kernel_startup_e_storage/dispensa_03_lpic2_capacity_kernel_startup_e_storage.pdf) | [Slide PDF](./lezioni/03_lpic2_capacity_kernel_startup_e_storage/slide_03_lpic2_capacity_kernel_startup_e_storage.pdf) |
| **04** | 04 — LPIC-2 (201/202-450): Networking Avanzato, DNS (BIND 9), Web Services e File Sharing | [MD](./docs/04_lpic2_networking_dns_web_e_file_sharing.md) | [Dispensa PDF](./lezioni/04_lpic2_networking_dns_web_e_file_sharing/dispensa_04_lpic2_networking_dns_web_e_file_sharing.pdf) | [Slide PDF](./lezioni/04_lpic2_networking_dns_web_e_file_sharing/slide_04_lpic2_networking_dns_web_e_file_sharing.pdf) |
| **05** | 05 — LPIC-2 (202-450): Network Client Management, E-Mail Services e System Security | [MD](./docs/05_lpic2_client_management_mail_e_sicurezza.md) | [Dispensa PDF](./lezioni/05_lpic2_client_management_mail_e_sicurezza/dispensa_05_lpic2_client_management_mail_e_sicurezza.pdf) | [Slide PDF](./lezioni/05_lpic2_client_management_mail_e_sicurezza/slide_05_lpic2_client_management_mail_e_sicurezza.pdf) |
| **06** | 99 — Deep Dive Tecnico, Architetture, Matrici Decisionali e Playbook di Troubleshooting (LPIC-1 & LPIC-2) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
