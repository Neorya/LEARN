# 🧪 Lab 00 (Tutorial Guidato): Permessi POSIX, Special Bits, Segnali e il Mistero del "File Fantasma" (`lsof`)

> **Moduli di riferimento**: [Modulo 00 (Permessi & FHS)](../../docs/00_Filesystem_FHS_Permessi_ACL_e_Utenti.md) e [Modulo 01 (Processi, Segnali & `lsof`)](../../docs/01_Processi_Segnali_Systemd_e_Journald.md).
> **Modalità**: *Learn by Doing* — Tutto si svolge in sicurezza dentro una cartella temporanea di lavoro senza bisogno di `sudo`!

---

## 🛠️ Esercizio 1: Permessi Ottali, `umask` e Directory `x` Bit

1. Crea una cartella di laboratorio temporanea:
   ```bash
   mkdir -p ./sandbox_permessi && cd ./sandbox_permessi
   ```
2. Crea uno script `segreto.sh` e verifica quali permessi di default gli sono stati assegnati dalla tua **`umask`** attuale:
   ```bash
   umask
   touch segreto.sh
   ls -l segreto.sh
   ```
3. Applica i permessi corretti da produzione (sola lettura/scrittura per te, zero accesso per gli altri: **`600`**), poi rendilo eseguibile solo per te (**`700`**) e verifica con `stat -c "%a %A %n" segreto.sh`:
   ```bash
   chmod 600 segreto.sh && stat -c "%a %A %n" segreto.sh
   chmod 700 segreto.sh && stat -c "%a %A %n" segreto.sh
   ```
4. **Test del bit `x` sulle Directory**:
   Crea una cartella `chiusa` e togli il bit `x` (`chmod 600 chiusa` — hai `rw-` ma NON `x`!). Prova a fare `cd chiusa`: cosa risponde il kernel? Rimetti `chmod 700 chiusa` per riaprirla!

---

## 🛠️ Esercizio 2: Riproduci dal Vivo il Bug del "File Cancellato che Occupa Ancora Disco" (`lsof` & `/proc/<PID>/fd`)

Questo è uno dei problemi più famosi dei colloqui da Linux System Administrator! Lo riproduciamo in 30 secondi in totale sicurezza:

1. Avvia un processo Python in background che apre un file `fantasma.log`, ci scrive dentro e lo tiene aperto per 120 secondi:
   ```bash
   python3 -c 'import time; f = open("fantasma.log", "w"); f.write("A"*1048576); f.flush(); time.sleep(120)' &
   GHOST_PID=$!
   echo "PID del processo fantasma: $GHOST_PID"
   ls -lh fantasma.log
   ```
2. **Ora cancella il file con `rm` mentre il processo è ancora vivo!**
   ```bash
   rm fantasma.log
   ls -lh fantasma.log 2>&1 || echo "Il file è sparito da ls!"
   ```
3. **Eppure quel megabyte di dati è ANCORA vivo sul disco del kernel!** Scoprilo ispezionando i File Descriptors del processo in `/proc/$GHOST_PID/fd` (oppure con `lsof -p $GHOST_PID`):
   ```bash
   ls -l /proc/$GHOST_PID/fd
   ```
   **Guarda la riga con `(deleted)`!** Puoi persino leggere ancora il contenuto di un file "cancellato" leggendo `/proc/$GHOST_PID/fd/3`!
4. Ora termina gentilmente il processo con **`SIGTERM`** (`kill $GHOST_PID`): solo in quel momento il kernel rilascia davvero l'inode e lo spazio su disco!
   ```bash
   kill -TERM $GHOST_PID
   cd .. && rm -rf ./sandbox_permessi
   ```
