# Lab 02 — DPS X.509 CA Chain, Proof-of-Possession & Custom Allocation Policy

## Obiettivo
Costruire da zero una **catena PKI X.509 completa** (Root CA → Verification Certificate per Proof-of-Possession → Leaf Device Certificate), generare una **Derived Symmetric Key** HMAC-SHA256, configurare un **Group Enrollment DPS** e testare una **Custom Allocation Policy** (Azure Function Webhook) con routing multi-tenant.

## Domini AZ-220 Coperti
- **Dominio 2**: Provision and Manage Devices — DPS (20–25%)
- **Dominio 5**: Security (X.509 PKI & Revoca dispositivi)

## Prerequisiti
- Linux/macOS con `openssl` e `python3`.
- Opzionale per ambiente cloud reale: `az` CLI con `azure-iot`.

---

## Step 1 — Creazione Root CA X.509 in `/tmp/az220_lab02`
```bash
mkdir -p /tmp/az220_lab02/certs && cd /tmp/az220_lab02/certs

# 1. Generazione chiave privata e certificato Root CA self-signed
openssl genrsa -out root-ca.key 4096
openssl req -x509 -new -nodes -key root-ca.key -sha256 -days 3650 \
  -subj "/C=IT/O=AcmeIoT/CN=Acme-IoT-Root-CA" \
  -out root-ca.pem

# Verifica Subject e Issuer
openssl x509 -in root-ca.pem -noout -subject -issuer
```

## Step 2 — Simulazione Proof-of-Possession (PoP) per DPS
Su Azure DPS, dopo `az iot dps certificate create` e `az iot dps certificate generate-verification-code`, DPS restituisce un codice esadecimale (es. `1A2B3C4D5E6F7A8B9C0D1E2F3A4B5C6D`). Dobbiamo firmare un certificato con `CN=<VERIFICATION_CODE>` usando la chiave privata della Root CA.

```bash
VERIFICATION_CODE="1A2B3C4D5E6F7A8B9C0D1E2F3A4B5C6D"

# Generazione chiave e CSR con CN = Verification Code
openssl genrsa -out pop-verify.key 2048
openssl req -new -key pop-verify.key \
  -subj "/CN=${VERIFICATION_CODE}" \
  -out pop-verify.csr

# Firma del certificato di verifica con la Root CA
openssl x509 -req -in pop-verify.csr \
  -CA root-ca.pem -CAkey root-ca.key -CAcreateserial \
  -out pop-verify.pem -days 30 -sha256

# Verifica crittografica della catena (deve restituire: pop-verify.pem: OK)
openssl verify -CAfile root-ca.pem pop-verify.pem
```

### Output Atteso
```text
pop-verify.pem: OK
```

## Step 3 — Emissione Certificato Leaf per il Dispositivo (`sensor-eu-007`)
Nel Group Enrollment X.509 di DPS, il **Common Name (`CN`)** del certificato leaf del dispositivo diventa automaticamente il `registrationId` (e il `deviceId` in IoT Hub).

```bash
DEVICE_ID="sensor-eu-007"

openssl genrsa -out "${DEVICE_ID}.key" 2048
openssl req -new -key "${DEVICE_ID}.key" \
  -subj "/CN=${DEVICE_ID}" \
  -out "${DEVICE_ID}.csr"

openssl x509 -req -in "${DEVICE_ID}.csr" \
  -CA root-ca.pem -CAkey root-ca.key -CAcreateserial \
  -out "${DEVICE_ID}.pem" -days 365 -sha256

openssl verify -CAfile root-ca.pem "${DEVICE_ID}.pem"
openssl x509 -in "${DEVICE_ID}.pem" -noout -subject -fingerprint -sha256
```

## Step 4 — Simulazione Custom Allocation Policy Webhook & Derivazione Chiave Simmetrica
Creiamo uno script Python che:
1. Calcola la **Device Derived Key** per un Group Enrollment Symmetric Key (`HMAC-SHA256`).
2. Simula una **Azure Function Custom Allocation Policy** che riceve il payload JSON di DPS e assegna il dispositivo all'IoT Hub corretto in base al campo `customPayload.region`, impostando l'`initialTwin`.

```bash
cat << 'EOF' > /tmp/az220_lab02/dps_webhook_sim.py
import base64, hashlib, hmac, json

# 1. Calcolo Device Derived Key (Symmetric Key Group Enrollment)
group_primary_key = base64.b64encode(b"SuperSecretGroupPrimaryKeyForAZ220!").decode()
registration_id = "sensor-eu-007"
derived_key = base64.b64encode(
    hmac.new(base64.b64decode(group_primary_key), registration_id.encode("utf-8"), hashlib.sha256).digest()
).decode()
print(f"[SYMMETRIC GROUP] RegistrationId={registration_id} -> DerivedKey={derived_key}")

# 2. Simulazione Azure Function Custom Allocation Policy
def allocate_device(dps_request):
    reg_id = dps_request["deviceRuntimeContext"]["registrationId"]
    custom_payload = dps_request["deviceRuntimeContext"].get("payload", {})
    linked_hubs = dps_request["linkedHubs"]
    region = custom_payload.get("region", "eu")

    selected_hub = next((h for h in linked_hubs if f"-{region}-" in h), linked_hubs[0])
    return {
        "iotHubHostName": selected_hub,
        "initialTwin": {
            "tags": {"region": region, "tenant": custom_payload.get("tenant", "default")},
            "properties": {"desired": {"telemetryIntervalSec": 30}},
        },
    }

sample_dps_req = {
    "enrollmentGroup": {"enrollmentGroupId": "grp-x509-global"},
    "deviceRuntimeContext": {
        "registrationId": "sensor-eu-007",
        "payload": {"region": "us", "tenant": "contoso"},
    },
    "linkedHubs": [
        "ih-prod-eu-01.azure-devices.net",
        "ih-prod-us-01.azure-devices.net",
    ],
}

response = allocate_device(sample_dps_req)
print("[CUSTOM ALLOCATION RESPONSE]")
print(json.dumps(response, indent=2))
EOF

python3 /tmp/az220_lab02/dps_webhook_sim.py
```

### Output Atteso
```text
[SYMMETRIC GROUP] RegistrationId=sensor-eu-007 -> DerivedKey=...
[CUSTOM ALLOCATION RESPONSE]
{
  "iotHubHostName": "ih-prod-us-01.azure-devices.net",
  "initialTwin": {
    "tags": {
      "region": "us",
      "tenant": "contoso"
    },
    "properties": {
      "desired": {
        "telemetryIntervalSec": 30
      }
    }
  }
}
```

## Step 5 — Comandi Azure CLI Reali per DPS (CA Upload, PoP, Group Enrollment & Revoca)
```bash
DPS="dps-az220-prod"
RG="rg-az220-lab02"

# 1. Carica Root CA e genera Verification Code
az iot dps certificate create --dps-name "$DPS" --resource-group "$RG" \
  --name acme-root-ca --path /tmp/az220_lab02/certs/root-ca.pem

ETAG=$(az iot dps certificate show --dps-name "$DPS" --resource-group "$RG" \
  --name acme-root-ca --query etag -o tsv)

az iot dps certificate generate-verification-code --dps-name "$DPS" --resource-group "$RG" \
  --name acme-root-ca --etag "$ETAG"

# 2. Verifica Proof-of-Possession
az iot dps certificate verify --dps-name "$DPS" --resource-group "$RG" \
  --name acme-root-ca --etag "$ETAG" --path /tmp/az220_lab02/certs/pop-verify.pem

# 3. Crea Group Enrollment X.509 con Reprovisioning Reset Data (cambio tenant sicuro)
az iot dps enrollment-group create --dps-name "$DPS" --resource-group "$RG" \
  --enrollment-id grp-x509-global \
  --ca-name acme-root-ca \
  --allocation-policy hashed \
  --reprovision-policy reprovisionandresetdata

# 4. Revoca di un SINGOLO device del gruppo senza revocare la CA (domanda classica AZ-220!)
az iot dps enrollment create --dps-name "$DPS" --resource-group "$RG" \
  --enrollment-id revoke-sensor-eu-007 \
  --attestation-type x509 \
  --certificate-path /tmp/az220_lab02/certs/sensor-eu-007.pem \
  --provisioning-status disabled
```

## Verifica Finale
1. `openssl verify -CAfile root-ca.pem sensor-eu-007.pem` restituisce `OK`.
2. Lo script webhook seleziona correttamente `ih-prod-us-01.azure-devices.net` in base al `customPayload`.
3. Pulizia locale: `rm -rf /tmp/az220_lab02`.
