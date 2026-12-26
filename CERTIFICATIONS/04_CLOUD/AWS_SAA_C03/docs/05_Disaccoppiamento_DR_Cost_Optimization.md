# Capitolo 05 — Disaccoppiamento, Disaster Recovery e Cost Optimization

> **Domini coperti**: Dominio 2 (*Resilient*), Dominio 3 (*High-Performing*), Dominio 4 (*Cost-Optimized* — 20% dell'esame).

---

## 1. Disaccoppiamento Applicativo: SQS, SNS, EventBridge e Kinesis

Disaccoppiare produttori e consumatori elimina i *Single Point of Failure*, assorbe picchi improvvisi di traffico e permette a ogni componente di scalare in modo indipendente.

### Amazon SQS (Simple Queue Service) — Modello Pull (Coda)

| Caratteristica | SQS Standard | SQS FIFO |
| :--- | :--- | :--- |
| **Throughput** | **Quasi illimitato** | 300 msg/s (3.000/s con batching; fino a 70.000/s con High Throughput) |
| **Ordinamento** | Best-effort (può variare) | **Rigorosamente garantito** (per `MessageGroupId`) |
| **Consegna** | *At-Least-Once* (possibili duplicati) | **Exactly-Once** (finestra di deduplicazione di 5 min) |
| **Caso d'uso** | Elaborazione ordini/immagini ad alto volume idempotente | Transazioni bancarie, sequenze di comandi dove l'ordine è critico |

- **Visibility Timeout** (default 30s, max 12h): Tempo durante il quale un messaggio letto da un consumer rimane nascosto agli altri consumer. Se il consumer va in crash prima di eliminarlo (`DeleteMessage`), il messaggio torna visibile.
- **Long Polling** (`WaitTimeSeconds = 1..20`): Riduce le risposte vuote e **abbatte i costi API** rispetto allo Short Polling.
- **Dead-Letter Queue (DLQ)**: Coda secondaria dove finiscono i messaggi che falliscono dopo `maxReceiveCount` tentativi, per debugging senza bloccare la coda principale.

### Amazon SNS (Simple Notification Service) — Modello Push (Pub/Sub)
- Un messaggio pubblicato su un **Topic** viene recapitato simultaneamente a tutti i subscriber (SQS, Lambda, HTTP/S, Email, SMS, Mobile Push).
- **Pattern Fan-Out (SNS + SQS)**: Un evento (es. "Nuovo Ordine") viene inviato a un Topic SNS che lo smista in parallelo a 3 code SQS indipendenti (Fatturazione, Magazzino, Email), garantendo persistenza e retry indipendenti per ciascun microservizio.

```mermaid
flowchart LR
    App[App Ordini] --> SNS((SNS Topic\nNewOrder))
    SNS --> Q1[SQS Fatturazione] --> W1[Lambda Billing]
    SNS --> Q2[SQS Magazzino] --> W2[ECS Inventory]
    SNS --> Q3[SQS Notifiche] --> W3[Lambda Email]
```

### Amazon EventBridge (ex CloudWatch Events)
- **Event Bus serverless** per architetture Event-Driven.
- Supporta regole di filtraggio JSON avanzate, eventi nativi di oltre 200 servizi AWS, **integrazione SaaS di terze parti** (Zendesk, Datadog, Stripe, Auth0), **Schema Registry**, archiviazione/replay eventi e scheduling cron.
- **SNS vs EventBridge**: Scegli **SNS** per fan-out ad altissimo throughput verso decine di migliaia di subscriber o SMS/email; scegli **EventBridge** per routing basato sul contenuto JSON, eventi AWS di sistema o integrazioni SaaS.

### Streaming Real-Time: Amazon Kinesis

| Servizio | Scopo | Note d'Esame |
| :--- | :--- | :--- |
| **Kinesis Data Streams (KDS)** | Ingestione streaming real-time ordinata (latenza ~70–200 ms), retention 1–365 giorni, **più consumer indipendenti** | Capacità basata su **Shard** (1 MB/s write, 2 MB/s read) o modalità **On-Demand** |
| **Amazon Data Firehose** | Delivery **near real-time** (buffer min 60s) completamente gestito verso **S3, Redshift, OpenSearch, Splunk** | Zero gestione shard; supporta trasformazione inline via Lambda e conversione automatica in **Parquet** |
| **Amazon Managed Service for Apache Flink** | Analisi SQL/Java/Python in tempo reale su flussi KDS/MSK | Aggregazioni a finestra temporale (es. media ultimi 5 min) |

---

## 2. Strategie di Disaster Recovery (RPO e RTO)

- **RPO (Recovery Point Objective)**: Massima perdita di dati accettabile nel tempo (es. 15 minuti).
- **RTO (Recovery Time Objective)**: Tempo massimo di fermo accettabile per ripristinare il servizio (es. 1 ora).

### Le 4 Strategie DR su AWS (dalla più economica alla più resiliente)

| Strategia | RPO / RTO | Architettura nella Region DR | Costo |
| :--- | :--- | :--- | :---: |
| **1. Backup & Restore** | Ore / Ore (fino a 24h) | Solo backup (S3, EBS/RDS Snapshots, AWS Backup) replicati in DR. Infrastruttura ricreata via CloudFormation/Terraform al disastro. | € |
| **2. Pilot Light** | Minuti / Decine di minuti | **Solo i dati live** sono replicati (es. RDS Read Replica / Aurora Global DB). Compute spento o assente, avviato al failover. | €€ |
| **3. Warm Standby** | Secondi–Minuti / Minuti | **Versione ridotta ma sempre attiva** (scaled-down) dell'intero stack in DR; al failover si fa scale-up rapido + switch Route 53. | €€€ |
| **4. Multi-Site Active-Active** | **Zero / Quasi Zero** | Entrambe le Region gestiscono traffico di produzione contemporaneamente (Route 53 + DynamoDB Global Tables / Aurora Global). | €€€€ |

> **AWS Elastic Disaster Recovery (DRS)**: Replica continua a livello di blocchi per server fisici/VM on-premises o EC2 verso un'area di staging economica su AWS, con failover rapido in minuti.

---

## 3. Cost Optimization e FinOps (Dominio 4 — 20%)

### Strumenti AWS di Gestione Costi

| Strumento | Funzione Principale |
| :--- | :--- |
| **AWS Cost Explorer** | Analisi storica spese (12 mesi), **forecast** (12 mesi), raccomandazioni Rightsizing e Savings Plans/RI |
| **AWS Budgets** | Imposta soglie di spesa/utilizzo e invia **alert proattivi** (email/SNS) quando il costo attuale o previsto supera il budget |
| **AWS Cost & Usage Report (CUR)** | Report granulare più dettagliato in assoluto (CSV/Parquet su S3, interrogabile con Athena/QuickSight) |
| **AWS Compute Optimizer** | Analizza metriche CloudWatch con ML per suggerire il **rightsizing** di EC2, ASG, EBS, Lambda ed ECS |
| **AWS Trusted Advisor** | Controlli automatici su 5 pilastri (Cost Optimization, Performance, Security, Fault Tolerance, Service Limits); check completi con piano **Business/Enterprise Support** |
| **Cost Allocation Tags** | Tag attivati nel Billing per attribuire i costi a team, progetti o ambienti (`Env=Prod`, `CostCenter=Finanza`) |

### Leve Architetturali di Risparmio più Chieste all'Esame
1. **Compute**: Passare a **AWS Graviton (ARM)** (fino al 40% miglior rapporto prezzo/prestazioni), usare **Spot Instances** per carichi fault-tolerant, **Compute Savings Plans** per carichi costanti, **Lambda/Fargate** per carichi intermittenti.
2. **Storage**: **S3 Intelligent-Tiering** per accessi imprevedibili, **S3 Lifecycle** verso Glacier Deep Archive per archivi, **EBS gp3** al posto di gp2, cancellare snapshot/volumi EBS orfani.
3. **Networking**: Eliminare il traffico S3/DynamoDB dal NAT Gateway usando **VPC Gateway Endpoints** (gratuiti); mettere **CloudFront** davanti a S3/ALB per ridurre Data Transfer Out e carico sull'origin; mantenere il traffico **nella stessa AZ** quando possibile per evitare costi cross-AZ (\$0.01/GB per direzione).
4. **Database**: **Aurora Serverless v2** o **DynamoDB On-Demand** per traffico sporadico; spegnere ambienti Dev/Test di notte con **Instance Scheduler** o EventBridge + Lambda.

---

## 4. AWS Well-Architected Framework (I 6 Pilastri)

1. **Operational Excellence**: Infrastructure as Code (CloudFormation/CDK), automazione, miglioramenti incrementali, game day.
2. **Security**: Principio del privilegio minimo, tracciabilità (CloudTrail), difesa in profondità, crittografia in transito e a riposo.
3. **Reliability**: Ripristino automatico da guasti, test delle procedure di recovery, scalabilità orizzontale, eliminare SPOF.
4. **Performance Efficiency**: Democratizzare tecnologie avanzate (servizi gestiti/serverless), andare globali in minuti (CloudFront/Global Tables), scegliere il servizio giusto per il workload.
5. **Cost Optimization**: Modello a consumo, misurare l'efficienza, eliminare risorse inutilizzate, usare servizi gestiti.
6. **Sustainability**: Ridurre l'impatto ambientale massimizzando l'utilizzo delle risorse (Graviton, rightsizing, Region con energia rinnovabile).

---

## 5. Approfondimento Tecnico: SQS Partial Batch Failure, EventBridge Rules & FinOps CLI

### 5.1 SQS + Lambda: Prevenire Riprocessamenti con `ReportBatchItemFailures`
Quando Lambda legge un batch di 10 messaggi da SQS e il 7° fallisce, per default Lambda fallisce **l'intero batch** facendo tornare visibili tutti i 10 messaggi. Abilitando **`--function-response-types ReportBatchItemFailures`** sull'Event Source Mapping, la funzione restituisce `{"batchItemFailures": [{"itemIdentifier": "<messageId>"}]}` e SQS rimette in coda **solo il messaggio fallito** (cruciale per evitare duplicati su SQS Standard e blocchi di coda su SQS FIFO).

### 5.2 Regola EventBridge JSON (Content-Based Filtering)
```json
{
  "source": ["com.ecommerce.orders"],
  "detail-type": ["OrderCreated"],
  "detail": {
    "amount": [{ "numeric": [">=", 1000] }],
    "country": ["IT", "DE", "FR"]
  }
}
```

### 5.3 Comandi AWS CLI v2 Essenziali (SQS, EventBridge, Budgets, Cost Explorer)
```bash
# 1. Event Source Mapping SQS -> Lambda con ReportBatchItemFailures e concorrenza massima controllata
aws lambda create-event-source-mapping \
  --function-name order-processor \
  --event-source-arn arn:aws:sqs:eu-west-1:111111111111:orders.fifo \
  --batch-size 10 \
  --function-response-types ReportBatchItemFailures \
  --scaling-config MaximumConcurrency=20

# 2. Query Cost Explorer via CLI (spesa mensile raggruppata per Servizio AWS)
aws ce get-cost-and-usage \
  --time-period Start=2026-11-01,End=2026-12-01 \
  --granularity MONTHLY \
  --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE

# 3. Verifica raccomandazioni di rightsizing EC2 da AWS Compute Optimizer
aws compute-optimizer get-ec2-instance-recommendations \
  --filters name=Finding,values=OVER_PROVISIONED
```
