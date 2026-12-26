# Capitolo 99 — Deep Dive Tecnico, Internals, CLI v2, Trappole d'Esame e Playbook di Troubleshooting (SAA-C03)

> **Scopo di questo manuale**: Reference tecnico avanzato specifico per **AWS Certified Solutions Architect – Associate (SAA-C03)**. Contiene diagrammi ASCII di internals e protocolli, file di configurazione completi (IAM, KMS, S3, ECS, Step Functions), comandi AWS CLI v2 con flag reali, matrici decisionali avanzate (*Quando usare X vs Y*), 20 edge-case/trappole d'esame e 5 playbook di troubleshooting passo-passo.

---

## 1. Internals, Protocolli e Architetture (Diagrammi ASCII)

### 1.1 KMS Envelope Encryption (`GenerateDataKey` & `Decrypt`)
KMS non cifra direttamente file superiori a **4 KB**. I servizi AWS (S3 SSE-KMS, EBS, RDS) e gli SDK (AWS Encryption SDK) implementano l'**Envelope Encryption**:

```text
  [Applicazione / S3]
         |
         | 1. kms:GenerateDataKey(KeyId=CMK, KeySpec=AES_256)
         v
  +-----------------------+
  |       AWS KMS         |  (KMS Key / CMK non lascia MAI l'HSM FIPS 140-3)
  +-----------------------+
         |
         | 2. Restituisce:
         |    (a) Plaintext Data Key (32 byte)
         |    (b) Encrypted Data Key (cifrata con CMK)
         v
  [Applicazione / S3]
         |-- 3. Cifra file 500 MB in locale con AES-256-GCM usando (a) Plaintext Data Key
         |-- 4. Azzera immediatamente (a) Plaintext Data Key dalla RAM
         |-- 5. Salva su S3: [ Ciphertext 500 MB ] + Metadata [ (b) Encrypted Data Key ]
         |
  --- IN FASE DI LETTURA (s3:GetObject) ---
         |-- 6. S3/App invia (b) Encrypted Data Key a KMS via kms:Decrypt
         |-- 7. KMS verifica Key Policy + IAM Policy -> restituisce (a) Plaintext Data Key
         +-- 8. Decifra il payload in locale -> azzera la chiave dalla RAM
```

> **Implicazione d'esame (S3 Bucket Keys)**: Senza **S3 Bucket Keys**, ogni singola `PutObject`/`GetObject` chiama KMS (`GenerateDataKey`/`Decrypt`), generando costi API elevati e rischiando il throttling KMS (5.500–30.000 req/s per Region). Abilitando **S3 Bucket Keys**, S3 usa una chiave derivata a livello di bucket per un periodo limitato, riducendo le chiamate a KMS fino al **99%**.

---

### 1.2 IMDSv2 vs Attacco SSRF su EC2
Con **IMDSv1**, una singola richiesta `GET http://169.254.169.254/latest/meta-data/iam/security-credentials/<role>` (sfruttabile via SSRF o reverse proxy mal configurato) espone le credenziali temporanee del ruolo EC2. **IMDSv2** blocca questi attacchi tramite session-oriented token + IP TTL:

```text
  [Processo su EC2]
     |
     | 1. HTTP PUT http://169.254.169.254/latest/api/token
     |    Header: X-aws-ec2-metadata-token-ttl-seconds: 21600
     |    (Bloccato da WAF/reverse proxy che inoltrano solo GET o rimuovono X-Forwarded-For!)
     v
  [IMDSv2 Service] -- Risposta IP con TTL = 1 (hop limit = 1) --> [Token]
     |                                                              |
     | 2. HTTP GET http://169.254.169.254/latest/meta-data/...      |
     |    Header: X-aws-ec2-metadata-token: <TOKEN>                 |
     v                                                              |
  [Credenziali STS del Ruolo EC2] <---------------------------------+
```

> **Edge-case Container su EC2 (ECS/EKS)**: Se un container gira in bridge network su un host EC2, il pacchetto attraversa 1 hop extra (docker0/bridge). Impostare `--http-put-response-hop-limit 2` (non 1), altrimenti il container non riceve il token IMDSv2!

---

### 1.3 Routing Multi-VPC con Transit Gateway + Inspection VPC (GWLB / Network Firewall)
Architettura standard enterprise per ispezionare centralmente traffico East-West (VPC-to-VPC) e North-South (Internet/On-Premises) senza duplicare firewall in ogni VPC:

```text
  [Spoke VPC A: 10.1.0.0/16]            [Spoke VPC B: 10.2.0.0/16]
     RT: 0.0.0.0/0 -> TGW                  RT: 0.0.0.0/0 -> TGW
               \                                 /
                v                               v
        +-----------------------------------------------+
        |              AWS TRANSIT GATEWAY              |
        |  Spoke RT: 0.0.0.0/0 -> Inspection VPC Attach |
        |  Inspection RT: 10.1/16 -> VPC A, 10.2/16 -> B|
        +-----------------------------------------------+
                               |  (Appliance Mode = ENABLED!)
                               v
        +-----------------------------------------------+
        |               INSPECTION VPC                  |
        |  [TGW Subnet] --> [GWLB Endpoint / NetFW]     |
        |                          | (GENEVE UDP 6081)  |
        |                   [Firewall Appliances]       |
        |                          |                    |
        |                   [NAT GW -> IGW -> Internet] |
        +-----------------------------------------------+
```

> **Trappola d'esame (`Appliance Mode`)**: Senza **TGW Appliance Mode** abilitato sull'attachment della Inspection VPC, il traffico di andata (AZ-a) e ritorno (AZ-b) può attraversare due firewall stateful diversi, causando **asymmetric routing** e pacchetti droppati!

---

### 1.4 Amazon Aurora Storage Quorum (6 Copie / 3 AZ) & RDS Proxy Multiplexing

```text
  [1000 Lambda Invocations]
             |  (Connessioni TCP brevi/effimere)
             v
  +----------------------------+
  |      Amazon RDS Proxy      |  <-- Connection Pooling & Multiplexing + IAM Auth / Secrets Manager
  +----------------------------+      Failover ridotto fino al 66% (mantiene connessioni app)
             |  (Pool fisso di ~50 connessioni riutilizzate)
             v
  +----------------------------+         +----------------------------+
  |   Aurora Writer (AZ-a)     | ------> |  Aurora Reader 1..15 (AZ-b)| (Replica asincrona <10ms
  +----------------------------+         +----------------------------+  solo metadati cache!)
             |
             v  Scrittura Log-Structured distribuita (Quorum: Write = 4/6, Read = 3/6)
  +-------------------+  +-------------------+  +-------------------+
  | AZ-a: 2 Copie     |  | AZ-b: 2 Copie     |  | AZ-c: 2 Copie     |
  | [Chunk] [Chunk]   |  | [Chunk] [Chunk]   |  | [Chunk] [Chunk]   |
  +-------------------+  +-------------------+  +-------------------+
  * Tollera perdita di 1 AZ intera + 1 nodo (Write OK con 4/6)
  * Tollera perdita di 1 AZ intera + 1 copia (Read OK con 3/6)
  * Auto-healing continuo peer-to-peer su segmenti da 10 GB (fino a 128 TB)
```

---

### 1.5 SQS + Lambda Event Source Mapping, Visibility Timeout e Partial Batch Failure

```text
  [Producer] --SendMessage--> [SQS Queue]
                                 |
                                 | Poller gestito da Lambda (Long Polling)
                                 | Legge batch di N messaggi (es. BatchSize=10)
                                 v
                     [Messaggi INVISIBILI per VisibilityTimeout]
                     (Regola d'oro: VisibilityTimeout >= 6 * Lambda Timeout)
                                 |
                                 v
                       [AWS Lambda Function]
                          /             \
              Successo su tutti     Fallimento solo su msg #7
                     |              (con ReportBatchItemFailures)
                     v                           |
         Lambda chiama DeleteMessage             v
         su tutti i 10 messaggi       Lambda cancella msg #1..6, #8..10
                                      e rimette in coda SOLO msg #7
                                                 |
                                      Se ReceiveCount > maxReceiveCount
                                                 v
                                      [Dead-Letter Queue (DLQ)]
```

---

## 2. File di Configurazione Completi (Pronti per Esame e Produzione)

### 2.1 KMS Key Policy Cross-Account (Account A condivide CMK con Ruolo dell'Account B)
```json
{
  "Version": "2012-10-17",
  "Id": "cross-account-s3-cmk",
  "Statement": [
    {
      "Sid": "EnableRootAccountAdmin",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::111111111111:root" },
      "Action": "kms:*",
      "Resource": "*"
    },
    {
      "Sid": "AllowAccountBDecryptAndGenerateDataKey",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::222222222222:role/AnalyticsReaderRole" },
      "Action": [
        "kms:Decrypt",
        "kms:DescribeKey",
        "kms:GenerateDataKey*"
      ],
      "Resource": "*"
    }
  ]
}
```
> **Attenzione**: Anche se la Key Policy concede `kms:Decrypt` al ruolo dell'Account B, la **IAM Policy** del ruolo nell'Account B deve **anch'essa** avere `Allow` su `kms:Decrypt` per questo Key ARN.

### 2.2 IAM Permissions Boundary (Delegare Creazione Ruoli senza Privilege Escalation)
Policy assegnata allo sviluppatore affinché possa creare ruoli IAM **solo** se vi applica il boundary `DevBoundary`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "CreateRoleOnlyWithBoundary",
      "Effect": "Allow",
      "Action": [
        "iam:CreateRole",
        "iam:PutRolePolicy",
        "iam:AttachRolePolicy",
        "iam:DeleteRolePolicy",
        "iam:DetachRolePolicy"
      ],
      "Resource": "arn:aws:iam::111111111111:role/dev-*",
      "Condition": {
        "StringEquals": {
          "iam:PermissionsBoundary": "arn:aws:iam::111111111111:policy/DevBoundary"
        }
      }
    },
    {
      "Sid": "DenyBoundaryRemoval",
      "Effect": "Deny",
      "Action": ["iam:DeleteRolePermissionsBoundary", "iam:PutRolePermissionsBoundary"],
      "Resource": "*"
    }
  ]
}
```

### 2.3 VPC Endpoint Policy Restrittiva per S3 (Prevenzione Data Exfiltration)
Impedisce che un'istanza compromessa nella VPC esfiltri dati caricandoli su un bucket S3 esterno appartenente a un attaccante:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowOnlyCorporateOrgBuckets",
      "Effect": "Allow",
      "Principal": "*",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:ListBucket"],
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "aws:ResourceOrgID": "o-a1b2c3d4e5"
        }
      }
    }
  ]
}
```

### 2.4 Amazon ECS Fargate Task Definition (Task Role vs Execution Role + Secrets Manager)
```json
{
  "family": "orders-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::111111111111:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::111111111111:role/ordersApiAppRole",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "111111111111.dkr.ecr.eu-west-1.amazonaws.com/orders-api:1.4.2",
      "portMappings": [{ "containerPort": 8080, "protocol": "tcp" }],
      "secrets": [
        {
          "name": "DB_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:eu-west-1:111111111111:secret:prod/aurora:password::"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/orders-api",
          "awslogs-region": "eu-west-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### 2.5 AWS Step Functions ASL (Retry esponenziale + Catch + Fallback)
```json
{
  "Comment": "Order Workflow con Retry e Compensazione",
  "StartAt": "ChargePayment",
  "States": {
    "ChargePayment": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:eu-west-1:111111111111:function:charge-payment",
      "Retry": [
        {
          "ErrorEquals": ["States.TaskFailed", "Lambda.ServiceException"],
          "IntervalSeconds": 2,
          "MaxAttempts": 3,
          "BackoffRate": 2.0
        }
      ],
      "Catch": [
        {
          "ErrorEquals": ["States.ALL"],
          "ResultPath": "$.error",
          "Next": "NotifyPaymentFailure"
        }
      ],
      "Next": "ReserveInventory"
    },
    "ReserveInventory": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:eu-west-1:111111111111:function:reserve-inventory",
      "End": true
    },
    "NotifyPaymentFailure": {
      "Type": "Task",
      "Resource": "arn:aws:states:::sns:publish",
      "Parameters": {
        "TopicArn": "arn:aws:sns:eu-west-1:111111111111:payment-alerts",
        "Message.$": "$.error"
      },
      "End": true
    }
  }
}
```

---

## 3. Matrici Decisionali Avanzate ("Quando usare X vs Y")

### Matrice 1 — Accesso a S3 da Rete Privata / On-Premises
| Scenario | Soluzione Corretta | Perché |
| :--- | :--- | :--- |
| EC2/Lambda nella VPC accedono a S3 | **S3 Gateway Endpoint** | **Gratuito**, nessun costo NAT GW né per GB |
| Server **on-premises** (via VPN/DX) accedono privatamente a S3 | **S3 Interface Endpoint (PrivateLink)** | I Gateway Endpoint **non sono raggiungibili da on-premises** né via VPC Peering/TGW; l'Interface Endpoint fornisce un IP privato nella VPC raggiungibile via VPN/DX |
| EC2 in VPC A accede a S3 via Hub VPC B | **S3 Interface Endpoint** nella Hub VPC | Raggiungibile via Transit Gateway |

### Matrice 2 — Edge Compute & Routing Layer 7 vs Layer 4
| Requisito | CloudFront Functions | Lambda@Edge | ALB Listener Rules | Global Accelerator |
| :--- | :---: | :---: | :---: | :---: |
| Durata max esecuzione | **< 1 ms** | 5s (Viewer) / 30s (Origin) | N/A (routing) | N/A (L4 routing) |
| Costo / Scala | Bassissimo (milioni req/s) | Medio | Medio | Fisso + DT |
| Accesso rete / DB / Body | **No** | **Sì** | No | No |
| Protocollo | HTTP/HTTPS | HTTP/HTTPS | HTTP/HTTPS/gRPC | **TCP / UDP** |
| Caso d'uso tipico | Header rewrite, redirect URL, check JWT veloce | A/B testing complesso, resize immagini on-the-fly, auth esterna | Path/Host routing microservizi | 2 IP statici globali, failover <60s, gaming/VoIP |

### Matrice 3 — Database Relazionali: RDS Multi-AZ Instance vs Multi-AZ DB Cluster vs Aurora
| Caratteristica | RDS Multi-AZ DB Instance | RDS Multi-AZ DB Cluster | Amazon Aurora |
| :--- | :--- | :--- | :--- |
| **Architettura** | 1 Primary + 1 Standby (2 AZ) | 1 Writer + **2 Readable Standby** (3 AZ) | Storage condiviso 6 copie / 3 AZ + fino a 15 Reader |
| **Standby legge?** | **No** | **Sì** (2x letture, latenza replica inferiore) | **Sì** (Reader Endpoint bilanciato) |
| **Tempo Failover** | 60–120s | **~35s** | **< 30s** |
| **Max Storage** | 64 TB (EBS) | 64 TB (NVMe locale) | **128 TB** auto-scalabile |
| **Global DR** | Cross-Region Read Replica | No (solo singola Region) | **Aurora Global DB** (RPO < 1s, RTO < 1 min) |

### Matrice 4 — Streaming & Messaging (Quale Scegliere?)
| Requisito | SQS Standard | SQS FIFO | SNS | EventBridge | Kinesis Data Streams | Data Firehose |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Modello** | Pull (1 consumer/msg) | Pull ordinato | Push Fan-out | Event Bus JSON | Stream multi-consumer | Delivery ETL gestito |
| **Ordinamento** | No | **Sì** (`MessageGroupId`) | Solo SNS FIFO | No | **Sì** (per `PartitionKey`) | No |
| **Replay storico** | No | No | No | **Sì** (Archive/Replay) | **Sì** (1–365 giorni) | No |
| **Destinazione S3 Parquet** | No | No | No | No | Richiede consumer | **Nativo (zero codice)** |
| **Integrazione SaaS** | No | No | No | **Nativa (Zendesk, Stripe...)** | No | No |

### Matrice 5 — File System Gestiti (EFS vs Famiglia FSx)
| Requisito | Servizio Corretto |
| :--- | :--- |
| Condivisione POSIX/NFS elastica Multi-AZ per EC2 Linux / ECS / Lambda | **Amazon EFS** (Standard o One Zone; Lifecycle verso EFS IA / Archive) |
| File share Windows **SMB**, Active Directory, NTFS ACL, DFS, Shadow Copies | **Amazon FSx for Windows File Server** |
| HPC, Machine Learning, genomica, throughput >100 GB/s, sincronizzato con **S3** | **Amazon FSx for Lustre** |
| Migrazione NetApp on-premises, multi-protocollo (NFS+SMB+iSCSI), deduplica/SnapMirror | **Amazon FSx for NetApp ONTAP** |
| Migrazione server Linux ZFS, latenza sub-millisecondo (<1 ms), snapshot istantanei | **Amazon FSx for OpenZFS** |

---

## 4. Catalogo delle 20 Trappole d'Esame e Edge-Case SAA-C03

1. **Gateway Endpoint NON raggiungibile da On-Premises**: Un S3 Gateway Endpoint funziona *solo* per traffico originato dentro la stessa VPC. Da on-premises via VPN/Direct Connect serve un **S3 Interface Endpoint (PrivateLink)**.
2. **SCP e Management Account**: Le SCP di AWS Organizations **non si applicano mai** al Management Account né ai Service-Linked Roles.
3. **S3 + SSE-KMS Cross-Account**: Mai usare `aws/s3` (AWS Managed Key) per accessi cross-account; serve una **CMK** con `kms:Decrypt` sia nella Key Policy sia nella IAM Policy del chiamante.
4. **Certificato ACM per CloudFront**: Deve trovarsi obbligatoriamente in **`us-east-1`** (N. Virginia), indipendentemente da dove si trovano i tuoi origin.
5. **EBS Volume è Zonal, EBS Snapshot è Regional**: Non puoi montare un volume EBS di `eu-west-1a` su una EC2 in `eu-west-1b`. Devi fare Snapshot -> creare Volume in `eu-west-1b`.
6. **EBS Multi-Attach**: Solo **`io1`/`io2`**, solo **stessa AZ**, max 16 istanze Nitro, e richiede un **cluster-aware file system** (es. GFS2/OCFS2) — non `ext4`/`xfs`!
7. **Cifratura RDS / EBS esistenti**: Non si attiva in-place. Snapshot -> Copia Snapshot con KMS -> Ripristina/Crea nuovo volume o DB cifrato.
8. **DynamoDB GSI Throttling**: Se un GSI ha poche WCU e viene throttled, provoca **back-pressure** che blocca anche le scritture sulla **tabella principale**!
9. **ALB vs NLB IP Sorgente**: ALB termina HTTP e inserisce l'IP client in `X-Forwarded-For`; NLB con target Instance ID preserva nativamente l'IP sorgente (con target IP serve **Proxy Protocol v2**).
10. **NACL Stateless & Porte Effimere**: Se apri la porta 443 in outbound su una NACL per permettere alle EC2 di scaricare pacchetti da Internet, devi aprire le **porte effimere `1024-65535` in inbound** per il traffico di ritorno!
11. **Direct Connect NON è cifrato**: È una connessione fisica privata ma in chiaro. Per cifratura in transito: **Site-to-Site VPN over Direct Connect (Public VIF)** oppure **MACsec** (link dedicati 10G/100G).
12. **VPC Peering NON è transitivo**: A↔B e B↔C non implica A↔C. Oltre 3–5 VPC usa **AWS Transit Gateway**.
13. **Lambda Timeout 15 min & `/tmp` 10 GB**: Elaborazioni > 15 min -> **ECS Fargate** o **AWS Batch** (o Step Functions). File condivisi persistenti -> **Amazon EFS**.
14. **ECS Task Role vs Task Execution Role**: *Execution Role* = agente ECS (pull ECR, log CloudWatch, inject Secrets Manager). *Task Role* = codice applicativo (S3, DynamoDB, SQS).
15. **S3 Replication non è retroattiva**: CRR/SRR replica solo oggetti caricati *dopo* l'attivazione. Per oggetti preesistenti usa **S3 Batch Replication**.
16. **S3 Object Lock Compliance vs Governance**: Solo **Compliance Mode** impedisce anche all'utente **Root** di cancellare i file prima della scadenza.
17. **Cognito User Pool vs Identity Pool**: User Pool = **AuthN** (login, JWT, MFA). Identity Pool = **AuthZ** (scambia JWT con credenziali temporanee STS per accedere a S3/DynamoDB).
18. **Route 53 Alias vs CNAME su Zone Apex**: Su `azienda.it` (Zone Apex) **non puoi creare un CNAME**; devi usare un record **Alias** (che è anche gratuito verso risorse AWS).
19. **ASG Health Check `EC2` vs `ELB`**: Di default un ASG usa `EC2` health check (controlla solo lo status della VM). Se l'app web crasha con HTTP 500, l'ASG non la sostituisce finché non imposti `HealthCheckType=ELB`.
20. **S3 Intelligent-Tiering oggetti < 128 KB**: Gli oggetti più piccoli di 128 KB non vengono mai spostati automaticamente nei tier Infrequent Access (restano in Frequent Access senza costi di monitoraggio).

---

## 5. Playbook di Troubleshooting Passo-Passo

### Playbook 1 — `AccessDenied` su S3 Cross-Account con SSE-KMS
1. **Verifica Identità**: `aws sts get-caller-identity` (sei davvero nel ruolo corretto?).
2. **Verifica Identity Policy (Account B)**: Il ruolo ha sia `s3:GetObject` sia `kms:Decrypt`?
3. **Verifica S3 Bucket Policy (Account A)**: Consente esplicitamente l'ARN del ruolo (o account) B? Esistono `Explicit Deny` (es. `aws:SecureTransport=false` o `aws:SourceVpce`)?
4. **Verifica Tipo Chiave KMS**: Se è `aws/s3` (AWS Managed), **fallirà sempre cross-account** -> migrare a CMK.
5. **Verifica KMS Key Policy (Account A)**: Contiene `Allow` su `kms:Decrypt` per il Principal dell'Account B?
6. **Verifica Guardrail**: Controlla eventuali **SCP**, **Permissions Boundary**, **Session Policy** e **VPC Endpoint Policy** (basta un solo `Deny` o un mancato `Allow` nella catena per fallire).

### Playbook 2 — EC2 in Subnet Privata non raggiunge Internet / S3 / SSM Session Manager
1. **Route Table Privata**: Ha `0.0.0.0/0 -> nat-xxxx` (per Internet) oppure `pl-xxxx -> vpce-xxxx` (per S3 Gateway Endpoint)?
2. **NAT Gateway**: Si trova in una **Public Subnet** (la cui Route Table punta `0.0.0.0/0 -> igw-xxxx`) e ha un Elastic IP associato?
3. **Security Group**: Consente outbound TCP 443 verso `0.0.0.0/0` (o Prefix List S3)?
4. **Network ACL**: Consente outbound 443 **E inbound porte effimere `1024-65535`**?
5. **Per SSM Session Manager senza Internet**: Servono **3 Interface Endpoints** (`ssm`, `ssmmessages`, `ec2messages`) con **Private DNS abilitato** + SG porta 443 inbound dalla VPC + IAM Instance Profile con `AmazonSSMManagedInstanceCore`.

### Playbook 3 — ALB restituisce `502 Bad Gateway` / `504 Gateway Timeout` / `Target Unhealthy`
1. **Target Unhealthy**: Verifica il percorso dell'Health Check (es. `/health` restituisce `200 OK`, non `301/302/403`?), controlla che il **Security Group dell'App** accetti la porta applicativa dall'**ALB Security Group**.
2. **`504 Gateway Timeout`**: L'applicazione impiega più dell'**Idle Timeout** dell'ALB (default 60s) a rispondere, oppure la NACL/SG blocca la connessione verso il target.
3. **`502 Bad Gateway`**: Risposta malformata dal backend o connessione chiusa prematuramente dal backend (es. keep-alive timeout del web server/Node.js/Nginx **inferiore** all'Idle Timeout dell'ALB — imposta sempre il keep-alive del backend > Idle Timeout ALB!).

### Playbook 4 — Lambda in VPC va in Timeout o satura RDS (`Too many connections`)
1. **Timeout chiamata S3/Secrets Manager/Internet**: Una Lambda collegata a una VPC **non ha mai accesso diretto a Internet**, nemmeno se messa in una Public Subnet! Deve stare in **Private Subnets** con rotta verso **NAT Gateway** oppure usare **VPC Endpoints** (S3 Gateway + Interface Endpoints).
2. **`Too many connections` su RDS/Aurora**: Inserisci **Amazon RDS Proxy** tra Lambda e DB, imposta **Reserved Concurrency** sulla Lambda e riutilizza il client/pool DB **fuori** dalla funzione `lambda_handler` (a livello globale del modulo, sfruttando il riutilizzo dell'execution environment).

### Playbook 5 — DynamoDB `ProvisionedThroughputExceededException` (Throttling)
1. **Hot Partition**: Controlla CloudWatch `ThrottledRequests` e **CloudWatch Contributor Insights** per DynamoDB. Una Partition Key a bassa cardinalità (es. `status="ACTIVE"` o `date="2026-12-03"`) concentra tutto il traffico su una singola partizione fisica (limite: **1.000 WCU / 3.000 RCU per partizione**). Soluzione: chiave ad alta cardinalità o *write sharding* (`2026-12-03#0..9`).
2. **GSI Back-Pressure**: Verifica se il throttling avviene su un **GSI** sottodimensionato rispetto alla tabella base.
3. **Picchi imprevedibili**: Passa da Provisioned a **On-Demand** (oppure attiva Auto Scaling con target utilization più basso) e inserisci **DAX** per workload read-heavy ripetitivi.
