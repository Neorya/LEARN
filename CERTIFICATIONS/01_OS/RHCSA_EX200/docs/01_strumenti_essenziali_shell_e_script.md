# Capitolo 01 — Strumenti Essenziali, Shell, Permessi e Bash Scripting

Questo capitolo copre i primi due domini ufficiali dell'esame **RHCSA EX200**: *Understand and use essential tools* e *Create simple shell scripts*. Anche se molti candidati sottovalutano questi argomenti ritenendoli "di base", la padronanza di I/O redirection, espressioni regolari, permessi speciali, ACL e scripting Bash è fondamentale sia per completare i task dedicati in pochi minuti, sia per evitare errori fatali in tutti gli altri domini dell'esame.

---

## 1. File Descriptor, Redirezione I/O e Pipe

### 1.1 Architettura sotto il cofano
In Linux ogni processo avviato dal kernel riceve una tabella dei **File Descriptor (FD)** (visibile in `/proc/<PID>/fd/`). Per convenzione POSIX, i primi tre file descriptor sono aperti automaticamente dalla shell prima di eseguire il comando:

| FD | Nome POSIX | Dispositivo predefinito | Scopo |
| :-: | :--- | :--- | :--- |
| `0` | **stdin** (Standard Input) | Tastiera (`/dev/pts/N`) | Ingresso dati per il processo |
| `1` | **stdout** (Standard Output) | Terminale (`/dev/pts/N`) | Output normale del comando |
| `2` | **stderr** (Standard Error) | Terminale (`/dev/pts/N`) | Messaggi di errore e diagnostica |

```mermaid
flowchart LR
    IN["stdin (FD 0)"] --> PROC["Processo Linux"]
    PROC -->|"FD 1 (stdout)"| OUT["File / Pipe / Terminale"]
    PROC -->|"FD 2 (stderr)"| ERR["Log Errori / /dev/null / FD 1"]
```

### 1.2 Operatori di Redirezione Essenziali
L'ordine di valutazione delle redirezioni in Bash è **da sinistra a destra** — un dettaglio cruciale spesso fonte di errori.

| Sintassi | Significato | Esempio |
| :--- | :--- | :--- |
| `>` | Sovrascrive (tronca) `stdout` nel file | `ls -l /etc > /tmp/etc.txt` |
| `>>` | Appende `stdout` alla fine del file | `date >> /var/log/myjob.log` |
| `2>` | Redirige solo `stderr` (sovrascrive) | `find / -name "*.conf" 2> /dev/null` |
| `2>>` | Appende solo `stderr` | `tar -czf bkp.tar.gz /etc 2>> /tmp/err.log` |
| `&>` o `> file 2>&1` | Redirige **sia** `stdout` **sia** `stderr` nello stesso file | `dnf update -y &> /tmp/update.log` |
| `<` | Usa il file come `stdin` | `sort < /tmp/nomi.txt` |
| `<<EOF` | *Here-document* (input multi-riga fino al delimitatore) | `cat <<'EOF' > /etc/motd` |
| `<<< "testo"` | *Here-string* (passa una stringa come `stdin`) | `bc <<< "1024 * 5"` |

> [!WARNING]
> **Differenza critica tra `> file 2>&1` e `2>&1 > file`**:
> - `cmd > file 2>&1`: prima FD 1 viene puntato a `file`, poi FD 2 viene copiato da FD 1 (quindi entrambi vanno in `file`). **Corretto.**
> - `cmd 2>&1 > file`: prima FD 2 viene puntato dove punta attualmente FD 1 (il terminale), poi FD 1 viene spostato su `file`. Risultato: `stderr` rimane sul terminale! **Errato** se volevi catturare entrambi nel file.

### 1.3 Pipe (`|`) e `tee`
La pipe (`|`) crea un buffer anonimo nel kernel collegando `stdout` (FD 1) del comando a sinistra con `stdin` (FD 0) del comando a destra. Per convogliare anche `stderr` nella pipe si usa `|&` (abbreviazione Bash di `2>&1 |`).

Il comando `tee` legge da `stdin` e scrive contemporaneamente su `stdout` e su uno o più file:
```bash
# Salva l'output sia a schermo che su file (usando -a per append)
journalctl -u sshd --since today | tee -a /tmp/sshd_today.log | wc -l

# Trucco fondamentale con sudo: la redirezione > viene eseguita dalla shell NON privilegiata!
# ERRATO: sudo echo "vm.swappiness=10" > /etc/sysctl.d/99-swap.conf  (Permission denied!)
# CORRETTO:
echo "vm.swappiness=10" | sudo tee /etc/sysctl.d/99-swap.conf
```

---

## 2. Espressioni Regolari, `grep`, `sed`, `awk` e Filtri di Testo

### 2.1 Espressioni Regolari: BRE vs ERE
In Linux esistono due dialetti principali di regex usati dai tool GNU:
- **BRE (Basic Regular Expressions)** — default in `grep` e `sed`: caratteri come `+`, `?`, `|`, `(`, `)`, `{`, `}` sono letterali e vanno escapati (`\+`, `\|`, `\( \)`).
- **ERE (Extended Regular Expressions)** — attivati con `grep -E` e `sed -E`: `+`, `?`, `|`, `()`, `{n,m}` sono metacaratteri nativi.

| Metacarattere | Significato | Esempio (`grep -E`) |
| :--- | :--- | :--- |
| `^` / `$` | Inizio / fine riga | `^root:` (righe che iniziano con `root:`) |
| `.` | Qualsiasi singolo carattere (eccetto newline) | `r..t` (`root`, `r12t`) |
| `*` / `+` / `?` | 0 o più / 1 o più / 0 o 1 occorrenze | `go+gle` (`gogle`, `google`) |
| `[a-z0-9]` / `[^#]` | Classe di caratteri / classe negata | `^[^#]` (righe che non iniziano con `#`) |
| `{n,m}` | Da `n` a `m` ripetizioni | `[0-9]{1,3}\.[0-9]{1,3}` |
| `\|` | Alternativa OR | `^(PermitRootLogin\|PasswordAuthentication)` |
| `\<` / `\>` o `\b` | Confine di parola | `\bstratis\b` |

### 2.2 `grep` nei Task d'Esame
Un task classicissimo EX200 chiede: *"Trova tutte le righe nel file `/usr/share/dict/words` che contengono la stringa `ich` (o che iniziano con `...`) e salvale in `/root/lines` nell'ordine originale senza righe vuote"*.

```bash
# -i: case-insensitive | -v: inverti match | -n: numeri di riga | -r: ricorsivo | -E: ERE
# Rimuove commenti (#) e righe vuote/solo spazi da un file di configurazione
grep -Ev '^\s*(#|$)' /etc/ssh/sshd_config

# Trova esattamente la parola "seismic" salvando nell'ordine originale
grep 'seismic' /usr/share/dict/words > /root/wordlist

# Conta solo le occorrenze (-c) o mostra solo i nomi file che matchano (-l)
grep -rl "PermitRootLogin" /etc/ssh/
```

### 2.3 `sed` (Stream Editor)
`sed` elabora il testo riga per riga in un *pattern space* senza caricare l'intero file in memoria.

```bash
# Sostituzione di tutte le occorrenze (g) su file in-place (-i) con backup (.bak)
sed -i.bak 's/^SELINUX=permissive/SELINUX=enforcing/g' /etc/selinux/config

# Usa un delimitatore diverso da '/' (es. '#' o '|') quando manipoli path
sed -i 's|/var/www/html|/srv/www|g' /etc/httpd/conf/httpd.conf

# Stampa solo le righe dalla 10 alla 20 (-n sopprime stampa automatica, p stampa)
sed -n '10,20p' /etc/passwd

# Elimina tutte le righe vuote o commentate
sed -E '/^\s*(#|$)/d' /etc/chrony.conf
```

### 2.4 `awk` e Utilità di Elaborazione (`cut`, `sort`, `uniq`, `tr`, `find`)
`awk` tratta ogni riga come un record diviso in campi (`$1`, `$2`, ..., `$NF` ultimo campo, `$0` intera riga).

```bash
# Estrae username ($1) e shell ($7) degli utenti con UID >= 1000 da /etc/passwd
awk -F: '$3 >= 1000 && $3 < 65534 {print $1, $7}' /etc/passwd

# Somma la dimensione in KB della colonna 5 dell'output di ls -l
ls -l /var/log | awk '{sum += $5} END {print "Totale byte:", sum}'

# cut, sort, uniq combinati: top 5 shell più usate nel sistema
cut -d: -f7 /etc/passwd | sort | uniq -c | sort -nr | head -n 5
```

Il comando **`find`** è tra i più potenti e frequenti all'EX200 (es. *"Trova tutti i file di proprietà dell'utente `harry` e copiali in `/root/findresults` preservando i permessi"*):
```bash
# Trova file regolari (-type f) di proprietà di harry e li copia preservando attributi (-a)
mkdir -p /root/findresults
find / -user harry -type f -exec cp -a {} /root/findresults/ \; 2>/dev/null

# Trova file con bit SUID attivi (-perm /4000) più grandi di 10M modificati negli ultimi 7 giorni
find / -type f -perm /4000 -size +10M -mtime -7 2>/dev/null
```
> [!TIP]
> In `find -exec ... {} \;` il comando viene invocato una volta per ogni file; con `find -exec ... {} +` i file vengono raggruppati in poche invocazioni (più veloce, simile a `xargs`). Attenzione a usare `cp -a {} /dest/` con `\;` oppure `cp -a -t /dest/ {} +` (poiché `cp` vuole la destinazione alla fine se non usi `-t`).

---

## 3. Editor `vim` — Sopravvivenza e Produttività all'Esame

Su RHEL 9 `vim-enhanced` è l'editor di riferimento. Conoscere le modalità e pochi comandi risparmia decine di minuti:
- **Modalità Normale** (`Esc`): navigazione, copia/incolla, cancellazione, ricerca.
- **Modalità Inserimento** (`i`, `a`, `o`, `O`): scrittura testo.
- **Modalità Visuale** (`v` caratteri, `V` righe, `Ctrl+v` blocco verticale per commentare 20 righe insieme con `I#<Esc>`).
- **Modalità Comando** (`:`): salvataggio, sostituzioni, opzioni.

| Comando in `vim` | Azione |
| :--- | :--- |
| `gg` / `G` / `:42` | Vai alla prima riga / ultima riga / riga 42 |
| `/pattern` (`n` / `N`) | Cerca avanti (prossima / precedente occorrenza) |
| `dd` / `5dd` / `yy` / `p` | Taglia 1 riga / 5 righe / copia riga / incolla sotto |
| `u` / `Ctrl+r` | Undo / Redo |
| `:%s/vecchio/nuovo/gc` | Sostituisci in tutto il file chiedendo conferma |
| `:set nu` / `:set paste` | Mostra numeri di riga / disattiva auto-indent per incollare senza sballare YAML/conf |
| `:wq` / `:x` / `:q!` | Salva ed esci / salva solo se modificato ed esci / esci senza salvare |

---

## 4. Archiviazione e Compressione (`tar`, `gzip`, `bzip2`, `xz`)

`tar` (*Tape Archive*) aggrega file e directory in un singolo stream preservando permessi, ownership e timestamp, ma **non comprime** da solo: invoca un compressore esterno tramite flag dedicati.

| Compressore | Flag `tar` | Estensione | Velocità | Rapporto di Compressione |
| :--- | :---: | :--- | :--- | :--- |
| `gzip` | `-z` | `.tar.gz` / `.tgz` | Molto veloce | Medio |
| `bzip2` | `-j` | `.tar.bz2` | Media | Buono |
| `xz` | `-J` | `.tar.xz` | Lenta | Massimo |

```bash
# Crea un archivio compresso con bzip2 di /usr/local
# -c: create | -j: bzip2 | -v: verbose | -f: file archivio (SEMPRE ultimo flag prima del nome file!)
tar -cjvf /root/backup.tar.bz2 /usr/local

# Crea archivio preservando contesti SELinux e ACL (fondamentale in produzione/backup completi)
tar --selinux --acls --xattrs -czf /root/etc_full.tar.gz /etc

# Lista il contenuto di un archivio SENZA estrarlo (-t)
tar -tf /root/backup.tar.bz2

# Estrae in una directory specifica (-C) — tar riconosce automaticamente la compressione in estrazione!
mkdir -p /tmp/restore
tar -xvf /root/backup.tar.bz2 -C /tmp/restore
```

> [!IMPORTANT]
> Quando crei un archivio da un path assoluto (es. `/etc/hosts`), `tar` rimuove automaticamente lo `/` iniziale (`tar: Removing leading '/' from member names`) per sicurezza, in modo che l'estrazione non sovrascriva accidentalmente i file di sistema. Non usare `-P` se non espressamente richiesto.

---

## 5. Inode, Hard Link e Soft (Symbolic) Link

Ogni file su un filesystem POSIX (`xfs`, `ext4`) è rappresentato da un **inode** (struttura dati su disco che memorizza metadati: UID, GID, permessi, dimensione, timestamp, contatore di link, puntatori ai blocchi dati). Il **nome del file** non sta nell'inode, ma nella directory, che è una semplice tabella di mappatura `nome -> numero inode`.

```mermaid
flowchart TD
    D1["Directory A: file1.txt"] --> IN["Inode #45120 (Link Count = 2, Dati su disco)"]
    D2["Directory B: hardlink.txt"] --> IN
    D3["Directory C: symlink.txt (Inode #45199)"] -.->|"Punta al percorso testuale '/dirA/file1.txt'"| D1
```

| Caratteristica | Hard Link (`ln src dst`) | Soft / Symbolic Link (`ln -s src dst`) |
| :--- | :--- | :--- |
| **Numero Inode** | Identico all'originale (`ls -i`) | Inode proprio e distinto |
| **Attraversa filesystem diversi?** | **No** (gli inode sono locali al filesystem) | **Sì** |
| **Supporta directory?** | **No** (vietato per evitare loop nel DAG) | **Sì** |
| **Se elimini il file originale?** | I dati **sopravvivono** finché il link count non scende a `0` | Il link diventa **dangling (rotto)** |
| **Dimensione su disco** | 0 byte aggiuntivi (condivide i blocchi) | Lunghezza in byte della stringa del percorso |

```bash
# Hard link
ln /tmp/originale.txt /tmp/hard.txt

# Soft link (usa SEMPRE path assoluti per evitare link rotti se sposti il symlink!)
ln -s /etc/httpd/conf/httpd.conf /root/httpd.conf.link

# Verifica inode (-i) e link count (seconda colonna)
ls -li /tmp/originale.txt /tmp/hard.txt /root/httpd.conf.link
```

---

## 6. Permessi Linux: UGO, Permessi Speciali, `umask` e ACL POSIX

### 6.1 Permessi Standard (UGO — User, Group, Others)
Ogni file/directory ha 9 bit base (`rwxrwxrwx`), valutati dal kernel in ordine stretto (**User → Group → Others**: il primo match vince e ferma la valutazione!).

| Permesso | Valore Ottale | Effetto su File | Effetto su Directory |
| :--- | :-: | :--- | :--- |
| `r` (Read) | `4` | Leggere il contenuto | Elencare i nomi dei file (`ls`) |
| `w` (Write) | `2` | Modificare il contenuto | Creare, rinominare o **eliminare** file nella directory (indipendentemente dai permessi del file stesso!) |
| `x` (Execute) | `1` | Eseguire come binario/script | **Attraversare** (`cd`) e accedere agli inode dei file interni |

> [!TIP]
> Su una directory, `r` senza `x` permette di vedere i nomi ma non i metadati (`ls -l` dà errori); `x` senza `r` permette di aprire un file di cui conosci già il nome esatto, ma non di fare `ls`. Usare `X` maiuscola in `chmod -R g+rwX /dir` applica il bit `x` **solo alle directory** e ai file che lo avevano già, evitando di rendere eseguibili tutti i file di testo!

### 6.2 Permessi Speciali: SUID, SGID e Sticky Bit
Oltre ai 9 bit UGO esistono 3 bit speciali (prima cifra ottale su 4 cifre, es. `2770`):

| Permesso Speciale | Ottale | Simbolo | Effetto su File | Effetto su Directory |
| :--- | :-: | :-: | :--- | :--- |
| **SUID** (Set User ID) | `4000` | `u+s` (`rws` / `rwS`) | Il processo viene eseguito con l'EUID del **proprietario del file** (es. `/usr/bin/passwd`) | Nessun effetto su Linux |
| **SGID** (Set Group ID) | `2000` | `g+s` (`rws` / `rwS`) | Il processo viene eseguito con l'EGID del gruppo del file | **Fondamentale EX200**: i nuovi file/sottodirectory creati all'interno **ereditano il gruppo della directory** invece del gruppo primario dell'utente |
| **Sticky Bit** | `1000` | `o+t` (`rwt` / `rwT`) | Ignorato su Linux moderno | Solo il **proprietario del file**, il proprietario della directory o `root` possono **eliminare/rinominare** i file all'interno (es. `/tmp` con `1777`) |

*(Nota: la lettera minuscola `s`/`t` indica che anche il bit `x` sottostante è attivo; la maiuscola `S`/`T` indica che il bit `x` manca).*

**Pattern d'esame — Directory Collaborativa:**
```bash
# Crea /shared/sysadmins di proprietà del gruppo sysadmins, accessibile solo al gruppo,
# dove ogni file creato eredita il gruppo sysadmins e nessuno può cancellare i file altrui
mkdir -p /shared/sysadmins
chown root:sysadmins /shared/sysadmins
chmod 3770 /shared/sysadmins   # 3 = SGID (2) + Sticky (1), 770 = rwxrwx---
```

### 6.3 `umask` (User File Creation Mask)
La `umask` sottrae (bitwise AND con il complemento) permessi dai valori massimi di creazione:
- **File regolari**: base `0666` (mai eseguibili per default)
- **Directory**: base `0777`

Esempi:
- `umask 0022` (default per `root` e utenti di sistema) → file `0644` (`rw-r--r--`), directory `0755` (`rwxr-xr-x`).
- `umask 0002` (default utenti regolari RHEL 9 con User Private Group) → file `0664` (`rw-rw-r--`), directory `0775` (`rwxrwxr-x`).
- `umask 0027` → file `0640`, directory `0750`.

Per renderla persistente: per un singolo utente in `~/.bashrc`, per tutto il sistema in `/etc/profile` o `/etc/bashrc` (o file dedicato in `/etc/profile.d/umask.sh`).

### 6.4 ACL POSIX (`getfacl` e `setfacl`)
I permessi UGO gestiscono un solo proprietario e un solo gruppo. Le **Access Control List (ACL)** estendono il modello permettendo di assegnare permessi granulari a multipli utenti e gruppi specifici. Un file con ACL mostra un `+` alla fine dei permessi in `ls -l` (es. `-rw-rwxr--+`).

```bash
# Visualizza le ACL correnti di un file
getfacl /var/tmp/fstab

# Assegna lettura/scrittura a natasha e NESSUN permesso (---) a harry su /var/tmp/fstab
setfacl -m u:natasha:rw-,u:harry:--- /var/tmp/fstab

# Imposta ACL di DEFAULT (d:) su una directory: i nuovi file/dir creati erediteranno queste ACL!
setfacl -m d:g:developers:rwx /srv/progetto

# Rimuove una specifica entry (-x) o tutte le ACL estese (-b)
setfacl -x u:harry /var/tmp/fstab
setfacl -b /var/tmp/fstab
```

> [!WARNING]
> **Il campo `mask` nelle ACL**: la `mask` rappresenta il **permesso massimo effettivo** che qualsiasi utente nominato (named user), il gruppo proprietario o qualsiasi gruppo nominato può ottenere. Se esegui `chmod g-w file` su un file con ACL, `chmod` modifica in realtà la **mask ACL**, limitando silenziosamente anche gli utenti con ACL `rw-` (che vedrai in `getfacl` come `#effective:r--`)! Usa `setfacl -m m::rwx file` per ripristinare la mask.

---

## 7. Bash Scripting per l'Esame EX200

Lo scripting all'EX200 non richiede programmi complessi, ma precisione assoluta su: **shebang**, **permessi di esecuzione**, **parametri posizionali**, **exit code**, **test condizionali** e **cicli**.

### 7.1 Variabili Speciali e Exit Codes
Ogni comando restituisce un **exit status** intero tra `0` (successo) e `1–255` (errore):
- `$?`: exit code dell'ultimo comando eseguito.
- `$0`: nome dello script.
- `$1`, `$2`, ...: argomenti posizionali passati allo script.
- `$#`: numero totale di argomenti passati.
- `$@`: tutti gli argomenti separati (usare sempre `"$@"` tra virgolette).

### 7.2 Test Condizionali (`[[ ... ]]` vs `[ ... ]`)
In Bash preferisci sempre `[[ ... ]]` (costrutto interno più sicuro contro spazi e variabili vuote):

| Test | Significato |
| :--- | :--- |
| `-e "$f"` / `-f "$f"` / `-d "$f"` | Esiste / è file regolare / è directory |
| `-r "$f"` / `-w "$f"` / `-x "$f"` | Leggibile / scrivibile / eseguibile |
| `-z "$s"` / `-n "$s"` | Stringa vuota / stringa non vuota |
| `"$a" == "$b"` / `"$a" != "$b"` | Uguaglianza / disuguaglianza stringhe |
| `-eq`, `-ne`, `-gt`, `-ge`, `-lt`, `-le` | Confronti **numerici interi** (`==`, `!=`, `>`, `>=`, `<`, `<=`) |
| `&&` / `\|\|` | AND logico / OR logico |

### 7.3 Esempio Completo in Stile Esame EX200
*"Crea uno script `/usr/local/bin/myresearch` che cerca tutti i file in `/usr` con dimensione inferiore a 10M e bit SGID attivo, scrivendone il percorso in `/root/myfiles`. Se lo script viene invocato con un argomento diverso da `start` o `stop`, stampa su stderr `Usage: $0 {start|stop}` ed esce con codice 1."*

```bash
#!/bin/bash
# /usr/local/bin/check_env.sh
set -u

if [[ $# -ne 1 ]]; then
    echo "Usage: $0 {redhat|fedora}" >&2
    exit 1
fi

case "$1" in
    redhat)
        echo "fedora"
        ;;
    fedora)
        echo "redhat"
        ;;
    *)
        echo "Usage: $0 {redhat|fedora}" >&2
        exit 1
        ;;
esac
exit 0
```

Esempio con ciclo `for` e `while` per leggere un file riga per riga (es. creare utenti da lista):
```bash
#!/bin/bash
# /usr/local/bin/batch_users.sh
USERLIST="${1:-/root/userlist.txt}"

if [[ ! -r "$USERLIST" ]]; then
    echo "Errore: file $USERLIST non leggibile" >&2
    exit 2
fi

while IFS= read -r username; do
    # Salta righe vuote o commenti
    [[ -z "$username" || "$username" == \#* ]] && continue

    if id "$username" &>/dev/null; then
        echo "Utente $username già esistente"
    else
        useradd -m -s /bin/bash "$username"
        echo "Utente $username creato (exit=$?)"
    fi
done < "$USERLIST"
```

Non dimenticare mai:
```bash
chmod +x /usr/local/bin/check_env.sh
# Verifica sintassi senza eseguire lo script!
bash -n /usr/local/bin/check_env.sh
```

---

## 8. Documentazione Offline all'Esame

Senza Internet, la documentazione integrata in RHEL 9 è la tua arma segreta:

```bash
# Aggiorna il database di ricerca man (se necessario)
mandb

# Cerca tutte le man page che menzionano "selinux" o "timer" (-k = apropos)
man -k selinux
man -k systemd.timer

# Sezioni man più utili:
# 1 = comandi utente | 5 = formati file di configurazione | 8 = comandi di amministrazione
man 5 passwd
man 5 fstab
man 5 crontab
man 7 selinux
man nmcli-examples

# Documentazione ed esempi pronti dei pacchetti installati
ls /usr/share/doc/
```

---

## 9. Trappole d'Esame EX200

1. **Ordine errato di `2>&1`**: scrivere `cmd 2>&1 > out.log` manda `stderr` sul terminale e non nel file. Usa sempre `cmd > out.log 2>&1` o `cmd &> out.log`.
2. **Dimenticare `chmod +x` o lo shebang `#!/bin/bash`** negli script: lo script fallisce con `Permission denied` quando il grader lo invoca direttamente come `/usr/local/bin/mioscript`.
3. **Output su `stdout` invece di `stderr`**: se il task specifica *"print to standard error"*, devi usare `echo "..." >&2`.
4. **`find -exec cp` su file con lo stesso nome**: se il task chiede di copiare tutti i file dell'utente `X` in una directory, verifica se chiede di preservare la struttura o semplicemente copiarli con `cp -a {} /dest/ \;` (e assicurati che `/dest/` esista già con `mkdir -p`, altrimenti `cp` sovrascrive un file chiamato `/dest`!).
5. **ACL vs `chmod`**: impostare `setfacl` e poi eseguire `chmod g-w` altera la mask ACL e invalida i permessi effettivi degli utenti nominati. Imposta prima i permessi base (`chown`/`chmod`) e **per ultime** le ACL (`setfacl`), verificando sempre con `getfacl`.
6. **Symlink relativi**: creare `ln -s ../etc/hosts /tmp/h` si rompe se il symlink viene spostato; usa sempre percorsi assoluti come target del symlink.
7. **Caratteri invisibili / spazi nei script**: usare `[ $VAR == "foo" ]` senza virgolette fallisce con errore di sintassi se `$VAR` è vuota. Usa sempre `[[ "$VAR" == "foo" ]]`.
