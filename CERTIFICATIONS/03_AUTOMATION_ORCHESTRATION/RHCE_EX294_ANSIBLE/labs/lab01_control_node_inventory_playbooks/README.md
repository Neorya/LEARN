# Lab 01 — Control Node, Inventory Multi-Gruppo, `ansible.cfg`, Ad-Hoc e Playbook con Facts & Handlers

**Obiettivo**: costruire in locale (usando Docker o Podman con container Rocky/AlmaLinux 9 o Ubuntu/SSH, oppure VM Linux) un mini-cluster composto da 1 Control Node e 3 Managed Nodes (`node1`, `node2`, `node3`), configurare `ansible.cfg`, l'inventory statico multi-gruppo, testare comandi ad-hoc ed eseguire un playbook multi-play con `facts`, `custom facts`, `when`, `register` e `handlers`.

---

## Prerequisiti
- `ansible-core` (o `ansible-navigator`) installato sulla tua macchina Linux (Control Node).
- Docker o Podman (per lanciare i 3 managed nodes leggeri) **oppure** 3 VM RHEL 9 / Rocky Linux 9 / AlmaLinux 9.

---

## Passo 1 — Avviare l'ambiente di laboratorio (Docker/Podman)

Se non hai già 3 VM Linux, puoi avviare 3 container SSH-ready su una rete dedicata (es. usando un'immagine Rocky Linux 9 o costruendone una minimale con `openssh-server`, `python3` e `sudo`):

```bash
mkdir -p ~/ex294_lab01 && cd ~/ex294_lab01

cat << 'EOF' > Dockerfile.node
FROM rockylinux:9
RUN dnf install -y openssh-server python3 sudo procps-ng iproute && \
    ssh-keygen -A && \
    useradd -m -s /bin/bash devops && \
    echo 'devops:devops' | chpasswd && \
    echo 'devops ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/devops && \
    chmod 0440 /etc/sudoers.d/devops
EXPOSE 22
CMD ["/usr/sbin/sshd", "-D"]
EOF

docker build -t ex294-node:9 -f Dockerfile.node .
docker network create ex294net || true

for i in 1 2 3; do
  docker run -d --name node${i} --hostname node${i}.lab.local \
    --network ex294net -p 220${i}:22 ex294-node:9
done
```

---

## Passo 2 — Generare la Chiave SSH e Distribuirla sui Nodi

```bash
ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519_ex294

for i in 1 2 3; do
  ssh-copy-id -i ~/.ssh/id_ed25519_ex294.pub -p 220${i} -o StrictHostKeyChecking=no devops@127.0.0.1
done
```
*(Inserisci la password `devops` quando richiesta).*

---

## Passo 3 — Configurare `ansible.cfg` e `inventory`

Crea `ansible.cfg` nella directory `~/ex294_lab01`:
```ini
[defaults]
inventory = ./inventory
remote_user = devops
private_key_file = ~/.ssh/id_ed25519_ex294
host_key_checking = False
forks = 5

[privilege_escalation]
become = True
become_method = sudo
become_user = root
become_ask_pass = False
```

Crea `inventory` (notando le porte mappate per i container locali; su VM reali puoi omettere `ansible_host` e `ansible_port`):
```ini
[dev]
node1.lab.local ansible_host=127.0.0.1 ansible_port=2201

[test]
node2.lab.local ansible_host=127.0.0.1 ansible_port=2202

[prod]
node3.lab.local ansible_host=127.0.0.1 ansible_port=2203

[webservers:children]
prod
```

---

## Passo 4 — Verificare Inventory e Comandi Ad-Hoc

```bash
# 1. Verifica che Ansible stia usando ./ansible.cfg
ansible --version | grep "config file"

# 2. Ispeziona l'albero dei gruppi
ansible-inventory --graph

# 3. Testa connettività e privilege escalation
ansible all -m ping
ansible all -m command -a 'id' -b
ansible 'dev:prod' --list-hosts
```

---

## Passo 5 — Creare Custom Facts e un Playbook con Handlers

Crea `lab01_playbook.yml`:
```yaml
---
- name: Play 1 — Distribuire Custom Facts e configurare banner per gruppo
  hosts: all
  become: true
  tasks:
    - name: Creare directory /etc/ansible/facts.d
      ansible.builtin.file:
        path: /etc/ansible/facts.d
        state: directory
        mode: '0755'

    - name: Creare custom fact custom.fact
      ansible.builtin.copy:
        dest: /etc/ansible/facts.d/custom.fact
        mode: '0644'
        content: |
          [env]
          tier={{ group_names[0] }}
      notify: Rileggere facts

    - name: Forzare esecuzione handler prima di leggere il custom fact
      ansible.builtin.meta: flush_handlers

    - name: Mostrare il custom fact appena letto
      ansible.builtin.debug:
        msg: "Host {{ ansible_facts['hostname'] }} -> tier={{ ansible_facts['ansible_local']['custom']['env']['tier'] }}"

    - name: Configurare /etc/motd condizionale
      ansible.builtin.copy:
        dest: /etc/motd
        content: "Ambiente: {{ ansible_facts['ansible_local']['custom']['env']['tier'] | upper }}\n"
        mode: '0644'

  handlers:
    - name: Rileggere facts
      ansible.builtin.setup:
        filter: ansible_local
```

---

## Passo 6 — Eseguire e Verificare l'Idempotenza

```bash
ansible-playbook lab01_playbook.yml --syntax-check
ansible-playbook lab01_playbook.yml
# Seconda esecuzione: verificare che changed=0 su tutti i nodi!
ansible-playbook lab01_playbook.yml

# Verifica dello stato sui managed nodes
ansible all -m command -a 'cat /etc/motd'
```

---

## Pulizia (Opzionale)
```bash
docker rm -f node1 node2 node3
docker network rm ex294net
```
