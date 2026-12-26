# Capitolo 04 — Sicurezza, Audit e Compliance Operativa

> **Dominio coperto**: Dominio 4 – *Security and Compliance* (**16%** dell'esame).

---

## 1. Governance e Compliance Continua: AWS Config e CloudTrail

### AWS Config
AWS Config registra la cronologia completa delle configurazioni delle risorse AWS (*Configuration Items*) e ne valuta la conformità rispetto a **AWS Config Rules** (gestite o custom via Lambda).
- **Triggers**: Valutazione *Configuration Change* (immediata alla modifica) o *Periodic* (es. ogni 24 ore).
- **Auto-Remediation**: Quando una risorsa diventa `NON_COMPLIANT`, Config esegue automaticamente un **SSM Automation Runbook** (es. chiudere porta SSH 22, abilitare versioning S3, cifrare bucket S3).
- **Conformance Packs**: Raccolte pronte di Config Rules + Remediation (es. *Operational Best Practices for PCI-DSS / HIPAA / CIS*) distribuibili su tutta l'Organization.
- **Aggregator**: Aggrega dati di compliance da più account e più Region in un account centralizzato di Security.

### AWS CloudTrail
Registra **tutte le chiamate API** (Management Events gratuiti per 90 giorni in Event History; crea un **Trail** su S3 per retention a lungo termine e integrazione CloudWatch Logs / Athena).
- **Data Events** (a pagamento, disattivati di default): Operazioni ad alto volume a livello oggetto su **S3** (`GetObject`, `PutObject`, `DeleteObject`), invocazioni **Lambda** e **DynamoDB** item-level.
- **CloudTrail Insights**: Rileva automaticamente attività API anomale (es. picco improvviso di `TerminateInstances` o errori `AccessDenied`).
- **Log File Integrity Validation**: Genera file digest SHA-256 firmati digitalmente per dimostrare che i log CloudTrail su S3 non sono stati manomessi dopo la consegna.
- **Organization Trail**: Un singolo Trail nel Management Account registra automaticamente gli eventi di **tutti gli account membri** (impossibile da disabilitare dagli account membri).

---

## 2. IAM Operativo: Troubleshooting e Least Privilege

### Strumenti di Audit IAM
- **IAM Access Analyzer**: Analizza le resource-based policy (S3, KMS, SQS, IAM Roles, Lambda, Secrets Manager) per individuare risorse condivise con **entità esterne** all'account o all'Organization. Offre anche **Policy Generation** basata sull'attività CloudTrail reale degli ultimi 90 giorni!
- **IAM Policy Simulator**: Testa offline se un utente/ruolo può eseguire una specifica azione API prima di applicare modifiche in produzione.
- **IAM Access Advisor / Last Accessed**: Mostra quali servizi AWS non sono mai stati utilizzati da un ruolo negli ultimi mesi per rimuovere permessi superflui.
- **IAM Credential Report**: Report CSV scaricabile con stato password, età Access Key, stato MFA di tutti gli utenti IAM dell'account.

### Troubleshooting Rapido degli Errori `AccessDenied`
Quando un utente o un'app riceve `AccessDenied`, verifica questa checklist in ordine:
1. **Explicit Deny** in qualsiasi policy (Identity, Resource, SCP)?
2. **SCP** di AWS Organizations blocca il servizio o la Region (`aws:RequestedRegion`)?
3. **Permissions Boundary** sull'utente/ruolo taglia via il permesso?
4. **VPC Endpoint Policy** blocca l'accesso a quel bucket S3 o servizio?
5. **KMS Key Policy**: L'oggetto è cifrato con SSE-KMS e manca `kms:Decrypt` o `kms:GenerateDataKey`?
6. **S3 Bucket Policy**: Manca `s3:PutObject` con cifratura obbligatoria (`aws:SecureTransport: true` o `s3:x-amz-server-side-encryption`)?

---

## 3. Data Protection: KMS, S3 Security e Secrets Manager

### AWS KMS Operativo
- **Key Policy** (obbligatoria): A differenza di altri servizi, in KMS una IAM Policy da sola **non funziona** se la KMS Key Policy non delega esplicitamente l'accesso all'account (`"Principal": {"AWS": "arn:aws:iam::ACCOUNT_ID:root"}`).
- **Cancellazione sicura di una CMK**: Non esiste cancellazione immediata! KMS impone un **Waiting Period** da **7 a 30 giorni** (default 30) durante il quale la chiave è `PendingDeletion` e può essere ripristinata (`CancelKeyDeletion`).
- **EBS Encryption by Default**: Impostazione a livello di Region che garantisce che tutti i nuovi volumi EBS e snapshot vengano cifrati automaticamente con KMS.

### Protezione Avanzata di Amazon S3
- **S3 Block Public Access**: Va abilitato **a livello di Account** (oltre che di singolo Bucket) per impedire che qualsiasi ACL o Bucket Policy renda pubblico un bucket.
- **Forzare HTTPS (crittografia in transito)**: Bucket Policy con `Effect: Deny` quando condizione `Bool: { "aws:SecureTransport": "false" }`.
- **S3 Access Points**: Semplificano la gestione dei permessi su bucket condivisi da decine di applicazioni (es. un Access Point per il team Finance ristretto a una specifica VPC, uno per il team Analytics).
- **S3 Default Encryption**: Attiva di default su tutti i bucket (SSE-S3 o SSE-KMS). Usa **S3 Bucket Keys** per ridurre i costi API KMS fino al **99%**.

---

## 4. Sicurezza Continua e Risposta agli Incidenti

| Servizio | Cosa Monitora | Integrazione Operativa |
| :--- | :--- | :--- |
| **Amazon GuardDuty** | CloudTrail, VPC Flow Logs, DNS Logs, S3 Data Events, EKS, RDS Login, EBS Malware | Invia finding a **Security Hub** ed **EventBridge** per quarantena automatica |
| **Amazon Inspector** | Vulnerabilità CVE (OS + pacchetti software) su **EC2** (via SSM Agent), **ECR** e **Lambda** + Network Reachability | Scansione continua automatica appena viene lanciata un'istanza o pushata un'immagine |
| **AWS Security Hub** | Aggregatore centrale + standard automatici (CIS AWS Foundations, PCI-DSS, AWS FSBP) | Unica vista multi-account con punteggio di sicurezza e azioni custom via EventBridge |
| **AWS WAF** | Traffico HTTP/S su CloudFront, ALB, API Gateway, AppSync | Regole gestite (OWASP Top 10, Bot Control, Rate-based rules contro flood) |
| **AWS Certificate Manager (ACM)** | Rinnovo automatico certificati SSL/TLS (richiede validazione DNS con CNAME su Route 53) | Monitorare `DaysToExpiry` in CloudWatch per certificati importati manualmente |

---

## 5. Trappole d'Esame Frequenti (Dominio 4)

1. **Ridurre i costi KMS su bucket S3 ad altissimo traffico**: Abilitare **S3 Bucket Keys** (riduce le chiamate `kms:GenerateDataKey` fino al 99%).
2. **Auditing delle letture di singoli file sensibili in S3**: Abilitare **CloudTrail Data Events** sul bucket (i Management Events *non* loggano `GetObject`/`PutObject`!).
3. **Certificato ACM importato in scadenza**: ACM rinnova automaticamente solo i certificati *emessi* da ACM (con validazione DNS mantenuta), **non** i certificati esterni importati — per questi ultimi configura un allarme CloudWatch su `DaysToExpiry` o una regola EventBridge su `ACM Certificate Approaching Expiration`.
4. **Bloccare l'accesso a S3 solo via HTTPS**: Bucket Policy con `Deny` e condizione `"aws:SecureTransport": "false"`.

---

## 6. Policy JSON Complete (Pronte per l'Esame e Produzione)

### A) S3 Bucket Policy: Enforce HTTPS + Enforce SSE-KMS + Block Unencrypted Uploads
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::prod-sensitive-bucket",
        "arn:aws:s3:::prod-sensitive-bucket/*"
      ],
      "Condition": {
        "Bool": {
          "aws:SecureTransport": "false"
        }
      }
    },
    {
      "Sid": "DenyNonKMSEncryptedUploads",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::prod-sensitive-bucket/*",
      "Condition": {
        "StringNotEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms"
        }
      }
    }
  ]
}
```

### B) Flusso di Valutazione IAM & Cross-Account KMS (ASCII)
Uno degli scenari di troubleshooting più frequenti in SOA-C02 è: *"Un ruolo nell'Account B legge un bucket S3 nell'Account A cifrato con SSE-KMS (CMK), ha `s3:GetObject` nella IAM Policy e nella Bucket Policy, ma riceve ancora `AccessDenied`. Perché?"*

```text
  [Account B: IAM Role]
      |-- 1. Identity Policy: s3:GetObject + kms:Decrypt (su CMK di Account A)
      v
  [Account A: S3 Bucket]
      |-- 2. Bucket Policy: Allow s3:GetObject a Account B Role
      |-- 3. VPC Endpoint Policy (se da VPC privata): Allow bucket + Allow KMS
      v
  [Account A: KMS CMK]
      |-- 4. KMS Key Policy: DEVE esplicitamente consentire kms:Decrypt a Account B!
             (Le IAM Policy da sole NON bastano per accesso cross-account su CMK!)
```

> **Regola d'oro Cross-Account KMS**: Per decifrare un oggetto S3 cifrato con una **Customer Managed Key (CMK)** cross-account servono **4 permessi simultanei**: (1) IAM Policy di Account B (`s3:GetObject` + `kms:Decrypt`), (2) S3 Bucket Policy di Account A, (3) KMS Key Policy di Account A che autorizzi Account B, e (4) nessuno `Explicit Deny` (SCP / Permissions Boundary / VPC Endpoint Policy). Inoltre **le AWS Managed Key (`aws/s3`) NON possono essere condivise cross-account**!

---

## 7. Comandi AWS CLI Essenziali (Security, Config, CloudTrail, KMS)

```bash
# 1. Verificare l'integrità crittografica dei log CloudTrail (SHA-256 Digest Chain)
aws cloudtrail validate-logs \
  --trail-arn arn:aws:cloudtrail:eu-west-1:111122223333:trail/org-security-trail \
  --start-time "2026-11-01T00:00:00Z"

# 2. Abilitare S3 Bucket Keys su un bucket cifrato SSE-KMS (taglia costi KMS fino al 99%)
aws s3api put-bucket-encryption \
  --bucket prod-high-traffic-bucket \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "aws:kms",
        "KMSMasterKeyID": "arn:aws:kms:eu-west-1:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab"
      },
      "BucketKeyEnabled": true
    }]
  }'

# 3. Abilitare EBS Encryption by Default sulla Region corrente
aws ec2 enable-ebs-encryption-by-default --region eu-west-1

# 4. Verificare le risorse NON_COMPLIANT per la regola AWS Config restricted-ssh
aws configservice get-compliance-details-by-config-rule \
  --config-rule-name restricted-ssh \
  --compliance-types NON_COMPLIANT \
  --query 'EvaluationResults[].EvaluationResultIdentifier.EvaluationResultQualifier.ResourceId'

# 5. Simulare un permesso IAM prima di modificare la policy in produzione
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::111122223333:role/AppBackendRole \
  --action-names s3:GetObject kms:Decrypt \
  --resource-arns arn:aws:s3:::prod-sensitive-bucket/report.pdf

# 6. Schedulare e annullare la cancellazione di una KMS CMK (Waiting Period 7-30 giorni)
aws kms schedule-key-deletion --key-id 1234abcd-12ab-34cd-56ef-1234567890ab --pending-window-in-days 7
aws kms cancel-key-deletion --key-id 1234abcd-12ab-34cd-56ef-1234567890ab
```
