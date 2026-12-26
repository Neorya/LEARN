# Lab 03 — Hardening IAM/KMS/S3 (WORM, Lifecycle, Pre-Signed URL) & Audit FinOps/Security su `/tmp/saa-lab03`

> **Obiettivo**: Laboratorio avanzato end-to-end (riproducibile al 100% in locale in `/tmp/saa-lab03` a **costo zero**) che combina i 4 domini di **AWS SAA-C03**:
> 1. **Sicurezza (30%)**: Creazione di una **KMS Customer Managed Key (CMK)**, bucket **S3** con **Block Public Access**, **Enforce TLS + Enforce SSE-KMS**, **S3 Object Lock (WORM)** e ruolo **IAM** con `sts:AssumeRole` + `ExternalId`.
> 2. **Storage & Resilienza (26%/24%)**: **S3 Lifecycle Policy** (transizioni + `AbortIncompleteMultipartUpload`) e generazione di **Pre-Signed URL** temporanei.
> 3. **Cost Optimization & Audit (20%)**: Generazione di dataset realistici (VPC Flow Logs, inventario EBS/SG, log JSON per Athena) in `/tmp/saa-lab03/datasets/` e script di audit FinOps/Security che identifica anti-pattern tipici d'esame.

---

## Architettura del Laboratorio

```text
  [/tmp/saa-lab03]
       |
       +---> Modulo A (LocalStack: KMS + IAM + S3)
       |       |-- KMS CMK (alias/saa-lab03-cmk) con rotazione abilitata
       |       |-- IAM Role (CrossAccountAuditRole) con ExternalId obbligatorio
       |       |-- S3 Bucket (corp-worm-vault) con Object Lock + Versioning + Lifecycle
       |       +-- Bucket Policy: Deny HTTP (SecureTransport=false) + Deny non-KMS
       |
       +---> Modulo B (Audit FinOps & Security su Dataset Generati)
               |-- /tmp/saa-lab03/datasets/vpc_flow_logs.json  (Traffico NAT GW -> S3)
               |-- /tmp/saa-lab03/datasets/inventory.json      (EBS gp2, SG 0.0.0.0/0:22)
               +-- /tmp/saa-lab03/datasets/athena_logs.jsonl   (Stima risparmio Parquet)
```

## Prerequisiti
- Linux/macOS con `bash`, `python3`, `jq` (opzionale), `aws` (AWS CLI v2)
- Docker attivo (per LocalStack nel Modulo A; il Modulo B funziona anche senza Docker!)

---

## Passo 1 — Inizializzazione Workspace in `/tmp/saa-lab03` e Avvio LocalStack

```bash
# Crea la directory di lavoro pulita in /tmp
rm -rf /tmp/saa-lab03
mkdir -p /tmp/saa-lab03/{policies,datasets,scripts}
cd /tmp/saa-lab03

# Avvia LocalStack con i servizi richiesti
docker rm -f localstack-saa-lab03 2>/dev/null || true
docker run -d --name localstack-saa-lab03 \
  -p 4566:4566 \
  -e SERVICES=s3,kms,iam,sts \
  localstack/localstack:latest

# Attendi che LocalStack sia pronto
sleep 5

# Esporta credenziali fittizie e helper CLI
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=eu-west-1
awslocal() { aws --endpoint-url=http://localhost:4566 "$@"; }
```

---

## Passo 2 — KMS Customer Managed Key (CMK) & S3 Vault con Object Lock (WORM)

```bash
# 1. Crea una KMS Customer Managed Key (CMK) simmetrica e assegna un alias
KEY_ID=$(awslocal kms create-key \
  --description "SAA-C03 Lab03 CMK per S3 Vault" \
  --key-usage ENCRYPT_DECRYPT \
  --key-spec SYMMETRIC_DEFAULT \
  --query 'KeyMetadata.KeyId' --output text)

awslocal kms create-alias \
  --alias-name alias/saa-lab03-cmk \
  --target-key-id "$KEY_ID"

awslocal kms enable-key-rotation --key-id "$KEY_ID"
echo "KMS CMK creata: $KEY_ID"

# 2. Crea il bucket S3 con Object Lock abilitato (abilita automaticamente Versioning!)
awslocal s3api create-bucket \
  --bucket corp-worm-vault \
  --create-bucket-configuration LocationConstraint=eu-west-1 \
  --object-lock-enabled-for-bucket

# 3. Abilita S3 Block Public Access (tutte e 4 le protezioni)
awslocal s3api put-public-access-block \
  --bucket corp-worm-vault \
  --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

# 4. Imposta SSE-KMS con S3 Bucket Keys abilitate (-99% chiamate KMS!)
cat <<EOF > /tmp/saa-lab03/policies/s3_encryption.json
{
  "Rules": [
    {
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "aws:kms",
        "KMSMasterKeyID": "$KEY_ID"
      },
      "BucketKeyEnabled": true
    }
  ]
}
EOF

awslocal s3api put-bucket-encryption \
  --bucket corp-worm-vault \
  --server-side-encryption-configuration file:///tmp/saa-lab03/policies/s3_encryption.json
```

---

## Passo 3 — Bucket Policy (Enforce TLS + SSE-KMS), Lifecycle & Pre-Signed URL

```bash
# 1. Bucket Policy che nega traffico HTTP non cifrato e upload senza SSE-KMS
cat <<'EOF' > /tmp/saa-lab03/policies/bucket_policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::corp-worm-vault",
        "arn:aws:s3:::corp-worm-vault/*"
      ],
      "Condition": {
        "Bool": { "aws:SecureTransport": "false" }
      }
    },
    {
      "Sid": "DenyNonKmsUploads",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::corp-worm-vault/*",
      "Condition": {
        "StringNotEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms"
        }
      }
    }
  ]
}
EOF

awslocal s3api put-bucket-policy \
  --bucket corp-worm-vault \
  --policy file:///tmp/saa-lab03/policies/bucket_policy.json

# 2. Applica S3 Lifecycle Configuration (transizione archivio + pulizia multipart orfani)
cat <<'EOF' > /tmp/saa-lab03/policies/lifecycle.json
{
  "Rules": [
    {
      "ID": "ArchiveAndCleanupMultipart",
      "Status": "Enabled",
      "Filter": { "Prefix": "contracts/" },
      "Transitions": [
        { "Days": 30, "StorageClass": "STANDARD_IA" },
        { "Days": 90, "StorageClass": "GLACIER_IR" },
        { "Days": 365, "StorageClass": "DEEP_ARCHIVE" }
      ],
      "AbortIncompleteMultipartUpload": { "DaysAfterInitiation": 7 }
    }
  ]
}
EOF

awslocal s3api put-bucket-lifecycle-configuration \
  --bucket corp-worm-vault \
  --lifecycle-configuration file:///tmp/saa-lab03/policies/lifecycle.json

# 3. Carica un contratto con SSE-KMS + Object Lock Governance Retention
echo "CONTRATTO RISERVATO #2026-001 - IMMUTABILE" > /tmp/saa-lab03/datasets/contratto_001.txt
RETAIN_UNTIL=$(date -u -d "+30 days" +"%Y-%m-%dT%H:%M:%SZ" 2>/dev/null || date -u -v+30d +"%Y-%m-%dT%H:%M:%SZ")

awslocal s3api put-object \
  --bucket corp-worm-vault \
  --key contracts/contratto_001.txt \
  --body /tmp/saa-lab03/datasets/contratto_001.txt \
  --server-side-encryption aws:kms \
  --ssekms-key-id "$KEY_ID" \
  --object-lock-mode GOVERNANCE \
  --object-lock-retain-until-date "$RETAIN_UNTIL"

# 4. Genera un Pre-Signed URL valido 300 secondi
PRESIGNED_URL=$(awslocal s3 presign s3://corp-worm-vault/contracts/contratto_001.txt --expires-in 300)
echo "Pre-Signed URL: $PRESIGNED_URL"
```

---

## Passo 4 — IAM Role Cross-Account con `ExternalId` (Anti Confused Deputy)

```bash
cat <<'EOF' > /tmp/saa-lab03/policies/trust_policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::000000000000:root" },
      "Action": "sts:AssumeRole",
      "Condition": {
        "StringEquals": { "sts:ExternalId": "saa-partner-ext-7788" }
      }
    }
  ]
}
EOF

awslocal iam create-role \
  --role-name CrossAccountAuditRole \
  --assume-role-policy-document file:///tmp/saa-lab03/policies/trust_policy.json

# Testa AssumeRole con ExternalId corretto
awslocal sts assume-role \
  --role-arn arn:aws:iam::000000000000:role/CrossAccountAuditRole \
  --role-session-name lab03-audit \
  --external-id saa-partner-ext-7788 \
  --query 'Credentials.{AccessKeyId:AccessKeyId,Expiration:Expiration}'
```

---

## Passo 5 — Generazione Dataset FinOps & Security Audit in `/tmp/saa-lab03/datasets/`

Crea ed esegui uno script Python che genera dataset realistici di produzione e li analizza applicando le regole SAA-C03 (Dominio 1 + Dominio 4):

```bash
cat <<'EOF' > /tmp/saa-lab03/scripts/generate_and_audit.py
import gzip
import json
import os
from pathlib import Path

BASE = Path("/tmp/saa-lab03/datasets")
BASE.mkdir(parents=True, exist_ok=True)

# 1. Genera inventario risorse AWS simulato con anti-pattern d'esame
inventory = {
    "security_groups": [
        {"GroupId": "sg-01", "Name": "alb-sg", "Port": 443, "Cidr": "0.0.0.0/0"},
        {"GroupId": "sg-02", "Name": "legacy-bastion", "Port": 22, "Cidr": "0.0.0.0/0"},
        {"GroupId": "sg-03", "Name": "db-sg", "Port": 5432, "SourceSG": "sg-app"}
    ],
    "ebs_volumes": [
        {"VolumeId": "vol-101", "Type": "gp2", "SizeGB": 500, "State": "in-use"},
        {"VolumeId": "vol-102", "Type": "gp2", "SizeGB": 1000, "State": "available"},
        {"VolumeId": "vol-103", "Type": "gp3", "SizeGB": 200, "State": "in-use"}
    ],
    "nat_gateway_monthly_gb": {
        "to_s3_public_ip": 48000,
        "to_dynamodb_public_ip": 6000,
        "to_external_internet": 2500
    }
}
(BASE / "inventory.json").write_text(json.dumps(inventory, indent=2))

# 2. Genera 5.000 righe di log JSON per simulare costo Athena (JSON vs compresso/colonnare)
raw_path = BASE / "athena_logs.jsonl"
gz_path = BASE / "athena_logs.jsonl.gz"
with raw_path.open("w") as f:
    for i in range(5000):
        rec = {
            "timestamp": f"2026-12-03T18:{i%60:02d}:00Z",
            "account_id": "111111111111",
            "src_ip": f"10.0.{i%20}.{i%254}",
            "dst_service": "s3.eu-west-1.amazonaws.com",
            "bytes": 1048576,
            "action": "ACCEPT",
            "user_agent": "aws-sdk-python/1.34.0 Python/3.11 Linux/x86_64"
        }
        f.write(json.dumps(rec) + "\n")

with raw_path.open("rb") as f_in, gzip.open(gz_path, "wb") as f_out:
    f_out.write(f_in.read())

# 3. Esegui Audit automatico Security + FinOps
findings = []
for sg in inventory["security_groups"]:
    if sg.get("Port") == 22 and sg.get("Cidr") == "0.0.0.0/0":
        findings.append(f"[HIGH-SEC] {sg['GroupId']} ({sg['Name']}): SSH 22 aperta a 0.0.0.0/0 -> Usa SSM Session Manager!")

for vol in inventory["ebs_volumes"]:
    if vol["State"] == "available":
        findings.append(f"[FINOPS] {vol['VolumeId']} ({vol['SizeGB']} GB): volume EBS orfano -> Snapshot su S3 ed elimina!")
    if vol["Type"] == "gp2":
        findings.append(f"[FINOPS] {vol['VolumeId']}: volume gp2 -> Migra live a gp3 (-20% costo, IOPS indipendenti)!")

s3_nat_gb = inventory["nat_gateway_monthly_gb"]["to_s3_public_ip"] + inventory["nat_gateway_monthly_gb"]["to_dynamodb_public_ip"]
nat_savings_usd = s3_nat_gb * 0.045
findings.append(
    f"[FINOPS-NET] {s3_nat_gb} GB/mese verso S3/DynamoDB via NAT GW -> "
    f"Aggiungi Gateway Endpoints gratuiti per risparmiare ~${nat_savings_usd:,.2f}/mese!"
)

raw_kb = raw_path.stat().st_size / 1024
gz_kb = gz_path.stat().st_size / 1024
reduction = (1 - gz_kb / raw_kb) * 100
findings.append(
    f"[FINOPS-ATHENA] Log JSON ({raw_kb:.1f} KB) vs Compresso ({gz_kb:.1f} KB): -{reduction:.1f}% volume "
    "(con Apache Parquet + partizionamento risparmi 70-95% sui $5/TB di Athena!)"
)

report_path = Path("/tmp/saa-lab03/audit_report.txt")
report_path.write_text("\n".join(findings) + "\n")
print("=== REPORT AUDIT SAA-C03 ===")
print(report_path.read_text())
EOF

python3 /tmp/saa-lab03/scripts/generate_and_audit.py
```

---

## Passo 6 — Checklist di Verifica Automatica e Cleanup

Esegui questo script di verifica per controllare che tutti gli artefatti e le configurazioni di sicurezza del Lab 03 siano conformi:

```bash
cat <<'EOF' > /tmp/saa-lab03/scripts/verify_lab03.sh
#!/usr/bin/env bash
set -euo pipefail
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=eu-west-1
awslocal() { aws --endpoint-url=http://localhost:4566 "$@"; }

PASS=0; FAIL=0
check() {
  if eval "$2" >/dev/null 2>&1; then
    echo "[PASS] $1"; PASS=$((PASS+1))
  else
    echo "[FAIL] $1"; FAIL=$((FAIL+1))
  fi
}

check "KMS alias/saa-lab03-cmk presente" "awslocal kms list-aliases | grep -q saa-lab03-cmk"
check "S3 Block Public Access abilitato su corp-worm-vault" "awslocal s3api get-public-access-block --bucket corp-worm-vault | grep -q '\"BlockPublicPolicy\": true'"
check "S3 Bucket Policy Enforce TLS configurata" "awslocal s3api get-bucket-policy --bucket corp-worm-vault | grep -q SecureTransport"
check "S3 Lifecycle Policy configurata" "awslocal s3api get-bucket-lifecycle-configuration --bucket corp-worm-vault | grep -q DEEP_ARCHIVE"
check "Oggetto protetto da Object Lock presente" "awslocal s3api head-object --bucket corp-worm-vault --key contracts/contratto_001.txt | grep -q GOVERNANCE"
check "IAM Role CrossAccountAuditRole esistente" "awslocal iam get-role --role-name CrossAccountAuditRole | grep -q saa-partner-ext-7788"
check "Audit report FinOps/Security generato in /tmp/saa-lab03" "grep -q 'Gateway Endpoints' /tmp/saa-lab03/audit_report.txt"

echo "----------------------------------------"
echo "Risultato Lab 03: $PASS PASS / $FAIL FAIL"
[ "$FAIL" -eq 0 ]
EOF

chmod +x /tmp/saa-lab03/scripts/verify_lab03.sh
/tmp/saa-lab03/scripts/verify_lab03.sh
```

### Cleanup Finale
```bash
docker rm -f localstack-saa-lab03 2>/dev/null || true
rm -rf /tmp/saa-lab03
```
