# 🧪 Lab 00A (Tutorial Guidato): Padronanza della CLI di Docker da Zero

> **Modulo di riferimento**: [Modulo 00 — Comandi e Istruzioni Base di Docker](./docs/00_Comandi_e_Istruzioni_Base_Docker.md).
> **Obiettivo**: Imparare a memoria "con le dita sulla tastiera" i comandi fondamentali della CLI di Docker: scaricare immagini, avviare container interattivi vs background, mappare porte, passare variabili d'ambiente, entrare nei container con `exec`, copiare file con `cp`, montare volumi e fare pulizia.

---

## 🛠️ Esercizio 1: Il Tuo Primo Container Usa-e-Getta (`--rm`) e Interattivo (`-it`)

Iniziamo capendo la differenza tra un container che esegue un comando singolo e muore subito, e un container in cui entriamo con una shell interattiva.

### Passo 1.1 — Esegui un comando singolo dentro Alpine Linux
Apri il terminale ed esegui:
```bash
docker run --rm alpine:3.20 echo "Ciao dal mio primo container Linux!"
```
* **Cosa è successo sotto il cofano in meno di mezzo secondo?**
  1. Docker ha controllato se avevi l'immagine `alpine:3.20` (un intero sistema base Linux da soli 7 MB!). Se non l'avevi, l'ha scaricata (`pull`).
  2. Ha creato un container isolato.
  3. Ha eseguito il comando `echo "Ciao..."` come processo principale.
  4. Non appena `echo` ha finito di stampare la frase, il processo è terminato e il container si è spento.
  5. Grazie al flag **`--rm`**, Docker ha eliminato automaticamente il container spento!

### Passo 1.2 — Cosa succede se DIMENTICHI il flag `--rm`?
Prova ora a eseguire lo stesso comando **senza** `--rm`:
```bash
docker run --name container-dimenticato alpine:3.20 echo "Sono finito ma resto su disco!"
```
Ora controlla i container attivi con:
```bash
docker ps
```
La lista sembra vuota! Perché? Perché `docker ps` mostra **solo i container accesi (`Up`)**.
Ora aggiungi il flag **`-a`** (`--all`):
```bash
docker ps -a
```
Eccolo lì! `container-dimenticato` è in stato **`Exited (0)`**. Anche se è spento, occupa ancora il nome `container-dimenticato` (se provi a rilanciare il comando sopra, Docker ti darà errore `Conflict. The container name "/container-dimenticato" is already in use`).

Eliminalo con **`docker rm`**:
```bash
docker rm container-dimenticato
docker ps -a
```

### Passo 1.3 — Entra interattivamente dentro un container (`-it`)
E se invece di un comando veloce volessi "entrare" nel container ed esplorarlo con il terminale? Usa **`-it`** (`-i` mantiene aperto lo standard input della tastiera, `-t` assegna un terminale virtuale) e chiedi di avviare la shell **`sh`**:
```bash
docker run --rm -it --name mia-shell alpine:3.20 sh
```
Ora il prompt è cambiato in `/ #`: **sei dentro il container!** Prova a digitare questi comandi dentro la shell del container:
```sh
# 1. Guarda l'hostname del container (è un ID isolato dal tuo PC!)
hostname

# 2. Guarda i processi che esistono dentro il container: vedrai SOLO la tua shell (PID 1)!
ps aux

# 3. Crea un file di prova dentro il container
echo "Segreto temporaneo" > /tmp/prova.txt
cat /tmp/prova.txt

# 4. Esci dalla shell (questo farà terminare il PID 1 e spegnerà/eliminerà il container)
exit
```

---

## 🛠️ Esercizio 2: Server in Background (`-d`), Port Mapping (`-p`), Logs ed `exec`

Un server web (come Nginx) o un database non deve bloccare il tuo terminale: deve girare in background (**`-d`**, *detached mode*) ed essere raggiungibile tramite una porta di rete (**`-p`**).

### Passo 2.1 — Avvia un Server Web Nginx sulla porta `8088`
Esegui nel tuo terminale:
```bash
docker run -d --name mio-web -p 8088:80 nginx:1.27-alpine
```
Analizziamo i pezzi:
* **`-d`**: gira in background.
* **`--name mio-web`**: gli diamo un nome facile da ricordare.
* **`-p 8088:80`**: collega la porta **`8088` del tuo PC (Host)** alla porta **`80` interna del container**.

Verifica che stia girando:
```bash
docker ps
```

### Passo 2.2 — Invia una richiesta HTTP e osserva i Log (`docker logs`)
Dal tuo terminale, contatta il server web sulla porta `8088`:
```bash
curl -i http://localhost:8088
```
Riceverai la pagina HTML `"Welcome to nginx!"` (`HTTP/1.1 200 OK`)!
Ora guarda i log di accesso generati dal container con **`docker logs`**:
```bash
docker logs mio-web
```
Vedrai registrata la tua richiesta `GET / HTTP/1.1 200`!

### Passo 2.3 — Modifica la pagina Web a caldo con `docker exec` e `docker cp`
Il container `mio-web` è già acceso. Come facciamo a entrarci dentro o modificarne i file senza spegnerlo?
1. **Con `docker exec -it`**:
   ```bash
   docker exec -it mio-web sh
   ```
   Dentro la shell del container, sostituisci la pagina HTML di default di Nginx ed esci:
   ```sh
   echo "<h1>Pagina modificata con docker exec!</h1>" > /usr/share/nginx/html/index.html
   exit
   ```
   Ora, dal tuo PC, verifica la modifica:
   ```bash
   curl http://localhost:8088
   ```
2. **Con `docker cp` (senza nemmeno entrare nel container!)**:
   Dal tuo PC, crea un file HTML al volo e copialo dentro il container con `docker cp`:
   ```bash
   echo "<h1>File copiato dall'host con docker cp!</h1>" > /tmp/nuova_pagina.html
   docker cp /tmp/nuova_pagina.html mio-web:/usr/share/nginx/html/index.html
   rm /tmp/nuova_pagina.html

   # Verifica subito!
   curl http://localhost:8088
   ```

### Passo 2.4 — Ispeziona consumi e dettagli (`stats`, `top`, `inspect`)
Mentre `mio-web` è acceso, prova questi tre comandi diagnostici:
```bash
# 1. Vedi i processi interni del container dall'esterno:
docker top mio-web

# 2. Vedi quanta RAM e CPU sta consumando (snapshot istantaneo con --no-stream):
docker stats --no-stream mio-web

# 3. Estrai l'indirizzo IP interno privato assegnato da Docker al container:
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' mio-web
```

### Passo 2.5 — Ferma, Riavvia ed Elimina
```bash
# 1. Ferma il container gentilmente (SIGTERM)
docker stop mio-web

# 2. Verifica che non risponde più sulla porta 8088
curl --connect-timeout 2 http://localhost:8088 || echo "Il server è spento!"

# 3. Riaccendilo con docker start (noterai che la tua pagina HTML modificata è ancora lì!)
docker start mio-web
curl http://localhost:8088

# 4. Ora eliminalo definitivamente (con -f lo ferma e lo cancella subito)
docker rm -f mio-web
```

---

## 🛠️ Esercizio 3: Variabili d'Ambiente (`-e`) e Persistenza coi Volumi (`-v`)

Cosa succede quando elimini un container con `docker rm`? **Tutto ciò che era stato scritto dentro il container sparisce per sempre!**
Vediamo come conservare i dati usando un **Named Volume (`-v`)** e come configurare un container tramite **Variabili d'Ambiente (`-e`)**.

### Passo 3.1 — Passa Variabili d'Ambiente con `-e`
Esegui un container che legge una variabile d'ambiente personalizzata `MIO_RUOLO`:
```bash
docker run --rm -e MIO_RUOLO="System Designer" alpine:3.20 sh -c 'echo "Il mio ruolo è: $MIO_RUOLO"'
```

### Passo 3.2 — Crea un Volume Persistente e verifica che sopravvive a `docker rm`!
1. Crea un volume gestito da Docker chiamato `lab00-dati`:
   ```bash
   docker volume create lab00-dati
   docker volume ls
   ```
2. Avvia un **Primo Container** che monta quel volume sulla cartella `/cassaforte` e ci scrive dentro un file importante, poi **muore e viene cancellato (`--rm`)**:
   ```bash
   docker run --rm -v lab00-dati:/cassaforte alpine:3.20 sh -c 'echo "Transazione Bancaria #9981 - 500 EUR" > /cassaforte/registro.txt'
   ```
   Il primo container non esiste più (`--rm` lo ha distrutto!).
3. Ora avvia un **Secondo Container completamente nuovo** che monta lo stesso volume `lab00-dati:/cassaforte` e leggi il contenuto:
   ```bash
   docker run --rm -v lab00-dati:/cassaforte alpine:3.20 cat /cassaforte/registro.txt
   ```
   **Il file è intatto!** Hai toccato con mano la separazione tra **Container effimero** (che puoi distruggere e aggiornare in qualsiasi momento) e **Volume persistente** (che custodisce lo stato).

4. Pulisci il volume di test:
   ```bash
   docker volume rm lab00-dati
   ```

---

## 🏆 Riepilogo & Autoverifica

Prima di passare al **[Lab 00B (Il tuo primo Dockerfile)](./labs/lab00b-primo-dockerfile-da-zero/README.md)**, verifica di saper rispondere a queste 4 domande senza guardare gli appunti:
1. Qual è la differenza tra `docker run -it` e `docker run -d`?
2. Se usi `-p 3000:8080`, quale delle due porte è quella del tuo computer e quale è quella interna al container?
3. Qual è la differenza tra `docker run` (che crea un *nuovo* container) e `docker exec` (che esegue un comando in un container *già acceso*)?
4. Perché un file salvato in `/tmp` del container scompare dopo `docker rm`, mentre un file salvato in un volume `-v mio_vol:/data` sopravvive?
