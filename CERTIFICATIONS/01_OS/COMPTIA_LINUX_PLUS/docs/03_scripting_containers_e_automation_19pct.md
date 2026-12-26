# Dominio 3.0 — Scripting, Containers, and Automation (19% dell'Esame XK0-005)

Il Dominio 3.0 vale il **19%** dell'esame CompTIA Linux+ XK0-005 e riflette l'evoluzione moderna del sistemista Linux verso ruoli DevOps/SRE. Copre la programmazione shell **Bash** di livello produttivo, la gestione dei **container** (Docker e Podman), il controllo di versione **Git** e gli strumenti di **Infrastructure as Code (IaC)** e automazione (Ansible, Terraform, Cloud-init, CI/CD).

---

## 3.1 Bash Scripting Avanzato

### Struttura, Shebang, Exit Codes e Modalità Difensiva
Uno script Bash affidabile inizia con lo shebang e le opzioni di sicurezza:
```bash
#!/usr/bin/env bash
set -euo pipefail
# -e (errexit): termina subito se un comando restituisce exit code != 0
# -u (nounset): errore se si referenzia una variabile non definita
# -o pipefail: una pipeline fallisce se QUALSIASI comando nella pipe fallisce (non solo l'ultimo)
# -x (xtrace): attiva il debugging stampando ogni comando espanso (utile con bash -x script.sh)
```
- **Exit Code (`$?`)**: `0` significa successo; `1–255` indica errore (`126` permesso negato / non eseguibile, `127` comando non trovato, `130` interrotto con `Ctrl+C`).
- **Variabili speciali**:
  - `$0`: nome dello script; `$1..$9`, `${10}`: parametri posizionali.
  - `$#`: numero di argomenti passati.
  - `"$@"`: tutti gli argomenti preservando gli spazi individuali (preferire sempre `"$@"` rispetto a `$*`).
  - `$$`: PID della shell corrente; `$!`: PID dell'ultimo processo avviato in background.

### Quoting, Espansioni e Array
- **Single quotes (`'...'`)**: testo letterale, nessuna espansione (`'$USER'` stampa `$USER`).
- **Double quotes (`"..."`)**: preserva gli spazi (evita word splitting) ma espande `$VAR`, `$(cmd)` e `$((expr))`.
- **Command substitution**: `$(date +%F)` (preferito al legacy `` `date +%F` `` perché annidabile).
- **Arithmetic expansion**: `count=$((count + 1))`.
- **Array indicizzati e associativi**:
  ```bash
  servers=("web01" "web02" "db01")
  echo "Primo: ${servers[0]}, Totale: ${#servers[@]}"
  for s in "${servers[@]}"; do echo "Checking $s"; done

  declare -A ports=([http]=80 [https]=443 [ssh]=22)
  echo "HTTPS port: ${ports[https]}"
  ```

### Test Condizionali (`[ ]` vs `[[ ]]`), `if/elif/case` e Cicli
- `[ ... ]` (POSIX `test`): richiede quoting rigoroso e `-a`/`-o`.
- `[[ ... ]]` (Bash extended test): più sicuro, supporta `&&`, `||`, pattern matching (`== *.log`) e regex (`=~ ^[0-9]+$`) senza word splitting.

| Categoria | Operatori Principali | Significato |
| :--- | :--- | :--- |
| **File** | `-e`, `-f`, `-d`, `-L`, `-r`, `-w`, `-x`, `-s` | Esiste, file regolare, directory, symlink, leggibile, scrivibile, eseguibile, non vuoto (`> 0 byte`) |
| **Stringhe** | `-z "$s"`, `-n "$s"`, `==`, `!=` | Vuota, non vuota, uguale, diversa |
| **Interi** | `-eq`, `-ne`, `-gt`, `-ge`, `-lt`, `-le` | `=`, `!=`, `>`, `>=`, `<`, `<=` (NON usare `>` per numeri in `[ ]`!) |

```bash
# Esempio combinato: if/elif, case, cicli, funzioni e getopts
#!/usr/bin/env bash
set -euo pipefail

log_msg() {
    local level="$1"
    local msg="$2"
    printf '[%s] [%s] %s\n' "$(date '+%F %T')" "$level" "$msg" >&2
}

ACTION="status"
while getopts ":a:h" opt; do
    case "$opt" in
        a) ACTION="$OPTARG" ;;
        h) echo "Uso: $0 -a <start|stop|status>"; exit 0 ;;
        \?) log_msg "ERROR" "Opzione non valida: -$OPTARG"; exit 2 ;;
    esac
done

case "$ACTION" in
    start|stop) log_msg "INFO" "Esecuzione azione: $ACTION" ;;
    status)     log_msg "INFO" "Controllo stato servizio" ;;
    *)          log_msg "ERROR" "Azione sconosciuta: $ACTION"; exit 1 ;;
esac
```
- **Ciclo `while read`** sicuro per leggere file riga per riga:
  ```bash
  while IFS=: read -r user _ uid gid _ home shell; do
      [[ "$uid" -ge 1000 && "$shell" != *nologin ]] && echo "$user ($uid) -> $home"
  done < /etc/passwd
  ```

### Redirezioni I/O, Pipe e Elaborazione Testo (`grep`, `sed`, `awk`, `cut`, `tr`, `xargs`)
- **File Descriptors**: `0` (`stdin`), `1` (`stdout`), `2` (`stderr`).
  - `cmd > out.log 2>&1` (oppure `cmd &> out.log` in Bash): redirige sia stdout che stderr nello stesso file. **Attenzione all'ordine**: `cmd 2>&1 > out.log` manda stderr al vecchio stdout (terminale) e poi stdout al file!
  - `cmd 2>/dev/null`: scarta gli errori.
  - `cmd | tee output.log`: stampa su stdout **e** salva contemporaneamente su file (`tee -a` in append).
  - Here-document (`<<'EOF'`): passa blocchi multilinea a `stdin` (quotare `'EOF'` disabilita l'espansione variabili).
- **Text Processing Toolkit**:
  - **`grep`**: `-E` (regex estese), `-i` (case-insensitive), `-v` (inverti match), `-r` (ricorsivo), `-c` (conteggio), `-o` (solo match).
    ```bash
    grep -Ei "error|crit|fail" /var/log/syslog | grep -v "ignored"
    ```
  - **`sed`** (Stream Editor):
    ```bash
    sed -i.bak 's/^PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
    sed -n '10,20p' /var/log/messages          # Stampa solo righe 10..20
    sed '/^#/d; /^$/d' /etc/sysctl.conf        # Rimuove commenti e righe vuote
    ```
  - **`awk`** (elaborazione colonnare e aggregazioni):
    ```bash
    # Stampa username e shell degli utenti con UID >= 1000
    awk -F: '$3 >= 1000 {print $1, $7}' /etc/passwd
    # Somma i byte trasferiti nella colonna 10 di un access log Nginx
    awk '{sum += $10} END {print "Totale MB:", sum/1048576}' /var/log/nginx/access.log
    ```
  - **`cut` / `tr` / `sort` / `uniq`**:
    ```bash
    # Top 5 IP per numero di richieste in un log
    cut -d' ' -f1 /var/log/nginx/access.log | sort | uniq -c | sort -nr | head -n 5
    echo "hello world" | tr '[:lower:]' '[:upper:]'
    ```

---

## 3.2 Container Management (Docker & Podman)

I container isolano i processi condividendo il **kernel dell'host** tramite due primitive Linux:
- **Namespaces** (isolamento visibilità): `pid` (processi), `net` (interfacce/porte), `mnt` (filesystem), `ipc`, `uts` (hostname), `user` (UID/GID mapping).
- **cgroups v2** (Control Groups): limitazione e accounting delle risorse (CPU, RAM, I/O).

### Docker vs Podman (Architettura a Confronto)
| Caratteristica | Docker | Podman (RHEL / Red Hat ecosystem) |
| :--- | :--- | :--- |
| **Architettura** | Client-Server con demone persistente `dockerd` (di default eseguito come `root`) | **Daemonless** (modello fork/exec diretto via `conmon` + `crun`/`runc`) |
| **Rootless** | Supportato con configurazione extra | **Rootless nativo out-of-the-box** (maggiore sicurezza) |
| **Pod nativi** | No (usa Docker Compose) | **Sì** (`podman pod create`), compatibile con YAML Kubernetes (`podman generate kube`) |
| **Integrazione Systemd** | Gestito dal demone Docker (`--restart=always`) | Integrazione nativa tramite **Quadlet** o `podman generate systemd` |
| **Compatibilità CLI & OCI** | Immagini OCI / `Dockerfile` | CLI drop-in compatibile (`alias docker=podman`), supporta `Containerfile` e `Dockerfile` |

### `Dockerfile` / `Containerfile` Best Practice (Multi-Stage Build)
```dockerfile
# Stage 1: Build
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: Runtime minimale e non-root
FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY app.py .
RUN useradd -r -u 1001 appuser
USER appuser
EXPOSE 8080
ENV APP_ENV=production
ENTRYPOINT ["python3"]
CMD ["app.py"]
```
- **`COPY` vs `ADD`**: preferire `COPY`; `ADD` estrae automaticamente archivi `.tar` locali e può scaricare URL (comportamento spesso indesiderato).
- **`ENTRYPOINT` vs `CMD`**: `ENTRYPOINT` definisce l'eseguibile fisso del container; `CMD` fornisce argomenti di default sovrascrivibili da CLI (`docker run img custom_arg`).

### Comandi Operativi Container, Volumi e Reti
```bash
# Build, Tag, Login e Push verso un registro
podman build -t registry.corp.local/apps/api:1.0 .
podman login registry.corp.local
podman push registry.corp.local/apps/api:1.0

# Run con porta, env, limiti risorse e volume persistente
podman run -d --name api-prod \
  -p 8080:8080 \
  --memory=512m --cpus=1 \
  -v api_data:/var/lib/app \
  -v /srv/config:/etc/app:ro,Z \
  registry.corp.local/apps/api:1.0
# Nota SELinux su Podman/Docker: :Z etichetta il bind mount per uso esclusivo del container; :z condiviso tra container!

# Diagnostica e ispezione
podman ps -a
podman logs -f --tail 50 api-prod
podman exec -it api-prod /bin/sh
podman inspect api-prod
```
- **Storage persistente**:
  - **Named Volume** (`-v api_data:/data`): gestito dal container engine, portabile, ideale per database.
  - **Bind Mount** (`-v /host/dir:/container/dir`): mappa una directory specifica dell'host (attenzione a permessi UID e flag SELinux `:Z`/`:z`).
  - **tmpfs Mount** (`--tmpfs /run/secrets`): solo in RAM, mai scritto su disco.
- **Networking Container**:
  - `bridge` (default): rete virtuale NAT isolata sull'host. **Attenzione d'esame**: sulla rete `bridge` predefinita di Docker (`docker0`) i container **non** si risolvono per nome DNS (solo per IP); creando una **user-defined bridge** (`docker network create app-net`) viene abilitato il DNS interno automatico!
  - `host`: il container condivide lo stack di rete dell'host (nessun NAT, prestazioni massime, nessun isolamento porte).
  - `none`: nessuna interfaccia di rete (solo `lo`).
  - `overlay`: rete multi-host (Docker Swarm / orchestratori).
- **Cleanup sicuro negli script Bash con `trap`**:
  ```bash
  TMPDIR="$(mktemp -d)"
  trap 'rm -rf "$TMPDIR"' EXIT INT TERM
  ```
- **Segreti in Ansible (`ansible-vault`)**: cifra credenziali/variabili con `ansible-vault create secrets.yml` ed esegue con `ansible-playbook site.yml --ask-vault-pass`. *(Per esempi completi di Podman Quadlet e `#cloud-config` Cloud-init, vedi [Deep Dive Tecnico](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)).*
- **Orchestrazione (Docker Compose & Kubernetes)**:
  - **Compose** (`compose.yaml`): definisce stack multi-container su un singolo host (`docker compose up -d`).
  - **Kubernetes**: orchestrazione cluster multi-nodo; componenti chiave: **Control Plane** (`kube-apiserver`, `etcd`, `kube-scheduler`, `kube-controller-manager`) e **Worker Nodes** (`kubelet`, `kube-proxy`, container runtime `containerd`/`CRI-O`). Oggetti base: **Pod**, **Deployment** (replica + rolling update), **Service** (ClusterIP/NodePort/LoadBalancer), **Ingress**, **PersistentVolume**.

---

## 3.3 Controllo di Versione con Git

```mermaid
flowchart LR
    WD["Working Directory"] -->|"git add"| STG["Staging Area (Index)"]
    STG -->|"git commit"| LREPO["Local Repository (.git)"]
    LREPO -->|"git push"| RREPO["Remote Repository (origin)"]
    RREPO -->|"git fetch"| LREPO
    RREPO -->|"git pull (fetch + merge)"| WD
```

### Comandi Git Essenziali per XK0-005
```bash
git clone https://git.corp.local/infra/scripts.git
git status
git diff                         # Modifiche non staged; git diff --staged per modifiche staged
git add -p                       # Staging interattivo per hunk
git commit -m "fix: handle empty mount point in backup script"
git log --oneline --graph --all

# Branching, Merging e Rebasing
git switch -c feat/lvm-check     # Crea e passa al nuovo branch (equivalente moderno di checkout -b)
git switch main
git merge feat/lvm-check         # Unisce mantenendo la storia (crea merge commit se divergenza)
git rebase main                  # Riapplica i commit del branch corrente in cima a main (storia lineare!)

# Operazioni avanzate
git stash push -m "wip"          # Salva modifiche locali sporche temporaneamente; git stash pop
git cherry-pick <commit-hash>    # Applica un singolo commit specifico sul branch corrente
git revert <commit-hash>         # Crea un NUOVO commit che annulla il precedente (sicuro su branch condivisi!)
git reset --soft HEAD~1          # Annulla ultimo commit lasciando modifiche in staging (--hard le distrugge!)
```
- **`.gitignore`**: esclude file temporanei, log, chiavi private (`*.key`, `.env`, `build/`). Attenzione: `.gitignore` non ha effetto sui file già tracciati (serve prima `git rm --cached <file>`).
- **Risoluzione conflitti di merge**: Git inserisce marcatori `<<<<<<< HEAD`, `=======`, `>>>>>>> branch`. Si edita il file scegliendo il codice corretto, si rimuovono i marcatori, poi `git add <file>` e `git commit`.

---

## 3.4 Infrastructure as Code (IaC), Automazione e CI/CD

### Ansible (Configuration Management Agentless)
Ansible è **agentless** (usa SSH + Python sui nodi gestiti), **dichiarativo** e **idempotente** (eseguire più volte lo stesso playbook produce sempre lo stesso stato finale senza duplicare modifiche).
- **Inventory** (`inventory.ini`):
  ```ini
  [webservers]
  web01.corp.local ansible_user=admin
  web02.corp.local ansible_user=admin
  ```
- **Playbook** (`site.yml`):
  ```yaml
  ---
  - name: Configura Web Server Nginx
    hosts: webservers
    become: true
    vars:
      http_port: 80
    tasks:
      - name: Installa Nginx
        ansible.builtin.package:
          name: nginx
          state: present

      - name: Deploy configurazione da template Jinja2
        ansible.builtin.template:
          src: nginx.conf.j2
          dest: /etc/nginx/nginx.conf
          mode: '0644'
        notify: Reload Nginx

      - name: Assicura servizio avviato e abilitato
        ansible.builtin.service:
          name: nginx
          state: started
          enabled: true

    handlers:
      - name: Reload Nginx
        ansible.builtin.service:
          name: nginx
          state: reloaded
  ```
- Esecuzione: `ansible-playbook -i inventory.ini site.yml --check --diff` (dry-run con diff!). Comando ad-hoc: `ansible webservers -i inventory.ini -m ping`.

### Terraform, Cloud-init e Pipeline CI/CD
- **Terraform (Provisioning IaC)**: crea e gestisce l'infrastruttura cloud/virtuale (VM, VPC, dischi, load balancer) in linguaggio HCL (`.tf`) tracciando lo stato reale in `terraform.tfstate`. Workflow: `terraform init` -> `terraform plan` -> `terraform apply` -> `terraform destroy`.
  - **Differenza chiave d'esame**: **Terraform** fa *provisioning dell'infrastruttura* (crea le VM/reti); **Ansible** fa *configuration management* (configura OS, pacchetti e servizi dentro le VM).
- **Cloud-init**: standard de-facto per il bootstrap iniziale di istanze cloud (AWS, Azure, GCP, OpenStack, KVM). Legge YAML `user-data` (`#cloud-config`) al primo avvio per creare utenti, iniettare chiavi SSH, installare pacchetti e formattare dischi.
- **CI/CD (Continuous Integration / Continuous Delivery & Deployment)**:
  - **CI**: ad ogni commit/PR esegue automaticamente lint, build, unit test e scan di sicurezza.
  - **CD (Delivery vs Deployment)**: *Delivery* prepara l'artefatto pronto per il rilascio (approvazione manuale in produzione); *Deployment* rilascia automaticamente in produzione al superamento di tutti i test.
  - **Infrastruttura Immutabile**: invece di patchare server live, si costruisce una nuova immagine (es. con Packer o Dockerfile) e si sostituiscono le istanze (Blue/Green o Canary deployment).

---

## 3.5 Trappole d'Esame XK0-005 (Dominio 3.0)

> [!WARNING]
> **Trappola 1 — Confronti numerici vs lessicografici in Bash**:
> Scrivere `[ "$a" > "$b" ]` **NON confronta due numeri**: `>` è un operatore di redirezione che crea un file chiamato `$b`! Per i numeri usare sempre `-gt`, `-lt`, `-eq`, `-ne`, `-ge`, `-le` (oppure `(( a > b ))`).

> [!WARNING]
> **Trappola 2 — `git revert` vs `git reset --hard` su branch condivisi**:
> Se un commit errato è già stato pushato su `main` (condiviso col team), la soluzione corretta è **`git revert <hash>`**, MAI `git reset --hard` + force push, perché `revert` preserva la storia condivisa.

> [!WARNING]
> **Trappola 3 — Bind mount container e SELinux**:
> Se un container Podman/Docker su RHEL/Rocky riceve `Permission denied` accedendo a un bind mount host nonostante i permessi `755`/`777`, manca il suffisso SELinux **`:Z`** (privato) o **`:z`** (condiviso) nell'opzione `-v`.

> [!WARNING]
> **Trappola 4 — Ordine redirezione stderr/stdout**:
> `cmd > file.log 2>&1` redirige entrambi in `file.log`. `cmd 2>&1 > file.log` **NON** cattura stderr in `file.log` (stderr rimane sul terminale).

> [!WARNING]
> **Trappola 5 — `git pull` vs `git fetch`**:
> `git fetch` scarica i metadati remoti **senza** modificare la working directory; `git pull` equivale a `git fetch` + `git merge` (o `rebase`) immediato.
