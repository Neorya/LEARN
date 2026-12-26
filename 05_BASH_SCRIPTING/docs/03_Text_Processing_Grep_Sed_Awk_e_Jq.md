# Modulo 03: Text Processing ad Alte Prestazioni — `grep`, `sed`, `awk`, `jq` e `xargs -P`

> **Obiettivo per il System Administrator**: Quando un server è sotto attacco DDoS o un microservizio restituisce errori `500`, non hai tempo di scrivere uno script Python da 50 righe o aprire un file di log da 4 GB in un editor di testo. Combinando **`grep`**, **`sed`**, **`awk`**, **`jq`** e **`xargs`** in pipeline Unix puoi estrarre metriche, aggregazioni e risposte in **meno di 2 secondi**.

---

## 1. `grep` (Ricerca Veloce con Regex) e `sort | uniq -c`

```bash
# -E: Extended Regex | -i: case-insensitive | -v: inverti match | -C 3: mostra 3 righe di contesto
grep -E "ERROR|FATAL" /var/log/app.log

# -o: stampa SOLO la parte che fa match (es. estrai tutti gli indirizzi IPv4 da un file!)
grep -Eo '([0-9]{1,3}\.){3}[0-9]{1,3}' /var/log/nginx/access.log | sort | uniq -c | sort -nr | head -n 10
```
> **La combo `sort | uniq -c | sort -nr | head -n 10`**: è probabilmente il one-liner più usato dai SysAdmin al mondo! Conta le frequenze di qualsiasi cosa (Top 10 IP, Top 10 URL in errore, Top 10 processi) e le ordina in modo decrescente (`-n` numerico, `-r` reverse).

---

## 2. `sed` (Stream Editor: Sostituzioni ed Editing Non-Interattivo)

`sed` legge uno stream riga per riga e applica trasformazioni al volo (o direttamente sul file con **`-i`**, usando `-i.bak` per creare prima un backup automatico!).

```bash
# 1. Sostituisci tutte le occorrenze ('g' = global) usando '|' come delimitatore (utile per URL/path!)
sed -i.bak 's|http://old-api:8000|https://new-api:8443|g' nginx.conf

# 2. Stampa solo le righe dalla 10 alla 25 di un file enorme (-n sopprime stampa di default, p stampa)
sed -n '10,25p' /var/log/syslog

# 3. Cancella tutte le righe vuote e tutti i commenti che iniziano con '#' (pulizia file di config!)
sed -E '/^\s*($|#)/d' /etc/ssh/sshd_config
```

---

## 3. `awk` (Il Motore Colonnare e di Aggregazione del SysAdmin)

`awk` è un vero linguaggio di programmazione orientato alle colonne. Per ogni riga letta, la divide automaticamente in campi **`$1`, `$2`, `$3`, ..., `$NF`** (ultimo campo), mentre **`$0`** è l'intera riga e **`NR`** è il numero di riga.

### Struttura Universale di un Comando `awk`:
```bash
awk -F'<separatore>' 'BEGIN { init } /pattern/ o condizione { azione } END { riepilogo }' file
```

### 5 One-Liner `awk` da Senior System Administrator
```bash
# 1. Estrai utente ($1) e shell ($7) da /etc/passwd (-F':' imposta il separatore ':')
awk -F':' '$7 ~ /bash$/ { printf "%-15s -> %s\n", $1, $7 }' /etc/passwd

# 2. Filtra solo le richieste HTTP 500 o 502 (colonna 9 in un log Nginx) e stampa IP ($1) e URL ($7)
awk '$9 >= 500 { print $1, $7, $9 }' access.log

# 3. SOMMA E MEDIA: Calcola la latenza media (colonna 10) di tutte le richieste in un log!
awk '{ sum += $10; count++ } END { printf "Richieste: %d | Media: %.2f ms\n", count, sum/count }' access.log

# 4. GROUP BY (Array Associativi in awk!): Conta quanti byte (colonna 10) ha scaricato ciascun IP ($1)!
awk '{ bytes[$1] += $10 } END { for (ip in bytes) printf "%-16s %10.2f MB\n", ip, bytes[ip]/1048576 }' access.log | sort -k2 -nr

# 5. Stampa la somma della memoria RSS usata da tutti i processi di un certo nome (es. nginx)
ps aux | awk '/[n]ginx/ { mem += $6 } END { printf "Nginx RAM totale: %.1f MB\n", mem/1024 }'
```

---

## 4. `jq` (L'`awk` del Mondo JSON, Docker, Kubernetes e Cloud API!)

Oggi quasi tutti i log di produzione, `docker inspect`, `kubectl get -o json` e le API REST parlano **JSON**. Non usare mai `grep` o `sed` per estrarre campi da un JSON: usa **`jq`**!

```bash
# 1. Pretty-print e estrazione campi annidati (-r = raw output senza virgolette!)
docker inspect mio-container | jq -r '.[0].NetworkSettings.IPAddress'

# 2. Filtrare un array di oggetti con select() (es. solo eventi ERROR con latenza > 500ms)
jq -r 'select(.level == "ERROR" and .latency_ms > 500) | "\(.ts) | \(.service) | \(.msg)"' app.jsonl

# 3. Aggregazione JSON: conta quanti errori ci sono per ciascun microservizio!
jq -s 'group_by(.service) | map({service: .[0].service, count: length})' errors.jsonl
```

---

## 5. Parallelismo Istantaneo su Tutti i Core CPU: `xargs -P`

Se devi comprimere 200 file di log, testare 50 endpoint HTTP o fare il resize di 100 immagini, un normale ciclo `for` lavora su **1 solo core CPU alla volta**.
Con **`xargs -0 -P 8`** (usando `-print0` e `-0` per proteggere i nomi file con spazi!), lanci **8 processi in parallelo**:

```bash
# Comprimi tutti i file .log più vecchi di 7 giorni usando 4 core CPU in parallelo:
find /var/log/myapp -type f -name "*.log" -mtime +7 -print0 | xargs -0 -n 1 -P 4 gzip
```
