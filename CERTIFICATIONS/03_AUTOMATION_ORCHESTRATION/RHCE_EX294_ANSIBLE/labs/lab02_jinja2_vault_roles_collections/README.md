# Lab 02 — Jinja2 Templates, Ansible Vault, Roles Custom e Collections

**Obiettivo**: padroneggiare i template Jinja2 con `hostvars` e cicli `for`, proteggere password con **Ansible Vault** (`locker.yml` + `rekey`), creare un ruolo custom riutilizzabile con `ansible-galaxy role init` e installare collections tramite `requirements.yml`.

---

## Prerequisiti
- Ambiente di 3 nodi (`node1`, `node2`, `node3`) e `ansible.cfg` + `inventory` dal **Lab 01** (o 3 VM RHEL 9 / Rocky 9).

---

## Passo 1 — Creare il File Vault (`locker.yml`) e Testare `rekey`

```bash
cd ~/ex294_lab01
mkdir -p templates roles collections

# Creare file password Vault
echo 'OldVaultPass2026' > secret.txt
chmod 0600 secret.txt

# Creare locker.yml e cifrarlo
cat << 'EOF' > locker.yml
---
pw_developer: DevSecret123!
pw_manager: MgrSecret456!
EOF

ansible-vault encrypt --vault-password-file=secret.txt locker.yml
head -n 2 locker.yml   # Deve iniziare con $ANSIBLE_VAULT;1.1;AES256

# Testare il rekey verso una nuova password
echo 'NewVaultPass2026' > new_secret.txt
chmod 0600 new_secret.txt
ansible-vault rekey --vault-password-file=secret.txt --new-vault-password-file=new_secret.txt locker.yml
mv new_secret.txt secret.txt

# Verificare la lettura
ansible-vault view --vault-password-file=secret.txt locker.yml
```

---

## Passo 2 — Creare `user_list.yml` e Playbook Idempotente `users.yml`

Crea `user_list.yml`:
```yaml
---
users:
  - name: alice
    job: developer
  - name: bob
    job: developer
  - name: carol
    job: manager
```

Crea `users.yml`:
```yaml
---
- name: Creare utenti da user_list.yml e locker.yml
  hosts: all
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
        groups: opsdev
        append: true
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
        groups: opsmgr
        append: true
        password: "{{ pw_manager | password_hash('sha512', item.name | hash('sha256') | truncate(16, true, '')) }}"
        state: present
      loop: "{{ users }}"
      loop_control:
        label: "{{ item.name }}"
      when:
        - item.job == 'manager'
        - "'prod' in group_names"
```

Esegui due volte per verificare l'idempotenza (grazie al salt deterministico):
```bash
ansible-playbook users.yml --vault-password-file=secret.txt
ansible-playbook users.yml --vault-password-file=secret.txt
ansible all -m command -a 'getent group opsdev opsmgr'
```

---

## Passo 3 — Template Jinja2 Dinamico `/etc/myhosts` con `hostvars`

Crea `templates/hosts.j2`:
```jinja2
127.0.0.1   localhost localhost.localdomain
{% for host in groups['all'] %}
{{ hostvars[host]['ansible_facts']['default_ipv4']['address'] }} {{ hostvars[host]['ansible_facts']['fqdn'] }} {{ hostvars[host]['ansible_facts']['hostname'] }}
{% endfor %}
```

Crea `hosts.yml`:
```yaml
---
- name: Raccogliere facts da tutti i nodi
  hosts: all
  gather_facts: true
  tasks: []

- name: Generare /etc/myhosts su dev
  hosts: dev
  become: true
  tasks:
    - name: Renderizzare hosts.j2
      ansible.builtin.template:
        src: templates/hosts.j2
        dest: /etc/myhosts
        mode: '0644'
```

Esegui e verifica:
```bash
ansible-playbook hosts.yml
ansible dev -m command -a 'cat /etc/myhosts'
```

---

## Passo 4 — Creare un Role Custom `webapp` e Installare Collections

```bash
ansible-galaxy role init roles/webapp
```

Modifica `roles/webapp/defaults/main.yml`:
```yaml
---
webapp_message: "Benvenuto dal ruolo webapp"
webapp_dir: /opt/webapp
```

Modifica `roles/webapp/templates/info.txt.j2`:
```jinja2
{{ webapp_message }}
Host: {{ ansible_facts['fqdn'] }}
OS: {{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }}
```

Modifica `roles/webapp/tasks/main.yml`:
```yaml
---
- name: Creare directory applicazione
  ansible.builtin.file:
    path: "{{ webapp_dir }}"
    state: directory
    mode: '0755'

- name: Distribuire file info.txt da template
  ansible.builtin.template:
    src: info.txt.j2
    dest: "{{ webapp_dir }}/info.txt"
    mode: '0644'
```

Crea `webapp.yml` e lancialo:
```yaml
---
- name: Applicare ruolo custom webapp su prod
  hosts: prod
  become: true
  roles:
    - role: webapp
      vars:
        webapp_message: "Produzione EX294 attiva!"
```

```bash
ansible-playbook webapp.yml
ansible prod -m command -a 'cat /opt/webapp/info.txt'
```

### Installare Collections da `requirements.yml`
```yaml
# collections/requirements.yml
---
collections:
  - name: ansible.posix
  - name: community.general
```
```bash
ansible-galaxy collection install -r collections/requirements.yml -p collections/
ansible-galaxy collection list
```
