# Capitolo 01 — IAM, Sicurezza, Governance e Crittografia

> **Dominio coperto**: Dominio 1 – *Design Secure Architectures* (30% dell'esame — il dominio più pesante di SAA-C03).

---

## 1. AWS IAM e Logica di Valutazione delle Policy

In AWS **tutto è negato per default** (*Implicit Deny*). Ogni richiesta API (Console, CLI, SDK) attraversa una catena deterministica di valutazione delle policy prima di essere autorizzata.

### Flusso Completo di Policy Evaluation

```mermaid
flowchart TD
    A[Richiesta API AWS] --> B{Esiste un Explicit DENY\nin qualsiasi policy?}
    B -- Sì --> Z[ACCESSO NEGATO\nExplicit Deny vince sempre]
    B -- No --> C{AWS Organizations SCP\nconsente l'azione?}
    C -- No --> Y[ACCESSO NEGATO\nImplicit Deny da SCP]
    C -- Sì --> D{Resource-based Policy\nconsente esplicitamente?}
    D -- Sì (stesso account) --> OK[ACCESSO CONSENTITO]
    D -- No / Cross-account --> E{IAM Permissions Boundary\nconsente l'azione?}
    E -- No --> Y2[ACCESSO NEGATO]
    E -- Sì / Non presente --> F{Session Policy\nconsente l'azione?}
    F -- No --> Y3[ACCESSO NEGATO]
    F -- Sì / Non presente --> G{Identity-based Policy\nconsente l'azione?}
    G -- Sì --> OK
    G -- No --> Y4[ACCESSO NEGATO\nImplicit Deny]
```

> **Regola d'oro cross-account**: Per accessi **tra account AWS diversi** (es. Account A accede a un bucket S3 nell'Account B), **entrambe** le policy — l'Identity-based policy nell'Account A **E** la Resource-based policy (es. Bucket Policy) nell'Account B — devono concedere un *Explicit Allow* (a meno che non si usi `sts:AssumeRole` verso un ruolo nell'Account B).

### Tipi di Policy IAM

| Tipo di Policy | Dove si applica | Concede permessi? | Note d'Esame |
| :--- | :--- | :---: | :--- |
| **Identity-based** | Utenti, Gruppi, Ruoli | Sì | Managed (AWS/Customer) o Inline |
| **Resource-based** | S3, SQS, SNS, KMS, Lambda, Secrets Manager | Sì | Contiene sempre il campo `Principal`; supporta cross-account diretto |
| **Permissions Boundary** | Utenti, Ruoli | **No** (solo tetto massimo) | Intersezione con Identity Policy; usato per delegare la creazione di ruoli agli sviluppatori |
| **Organizations SCP** | Root, OU, Account | **No** (solo guardrail) | **Non si applica** al Management Account né ai Service-Linked Roles |
| **Session Policy** | Sessioni STS (`AssumeRole`) | **No** (solo restrizione) | Limita i permessi temporanei di una sessione assunta |
| **VPC Endpoint Policy** | Gateway / Interface Endpoints | Sì (filtro traffico) | Limita quali bucket/servizi sono raggiungibili tramite quell'endpoint |

---

## 2. IAM Roles, AWS STS e Accesso Temporaneo

Mai hardcodare Access Key su istanze EC2, applicazioni mobile o pipeline CI/CD. Usa **credenziali temporanee** emesse da **AWS STS (Security Token Service)**.

### Scenari Principali di STS

| Scenario | Meccanismo AWS | Perché sceglierlo |
| :--- | :--- | :--- |
| EC2 / ECS / Lambda accede a S3 o DynamoDB | **IAM Role** (Instance Profile / Execution Role) | Rotazione automatica delle credenziali via Instance Metadata Service (**IMDSv2** obbligatorio per prevenire SSRF) |
| Accesso cross-account da terze parti | `sts:AssumeRole` con **ExternalId** | L'`ExternalId` previene l'attacco *Confused Deputy* |
| Utenti aziendali (Active Directory / Okta) | **IAM Identity Center** (ex AWS SSO) o SAML 2.0 | Gestione centralizzata multi-account; scelta consigliata rispetto a federation SAML manuale |
| Utenti mobile / web app (Login Google/Facebook/Apple) | **Amazon Cognito Identity Pools** | Scambia token OIDC/Social con credenziali AWS temporanee via `AssumeRoleWithWebIdentity` |
| Pipeline GitHub Actions / GitLab CI | **OIDC Identity Provider** + `AssumeRoleWithWebIdentity` | Zero segreti statici salvati nel CI/CD |

### Cognito User Pools vs Identity Pools (Trappola Classica!)
- **Cognito User Pools**: **Autenticazione** (AuthN) — directory utenti (sign-up, sign-in, MFA, JWT tokens, integrazione nativa con API Gateway e ALB).
- **Cognito Identity Pools (Federated Identities)**: **Autorizzazione** (AuthZ) — rilascia credenziali AWS temporanee (STS) per accedere direttamente a risorse AWS (es. upload diretto da app mobile a un prefisso S3).

---

## 3. AWS Organizations, Multi-Account e Control Tower

In architetture enterprise si isolano i carichi di lavoro in **account AWS separati** (Prod, Staging, Dev, Security, Logging, Shared Services) per limitare il *blast radius* e semplificare il billing.

- **AWS Organizations**: Consolidated Billing (sconti volume aggregati + condivisione Reserved Instances/Savings Plans), creazione automatizzata di account, **Service Control Policies (SCP)**.
- **AWS Control Tower**: Orchestrazione ad alto livello di una *Landing Zone* multi-account con guardrail preventivi (SCP) e detective (AWS Config), Account Factory e dashboard centralizzata.
- **AWS Resource Access Manager (RAM)**: Condivisione sicura di risorse tra account (es. Subnet di una VPC, Transit Gateway, Route 53 Resolver Rules, License Manager) **senza duplicare risorse**.

---

## 4. Crittografia: AWS KMS, CloudHSM, ACM e Secrets Manager

### AWS KMS (Key Management Service)
KMS utilizza **Envelope Encryption**: la *KMS Key* (precedentemente CMK) non cifra direttamente file grandi (limite API: **4 KB**), ma genera una **Data Key** (`GenerateDataKey`) in chiaro e una copia cifrata; l'applicazione cifra i dati con la Data Key in chiaro, la elimina dalla RAM e salva dati cifrati + Data Key cifrata.

| Caratteristica | AWS Owned Key | AWS Managed Key (`aws/s3`) | Customer Managed Key (CMK) |
| :--- | :---: | :---: | :---: |
| **Costo mensile** | Gratuito | Gratuito | \$1/mese + costi API |
| **Rotazione automatica** | Gestita da AWS | Ogni anno (automatica) | Opzionale (90–2560 giorni, default 1 anno) |
| **Key Policy personalizzabile** | No | No | **Sì** (necessaria per accesso cross-account!) |
| **Controllo ciclo di vita / disabilitazione** | No | No | **Sì** (attesa cancellazione 7–30 giorni) |
| **Multi-Region Keys** | No | No | **Sì** (stesso Key ID in più Region per DR globale) |

> **Trappola d'esame**: Se un account B deve leggere oggetti cifrati SSE-KMS nel bucket S3 dell'account A, devi usare una **Customer Managed Key** (non la AWS Managed Key `aws/s3`) e concedere `kms:Decrypt` sia nella **KMS Key Policy** sia nella IAM Policy dell'account B.

### KMS vs CloudHSM
- **AWS KMS**: Servizio gestito multi-tenant, FIPS 140-2/3 Level 3, integrazione nativa con quasi tutti i servizi AWS. Scelta di default nel 95% dei casi.
- **AWS CloudHSM**: Hardware Security Module **dedicato single-tenant** nella tua VPC, gestito dal cliente (AWS non ha accesso alle chiavi). Sceglilo **solo** se il requisito menziona esplicitamente *single-tenant HSM*, *PKCS#11 / JCE / CNG*, o *controllo esclusivo delle chiavi su hardware dedicato*.

### Secrets Manager vs Systems Manager Parameter Store

| Criterio | AWS Secrets Manager | SSM Parameter Store |
| :--- | :--- | :--- |
| **Rotazione automatica nativa** | **Sì** (RDS, Aurora, Redshift, DocumentDB, Lambda custom) | No (richiede Lambda + EventBridge custom) |
| **Costo** | \$0.40/segreto/mese + \$0.05/10k chiamate | **Standard: Gratuito** (fino a 10.000 parametri, max 4 KB); Advanced: a pagamento (max 8 KB, TTL policy) |
| **Replica multi-region** | Nativa | Manuale |
| **Caso d'uso d'esame** | Credenziali DB con rotazione automatica | Configurazioni applicative, chiavi API a costo zero |

### AWS Certificate Manager (ACM)
- Emette e rinnova automaticamente certificati SSL/TLS pubblici gratuiti per **ALB, CloudFront, API Gateway**.
- **Regola regionale**: per **CloudFront** il certificato ACM **deve** essere creato nella Region `us-east-1` (N. Virginia).
- Non puoi esportare la chiave privata di un certificato pubblico ACM su istanze EC2 (per EC2 dietro ALB termina TLS sull'ALB).

---

## 5. Protezione Perimetrale, Threat Detection e Compliance

### Matrice Decisionale Servizi di Sicurezza

| Requisito nello Scenario d'Esame | Servizio AWS Corretto |
| :--- | :--- |
| Protezione da SQL Injection, XSS, rate limiting IP, geo-blocking HTTP/HTTPS | **AWS WAF** (su CloudFront, ALB, API Gateway, AppSync) |
| Protezione DDoS L3/L4 gratuita automatica | **AWS Shield Standard** |
| Protezione DDoS avanzata L3-L7, accesso 24/7 a SRT (Shield Response Team), protezione costi scaling | **AWS Shield Advanced** (\$3.000/mese) |
| Gestione centralizzata regole WAF, Shield, Security Groups, Network Firewall su più account | **AWS Firewall Manager** (richiede AWS Organizations) |
| Ispezione pacchetti stateful/IDS/IPS (Suricata) a livello VPC (Layer 3–7) | **AWS Network Firewall** |
| Rilevamento minacce basato su ML analizzando CloudTrail, VPC Flow Logs, DNS Logs, EKS, S3 | **Amazon GuardDuty** |
| Scoperta automatica di dati sensibili (**PII**, carte di credito) in bucket **S3** | **Amazon Macie** |
| Scansione vulnerabilità CVE su istanze EC2 (via SSM), immagini ECR e funzioni Lambda | **Amazon Inspector** |
| Audit trail di **tutte le chiamate API** (chi ha fatto cosa, quando, da dove) | **AWS CloudTrail** |
| Registro storico delle **configurazioni** delle risorse e valutazione compliance regole | **AWS Config** |
| Dashboard unificata di sicurezza (aggrega GuardDuty, Macie, Inspector, Config, IAM Access Analyzer) | **AWS Security Hub** |
| Identificare risorse condivise pubblicamente o con account esterni | **IAM Access Analyzer** |
| Report di compliance (SOC 2, ISO 27001, PCI-DSS) e accordi BAA/NDA | **AWS Artifact** |

---

## 6. Trappole d'Esame Frequenti (Dominio 1)

1. **SCP sul Management Account**: Una SCP applicata alla Root di AWS Organizations **non ha effetto** sugli utenti/ruoli del Management Account.
2. **S3 Bucket Policy + SSE-KMS**: Se un utente ha `s3:GetObject` ma manca `kms:Decrypt` sulla CMK, riceve `Access Denied`.
3. **IMDSv1 vs IMDSv2**: Per proteggere le credenziali del ruolo EC2 da attacchi SSRF, abilitare sempre **IMDSv2** (richiede session token tramite richiesta HTTP `PUT`).
4. **CloudTrail vs CloudWatch vs Config**:
   - *Chi ha cancellato il bucket S3?* → **CloudTrail**
   - *La porta 22 è aperta a `0.0.0.0/0` in un Security Group?* → **AWS Config** (regola `restricted-ssh`)
   - *La CPU dell'istanza è sopra l'80%?* → **CloudWatch**
5. **Secrets Manager per "minor sforzo operativo"**: Quando lo scenario chiede di gestire e ruotare automaticamente le password di RDS con il minimo sforzo operativo, la risposta è sempre **AWS Secrets Manager**, mai Parameter Store + Lambda custom.

---

## 7. Approfondimento Tecnico: Policy JSON Reali, IMDSv2 e Comandi AWS CLI v2

### 7.1 IAM Trust Policy Cross-Account con `ExternalId` (Anti Confused Deputy)
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::222222222222:root" },
      "Action": "sts:AssumeRole",
      "Condition": {
        "StringEquals": { "sts:ExternalId": "partner-audit-9f8e7d6c" },
        "Bool": { "aws:MultiFactorAuthPresent": "true" }
      }
    }
  ]
}
```

### 7.2 SCP Guardrail in AWS Organizations (Region Restriction + Protezione CloudTrail)
> **Nota**: Il `Condition` `StringNotEquals` con `aws:RequestedRegion` e `NotAction` evita di bloccare i servizi globali (`iam:*`, `sts:*`, `cloudfront:*`, `route53:*`, `organizations:*`, `support:*`).

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyAllOutsideEU",
      "Effect": "Deny",
      "NotAction": [
        "iam:*", "sts:*", "organizations:*", "route53:*", "cloudfront:*", "support:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": ["eu-west-1", "eu-central-1", "eu-south-1"]
        }
      }
    },
    {
      "Sid": "ProtectCloudTrailAndIMDSv2",
      "Effect": "Deny",
      "Action": ["cloudtrail:StopLogging", "cloudtrail:DeleteTrail"],
      "Resource": "*"
    }
  ]
}
```

### 7.3 S3 Bucket Policy: Enforce TLS 1.2+, Enforce SSE-KMS e CloudFront OAC
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": ["arn:aws:s3:::corp-sensitive-bucket", "arn:aws:s3:::corp-sensitive-bucket/*"],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    },
    {
      "Sid": "DenyUnencryptedOrWrongKMS",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::corp-sensitive-bucket/*",
      "Condition": {
        "StringNotEquals": { "s3:x-amz-server-side-encryption": "aws:kms" }
      }
    },
    {
      "Sid": "AllowCloudFrontOACOnly",
      "Effect": "Allow",
      "Principal": { "Service": "cloudfront.amazonaws.com" },
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::corp-sensitive-bucket/*",
      "Condition": {
        "StringEquals": { "AWS:SourceArn": "arn:aws:cloudfront::111111111111:distribution/E1A2B3C4D5E6F7" }
      }
    }
  ]
}
```

### 7.4 Comandi AWS CLI v2 Essenziali (IAM, STS, KMS, IMDSv2)
```bash
# 1. Verifica identità attiva (essenziale per debug STS/AssumeRole)
aws sts get-caller-identity

# 2. Assumi ruolo cross-account con ExternalId e durata 3600s
aws sts assume-role \
  --role-arn arn:aws:iam::111111111111:role/CrossAccountReadOnly \
  --role-session-name audit-session \
  --external-id partner-audit-9f8e7d6c \
  --duration-seconds 3600

# 3. Simula valutazione policy IAM (debugging AccessDenied senza eseguire l'azione!)
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::111111111111:role/AppRole \
  --action-names s3:GetObject kms:Decrypt \
  --resource-arns arn:aws:s3:::corp-sensitive-bucket/report.pdf

# 4. Abilita rotazione automatica su una KMS Customer Managed Key (CMK) ogni 90 giorni
aws kms enable-key-rotation --key-id mrk-1234abcd5678efgh --rotation-period-in-days 90

# 5. Forza IMDSv2 su un'istanza EC2 esistente (hop limit 1 per EC2, 2 per container ECS/EKS su EC2)
aws ec2 modify-instance-metadata-options \
  --instance-id i-0abcdef1234567890 \
  --http-tokens required \
  --http-put-response-hop-limit 1 \
  --http-endpoint enabled
```
