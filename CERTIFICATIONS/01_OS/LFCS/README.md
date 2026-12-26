# LFCS — Linux Foundation Certified System Administrator

> **Corso Completo, Indipendente e Autosufficiente (Livello Manuale Tecnico / Esame Reale)**  
> Lingua: **Italiano** | Target: **Ubuntu 22.04/24.04 LTS (Ambiente Ufficiale LFCS)** e concetti cross-distro RHEL/Rocky Linux.

---

## 1. Blueprint Ufficiale dell'Esame LFCS

La certificazione **Linux Foundation Certified System Administrator (LFCS)** attesta la capacità pratica di progettare, installare, configurare e gestire un sistema Linux in produzione, operando interamente da riga di comando sotto vincoli temporali stringenti.

| Caratteristica | Dettaglio Ufficiale |
| :--- | :--- |
| **Codice Esame** | `LFCS` |
| **Ente Certificatore** | The Linux Foundation |
| **Formato** | **100% Performance-Based (pratico)** — nessuna domanda a scelta multipla; si esegue in un terminale remoto live tramite browser (PSI Bridge) |
| **Sistema Operativo d'Esame** | **Ubuntu LTS** (storicamente era selezionabile CentOS/Ubuntu; l'edizione corrente usa Ubuntu LTS come distribuzione di riferimento) |
| **Durata** | **2 ore (120 minuti)** |
| **Passing Score** | **66%** |
| **Validità della Certificazione** | **2 anni** (24 mesi) |
| **Retake Policy** | 1 retake gratuito incluso nell'acquisto dell'esame |
| **Risorse Consentite** | Documentazione locale di sistema (`man`, `info`, `/usr/share/doc`, `--help`, `tldr` se presente) — nessun accesso a Internet o documentazione esterna |

### Domini Ufficiali e Pesi Percentuali

```mermaid
flowchart LR
    LFCS["Esame LFCS (100%)"]
    LFCS --> D1["Operations Deployment (25%)"]
    LFCS --> D2["Networking (25%)"]
    LFCS --> D3["Storage (20%)"]
    LFCS --> D4["Essential Commands (20%)"]
    LFCS --> D5["Users and Groups (10%)"]
```

| # | Dominio Ufficiale | Peso % | Argomenti Principali |
| :---: | :--- | :---: | :--- |
| **1** | **Operations Deployment** | **25%** | Parametri kernel a runtime (`sysctl`), boot e GRUB2, gestione servizi e unit `systemd`, timer, `journalctl`, package management (`apt`/`dpkg` e confronto `dnf`/`rpm`), Git per sysadmin, container (Docker/Podman), VM (KVM/`virsh`), `cron`/`at`, logging (`rsyslog`, `logrotate`). |
| **2** | **Networking** | **25%** | Stack TCP/IP, `iproute2` (`ip`), configurazione persistente con **Netplan** e `nmcli`, risoluzione DNS (`systemd-resolved`, `/etc/hosts`, `dig`), routing statico e IP forwarding, firewalling (**nftables**/**iptables**/**ufw**), hardening SSH e tunneling, time sync (`chrony`/`systemd-timesyncd`), reverse proxy/web server (Nginx/Apache), diagnostica (`ss`, `tcpdump`, `nc`, `curl`). |
| **3** | **Storage** | **20%** | Dischi a blocchi (`lsblk`, `blkid`, `fdisk`, `parted`, `gdisk`), filesystem (`ext4`, `xfs`, `btrfs`, `vfat`), mount persistenti (`/etc/fstab`, `.mount` unit), **LVM** completo (PV, VG, LV, snapshot, resize, thin pool), **Software RAID (`mdadm`)**, cifratura **LUKS/dm-crypt** (`cryptsetup`, `/etc/crypttab`), swap, NFS/Samba, quote disco. |
| **4** | **Essential Commands** | **20%** | Gerarchia FHS, ricerca file (`find`, `locate`), archivi e compressione (`tar`, `gzip`, `bzip2`, `xz`), hard/soft link, redirezione I/O e pipe, elaborazione testo (`grep`, `sed`, `awk`, `cut`, `sort`, `uniq`, `tr`), editor (`vim`/`nano`), gestione processi, priorità (`nice`/`renice`), segnali (`SIGTERM`, `SIGKILL`, `SIGHUP`), documentazione locale. |
| **5** | **Users and Groups** | **10%** | Account e gruppi (`/etc/passwd`, `/etc/shadow`, `/etc/group`, `/etc/gshadow`), scadenza password (`chage`), scheletro `/etc/skel`, privilegi `sudo` e `visudo`, permessi POSIX, bit speciali (SUID, SGID, Sticky Bit), **ACL** (`setfacl`/`getfacl`), attributi estesi (`chattr`/`lsattr`), limiti risorse **PAM** (`/etc/security/limits.conf`), **AppArmor** e confronto con SELinux. |

---

## 2. Indice del Corso

### Capitoli Teorico-Pratici (`docs/`)

1. **[Capitolo 1 — Essential Commands, Text Processing e Gestione Processi](./docs/01_essential_commands_e_text_processing.md)**  
   FHS, `find`, `tar` e compressione, inode e link, file descriptor e pipe, regex POSIX/ERE, `grep`, `sed`, `awk`, pipeline di elaborazione testo, `vim`, ciclo di vita dei processi, `nice`/`renice` e segnali.
2. **[Capitolo 2 — Operations Deployment, systemd, Virtualizzazione e Container](./docs/02_operations_deployment_systemd_e_container.md)**  
   Parametri kernel (`sysctl`, `/proc/sys`), processo di boot e GRUB2, architettura `systemd` (unit custom, drop-in override, target, timer, `journalctl`), gestione pacchetti (`apt`/`dpkg` vs `dnf`/`rpm`), Git per sysadmin, Docker/Podman, KVM/`virsh`, `cron`/`at`, `rsyslog` e `logrotate`.
3. **[Capitolo 3 — Networking, Netplan, Firewall e Servizi di Rete](./docs/03_networking_netplan_firewall_e_servizi.md)**  
   Stack TCP/IP Linux, `iproute2`, Netplan e NetworkManager (`nmcli`), DNS e `systemd-resolved`, routing statico e NAT/forwarding, `nftables`/`iptables`/`ufw`, hardening SSH e port forwarding, `chrony`/`systemd-timesyncd`, Nginx/Apache reverse proxy, diagnostica avanzata (`ss`, `tcpdump`, `curl`, `nc`).
4. **[Capitolo 4 — Storage, Partizionamento, LVM, Software RAID e Cifratura LUKS](./docs/04_storage_partizionamento_lvm_raid_e_cifratura.md)**  
   MBR vs GPT (`fdisk`, `gdisk`, `parted`), filesystem (`ext4`, `xfs`, `btrfs`, `vfat`), `/etc/fstab` e `.mount` unit, LVM completo (estensione, riduzione, snapshot, thin provisioning), `mdadm` RAID (0, 1, 5, 10, fault & rebuild), cifratura LUKS (`cryptsetup`, `/etc/crypttab`), swap, NFS/Samba e quote disco.
5. **[Capitolo 5 — Users, Groups, Permessi, PAM e Sicurezza (AppArmor/SELinux)](./docs/05_users_groups_permessi_pam_e_sicurezza.md)**  
   Database account (`/etc/passwd`, `/etc/shadow`, `/etc/group`), `useradd`/`usermod`/`chage`, `/etc/skel` e `/etc/login.defs`, `sudo` e `/etc/sudoers.d/`, permessi POSIX, SUID/SGID/Sticky Bit, ACL, attributi ext4 (`chattr`), moduli e limiti PAM, AppArmor e confronto con SELinux.
6. **[Capitolo 99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**  
   Internals di boot (`GRUB2`/`initramfs`/`systemd`), diagrammi ASCII (Netfilter/`nftables` hooks & priorità, stack VFS/Device-Mapper, gerarchia `cgroups v2`, valutazione stack PAM), configurazioni complete (Netplan LACP Bonding + VLAN + Policy Routing, `nftables` NAT/Masquerade + rate-limit, `systemd` sandboxing), matrici decisionali ("Quando usare X vs Y"), 6 playbook di troubleshooting passo-passo e trappole d'esame avanzate.

### Laboratori Pratici Passo-Passo (`labs/`)

- **[Lab 01 — Storage Stack Completo: RAID 1 (`mdadm`) + Cifratura LUKS + LVM su Loopback](./labs/lab01_storage_raid_lvm_e_luks/README.md)**  
  Costruzione sicura su dischi virtuali `losetup` di un array RAID 1, cifratura `cryptsetup`, stack LVM con filesystem `ext4`/`xfs`, mount persistente e simulazione di guasto e rebuild di un disco.
- **[Lab 02 — Networking, Firewall (`nftables`/`ufw`), Custom `systemd` Service/Timer e Hardening](./labs/lab02_networking_nftables_systemd_e_hardening/README.md)**  
  Parametri kernel `sysctl`, configurazione firewall `ufw`/`nftables`, creazione di una unit `systemd` custom con drop-in override e timer periodico, hardening SSH e limiti risorse PAM.
- **[Lab 03 — Avanzato: Text-Processing Pipeline, Network Namespaces + `nftables` NAT, `cgroups v2` Sandboxing e Troubleshooting Drills](./labs/lab03_troubleshooting_cgroups_netns_e_text_pipeline/README.md)**  
  Pipeline `awk`/`sed`/`find -print0`/`tar --acls` su dataset in `/tmp/lfcs_lab03/`, mini-router isolato con `ip netns` + `veth` + `nftables` Masquerade, custom `.slice` `cgroups v2` + `systemd-analyze security`, e 3 troubleshooting drills reali (`deleted` FD, ACL mask corrotta, `systemd` exit `203/EXEC`).

### Preparazione all'Esame e Guida PDF

- **[Mock Exam Completo — 22 Task Pratici d'Esame (inclusi 7 Scenari Avanzati PBQ/Troubleshooting)](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)**  
  Simulazione integrale di 120 minuti con 15 task standard + 7 scenari avanzati PBQ/troubleshooting distribuiti sui 5 domini ufficiali, completi di comandi esatti, spiegazioni tecniche, checklist di verifica e analisi dei distrattori/errori comuni.
- **[Guida di Studio Compilata in PDF (`LFCS_Study_Guide.pdf`)](./LFCS_Study_Guide.pdf)**  
  Manuale di riferimento rapido stampabile con riepilogo dei 5 domini, matrici decisionali, tabelle di comandi, snippet di configurazione, playbook di troubleshooting e trappole d'esame.

---

## 3. Strategia di Studio e Gestione del Tempo all'Esame

1. **Leggi sempre i requisiti di persistenza**: in LFCS la macchina può essere riavviata (o verificata su file di configurazione) durante la valutazione automatica. Una modifica fatta solo in RAM (`ip addr add`, `sysctl -w`, `mount`, `iptables` senza salvataggio) **vale zero punti** se il task richiede persistenza.
2. **Usa `man` e `/usr/share/doc` con metodo**:
   - `apropos <parola>` o `man -k <parola>` per trovare la pagina di manuale giusta.
   - `man 5 <file>` per la sintassi dei file di configurazione (es. `man 5 fstab`, `man 5 systemd.service`, `man 5 sshd_config`, `man 5 sudoers`, `man 5 crontab`).
3. **Verifica sempre il risultato con un comando indipendente**: dopo aver modificato `/etc/fstab` esegui `mount -a && findmnt --verify`; dopo aver editato `/etc/ssh/sshd_config` esegui `sshd -t`; dopo `visudo` controlla con `sudo -l -U <utente>`.
4. **Gestione del tempo (120 minuti per ~16-20 task)**: dedica al massimo 5-7 minuti per task. Se un task ti blocca per più di 8 minuti, annota il numero, passa oltre e torna alla fine.
5. **Non rompere l'accesso SSH o la rete della VM d'esame**: prima di applicare regole firewall (`ufw`/`nftables`) o di modificare `sshd_config`, consenti esplicitamente la porta `22/tcp` e testa la sintassi prima del reload.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 1 — Essential Commands, Text Processing e Gestione Processi | [MD](./docs/01_essential_commands_e_text_processing.md) | [Dispensa PDF](./lezioni/01_essential_commands_e_text_processing/dispensa_01_essential_commands_e_text_processing.pdf) | [Slide PDF](./lezioni/01_essential_commands_e_text_processing/slide_01_essential_commands_e_text_processing.pdf) |
| **02** | Capitolo 2 — Operations Deployment, systemd, Virtualizzazione e Container | [MD](./docs/02_operations_deployment_systemd_e_container.md) | [Dispensa PDF](./lezioni/02_operations_deployment_systemd_e_container/dispensa_02_operations_deployment_systemd_e_container.pdf) | [Slide PDF](./lezioni/02_operations_deployment_systemd_e_container/slide_02_operations_deployment_systemd_e_container.pdf) |
| **03** | Capitolo 3 — Networking, Netplan, Firewall e Servizi di Rete | [MD](./docs/03_networking_netplan_firewall_e_servizi.md) | [Dispensa PDF](./lezioni/03_networking_netplan_firewall_e_servizi/dispensa_03_networking_netplan_firewall_e_servizi.pdf) | [Slide PDF](./lezioni/03_networking_netplan_firewall_e_servizi/slide_03_networking_netplan_firewall_e_servizi.pdf) |
| **04** | Capitolo 4 — Storage, Partizionamento, LVM, Software RAID e Cifratura LUKS | [MD](./docs/04_storage_partizionamento_lvm_raid_e_cifratura.md) | [Dispensa PDF](./lezioni/04_storage_partizionamento_lvm_raid_e_cifratura/dispensa_04_storage_partizionamento_lvm_raid_e_cifratura.pdf) | [Slide PDF](./lezioni/04_storage_partizionamento_lvm_raid_e_cifratura/slide_04_storage_partizionamento_lvm_raid_e_cifratura.pdf) |
| **05** | Capitolo 5 — Users, Groups, Permessi, PAM e Sicurezza (AppArmor/SELinux) | [MD](./docs/05_users_groups_permessi_pam_e_sicurezza.md) | [Dispensa PDF](./lezioni/05_users_groups_permessi_pam_e_sicurezza/dispensa_05_users_groups_permessi_pam_e_sicurezza.pdf) | [Slide PDF](./lezioni/05_users_groups_permessi_pam_e_sicurezza/slide_05_users_groups_permessi_pam_e_sicurezza.pdf) |
| **06** | Capitolo 99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Playbook di Troubleshooting LFCS | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
