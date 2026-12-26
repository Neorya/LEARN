# Lab 02 — Correlazione SIEM e Riduzione Falsi Positivi

## Obiettivo
Sperimentare la logica di una regola di correlazione SIEM, misurare l'impatto dei **False Positive (FP)** generati da attività legittime (es. vulnerability scanner autorizzato) e applicare un **tuning mirato** senza introdurre punti ciechi (*False Negatives*).

- **Domini Coperti:** Modulo 04 (*Incident Detection with SIEM*), Modulo 01 (*Security Operations & Management*)
- **Prerequisiti:** `python3`, `bash`
- **Ambiente di lavoro:** `/tmp/csa_lab02`

---

## Step 1 — Generazione Eventi di Rete Simulati

Crea un dataset JSON contenente traffico normale, una scansione autorizzata da uno scanner interno (`10.10.99.5`) e un'attività anomala da una workstation utente (`10.10.20.44`).

```bash
mkdir -p /tmp/csa_lab02
cat << 'EOF' > /tmp/csa_lab02/net_events.jsonl
{"src_ip":"10.10.99.5","dst_port":22,"action":"DENY","asset_role":"vuln_scanner"}
{"src_ip":"10.10.99.5","dst_port":80,"action":"DENY","asset_role":"vuln_scanner"}
{"src_ip":"10.10.99.5","dst_port":443,"action":"DENY","asset_role":"vuln_scanner"}
{"src_ip":"10.10.99.5","dst_port":3389,"action":"DENY","asset_role":"vuln_scanner"}
{"src_ip":"10.10.20.44","dst_port":22,"action":"DENY","asset_role":"workstation"}
{"src_ip":"10.10.20.44","dst_port":445,"action":"DENY","asset_role":"workstation"}
{"src_ip":"10.10.20.44","dst_port":3389,"action":"DENY","asset_role":"workstation"}
{"src_ip":"10.10.20.44","dst_port":5985,"action":"DENY","asset_role":"workstation"}
{"src_ip":"10.10.20.12","dst_port":443,"action":"ALLOW","asset_role":"workstation"}
EOF
```

---

## Step 2 — Esecuzione Regola Grezza (Senza Tuning)

Esegui uno script Python che simula una regola SIEM di soglia: genera alert se una sorgente accumula >= 3 porte distinte bloccate (`DENY`).

```bash
python3 - << 'EOF'
import json
from collections import defaultdict

ports_by_src = defaultdict(set)
with open("/tmp/csa_lab02/net_events.jsonl") as f:
    for line in f:
        ev = json.loads(line)
        if ev["action"] == "DENY":
            ports_by_src[ev["src_ip"]].add(ev["dst_port"])

print("=== ALERT REGOLA GREZZA ===")
for src, ports in ports_by_src.items():
    if len(ports) >= 3:
        print(f"[ALERT] Sorgente {src}: {len(ports)} porte distinte bloccate -> {sorted(ports)}")
EOF
```

**Output atteso:**
```text
=== ALERT REGOLA GREZZA ===
[ALERT] Sorgente 10.10.99.5: 4 porte distinte bloccate -> [22, 80, 443, 3389]
[ALERT] Sorgente 10.10.20.44: 4 porte distinte bloccate -> [22, 445, 3389, 5985]
```

Nota come `10.10.99.5` generi un **False Positive (Benign True Positive)** perché è lo scanner autorizzato.

---

## Step 3 — Applicazione Tuning Mirato (Allowlist Contestuale)

Applica una whitelist rigorosa basata sia sull'IP sia sul ruolo verificato da CMDB (`vuln_scanner`), mantenendo intatta la rilevazione sulla workstation `10.10.20.44`.

```bash
python3 - << 'EOF'
import json
from collections import defaultdict

ALLOWED_SCANNERS = {"10.10.99.5"}
ports_by_src = defaultdict(set)

with open("/tmp/csa_lab02/net_events.jsonl") as f:
    for line in f:
        ev = json.loads(line)
        if ev["action"] == "DENY":
            if ev["src_ip"] in ALLOWED_SCANNERS and ev.get("asset_role") == "vuln_scanner":
                continue
            ports_by_src[ev["src_ip"]].add(ev["dst_port"])

print("=== ALERT DOPO TUNING ===")
for src, ports in ports_by_src.items():
    if len(ports) >= 3:
        print(f"[TRUE POSITIVE] Sorgente {src}: {len(ports)} porte distinte bloccate -> {sorted(ports)}")
EOF
```

**Output atteso:**
```text
=== ALERT DOPO TUNING ===
[TRUE POSITIVE] Sorgente 10.10.20.44: 4 porte distinte bloccate -> [22, 445, 3389, 5985]
```

---

## Verifica Finale
- Il False Positive dello scanner autorizzato è stato eliminato con un filtro stretto (IP + ruolo CMDB).
- Il True Positive dalla workstation utente è rimasto visibile e pronto per il triage Tier 1/2.
- Pulizia opzionale: `rm -rf /tmp/csa_lab02`.
