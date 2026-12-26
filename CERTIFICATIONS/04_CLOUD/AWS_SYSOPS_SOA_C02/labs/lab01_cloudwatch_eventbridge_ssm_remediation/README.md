# Lab 01 — Auto-Remediation End-to-End: CloudWatch Alarm → EventBridge → Lambda/SSM

> **Obiettivo**: Implementare una pipeline di auto-remediation operativa (Dominio 1 — 20% di SOA-C02) usando **LocalStack** o un account AWS sandbox: un CloudWatch Metric Filter rileva picchi di errori nei log applicativi, fa scattare un CloudWatch Alarm e una regola EventBridge esegue una remediation automatica.

---

## Flusso di Remediation

```mermaid
flowchart LR
    Log[CloudWatch Log Group\n/app/prod/nginx] -->|Metric Filter\nHTTP 500| CW[CloudWatch Alarm\nHigh500Errors]
    CW -->|State Change: ALARM| EB[Amazon EventBridge\nRule]
    EB --> L[Lambda Remediation\nRestart/Quarantine + Notify]
    L --> SNS[SNS Topic\nSysOps-Alerts]
```

## Prerequisiti
- Docker + AWS CLI v2
- LocalStack avviato con `logs,cloudwatch,events,lambda,sns,iam`:
```bash
docker run -d --name localstack-soa -p 4566:4566 \
  -e SERVICES=logs,cloudwatch,events,lambda,sns,iam \
  localstack/localstack:latest

export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=eu-west-1
alias awslocal='aws --endpoint-url=http://localhost:4566'
```

---

## Passo 1 — Creare Log Group e Metric Filter per Errori HTTP 500

```bash
# 1. Crea il Log Group con retention di 30 giorni (best practice FinOps!)
awslocal logs create-log-group --log-group-name /app/prod/nginx
awslocal logs put-retention-policy --log-group-name /app/prod/nginx --retention-in-days 30
awslocal logs create-log-stream --log-group-name /app/prod/nginx --log-stream-name web-01

# 2. Crea il Metric Filter che trasforma ogni riga "HTTP 500" in una Custom Metric
awslocal logs put-metric-filter \
  --log-group-name /app/prod/nginx \
  --filter-name Http500Count \
  --filter-pattern '"HTTP 500"' \
  --metric-transformations \
    metricName=Http500Errors,metricNamespace=ProdApp/Web,metricValue=1,defaultValue=0
```

---

## Passo 2 — Creare SNS Topic e CloudWatch Alarm

```bash
# Crea SNS Topic per le notifiche Ops
SNS_ARN=$(awslocal sns create-topic --name SysOps-Alerts --query TopicArn --output text)

# Crea CloudWatch Alarm (scatta se >= 3 errori in 1 minuto)
awslocal cloudwatch put-metric-alarm \
  --alarm-name High500ErrorsAlarm \
  --metric-name Http500Errors \
  --namespace ProdApp/Web \
  --statistic Sum \
  --period 60 \
  --evaluation-periods 1 \
  --threshold 3 \
  --comparison-operator GreaterThanOrEqualToThreshold \
  --treat-missing-data notBreaching \
  --alarm-actions "$SNS_ARN"
```

---

## Passo 3 — Regola EventBridge su Cambio Stato CloudWatch Alarm

```bash
# Regola EventBridge che intercetta il passaggio in stato ALARM
awslocal events put-rule \
  --name AutoRemediate-High500 \
  --event-pattern '{
    "source": ["aws.cloudwatch"],
    "detail-type": ["CloudWatch Alarm State Change"],
    "detail": {
      "alarmName": ["High500ErrorsAlarm"],
      "state": { "value": ["ALARM"] }
    }
  }'

# Verifica la regola creata
awslocal events list-rules
```

---

## Passo 4 — Simulare l'Incidente e Verificare l'Allarme

```bash
TS=$(date +%s000)
awslocal logs put-log-events \
  --log-group-name /app/prod/nginx \
  --log-stream-name web-01 \
  --log-events \
    timestamp=$TS,message="ERROR HTTP 500 upstream timeout" \
    timestamp=$((TS+1000)),message="ERROR HTTP 500 db connection refused" \
    timestamp=$((TS+2000)),message="ERROR HTTP 500 internal error"

# Forza la verifica dello stato dell'allarme (o attendi 60s)
awslocal cloudwatch set-alarm-state \
  --alarm-name High500ErrorsAlarm \
  --state-value ALARM \
  --state-reason "Simulazione picco HTTP 500"

awslocal cloudwatch describe-alarms --alarm-names High500ErrorsAlarm \
  --query "MetricAlarms[].{Name:AlarmName,State:StateValue,Reason:StateReason}"

# Cleanup
docker rm -f localstack-soa
```

## Concetti d'Esame Consolidati
- `--treat-missing-data notBreaching`: fondamentale per metriche di errore sporadiche, evita falsi allarmi quando non ci sono log.
- **Log Retention Policy**: i Log Group hanno retention *Never Expire* di default; impostarla (es. 30 giorni) è una domanda classica di Cost Optimization.
