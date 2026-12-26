# Lab 03 — PKI X.509, Crittografia AEAD (AES-GCM vs ECB), FIM e Correlazione Log SIEM

**Obiettivo del Laboratorio**: Costruire una **Mini-PKI X.509 v3** completa con SAN e verifica della catena di fiducia, dimostrare concretamente la debolezza di **AES-ECB** rispetto a **AES-256-GCM (AEAD)** e la differenza tra **HMAC** e **Firma Digitale (Non-Repudiation)**, quindi generare un dataset di log multi-sorgente in `/tmp/sscp_lab03` per eseguire **File Integrity Monitoring (FIM)** e **correlazione SIEM** (brute-force SSH + lateral movement + SSRF).

**Domini SSCP coperti**: Dominio 3 (Monitoring & Analysis), Dominio 4 (Incident Response), Dominio 5 (Cryptography), Dominio 6 (Network Security) e Dominio 7 (Systems & Application Security).

---

## Step 1 — Costruzione Mini-PKI X.509 v3 (Root CA + Server Cert con SAN)

Crea lo spazio di lavoro isolato in `/tmp/sscp_lab03` e genera una Root CA e un certificato server con estensione **SAN (Subject Alternative Name)**, obbligatoria nei browser moderni:

```bash
mkdir -p /tmp/sscp_lab03/{pki,crypto,fim,logs}
cd /tmp/sscp_lab03/pki

# 1. Genera chiave privata ECDSA P-256 e certificato self-signed della Root CA (offline)
openssl ecparam -name prime256v1 -genkey -noout -out rootCA.key
chmod 600 rootCA.key
openssl req -x509 -new -nodes -key rootCA.key -sha256 -days 3650 \
  -subj "/C=IT/O=SSCP Corp/CN=SSCP Corp Root CA" \
  -out rootCA.crt

# 2. Genera chiave privata server e CSR (Certificate Signing Request)
openssl ecparam -name prime256v1 -genkey -noout -out api.key
chmod 600 api.key
openssl req -new -key api.key \
  -subj "/C=IT/O=SSCP Corp/CN=api.sscp.internal" \
  -out api.csr

# 3. File estensioni X.509 v3 (SAN + Key Usage + Extended Key Usage)
cat <<'EOF' > api_ext.cnf
basicConstraints = CA:FALSE
keyUsage = digitalSignature
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = api.sscp.internal
DNS.2 = portal.sscp.internal
IP.1  = 10.10.20.50
EOF

# 4. Firma il certificato server con la Root CA
openssl x509 -req -in api.csr -CA rootCA.crt -CAkey rootCA.key -CAcreateserial \
  -out api.crt -days 365 -sha256 -extfile api_ext.cnf

# 5. Verifica crittografica della catena di fiducia e ispezione SAN
openssl verify -CAfile rootCA.crt api.crt
openssl x509 -in api.crt -noout -text | grep -A 3 "Subject Alternative Name"
```

> **Verifica SSCP**: `openssl verify` deve restituire `api.crt: OK` e l'output X.509 deve mostrare `DNS:api.sscp.internal, DNS:portal.sscp.internal, IP Address:10.10.20.50`.

---

## Step 2 — Dimostrazione Pratica: AES-256-ECB vs AES-256-CBC/GCM, HMAC e Firma Digitale

### 2.1 Perché ECB è Insicuro (Leak di Pattern)
Cifriamo un payload con blocchi ripetuti identici (32 byte uguali) usando `AES-256-ECB` e confrontiamolo con `AES-256-CBC` (con IV casuale):

```bash
cd /tmp/sscp_lab03/crypto

# Crea file con 3 blocchi identici da 16 byte ciascuno
printf 'AAAAAAAAAAAAAAAA%.0s' 1 2 3 > pattern.txt

KEY="00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff"
IV="0102030405060708090a0b0c0d0e0f10"

# Cifratura ECB (INSICURA!)
openssl enc -aes-256-ecb -K "$KEY" -nopad -in pattern.txt -out pattern_ecb.bin
echo "=== Ciphertext AES-256-ECB (blocchi da 16 byte identici!) ==="
xxd -c 16 pattern_ecb.bin

# Cifratura CBC con IV (blocchi completamente diversi per diffusione)
openssl enc -aes-256-cbc -K "$KEY" -iv "$IV" -nopad -in pattern.txt -out pattern_cbc.bin
echo "=== Ciphertext AES-256-CBC (nessun pattern visibile) ==="
xxd -c 16 pattern_cbc.bin
```

### 2.2 HMAC (Integrità + Autenticità) vs Firma Digitale ECDSA (+ Non-Repudiation)

```bash
echo "Ordine bonifico #8841: 50.000 EUR" > contratto.txt

# HMAC-SHA256 (chiave condivisa: NON garantisce Non-Repudiation)
openssl dgst -sha256 -hmac "SharedSecretKey2026!" contratto.txt > contratto.hmac
cat contratto.hmac

# Firma Digitale con chiave privata ECDSA (garantisce Integrity + Authenticity + Non-Repudiation)
openssl dgst -sha256 -sign ../pki/api.key -out contratto.sig contratto.txt

# Estrazione chiave pubblica e verifica della firma
openssl x509 -in ../pki/api.crt -pubkey -noout > api.pub
openssl dgst -sha256 -verify api.pub -signature contratto.sig contratto.txt

# Simulazione di manomissione (Tampering): modifica 1 carattere e riverifica
sed 's/50.000/90.000/' contratto.txt > contratto_tampered.txt
openssl dgst -sha256 -verify api.pub -signature contratto.sig contratto_tampered.txt || echo "TAMPERING RILEVATO!"
```

---

## Step 3 — File Integrity Monitoring (FIM) e Correlazione Log SIEM Multi-Sorgente

### 3.1 Baseline FIM e Rilevamento Modifiche Non Autorizzate

```bash
cd /tmp/sscp_lab03/fim
mkdir -p etc_sim
echo "PermitRootLogin no" > etc_sim/sshd_config
echo "%web_ops ALL=(root) /usr/bin/systemctl restart nginx" > etc_sim/sudoers

# Crea baseline crittografica immutabile (SHA-256)
sha256sum etc_sim/* > fim_baseline.sha256

# Simula un attaccante che abilita PermitRootLogin
sed -i 's/PermitRootLogin no/PermitRootLogin yes/' etc_sim/sshd_config

# Controllo FIM: deve rilevare immediatamente FAILED su sshd_config
sha256sum -c fim_baseline.sha256 || echo "[ALERT FIM] Modifica non autorizzata rilevata!"
```

### 3.2 Generazione Dataset Log Multi-Sorgente e Script di Correlazione SIEM

Simula log sincronizzati in **UTC** provenienti da SSH (`auth.log`) e dal Reverse Proxy (`nginx_access.log`) per identificare una catena di attacco (*Brute-Force SSH $\rightarrow$ Login Riuscito $\rightarrow$ Tentativo SSRF su AWS IMDS `169.254.169.254`*):

```bash
cd /tmp/sscp_lab03/logs

cat <<'EOF' > auth.log
2026-12-03T02:14:01Z srv-web01 sshd[4101]: Failed password for admin from 198.51.100.77 port 51201 ssh2
2026-12-03T02:14:03Z srv-web01 sshd[4102]: Failed password for admin from 198.51.100.77 port 51202 ssh2
2026-12-03T02:14:05Z srv-web01 sshd[4103]: Failed password for admin from 198.51.100.77 port 51203 ssh2
2026-12-03T02:14:07Z srv-web01 sshd[4104]: Failed password for admin from 198.51.100.77 port 51204 ssh2
2026-12-03T02:14:09Z srv-web01 sshd[4105]: Failed password for admin from 198.51.100.77 port 51205 ssh2
2026-12-03T02:14:15Z srv-web01 sshd[4106]: Accepted password for svc_deploy from 198.51.100.77 port 51209 ssh2
2026-12-03T02:15:00Z srv-web01 sshd[4110]: Accepted publickey for alice from 10.10.99.15 port 49811 ssh2
EOF

cat <<'EOF' > nginx_access.log
2026-12-03T02:14:50Z 198.51.100.77 GET /api/v1/fetch?url=http://169.254.169.254/latest/meta-data/iam/security-credentials/ HTTP/1.1 403
2026-12-03T02:14:55Z 198.51.100.77 GET /api/v1/users?id=1%20OR%201=1-- HTTP/1.1 400
2026-12-03T02:15:10Z 10.10.99.15 GET /healthz HTTP/1.1 200
EOF

# Script Python di correlazione SIEM (Brute-Force >= 5 + Login + Web Attack dallo stesso IP)
python3 - <<'PY'
import re
from collections import Counter

failed = Counter()
accepted = {}
web_attacks = {}

with open("auth.log") as f:
    for line in f:
        m_fail = re.search(r"Failed password.*from (\S+)", line)
        if m_fail:
            failed[m_fail.group(1)] += 1
        m_ok = re.search(r"Accepted (\S+) for (\S+) from (\S+)", line)
        if m_ok:
            accepted[m_ok.group(3)] = (m_ok.group(1), m_ok.group(2))

with open("nginx_access.log") as f:
    for line in f:
        if "169.254.169.254" in line or "OR%201=1" in line:
            ip = line.split()[1]
            web_attacks.setdefault(ip, []).append(line.strip())

print("=== REPORT CORRELAZIONE SIEM ===")
for ip, count in failed.items():
    if count >= 5 and ip in accepted:
        method, user = accepted[ip]
        print(f"[CRITICAL] IP {ip}: {count} SSH Failed -> Accepted ({method}) su utente '{user}'!")
        if ip in web_attacks:
            print(f"[CRITICAL] Stesso IP {ip} ha tentato {len(web_attacks[ip])} attacchi Web (SSRF/SQLi)!")
            for ev in web_attacks[ip]:
                print(f"   -> {ev}")
PY
```

---

## Step 4 — Checklist di Verifica Finale

Verifica di aver ottenuto tutti i risultati attesi prima di fare pulizia:

- [ ] `openssl verify -CAfile /tmp/sscp_lab03/pki/rootCA.crt /tmp/sscp_lab03/pki/api.crt` restituisce **`api.crt: OK`**.
- [ ] In `xxd -c 16 /tmp/sscp_lab03/crypto/pattern_ecb.bin` le prime 3 righe (blocchi da 16 byte) sono **identiche**, mentre in `pattern_cbc.bin` sono **tutte diverse**.
- [ ] La verifica della firma ECDSA su `contratto.txt` restituisce **`Verified OK`**, mentre su `contratto_tampered.txt` restituisce **`Verification Failure`**.
- [ ] `sha256sum -c /tmp/sscp_lab03/fim/fim_baseline.sha256` segnala **`etc_sim/sshd_config: FAILED`**.
- [ ] Lo script di correlazione SIEM identifica l'IP `198.51.100.77` come sorgente di **Brute-Force SSH + Compromissione `svc_deploy` + Tentativo SSRF/SQLi** (e ignora l'admin legittimo `10.10.99.15`).

---

## Pulizia Finale

```bash
rm -rf /tmp/sscp_lab03
```
