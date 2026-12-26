# Lab 01 — AWS IoT Core: PKI X.509, Provisioning (JITP/Claim) & Least-Privilege IoT Policies

## Obiettivo
Costruire end-to-end l'infrastruttura crittografica X.509 richiesta da **AWS IoT Core** per **Just-in-Time Provisioning (JITP)**, generare un certificato dispositivo con CSR (simulando un chip sicuro), scrivere un **Provisioning Template** JITP e una **IoT Policy least-privilege** basata su **Policy Variables**, e validare localmente la catena mTLS e la sintassi JSON/Policy.

## Domini Coperti
- **Dominio 1 (24%)**: AWS IoT Core, Connettività & Provisioning (X.509 mTLS, CA privata, JITP, Fleet Provisioning, IoT Policies, Policy Variables).
- **Dominio 5 (18%)**: Sicurezza IoT (nessuna wildcard `*`, identità univoca per dispositivo).

## Prerequisiti
- Linux/macOS con `openssl`, `python3`, `jq` (opzionale).
- (Opzionale per deploy su cloud) `aws` CLI v2 configurata con permessi `iot:*` e `iam:PassRole`.

---

## Step 1 — Creare la Directory di Lavoro e la Root CA Aziendale

```bash
mkdir -p /tmp/aws_iot_lab01/pki /tmp/aws_iot_lab01/templates
cd /tmp/aws_iot_lab01/pki

# 1. Genera la chiave privata della CA aziendale (ECDSA P-256)
openssl ecparam -name prime256v1 -genkey -noout -out companyRootCA.key

# 2. Genera il certificato autofirmato della Root CA (valido 10 anni)
openssl req -x509 -new -nodes -key companyRootCA.key -sha256 -days 3650 \
  -subj "/C=IT/O=ExampleIndustrial/CN=ExampleIoTRootCA" \
  -out companyRootCA.pem

# Verifica il certificato CA
openssl x509 -in companyRootCA.pem -noout -subject -issuer -dates
```

**Output atteso:**
```text
subject=C = IT, O = ExampleIndustrial, CN = ExampleIoTRootCA
issuer=C = IT, O = ExampleIndustrial, CN = ExampleIoTRootCA
notBefore=...
notAfter=...
```

---

## Step 2 — Generare il Verification Certificate (Proof-of-Possession per AWS IoT Core)

Quando registri una CA privata su AWS IoT Core (`aws iot register-ca-certificate`), AWS richiede un **Verification Certificate** il cui `Common Name (CN)` sia il `registrationCode` restituito da `aws iot get-registration-code`. Simuliamo il flusso con un codice di registrazione di test:

```bash
cd /tmp/aws_iot_lab01/pki
REG_CODE="a1b2c3d4e5f678901234567890abcdef1234567890abcdef1234567890abcdef"

# Genera chiave e CSR con CN = registrationCode
openssl ecparam -name prime256v1 -genkey -noout -out verificationCert.key
openssl req -new -key verificationCert.key \
  -subj "/CN=${REG_CODE}" \
  -out verificationCert.csr

# Firma il verification certificate con la nostra Root CA
openssl x509 -req -in verificationCert.csr \
  -CA companyRootCA.pem -CAkey companyRootCA.key -CAcreateserial \
  -out verificationCert.pem -days 30 -sha256

openssl verify -CAfile companyRootCA.pem verificationCert.pem
```

**Output atteso:**
```text
verificationCert.pem: OK
```

---

## Step 3 — Generare il Certificato Dispositivo (simulando `CN = pump-042`)

In produzione la chiave privata resta nel Secure Element del dispositivo; il `CommonName` del certificato viene poi letto dinamicamente dal Provisioning Template JITP tramite `AWS::IoT::Certificate::CommonName`.

```bash
cd /tmp/aws_iot_lab01/pki

openssl ecparam -name prime256v1 -genkey -noout -out pump-042.key
openssl req -new -key pump-042.key \
  -subj "/C=IT/O=ExampleIndustrial/CN=pump-042" \
  -out pump-042.csr

openssl x509 -req -in pump-042.csr \
  -CA companyRootCA.pem -CAkey companyRootCA.key -CAcreateserial \
  -out pump-042.pem -days 365 -sha256

# Verifica catena mTLS completa
openssl verify -CAfile companyRootCA.pem pump-042.pem
```

---

## Step 4 — Scrivere il Provisioning Template JITP e la IoT Policy Least-Privilege

```bash
cat <<'EOF' > /tmp/aws_iot_lab01/templates/jitp-template.json
{
  "templateBody": "{\"Parameters\":{\"AWS::IoT::Certificate::CommonName\":{\"Type\":\"String\"},\"AWS::IoT::Certificate::Id\":{\"Type\":\"String\"}},\"Resources\":{\"thing\":{\"Type\":\"AWS::IoT::Thing\",\"Properties\":{\"ThingName\":{\"Ref\":\"AWS::IoT::Certificate::CommonName\"},\"AttributePayload\":{\"version\":\"v1\",\"provisioning\":\"jitp\"}}},\"certificate\":{\"Type\":\"AWS::IoT::Certificate\",\"Properties\":{\"CertificateId\":{\"Ref\":\"AWS::IoT::Certificate::Id\"},\"Status\":\"ACTIVE\"}},\"policy\":{\"Type\":\"AWS::IoT::Policy\",\"Properties\":{\"PolicyName\":\"LeastPrivilegeTelemetryPolicy\"}}}}",
  "roleArn": "arn:aws:iam::123456789012:role/IoTJITPProvisioningRole"
}
EOF

cat <<'EOF' > /tmp/aws_iot_lab01/templates/least-privilege-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iot:Connect",
      "Resource": "arn:aws:iot:eu-west-1:123456789012:client/${iot:Connection.Thing.ThingName}",
      "Condition": {
        "Bool": {
          "iot:Connection.Thing.IsAttached": "true"
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": "iot:Publish",
      "Resource": [
        "arn:aws:iot:eu-west-1:123456789012:topic/telemetry/${iot:Connection.Thing.ThingName}/*",
        "arn:aws:iot:eu-west-1:123456789012:topic/$aws/things/${iot:Connection.Thing.ThingName}/shadow/name/config/update"
      ]
    },
    {
      "Effect": "Allow",
      "Action": "iot:Subscribe",
      "Resource": [
        "arn:aws:iot:eu-west-1:123456789012:topicfilter/commands/${iot:Connection.Thing.ThingName}/#",
        "arn:aws:iot:eu-west-1:123456789012:topicfilter/$aws/things/${iot:Connection.Thing.ThingName}/shadow/name/config/update/delta"
      ]
    },
    {
      "Effect": "Allow",
      "Action": "iot:Receive",
      "Resource": [
        "arn:aws:iot:eu-west-1:123456789012:topic/commands/${iot:Connection.Thing.ThingName}/*",
        "arn:aws:iot:eu-west-1:123456789012:topic/$aws/things/${iot:Connection.Thing.ThingName}/shadow/name/config/update/delta"
      ]
    }
  ]
}
EOF
```

---

## Step 5 — Verifica Automatizzata Locale (Policy Audit + PKI Validation)

Eseguiamo uno script Python che simula i controlli di **Device Defender Audit** sulla policy e verifica la coerenza del template JITP:

```bash
python3 - <<'PY'
import json, subprocess

# 1. Valida JSON template JITP e nested templateBody
with open("/tmp/aws_iot_lab01/templates/jitp-template.json") as f:
    jitp = json.load(f)
body = json.loads(jitp["templateBody"])
assert body["Resources"]["certificate"]["Properties"]["Status"] == "ACTIVE"
assert body["Resources"]["thing"]["Properties"]["ThingName"]["Ref"] == "AWS::IoT::Certificate::CommonName"
print("[OK] JITP Template valido e attiva automaticamente il certificato")

# 2. Valida Least-Privilege IoT Policy (Simulazione Device Defender Audit)
with open("/tmp/aws_iot_lab01/templates/least-privilege-policy.json") as f:
    pol = json.load(f)

for st in pol["Statement"]:
    res = st["Resource"] if isinstance(st["Resource"], list) else [st["Resource"]]
    for r in res:
        assert not r.endswith(":*") and not r.endswith(":topic/*"), f"Policy troppo permissiva: {r}"
        assert "${iot:Connection.Thing.ThingName}" in r, f"Manca Policy Variable in: {r}"
    if st["Action"] == "iot:Subscribe":
        assert all(":topicfilter/" in r for r in res), "iot:Subscribe richiede :topicfilter/"
    if st["Action"] in ("iot:Publish", "iot:Receive"):
        assert all(":topic/" in r for r in res), f"{st['Action']} richiede :topic/"
print("[OK] IoT Policy supera i check di sicurezza (zero wildcard root, ARN corretti)")

# 3. Verifica catena X.509
out = subprocess.check_output(
    ["openssl", "verify", "-CAfile", "/tmp/aws_iot_lab01/pki/companyRootCA.pem", "/tmp/aws_iot_lab01/pki/pump-042.pem"],
    text=True
).strip()
assert out.endswith(": OK")
print(f"[OK] Verifica mTLS X.509: {out}")
PY
```

**Comandi AWS CLI reali per il deploy su account AWS:**
```bash
# Crea la policy
aws iot create-policy \
  --policy-name LeastPrivilegeTelemetryPolicy \
  --policy-document file:///tmp/aws_iot_lab01/templates/least-privilege-policy.json

# Registra la CA con JITP abilitato
aws iot register-ca-certificate \
  --ca-certificate file:///tmp/aws_iot_lab01/pki/companyRootCA.pem \
  --verification-certificate file:///tmp/aws_iot_lab01/pki/verificationCert.pem \
  --set-as-active \
  --allow-auto-registration \
  --registration-config file:///tmp/aws_iot_lab01/templates/jitp-template.json
```
