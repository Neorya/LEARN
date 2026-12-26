# Lab 02 — Firmware Inspection & IoT Protocol Configuration Audit

## Obiettivo del Laboratorio
Costruire un'immagine firmware IoT simulata in `/tmp/cpent_lab02` (contenente un header binario, un archivio rootfs compresso e configurazioni di servizi MQTT/CoAP), analizzarne la struttura e l'entropia, estrarre il filesystem e condurre un audit di sicurezza sulle configurazioni dei servizi embedded.

## Domini CPENT Coperti
- **Dominio 02**: IoT & Firmware Security Assessment
- **Dominio 06**: Automazione e analisi strutturata

## Prerequisiti
- Ambiente Linux con `python3`, `tar`, `gzip`, `file`, `strings`, `sha256sum` (opzionale `binwalk`).

---

## Step Operativi

### Step 1 — Creazione della Struttura del Firmware Simulato
Creare un mini root filesystem embedded con file di configurazione IoT contenenti alcune misconfigurazioni didattiche tipiche (broker MQTT con accesso anonimo, debug UART abilitato):
```bash
mkdir -p /tmp/cpent_lab02/fake_rootfs/etc/{mosquitto,init.d}
cd /tmp/cpent_lab02

cat <<'EOF' > fake_rootfs/etc/mosquitto/mosquitto.conf
listener 1883
allow_anonymous true
persistence false
EOF

cat <<'EOF' > fake_rootfs/etc/device.conf
DEVICE_MODEL=IoT-Gateway-X200
FIRMWARE_VERSION=2.4.1
UART_DEBUG_CONSOLE=enabled
COAP_DTLS_ENABLED=false
EOF

tar -czf rootfs.tar.gz -C fake_rootfs .
```

### Step 2 — Assemblaggio dell'Immagine Firmware Binaria
Combinare un finto header bootloader (padding + firma) con l'archivio compresso `rootfs.tar.gz` per ottenere `gateway_fw.bin`:
```bash
python3 - <<'EOF'
header = b"UBOOT_HDR_V2" + b"\x00" * 500
payload = open("/tmp/cpent_lab02/rootfs.tar.gz", "rb").read()
with open("/tmp/cpent_lab02/gateway_fw.bin", "wb") as f:
    f.write(header + payload)
print("Creato gateway_fw.bin, byte totali:", len(header) + len(payload))
EOF
```

### Step 3 — Analisi Statica, Hash ed Entropia
Verificare integrità, metadati, offset gzip (`1f 8b`) ed entropia di Shannon tramite Python (funziona anche senza `binwalk`):
```bash
sha256sum gateway_fw.bin
file gateway_fw.bin
strings -n 6 gateway_fw.bin | head -n 10

python3 - <<'EOF'
import math
data = open("/tmp/cpent_lab02/gateway_fw.bin", "rb").read()
offset = data.find(b"\x1f\x8b\x08")
freq = [0]*256
for b in data:
    freq[b] += 1
entropy = -sum((c/len(data))*math.log2(c/len(data)) for c in freq if c)
print(f"Offset firma gzip: {offset}")
print(f"Entropia Shannon globale: {entropy:.3f} bit/byte (max 8.0)")
EOF
```
**Output atteso**: offset della firma gzip pari a `512` e valore di entropia intermedio (poiché l'immagine combina header a bassa entropia con archivio compresso).

### Step 4 — Estrazione del RootFS e Audit delle Configurazioni
Estrarre il payload a partire dall'offset individuato (`512`) e ispezionare i file di configurazione:
```bash
mkdir -p /tmp/cpent_lab02/extracted
dd if=/tmp/cpent_lab02/gateway_fw.bin of=/tmp/cpent_lab02/extracted/rootfs.tar.gz bs=1 skip=512 status=none
tar -xzf /tmp/cpent_lab02/extracted/rootfs.tar.gz -C /tmp/cpent_lab02/extracted

grep -rnE "allow_anonymous|UART_DEBUG|DTLS" /tmp/cpent_lab02/extracted/etc/
```
**Output atteso**: individuazione delle 3 criticità di configurazione (`allow_anonymous true`, `UART_DEBUG_CONSOLE=enabled`, `COAP_DTLS_ENABLED=false`).

### Step 5 — Applicazione delle Remediation di Hardening
Generare la configurazione sicura consigliata per il broker MQTT:
```bash
cat <<'EOF' > /tmp/cpent_lab02/extracted/etc/mosquitto/mosquitto_hardened.conf
listener 8883
allow_anonymous false
password_file /etc/mosquitto/passwd
acl_file /etc/mosquitto/acl
cafile /etc/mosquitto/certs/ca.crt
certfile /etc/mosquitto/certs/server.crt
keyfile /etc/mosquitto/certs/server.key
require_certificate true
EOF
```

---

## Verifica Finale
Confermare che la configurazione hardening disabiliti l'accesso anonimo e imponga TLS su porta `8883`:
```bash
grep -E "^(listener|allow_anonymous|require_certificate)" /tmp/cpent_lab02/extracted/etc/mosquitto/mosquitto_hardened.conf
```
**Output atteso**:
```text
listener 8883
allow_anonymous false
require_certificate true
```
