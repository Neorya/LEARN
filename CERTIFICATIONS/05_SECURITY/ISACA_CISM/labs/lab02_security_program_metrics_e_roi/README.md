# Lab 02 — Security Program Metrics (KGI/KPI/KRI), ROI & DevSecOps Gates

## Obiettivo del Laboratorio
Progettare e simulare un **cruscotto esecutivo di Security Program** che separi correttamente **KGI, KPI e KRI**, valuti un Business Case pluriennale (`NPV`, `Payback`, `ROI`) e applichi un **Security Gate SDLC automatizzato** prima del rilascio in produzione.

- **Domini CISM coperti**: Dominio 3 (Information Security Program — 33%).
- **Prerequisiti**: Linux/macOS con `bash` e `python3`.
- **Workspace**: `/tmp/cism_lab02`

---

## Step 1 — Definizione Metriche KGI / KPI / KRI e Soglie di Allerta

```bash
mkdir -p /tmp/cism_lab02/{metrics,sdlc}
cd /tmp/cism_lab02

cat << 'EOF' > /tmp/cism_lab02/metrics/program_metrics.json
{
  "reporting_period": "2026-Q4",
  "KGI": [
    { "name": "Zero Major Data Breaches (Confidential/Restricted)", "target": 0, "actual": 0, "unit": "breaches", "op": "<=" },
    { "name": "ISO 27001 Surveillance Audit Major Non-Conformities", "target": 0, "actual": 0, "unit": "findings", "op": "<=" }
  ],
  "KPI": [
    { "name": "Critical Patch MTTR (Production)", "target": 7, "actual": 5.4, "unit": "days", "op": "<=" },
    { "name": "Phishing Simulation Report Rate (Behavioral)", "target": 75, "actual": 82, "unit": "%", "op": ">=" }
  ],
  "KRI": [
    { "name": "Unpatched Internet-Facing Critical CVEs > 7d", "threshold": 0, "actual": 3, "unit": "hosts", "op": "<=" },
    { "name": "Privileged Accounts Without MFA", "threshold": 0, "actual": 1, "unit": "accounts", "op": "<=" }
  ]
}
EOF
```

---

## Step 2 — Dashboard Executive & Calcolatore Business Case (NPV / ROI)

```bash
cat << 'EOF' > /tmp/cism_lab02/metrics/exec_dashboard.py
import json

with open("/tmp/cism_lab02/metrics/program_metrics.json") as f:
    data = json.load(f)

def check(val, limit, op):
    return (val <= limit) if op == "<=" else (val >= limit)

print(f"=== EXECUTIVE SECURITY PROGRAM REPORT ({data['reporting_period']}) ===\n")
for category in ["KGI", "KPI", "KRI"]:
    print(f"--- {category} ---")
    for m in data[category]:
        limit = m.get("target", m.get("threshold"))
        ok = check(m["actual"], limit, m["op"])
        status = "GREEN" if ok else ("RED-ESCALATE" if category == "KRI" else "AMBER")
        print(f"  [{status:12}] {m['name']}: actual={m['actual']} {m['unit']} (goal {m['op']} {limit})")
    print()

# Business Case: Zero Trust IAM Modernization (3 anni, tasso sconto 8%)
capex = 120000
annual_opex = 30000
annual_risk_reduction = 95000
discount_rate = 0.08

net_cash_flow = annual_risk_reduction - annual_opex  # 65,000/anno
npv = -capex + sum(net_cash_flow / ((1 + discount_rate) ** t) for t in range(1, 4))
payback_years = capex / net_cash_flow
total_3y_roi = ((net_cash_flow * 3 - capex) / capex) * 100

print("=== BUSINESS CASE: ZERO TRUST IAM (3 ANNI) ===")
print(f"  CapEx: EUR {capex:,.0f} | OpEx/anno: EUR {annual_opex:,.0f} | Riduzione Rischio/anno: EUR {annual_risk_reduction:,.0f}")
print(f"  NPV (8%): EUR {npv:,.2f} | Payback: {payback_years:.2f} anni | ROI 3Y: {total_3y_roi:.1f}%")
print(f"  Raccomandazione Board: {'APPROVA (NPV > 0)' if npv > 0 else 'RIFIUTA'}")
EOF

python3 /tmp/cism_lab02/metrics/exec_dashboard.py
```

---

## Step 3 — Simulazione Security Gate SDLC (Shift-Left Enforcement)

Simula il controllo automatico di un artefatto di build rispetto alla policy del Security Program:

```bash
cat << 'EOF' > /tmp/cism_lab02/sdlc/build_scan_report.json
{
  "app": "payments-api",
  "release": "v2.4.0",
  "sast_critical": 0,
  "sca_critical_with_fix": 1,
  "hardcoded_secrets": 0,
  "cab_approval_ticket": "CHG-2026-8841"
}
EOF

python3 -c '
import json, sys
r = json.load(open("/tmp/cism_lab02/sdlc/build_scan_report.json"))
violations = []
if r["sast_critical"] > 0: violations.append("SAST Critical > 0")
if r["sca_critical_with_fix"] > 0: violations.append("SCA Critical CVE with fix available")
if r["hardcoded_secrets"] > 0: violations.append("Hardcoded secrets detected")
if violations:
    print("SDLC GATE: BLOCKED ->", "; ".join(violations))
    print("Azione CISM: Richiedere remediation o formal Risk Exception con Data Owner.")
    sys.exit(1)
print("SDLC GATE: PASSED -> Pronto per CAB approval:", r["cab_approval_ticket"])
'
```

---

## Output Atteso

- Dal dashboard: i due **KGI** e **KPI** risultano `GREEN`, mentre entrambi i **KRI** risultano `RED-ESCALATE` (segnale predittivo: anche se non c'è ancora stato un breach, il rischio sta crescendo!).
- Dal Business Case: `NPV = EUR 47,511.30`, `Payback = 1.85 anni`, `ROI 3Y = 62.5%` $\rightarrow$ **APPROVA**.
- Dallo script SDLC Gate: `SDLC GATE: BLOCKED -> SCA Critical CVE with fix available` (exit code `1`).

---

## Step 4 — Verifica Finale

```bash
ls -la /tmp/cism_lab02/metrics/ /tmp/cism_lab02/sdlc/
```

**Domanda di verifica CISM**: Perché i KRI sono `RED` mentre i KGI sono `GREEN`? Perché il **KGI** è un *lagging indicator* (guarda al passato: zero breach finora), mentre il **KRI** è un *leading indicator* (avvisa il management che 3 host esposti non patchati e 1 account privilegiato senza MFA potrebbero causare un breach imminente).
