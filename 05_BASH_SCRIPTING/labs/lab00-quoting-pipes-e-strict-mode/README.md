# 🧪 Lab 00 (Tutorial Guidato): Script Difensivo, Quoting Sicuro, `getopts` e Cleanup con `trap`

> **Moduli di riferimento**: [Modulo 00 (Quoting & Parameter Expansion)](../../docs/00_Fondamenti_Shell_Variabili_e_Quoting.md) e [Modulo 02 (Strict Mode, `getopts` e `trap`)](../../docs/02_Controllo_Flusso_Funzioni_e_Strict_Mode.md).
> **Modalità**: *Learn by Doing* — Scriverai tu stesso uno strumento CLI Bash production-ready (`audit_dir.sh`) che non si rompe con nomi file contenenti spazi e si auto-pulisce sempre all'uscita.

---

## 🎯 Obiettivo Pratico

Costruire uno script eseguibile chiamato **`audit_dir.sh`** che:
1. Usa **`set -euo pipefail`** (Strict Mode).
2. Accetta i flag CLI **`-d <directory>`** (obbligatoria), **`-e <estensione>`** (opzionale, default `log`) e **`-h`** (help) tramite **`getopts`**.
3. Crea una directory temporanea di lavoro con **`mktemp -d`** e registra un **`trap cleanup EXIT`** che la elimina automaticamente sia in caso di successo che in caso di errore o `Ctrl+C`.
4. Conta i file e calcola il nome base senza estensione usando solo la **Parameter Expansion nativa** (`${file##*/}` e `${name%.*}`) senza rompersi su file con spazi nel nome (es. `"report finale 2026.log"`).

---

## 🛠️ Passo 1: Crea dei File di Test "Trappola" (con Spazi nel Nome!)

Nel terminale (dentro `05_BASH_SCRIPTING/labs/lab00-quoting-pipes-e-strict-mode`), crea una cartella di test con nomi file difficili:
```bash
mkdir -p ./test_data
touch "./test_data/access server 01.log" "./test_data/error app 02.log" "./test_data/notes.txt"
```

---

## 🛠️ Passo 2: Scrivi `audit_dir.sh` Passo dopo Passo

Crea il file **`audit_dir.sh`** e rendilo eseguibile (`chmod +x audit_dir.sh`):
1. Shebang `#!/usr/bin/env bash` + `set -euo pipefail`.
2. Definisci `TMP_DIR=$(mktemp -d)` e la funzione `cleanup()` agganciata a `trap cleanup EXIT`.
3. Scrivi il loop `while getopts ":d:e:h" opt; do ... done`.
4. Verifica che `TARGET_DIR` sia stata passata e sia una directory (`[[ -d "$TARGET_DIR" ]]`).
5. Scorri i file in modo sicuro con `find "$TARGET_DIR" -maxdepth 1 -type f -name "*.$EXT" -print0 | while IFS= read -r -d '' filepath; do ...`:
   * Ricava il nome file con `filename="${filepath##*/}"`.
   * Ricava il nome senza estensione con `stem="${filename%.*}"`.
   * Stampa il risultato e salva una riga di report in `"$TMP_DIR/report.txt"`.

<details>
<summary>💡 <b>Clicca qui per verificare il tuo <code>audit_dir.sh</code> dopo averlo scritto</b></summary>

```bash
#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR=""
EXT="log"
TMP_DIR=$(mktemp -d)

cleanup() {
    local code=$?
    rm -rf "$TMP_DIR"
    echo "[CLEANUP] Rimossa directory temporanea $TMP_DIR (exit=$code)" >&2
}
trap cleanup EXIT

usage() {
    echo "Uso: $0 -d <directory> [-e estensione]" >&2
}

while getopts ":d:e:h" opt; do
    case "$opt" in
        d) TARGET_DIR="$OPTARG" ;;
        e) EXT="$OPTARG" ;;
        h) usage; exit 0 ;;
        :) echo "Errore: -$OPTARG richiede un valore" >&2; exit 1 ;;
        \?) echo "Opzione sconosciuta: -$OPTARG" >&2; exit 1 ;;
    esac
done

if [[ -z "$TARGET_DIR" || ! -d "$TARGET_DIR" ]]; then
    echo "[ERROR] Specificare una directory valida con -d" >&2
    usage
    exit 1
fi

echo "[INFO] Scansione di '$TARGET_DIR' per file '*.$EXT'..."
while IFS= read -r -d '' filepath; do
    filename="${filepath##*/}"
    stem="${filename%.*}"
    printf '  -> File: "%s" | Base: "%s"\n' "$filename" "$stem" | tee -a "$TMP_DIR/report.txt"
done < <(find "$TARGET_DIR" -maxdepth 1 -type f -name "*.$EXT" -print0)
```
</details>

---

## 🛠️ Passo 3: Testa lo Script e Verifica il `trap EXIT`!

```bash
# 1. Test normale sui file .log con spazi:
./audit_dir.sh -d ./test_data -e log

# 2. Test di errore (directory inesistente): nota che [CLEANUP] gira COMUNQUE!
./audit_dir.sh -d ./cartella_che_non_esiste || echo "Uscito con errore gestito!"

# 3. Pulizia cartella di test
rm -rf ./test_data
```
