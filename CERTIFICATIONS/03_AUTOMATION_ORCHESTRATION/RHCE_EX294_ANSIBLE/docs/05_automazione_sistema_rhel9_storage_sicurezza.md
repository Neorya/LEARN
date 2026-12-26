# Capitolo 05 — Automazione di Sistema RHEL 9: Pacchetti, Utenti, Servizi, Storage/LVM, SELinux e Firewalld

Questo capitolo rappresenta il cuore operativo dell'esame EX294 (~30% del punteggio): automatizzare in modo **idempotente** e **persistente al reboot** tutte le attività di amministrazione di sistema su **RHEL 9**.

---

## 1. Gestione Pacchetti e Repository (`dnf`, `yum_repository`, `rpm_key`, `rhsm_repository`)

### 1.1 Configurare Repository YUM/DNF (`ansible.builtin.yum_repository`)
Uno dei primissimi task d'esame consiste nello scrivere uno script o playbook per configurare i repository `BaseOS` e `AppStream` su tutti i managed nodes.

```yaml
---
- name: Configurare repository BaseOS e AppStream su tutti i nodi
  hosts: all
  become: true
  tasks:
    - name: Importare chiave GPG Red Hat (se richiesta)
      ansible.builtin.rpm_key:
        state: present
        key: http://content.example.com/rhel9/RPM-GPG-KEY-redhat-release

    - name: Configurare repository BaseOS
      ansible.builtin.yum_repository:
        name: EX294_BASE
        description: EX294 base software
        file: ex294_repos
        baseurl: http://content.example.com/rhel9/BaseOS
        gpgcheck: true
        gpgkey: http://content.example.com/rhel9/RPM-GPG-KEY-redhat-release
        enabled: true

    - name: Configurare repository AppStream
      ansible.builtin.yum_repository:
        name: EX294_STREAM
        description: EX294 stream software
        file: ex294_repos
        baseurl: http://content.example.com/rhel9/AppStream
        gpgcheck: true
        gpgkey: http://content.example.com/rhel9/RPM-GPG-KEY-redhat-release
        enabled: true
```
*(Nota: specificando `file: ex294_repos`, entrambi i repo finiscono nello stesso file `/etc/yum.repos.d/ex294_repos.repo`.)*

### 1.2 Gestione Pacchetti e Gruppi RPM (`ansible.builtin.dnf`)
```yaml
- name: Installare pacchetti su dev, test, prod
  ansible.builtin.dnf:
    name:
      - php
      - mariadb
    state: present
  when: inventory_hostname in groups['dev'] or inventory_hostname in groups['test'] or inventory_hostname in groups['prod']

- name: Installare il gruppo 'RPM Development Tools' su dev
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

### 1.3 Repository Red Hat Subscription Manager (`community.general.rhsm_repository`)
```yaml
- name: Abilitare repository RHSM su sistemi registrati
  community.general.rhsm_repository:
    name:
      - rhel-9-for-x86_64-baseos-rpms
      - rhel-9-for-x86_64-appstream-rpms
    state: enabled
```

---

## 2. Gestione Utenti, Gruppi e Password Hashate

Pattern classico EX294: hai un file `user_list.yml` con una lista di utenti (`name`, `job`, `uid`, `password_expire_max`, ecc.) e un file cifrato con Vault `locker.yml` contenente `pw_developer` e `pw_manager`. Devi:
- Creare il gruppo `opsdev` (o `devops`) sui nodi `dev` e `test`, e creare gli utenti con `job == 'developer'` su quei nodi usando `pw_developer` hashata SHA-512.
- Creare il gruppo `opsmgr` sui nodi `prod`, e creare gli utenti con `job == 'manager'` su `prod` usando `pw_manager`.

```yaml
---
- name: Gestione utenti e gruppi da file variabili e Vault
  hosts: dev,test,prod
  become: true
  vars_files:
    - user_list.yml
    - locker.yml
  tasks:
    - name: Creare gruppo devops su dev e test
      ansible.builtin.group:
        name: devops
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
        groups: devops
        append: true
        shell: /bin/bash
        password: "{{ pw_developer | password_hash('sha512', item.name | hash('sha256') | truncate(16, true, '')) }}"
        password_expire_max: "{{ item.password_expire_max | default(omit) }}"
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

> **Dettagli d'oro sul modulo `user`**:
> - **`append: true`**: fondamentale! Senza `append: true`, `groups: devops` **rimuove** l'utente da tutti gli altri gruppi supplementari esistenti.
> - **`omit`**: `uid: "{{ item.uid | default(omit) }}"` dice ad Ansible di non passare affatto il parametro `uid` se `item.uid` non è definito per quell'utente.
> - **`update_password: on_create`**: opzionale se vuoi impostare la password solo alla creazione e non sovrascriverla ai run successivi.
> - **Chiavi SSH**: usa `ansible.posix.authorized_key` con `user:`, `state: present`, `key: "{{ lookup('file', '...') }}"`.

---

## 3. Servizi (`systemd`) e Scheduled Tasks (`cron`, `at`)

### 3.1 Gestione servizi con `ansible.builtin.systemd` (o `ansible.builtin.service`)
```yaml
- name: Ricaricare systemd, avviare e abilitare httpd
  ansible.builtin.systemd:
    name: httpd
    state: started
    enabled: true
    daemon_reload: true
```
- `state: started` / `stopped` / `restarted` / `reloaded`
- `enabled: true` / `false`
- `masked: true` / `false` (impedisce l'avvio anche manuale del servizio)

### 3.2 Task pianificati ricorrenti (`ansible.builtin.cron`)
```yaml
- name: Creare cron job per utente natasha ogni 2 minuti
  ansible.builtin.cron:
    name: "Logger messaggio EX294"
    user: natasha
    minute: "*/2"
    hour: "*"
    day: "*"
    month: "*"
    weekday: "*"
    job: 'logger "EX294 in progress"'
    state: present
```
- **Attenzione**: se ometti `cron_file:`, Ansible scrive nella crontab dell'utente (`/var/spool/cron/natasha`), verificabile con `crontab -l -u natasha`.
- Se specifichi `cron_file: myjob`, Ansible scrive in `/etc/cron.d/myjob` (e in quel caso `user:` è obbligatorio).

### 3.3 Task pianificati one-shot (`ansible.posix.at`)
```yaml
- name: Pianificare comando una tantum tra 10 minuti
  ansible.posix.at:
    command: "logger 'Manutenzione completata'"
    count: 10
    units: minutes
    unique: true
    state: present
```
*(Richiede il pacchetto `at` installato e il servizio `atd` avviato sui managed nodes).*

---

## 4. Storage e LVM Completo via Ansible

Uno dei task a più alto punteggio in EX294 è l'automazione dello storage con partizionamento, LVM, filesystem e mount persistente — spesso con **gestione di errori (`block`/`rescue`)** quando un disco o un Volume Group non esiste o è troppo piccolo.

### 4.1 Pipeline dei 5 moduli Storage
| Fase | Modulo FQCN | Scopo |
| :-: | :--- | :--- |
| 1 | `community.general.parted` | Crea/rimuove partizioni GPT/MBR (es. `/dev/vdb1`) |
| 2 | `community.general.lvg` | Crea/estende Volume Group (es. `research`) e inizializza automaticamente i PV! |
| 3 | `community.general.lvol` | Crea/ridimensiona Logical Volume (es. `data` in `research`) |
| 4 | `community.general.filesystem` | Formatta il device (`xfs`, `ext4`, `swap`) |
| 5 | `ansible.posix.mount` | Crea il mount point, monta subito e scrive `/etc/fstab` (`state: mounted`) |

### 4.2 Esempio completo: Partizione + LVM + Fallback con `block`/`rescue` + Mount

Requisito tipico EX294:
- Su tutti i nodi:
  - Se il VG `research` non esiste, stampa `"Volume group does not exist"`.
  - Se `research` esiste, prova a creare il LV `data` da `1500m`.
  - Se `1500m` non entra, stampa `"Could not create logical volume of that size"` e crea `data` da `800m`.
  - Formatta `/dev/research/data` in `ext4` (o `xfs`) e montalo persistentemente su `/mnt/data`.

```yaml
---
- name: Automazione Storage LVM con fallback robusto
  hosts: all
  become: true
  tasks:
    - name: Verificare assenza del VG research
      ansible.builtin.debug:
        msg: "Volume group does not exist"
      when: "'research' not in ansible_facts['lvm']['vgs']"

    - name: Gestire LV data quando il VG research esiste
      when: "'research' in ansible_facts['lvm']['vgs']"
      block:
        - name: Tentare creazione LV data da 1500 MiB
          community.general.lvol:
            vg: research
            lv: data
            size: 1500m
            state: present
      rescue:
        - name: Avvisare che 1500 MiB non sono disponibili
          ansible.builtin.debug:
            msg: "Could not create logical volume of that size"

        - name: Creare LV data con dimensione di fallback 800 MiB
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

        - name: Montare /dev/research/data su /mnt/data (persistente in /etc/fstab)
          ansible.posix.mount:
            path: /mnt/data
            src: /dev/research/data
            fstype: ext4
            opts: defaults
            state: mounted
```

### 4.3 Esempio creazione Partizione + VG da zero (`parted` + `lvg`)
```yaml
- name: Creare partizione primaria 1 su /dev/vdb (flag LVM)
  community.general.parted:
    device: /dev/vdb
    number: 1
    part_start: 1MiB
    part_end: 2GiB
    flags: [ lvm ]
    state: present
  when: "'vdb' in ansible_facts['devices']"

- name: Creare Volume Group research su /dev/vdb1
  community.general.lvg:
    vg: research
    pvs: /dev/vdb1
    pesize: 4
    state: present
  when: "'vdb' in ansible_facts['devices']"
```

> **Attenzione su `ansible.posix.mount` — `state`**:
> - `state: mounted`: **crea la directory mount point se non esiste**, aggiunge la riga a `/etc/fstab` **e monta subito** il filesystem. (Usa quasi sempre questo!)
> - `state: present`: scrive solo in `/etc/fstab`, **NON** monta il filesystem!
> - `state: absent`: smonta il filesystem, rimuove la riga da `/etc/fstab` e rimuove la directory.

---

## 5. Sicurezza RHEL 9: SELinux e Firewalld

### 5.1 SELinux (`ansible.posix.selinux`, `community.general.sefcontext`, `ansible.posix.seboolean`)

Per gestire SELinux su RHEL 9 assicurati che `python3-libselinux` e `policycoreutils-python-utils` siano installati sui managed nodes.

```yaml
---
- name: Configurazione completa SELinux per webroot custom /webdata
  hosts: webservers
  become: true
  tasks:
    - name: Assicurarsi che i pacchetti SELinux siano installati
      ansible.builtin.dnf:
        name:
          - policycoreutils-python-utils
          - python3-libselinux
        state: present

    - name: Impostare SELinux in modalità enforcing (policy targeted)
      ansible.posix.selinux:
        policy: targeted
        state: enforcing

    - name: Abilitare booleano SELinux in modo persistente
      ansible.posix.seboolean:
        name: httpd_can_network_connect
        state: true
        persistent: true

    - name: Creare directory /webdata
      ansible.builtin.file:
        path: /webdata
        state: directory
        owner: root
        group: root
        mode: '0755'

    - name: Definire regola fcontext persistente per /webdata
      community.general.sefcontext:
        target: '/webdata(/.*)?'
        setype: httpd_sys_content_t
        state: present
      register: fcontext_change

    - name: Applicare il contesto SELinux con restorecon (solo se necessario)
      ansible.builtin.command: restorecon -Rv /webdata
      when: fcontext_change.changed
```

> **CRITICO su `sefcontext`**: il modulo `community.general.sefcontext` aggiorna **solo la policy persistente** (equivalente a `semanage fcontext -a`), **NON** cambia le etichette reali sui file già esistenti! Devi **sempre** eseguire `restorecon -Rv /webdata` dopo `sefcontext` (o impostare `setype: httpd_sys_content_t` anche nel modulo `file` / `copy`).

### 5.2 Firewalld (`ansible.posix.firewalld`)

```yaml
---
- name: Configurazione Firewalld su webservers
  hosts: webservers
  become: true
  tasks:
    - name: Assicurarsi che firewalld sia installato, avviato e abilitato
      ansible.builtin.dnf:
        name: firewalld
        state: present

    - name: Avviare e abilitare firewalld
      ansible.builtin.systemd:
        name: firewalld
        state: started
        enabled: true

    - name: Aprire servizi http e https (permanente + immediato)
      ansible.posix.firewalld:
        service: "{{ item }}"
        zone: public
        permanent: true
        immediate: true
        state: enabled
      loop:
        - http
        - https

    - name: Aprire porta custom 8082/tcp
      ansible.posix.firewalld:
        port: 8082/tcp
        permanent: true
        immediate: true
        state: enabled

    - name: Aggiungere rich rule per subnet di management
      ansible.posix.firewalld:
        rich_rule: 'rule family="ipv4" source address="192.168.56.0/24" service name="cockpit" accept'
        permanent: true
        immediate: true
        state: enabled
```

> **Regola d'oro Firewalld**: imposta **SEMPRE ENTRAMBI** `permanent: true` (sopravvive al reboot) e `immediate: true` (attivo subito senza dover fare `firewall-cmd --reload`)!

---

## 6. Archivi (`community.general.archive` e `ansible.builtin.unarchive`)

```yaml
- name: Comprimere /var/log/httpd in archivio tar.gz sul managed node
  community.general.archive:
    path: /var/log/httpd
    dest: /tmp/httpd_logs.tar.gz
    format: gz

- name: Estrarre un archivio locale dal Control Node sul Managed Node
  ansible.builtin.unarchive:
    src: files/webapp.tar.gz
    dest: /var/www/html
    remote_src: false   # Default: copia dal Control Node e poi estrae

- name: Estrarre un archivio da URL HTTP o già presente sul Managed Node
  ansible.builtin.unarchive:
    src: http://content.example.com/materials/webapp.tar.gz
    dest: /var/www/html
    remote_src: true    # Obbligatorio per URL o path già sul Managed Node!
```

---

## 7. Strategie di Verifica Idempotenza in Esame

Al termine di ogni playbook, segui sistematicamente questa checklist di verifica:
1. **Riesegui il playbook una seconda volta**:
   ```bash
   ansible-playbook site.yml
   ```
   Controlla il riepilogo `PLAY RECAP`: tutti gli host devono avere `failed=0`, `unreachable=0`, e idealmente `changed=0` (se un task è `changed` al secondo run, indaga subito: es. `password_hash` senza salt, `command` senza `changed_when` / `creates:`, o `lineinfile` con regex errata).
2. **Verifica lo stato reale sui managed nodes con comandi ad-hoc**:
   ```bash
   ansible all -m command -a 'lsblk -f' -b
   ansible all -m command -a 'df -h /mnt/data' -b
   ansible all -m command -a 'grep /mnt/data /etc/fstab' -b
   ansible webservers -m command -a 'firewall-cmd --list-all' -b
   ansible webservers -m command -a 'ls -Zd /webdata' -b
   ansible all -m command -a 'getenforce' -b
   ansible all -m command -a 'crontab -l -u natasha' -b
   ```

---

## 8. Trappole d'Esame EX294 (Capitolo 05)

1. **`firewalld` senza `permanent: true` o senza `immediate: true`**: se manca `permanent: true`, la regola sparisce al reboot durante la valutazione; se manca `immediate: true`, i test immediati falliscono finché non ricarichi firewalld.
2. **`ansible.posix.mount` con `state: present` invece di `state: mounted`**: `present` aggiorna solo `/etc/fstab` lasciando il filesystem smontato! Usa sempre `state: mounted`.
3. **`sefcontext` senza `restorecon`**: la regola in `semanage fcontext -l -C` c'è, ma i file esistenti mantengono il vecchio contesto finché non esegui `restorecon -Rv`.
4. **Dimenticare `append: true` in `ansible.builtin.user`**: cancella gli altri gruppi supplementari dell'utente (es. toglie `wheel`!).
5. **Dimenticare `remote_src: true` in `unarchive` per URL HTTP**: fallisce cercando il file localmente sul Control Node.
6. **Formattare con `filesystem` su un LV non creato**: metti sempre la verifica condizionale (`when: "'research' in ansible_facts['lvm']['vgs']"`) sull'intero `block/rescue/always`, altrimenti `always` girerebbe anche sugli host privi del VG `research`!
