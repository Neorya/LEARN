# Modulo 02: Image Engineering, BuildKit e Multi-Stage Builds

> **Obiettivo per il System Designer**: Un'immagine Docker è l'**artefatto immutabile di deployment** della tua architettura. Il modo in cui progetti un'immagine impatta direttamente quattro metriche critiche di sistema:
> 1. **Velocità di Scaling / Cold Start** (tempo di pull della rete sui nuovi nodi del cluster).
> 2. **Sicurezza (Attack Surface & CVE)** (quanti binari, shell e librerie inutili sono presenti nel container in produzione).
> 3. **Efficienza della Pipeline CI/CD** (hit rate della layer cache durante il build).
> 4. **Costi di Storage & Egress** del Container Registry.

---

## 1. Anatomia di un'Immagine OCI (Content-Addressable Storage)

Un'immagine non è un singolo file `.iso` monolitico. Secondo la **OCI Image Specification**, un'immagine è una collezione di documenti indirizzati dal proprio hash crittografico (**Content-Addressable** tramite `sha256`):

```mermaid
flowchart LR
    Tag["Tag Mutabile\nmyorg/api:1.2.0"] --> Index["OCI Image Index / Manifest List\n(Multi-Arch: amd64, arm64)"]
    Index --> Manifest["Image Manifest (sha256:8f3a...)\nElenco ordinato di Config + Layers"]
    
    Manifest --> Config["Image Config JSON (sha256:4c1b...)\nENV, WORKDIR, USER, ENTRYPOINT, CMD,\nHistory, DiffIDs"]
    Manifest --> L1["Layer 1: tar+gzip (sha256:a111...)\nBase OS (/bin, /lib)"]
    Manifest --> L2["Layer 2: tar+gzip (sha256:b222...)\nDipendenze (/app/node_modules)"]
    Manifest --> L3["Layer 3: tar+gzip (sha256:c333...)\nCodice sorgente (/app/src)"]
```

### Concetti Chiave di System Design sulle Immagini

1. **I Tag sono mutabili, i Digest sono immutabili**:
   Il tag `node:20` o `myapp:latest` è solo un puntatore che domani può puntare a un binario diverso.
   * **Anti-Pattern in Produzione**: Usare `:latest` nei manifesti di produzione. Se un nodo scala orizzontalmente 3 giorni dopo il deploy, potrebbe scaricare una versione diversa rispetto agli altri nodi, creando uno stato incoerente nel cluster (**Version Drift**).
   * **Best Practice**: Usare tag semantici immutabili associati allo SHA del commit Git (es. `myapp:1.4.2-git8f91a2b`) o pinnare tramite **Image Digest** (`myapp@sha256:8f3a...`).
2. **Multi-Architecture Images (Manifest List)**:
   Un singolo tag (es. `postgres:16-alpine`) punta in realtà a un **Manifest List** che elenca i manifesti specifici per `linux/amd64` (x86_64) e `linux/arm64` (es. AWS Graviton, Apple Silicon). Con `docker buildx build --platform linux/amd64,linux/arm64` puoi compilare immagini multi-architettura che permettono di migrare il cluster cloud da istanze x86 a istanze ARM (risparmiando fino al 20-40% sui costi cloud) senza cambiare una riga di configurazione.
3. **Un layer cancellato in un layer successivo NON riduce la dimensione dell'immagine!**
   Poiché ogni layer è immutabile, se nel Layer 2 scarichi un file da 300 MB (`RUN wget big.tar.gz`) e nel Layer 3 lo cancelli (`RUN rm big.tar.gz`), il Layer 3 crea solo un marker *whiteout*, ma i 300 MB restano per sempre dentro il Layer 2 e vengono trasferiti via rete a ogni `docker pull`!
   * **Soluzione**: Scaricare, estrarre e cancellare i file temporanei **nello stesso comando `RUN`** (o usare `Dockerfile` cache/bind mounts di BuildKit).

---

## 2. Architettura del Layer Caching: Ordine per Frequenza di Modifica

BuildKit calcola una chiave di cache per ogni istruzione del `Dockerfile`. **Non appena un singolo layer invalida la cache, tutti i layer successivi vengono ricompilati da zero.**

Per progettare un `Dockerfile` con tempi di build istantanei in CI/CD, devi ordinare le istruzioni **dalla meno frequentemente modificata alla più frequentemente modificata**:

```
+-------------------------------------------------------------------+
| 1. Base Image (FROM)                  -> Cambia ogni qualche mese |  [CACHE HIT 99.9%]
+-------------------------------------------------------------------+
| 2. Pacchetti di sistema & Utente      -> Cambia raramente         |  [CACHE HIT 98%]
+-------------------------------------------------------------------+
| 3. Solo i file manifest delle dipend. -> Cambia ogni settimana    |  [CACHE HIT 90%]
|    (package.json / go.mod / pyproject.toml)                       |
+-------------------------------------------------------------------+
| 4. Installazione dipendenze           -> Riusato se manifest uguale| [CACHE HIT 90%]
|    (npm ci / go mod download / pip install)                       |
+-------------------------------------------------------------------+
| 5. Codice Sorgente Applicativo        -> Cambia a OGNI commit!    |  [CACHE MISS -> Rebuild veloce (<2s)]
|    (COPY src/ ./src/)                                             |
+-------------------------------------------------------------------+
```

### L'Errore Classico vs L'Approccio Ingegneristico

```dockerfile
# ❌ ANTI-PATTERN: Copia tutto subito -> Ogni modifica a un file .js/.py/.go
# invalida la cache e costringe a riscaricare tutte le dipendenze da zero!
FROM node:20-alpine
WORKDIR /app
COPY . .
RUN npm ci

# ✅ PATTERN CORRETTO: Separa il grafo delle dipendenze dal codice sorgente
FROM node:20-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --only=production
COPY src/ ./src/
```

> [!TIP]
> **Il ruolo critico del `.dockerignore`**:
> Prima ancora di eseguire la prima riga del `Dockerfile`, il client invia il **Build Context** al builder. Senza un file `.dockerignore` ben configurato, `COPY . .` non solo trasferisce gigabyte inutili (`node_modules`, `.git`, `.venv`, log locali), ma **invalida la cache del layer** anche se hai solo fatto `git commit` (perché la cartella `.git/` è cambiata!) e rischia di iniettare nell'immagine file `.env` con segreti locali.

---

## 3. Multi-Stage Builds: Separare Build-Time da Run-Time

In un'architettura di produzione, **gli strumenti necessari per compilare l'applicazione (`gcc`, `maven`, `cargo`, `go`, `npm`, `webpack`, header C, test suite) NON devono mai esistere nel container di produzione**.

I **Multi-Stage Builds** permettono di definire più fasi (`FROM ... AS <stage>`) nello stesso `Dockerfile` (che BuildKit può persino eseguire in parallelo se indipendenti!) e copiare nell'immagine finale **esclusivamente il binario compilato o gli asset di produzione**.

```mermaid
flowchart LR
    subgraph Stage1["Stage 1: builder (es. golang:1.22 / node:20)"]
        Src["Codice Sorgente + Compilatore\n+ SDK + Librerie di Build\n(~900 MB, decine di CVE)"] --> Bin["Artefatto Compilato\n(/out/app-server - 12 MB)"]
    end

    subgraph Stage2["Stage 2: runtime (es. gcr.io/distroless/static)"]
        Bin -- "COPY --from=builder" --> ProdBin["/app-server (12 MB)\n+ Certificati CA + Timezone\n(Zero Shell, Zero Package Manager)"]
    end
```

### Esempio Completo Production-Grade (Multi-Stage + BuildKit)

```dockerfile
# syntax=docker/dockerfile:1.7

# ==============================================================================
# STAGE 1: Compilazione / Build
# ==============================================================================
FROM golang:1.22-alpine AS builder
WORKDIR /src

# 1. Cache delle dipendenze prima del codice sorgente
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod \
    go mod download

# 2. Copia il codice e compila un binario statico (senza dipendenze C dinamiche)
COPY . .
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 GOOS=linux GOARCH=amd64 \
    go build -ldflags="-s -w" -o /out/server ./cmd/api

# ==============================================================================
# STAGE 2: Immagine Finale di Produzione (Hardened & Minimal)
# ==============================================================================
FROM gcr.io/distroless/static-debian12:nonroot AS production
WORKDIR /app

# Copia solo il binario compilato dallo stage "builder"
COPY --from=builder --chown=nonroot:nonroot /out/server /app/server

# Usa la porta non privilegiata (>1024) e l'utente non-root (UID 65532)
USER nonroot:nonroot
EXPOSE 8080

ENTRYPOINT ["/app/server"]
```

---

## 4. Scelta della Base Image: Matrice Decisionale per System Designer

Scegliere `FROM ubuntu`, `FROM alpine`, `FROM debian-slim` o `FROM distroless` non è una questione di gusto estetico: ha profonde implicazioni tecniche (in particolare la differenza tra la libreria standard C **`glibc`** e **`musl libc`**).

| Tipo di Base Image | Dimensione Base | Libreria C | Shell & Package Mgr (`sh`, `apt`/`apk`) | Quando sceglierla / Trade-off Architetturali |
| :--- | :--- | :--- | :--- | :--- |
| **Full Distro** (`ubuntu:24.04`, `debian:bookworm`) | ~75 – 120 MB | `glibc` | Sì (`bash`, `apt`) | Utile per ambienti di build/CI o app legacy con molte dipendenze di sistema; troppo pesante e ampia superficie CVE per microservizi runtime. |
| **Debian Slim** (`*-bookworm-slim`) | ~28 – 50 MB | `glibc` | Sì (`sh`, `apt`) | **Scelta più equilibrata per Python, Node.js, Java, Ruby**: mantiene piena compatibilità `glibc` (ruote Python precompilate `manylinux`, moduli C++ nativi, allocatore memoria veloce) con peso contenuto. |
| **Alpine Linux** (`alpine:3.20`) | **~5 – 7 MB** | **`musl libc`** | Sì (`ash`, `apk`) | Leggerissima e con pochissime CVE. **Attenzione ai trade-off di `musl`**:<br>1. **Python**: i pacchetti `pip` con estensioni C (`numpy`, `pandas`, `psycopg2`) spesso non hanno wheel precompilate per `musl` e devono compilare da sorgente (rendendo l'immagine enorme e lenta da buildare!).<br>2. **Allocatore di memoria**: in applicazioni multi-thread ad alta concorrenza (Node/Rust/JVM), l'allocatore di `musl` può essere più lento di `glibc` o `jemalloc`.<br>3. **DNS Resolver**: il resolver di `musl` ha storicamente avuto comportamenti diversi su search domains e record DNS grandi. |
| **Distroless** (`gcr.io/distroless/*`) | **~2 – 20 MB** | `glibc` (o static) | **NO** (Zero shell, zero `apt`/`apk`) | **Massima sicurezza in produzione**: contiene *solo* l'applicazione e le sue dipendenze runtime dirette (`ca-certificates`, `tzdata`, ed eventualmente `glibc`). Se un attaccante sfrutta una RCE nell'app, non trova neanche `/bin/sh`, `curl` o `wget` per aprire una reverse shell! |
| **`scratch`** (`FROM scratch`) | **0 MB** | Nessuna | **NO** | Immagine letteralmente vuota. Ideale per binari compilati staticamente (Go con `CGO_ENABLED=0`, Rust con target `musl`, C statico). Richiede di copiare manualmente `/etc/ssl/certs/ca-certificates.crt` se l'app effettua chiamate HTTPS esterne. |

---

## 5. `ENTRYPOINT` vs `CMD` e la Regola d'Oro della *Exec Form*

Uno degli errori più pericolosi in produzione riguarda la sintassi con cui viene dichiarato il comando di avvio del container. Docker supporta due forme sintattiche:

### 1. *Shell Form* (❌ Da evitare per il processo principale)
```dockerfile
ENTRYPOINT node server.js
```
Quando usi la *Shell Form*, Docker avvia il comando avvolgendolo in `/bin/sh -c "node server.js"`.
* **Perché è un disastro per il System Design?**
  Il processo **PID 1** dentro il container diventa `/bin/sh`, mentre `node server.js` diventa un processo figlio (PID 2).
  Quando fai un deploy o `docker stop`, Docker invia il segnale **`SIGTERM` solo al PID 1** (`/bin/sh`). La shell `/bin/sh` standard **NON inoltra i segnali `SIGTERM` ai suoi processi figli**!
  Risultato: la tua applicazione `node` non sa che deve chiudere le connessioni HTTP e al database; dopo 10 secondi di timeout, Docker invia un brutale **`SIGKILL`**, troncando le richieste degli utenti in corso e corrompendo transazioni!

### 2. *Exec Form* (✅ Obbligatoria in produzione)
```dockerfile
ENTRYPOINT ["node", "server.js"]
```
Con la sintassi JSON array (*Exec Form*), il processo viene invocato direttamente tramite `execve()` senza alcuna shell intermedia: `node` è il **vero PID 1** e riceve direttamente `SIGTERM`, permettendoti di eseguire il **Graceful Shutdown**.

### Come combinare `ENTRYPOINT` e `CMD`
* **`ENTRYPOINT`**: definisce l'eseguibile fisso del container.
* **`CMD`**: definisce gli argomenti di default passati all'`ENTRYPOINT` (che possono essere facilmente sovrascritti da riga di comando).

```dockerfile
ENTRYPOINT ["python3", "-m", "uvicorn", "app.main:app"]
CMD ["--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

---

## 6. Funzionalità Avanzate di BuildKit (Secrets & SSH senza tracce nei Layer)

Un problema classico di sicurezza: per scaricare dipendenze da un repository Git/NPM/PyPI privato durante il `docker build`, molti sviluppatori passano un token tramite `ARG NPM_TOKEN` o `COPY .npmrc .`.
**Grave vulnerabilità**: Anche se cancelli `.npmrc` nel passo successivo, sia i valori di `ARG` (visibili con `docker history`) sia i file copiati nei layer intermedi **rimangono dentro l'immagine** e chiunque abbia accesso all'immagine può estrarre il token segreto!

**La soluzione con BuildKit (`--mount=type=secret`)**:
BuildKit permette di montare un segreto in memoria (`tmpfs`) **solo per la durata di un singolo comando `RUN`**, senza che finisca mai in nessun layer dell'immagine o nella history:

```dockerfile
# syntax=docker/dockerfile:1.7
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .

# Il file segreto è montato in /run/secrets/pip_config solo durante questo RUN
# e non viene MAI salvato in alcun layer su disco!
RUN --mount=type=secret,id=pip_config,target=/etc/pip.conf \
    --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir -r requirements.txt
```
Comando di build:
```bash
docker build --secret id=pip_config,src=./my-secret-pip.conf -t secure-app:1.0 .
```

> 👉 **Prossimo Passo Pratico**: Vai nel **[Lab 02 (`labs/lab02-multistage-optimization/`)](./labs/lab02-multistage-optimization)** per confrontare dal vivo un Dockerfile "ingenuo" con un Dockerfile Multi-Stage hardened e misurare la differenza di dimensione, layer e superficie d'attacco.
