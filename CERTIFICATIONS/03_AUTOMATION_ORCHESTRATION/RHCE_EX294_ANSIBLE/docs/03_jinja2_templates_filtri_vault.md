# Capitolo 03 — Jinja2 Templates, Filtri Essenziali, Lookup Plugins e Ansible Vault

Questo capitolo copre la generazione dinamica di file di configurazione con il motore **Jinja2**, i filtri più importanti per EX294, i lookup plugins, il confronto tra `template`, `copy`, `lineinfile` e `blockinfile`, e la gestione completa dei segreti con **Ansible Vault**.

---

## 1. Il Motore Jinja2 in Ansible

Jinja2 è il motore di templating di Python integrato in Ansible. Viene usato in due contesti:
1. **Dentro i playbook**: espressioni `{{ ... }}` nei parametri dei moduli, nei `when:`, nei `changed_when:`.
2. **Nei file template (`.j2`)**: elaborati **sul Control Node** dal modulo `ansible.builtin.template` e poi trasferiti già renderizzati sul Managed Node (idempotente: se il file risultante ha lo stesso checksum SHA1 del file di destinazione, il task riporta `ok` e non attiva gli handler).

### 1.1 I tre delimitatori fondamentali di Jinja2

| Delimitatore | Scopo | Esempio |
| :--- | :--- | :--- |
| `{{ ... }}` | **Espressione** (stampa il valore di una variabile o filtro) | `{{ ansible_facts['fqdn'] }}` |
| `{% ... %}` | **Statement** (cicli `for`, condizionali `if`, assegnazioni `set`) | `{% for host in groups['all'] %}` |
| `{# ... #}` | **Commento** (rimosso completamente dal file finale) | `{# File gestito da Ansible #}` |

### 1.2 Cicli `for`, variabili speciali `loop.*` e Whitespace Control (`-%}`)

Dentro un blocco `{% for ... %}` Jinja2 espone l'oggetto `loop`:
- `loop.index`: contatore 1-based (`1, 2, 3...`).
- `loop.index0`: contatore 0-based (`0, 1, 2...`).
- `loop.first` / `loop.last`: booleano `true` alla prima/ultima iterazione (utilissimo per evitare virgole finali!).
- `loop.length`: numero totale di elementi.

**Whitespace control**: aggiungere un trattino `-` dentro un delimitatore (`{%-` o `-%}`) elimina gli spazi e le righe vuote adiacenti generate dal tag di controllo.

#### Esempio classico EX294: generazione dinamica di `/etc/hosts` (`hosts.j2`)
```jinja2
{# /etc/hosts generato dinamicamente da Ansible #}
127.0.0.1   localhost localhost.localdomain localhost4 localhost4.localdomain4
::1         localhost localhost.localdomain localhost6 localhost6.localdomain6

{% for host in groups['all'] %}
{{ hostvars[host]['ansible_facts']['default_ipv4']['address'] }} {{ hostvars[host]['ansible_facts']['fqdn'] }} {{ hostvars[host]['ansible_facts']['hostname'] }}
{% endfor %}
```

#### Esempio classico EX294: report hardware `hwreport.j2` con `if/elif/else` e fallback `'NONE'`
```jinja2
HOSTNAME={{ ansible_facts['hostname'] | default('NONE') }}
MEMORY={{ ansible_facts['memtotal_mb'] | default('NONE') }}
BIOS={{ ansible_facts['bios_version'] | default('NONE') }}
{% if 'vda' in ansible_facts['devices'] %}
VDA_DISK_SIZE={{ ansible_facts['devices']['vda']['size'] }}
{% else %}
VDA_DISK_SIZE=NONE
{% endif %}
{% if 'vdb' in ansible_facts['devices'] %}
VDB_DISK_SIZE={{ ansible_facts['devices']['vdb']['size'] }}
{% else %}
VDB_DISK_SIZE=NONE
{% endif %}
```

#### Esempio con `if / elif / else` e `loop.last`: configurazione HAProxy backend (`haproxy.cfg.j2`)
```jinja2
frontend app_front
    bind *:80
    default_backend app_back

backend app_back
    balance roundrobin
{% for host in groups['webservers'] %}
    server {{ hostvars[host]['ansible_facts']['hostname'] }} {{ hostvars[host]['ansible_facts']['default_ipv4']['address'] }}:80 check
{% endfor %}
```

### 1.3 Uso del modulo `ansible.builtin.template`
```yaml
- name: Generare /etc/hosts dal template Jinja2
  ansible.builtin.template:
    src: templates/hosts.j2
    dest: /etc/hosts
    owner: root
    group: root
    mode: '0644'
    backup: true          # Crea copia di backup con timestamp se il file cambia
    # validate: '/usr/sbin/httpd -t -f %s'  # Opzionale per file di configurazione
```

---

## 2. Filtri Jinja2 Essenziali per EX294

I filtri trasformano i dati usando l'operatore pipe `|`. Possono essere concatenati (es. `my_var | trim | lower`).

| Filtro | Funzione | Esempio pratico |
| :--- | :--- | :--- |
| `default('val')` | Valore di fallback se variabile non definita (`default('val', true)` copre anche stringa vuota/`false`) | `{{ disk_size \| default('NONE') }}` |
| `mandatory` | Fa fallire immediatamente il task se la variabile è undefined | `{{ db_password \| mandatory }}` |
| `bool` | Converte stringhe (`"yes"`, `"true"`, `"1"`) in booleano Python | `when: enable_ssl \| bool` |
| `int` / `float` / `string` | Casting esplicito di tipo (fondamentale nei confronti numerici!) | `{{ ansible_facts['distribution_major_version'] \| int }}` |
| `password_hash('sha512')` | Calcola l'hash `/etc/shadow` per il modulo `user` (usa un salt deterministico per idempotenza!) | `{{ pw_developer \| password_hash('sha512', 'mysecretsalt') }}` |
| `regex_replace(pat, repl)` | Sostituzione tramite espressione regolare | `{{ 'node1.example.com' \| regex_replace('\..*$', '') }}` |
| `combine` | Unisce due dizionari (`recursive=True` per merge profondo) | `{{ dict_a \| combine(dict_b, recursive=True) }}` |
| `to_nice_yaml` / `to_nice_json` | Formatta strutture dati in YAML o JSON leggibile | `{{ my_config \| to_nice_yaml(indent=2) }}` |
| `dict2items` / `items2dict` | Converte dizionario in lista `{key, value}` (per `loop`) e viceversa | `loop: "{{ my_dict \| dict2items }}"` |
| `selectattr` / `map` | Filtra e proietta liste di dizionari | `{{ users \| selectattr('job', 'equalto', 'developer') \| map(attribute='name') \| list }}` |
| `ansible.utils.ipaddr` | Manipolazione indirizzi IP/CIDR (richiede collezione `ansible.utils` + `python3-netaddr`) | `{{ '192.168.1.10/24' \| ansible.utils.ipaddr('network/prefix') }}` |

> **Nota critica su `password_hash('sha512')` e idempotenza**:
> Senza secondo argomento (salt), `password_hash('sha512')` genera un **salt casuale ad ogni esecuzione**! Di conseguenza il modulo `user` vede un hash diverso e riporta sempre `changed` ad ogni run (e riscrive `/etc/shadow`).
> Passando un salt deterministico per utente, es.:
> ```yaml
> password: "{{ pw_developer | password_hash('sha512', item.name | hash('sha256') | truncate(16, true, '')) }}"
> ```
> oppure un salt fisso alfanumerico (`'ex294salt123456'`), il task diventa **100% idempotente** (`ok` al secondo run)!

---

## 3. Lookup Plugins

I **Lookup Plugins** leggono dati da fonti esterne **sul Control Node** (non sul Managed Node!) durante l'esecuzione del playbook. Sintassi: `lookup('<plugin>', '<argomento>')` (restituisce stringa) oppure `query('<plugin>', ...)` (restituisce sempre lista).

| Lookup Plugin | Funzione | Esempio |
| :--- | :--- | :--- |
| `file` | Legge il contenuto di un file locale sul Control Node | `{{ lookup('file', '/home/devops/.ssh/id_ed25519.pub') }}` |
| `env` | Legge una variabile d'ambiente sul Control Node | `{{ lookup('env', 'HOME') }}` |
| `password` | Genera (o rilegge se esiste) una password casuale salvandola in un file locale | `{{ lookup('password', 'credentials/db_pass length=16 chars=ascii_letters,digits') }}` |
| `pipe` | Esegue un comando shell sul Control Node e ne cattura stdout | `{{ lookup('pipe', 'date +%Y-%m-%d') }}` |
| `lines` | Legge l'output di un comando riga per riga | `{{ query('lines', 'cat hosts_list.txt') }}` |

---

## 4. `copy` vs `template` vs `lineinfile` vs `blockinfile`

Scegliere il modulo giusto per modificare file sui managed nodes è essenziale per la stabilità e l'idempotenza:

| Modulo | Quando usarlo | Pro / Contro |
| :--- | :--- | :--- |
| **`ansible.builtin.copy`** | File statici o contenuto testuale semplice (`content:`) senza logica complessa | Semplicissimo; sovrascrive l'intero file |
| **`ansible.builtin.template`** | File di configurazione gestiti interamente da Ansible con variabili, cicli o `if` | Pulito, leggibile, 100% dichiarativo; sovrascrive l'intero file |
| **`ansible.builtin.lineinfile`** | Modificare o assicurare la presenza/assenza di **una singola riga** in un file esistente (es. `/etc/ssh/sshd_config`, `/etc/selinux/config`) | Preserva il resto del file; attenzione alle regex per garantire idempotenza! |
| **`ansible.builtin.blockinfile`** | Inserire/aggiornare/rimuovere un **blocco multi-riga** delimitato da marker (`# BEGIN/END ANSIBLE MANAGED BLOCK`) | Ideale per aggiungere sezioni a `/etc/hosts` o file di configurazione condivisi |

### Esempio corretto di `lineinfile` idempotente
```yaml
- name: Disabilitare login SSH root in /etc/ssh/sshd_config
  ansible.builtin.lineinfile:
    path: /etc/ssh/sshd_config
    regexp: '^#?PermitRootLogin\s+'
    line: 'PermitRootLogin no'
    state: present
    validate: '/usr/sbin/sshd -t -f %s'
  notify: Restart sshd
```

### Esempio di `blockinfile`
```yaml
- name: Aggiungere blocco di configurazione personalizzato
  ansible.builtin.blockinfile:
    path: /etc/motd
    marker: "# {mark} ANSIBLE EX294 BANNER"
    block: |
      Sistema gestito da Ansible Automation Platform.
      Ogni modifica manuale verrà sovrascritta.
```

---

## 5. Ansible Vault: Gestione Completa dei Segreti

**Ansible Vault** cifra file YAML/testo (o singole stringhe) con cifratura simmetrica **AES-256** così da poter versionare in sicurezza password, chiavi API e file `locker.yml` senza esporli in chiaro.

### 5.1 Tutti i comandi `ansible-vault`

```bash
# 1. Creare un nuovo file cifrato (apre $EDITOR, es. vim)
ansible-vault create locker.yml
ansible-vault create --vault-password-file=secret.txt locker.yml

# 2. Visualizzare il contenuto in chiaro su stdout senza modificare il file
ansible-vault view locker.yml
ansible-vault view --vault-password-file=secret.txt locker.yml

# 3. Modificare un file già cifrato (decifra in /tmp, apre editor, ricifra al salvataggio)
ansible-vault edit locker.yml

# 4. Cifrare un file esistente attualmente in chiaro
ansible-vault encrypt locker.yml

# 5. Decifrare permanentemente un file cifrato (torna in chiaro su disco)
ansible-vault decrypt locker.yml

# 6. Cambiare la password di cifratura di un file Vault (molto frequente in EX294!)
ansible-vault rekey locker.yml
ansible-vault rekey --vault-password-file=old_pass.txt --new-vault-password-file=new_pass.txt locker.yml

# 7. Cifrare una singola variabile inline (inseribile dentro un file YAML in chiaro!)
ansible-vault encrypt_string 'SuperSecret123!' --name 'db_password'
ansible-vault encrypt_string --vault-password-file=secret.txt 'SuperSecret123!' --name 'db_password'
```

### 5.2 Passare la password del Vault all'esecuzione dei Playbook
Hai tre modi per fornire la password del Vault a `ansible-playbook` o `ansible-navigator`:

1. **Prompt interattivo**:
   ```bash
   ansible-playbook users.yml --ask-vault-pass
   # (forma breve: -J)
   ```
2. **File di password da riga di comando** (standard negli esami automatizzati):
   ```bash
   echo "whenyouwishuponastar" > secret.txt
   chmod 0600 secret.txt
   ansible-playbook users.yml --vault-password-file=secret.txt
   ```
3. **Configurazione automatica in `ansible.cfg`** (comodissima se in esame tutti i playbook usano lo stesso file di password):
   ```ini
   [defaults]
   vault_password_file = ./secret.txt
   ```
   *(Attenzione: se il file `secret.txt` ha il bit di esecuzione `+x`, Ansible prova ad eseguirlo come script! Assicurati sempre che abbia permessi `0600` e NON `+x`!)*

### 5.3 Vault ID multipli (`--vault-id`)
Se un progetto utilizza più password diverse (es. `dev` e `prod`):
```bash
ansible-vault create --vault-id dev@dev_pass.txt dev_secrets.yml
ansible-vault create --vault-id prod@prod_pass.txt prod_secrets.yml
ansible-playbook site.yml --vault-id dev@dev_pass.txt --vault-id prod@prod_pass.txt
```

### 5.4 Best Practice: Separazione `vars.yml` e `vault.yml` in `group_vars/`
Cifrare un intero `group_vars/prod.yml` impedisce di leggere le variabili non sensibili con `git diff` o `grep`. La best practice Red Hat consiste nel trasformare `group_vars/prod` in una **directory** contenente due file:

```text
group_vars/
└── prod/
    ├── vars.yml    # In chiaro: riferisce i segreti con prefisso vault_*
    └── vault.yml   # Cifrato con ansible-vault: definisce i valori reali
```

Contenuto di `group_vars/prod/vars.yml` (in chiaro):
```yaml
---
db_name: inventory_prod
db_user: app_svc
db_password: "{{ vault_db_password }}"
```

Contenuto di `group_vars/prod/vault.yml` (cifrato con `ansible-vault encrypt`):
```yaml
---
vault_db_password: "S3cur3ProdPassword!"
```

---

## 6. Trappole d'Esame EX294 (Capitolo 03)

1. **Permessi `+x` sul file `vault_password_file`**: se `secret.txt` è eseguibile (`0755`), Ansible lo tratta come uno script esterno invece di leggerlo come file di testo e fallisce con `Exec format error` o `Permission denied`. Usa sempre `chmod 0600 secret.txt`.
2. **Spazi o newline extra nella password del Vault**: se usi `echo "pass" > secret.txt`, va bene (Ansible rimuove il newline finale), ma attenzione agli spazi accidentali prima/dopo la password! Verifica con `cat -A secret.txt`.
3. **Dimenticare `rekey` su un file scaricato**: un task classico EX294 fornisce un file `salaries.yml` cifrato con una password vecchia e chiede di cambiarla con `ansible-vault rekey` senza alterarne il contenuto. Non fare `decrypt` + `encrypt` se `rekey` lo fa atomicamente in un solo comando.
4. **Dimenticare `no_log: true` sui task con password**: buona igiene di sicurezza; inoltre in `loop`, usa `loop_control: { label: "{{ item.name }}" }`.
5. **Regex debole in `lineinfile`**: se scrivi `regexp: 'PermitRootLogin'` senza `^#?`, potresti matchare una riga di commento a metà file invece della direttiva vera, o inserire righe duplicate al secondo run.
6. **Usare `lookup('file', ...)` pensando che legga sul Managed Node**: tutti i lookup plugin girano **sempre sul Control Node**! Per leggere un file dal Managed Node si usa il modulo `ansible.builtin.slurp` o `ansible.builtin.fetch`.
