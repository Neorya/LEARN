# Lab 02 — Pipeline Serverless Event-Driven (S3 → SQS → Lambda → DynamoDB) su LocalStack

> **Obiettivo**: Costruire e testare interamente in locale (a **costo zero** tramite Docker + LocalStack) una pipeline disaccoppiata serverless che elabora file caricati su S3, gestisce i fallimenti con una Dead-Letter Queue (DLQ) e salva i metadati su DynamoDB.

---

## Architettura Target

```mermaid
flowchart LR
    S3[(S3 Bucket\nincoming-orders)] -->|Event Notification| SQS[SQS Queue\norders-queue]
    SQS -->|Event Source Mapping| L[AWS Lambda\norder-processor]
    SQS -.->|MaxReceiveCount=3| DLQ[SQS Dead-Letter Queue\norders-dlq]
    L --> DDB[(DynamoDB Table\nOrders)]
```

## Prerequisiti
- Docker attivo
- AWS CLI v2 installato (`aws --version`)

---

## Passo 1 — Avvio LocalStack

```bash
docker run -d --name localstack-saa \
  -p 4566:4566 \
  -e SERVICES=s3,sqs,lambda,dynamodb,iam \
  localstack/localstack:latest

# Esporta credenziali fittizie e alias per LocalStack
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=eu-west-1
alias awslocal='aws --endpoint-url=http://localhost:4566'
```

---

## Passo 2 — Creazione DynamoDB, SQS e Dead-Letter Queue (DLQ)

```bash
# 1. Crea tabella DynamoDB in modalità PAY_PER_REQUEST (On-Demand)
awslocal dynamodb create-table \
  --table-name Orders \
  --attribute-definitions AttributeName=OrderId,AttributeType=S \
  --key-schema AttributeName=OrderId,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST

# 2. Crea la Dead-Letter Queue (DLQ)
DLQ_URL=$(awslocal sqs create-queue --queue-name orders-dlq --query QueueUrl --output text)
DLQ_ARN=$(awslocal sqs get-queue-attributes --queue-url "$DLQ_URL" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)

# 3. Crea la coda principale con RedrivePolicy verso la DLQ (max 3 tentativi) e Long Polling (20s)
QUEUE_URL=$(awslocal sqs create-queue --queue-name orders-queue \
  --attributes "{
    \"ReceiveMessageWaitTimeSeconds\": \"20\",
    \"VisibilityTimeout\": \"60\",
    \"RedrivePolicy\": \"{\\\"deadLetterTargetArn\\\":\\\"$DLQ_ARN\\\",\\\"maxReceiveCount\\\":\\\"3\\\"}\"
  }" --query QueueUrl --output text)

QUEUE_ARN=$(awslocal sqs get-queue-attributes --queue-url "$QUEUE_URL" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)

echo "Queue ARN: $QUEUE_ARN"
```

---

## Passo 3 — Creazione Bucket S3 con Event Notification verso SQS

```bash
# Crea il bucket S3
awslocal s3 mb s3://incoming-orders-bucket

# Configura notifica ObjectCreated -> SQS
cat <<EOF > notification.json
{
  "QueueConfigurations": [
    {
      "QueueArn": "$QUEUE_ARN",
      "Events": ["s3:ObjectCreated:*"]
    }
  ]
}
EOF

awslocal s3api put-bucket-notification-configuration \
  --bucket incoming-orders-bucket \
  --notification-configuration file://notification.json
```

---

## Passo 4 — Funzione AWS Lambda + Event Source Mapping

Crea il file `handler.py`:

```python
import json, os, boto3, uuid
from datetime import datetime

dynamodb = boto3.resource("dynamodb", endpoint_url=os.environ.get("AWS_ENDPOINT_URL"))
table = dynamodb.Table("Orders")

def lambda_handler(event, context):
    for record in event["Records"]:
        body = json.loads(record["body"])
        for s3_rec in body.get("Records", []):
            key = s3_rec["s3"]["object"]["key"]
            table.put_item(Item={
                "OrderId": str(uuid.uuid4()),
                "FileName": key,
                "ProcessedAt": datetime.utcnow().isoformat()
            })
            print(f"Ordine salvato su DynamoDB per file: {key}")
    return {"statusCode": 200}
```

Impacchetta e deploya la Lambda:

```bash
zip function.zip handler.py

awslocal lambda create-function \
  --function-name order-processor \
  --runtime python3.11 \
  --handler handler.lambda_handler \
  --role arn:aws:iam::000000000000:role/lambda-exec-role \
  --zip-file fileb://function.zip \
  --environment "Variables={AWS_ENDPOINT_URL=http://localhost.localstack.cloud:4566}"

# Collega SQS come Event Source Mapping per Lambda
awslocal lambda create-event-source-mapping \
  --function-name order-processor \
  --event-source-arn "$QUEUE_ARN" \
  --batch-size 5
```

---

## Passo 5 — Test End-to-End e Cleanup

```bash
# Carica un ordine di test su S3
echo '{"item":"laptop","qty":2}' > order_001.json
awslocal s3 cp order_001.json s3://incoming-orders-bucket/order_001.json

# Attendi 3 secondi e verifica il record su DynamoDB
sleep 3
awslocal dynamodb scan --table-name Orders

# Pulizia container LocalStack
docker rm -f localstack-saa
```

## Concetti d'Esame Consolidati
- **Long Polling (`ReceiveMessageWaitTimeSeconds=20`)**: riduce le chiamate vuote e abbatte i costi SQS.
- **Visibility Timeout (60s)**: deve essere sempre **almeno 6 volte** il timeout della funzione Lambda per evitare elaborazioni duplicate.
- **DLQ (`RedrivePolicy`)**: isola i *poison pill messages* senza bloccare la pipeline principale.
