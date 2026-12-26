# Lab 02 — Automazione Bash (`getopts`), Workflow Git con Risoluzione Conflitti e Containerizzazione (Podman/Docker)

> **Modalità *Learn by Doing***: Questo laboratorio copre integralmente il **Dominio 3.0 (Scripting, Containers, and Automation — 19%)** dell'esame CompTIA Linux+ XK0-005. Scriverai ogni file da zero seguendo le specifiche, gestirai un conflitto Git reale e costruirai un container rootless/non-root con volume persistente.

## Obiettivi di Apprendimento
1. Scrivere uno **script Bash di livello produttivo** con `set -euo pipefail`, parsing opzioni `getopts`, funzioni, logging su `stderr`, backup archivio `tar.gz` e exit code significativi.
2. Applicare un **workflow Git completo**: inizializzazione, `.gitignore`, branching, modifica parallela su due branch, **merge con risoluzione manuale di un conflitto** e verifica della storia.
3. Pacchettizzare una mini-applicazione HTTP in un **container Podman o Docker** tramite `Containerfile`/`Dockerfile` non-root, avviarlo con **volume persistente** e verificare la persistenza dei dati oltre il ciclo di vita del container.

---

## Prerequisiti
- Linux con `bash`, `git`, `tar`, `curl` e `podman` (o `docker`).
- Crea una directory di lavoro pulita:
  ```bash
  mkdir -p ~/linuxplus_lab02 && cd ~/linuxplus_lab02
  ```

---

## Parte 1 — Script Bash di Audit e Backup con `getopts`

### Passo 1.1: Specifiche dello Script `sys_backup.sh`
Crea un file `sys_backup.sh` che accetti le seguenti opzioni tramite `getopts`:
- `-s <dir>`: directory sorgente da archiviare (obbligatoria).
- `-d <dir>`: directory di destinazione per l'archivio `.tar.gz` (default: `/tmp/backups`).
- `-h`: stampa il messaggio di aiuto ed esce con exit code `0`.

Lo script deve:
1. Usare `#!/usr/bin/env bash` e `set -euo pipefail`.
2. Validare che `-s` sia stato fornito e che la directory sorgente esista (`[[ -d "$SRC_DIR" ]]`), altrimenti stampare un errore su `stderr` (`>&2`) ed uscire con codice `2`.
3. Creare la directory di destinazione se non esiste (`mkdir -p`).
4. Generare l'archivio `backup_<basename>_<YYYYMMDD_HHMMSS>.tar.gz` e stampare a video la dimensione dell'archivio e il suo checksum `sha256sum`.

### Passo 1.2: Implementazione Guidata
Scrivi il file `sys_backup.sh` con il tuo editor (`vim` o `nano`):
```bash
cat <<'EOF' > sys_backup.sh
#!/usr/bin/env bash
set -euo pipefail

SRC_DIR=""
DEST_DIR="/tmp/backups"

usage() {
    echo "Uso: $0 -s <source_dir> [-d <dest_dir>] [-h]"
}

log_err() {
    printf '[ERROR] %s\n' "$1" >&2
}

while getopts ":s:d:h" opt; do
    case "$opt" in
        s) SRC_DIR="$OPTARG" ;;
        d) DEST_DIR="$OPTARG" ;;
        h) usage; exit 0 ;;
        :) log_err "L'opzione -$OPTARG richiede un argomento."; usage; exit 2 ;;
        \?) log_err "Opzione non valida: -$OPTARG"; usage; exit 2 ;;
    esac
done

if [[ -z "$SRC_DIR" || ! -d "$SRC_DIR" ]]; then
    log_err "Directory sorgente mancante o inesistente: '$SRC_DIR'"
    exit 2
fi

mkdir -p "$DEST_DIR"
STAMP="$(date +%Y%m%d_%H%M%S)"
BASE_NAME="$(basename "$SRC_DIR")"
ARCHIVE="${DEST_DIR}/backup_${BASE_NAME}_${STAMP}.tar.gz"

tar -czpf "$ARCHIVE" -C "$(dirname "$SRC_DIR")" "$BASE_NAME"
echo "Backup completato: $ARCHIVE"
ls -lh "$ARCHIVE"
sha256sum "$ARCHIVE"
EOF
chmod +x sys_backup.sh
```

### Passo 1.3: Test Funzionale e Gestione Errori
```bash
mkdir -p ./sample_data && echo "config_v1=true" > ./sample_data/app.conf
./sys_backup.sh -s ./sample_data -d ./out_backups
# Verifica gestione errore (exit code atteso: 2)
./sys_backup.sh -s /percorso/inesistente ; echo "Exit code: $?"
```

---

## Parte 2 — Workflow Git: Branch, Merge e Risoluzione Conflitto

### Passo 2.1: Inizializzare il Repository e `.gitignore`
```bash
git init -b main
git config user.name "LinuxPlus Student"
git config user.email "student@lab.local"

cat <<'EOF' > .gitignore
out_backups/
*.tar.gz
*.log
EOF

git add .gitignore sys_backup.sh sample_data/app.conf
git commit -m "feat: initial backup script and sample config"
```

### Passo 2.2: Creare Due Branch Divergenti che Modificano la Stessa Riga
1. Crea il branch `feat/compression-level` e modifica `sample_data/app.conf`:
   ```bash
   git switch -c feat/compression-level
   echo "config_v1=true" > sample_data/app.conf
   echo "retention_days=14" >> sample_data/app.conf
   git commit -am "feat: set retention to 14 days"
   ```
2. Torna su `main` e modifica la **stessa riga** in modo incompatibile:
   ```bash
   git switch main
   echo "config_v1=true" > sample_data/app.conf
   echo "retention_days=30" >> sample_data/app.conf
   git commit -am "chore: set retention to 30 days on main"
   ```

### Passo 2.3: Eseguire il Merge e Risolvere il Conflitto
```bash
git merge feat/compression-level
```
Git segnalerà `CONFLICT (content): Merge conflict in sample_data/app.conf`.
1. Ispeziona il file con `cat sample_data/app.conf` per vedere i marcatori `<<<<<<< HEAD`, `=======`, `>>>>>>> feat/compression-level`.
2. Risolvi scegliendo `retention_days=30` (rimuovendo tutti i marcatori):
   ```bash
   printf 'config_v1=true\nretention_days=30\n' > sample_data/app.conf
   git add sample_data/app.conf
   git commit -m "merge: resolve retention_days conflict keeping 30 days"
   git log --oneline --graph --all
   ```

---

## Parte 3 — Containerizzazione con Podman/Docker e Volume Persistente

*(Se usi Docker al posto di Podman, sostituisci `podman` con `docker` nei comandi seguenti.)*

### Passo 3.1: Creare il `Containerfile` (Non-Root, Minimale)
```bash
mkdir -p ~/linuxplus_lab02/container_app && cd ~/linuxplus_lab02/container_app

cat <<'EOF' > Containerfile
FROM python:3.12-alpine
WORKDIR /app
RUN adduser -D -u 1001 webuser && mkdir -p /data && chown webuser:webuser /data
USER webuser
EXPOSE 8080
CMD ["python3", "-m", "http.server", "8080", "--directory", "/data"]
EOF
```

### Passo 3.2: Build, Volume Persistente e Verifica
```bash
# 1. Build dell'immagine
podman build -t lab02-web:1.0 -f Containerfile .

# 2. Creazione Named Volume persistente
podman volume create lab02_data

# 3. Avvio del container con porta mappata 8089 -> 8080 e volume montato su /data
podman run -d --name lab02-srv -p 8089:8080 -v lab02_data:/data lab02-web:1.0

# 4. Scrittura di un file dentro il volume tramite exec e test HTTP
podman exec lab02-srv sh -c 'echo "Persistenza Volume OK - XK0-005" > /data/index.html'
curl http://127.0.0.1:8089/

# 5. Verifica persistenza: elimina il container e ricrealo montando lo stesso volume
podman rm -f lab02-srv
podman run -d --name lab02-srv-v2 -p 8089:8080 -v lab02_data:/data lab02-web:1.0
curl http://127.0.0.1:8089/
```
Se la seconda `curl` restituisce ancora `Persistenza Volume OK - XK0-005`, hai verificato la persistenza del volume oltre il ciclo di vita del container!

---

## Pulizia dell'Ambiente (Cleanup)
```bash
podman rm -f lab02-srv-v2
podman volume rm lab02_data
podman rmi lab02-web:1.0
rm -rf ~/linuxplus_lab02
```

## Checklist di Verifica Finale
- [ ] `sys_backup.sh` gestisce `-s`, `-d`, `-h`, errori con exit code `2` e genera archivio + `sha256sum`.
- [ ] Ho gestito `.gitignore`, creato due branch divergenti, risolto un conflitto di merge e verificato `git log --graph`.
- [ ] Ho costruito un'immagine container non-root (`USER webuser`) e dimostrato la persistenza di un Named Volume dopo `rm -f` del container.
