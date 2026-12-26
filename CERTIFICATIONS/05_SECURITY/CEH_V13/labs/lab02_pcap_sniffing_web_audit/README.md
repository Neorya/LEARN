# Lab 02 — Analisi PCAP, Rilevamento Anomalie & Audit Web (SQLi/XSS/SSRF)

## 1. Obiettivo del Laboratorio
Sviluppare competenze pratiche su due pilastri del **CEH v13** e del **CEH Practical**:
1. Analisi di traffico di rete simulato per individuare credenziali trasmesse in chiaro o anomalie HTTP/DNS.
2. Verifica e **remediation sicura** di codice Python/SQLite vulnerabile a SQL Injection, confrontando concatenazione insicura e **Prepared Statements**, più validazione anti-SSRF.

- **Domini CEH v13 Coperti**: Moduli 08 (Sniffing), 11 (Session Hijacking), 14 (Web Applications), 15 (SQL Injection).
- **Durata Stimata**: 35–45 minuti.
- **Ambiente**: Workstation Linux autorizzata, directory isolata `/tmp/ceh_lab02`.

---

## 2. Prerequisiti
```bash
which python3 sqlite3 || echo "Installa python3 e sqlite3"
which tshark tcpdump || echo "Opzionale: installa tshark o tcpdump per la parte PCAP"
```

---

## 3. Procedura Operativa Step-by-Step

### Step 1 — Creazione Ambiente Isolato e Database SQLite di Test
```bash
mkdir -p /tmp/ceh_lab02
cd /tmp/ceh_lab02

python3 - << 'EOF'
import sqlite3

conn = sqlite3.connect("/tmp/ceh_lab02/users.db")
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, role TEXT)")
cur.execute("DELETE FROM users")
cur.executemany(
    "INSERT INTO users (username, role) VALUES (?, ?)",
    [("alice", "user"), ("bob", "analyst"), ("admin", "administrator")]
)
conn.commit()
conn.close()
print("Database di test inizializzato correttamente.")
EOF
```

### Step 2 — Confronto Pratico: Query Non Parametrizzata vs Prepared Statement
Scriviamo uno script di audit difensivo che mostra perché la **parametrizzazione** neutralizza qualsiasi carattere speciale SQL trattando l'input esclusivamente come dato letterale:

```bash
cat << 'EOF' > /tmp/ceh_lab02/audit_sqli_defense.py
import sqlite3

def safe_lookup(username_input: str):
    conn = sqlite3.connect("/tmp/ceh_lab02/users.db")
    cur = conn.cursor()
    # DIFESA STRUTTURALE: Parameterized Query (Prepared Statement)
    cur.execute("SELECT id, username, role FROM users WHERE username = ?", (username_input,))
    rows = cur.fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    test_inputs = [
        "alice",
        "non_esiste",
        "test' OR '1'='1"  # Input anomalo con apici singoli
    ]
    for sample in test_inputs:
        result = safe_lookup(sample)
        print(f"Input: {sample!r:20} -> Risultati restituiti: {result}")
EOF

python3 /tmp/ceh_lab02/audit_sqli_defense.py
```

**Output atteso**:
```text
Input: 'alice'              -> Risultati restituiti: [(1, 'alice', 'user')]
Input: 'non_esiste'         -> Risultati restituiti: []
Input: "test' OR '1'='1"    -> Risultati restituiti: []
```
Come verificato, con i **Prepared Statements** l'input anomalo viene cercato come stringa letterale e non altera mai la logica SQL.

### Step 3 — Implementazione Filtro Difensivo Anti-SSRF (Allowlist + Blocco IP Privati)
Scriviamo e testiamo un validatore URL difensivo che blocca richieste verso indirizzi di loopback, reti private RFC 1918 e l'endpoint di metadati cloud (`169.254.169.254`):

```bash
cat << 'EOF' > /tmp/ceh_lab02/ssrf_validator.py
import ipaddress
import urllib.parse

ALLOWED_DOMAINS = {"api.example.org", "cdn.example.org"}

def validate_outbound_url(url: str) -> tuple[bool, str]:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False, "Schema non consentito"
    host = parsed.hostname
    if not host:
        return False, "Hostname mancante"
    # Controlla se è un indirizzo IP diretto
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False, f"Bloccato IP interno/link-local: {ip}"
    except ValueError:
        pass
    if host not in ALLOWED_DOMAINS:
        return False, f"Dominio non in allowlist: {host}"
    return True, "Consentito"

for u in [
    "https://api.example.org/v1/status",
    "http://169.254.169.254/latest/meta-data/",
    "http://127.0.0.1:8080/admin",
    "file:///etc/passwd",
]:
    ok, reason = validate_outbound_url(u)
    print(f"[{'ALLOW' if ok else 'BLOCK'}] {u:45} -> {reason}")
EOF

python3 /tmp/ceh_lab02/ssrf_validator.py
```

**Output atteso**:
```text
[ALLOW] https://api.example.org/v1/status             -> Consentito
[BLOCK] http://169.254.169.254/latest/meta-data/      -> Bloccato IP interno/link-local: 169.254.169.254
[BLOCK] http://127.0.0.1:8080/admin                   -> Bloccato IP interno/link-local: 127.0.0.1
[BLOCK] file:///etc/passwd                            -> Schema non consentito
```

### Step 4 — Simulazione Analisi Log HTTP & Regole di Rilevamento (Sniffing / SIEM)
Generiamo un file di log HTTP simulato per esercitarci a identificare pattern anomali (es. HTTP in chiaro su `/login`, richieste ad alta frequenza, user-agent scanner):

```bash
cat << 'EOF' > /tmp/ceh_lab02/access.log
192.168.10.15 - - [03/Dec/2026:10:01:02 +0100] "GET /index.html HTTP/1.1" 200 1024 "-" "Mozilla/5.0"
192.168.10.99 - - [03/Dec/2026:10:01:05 +0100] "GET /robots.txt HTTP/1.1" 200 84 "-" "Nikto/2.1.6"
192.168.10.99 - - [03/Dec/2026:10:01:06 +0100] "GET /admin HTTP/1.1" 404 196 "-" "Nikto/2.1.6"
192.168.10.22 - - [03/Dec/2026:10:02:11 +0100] "POST /login HTTP/1.1" 200 512 "http://corp.local/login" "Mozilla/5.0"
EOF

# Estrazione IP con risposte 404 o User-Agent sospetti
grep -E "Nikto| 404 " /tmp/ceh_lab02/access.log
```

---

## 4. Verifica Finale e Pulizia
1. Conferma che `audit_sqli_defense.py` restituisca `[]` sull'input con apici singoli.
2. Conferma che `ssrf_validator.py` blocchi `169.254.169.254`, `127.0.0.1` e `file://`.
3. Ripulisci la directory temporanea:

```bash
rm -rf /tmp/ceh_lab02
```
