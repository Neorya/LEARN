# Modulo 01: File Descriptors, Redirection, Pipes, Process Substitution e Subshells

> **Obiettivo per il System Administrator**: Padroneggiare il vero cuore della filosofia Unix: *"Tutto è un file / stream di byte"*. Capire i **File Descriptors (`0`, `1`, `2`)** ti permette di separare i dati utili dagli errori, scrivere log puliti, combinare output di comandi al volo senza creare file temporanei su disco e non cadere nella trappola delle **Subshell**.

---

## 1. I Tre File Descriptors Standard di Ogni Processo Linux

Quando il kernel Linux avvia un processo, apre automaticamente **3 canali (File Descriptors)** numerati:

```mermaid
flowchart LR
    FD0["FD 0: stdin\n(Tastiera / File in ingresso)"] --> Proc["⚙️ Processo Linux\n(es. grep / awk / backup.sh)"]
    Proc --> FD1["FD 1: stdout\n(Output normale / Dati utili)"]
    Proc --> FD2["FD 2: stderr\n(Messaggi di errore / Diagnostica)"]
```

* **Perché separare `stdout` (`1`) e `stderr` (`2`) è fondamentale?**
  Così quando scrivi uno script che produce un JSON o una lista di IP su `stdout` (che verrà passata in pipe a `jq` o `awk`), eventuali messaggi di avviso o errore inviati su `stderr` (`echo "WARN: retry..." >&2`) **non corrompono i dati** nella pipe!

---

## 2. Tabella Completa delle Redirection (e la Trappola dell'Ordine!)

| Sintassi | Cosa fa esattamente | Esempio SysAdmin |
| :--- | :--- | :--- |
| **`>`** / **`>>`** | Redirige `stdout` (FD 1) su file: `>` **sovrascrive**, `>>` **accoda**. | `ls -la > elenco.txt` |
| **`2> err.log`** | Redirige **solo `stderr` (FD 2)** nel file `err.log`. | `find / -name "*.conf" 2> /dev/null` |
| **`> out.log 2>&1`** *(oppure `&> out.log`)* | Redirige **sia `stdout` che `stderr`** nello stesso file! | `./deploy.sh > deploy.log 2>&1` |
| **`>&2`** | Invia un messaggio del tuo script verso `stderr` (buona pratica per i log di errore!). | `echo "[ERROR] File mancante" >&2` |
| **`/dev/null`** | Il "buco nero" del kernel Linux: scarta istantaneamente tutto ciò che ci scrivi. | `command -v docker >/dev/null 2>&1` |
| **`\| tee file.log`** | **Sdoppiatore a T**: stampa lo stream sullo schermo **E** lo salva contemporaneamente nel file! (`tee -a` accoda). | `./backup.sh 2>&1 \| tee -a backup.log` |

> [!WARNING]
> **Perché l'ordine in `> file.log 2>&1` conta?!**
> Bash valuta le redirection **da sinistra a destra**:
> * **`cmd > file.log 2>&1`** ✅: Prima punta FD 1 (`stdout`) verso `file.log`, poi punta FD 2 (`stderr`) **dove punta in quel momento FD 1** (cioè `file.log`). Risultato: entrambi vanno in `file.log`.
> * **`cmd 2>&1 > file.log`** ❌: Prima punta FD 2 verso dove punta FD 1 in quel momento (lo schermo!), poi sposta FD 1 su `file.log`. Risultato: `stdout` va nel file, ma **`stderr` finisce comunque sullo schermo!**

---

## 3. Here-Documents (`<<'EOF'`), Here-Strings (`<<<`) e Process Substitution (`<(cmd)`)

### 3.1 Here-Document: Generare File di Configurazione Puliti dentro uno Script
* **`<<EOF`** (senza apici): Espande le variabili `$VAR` dentro il blocco (perfetto per generare config dinamiche!).
* **`<<'EOF'`** (con apici singoli attorno a `EOF`): **NON espande alcuna variabile `$`** (perfetto per scrivere blocchi `nginx.conf` che contengono `$host` o `$remote_addr` senza dover mettere `\$` ovunque!).

```bash
cat <<'EOF' > /etc/nginx/conf.d/app.conf
server {
    listen 80;
    location / {
        proxy_set_header Host $host;   # Protetto dagli apici su 'EOF'!
    }
}
EOF
```

### 3.2 Here-String (`<<<`)
Passa una singola stringa direttamente nello `stdin` di un comando senza fare `echo "$str" | cmd`:
```bash
read -r HOST PORT <<< "192.168.56.10 5432"
```

### 3.3 Process Substitution (`<(comando)`) — Il Superpotere del SysAdmin!
Alcuni comandi (come `diff`, `comm`, `paste`) richiedono **due file** come argomenti e non possono leggere da due pipe diverse.
Con **`<(comando)`**, Bash crea una named pipe `/dev/fd/63` in memoria e la passa come se fosse un vero file!
```bash
# Confronta in tempo reale i pacchetti installati su due server diversi SENZA creare alcun file su disco!
diff -u <(ssh server-a "dpkg -l | sort") <(ssh server-b "dpkg -l | sort")
```

---

## 4. La Trappola della Subshell (`(...)` vs `{ ...; }` e le Pipe!)

Quando usi una pipe **`cmd1 | cmd2`**, Bash esegue `cmd1` e `cmd2` in **due processi figli separati (Subshell)**.
Poiché un processo figlio Linux **non può mai modificare le variabili di ambiente del processo padre**, guarda cosa succede in questo bug classicissimo:

```bash
# ❌ BUG DELLA SUBSHELL: COUNT resterà 0 alla fine del ciclo!
COUNT=0
cat /etc/passwd | while IFS= read -r line; do
    ((COUNT++))
done
echo "Righe contate: $COUNT"   # Stampa 0! Perché il while era in una subshell!

# ✅ SOLUZIONE: Usa la redirection '< file' (o Process Substitution '< <(cmd)')!
COUNT=0
while IFS= read -r line; do
    ((COUNT++))
done < /etc/passwd
echo "Righe contate: $COUNT"   # Stampa il numero esatto!
```
