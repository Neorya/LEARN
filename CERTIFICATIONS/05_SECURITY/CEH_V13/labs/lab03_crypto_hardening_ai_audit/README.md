# Lab 03 — Crittografia OpenSSL, PKI, Hardening Linux & Audit Cloud/AI

## 1. Obiettivo del Laboratorio
Eseguire operazioni pratiche fondamentali per gli ultimi moduli del **CEH v13** e del **CEH Practical**:
1. Creazione e verifica di certificati X.509, cifratura simmetrica AES-256, hashing SHA-256 e firme digitali RSA con `openssl`.
2. Audit difensivo di file di configurazione SSH e policy IAM Cloud (principio del minimo privilegio).

- **Domini CEH v13 Coperti**: Moduli 06 (System Hardening), 19 (Cloud Computing), 20 (Cryptography) + CEH v13 AI Governance.
- **Durata Stimata**: 30–40 minuti.
- **Ambiente**: Workstation Linux autorizzata, directory isolata `/tmp/ceh_lab03`.

---

## 2. Prerequisiti
```bash
which openssl sha256sum python3 || echo "Installa openssl e python3"
```

---

## 3. Procedura Operativa Step-by-Step

### Step 1 — Crittografia Simmetrica (AES-256-CBC con PBKDF2) e Integrità (SHA-256)
Creiamo un file di test, calcoliamone l'impronta SHA-256, cifriamolo e verifichiamo la decifratura integra:

```bash
mkdir -p /tmp/ceh_lab03
cd /tmp/ceh_lab03

echo "Report Riservato Audit CEH v13 - 2026" > report.txt
sha256sum report.txt > report.sha256

# Cifratura simmetrica AES-256 con derivazione chiave PBKDF2 e salt casuale
openssl enc -aes-256-cbc -pbkdf2 -salt -pass pass:LabPass2026! -in report.txt -out report.enc

# Verifica che il file cifrato non sia leggibile in chiaro
file report.enc

# Decifratura e verifica integrità con SHA-256
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:LabPass2026! -in report.enc -out report_dec.txt
diff -s report.txt report_dec.txt
sha256sum -c report.sha256
```

**Output atteso**:
- `report.enc: openssl enc'd data with salted password`
- `Files report.txt and report_dec.txt are identical`
- `report.txt: OK`

### Step 2 — Crittografia Asimmetrica (RSA 2048), Firma Digitale e Certificato X.509
Generiamo una coppia di chiavi RSA-2048, firmiamo digitalmente `report.txt` e verifichiamo la firma (garanzia di **Integrità, Autenticazione e Non Ripudio**):

```bash
# Generazione chiave privata RSA 2048-bit ed estrazione chiave pubblica
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out private.pem
openssl pkey -in private.pem -pubout -out public.pem

# Firma digitale con SHA-256 + RSA
openssl dgst -sha256 -sign private.pem -out report.sig report.txt

# Verifica della firma con la chiave pubblica
openssl dgst -sha256 -verify public.pem -signature report.sig report.txt

# Generazione certificato X.509 autofirmato di test e ispezione campi
openssl req -x509 -key private.pem -out cert.pem -days 365 -subj "/CN=lab03.ceh.local/O=CEH-Lab"
openssl x509 -in cert.pem -noout -subject -issuer -dates -fingerprint -sha256
```

**Output atteso**:
- `Verified OK` per la firma digitale.
- Stampa chiara di `subject=CN = lab03.ceh.local`, date di validità e `sha256 Fingerprint`.

### Step 3 — Audit Automatico di una Policy IAM Cloud (Ricerca Over-Privileged Wildcards)
Simuliamo una policy IAM JSON con permessi troppo ampi e scriviamo un piccolo script di audit (CSPM-style) che rileva configurazioni ad alto rischio:

```bash
cat << 'EOF' > /tmp/ceh_lab03/iam_policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadOnlyReports",
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::corp-reports-bucket/*"
    },
    {
      "Sid": "DangerousAdminWildcard",
      "Effect": "Allow",
      "Action": "*",
      "Resource": "*"
    }
  ]
}
EOF

python3 - << 'EOF'
import json

with open("/tmp/ceh_lab03/iam_policy.json") as f:
    policy = json.load(f)

for stmt in policy.get("Statement", []):
    actions = stmt.get("Action", [])
    if isinstance(actions, str):
        actions = [actions]
    if stmt.get("Effect") == "Allow" and ("*" in actions or stmt.get("Resource") == "*"):
        print(f"[HIGH RISK] Statement '{stmt.get('Sid')}' viola Least Privilege: Action={actions}, Resource={stmt.get('Resource')}")
    else:
        print(f"[OK] Statement '{stmt.get('Sid')}' conforme al controllo base.")
EOF
```

**Output atteso**:
```text
[OK] Statement 'ReadOnlyReports' conforme al controllo base.
[HIGH RISK] Statement 'DangerousAdminWildcard' viola Least Privilege: Action=['*'], Resource=*
```

### Step 4 — Audit Hardening SSH Locale (Sola Lettura)
Verifichiamo i parametri critici di hardening del demone SSH se presente sul sistema (oppure su una configurazione di esempio in `/tmp/ceh_lab03/sshd_sample.conf`):

```bash
cat << 'EOF' > /tmp/ceh_lab03/sshd_sample.conf
Port 22
PermitRootLogin yes
PasswordAuthentication yes
PubkeyAuthentication yes
MaxAuthTries 6
EOF

grep -E "^(PermitRootLogin|PasswordAuthentication|PubkeyAuthentication)" /tmp/ceh_lab03/sshd_sample.conf
```
> **Remediation attesa per l'esame**: Impostare `PermitRootLogin no`, `PasswordAuthentication no` (usare solo chiavi SSH) e `MaxAuthTries 3`.

---

## 4. Verifica Finale e Pulizia
1. Verifica che la firma digitale RSA abbia restituito `Verified OK` e che la modifica di un singolo byte in `report.txt` faccia fallire la verifica (`Verification Failure`).
2. Ripulisci tutti i file temporanei:

```bash
rm -rf /tmp/ceh_lab03
```
