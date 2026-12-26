# Lab 03 — Analisi Architetturale Web e Segmentazione

## Obiettivo
Verificare in locale (`/tmp/oscp_lab03`) la differenza tra gestione insicura e gestione sicura dei parametri SQL in Python (SQLite) e controllare le protezioni di compilazione di un binario C standard.

## Domini Coperti
- **02 — Web Application Security**
- **03 — Memory Safety & Code Review**

## Prerequisiti
- `python3` con modulo standard `sqlite3`.
- `gcc` e `readelf` (opzionali per la verifica ELF).

## Procedura Passo-Passo

### Step 1: Creazione del database SQLite di test
Preparare un database temporaneo in `/tmp/oscp_lab03/users.db`:

```bash
mkdir -p /tmp/oscp_lab03
python3 - << 'EOF'
import sqlite3
conn = sqlite3.connect("/tmp/oscp_lab03/users.db")
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, role TEXT)")
cur.execute("DELETE FROM users")
cur.executemany("INSERT INTO users (username, role) VALUES (?, ?)", [
    ("alice", "analyst"),
    ("bob", "admin"),
])
conn.commit()
conn.close()
print("Database inizializzato.")
EOF
```

### Step 2: Verifica delle query parametrizzate
Eseguire una funzione di ricerca che utilizza esclusivamente placeholder (`?`) per separare codice SQL e dati:

```bash
python3 - << 'EOF'
import sqlite3

def find_user_safe(username: str):
    conn = sqlite3.connect("/tmp/oscp_lab03/users.db")
    cur = conn.cursor()
    cur.execute("SELECT id, username, role FROM users WHERE username = ?", (username,))
    rows = cur.fetchall()
    conn.close()
    return rows

print("Ricerca valida:", find_user_safe("alice"))
print("Input anomalo trattato come dato:", find_user_safe("alice' OR '1'='1"))
EOF
```

**Output atteso**:
```text
Ricerca valida: [(1, 'alice', 'analyst')]
Input anomalo trattato come dato: []
```

### Step 3: Verifica delle protezioni di compilazione in C
Compilare un programma C sicuro in `/tmp/oscp_lab03/safe_copy.c` con protezione stack e PIE, quindi verificare gli header ELF:

```bash
cat << 'EOF' > /tmp/oscp_lab03/safe_copy.c
#include <stdio.h>

int main(void) {
    char buf[32];
    snprintf(buf, sizeof(buf), "%s", "OSCP_SAFE_BUILD");
    puts(buf);
    return 0;
}
EOF
gcc -O2 -fstack-protector-strong -fPIE -pie -Wl,-z,relro,-z,now /tmp/oscp_lab03/safe_copy.c -o /tmp/oscp_lab03/safe_copy
/tmp/oscp_lab03/safe_copy
readelf -l /tmp/oscp_lab03/safe_copy | grep -E "GNU_STACK|GNU_RELRO"
```

## Verifica Finale
Confermare che:
1. La query parametrizzata restituisca una lista vuota per input malformati.
2. Il binario compilato stampi `OSCP_SAFE_BUILD` e includa i segmenti `GNU_STACK` (non eseguibile, flag `RW`) e `GNU_RELRO`.
