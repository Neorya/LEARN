# Red Hat Certified Engineer (RHCE — EX294 su RHEL 9 con Ansible Automation Platform 2)

Guida completa, indipendente e autosufficiente alla preparazione per l'esame pratico **Red Hat Certified Engineer (EX294)** su **Red Hat Enterprise Linux 9 (RHEL 9)** con **Ansible Automation Platform 2** (`ansible-core` 2.14+ / `ansible-navigator` / Execution Environments).

---

## 1. Blueprint Ufficiale dell'Esame EX294

| Parametro | Dettaglio |
| :--- | :--- |
| **Codice Esame** | **EX294** — *Red Hat Certified Engineer (RHCE) exam for Red Hat Enterprise Linux 9* |
| **Versione Piattaforma** | RHEL 9 + Red Hat Ansible Automation Platform 2 (`ansible-core`, `ansible-navigator`, `podman`, Execution Environments) |
| **Durata** | **4 ore** (240 minuti) |
| **Formato** | **100% Performance-Based (pratico)** su macchine virtuali RHEL 9 reali; nessuna domanda a risposta multipla |
| **Passing Score** | **210 / 300** (70%) |
| **Prerequisito Certificazione** | **RHCSA (EX200)** attiva (puoi sostenere EX294 anche prima, ma il titolo RHCE viene rilasciato solo con RHCSA valida) |
| **Ambiente d'Esame** | 1 **Control Node** (es. `control.example.com`) + 4-5 **Managed Nodes** (es. `node1`..`node5`) raggruppati in `dev`, `test`, `prod`, `balancers`, `webservers` |
| **Documentazione Disponibile** | **Solo documentazione locale offline**: `ansible-navigator doc`, `ansible-doc`, `man`, `/usr/share/doc/rhel-system-roles/` |
| **Accesso Internet** | **Assente** — tutti i repository RPM, i ruoli, le collection e le immagini EE sono ospitati su server interni dell'esame |
| **Verifica Valutazione** | Automatica al termine dell'esame: tutti i playbook devono essere **idempotenti** e le configurazioni sui managed nodes devono **sopravvivere al reboot** |

> **Regola d'oro EX294**: lo script di valutazione controlla sia **i file creati sul control node** (nomi esatti di `ansible.cfg`, `inventory`, playbook `.yml`, ruoli, vault) sia **lo stato finale dei managed nodes** (servizi abilitati, filesystem montati in `/etc/fstab`, regole `firewalld` permanenti, contesti SELinux persistenti). Esegui sempre ogni playbook **due volte** per verificare l'idempotenza (`changed=0` al secondo run) e testa l'effetto sui nodi gestiti!

---

## 2. Domini Ufficiali Red Hat e Mappatura dei Capitoli

| # | Dominio Ufficiale EX294 | Peso Stimato | Capitolo di Riferimento |
| :-: | :--- | :-: | :--- |
| 1 | **Comprendere i componenti core di Ansible e installare/configurare un control node** (`ansible-navigator`, EE, `ansible.cfg`, inventory statici INI/YAML, `host_vars`/`group_vars`, SSH/sudo, ad-hoc) | ~15% | [Capitolo 01 — Architettura, ansible-navigator e Configurazione](./docs/01_architettura_ansible_navigator_config.md) |
| 2 | **Creare e gestire playbook, variabili, facts, cicli, condizionali, handler e gestione errori** (`loop`, `when`, `register`, `changed_when`/`failed_when`, `block`/`rescue`/`always`, custom facts) | ~20% | [Capitolo 02 — Playbook, Variabili, Facts e Controllo di Flusso](./docs/02_playbooks_variabili_facts_controllo_flusso.md) |
| 3 | **Manipolare file con Jinja2 templates, filtri, lookup e proteggere segreti con Ansible Vault** (`template`, `lineinfile`, `blockinfile`, filtri Jinja2, `ansible-vault`, `locker.yml`) | ~15% | [Capitolo 03 — Jinja2 Templates, Filtri e Ansible Vault](./docs/03_jinja2_templates_filtri_vault.md) |
| 4 | **Riutilizzare codice con Roles, Collections (FQCN) e RHEL System Roles** (`ansible-galaxy`, `requirements.yml`, `import_role`/`include_role`, `rhel-system-roles.*`, `ansible-navigator doc`) | ~20% | [Capitolo 04 — Roles, Collections e RHEL System Roles](./docs/04_roles_collections_system_roles.md) |
| 5 | **Automatizzare l'amministrazione di sistema RHEL 9** (DNF/repo, utenti/gruppi/password hash, systemd/cron/at, Storage/LVM con fallback, SELinux, Firewalld, archivi) | ~30% | [Capitolo 05 — Automazione Sistema RHEL 9, Storage e Sicurezza](./docs/05_automazione_sistema_rhel9_storage_sicurezza.md) |

---

## 3. Indice Completo del Corso

### Manuale Teorico-Pratico (`docs/`)
1. [01 — Architettura Ansible, `ansible-navigator`, Execution Environments, `ansible.cfg` e Inventory](./docs/01_architettura_ansible_navigator_config.md)
2. [02 — Playbook Multi-Play, Precedenza Variabili, Facts, Magic Variables, Cicli, Condizionali, Handlers e `block/rescue/always`](./docs/02_playbooks_variabili_facts_controllo_flusso.md)
3. [03 — Motore Jinja2, Templates, Filtri Essenziali, Lookup Plugins e Ansible Vault](./docs/03_jinja2_templates_filtri_vault.md)
4. [04 — Roles, `ansible-galaxy`, Collections FQCN e RHEL System Roles](./docs/04_roles_collections_system_roles.md)
5. [05 — Automazione di Sistema RHEL 9: Pacchetti, Utenti, Servizi, Storage/LVM, SELinux e Firewalld](./docs/05_automazione_sistema_rhel9_storage_sicurezza.md)
6. [99 — Deep Dive Tecnico: Internals EE/`AnsiballZ`, Flag CLI, Matrici Decisionali, Edge-Case e Troubleshooting](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Control Node, Inventory Multi-Gruppo, `ansible.cfg`, Ad-Hoc e Playbook con Facts & Handlers](./labs/lab01_control_node_inventory_playbooks/README.md)
- [Lab 02 — Jinja2 Templates, Ansible Vault, Roles Custom e Collections](./labs/lab02_jinja2_vault_roles_collections/README.md)
- [Lab 03 — Storage & LVM con `block/rescue`, SELinux, Firewalld e Verifica di Idempotenza](./labs/lab03_storage_selinux_firewalld_block_rescue/README.md)
- [Lab 04 — Simulazione End-to-End EX294 in `/tmp/`: Multi-Vault ID, Troubleshooting Playbook Rotto, Jinja2 Avanzato e Role](./labs/lab04_simulazione_esame_end_to_end_troubleshooting_vault_ee/README.md)

### Simulazione d'Esame (`exam_prep/`)
- [Mock Exam Completo EX294 — 26 Task e Scenari Avanzati (PBQ/Troubleshooting) con Soluzioni Motivate e Distrattori](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Guida PDF Stampabile
- [RHCE_EX294_Study_Guide.pdf](./RHCE_EX294_Study_Guide.pdf) — Manuale compatto di riferimento rapido, tabelle di precedenza, cheat-sheet comandi e checklist pre-esame (sorgente LaTeX in [src_pdf/study_guide.tex](./src_pdf/study_guide.tex)).

---

## 4. Strategia di Studio e Gestione del Tempo (4 Ore)

1. **Primi 20 minuti**: verifica l'ambiente, configura `ansible.cfg`, `ansible-navigator.yml`, l'inventory statico, i repository sui managed nodes e verifica la connettività (`ansible all -m ping` e `ansible all -m command -a 'id' -b`).
2. **Minuti 20–60**: installa subito le collections e i ruoli da `requirements.yml` (`ansible-galaxy collection install` / `ansible-galaxy role install`) e i pacchetti `rhel-system-roles` sul control node, così saranno pronti per tutti i task successivi.
3. **Minuti 60–190**: esegui i task uno per uno nell'ordine più pulito (utenti & vault, ruoli custom, RHEL System Roles, template Jinja2, storage LVM con `block/rescue`, sicurezza SELinux/Firewalld, cron/facts).
4. **Ultimi 50 minuti**: riesegui **tutti** i playbook per verificare l'idempotenza, controlla lo stato sui managed nodes con ad-hoc commands (`lsblk`, `lvs`, `df -h`, `firewall-cmd --list-all`, `getenforce`, `semanage fcontext -l -C`, `crontab -l -u ...`, `curl`), e verifica che nessun file temporaneo o sintassi errata comprometta la valutazione.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Architettura Ansible, `ansible-navigator`, Configurazione e Inventory | [MD](./docs/01_architettura_ansible_navigator_config.md) | [Dispensa PDF](./lezioni/01_architettura_ansible_navigator_config/dispensa_01_architettura_ansible_navigator_config.pdf) | [Slide PDF](./lezioni/01_architettura_ansible_navigator_config/slide_01_architettura_ansible_navigator_config.pdf) |
| **02** | Capitolo 02 — Playbook, Variabili, Facts, Magic Variables e Controllo di Flusso | [MD](./docs/02_playbooks_variabili_facts_controllo_flusso.md) | [Dispensa PDF](./lezioni/02_playbooks_variabili_facts_controllo_flusso/dispensa_02_playbooks_variabili_facts_controllo_flusso.pdf) | [Slide PDF](./lezioni/02_playbooks_variabili_facts_controllo_flusso/slide_02_playbooks_variabili_facts_controllo_flusso.pdf) |
| **03** | Capitolo 03 — Jinja2 Templates, Filtri Essenziali, Lookup Plugins e Ansible Vault | [MD](./docs/03_jinja2_templates_filtri_vault.md) | [Dispensa PDF](./lezioni/03_jinja2_templates_filtri_vault/dispensa_03_jinja2_templates_filtri_vault.pdf) | [Slide PDF](./lezioni/03_jinja2_templates_filtri_vault/slide_03_jinja2_templates_filtri_vault.pdf) |
| **04** | Capitolo 04 — Roles, Collections (FQCN) e RHEL System Roles | [MD](./docs/04_roles_collections_system_roles.md) | [Dispensa PDF](./lezioni/04_roles_collections_system_roles/dispensa_04_roles_collections_system_roles.pdf) | [Slide PDF](./lezioni/04_roles_collections_system_roles/slide_04_roles_collections_system_roles.pdf) |
| **05** | Capitolo 05 — Automazione di Sistema RHEL 9: Pacchetti, Utenti, Servizi, Storage/LVM, SELinux e Firewalld | [MD](./docs/05_automazione_sistema_rhel9_storage_sicurezza.md) | [Dispensa PDF](./lezioni/05_automazione_sistema_rhel9_storage_sicurezza/dispensa_05_automazione_sistema_rhel9_storage_sicurezza.pdf) | [Slide PDF](./lezioni/05_automazione_sistema_rhel9_storage_sicurezza/slide_05_automazione_sistema_rhel9_storage_sicurezza.pdf) |
| **06** | Capitolo 99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Scenari d'Esame EX294 | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
