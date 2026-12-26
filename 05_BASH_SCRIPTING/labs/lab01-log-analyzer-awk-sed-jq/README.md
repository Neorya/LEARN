# 🧪 Lab 01 (Tutorial Guidato): Analizzatore di Log HTTP & JSON con `grep`, `awk`, `sed` e `jq`

> **Modulo di riferimento**: [Modulo 03 — Text Processing Avanzato (`grep`, `sed`, `awk`, `jq`)](../../docs/03_Text_Processing_Grep_Sed_Awk_e_Jq.md).
> **Modalità**: *Learn by Doing* — Genererai un dataset di log realistici di produzione e scriverai le pipeline Unix da Senior SysAdmin per individuare un attacco IP, gli errori `5xx` e i microservizi lenti in 1 secondo.

---

## 🛠️ Passo 1: Genera i Due File di Log di Produzione (`access.log` e `app.jsonl`)

Esegui questi due comandi nel terminale per creare un log Nginx (`access.log`) e un log strutturato JSON (`app.jsonl`):

```bash
cat <<'EOF' > access.log
10.0.0.15 - - [30/Nov/2026:10:00:01] "GET /api/orders HTTP/1.1" 200 1420 12.4
192.168.1.99 - - [30/Nov/2026:10:00:02] "POST /api/login HTTP/1.1" 401 310 5.1
192.168.1.99 - - [30/Nov/2026:10:00:03] "POST /api/login HTTP/1.1" 401 310 4.8
192.168.1.99 - - [30/Nov/2026:10:00:04] "POST /api/login HTTP/1.1" 401 310 6.2
10.0.0.22 - - [30/Nov/2026:10:00:05] "POST /api/checkout HTTP/1.1" 502 512 1240.5
10.0.0.15 - - [30/Nov/2026:10:00:06] "GET /api/products HTTP/1.1" 200 8400 22.1
10.0.0.22 - - [30/Nov/2026:10:00:07] "POST /api/checkout HTTP/1.1" 500 256 980.0
192.168.1.99 - - [30/Nov/2026:10:00:08] "POST /api/login HTTP/1.1" 401 310 5.0
EOF

cat <<'EOF' > app.jsonl
{"ts":"2026-11-30T10:00:01Z","level":"INFO","service":"orders","latency_ms":12}
{"ts":"2026-11-30T10:00:05Z","level":"ERROR","service":"checkout","latency_ms":1240,"msg":"db_timeout"}
{"ts":"2026-11-30T10:00:07Z","level":"ERROR","service":"checkout","latency_ms":980,"msg":"pool_exhausted"}
{"ts":"2026-11-30T10:00:08Z","level":"WARN","service":"auth","latency_ms":5,"msg":"brute_force_detected"}
EOF
```
*(In `access.log`: `$1` = IP, `$7` = Path URL, `$9` = HTTP Status Code, `$10` = Bytes, `$11` = Latenza in ms).*

---

## 🛠️ Passo 2: Risolvi le 5 Sfide di Incident Response dal Terminale!

Prova a scrivere tu i comandi prima di controllare le soluzioni:

1. **Sfida 1 (Trova l'attaccante Brute-Force)**: Estrai la classifica degli IP con più richieste `401` usando `awk`, `sort` e `uniq -c`.
2. **Sfida 2 (Trova tutti gli errori server `5xx`)**: Stampa solo IP (`$1`), URL (`$7`), Status (`$9`) e Latenza (`$11`) per tutte le righe in cui lo status code `$9 >= 500`.
3. **Sfida 3 (Calcola la Latenza Media Globale con `awk`)**: Somma la colonna `$11` e stampa la media a 2 decimali nel blocco `END`.
4. **Sfida 4 (Aggregazione `GROUP BY` Status Code in `awk`)**: Conta quante richieste totali ci sono per ogni HTTP Status Code (`200`, `401`, `500`, `502`).
5. **Sfida 5 (Analisi JSON con `jq`, se installato)**: Estrai da `app.jsonl` solo i log con `level == "ERROR"` stampando `"<service>: <msg> (<latency_ms>ms)"`.

<details>
<summary>💡 <b>Soluzioni delle 5 Sfide</b></summary>

```bash
# 1. Top IP con errori 401:
awk '$9 == 401 { print $1 }' access.log | sort | uniq -c | sort -nr

# 2. Tutti gli errori 5xx con latenza:
awk '$9 >= 500 { printf "IP=%-12s URL=%-16s STATUS=%s LAT=%sms\n", $1, $7, $9, $11 }' access.log

# 3. Latenza media globale:
awk '{ sum += $11; n++ } END { printf "Totale: %d req | Latenza Media: %.2f ms\n", n, sum/n }' access.log

# 4. GROUP BY Status Code:
awk '{ counts[$9]++ } END { for (code in counts) printf "HTTP %s -> %d richieste\n", code, counts[code] }' access.log | sort

# 5. Estrazione JSON con jq:
jq -r 'select(.level == "ERROR") | "\(.service): \(.msg) (\(.latency_ms)ms)"' app.jsonl
```
</details>

## 🧹 Pulizia
```bash
rm -f access.log app.jsonl
```
