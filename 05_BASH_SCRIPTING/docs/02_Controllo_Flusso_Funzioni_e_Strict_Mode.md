# Modulo 02: Controllo del Flusso, Funzioni, `getopts`, Strict Mode e `trap`

> **Obiettivo per il System Administrator**: Trasformare fragili script "usa e getta" in **strumenti operativi affidabili e auto-pulenti**. In questo modulo studiamo `[[ ... ]]`, cicli sicuri su file, funzioni modulari con `local`, parsing di flag CLI con `getopts`, lo **Strict Mode (`set -euo pipefail`)** e i gestori di segnale **`trap`**.

---

## 1. Test Condizionali: Perché Usare Sempre `[[ ... ]]` invece di `[ ... ]`

In Bash esistono due sintassi per i test: il vecchio comando POSIX `[ ... ]` (`test`) e la parola chiave moderna di Bash **`[[ ... ]]`**.
Usa **sempre `[[ ... ]]`** negli script Bash perché:
1. Non fa word-splitting sulle variabili vuote (niente errori `[: =: unary operator expected`).
2. Supporta gli operatori logici `&&` e `||` direttamente all'interno.
3. Supporta il pattern matching (`== *.log`) e le **Regex native (`=~`)**!

### Tabella dei Test Essenziali da SysAdmin
| Categoria | Test | Significato |
| :--- | :--- | :--- |
| **File / Directory** | `-f "$p"`, `-d "$p"`, `-e "$p"`, `-L "$p"` | Esiste ed è: file regolare (`-f`), directory (`-d`), qualsiasi cosa (`-e`), symlink (`-L`). |
| **Permessi / Vuoto** | `-r "$p"`, `-w "$p"`, `-x "$p"`, `-s "$p"` | Leggibile, scrivibile, eseguibile, **non vuoto (`size > 0`)**. |
| **Stringhe** | `-z "$s"`, `-n "$s"`, `"$a" == "$b"`, `"$s" =~ ^[0-9]+$` | Vuota (`-z`), non vuota (`-n`), uguale, fa match con la regex (`=~`). |
| **Numeri Interi** | `-eq`, `-ne`, `-gt`, `-ge`, `-lt`, `-le` | Uguale, diverso, maggiore, maggiore-uguale, minore, minore-uguale *(oppure usa il contesto aritmetico `(( a > b ))`!)*. |

---

## 2. Leggere File e Cicli in Modo Sicuro

```bash
# ✅ L'UNICO modo 100% sicuro per leggere un file riga per riga (preserva spazi e backslash):
while IFS= read -r line; do
    [[ -z "$line" || "$line" == \#* ]] && continue   # Salta righe vuote e commenti
    echo "Elaboro: $line"
done < /etc/hosts

# ✅ Usare 'case' invece di lunghe catene if/elif:
case "${1:-}" in
    start)   echo "Avvio servizio..." ;;
    stop)    echo "Arresto servizio..." ;;
    restart) echo "Riavvio servizio..." ;;
    *)       echo "Uso: $0 {start|stop|restart}" >&2; exit 1 ;;
esac
```

---

## 3. Funzioni con `local` e Parsing Professionale di Flag con `getopts`

In Bash, **di default tutte le variabili definite dentro una funzione sono GLOBALI!** Usa sempre la parola chiave **`local`** per evitare collisioni accidentali tra funzioni diverse.

```bash
log_info() {
    local msg="$1"
    printf '[%s] [INFO] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$msg"
}

# Parsing professionale dei flag da riga di comando (es: ./script.sh -e prod -v)
ENV="dev"
VERBOSE=false

while getopts ":e:vh" opt; do
    case "$opt" in
        e) ENV="$OPTARG" ;;
        v) VERBOSE=true ;;
        h) echo "Uso: $0 [-e dev|prod] [-v]"; exit 0 ;;
        :) echo "Errore: l'opzione -$OPTARG richiede un argomento." >&2; exit 1 ;;
        \?) echo "Opzione sconosciuta: -$OPTARG" >&2; exit 1 ;;
    esac
done
shift $((OPTIND - 1))   # Sposta $1 sugli eventuali argomenti posizionali rimanenti
```

---

## 4. L'Unofficial Bash Strict Mode (`set -euo pipefail`) e il Cleanup con `trap`

Di default, se un comando fallisce a metà di uno script Bash, **Bash ignora l'errore e continua ad eseguire le righe successive** (con risultati spesso disastrosi!).
Per evitare questo, ogni script da System Administrator inizia con lo **Strict Mode**:

```bash
#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'
```

* **`set -e` (`errexit`)**: Termina immediatamente lo script se qualsiasi comando restituisce un Exit Code diverso da `0` (eccetto dentro `if`, `while`, `||` o `&&`).
* **`set -u` (`nounset`)**: Termina immediatamente con errore se tenti di usare una variabile non inizializzata (impedisce il famigerato bug `rm -rf "$UNSET_VAR/"` $\rightarrow$ `rm -rf /`!).
* **`set -o pipefail`**: Di default, in una pipe `cmd_che_fallisce | grep foo`, Bash controlla solo l'exit code dell'ultimo comando (`grep`). Con `pipefail`, se **qualsiasi** comando nella pipe fallisce, l'intera pipe restituisce errore!

### Garantire la Pulizia Anche in Caso di Crash o `Ctrl+C`: `trap`
Se il tuo script crea file temporanei o avvia un tunnel di rete, cosa succede se l'utente preme `Ctrl+C` (`SIGINT`) o lo script esce per un errore (`set -e`)?
Con **`trap cleanup EXIT`**, Bash garantisce che la funzione `cleanup` venga eseguita **SEMPRE** prima che il processo muoia!

```bash
TMP_DIR=$(mktemp -d)

cleanup() {
    local exit_code=$?
    rm -rf "$TMP_DIR"
    echo "[CLEANUP] Rimossa directory temporanea $TMP_DIR (exit=$exit_code)" >&2
}

trap cleanup EXIT
```
