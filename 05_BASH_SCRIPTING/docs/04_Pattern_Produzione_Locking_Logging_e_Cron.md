# Modulo 04: Pattern di Produzione — Locking (`flock`), Sicurezza, `cron` e `ShellCheck`

> **Obiettivo per il System Administrator**: Portare uno script Bash in produzione in modo che non corrompa mai i dati, non avvii mai due backup sovrapposti quando un job rallenta, funzioni in modo identico sia da terminale che da `cron`/`systemd`, e sia validato staticamente prima del rilascio.

---

## 1. Prevenire le Race Conditions con `flock` (Mutua Esclusione a Livello Kernel)

**Lo scenario da incubo in produzione**:
Hai un cron job che gira ogni 5 minuti per sincronizzare un database o fare un backup. Un giorno il server è lento e il backup dura **8 minuti**. Al minuto 5, `cron` lancia una **seconda istanza** dello stesso script contemporaneamente alla prima! Le due istanze scrivono nello stesso archivio, saturano il disco e corrompono il backup!

### ✅ La Soluzione del Kernel Linux: `flock` (Advisory File Lock)
Inserisci queste **3 righe** in cima a qualsiasi script periodico:
```bash
LOCK_FILE="/tmp/my_backup.lock"
exec 200>"$LOCK_FILE"
flock -n 200 || { echo "[WARN] Un'altra istanza dello script è già in esecuzione! Esco." >&2; exit 0; }
```
* **Come funziona sotto il cofano?**
  1. `exec 200>"$LOCK_FILE"` apre il file di lock sul File Descriptor `200` del processo Bash.
  2. `flock -n 200` chiede al kernel Linux un lock esclusivo **non bloccante (`-n`)** su quel descrittore. Se un altro processo detiene già il lock, restituisce subito errore e la seconda istanza esce pulitamente.
  3. **Perché è superiore ai vecchi file `.pid`?** Perché il lock è gestito dal **kernel Linux**: anche se lo script viene ucciso brutalmente con `kill -9` (SIGKILL) o il server va in crash, il kernel chiude automaticamente il File Descriptor `200` e **rilascia il lock istantaneamente** (zero "stale lock file" che bloccano i backup per settimane!).

---

## 2. Le 4 Trappole di `cron` (e Perché Oggi si Preferiscono i `systemd.timer`)

Quando uno script "funziona perfettamente nel mio terminale ma fallisce sempre in `cron`", la causa è quasi sempre una di queste 4:
1. **`PATH` Minimalissimo**: `cron` esegue i job con `PATH=/usr/bin:/bin`. I comandi in `/usr/local/bin` (es. `docker`, `kubectl`, `aws`, `terraform`) non vengono trovati! → **Fix**: Definisci sempre `export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"` in cima allo script (o nel crontab).
2. **Directory di lavoro (`$PWD`) diversa**: `cron` parte dalla home dell'utente, non dalla cartella dello script! → **Fix**: Ricava sempre il percorso reale della cartella dello script con:
   ```bash
   SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
   ```
3. **Carattere `%` nel Crontab**: In `crontab`, il carattere `%` significa *"nuova riga"*! Un comando come `date +%Y%m%d` scritto direttamente nel crontab si rompe a meno di scriverlo `date +\%Y\%m\%d` (o meglio: metti sempre la logica in uno script `.sh`!).
4. **Silenzio sui fallimenti**: Redirigi sempre `stdout` e `stderr` verso un file di log o verso `logger -t mio-backup` (che scrive direttamente in `systemd-journald`!).

---

## 3. Debugging Avanzato (`set -x`, `PS4`) e Analisi Statica (`ShellCheck`)

### Tracciamento Chirurgico con `PS4`
Se lanci `bash -x mio_script.sh`, Bash stampa ogni riga prima di eseguirla. Se imposti la variabile **`PS4`**, ottieni anche **numero di riga, nome file e nome della funzione** come un vero debugger:
```bash
export PS4='+(${BASH_SOURCE}:${LINENO}): ${FUNCNAME[0]:+${FUNCNAME[0]}(): }'
bash -x ./mio_script.sh
```

### Analisi Statica Obbligatoria: `shellcheck`
Prima di committare qualsiasi script Bash su Git (o in una pipeline CI/CD), passa sempre il file a **`shellcheck`** (disponibile su Linux o via Docker `docker run --rm -v "$PWD:/mnt" koalaman/shellcheck:stable mio_script.sh`): intercetta variabili non quotate, subshell trap, errori di sintassi e bashismi prima che raggiungano la produzione!
