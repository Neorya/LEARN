# Lab 03 — Storage & LVM con `block`/`rescue`, SELinux, Firewalld e Verifica Idempotenza

**Obiettivo**: automatizzare i task di sistema più complessi e ad alto punteggio dell'esame EX294: creazione di Volume Group e Logical Volume con gestione fallback tramite `block`/`rescue`/`always`, mount persistente in `/etc/fstab`, configurazione persistente di SELinux (`sefcontext` + `restorecon` + `seboolean`) e regole `firewalld`.

---

## Prerequisiti
- **Consigliato**: 2 VM Linux (RHEL 9 / Rocky Linux 9 / AlmaLinux 9) con un disco secondario `/dev/vdb` (o `/dev/sdb`) di dimensioni diverse (es. `node1` con disco da 2 GB, `node2` con disco da 1 GB, e opzionalmente `node3` senza disco secondario) per testare tutti e 3 i rami del playbook LVM!
- *(Nota: i container Docker/Podman standard non supportano `systemd` completo per `firewalld`, SELinux kernel o block device LVM senza modalità `--privileged` e loop device; per questo lab una VM locale con KVM/libvirt, Vagrant o VirtualBox è l'ambiente ideale).*
- Collections `ansible.posix` e `community.general` installate (dal Lab 02).

---

## Passo 1 — Creare un Disco Loopback di Test (se hai una sola VM senza disco secondario)

Se la tua VM non ha un disco extra `/dev/vdb`, puoi simulare un Volume Group `research` da 1 GB usando un loop device temporaneo (su `node2`):
```bash
# Sul managed node di test (come root):
dd if=/dev/zero of=/var/tmp/disk_test.img bs=1M count=1024
losetup -fP /var/tmp/disk_test.img
LOOPDEV=$(losetup -j /var/tmp/disk_test.img | cut -d: -f1)
pvcreate "$LOOPDEV"
vgcreate research "$LOOPDEV"
vgs
```
*(In questo modo `research` avrà ~1020 MiB: il tentativo da 1500 MiB fallirà e innescherà il ramo `rescue` da 800 MiB!)*

---

## Passo 2 — Playbook Storage LVM con `block`/`rescue`/`always` (`storage_lab.yml`)

Crea `storage_lab.yml`:
```yaml
---
- name: Automazione LVM con fallback 1500m -> 800m e mount persistente
  hosts: all
  become: true
  tasks:
    - name: Avvisare se il VG research non esiste
      ansible.builtin.debug:
        msg: "Volume group does not exist"
      when: "'research' not in ansible_facts['lvm']['vgs']"

    - name: Gestire LV data quando il VG research è presente
      when: "'research' in ansible_facts['lvm']['vgs']"
      block:
        - name: Tentare creazione LV data da 1500m
          community.general.lvol:
            vg: research
            lv: data
            size: 1500m
            state: present
      rescue:
        - name: Segnalare spazio insufficiente
          ansible.builtin.debug:
            msg: "Could not create logical volume of that size"

        - name: Creare LV data da 800m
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

Esegui e verifica:
```bash
ansible-playbook storage_lab.yml
ansible all -m command -a 'lvs'
ansible all -m command -a 'df -h /mnt/data'
ansible all -m command -a 'grep /mnt/data /etc/fstab'
```

---

## Passo 3 — Playbook SELinux e Firewalld (`security_lab.yml`)

Crea `security_lab.yml`:
```yaml
---
- name: Configurare SELinux (fcontext + restorecon + boolean) e Firewalld
  hosts: webservers
  become: true
  tasks:
    - name: Installare pacchetti SELinux, httpd e firewalld
      ansible.builtin.dnf:
        name:
          - policycoreutils-python-utils
          - python3-libselinux
          - httpd
          - firewalld
        state: present

    - name: Avviare e abilitare firewalld e httpd
      ansible.builtin.systemd:
        name: "{{ item }}"
        state: started
        enabled: true
      loop:
        - firewalld
        - httpd

    - name: Impostare SELinux enforcing
      ansible.posix.selinux:
        policy: targeted
        state: enforcing

    - name: Abilitare booleano httpd_can_network_connect
      ansible.posix.seboolean:
        name: httpd_can_network_connect
        state: true
        persistent: true

    - name: Creare directory custom /webcustom
      ansible.builtin.file:
        path: /webcustom
        state: directory
        mode: '0755'

    - name: Impostare fcontext persistente httpd_sys_content_t su /webcustom
      community.general.sefcontext:
        target: '/webcustom(/.*)?'
        setype: httpd_sys_content_t
        state: present
      register: fctx_res

    - name: Applicare restorecon se fcontext è cambiato
      ansible.builtin.command: restorecon -Rv /webcustom
      when: fctx_res.changed

    - name: Aprire servizi http, https e porta 8080/tcp su firewalld
      ansible.posix.firewalld:
        service: "{{ item }}"
        permanent: true
        immediate: true
        state: enabled
      loop:
        - http
        - https

    - name: Aprire porta 8080/tcp su firewalld
      ansible.posix.firewalld:
        port: 8080/tcp
        permanent: true
        immediate: true
        state: enabled
```

---

## Passo 4 — Verifica Finale di Idempotenza e Persistenza

```bash
# 1. Prima esecuzione
ansible-playbook security_lab.yml

# 2. Seconda esecuzione -> deve riportare changed=0!
ansible-playbook security_lab.yml

# 3. Verifica reale sui managed nodes
ansible webservers -m command -a 'getenforce'
ansible webservers -m command -a 'getsebool httpd_can_network_connect'
ansible webservers -m command -a 'ls -Zd /webcustom'
ansible webservers -m command -a 'semanage fcontext -l -C'
ansible webservers -m command -a 'firewall-cmd --list-all'
ansible webservers -m command -a 'firewall-cmd --list-all --permanent'
```

---

## Checklist di Verifica (Criteri di Valutazione EX294)

- [ ] Sul nodo privo del VG `research`, `storage_lab.yml` stampa `"Volume group does not exist"` e non tenta `filesystem` o `mount` (`failed=0`).
- [ ] Sul nodo con VG `research` da ~1 GiB, `storage_lab.yml` entra in `rescue`, stampa `"Could not create logical volume of that size"`, crea `/dev/research/data` da `800m`, lo formatta `ext4` e lo monta su `/mnt/data`.
- [ ] `/etc/fstab` contiene una riga valida per `/mnt/data` (verifica con `mount -a` senza errori).
- [ ] `getenforce` restituisce `Enforcing` e `getsebool httpd_can_network_connect` restituisce `on` (persistente in `semanage boolean -l -C`).
- [ ] `ls -Zd /webcustom` mostra `httpd_sys_content_t` e `semanage fcontext -l -C` elenca `/webcustom(/.*)?`.
- [ ] `firewall-cmd --list-all --permanent` mostra `http`, `https` e `8080/tcp` (e sono attivi anche a runtime senza `--permanent`).
- [ ] Rieseguendo `security_lab.yml` una seconda volta, `PLAY RECAP` mostra `changed=0` e `failed=0`.
