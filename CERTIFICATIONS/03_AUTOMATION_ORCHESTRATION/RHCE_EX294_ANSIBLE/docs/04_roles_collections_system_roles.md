# Capitolo 04 — Roles, Collections (FQCN) e RHEL System Roles

Questo capitolo copre la modularizzazione e il riutilizzo del codice in Ansible: struttura standard di un **Role**, `ansible-galaxy`, gestione delle dipendenze tramite `requirements.yml`, differenze tra `roles:`, `import_role` e `include_role`, **Ansible Collections (FQCN)**, consultazione offline con `ansible-navigator doc`, e configurazione pratica dei principali **RHEL System Roles**.

---

## 1. Struttura Standard di un Role

Un **Role** è un'unità riutilizzabile e standardizzata che raggruppa task, handler, variabili, file statici, template e metadati secondo una gerarchia di directory convenzionale.

### 1.1 Creazione dello scheletro con `ansible-galaxy`
```bash
mkdir -p roles
ansible-galaxy role init roles/apache
```

Struttura generata:
```text
roles/apache/
├── defaults/
│   └── main.yml        # Variabili di default (PRIORITÀ PIÙ BASSA — facilmente sovrascrivibili)
├── vars/
│   └── main.yml        # Variabili interne del ruolo (PRIORITÀ ALTA — battono group_vars/host_vars!)
├── tasks/
│   └── main.yml        # Punto di ingresso dei task del ruolo
├── handlers/
│   └── main.yml        # Handler notificabili dai task del ruolo
├── templates/          # File .j2 referenziati per nome relativo (es. src: index.html.j2)
├── files/              # File statici referenziati per nome relativo (es. src: logo.png)
├── meta/
│   └── main.yml        # Metadati Galaxy e dipendenze da altri ruoli (dependencies:)
├── tests/              # Inventory e playbook di test (opzionale)
└── README.md           # Documentazione del ruolo
```

> **Vantaggio automatico dei percorsi nei ruoli**: dentro `roles/apache/tasks/main.yml`, quando scrivi `src: vhost.conf.j2` nel modulo `template`, Ansible cerca automaticamente in `roles/apache/templates/vhost.conf.j2` senza dover specificare il percorso completo! Lo stesso vale per `copy` (cerca in `files/`).

### 1.2 Esempio completo di Role custom (`roles/apache`)

`roles/apache/defaults/main.yml`:
```yaml
---
apache_port: 80
apache_docroot: /var/www/html
```

`roles/apache/tasks/main.yml`:
```yaml
---
- name: Installare httpd e firewalld
  ansible.builtin.dnf:
    name:
      - httpd
      - firewalld
    state: present

- name: Avviare e abilitare httpd e firewalld
  ansible.builtin.service:
    name: "{{ item }}"
    state: started
    enabled: true
  loop:
    - httpd
    - firewalld

- name: Aprire servizio http su firewalld
  ansible.posix.firewalld:
    service: http
    permanent: true
    immediate: true
    state: enabled

- name: Distribuire pagina index.html da template
  ansible.builtin.template:
    src: index.html.j2
    dest: "{{ apache_docroot }}/index.html"
    owner: root
    group: root
    mode: '0644'
  notify: Restart httpd
```

`roles/apache/templates/index.html.j2`:
```jinja2
Welcome to {{ ansible_facts['fqdn'] }} on {{ ansible_facts['default_ipv4']['address'] }}
```

`roles/apache/handlers/main.yml`:
```yaml
---
- name: Restart httpd
  ansible.builtin.service:
    name: httpd
    state: restarted
```

---

## 2. Ordine di Esecuzione e Modi di Invocare un Role

### 2.1 Ordine rigoroso di esecuzione in un Play
In un Play che combina `pre_tasks`, `roles`, `tasks` e `post_tasks`, Ansible segue **sempre** questo ordine (indipendentemente da dove li scrivi nel file YAML!):
1. **`pre_tasks`** (seguiti dai loro handler notificati)
2. **`roles`** (eseguiti nell'ordine elencato, insieme ai loro handler)
3. **`tasks`** (seguiti dai loro handler)
4. **`post_tasks`** (seguiti dai loro handler)

### 2.2 Confronto: `roles:` vs `import_role` vs `include_role`

| Meccanismo | Tipo di caricamento | Comportamento chiave |
| :--- | :--- | :--- |
| **Sezione `roles:`** (a livello di Play) | Statico | Eseguito sempre **prima** di `tasks:`. Semplice, ideale per ruoli applicati all'intero play. |
| **`ansible.builtin.import_role`** (dentro `tasks:`) | **Statico** (a tempo di parsing) | Puoi posizionarlo in qualunque punto tra altri task. `when:` applicato a `import_role` viene copiato su ogni singolo task interno del ruolo. Supporta `--list-tasks` e `--start-at-task`. **Non** può essere usato con `loop:`. |
| **`ansible.builtin.include_role`** (dentro `tasks:`) | **Dinamico** (a runtime) | Valutato solo durante l'esecuzione. `when:` decide se caricare l'intero ruolo o no. Supporta **`loop:`** e nomi di ruoli calcolati da variabili. |

```yaml
---
- name: Esempio uso combinato di roles, import_role e include_role
  hosts: webservers
  become: true
  pre_tasks:
    - name: Aggiornare cache DNF
      ansible.builtin.dnf:
        update_cache: true

  roles:
    - role: apache
      vars:
        apache_port: 80

  tasks:
    - name: Importare ruolo sicurezza solo su prod
      ansible.builtin.import_role:
        name: hardening
      when: "'prod' in group_names"

    - name: Includere ruoli dinamicamente in ciclo
      ansible.builtin.include_role:
        name: "{{ item }}"
      loop:
        - monitoring
        - logging
```

---

## 3. Gestione Ruoli e Collections con `ansible-galaxy` e `requirements.yml`

In EX294 ti viene quasi sempre richiesto di installare ruoli e collections da un server HTTP/tarball interno usando un file `roles/requirements.yml` o `collections/requirements.yml`.

### 3.1 `requirements.yml` per Ruoli (tarball locali/HTTP, Git, Galaxy)
```yaml
---
roles:
  # Da tarball su server interno d'esame
  - name: balancer
    src: http://classroom.example.com/materials/haproxy.tar.gz

  - name: phpinfo
    src: http://classroom.example.com/materials/phpinfo.tar.gz

  # Da repository Git
  - name: custom_nginx
    src: https://git.example.com/ansible/nginx.git
    scm: git
    version: v1.2.0

  # Da Ansible Galaxy pubblico
  - name: geerlingguy.apache
    version: 3.1.4
```

Installazione nella directory `./roles` (configurata in `roles_path` dentro `ansible.cfg`):
```bash
ansible-galaxy role install -r roles/requirements.yml -p roles/
ansible-galaxy role list
```

### 3.2 `requirements.yml` per Collections
```yaml
---
collections:
  # Da tarball su server HTTP interno d'esame
  - name: http://classroom.example.com/materials/ansible-posix-1.5.4.tar.gz
  - name: http://classroom.example.com/materials/community-general-8.1.0.tar.gz

  # Oppure da Galaxy/Automation Hub per nome e versione
  - name: redhat.rhel_system_roles
    version: ">=1.20.0"
```

Installazione nella directory `./collections` (configurata in `collections_path` dentro `ansible.cfg`):
```bash
ansible-galaxy collection install -r collections/requirements.yml -p collections/
ansible-galaxy collection list
```

> **Formato unificato**: in `ansible-core` 2.10+, un singolo `requirements.yml` può contenere **entrambe** le chiavi `roles:` e `collections:`, e puoi installare tutto insieme con:
> ```bash
> ansible-galaxy install -r requirements.yml
> ```

---

## 4. Collections, FQCN e Documentazione Offline in Esame

### 4.1 Cos'è un FQCN (*Fully Qualified Collection Name*)?
Ogni modulo, filtro o ruolo in Ansible moderno è identificato in modo univoco da 3 parti: `<namespace>.<collection>.<plugin>`:
- **`ansible.builtin.*`**: moduli core integrati in `ansible-core` (`dnf`, `copy`, `template`, `user`, `group`, `service`, `systemd`, `cron`, `lineinfile`, `blockinfile`, `file`, `unarchive`, `command`, `shell`, `uri`, `debug`, `set_fact`).
- **`ansible.posix.*`**: moduli di sistema POSIX/Linux essenziali in EX294 (`firewalld`, `selinux`, `seboolean`, `mount`, `authorized_key`, `at`, `sysctl`, `synchronize`).
- **`community.general.*`**: moduli estesi (`parted`, `lvg`, `lvol`, `filesystem`, `sefcontext`, `archive`, `timezone`, `nmcli`).
- **`redhat.rhel_system_roles.*`** (o pacchetto RPM `rhel-system-roles`): ruoli ufficiali Red Hat.

### 4.2 Consultare la documentazione offline durante l'esame (la tua arma segreta!)
Nessuno deve memorizzare a memoria tutti i parametri di ogni modulo. In esame hai accesso completo alla documentazione locale:

```bash
# Con ansible-navigator (dentro Execution Environment)
ansible-navigator doc ansible.posix.firewalld -m stdout
ansible-navigator doc community.general.lvol -m stdout

# Con ansible-doc (diretto sul control node)
ansible-doc -l | grep -i lvol                 # Cercare il nome esatto di un modulo
ansible-doc community.general.lvol            # Pagina completa (premi /EXAMPLES per saltare subito agli esempi!)
ansible-doc -s community.general.lvol         # Snippet YAML sintetico dei parametri
```

---

## 5. RHEL System Roles

I **RHEL System Roles** sono ruoli ufficiali, supportati e testati da Red Hat, installabili su RHEL 9 via RPM:
```bash
sudo dnf install -y rhel-system-roles
```
Questo pacchetto installa i ruoli in `/usr/share/ansible/roles/` (es. `rhel-system-roles.timesync`, `rhel-system-roles.selinux`, `rhel-system-roles.storage`, `rhel-system-roles.firewall`, `rhel-system-roles.network`) e la loro **documentazione completa con esempi pronti all'uso** in:
```bash
ls /usr/share/doc/rhel-system-roles/
# Esempio: less /usr/share/doc/rhel-system-roles/timesync/README.md
```
> **Trucco d'esame**: non tirare mai a indovinare il nome delle variabili di un RHEL System Role! Apri sempre `/usr/share/doc/rhel-system-roles/<ruolo>/README.md` o `example-*-playbook.yml` nella stessa cartella e copia la struttura esatta!

### 5.1 `rhel-system-roles.timesync` (NTP / Chrony)
```yaml
---
- name: Configurare sincronizzazione oraria NTP su tutti i nodi
  hosts: all
  become: true
  vars:
    timesync_ntp_servers:
      - hostname: classroom.example.com
        iburst: true
  roles:
    - rhel-system-roles.timesync
```
Verifica: `ansible all -m command -a 'chronyc sources -v' -b`

### 5.2 `rhel-system-roles.selinux` (Modalità, Booleani, Fcontext, Porte)
```yaml
---
- name: Configurare SELinux con RHEL System Role
  hosts: webservers
  become: true
  vars:
    selinux_policy: targeted
    selinux_state: enforcing
    selinux_booleans:
      - name: httpd_can_network_connect
        state: 'on'
        persistent: true
    selinux_fcontexts:
      - target: '/web(/.*)?'
        setype: httpd_sys_content_t
        state: present
    selinux_restore_dirs:
      - /web
    selinux_ports:
      - ports: '8082'
        proto: tcp
        setype: http_port_t
        state: present
  roles:
    - rhel-system-roles.selinux
```
*(Nota: se SELinux passa da `disabled` a `enforcing`, il ruolo imposta `selinux_reboot_required: true`, gestibile con un task `ansible.builtin.reboot` in `block/rescue` o post_tasks).*

### 5.3 `rhel-system-roles.storage` (Dischi, LVM, Filesystem, Mount)
```yaml
---
- name: Configurare volume LVM con RHEL System Role storage
  hosts: prod
  become: true
  vars:
    storage_pools:
      - name: appvg
        disks:
          - /dev/vdb
        volumes:
          - name: applv
            size: 1 GiB
            fs_type: xfs
            mount_point: /data
            state: present
  roles:
    - rhel-system-roles.storage
```

### 5.4 `rhel-system-roles.firewall` (Firewalld)
```yaml
---
- name: Configurare Firewalld con RHEL System Role
  hosts: webservers
  become: true
  vars:
    firewall:
      - service: [http, https]
        state: enabled
        permanent: true
        immediate: true
      - port: 8080/tcp
        state: enabled
        permanent: true
        immediate: true
  roles:
    - rhel-system-roles.firewall
```

### 5.5 `rhel-system-roles.network` (NetworkManager / IP statici)
```yaml
---
- name: Configurare interfaccia di rete secondaria
  hosts: prod
  become: true
  vars:
    network_connections:
      - name: eth1
        type: ethernet
        interface_name: eth1
        state: up
        autoconnect: true
        ip:
          dhcp4: false
          address:
            - 192.168.100.10/24
  roles:
    - rhel-system-roles.network
```

---

## 6. Trappole d'Esame EX294 (Capitolo 04)

1. **Dimenticare `/usr/share/ansible/roles` in `roles_path`**: se installi `rhel-system-roles` via `dnf`, i ruoli finiscono in `/usr/share/ansible/roles`. Se il tuo `ansible.cfg` ha `roles_path = ./roles` senza `:/usr/share/ansible/roles`, Ansible non troverà `rhel-system-roles.timesync`!
2. **Namespace di RHEL System Roles**: se usi il pacchetto RPM in `/usr/share/ansible/roles`, il nome del ruolo è `rhel-system-roles.timesync` (trattini!). Se invece usi la Collection in `collections/`, il FQCN è `redhat.rhel_system_roles.timesync` (underscore!). Verifica sempre con `ansible-galaxy role list` e `ansible-galaxy collection list`.
3. **Sovrascrivere accidentalmente i ruoli con `ansible-galaxy`**: se usi `-p ./roles` e il ruolo esiste già, `ansible-galaxy` salta l'installazione a meno di passare `--force`.
4. **Dimenticare di installare `ansible.posix` o `community.general`**: in `ansible-core` (RHEL 9) moduli come `firewalld`, `mount`, `selinux`, `lvol`, `lvg`, `parted`, `filesystem`, `sefcontext` **NON sono in `ansible.builtin`**! Se non installi le collections richieste, il playbook fallisce con `couldn't resolve module/action`.
5. **Confondere `ansible-navigator` con i path locali**: se esegui con Execution Environment attivo, assicurati che `roles/` e `collections/` siano dentro la directory del progetto (che `ansible-navigator` monta automaticamente nel container) oppure montati esplicitamente via `volume-mounts` in `ansible-navigator.yml`.
