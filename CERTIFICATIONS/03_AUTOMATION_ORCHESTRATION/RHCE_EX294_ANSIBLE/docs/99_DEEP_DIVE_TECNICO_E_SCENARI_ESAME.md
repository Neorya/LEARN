# Capitolo 99 — Deep Dive Tecnico, Internals, Matrici Decisionali e Scenari d'Esame EX294

Questo capitolo avanzato consolida gli **internals** di Ansible Automation Platform 2 (`ansible-core` 2.14+ e `ansible-navigator` su RHEL 9), la **sintassi CLI esatta con flag reali**, i **file di configurazione completi**, le **matrici decisionali** ("Quando usare X vs Y"), gli **edge-case critici** che fanno fallire il grader automatico e i **playbook di troubleshooting passo-passo**.

---

## 1. Internals e Architettura di Esecuzione (Diagrammi ASCII)

### 1.1 Pipeline Completa: `ansible-navigator` -> Podman EE -> OpenSSH -> `AnsiballZ`

```text
+---------------------------------------------------------------------------------+
|                         CONTROL NODE (RHEL 9 - utente devops)                   |
|                                                                                 |
|  $ ansible-navigator run site.yml -m stdout                                     |
|          |                                                                      |
|          v                                                                      |
|  [ansible-navigator] legge ./ansible-navigator.yml (o ANSIBLE_NAVIGATOR_CONFIG) |
|          |                                                                      |
|          +--> Avvia container Podman effimero dall'immagine EE                  |
|               (es. utility.example.com/ee-supported-rhel8:latest)               |
|               Mount automatici:                                                 |
|                 - PWD (/home/devops/ansible) -> /home/devops/ansible (rw)       |
|                 - SSH_AUTH_SOCK (se ssh-agent attivo) -> socket nel container   |
|                 - volume-mounts custom (es. /usr/share/ansible/roles:ro,Z)      |
|               +---------------------------------------------------------------+ |
|               |        EXECUTION ENVIRONMENT (Container OCI / UBI)            | |
|               |  [ansible-runner] -> [ansible-playbook]                       | |
|               |    1. Carica ./ansible.cfg + ./inventory + group/host_vars    | |
|               |    2. Compila moduli in payload ZIP autoestraente (AnsiballZ) | |
|               |    3. Apre fino a N=forks connessioni OpenSSH parallele       | |
|               |       (ControlMaster=auto, ControlPersist=60s)                | |
|               +-------------------------------+-------------------------------+ |
+-----------------------------------------------|---------------------------------+
                                                | SSH (TCP/22) + SFTP / Pipelining
                                                v
+---------------------------------------------------------------------------------+
|                         MANAGED NODE (RHEL 9 - node1..node5)                    |
|                                                                                 |
|  [sshd] autentica utente 'devops' (chiave Ed25519/RSA)                          |
|     |                                                                           |
|     +--> (Senza pipelining) Crea ~/.ansible/tmp/ansible-tmp-<ts>-<pid>/         |
|     |    Trasferisce AnsiballZ_<modulo>.py via SFTP (o SCP)                     |
|     |                                                                           |
|     +--> (Con pipelining=True) Invia script Python direttamente su stdin di     |
|     |    /usr/bin/python3 via SSH (0 file temporanei, ~2-3x piu' veloce!)       |
|     |                                                                           |
|     +--> Privilege Escalation (become: true, become_method: sudo):              |
|     |    sudo -H -S -n -u root /bin/sh -c 'python3 AnsiballZ_<modulo>.py'       |
|     |                                                                           |
|     +--> Modulo esegue logica idempotente (es. dnf, lvol, firewalld, sefcontext)|
|     |    Restituisce JSON su stdout: {"changed": true, "rc": 0, ...}            |
|     |                                                                           |
|     +--> Pulizia ~/.ansible/tmp/ansible-tmp-...                                 |
+---------------------------------------------------------------------------------+
```

> **Dettaglio critico su `pipelining = True`**: riduce drasticamente il numero di operazioni SSH per task evitando SFTP e file temporanei, **ma** richiede che in `/etc/sudoers` sui managed nodes **NON** sia attivo `Defaults requiretty` (su RHEL 9 `requiretty` è disabilitato di default, quindi `pipelining = True` funziona out-of-the-box e accelera molto i playbook durante l'esame!).

### 1.2 Strategia di Esecuzione (`linear` vs `free` vs `serial`)

```text
STRATEGIA LINEAR (default) — Tutti gli host completano Task 1 prima di iniziare Task 2:
  node1: [Task 1]----[Task 2]----[Task 3]
  node2: [Task 1]----[Task 2]----[Task 3]
  node3: [Task 1]----[Task 2]----[Task 3]
                     ^ barriera di sincronizzazione

STRATEGIA FREE — Ogni host procede indipendentemente senza attendere i piu' lenti:
  node1: [Task 1]-[Task 2]-[Task 3]
  node2: [Task 1]---------[Task 2]-[Task 3]
  node3: [Task 1]-[Task 2]---------[Task 3]

ROLLING UPDATE CON serial: 1 (o serial: "50%") — Un batch alla volta completa TUTTO il play:
  Batch 1 (node3): [Stop LB] -> [Update] -> [Start LB]
  Batch 2 (node4):                                     [Stop LB] -> [Update] -> [Start LB]
```

### 1.3 Internals di Ansible Vault (Formato File `1.1` e `1.2`)

Un file cifrato con `ansible-vault` ha questa struttura esatta:

```text
$ANSIBLE_VAULT;1.1;AES256            <-- Header v1.1 (senza vault-id)
  oppure
$ANSIBLE_VAULT;1.2;AES256;prod       <-- Header v1.2 (con vault-id 'prod')
353162666134...                      <-- Hex-encoded payload contenente:
                                         1. salt (32 byte random)
                                         2. HMAC-SHA256 (32 byte, integrita' / tamper check)
                                         3. ciphertext AES-256-CTR del plaintext
```

Internamente Ansible deriva **3 chiavi** dalla password tramite **PBKDF2-HMAC-SHA256** (10.000 iterazioni) usando il salt random:
1. **Chiave AES-256** (32 byte) per cifratura/decifratura in modalità **CTR**.
2. **Chiave HMAC-SHA256** (32 byte) per verificare l'integrità prima di decifrare (*Encrypt-then-MAC*).
3. **IV / Nonce** (16 byte) per il contatore AES-CTR.

---

## 2. Sintassi CLI Esatta con Flag Reali (Riferimento EX294)

### 2.1 `ansible-navigator` (Flag Principali e Pass-Through)

| Comando / Flag | Scopo Esatto | Esempio Reale |
| :--- | :--- | :--- |
| `run <pb.yml> -m stdout` | Esegue il playbook stampando l'output classico su stdout | `ansible-navigator run site.yml -m stdout` |
| `--ee true\|false` | Forza esecuzione dentro EE (`true`) o locale (`false`) | `ansible-navigator run site.yml --ee false -m stdout` |
| `--eei <image>` | Specifica l'immagine Execution Environment | `ansible-navigator run site.yml --eei ee-supported-rhel8:latest` |
| `--pp <policy>` | Pull policy (`always`, `missing`, `never`, `tag`) | `ansible-navigator run site.yml --pp never -m stdout` |
| `--pae false` | Disabilita la generazione del file JSON artifact | `ansible-navigator run site.yml --pae false -m stdout` |
| `--penv <VAR>` | Passa una variabile d'ambiente dall'host dentro l'EE | `ansible-navigator run site.yml --penv ANSIBLE_VAULT_PASSWORD_FILE` |
| `--senv <K=V>` | Imposta una variabile d'ambiente esplicita dentro l'EE | `ansible-navigator run site.yml --senv ANSIBLE_STDOUT_CALLBACK=yaml` |
| `--eem <src:dest:opt>` | Monta un volume host dentro l'EE al volo | `ansible-navigator run site.yml --eem /usr/share/ansible/roles:/usr/share/ansible/roles:ro` |
| `doc <fqcn> -m stdout` | Documentazione completa del modulo dentro l'EE | `ansible-navigator doc community.general.lvol -m stdout` |
| `doc -t <type> <name>` | Doc per plugin non-modulo (`lookup`, `filter`, `callback`, `become`) | `ansible-navigator doc -t lookup file -m stdout` |
| `inventory --graph -m stdout` | Albero dei gruppi visto dall'EE | `ansible-navigator inventory --graph -m stdout` |
| `config dump --only-changed -m stdout` | Mostra solo i parametri di `ansible.cfg` diversi dal default | `ansible-navigator config dump --only-changed -m stdout` |
| `collections -m stdout` | Elenca tutte le collections e versioni presenti nell'EE | `ansible-navigator collections -m stdout` |
| `replay <artifact.json>` | Riapre in TUI l'output di un run precedente | `ansible-navigator replay site-artifact-2026.json` |

> **Passare flag di `ansible-playbook` ad `ansible-navigator`**: aggiungi `--` se c'è ambiguità, oppure passa direttamente i flag riconosciuti:
> ```bash
> ansible-navigator run site.yml -m stdout -- --syntax-check
> ansible-navigator run site.yml -m stdout -- --check --diff --limit prod -vv
> ```

### 2.2 `ansible-playbook`, `ansible-galaxy`, `ansible-vault`, `ansible-config`

```bash
# --- ansible-playbook ---
ansible-playbook site.yml --syntax-check                    # Valida YAML + moduli (non esegue)
ansible-playbook site.yml --list-hosts                      # Mostra gli host target per ogni play
ansible-playbook site.yml --list-tasks                      # Mostra tutti i task (inclusi import_*)
ansible-playbook site.yml --list-tags                       # Mostra tutti i tag disponibili
ansible-playbook site.yml --check --diff                    # Dry-run + diff testuale dei file
ansible-playbook site.yml --limit 'prod:!node4.example.com' # Restringe l'esecuzione a un subset
ansible-playbook site.yml --tags "selinux,firewall"         # Esegue solo i task con quei tag
ansible-playbook site.yml --skip-tags "packages"            # Salta i task con quel tag
ansible-playbook site.yml --start-at-task="Montare /mnt/data" # Riparte da un task specifico
ansible-playbook site.yml --step                            # Chiede conferma [y/n/c] per ogni task
ansible-playbook site.yml --force-handlers                  # Esegue handler notificati anche se un task fallisce
ansible-playbook site.yml -e "http_port=8080" -e @vars.yml  # Extra vars (precedenza MASSIMA)
ansible-playbook site.yml --vault-id dev@dev_pass.txt --vault-id prod@prod_pass.txt
ansible-playbook site.yml -vvv                              # Debug connessione SSH e payload moduli

# --- ansible-galaxy ---
ansible-galaxy role init --init-path=./roles apache
ansible-galaxy role install -r roles/requirements.yml -p roles/ --force
ansible-galaxy role list
ansible-galaxy collection install -r collections/requirements.yml -p collections/ --force
ansible-galaxy collection install ./ansible-posix-1.5.4.tar.gz -p collections/ --offline
ansible-galaxy collection list

# --- ansible-vault ---
ansible-vault encrypt_string --vault-password-file=secret.txt 'MyP@ss' --name 'vault_db_pass'
printf 'MyP@ss' | ansible-vault encrypt_string --vault-id prod@prod_pass.txt --stdin-name 'vault_db_pass'
ansible-vault rekey --vault-password-file=old.txt --new-vault-password-file=new.txt salaries.yml

# --- ansible-config ---
ansible-config dump --only-changed                          # Verifica immediata delle impostazioni attive
ansible-config init --disabled -t all > ansible.cfg.ref     # Genera reference offline completo
```

---

## 3. File di Configurazione Completi (Production / Exam-Hardened)

### 3.1 `ansible.cfg` Ottimizzato per EX294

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
gathering = smart
fact_caching = jsonfile
fact_caching_connection = /tmp/ansible_fact_cache
fact_caching_timeout = 3600
# stdout_callback = yaml              # Output YAML leggibile per debug (opzionale)
# vault_password_file = ./secret.txt  # Decommentare solo se tutti i file usano la stessa password

[privilege_escalation]
become = True
become_method = sudo
become_user = root
become_ask_pass = False

[ssh_connection]
pipelining = True
ssh_args = -o ControlMaster=auto -o ControlPersist=60s -o PreferredAuthentications=publickey
```

> **Attenzione a `gathering = smart` + `fact_caching`**: velocizza enormemente i re-run ripetuti, ma se modifichi dischi/LVM o aggiungi custom facts durante la stessa sessione, ricordati di forzare il refresh con `--flush-cache` (o lascia `gathering = implicit`, il default, in esame così ogni run rilegge sempre i facts freschi!).

### 3.2 `ansible-navigator.yml` Completo per Ambiente Offline con Mount & Variabili

```yaml
---
ansible-navigator:
  ansible:
    config:
      path: ./ansible.cfg
    inventory:
      entries:
        - ./inventory
    playbook:
      path: ./site.yml
  execution-environment:
    container-engine: podman
    enabled: true
    image: utility.lab.example.com/ee-supported-rhel8:latest
    pull:
      policy: missing
    environment-variables:
      pass:
        - USER
        - SSH_AUTH_SOCK
      set:
        ANSIBLE_FORCE_COLOR: "true"
    volume-mounts:
      - src: /usr/share/ansible/roles
        dest: /usr/share/ansible/roles
        options: ro,Z
      - src: /etc/ansible/roles
        dest: /etc/ansible/roles
        options: ro,Z
  logging:
    level: warning
    file: /tmp/ansible-navigator.log
  mode: stdout
  playbook-artifact:
    enable: false
```

---

## 4. Matrici Decisionali ("Quando usare X vs Y")

### 4.1 `import_*` vs `include_*` vs `roles:`

| Criterio | `roles:` (play-level) | `import_role` / `import_tasks` (statico) | `include_role` / `include_tasks` (dinamico) |
| :--- | :--- | :--- | :--- |
| **Momento di valutazione** | Parsing-time | Parsing-time (pre-processato) | Runtime (durante l'esecuzione del play) |
| **Ordine nel play** | Sempre **prima** di `tasks:` | Esattamente dove lo posizioni in `tasks:` | Esattamente dove lo posizioni in `tasks:` |
| **Supporta `loop:`** | No | **NO** (errore di sintassi!) | **SÌ** |
| **Nome da variabile dinamica** | Limitato | **NO** (non vede hostvars/facts) | **SÌ** (es. `name: "{{ ansible_facts['os_family'] }}.yml"`) |
| **Comportamento di `when:`** | Applicato a ogni task del ruolo | Copiato su **ogni singolo task** importato | Valutato **una sola volta** per decidere se includere |
| **Comportamento di `tags:`** | Applicato a ogni task | Propagato a tutti i task importati | Applicato **solo** all'include (usa `apply: { tags: [...] }` per propagare!) |
| **Visibile con `--list-tasks`** | Sì | Sì | No (solo il task `include_*`) |
| **Notifica handler interni** | Sì | Sì | Solo dopo che l'include è stato eseguito |

### 4.2 Moduli per Gestione File: `copy` vs `template` vs `lineinfile` vs `blockinfile` vs `replace`

| Modulo | Caso d'Uso Ottimale | Idempotenza / Rischi |
| :--- | :--- | :--- |
| **`copy`** | File statici o brevi stringhe (`content:`) gestiti integralmente | 100% idempotente (checksum SHA1); sovrascrive tutto il file |
| **`template`** | File di configurazione completi con variabili, cicli `for`, `if` | 100% idempotente; usa `validate:` per `sshd`, `httpd`, `visudo` |
| **`lineinfile`** | Modificare **una singola riga** in un file di sistema (`/etc/ssh/sshd_config`, `/etc/sysctl.conf`) | Richiede `regexp:` preciso (es. `^#?Param\s+`); modifica **solo l'ultima** riga che matcha! |
| **`blockinfile`** | Gestire un **blocco multi-riga** in un file condiviso | Usa `marker:` univoci (`# {mark} NOME BLOCCO`) se inserisci più blocchi nello stesso file! |
| **`replace`** | Sostituire **tutte le occorrenze** di un pattern regex in un file | A differenza di `lineinfile`, sostituisce ogni match nel file |

### 4.3 Esecuzione Comandi: `command` vs `shell` vs `raw` vs `script`

| Modulo | Usa `/bin/sh`? | Richiede Python sul target? | Quando usarlo |
| :--- | :-: | :-: | :--- |
| **`ansible.builtin.command`** | No | Sì | Default sicuro per comandi semplici (nessun rischio shell injection). Usa `creates:` / `removes:` / `changed_when:` per idempotenza. |
| **`ansible.builtin.shell`** | Sì | Sì | Solo quando servono pipe (`\|`), redirect (`>`), wildcard (`*`), `&&`/`\|\|`, o variabili d'ambiente shell (`$PATH`). |
| **`ansible.builtin.raw`** | Sì (SSH diretto) | **NO** | Bootstrap di sistemi privi di Python 3 (es. installare `python3` prima di eseguire moduli normali) o apparati di rete. |
| **`ansible.builtin.script`** | Sì | **NO** | Trasferisce uno script locale dal Control Node e lo esegue sul Managed Node in un solo passo (senza copiarlo prima). |

### 4.4 `delegate_to: localhost` vs `hosts: localhost` (`connection: local`)

| Aspetto | `delegate_to: localhost` (in un play su `webservers`) | Play separato con `hosts: localhost` |
| :--- | :--- | :--- |
| **Numero di esecuzioni** | Eseguito **una volta per ogni host** nel play (salvo `run_once: true`) | Eseguito **una sola volta** su `localhost` |
| **Contesto variabili** | Vede `inventory_hostname`, `ansible_facts` e `host_vars` dell'host remoto corrente! | Vede solo le variabili di `localhost` (devi usare `hostvars[h]` per altri host) |
| **`become:` ereditato** | **ATTENZIONE!** Eredita `become: true` dal play (tenta `sudo` sul Control Node!). Aggiungi `become: false` sul task! | Puoi impostare `become: false` a livello di play |
| **Caso d'uso tipico** | Registrare ogni nodo su un API/LB centrale, o scrivere un report per-host sul control node | Test finale `uri` in loop su `groups['webservers']` |

### 4.5 Gestione Errori: `ignore_errors` vs `failed_when` vs `block/rescue/always` vs `any_errors_fatal`

| Meccanismo | Livello | Effetto | Quando usarlo in EX294 |
| :--- | :--- | :--- | :--- |
| **`failed_when:`** | Task | Ridefinisce cosa costituisce un fallimento (es. `rc not in [0, 2]`) | Comandi che restituiscono exit code non-zero legittimi (es. `grep` rc=1) |
| **`ignore_errors: true`** | Task | Ignora il fallimento e prosegue (ma il task resta rosso nel recap `ignored=1`) | Solo per probe opzionali dove non serve un'azione di fallback |
| **`block` / `rescue` / `always`** | Blocco di task | Intercetta il fallimento di `block`, esegue fallback in `rescue` (azzera lo stato failed!), esegue sempre `always` | **Obbligatorio** per LVM con fallback dimensione (1500m -> 800m) o recovery strutturato |
| **`any_errors_fatal: true`** | Play / Block | Se 1 solo host fallisce, ferma l'intero play su tutti gli host | Deploy critici all-or-nothing (es. cluster database) |
| **`max_fail_percentage: 20`** | Play | Ferma il play se fallisce più del 20% degli host | Rolling update con `serial:` su farm web |

---

## 5. Edge-Case Critici e Trappole d'Esame EX294 (Avanzate)

### Edge-Case 1: Idempotenza del Pattern LVM `block/rescue` (1500m -> 800m) al Secondo Run!
Analizziamo esattamente cosa accade su un nodo il cui VG `research` è grande **1000 MiB** quando riesegui `lv.yml` una seconda volta:
1. **Primo run**: `block` tenta `lvol: { vg: research, lv: data, size: 1500m }` -> **FAIL** (spazio insufficiente) -> entra in `rescue` -> crea `data` da **800m** (`changed`) -> `always` formatta `ext4` (`changed`) e monta su `/mnt/data` (`changed`).
2. **Secondo run**: `block` tenta di nuovo `lvol: { vg: research, lv: data, size: 1500m }` -> vede che `data` esiste già ma è 800m, quindi tenta `lvextend` a 1500m -> **FAIL** -> entra in `rescue` -> `lvol` vede che `data` è già 800m -> riporta **`ok`** (`changed=0`) -> `always`: `filesystem` vede che è già `ext4` (`ok`), `mount` vede che è già montato (`ok`)!
3. **TRAPPOLA**: se al contrario il nodo aveva spazio per 1500m e crei per sbaglio `rescue` con `shrink: true` o se usi `resizefs: true` in modo improprio, rischi di troncare il filesystem! Inoltre, se il task dice *"se `research` ha abbastanza spazio crea 1500m, altrimenti 800m"*, puoi anche evitare il rosso di `rescue` al secondo run controllando preventivamente `ansible_facts['lvm']['vgs']['research']['size_g'] | float` (ma attenzione: se la traccia richiede **esplicitamente** il messaggio `"Could not create logical volume of that size"`, il pattern `block`/`rescue` è quello esatto richiesto dal grader!).

### Edge-Case 2: `community.general.filesystem` con `resizefs: true` (XFS vs ext4)
- Se estendi un Logical Volume esistente con `lvol` (es. da 500m a 1000m), il filesystem al suo interno **non** si espande automaticamente a meno che tu non imposti:
  - `resizefs: true` dentro `community.general.lvol` (consigliato: chiama `lvextend -r`), oppure
  - `resizefs: true` dentro `community.general.filesystem`.
- **Trappola XFS**: `xfs_growfs` funziona **solo se il filesystem è montato**! E XFS **non può mai essere ridotto** (`shrink` fallisce sempre su XFS).

### Edge-Case 3: `ansible-navigator` e Percorsi Esterni al Project Directory
Quando `execution-environment.enabled: true`, `ansible-navigator` monta nel container Podman **solo la directory corrente (`$PWD`)** (più eventuali `volume-mounts`).
- **Trappola**: se metti `vault_password_file = /tmp/secret.txt` oppure `private_key_file = /home/devops/.ssh/custom_key` fuori da `$PWD`, il processo `ansible-playbook` **dentro il container** non vede `/tmp/secret.txt` e fallisce con `FileNotFoundError`!
- **Soluzione**: tieni sempre `secret.txt`, `inventory`, `ansible.cfg`, `roles/` e `collections/` **dentro la directory di progetto** (es. `/home/devops/ansible/`), e usa `ssh-agent` (`eval $(ssh-agent) && ssh-add`) oppure monta i path extra via `volume-mounts` in `ansible-navigator.yml`.

### Edge-Case 4: `password_hash('sha512', salt)` — Regola Caratteri del Salt
In Linux (`crypt(3)`), il salt per SHA-512 accetta **esclusivamente** caratteri nell'insieme `[./A-Za-z0-9]` (massimo 16 caratteri).
- Se passi un `item.name` contenente un trattino `-` o underscore `_` direttamente come salt (`password_hash('sha512', item.name)`), Ansible **fallisce con `ValueError: invalid characters in salt`**!
- **Soluzione 100% sicura e idempotente**:
  ```yaml
  password: "{{ pw_developer | password_hash('sha512', item.name | hash('sha256') | truncate(16, true, '')) }}"
  ```
  Poiché `hash('sha256')` produce solo esadecimale `[0-9a-f]`, è sempre valido e 100% deterministico per ogni utente.

### Edge-Case 5: `blockinfile` Multipli sullo Stesso File
Se usi due task `ansible.builtin.blockinfile` sullo stesso file (es. `/etc/hosts`) senza cambiare `marker:`, il **secondo task sovrascrive il blocco del primo** perché entrambi usano il marker predefinito `# BEGIN ANSIBLE MANAGED BLOCK`!
- **Soluzione**: specifica sempre un marker unico per ciascun blocco:
  ```yaml
  marker: "# {mark} ANSIBLE MANAGED BLOCK - APP_SERVERS"
  ```

### Edge-Case 6: `ansible.posix.selinux` da `disabled` a `enforcing`
Se un nodo ha SELinux completamente `disabled`, cambiare `/etc/selinux/config` in `enforcing` **non** attiva SELinux live: richiede un **reboot** (e relabel del filesystem). Il modulo `ansible.posix.selinux` restituisce `reboot_required: true` nel valore registrato:
```yaml
- name: Impostare SELinux enforcing
  ansible.posix.selinux:
    policy: targeted
    state: enforcing
  register: selinux_status

- name: Riavviare se richiesto da SELinux
  ansible.builtin.reboot:
    reboot_timeout: 300
  when: selinux_status.reboot_required
```

### Edge-Case 7: `ansible.builtin.cron` — User Crontab vs `/etc/cron.d/`
- **Senza `cron_file:`**: scrive nella crontab personale dell'utente (`/var/spool/cron/<user>`), verificabile con `crontab -l -u <user>`.
- **Con `cron_file: myjob`**: scrive in `/etc/cron.d/myjob` (richiede `user:` obbligatorio!).
- **Trappola d'esame**: leggi attentamente la traccia! Se dice *"a cron job for user natasha"* senza nominare `/etc/cron.d`, **NON** usare `cron_file`, altrimenti `crontab -l -u natasha` risulterà vuoto!

---

## 6. Playbook di Troubleshooting Passo-Passo (5 Scenari Reali)

### Scenario 1: `UNREACHABLE! Failed to connect to the host via ssh`
1. **Isola SSH fuori da Ansible**:
   ```bash
   ssh -vvv -i ~/.ssh/id_ed25519 devops@node1.example.com 'id'
   ```
2. **Verifica quale `ansible.cfg` e quale utente sta usando Ansible**:
   ```bash
   ansible --version
   ansible-config dump --only-changed | grep -E 'REMOTE_USER|HOST_KEY|PRIVATE_KEY|BECOME'
   ```
3. **Se usi `ansible-navigator` con EE**: controlla che `ssh-agent` sia attivo e contenga la chiave:
   ```bash
   echo "$SSH_AUTH_SOCK"
   ssh-add -l
   # Se vuoto:
   eval "$(ssh-agent -s)" && ssh-add ~/.ssh/id_ed25519
   ```
4. **Controlla permessi directory progetto**: `ls -ld .` — se mostra `drwxrwxrwx` (world-writable), Ansible sta ignorando `./ansible.cfg`! Correggi con `chmod 0755 .`.

### Scenario 2: `ERROR! couldn't resolve module/action 'community.general.lvol'`
1. **Verifica le collections installate e il `collections_path`**:
   ```bash
   ansible-galaxy collection list
   ansible-config dump --only-changed | grep COLLECTIONS_PATHS
   ```
2. **Se usi `ansible-navigator` con EE**: controlla quali collections vede l'EE (potrebbero essere diverse da quelle sull'host!):
   ```bash
   ansible-navigator collections -m stdout
   ```
3. **Correggi**: installa la collection dentro `./collections` (montata automaticamente nell'EE) e assicurati che `ansible.cfg` contenga `collections_path = ./collections:/usr/share/ansible/collections`.

### Scenario 3: `ERROR! Decryption failed (no vault secrets were found that could decrypt)`
1. **Controlla l'header del file cifrato**:
   ```bash
   head -n 1 locker.yml
   # Se e' $ANSIBLE_VAULT;1.2;AES256;prod -> richiede --vault-id prod@<file> (o password corretta)
   ```
2. **Verifica i permessi e i caratteri invisibili del file password**:
   ```bash
   ls -l secret.txt          # Deve essere -rw------- (0600), MAI +x!
   cat -A secret.txt         # Controlla che non ci siano spazi extra (es. "password $")
   ```
3. **Testa la decifratura isolata**:
   ```bash
   ansible-vault view --vault-password-file=secret.txt locker.yml
   ```

### Scenario 4: Il Playbook Riporta `changed > 0` al Secondo Run (Non Idempotente)
1. **Esegui con `--diff -vv`** per vedere esattamente quale riga o parametro sta cambiando:
   ```bash
   ansible-playbook site.yml --diff -vv
   ```
2. **Cause più frequenti e fix immediati**:
   - `ansible.builtin.user` con `password_hash('sha512')` senza salt -> aggiungi salt deterministico (`item.name | hash('sha256') | truncate(16, true, '')`).
   - `ansible.builtin.command` / `shell` senza `creates:` / `removes:` / `changed_when:` -> aggiungi `changed_when: false` (se read-only) o `creates: /path/output`.
   - `ansible.builtin.lineinfile` con `regexp:` che non matcha la `line:` inserita -> allinea la regex affinché matchi sia lo stato iniziale che quello finale.
   - `ansible.builtin.file` o `copy` in conflitto con un altro task sullo stesso file (due task che riscrivono lo stesso file con permessi/contenuto diversi!).

### Scenario 5: Apache (`httpd`) Restituisce `403 Forbidden` o Non Si Avvia su Porta Custom (SELinux)
1. **Verifica audit log AVC sul managed node**:
   ```bash
   ansible webservers -m shell -a 'ausearch -m avc -ts recent | tail -n 20' -b
   ```
2. **Caso A — DocumentRoot custom (`/webdev` -> `403 Forbidden`)**:
   ```bash
   ansible webservers -m command -a 'ls -ldZ /webdev /webdev/index.html' -b
   ansible webservers -m command -a 'semanage fcontext -l -C' -b
   ```
   Se il tipo non è `httpd_sys_content_t`, applica `community.general.sefcontext` su `'/webdev(/.*)?'` **seguito da `restorecon -Rv /webdev`**.
3. **Caso B — Porta custom (`8082/tcp` -> `Permission denied: AH00072: make_sock`)**:
   ```bash
   ansible webservers -m command -a 'semanage port -l | grep http_port_t' -b
   ```
   Aggiungi la porta con `community.general.seport`:
   ```yaml
   - name: Consentire porta 8082/tcp a HTTPD in SELinux
     community.general.seport:
       ports: 8082
       proto: tcp
       setype: http_port_t
       state: present
   ```
   E apri anche `8082/tcp` su `ansible.posix.firewalld` con `permanent: true` e `immediate: true`!
