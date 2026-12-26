# Lab 03 — Costruzione Fascicolo Tecnico CRA (Allegato VII), TARA/STRIDE e Dichiarazione di Conformità UE

## Obiettivo
Assemblare un **Fascicolo Tecnico (Technical Documentation — Allegato VII CRA)** pronto per l'audit presso un Notified Body (**TÜV SÜD / UL**), includendo la classificazione CRA, una matrice **Threat Modeling (STRIDE/TARA)**, la verifica integrità delle evidenze di test e una **Dichiarazione di Conformità UE (EU DoC — Allegato V)** validata automaticamente.

## Domini Coperti
- **Dominio 2 (25%)**: Classificazione CRA (Default / Important Class I & II / Critical) e Allegato VII.
- **Dominio 4 (15%)**: Allineamento RED (EN 18031) e CRA nella Dichiarazione di Conformità unica.
- **Dominio 5 (15%)**: Fascicolo Tecnico, STRIDE/TARA, evidenze di laboratorio e EU DoC.

## Prerequisiti
- Linux (bash) con `python3`, `jq`, `sha256sum`.
- Tutto eseguito in `/tmp/lab03_technical_file`.

---

## Step 1: Creazione Alberatura Ufficiale del Fascicolo Tecnico (Allegato VII CRA)

```bash
mkdir -p /tmp/lab03_technical_file/{01_product_desc,02_risk_assessment_tara,03_sbom_and_cvd,04_test_reports,05_eu_doc_and_instructions}
cd /tmp/lab03_technical_file

cat <<'EOF' > 01_product_desc/product_classification.json
{
  "product_name": "EuroSmart SecureLock Pro",
  "model": "ES-SL-200",
  "radio_interfaces": ["Wi-Fi 6", "BLE 5.3"],
  "cra_category": "Important_Class_I",
  "cra_annex_reference": "Annex III, Part I (Smart home products with security functionalities - smart locks)",
  "red_da_applicable": true,
  "red_articles": ["Art. 3(3)(d) - EN 18031-1", "Art. 3(3)(e) - EN 18031-2"],
  "conformity_route": "Module B+C (Notified Body: TUV SUD NB 0123) or Module A if full harmonised CRA EN applied",
  "support_period_years": 6,
  "support_period_end": "2032-12-31",
  "retention_years": 10
}
EOF

jq . 01_product_desc/product_classification.json
```

**Output atteso**: Classificazione corretta come **Important Class I** (serratura smart) con periodo di supporto `>= 5` anni (6 anni) e conservazione fascicolo `10` anni.

---

## Step 2: Creazione Matrice Threat Modeling (STRIDE / TARA)

Crea il documento di valutazione del rischio richiesto dall'Articolo 13(2) CRA, collegando ciascuna minaccia a un controllo tecnico dell'Allegato I e a un'evidenza di test.

```bash
cat <<'EOF' > 02_risk_assessment_tara/tara_stride_matrix.json
{
  "methodology": "STRIDE + ISO/SAE 21434 TARA",
  "product": "ES-SL-200",
  "threats": [
    {
      "id": "T-01",
      "asset": "BLE Unlock Command",
      "stride": "Spoofing / Replay",
      "impact": "High",
      "mitigation": "ECDH P-256 session keys + rolling nonce anti-replay",
      "cra_annex_i_ref": "Part I (2)(d)(e)",
      "evidence_file": "04_test_reports/ble_auth_test.log"
    },
    {
      "id": "T-02",
      "asset": "MCU Internal Flash",
      "stride": "Tampering",
      "impact": "Critical",
      "mitigation": "Hardware Secure Boot (ECDSA) + JTAG/SWD eFuse lock",
      "cra_annex_i_ref": "Part I (2)(f)(i)",
      "evidence_file": "04_test_reports/hw_debug_lock_check.log"
    },
    {
      "id": "T-03",
      "asset": "User PIN & Access Logs",
      "stride": "Information Disclosure",
      "impact": "High",
      "mitigation": "AES-256-GCM storage in Secure Element + Factory Reset wipe",
      "cra_annex_i_ref": "Part I (2)(e)(l)",
      "evidence_file": "04_test_reports/factory_reset_audit.log"
    }
  ]
}
EOF

jq '.threats[] | "\(.id) | \(.asset) | \(.stride) | \(.cra_annex_i_ref)"' -r 02_risk_assessment_tara/tara_stride_matrix.json
```

---

## Step 3: Generazione Evidenze di Test Simulate e Manifest di Integrità

Crea i file di log delle evidenze citati nella matrice TARA e genera un manifest `SHA256SUMS` (buona pratica richiesta dagli auditor per garantire l'integrità del Fascicolo Tecnico).

```bash
echo "2026-11-25 PASS: BLE replay rejected (nonce mismatch), ECDH P-256 verified." > 04_test_reports/ble_auth_test.log
echo "2026-11-25 PASS: SWD/JTAG readout returned 0x00 (RDP Level 2 active)." > 04_test_reports/hw_debug_lock_check.log
echo "2026-11-25 PASS: NVRAM zeroized after Factory Reset; 0 residual PIN/Wi-Fi tokens." > 04_test_reports/factory_reset_audit.log
echo "SBOM_REF: es_sl_200_v2.1.0.cdx.json | CVD: https://eurosmart.example.eu/.well-known/security.txt" > 03_sbom_and_cvd/sbom_reference.txt

find 01_product_desc 02_risk_assessment_tara 03_sbom_and_cvd 04_test_reports -type f | sort | xargs sha256sum > TECHNICAL_FILE_SHA256SUMS.txt
cat TECHNICAL_FILE_SHA256SUMS.txt
```

---

## Step 4: Redazione e Validazione della Dichiarazione di Conformità UE (EU DoC — Allegato V)

Genera la **EU Declaration of Conformity** unica (CRA + RED) e validala tramite uno script Python che controlla tutti i campi obbligatori dell'Allegato V (incluso il controllo che il firmatario sia il Fabbricante e non il Notified Body).

```bash
cat <<'EOF' > 05_eu_doc_and_instructions/EU_DoC_ES_SL_200.json
{
  "document_type": "EU Declaration of Conformity",
  "unique_product_id": "ES-SL-200-HW2.0-FW2.1.0",
  "manufacturer": {
    "name": "EuroSmart IoT S.r.l.",
    "address": "Via dell'Innovazione 42, 20126 Milano, Italy"
  },
  "sole_responsibility_statement": "This declaration of conformity is issued under the sole responsibility of the manufacturer.",
  "union_legislation": [
    "Regulation (EU) 2024/2847 (Cyber Resilience Act - CRA)",
    "Directive 2014/53/EU (Radio Equipment Directive - RED, Art. 3(3)(d)(e))"
  ],
  "harmonised_standards_applied": [
    "EN 18031-1:2024",
    "EN 18031-2:2024"
  ],
  "notified_body": {
    "name": "TUV SUD Product Service GmbH",
    "number": "0123",
    "intervention": "EU-Type Examination (Module B)",
    "certificate_number": "NB0123-CRA-2026-00419"
  },
  "signed_for_and_on_behalf_of": "EuroSmart IoT S.r.l.",
  "signatory_role": "Manufacturer - Head of Product Compliance",
  "place_and_date": "Milano, 2026-11-26"
}
EOF

python3 - <<'PY'
import json
from pathlib import Path

base = Path("/tmp/lab03_technical_file")
doc = json.loads((base / "05_eu_doc_and_instructions/EU_DoC_ES_SL_200.json").read_text())
tara = json.loads((base / "02_risk_assessment_tara/tara_stride_matrix.json").read_text())
cls = json.loads((base / "01_product_desc/product_classification.json").read_text())

errors = []
if cls["support_period_years"] < 5:
    errors.append("Support period < 5 anni senza giustificazione lifetime!")
if "Manufacturer" not in doc["signatory_role"]:
    errors.append("La EU DoC deve essere firmata dal Fabbricante (o Rappresentante Autorizzato)!")
if "sole responsibility" not in doc["sole_responsibility_statement"].lower():
    errors.append("Manca la dichiarazione di responsabilità esclusiva del fabbricante!")
for t in tara["threats"]:
    if not (base / t["evidence_file"]).exists():
        errors.append(f"Evidenza mancante: {t['evidence_file']}")

if errors:
    print("AUDIT FAIL:", errors)
    raise SystemExit(1)
print("AUDIT PASS: Fascicolo Tecnico Allegato VII, TARA/STRIDE ed EU DoC Allegato V validi!")
PY
```

---

## Verifica Finale
Verifica l'integrità crittografica dell'intero Fascicolo Tecnico con `sha256sum -c`:

```bash
cd /tmp/lab03_technical_file && sha256sum -c TECHNICAL_FILE_SHA256SUMS.txt && echo "LAB 03 COMPLETATO CON SUCCESSO"
```
