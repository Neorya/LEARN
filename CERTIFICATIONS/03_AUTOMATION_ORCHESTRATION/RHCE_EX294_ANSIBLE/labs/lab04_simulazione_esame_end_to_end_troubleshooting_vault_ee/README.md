# Lab 04 — Simulazione End-to-End EX294: Multi-Vault ID, Troubleshooting Playbook Rotto, Jinja2 Avanzato e Role con Handlers

**Obiettivo**: affrontare una simulazione avanzata e **100% riproducibile in locale** (in `/tmp/ex294_lab04/`) che combina i compiti più insidiosi dell'esame **RHCE EX294**:
1. Bootstrap dell'ambiente e generazione automatica dei dataset d'esame in `/tmp/ex294_lab04/`.
2. Gestione avanzata di **Ansible Vault** con **Vault ID multipli** (`--vault-id`), `rekey` e `encrypt_string`.
3. **Troubleshooting e fix di un playbook rotto** (`broken_deploy.yml`) contenente 5 bug reali da esame (precedenza variabili, `when:` con confronto stringa/intero, `blockinfile` con marker duplicato, `command` non idempotente, `handler` non notificato).
4. Costruzione di un **Role custom `audit_report`** con `defaults/main.yml`, `handlers/main.yml` e template Jinja2 avanzato (`selectattr`, `map`, `default`, `loop.last`).
5. **Verifica automatizzata** di idempotenza (`changed=0` al secondo run) e checklist finale.

---

## Prerequisiti
- Linux con `ansible-core` (2.14+) e `python3` installati (puoi eseguire tutto su `localhost` con `connection=local` senza bisogno di VM/container esterni, oppure adattare l'inventory ai tuoi 3 container del Lab 01).

---

## Passo 1 — Generare Ambiente e Dataset d'Esame in `/tmp/ex294_lab04/`

Esegui questo blocco per creare la directory di lavoro, i file di input (`inventory`, `ansible.cfg`, `users_dataset.yml`, `legacy_vault.yml`, `broken_deploy.yml`) e le password Vault:

```bash
rm -rf /tmp/ex294_lab04
mkdir -p /tmp/ex294_lab04/{roles,collections,templates,group_vars/prod,host_vars,output}
cd /tmp/ex294_lab04

# 1. ansible.cfg (locale, pulito e deterministico)
cat << 'EOF' > /tmp/ex294_lab04/ansible.cfg
[defaults]
inventory = /tmp/ex294_lab04/inventory
roles_path = /tmp/ex294_lab04/roles:/usr/share/ansible/roles
collections_path = /tmp/ex294_lab04/collections:/usr/share/ansible/collections
host_key_checking = False
retry_files_enabled = False
EOF

# 2. Inventory simulato multi-gruppo su localhost (con variabili di ambiente realistiche)
cat << 'EOF' > /tmp/ex294_lab04/inventory
[dev]
app-dev01 ansible_connection=local env_tier=development max_conn=50

[test]
app-tst01 ansible_connection=local env_tier=testing max_conn=100

[prod]
app-prd01 ansible_connection=local env_tier=production max_conn=500
app-prd02 ansible_connection=local env_tier=production max_conn=500

[webservers:children]
prod
EOF

# 3. Dataset utenti/servizi d'esame
cat << 'EOF' > /tmp/ex294_lab04/users_dataset.yml
---
team_users:
  - name: elena
    role: developer
    uid: 2101
    active: true
  - name: marco
    role: developer
    uid: 2102
    active: false
  - name: giulia
    role: manager
    uid: 2201
    active: true
  - name: luca-ops
    role: manager
    uid: 2202
    active: true
EOF

# 4. Password Vault iniziali (permessi 0600, MAI +x!)
printf 'OldLegacyPass2025\n' > /tmp/ex294_lab04/old_pass.txt
printf 'DevVaultPass2026\n'  > /tmp/ex294_lab04/dev_pass.txt
printf 'ProdVaultPass2026\n' > /tmp/ex294_lab04/prod_pass.txt
chmod 0600 /tmp/ex294_lab04/*_pass.txt

# 5. File Vault legacy da sottoporre a rekey
cat << 'EOF' > /tmp/ex294_lab04/legacy_vault.yml
---
legacy_api_token: "EX294-TOKEN-998877"
EOF
ansible-vault encrypt --vault-password-file=/tmp/ex294_lab04/old_pass.txt /tmp/ex294_lab04/legacy_vault.yml

# 6. Playbook ROTTO (contiene 5 bug intenzionali da correggere al Passo 3!)
cat << 'EOF' > /tmp/ex294_lab04/broken_deploy.yml
---
- name: Playbook con 5 bug EX294 da diagnosticare e correggere
  hosts: all
  gather_facts: true
  vars:
    min_major_ver: "1"
  tasks:
    # BUG 1: confronto stringa vs intero senza cast | int e uso improprio di {{ }} in when
    - name: Verificare versione OS
      ansible.builtin.debug:
        msg: "OS supportato su {{ inventory_hostname }}"
      when: "{{ ansible_facts['distribution_major_version'] }} >= 1"

    # BUG 2: command read-only che riporta sempre changed=true (rompe idempotenza!)
    - name: Controllare data di sistema
      ansible.builtin.command: uname -r
      register: kernel_out

    # BUG 3 & 4: due blockinfile sullo stesso file SENZA marker diversi (il 2o sovrascrive il 1o!)
    - name: Inserire blocco 1 in /tmp/ex294_lab04/output/app.conf
      ansible.builtin.blockinfile:
        path: "/tmp/ex294_lab04/output/{{ inventory_hostname }}.conf"
        create: true
        block: |
          [general]
          env={{ env_tier }}
      notify: Log config updated

    - name: Inserire blocco 2 in /tmp/ex294_lab04/output/app.conf
      ansible.builtin.blockinfile:
        path: "/tmp/ex294_lab04/output/{{ inventory_hostname }}.conf"
        create: true
        block: |
          [limits]
          max_conn={{ max_conn }}
      notify: Log config updated

  handlers:
    # BUG 5: nome handler non coincide con notify ("Log config updated" vs "Log configuration updated")
    - name: Log configuration updated
      ansible.builtin.copy:
        content: "Updated on {{ inventory_hostname }}\n"
        dest: "/tmp/ex294_lab04/output/{{ inventory_hostname }}.reloaded"
EOF
```

Verifica il setup iniziale:
```bash
cd /tmp/ex294_lab04
ansible --version | grep "config file"
ansible-inventory --graph
```

---

## Passo 2 — Multi-Vault ID, `rekey` e Separazione `group_vars/prod/{vars,vault}.yml`

1. **Esegui `rekey`** di `legacy_vault.yml` dalla vecchia password `old_pass.txt` alla nuova password con Vault ID `prod` (`prod@prod_pass.txt`):
```bash
cd /tmp/ex294_lab04
ansible-vault rekey \
  --vault-id /tmp/ex294_lab04/old_pass.txt \
  --new-vault-id prod@/tmp/ex294_lab04/prod_pass.txt \
  /tmp/ex294_lab04/legacy_vault.yml

# Verifica che l'header sia diventato 1.2 con label 'prod':
head -n 1 /tmp/ex294_lab04/legacy_vault.yml
# Output atteso: $ANSIBLE_VAULT;1.2;AES256;prod
```

2. **Applica la best practice Red Hat** in `group_vars/prod/`:
```bash
cat << 'EOF' > /tmp/ex294_lab04/group_vars/prod/vars.yml
---
db_name: ex294_prod_db
db_user: svc_app
db_password: "{{ vault_db_password }}"
EOF

cat << 'EOF' > /tmp/ex294_lab04/group_vars/prod/vault.yml
---
vault_db_password: "UltraSecretProdPass!2026"
EOF

ansible-vault encrypt \
  --vault-id prod@/tmp/ex294_lab04/prod_pass.txt \
  /tmp/ex294_lab04/group_vars/prod/vault.yml
```

3. **Cifra una stringa inline** per `dev` con Vault ID `dev`:
```bash
printf 'DevInlineSecret99' | ansible-vault encrypt_string \
  --vault-id dev@/tmp/ex294_lab04/dev_pass.txt \
  --stdin-name 'dev_api_key' > /tmp/ex294_lab04/group_vars/dev.yml
```

---

## Passo 3 — Diagnostica e Correzione di `broken_deploy.yml`

1. Prova prima a lanciare il playbook rotto per osservare gli errori:
```bash
cd /tmp/ex294_lab04
ansible-playbook broken_deploy.yml
```
Osserverai errori sul `when:`, handler non trovato (`The requested handler 'Log config updated' was not found`), sovrascrittura del primo blocco in `output/*.conf` e `changed > 0` ad ogni esecuzione.

2. Crea la versione corretta `/tmp/ex294_lab04/fixed_deploy.yml`:
```yaml
---
- name: Playbook corretto e 100% idempotente
  hosts: all
  gather_facts: true
  tasks:
    - name: Verificare versione OS (senza graffe in when e con cast | int)
      ansible.builtin.debug:
        msg: "OS supportato su {{ inventory_hostname }}"
      when: (ansible_facts['distribution_major_version'] | default('0') | int) >= 1

    - name: Controllare release kernel (idempotente con changed_when false)
      ansible.builtin.command: uname -r
      register: kernel_out
      changed_when: false

    - name: Inserire blocco general con marker univoco
      ansible.builtin.blockinfile:
        path: "/tmp/ex294_lab04/output/{{ inventory_hostname }}.conf"
        create: true
        mode: '0644'
        marker: "# {mark} ANSIBLE MANAGED BLOCK - GENERAL"
        block: |
          [general]
          env={{ env_tier }}
          kernel={{ kernel_out.stdout }}
      notify: Log config updated

    - name: Inserire blocco limits con marker univoco
      ansible.builtin.blockinfile:
        path: "/tmp/ex294_lab04/output/{{ inventory_hostname }}.conf"
        create: true
        mode: '0644'
        marker: "# {mark} ANSIBLE MANAGED BLOCK - LIMITS"
        block: |
          [limits]
          max_conn={{ max_conn }}
      notify: Log config updated

  handlers:
    - name: Log config updated
      ansible.builtin.copy:
        content: "Updated on {{ inventory_hostname }}\n"
        dest: "/tmp/ex294_lab04/output/{{ inventory_hostname }}.reloaded"
        mode: '0644'
```

3. Eseguilo **due volte** e verifica che al secondo run `changed=0` su tutti e 4 gli host:
```bash
ansible-playbook /tmp/ex294_lab04/fixed_deploy.yml --vault-id dev@dev_pass.txt --vault-id prod@prod_pass.txt
ansible-playbook /tmp/ex294_lab04/fixed_deploy.yml --vault-id dev@dev_pass.txt --vault-id prod@prod_pass.txt
```

---

## Passo 4 — Role Custom `audit_report` con Filtri Jinja2 (`selectattr`, `map`, `password_hash`) e `block/rescue/always`

1. Inizializza il ruolo:
```bash
cd /tmp/ex294_lab04
ansible-galaxy role init --init-path=/tmp/ex294_lab04/roles audit_report
```

2. Definisci `/tmp/ex294_lab04/roles/audit_report/defaults/main.yml`:
```yaml
---
report_output_dir: /tmp/ex294_lab04/output
report_min_conn_threshold: 200
```

3. Crea il template `/tmp/ex294_lab04/roles/audit_report/templates/cluster_audit.txt.j2`:
```jinja2
# CLUSTER AUDIT REPORT — Generato da Ansible (EX294 Lab 04)
Host Target: {{ inventory_hostname }} ({{ env_tier | upper }})
Active Developers: {{ team_users | selectattr('role', 'equalto', 'developer') | selectattr('active', 'equalto', true) | map(attribute='name') | join(', ') }}
Active Managers:   {{ team_users | selectattr('role', 'equalto', 'manager') | selectattr('active', 'equalto', true) | map(attribute='name') | join(', ') }}
{% if 'prod' in group_names %}
DB Config: {{ db_name }} (user={{ db_user }}, secret_loaded={{ db_password is defined }})
{% else %}
DB Config: NONE
{% endif %}

Inventory Peers:
{% for h in groups['all'] %}
- {{ h }}: tier={{ hostvars[h]['env_tier'] }}, max_conn={{ hostvars[h]['max_conn'] }}{% if not loop.last %},{% endif %}
{% endfor %}
```

4. Scrivi `/tmp/ex294_lab04/roles/audit_report/tasks/main.yml` (include un esempio di `block/rescue/always` e verifica salt deterministico su `luca-ops` che contiene un trattino `-`!):
```yaml
---
- name: Generare report cluster via Jinja2 template
  ansible.builtin.template:
    src: cluster_audit.txt.j2
    dest: "{{ report_output_dir }}/{{ inventory_hostname }}_audit.txt"
    mode: '0644'

- name: Dimostrare hash SHA-512 deterministico sicuro anche per nomi con trattino
  ansible.builtin.set_fact:
    safe_hashes: >-
      {{ safe_hashes | default({}) | combine({
        item.name: ('DummyPass123' | password_hash('sha512', item.name | hash('sha256') | truncate(16, true, '')))
      }) }}
  loop: "{{ team_users }}"
  loop_control:
    label: "{{ item.name }}"

- name: Validare soglia connessioni con block/rescue/always
  block:
    - name: Verificare che max_conn sia >= soglia minima
      ansible.builtin.assert:
        that:
          - max_conn | int >= report_min_conn_threshold | int
        fail_msg: "max_conn={{ max_conn }} inferiore alla soglia {{ report_min_conn_threshold }}"
  rescue:
    - name: Registrare fallback su host sotto soglia
      ansible.builtin.copy:
        content: "FALLBACK_APPLIED: max_conn={{ max_conn }} < {{ report_min_conn_threshold }}\n"
        dest: "{{ report_output_dir }}/{{ inventory_hostname }}_fallback.flag"
        mode: '0644'
  always:
    - name: Scrivere marker di completamento audit
      ansible.builtin.copy:
        content: "AUDIT_OK\n"
        dest: "{{ report_output_dir }}/{{ inventory_hostname }}_done.flag"
        mode: '0644'
```

5. Crea `/tmp/ex294_lab04/site.yml` ed eseguilo:
```yaml
---
- name: Eseguire audit_report con Multi-Vault ID e dataset utenti
  hosts: all
  gather_facts: true
  vars_files:
    - /tmp/ex294_lab04/users_dataset.yml
    - /tmp/ex294_lab04/legacy_vault.yml
  roles:
    - role: audit_report
```

```bash
cd /tmp/ex294_lab04
ansible-playbook site.yml --vault-id dev@dev_pass.txt --vault-id prod@prod_pass.txt
# Seconda esecuzione per idempotenza:
ansible-playbook site.yml --vault-id dev@dev_pass.txt --vault-id prod@prod_pass.txt
```

---

## Passo 5 — Script di Verifica Automatica e Checklist

Esegui questo script di verifica per controllare automaticamente tutti i criteri d'esame:

```bash
cd /tmp/ex294_lab04
echo "=== 1. Verifica Vault Header 1.2 (prod) ==="
head -n 1 legacy_vault.yml | grep -q '1.2;AES256;prod' && echo "[PASS] Rekey 1.2 prod OK" || echo "[FAIL] Rekey"

echo "=== 2. Verifica entrambi i blocchi in app-prd01.conf ==="
grep -q '\[general\]' output/app-prd01.conf && grep -q '\[limits\]' output/app-prd01.conf && echo "[PASS] Entrambi i blocchi presenti" || echo "[FAIL] Blocchi mancanti"

echo "=== 3. Verifica handler eseguito ==="
test -f output/app-prd01.reloaded && echo "[PASS] Handler eseguito" || echo "[FAIL] Handler"

echo "=== 4. Verifica Jinja2 selectattr/map nel report ==="
grep -q 'Active Developers: elena' output/app-prd01_audit.txt && \
grep -q 'Active Managers:   giulia, luca-ops' output/app-prd01_audit.txt && \
grep -q 'secret_loaded=True' output/app-prd01_audit.txt && \
echo "[PASS] Report Jinja2 + Vault prod OK" || echo "[FAIL] Report Jinja2"

echo "=== 5. Verifica block/rescue/always ==="
test -f output/app-dev01_fallback.flag && test ! -f output/app-prd01_fallback.flag && \
test -f output/app-prd01_done.flag && echo "[PASS] block/rescue/always OK" || echo "[FAIL] block/rescue/always"
```

### Checklist Finale Lab 04
- [ ] `ansible --version` punta a `/tmp/ex294_lab04/ansible.cfg`.
- [ ] `legacy_vault.yml` usa header `$ANSIBLE_VAULT;1.2;AES256;prod` e si decifra con `--vault-id prod@prod_pass.txt`.
- [ ] Tutti i file `*_pass.txt` hanno permessi `0600` (non eseguibili).
- [ ] `fixed_deploy.yml` completa con `failed=0` e `changed=0` al secondo run.
- [ ] `site.yml` genera i report di audit per tutti i 4 host senza errori su `luca-ops` (salt SHA-512 sicuro) e con `changed=0` al secondo run.
- [ ] Su `app-dev01` e `app-tst01` esiste `*_fallback.flag`, mentre su `app-prd01` e `app-prd02` non esiste, e su tutti esiste `*_done.flag`.

### Pulizia
```bash
rm -rf /tmp/ex294_lab04
```
