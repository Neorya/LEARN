# Lab 01 — Log Parsing, Normalizzazione e Ricerca Anomalie

## Obiettivo
Simulare la pipeline iniziale di un analista SOC Tier 1 su log eterogenei (autenticazione e web proxy) in ambiente Linux: estrazione campi chiave, normalizzazione in CSV strutturato, aggregazione degli eventi e individuazione di anomalie.

- **Domini Coperti:** Modulo 03 (*Incidents, Events & Logging*), Modulo 04 (*Incident Detection with SIEM*)
- **Prerequisiti:** Shell Linux (`bash`, `awk`, `sort`, `uniq`, `python3`)
- **Ambiente di lavoro:** `/tmp/csa_lab01`

---

## Step 1 — Creazione del Dataset di Log Simulato

Crea la directory di lavoro e genera un file di log di autenticazione simulato con attività normale e un picco anomalo.

```bash
mkdir -p /tmp/csa_lab01
cat << 'EOF' > /tmp/csa_lab01/auth_events.log
2026-12-03T08:01:10Z host=srv-app01 user=m.rossi src_ip=10.10.5.21 action=SUCCESS method=ssh
2026-12-03T08:02:14Z host=srv-app01 user=l.bianchi src_ip=10.10.5.34 action=SUCCESS method=ssh
2026-12-03T08:05:01Z host=srv-app01 user=admin src_ip=203.0.113.45 action=FAILURE method=ssh
2026-12-03T08:05:03Z host=srv-app01 user=admin src_ip=203.0.113.45 action=FAILURE method=ssh
2026-12-03T08:05:05Z host=srv-app01 user=root src_ip=203.0.113.45 action=FAILURE method=ssh
2026-12-03T08:05:07Z host=srv-app01 user=backup src_ip=203.0.113.45 action=FAILURE method=ssh
2026-12-03T08:05:09Z host=srv-app01 user=svc_db src_ip=203.0.113.45 action=FAILURE method=ssh
2026-12-03T08:05:12Z host=srv-app01 user=svc_db src_ip=203.0.113.45 action=SUCCESS method=ssh
2026-12-03T08:10:00Z host=srv-app01 user=m.rossi src_ip=10.10.5.21 action=FAILURE method=ssh
2026-12-03T08:10:08Z host=srv-app01 user=m.rossi src_ip=10.10.5.21 action=SUCCESS method=ssh
EOF
```

---

## Step 2 — Parsing e Normalizzazione in Schema Comune (CSV)

Simula la fase di **Parsing & Normalization** di un SIEM convertendo i log key-value in una tabella CSV normalizzata (`timestamp,host,user,src_ip,action`).

```bash
awk '{
  ts=$1
  gsub("host=","",$2); gsub("user=","",$3); gsub("src_ip=","",$4); gsub("action=","",$5)
  print ts","$2","$3","$4","$5
}' /tmp/csa_lab01/auth_events.log > /tmp/csa_lab01/normalized_auth.csv

cat /tmp/csa_lab01/normalized_auth.csv
```

**Output atteso (estratto):**
```text
2026-12-03T08:01:10Z,srv-app01,m.rossi,10.10.5.21,SUCCESS
...
2026-12-03T08:05:12Z,srv-app01,svc_db,203.0.113.45,SUCCESS
```

---

## Step 3 — Aggregazione e Identificazione Anomalie

Conta i tentativi di autenticazione falliti per `src_ip` per individuare la sorgente più sospetta.

```bash
awk -F',' '$5=="FAILURE" {print $4}' /tmp/csa_lab01/normalized_auth.csv | sort | uniq -c | sort -nr
```

**Output atteso:**
```text
      5 203.0.113.45
      1 10.10.5.21
```

---

## Step 4 — Verifica di Compromissione Potenziale (Failure seguito da Success)

Verifica se l'IP sorgente con più fallimenti ha successivamente ottenuto un accesso riuscito (`SUCCESS`).

```bash
grep "203.0.113.45" /tmp/csa_lab01/normalized_auth.csv | grep "SUCCESS"
```

**Output atteso:**
```text
2026-12-03T08:05:12Z,srv-app01,svc_db,203.0.113.45,SUCCESS
```

**Analisi SOC:** Un IP esterno (`203.0.113.45`) ha generato 5 fallimenti rapidi su più utenze seguiti da un accesso riuscito sull'account di servizio `svc_db`. Questo pattern richiede **escalation immediata a Tier 2** e verifica delle credenziali di `svc_db`.

---

## Verifica Finale e Pulizia
```bash
test -s /tmp/csa_lab01/normalized_auth.csv && echo "LAB 01 COMPLETATO CON SUCCESSO"
# Opzionale: rimozione file temporanei
# rm -rf /tmp/csa_lab01
```
