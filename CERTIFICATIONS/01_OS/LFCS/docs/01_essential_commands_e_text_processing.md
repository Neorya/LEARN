# Capitolo 1 — Essential Commands, Text Processing e Gestione Processi

> **Dominio LFCS**: *Essential Commands* — **Peso d'esame: 20%**  
> **Obiettivo**: padroneggiare la navigazione e manipolazione del filesystem Linux, l'archiviazione e compressione, la redirezione I/O, l'elaborazione avanzata di flussi di testo con espressioni regolari (`grep`, `sed`, `awk`), l'editing con `vim` e il controllo completo dei processi e dei segnali POSIX.

---

## 1. Filesystem Hierarchy Standard (FHS) e Architettura VFS

Su Linux tutto è rappresentato sotto un unico albero gerarchico radicato in `/` (*root*). Il **Virtual File System (VFS)** del kernel astrae i filesystem reali (`ext4`, `xfs`, `tmpfs`, `procfs`, `sysfs`) dietro un'unica interfaccia POSIX (`open`, `read`, `write`, `stat`).

```mermaid
flowchart TD
    ROOT["/ (Root Filesystem)"]
    ROOT --> ETC["/etc (Configurazioni statiche host)"]
    ROOT --> VAR["/var (Dati variabili: log, spool, cache)"]
    ROOT --> USR["/usr (Binari utente, librerie, doc)"]
    ROOT --> PROC["/proc (Pseudo-FS kernel e processi)"]
    ROOT --> SYS["/sys (Pseudo-FS hardware e driver)"]
    ROOT --> DEV["/dev (File di dispositivo a blocchi/caratteri)"]
    ROOT --> RUN["/run (Dati runtime volatili tmpfs)"]
    ROOT --> BOOT["/boot (Kernel vmlinuz, initramfs, GRUB)"]
    ROOT --> OPT["/opt (Software di terze parti)"]
    ROOT --> TMP["/tmp (File temporanei con sticky bit)"]
```

| Directory | Scopo Tecnico e Note Operative |
| :--- | :--- |
| `/bin`, `/sbin` | Su Ubuntu LTS moderni sono symlink a `/usr/bin` e `/usr/sbin` (*usrmerge*). Contengono i binari essenziali e di amministrazione. |
| `/boot` | Kernel (`vmlinuz-*`), immagine RAM iniziale (`initrd.img-*`), configurazione GRUB (`/boot/grub/grub.cfg`). |
| `/dev` | Gestita da `udev`/`devtmpfs`. Contiene device a blocchi (`sda`, `nvme0n1`, `loop0`) e a caratteri (`null`, `zero`, `urandom`, `tty*`). |
| `/etc` | File di configurazione di sistema (testo puro). Non dovrebbe contenere binari. |
| `/home`, `/root` | Home directory degli utenti standard (`/home/<user>`) e dell'amministratore (`root` in `/root`). |
| `/proc` | Filesystem virtuale in RAM: espone `/proc/<PID>/` per ogni processo e `/proc/sys/` per il tuning del kernel a runtime. |
| `/sys` | Interfaccia `sysfs` verso il modello dispositivi del kernel (bus PCI, interfacce di rete, dischi, cgroups). |
| `/run` | Montato in `tmpfs` (RAM): contiene file PID, socket di `systemd`, lockfile. Azzerato a ogni reboot. |
| `/var` | Dati che crescono nel tempo: `/var/log`, `/var/spool/cron`, `/var/lib` (database, container, stato servizi), `/var/cache`. |
| `/tmp`, `/var/tmp` | Directory temporanee scrivibili da tutti (`1777`, sticky bit attivo). `/tmp` viene ripulita al reboot; `/var/tmp` sopravvive al reboot. |

---

## 2. Inode, Hard Link e Symbolic (Soft) Link

Ogni file in un filesystem POSIX è descritto da due strutture distinte:
1. **Inode** (*Index Node*): struttura numerica univoca all'interno di un singolo filesystem che contiene metadati (UID, GID, permessi, dimensione, timestamp `atime`/`mtime`/`ctime`, link count, puntatori ai blocchi dati), **ma NON il nome del file**.
2. **Directory Entry (dentry)**: mappa un nome leggibile a un numero di inode.

| Caratteristica | Hard Link (`ln src dst`) | Symbolic / Soft Link (`ln -s src dst`) |
| :--- | :--- | :--- |
| **Numero di inode** | Identico al file sorgente (`ls -i`) | Proprio inode distinto (tipo `l`) |
| **Cross-filesystem** | **No** (gli inode sono locali al singolo FS) | **Sì** (punta a un percorso, non a un inode) |
| **Link a directory** | **No** (vietato per evitare cicli nel grafo) | **Sì** |
| **Eliminazione del sorgente** | I dati **sopravvivono** finché il *link count* > 0 e nessun processo tiene aperto il FD | Diventa un **dangling/broken symlink** |
| **Dimensione** | Condivide gli stessi blocchi del sorgente | Lunghezza in byte della stringa del percorso target |

```bash
# Verifica inode e link count
touch /tmp/originale.txt
ln /tmp/originale.txt /tmp/hardlink.txt
ln -s /tmp/originale.txt /tmp/softlink.txt
ls -li /tmp/originale.txt /tmp/hardlink.txt /tmp/softlink.txt
```
Output tipico:
```text
524291 -rw-r--r-- 2 root root  0 Nov 30 10:15 /tmp/hardlink.txt
524291 -rw-r--r-- 2 root root  0 Nov 30 10:15 /tmp/originale.txt
524292 lrwxrwxrwx 1 root root 18 Nov 30 10:15 /tmp/softlink.txt -> /tmp/originale.txt
```
> **Nota critica sugli inode**: un filesystem può esaurire gli inode (`df -i` al 100%) anche con gigabyte di spazio libero (`df -h`), tipicamente a causa di milioni di piccoli file in `/var/spool` o `/tmp`.

---

## 3. Ricerca File: `find` e `locate`

### `find` — Ricerca live sul filesystem
`find` percorre realmente l'albero delle directory in tempo reale e valuta espressioni booleane (AND implicito, `-o` OR, `!` o `-not` NOT, parentesi `\(...\)`).

| Predicato / Azione | Significato ed Esempio |
| :--- | :--- |
| `-name` / `-iname` | Match sul nome (globbing), case-sensitive / case-insensitive: `-iname "*.conf"` |
| `-type` | Tipo file: `f` (regular), `d` (directory), `l` (symlink), `b` (block), `c` (char), `s` (socket) |
| `-size` | Dimensione: `+100M` (>100 MiB), `-50k` (<50 KiB), `0c` (vuoti). Attenzione: `-size 10M` cerca tra 9 e 10 MiB! |
| `-mtime` / `-mmin` | Modifica dati in giorni / minuti: `-mtime -7` (ultimi 7 gg), `-mtime +30` (più vecchi di 30 gg) |
| `-atime` / `-ctime` | Accesso / modifica metadati (permessi, ownership, link) |
| `-user` / `-group` / `-nouser` | Proprietario, gruppo o file orfani (UID/GID non presenti in `/etc/passwd` o `/etc/group`) |
| `-perm` | Permessi esatti (`0644`), tutti i bit (`-4000` SUID), almeno un bit (`/022` scrivibile da group o others) |
| `-maxdepth N` | Limita la profondità di discesa (va messo **prima** dei predicati di filtro) |
| `-exec cmd {} \;` | Esegue `cmd` una volta per ogni file trovato |
| `-exec cmd {} +` | Passa i file in batch (come `xargs`), drasticamente più veloce |
| `-delete` | Elimina i file trovati (implica `-depth`; testare sempre prima con `-print`) |

Esempi d'esame reali:
```bash
# Trovare tutti i file con SUID o SGID attivi in /usr e salvare la lista ignorando gli errori di permesso
find /usr -type f \( -perm -4000 -o -perm -2000 \) 2>/dev/null > /root/suid_sgid.txt

# Copiare tutti i file .log modificati negli ultimi 2 giorni e più grandi di 10 MiB preservando gli attributi
find /var/log -type f -name "*.log" -mtime -2 -size +10M -exec cp -a {} /backup/logs/ \;

# Trovare file senza proprietario valido e assegnarli a root:root
find / -xdev \( -nouser -o -nogroup \) -exec chown root:root {} +
```
*(Il flag `-xdev` o `-mount` impedisce a `find` di scendere in altri filesystem montati come `/proc`, `/sys`, NFS).*

### `locate` / `plocate` — Ricerca su database indicizzato
`locate` interroga un database binario pre-indicizzato (`/var/lib/plocate/plocate.db`), quindi è istantaneo ma non vede i file creati dopo l'ultimo aggiornamento dell'indice.
```bash
sudo updatedb           # Aggiorna il database dell'indice
locate -i sshd_config   # Ricerca case-insensitive
locate -c "*.service"   # Conta le occorrenze
```

---

## 4. Archiviazione e Compressione (`tar`, `gzip`, `bzip2`, `xz`)

`tar` (*Tape Archive*) aggrega file e metadati (permessi, ownership, timestamp, symlink, ACL/xattr con `--acls --xattrs`) in un singolo stream, delegando opzionalmente la compressione a un algoritmo esterno.

| Algoritmo | Estensione | Flag `tar` | Velocità | Rapporto Compressione | Comando Standalone |
| :--- | :--- | :---: | :--- | :--- | :--- |
| Nessuno | `.tar` | *(nessuno)* | Massima | 1:1 (solo archivio) | — |
| **gzip** | `.tar.gz` / `.tgz` | `-z` | Alta | Medio | `gzip` / `gunzip` / `zcat` |
| **bzip2** | `.tar.bz2` | `-j` | Media | Buono | `bzip2` / `bunzip2` / `bzcat` |
| **xz** | `.tar.xz` | `-J` | Bassa (compressione) | **Massimo** | `xz` / `unxz` / `xzcat` |

```bash
# Creare un archivio compresso xz preservando permessi, escludendo cache
tar -cJpf /backup/etc_backup.tar.xz --exclude='*.cache' /etc

# Ispezionare il contenuto senza estrarre (-t = list, -v = verbose)
tar -tvf /backup/etc_backup.tar.xz

# Estrarre in una directory specifica (-C) — tar auto-rileva la compressione in estrazione!
mkdir -p /tmp/restore
tar -xvf /backup/etc_backup.tar.xz -C /tmp/restore

# Estrarre un singolo file dall'archivio (nota: tar rimuove lo '/' iniziale)
tar -xvf /backup/etc_backup.tar.xz -C /tmp/restore etc/fstab

# Comprimere un singolo file mantenendo l'originale (-k = keep)
gzip -k -9 /var/log/syslog.1
```

---

## 5. Redirezione I/O, File Descriptor e Pipe

Ogni processo Linux apre di default tre **File Descriptor (FD)**:
- `0` — `stdin` (Standard Input)
- `1` — `stdout` (Standard Output)
- `2` — `stderr` (Standard Error)

```mermaid
flowchart LR
    IN["stdin (FD 0)"] --> PROC["Processo / Comando"]
    PROC --> OUT["stdout (FD 1)"]
    PROC --> ERR["stderr (FD 2)"]
    OUT --> PIPE["| comando2 oppure > file"]
    ERR --> NULL["2>/dev/null oppure 2>&1"]
```

| Operatore | Comportamento Tecnico |
| :--- | :--- |
| `> file` / `>> file` | Redirige `stdout` (FD 1) sovrascrivendo / accodando |
| `2> file` / `2>> file` | Redirige `stderr` (FD 2) sovrascrivendo / accodando |
| `> file 2>&1` o `&> file` | Redirige sia `stdout` che `stderr` sullo stesso file. **L'ordine conta**: `2>&1 > file` manda `stderr` sul vecchio `stdout` (terminale) prima di redirigere `stdout`! |
| `< file` | Usa `file` come `stdin` |
| `<< 'EOF'` | *Here-document* (con `'EOF'` quotato disabilita l'espansione di `$VAR` e `$(cmd)`) |
| `<<< "stringa"` | *Here-string* (passa una stringa come `stdin`) |
| `cmd1 \| cmd2` | Pipe: collega `stdout` di `cmd1` a `stdin` di `cmd2` |
| `cmd1 \|& cmd2` | Collega sia `stdout` che `stderr` di `cmd1` a `stdin` di `cmd2` |
| `cmd \| tee -a file` | Duplica lo stream: scrive su `stdout` **e** su `file` (`-a` per append) |
| `cmd \| xargs -n1 ...` | Converte `stdin` in argomenti da riga di comando (`-0` con `find -print0` per nomi con spazi) |

---

## 6. Elaborazione Avanzata del Testo (`grep`, `sed`, `awk`, `cut`, `sort`, `uniq`, `tr`)

### 6.1 Espressioni Regolari (BRE vs ERE)
- **BRE** (*Basic Regular Expressions*, default di `grep` e `sed`): metacaratteri `+`, `?`, `|`, `(`, `)`, `{`, `}` richiedono il backslash (`\+`, `\|`).
- **ERE** (*Extended Regular Expressions*, `grep -E`, `sed -E`, `awk`): metacaratteri attivi direttamente senza backslash.

Ancore e classi POSIX: `^` (inizio riga), `$` (fine riga), `.` (qualsiasi carattere), `*` (0+), `+` (1+), `?` (0 o 1), `{n,m}` (ripetizioni), `[[:digit:]]`, `[[:alpha:]]`, `[[:space:]]`, `\<...\>` o `\b` (confine di parola).

### 6.2 `grep` — Filtraggio per pattern
```bash
# Ricerca ricorsiva, case-insensitive, con numero di riga, solo in file .conf
grep -rin --include="*.conf" "PermitRootLogin" /etc/ssh/

# Escludere commenti e righe vuote da un file di configurazione (fondamentale all'esame!)
grep -Ev '^\s*(#|$)' /etc/ssh/sshd_config

# Estrarre solo la parte che fa match (-o) con contesto (-A after, -B before, -C both)
grep -Eo '([0-9]{1,3}\.){3}[0-9]{1,3}' /var/log/auth.log | sort -u
grep -C 2 "Failed password" /var/log/auth.log
```

### 6.3 `sed` — Stream Editor
`sed` elabora il testo riga per riga nel *pattern space* senza caricare l'intero file in RAM.
```bash
# Sostituzione globale in-place (-i) con backup (.bak)
sed -i.bak 's/old_host/new_host/g' /etc/hosts

# Usare un delimitatore alternativo (# o |) quando ci sono path con '/'
sed -i 's|/var/www/html|/srv/webapp|g' /etc/nginx/sites-available/default

# Eliminare righe vuote e commenti
sed -E '/^\s*(#|$)/d' /etc/sysctl.conf

# Stampare solo le righe dalla 10 alla 20 (-n sopprime l'output automatico)
sed -n '10,20p' /etc/passwd

# Sostituire solo sulle righe che contengono un pattern (indirizzamento per regex)
sed -i '/^#PermitRootLogin/s/^#//' /etc/ssh/sshd_config
```

### 6.4 `awk` — Linguaggio di elaborazione colonnare
Struttura: `awk 'BEGIN { ... } /pattern/ { azione } END { ... }' file`.  
Variabili built-in: `$0` (intera riga), `$1..$NF` (campi), `NF` (numero campi), `NR` (numero riga), `FS` (separatore input, `-F`), `OFS` (separatore output).

```bash
# Stampare nome utente e shell per tutti gli utenti con UID >= 1000
awk -F: '$3 >= 1000 && $3 < 65534 { printf "%-15s %s\n", $1, $7 }' /etc/passwd

# Calcolare la somma dei byte trasferiti (colonna 10) da un log Nginx/Apache
awk '{ sum += $10 } END { print "Totale MiB:", sum/1024/1024 }' /var/log/nginx/access.log

# Contare le richieste per IP sorgente ($1) e ordinare per frequenza decrescente
awk '{ count[$1]++ } END { for (ip in count) print count[ip], ip }' /var/log/nginx/access.log | sort -rn | head -n 10
```

### 6.5 Pipeline Classica: `cut`, `sort`, `uniq`, `tr`, `wc`
```bash
# Estrarre gli utenti con shell /bin/bash, ordinarli alfabeticamente e contarli
grep '/bin/bash$' /etc/passwd | cut -d: -f1 | sort | wc -l

# Top 5 shell più usate nel sistema (uniq richiede input ordinato!)
cut -d: -f7 /etc/passwd | sort | uniq -c | sort -rn | head -n 5

# Convertire maiuscole in minuscole e comprimere spazi multipli (-s squeeze)
echo "  ERROR   DISK   FULL " | tr '[:upper:]' '[:lower:]' | tr -s ' '
```

---

## 7. Editor di Testo: `vim` Essenziale per l'Esame

All'esame LFCS `vim` è sempre disponibile e superiore a `nano` su file lunghi (`/etc/ssh/sshd_config`, `/etc/sysctl.conf`).

| Modalità / Comando | Azione |
| :--- | :--- |
| `i` / `a` / `o` / `O` | Insert (prima del cursore / dopo / nuova riga sotto / nuova riga sopra) |
| `Esc` | Torna in **Normal mode** |
| `dd` / `5dd` / `yy` / `p` | Taglia 1 riga / 5 righe / copia riga / incolla sotto |
| `u` / `Ctrl+r` | Undo / Redo |
| `gg` / `G` / `:42` | Prima riga / ultima riga / vai alla riga 42 |
| `/pattern` / `n` / `N` | Cerca avanti / occorrenza successiva / precedente |
| `:%s/vecchio/nuovo/gc` | Sostituisci in tutto il file con conferma (`g` globale, `c` confirm) |
| `:set nu` / `:set paste` | Mostra numeri di riga / disabilita auto-indent durante incolla |
| `:wq` / `:x` / `:q!` | Salva ed esci / salva se modificato ed esci / esci senza salvare |

---

## 8. Gestione Processi, Priorità e Segnali POSIX

Ogni processo ha un **PID** (Process ID), un **PPID** (Parent PID) e uno stato nel kernel:
- `R` (*Running/Runnable*): in esecuzione su CPU o in coda di scheduling.
- `S` (*Interruptible Sleep*): in attesa di un evento/I/O (risponde ai segnali).
- `D` (*Uninterruptible Sleep*): in attesa di I/O disco/kernel — **non può essere ucciso nemmeno con `SIGKILL`** finché la syscall non termina.
- `T` (*Stopped*): sospeso (`SIGSTOP`/`SIGTSTP`).
- `Z` (*Zombie / Defunct*): processo terminato il cui exit code non è ancora stato letto (`wait()`) dal padre. Per rimuoverlo si invia un segnale al **PPID**, non allo zombie.

### Ispezione e Ricerca Processi
```bash
# Vista BSD completa di tutti i processi con uso CPU/RAM
ps aux --sort=-%mem | head -n 10

# Vista gerarchica padre-figlio (albero dei processi)
ps -ef --forest
pstree -p

# Trovare PID per nome o utente (evita grep | awk fragili)
pgrep -af nginx
pgrep -u www-data -l
```

### Priorità di Scheduling (`nice` e `renice`)
Il CFS/EEVDF scheduler di Linux usa un valore di **niceness** da **`-20`** (massima priorità) a **`+19`** (minima priorità). Default: `0`. Solo `root` (o `CAP_SYS_NICE`) può impostare valori negativi o ridurre il valore `nice` di un processo.

```bash
# Avviare un processo con bassa priorità (+15)
nice -n 15 tar -cJf /backup/home.tar.xz /home

# Modificare la priorità di un processo già in esecuzione (PID 4521)
sudo renice -n -5 -p 4521

# Modificare la priorità di tutti i processi di un utente
sudo renice -n 10 -u appuser
```

### Segnali POSIX (`kill`, `pkill`, `killall`)

| Segnale | Numero | Comportamento | Intercettabile? |
| :--- | :---: | :--- | :---: |
| `SIGHUP` | `1` | Hangup — convenzionalmente forza i demoni a **ricaricare la configurazione** senza interrompere il servizio | Sì |
| `SIGINT` | `2` | Interrupt da tastiera (`Ctrl+C`) | Sì |
| `SIGKILL` | `9` | Terminazione immediata forzata dal kernel (nessun cleanup!) | **No** |
| `SIGTERM` | `15` | Richiesta di terminazione pulita (default di `kill`) | Sì |
| `SIGSTOP` | `19` | Sospende il processo | **No** |
| `SIGCONT` | `18` | Riprende un processo sospeso | Sì |

```bash
kill -l                 # Elenca tutti i segnali
kill -HUP 1234          # Ricarica configurazione del PID 1234
kill -15 1234           # Terminazione pulita (equivalente a: kill 1234)
kill -9 1234            # Terminazione forzata (solo se SIGTERM fallisce)
pkill -u baduser -TERM  # Termina tutti i processi dell'utente baduser
```

### Job Control in Shell
- `comando &` — avvia in background.
- `Ctrl+Z` — sospende il job in foreground (`SIGTSTP`).
- `jobs -l` — elenca i job della shell con PID.
- `bg %1` / `fg %1` — riprende il job 1 in background / foreground.
- `nohup comando > out.log 2>&1 &` — immunizza il processo da `SIGHUP` alla chiusura della sessione SSH.

---

## 9. Documentazione Locale all'Esame

Le sezioni del manuale `man` sono numerate; conoscere i numeri fa risparmiare minuti preziosi:
- **Sezione 1**: comandi utente (`man 1 passwd`)
- **Sezione 5**: formati di file e configurazioni (`man 5 passwd`, `man 5 fstab`, `man 5 crontab`)
- **Sezione 7**: concetti, convenzioni, regex (`man 7 regex`, `man 7 systemd.time`)
- **Sezione 8**: comandi di amministrazione di sistema (`man 8 mount`, `man 8 ip`)

```bash
man -k "cron"           # Cerca nelle descrizioni delle man page (equivalente ad apropos)
whatis passwd           # Mostra tutte le sezioni in cui esiste 'passwd'
man 5 systemd.timer     # Apre direttamente la sezione 5
ls /usr/share/doc/      # Documentazione, esempi di config e README dei pacchetti installati
```

---

## 10. Trappole d'Esame LFCS (Capitolo 1)

1. **Ordine delle redirezioni**: scrivere `comando 2>&1 > output.log` **NON** manda `stderr` nel file! La forma corretta è sempre `comando > output.log 2>&1` (oppure `comando &> output.log` in Bash).
2. **`uniq` senza `sort`**: `uniq` elimina solo le righe duplicate **adiacenti**. Se il task chiede di rimuovere duplicati o contare occorrenze, usa sempre `sort | uniq -c` (o `sort -u`).
3. **`find -perm`**: `-perm 4000` cerca file con **esattamente** `4000` (cioè `---S------`, quasi mai voluto!). Per trovare file che *hanno* il bit SUID attivo insieme ad altri permessi, usa il trattino `-perm -4000` (o la barra `-perm /4000`).
4. **Dangling symlink con percorsi relativi**: `ln -s file.txt /tmp/link.txt` crea un link relativo alla directory in cui risiede il link (`/tmp/file.txt`), **non** alla directory corrente! All'esame usa sempre **percorsi assoluti** per il target di `ln -s`.
5. **Spazi nei nomi file con `xargs`**: `find . -name "*.log" | xargs rm` fallisce su file con spazi. Usa `find . -name "*.log" -print0 | xargs -0 rm` oppure `find . -name "*.log" -exec rm {} +`.
6. **Valori `nice` invertiti**: un numero `nice` più **basso** (`-10`) significa priorità più **alta**; un numero più **alto** (`+15`) significa priorità più **bassa**.
