# Lab 02 — CloudFormation Drift Detection, Stack Policy e Audit Operativo

> **Obiettivo**: Padroneggiare i meccanismi operativi di **AWS CloudFormation** (Dominio 3 — 18% di SOA-C02): proteggere risorse critiche con `DeletionPolicy` e `Stack Policy`, simulare una modifica manuale fuori banda e rilevarla con **Drift Detection**.

---

## Prerequisiti
- AWS CLI v2 configurata su account sandbox (oppure LocalStack Pro / ambiente AWS Academy).

---

## Passo 1 — Template CloudFormation con `DeletionPolicy: Retain`

Salva il seguente template come `sysops-stack.yaml`:

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Description: Stack SysOps con Security Group e Bucket S3 protetto da DeletionPolicy

Resources:
  AppAuditBucket:
    Type: AWS::S3::Bucket
    DeletionPolicy: Retain
    UpdateReplacePolicy: Retain
    Properties:
      VersioningConfiguration:
        Status: Enabled
      PublicAccessBlockConfiguration:
        BlockPublicAcls: true
        BlockPublicPolicy: true
        IgnorePublicAcls: true
        RestrictPublicBuckets: true

  AppSecurityGroup:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: SG applicativo gestito da CloudFormation
      SecurityGroupIngress:
        - IpProtocol: tcp
          FromPort: 443
          ToPort: 443
          CidrIp: 10.0.0.0/8

Outputs:
  BucketName:
    Value: !Ref AppAuditBucket
    Export:
      Name: SysOps-AuditBucketName
  SecurityGroupId:
    Value: !Ref AppSecurityGroup
```

---

## Passo 2 — Deploy dello Stack con Termination Protection e Stack Policy

Crea il file `stack-policy.json` che impedisce aggiornamenti distruttivi (`Update:Replace` e `Update:Delete`) sul bucket di audit:

```json
{
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "Update:*",
      "Principal": "*",
      "Resource": "*"
    },
    {
      "Effect": "Deny",
      "Action": ["Update:Replace", "Update:Delete"],
      "Principal": "*",
      "Resource": "LogicalResourceId/AppAuditBucket"
    }
  ]
}
```

Lancia lo stack:

```bash
aws cloudformation create-stack \
  --stack-name sysops-lab02 \
  --template-body file://sysops-stack.yaml \
  --stack-policy-body file://stack-policy.json \
  --enable-termination-protection

aws cloudformation wait stack-create-complete --stack-name sysops-lab02
```

---

## Passo 3 — Simulare Drift Manuale e Lanciare Drift Detection

```bash
# 1. Recupera l'ID del Security Group creato dallo stack
SG_ID=$(aws cloudformation describe-stacks --stack-name sysops-lab02 \
  --query "Stacks[0].Outputs[?OutputKey=='SecurityGroupId'].OutputValue" --output text)

# 2. Simula una modifica manuale non autorizzata (apertura porta 22!)
aws ec2 authorize-security-group-ingress \
  --group-id "$SG_ID" --protocol tcp --port 22 --cidr 0.0.0.0/0

# 3. Avvia CloudFormation Drift Detection
DRIFT_ID=$(aws cloudformation detect-stack-drift \
  --stack-name sysops-lab02 --query StackDriftDetectionId --output text)

sleep 5

# 4. Controlla il risultato del Drift (vedrai DRIFTED + diff su SecurityGroupIngress!)
aws cloudformation describe-stack-resource-drifts \
  --stack-name sysops-lab02 \
  --stack-resource-drift-status-filters MODIFIED DELETED
```

---

## Passo 4 — Pulizia Sicura

```bash
# 1. Rimuovi la regola SSH manuale
aws ec2 revoke-security-group-ingress \
  --group-id "$SG_ID" --protocol tcp --port 22 --cidr 0.0.0.0/0

# 2. Disabilita Termination Protection ed elimina lo stack
# (Nota: AppAuditBucket rimarrà intatto grazie a DeletionPolicy: Retain!)
aws cloudformation update-termination-protection \
  --no-enable-termination-protection --stack-name sysops-lab02

aws cloudformation delete-stack --stack-name sysops-lab02
```

## Domande di Autoverifica (Stile Esame)
1. Drift Detection corregge automaticamente la porta 22 aperta manualmente? *(No: rileva solo il drift; per la correzione automatica usa AWS Config Auto-Remediation o riallinea via CloudFormation/SSM).*
2. Cosa succede al bucket `AppAuditBucket` quando esegui `delete-stack`? *(Viene mantenuto nell'account grazie a `DeletionPolicy: Retain`, evitando l'errore `DELETE_FAILED` se contiene oggetti).*
