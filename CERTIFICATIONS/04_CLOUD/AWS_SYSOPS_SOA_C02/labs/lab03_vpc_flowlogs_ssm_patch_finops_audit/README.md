# Lab 03 — Troubleshooting Operativo Avanzato: VPC Flow Logs, CloudWatch Agent, SSM Automation & Audit IAM/FinOps

> **Obiettivo**: Eseguire un'esercitazione pratica riproducibile al 100% in locale (usando `/tmp/soa_lab03/`) e opzionalmente su AWS Sandbox/LocalStack che simula 4 compiti reali da **AWS SysOps Administrator (SOA-C02)**:
> 1. **Diagnosi di rete su VPC Flow Logs** (identificazione di una NACL stateless mal configurata e di un port-scan anomalo).
> 2. **Validazione della configurazione del CloudWatch Unified Agent** (verifica metriche RAM/Disco + `aggregation_dimensions` per ASG).
> 3. **Audit di sicurezza di una S3 Bucket Policy + KMS Cross-Account** e preparazione di un runbook **SSM Automation** di quarantena.
> 4. **Audit FinOps/Performance** su un inventario JSON di volumi EBS (`gp2` → `gp3`) e istanze `t3` in sofferenza di `CPUCreditBalance`.

---

## Prerequisiti
- Linux / macOS con `bash`, `awk`, `python3` e `jq` (verifica con `which jq python3 awk`).
- Opzionale: AWS CLI v2 per applicare i comandi finali in un account sandbox reale.

---

## Passo 1 — Generare il Workspace e i Dataset Realistici in `/tmp/soa_lab03/`

Esegui questo blocco per creare la directory di lavoro e tutti i file di input realistici (VPC Flow Logs v2, config CloudWatch Agent, Bucket Policy S3, inventario EC2/EBS):

```bash
mkdir -p /tmp/soa_lab03

# 1. Dataset VPC Flow Logs (version 2) con 3 pattern: traffico sano, NACL stateless rotta, port scan
cat << 'EOF' > /tmp/soa_lab03/vpc_flow_logs.log
version account-id interface-id srcaddr dstaddr srcport dstport protocol packets bytes start end action log-status
2 111122223333 eni-0web00001 198.51.100.10 10.0.1.20 51200 443 6 14 2100 1733240000 1733240060 ACCEPT OK
2 111122223333 eni-0web00001 10.0.1.20 198.51.100.10 443 51200 6 5 320 1733240000 1733240060 REJECT OK
2 111122223333 eni-0web00001 198.51.100.25 10.0.1.20 54891 443 6 10 1500 1733240005 1733240065 ACCEPT OK
2 111122223333 eni-0web00001 10.0.1.20 198.51.100.25 443 54891 6 4 240 1733240005 1733240065 REJECT OK
2 111122223333 eni-0db000002 10.0.1.20 10.0.2.50 48122 5432 6 30 9600 1733240010 1733240070 ACCEPT OK
2 111122223333 eni-0db000002 10.0.2.50 10.0.1.20 5432 48122 6 28 18400 1733240010 1733240070 ACCEPT OK
2 111122223333 eni-0web00001 203.0.113.99 10.0.1.20 40001 22 6 2 120 1733240020 1733240080 REJECT OK
2 111122223333 eni-0web00001 203.0.113.99 10.0.1.20 40002 3389 6 2 120 1733240021 1733240081 REJECT OK
2 111122223333 eni-0web00001 203.0.113.99 10.0.1.20 40003 3306 6 2 120 1733240022 1733240082 REJECT OK
2 111122223333 eni-0web00001 10.0.1.20 169.254.169.254 55000 80 6 0 0 1733240030 1733240090 - NODATA
EOF

# 2. File di configurazione CloudWatch Unified Agent con errore intenzionale (manca aggregation_dimensions ASG)
cat << 'EOF' > /tmp/soa_lab03/cwagent_broken.json
{
  "agent": { "metrics_collection_interval": 60 },
  "metrics": {
    "namespace": "CWAgent",
    "append_dimensions": {
      "InstanceId": "${aws:InstanceId}"
    },
    "metrics_collected": {
      "mem": { "measurement": ["mem_used_percent"] },
      "disk": { "measurement": ["disk_used_percent"], "resources": ["/"] }
    }
  }
}
EOF

# 3. Bucket Policy S3 da sottoporre ad audit (manca Deny su aws:SecureTransport=false!)
cat << 'EOF' > /tmp/soa_lab03/bucket_policy_audit.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowAccountBRead",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::222233334444:role/AnalyticsReader" },
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::prod-finance-data/*"
    }
  ]
}
EOF

# 4. Inventario FinOps/Performance simulato (EC2 T3 + EBS gp2)
cat << 'EOF' > /tmp/soa_lab03/fleet_metrics.json
{
  "ec2_instances": [
    {"id": "i-0a111", "type": "t3.large", "credit_mode": "standard", "cpu_credit_balance": 0.4, "avg_cpu": 31.2},
    {"id": "i-0b222", "type": "m6i.large", "credit_mode": "n/a", "cpu_credit_balance": null, "avg_cpu": 12.5},
    {"id": "i-0c333", "type": "t3.medium", "credit_mode": "standard", "cpu_credit_balance": 210.0, "avg_cpu": 8.0}
  ],
  "ebs_volumes": [
    {"id": "vol-0111", "type": "gp2", "size_gb": 100, "burst_balance": 2.0, "queue_length": 18.4, "state": "in-use"},
    {"id": "vol-0222", "type": "gp3", "size_gb": 200, "burst_balance": null, "queue_length": 0.4, "state": "in-use"},
    {"id": "vol-0333", "type": "gp2", "size_gb": 500, "burst_balance": 100.0, "queue_length": 0.0, "state": "available"}
  ]
}
EOF
```

---

## Passo 2 — Diagnosi Rete su VPC Flow Logs (Trova la NACL Stateless Rotta)

Analizza `/tmp/soa_lab03/vpc_flow_logs.log` per isolare tutte le connessioni `REJECT` e individuare il pattern classico di NACL stateless (porta sorgente `443` verso porte effimere `1024-65535`):

```bash
# 1. Estrai tutti i flussi REJECT con sorgente, destinazione, porte e action
awk 'NR>1 && $13=="REJECT" {printf "ENI=%s SRC=%s:%s -> DST=%s:%s ACTION=%s\n", $3, $4, $6, $5, $7, $13}' \
  /tmp/soa_lab03/vpc_flow_logs.log

# 2. Identifica automaticamente risposte bloccate verso porte effimere (>= 1024) da porta sorgente 443
awk 'NR>1 && $13=="REJECT" && $6==443 && $7>=1024 {print "NACL_EPHEMERAL_BLOCK ->", $3, $4 ":" $6, "->", $5 ":" $7}' \
  /tmp/soa_lab03/vpc_flow_logs.log

# 3. Comando AWS CLI reale per correggere la NACL aggiungendo Outbound ALLOW 1024-65535 (esempio)
echo 'aws ec2 create-network-acl-entry --network-acl-id acl-0123456789abcdef0 --egress --rule-number 110 --protocol 6 --port-range From=1024,To=65535 --cidr-block 0.0.0.0/0 --rule-action allow'
```

**Cosa hai scoperto**:
- `eni-0web00001` riceve `ACCEPT` su TCP `443` da `198.51.100.10` e `198.51.100.25`, ma il traffico di ritorno verso le porte effimere `51200` e `54891` è `REJECT` → **manca la regola Outbound porte effimere nella NACL**.
- `203.0.113.99` esegue un port-scan su `22`, `3389`, `3306` → bloccato correttamente (`REJECT`), utile come segnale per **GuardDuty**.

---

## Passo 3 — Correggere la Configurazione del CloudWatch Agent per ASG Scaling

In `cwagent_broken.json`, la metrica `mem_used_percent` viene pubblicata solo con dimensione `InstanceId`. Per scalare un Auto Scaling Group sulla media della RAM, crea la versione corretta `/tmp/soa_lab03/cwagent_fixed.json` con `AutoScalingGroupName` in `append_dimensions` e `aggregation_dimensions`, quindi validala:

```bash
jq '.metrics.append_dimensions.AutoScalingGroupName = "${aws:AutoScalingGroupName}"
    | .metrics.aggregation_dimensions = [["AutoScalingGroupName"], ["InstanceId"]]' \
  /tmp/soa_lab03/cwagent_broken.json > /tmp/soa_lab03/cwagent_fixed.json

# Verifica che aggregation_dimensions includa AutoScalingGroupName
jq '.metrics.aggregation_dimensions' /tmp/soa_lab03/cwagent_fixed.json

# Comando AWS CLI reale per caricare la config in SSM Parameter Store
echo 'aws ssm put-parameter --name "AmazonCloudWatch-linux-prod" --type String --value file:///tmp/soa_lab03/cwagent_fixed.json --overwrite'
```

---

## Passo 4 — Audit Automatico Sicurezza S3 + FinOps / Performance

Esegui uno script Python di audit che controlla:
1. Se la Bucket Policy applica il `Deny` su `aws:SecureTransport: false` (HTTPS obbligatorio).
2. Quali istanze `t3` hanno `cpu_credit_balance < 10` (throttling imminente).
3. Quali volumi EBS `gp2` hanno `burst_balance < 20` (candidati a migrazione `gp3`) o sono `available` (unattached → spreco FinOps!).

```bash
python3 - << 'PY'
import json

with open('/tmp/soa_lab03/bucket_policy_audit.json') as f:
    policy = json.load(f)

has_https_deny = any(
    s.get('Effect') == 'Deny' and s.get('Condition', {}).get('Bool', {}).get('aws:SecureTransport') == 'false'
    for s in policy.get('Statement', [])
)
print(f"[SECURITY] S3 Enforce HTTPS (Deny SecureTransport=false): {'PASS' if has_https_deny else 'FAIL -> Aggiungere Deny statement!'}")

with open('/tmp/soa_lab03/fleet_metrics.json') as f:
    fleet = json.load(f)

for inst in fleet['ec2_instances']:
    if inst['credit_mode'] == 'standard' and inst['cpu_credit_balance'] < 10:
        print(f"[PERF] {inst['id']} ({inst['type']}): CPUCreditBalance={inst['cpu_credit_balance']} -> Abilitare T3 Unlimited o migrare a m6i/c6i!")

for vol in fleet['ebs_volumes']:
    if vol['state'] == 'available':
        print(f"[FINOPS] {vol['id']} ({vol['size_gb']}GB {vol['type']}): Volume UNATTACHED -> Creare snapshot e cancellare per risparmiare!")
    elif vol['type'] == 'gp2' and vol['burst_balance'] is not None and vol['burst_balance'] < 20:
        print(f"[PERF] {vol['id']} ({vol['size_gb']}GB gp2): BurstBalance={vol['burst_balance']}%, Queue={vol['queue_length']} -> Migrare online a gp3!")
PY
```

---

## Passo 5 — Checklist di Verifica e Pulizia

Verifica che tutti i punti siano stati completati con successo:
- [ ] I file di dataset sono stati generati in `/tmp/soa_lab03/` (`vpc_flow_logs.log`, `cwagent_broken.json`, `bucket_policy_audit.json`, `fleet_metrics.json`).
- [ ] L'analisi `awk` ha segnalato esattamente 2 righe `NACL_EPHEMERAL_BLOCK` su `eni-0web00001` verso porte `51200` e `54891`.
- [ ] Il file `/tmp/soa_lab03/cwagent_fixed.json` è JSON valido e contiene `["AutoScalingGroupName"]` in `aggregation_dimensions`.
- [ ] Lo script di audit ha segnalato:
  - `[SECURITY] FAIL` per assenza di `Deny` su `aws:SecureTransport=false`.
  - `[PERF]` su `i-0a111` (`CPUCreditBalance=0.4`).
  - `[PERF]` su `vol-0111` (`gp2`, `BurstBalance=2.0%`) e `[FINOPS]` su `vol-0333` (`UNATTACHED`).

Pulizia finale:
```bash
rm -rf /tmp/soa_lab03
```
