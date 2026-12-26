# Capitolo 03 — Compute, Load Balancing, Serverless e Container

> **Domini coperti**: Dominio 2 (*Resilient*), Dominio 3 (*High-Performing*), Dominio 4 (*Cost-Optimized*).

---

## 1. Amazon EC2: Famiglie, Modelli d'Acquisto e Placement Groups

### Famiglie di Istanze EC2

| Prefisso | Categoria | Caso d'Uso Tipico |
| :--- | :--- | :--- |
| **T3 / T4g / M6i / M7g** | General Purpose | Web server, microservizi, piccoli DB (T = burstable CPU credits; `g` = **AWS Graviton** ARM più economico e performante) |
| **C6i / C7g** | Compute Optimized | Batch processing, HPC, gaming server, media transcoding, ML inference CPU |
| **R6i / X2idn / U-*** | Memory Optimized | Database in-memory (Redis/SAP HANA), analisi real-time big data |
| **I4i / D3 / H1** | Storage Optimized | Database NoSQL (Cassandra/MongoDB), Elasticsearch, data warehousing ad altissimo IOPS locale (NVMe Instance Store) |
| **P4 / P5 / G5 / Inf2** | Accelerated Computing | Deep Learning training (GPU/Trainium), inference (Inferentia), rendering 3D |

### Modelli d'Acquisto EC2 (Matrice Costi)

| Modello | Sconto | Impegno | Quando Sceglierlo all'Esame |
| :--- | :---: | :--- | :--- |
| **On-Demand** | 0% | Nessuno | Carichi imprevedibili, breve termine, non interrompibili |
| **Compute Savings Plans** | Fino al 66% | 1 o 3 anni (\$/ora) | **Scelta più flessibile**: copre EC2 (qualsiasi famiglia/Region/OS), **Fargate** e **Lambda** |
| **EC2 Instance Savings Plans** | Fino al 72% | 1 o 3 anni | Massimo sconto per una famiglia EC2 fissa in una specifica Region (es. M6i in `eu-west-1`) |
| **Reserved Instances (Standard / Convertible)** | Fino al 72% / 66% | 1 o 3 anni | Steady-state prevedibile; *Scheduled RI* deprecate. Con Capacity Reservation se Zonal RI |
| **Spot Instances** | Fino al **90%** | Nessuno (preavviso **2 min** di interruzione) | Batch fault-tolerant, stateless web tier (misto con On-Demand in ASG), CI/CD, Big Data (EMR), rendering |
| **Dedicated Hosts** | — | Server fisico dedicato | **BYOL** (Bring Your Own License per socket/core: Windows Server, SQL Server, Oracle) o requisiti compliance severi |
| **Dedicated Instances** | — | Hardware non condiviso | Isolamento hardware senza bisogno di visibilità su socket/core fisici |
| **On-Demand Capacity Reservations** | 0% | Nessuno | Prenotare capacità garantita in una specifica AZ (senza sconto, combinabile con Savings Plans) |

### EC2 Placement Groups
1. **Cluster**: Istanze vicine nello stesso rack/AZ. **Massima banda (fino a 100 Gbps) e minima latenza** di rete. Rischio: fallimento simultaneo del rack. Uso: **HPC, Big Data, trading ad alta frequenza**.
2. **Spread**: Ogni istanza su hardware fisico distinto (rack separati). Limite: **max 7 istanze per AZ**. Uso: applicazioni critiche con poche istanze che non devono mai condividere hardware.
3. **Partition**: Istanze divise in partizioni logiche (max 7 partizioni per AZ), ciascuna su rack separati; più istanze per partizione. Uso: workload distribuiti grandi (**HDFS, HBase, Cassandra, Kafka**).

---

## 2. Elastic Load Balancing (ELB) e Auto Scaling

### Confronto ALB vs NLB vs GWLB

| Caratteristica | Application Load Balancer (ALB) | Network Load Balancer (NLB) | Gateway Load Balancer (GWLB) |
| :--- | :--- | :--- | :--- |
| **Livello OSI** | **Layer 7** (HTTP, HTTPS, gRPC, WebSocket) | **Layer 4** (TCP, UDP, TLS) | **Layer 3 / 4** (IP / protocollo GENEVE porta 6081) |
| **Routing avanzato** | Path (`/api/*`), Host (`app.esempio.it`), Header, Query String | Solo porta/protocollo | Inoltro trasparente a appliance virtuali |
| **IP statici / Elastic IP** | No (usa DNS; usa Global Accelerator se servono IP statici) | **Sì** (1 IP statico/EIP per AZ) | N/A |
| **Prestazioni** | Ottime (HTTP/2, WAF, Cognito/OIDC auth integrata) | **Estreme**: milioni di req/sec, latenza ultra-bassa | Scalatura trasparente firewall/IDS/IPS di terze parti |
| **Target supportati** | EC2, IP, **Lambda**, ECS | EC2, IP, **ALB** | Virtual Appliances (Palo Alto, Fortinet, Suricata) |

> **X-Forwarded-For**: L'ALB termina la connessione HTTP; l'IP reale del client è nell'header `X-Forwarded-For`. L'NLB preserva nativamente l'IP sorgente del client (con target Instance ID).

### EC2 Auto Scaling Group (ASG) Policies

```mermaid
flowchart LR
    M[Metrica / Evento] --> P{Tipo di Scaling Policy}
    P --> T[Target Tracking\nEs. mantieni CPU al 50%]
    P --> S[Step / Simple Scaling\nSoglie CloudWatch Alarm]
    P --> SC[Scheduled Scaling\nPicchi prevedibili es. 09:00]
    P --> PR[Predictive Scaling\nML su storico traffico]
```

- **Target Tracking**: Scelta di default più semplice (es. mantieni `ALBRequestCountPerTarget` = 1000 o CPU = 50%).
- **SQS Queue Depth Scaling**: Per worker che processano una coda SQS, usa la metrica `ApproximateNumberOfMessagesVisible` (o *Backlog per instance*) con Target Tracking.
- **Health Check Type**: Imposta sempre `ELB` (oltre a `EC2`) quando l'ASG è dietro un Load Balancer, così un'istanza con processo applicativo bloccato (HTTP 500) ma VM accesa viene sostituita automaticamente.
- **Warm Pools**: Mantiene istanze pre-inizializzate in stato `Stopped` o `Hibernated` per ridurre drasticamente i tempi di scale-out di applicazioni con boot lento.

---

## 3. Serverless: AWS Lambda, API Gateway e Step Functions

### AWS Lambda (Limiti e Best Practice d'Esame)
- **Timeout massimo**: **15 minuti** (900 secondi). Per elaborazioni > 15 min, usa **ECS Fargate**, **AWS Batch** o orchestra più Lambda con **Step Functions**.
- **Memoria**: da 128 MB a **10 GB** (la CPU e la banda di rete scalano proporzionalmente alla memoria allocata!).
- **Storage effimero `/tmp`**: fino a **10 GB**. Per storage persistente condiviso tra invocazioni/istanze, monta **Amazon EFS**.
- **Concorrenza**: Default 1000 esecuzioni simultanee per Region.
  - **Reserved Concurrency**: Garanzia + tetto massimo per una funzione (utile per non saturare un RDS a valle).
  - **Provisioned Concurrency**: Mantiene ambienti di esecuzione caldi per eliminare i **Cold Start** (latenza costante in millisecondi).
- **Lambda in VPC**: Collegata tramite Hyperplane ENI. Se deve accedere a servizi AWS (S3/DynamoDB) senza costi NAT, usa **VPC Endpoints**.
- **Lambda@Edge vs CloudFront Functions**:
  - **CloudFront Functions**: JavaScript leggero, esecuzione < 1 ms, milioni req/sec, solo Viewer Request/Response (header rewrite, redirect URL, JWT check). Economico.
  - **Lambda@Edge**: Node.js/Python, fino a 5–30s, accede alla rete/origini, tutti e 4 gli eventi CloudFront.

### Amazon API Gateway
- **REST API**: Funzionalità complete (WAF, Usage Plans & API Keys, Caching, Request Validation, Private API via Interface Endpoint).
- **HTTP API**: Fino al **70% più economico** e latenza inferiore; supporta JWT/OIDC, Lambda, ALB. Niente caching integrato né Usage Plans.
- **WebSocket API**: Comunicazione bidirezionale stateful (chat, dashboard real-time).

### AWS Step Functions
Orchestrazione serverless di microservizi tramite macchine a stati JSON (ASL) con retry automatici, gestione errori (`Catch`), branch paralleli e approvazioni umane (`Wait for Callback`).
- **Standard Workflows**: Durata fino a **1 anno**, esecuzione *Exactly-Once*, audit completo.
- **Express Workflows**: Durata max **5 minuti**, altissimo throughput (> 100k eventi/sec), *At-Least-Once*, molto più economico per streaming IoT/API.

---

## 4. Container su AWS: ECS, Fargate ed EKS

| Servizio | Orchestratore | Gestione Infrastruttura | Quando Sceglierlo |
| :--- | :--- | :--- | :--- |
| **Amazon ECS su EC2** | AWS ECS (nativo, gratuito) | Gestisci le istanze EC2 (AMI, patch, ASG) | Massima ottimizzazione costi (Spot/RI), bisogno di GPU specifiche o controllo OS |
| **Amazon ECS su Fargate** | AWS ECS | **Serverless** (zero server da gestire, paghi vCPU/RAM per secondo) | **Scelta preferita all'esame** per container con minimo sforzo operativo |
| **Amazon EKS (EC2 o Fargate)** | **Kubernetes** gestito (\$0.10/ora control plane) | Control plane gestito da AWS; worker su EC2 o Fargate | Azienda che usa già Kubernetes on-premises, multi-cloud o ecosistema Helm/CNCF |
| **AWS App Runner** | Gestito | Completamente astratto (da codice o immagine ECR) | Web app/API containerizzate semplici con scaling automatico immediato |

- **IAM per ECS**: Distingui sempre:
  - **Task Execution Role**: usato dall'agente ECS/Fargate per scaricare l'immagine da **ECR** e inviare log a **CloudWatch**.
  - **Task Role**: usato dal codice applicativo dentro il container per chiamare S3, DynamoDB, SQS, ecc.

---

## 5. Trappole d'Esame Frequenti (Compute & Serverless)

1. **Sessioni utente su EC2 con Auto Scaling**: Non salvare mai le sessioni sul disco locale EC2! Usa **Amazon ElastiCache (Redis)** o **DynamoDB** per rendere il web tier *stateless* (Sticky Sessions sull'ALB è un palliativo, non risolve la perdita di un'istanza).
2. **Lambda che satura RDS**: Se un picco di Lambda apre troppe connessioni simultanee verso RDS/Aurora, inserisci **Amazon RDS Proxy** (connection pooling gestito + failover ridotto fino al 66%) e/o imposta la **Reserved Concurrency**.
3. **Workload > 15 minuti**: Se un job dura 45 minuti, **non** può girare in una singola Lambda → scegli **AWS Fargate** (ECS) o **AWS Batch**.
4. **BYOL con licenze per socket fisico**: Scegli sempre **EC2 Dedicated Hosts**, mai Dedicated Instances.

---

## 6. Approfondimento Tecnico: ASG Mixed Instances, ECS Fargate Privato e CLI v2

### 6.1 ASG Mixed Instances Policy (On-Demand Base + Spot `price-capacity-optimized`)
Per ottenere alta disponibilità con risparmio fino al 70–80%, combina una base **On-Demand** + eccedenza **Spot** distribuita su più famiglie di istanze usando la strategia di allocazione **`price-capacity-optimized`** (raccomandata da AWS per minimizzare le interruzioni Spot).

```json
{
  "LaunchTemplate": {
    "LaunchTemplateSpecification": { "LaunchTemplateName": "web-lt", "Version": "$Latest" },
    "Overrides": [
      { "InstanceType": "m6i.large", "WeightedCapacity": "1" },
      { "InstanceType": "m6a.large", "WeightedCapacity": "1" },
      { "InstanceType": "m7i.large", "WeightedCapacity": "1" }
    ]
  },
  "InstancesDistribution": {
    "OnDemandBaseCapacity": 2,
    "OnDemandPercentageAboveBaseCapacity": 20,
    "SpotAllocationStrategy": "price-capacity-optimized"
  }
}
```

### 6.2 ECS Fargate in Subnet Privata (Zero NAT Gateway)
Se un task ECS Fargate gira in una subnet privata **senza NAT Gateway** e riceve `CannotPullContainerError`, verifica questi **4 VPC Endpoints** + 2 ruoli IAM:
1. Interface Endpoint `com.amazonaws.<region>.ecr.api` (API ECR)
2. Interface Endpoint `com.amazonaws.<region>.ecr.dkr` (Docker Registry pull)
3. **Gateway Endpoint** `com.amazonaws.<region>.s3` (gratuito — i layer delle immagini Docker su ECR sono archiviati su S3!)
4. Interface Endpoint `com.amazonaws.<region>.logs` (invio log a CloudWatch Logs) + `secretsmanager` se inietti segreti.
5. **Task Execution Role** (`executionRoleArn`) deve avere `ecr:GetAuthorizationToken`, `ecr:BatchGetImage`, `logs:CreateLogStream`, `logs:PutLogEvents`.

### 6.3 Comandi AWS CLI v2 Essenziali (ASG, ALB, Lambda, ECS)
```bash
# 1. Configura Target Tracking Scaling su ASG (CPU 50%) con Warmup di 180s
aws autoscaling put-scaling-policy \
  --auto-scaling-group-name prod-web-asg \
  --policy-name cpu-target-50 \
  --policy-type TargetTrackingScaling \
  --estimated-instance-warmup 180 \
  --target-tracking-configuration '{"PredefinedMetricSpecification":{"PredefinedMetricType":"ASGAverageCPUUtilization"},"TargetValue":50.0}'

# 2. Abilita Provisioned Concurrency su un alias Lambda (zero Cold Start)
aws lambda put-provisioned-concurrency-config \
  --function-name checkout-api \
  --qualifier prod \
  --provisioned-concurrent-executions 25

# 3. Imposta Reserved Concurrency (tetto massimo per proteggere RDS)
aws lambda put-function-concurrency \
  --function-name order-writer \
  --reserved-concurrent-executions 50

# 4. Abilita deregistration delay (Connection Draining) su un Target Group ALB
aws elbv2 modify-target-group-attributes \
  --target-group-arn arn:aws:elasticloadbalancing:eu-west-1:111111111111:targetgroup/app-tg/12345 \
  --attributes Key=deregistration_delay.timeout_seconds,Value=60
```
