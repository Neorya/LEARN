# Mock Exam Completo EX294 (RHEL 9 / Ansible Automation Platform 2) — 26 Task e Scenari Avanzati con Soluzioni

Questa simulazione riproduce fedelmente la struttura, la difficoltà e lo stile di valutazione dell'esame reale **Red Hat Certified Engineer (EX294)**.

### Scenario d'Esame
- **Control Node**: `control.example.com` (utente `devops`, directory di lavoro `/home/devops/ansible`).
- **Managed Nodes**: `node1.example.com`, `node2.example.com`, `node3.example.com`, `node4.example.com`, `node5.example.com`.
- **Server materiali interno**: `http://materials.example.com/ex294/`.
- **Tempo consigliato**: 4 ore (240 minuti).
- **Regola di valutazione**: tutti i file devono trovarsi nei percorsi richiesti, i playbook devono essere **idempotenti** e le configurazioni devono **persistere al reboot**.

---

## Task 01 — Installazione e Configurazione Control Node (`ansible.cfg` e `ansible-navigator.yml`)
Configura `/home/devops/ansible` come directory di lavoro:
1. Crea `/home/devops/ansible/ansible.cfg` con:
   - Inventory: `/home/devops/ansible/inventory`
   - Remote user: `devops`
   - Roles path: `/home/devops/ansible/roles:/usr/share/ansible/roles`
   - Collections path: `/home/devops/ansible/collections:/usr/share/ansible/collections`
   - `host_key_checking = False`
   - Privilege escalation: `become = True`, `become_method = sudo`, `become_user = root`, `become_ask_pass = False`
2. Crea `/home/devops/ansible/ansible-navigator.yml` configurato in modalità `stdout`, con `playbook-artifact` disabilitato e `pull.policy: missing`.

<details><summary>Mostra Soluzione</summary>

```bash
mkdir -p /home/devops/ansible/{roles,collections,templates,group_vars,host_vars}
cd /home/devops/ansible
```

File `/home/devops/ansible/ansible.cfg`:
```ini
[defaults]
inventory = /home/devops/ansible/inventory
remote_user = devops
roles_path = /home/devops/ansible/roles:/usr/share/ansible/roles
collections_path = /home/devops/ansible/collections:/usr/share/ansible/collections
host_key_checking = False
ask_pass = False

[privilege_escalation]
become = True
become_method = sudo
become_user = root
become_ask_pass = False
```

File `/home/devops/ansible/ansible-navigator.yml`:
```yaml
---
ansible-navigator:
  ansible:
    config:
      path: /home/devops/ansible/ansible.cfg
    inventory:
      entries:
        - /home/devops/ansible/inventory
  execution-environment:
    enabled: true
    image: utility.example.com/ee-supported-rhel8:latest
    pull:
      policy: missing
  mode: stdout
  playbook-artifact:
    enable: false
```

Verifica:
```bash
ansible --version
ansible-navigator config dump -m stdout | grep -E "DEFAULT_HOST_LIST|DEFAULT_ROLES_PATH"
```
</details>

---

## Task 02 — Creazione Inventory Statico Multi-Gruppo
Crea `/home/devops/ansible/inventory` con i seguenti gruppi:
- `dev`: `node1.example.com`
- `test`: `node2.example.com`
- `prod`: `node3.example.com`, `node4.example.com`
- `balancers`: `node5.example.com`
- `webservers`: gruppo contenente tutti gli host del gruppo `prod` (usando `:children`).

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/inventory`:
```ini
[dev]
node1.example.com

[test]
node2.example.com

[prod]
node3.example.com
node4.example.com

[balancers]
node5.example.com

[webservers:children]
prod
```

Verifica:
```bash
ansible-inventory --graph
ansible all -m ping
```
</details>

---

## Task 03 — Configurazione Repository DNF su Tutti i Managed Nodes
Crea uno script ad-hoc `/home/devops/ansible/adhoc.sh` (o playbook `repos.yml`) che configuri su tutti i managed nodes due repository nel file `/etc/yum.repos.d/ex294.repo`:
- `EX294_BASE`: `http://materials.example.com/rhel9/BaseOS`, `gpgcheck=1`, `gpgkey=http://materials.example.com/rhel9/RPM-GPG-KEY-redhat-release`, abilitato.
- `EX294_STREAM`: `http://materials.example.com/rhel9/AppStream`, stessi parametri GPG, abilitato.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/adhoc.sh`:
```bash
#!/bin/bash
ansible all -m ansible.builtin.yum_repository -a 'name=EX294_BASE description="EX294 base software" file=ex294 baseurl=http://materials.example.com/rhel9/BaseOS gpgcheck=yes gpgkey=http://materials.example.com/rhel9/RPM-GPG-KEY-redhat-release enabled=yes'
ansible all -m ansible.builtin.yum_repository -a 'name=EX294_STREAM description="EX294 stream software" file=ex294 baseurl=http://materials.example.com/rhel9/AppStream gpgcheck=yes gpgkey=http://materials.example.com/rhel9/RPM-GPG-KEY-redhat-release enabled=yes'
```

Esecuzione e verifica:
```bash
chmod +x /home/devops/ansible/adhoc.sh
/home/devops/ansible/adhoc.sh
ansible all -m command -a 'dnf repolist'
```
</details>

---

## Task 04 — Installazione Collections e Ruoli da `requirements.yml`
1. Crea `/home/devops/ansible/collections/requirements.yml` per installare `ansible-posix-1.5.4.tar.gz` e `community-general-8.1.0.tar.gz` da `http://materials.example.com/ex294/collections/` nella directory `/home/devops/ansible/collections`.
2. Crea `/home/devops/ansible/roles/requirements.yml` per installare i ruoli `balancer` (`haproxy.tar.gz`) e `phpinfo` (`phpinfo.tar.gz`) da `http://materials.example.com/ex294/roles/` nella directory `/home/devops/ansible/roles`.
3. Installa il pacchetto `rhel-system-roles` sul control node.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/collections/requirements.yml`:
```yaml
---
collections:
  - name: http://materials.example.com/ex294/collections/ansible-posix-1.5.4.tar.gz
  - name: http://materials.example.com/ex294/collections/community-general-8.1.0.tar.gz
```

File `/home/devops/ansible/roles/requirements.yml`:
```yaml
---
roles:
  - name: balancer
    src: http://materials.example.com/ex294/roles/haproxy.tar.gz
  - name: phpinfo
    src: http://materials.example.com/ex294/roles/phpinfo.tar.gz
```

Comandi di installazione e verifica:
```bash
ansible-galaxy collection install -r /home/devops/ansible/collections/requirements.yml -p /home/devops/ansible/collections
ansible-galaxy role install -r /home/devops/ansible/roles/requirements.yml -p /home/devops/ansible/roles
sudo dnf install -y rhel-system-roles

ansible-galaxy collection list
ansible-galaxy role list
```
</details>

---

## Task 05 — Installazione Pacchetti Condizionale per Gruppo (`packages.yml`)
Crea `/home/devops/ansible/packages.yml`:
- Installa `php` e `mariadb` sugli host dei gruppi `dev`, `test` e `prod`.
- Installa il gruppo di pacchetti `RPM Development Tools` sugli host del gruppo `dev`.
- Aggiorna tutti i pacchetti all'ultima versione sugli host del gruppo `dev`.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/packages.yml`:
```yaml
---
- name: Gestione pacchetti per ambiente
  hosts: dev,test,prod
  become: true
  tasks:
    - name: Installare php e mariadb su dev, test, prod
      ansible.builtin.dnf:
        name:
          - php
          - mariadb
        state: present

    - name: Installare RPM Development Tools su dev
      ansible.builtin.dnf:
        name: '@RPM Development Tools'
        state: present
      when: "'dev' in group_names"

    - name: Aggiornare tutti i pacchetti su dev
      ansible.builtin.dnf:
        name: '*'
        state: latest
      when: "'dev' in group_names"
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/packages.yml
ansible dev,test,prod -m command -a 'rpm -q php mariadb'
```
</details>

---

## Task 06 — Creazione Role Custom `apache` e Playbook `apache.yml`
Crea un ruolo `/home/devops/ansible/roles/apache` che:
- Installi, avvii e abiliti `httpd` e `firewalld`.
- Apra il servizio `http` su `firewalld` (permanente e immediato).
- Generi `/var/www/html/index.html` da un template `index.html.j2` contenente:
  `Welcome to <FQDN> on <IPv4>`
Usa il ruolo nel playbook `/home/devops/ansible/apache.yml` sul gruppo `webservers`.

<details><summary>Mostra Soluzione</summary>

```bash
ansible-galaxy role init /home/devops/ansible/roles/apache
```

File `/home/devops/ansible/roles/apache/templates/index.html.j2`:
```jinja2
Welcome to {{ ansible_facts['fqdn'] }} on {{ ansible_facts['default_ipv4']['address'] }}
```

File `/home/devops/ansible/roles/apache/tasks/main.yml`:
```yaml
---
- name: Installare httpd e firewalld
  ansible.builtin.dnf:
    name:
      - httpd
      - firewalld
    state: present

- name: Avviare e abilitare httpd e firewalld
  ansible.builtin.systemd:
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

- name: Generare index.html
  ansible.builtin.template:
    src: index.html.j2
    dest: /var/www/html/index.html
    owner: root
    group: root
    mode: '0644'
```

File `/home/devops/ansible/apache.yml`:
```yaml
---
- name: Applicare ruolo apache ai webservers
  hosts: webservers
  become: true
  roles:
    - apache
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/apache.yml
curl http://node3.example.com
curl http://node4.example.com
```
</details>

---

## Task 07 — Utilizzo dei Ruoli `balancer` e `phpinfo` (`roles.yml`)
Crea `/home/devops/ansible/roles.yml` che:
- Applichi il ruolo `balancer` al gruppo `balancers` (bilancia i nodi di `webservers`).
- Applichi il ruolo `phpinfo` al gruppo `webservers` (espone `/hello.php`).

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/roles.yml`:
```yaml
---
- name: Configurare load balancer HAProxy
  hosts: balancers
  become: true
  roles:
    - balancer

- name: Configurare phpinfo sui webservers
  hosts: webservers
  become: true
  roles:
    - phpinfo
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/roles.yml
curl http://node5.example.com
curl http://node5.example.com/hello.php
```
</details>

---

## Task 08 — RHEL System Role `timesync` (`timesync.yml`)
Crea `/home/devops/ansible/timesync.yml` per configurare NTP su tutti i managed nodes usando `rhel-system-roles.timesync`, puntando al server `materials.example.com` con `iburst: true`.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/timesync.yml`:
```yaml
---
- name: Configurare sincronizzazione NTP su tutti i nodi
  hosts: all
  become: true
  vars:
    timesync_ntp_servers:
      - hostname: materials.example.com
        iburst: true
  roles:
    - rhel-system-roles.timesync
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/timesync.yml
ansible all -m command -a 'chronyc sources'
```
</details>

---

## Task 09 — RHEL System Role `selinux` (`selinux.yml`)
Crea `/home/devops/ansible/selinux.yml` per configurare SELinux in modalità `enforcing` (policy `targeted`) su tutti i nodi, abilitando in modo persistente il booleano `httpd_can_network_connect` sui `webservers`.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/selinux.yml`:
```yaml
---
- name: Impostare SELinux enforcing su tutti i nodi
  hosts: all
  become: true
  vars:
    selinux_policy: targeted
    selinux_state: enforcing
  roles:
    - rhel-system-roles.selinux

- name: Abilitare booleano httpd_can_network_connect sui webservers
  hosts: webservers
  become: true
  vars:
    selinux_booleans:
      - name: httpd_can_network_connect
        state: 'on'
        persistent: true
  roles:
    - rhel-system-roles.selinux
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/selinux.yml
ansible all -m command -a 'getenforce'
ansible webservers -m command -a 'getsebool httpd_can_network_connect'
```
</details>

---

## Task 10 — Creazione Ansible Vault (`locker.yml` e `secret.txt`)
Crea un file cifrato `/home/devops/ansible/locker.yml` contenente:
- `pw_developer: Imadev`
- `pw_manager: Imamgr`
Cifralo usando la password `whenyouwishuponastar` salvata in `/home/devops/ansible/secret.txt` (permessi `0600`).

<details><summary>Mostra Soluzione</summary>

```bash
echo 'whenyouwishuponastar' > /home/devops/ansible/secret.txt
chmod 0600 /home/devops/ansible/secret.txt

cat << 'EOF' > /home/devops/ansible/locker.yml
---
pw_developer: Imadev
pw_manager: Imamgr
EOF

ansible-vault encrypt --vault-password-file=/home/devops/ansible/secret.txt /home/devops/ansible/locker.yml
```

Verifica:
```bash
head -n 2 /home/devops/ansible/locker.yml
ansible-vault view --vault-password-file=/home/devops/ansible/secret.txt /home/devops/ansible/locker.yml
```
</details>

---

## Task 11 — Rekey di un File Vault Esistente (`salaries.yml`)
Scarica `http://materials.example.com/ex294/salaries.yml` in `/home/devops/ansible/salaries.yml`. È cifrato con la vecchia password `insecure`. Cambia la password di cifratura in `notsoinsecure` senza modificarne il contenuto.

<details><summary>Mostra Soluzione</summary>

```bash
curl -sO http://materials.example.com/ex294/salaries.yml
printf 'insecure\n' > /tmp/old_pass
printf 'notsoinsecure\n' > /tmp/new_pass
ansible-vault rekey --vault-password-file=/tmp/old_pass --new-vault-password-file=/tmp/new_pass /home/devops/ansible/salaries.yml
rm -f /tmp/old_pass /tmp/new_pass
```

Verifica:
```bash
ansible-vault view /home/devops/ansible/salaries.yml
# Inserire 'notsoinsecure' per confermare la decifratura
```
</details>

---

## Task 12 — Creazione Utenti da `user_list.yml` + `locker.yml` (`users.yml`)
Dato `user_list.yml` contenente una lista `users` con chiavi `name`, `job` (`developer` o `manager`), `uid`:
- Su `dev` e `test`: crea il gruppo `opsdev` e tutti gli utenti con `job == 'developer'`, aggiungendoli a `opsdev` (`append: true`), con password `pw_developer` (SHA-512) da `locker.yml`.
- Su `prod`: crea il gruppo `opsmgr` e tutti gli utenti con `job == 'manager'`, aggiungendoli a `opsmgr`, con password `pw_manager` (SHA-512) da `locker.yml`.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/users.yml`:
```yaml
---
- name: Creare utenti e gruppi per ambiente
  hosts: dev,test,prod
  become: true
  vars_files:
    - user_list.yml
    - locker.yml
  tasks:
    - name: Creare gruppo opsdev su dev e test
      ansible.builtin.group:
        name: opsdev
        state: present
      when: "'dev' in group_names or 'test' in group_names"

    - name: Creare gruppo opsmgr su prod
      ansible.builtin.group:
        name: opsmgr
        state: present
      when: "'prod' in group_names"

    - name: Creare utenti developer su dev e test
      ansible.builtin.user:
        name: "{{ item.name }}"
        uid: "{{ item.uid | default(omit) }}"
        groups: opsdev
        append: true
        shell: /bin/bash
        password: "{{ pw_developer | password_hash('sha512', item.name | hash('sha256') | truncate(16, true, '')) }}"
        state: present
      loop: "{{ users }}"
      loop_control:
        label: "{{ item.name }}"
      when:
        - item.job == 'developer'
        - "'dev' in group_names or 'test' in group_names"

    - name: Creare utenti manager su prod
      ansible.builtin.user:
        name: "{{ item.name }}"
        uid: "{{ item.uid | default(omit) }}"
        groups: opsmgr
        append: true
        shell: /bin/bash
        password: "{{ pw_manager | password_hash('sha512', item.name | hash('sha256') | truncate(16, true, '')) }}"
        state: present
      loop: "{{ users }}"
      loop_control:
        label: "{{ item.name }}"
      when:
        - item.job == 'manager'
        - "'prod' in group_names"
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/users.yml --vault-password-file=/home/devops/ansible/secret.txt
ansible dev -m command -a 'id alice'
ansible prod -m command -a 'getent group opsmgr'
```
</details>

---

## Task 13 — Storage LVM con Fallback `block`/`rescue` (`lv.yml`)
Crea `/home/devops/ansible/lv.yml` che gira su tutti i managed nodes:
- Se il Volume Group `research` non esiste, stampa `"Volume group does not exist"`.
- Se `research` esiste, prova a creare un Logical Volume `data` da `1500m`.
- Se `1500m` non entra, stampa `"Could not create logical volume of that size"` e crea `data` da `800m`.
- Formatta il LV in `ext4` e montalo persistentemente su `/mnt/data`.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/lv.yml`:
```yaml
---
- name: Gestione Logical Volume data con fallback
  hosts: all
  become: true
  tasks:
    - name: Segnalare assenza del VG research
      ansible.builtin.debug:
        msg: "Volume group does not exist"
      when: "'research' not in ansible_facts['lvm']['vgs']"

    - name: Creare e montare LV data quando research esiste
      when: "'research' in ansible_facts['lvm']['vgs']"
      block:
        - name: Tentare creazione LV data da 1500m
          community.general.lvol:
            vg: research
            lv: data
            size: 1500m
            state: present
      rescue:
        - name: Segnalare spazio insufficiente per 1500m
          ansible.builtin.debug:
            msg: "Could not create logical volume of that size"

        - name: Creare LV data con dimensione fallback 800m
          community.general.lvol:
            vg: research
            lv: data
            size: 800m
            state: present
      always:
        - name: Formattare /dev/research/data in ext4
          community.general.filesystem:
            fstype: ext4
            dev: /dev/research/data

        - name: Montare persistentemente su /mnt/data
          ansible.posix.mount:
            path: /mnt/data
            src: /dev/research/data
            fstype: ext4
            state: mounted
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/lv.yml
ansible all -m command -a 'lvs'
ansible all -m command -a 'df -h /mnt/data'
```
</details>

---

## Task 14 — Generazione Dinamica di `/etc/myhosts` via Jinja2 Template (`hosts.yml`)
Crea un template `/home/devops/ansible/templates/hosts.j2` e un playbook `/home/devops/ansible/hosts.yml` che generi `/etc/myhosts` **solo sugli host del gruppo `dev`**, contenente le righe di localhost seguite da `<IPv4> <FQDN> <hostname>` per **tutti** gli host dell'inventory.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/templates/hosts.j2`:
```jinja2
127.0.0.1   localhost localhost.localdomain localhost4 localhost4.localdomain4
::1         localhost localhost.localdomain localhost6 localhost6.localdomain6
{% for host in groups['all'] %}
{{ hostvars[host]['ansible_facts']['default_ipv4']['address'] }} {{ hostvars[host]['ansible_facts']['fqdn'] }} {{ hostvars[host]['ansible_facts']['hostname'] }}
{% endfor %}
```

File `/home/devops/ansible/hosts.yml`:
```yaml
---
- name: Raccogliere facts da tutti gli host dell'inventory
  hosts: all
  gather_facts: true
  tasks: []

- name: Generare /etc/myhosts sugli host dev
  hosts: dev
  become: true
  tasks:
    - name: Renderizzare template hosts.j2
      ansible.builtin.template:
        src: templates/hosts.j2
        dest: /etc/myhosts
        owner: root
        group: root
        mode: '0644'
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/hosts.yml
ansible dev -m command -a 'cat /etc/myhosts'
```
</details>

---

## Task 15 — Contenuto Condizionale di `/etc/issue` per Gruppo (`issue.yml`)
Crea `/home/devops/ansible/issue.yml` che imposti `/etc/issue` su tutti gli host come segue:
- Gruppo `dev`: `Development`
- Gruppo `test`: `Test`
- Gruppo `prod`: `Production`

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/issue.yml`:
```yaml
---
- name: Impostare /etc/issue in base al gruppo
  hosts: all
  become: true
  tasks:
    - name: Impostare /etc/issue per dev
      ansible.builtin.copy:
        content: "Development\n"
        dest: /etc/issue
        mode: '0644'
      when: "'dev' in group_names"

    - name: Impostare /etc/issue per test
      ansible.builtin.copy:
        content: "Test\n"
        dest: /etc/issue
        mode: '0644'
      when: "'test' in group_names"

    - name: Impostare /etc/issue per prod
      ansible.builtin.copy:
        content: "Production\n"
        dest: /etc/issue
        mode: '0644'
      when: "'prod' in group_names"
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/issue.yml
ansible all -m command -a 'cat /etc/issue'
```
</details>

---

## Task 16 — Directory Web Condivisa con SGID, Link Simbolico e SELinux (`webcontent.yml`)
Crea `/home/devops/ansible/webcontent.yml` sul gruppo `dev`:
- Crea la directory `/webdev` di proprietà del gruppo `opsdev` con permessi `2775` (SGID bit attivo).
- Imposta il contesto SELinux persistente `httpd_sys_content_t` su `/webdev(/.*)?` e applica `restorecon`.
- Crea un link simbolico `/var/www/html/webdev` che punta a `/webdev`.
- Crea `/webdev/index.html` contenente `Development`.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/webcontent.yml`:
```yaml
---
- name: Configurare directory web condivisa su dev
  hosts: dev
  become: true
  tasks:
    - name: Assicurare pacchetto policycoreutils-python-utils
      ansible.builtin.dnf:
        name: policycoreutils-python-utils
        state: present

    - name: Creare /webdev con gruppo opsdev e SGID (2775)
      ansible.builtin.file:
        path: /webdev
        state: directory
        group: opsdev
        mode: '2775'

    - name: Impostare fcontext SELinux persistente su /webdev
      community.general.sefcontext:
        target: '/webdev(/.*)?'
        setype: httpd_sys_content_t
        state: present
      register: fctx

    - name: Applicare restorecon su /webdev
      ansible.builtin.command: restorecon -Rv /webdev
      when: fctx.changed

    - name: Creare link simbolico /var/www/html/webdev -> /webdev
      ansible.builtin.file:
        src: /webdev
        dest: /var/www/html/webdev
        state: link

    - name: Creare /webdev/index.html
      ansible.builtin.copy:
        content: "Development\n"
        dest: /webdev/index.html
        mode: '0644'
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/webcontent.yml
ansible dev -m command -a 'ls -ldZ /webdev /var/www/html/webdev'
curl http://node1.example.com/webdev/index.html
```
</details>

---

## Task 17 — Report Hardware Dinamico via Facts (`hwreport.yml`)
Crea `/home/devops/ansible/hwreport.yml` che generi `/root/hwreport.txt` su tutti i managed nodes contenente:
- `HOST=<hostname>`
- `MEMORY=<RAM in MB>`
- `BIOS=<versione BIOS>`
- `DISK_VDA=<dimensione vda o NONE>`
- `DISK_VDB=<dimensione vdb o NONE>`

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/templates/hwreport.j2`:
```jinja2
HOST={{ ansible_facts['hostname'] | default('NONE') }}
MEMORY={{ ansible_facts['memtotal_mb'] | default('NONE') }}
BIOS={{ ansible_facts['bios_version'] | default('NONE') }}
DISK_VDA={{ ansible_facts['devices']['vda']['size'] if 'vda' in ansible_facts['devices'] else 'NONE' }}
DISK_VDB={{ ansible_facts['devices']['vdb']['size'] if 'vdb' in ansible_facts['devices'] else 'NONE' }}
```

File `/home/devops/ansible/hwreport.yml`:
```yaml
---
- name: Generare report hardware su tutti i nodi
  hosts: all
  become: true
  tasks:
    - name: Creare /root/hwreport.txt da template
      ansible.builtin.template:
        src: templates/hwreport.j2
        dest: /root/hwreport.txt
        owner: root
        group: root
        mode: '0644'
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/hwreport.yml
ansible all -m command -a 'cat /root/hwreport.txt'
```
</details>

---

## Task 18 — Cron Job Pianificato (`cron.yml`)
Crea `/home/devops/ansible/cron.yml` che su tutti i nodi del gruppo `prod` configuri un cron job per l'utente `devops` che esegua `logger "EX294 in progress"` ogni 2 minuti.

<details><summary>Mostra Soluzione</summary>

File `/home/devops/ansible/cron.yml`:
```yaml
---
- name: Configurare cron job su prod
  hosts: prod
  become: true
  tasks:
    - name: Creare cron job ogni 2 minuti per devops
      ansible.builtin.cron:
        name: "EX294 progress logger"
        user: devops
        minute: "*/2"
        job: 'logger "EX294 in progress"'
        state: present
```

Esecuzione e verifica:
```bash
ansible-playbook /home/devops/ansible/cron.yml
ansible prod -m command -a 'crontab -l -u devops'
```
</details>

---

# Sezione II — Scenari Avanzati, PBQ ad Alta Difficoltà e Troubleshooting (Task 19–26)

I seguenti 8 scenari coprono i casi d'esame più selettivi di **EX294 su RHEL 9**: debugging di `ansible-navigator` ed Execution Environments, Multi-Vault ID, rolling update con `serial` + `delegate_to`, storage avanzato (`parted` + `lvg` + `lvol` + `resizefs` + `swap`), hardening SSH + porta custom SELinux (`seport`) + `validate`, RHEL System Roles (`storage` e `network`), `custom facts` eseguibili e risoluzione di playbook non idempotenti.

---

## Task 19 — Troubleshooting `ansible-navigator` con Execution Environment Offline (PBQ)
Un collega ha configurato `/home/devops/ansible/ansible-navigator.yml`, ma eseguendo `ansible-navigator run apache.yml -m stdout` ottiene tre errori distinti:
1. `Error: trying to pull utility.example.com/ee-supported-rhel8:latest: dial tcp: lookup utility.example.com: no such host` (nonostante `podman images` mostri l'immagine già presente in locale!).
2. `ERROR! the role 'rhel-system-roles.timesync' was not found` dentro l'EE (anche se `rhel-system-roles` è installato in `/usr/share/ansible/roles` sul control node!).
3. `ERROR! Decryption failed` perché `ansible.cfg` punta a `vault_password_file = /tmp/secret.txt`.

Individua le 3 cause radice e fornisci la configurazione corretta di `ansible-navigator.yml` e `ansible.cfg`.

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Cause Radice
1. **Pull policy errata (`tag` o `always`)**: in ambiente offline EX294, `pull.policy: tag` (default) tenta comunque di contattare il registry per verificare il digest del tag `:latest`. Va impostata a `never` (o `missing`).
2. **`/usr/share/ansible/roles` non montato nel container EE**: `ansible-navigator` monta automaticamente solo la directory di lavoro (`$PWD`), non `/usr/share/ansible/roles` dall'host. Serve un `volume-mounts` esplicito con opzione `ro,Z` (o `ro`).
3. **`/tmp/secret.txt` fuori da `$PWD`**: dentro il container EE `/tmp` è il `/tmp` effimero del container, non quello dell'host! Il file password va spostato dentro `/home/devops/ansible/secret.txt` (permessi `0600`) e referenziato come `./secret.txt`.

### Configurazione Corretta (`/home/devops/ansible/ansible-navigator.yml`)
```yaml
---
ansible-navigator:
  ansible:
    config:
      path: ./ansible.cfg
    inventory:
      entries:
        - ./inventory
  execution-environment:
    enabled: true
    image: utility.example.com/ee-supported-rhel8:latest
    pull:
      policy: never
    volume-mounts:
      - src: /usr/share/ansible/roles
        dest: /usr/share/ansible/roles
        options: ro,Z
  mode: stdout
  playbook-artifact:
    enable: false
```

E in `/home/devops/ansible/ansible.cfg`:
```ini
[defaults]
vault_password_file = ./secret.txt
roles_path = ./roles:/usr/share/ansible/roles
```

Comandi di verifica:
```bash
mv /tmp/secret.txt /home/devops/ansible/secret.txt && chmod 0600 /home/devops/ansible/secret.txt
ansible-navigator run timesync.yml -m stdout
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: impostare `execution-environment.enabled: false`. Aggira il problema ma viola il requisito di eseguire dentro l'EE (e sul control node potrebbero mancare le collections preinstallate nell'EE).
- *Distrattore B*: copiare `/usr/share/ansible/roles` senza aggiornare `roles_path` in `ansible.cfg`. Se `roles_path` non include la directory, Ansible continua a non trovarli.
- *Distrattore C*: montare `/tmp` dell'host dentro l'EE. Cattiva pratica di sicurezza e comunque `secret.txt` in `/tmp` verrebbe rimosso al reboot dal `systemd-tmpfiles-clean`.
</details>

---

## Task 20 — Hardening SSH con `lineinfile`, `validate`, Porta Custom SELinux (`seport`) e Firewalld (`sshd_hardening.yml`)
Crea `/home/devops/ansible/sshd_hardening.yml` sul gruppo `prod` che:
1. Modifichi `/etc/ssh/sshd_config` in modo idempotente per:
   - Disabilitare il login root (`PermitRootLogin no`)
   - Disabilitare l'autenticazione password (`PasswordAuthentication no`)
   - Aggiungere la porta di ascolto `2222` mantenendo anche la `22` (oppure configurare `Port 2222` su un drop-in `/etc/ssh/sshd_config.d/99-ex294.conf`), validando **sempre** la sintassi con `/usr/sbin/sshd -t -f %s` prima di applicare.
2. Consenta la porta `2222/tcp` in SELinux (`ssh_port_t`) e su `firewalld` (permanente + immediato) **prima** di riavviare `sshd` via handler!

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Motivazione
Su RHEL 9, se riavvii `sshd` con `Port 2222` **prima** di aver autorizzato `2222/tcp` in SELinux (`ssh_port_t`), `sshd` fallisce il bind (`Permission denied`) e perdi l'accesso SSH al nodo! L'ordine deve quindi essere: 1) `seport`, 2) `firewalld`, 3) modifica configurazione con `validate:` che notifica l'handler `Restart sshd`.

### File `/home/devops/ansible/sshd_hardening.yml`
```yaml
---
- name: Hardening SSHD con porta custom 2222, SELinux e Firewalld
  hosts: prod
  become: true
  tasks:
    - name: Assicurare policycoreutils-python-utils per gestione seport
      ansible.builtin.dnf:
        name: policycoreutils-python-utils
        state: present

    - name: Autorizzare porta 2222/tcp in SELinux (ssh_port_t)
      community.general.seport:
        ports: 2222
        proto: tcp
        setype: ssh_port_t
        state: present

    - name: Aprire porta 2222/tcp su firewalld (permanente e immediato)
      ansible.posix.firewalld:
        port: 2222/tcp
        permanent: true
        immediate: true
        state: enabled

    - name: Applicare hardening su /etc/ssh/sshd_config con validazione
      ansible.builtin.lineinfile:
        path: /etc/ssh/sshd_config
        regexp: "{{ item.regexp }}"
        line: "{{ item.line }}"
        validate: '/usr/sbin/sshd -t -f %s'
      loop:
        - { regexp: '^#?PermitRootLogin\s+', line: 'PermitRootLogin no' }
        - { regexp: '^#?PasswordAuthentication\s+', line: 'PasswordAuthentication no' }
      notify: Restart sshd

    - name: Configurare porte 22 e 2222 via drop-in /etc/ssh/sshd_config.d/99-ports.conf
      ansible.builtin.copy:
        dest: /etc/ssh/sshd_config.d/99-ports.conf
        owner: root
        group: root
        mode: '0600'
        content: |
          Port 22
          Port 2222
        validate: '/usr/sbin/sshd -t -f %s'
      notify: Restart sshd

  handlers:
    - name: Restart sshd
      ansible.builtin.systemd:
        name: sshd
        state: restarted
```

Verifica:
```bash
ansible-playbook /home/devops/ansible/sshd_hardening.yml
ansible prod -m command -a 'semanage port -l | grep ssh_port_t'
ansible prod -m command -a 'ss -tlnp | grep sshd'
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: usare `ansible.builtin.lineinfile` con `regexp: 'PermitRootLogin'` senza `^#?`. Può matchare una riga di commento descrittiva o creare duplicati ad ogni run.
- *Distrattore B*: dimenticare `community.general.seport` pensando che `firewalld` basti. Con SELinux `Enforcing`, `sshd` non può fare `bind()` su 2222/tcp senza il tipo `ssh_port_t`.
- *Distrattore C*: omettere `Port 22` nel drop-in quando l'inventory Ansible usa la porta 22 di default: al riavvio di `sshd`, il secondo run del playbook fallirebbe con `Connection refused`!
</details>

---

## Task 21 — Rolling Update Zero-Downtime con `serial`, `delegate_to`, `max_fail_percentage` e `wait_for` (`rolling_web.yml`)
Scrivi `/home/devops/ansible/rolling_web.yml` per aggiornare il gruppo `webservers` (`node3`, `node4`) **un nodo alla volta** senza interruzione del servizio dietro il load balancer `node5.example.com`:
1. Usa `serial: 1` e `max_fail_percentage: 0` (se un nodo fallisce, interrompi subito il rollout prima di toccare il secondo nodo!).
2. Prima dell'aggiornamento, registra un evento di manutenzione sul load balancer `node5.example.com` usando `delegate_to: node5.example.com`.
3. Aggiorna il pacchetto `httpd`, riavvia `httpd`, attendi che la porta `80` sia in ascolto con `ansible.builtin.wait_for` e verifica HTTP `200` dal control node con `ansible.builtin.uri` delegato a `localhost` (`become: false`).

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Motivazione
In un aggiornamento rolling su nodi bilanciati, `serial: 1` fa completare l'intero play su `node3` prima di iniziare su `node4`. `max_fail_percentage: 0` (o `any_errors_fatal: true`) garantisce che se `node3` non supera il test HTTP 200, `node4` non venga mai portato giù. Sul task `delegate_to: localhost`, impostare `become: false` evita di tentare `sudo` inutilmente sul control node.

### File `/home/devops/ansible/rolling_web.yml`
```yaml
---
- name: Rolling update zero-downtime dei webservers
  hosts: webservers
  become: true
  serial: 1
  max_fail_percentage: 0
  tasks:
    - name: Segnalare inizio manutenzione sul load balancer
      ansible.builtin.lineinfile:
        path: /var/log/lb_maintenance.log
        create: true
        mode: '0644'
        line: "MAINT_START {{ inventory_hostname }}"
      delegate_to: node5.example.com

    - name: Aggiornare pacchetto httpd
      ansible.builtin.dnf:
        name: httpd
        state: latest
      notify: Restart httpd

    - name: Applicare subito eventuale restart httpd prima del check
      ansible.builtin.meta: flush_handlers

    - name: Attendere porta 80 in ascolto sul nodo
      ansible.builtin.wait_for:
        port: 80
        host: "{{ ansible_facts['default_ipv4']['address'] }}"
        timeout: 30
        state: started

    - name: Verificare risposta HTTP 200 dal Control Node
      ansible.builtin.uri:
        url: "http://{{ ansible_facts['default_ipv4']['address'] }}/"
        status_code: 200
      delegate_to: localhost
      become: false

    - name: Segnalare fine manutenzione sul load balancer
      ansible.builtin.lineinfile:
        path: /var/log/lb_maintenance.log
        line: "MAINT_END {{ inventory_hostname }}"
      delegate_to: node5.example.com

  handlers:
    - name: Restart httpd
      ansible.builtin.systemd:
        name: httpd
        state: restarted
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: dimenticare `ansible.builtin.meta: flush_handlers` prima di `wait_for` e `uri`. Gli handler girerebbero solo **dopo** la verifica HTTP, testando il vecchio processo `httpd` invece del nuovo!
- *Distrattore B*: usare `strategy: free` invece di `serial: 1`. `strategy: free` esegue tutti i nodi contemporaneamente senza barriere, causando downtime totale.
- *Distrattore C*: dimenticare `become: false` sul task `delegate_to: localhost`. Se `devops` non ha `sudo` passwordless sul control node, il task fallisce con `Missing sudo password`.
</details>

---

## Task 22 — Storage Avanzato: Partizionamento GPT + LVM + Estensione Online `resizefs` + Swap (`storage_full.yml`)
Su `node3.example.com` è presente un disco vuoto `/dev/vdb` da 4 GiB. Scrivi `/home/devops/ansible/storage_full.yml` che in modo idempotente:
1. Crei una tabella partizioni `gpt` su `/dev/vdb` con due partizioni:
   - `/dev/vdb1`: da `1MiB` a `3GiB` con flag `lvm`.
   - `/dev/vdb2`: da `3GiB` a `100%` (circa 1 GiB) con flag `swap`.
2. Crei il Volume Group `vg_app` su `/dev/vdb1` con Physical Extent size `16` MiB.
3. Crei il Logical Volume `lv_logs` da `1500m` con `resizefs: true` (così future estensioni espanderanno automaticamente il filesystem!), formattato in `xfs` e montato persistentemente su `/var/log/app`.
4. Formatti `/dev/vdb2` come `swap`, lo inserisca in `/etc/fstab` e attivi lo swap (`swapon`) in modo idempotente.

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Motivazione
Il modulo `community.general.filesystem` supporta `fstype: swap`, ma `ansible.posix.mount` **non attiva** automaticamente una partizione swap (`swapon`): aggiunge la riga in `/etc/fstab` con `state: present` e `path: none`, mentre l'attivazione live richiede `swapon -a` controllato in modo idempotente tramite `ansible_facts['swaptotal_mb']` o `swapon --show`.

### File `/home/devops/ansible/storage_full.yml`
```yaml
---
- name: Storage avanzato GPT + LVM + XFS resizefs + Swap su node3
  hosts: node3.example.com
  become: true
  tasks:
    - name: Creare partizione 1 (LVM, 3GiB) su /dev/vdb
      community.general.parted:
        device: /dev/vdb
        label: gpt
        number: 1
        part_start: 1MiB
        part_end: 3GiB
        flags: [ lvm ]
        state: present

    - name: Creare partizione 2 (Swap, resto disco) su /dev/vdb
      community.general.parted:
        device: /dev/vdb
        label: gpt
        number: 2
        part_start: 3GiB
        part_end: 100%
        flags: [ swap ]
        state: present

    - name: Creare VG vg_app con PE size 16 MiB
      community.general.lvg:
        vg: vg_app
        pvs: /dev/vdb1
        pesize: 16
        state: present

    - name: Creare LV lv_logs da 1500m con resizefs abilitato
      community.general.lvol:
        vg: vg_app
        lv: lv_logs
        size: 1500m
        resizefs: true
        state: present

    - name: Formattare /dev/vg_app/lv_logs in XFS
      community.general.filesystem:
        fstype: xfs
        dev: /dev/vg_app/lv_logs

    - name: Montare persistentemente /var/log/app
      ansible.posix.mount:
        path: /var/log/app
        src: /dev/vg_app/lv_logs
        fstype: xfs
        opts: defaults
        state: mounted

    - name: Formattare /dev/vdb2 come area swap
      community.general.filesystem:
        fstype: swap
        dev: /dev/vdb2

    - name: Aggiungere swap /dev/vdb2 a /etc/fstab
      ansible.posix.mount:
        path: none
        src: /dev/vdb2
        fstype: swap
        opts: sw
        state: present

    - name: Controllare se /dev/vdb2 e' gia' attivo nello swap
      ansible.builtin.command: swapon --show=NAME --noheadings
      register: active_swaps
      changed_when: false

    - name: Attivare swap /dev/vdb2 se non ancora attivo
      ansible.builtin.command: swapon /dev/vdb2
      when: "'/dev/vdb2' not in active_swaps.stdout"
```

Verifica:
```bash
ansible node3.example.com -m command -a 'vgs -o vg_name,vg_extent_size; lvs; swapon --show; grep -E "lv_logs|vdb2" /etc/fstab'
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: usare `state: mounted` su `ansible.posix.mount` per `fstype: swap`. Fallisce perché `mount` tenta di montare una directory `none` invece di chiamare `swapon`! Per lo swap si usa `path: none`, `state: present` + `swapon`.
- *Distrattore B*: eseguire `swapon /dev/vdb2` senza verificare `swapon --show`: al secondo run fallirebbe con `Device or resource busy`!
- *Distrattore C*: dimenticare `resizefs: true` su `lvol` quando un task successivo chiede di estendere il LV: il LV cresce ma `df -h` mostra ancora la vecchia dimensione.
</details>

---

## Task 23 — Custom Facts Eseguibile JSON + Report Jinja2 con `selectattr` e `map` (`custom_facts_report.yml`)
Crea `/home/devops/ansible/custom_facts_report.yml`:
1. Su tutti i nodi, distribuisci un **custom fact eseguibile** `/etc/ansible/facts.d/app_meta.fact` (permessi `0755`) che restituisca un JSON valido con le chiavi `tier` (il primo gruppo dell'host) e `has_httpd` (`true` se `/usr/sbin/httpd` esiste, altrimenti `false`).
2. Ricarica i facts locali (`ansible.builtin.setup` con `filter: ansible_local`) all'interno dello stesso play.
3. Genera sul control node (in `/home/devops/ansible/cluster_summary.txt`, usando `delegate_to: localhost`, `run_once: true`, `become: false`) un report elencando solo gli host dove `has_httpd == true` ordinati alfabeticamente.

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Motivazione
Un file `.fact` in `/etc/ansible/facts.d/` può essere statico (INI/JSON) oppure uno **script eseguibile** (`chmod 0755`) che stampa JSON su `stdout`. Poiché Ansible raccoglie i facts all'inizio del play (prima che lo script esista), è obbligatorio invocare `ansible.builtin.setup` con `filter: ansible_local` dopo aver installato lo script.

### File `/home/devops/ansible/templates/cluster_summary.j2`
```jinja2
# Nodi con HTTPD installato (da Custom Facts eseguibili):
{% for h in groups['all'] | sort %}
{% if hostvars[h]['ansible_facts']['ansible_local']['app_meta']['has_httpd'] | bool %}
- {{ h }} (tier={{ hostvars[h]['ansible_facts']['ansible_local']['app_meta']['tier'] }})
{% endif %}
{% endfor %}
```

### File `/home/devops/ansible/custom_facts_report.yml`
```yaml
---
- name: Distribuire custom fact eseguibile e generare report centralizzato
  hosts: all
  become: true
  tasks:
    - name: Creare directory /etc/ansible/facts.d
      ansible.builtin.file:
        path: /etc/ansible/facts.d
        state: directory
        mode: '0755'

    - name: Installare script eseguibile /etc/ansible/facts.d/app_meta.fact
      ansible.builtin.copy:
        dest: /etc/ansible/facts.d/app_meta.fact
        mode: '0755'
        content: |
          #!/bin/bash
          if [ -x /usr/sbin/httpd ]; then
            HAS_HTTPD="true"
          else
            HAS_HTTPD="false"
          fi
          printf '{"tier": "%s", "has_httpd": %s}\n' "{{ group_names[0] | default('ungrouped') }}" "$HAS_HTTPD"

    - name: Ricaricare ansible_local facts dopo creazione script
      ansible.builtin.setup:
        filter: ansible_local

    - name: Generare report cluster_summary.txt sul Control Node una sola volta
      ansible.builtin.template:
        src: templates/cluster_summary.j2
        dest: /home/devops/ansible/cluster_summary.txt
        mode: '0644'
      delegate_to: localhost
      run_once: true
      become: false
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: creare `app_meta.fact` con permessi `0644` invece di `0755`. Ansible prova a parsarlo come INI/JSON statico invece di eseguirlo e fallisce con `failed loading fact - please check content`.
- *Distrattore B*: dimenticare `ansible.builtin.setup: { filter: ansible_local }`. Il template fallisce al primo run con `'dict object' has no attribute 'app_meta'`.
- *Distrattore C*: omettere `run_once: true` sul task `delegate_to: localhost`: tutti e 5 i nodi scriverebbero in concorrenza lo stesso file sul control node!
</details>

---

## Task 24 — Multi-Vault ID (`--vault-id`) e Precedenza Variabili in un Role (`vault_precedence.yml`)
Hai due ambienti con chiavi di cifratura diverse:
- `group_vars/dev/vault.yml` cifrato con Vault ID `dev` (`dev_pass.txt`).
- `group_vars/prod/vault.yml` cifrato con Vault ID `prod` (`prod_pass.txt`).
Inoltre un ruolo `roles/myapp` definisce `app_timeout: 30` in `roles/myapp/vars/main.yml`, ma `group_vars/prod/vars.yml` definisce `app_timeout: 120`.
1. Quale valore di `app_timeout` verrà applicato su `prod` e perché?
2. Come correggi il ruolo affinché `group_vars/prod/vars.yml` vinca, mantenendo `30` come valore di fallback per tutti gli altri gruppi?
3. Scrivi il comando esatto per eseguire `site.yml` decifrando entrambi i vault contemporaneamente.

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Risposte Motivate
1. **Vince `30` (`roles/myapp/vars/main.yml`)!** Nella scala di precedenza Ansible, `role vars` (`vars/main.yml`, livello 12) ha priorità **superiore** sia a `group_vars` (livello 5-6) sia a `host_vars` (livello 7-8) sia a `play vars` (livello 10)!
2. **Correzione**: sposta `app_timeout: 30` da `roles/myapp/vars/main.yml` a **`roles/myapp/defaults/main.yml`** (livello 1 — priorità minima). In questo modo `group_vars/prod/vars.yml` (`120`) sovrascrive automaticamente il default su `prod`, mentre `dev` e `test` ereditano `30`.
3. **Comando Multi-Vault ID**:
```bash
ansible-playbook site.yml \
  --vault-id dev@/home/devops/ansible/dev_pass.txt \
  --vault-id prod@/home/devops/ansible/prod_pass.txt
```
Oppure configurabile permanentemente in `ansible.cfg`:
```ini
[defaults]
vault_identity_list = dev@./dev_pass.txt, prod@./prod_pass.txt
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: passare `-e "app_timeout=120"` da CLI. Funziona solo per quel run, ma sovrascriverebbe `app_timeout` su **tutti** i gruppi (anche `dev` e `test`!) e non sarebbe persistente quando il grader rilancia il playbook senza `-e`.
- *Distrattore B*: usare due volte `--vault-password-file` invece di `--vault-id`. Per file cifrati con header `1.2` etichettati (`dev`, `prod`), `--vault-id label@path` abbina direttamente la password al label evitando errori di decifratura.
</details>

---

## Task 25 — RHEL System Role `network` + `firewall` Combinati (`net_fw_roles.yml`)
Usa esclusivamente i **RHEL System Roles** (`rhel-system-roles.network` e `rhel-system-roles.firewall`) nel playbook `/home/devops/ansible/net_fw_roles.yml` sui nodi `prod` per:
1. Configurare la connessione Ethernet secondaria `eth1` con IP statico `192.168.100.13/24` (su `node3`) e `192.168.100.14/24` (su `node4`) usando `host_vars/`, `dhcp4: false`, `autoconnect: true`, `state: up`, `zone: internal`.
2. Aprire nella zona `internal` la porta `9090/tcp` e nella zona `public` i servizi `http` e `https` in modo permanente e immediato.

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Motivazione
Separando l'IP per singolo host in `host_vars/node3.example.com.yml` e `host_vars/node4.example.com.yml`, il playbook rimane completamente pulito, generico e privo di `when:` ridondanti.

### File `host_vars/node3.example.com.yml` e `host_vars/node4.example.com.yml`
```yaml
# host_vars/node3.example.com.yml
---
eth1_ip: 192.168.100.13/24

# host_vars/node4.example.com.yml
---
eth1_ip: 192.168.100.14/24
```

### File `/home/devops/ansible/net_fw_roles.yml`
```yaml
---
- name: Configurare rete secondaria e firewall tramite RHEL System Roles
  hosts: prod
  become: true
  vars:
    network_connections:
      - name: eth1
        type: ethernet
        interface_name: eth1
        state: up
        autoconnect: true
        zone: internal
        ip:
          dhcp4: false
          address:
            - "{{ eth1_ip }}"
    firewall:
      - zone: internal
        port: 9090/tcp
        state: enabled
        permanent: true
        immediate: true
      - zone: public
        service:
          - http
          - https
        state: enabled
        permanent: true
        immediate: true
  roles:
    - rhel-system-roles.network
    - rhel-system-roles.firewall
```

Verifica:
```bash
ansible-playbook /home/devops/ansible/net_fw_roles.yml
ansible prod -m command -a 'nmcli -t -f NAME,DEVICE,STATE con show'
ansible prod -m command -a 'firewall-cmd --zone=internal --list-all --permanent'
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: scrivere `address: "{{ eth1_ip }}"` come stringa invece di lista YAML (`- "{{ eth1_ip }}"`). Il ruolo `rhel-system-roles.network` richiede una **lista** sotto `ip.address`!
- *Distrattore B*: dimenticare il prefisso CIDR (`/24`) in `address`. Senza `/24`, `network` fallisce la validazione dell'indirizzo IP.
</details>

---

## Task 26 — Troubleshooting: Diagnosi e Fix di un Playbook Non Idempotente con `include_role` vs `import_role` (PBQ)
Un candidato esegue `ansible-playbook deploy.yml --tags web` e osserva due anomalie:
1. I task taggati `web` dentro il ruolo `apache` vengono **completamente saltati**, pur essendo correttamente taggati in `roles/apache/tasks/main.yml`.
2. Quando gira senza `--tags`, il task di creazione utenti riporta **`changed=1` ad ogni esecuzione**.

Ecco l'estratto di `deploy.yml`:
```yaml
- name: Deploy web e utenti
  hosts: webservers
  become: true
  tasks:
    - name: Caricare ruolo apache
      ansible.builtin.include_role:
        name: apache

    - name: Creare utente webadmin
      ansible.builtin.user:
        name: webadmin
        groups: wheel
        password: "{{ 'RedHat2026!' | password_hash('sha512') }}"
        state: present
```
Spiega esattamente perché si verificano entrambe le anomalie e riscrivi il playbook corretto.

<details><summary>Mostra Soluzione Motivata e Analisi Distrattori</summary>

### Diagnosi delle 2 Anomalie
1. **Tag saltati con `include_role`**: `include_role` è **dinamico** (valutato a runtime). Quando lanci `--tags web`, Ansible controlla i tag sul task `include_role` stesso: non avendo `tags: web` (o `tags: always`), il task `include_role` viene skippato e Ansible **non legge nemmeno** i task interni di `apache`!
   - **Soluzione**: usare `ansible.builtin.import_role` (statico: i tag interni del ruolo sono visibili a parsing-time!), oppure aggiungere `tags: [always]` / `apply: { tags: [web] }` su `include_role`.
2. **`changed=1` ad ogni run su `user`**: ci sono **due** difetti nel task `user`:
   - `password_hash('sha512')` **senza secondo argomento (salt)** genera un salt casuale ad ogni esecuzione, quindi l'hash cambia sempre e `/etc/shadow` viene riscritto ogni volta!
   - Manca `append: true`: se `webadmin` apparteneva anche ad altri gruppi supplementari, verrebbero rimossi.

### Playbook Corretto (`deploy.yml`)
```yaml
---
- name: Deploy web e utenti (corretto e idempotente)
  hosts: webservers
  become: true
  tasks:
    - name: Importare staticamente ruolo apache (preserva --tags interni)
      ansible.builtin.import_role:
        name: apache

    - name: Creare utente webadmin in modo 100% idempotente
      ansible.builtin.user:
        name: webadmin
        groups: wheel
        append: true
        password: "{{ 'RedHat2026!' | password_hash('sha512', 'webadmin' | hash('sha256') | truncate(16, true, '')) }}"
        state: present
```

Verifica:
```bash
ansible-playbook deploy.yml --list-tasks --tags web
ansible-playbook deploy.yml
ansible-playbook deploy.yml   # Verifica changed=0!
```

### Analisi dei Distrattori / Errori Comuni
- *Distrattore A*: aggiungere `changed_when: false` al task `user`. Nasconde il sintomo nel log, ma Ansible continua comunque a rigenerare l'hash e riscrivere `/etc/shadow` ad ogni run!
- *Distrattore B*: usare `update_password: on_create` come unico fix. Se l'utente esiste già con una password vecchia (es. pre-creato dall'ambiente d'esame), `on_create` **non aggiorna** la password richiesta dal grader! Il salt deterministico invece aggiorna la password se diversa ed è `ok` se già uguale.
</details>
