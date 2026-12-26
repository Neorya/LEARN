# 💻 Bash Scripting Professionale & Automazione per System Administrator

Benvenuto nel corso **Bash Scripting & Text Processing per System Administrator e SRE**.
Che tu stia scrivendo un `ENTRYPOINT` per un container Docker, un `provision.sh` per Vagrant, un hook per CI/CD o uno script di emergenza alle 3 di notte su un server Linux di produzione, **Bash è il linguaggio collante universale dell'infrastruttura**.

Questo corso ti porta **dalle basi del quoting e dei file descriptor fino allo scripting difensivo di produzione** (`set -euo pipefail`, `trap`, `flock`, `awk`, `sed`, `jq` e `getopts`).

---

## 📚 Materiali PDF Pronti per lo Studio

1. 📘 **[`Bash_SysAdmin_Masterbook.pdf`](./Bash_SysAdmin_Masterbook.pdf)**
   *Manuale completo di Bash Scripting per SysAdmin*: quoting, parameter expansion, file descriptors & pipes, strict mode, `trap`, text processing (`grep`, `sed`, `awk`, `jq`, `xargs`), locking con `flock` e best practice per `cron`.
2. ⚡ **[`Bash_Architecture_CheatSheet.pdf`](./Bash_Architecture_CheatSheet.pdf)**
   *Riferimento rapido 1-pagina landscape*: tutte le espansioni `${VAR...}`, test `[[ ... ]]`, redirections (`2>&1`, `/dev/null`, `<(cmd)`), one-liner `awk`/`sed`/`jq` e template dello script difensivo di produzione.

---

## 🗺️ Mappa del Corso (`docs/`)

```mermaid
flowchart LR
    M0["00. Shell, Variabili,\nQuoting & Expansion"] --> M1["01. Redirection, Pipes,\nFD & Subshells"]
    M1 --> M2["02. Flusso, Funzioni,\nStrict Mode & Trap"]
    M2 --> M3["03. Text Processing:\ngrep, sed, awk, jq"]
    M3 --> M4["04. Produzione: flock,\nLogging, Cron & Lint"]
```

* **[Modulo 00 — Fondamenti della Shell, Quoting, Parameter Expansion e Array](./docs/00_Fondamenti_Shell_Variabili_e_Quoting.md)**
  * *Cosa imparerai*: Come Bash interpreta una riga di comando, Exit Codes (`$?`), perché `"$var"` ti salva da bug disastrosi, Parameter Expansion (`${VAR:-default}`, `${file%.*}`, `${path##*/}`), Command Substitution `$(...)` e Array associativi (`declare -A`).
* **[Modulo 01 — File Descriptors, Redirection, Pipes, Process Substitution e Subshells](./docs/01_Redirection_Pipes_FileDescriptors_e_Subshells.md)**
  * *Cosa imparerai*: `stdin (0)`, `stdout (1)`, `stderr (2)`; perché l'ordine tra `> file.log 2>&1` e `2>&1 > file.log` cambia tutto; `tee`, Here-Docs (`<<'EOF'`), Process Substitution (`diff <(cmd1) <(cmd2)`) e perché una variabile modificata dentro una pipe sparisce (Subshell trap!).
* **[Modulo 02 — Controllo del Flusso, Funzioni, `getopts`, Strict Mode e `trap`](./docs/02_Controllo_Flusso_Funzioni_e_Strict_Mode.md)**
  * *Cosa imparerai*: `[[ ... ]]` vs `[ ... ]`, `case`, leggere file riga per riga senza rompere gli spazi (`while IFS= read -r line`), funzioni con `local`, parsing di flag CLI con `getopts`, **Strict Mode (`set -euo pipefail`)** e gestione segnali/cleanup con **`trap`**.
* **[Modulo 03 — Text Processing Avanzato: `grep`, `sed`, `awk`, `jq` e `xargs -P`](./docs/03_Text_Processing_Grep_Sed_Awk_e_Jq.md)**
  * *Cosa imparerai*: Analizzare milioni di righe di log in 2 secondi combinando `grep -E`, `sort | uniq -c`, `sed`, **`awk`** (colonne, filtri, calcoli, aggregazioni con array associativi), **`jq`** (interrogare JSON da Docker/Kubernetes/API) e parallelismo su tutti i core CPU con **`xargs -P`**.
* **[Modulo 04 — Script di Produzione: Locking (`flock`), Logging Strutturato, `cron` e `ShellCheck`](./docs/04_Pattern_Produzione_Locking_Logging_e_Cron.md)**
  * *Cosa imparerai*: Impedire l'esecuzione simultanea di due istanze dello stesso script con **`flock`**, creare file temporanei sicuri (`mktemp`), evitare le trappole di **`cron`** (ambiente ridotto, `PATH`), debugging avanzato (`set -x`, `PS4`) e analisi statica con `shellcheck`.

---

## 🧪 Laboratori Pratici Guidati Passo-Passo (`labs/`)

| Laboratorio | Tutorial Passo-Passo | Cosa Costruirai |
| :--- | :--- | :--- |
| **Lab 00: Script Difensivo, Quoting, `getopts` e `trap`** | [`labs/lab00-quoting-pipes-e-strict-mode/README.md`](./labs/lab00-quoting-pipes-e-strict-mode/README.md) | Scrivere una CLI Bash robusta con `set -euo pipefail`, parsing di argomenti (`-d`, `-v`, `-h`), gestione sicura di nomi file con spazi e pulizia garantita con `trap EXIT`. |
| **Lab 01: Log Analyzer ad Alte Prestazioni (`awk`, `sed`, `jq`)** | [`labs/lab01-log-analyzer-awk-sed-jq/README.md`](./labs/lab01-log-analyzer-awk-sed-jq/README.md) | Generare un log HTTP + JSON realistico e costruire uno script che calcola Top IP, distribuzione status code (`2xx`/`4xx`/`5xx`) e latenza media usando `awk` e `jq`. |
| **Lab 02: Backup Engine Enterprise con `flock` e Checksum** | [`labs/lab02-backup-engine-flock-e-cron/README.md`](./labs/lab02-backup-engine-flock-e-cron/README.md) | Progettare uno script di backup con archivio `.tar.gz`, verifica `sha256sum`, rotazione automatica degli ultimi $N$ backup e protezione contro esecuzioni parallele tramite **`flock`**. |
