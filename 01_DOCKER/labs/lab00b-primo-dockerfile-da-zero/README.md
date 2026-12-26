# 🧪 Lab 00B (Tutorial Guidato): Scrivere e Capire il tuo Primo `Dockerfile` da Zero

> **Modulo di riferimento**: [Modulo 00 — Comandi e Istruzioni Base di Docker](./docs/00_Comandi_e_Istruzioni_Base_Docker.md).
> **Obiettivo**: Imparare a costruire la tua immagine personalizzata scrivendo un `Dockerfile` da zero e sperimentando in prima persona l'effetto di ogni singola istruzione: `FROM`, `ARG`, `ENV`, `WORKDIR`, `RUN`, `COPY`, `EXPOSE`, `USER`, `ENTRYPOINT` e `CMD`.

---

## 🎯 Cosa Costruiremo

In questa cartella (`labs/lab00b-primo-dockerfile-da-zero`) creerai una piccola applicazione Python (`saluto.py`) che mostra informazioni sull'ambiente e risponde sia come strumento CLI sia come mini server HTTP, e la impacchetterai in un'immagine Docker chiamata `mia-prima-immagine:1.0`.

---

## 🛠️ Passo 1: Crea lo Script dell'Applicazione (`saluto.py`)

Nella cartella corrente (`labs/lab00b-primo-dockerfile-da-zero`), crea un file chiamato **`saluto.py`**.

### Cosa deve fare `saluto.py`:
Lo script deve leggere due variabili d'ambiente (`APP_TITOLO` e `BUILD_AUTHOR`), stampare in quale cartella si trova (`os.getcwd()`), con quale utente sta girando (`os.getuid()`) e quali argomenti ha ricevuto da riga di comando (`sys.argv[1:]`).

Scrivi (o copia) questo contenuto in **`saluto.py`**:
```python
import os
import sys

titolo = os.environ.get("APP_TITOLO", "Titolo di Default")
autore = os.environ.get("AUTORE_IMMAGINE", "Sconosciuto")
argomenti = sys.argv[1:]

print("==================================================")
print(f"🚀 {titolo}")
print(f"👤 Autore Build : {autore}")
print(f"📂 Cartella (WORKDIR): {os.getcwd()}")
print(f"🔒 User ID (UID)     : {os.getuid()}")
print(f"⚙️  Argomenti (CMD)   : {argomenti}")
print("==================================================")
```

---

## 🛠️ Passo 2: Scrivi il `Dockerfile` Istruzione per Istruzione

Ora crea nella stessa cartella un file chiamato esattamente **`Dockerfile`** (con la `D` maiuscola e senza nessuna estensione `.txt`).
Scriviamolo insieme capendo il **perché** di ogni riga:

### 1. `FROM` — Scegli le fondamenta
Ogni `Dockerfile` deve iniziare con `FROM`. Usiamo l'immagine ufficiale Python leggera basata su Debian (`slim`):
```dockerfile
FROM python:3.12-slim
```

### 2. `ARG` vs `ENV` — Variabili di Build vs Variabili di Runtime
Aggiungi subito sotto una variabile `ARG` (che vale solo durante `docker build`) e poi usala per valorizzare una variabile `ENV` (che rimarrà viva anche durante `docker run`):
```dockerfile
# ARG esiste SOLO durante "docker build" (può essere cambiato con --build-arg)
ARG CHI_COMPILA="Studente System Designer"

# ENV rimane dentro il container anche durante "docker run" (può essere cambiato con -e)
ENV AUTORE_IMMAGINE=${CHI_COMPILA} \
    APP_TITOLO="Il Mio Primo Container Custom" \
    PYTHONUNBUFFERED=1
```

### 3. `WORKDIR` — Crea e imposta la cartella di lavoro
Invece di lasciare i file sparsi nella radice `/` del filesystem, diciamo a Docker di creare `/app` e posizionarsi lì dentro per tutte le istruzioni successive:
```dockerfile
WORKDIR /app
```

### 4. `RUN` — Esegui un comando Linux durante la creazione dell'immagine
Ricorda: **`RUN` viene eseguito durante `docker build`**. Usiamolo per creare un utente Linux non privilegiato (`UID 10001`) e un file con la data di creazione dell'immagine:
```dockerfile
RUN useradd -u 10001 -M -s /sbin/nologin appuser && \
    date > /app/build_timestamp.txt
```

### 5. `COPY` — Copia il codice dal tuo PC dentro l'immagine
Copiamo `saluto.py` dalla cartella del nostro PC dentro la `WORKDIR` (`/app`) dell'immagine:
```dockerfile
COPY saluto.py .
```
*(Il punto `.` a destra significa "nella `WORKDIR` corrente del container", cioè `/app/saluto.py`).*

### 6. `USER` — Non girare come `root`!
Diciamo a Docker che quando il container verrà avviato dovrà girare con l'utente `10001` che abbiamo creato al punto 4:
```dockerfile
USER 10001
```

### 7. `ENTRYPOINT` + `CMD` — Cosa deve partire con `docker run`?
Questa è la coppia più potente del `Dockerfile`:
* **`ENTRYPOINT`** fissa l'eseguibile (`python3 /app/saluto.py`).
* **`CMD`** fornisce gli argomenti di default, che puoi cambiare al volo quando lanci `docker run`!
```dockerfile
ENTRYPOINT ["python3", "/app/saluto.py"]
CMD ["--modalita=default", "--livello=base"]
```

---

## 🛠️ Passo 3: Compila l'Immagine (`docker build`) e Sperimenta!

Salva il tuo `Dockerfile` ed esegui nel terminale:

### Esperimento 1 — Compila l'immagine con `docker build`
```bash
docker build -t mia-prima-immagine:1.0 .
```
> **Attenzione al punto `.` alla fine del comando!**
> Quel `.` indica a Docker la cartella del **Build Context** (dove trovare il `Dockerfile` e i file da copiare con `COPY`).

Controlla che la tua immagine sia stata creata e guarda i suoi layer:
```bash
docker images mia-prima-immagine
docker history mia-prima-immagine:1.0
```
*(In `docker history` vedrai che ogni istruzione del tuo `Dockerfile` ha creato uno strato/layer!)*

---

### Esperimento 2 — Esegui il container coi valori di default
```bash
docker run --rm mia-prima-immagine:1.0
```
Guarda l'output stampato:
* `Cartella (WORKDIR)` è `/app` (grazie a `WORKDIR /app`).
* `User ID (UID)` è `10001` (grazie a `USER 10001`).
* `Argomenti (CMD)` contiene `['--modalita=default', '--livello=base']` (grazie a `CMD`).

---

### Esperimento 3 — Capire la magia di `ENTRYPOINT` + `CMD`
Cosa succede se passi dei nuovi argomenti alla fine di `docker run`?
```bash
docker run --rm mia-prima-immagine:1.0 --modalita=produzione --debug=true
```
Osserva la riga `Argomenti (CMD)` nell'output:
* Docker ha **mantenuto fisso l'`ENTRYPOINT`** (`python3 /app/saluto.py`),
* Ma ha **sostituito il `CMD`** con `--modalita=produzione --debug=true`!
Ecco perché `ENTRYPOINT` + `CMD` usati insieme sono lo standard professionale: il tuo container si comporta come un vero eseguibile a cui puoi passare opzioni da riga di comando!

---

### Esperimento 4 — Sovrascrivere una variabile `ENV` a Runtime (`-e`)
Senza ricompilare l'immagine (`docker build`), cambia la variabile `APP_TITOLO` al volo durante `docker run` usando **`-e`**:
```bash
docker run --rm -e APP_TITOLO="Titolo Cambiato a Runtime con -e!" mia-prima-immagine:1.0
```

---

### Esperimento 5 — Sovrascrivere una variabile `ARG` a Build-Time (`--build-arg`)
E se invece vuoi cambiare la variabile `ARG CHI_COMPILA` che viene impressa nell'immagine durante la compilazione? Usa `--build-arg` con `docker build`:
```bash
docker build --build-arg CHI_COMPILA="Architetto Docker Senior" -t mia-prima-immagine:2.0 .
docker run --rm mia-prima-immagine:2.0
```

---

### Esperimento 6 — Verificare la differenza tra `RUN` (congelato alla build) e `docker run`
Ricordi che nel `Dockerfile` abbiamo scritto `RUN date > /app/build_timestamp.txt`?
Lancia due volte questo comando a distanza di 5 secondi (usando `--entrypoint cat` per leggere quel file):
```bash
docker run --rm --entrypoint cat mia-prima-immagine:2.0 /app/build_timestamp.txt
sleep 5
docker run --rm --entrypoint cat mia-prima-immagine:2.0 /app/build_timestamp.txt
```
**L'orario stampato è identico al secondo!** Perché? Perché l'istruzione `RUN date` è stata eseguita **una sola volta durante `docker build`** e il file `build_timestamp.txt` è stato congelato dentro il layer dell'immagine!

---

## 🧹 Pulizia Finale
Quando hai terminato gli esperimenti, puoi rimuovere le immagini di prova:
```bash
docker rmi mia-prima-immagine:1.0 mia-prima-immagine:2.0
```
*(E se vuoi mantenere la cartella del laboratorio pulita per rifarlo in futuro, rimuovi `saluto.py` e `Dockerfile`).*
