# CompTIA Linux+ (XK0-005) — Corso Completo e Manuale di Preparazione

Benvenuto nel percorso completo, indipendente e autosufficiente per la certificazione **CompTIA Linux+ (Codice Esame: XK0-005)**. Questo corso è strutturato come un manuale tecnico di livello universitario e professionale, orientato sia alla comprensione profonda dei meccanismi interni del sistema operativo GNU/Linux sia al superamento dell'esame reale (domande a scelta multipla basate su scenari reali e *Performance-Based Questions* — PBQ).

---

## Blueprint Ufficiale dell'Esame CompTIA Linux+ (XK0-005)

| Parametro | Dettaglio Ufficiale XK0-005 |
| :--- | :--- |
| **Codice Esame** | `XK0-005` |
| **Durata** | 90 minuti |
| **Numero di Domande** | Massimo 90 domande (mix di *Multiple-Choice* a risposta singola/multipla e *Performance-Based Questions* — PBQ) |
| **Punteggio Minimo (Passing Score)** | **720** su una scala da 100 a 900 |
| **Validità della Certificazione** | **3 anni** (rinnovabile tramite programma CompTIA CE — 50 CEU) |
| **Esperienza Consigliata** | Almeno 12 mesi di esperienza pratica nell'amministrazione di server Linux in ambienti on-premise e cloud |
| **Distribuzioni di Riferimento** | Vendor-neutral: famiglia Debian/Ubuntu (`.deb`, `apt`, `ufw`, AppArmor, Netplan) e famiglia Red Hat/RHEL/Rocky/Fedora (`.rpm`, `dnf`, `firewalld`, SELinux, `nmcli`), più cenni SUSE (`zypper`) |

### Domini Ufficiali e Pesi Percentuali

```mermaid
pie title Distribuzione dei Domini CompTIA Linux+ (XK0-005)
    "1.0 System Management (32%)" : 32
    "4.0 Troubleshooting (28%)" : 28
    "2.0 Security (21%)" : 21
    "3.0 Scripting, Containers, and Automation (19%)" : 19
```

| Dominio | Titolo Ufficiale | Peso % | Focus Principale |
| :--- | :--- | :---: | :--- |
| **1.0** | **System Management** | **32%** | FHS, boot process (UEFI/GRUB2/systemd), file, storage (MBR/GPT, LVM, RAID, multipath, NFS/SMB), kernel modules, networking (`nmcli`, Netplan, `systemd-networkd`), pacchetti, servizi, backup |
| **2.0** | **Security** | **21%** | Hardening, PKI/TLS, PAM, MFA, SSH, `auditd`, AIDE, IAM (`/etc/shadow`, `sudo`, LDAP/SSSD/Kerberos), firewall (`firewalld`, `ufw`, `nftables`, `iptables`), SELinux vs AppArmor, ACL, `chattr`, LUKS, GPG |
| **3.0** | **Scripting, Containers, and Automation** | **19%** | Bash scripting avanzato (`sed`, `awk`, `grep`, array, funzioni, `set -euxo pipefail`), Container (Docker/Podman, immagini, volumi, network, registri, Compose/K8s), Git, IaC (Ansible, Terraform, Cloud-init, CI/CD) |
| **4.0** | **Troubleshooting** | **28%** | Metodologia sistematica, storage (spazio vs inode, file cancellati aperti `lsof +L1`, I/O wait, `fsck`, `fstab`), rete (`ethtool`, routing, DNS, `ss`/`tcpdump`, MTU), CPU/RAM (load average, zombie/orphan, OOM Killer, swap), permessi/SELinux/systemd/`ldd` |

> [!IMPORTANT]
> **Strategia d'Esame**: I domini **1.0 System Management (32%)** e **4.0 Troubleshooting (28%)** rappresentano da soli il **60%** dell'esame. CompTIA XK0-005 valuta soprattutto la capacità di **diagnosticare un guasto reale leggendo output di comandi e log** e di **scegliere il comando esatto** (incluse flag e file di configurazione) tra più alternative plausibili.

---

## Indice del Corso

### 1. Manuale Teorico-Operativo (4 Domini Ufficiali + Deep Dive Tecnico)
- [Capitolo 1 — Dominio 1.0: System Management (32%)](./docs/01_system_management_32pct.md)
- [Capitolo 2 — Dominio 2.0: Security (21%)](./docs/02_security_21pct.md)
- [Capitolo 3 — Dominio 3.0: Scripting, Containers, and Automation (19%)](./docs/03_scripting_containers_e_automation_19pct.md)
- [Capitolo 4 — Dominio 4.0: Troubleshooting (28%)](./docs/04_troubleshooting_28pct.md)
- [Deep Dive Tecnico — Internals ASCII, Configurazioni Complete, Matrici Decisionali e Playbook d'Esame](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)

### 2. Laboratori Pratici (*Learn by Doing*)
- [Lab 01 — Troubleshooting Storage, Esaurimento Inode, File Aperti, Servizi Systemd e SELinux/Firewall](./labs/lab01_troubleshooting_storage_inode_e_servizi/README.md)
- [Lab 02 — Automazione Bash con `getopts`, Workflow Git con Risoluzione Conflitti e Containerizzazione Podman/Docker](./labs/lab02_bash_automation_git_e_container/README.md)
- [Lab 03 — Sicurezza Avanzata (ACL/Mask, `chattr`, PKI/OpenSSL, `nftables`), `systemd.timer`, Analisi Log e Librerie Condivise](./labs/lab03_sicurezza_avanzata_acl_systemd_timer_log_e_librerie/README.md)

### 3. Simulazione d'Esame (Mock Exam)
- [Mock Exam Completo XK0-005 con Soluzioni Commentate (18 Scenari + 5 PBQ)](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### 4. Guida di Studio Stampabile (PDF)
- [Guida di Studio CompTIA Linux+ XK0-005 (PDF)](./COMPTIA_LINUX_PLUS_Study_Guide.pdf)

---

## Percorso di Studio Consigliato

1. **Fase 1 — Fondamenta e Architettura**: Studia integralmente i Capitoli 1 e 2 (`System Management` e `Security`), riproducendo i comandi su una macchina virtuale Linux (idealmente una RHEL-like come Rocky Linux 9 e una Debian-like come Ubuntu 24.04 LTS per padroneggiare entrambi gli ecosistemi).
2. **Fase 2 — Automazione e Diagnostica**: Studia i Capitoli 3 e 4 (`Scripting/Containers/Automation` e `Troubleshooting`), memorizzando le relazioni tra sintomi, strumenti diagnostici (`df -i`, `lsof +L1`, `ss -tulpn`, `journalctl -xeu`, `iostat`, `vmstat`, `audit2allow`) e file di configurazione.
3. **Fase 3 — Pratica Operativa**: Completa senza saltare alcun passaggio il **Lab 01**, il **Lab 02** e il **Lab 03** (e consulta il **Deep Dive Tecnico** per le matrici decisionali e i playbook di recovery).
4. **Fase 4 — Verifica d'Esame**: Svolgi il **Mock Exam** in condizioni cronometrate (max 35–40 minuti per le 23 domande) prima di aprire i blocchi `<details>` delle soluzioni, e usa la **Guida PDF** per il ripasso finale pre-esame.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1.0 — System Management (32% dell'Esame XK0-005) | [MD](./docs/01_system_management_32pct.md) | [Dispensa PDF](./lezioni/01_system_management_32pct/dispensa_01_system_management_32pct.pdf) | [Slide PDF](./lezioni/01_system_management_32pct/slide_01_system_management_32pct.pdf) |
| **02** | Dominio 2.0 — Security (21% dell'Esame XK0-005) | [MD](./docs/02_security_21pct.md) | [Dispensa PDF](./lezioni/02_security_21pct/dispensa_02_security_21pct.pdf) | [Slide PDF](./lezioni/02_security_21pct/slide_02_security_21pct.pdf) |
| **03** | Dominio 3.0 — Scripting, Containers, and Automation (19% dell'Esame XK0-005) | [MD](./docs/03_scripting_containers_e_automation_19pct.md) | [Dispensa PDF](./lezioni/03_scripting_containers_e_automation_19pct/dispensa_03_scripting_containers_e_automation_19pct.pdf) | [Slide PDF](./lezioni/03_scripting_containers_e_automation_19pct/slide_03_scripting_containers_e_automation_19pct.pdf) |
| **04** | Dominio 4.0 — Troubleshooting (28% dell'Esame XK0-005) | [MD](./docs/04_troubleshooting_28pct.md) | [Dispensa PDF](./lezioni/04_troubleshooting_28pct/dispensa_04_troubleshooting_28pct.pdf) | [Slide PDF](./lezioni/04_troubleshooting_28pct/slide_04_troubleshooting_28pct.pdf) |
| **05** | Deep Dive Tecnico e Scenari d'Esame — CompTIA Linux+ (XK0-005) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
