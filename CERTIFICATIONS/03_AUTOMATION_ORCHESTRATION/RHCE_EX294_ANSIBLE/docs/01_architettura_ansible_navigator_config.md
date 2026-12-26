# Capitolo 01 — Architettura Ansible, `ansible-navigator`, Configurazione e Inventory

Questo capitolo copre le fondamenta architetturali di **Ansible Automation Platform 2 (AAP 2)** su **RHEL 9**, il funzionamento interno di `ansible-navigator` e degli **Execution Environments (EE)**, la precedenza di `ansible.cfg`, la costruzione di inventory statici (INI e YAML), `host_vars`/`group_vars`, i comandi ad-hoc e il bootstrap SSH/`sudoers` sui managed nodes.

---

## 1. Architettura Agentless e Funzionamento Interno

Ansible è un motore di automazione **agentless** e **push-based** scritto in Python. Non richiede alcun demone o agente installato permanentemente sui nodi gestiti (*managed nodes*).

### 1.1 Flusso di esecuzione interno di un task
Quando esegui un comando ad-hoc o un playbook dal **Control Node**, Ansible esegue internamente questa sequenza:
1. **Parsing e compilazione**: legge `ansible.cfg`, carica l'inventory, risolve le variabili di gruppo/host, valida il YAML del playbook e compila l'elenco dei task per ogni host nel play.
2. **Connessione SSH (OpenSSH nativo)**: apre una connessione SSH verso ciascun managed node in parallelo (fino al limite di `forks`, default `5`), riutilizzando la socket grazie a `ControlMaster=auto` e `ControlPersist=60s` per minimizzare l'overhead di handshake.
3. **Trasferimento del modulo (`AnsiballZ`)**: impacchetta il modulo Python richiesto insieme ai suoi parametri in uno script ZIP autoestraente in memoria/disco temporaneo (di default `~/.ansible/tmp/ansible-tmp-...` sul managed node) tramite SFTP o `piped`.
4. **Privilege Escalation (`become`)**: se `become: true` è attivo, esegue lo script tramite `sudo` (o `su`, `pbrun`, ecc.) per conto di `become_user` (default `root`).
5. **Esecuzione e output JSON**: il modulo gira sul managed node usando l'interprete Python locale (`/usr/bin/python3` su RHEL 9), applica lo stato desiderato in modo **idempotente** e restituisce un documento **JSON** su `stdout` contenente almeno `changed`, `failed`, e eventuali dati (`ansible_facts`, `stdout`, `rc`).
6. **Pulizia**: il control node rimuove la directory temporanea sul managed node e aggiorna lo stato del task (`ok`, `changed`, `failed`, `skipped`, `unreachable`).

> **Requisiti minimi sui Managed Nodes (RHEL 9)**:
> - Demone `sshd` attivo e raggiungibile (porta 22/TCP).
> - Interprete **Python 3** (su RHEL 9 `/usr/bin/python3` è installato di base; il pacchetto `platform-python` non esiste più come su RHEL 8, ora si usa direttamente `python3`).
> - Un utente di servizio (es. `devops` o `automation`) con chiave SSH autorizzata e privilegi `sudo` (preferibilmente `NOPASSWD: ALL`).

---

## 2. Ansible Automation Platform 2 vs Ansible Core

In passato (RHEL 8 / Ansible 2.9) tutto era racchiuso in un unico pacchetto monolitico `ansible` contenente migliaia di moduli. Con **RHEL 9 e Ansible Automation Platform 2**, Red Hat ha disaccoppiato il motore dai contenuti:

| Aspetto | Ansible 2.9 (Legacy) | Ansible Core + AAP 2 (RHEL 9 / EX294) |
| :--- | :--- | :--- |
| **Motore** | Monolitico `ansible` | `ansible-core` (solo motore + `ansible.builtin`, ~70 moduli base) |
| **Moduli extra** | Inclusi nel pacchetto | Distribuiti in **Ansible Collections** (`ansible.posix`, `community.general`, `redhat.rhel_system_roles`) |
| **Ambiente di esecuzione** | Python del Control Node | **Execution Environments (EE)**: container OCI/Podman con `ansible-core`, Python, librerie e collections preinstallate |
| **CLI principale** | `ansible-playbook`, `ansible-doc`, `ansible-inventory` | **`ansible-navigator`** (wrapper TUI/stdout che esegue tutto dentro un EE) + tool `ansible-core` nativi |
| **Nomi dei moduli** | Short name (`yum`, `firewalld`) | **FQCN** (*Fully Qualified Collection Name*: `ansible.builtin.dnf`, `ansible.posix.firewalld`) |

### Cos'è un Execution Environment (EE)?
Un **Execution Environment** è un'immagine container (gestita da **Podman** su RHEL 9) costruita tramite `ansible-builder` che contiene:
- Una base **UBI (Universal Base Image)** RHEL (es. UBI 8/9).
- Una versione specifica di `ansible-core` e Python.
- Un set curato di **Ansible Collections** (es. `ee-supported-rhel8` o `ee-minimal-rhel8`).
- Tutte le dipendenze Python e binari di sistema (es. `python3-jmespath`, `python3-netaddr`, `sshpass`).

Quando esegui `ansible-navigator run playbook.yml`, `ansible-navigator` avvia un container Podman effimero dall'immagine EE, monta al suo interno la directory di lavoro corrente (inclusi `ansible.cfg`, `inventory`, playbook, ruoli e la chiave SSH tramite `ssh-agent` o mount), esegue `ansible-playbook` dentro il container e poi rimuove il container.

---

## 3. Padroneggiare `ansible-navigator`

In esame EX294 su RHEL 9 puoi trovare sia `ansible-navigator` (con EE) sia `ansible-playbook` diretto. Conoscere `ansible-navigator` è **obbligatorio** perché il blueprint EX294 richiede la configurazione di `ansible-navigator.yml` e l'uso di `ansible-navigator` per eseguire playbook e consultare la documentazione offline.

### 3.1 Modalità `interactive` (TUI) vs `stdout`
- **`interactive` (default)**: apre un'interfaccia testuale interattiva (`curses`). Puoi digitare il numero di riga (es. `0`, `1`) per entrare nei dettagli di un play o di un task, premere `Esc` per tornare indietro, `:help` per i comandi, `:q` per uscire.
- **`stdout`**: stampa l'output classico di `ansible-playbook` direttamente sul terminale (molto più comodo in esame per leggere errori rapidi e per pipe/grep). Si attiva con `-m stdout` o impostando `mode: stdout` in `ansible-navigator.yml`.

### 3.2 Comandi principali di `ansible-navigator`

```bash
# Eseguire un playbook in modalità stdout (output classico)
ansible-navigator run site.yml -m stdout

# Eseguire un playbook specificando un inventory e passando opzioni ad ansible-playbook
ansible-navigator run site.yml -m stdout -i inventory --syntax-check
ansible-navigator run site.yml -m stdout --check --diff
ansible-navigator run site.yml -m stdout --vault-password-file=vault_pass.txt

# Consultare la documentazione offline di un modulo (FONDAMENTALE IN ESAME!)
ansible-navigator doc ansible.posix.firewalld -m stdout
ansible-navigator doc ansible.builtin.user -m stdout -s   # solo snippet YAML di esempio
ansible-navigator doc -l -m stdout                      # lista di tutti i moduli nell'EE

# Ispezionare l'inventory (risoluzione gruppi e variabili)
ansible-navigator inventory --list -m stdout
ansible-navigator inventory --graph -m stdout
ansible-navigator inventory --host node1.example.com -m stdout

# Elencare le immagini EE disponibili localmente (Podman)
ansible-navigator images

# Ispezionare le collections installate dentro l'EE
ansible-navigator collections -m stdout

# Ispezionare la configurazione attiva di ansible.cfg vista dall'EE
ansible-navigator config dump -m stdout
```

### 3.3 Configurazione di `ansible-navigator.yml`
`ansible-navigator` cerca il proprio file di configurazione in questo ordine di precedenza:
1. Variabile d'ambiente `ANSIBLE_NAVIGATOR_CONFIG`.
2. `./ansible-navigator.yml` (o `.yaml`/`.json`) nella directory corrente.
3. `~/.ansible-navigator.yml` nella home dell'utente.

Esempio completo di `ansible-navigator.yml` tipico da esame EX294:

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
    image: utility.lab.example.com/ee-supported-rhel8:latest
    pull:
      policy: missing
    volume-mounts:
      - src: /etc/ansible/roles
        dest: /etc/ansible/roles
        options: Z
  mode: stdout
  playbook-artifact:
    enable: false
```

Spiegazione dei parametri chiave:
- `execution-environment.enabled`: `true` usa il container Podman EE; `false` esegue `ansible-core` installato localmente sull'host.
- `pull.policy`:
  - `missing` (consigliato in esame): scarica l'immagine solo se non è già presente in locale.
  - `never`: non tenta mai di connettersi a un registry (utilissimo in ambiente offline!).
  - `always` / `tag` (default `tag` può fallire se il registry non è raggiungibile!).
- `playbook-artifact.enable: false`: evita di riempire la directory di lavoro con file `*-artifact-*.json` ad ogni esecuzione di un playbook.
- `volume-mounts`: utile se ruoli o collections risiedono fuori dalla directory corrente (es. `/usr/share/ansible/roles`), montandoli nel container con opzione SELinux `Z` o `ro`.

---

## 4. Configurazione di `ansible.cfg` e Ordine di Precedenza

Ansible carica **un solo** file `ansible.cfg` (non fa merge tra file diversi!) seguendo rigorosamente questa precedenza dall'alto verso il basso:

| Priorità | Percorso / Sorgente | Note |
| :-: | :--- | :--- |
| **1 (Massima)** | Variabile d'ambiente `ANSIBLE_CONFIG` | Sovrascrive tutto (es. `export ANSIBLE_CONFIG=/opt/custom.cfg`) |
| **2** | `./ansible.cfg` (directory corrente) | **Standard EX294** — Attenzione: ignorato se la directory è *world-writable* (`chmod o+w`)! |
| **3** | `~/.ansible.cfg` (home utente) | Configurazione personale dell'utente |
| **4 (Minima)** | `/etc/ansible/ansible.cfg` | Configurazione di sistema (spesso assente o solo scheletro in RHEL 9) |

Puoi verificare in ogni momento quale file è in uso con:
```bash
ansible --version
# Output atteso:
#   config file = /home/devops/ansible/ansible.cfg
```

### 4.1 Template completo di `ansible.cfg` per EX294

```ini
[defaults]
inventory = ./inventory
remote_user = devops
roles_path = ./roles:/usr/share/ansible/roles:/etc/ansible/roles
collections_path = ./collections:/usr/share/ansible/collections
host_key_checking = False
ask_pass = False
forks = 10
timeout = 30
# vault_password_file = ./vault_pass.txt   # Decommentare se richiesto in esame

[privilege_escalation]
become = True
become_method = sudo
become_user = root
become_ask_pass = False
```

Dettaglio delle direttive critiche:
- `inventory`: percorso del file o della directory di inventory.
- `remote_user`: utente SSH utilizzato per collegarsi ai managed nodes (se omesso, usa l'utente locale corrente).
- `roles_path`: lista separata da `:` dove Ansible cerca i ruoli. Includere `/usr/share/ansible/roles` permette di trovare automaticamente i **RHEL System Roles** installati via RPM!
- `collections_path`: lista separata da `:` dove Ansible cerca le collections.
- `host_key_checking = False`: evita il prompt interattivo `Are you sure you want to continue connecting (yes/no)?` alla prima connessione SSH.
- `[privilege_escalation]`: attiva `sudo` automatico verso `root` senza richiesta password (`become_ask_pass = False`).

> **Generare un `ansible.cfg` di riferimento offline**:
> ```bash
> ansible-config init --disabled > ansible.cfg.example
> ```
> Questo comando genera tutti i parametri supportati dalla versione di `ansible-core` installata, completamente commentati.

---

## 5. Inventory Statici: INI, YAML, Gruppi Annidati e Variabili

L'inventory definisce gli host gestiti e il modo in cui sono organizzati in gruppi. Esistono sempre due gruppi impliciti:
- `all`: contiene tutti gli host dell'inventory.
- `ungrouped`: contiene tutti gli host che non appartengono a nessun altro gruppo oltre ad `all`.

### 5.1 Formato INI (più rapido da scrivere in esame)

```ini
# Host non raggruppati (opzionale)
workstation.example.com

[dev]
node1.example.com

[test]
node2.example.com

[prod]
node3.example.com
node4.example.com

[balancers]
node5.example.com

# Gruppo annidato: webservers contiene tutti gli host di prod
[webservers:children]
prod

# Intervalli numerici e alfabetici
[lab_nodes]
server[01:05].example.com
db-[a:c].example.com

# Variabili di gruppo inline (sconsigliate per progetti grandi, meglio group_vars/)
[webservers:vars]
http_port=8080
max_clients=200
```

### 5.2 Formato YAML (più pulito per strutture complesse)

```yaml
---
all:
  hosts:
    workstation.example.com:
  children:
    dev:
      hosts:
        node1.example.com:
    test:
      hosts:
        node2.example.com:
    prod:
      hosts:
        node3.example.com:
        node4.example.com:
    balancers:
      hosts:
        node5.example.com:
    webservers:
      children:
        prod:
      vars:
        http_port: 8080
        max_clients: 200
```

### 5.3 Variabili di connessione speciali nell'inventory
Talvolta un host ha un nome logico diverso dal suo IP/FQDN o usa una porta/utente diverso:
```ini
web01 ansible_host=192.168.56.101 ansible_port=2222 ansible_user=admin ansible_python_interpreter=/usr/bin/python3
```

### 5.4 Organizzazione professionale con `group_vars/` e `host_vars/`
Invece di intasare il file `inventory` con `:vars`, Ansible carica automaticamente file YAML posizionati in directory adiacenti all'inventory (o al playbook):

```text
progetto_ansible/
├── ansible.cfg
├── inventory
├── group_vars/
│   ├── all.yml              # Variabili per TUTTI gli host
│   ├── webservers.yml       # Variabili per il gruppo webservers
│   └── prod/                # Directory! Ansible carica tutti i file al suo interno
│       ├── vars.yml         # Variabili in chiaro
│       └── vault.yml        # Variabili cifrate con Ansible Vault
├── host_vars/
│   └── node1.example.com.yml # Variabili specifiche del singolo host
└── site.yml
```

> **Regola di naming**: il nome del file (senza estensione `.yml`/`.yaml`) o della sottodirectory dentro `group_vars/` e `host_vars/` **deve coincidere esattamente** con il nome del gruppo o dell'`inventory_hostname` definito nell'inventory!

### 5.5 Verifica dell'Inventory
```bash
# Visualizzare l'albero grafico dei gruppi e degli host
ansible-inventory --graph
ansible-inventory --graph --vars

# Esportare l'intero inventory risolto in JSON
ansible-inventory --list

# Verificare quali host vengono selezionati da un pattern (Host Patterns)
ansible 'dev:test' --list-hosts             # Unione (dev OR test)
ansible 'prod:&webservers' --list-hosts     # Intersezione (prod AND webservers)
ansible 'all:!balancers' --list-hosts       # Esclusione (all NOT balancers)
ansible 'node*.example.com' --list-hosts    # Wildcard
```

---

## 6. Comandi Ad-Hoc (`ansible`)

I comandi ad-hoc eseguono un singolo modulo su un set di host senza scrivere un playbook. Sono indispensabili in esame per **test rapidi, bootstrap iniziale e verifica finale**.

Sintassi generale:
```bash
ansible <host-pattern> [-i inventory] -m <modulo> [-a "<argomenti>"] [-u user] [-b] [--become-user root] [-k] [-K]
```

Opzioni principali:
- `-m <modulo>`: nome del modulo (default `command`).
- `-a "<argomenti>"`: argomenti del modulo (stringa per `command`/`shell`, coppie `chiave=valore` per gli altri).
- `-b` (`--become`): attiva privilege escalation.
- `--become-user <utente>`: utente target per `become` (default `root`).
- `-k` (`--ask-pass`): chiede la password SSH.
- `-K` (`--ask-become-pass`): chiede la password di `sudo`.
- `-f <N>`: numero di `forks` paralleli.

### Esempi pratici indispensabili in esame

```bash
# 1. Test connettività SSH e funzionamento Python sui managed nodes
ansible all -m ping

# 2. Differenza critica: command vs shell
# 'command' NON usa una shell: niente pipe (|), redirect (>), variabili ($HOME) -> più sicuro
ansible all -m command -a 'uptime'
# 'shell' passa attraverso /bin/sh: supporta pipe, redirect e globbing
ansible prod -m shell -a 'df -h | grep /dev/mapper' -b

# 3. Verificare servizi, pacchetti, file e stato di sistema
ansible webservers -m command -a 'systemctl is-active httpd' -b
ansible all -m command -a 'lsblk -f' -b
ansible all -m command -a 'firewall-cmd --list-all' -b

# 4. Eseguire un'azione idempotente al volo (es. creare utente o copiare file)
ansible all -m ansible.builtin.user -a 'name=audit state=present' -b
ansible all -m ansible.builtin.copy -a 'content="Managed by Ansible\n" dest=/etc/motd mode=0644' -b
```

---

## 7. Gestione Chiavi SSH e `sudoers` sui Managed Nodes

Uno dei primissimi task (o prerequisito di laboratorio) è configurare l'accesso passwordless dal control node ai managed nodes.

### 7.1 Generazione e distribuzione delle chiavi SSH
```bash
# Sul Control Node (come utente devops)
ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519

# Distribuzione manuale con ssh-copy-id
for host in node1 node2 node3 node4 node5; do
  ssh-copy-id -i ~/.ssh/id_ed25519.pub devops@${host}.example.com
done
```

In alternativa, se hai una password iniziale `root` e vuoi automatizzare tutto con un playbook di bootstrap (`bootstrap.yml`) usando `-k` (password SSH):

```yaml
---
- name: Bootstrap utente devops, chiave SSH e sudoers
  hosts: all
  remote_user: root
  gather_facts: false
  tasks:
    - name: Creare utente devops
      ansible.builtin.user:
        name: devops
        state: present
        shell: /bin/bash

    - name: Installare chiave pubblica SSH per devops
      ansible.posix.authorized_key:
        user: devops
        state: present
        key: "{{ lookup('file', '/home/devops/.ssh/id_ed25519.pub') }}"

    - name: Configurare sudoers NOPASSWD per devops con validazione visudo
      ansible.builtin.copy:
        dest: /etc/sudoers.d/devops
        content: "devops ALL=(ALL) NOPASSWD: ALL\n"
        owner: root
        group: root
        mode: '0440'
        validate: /usr/sbin/visudo -cf %s
```

Esecuzione del bootstrap (richiede `sshpass` sul control node per `-k`):
```bash
ansible-playbook bootstrap.yml -k
```

> **Nota su `validate: /usr/sbin/visudo -cf %s`**: il parametro `validate` testa il file temporaneo prima di spostarlo in `/etc/sudoers.d/devops`. Se c'è un errore di sintassi, Ansible abortisce il task invece di rompere `sudo` sul nodo!

---

## 8. Trappole d'Esame EX294 (Capitolo 01)

1. **Directory corrente world-writable (`chmod 777`)**: se la directory del progetto ha i permessi `o+w`, Ansible **ignora silenziosamente** `./ansible.cfg` per motivi di sicurezza! Controlla sempre `ansible --version` per confermare che `config file` punti al tuo `./ansible.cfg`.
2. **`pull: policy: tag` in `ansible-navigator.yml` offline**: se non imposti `pull: policy: missing` (o `never`), `ansible-navigator` potrebbe tentare di contattare il registry e fallire in ambiente isolato.
3. **Permessi errati su `/etc/sudoers.d/*`**: i file in `/etc/sudoers.d/` devono avere permessi `0440` e nessun punto (`.`) o tilde (`~`) nel nome del file, altrimenti `sudo` li ignora.
4. **Dimenticare `[privilege_escalation]` in `ansible.cfg`**: molti moduli di sistema falliscono con `Permission denied` se `become = True` non è attivo né in `ansible.cfg` né nel play.
5. **Confondere `ansible.builtin.command` con `ansible.builtin.shell`**: `command` non espande `*`, `|`, `>`, `&&`, `$VAR`. Se un ad-hoc o un task usa pipe o redirect, devi usare `shell`.
6. **Nomi dei gruppi/host nell'inventory**: un refuso in `balancers` vs `balancer` o `webservers` vs `webserver` fa saltare interi play senza errori (`skipping: no hosts matched`). Verifica sempre con `ansible-inventory --graph`!
