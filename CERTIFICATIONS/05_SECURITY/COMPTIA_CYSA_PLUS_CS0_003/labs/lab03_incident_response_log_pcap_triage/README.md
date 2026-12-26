# Lab 03 — Incident Response: Triage Log, Artefatti di Rete e Timeline Forense

## Obiettivo
Condurre un'indagine di **Incident Response** completa in `/tmp/cysa_lab03` seguendo **NIST SP 800-61**: validare un alert, ricostruire la timeline UTC da log multi-sorgente (Web, DNS, Firewall), identificare un'esfiltrazione dati via DNS Tunneling, preservare l'integrità delle evidenze con hash `SHA-256` (Chain of Custody) e definire containment, eradication e recovery.

## Domini CS0-003 Coperti
- **Dominio 3 — Incident Response and Management (20%)**: NIST SP 800-61, Containment/Eradication/Recovery, Network/Log Triage, Chain of Custody.
- **Dominio 4 — Reporting & Communication (17%)**: Timeline e reportistica per stakeholder.

## Prerequisiti
- Sistema Linux con `bash`, `awk`, `sha256sum`, `python3`.

---

## Step 1 — Simulazione dello Scenario di Incidente (`INC-2026-042`)

Crea la cartella forense e genera i log grezzi dell'incidente (tutti sincronizzati in UTC):

```bash
mkdir -p /tmp/cysa_lab03/{evidence,analysis}

cat <<'EOF' > /tmp/cysa_lab03/evidence/firewall.log
2026-12-03T09:00:05Z ALLOW TCP 198.51.100.88:52110 -> 10.20.1.10:443 bytes=1420
2026-12-03T09:03:11Z ALLOW TCP 10.20.1.10:49102 -> 10.20.2.50:3306 bytes=88400
2026-12-03T09:05:00Z ALLOW UDP 10.20.1.10:53110 -> 10.20.0.53:53 bytes=190
2026-12-03T09:05:10Z ALLOW UDP 10.20.1.10:53111 -> 10.20.0.53:53 bytes=195
2026-12-03T09:05:20Z ALLOW UDP 10.20.1.10:53112 -> 10.20.0.53:53 bytes=192
EOF

cat <<'EOF' > /tmp/cysa_lab03/evidence/dns.log
2026-12-03T09:01:12Z client=10.20.1.10 query=updates.ubuntu.com type=A
2026-12-03T09:05:00Z client=10.20.1.10 query=637573746f6d65725f64625f7061727431.exfil-cdn.xyz type=TXT
2026-12-03T09:05:10Z client=10.20.1.10 query=637573746f6d65725f64625f7061727432.exfil-cdn.xyz type=TXT
2026-12-03T09:05:20Z client=10.20.1.10 query=637573746f6d65725f64625f7061727433.exfil-cdn.xyz type=TXT
EOF

cat <<'EOF' > /tmp/cysa_lab03/evidence/app_audit.log
2026-12-03T09:00:06Z host=web01 src=198.51.100.88 uri="/api/v1/export?file=../../../../etc/passwd" status=200
2026-12-03T09:02:40Z host=web01 user=www-data cmd="mysqldump -h 10.20.2.50 customers > /tmp/.c.sql"
EOF
```

---

## Step 2 — Acquisizione Evidenze e Chain of Custody (Integrità SHA-256)

Prima di manipolare i file, registra gli hash crittografici originali in un manifest di custodia:

```bash
sha256sum /tmp/cysa_lab03/evidence/*.log > /tmp/cysa_lab03/analysis/chain_of_custody.sha256
cat /tmp/cysa_lab03/analysis/chain_of_custody.sha256
```

---

## Step 3 — Decodifica del DNS Tunneling e Ricostruzione Timeline

1. **Individua e decodifica i sottodomini esadecimali esfiltrati** in `dns.log`:

```bash
python3 - <<'EOF'
import re

with open("/tmp/cysa_lab03/evidence/dns.log") as f:
    for line in f:
        m = re.search(r"query=([0-9a-f]{20,})\.([a-z0-9.-]+)", line)
        if m:
            hex_label, domain = m.group(1), m.group(2)
            decoded = bytes.fromhex(hex_label).decode("utf-8", errors="replace")
            print(f"DOMINIO C2: {domain} | PAYLOAD DECODIFICATO: {decoded}")
EOF
```

**Output atteso**:
```text
DOMINIO C2: exfil-cdn.xyz | PAYLOAD DECODIFICATO: customer_db_part1
DOMINIO C2: exfil-cdn.xyz | PAYLOAD DECODIFICATO: customer_db_part2
DOMINIO C2: exfil-cdn.xyz | PAYLOAD DECODIFICATO: customer_db_part3
```

2. **Costruisci la Timeline Unificata (UTC)** unendo e ordinando tutte le sorgenti:

```bash
cat /tmp/cysa_lab03/evidence/*.log | sort > /tmp/cysa_lab03/analysis/unified_timeline_utc.txt
cat /tmp/cysa_lab03/analysis/unified_timeline_utc.txt
```

---

## Step 4 — Piano di Risposta NIST SP 800-61

Compila la checklist operativa basata sulle evidenze raccolte:

1. **Containment (Immediato)**:
   - Isolare `10.20.1.10` (`web01`) tramite EDR Network Isolation (senza spegnerlo, per preservare la RAM).
   - Applicare **DNS Sinkholing** per `exfil-cdn.xyz` sul resolver interno `10.20.0.53`.
   - Bloccare l'IP sorgente `198.51.100.88` sul firewall perimetrale e ruotare le credenziali del database `10.20.2.50` (`3306`).
2. **Eradication**:
   - Acquisire memory dump e copia forense di `web01`, quindi eseguire **re-imaging da Golden Image**.
   - Correggere la vulnerabilità di **Directory Traversal / Path Traversal** su `/api/v1/export` (validazione input con allowlist) e rimuovere i privilegi eccessivi di `www-data`.
3. **Recovery**:
   - Ripristinare il servizio su infrastruttura pulita, verificare con rescan che la vulnerabilità sia chiusa e abilitare monitoraggio rafforzato (SIEM/EDR) per 14 giorni.
4. **Post-Incident Activity & Compliance**:
   - Poiché è confermata l'esfiltrazione di `customer_db`, attivare **Legal / DPO** per la valutazione della notifica **GDPR entro 72 ore**.
   - Condurre il *Lessons Learned* e aggiungere una regola SIEM per rilevare query DNS `TXT` con etichette > 30 caratteri.

---

## Verifica Finale
Verifica che gli hash dei file originali non siano stati alterati durante l'analisi:

```bash
sha256sum -c /tmp/cysa_lab03/analysis/chain_of_custody.sha256
```

**Output atteso**: Tutti e 3 i file riportano `OK`.
- **Pulizia opzionale**: `rm -rf /tmp/cysa_lab03`
