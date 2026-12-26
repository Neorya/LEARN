# Lab 03 — Sanitizzazione Crypto-Shredding (NIST SP 800-88), Forensics Chain of Custody e DevSecOps SBOM/Signing Gate

**Obiettivo del Laboratorio**: Mettere in pratica 3 controlli critici multi-dominio richiesti sia in produzione sia nell'esame **ISC2 CISSP**, generando dataset e artefatti reali in `/tmp/cissp_lab03`:
1. **Dominio 2 (Asset Security)**: Simulare **Cryptographic Erasure (Crypto-Shredding)** con architettura **Envelope Encryption (DEK + KEK)** secondo NIST SP 800-88 (*Purge*) e produrre un *Certificate of Sanitization*.
2. **Dominio 7 (Security Operations)**: Simulare acquisizione forense immutabile con **hash SHA-256**, registro formale di **Chain of Custody** e verifica del rilevamento manomissioni (*Tamper Detection*).
3. **Dominio 6 & 8 (Assessment & Software Development Security)**: Creare una pipeline **DevSecOps Security Gate** con generazione **SBOM CycloneDX**, verifica **SCA** automatica e firma crittografica **ECDSA P-256** degli artefatti di release.

**Prerequisiti**: Ambiente Linux con `openssl`, `python3`, `sha256sum`, `dd`, `shred` (tutti preinstallati sulle distribuzioni standard).

---

## Parte 1 — Dominio 2: Envelope Encryption & Crypto-Shredding (NIST SP 800-88 Purge)

Negli ambienti **SSD NVMe** e **Cloud multi-tenant**, il degaussing non funziona. Lo standard NIST SP 800-88 raccomanda la **Cryptographic Erasure**: si cifrano i dati con una *Data Encryption Key (DEK)*, si protegge la DEK con una *Key Encryption Key (KEK)* e, alla fine del ciclo di vita, si distrugge irreversibilmente la chiave rendendo il ciphertext irrecuperabile.

```bash
mkdir -p /tmp/cissp_lab03/{vault,keys,forensics,app,release}
cd /tmp/cissp_lab03

# 1. Generazione dataset classificato "Confidential" (dati sintetici PII — mai dati reali!)
cat <<'EOF' > vault/clienti_confidential.csv
customer_id,full_name,iban_masked,classification
CUST-001,Giulia Bianchi,IT60-XXXX-XXXX-4912,Confidential
CUST-002,Marco Rossi,IT42-XXXX-XXXX-8831,Confidential
CUST-003,Elena Conti,IT19-XXXX-XXXX-2204,Confidential
EOF

# 2. Generazione DEK casuale (256 bit) e cifratura AES-256-CBC + PBKDF2
openssl rand -hex 32 > keys/dek.key
chmod 600 keys/dek.key

openssl enc -aes-256-cbc -pbkdf2 -iter 100000 -salt \
  -in vault/clienti_confidential.csv \
  -out vault/clienti_confidential.csv.enc \
  -pass file:keys/dek.key

# 3. Rimozione sicura del file originale in chiaro e verifica decifratura pre-shredding
shred -u -z -n 3 vault/clienti_confidential.csv
openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 \
  -in vault/clienti_confidential.csv.enc \
  -pass file:keys/dek.key

# 4. CRYPTO-SHREDDING (NIST SP 800-88 Purge): distruzione irreversibile della DEK
DEK_HASH=$(sha256sum keys/dek.key | awk '{print $1}')
shred -u -z -n 3 keys/dek.key

# 5. Verifica che il file cifrato non sia più decifrabile con una chiave diversa
openssl rand -hex 32 > keys/wrong.key
openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 \
  -in vault/clienti_confidential.csv.enc \
  -pass file:keys/wrong.key 2>&1 || echo "[OK] Decifratura fallita come atteso: dati irrecuperabili!"

# 6. Generazione Certificate of Sanitization (Evidenza di Audit SOC 2 / ISO 27001)
cat <<EOF > vault/certificate_of_sanitization.json
{
  "asset_id": "NVME-CLOUD-VOL-042",
  "data_classification": "Confidential",
  "nist_800_88_method": "Purge - Cryptographic Erasure (Crypto-Shredding)",
  "destroyed_key_sha256": "${DEK_HASH}",
  "timestamp_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "verified_by": "Principal Security Architect"
}
EOF
cat vault/certificate_of_sanitization.json
```

---

## Parte 2 — Dominio 7: Acquisizione Forense, Hash SHA-256 e Chain of Custody

Per garantire l'ammissibilità legale delle prove digitali (Dominio 7), occorre acquisire una copia bit-a-bit senza alterare l'originale, calcolare immediatamente l'hash **SHA-256** e registrare la **Chain of Custody**.

```bash
cd /tmp/cissp_lab03/forensics

# 1. Simulazione evidenza originale (log di accesso anomalo da server compromesso)
cat <<'EOF' > original_auth.log
2026-12-03T02:14:01Z dc01 sshd[4412]: Failed password for admin from 198.51.100.77 port 51822 ssh2
2026-12-03T02:14:18Z dc01 sshd[4412]: Accepted publickey for svc_backup from 198.51.100.77 port 51901 ssh2
2026-12-03T02:15:02Z dc01 sudo[4501]: svc_backup : COMMAND=/usr/bin/tar -czf /tmp/exfil.tar.gz /srv/finance
EOF

# Simulazione Write-Blocker (sola lettura sull'originale)
chmod 444 original_auth.log

# 2. Acquisizione bit-a-bit con dd (su file regolare senza padding 'sync'; su block device usare conv=noerror,sync)
dd if=original_auth.log of=evidence_copy.raw bs=4096 status=none
sha256sum original_auth.log evidence_copy.raw | tee evidence.sha256

# 3. Generazione Registro Chain of Custody
ORIG_HASH=$(sha256sum original_auth.log | awk '{print $1}')
cat <<EOF > chain_of_custody.txt
=== CHAIN OF CUSTODY RECORD ===
Case ID:        INC-2026-089 (Suspected Unauthorized Exfiltration)
Evidence Item:  evidence_copy.raw (acquired from dc01:/var/log/auth.log)
SHA-256 Hash:   ${ORIG_HASH}
Acquired By:    IR Analyst #1 — $(date -u +%Y-%m-%dT%H:%M:%SZ)
Storage:        WORM Vault / Legal Hold Active
Transfer Log:   [1] IR Analyst #1 -> Digital Forensics Lab (Verified SHA-256 Match)
EOF
cat chain_of_custody.txt

# 4. Test Tamper Detection: alterazione di 1 solo byte su una copia di lavoro
cp evidence_copy.raw tampered_copy.raw
printf " " >> tampered_copy.raw
echo "${ORIG_HASH}  tampered_copy.raw" | sha256sum -c - || echo "[ALERT] Manomissione rilevata (Hash Mismatch)!"
```

---

## Parte 3 — Dominio 6 & 8: DevSecOps Security Gate (SBOM CycloneDX + SCA + Code Signing)

Questa sezione simula un **Quality Gate CI/CD** (*Shift Left*) che:
1. Genera un **SBOM (CycloneDX JSON)** a partire dalle dipendenze applicative.
2. Esegue un controllo **SCA** contro una lista locale di CVE critiche bloccando la build se rileva dipendenze vulnerabili.
3. Firma crittograficamente il pacchetto di release con **ECDSA P-256** e ne verifica la firma prima del deploy in produzione.

```bash
cd /tmp/cissp_lab03/app

# 1. Creazione manifest dipendenze applicative (con una libreria vulnerabile di test)
cat <<'EOF' > requirements.txt
flask==3.0.3
cryptography==42.0.5
legacy-xml-parser==1.2.0
EOF

# 2. Generazione chiave ECDSA P-256 per Code Signing (Build Pipeline)
openssl ecparam -name prime256v1 -genkey -noout -out /tmp/cissp_lab03/keys/release_sign.key
openssl ec -in /tmp/cissp_lab03/keys/release_sign.key -pubout -out /tmp/cissp_lab03/keys/release_sign.pub 2>/dev/null

# 3. Script Python: Generatore SBOM CycloneDX + SCA Policy Gate
cat <<'EOF' > /tmp/cissp_lab03/app/devsecops_gate.py
import json, sys, hashlib
from datetime import datetime, timezone

# Database simulato di vulnerabilità critiche (CVE / KEV)
BLOCKED_CVES = {
    "legacy-xml-parser==1.2.0": {"cve": "CVE-2026-99102", "cvss": 9.8, "issue": "XXE Remote Code Execution"},
    "old-jwt==0.9.1": {"cve": "CVE-2025-44110", "cvss": 9.1, "issue": "Signature Bypass (alg=none)"},
}

components = []
violations = []

with open("requirements.txt") as f:
    for line in f:
        dep = line.strip()
        if not dep or dep.startswith("#"):
            continue
        name, version = dep.split("==")
        components.append({
            "type": "library",
            "name": name,
            "version": version,
            "purl": f"pkg:pypi/{name}@{version}"
        })
        if dep in BLOCKED_CVES:
            violations.append((dep, BLOCKED_CVES[dep]))

sbom = {
    "bomFormat": "CycloneDX",
    "specVersion": "1.5",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "components": components
}

with open("/tmp/cissp_lab03/release/sbom.cdx.json", "w") as out:
    json.dump(sbom, out, indent=2)

print(f"[SBOM] Generato /tmp/cissp_lab03/release/sbom.cdx.json ({len(components)} componenti)")

if violations:
    print("[SCA GATE: FAILED] Rilevate dipendenze critiche bloccanti:")
    for dep, info in violations:
        print(f"  - {dep} -> {info['cve']} (CVSS {info['cvss']}): {info['issue']}")
    sys.exit(1)

print("[SCA GATE: PASSED] Nessuna vulnerabilità critica rilevata. Pronto per Code Signing.")
EOF

# 4. Prima esecuzione: il Gate DEVE bloccare la build (exit code 1)
python3 devsecops_gate.py || echo "[OK] Pipeline CI/CD bloccata correttamente per CVE critica!"

# 5. Remediation: aggiornamento/rimozione della dipendenza vulnerabile e riesecuzione Gate
cat <<'EOF' > requirements.txt
flask==3.0.3
cryptography==42.0.5
defusedxml==0.7.1
EOF

python3 devsecops_gate.py

# 6. Packaging, Code Signing ECDSA P-256 e Verifica Firma pre-deploy
tar -czf /tmp/cissp_lab03/release/payfast-v2.5.0.tar.gz requirements.txt
openssl dgst -sha256 -sign /tmp/cissp_lab03/keys/release_sign.key \
  -out /tmp/cissp_lab03/release/payfast-v2.5.0.tar.gz.sig \
  /tmp/cissp_lab03/release/payfast-v2.5.0.tar.gz

openssl dgst -sha256 -verify /tmp/cissp_lab03/keys/release_sign.pub \
  -signature /tmp/cissp_lab03/release/payfast-v2.5.0.tar.gz.sig \
  /tmp/cissp_lab03/release/payfast-v2.5.0.tar.gz
# Output atteso: Verified OK
```

---

## Parte 4 — Checklist di Verifica Finale

| # | Controllo Verificato | Comando / File di Prova | Risultato Atteso |
| :-: | :--- | :--- | :--- |
| **1** | **Crypto-Shredding (NIST SP 800-88 Purge)** | `ls /tmp/cissp_lab03/keys/dek.key` + `cat /tmp/cissp_lab03/vault/certificate_of_sanitization.json` | `dek.key` assente; certificato JSON con hash della chiave distrutta |
| **2** | **Integrità Forense & Chain of Custody** | `cat /tmp/cissp_lab03/forensics/chain_of_custody.txt` | Hash SHA-256 identico tra originale e copia; `tampered_copy.raw` fallisce verifica |
| **3** | **SBOM CycloneDX + SCA Gate** | `cat /tmp/cissp_lab03/release/sbom.cdx.json` | Prima build bloccata per `CVE-2026-99102`; seconda build `PASSED` con `defusedxml` |
| **4** | **Code Signing ECDSA P-256** | `openssl dgst -sha256 -verify ...` | `Verified OK` sul pacchetto `payfast-v2.5.0.tar.gz` |

---

## Pulizia Finale

```bash
rm -rf /tmp/cissp_lab03
```
