# Modulo 00: Guida Completa ai Comandi CLI e alle Istruzioni Base di Docker

> **Obiettivo del Modulo**: Prima di addentrarsi negli internals del kernel Linux e nelle architetture distribuite, è fondamentale padroneggiare il **vocabolario quotidiano di Docker**:
> 1. I **Comandi della CLI (`docker ...`)** per scaricare immagini, avviare, fermare, collegarsi, ispezionare e pulire i container.
> 2. Le **Istruzioni del `Dockerfile` (`FROM`, `RUN`, `COPY`, `ENV`, `CMD`, ecc.)** per costruire le tue immagini da zero.
> 3. I **Comandi base di `docker compose`** per gestire più container insieme.

---

## 1. Il Modello Mentale Fondamentale: Immagine vs Container

Prima di digitare qualsiasi comando, fissa in mente questa analogia della programmazione orientata agli oggetti:

```mermaid
flowchart LR
    Dockerfile["📄 Dockerfile\n(Il Codice Sorgente / Ricetta)"]
    Image["📦 Immagine Docker\n(La Classe / Stampo Immutabile\nin sola lettura)"]
    C1["🟢 Container #1\n(Istanza in esecuzione\nPorta 8081)"]
    C2["🟢 Container #2\n(Istanza in esecuzione\nPorta 8082)"]
    C3["🟢 Container #3\n(Istanza in esecuzione\nPorta 8083)"]

    Dockerfile == "docker build" ==> Image
    Image == "docker run" ==> C1 & C2 & C3
```

* **`Dockerfile`**: È un semplice file di testo con la "ricetta" passo-passo per preparare l'ambiente.
* **Immagine (`Image`)**: È il pacchetto finale **congelato e in sola lettura** generato dal `Dockerfile` (o scaricato da Docker Hub). Da sola non fa nulla: è un file su disco.
* **Container**: È un'**istanza viva e in esecuzione** di un'immagine. Dalla stessa immagine (es. `nginx:alpine`) puoi avviare 1, 10 o 100 container indipendenti in pochi millisecondi!

---

## 2. I Comandi Essenziali per le Immagini (`docker image ...`)

| Comando | Cosa fa esattamente | Esempio Pratico |
| :--- | :--- | :--- |
| **`docker pull <nome>:<tag>`** | Scarica un'immagine da un Registry remoto (di default Docker Hub) sul tuo PC senza avviarla. | `docker pull nginx:1.27-alpine` |
| **`docker images`** *(o `docker image ls`)* | Mostra l'elenco di tutte le immagini salvate localmente sul tuo disco, con Tag, ID e Dimensione. | `docker images` |
| **`docker build -t <nome>:<tag> <percorso>`** | Costruisce una nuova immagine leggendo il `Dockerfile` nella cartella specificata (`.` = cartella corrente). Il flag **`-t`** assegna un nome e un tag. | `docker build -t mia-app:1.0 .` |
| **`docker history <immagine>`** | Mostra tutti i "layer" (gli strati) di cui è composta un'immagine e quanto pesa ciascuna istruzione. | `docker history mia-app:1.0` |
| **`docker rmi <immagine>`** *(o `docker image rm`)* | Cancella un'immagine dal tuo disco (funziona solo se nessun container la sta usando). | `docker rmi mia-app:1.0` |
| **`docker image prune`** | Elimina tutte le immagini "orfane" (*dangling images*, quelle con nome `<none>` rimaste da vecchie build). | `docker image prune -f` |

---

## 3. Il Comando Re: `docker run` e Tutti i Suoi Flag Fondamentali

`docker run` fa **due cose insieme**:
1. Crea un nuovo container a partire da un'immagine (se l'immagine non è sul tuo PC, fa automaticamente `docker pull`!).
2. Avvia il processo principale dentro quel container.

Ecco l'anatomia completa di un comando `docker run` e il significato di ogni flag:

```bash
docker run -d \
  --name mio-server-web \
  -p 8080:80 \
  -e APP_ENV=production \
  -v dati_db:/data \
  --rm \
  nginx:1.27-alpine
```

### Tabella dei Flag di `docker run` che Userai Ogni Giorno

| Flag | Nome Esteso | Perché si usa e cosa succede se lo ometti |
| :--- | :--- | :--- |
| *(nessun flag)* | Foreground (Primo piano) | Se lanci `docker run nginx`, il tuo terminale rimane **bloccato** attaccato ai log del container. Se premi `Ctrl+C`, spegni il container. |
| **`-d`** | **`--detach` (Background)** | Avvia il container **in background** (dietro le quinte) e ti restituisce subito il controllo del terminale. **Usato per tutti i server (web, DB, API).** |
| **`-it`** | **`-i` (interactive) + `-t` (tty)** | Apre una sessione interattiva con tastiera e terminale collegati dentro il container. **Usato quando vuoi entrare in una shell dentro un container**, es: `docker run -it ubuntu bash`. |
| **`--name <nome>`** | Nome del Container | Assegna un nome leggibile (es. `--name mio-db`). Se lo ometti, Docker inventa un nome casuale buffo (es. `keen_einstein`). |
| **`-p <HOST>:<CONTAINER>`** | **`--publish` (Port Mapping)** | Collega una porta del tuo PC (**a sinistra dei `:`**) a una porta interna del container (**a destra dei `:`**).<br>Esempio: **`-p 8080:80`** significa: *"Quando apro `localhost:8080` sul mio PC, invia il traffico alla porta `80` dentro il container"*. |
| **`-e CHIAVE=VALORE`** | **`--env` (Variabile d'Ambiente)** | Passa una variabile d'ambiente di configurazione al processo dentro il container (es. `-e POSTGRES_PASSWORD=segreto`). |
| **`--env-file <file>`** | File di variabili `.env` | Carica decine di variabili d'ambiente da un file di testo `.env` senza dover scrivere venti volte `-e`. |
| **`-v <nome>:<path_container>`** | **`--volume` (Persistenza Dati)** | Monta un volume persistente (se a sinistra c'è un nome come `dati_db:/var/lib/postgresql/data`) oppure una cartella del tuo PC (Bind Mount, se a sinistra c'è un percorso come `./codice:/app`). |
| **`--rm`** | Auto-Remove | **Fondamentale per test e container usa-e-getta**: dice a Docker di **cancellare automaticamente** il container non appena si ferma, così non lasci "container morti" a occupare spazio. |
| **`--restart <policy>`** | Politica di Riavvio | Dice a Docker cosa fare se il container va in crash o se riavvii il PC (`no`, `on-failure`, `always`, `unless-stopped`). |

---

## 4. Gestire il Ciclo di Vita dei Container (Vedere, Entrare, Fermare, Pulire)

Una volta che i container sono partiti, ecco i comandi per controllarli:

```mermaid
stateDiagram-v2
    [*] --> Created: docker create
    [*] --> Running: docker run
    Created --> Running: docker start
    Running --> Stopped: docker stop (invia SIGTERM -> poi SIGKILL)
    Running --> Stopped: docker kill (invia subito SIGKILL)
    Stopped --> Running: docker start
    Running --> Running: docker restart
    Stopped --> [*]: docker rm (elimina il container)
```

### 4.1 Vedere cosa sta girando
* **`docker ps`**: Mostra **solo i container attualmente accesi (`Up`)**.
* **`docker ps -a`** (`--all`): Mostra **TUTTI i container**, inclusi quelli spenti (`Exited`) che sono ancora salvati su disco! *(Uno degli errori più comuni dei principianti è avere 50 container spenti nascosti in `docker ps -a` che bloccano i nomi con l'errore `Conflict. The container name is already in use`)*.

### 4.2 Leggere i log e monitorare i consumi
* **`docker logs <nome_container>`**: Stampa tutto ciò che il container ha scritto fino a questo momento.
* **`docker logs -f --tail 50 <nome_container>`**: Mostra le ultime 50 righe e **rimane in ascolto in tempo reale** (`-f` = *follow*, proprio come `tail -f`). Premi `Ctrl+C` per uscire dai log (il container **non** si spegne!).
* **`docker stats`**: Apre una dashboard live (simile a `htop` o *Gestione Attività*) che mostra in tempo reale quanta **CPU %, RAM, Rete e Disco** sta consumando ogni container attivo.
* **`docker top <nome_container>`**: Mostra i processi in esecuzione dentro quel container senza doverci entrare.

### 4.3 Entrare "dentro" un container acceso (`docker exec`)
* **`docker exec -it <nome_container> sh`** *(oppure `bash`)*:
  Avvia un **nuovo processo shell** dentro un container **che è già acceso**, permettendoti di esplorare i suoi file, testare variabili d'ambiente o lanciare comandi di debug. Quando digiti `exit`, chiudi solo la tua shell temporanea ma il container rimane acceso!
  *(Nota: sulle immagini basate su `alpine`, `bash` non è preinstallata, quindi usa sempre **`sh`**!)*.
* **`docker cp <file_locale> <nome_container>:/percorso/`**:
  Copia un file dal tuo PC dentro un container (o viceversa) anche mentre è acceso o spento.

### 4.4 Fermare, Riavviare ed Eliminare
* **`docker stop <nome_container>`**: Spegnimento gentile. Invia il segnale `SIGTERM` al processo per dargli il tempo di salvare i dati e chiudere le connessioni (attende fino a 10 secondi prima di forzare lo spegnimento).
* **`docker start <nome_container>`**: Riaccende un container che era stato fermato con `docker stop` (conservando le sue impostazioni).
* **`docker rm <nome_container>`**: **Elimina definitivamente** un container spento.
* **`docker rm -f <nome_container>`**: Forza lo spegnimento immediato e l'eliminazione in un colpo solo anche se il container è acceso.
* **`docker system df`**: Ti mostra quanto spazio su disco stanno occupando Immagini, Container, Volumi e Build Cache.
* **`docker system prune`**: Pulizia generale! Cancella in un solo comando tutti i container spenti, le reti non usate e le immagini orfane.

---

## 5. Tutte le Istruzioni del `Dockerfile` Spiegate una per una

Un `Dockerfile` è il file di testo (senza estensione) con cui insegni a Docker come costruire la tua immagine. Vediamo tutte le istruzioni fondamentali in ordine logico:

```dockerfile
# 1. Da quale immagine di partenza cominciamo?
FROM python:3.12-slim

# 2. Variabile usata SOLO durante il docker build
ARG APP_VERSION=1.0.0

# 3. Variabili d'ambiente permanenti (disponibili anche quando il container gira)
ENV PORT=8000 \
    PYTHONUNBUFFERED=1

# 4. In quale cartella interna ci spostiamo? (Come fare mkdir + cd)
WORKDIR /app

# 5. Eseguiamo comandi Linux per installare dipendenze durante la creazione dell'immagine
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copiamo i file dal nostro PC dentro l'immagine
COPY src/ ./src/

# 7. Documentiamo su quale porta ascolta il servizio
EXPOSE 8000

# 8. Con quale utente Linux facciamo girare il processo?
USER 10001:10001

# 9. Quale comando deve partire quando qualcuno fa "docker run"?
ENTRYPOINT ["python3", "src/main.py"]
CMD ["--port", "8000"]
```

### Approfondimento sulle Differenze che Confondono Sempre i Principianti

#### 🔹 1. `RUN` vs `CMD` vs `ENTRYPOINT` (Quando vengono eseguiti?)
Questa è la distinzione più importante di tutte:
* **`RUN`**: Viene eseguito **SOLO durante `docker build`** (quando stai *costruendo* l'immagine). Serve per installare pacchetti (`RUN apt-get install...`, `RUN npm ci`, `RUN pip install`) e creare utenti o cartelle. Il risultato viene congelato in un layer dell'immagine.
* **`ENTRYPOINT` e `CMD`**: **NON** vengono eseguiti durante `docker build`! Vengono eseguiti **SOLO quando avvii il container con `docker run`**!
  * **`ENTRYPOINT ["eseguibile"]`**: Definisce il programma principale fisso del container.
  * **`CMD ["arg1", "arg2"]`**: Definisce il comando di default (o gli argomenti di default passati all'`ENTRYPOINT`). Se l'utente passa degli argomenti alla fine di `docker run mia-app --port 9000`, quegli argomenti **sostituiscono `CMD`**, ma vengono passati a `ENTRYPOINT`!

#### 🔹 2. `COPY` vs `ADD` (Quale usare?)
Entrambi copiano file dal tuo PC dentro l'immagine, ma:
* **`COPY <sorgente> <destinazione>`**: Fa **solo** una copia semplice e trasparente di file e cartelle dal tuo PC all'immagine. **È l'istruzione che devi usare nel 99% dei casi.**
* **`ADD <sorgente> <destinazione>`**: Ha due "comportamenti magici" nascosti: se il file sorgente è un archivio compresso locale (`.tar.gz`), lo **estrae automaticamente**; inoltre accetta URL remoti (`http://...`). Poiché scaricare file con `ADD` impedisce di cancellare l'archivio nello stesso layer, **le linee guida ufficiali Docker raccomandano di usare sempre `COPY`** (salvo quando vuoi estrarre automaticamente un `.tar.gz` locale).

#### 🔹 3. `ARG` vs `ENV` (Costruzione vs Esecuzione)
```mermaid
flowchart LR
    subgraph BuildTime["Fase 1: docker build (Build-Time)"]
        ARG["ARG (es. ARG VERSION=1.2)\nEsiste SOLO durante la build!"]
        ENV1["ENV (es. ENV PORT=8000)\nDisponibile anche durante la build"]
    end
    subgraph RunTime["Fase 2: docker run (Run-Time)"]
        ENV2["ENV (PORT=8000)\nVive dentro il container in esecuzione!\n(Sovrascrivibile con docker run -e)"]
    end
    ENV1 --> ENV2
```
* **`ARG`**: È una variabile temporanea che esiste **solo mentre Docker sta costruendo l'immagine** (`docker build --build-arg VERSION=2.0 .`). Quando il container parte con `docker run`, le variabili `ARG` non esistono più!
* **`ENV`**: È una variabile d'ambiente **permanente**: esiste sia durante la build (dopo la riga in cui è dichiarata) sia **dentro il container in esecuzione** quando fai `docker run` (e la tua applicazione può leggerla con `os.environ` o `process.env`).

#### 🔹 4. `WORKDIR /app` (Perché non usare `RUN cd /app`?)
Ogni riga `RUN` in un `Dockerfile` viene eseguita in una sub-shell nuova e separata!
Se scrivi:
```dockerfile
RUN cd /app
RUN pwd      # -> Stampa "/"! Perché la riga precedente è terminata!
```
L'istruzione **`WORKDIR /app`** invece crea la cartella `/app` (se non esiste) e **sposta permanentemente la directory di lavoro** per tutte le istruzioni `RUN`, `COPY`, `CMD` ed `ENTRYPOINT` successive!

#### 🔹 5. `EXPOSE 8000` (Pubblica davvero la porta?)
**No!** `EXPOSE 8000` nel `Dockerfile` **NON** apre né pubblica automaticamente la porta sul tuo PC! È una dichiarazione di documentazione (e un metadato per altri container/strumenti) che dice: *"Chi ha progettato questa immagine ti informa che il software all'interno ascolta sulla porta TCP 8000"*. Per renderla raggiungibile dal tuo PC devi comunque usare `-p 8000:8000` in `docker run` (o `ports:` in Docker Compose).

---

## 6. I Comandi Base di `docker compose`

Quando il tuo progetto ha più di un container (es. `app` + `postgres` + `redis`), invece di lanciare tre lunghi comandi `docker run` a mano, li descrivi in un file `compose.yaml` e usi questi 6 comandi:

| Comando `docker compose` | Cosa fa |
| :--- | :--- |
| **`docker compose up -d`** | Crea la rete comune, i volumi e avvia tutti i servizi del file `compose.yaml` in background (`-d`). |
| **`docker compose up -d --build`** | Forza la ricompilazione delle immagini (`Dockerfile`) prima di avviare i container (usalo quando hai modificato il codice!). |
| **`docker compose ps`** | Mostra lo stato e le porte dei container appartenenti a questo progetto Compose. |
| **`docker compose logs -f`** | Mostra i log unificati e colorati di tutti i servizi del progetto in tempo reale (o di uno solo: `docker compose logs -f api`). |
| **`docker compose exec <servizio> sh`** | Entra con una shell nel container del servizio indicato (usando comodamente il nome del servizio nel `compose.yaml`, es. `docker compose exec db sh`). |
| **`docker compose down`** | Ferma ed elimina i container e la rete del progetto (**ma conserva intatti i dati nei Named Volumes**!). |
| **`docker compose down -v`** | Ferma ed elimina container, rete **E anche i Named Volumes** (reset totale da zero del database!). |

---

## 🚀 Metti Subito in Pratica!

Ora che conosci tutti i comandi e le istruzioni base, apri nell'ordine i due nuovi laboratori pratici guidati progettati appositamente per questo modulo:
1. 🧪 **[Lab 00A — Padronanza della CLI di Docker (`labs/lab00a-comandi-cli-base/README.md`)](./labs/lab00a-comandi-cli-base/README.md)**
2. 🧪 **[Lab 00B — Costruire e Capire il tuo Primo `Dockerfile` da Zero (`labs/lab00b-primo-dockerfile-da-zero/README.md`)](./labs/lab00b-primo-dockerfile-da-zero/README.md)**
