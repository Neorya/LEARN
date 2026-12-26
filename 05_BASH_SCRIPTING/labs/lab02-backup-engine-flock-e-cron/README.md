# 🧪 Lab 02 (Tutorial Guidato): Backup Engine Enterprise con `flock`, Checksum SHA-256 e Rotazione

> **Modulo di riferimento**: [Modulo 04 — Pattern di Produzione (`flock`, Logging e `cron`)](../../docs/04_Pattern_Produzione_Locking_Logging_e_Cron.md).
> **Modalità**: *Learn by Doing* — Progetterai un vero script di backup da System Administrator (`backup_engine.sh`) resistente a esecuzioni concorrenti (`flock`), dotato di verifica integrità (`sha256sum`) e rotazione automatica (mantiene solo gli ultimi 3 backup!).

---

## 🎯 Requisiti Architetturali di `backup_engine.sh`

Scrivi uno script **`backup_engine.sh`** (e rendilo eseguibile con `chmod +x backup_engine.sh`) che rispetti questi 5 requisiti:
1. **Strict Mode**: `set -euo pipefail`.
2. **Mutua Esclusione Kernel (`flock`)**:
   Apre un lock sul file `/tmp/lab02_backup.lock` (FD `200`). Se un'altra istanza dello script sta già girando, stampa `[WARN] Backup già in corso, annullo esecuzione sovrapposta!` su `stderr` ed esce pulitamente con `exit 0`.
3. **Archiviazione & Checksum**:
   * Comprime la cartella `./source_data` in `./backups/backup_<YYYYMMDD_HHMMSS>.tar.gz` usando `tar -czf`.
   * Genera subito il file di integrità `.sha256` accanto all'archivio (`sha256sum ... > ...sha256`).
4. **Rotazione Automatica (Retention = ultimi 3 backup)**:
   Mantiene solo i **3 file `.tar.gz` più recenti** dentro `./backups/` eliminando automaticamente i più vecchi (e i rispettivi `.sha256`)!
5. **Simulazione Carico (`sleep 4`)**: aggiungi uno `sleep 4` dentro lo script per poter testare concretamente il blocco di **`flock`** lanciando due istanze in parallelo!

<details>
<summary>💡 <b>Verifica il tuo <code>backup_engine.sh</code> dopo averlo scritto</b></summary>

```bash
#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
SRC_DIR="$SCRIPT_DIR/source_data"
DEST_DIR="$SCRIPT_DIR/backups"
LOCK_FILE="/tmp/lab02_backup.lock"
KEEP_LAST=3

# 1. Mutua esclusione a livello kernel tramite flock (FD 200)
exec 200>"$LOCK_FILE"
if ! flock -n 200; then
    echo "[WARN] Un altro backup è già in esecuzione (lock attivo su $LOCK_FILE). Esco!" >&2
    exit 0
fi

mkdir -p "$DEST_DIR"
STAMP=$(date +%Y%m%d_%H%M%S)
ARCHIVE="$DEST_DIR/backup_${STAMP}.tar.gz"

echo "[INFO] Avvio backup di '$SRC_DIR' -> '$ARCHIVE'..."
sleep 4   # Simula un backup pesante per testare flock!
tar -czf "$ARCHIVE" -C "$SCRIPT_DIR" "source_data"
sha256sum "$ARCHIVE" > "${ARCHIVE}.sha256"
echo "[INFO] Backup completato e checksum verificato."

# 2. Rotazione: conserva solo gli ultimi $KEEP_LAST archivi
mapfile -t OLD_BACKUPS < <(ls -1t "$DEST_DIR"/backup_*.tar.gz 2>/dev/null | tail -n +$((KEEP_LAST + 1)))
for old in "${OLD_BACKUPS[@]}"; do
    echo "[ROTATE] Elimino backup obsoleto: ${old##*/}"
    rm -f "$old" "${old}.sha256"
done
```
</details>

---

## 🛠️ Passo 2: Testa `flock` (Concorrenza), `sha256sum` e la Rotazione!

```bash
# 1. Prepara dei dati di esempio
mkdir -p ./source_data
echo "Dati critici database" > ./source_data/dump.sql

# 2. TEST DI CONCORRENZA FLOCK: Lancia DUE istanze nello stesso secondo!
./backup_engine.sh &
sleep 1
./backup_engine.sh
wait
# Osserva: la seconda istanza viene immediatamente fermata dal kernel grazie a flock!

# 3. Verifica l'integrità crittografica del backup creato:
sha256sum -c ./backups/*.sha256

# 4. Pulizia finale
rm -rf ./source_data ./backups /tmp/lab02_backup.lock
```
