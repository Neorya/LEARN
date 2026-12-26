# Modulo 07: Security Hardening, Il Problema del PID 1, Segnali e Resilienza

> **Obiettivo per il System Designer**: Un container configurato con le impostazioni di default di Docker gira come **`root` (`UID 0`)**, ha un **filesystem completamente scrivibile** (dove un attaccante può scaricare ed eseguire malware) e possiede **14 Linux Capabilities** del kernel.
> Inoltre, se non progetti correttamente il **PID 1** e la gestione dei segnali POSIX (`SIGTERM`), ogni deploy o downscaling causerà errori `HTTP 502 Bad Gateway` agli utenti. In questo modulo blindiamo i container a livello kernel (**Defense-in-Depth**) e progettiamo il **Zero-Downtime Graceful Shutdown**.

---

## 1. Il Problema del PID 1 nei Container Linux

In un normale sistema operativo Linux, il processo con **PID 1** è `systemd` (o `init`). Il kernel Linux tratta il processo PID 1 in modo **completamente diverso** da tutti gli altri processi per due motivi fondamentali:

### 1.1 I Due Comportamenti Speciali del Kernel per il PID 1

1. **Ignora i Signal Handler di Default (`SIGTERM` / `SIGINT`)**:
   Per evitare che qualcuno uccida accidentalmente `init` facendo andare in kernel panic il sistema, **il kernel Linux non applica l'azione di terminazione predefinita quando invii `SIGTERM` (15) o `SIGINT` (2) al PID 1**!
   Se il processo che gira come PID 1 nel tuo container non ha registrato **esplicitamente** nel proprio codice una funzione callback (`signal(SIGTERM, handler)`) per gestire `SIGTERM`, **il segnale `SIGTERM` viene completamente ignorato dal kernel**!
2. **Adozione e Reaping dei Processi Orfani / Zombie (`waitpid`)**:
   Se un processo dentro il container genera un processo figlio, e il padre termina prima del figlio, il processo orfano viene "adottato" dal **PID 1** del container. Quando questo processo figlio termina, rimane nella tabella dei processi del kernel come **Processo Zombie (`<defunct>`)** finché il suo padre (PID 1) non invoca la system call `wait()` / `waitpid()` per leggerne l'exit status.
   Se il tuo PID 1 (es. un normale script Node.js, Python o Bash) non esegue il loop di *reaping* dei figli adottati, la tabella dei processi si riempie di migliaia di processi zombie fino a esaurire il limite `pids.max` del cgroup e bloccare il container!

### 1.2 L'Anatomia di un `docker stop` e il Timeout di 10 Secondi

```mermaid
sequenceDiagram
    participant Orch as Docker Daemon / Orchestrator
    participant Kernel as Linux Kernel
    participant PID1 as Container PID 1 (App)
    participant DB as Connessioni HTTP / DB in volo

    Orch->>Kernel: 1. docker stop (o Rolling Deploy)
    Kernel->>PID1: 2. Invia segnale SIGTERM (15)
    
    alt Caso A: PID 1 gestisce SIGTERM (Graceful Shutdown ✅)
        PID1->>PID1: 3a. Chiude listening socket (no nuove richieste)
        PID1->>DB: 4a. Completa richieste HTTP in volo (es. 150ms)
        PID1->>DB: 5a. Flush buffer & chiude pool connessioni DB
        PID1->>Kernel: 6a. exit(0) in < 1 secondo!
    else Caso B: PID 1 è /bin/sh o non gestisce SIGTERM (Brutal Kill ❌)
        Note over PID1: Ignora SIGTERM! Continua ad accettare traffico
        Note over Orch,PID1: Attesa inutile di stop_grace_period (default 10s)...
        Orch->>Kernel: 3b. Timeout scaduto! Invia SIGKILL (9)
        Kernel->>PID1: 4b. Terminazione immediata forzata (Exit Code 137)
        Note over DB: ❌ Richieste HTTP troncate (502 Bad Gateway)\n❌ Connessioni DB lasciate appese!
    end
```

### 1.3 Le 3 Regole per Risolvere il Problema del PID 1

1. **Usa sempre la *Exec Form* nel `Dockerfile`**:
   `ENTRYPOINT ["python3", "app.py"]` (mai `ENTRYPOINT python3 app.py` che mette `/bin/sh` come PID 1).
2. **Abilita `init: true` in Compose (o `--init` in `docker run`)**:
   Docker inietta automaticamente **`tini`** (`/dev/init`, un leggerissimo init system da poche decine di KB scritto in C) come **PID 1**, che avvia la tua applicazione come **PID 2**.
   * `tini` inoltra fedelmente `SIGTERM` e `SIGINT` alla tua applicazione.
   * `tini` esegue automaticamente il *reaping* di tutti i processi zombie (`waitpid`).
3. **Implementa l'handler `SIGTERM` nella tua applicazione**:
   Intercetta `SIGTERM`, imposta lo stato di *Readiness* a `false`, smetti di accettare nuove connessioni, attendi il completamento delle richieste attive, chiudi il pool del database ed esci con `sys.exit(0)`.

---

## 2. Decodificare gli Exit Codes dei Container in Produzione

Quando un container muore in produzione, la prima cosa che un System Designer guarda è `State.ExitCode` (`docker inspect`). Nei sistemi POSIX, quando un processo viene terminato da un segnale $N$, il suo Exit Code è **$128 + N$**:

| Exit Code | Formula / Segnale | Significato Tecnico | Diagnosi & Azione Architetturale |
| :---: | :---: | :--- | :--- |
| **`0`** | `exit(0)` | Terminazione volontaria pulita | Tutto regolare (es. job completato o Graceful Shutdown riuscito). |
| **`1`** | `exit(1)` | Errore applicativo generico | Eccezione non gestita, file di config mancante, connessione DB fallita all'avvio -> **Controlla `docker logs`**. |
| **`126`** | Docker / Kernel | Comando trovato ma **non eseguibile** | Manca il permesso `chmod +x` sullo script di entrypoint, o architettura CPU errata. |
| **`127`** | Docker / Shell | **Command not found** | Il binario nell'`ENTRYPOINT` non esiste nel `PATH`, oppure è un binario compilato per `glibc` eseguito su immagine `alpine` (`musl` dynamic linker mancante!). |
| **`137`** | $128 + 9$ (**`SIGKILL`**) | **Uccisione immediata forzata** | Due possibili cause:<br>1. **OOM Killer** del kernel ha ucciso il container per aver superato `--memory` -> Controlla `docker inspect --format '{{.State.OOMKilled}}' <id>`.<br>2. Il container non si è fermato entro 10s su `docker stop` ed è stato killato allo scadere del timeout. |
| **`139`** | $128 + 11$ (**`SIGSEGV`**) | **Segmentation Fault** | Accesso illegale alla memoria in codice nativo C/C++/Rust o modulo C di Python/Node. |
| **`143`** | $128 + 15$ (**`SIGTERM`**) | Terminazione gentile su richiesta | Il processo ha ricevuto `SIGTERM` da `docker stop` ed è uscito correttamente su richiesta del segnale. |

---

## 3. Defense-in-Depth: I 6 Livelli di Security Hardening del Container

La sicurezza dei container si progetta a strati concentrici (**Defense-in-Depth**): se un attaccante riesce a sfruttare una vulnerabilità nel codice web (es. Remote Code Execution in una libreria), i controlli del kernel devono impedirgli di compromettere il container, modificare i binari o evadere sull'host (**Container Escape**).

```mermaid
flowchart TB
    L1["1. Immagine Minimale (Distroless / Multi-Stage)\n-> Nessuna shell (/bin/sh), nessun curl/wget/apt per scaricare exploit"]
    L2["2. Utente Non-Root (USER 10001:10001)\n-> L'attaccante non ha UID 0 dentro il container"]
    L3["3. Read-Only Root Filesystem (--read-only + tmpfs /tmp:noexec)\n-> L'attaccante non può modificare il codice o salvare malware su disco"]
    L4["4. Drop Linux Capabilities (--cap-drop=ALL + no-new-privileges)\n-> Anche con un exploit setuid, il kernel blocca operazioni privilegiate"]
    L5["5. Seccomp & AppArmor / SELinux Profiles\n-> Filtra e blocca oltre ~44 system call pericolose del kernel (es. kexec, mount, bpf)"]
    L6["6. Cgroup Quotas (--memory, --cpus, --pids-limit) & Rete internal: true\n-> Impedisce Denial of Service (DoS/Fork Bomb) sull'host ed esfiltrazione dati"]

    L1 --> L2 --> L3 --> L4 --> L5 --> L6
```

### 3.1 Utente Non-Root (`USER`)
Di default, il processo dentro un container gira come **`root` (`UID 0`)**. Poiché il kernel è condiviso, `UID 0` dentro il container è lo stesso **`UID 0` sull'host** (a meno che non sia attivo User Namespace Remapping / Rootless Docker)! Se un attaccante evade dal mount namespace o sfrutta un bind mount mal configurato essendo `UID 0`, ha il controllo totale dell'host.
* **Fix**: Crea sempre un utente con UID alto (>10000, per non collidere con gli utenti di sistema dell'host) e senza shell di login:
  ```dockerfile
  RUN groupadd -g 10001 appgrp && useradd -u 10001 -g appgrp -s /sbin/nologin -M appusr
  USER 10001:10001
  ```

### 3.2 Linux Capabilities (`--cap-drop=ALL`)
Il kernel Linux divide i superpoteri tradizionali di `root` in circa 40 **Capabilities** granulari (`CAP_NET_ADMIN`, `CAP_SYS_ADMIN`, `CAP_CHOWN`, `CAP_SETUID`, `CAP_NET_RAW`, ecc.).
Di default, Docker assegna a ogni container 14 capabilities (inclusa `CAP_NET_RAW`, che permette di forgiare pacchetti raw/ARP spoofing, e `CAP_SETUID`). Un normale microservizio web che ascolta sulla porta `8080` **ha bisogno di ZERO capabilities**!
* **Fix**: Rimuovi **tutte** le capabilities con `--cap-drop=ALL` (`cap_drop: [ALL]` in Compose). Se per un motivo specifico (es. Nginx che deve fare bind sulla porta `80` < 1024) ne serve una sola, aggiungi solo quella: `cap_add: [NET_BIND_SERVICE]`.

### 3.3 `no-new-privileges`
Impostando `--security-opt=no-new-privileges:true`, il kernel Linux imposta un flag sul processo (e tutti i suoi futuri figli) che **impedisce a qualsiasi binario `setuid` o `setgid` (come `sudo`, `su`, `passwd`) di acquisire privilegi superiori** a quelli del processo padre.

### 3.4 Immutabilità a Runtime: `--read-only` Root Filesystem
Se un attaccante trova una vulnerabilità nel tuo codice, la prima cosa che tenta di fare è modificare un file `.py`/`.js` del server per inserire una backdoor o scrivere un binario malevolo su disco.
Se avvii il container con **`--read-only` (`read_only: true` in Compose)**, l'intero root filesystem (`/`) del container viene montato in **sola lettura a livello di kernel**! Qualsiasi tentativo di scrittura fallisce con `EROFS (Read-only file system)`.
* E se il runtime (es. Python/FastAPI/Nginx) ha bisogno di scrivere file temporanei in `/tmp`?
  Monti un piccolo `tmpfs` in RAM su `/tmp` con i flag di sicurezza **`noexec,nosuid,nodev`** (così anche se l'attaccante scrive un binario in `/tmp`, il kernel si rifiuta di eseguirlo grazie a `noexec`!):
  ```yaml
  read_only: true
  tmpfs:
    - /tmp:size=64M,noexec,nosuid,nodev
  ```

### 3.5 Il Pericolo Mortale di `--privileged` e `/var/run/docker.sock`
1. **Non usare MAI `--privileged` in produzione**: `--privileged` disattiva tutti gli isolamenti di sicurezza, assegna tutte le capabilities del kernel (`CAP_SYS_ADMIN`) ed espone tutti i dispositivi hardware dell'host (`/dev/sda`, ecc.) dentro il container. Un container `--privileged` può montare il disco dell'host in 1 riga di comando (`mount /dev/sda1 /mnt`) e prendere il controllo della macchina fisica.
2. **Attenzione a montare `/var/run/docker.sock`**: Dare a un container accesso in lettura/scrittura a `/var/run/docker.sock` equivale a **dargli accesso `root` incondizionato all'intero server host**! Perché quel container può semplicemente chiamare l'API Docker sul socket per avviare un nuovo container privilegiato con `-v /:/host` e modificare `/host/etc/shadow` sull'host. Se uno strumento di monitoraggio (es. Traefik, Portainer, Promtail) deve leggere i metadati dei container, usa un **Docker Socket Proxy** in sola lettura (che filtra solo `GET /containers/json` e blocca `POST /containers/create`).
