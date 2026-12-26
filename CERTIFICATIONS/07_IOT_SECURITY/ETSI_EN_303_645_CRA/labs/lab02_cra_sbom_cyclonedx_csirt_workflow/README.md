# Lab 02 — Generazione SBOM CycloneDX, Analisi CVE/VEX e Workflow Notifica CSIRT/ENISA (24h/72h/14gg)

## Obiettivo
Costruire una pipeline difensiva di conformità **CRA Allegato I Parte II & Articolo 14**: creare una **SBOM CycloneDX 1.5** per un firmware IoT, pubblicare un file `security.txt` (RFC 9116), correlare un feed CVE simulato con un documento **VEX** e generare i 3 payload JSON conformi agli SLA di notifica **ENISA / CSIRT** (**24h Early Warning**, **72h Notification**, **14gg Final Report**).

## Domini Coperti
- **Dominio 2 (25%)**: Requisiti Allegato I Parte II (SBOM, vulnerability handling).
- **Dominio 3 (20%)**: CycloneDX, VEX, RFC 9116 (CVD), Single Reporting Platform ENISA/CSIRT e SLA 24h/72h/14gg.

## Prerequisiti
- Linux (bash) con `python3`, `jq`, `sha256sum`.
- Tutto eseguito in `/tmp/lab02_cra_sbom_csirt`.

---

## Step 1: Creazione SBOM CycloneDX 1.5 per Firmware IoT

Crea la directory di lavoro e genera una SBOM CycloneDX 1.5 machine-readable contenente i componenti top-level del firmware `ES-GW-400 v3.4.2`.

```bash
mkdir -p /tmp/lab02_cra_sbom_csirt/{sbom,vex,csirt_reports,well_known}
cd /tmp/lab02_cra_sbom_csirt

cat <<'EOF' > sbom/es_gw_400_v3.4.2.cdx.json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.5",
  "serialNumber": "urn:uuid:8f12c9a1-4b2e-4f91-9e1a-1234567890ab",
  "version": 1,
  "metadata": {
    "timestamp": "2026-11-20T09:00:00Z",
    "component": {
      "type": "firmware",
      "name": "es-gw-400-firmware",
      "version": "3.4.2",
      "supplier": { "name": "EuroSmart IoT S.r.l." }
    }
  },
  "components": [
    {
      "bom-ref": "pkg:generic/openssl@3.0.13",
      "type": "library",
      "name": "openssl",
      "version": "3.0.13",
      "purl": "pkg:generic/openssl@3.0.13",
      "licenses": [{ "license": { "id": "Apache-2.0" } }]
    },
    {
      "bom-ref": "pkg:generic/mbedtls@3.5.1",
      "type": "library",
      "name": "mbedtls",
      "version": "3.5.1",
      "purl": "pkg:generic/mbedtls@3.5.1",
      "licenses": [{ "license": { "id": "Apache-2.0" } }]
    },
    {
      "bom-ref": "pkg:generic/busybox@1.36.1",
      "type": "operating-system",
      "name": "busybox",
      "version": "1.36.1",
      "purl": "pkg:generic/busybox@1.36.1",
      "licenses": [{ "license": { "id": "GPL-2.0-only" } }]
    }
  ]
}
EOF

jq '{format: .bomFormat, spec: .specVersion, components: [.components[] | {name, version, purl}]}' sbom/es_gw_400_v3.4.2.cdx.json
```

**Output atteso**: Riepilogo strutturato con `CycloneDX`, `1.5` e i 3 componenti top-level.

---

## Step 2: Pubblicazione CVD Policy conforme a RFC 9116 (`security.txt`)

```bash
cat <<'EOF' > well_known/security.txt
Contact: mailto:psirt@eurosmart.example.eu
Contact: https://eurosmart.example.eu/psirt/report
Expires: 2028-12-31T23:59:59.000Z
Encryption: https://eurosmart.example.eu/.well-known/psirt-pgp.asc
Preferred-Languages: it, en
Canonical: https://eurosmart.example.eu/.well-known/security.txt
Policy: https://eurosmart.example.eu/psirt/cvd-policy
EOF

grep -E "^(Contact|Expires|Policy):" well_known/security.txt
```

**Output atteso**: Presenza obbligatoria dei campi `Contact:` e `Expires:` (RFC 9116) e riferimento alla `Policy:` CVD (ETSI 5.2-1 & CRA Allegato I Parte II).

---

## Step 3: Creazione Documento VEX (Triage Vulnerabilità)

Supponiamo che vengano segnalate due CVE:
1. `CVE-2026-0001` su `busybox@1.36.1`: modulo `telnetd` non compilato nel firmware -> stato **`not_affected`**.
2. `CVE-2026-0042` su `openssl@3.0.13`: vulnerabilità **attivamente sfruttata** nel parsing TLS -> stato **`affected`** (fa scattare immediatamente Art. 14 CRA!).

```bash
cat <<'EOF' > vex/es_gw_400_vex.json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.5",
  "version": 1,
  "vulnerabilities": [
    {
      "id": "CVE-2026-0001",
      "affects": [{ "ref": "pkg:generic/busybox@1.36.1" }],
      "analysis": {
        "state": "not_affected",
        "justification": "code_not_present",
        "detail": "telnetd applet disabled at BusyBox compile time (CONFIG_TELNETD=n)."
      }
    },
    {
      "id": "CVE-2026-0042",
      "affects": [{ "ref": "pkg:generic/openssl@3.0.13" }],
      "analysis": {
        "state": "exploitable",
        "response": ["update"],
        "detail": "Actively exploited in the wild; triggers CRA Art. 14 CSIRT/ENISA notification."
      }
    }
  ]
}
EOF

jq '.vulnerabilities[] | {id, state: .analysis.state, detail: .analysis.detail}' vex/es_gw_400_vex.json
```

---

## Step 4: Generazione Automatica dei 3 Report ENISA / CSIRT (24h, 72h, 14gg)

Usa Python per calcolare automaticamente le scadenze legali a partire da `T0` (consapevolezza della vulnerabilità attivamente sfruttata) e generare i 3 payload strutturati per la **Single Reporting Platform (ENISA)**.

```bash
python3 - <<'PY'
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

t0 = datetime(2026, 11, 20, 14, 0, 0, tzinfo=timezone.utc)
patch_available = t0 + timedelta(days=5)  # Patch rilasciata dopo 5 giorni

reports = {
    "01_early_warning_24h.json": {
        "stage": "EARLY_WARNING",
        "legal_basis": "Regulation (EU) 2024/2847 Art. 14(2)(a)",
        "awareness_timestamp_utc": t0.isoformat(),
        "deadline_utc": (t0 + timedelta(hours=24)).isoformat(),
        "cve_id": "CVE-2026-0042",
        "product": "EuroSmart ES-GW-400 (fw 3.4.2)",
        "actively_exploited": True,
        "member_states_affected": ["IT", "DE", "FR"],
        "initial_mitigation": "Restrict external TLS management port via upstream firewall until OTA 3.4.3."
    },
    "02_vulnerability_notification_72h.json": {
        "stage": "VULNERABILITY_NOTIFICATION",
        "legal_basis": "Regulation (EU) 2024/2847 Art. 14(2)(b)",
        "deadline_utc": (t0 + timedelta(hours=72)).isoformat(),
        "cve_id": "CVE-2026-0042",
        "severity_assessment": "High",
        "corrective_measures_planned": "Upgrade OpenSSL to 3.0.15 and deploy signed OTA firmware v3.4.3.",
        "user_notification_sent": True
    },
    "03_final_report_14d_post_patch.json": {
        "stage": "FINAL_REPORT",
        "legal_basis": "Regulation (EU) 2024/2847 Art. 14(2)(c)",
        "patch_available_utc": patch_available.isoformat(),
        "deadline_utc": (patch_available + timedelta(days=14)).isoformat(),
        "cve_id": "CVE-2026-0042",
        "fixed_version": "3.4.3",
        "csaf_advisory_url": "https://eurosmart.example.eu/advisories/ES-2026-042.json",
        "root_cause_summary": "Upstream TLS extension parsing flaw in OpenSSL 3.0.13."
    }
}

out_dir = Path("/tmp/lab02_cra_sbom_csirt/csirt_reports")
for fname, payload in reports.items():
    p = out_dir / fname
    p.write_text(json.dumps(payload, indent=2))
    print(f"Generato: {p} -> Scadenza: {payload['deadline_utc']}")
PY
```

**Output atteso**:
- `01_early_warning_24h.json` -> scadenza `T0 + 24h` (`2026-11-21T14:00:00+00:00`)
- `02_vulnerability_notification_72h.json` -> scadenza `T0 + 72h` (`2026-11-23T14:00:00+00:00`)
- `03_final_report_14d_post_patch.json` -> scadenza `patch_available + 14 giorni` (`2026-12-09T14:00:00+00:00`)

---

## Verifica Finale
Verifica che tutti gli artefatti (SBOM, VEX, `security.txt`, 3 report ENISA) siano presenti e validi in JSON.

```bash
for f in /tmp/lab02_cra_sbom_csirt/sbom/*.json \
         /tmp/lab02_cra_sbom_csirt/vex/*.json \
         /tmp/lab02_cra_sbom_csirt/csirt_reports/*.json; do
  jq empty "$f" && echo "OK: $f"
done
echo "LAB 02 COMPLETATO CON SUCCESSO"
```
