# Capitolo 01 — Monitoring, Logging e Remediation Automatica

> **Dominio coperto**: Dominio 1 – *Monitoring, Logging, and Remediation* (**20%** — il dominio più pesante di SOA-C02).

---

## 1. Amazon CloudWatch: Metriche Standard vs Unified Agent

Per default, AWS raccoglie metriche **a livello hypervisor** ogni 5 minuti (*Basic Monitoring*, gratuito) o ogni 1 minuto (*Detailed Monitoring*, a pagamento): `CPUUtilization`, `NetworkIn/Out`, `DiskReadOps/WriteOps`, `StatusCheckFailed`.

> **Regola d'oro SysOps**: CloudWatch **NON** raccoglie di default **utilizzo RAM (Memoria)**, **spazio libero su disco (Disk Space)** o **Swap**! Per raccogliere queste metriche a livello di sistema operativo (e inviare log applicativi da `/var/log/*`), devi installare e configurare il **CloudWatch Unified Agent** sull'istanza EC2 e associarle un **IAM Role** con la policy `CloudWatchAgentServerPolicy`.

### Risoluzione delle Metriche Custom
- **Standard Resolution**: 1 minuto (60s).
- **High Resolution**: fino a **1 secondo** (`StorageResolution = 1`). Utile per picchi brevissimi su microservizi/trading.
- **Retention**:
  - < 60s: 3 ore
  - 1 minuto: 15 giorni
  - 5 minuti: 63 giorni
  - 1 ora: **15 mesi**

### CloudWatch Alarms e Stati
Un allarme può assumere 3 stati: `OK`, `ALARM`, `INSUFFICIENT_DATA`.
- **Azioni dirette di un CloudWatch Alarm**:
  1. Notifica **SNS** (email, SMS, Lambda, PagerDuty)
  2. Azione **Auto Scaling** (scale-out / scale-in)
  3. Azione **EC2**: `Stop`, `Terminate`, `Reboot`, **`Recover`** (sposta l'istanza su un nuovo host fisico mantenendo stesso Instance ID, IP privato, Elastic IP e volumi EBS quando `StatusCheckFailed_System` = 1!).
  4. Creazione **SSM OpsItem** o **Incident Manager**.
- **Composite Alarms**: Combinano lo stato di più allarmi tramite logica booleana (`AND`, `OR`, `NOT`) per ridurre l'*alarm fatigue* (es. allerta solo se `CPU > 85% AND Disk > 90%`).
- **Missing Data Treatment**: `missing`, `notBreaching` (utile per metriche sporadiche come errori Lambda), `breaching`, `ignore`.

---

## 2. CloudWatch Logs: Metric Filters, Subscription Filters e Logs Insights

| Funzionalità | Scopo Operativo |
| :--- | :--- |
| **Metric Filters** | Scansionano in tempo reale un Log Group (es. cercando `"ERROR"` o `HTTP 500`) e generano una **Custom Metric** su cui impostare un CloudWatch Alarm. |
| **Subscription Filters** | Inviano log in streaming real-time verso **Lambda**, **Kinesis Data Streams**, **Data Firehose** o **OpenSearch** (anche cross-account). |
| **CloudWatch Logs Insights** | Motore di query interattivo ad alte prestazioni su Log Groups (es. `fields @timestamp, @message | filter @message like /ERROR/ | stats count() by bin(5m)`). |
| **Log Retention** | Default: *Never Expire*. Impostare sempre una retention (es. 30/90 giorni) o esportare su S3 Glacier per ridurre i costi! |

---

## 3. Remediation Automatica Event-Driven

Uno dei pattern più testati in SOA-C02 è la **remediation automatica senza intervento umano** (*self-healing*).

```mermaid
flowchart LR
    Src[Sorgente Evento\nCloudWatch Alarm / Config /\nGuardDuty / EC2 State Change] --> EB[Amazon EventBridge\nRule Matching JSON]
    EB --> T1[SSM Automation\nRunbook Gestito]
    EB --> T2[AWS Lambda\nLogica Custom]
    EB --> T3[SNS Topic\nNotifica Team Ops]
    T1 --> Fix[Ripristino Risorsa\nEs. Stop/Recover EC2,\nRevoca SG, Patch]
```

### Scenari Tipici di Remediation all'Esame

| Problema Rilevato | Rilevamento | Remediation Consigliata (Minimo Sforzo) |
| :--- | :--- | :--- |
| Istanza EC2 fallisce `StatusCheckFailed_System` (guasto host hardware) | CloudWatch Alarm | Azione EC2 **`Recover`** direttamente sull'allarme |
| Istanza EC2 fallisce `StatusCheckFailed_Instance` (OS bloccato) | CloudWatch Alarm | Azione EC2 **`Reboot`** (o sostituzione via ASG) |
| Security Group modificato con porta 22 aperta a `0.0.0.0/0` | **AWS Config** (`restricted-ssh`) | **AWS Config Auto-Remediation** con documento SSM `AWS-DisableIncomingSSHOnPort22` |
| Bucket S3 reso pubblico | AWS Config (`s3-bucket-public-read-prohibited`) | Config Auto-Remediation con SSM `AWS-DisableS3BucketPublicReadWrite` |
| GuardDuty rileva istanza EC2 compromessa (crypto-mining/C2) | **GuardDuty** → **EventBridge** | Lambda o SSM Automation che sostituisce il Security Group con uno di quarantena + crea EBS Snapshot forense |
| Manutenzione programmata / ritiro hardware EC2 | **AWS Health** → **EventBridge** | Notifica SNS + trigger SSM Automation per Stop/Start controllato |

---

## 4. Osservabilità Avanzata: X-Ray, CloudTrail e AWS Health

- **AWS X-Ray**: Distributed tracing end-to-end per microservizi, API Gateway, Lambda, ECS ed EC2 (richiede X-Ray Daemon / ADOT). Genera una **Service Map** per individuare colli di bottiglia di latenza tra microservizi e query DB lente.
- **AWS Health Dashboard (Personal Health Dashboard)**: Mostra eventi di manutenzione, degrado servizi e ritiro istanze specifici del *tuo* account; integrabile con EventBridge per alert automatici.
- **CloudWatch Synthetics (Canaries)**: Script Node.js/Python eseguiti periodicamente per simulare il percorso utente (controllo endpoint HTTP, login, checkout, certificati in scadenza) 24/7.
- **CloudWatch Contributor Insights**: Identifica i "Top-N" contributor che impattano le prestazioni (es. gli IP che generano più 5xx su ALB o le partition key più calde su DynamoDB).

---

## 5. Trappole d'Esame Frequenti (Dominio 1)

1. **RAM e Disco non visibili in CloudWatch**: Non cercare una metrica nativa EC2 per memoria o disco. La risposta corretta richiede sempre l'installazione del **CloudWatch Unified Agent** + ruolo IAM con `CloudWatchAgentServerPolicy`.
2. **System Status Check vs Instance Status Check**:
   - `StatusCheckFailed_System` = problema sull'hardware AWS → **Stop & Start** (migra su nuovo host fisico) o azione CloudWatch **EC2 Recover**.
   - `StatusCheckFailed_Instance` = problema software/OS dentro la VM → **Reboot** o ispezione console/system log.
3. **Analisi log in tempo reale vs query ad-hoc**: Per contare occorrenze di `"502 Bad Gateway"` e far scattare un allarme automatico → **CloudWatch Metric Filter + Alarm**. Per investigare un incidente passato su 5 Log Groups → **CloudWatch Logs Insights**.
4. **SSM Parameter Store per configurazione agente**: In grandi flotte EC2, salva il file JSON di configurazione del CloudWatch Agent in **SSM Parameter Store** e distribuiscilo tramite **SSM Run Command** (`AmazonCloudWatch-ManageAgent`).

---

## 6. Configurazione Completa del CloudWatch Unified Agent (`amazon-cloudwatch-agent.json`)

Uno degli argomenti più pratici in SOA-C02 è la struttura del file di configurazione dell'agente (salvato tipicamente in `/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json` oppure in SSM Parameter Store sotto il nome `AmazonCloudWatch-linux-prod`).

```json
{
  "agent": {
    "metrics_collection_interval": 60,
    "run_as_user": "cwagent",
    "omit_hostname": false
  },
  "metrics": {
    "namespace": "CWAgent",
    "append_dimensions": {
      "AutoScalingGroupName": "${aws:AutoScalingGroupName}",
      "InstanceId": "${aws:InstanceId}",
      "InstanceType": "${aws:InstanceType}"
    },
    "aggregation_dimensions": [
      ["AutoScalingGroupName"],
      ["InstanceId"]
    ],
    "metrics_collected": {
      "mem": {
        "measurement": [
          "mem_used_percent",
          "mem_available_percent"
        ],
        "metrics_collection_interval": 60
      },
      "disk": {
        "measurement": [
          "disk_used_percent",
          "disk_inodes_free"
        ],
        "resources": [
          "/",
          "/var"
        ],
        "ignore_file_system_types": [
          "sysfs",
          "devtmpfs",
          "tmpfs"
        ]
      },
      "swap": {
        "measurement": [
          "swap_used_percent"
        ]
      }
    }
  },
  "logs": {
    "logs_collected": {
      "files": {
        "collect_list": [
          {
            "file_path": "/var/log/nginx/error.log",
            "log_group_name": "/prod/web/nginx-error",
            "log_stream_name": "{instance_id}",
            "retention_in_days": 30
          }
        ]
      }
    }
  }
}
```

> **Dettaglio d'Esame su `aggregation_dimensions`**: Senza `["AutoScalingGroupName"]` in `aggregation_dimensions`, le metriche RAM/Disco sono pubblicate solo per singola `InstanceId` e **non possono guidare una Scaling Policy aggregata dell'ASG**!

---

## 7. Comandi AWS CLI Essenziali (Monitoring, Logs e Remediation)

```bash
# 1. Distribuire e avviare il CloudWatch Agent su tutte le EC2 taggate Env=Prod tramite SSM Run Command
aws ssm send-command \
  --document-name "AmazonCloudWatch-ManageAgent" \
  --targets "Key=tag:Env,Values=Prod" \
  --parameters 'action=configure,mode=ec2,optionalConfigurationSource=ssm,optionalConfigurationLocation=AmazonCloudWatch-linux-prod,optionalRestart=yes' \
  --max-concurrency "20%" \
  --max-errors "5%"

# 2. Creare un CloudWatch Alarm con azione EC2 Recover su StatusCheckFailed_System
aws cloudwatch put-metric-alarm \
  --alarm-name "EC2-SystemCheck-Recover-i-0123456789abcdef0" \
  --namespace "AWS/EC2" \
  --metric-name "StatusCheckFailed_System" \
  --dimensions Name=InstanceId,Value=i-0123456789abcdef0 \
  --statistic Maximum \
  --period 60 \
  --evaluation-periods 2 \
  --datapoints-to-alarm 2 \
  --threshold 1 \
  --comparison-operator GreaterThanOrEqualToThreshold \
  --alarm-actions "arn:aws:automate:eu-west-1:ec2:recover" "arn:aws:sns:eu-west-1:111122223333:OpsAlerts"

# 3. Creare un Composite Alarm (riduce alarm fatigue: scatta solo se entrambi sono in ALARM)
aws cloudwatch put-composite-alarm \
  --alarm-name "Prod-Critical-CPU-And-RAM" \
  --alarm-rule 'ALARM("High-CPU-Alarm") AND ALARM("High-RAM-Alarm")' \
  --alarm-actions "arn:aws:sns:eu-west-1:111122223333:PagerDuty-Critical"

# 4. Avviare una query CloudWatch Logs Insights e leggerne i risultati
QUERY_ID=$(aws logs start-query \
  --log-group-name "/prod/web/nginx-error" \
  --start-time $(date -d '1 hour ago' +%s) \
  --end-time $(date +%s) \
  --query-string 'fields @timestamp, @message | filter @message like /502|503|504/ | stats count() as errors by bin(5m) | sort errors desc' \
  --query 'queryId' --output text)

aws logs get-query-results --query-id "$QUERY_ID"

# 5. Pubblicare una metrica custom High-Resolution (1 secondo)
aws cloudwatch put-metric-data \
  --namespace "TradingApp/Latency" \
  --metric-name "OrderExecutionMs" \
  --value 42.5 \
  --unit Milliseconds \
  --storage-resolution 1
```

---

## 8. Matrice Decisionale: Quale Strumento di Log/Metriche Scegliere?

| Requisito | Strumento Corretto | Perché NON gli altri |
| :--- | :--- | :--- |
| Contare occorrenze di `"OutOfMemory"` e far scattare un allarme entro 1 minuto | **CloudWatch Metric Filter + Alarm** | Logs Insights è on-demand (non genera allarmi nativi); Athena è batch su S3 |
| Inviare log in tempo reale a OpenSearch o SIEM esterno (Splunk/Datadog) | **CloudWatch Subscription Filter** (→ Firehose/Lambda) | Metric Filter estrae solo numeri, non spedisce il payload dei log |
| Analisi ad-hoc di un incidente su 10 Log Groups degli ultimi 3 giorni | **CloudWatch Logs Insights** | Più veloce e serverless rispetto a esportare su S3 + Athena |
| Analisi SQL storica a basso costo su anni di log archiviati | **Export su S3 + Amazon Athena** | Mantenere anni di log in CloudWatch Logs è molto costoso |
| Monitorare un endpoint HTTPS esterno (checkout) ogni 5 min con screenshot | **CloudWatch Synthetics (Canaries)** | Route 53 Health Check non esegue flussi multi-step né cattura DOM/screenshot |
| Trovare i Top 10 IP che generano errori 4xx/5xx su ALB o API Gateway | **CloudWatch Contributor Insights** | Identifica nativamente i top-N contributor senza query manuali |
