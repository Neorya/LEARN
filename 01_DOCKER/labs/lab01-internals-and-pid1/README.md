# 🧪 Lab 01 (Tutorial Guidato): Linux Internals, Il Problema del PID 1 e Graceful Shutdown

> **Moduli di riferimento**: [Modulo 01 (Internals)](./docs/01_Fondamenti_e_Linux_Internals.md) e [Modulo 07 (PID 1 & Resilienza)](./docs/07_Security_Hardening_e_Resilienza.md).
> **Modalità**: *Learn by Doing* — Questa cartella è intenzionalmente vuota (contiene solo questo tutorial). Costruirai tu ogni file passo dopo passo per capire esattamente cosa succede nel kernel Linux.

---

## 🎯 Scenario di System Design

Sei il System Designer di un'architettura a microservizi. Il team lamenta che **ogni volta che viene effettuato un nuovo deploy o uno scale-down**, per circa 10 secondi il Load Balancer restituisce errori `HTTP 502 Bad Gateway` agli utenti e alcune transazioni sul database rimangono appese.

In questo laboratorio dimostrerai la causa radice a livello di kernel Linux (**il processo PID 1 e la differenza tra `Shell Form` ed `Exec Form`**) e progetterai la soluzione definitiva (**Graceful Shutdown su segnale `SIGTERM`**).

---

## 🛠️ Parte 1: Esplorare Namespaces e Cgroups dal Vivo

Prima di scrivere file, verifichiamo con i nostri occhi che un container non è una VM ma un normale processo sull'host Linux confinato da `namespaces` e `cgroups v2`.

### Passo 1.1 — Avvia un container con limiti hardware rigidi
Apri il terminale in questa cartella (`labs/lab01-internals-and-pid1`) ed esegui:
```bash
docker run -d --name lab01-probe --memory="64m" --cpus="0.25" --pids-limit=32 alpine:3.20 sleep 3600
```
*Cosa hai chiesto al kernel*: creare un processo isolato con massimo **64 MB di RAM**, massimo **25% di 1 core CPU** (25ms ogni 100ms), e massimo **32 processi/thread** (protezione anti-fork-bomb).

### Passo 1.2 — Scopri l'identità segreta del container sull'Host
Dentro il container il comando `sleep 3600` crede di essere il **PID 1**. Verifichiamolo:
```bash
docker exec lab01-probe ps aux
```
Ora chiediamo al Docker Daemon qual è il **vero PID** di quel processo nel kernel del tuo computer host:
```bash
HOST_PID=$(docker inspect --format '{{.State.Pid}}' lab01-probe)
echo "Il processo PID 1 del container è in realtà il PID $HOST_PID sull'Host!"
```

### Passo 1.3 — Ispeziona i 7 Namespaces e i file `cgroups v2` del Kernel
Usa i comandi seguenti per leggere direttamente le strutture dati del kernel Linux:
```bash
# 1. Guarda i puntatori ai 7 Namespaces del processo sull'host:
ls -l /proc/$HOST_PID/ns

# 2. Leggi dentro il container i limiti cgroup v2 che il kernel sta applicando:
docker exec lab01-probe cat /sys/fs/cgroup/memory.max
# Nota il numero: 67108864 byte (esattamente 64 * 1024 * 1024!)

docker exec lab01-probe cat /sys/fs/cgroup/cpu.max
# Nota i due numeri: 25000 100000 (25.000 microsecondi ogni 100.000 microsecondi = 0.25 CPU!)

docker exec lab01-probe cat /sys/fs/cgroup/pids.max
# Nota il numero: 32
```

### Passo 1.4 — Pulisci la sonda
```bash
docker rm -f lab01-probe
```

---

## 🛠️ Parte 2: Riproduci il Disastro del PID 1 (L'Anti-Pattern)

Ora costruiamo un piccolo servizio che sa gestire il segnale di spegnimento gentile **`SIGTERM`**, ma vedremo come un errore comunissimo nel `Dockerfile` impedisca al segnale di arrivare all'applicazione!

### Passo 2.1 — Crea il file dell'applicazione (`app.py`)
Crea nella cartella corrente un file chiamato **`app.py`**.
Cosa deve fare questo script Python:
1. Importare `os`, `signal`, `sys`, `time`.
2. Definire una funzione `handle_sigterm(signum, frame)` che:
   * Stampa un messaggio `[GRACEFUL SHUTDOWN] Ricevuto SIGTERM! Chiudo il socket HTTP e completo le query DB in corso...` (ricorda `flush=True`!).
   * Simula il completamento di una transazione con `time.sleep(0.3)`.
   * Stampa `[GRACEFUL SHUTDOWN] Tutto chiuso in modo pulito. Exit(0)!` ed esce con `sys.exit(0)`.
3. Registrare l'handler con `signal.signal(signal.SIGTERM, handle_sigterm)` e `signal.signal(signal.SIGINT, handle_sigterm)`.
4. Stampare all'avvio il proprio PID (`os.getpid()`) e il proprio UID (`os.getuid()`), e poi entrare in un ciclo `while True: time.sleep(1)`.

<details>
<summary>💡 <b>Clicca qui solo se vuoi verificare il codice di <code>app.py</code> dopo aver provato a scriverlo</b></summary>

```python
import os
import signal
import sys
import time


def handle_sigterm(signum, frame):
    print(
        f"\n[GRACEFUL SHUTDOWN] Ricevuto segnale {signum} sul PID {os.getpid()}!",
        flush=True,
    )
    print(
        "[GRACEFUL SHUTDOWN] Completamento transazioni in volo (300ms)...",
        flush=True,
    )
    time.sleep(0.3)
    print(
        "[GRACEFUL SHUTDOWN] Connessioni chiuse. Uscita pulita con codice 0.",
        flush=True,
    )
    sys.exit(0)


signal.signal(signal.SIGTERM, handle_sigterm)
signal.signal(signal.SIGINT, handle_sigterm)

print(
    f"[START] Server avviato! PID={os.getpid()} | UID={os.getuid()}",
    flush=True,
)
while True:
    time.sleep(1)
```
</details>

---

### Passo 2.2 — Scrivi il `Dockerfile.bad` (L'Anti-Pattern con *Shell Form*)
Crea un file chiamato **`Dockerfile.bad`** seguendo queste specifiche:
1. Parte dall'immagine base `python:3.12-slim`.
2. Imposta la directory di lavoro `/app` (`WORKDIR /app`).
3. Copia `app.py` nella directory corrente (`COPY app.py .`).
4. Avvia il comando usando la **Shell Form** (cioè **SENZA** parentesi quadre JSON):
   `ENTRYPOINT python3 app.py`

### Passo 2.3 — Compila, avvia e osserva cosa non va!
Esegui nel terminale:
```bash
# 1. Compila l'immagine "bad"
docker build -f Dockerfile.bad -t lab01:bad .

# 2. Avvia il container in background
docker run -d --name container-bad lab01:bad

# 3. Guarda i log di avvio (nota il PID e l'UID!)
docker logs container-bad
```
> **Domanda di riflessione 1**: Perché nei log vedi `PID=7` (o `PID=6`) invece di `PID=1`, e perché vedi `UID=0`?
> Verificalo eseguendo:
> ```bash
> docker exec container-bad ps aux
> ```
> Vedrai che **il PID 1 è `/bin/sh -c python3 app.py`**, mentre `python3 app.py` è solo un processo figlio!

### Passo 2.4 — Prova a fermare il container e cronometra il tempo!
Quando fai `docker stop`, Docker invia `SIGTERM` **solo al PID 1** (`/bin/sh`). Ma `/bin/sh` non inoltra i segnali ai suoi figli! Esegui:
```bash
time docker stop container-bad
```
Osserva cosa è successo:
1. Il comando è rimasto **bloccato per 10 secondi interi**!
2. Controlla i log e l'Exit Code finale:
   ```bash
   docker logs container-bad
   docker inspect --format 'ExitCode={{.State.ExitCode}} (137 = SIGKILL brutale!)' container-bad
   docker rm container-bad
   ```
   Il tuo messaggio `[GRACEFUL SHUTDOWN]` **non è MAI apparso**! Dopo 10 secondi di silenzio, il kernel ha inviato `SIGKILL` (Exit Code `137`), troncando a metà qualsiasi operazione.

---

## 🛠️ Parte 3: Progetta il Container Production-Ready (`Dockerfile.good`)

Ora correggiamo l'architettura creando un secondo file chiamato **`Dockerfile.good`**.

### Passo 3.1 — Requisiti Architetturali da scrivere in `Dockerfile.good`
Scrivi `Dockerfile.good` includendo queste 5 best practice:
1. Base image: `FROM python:3.12-slim` e `WORKDIR /app`.
2. Variabili d'ambiente per Python in produzione:
   `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1`
3. **Sicurezza Non-Root**: crea un gruppo e un utente di sistema con UID `10001` e senza shell:
   `RUN groupadd -g 10001 appgrp && useradd -u 10001 -g appgrp -s /sbin/nologin -M appusr`
4. Copia `app.py` assegnandone la proprietà all'utente (`COPY --chown=10001:10001 app.py .`) e attiva l'utente con `USER 10001:10001`.
5. **Exec Form obbligatoria** (con parentesi quadre JSON, così non viene invocata `/bin/sh`!):
   `ENTRYPOINT ["python3", "/app/app.py"]`

### Passo 3.2 — Testa il Graceful Shutdown e misura la differenza!
Esegui nel terminale:
```bash
# 1. Compila l'immagine "good"
docker build -f Dockerfile.good -t lab01:good .

# 2. Avvia il container (anche con --init per il reaping automatico di eventuali processi zombie)
docker run -d --name container-good lab01:good

# 3. Verifica i log all'avvio: ora PID=1 e UID=10001!
docker logs container-good

# 4. Cronometra lo stop:
time docker stop container-good
```
Controlla ora i log e l'Exit Code:
```bash
docker logs container-good
docker inspect --format 'ExitCode={{.State.ExitCode}} (0 = Graceful Shutdown perfetto!)' container-good
docker rm container-good
```
**Risultato**: Invece di 10.2 secondi e `ExitCode=137`, il container ha ricevuto istantaneamente `SIGTERM`, ha eseguito il blocco di chiusura delle transazioni in **0.3 secondi** ed è terminato con **`ExitCode=0`**!

---

## 🏆 Sfida Extra da System Designer (Fai da te)

Cosa succede se avvii `container-good` con `--init` (`docker run -d --init --name container-init lab01:good`)?
1. Esegui `docker exec container-init ps aux`: chi è adesso il **PID 1** e chi è il **PID 7**?
2. Esegui `time docker stop container-init` e `docker logs container-init`: a differenza di `/bin/sh`, che cosa ha fatto `/dev/init` (`tini`) quando ha ricevuto il segnale `SIGTERM`?
3. Pulisci i container di test con `docker rm -f container-init`.
