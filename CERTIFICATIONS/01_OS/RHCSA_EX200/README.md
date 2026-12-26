# RHCSA EX200 — Corso Completo e Autosufficiente (RHEL 9)

Benvenuto nel manuale completo, indipendente e autosufficiente per la preparazione alla certificazione **Red Hat Certified System Administrator (RHCSA — Exam EX200)** basata su **Red Hat Enterprise Linux 9 (RHEL 9)**.

Questo percorso non è un riassunto superficiale: è strutturato come un manuale tecnico di riferimento da laboratorio e da esame, pensato per portarti dalla comprensione teorica *sotto il cofano* del kernel Linux e di systemd fino alla piena padronanza operativa richiesta in un esame pratico al 100% senza accesso a Internet.

---

## 1. Blueprint Ufficiale dell'Esame EX200 (RHEL 9)

L'esame **EX200** verifica la capacità reale di un amministratore di sistema di configurare, gestire, mettere in sicurezza e ripristinare sistemi Red Hat Enterprise Linux 9 in autonomia, operando esclusivamente da terminale e utilizzando solo la documentazione locale (`man`, `info`, `/usr/share/doc`).

| Attributo | Dettaglio Ufficiale EX200 (RHEL 9) |
| :--- | :--- |
| **Codice Esame** | `EX200` (Red Hat Certified System Administrator Exam) |
| **Sistema Operativo** | Red Hat Enterprise Linux 9 (RHEL 9.x) |
| **Durata** | **3 ore (180 minuti)** continuativi |
| **Formato** | **100% Performance-Based (Pratico)** — nessuna domanda a risposta multipla |
| **Punteggio Minimo (Passing Score)** | **210 / 300** (70%) |
| **Ambiente d'Esame** | **2 nodi RHEL 9** (tipicamente `node1.example.com` e `node2.example.com`) accessibili da una workstation di controllo via SSH/console virtuale |
| **Accesso a Internet** | **Assente** (offline). Sono disponibili solo i repository DNF locali configurati dall'infrastruttura d'esame e le man page locali |
| **Persistenza al Reboot** | **Obbligatoria**: al termine dell'esame i nodi vengono riavviati dallo script di grading automatico. Tutto ciò che non sopravvive al reboot vale **0 punti** |
| **Costo Indicativo** | ~\$400–\$500 USD (variabile per regione/valuta; include in molti pacchetti un retake se acquistato tramite Red Hat Training) |
| **Validità Certificazione** | **3 anni** dalla data di conseguimento (rinnovabile superando un esame di livello superiore come RHCE EX294 o ri-sostenendo EX200) |

> [!IMPORTANT]
> **Regola d'oro del grading automatico Red Hat**: gli esaminatori valutano esclusivamente lo **stato finale persistente** dei nodi dopo il riavvio. Non importa quale editor tu abbia usato (`vim`, `nano`, `sed`) o se hai configurato la rete con `nmcli` o `nmtui`, purché la configurazione sia corretta, funzionante, sicura con **SELinux in Enforcing** e **sopravviva al reboot**.

---

## 2. I 9 Domini Ufficiali Red Hat EX200 (RHEL 9) e Peso Stimato

Sebbene Red Hat non pubblichi percentuali ufficiali fisse per singolo task, l'analisi del blueprint ufficiale EX200 su RHEL 9 consente di stimare il peso relativo di ciascun dominio e la corrispondenza diretta con i capitoli di questo corso:

| # | Dominio Ufficiale EX200 | Peso Stimato | Obiettivi Chiave d'Esame | Capitolo di Riferimento |
| :-: | :--- | :-: | :--- | :--- |
| **1** | **Understand and use essential tools** | ~10% | Shell Bash, I/O redirection, pipe, `grep`/regex, `tar`/`gzip`/`bzip2`/`xz`, hard/soft link, permessi UGO/SUID/SGID/Sticky/ACL, `vim`, documentazione offline (`man`, `/usr/share/doc`) | [Capitolo 01](./docs/01_strumenti_essenziali_shell_e_script.md) |
| **2** | **Create simple shell scripts** | ~7% | Script Bash con condizionali (`if`, `test`, `[[ ]]`), cicli (`for`, `while`), parametri posizionali (`$1`, `$@`), exit code (`$?`), gestione output di comandi | [Capitolo 01](./docs/01_strumenti_essenziali_shell_e_script.md) |
| **3** | **Operate running systems** | ~12% | Boot sequence, interruzione boot e reset password di `root` (`rd.break` / `init=/bin/sh`), target systemd, gestione processi (`ps`, `top`, `kill`, `nice`, `renice`), profili `tuned`, `journald` persistente | [Capitolo 02](./docs/02_gestione_sistemi_systemd_boot_e_utenti.md) |
| **4** | **Configure local storage** | ~15% | Partizionamento MBR e GPT (`fdisk`, `gdisk`, `parted`), LVM (PV, VG, LV, estensione XFS/ext4, riduzione ext4, swap su LV), montaggio persistente via UUID in `/etc/fstab` | [Capitolo 03](./docs/03_storage_lvm_filesystem_e_autofs.md) |
| **5** | **Create and configure file systems** | ~12% | Creazione/montaggio `xfs`, `ext4`, `vfat`, montaggio NFS, **autofs** (mappe dirette, indirette e wildcard per home directory), directory collaborative con SGID e ACL, concetti Stratis/VDO | [Capitolo 03](./docs/03_storage_lvm_filesystem_e_autofs.md) |
| **6** | **Deploy, configure, and maintain systems** | ~12% | Scheduling (`cron`, `at`, systemd timers), repository DNF locali/HTTP, installazione pacchetti e moduli, sincronizzazione oraria `chronyd`, gestione servizi systemd | [Capitolo 02](./docs/02_gestione_sistemi_systemd_boot_e_utenti.md) & [Capitolo 04](./docs/04_networking_firewalld_selinux_e_dnf.md) |
| **7** | **Manage basic networking** | ~10% | Configurazione IPv4/IPv6 statica e DHCP via NetworkManager (`nmcli`, `nmtui`, keyfiles), hostname, `/etc/hosts`, DNS, routing statico, `firewalld` (zone, porte, servizi, rich rules) | [Capitolo 04](./docs/04_networking_firewalld_selinux_e_dnf.md) |
| **8** | **Manage users and groups** | ~8% | Creazione/modifica/eliminazione utenti e gruppi, `/etc/skel`, `/etc/login.defs`, password aging (`chage`), `sudo` e `/etc/sudoers.d/` | [Capitolo 02](./docs/02_gestione_sistemi_systemd_boot_e_utenti.md) |
| **9** | **Manage security & Manage containers** | ~14% | **SELinux** (Enforcing, contesti, `semanage fcontext`/`port`, `restorecon`, booleani `setsebool -P`, `audit.log`/`sealert`), **Podman rootless** (registri, `Containerfile`, volumi `:Z`/`:z`, port mapping, systemd user units / Quadlet, `loginctl enable-linger`) | [Capitolo 04](./docs/04_networking_firewalld_selinux_e_dnf.md) & [Capitolo 05](./docs/05_container_rootless_podman_e_systemd.md) |

---

## 3. Architettura dell'Ambiente d'Esame Tipico

```mermaid
flowchart LR
    WS["Workstation di Controllo (GUI / Terminale)"] -->|"SSH / Console Virtuale"| N1["node1.example.com (RHEL 9 - Rete & Servizi)"]
    WS -->|"SSH / Console Virtuale"| N2["node2.example.com (RHEL 9 - Root Recovery & Storage)"]
    REPO["Server Infrastruttura Interno (HTTP Repo DNF + NFS + Registry + NTP)"] --> N1
    REPO --> N2
```

Tipicamente:
- Su **un nodo** (spesso `node1`) accedi normalmente come `root` o utente con `sudo` e svolgi attività di networking, repository DNF, SELinux, utenti/gruppi, ACL, cron, autofs e Podman rootless.
- Su **un altro nodo** (spesso `node2`) la password di `root` è sconosciuta all'inizio dell'esame: il primo task richiede di interrompere il boot di GRUB2 per reimpostarla (con corretto relabeling SELinux), per poi procedere con partizionamento, LVM, swap, tuned e servizi.

---

## 4. Indice del Corso

### Manuale Teorico-Pratico (`docs/`)
1. **[Capitolo 01 — Strumenti Essenziali, Shell, Permessi e Bash Scripting](./docs/01_strumenti_essenziali_shell_e_script.md)**
   - File descriptor, redirezione e pipe; `grep`, regex BRE/ERE, `sed`, `awk`; `vim`; archivi `tar` (`gzip`/`bzip2`/`xz`); inode, hard link e soft link; permessi UGO, SUID/SGID/Sticky Bit, `umask`, ACL POSIX; Bash scripting per l'esame; documentazione offline.
2. **[Capitolo 02 — Gestione Sistemi, Processo di Boot, Systemd, Utenti e Scheduling](./docs/02_gestione_sistemi_systemd_boot_e_utenti.md)**
   - Sequenza di boot RHEL 9 (UEFI/BIOS → GRUB2 → Kernel/Initramfs → systemd); reset password di `root` (`rd.break` e `init=/bin/sh`) e SELinux autorelabel; target e unit systemd; `journald` persistente; gestione processi, `nice`/`renice`, `tuned`; utenti, gruppi, `chage`, `sudoers`; `at`, `cron` e systemd timers.
3. **[Capitolo 03 — Storage Locale, LVM, Filesystem, NFS e Autofs](./docs/03_storage_lvm_filesystem_e_autofs.md)**
   - Partizionamento MBR vs GPT (`fdisk`, `gdisk`, `parted`, `udevadm settle`); stack LVM completo (PV, VG, LV, PE, estensione XFS/ext4, riduzione sicura ext4, swap su LV, concetti Thin Provisioning/VDO); filesystem `xfs`, `ext4`, `vfat`; `/etc/fstab` con UUID e opzioni sicure; Stratis; NFS client e **autofs** (mappe dirette, indirette e wildcard).
4. **[Capitolo 04 — Networking, Firewalld, SELinux e DNF](./docs/04_networking_firewalld_selinux_e_dnf.md)**
   - NetworkManager (`nmcli`, `nmtui`, keyfile `/etc/NetworkManager/system-connections/`); hostname, `/etc/hosts`, DNS, routing statico, `ip`, `ss`; `chronyd`; `firewalld` (zone, servizi, porte, rich rules); **SELinux** approfondito (DAC vs MAC, contesti, `semanage`, `restorecon`, booleani, `ausearch`/`sealert`); repository DNF, moduli e gestione pacchetti RPM/Flatpak.
5. **[Capitolo 05 — Container Rootless con Podman e Integrazione Systemd](./docs/05_container_rootless_podman_e_systemd.md)**
   - Architettura OCI, daemonless & rootless Podman vs Docker; `skopeo` e `registries.conf`; ciclo di vita container (`login`, `pull`, `run`, `exec`, `ps`, `logs`, `inspect`); volumi persistenti con SELinux `:Z` e `:z`; port mapping rootless (`>1024`); `Containerfile` e `podman build`; servizi persistenti con `systemd --user`, `podman generate systemd`, Quadlet (`.container`) e `loginctl enable-linger`.
6. **[Deep Dive Tecnico RHEL 9 & Playbook Scenari d'Esame](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**
   - Internals & diagrammi ASCII (catena di boot UEFI/BLS, pipeline DAC→ACL→SELinux, Device Mapper LVM, Podman Rootless + User Namespaces); matrici decisionali ("Quando usare X vs Y"); file di configurazione completi (`/etc/fstab`, `.nmconnection`, Quadlet `.container`/`.volume`, `journald`); 6 playbook di troubleshooting passo-passo e tabella edge-case EX200.

### Laboratori Pratici (*Learn by Doing*) (`labs/`)
- **[Lab 01 — Storage, LVM, Directory Collaborative, Autofs e SELinux HTTP](./labs/lab01_storage_lvm_autofs_e_selinux/README.md)**
  - Partizionamento GPT, creazione e resize online di LVM XFS + swap, directory condivisa con SGID/ACL, pubblicazione sito HTTP su porta custom con `firewalld` e `semanage`, configurazione `autofs`.
- **[Lab 02 — Podman Rootless, Systemd User Services, Boot Recovery e Journald](./labs/lab02_podman_rootless_systemd_e_boot_recovery/README.md)**
  - Container rootless persistente con volume `:Z`, avvio automatico al reboot con Quadlet / `systemd --user` e `loginctl enable-linger`, simulazione guidata di boot recovery (`rd.break`), systemd timer e configurazione `journald` persistente.
- **[Lab 03 — Troubleshooting Avanzato: Dataset `/tmp`, ACL Mask, SELinux Equivalence, Quadlet & Bash Scripting](./labs/lab03_troubleshooting_selinux_quadlet_e_scripting/README.md)**
  - Dataset riproducibile in `/tmp/lab03_ex200/` (analisi log AVC, `awk`, `find`+`tar.xz`, ripristino ACL `mask`, script `audit_fstab.sh` con verifica automatica), SELinux `fcontext -e` & `port -m`, build `Containerfile` non-root (`USER 1001`) con Quadlet `:Z,U` + `enable-linger`.

### Simulazione d'Esame (`exam_prep/`)
- **[Mock Exam EX200 Completo con Soluzioni Commentate (23 Task & Scenari Avanzati)](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)**
  - Simulazione integrale su `node1.example.com` e `node2.example.com` (15 task core + 8 scenari PBQ/troubleshooting ad alta difficoltà con spiegazione dei distrattori), soluzioni nascoste (`<details>`) e checklist di verifica post-reboot.

### Guida di Studio Stampabile (PDF)
- **[RHCSA EX200 Study Guide (PDF)](./RHCSA_EX200_Study_Guide.pdf)**
  - Guida di riferimento completa compilata da LaTeX ([src_pdf/study_guide.tex](./src_pdf/study_guide.tex)) con tabelle comandi, checklist pre-reboot e box dedicati alle trappole d'esame.

---

## 5. Strategia Consigliata per Superare l'EX200 al Primo Tentativo

1. **Primi 10 minuti — Infrastruttura**: verifica immediatamente la rete su entrambi i nodi, resetta la password di `root` sul nodo bloccato e configura i repository DNF (senza repository funzionanti non puoi installare pacchetti come `autofs`, `httpd`, `podman`, `policycoreutils-python-utils`).
2. **Leggi tutto l'esame prima di iniziare**: alcuni task dipendono da altri (es. creare utenti prima di configurare `cron` o `autofs` o container rootless per uno specifico utente).
3. **Mai disabilitare SELinux o `firewalld`**: il grader controlla esplicitamente che `getenforce` restituisca `Enforcing` e che `firewalld` sia attivo. Disabilitarli causa il fallimento immediato di multipli obiettivi.
4. **Usa la documentazione locale**: su RHEL 9 `man -k <parola>`, `man 5 fstab`, `man 5 auto.master`, `man semanage-fcontext`, `man podman-systemd.unit` e `man nmcli-examples` contengono esempi copiabili quasi alla lettera.
5. **Riavvia entrambi i nodi 20 minuti prima della fine**: esegui `systemctl reboot` su `node1` e `node2`, poi verifica ogni singolo requisito (mountpoint con `df -h` e `swapon -s`, servizi con `systemctl is-active`, container con `podman ps`, porte con `ss -tulpn`, log persistenti con `journalctl --list-boots`).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Strumenti Essenziali, Shell, Permessi e Bash Scripting | [MD](./docs/01_strumenti_essenziali_shell_e_script.md) | [Dispensa PDF](./lezioni/01_strumenti_essenziali_shell_e_script/dispensa_01_strumenti_essenziali_shell_e_script.pdf) | [Slide PDF](./lezioni/01_strumenti_essenziali_shell_e_script/slide_01_strumenti_essenziali_shell_e_script.pdf) |
| **02** | Capitolo 02 — Gestione Sistemi, Processo di Boot, Systemd, Utenti e Scheduling | [MD](./docs/02_gestione_sistemi_systemd_boot_e_utenti.md) | [Dispensa PDF](./lezioni/02_gestione_sistemi_systemd_boot_e_utenti/dispensa_02_gestione_sistemi_systemd_boot_e_utenti.pdf) | [Slide PDF](./lezioni/02_gestione_sistemi_systemd_boot_e_utenti/slide_02_gestione_sistemi_systemd_boot_e_utenti.pdf) |
| **03** | Capitolo 03 — Storage Locale, LVM, Filesystem, NFS e Autofs | [MD](./docs/03_storage_lvm_filesystem_e_autofs.md) | [Dispensa PDF](./lezioni/03_storage_lvm_filesystem_e_autofs/dispensa_03_storage_lvm_filesystem_e_autofs.pdf) | [Slide PDF](./lezioni/03_storage_lvm_filesystem_e_autofs/slide_03_storage_lvm_filesystem_e_autofs.pdf) |
| **04** | Capitolo 04 — Networking, Firewalld, SELinux e Gestione Pacchetti DNF | [MD](./docs/04_networking_firewalld_selinux_e_dnf.md) | [Dispensa PDF](./lezioni/04_networking_firewalld_selinux_e_dnf/dispensa_04_networking_firewalld_selinux_e_dnf.pdf) | [Slide PDF](./lezioni/04_networking_firewalld_selinux_e_dnf/slide_04_networking_firewalld_selinux_e_dnf.pdf) |
| **05** | Capitolo 05 — Container Rootless con Podman e Integrazione Systemd | [MD](./docs/05_container_rootless_podman_e_systemd.md) | [Dispensa PDF](./lezioni/05_container_rootless_podman_e_systemd/dispensa_05_container_rootless_podman_e_systemd.pdf) | [Slide PDF](./lezioni/05_container_rootless_podman_e_systemd/slide_05_container_rootless_podman_e_systemd.pdf) |
| **06** | Deep Dive Tecnico RHEL 9 & Playbook Scenari d'Esame (RHCSA EX200) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
