# Lab 01 — Governance Charter, Policy Hierarchy & Quantitative Risk Register

## Obiettivo del Laboratorio
Costruire in locale un mini-repository di **Information Security Governance** (Policy-as-Code + RACI) e un **motore CLI quantitativo di Risk Management** in Python che calcoli `SLE`, `ALE_prima`, `ALE_dopo`, `ROSI` e raccomandi automaticamente l'opzione di trattamento del rischio (`Mitigate`, `Accept`, `Transfer/Avoid`) rispetto al *Risk Appetite* aziendale.

- **Domini CISM coperti**: Dominio 1 (Information Security Governance — 17%) & Dominio 2 (Information Security Risk Management — 20%).
- **Prerequisiti**: Linux/macOS con `bash`, `python3` (standard library), `sha256sum`.
- **Workspace**: `/tmp/cism_lab01`

---

## Step 1 — Inizializzazione Workspace e Governance Policy-as-Code

Crea la struttura del repository di governance e una policy formale approvata dal Board con eccezione temporanea tracciata:

```bash
mkdir -p /tmp/cism_lab01/{governance,risk}
cd /tmp/cism_lab01

cat << 'EOF' > /tmp/cism_lab01/governance/POL-SEC-001.json
{
  "policy_id": "POL-SEC-001",
  "title": "Enterprise Information Security & Risk Governance Policy",
  "version": "1.0",
  "approver": "Board of Directors",
  "owner": "CISO",
  "risk_appetite_max_residual_ale_eur": 25000,
  "raci": {
    "policy_approval": { "A": "Board", "R": "CISO", "C": "Steering Committee", "I": "All Staff" },
    "data_classification": { "A": "Data Owner", "R": "Data Owner", "C": "CISO", "I": "Custodian" },
    "control_implementation": { "A": "Data Owner", "R": "IT Custodian", "C": "CISO", "I": "Audit" },
    "risk_acceptance": { "A": "Senior Management", "R": "Business Owner", "C": "CISO", "I": "Audit" }
  }
}
EOF
```

---

## Step 2 — Creazione del Risk Register Input

Definisci 3 scenari realistici di rischio (ERP Ransomware, Data Breach SaaS, Phishing Finance) con parametri quantitativi (`AV`, `EF`, `ARO`, `ACS`):

```bash
cat << 'EOF' > /tmp/cism_lab01/risk/risk_scenarios.json
[
  {
    "risk_id": "RSK-001",
    "asset": "ERP Produzione",
    "data_owner": "VP Operations",
    "av_eur": 800000,
    "ef_before": 0.40,
    "aro_before": 0.30,
    "control": "Immutable Backup + Micro-segmentation + EDR",
    "acs_eur": 35000,
    "ef_after": 0.15,
    "aro_after": 0.10
  },
  {
    "risk_id": "RSK-002",
    "asset": "Portale Intranet Pubblico",
    "data_owner": "HR Director",
    "av_eur": 50000,
    "ef_before": 0.20,
    "aro_before": 0.50,
    "control": "WAF Enterprise Dedicato",
    "acs_eur": 18000,
    "ef_after": 0.05,
    "aro_after": 0.10
  },
  {
    "risk_id": "RSK-003",
    "asset": "Database Clienti PCI-DSS",
    "data_owner": "CFO",
    "av_eur": 1500000,
    "ef_before": 0.50,
    "aro_before": 0.20,
    "control": "Tokenization + HSM + SOC 24/7",
    "acs_eur": 80000,
    "ef_after": 0.10,
    "aro_after": 0.05
  }
]
EOF
```

---

## Step 3 — Script Python di Analisi Quantitativa & Decisione CISM

Crea il calcolatore `risk_engine.py` che applica le formule ISACA (`SLE`, `ALE`, `Beneficio Netto`, `ROSI`) e confronta il rischio residuo con la soglia di *Risk Appetite* definita nella policy:

```bash
cat << 'EOF' > /tmp/cism_lab01/risk/risk_engine.py
import json

with open("/tmp/cism_lab01/governance/POL-SEC-001.json") as f:
    policy = json.load(f)

with open("/tmp/cism_lab01/risk/risk_scenarios.json") as f:
    scenarios = json.load(f)

appetite = policy["risk_appetite_max_residual_ale_eur"]

print(f"=== CISM QUANTITATIVE RISK ENGINE (Appetite Threshold: EUR {appetite:,.0f}) ===\n")
results = []
for s in scenarios:
    sle_before = s["av_eur"] * s["ef_before"]
    ale_before = sle_before * s["aro_before"]
    sle_after = s["av_eur"] * s["ef_after"]
    ale_after = sle_after * s["aro_after"]
    annual_saving = ale_before - ale_after
    net_benefit = annual_saving - s["acs_eur"]
    rosi = (net_benefit / s["acs_eur"]) * 100 if s["acs_eur"] > 0 else 0

    if net_benefit > 0 and ale_after <= appetite:
        decision = "MITIGATE (Cost-Effective & Within Appetite)"
    elif ale_before <= appetite and net_benefit <= 0:
        decision = "ACCEPT (Formal Sign-Off by Data Owner; Control Not Cost-Effective)"
    else:
        decision = "ESCALATE / TRANSFER or AVOID (Residual Risk > Appetite or Negative CBA)"

    print(f"[{s['risk_id']}] {s['asset']} (Owner: {s['data_owner']})")
    print(f"  ALE_prima: EUR {ale_before:,.0f} | ALE_dopo: EUR {ale_after:,.0f} | ACS: EUR {s['acs_eur']:,.0f}")
    print(f"  Net Benefit: EUR {net_benefit:,.0f}/anno | ROSI: {rosi:.1f}%")
    print(f"  Decisione CISM: {decision}\n")
    results.append({"risk_id": s["risk_id"], "ale_before": ale_before, "ale_after": ale_after, "net_benefit": net_benefit, "decision": decision})

with open("/tmp/cism_lab01/risk/risk_register_output.json", "w") as f:
    json.dump(results, f, indent=2)
EOF

python3 /tmp/cism_lab01/risk/risk_engine.py
```

---

## Output Atteso

```text
=== CISM QUANTITATIVE RISK ENGINE (Appetite Threshold: EUR 25,000) ===

[RSK-001] ERP Produzione (Owner: VP Operations)
  ALE_prima: EUR 96,000 | ALE_dopo: EUR 12,000 | ACS: EUR 35,000
  Net Benefit: EUR 49,000/anno | ROSI: 140.0%
  Decisione CISM: MITIGATE (Cost-Effective & Within Appetite)

[RSK-002] Portale Intranet Pubblico (Owner: HR Director)
  ALE_prima: EUR 5,000 | ALE_dopo: EUR 250 | ACS: EUR 18,000
  Net Benefit: EUR -13,250/anno | ROSI: -73.6%
  Decisione CISM: ACCEPT (Formal Sign-Off by Data Owner; Control Not Cost-Effective)

[RSK-003] Database Clienti PCI-DSS (Owner: CFO)
  ALE_prima: EUR 150,000 | ALE_dopo: EUR 7,500 | ACS: EUR 80,000
  Net Benefit: EUR 62,500/anno | ROSI: 78.1%
  Decisione CISM: MITIGATE (Cost-Effective & Within Appetite)
```

---

## Step 4 — Verifica Finale & Riflessione Manageriale

Verifica che il Risk Register sia stato generato correttamente e controlla i hash di integrità della policy:

```bash
test -s /tmp/cism_lab01/risk/risk_register_output.json && echo "OK: Risk Register generato"
sha256sum /tmp/cism_lab01/governance/POL-SEC-001.json /tmp/cism_lab01/risk/risk_register_output.json
```

**Domanda di verifica CISM**: In `RSK-002`, perché spendere €18.000/anno per un WAF dedicato viola il mindset ISACA? Perché `ALE_prima = €5.000` è già inferiore al *Risk Appetite* (€25.000) e il controllo ha un beneficio netto negativo (`-€13.250/anno`). Il CISO raccomanderà al **Data Owner (HR Director)** di accettare formalmente il rischio o cercare un controllo più economico.
