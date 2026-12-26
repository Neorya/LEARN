# Lab 01 — PKI, Certificati X.509, TLS 1.3 e Hashing con OpenSSL

**Obiettivo del Laboratorio**: Costruire da zero una piccola **Public Key Infrastructure (PKI)** locale usando OpenSSL, emettere un certificato server con **SAN (Subject Alternative Name)**, verificare la catena di fiducia, ispezionare un handshake **TLS 1.3** reale e sperimentare **hashing, HMAC e firme digitali**.

**Domini SY0-701 coperti**: Dominio 1 (1.4 Cryptographic Solutions, PKI) e Dominio 3 (Data in Transit).

---

## Prerequisiti
- Ambiente Linux/macOS (o WSL2) con `openssl` installato (`openssl version`).
- Nessun impatto su sistemi di produzione: lavoreremo in `/tmp/sy0_701_pki_lab`.

---

## Step 1 — Preparazione Workspace e Generazione Root CA

Crea la directory di lavoro e genera la chiave privata della **Root CA** (4096 bit RSA o curva ellittica `prime256v1`) e il relativo certificato autofirmato X.509.

```bash
mkdir -p /tmp/sy0_701_pki_lab/{ca,server,crypto}
cd /tmp/sy0_701_pki_lab

# 1. Genera la chiave privata della Root CA (ECDSA P-256)
openssl ecparam -name prime256v1 -genkey -noout -out ca/root_ca.key
chmod 600 ca/root_ca.key

# 2. Genera il certificato Root CA autofirmato valido 3650 giorni
openssl req -x509 -new -nodes -key ca/root_ca.key -sha256 -days 3650 \
  -subj "/C=IT/ST=Lombardia/O=LabSec Corp/CN=LabSec Root CA" \
  -out ca/root_ca.crt

# 3. Ispeziona il certificato generato
openssl x509 -in ca/root_ca.crt -noout -subject -issuer -dates
```

> **Verifica didattica**: Nota che `subject` e `issuer` coincidono — questa è la caratteristica di un certificato **self-signed** (Root CA).

---

## Step 2 — Creazione CSR e Certificato Server con SAN

I browser moderni richiedono l'estensione **SAN (Subject Alternative Name)** anziché il solo `CN`.

```bash
# 1. Genera chiave privata del web server
openssl genrsa -out server/web.key 2048
chmod 600 server/web.key

# 2. Genera la CSR (Certificate Signing Request)
openssl req -new -key server/web.key \
  -subj "/C=IT/O=LabSec Corp/CN=app.labsec.local" \
  -out server/web.csr

# 3. Crea il file delle estensioni X.509 v3 con SAN
cat <<'EOF' > server/web_ext.cnf
authorityKeyIdentifier=keyid,issuer
basicConstraints=CA:FALSE
keyUsage = digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = app.labsec.local
DNS.2 = www.labsec.local
IP.1 = 127.0.0.1
EOF

# 4. Firma la CSR con la Root CA
openssl x509 -req -in server/web.csr -CA ca/root_ca.crt -CAkey ca/root_ca.key \
  -CAcreateserial -out server/web.crt -days 365 -sha256 -extfile server/web_ext.cnf
```

---

## Step 3 — Verifica della Catena di Fiducia (Chain of Trust)

Verifica matematicamente che `web.crt` sia stato firmato da `root_ca.crt` e controlla le estensioni SAN:

```bash
# Verifica firma CA -> Server
openssl verify -CAfile ca/root_ca.crt server/web.crt
# Output atteso: server/web.crt: OK

# Ispeziona estensioni SAN e algoritmo di firma
openssl x509 -in server/web.crt -noout -text | grep -A 3 "Subject Alternative Name"
```

---

## Step 4 — Test Handshake TLS 1.3 Locale

Avvia un mini-server TLS 1.3 con OpenSSL su `127.0.0.1:8443` in un terminale e connettiti con `s_client` da un secondo terminale:

```bash
# Terminale 1: Avvia server TLS 1.3
openssl s_server -accept 127.0.0.1:8443 \
  -cert server/web.crt -key server/web.key \
  -tls1_3 -www
```

```bash
# Terminale 2: Ispeziona l'handshake TLS 1.3 e verifica la CA
echo | openssl s_client -connect 127.0.0.1:8443 \
  -CAfile ca/root_ca.crt -servername app.labsec.local 2>/dev/null \
  | grep -E "Protocol|Cipher|Verify return code|subject=|issuer="
```

> **Osserva l'output**:
> - `Protocol : TLSv1.3`
> - `Cipher : TLS_AES_256_GCM_SHA384` (AEAD: confidenzialità + integrità!)
> - `Verify return code: 0 (ok)`

Termina il server con `Ctrl+C`.

---

## Step 5 — Hashing, Integrità e Firma Digitale (Non-Ripudio)

```bash
cd /tmp/sy0_701_pki_lab/crypto
echo "Contratto riservato: importo 50.000 EUR" > documento.txt

# 1. Calcola hash SHA-256 (Integrità)
sha256sum documento.txt > documento.sha256
sha256sum -c documento.sha256

# 2. Firma digitale con la chiave privata del server (Integrità + Autenticità + Non-Ripudio)
openssl dgst -sha256 -sign ../server/web.key -out documento.sig documento.txt

# 3. Estrai la chiave pubblica dal certificato e verifica la firma
openssl x509 -in ../server/web.crt -pubkey -noout > web_pub.pem
openssl dgst -sha256 -verify web_pub.pem -signature documento.sig documento.txt
# Output atteso: Verified OK

# 4. Simula una manomissione (tampering) e ripeti la verifica
echo "Contratto riservato: importo 90.000 EUR" > documento.txt
openssl dgst -sha256 -verify web_pub.pem -signature documento.sig documento.txt
# Output atteso: Verification failure
```

---

## Pulizia Finale

```bash
rm -rf /tmp/sy0_701_pki_lab
```

## Riepilogo Competenze Acquisite
- Differenza tra **Root CA**, **CSR**, **certificato leaf** ed estensioni **SAN**.
- Verifica di una **Chain of Trust** e di una cipher suite **TLS 1.3 AEAD**.
- Distinzione pratica tra **Hash** (solo integrità) e **Firma Digitale** (integrità + autenticità + non-ripudio).
