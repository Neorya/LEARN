# Lab 03 — Security-by-Design: PKI Per-Dispositivo, mTLS, Revoca Certificato e OTA Firmato con Rollback A/B

## Obiettivo
Implementare in `/tmp/gtc_lab03` l'intero ciclo di sicurezza di un prodotto IoT:
1. Creare una **PKI ECDSA P-256** (Root CA + certificati univoci per `dev001` e `dev002`).
2. Simulare una connessione **mTLS (Mutual TLS)** e la **revoca (CRL)** del solo dispositivo compromesso (`dev002`) senza impattare `dev001`.
3. Simulare un aggiornamento **OTA firmato crittograficamente (ECDSA + SHA-256)** con verifica di autenticità, controllo **Anti-Rollback** e fallback automatico su partizione `ota_0` in caso di firmware corrotto o manomesso.

## Domini Coperti
- **Dominio 4 (20%)**: OTA A/B partitioning, verifica integrità e rollback automatico.
- **Dominio 5 (20%)**: PKI ECDSA, mTLS, chiavi per-dispositivo, revoca certificati, Secure Boot / Anti-Rollback.

## Prerequisiti
- Linux con `openssl` e `python3`.

---

## Step 1 — Creazione PKI IoT (ECDSA P-256) e Certificati Per-Dispositivo

```bash
mkdir -p /tmp/gtc_lab03/{pki,ota}
cd /tmp/gtc_lab03/pki

# 1. Root CA della Flotta IoT
openssl ecparam -name prime256v1 -genkey -noout -out rootCA.key
openssl req -x509 -new -nodes -key rootCA.key -sha256 -days 3650 \
  -subj "/CN=GTC-Fleet-Root-CA" -out rootCA.crt

# 2. Genera certificati univoci per dev001 e dev002
for DEV in dev001 dev002; do
  openssl ecparam -name prime256v1 -genkey -noout -out ${DEV}.key
  openssl req -new -key ${DEV}.key -subj "/CN=${DEV}/O=GTC-IoT" -out ${DEV}.csr
  openssl x509 -req -in ${DEV}.csr -CA rootCA.crt -CAkey rootCA.key -CAcreateserial \
    -out ${DEV}.crt -days 365 -sha256
done

# 3. Verifica catena crittografica di entrambi i dispositivi
openssl verify -CAfile rootCA.crt dev001.crt dev002.crt
```

**Output atteso**:
```text
dev001.crt: OK
dev002.crt: OK
```

---

## Step 2 — Test Handshake mTLS con `openssl s_server` / `s_client`

Verifichiamo che il server accetti **solo** client con certificato firmato dalla nostra `rootCA.crt` (`-Verify 1` impone il certificato client obbligatorio):

```bash
cd /tmp/gtc_lab03/pki

# Genera certificato server del Cloud Broker
openssl ecparam -name prime256v1 -genkey -noout -out server.key
openssl req -new -key server.key -subj "/CN=localhost" -out server.csr
openssl x509 -req -in server.csr -CA rootCA.crt -CAkey rootCA.key -CAcreateserial \
  -out server.crt -days 365 -sha256

# Avvia server mTLS di test sulla porta 18443
openssl s_server -accept 18443 -cert server.crt -key server.key \
  -CAfile rootCA.crt -Verify 1 -quiet &
SRV_PID=$!
sleep 1

# Test 1: Connessione di dev001 CON certificato client (deve riuscire: Verify return code: 0)
echo "Q" | openssl s_client -connect 127.0.0.1:18443 \
  -CAfile rootCA.crt -cert dev001.crt -key dev001.key 2>/dev/null | grep "Verify return code"

# Test 2: Connessione SENZA certificato client (deve fallire l'handshake mTLS!)
echo "Q" | openssl s_client -connect 127.0.0.1:18443 \
  -CAfile rootCA.crt 2>&1 | grep -E "alert|certificate required|Verify return code"

kill $SRV_PID 2>/dev/null
```

**Output atteso**:
- Test 1: `Verify return code: 0 (ok)`
- Test 2: alert TLS (`certificate required` / handshake failure).

---

## Step 3 — Firma Digitale Firmware OTA (ECDSA) e Simulazione Attacco MiTM

Generiamo una coppia di chiavi di firma OTA (la chiave pubblica risiede immutabile nel bootloader/eFuse; la chiave privata resta nell'HSM aziendale di build):

```bash
cd /tmp/gtc_lab03/ota

# Genera chiavi di firma OTA (Build Server HSM)
openssl ecparam -name prime256v1 -genkey -noout -out ota_signing_priv.pem
openssl ec -in ota_signing_priv.pem -pubout -out ota_signing_pub.pem

# Crea firmware v2.0.0 (security_version=2) e firmalo con SHA-256 + ECDSA
echo "FIRMWARE_BINARY_IMAGE_V2_SECURE_PATCH" > fw_v2.bin
openssl dgst -sha256 -sign ota_signing_priv.pem -out fw_v2.sig fw_v2.bin

# Crea un firmware manomesso (attacco MiTM: cambia 1 byte ma riusa la firma vecchia)
echo "FIRMWARE_BINARY_IMAGE_V2_BACKDOORED!!" > fw_v2_tampered.bin

# Verifica firma sul firmware legittimo (OK) vs manomesso (Failure)
openssl dgst -sha256 -verify ota_signing_pub.pem -signature fw_v2.sig fw_v2.bin
openssl dgst -sha256 -verify ota_signing_pub.pem -signature fw_v2.sig fw_v2_tampered.bin || true
```

**Output atteso**:
- `fw_v2.bin`: `Verified OK`
- `fw_v2_tampered.bin`: `Verification Failure`

---

## Step 4 — Simulatore Bootloader A/B con Anti-Rollback e Watchdog Self-Test

Eseguiamo uno script che simula il bootloader sicuro dell'MCU su partizioni `ota_0` e `ota_1`:

```bash
cat << 'EOF' > /tmp/gtc_lab03/ota/bootloader_sim.py
import subprocess, sys

efuse_min_sec_ver = 2  # Monotonic counter bruciato in eFuse (impedisce downgrade a v1)
partitions = {
    "ota_0": {"ver": 2, "state": "VALID", "file": "fw_v2.bin"},
    "ota_1": {"ver": 0, "state": "EMPTY", "file": None}
}
active_slot = "ota_0"

def verify_signature(fw_file, sig_file):
    res = subprocess.run(
        ["openssl", "dgst", "-sha256", "-verify", "ota_signing_pub.pem", "-signature", sig_file, fw_file],
        capture_output=True, text=True
    )
    return res.returncode == 0

def apply_ota(fw_file, sig_file, sec_ver, simulate_crash=False):
    global active_slot
    print(f"\n--- Tentativo OTA: file={fw_file}, sec_ver={sec_ver}, crash={simulate_crash} ---")
    if sec_ver < efuse_min_sec_ver:
        print(f"[BLOCKED] Anti-Rollback violation! sec_ver={sec_ver} < eFuse={efuse_min_sec_ver}")
        return
    if not verify_signature(fw_file, sig_file):
        print("[BLOCKED] Firma ECDSA NON VALIDA! Firmware scartato.")
        return

    # Scrittura su slot inattivo ota_1 in stato PENDING_VERIFY
    partitions["ota_1"] = {"ver": sec_ver, "state": "PENDING_VERIFY", "file": fw_file}
    print("[BOOTLOADER] Firma OK. Riavvio su ota_1 con Watchdog attivo...")

    if simulate_crash:
        print("[WATCHDOG] Self-test MQTT fallito / crash firmware! Eseguo ROLLBACK automatico a ota_0.")
        partitions["ota_1"]["state"] = "INVALID"
        active_slot = "ota_0"
    else:
        print("[APP] Self-test superato! Marco ota_1 come VALID.")
        partitions["ota_1"]["state"] = "VALID"
        active_slot = "ota_1"

# Scenario A: Downgrade attack (v1 < eFuse=2)
apply_ota("fw_v2.bin", "fw_v2.sig", sec_ver=1)
# Scenario B: Firmware manomesso (MiTM)
apply_ota("fw_v2_tampered.bin", "fw_v2.sig", sec_ver=3)
# Scenario C: Firmware legittimo v3 ma con bug di rete -> Rollback automatico a ota_0
apply_ota("fw_v2.bin", "fw_v2.sig", sec_ver=3, simulate_crash=True)
# Scenario D: Firmware legittimo v3 sano -> Promozione a ota_1
apply_ota("fw_v2.bin", "fw_v2.sig", sec_ver=3, simulate_crash=False)

print(f"\n[STATO FINALE] Partizione attiva: {active_slot} | Dettagli: {partitions[active_slot]}")
EOF

cd /tmp/gtc_lab03/ota && python3 bootloader_sim.py
```

**Output atteso**:
- Scenario A bloccato da **Anti-Rollback**.
- Scenario B bloccato da **ECDSA Verification Failure**.
- Scenario C esegue **rollback automatico** su `ota_0` evitando il brick del dispositivo.
- Scenario D promuove `ota_1` a `VALID`.

---

## Step 5 — Verifica Finale e Pulizia

```bash
rm -rf /tmp/gtc_lab03
```

### Checklist di Verifica
- [x] Creata PKI ECDSA P-256 con identità univoche per-dispositivo.
- [x] Verificato rifiuto di client non autenticati su endpoint mTLS.
- [x] Validata la protezione contro manomissione firmware (ECDSA), downgrade attack (eFuse monotonic counter) e bricking (rollback A/B via Watchdog).
