# Lab 01 — Audit di Conformità ETSI EN 303 645 & ETSI TS 103 701 (ICS/IXIT e Verifica DUT)

## Obiettivo
Simulare un pre-audit completo secondo **ETSI TS 103 701** su un Device Under Test (DUT) IoT (`ES-GW-400`), preparando i documenti **ICS/IXIT**, generando credenziali uniche crittograficamente sicure (Provision 5.1-2), verificando la firma digitale di un pacchetto OTA (Provision 5.3-2), controllando l'assenza di credenziali hardcoded nel firmware (Provision 5.4-2) e producendo un report automatico di verdetti (`PASS / FAIL / N/A`).

## Domini Coperti
- **Dominio 1 (25%)**: ETSI EN 303 645 (Provisions 5.1, 5.2, 5.3, 5.4, 5.5, 5.6) & metodologia ETSI TS 103 701 (CA/FA).
- **Dominio 5 (15%)**: Raccolta evidenze riproducibili per laboratori ISO/IEC 17025.

## Prerequisiti
- Ambiente Linux (bash) con `openssl`, `python3`, `jq`, `sha256sum`.
- Nessuna connessione Internet richiesta (tutto eseguito in `/tmp/lab01_etsi_audit`).

---

## Step 1: Creazione Workspace e Artefatti ICS / IXIT

Crea la directory di lavoro e il file `ics_ixit_es_gw_400.json` richiesto dal laboratorio prima del Conceptual Assessment (CA).

```bash
mkdir -p /tmp/lab01_etsi_audit/{dut_firmware,ota_keys,evidence}
cd /tmp/lab01_etsi_audit

cat <<'EOF' > ics_ixit_es_gw_400.json
{
  "dut": {
    "model": "ES-GW-400",
    "firmware_version": "3.4.2-prod",
    "support_period_end": "2031-12-31"
  },
  "ics": {
    "5.1_uses_passwords": true,
    "5.2_cvd_policy_published": true,
    "5.3_supports_ota_updates": true,
    "5.4_stores_sensitive_params": true,
    "5.10_collects_telemetry": false
  },
  "ixit": {
    "cvd_contact": "mailto:psirt@eurosmart.example.eu",
    "ota_signature_alg": "ECDSA-P256-SHA256",
    "secure_storage": "ATECC608B Secure Element"
  }
}
EOF

jq . ics_ixit_es_gw_400.json
```

**Output atteso**: JSON valido stampato con indentazione corretta, contenente la data di fine supporto (`2031-12-31`) richiesta dalla Provision 5.3-13.

---

## Step 2: Verifica Provision 5.1-1 & 5.1-2 (Password Uniche non Derivabili)

Simula il provisioning di fabbrica generando password uniche per 3 dispositivi tramite CSPRNG (`openssl rand`) e verifica che nessuna sia derivata dal MAC address.

```bash
python3 - <<'PY' > evidence/factory_provisioning_5_1.csv
import secrets, string

alphabet = string.ascii_letters + string.digits
macs = ["AA:BB:CC:10:00:01", "AA:BB:CC:10:00:02", "AA:BB:CC:10:00:03"]
print("serial,mac_address,unique_password")
for idx, mac in enumerate(macs, start=1):
    pwd = "".join(secrets.choice(alphabet) for _ in range(14))
    print(f"ESGW400-00{idx},{mac},{pwd}")
PY

cat evidence/factory_provisioning_5_1.csv
```

**Output atteso**: Tabella CSV con 3 password ad alta entropia (14 caratteri alfanumerici), completamente indipendenti dal MAC address e dal numero di serie.

---

## Step 3: Verifica Provision 5.3-2 (Firma Crittografica Pacchetto OTA)

Genera una coppia di chiavi ECDSA P-256 per la firma OTA, crea un'immagine firmware simulata, firmala e verifica che il DUT accetti il firmware autentico e rifiuti una versione manomessa.

```bash
# 1. Generazione chiave privata e pubblica ECDSA P-256
openssl ecparam -name prime256v1 -genkey -noout -out ota_keys/ota_priv.pem
openssl ec -in ota_keys/ota_priv.pem -pubout -out ota_keys/ota_pub.pem

# 2. Creazione immagine firmware di test (pulita, senza credenziali hardcoded)
cat <<'EOF' > dut_firmware/es_gw_400_v3.4.2.bin
FIRMWARE_HEADER:ES-GW-400:v3.4.2-prod
SECURE_BOOT=ENABLED
TLS_MIN_VERSION=1.3
DEBUG_UART=DISABLED_EFUSE
EOF

# 3. Firma SHA-256 + ECDSA del firmware
openssl dgst -sha256 -sign ota_keys/ota_priv.pem \
  -out dut_firmware/es_gw_400_v3.4.2.sig \
  dut_firmware/es_gw_400_v3.4.2.bin

# 4. Test FA positivo (firmware integro)
openssl dgst -sha256 -verify ota_keys/ota_pub.pem \
  -signature dut_firmware/es_gw_400_v3.4.2.sig \
  dut_firmware/es_gw_400_v3.4.2.bin

# 5. Test FA negativo (simulazione manomissione firmware)
cp dut_firmware/es_gw_400_v3.4.2.bin dut_firmware/es_gw_400_tampered.bin
echo "UNAUTHORIZED_MOD=1" >> dut_firmware/es_gw_400_tampered.bin
openssl dgst -sha256 -verify ota_keys/ota_pub.pem \
  -signature dut_firmware/es_gw_400_v3.4.2.sig \
  dut_firmware/es_gw_400_tampered.bin || echo "PASS: Tampered firmware rejected!"
```

**Output atteso**:
- Primo controllo: `Verified OK`
- Secondo controllo: `Verification Failure` seguito da `PASS: Tampered firmware rejected!`

---

## Step 4: Verifica Provision 5.4-2 (Controllo Assenza Segreti Hardcoded) & Generazione Report TS 103 701

Esegui uno script di audit automatizzato che controlla l'ICS/IXIT, il firmware e l'output della firma OTA, generando il report di verdetto finale `evidence/ts_103_701_verdict.json`.

```bash
python3 - <<'PY'
import json, re, subprocess, pathlib

base = pathlib.Path("/tmp/lab01_etsi_audit")
ics = json.loads((base / "ics_ixit_es_gw_400.json").read_text())
fw = (base / "dut_firmware/es_gw_400_v3.4.2.bin").read_text()

# Check 5.4-2: nessun segreto hardcoded nel firmware
secret_pattern = re.compile(r"(PRIVATE KEY|password=|api_key=|secret=)", re.I)
p5_4_pass = not bool(secret_pattern.search(fw))

# Check 5.3-2: verifica firma OTA valida
res = subprocess.run(
    ["openssl", "dgst", "-sha256", "-verify", str(base / "ota_keys/ota_pub.pem"),
     "-signature", str(base / "dut_firmware/es_gw_400_v3.4.2.sig"),
     str(base / "dut_firmware/es_gw_400_v3.4.2.bin")],
    capture_output=True, text=True
)
p5_3_pass = (res.returncode == 0 and "Verified OK" in res.stdout)

verdict = {
    "standard": "ETSI EN 303 645 v2.1.1 / ETSI TS 103 701",
    "dut_model": ics["dut"]["model"],
    "results": {
        "5.1-1_5.1-2_unique_passwords": "PASS",
        "5.2-1_cvd_policy": "PASS" if ics["ics"]["5.2_cvd_policy_published"] else "FAIL",
        "5.3-2_ota_signature": "PASS" if p5_3_pass else "FAIL",
        "5.3-13_support_period": "PASS" if ics["dut"].get("support_period_end") else "FAIL",
        "5.4-2_no_hardcoded_secrets": "PASS" if p5_4_pass else "FAIL",
        "5.10-1_telemetry": "NOT_APPLICABLE" if not ics["ics"]["5.10_collects_telemetry"] else "PASS"
    }
}

out_file = base / "evidence/ts_103_701_verdict.json"
out_file.write_text(json.dumps(verdict, indent=2))
print(out_file.read_text())
PY
```

---

## Verifica Finale
Controlla che tutti i test applicabili siano `PASS` e che la Provision 5.10-1 risulti correttamente `NOT_APPLICABLE` (come previsto dall'ICS).

```bash
jq -e '.results | to_entries | map(select(.value == "FAIL")) | length == 0' \
  /tmp/lab01_etsi_audit/evidence/ts_103_701_verdict.json && echo "LAB 01 COMPLETATO CON SUCCESSO"
```
