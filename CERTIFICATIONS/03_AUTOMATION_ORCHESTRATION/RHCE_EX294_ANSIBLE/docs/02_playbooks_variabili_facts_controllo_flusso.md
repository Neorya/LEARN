# Capitolo 02 — Playbook, Variabili, Facts, Magic Variables e Controllo di Flusso

Questo capitolo approfondisce la scrittura di **playbook multi-play** robusti e idempotenti: precedenza delle variabili, **Ansible Facts** e custom facts, **Magic Variables**, cicli (`loop`, `subelements`, `dict2items`), condizionali (`when`), `register`, `changed_when`/`failed_when`, **Handlers** e gestione degli errori con **`block`/`rescue`/`always`**.

---

## 1. Anatomia di un Playbook YAML Multi-Play

Un playbook è un file YAML contenente una **lista di Play**. Ogni Play mappa un insieme di host (`hosts:`) a una sequenza ordinata di `tasks` (e/o `roles`, `pre_tasks`, `post_tasks`, `handlers`).

### Regole sintattiche YAML fondamentali
- Inizia sempre con `---` (document start marker).
- **Usa solo spazi, mai TAB** (convenzione standard: **2 spazi** per livello di indentazione).
- Le liste usano `- ` (trattino seguito da spazio); i dizionari usano `chiave: valore` (due punti seguiti da spazio).
- Se un valore inizia con `{{` (espressione Jinja2) o contiene `: `, racchiudilo sempre tra **doppi apici** `"{{ my_var }}"`.
- Booleani consigliati: `true` / `false` (evita `yes`/`no` non quotati se usi `ansible-lint`).

### Esempio di Playbook Multi-Play

```yaml
---
- name: Play 1 — Configurazione server web
  hosts: webservers
  become: true
  vars:
    web_pkg: httpd
    web_service: httpd
  tasks:
    - name: Installare Apache HTTPD
      ansible.builtin.dnf:
        name: "{{ web_pkg }}"
        state: present

    - name: Avviare e abilitare HTTPD
      ansible.builtin.service:
        name: "{{ web_service }}"
        state: started
        enabled: true

- name: Play 2 — Verifica HTTP dal Control Node
  hosts: localhost
  become: false
  gather_facts: false
  tasks:
    - name: Verificare risposta HTTP su tutti i webservers
      ansible.builtin.uri:
        url: "http://{{ item }}"
        status_code: 200
      loop: "{{ groups['webservers'] }}"
```

### Validazione e Dry-Run prima dell'esecuzione
```bash
# Controllo sintassi YAML e moduli
ansible-playbook site.yml --syntax-check

# Simulazione senza modifiche (Check Mode) + visualizzazione diff file
ansible-playbook site.yml --check --diff

# Esecuzione mirata su un subset di host o tag
ansible-playbook site.yml --limit node1.example.com
ansible-playbook site.yml --tags "firewall,selinux"
ansible-playbook site.yml --start-at-task="Avviare e abilitare HTTPD"
```

---

## 2. Precedenza delle Variabili in Ansible

Comprendere chi vince quando una stessa variabile è definita in più posti evita errori sottili in esame (soprattutto con i ruoli e i file `group_vars`/`host_vars`).

Dalla **priorità più BASSA (1)** alla **priorità più ALTA (15)** tra i livelli rilevanti per EX294:

| Livello | Sorgente della Variabile | Note / Uso tipico |
| :-: | :--- | :--- |
| **1 (Minima)** | `role defaults` (`roles/<ruolo>/defaults/main.yml`) | Valori di default pensati per essere sovrascritti facilmente |
| **2** | Inventory file/script `group_vars` (`[gruppo:vars]`) | Variabili inline nell'inventory |
| **3** | Inventory `group_vars/all` | Variabili globali di inventory |
| **4** | Playbook `group_vars/all` | Variabili globali adiacenti al playbook |
| **5** | Inventory `group_vars/<gruppo>` | Specifiche del gruppo (i gruppi figli battono i gruppi padri!) |
| **6** | Playbook `group_vars/<gruppo>` | Specifiche del gruppo adiacenti al playbook |
| **7** | Inventory `host_vars/<host>` | Specifiche del singolo host |
| **8** | Playbook `host_vars/<host>` | Specifiche del singolo host adiacenti al playbook |
| **9** | Host facts / cached `set_facts` | `ansible_facts` raccolti da `setup` |
| **10** | Play `vars:` | Sezione `vars:` dentro il play |
| **11** | Play `vars_files:` | File esterni inclusi nel play (es. `locker.yml`, `users.yml`) |
| **12** | Role `vars` (`roles/<ruolo>/vars/main.yml`) | **ATTENZIONE**: batte `group_vars`, `host_vars` e play `vars`! |
| **13** | Task `vars:` / `block vars` | Variabili definite direttamente sul singolo task o blocco |
| **14** | `set_fact` / `registered vars` | Variabili calcolate dinamicamente a runtime |
| **15 (Massima)** | **Extra vars (`-e "chiave=valore"` o `-e @file.yml`)** | **VINCE SEMPRE SU TUTTO!** |

> **Regola mnemonica**: `defaults/main.yml` è il più debole di tutti; `vars/main.yml` di un ruolo è fortissimo (più forte di `host_vars`!); `-e` da riga di comando batte letteralmente qualsiasi cosa.

---

## 3. Ansible Facts e Custom Facts

All'inizio di ogni play (a meno di impostare `gather_facts: false`), Ansible esegue implicitamente il modulo `ansible.builtin.setup` su ciascun host e popola il dizionario **`ansible_facts`**.

### 3.1 Ispezionare i Facts di un host
```bash
# Tutti i facts di node1
ansible node1.example.com -m ansible.builtin.setup

# Filtrare solo memoria, dischi o interfacce di rete
ansible node1.example.com -m ansible.builtin.setup -a 'filter=ansible_memtotal_mb'
ansible node1.example.com -m ansible.builtin.setup -a 'filter=ansible_devices'
ansible node1.example.com -m ansible.builtin.setup -a 'filter=ansible_default_ipv4'
```

### 3.2 Facts più usati in EX294 (notazione moderna `ansible_facts[...]`)
In `ansible-core` moderno è buona pratica accedere tramite il dizionario `ansible_facts` (es. `ansible_facts['hostname']`) invece della vecchia forma `ansible_hostname`:

| Informazione | Espressione Jinja2 moderna | Esempio valore |
| :--- | :--- | :--- |
| Hostname breve | `ansible_facts['hostname']` | `node1` |
| FQDN | `ansible_facts['fqdn']` | `node1.example.com` |
| IPv4 principale | `ansible_facts['default_ipv4']['address']` | `192.168.56.11` |
| Interfaccia principale | `ansible_facts['default_ipv4']['interface']` | `eth0` |
| RAM totale (MB) | `ansible_facts['memtotal_mb']` | `1984` |
| Distribuzione OS | `ansible_facts['distribution']` | `RedHat` |
| Major version OS | `ansible_facts['distribution_major_version']` | `"9"` (stringa!) |
| Bios Version | `ansible_facts['bios_version']` | `1.16.0-3.el9` |
| Dischi fisici | `ansible_facts['devices']` | `{'vda': {'size': '20.00 GB', ...}, 'vdb': ...}` |
| Dimensione disco `vdb` | `ansible_facts['devices']['vdb']['size']` | `"5.00 GB"` |
| LVM (VG / LV) | `ansible_facts['lvm']['vgs']` / `ansible_facts['lvm']['lvs']` | Dizionario dei VG e LV esistenti |
| Mount attivi | `ansible_facts['mounts']` | Lista di dizionari (`mount`, `device`, `fstype`, `size_total`) |

### 3.3 Custom Facts (`/etc/ansible/facts.d/*.fact`)
Puoi definire fatti personalizzati persistenti sui managed nodes creando file con estensione **`.fact`** dentro `/etc/ansible/facts.d/` (in formato **INI** o **JSON**, oppure uno script eseguibile che stampa JSON su stdout).

Esempio di file `/etc/ansible/facts.d/custom.fact` (formato INI):
```ini
[general]
package = httpd
service = httpd
state = started
```

Quando `gather_facts` gira, Ansible lo carica automaticamente sotto `ansible_facts['ansible_local']`:
```yaml
- name: Usare un custom fact
  ansible.builtin.dnf:
    name: "{{ ansible_facts['ansible_local']['custom']['general']['package'] }}"
    state: present
```
Nota la struttura gerarchica: `ansible_facts['ansible_local'][<nome_file_senza_.fact>][<sezione_ini>][<chiave>]`.

---

## 4. Magic Variables

Le **Magic Variables** sono variabili speciali fornite automaticamente da Ansible per ispezionare l'inventory e altri host durante un play:

| Variabile | Significato | Esempio d'uso |
| :--- | :--- | :--- |
| `inventory_hostname` | Nome dell'host così come scritto nell'inventory | `node1.example.com` |
| `inventory_hostname_short` | Parte prima del primo punto di `inventory_hostname` | `node1` |
| `group_names` | Lista di tutti i gruppi a cui appartiene l'host corrente | `when: "'dev' in group_names"` |
| `groups` | Dizionario `{nome_gruppo: [lista_host]}` dell'intero inventory | `groups['all']`, `groups['webservers']` |
| `hostvars` | Dizionario che contiene **tutte le variabili e i facts di TUTTI gli host** | `hostvars['node1']['ansible_facts']['default_ipv4']['address']` |
| `ansible_play_hosts` | Lista degli host attivi (non falliti/esclusi) nel play corrente | Utile per iterare solo sugli host raggiungibili |

> **Attenzione con `hostvars` e i facts di altri host**: puoi leggere `hostvars[altro_host]['ansible_facts']` **solo se Ansible ha già raccolto i facts su `altro_host`** in questo play o in un play precedente dello stesso playbook! Ecco perché in esame, prima di generare `/etc/hosts` su `dev` usando gli IP di `all`, si aggiunge spesso un play preliminare vuoto su `hosts: all` (con `gather_facts: true`).

---

## 5. Cicli (`loop`, `subelements`, `dict2items`)

In Ansible moderno `loop` sostituisce le vecchie direttive `with_items` / `with_dict` / `with_subelements`.

### 5.1 Lista semplice
```yaml
- name: Installare pacchetti di base
  ansible.builtin.dnf:
    name: "{{ item }}"
    state: present
  loop:
    - httpd
    - mod_ssl
    - firewalld
```
*(Nota prestazionale: per `dnf`, passare direttamente la lista `name: [httpd, mod_ssl, firewalld]` senza `loop` è molto più veloce perché esegue una sola transazione DNF).*

### 5.2 Lista di dizionari (pattern classico per utenti o volumi)
```yaml
- name: Creare utenti da lista di dizionari
  ansible.builtin.user:
    name: "{{ item.name }}"
    groups: "{{ item.groups }}"
    state: present
  loop:
    - { name: alice, groups: wheel }
    - { name: bob, groups: devops }
  loop_control:
    label: "{{ item.name }}"   # Evita di stampare dati sensibili (es. password) nei log!
```

### 5.3 Iterare su un dizionario (`dict2items`)
`loop` accetta **solo liste**. Per iterare su un dizionario, convertilo con il filtro `dict2items` (ogni elemento avrà `.key` e `.value`):

```yaml
vars:
  web_vhosts:
    site1: 8081
    site2: 8082
tasks:
  - name: Stampare porte dei virtual host
    ansible.builtin.debug:
      msg: "VHost {{ item.key }} ascolta sulla porta {{ item.value }}"
    loop: "{{ web_vhosts | dict2items }}"
```

### 5.4 Liste annidate (`subelements`)
Utile quando ogni elemento di una lista (es. un utente) contiene a sua volta una lista interna (es. chiavi SSH o database):

```yaml
vars:
  users:
    - name: alice
      databases: [appdb, metricsdb]
    - name: bob
      databases: [testdb]
tasks:
  - name: Mostrare coppia (utente, database)
    ansible.builtin.debug:
      msg: "Utente {{ item.0.name }} accede al DB {{ item.1 }}"
    loop: "{{ users | subelements('databases') }}"
```

---

## 6. Condizionali (`when`), `register`, `changed_when` e `failed_when`

### 6.1 Condizionali `when`
L'espressione `when:` viene valutata direttamente come Jinja2: **NON mettere `{{ }}` dentro `when:`**!

```yaml
tasks:
  # Condizione su gruppo di appartenenza
  - name: Configurare /etc/issue per dev
    ansible.builtin.copy:
      content: "Development\n"
      dest: /etc/issue
    when: "'dev' in group_names"

  # Condizioni multiple in AND (lista)
  - name: Installare solo su RHEL 9 con almeno 1GB di RAM
    ansible.builtin.dnf:
      name: httpd
      state: present
    when:
      - ansible_facts['distribution'] == "RedHat"
      - ansible_facts['distribution_major_version'] | int >= 9
      - ansible_facts['memtotal_mb'] >= 1024

  # Condizione OR + test di esistenza (defined) + controllo disco
  - name: Creare partizione se vdb esiste
    ansible.builtin.debug:
      msg: "Il disco vdb è presente!"
    when: "'vdb' in ansible_facts['devices']"

  # Controllo variabile definita e non vuota
  - name: Eseguire solo se custom_port è definito
    ansible.builtin.debug:
      msg: "Porta: {{ custom_port }}"
    when: custom_port is defined and custom_port | length > 0

  # Regex match con test 'search'
  - name: Match regex su hostname
    ansible.builtin.debug:
      msg: "Host di produzione numerato"
    when: inventory_hostname is search('^node[3-4]\.')
```

### 6.2 `register`, `changed_when` e `failed_when`
Il modulo `command` e `shell` riportano **sempre** `changed=true` anche per comandi di sola lettura. Per preservare l'idempotenza e controllare il fallimento:

```yaml
tasks:
  - name: Controllare lo stato della configurazione di myapp
    ansible.builtin.command: /usr/local/bin/check_myapp
    register: app_status
    changed_when: false                        # Non segnare mai come changed (sola lettura)
    failed_when: app_status.rc not in [0, 2]   # Fallisce solo se exit code != 0 e != 2

  - name: Reinizializzare solo se check ha restituito codice 2
    ansible.builtin.command: /usr/local/bin/init_myapp
    when: app_status.rc == 2
    register: init_result
    changed_when: "'INITIALIZED' in init_result.stdout"
    failed_when: "'FATAL' in init_result.stderr"
```

---

## 7. Handlers (`notify`, `flush_handlers`, `force_handlers`)

Gli **Handlers** sono task speciali definiti nella sezione `handlers:` di un play (o in `roles/<ruolo>/handlers/main.yml`) che vengono eseguiti **solo se notificati** da almeno un task che ha avuto stato **`changed`**.

Regole interne fondamentali:
1. Vengono eseguiti **una sola volta alla fine del play**, nell'ordine in cui sono definiti nella sezione `handlers:` (non nell'ordine in cui sono notificati!).
2. Se un task fallisce a metà play, **gli handler notificati prima del fallimento NON vengono eseguiti**, a meno di impostare `force_handlers: true` a livello di play (o `--force-handlers` da CLI).
3. Se hai bisogno che un handler (es. restart di un servizio) giri **immediatamente** prima dei task successivi, usa `ansible.builtin.meta: flush_handlers`.
4. Più handler possono rispondere a uno stesso evento usando `listen:`.

```yaml
---
- name: Configurazione HTTPD con Handlers
  hosts: webservers
  become: true
  force_handlers: true
  tasks:
    - name: Distribuire configurazione httpd.conf
      ansible.builtin.template:
        src: httpd.conf.j2
        dest: /etc/httpd/conf/httpd.conf
      notify:
        - Restart web stack

    - name: Applicare subito il restart prima del test HTTP
      ansible.builtin.meta: flush_handlers

    - name: Verificare che HTTPD risponda
      ansible.builtin.uri:
        url: http://localhost:80

  handlers:
    - name: Riavviare servizio httpd
      ansible.builtin.service:
        name: httpd
        state: restarted
      listen: "Restart web stack"

    - name: Registrare evento in syslog
      ansible.builtin.command: logger "HTTPD riavviato da Ansible"
      listen: "Restart web stack"
```

---

## 8. Gestione degli Errori: `block`, `rescue`, `always` e `ignore_errors`

In EX294 è quasi certo incontrare un task di storage/LVM (o configurazione condizionale) che richiede di **gestire un errore con un fallback pulito** (es. *"se il LV da 1500 MiB non entra, stampa un messaggio e crealo da 800 MiB"*). Lo strumento perfetto è **`block` / `rescue` / `always`**:

- **`block`**: gruppo di task eseguiti normalmente (può avere `when:`, `become:`, `vars:` applicati a tutti i task del blocco).
- **`rescue`**: eseguito **solo se almeno un task nel `block` fallisce**. Se `rescue` completa senza errori, l'host **non viene considerato fallito** e il playbook prosegue!
- **`always`**: eseguito **sempre**, sia che `block` abbia successo sia che fallisca (analogo al `finally` in Python/Java).

```yaml
- name: Creare Logical Volume con fallback di dimensione
  block:
    - name: Tentare creazione LV da 1500M
      community.general.lvol:
        vg: research
        lv: data
        size: 1500m
  rescue:
    - name: Segnalare spazio insufficiente
      ansible.builtin.debug:
        msg: "Could not create logical volume of that size"

    - name: Creare LV con dimensione di fallback 800M
      community.general.lvol:
        vg: research
        lv: data
        size: 800m
  always:
    - name: Formattare il LV in ext4 in ogni caso
      community.general.filesystem:
        fstype: ext4
        dev: /dev/research/data
  when: "'research' in ansible_facts['lvm']['vgs']"
```

### `ignore_errors` vs `block/rescue`
- `ignore_errors: true` su un singolo task permette al play di continuare ignorando il rosso, ma **non ti permette di eseguire un'azione correttiva strutturata** pulita quanto `block/rescue`.
- `any_errors_fatal: true` (a livello di play): se anche un solo host fallisce un task, l'intero play si ferma immediatamente su tutti gli host.

---

## 9. Trappole d'Esame EX294 (Capitolo 02)

1. **Confrontare stringhe con interi in `when:`**: `ansible_facts['distribution_major_version']` è una **stringa** (`"9"`), non un numero! Scrivere `ansible_facts['distribution_major_version'] >= 9` genera un errore `TypeError` in Python 3. Usa sempre `| int` (`ansible_facts['distribution_major_version'] | int >= 9`) oppure confronta con `"9"`.
2. **Mettere `{{ }}` dentro `when:`**: è deprecato e causa warning o valutazioni errate. Scrivi `when: my_var == 'prod'`, mai `when: "{{ my_var }} == 'prod'"`.
3. **Dimenticare `gather_facts: true` sugli host di cui leggi `hostvars`**: se un play gira solo su `hosts: dev` e il suo template legge `hostvars[h]['ansible_facts']['fqdn']` per tutti gli host in `groups['all']`, il playbook fallisce con `UndefinedError` se i facts di `test`/`prod` non sono mai stati raccolti! Soluzione: metti un primo play su `hosts: all` (anche con `tasks: []` o un semplice `setup`) prima del play su `dev`.
4. **Dimenticare `loop_control: label:` con password**: se iteri su dizionari contenenti password, usa `no_log: true` o `loop_control: label: "{{ item.name }}"`.
5. **Handler non eseguiti per nome errato**: il valore di `notify:` deve coincidere **carattere per carattere** con il `name:` (o `listen:`) dell'handler.
6. **Precedenza di `roles/<ruolo>/vars/main.yml`**: se metti una variabile in `vars/main.yml` di un ruolo, non potrai sovrascriverla da `group_vars` o `host_vars`! Usa `defaults/main.yml` per tutte le variabili configurabili dall'esterno.
