# Modulo 00: Fondamenti della Shell, Quoting, Parameter Expansion e Array

> **Obiettivo per il System Administrator**: Scrivere Bash senza "tirare a indovinare" tra apici singoli, doppi apici e graffe. Capire come Bash espande variabili e percorsi elimina il 90% dei bug catastrofici (come un `rm -rf $DIR/` che diventa `rm -rf /` se `$DIR` è vuota!).

---

## 1. Shebang, `PATH`, Builtins ed Exit Codes (`$?`)

Ogni script Bash professionale inizia alla riga 1 con lo **Shebang**:
```bash
#!/usr/bin/env bash
```
* *Perché `#!/usr/bin/env bash` invece di `#!/bin/bash`?* Perché cerca `bash` nel `PATH` di sistema, rendendo lo script portabile tra Debian, RHEL, Alpine, macOS e BSD (dove Bash si trova spesso in `/usr/local/bin/bash`).

### Come funziona l'Exit Code (`$?`)
In Linux, **ogni singolo comando che termina restituisce un numero intero da `0` a `255`** salvato nella variabile speciale **`$?`**:
* **`0`** = **Successo** (`true`).
* **`1` – `255`** = **Errore / Fallimento** (`false`).
* Operatori logici basati sull'Exit Code:
  * `cmd1 && cmd2`: esegue `cmd2` **solo se** `cmd1` ha restituito `0` (AND).
  * `cmd1 || cmd2`: esegue `cmd2` **solo se** `cmd1` ha fallito (`!= 0`) (OR).
  * `cmd1 ; cmd2`: esegue `cmd2` **comunque**, ignorando se `cmd1` ha fallito.

---

## 2. La Regola d'Oro del Quoting (`'...'` vs `"..."` vs Senza Apici)

Uno degli errori più gravi in Bash è lasciare le variabili senza virgolette (*unquoted*), causando **Word Splitting** (spezzamento sugli spazi) e **Globbing** (espansione indesiderata di `*` e `?`).

| Sintassi | Espande `$VAR` e `$(cmd)`? | Protegge Spazi e `*`? | Quando usarla |
| :--- | :---: | :---: | :--- |
| **`"$VAR"`** *(Doppi apici)* | **SÌ** | **SÌ** | **SEMPRE (95% dei casi)!** Passa il valore della variabile come un singolo argomento sicuro anche se contiene spazi (es. `rm -f "$file"`). |
| **`'testo $VAR'`** *(Apici singoli)* | **NO** (Letterale puro!) | **SÌ** | Quando vuoi passare una stringa **esattamente com'è** senza che Bash interpreti `$` (es. pattern `awk '{print $1}'`, regex `grep`, password con `$`). |
| **`$VAR`** *(Senza apici)* | SÌ | **NO!** | **Quasi MAI!** (Solo quando vuoi intenzionalmente dividere una lista di argomenti separati da spazi). |

### Command Substitution: Usa sempre `$(...)`, mai i backtick `` `...` ``
```bash
# ✅ Moderno, leggibile e annidabile:
TODAY=$(date +%Y-%m-%d)
HOST_IP=$(hostname -I | awk '{print $1}')

# ❌ Vecchio stile deprecato (difficile da leggere e annidare):
TODAY=`date +%Y-%m-%d`
```

---

## 3. Parameter Expansion Avanzata (`${VAR...}`): Velocità Pura senza Fork di Processi!

Un SysAdmin senior sa che chiamare `sed`, `awk` o `basename` dentro un ciclo da 10.000 iterazioni rallenta enormemente lo script perché il kernel deve fare 10.000 `fork()` + `exec()`. La **Parameter Expansion** nativa di Bash fa tutto in memoria in microsecondi!

| Sintassi `${...}` | Significato | Esempio Pratico (`FILE="/var/log/nginx/access.log.gz"`) |
| :--- | :--- | :--- |
| **`${VAR:-default}`** | Usa `default` se `VAR` è vuota o non definita. | `PORT="${APP_PORT:-8080}"` |
| **`${VAR:?messaggio}`** | **Fail-Fast!** Stampa `messaggio` ed **esce con errore** se `VAR` è vuota o non definita! | `: "${DB_PASSWORD:?ERRORE: Variabile DB_PASSWORD mancante!}"` |
| **`${#VAR}`** | Lunghezza della stringa in caratteri. | `${#FILE}` $\rightarrow$ `29` |
| **`${VAR#pattern}`** | Rimuove il match più **corto** dall'inizio (sinistra). | `${FILE#*/}` $\rightarrow$ `var/log/nginx/access.log.gz` |
| **`${VAR##pattern}`** | Rimuove il match più **lungo** dall'inizio (come `basename`!). | `${FILE##*/}` $\rightarrow$ `access.log.gz` |
| **`${VAR%pattern}`** | Rimuove il match più **corto** dalla fine (rimuove estensione!). | `${FILE%.gz}` $\rightarrow$ `/var/log/nginx/access.log` |
| **`${VAR%%pattern}`** | Rimuove il match più **lungo** dalla fine (come `dirname`!). | `${FILE%/*}` $\rightarrow$ `/var/log/nginx` |
| **`${VAR/old/new}`** | Sostituisce la prima occorrenza (`//old/new` = tutte!). | `${FILE//log/txt}` |
| **`${VAR,,}` / `${VAR^^}`** | Converte tutto in **minuscolo** / **MAIUSCOLO**. | `ENV="${ENV,,}"` |

---

## 4. Variabili Speciali e Array (`Indexed` & `Associative`)

### Le Variabili Posizionali di uno Script o Funzione
* `$0`: Nome dello script eseguito.
* `$1`, `$2`, ...: Primo, secondo argomento passato.
* `$#`: Numero totale di argomenti passati.
* **`"$@"`**: **Tutti gli argomenti** preservando gli spazi di ciascuno *(usa sempre `"$@"`, quasi mai `$*`)*.
* `$$`: PID del processo Bash corrente.
* `$!`: PID dell'ultimo processo avviato in background (`&`).

### Array Indicizzati e Associativi (Dizionari Chiave-Valore in Bash 4+)
```bash
# 1. Array indicizzato (lista sicura anche per nomi con spazi!)
SERVERS=("web-01.internal" "web-02.internal" "db-primary.internal")
for srv in "${SERVERS[@]}"; do
    echo "Controllo host: $srv"
done
echo "Totale server: ${#SERVERS[@]}"

# 2. Array associativo (mappa chiave -> valore)
declare -A SERVICE_PORTS=(
    [nginx]=80
    [postgres]=5432
    [redis]=6379
)
for svc in "${!SERVICE_PORTS[@]}"; do
    echo "Servizio $svc ascolta sulla porta ${SERVICE_PORTS[$svc]}"
done
```
