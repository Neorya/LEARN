# 🧪 Lab 02 (Tutorial Guidato): Multi-Stage Builds, Layer Caching e Riduzione dell'Attack Surface

> **Modulo di riferimento**: [Modulo 02 (Image Engineering & Multi-Stage)](./docs/02_Image_Engineering_e_MultiStage.md).
> **Modalità**: *Learn by Doing* — Segui i passi di questo tutorial per scrivere i tuoi file, compilare le immagini e misurare l'impatto architetturale delle tue scelte.

---

## 🎯 Scenario di System Design

Un team di sviluppo ha creato un microservizio ad alte prestazioni, ma l'immagine Docker che viene distribuita in produzione pesa **oltre 450 MB**, impiega **40 secondi** per essere scaricata durante gli eventi di Auto-Scaling (Cold Start alto) e lo scanner di sicurezza aziendale segnala **decine di vulnerabilità CVE** perché dentro il container di produzione sono presenti `gcc`, `curl`, `git`, `apt` e una shell `bash` che gira come `root`.

Il tuo compito come System Designer è:
1. Riproducendo prima l'errore ("Single-Stage Fat Image"), capire perché i layer crescono e perché la cache viene invalidata.
2. Riprogettare la build con un **Multi-Stage `Dockerfile`** e un **`.dockerignore`**, portando l'immagine da **~450 MB a ~7 MB** (riduzione del **98%**) senza compilatori né permessi `root` in produzione.

---

## 🛠️ Passo 1: Crea il Microservizio Sorgente

Nella cartella corrente (`labs/lab02-multistage-optimization`), crea un semplice programma in C (o Go, se preferisci) chiamato **`engine.c`** che simula il binario core del tuo microservizio.

### Cosa scrivere in `engine.c`
Scrivi un programma C di poche righe che include `<stdio.h>` e `<unistd.h>`, e nel `main()` stampa:
* Il nome del servizio (`"High-Frequency Pricing Engine v1.0"`),
* Il PID corrente (`getpid()`),
* L'UID dell'utente con cui gira (`getuid()`),
e restituisce `0`.

<details>
<summary>💡 <b>Suggerimento per <code>engine.c</code> se non ricordi la sintassi C</b></summary>

```c
#include <stdio.h>
#include <unistd.h>

int main(void) {
    printf("[ENGINE] High-Frequency Pricing Engine v1.0 | PID=%d | UID=%d\n", getpid(), getuid());
    return 0;
}
```
</details>

---

## 🛠️ Passo 2: Costruisci l'Anti-Pattern (`Dockerfile.naive`)

Per apprezzare il guadagno architetturale, crea prima il file **`Dockerfile.naive`** che rappresenta come il 70% degli sviluppatori alle prime armi scrive un Dockerfile:

### Specifiche per `Dockerfile.naive`
1. Usa `FROM debian:bookworm` come immagine base.
2. Imposta `WORKDIR /app`.
3. Copia subito tutta la cartella (`COPY . .`). *(Nota: questo è un errore di layer caching! Perché?)*
4. Installa i compilatori con:
   `RUN apt-get update && apt-get install -y build-essential curl git`
5. Compila il binario con:
   `RUN gcc -O2 -o /app/engine engine.c`
6. Imposta `ENTRYPOINT ["/app/engine"]`.

### Esegui la build e analizza il problema
```bash
# 1. Compila l'immagine naive
docker build -f Dockerfile.naive -t lab02:naive .

# 2. Guarda quanto pesa l'immagine e quanti layer contiene!
docker images lab02:naive
docker history lab02:naive
```
Ora verifica la **Superficie d'Attacco (Attack Surface)** simulando un attaccante che abbia trovato una vulnerabilità nel tuo servizio:
```bash
# L'attaccante è root? Ha gcc, curl e bash a disposizione dentro il container di produzione?
docker run --rm --entrypoint sh lab02:naive -c "id && which gcc curl git bash"
```
> **Osservazione da System Designer**: Per eseguire un binario compilato che pesa **15 KB**, stiamo spedendo in produzione **~450 MB** di sistema operativo, compilatori C, client `git` e `curl` con utente `root`! Inoltre, poiché `COPY . .` è stato messo *prima* di `RUN apt-get install`, se modifichi anche solo una lettera in questo `README.md`, Docker invalida la cache e riscarica `build-essential` da capo!

---

## 🛠️ Passo 3: Proteggi il Build Context con `.dockerignore`

Prima di scrivere il Dockerfile di produzione, crea un file chiamato **`.dockerignore`** nella cartella corrente.

### Cosa inserire in `.dockerignore`
Fai in modo che il client Docker **non invii mai** al builder file inutili o sensibili che invaliderebbero la cache dei layer:
* `.git` e `.gitignore`
* `*.md` (così se aggiorni la documentazione non invalidi la cache del codice!)
* `Dockerfile*`
* `.env` e `secrets/`

---

## 🛠️ Passo 4: Progetta il Multi-Stage Build (`Dockerfile.production`)

Ora crea il file **`Dockerfile.production`** dividendolo in **due stage completamente separati**:

### Stage 1 (`builder`): L'officina di compilazione (che verrà scartata!)
1. Inizia con `FROM alpine:3.20 AS builder`.
2. Imposta `WORKDIR /src`.
3. Installa il compilatore **prima** di copiare il codice sorgente (per sfruttare il layer caching!):
   `RUN apk add --no-cache build-base`
4. Copia **solo** il file sorgente necessario: `COPY engine.c .`
5. Compila un binario **statico e strippato dei simboli di debug** (`-static -s`):
   `RUN gcc -O2 -static -s -o /out/engine engine.c`

### Stage 2 (`production`): L'immagine runtime minimale e blindata
1. Inizia un nuovo stage pulito nello stesso file:
   `FROM alpine:3.20 AS production` *(oppure, poiché il binario è compilato con `-static`, puoi persino provare `FROM scratch`!)*.
2. Se usi `alpine:3.20`, crea un utente non-root (`UID 10001`):
   `RUN addgroup -g 10001 appgrp && adduser -u 10001 -G appgrp -S -D -H appusr`
3. **Il passaggio magico del Multi-Stage**: copia **esclusivamente** il binario `/out/engine` dallo stage `builder`:
   `COPY --from=builder --chown=10001:10001 /out/engine /app/engine`
4. Passa all'utente non-root (`USER 10001:10001`) e imposta `ENTRYPOINT ["/app/engine"]`.

---

## 🛠️ Passo 5: Confronta i Risultati Architetturali!

Esegui nel terminale:
```bash
# 1. Compila l'immagine Multi-Stage di produzione
docker build -f Dockerfile.production -t lab02:production .

# 2. Confronta faccia a faccia le dimensioni di lab02:naive vs lab02:production!
docker images lab02
```
Ora riesegui i test funzionali e di sicurezza sull'immagine `lab02:production`:
```bash
# 1. Esegui il microservizio
docker run --rm lab02:production

# 2. Verifica che nell'immagine finale NON esistano più né gcc, né il codice sorgente engine.c!
docker run --rm --entrypoint sh lab02:production -c "id && which gcc git curl || echo 'Nessun tool di attacco presente!'"
docker run --rm --entrypoint sh lab02:production -c "ls -la /src 2>/dev/null || echo 'Codice sorgente assente in produzione!'"
```

---

## 🏆 Sfida Extra da System Designer: Il Container da 20 KB con `FROM scratch`

Poiché nello Stage 1 hai compilato `engine.c` con il flag **`-static`** (nessuna dipendenza da librerie dinamiche `.so`), il binario `/out/engine` può comunicare direttamente con il kernel Linux tramite system calls senza bisogno di alcun file di sistema operativo!

1. Crea un terzo file `Dockerfile.scratch` in cui lo **Stage 2** usa:
   ```dockerfile
   FROM scratch
   COPY --from=builder /out/engine /engine
   USER 10001:10001
   ENTRYPOINT ["/engine"]
   ```
2. Compilalo con `docker build -f Dockerfile.scratch -t lab02:scratch .` e guarda `docker images lab02`!
3. Quanto pesa l'intera immagine `lab02:scratch`? Prova a eseguirla con `docker run --rm lab02:scratch` e poi prova a lanciarci dentro una shell `sh` (`docker run --rm -it lab02:scratch sh`): cosa risponde il kernel e perché questo rende impossibile qualsiasi attacco basato su reverse shell?
