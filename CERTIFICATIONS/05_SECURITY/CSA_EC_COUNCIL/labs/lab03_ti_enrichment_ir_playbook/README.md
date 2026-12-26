# Lab 03 — Arricchimento Threat Intelligence e Triage Playbook

## Obiettivo
Simulare l'arricchimento automatico di alert SIEM mediante un feed di **Threat Intelligence** strutturato in JSON, calcolare la priorità dell'incidente in base alla criticità dell'asset e produrre un **ticket di handover strutturato** per il SOC Tier 2.

- **Domini Coperti:** Modulo 05 (*Enhanced Incident Detection with Threat Intelligence*), Modulo 06 (*Incident Response & Escalation Playbooks*)
- **Prerequisiti:** `python3`, `bash`
- **Ambiente di lavoro:** `/tmp/csa_lab03`

---

## Step 1 — Creazione Feed CTI, Inventario Asset (CMDB) e Alert SIEM

```bash
mkdir -p /tmp/csa_lab03

cat << 'EOF' > /tmp/csa_lab03/cti_feed.json
{
  "198.51.100.77": {"category": "C2_Infrastructure", "confidence": 90, "source": "MISP_Feed"},
  "203.0.113.19": {"category": "Suspicious_Scanner", "confidence": 55, "source": "OSINT_Feed"}
}
EOF

cat << 'EOF' > /tmp/csa_lab03/cmdb.json
{
  "dc-prod-01": {"criticality": "CRITICAL", "owner": "IAM-Team"},
  "ws-mkt-14": {"criticality": "MEDIUM", "owner": "Marketing-IT"}
}
EOF

cat << 'EOF' > /tmp/csa_lab03/siem_alerts.json
[
  {"alert_id": "ALRT-101", "timestamp": "2026-12-03T10:15:00Z", "asset": "dc-prod-01", "dst_ip": "198.51.100.77", "action": "ALLOW"},
  {"alert_id": "ALRT-102", "timestamp": "2026-12-03T10:18:00Z", "asset": "ws-mkt-14", "dst_ip": "203.0.113.19", "action": "DENY"}
]
EOF
```

---

## Step 2 — Correlazione CTI + CMDB e Prioritizzazione Automatica

Esegui uno script che arricchisce gli alert e genera automaticamente il report di escalation per gli eventi ad alta priorità.

```bash
python3 - << 'EOF'
import json

cti = json.load(open("/tmp/csa_lab03/cti_feed.json"))
cmdb = json.load(open("/tmp/csa_lab03/cmdb.json"))
alerts = json.load(open("/tmp/csa_lab03/siem_alerts.json"))

for a in alerts:
    intel = cti.get(a["dst_ip"], {})
    asset_info = cmdb.get(a["asset"], {"criticality": "LOW", "owner": "Unknown"})
    
    # Logica di prioritizzazione SOC
    if asset_info["criticality"] == "CRITICAL" and intel.get("confidence", 0) >= 80 and a["action"] == "ALLOW":
        priority = "P1 - CRITICAL (ESCALATE IMMEDIATELY TO TIER 2)"
    elif a["action"] == "DENY":
        priority = "P4 - LOW (BLOCKED AT PERIMETER - MONITOR)"
    else:
        priority = "P2 - HIGH (INVESTIGATE)"

    print(f"Alert: {a['alert_id']} | Asset: {a['asset']} ({asset_info['criticality']})")
    print(f"  Destinazione: {a['dst_ip']} | Azione FW: {a['action']}")
    print(f"  CTI: {intel.get('category')} (Confidenza: {intel.get('confidence')}%)")
    print(f"  Decisione Triage: {priority}\n")
EOF
```

**Output atteso:**
```text
Alert: ALRT-101 | Asset: dc-prod-01 (CRITICAL)
  Destinazione: 198.51.100.77 | Azione FW: ALLOW
  CTI: C2_Infrastructure (Confidenza: 90%)
  Decisione Triage: P1 - CRITICAL (ESCALATE IMMEDIATELY TO TIER 2)

Alert: ALRT-102 | Asset: ws-mkt-14 (MEDIUM)
  Destinazione: 203.0.113.19 | Azione FW: DENY
  CTI: Suspicious_Scanner (Confidenza: 55%)
  Decisione Triage: P4 - LOW (BLOCKED AT PERIMETER - MONITOR)
```

---

## Step 3 — Compilazione Ticket di Handover Tier 1 → Tier 2

Genera il file di handover strutturato per `ALRT-101`:

```bash
cat << 'EOF' > /tmp/csa_lab03/handover_ALRT-101.md
# Escalation Ticket — ALRT-101
- **Priorità:** P1 (Critica)
- **Timestamp (UTC):** 2026-12-03T10:15:00Z
- **Asset Coinvolto:** dc-prod-01 (Criticality: CRITICAL, Owner: IAM-Team)
- **Evidenza Chiave:** Connessione in uscita consentita (`ALLOW`) verso `198.51.100.77` (CTI: `C2_Infrastructure`, confidenza 90%).
- **Azioni Tier 1 Completate:** Validazione log firewall, arricchimento CMDB e CTI.
- **Azioni Richieste a Tier 2:** Isolamento mirato/verifica processi su `dc-prod-01`, scoping eventuali movimenti laterali, notifica IAM-Team e SOC Manager.
EOF

cat /tmp/csa_lab03/handover_ALRT-101.md
```

---

## Verifica Finale
```bash
test -s /tmp/csa_lab03/handover_ALRT-101.md && echo "LAB 03 COMPLETATO CON SUCCESSO"
# Pulizia opzionale: rm -rf /tmp/csa_lab03
```
