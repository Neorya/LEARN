# Lab 03 — Triage Email (Header SMTP/SPF/DKIM/DMARC), Log Web & Analisi SQLite

## Obiettivo
Eseguire un'investigazione multi-dominio in `/tmp/chfi_lab03`: analizzare un messaggio email sospetto (percorso `Received:` bottom-up, disallineamento `From:`/`Return-Path:`/`Reply-To:`, risultati SPF/DKIM/DMARC), individuare indicatori di attacco in un `access.log` web e ispezionare un database **SQLite** in modalità **WAL** (*Write-Ahead Log*) senza alterare i dati.

## Domini CHFI v11 Coperti
- **Dominio 4**: Email Forensics (SMTP, SPF, DKIM, DMARC) & Web Attack Forensics.
- **Dominio 5**: Database Forensics (SQLite, `-wal`, ispezione in sola lettura).

## Prerequisiti
- Ambiente Linux con `python3`, `sqlite3`, `grep`, `awk`.

---

## Step 1 — Generazione degli Artefatti di Caso (Email, Web Log, SQLite + WAL)

```bash
mkdir -p /tmp/chfi_lab03
cd /tmp/chfi_lab03

# 1. File .eml di phishing/BEC con disallineamento DMARC
cat <<'EOF' > suspicious_invoice.eml
Return-Path: <bounce@mailer-promo.example.net>
Delivered-To: finance@acme-corp.example.com
Received: from mx1.acme-corp.example.com (10.0.0.5) by mailstore.acme-corp.example.com; Thu, 03 Dec 2026 09:15:02 +0000
Received: from smtp-out.mailer-promo.example.net (198.51.100.88) by mx1.acme-corp.example.com; Thu, 03 Dec 2026 09:14:59 +0000
Authentication-Results: mx1.acme-corp.example.com;
    spf=pass smtp.mailfrom=mailer-promo.example.net;
    dkim=fail header.d=acme-corp.example.com;
    dmarc=fail (p=QUARANTINE) header.from=acme-corp.example.com
From: "CFO Office" <cfo@acme-corp.example.com>
Reply-To: <urgent-wire@external-drop.example.org>
To: finance@acme-corp.example.com
Subject: URGENT: Wire Transfer Approval Required
Message-ID: <9981234@mailer-promo.example.net>
Date: Thu, 03 Dec 2026 09:14:55 +0000

Please process the attached invoice immediately.
EOF

# 2. Log Apache simulato con SQLi e Path Traversal
cat <<'EOF' > apache_access.log
192.0.2.15 - - [03/Dec/2026:10:00:01 +0000] "GET /index.html HTTP/1.1" 200 1024 "-" "Mozilla/5.0"
198.51.100.99 - - [03/Dec/2026:10:02:11 +0000] "GET /download.php?file=../../../../etc/passwd HTTP/1.1" 200 2145 "-" "curl/8.5"
198.51.100.99 - - [03/Dec/2026:10:03:05 +0000] "GET /item.php?id=1%20UNION%20SELECT%20user,pass%20FROM%20users HTTP/1.1" 200 5320 "-" "sqlmap/1.8"
EOF

# 3. Database SQLite in modalita WAL con transazione recente non ancora consolidata
python3 - <<'EOF'
import sqlite3
conn = sqlite3.connect("/tmp/chfi_lab03/browser_history.db")
conn.execute("PRAGMA journal_mode=WAL;")
conn.execute("PRAGMA wal_autocheckpoint=0;")
conn.execute("CREATE TABLE urls (id INTEGER PRIMARY KEY, url TEXT, visit_time TEXT);")
conn.execute("INSERT INTO urls (url, visit_time) VALUES ('https://intranet.acme.example.com', '2026-12-03T09:00:00Z');")
conn.commit()
conn.execute("INSERT INTO urls (url, visit_time) VALUES ('https://external-drop.example.org/upload', '2026-12-03T09:20:00Z');")
conn.commit()
# Chiudiamo senza forzare checkpoint per preservare il file -wal su disco
EOF
```

---

## Step 2 — Analisi Forense degli Header Email

Estrai e verifica il percorso SMTP (ricordando l'ordine **Bottom-Up**), le discrepanze tra mittente visibile e envelope, e gli esiti SPF/DKIM/DMARC.

```bash
cd /tmp/chfi_lab03
grep -E "^(Return-Path|Received|Authentication-Results|spf=|dkim=|dmarc=|From|Reply-To|Message-ID):" suspicious_invoice.eml
```

### Punti Chiave di Analisi
1. **IP mittente reale**: `198.51.100.88` (`smtp-out.mailer-promo.example.net`), letto dalla riga `Received:` più in basso tra quelle generate dai propri server affidabili.
2. **Trappola SPF vs DMARC**: `spf=pass` ha avuto esito positivo solo perché `198.51.100.88` era autorizzato per `mailer-promo.example.net` (`Return-Path`). Tuttavia `dmarc=fail` rileva il **mancato allineamento** con l'header `From: cfo@acme-corp.example.com`.
3. **Indicatore BEC**: `Reply-To` punta a un dominio esterno diverso (`external-drop.example.org`).

---

## Step 3 — Analisi Log Web (Path Traversal & SQL Injection)

```bash
cd /tmp/chfi_lab03
grep -Ei "(\.\./|%2e%2e|union.*select|sqlmap)" apache_access.log
```

### Output Atteso
Individuazione immediata dell'IP `198.51.100.99` con due richieste anomale: tentativo di Path Traversal verso `/etc/passwd` (risposta `200`, 2145 byte) e SQL Injection (`UNION SELECT`, risposta `200`, 5320 byte).

---

## Step 4 — Forensica SQLite e Verifica Impatto del File `-wal`

Verifica l'esistenza del file `browser_history.db-wal` e interroga il database in modalità **sola lettura** (`immutable=1` vs copia completa `.db` + `.db-wal`).

```bash
cd /tmp/chfi_lab03
ls -lh browser_history.db*

# Copia di lavoro completa (DB + WAL) per analisi forense corretta
mkdir -p analysis_copy
cp browser_history.db* analysis_copy/

# Query in sola lettura sulla copia
sqlite3 -readonly analysis_copy/browser_history.db "SELECT id, url, visit_time FROM urls;"
```

### Checklist di Verifica
- [ ] Identificato lo spoofing email nonostante `spf=pass` grazie a `dmarc=fail`, `Return-Path`, `Message-ID` e `Reply-To`.
- [ ] Rilevati gli attacchi Path Traversal e SQLi da `198.51.100.99` con codice HTTP `200`.
- [ ] Confermato il recupero della visita a `https://external-drop.example.org/upload` preservando il file `-wal`.

### Pulizia (Opzionale)
```bash
rm -rf /tmp/chfi_lab03
```
