# 99 — Deep Dive Tecnico, Matrici Decisionali e Playbook d'Esame (SOA-C02)

> Guida di riferimento avanzata ad altissima densità tecnica pensata per risolvere le domande più difficili, i casi di troubleshooting multi-servizio e gli edge-case dell'esame **AWS Certified SysOps Administrator — Associate (SOA-C02)**.

---

## 1. Architettura End-to-End dell'Osservabilità e Auto-Remediation

```text
 +------------------+     +------------------+     +-----------------------+
 | EC2 / ASG Fleet  |     | AWS Config Rules |     | GuardDuty / Inspector |
 | (CW Agent + SSM) |     | (Change/Periodic)|     | / AWS Health          |
 +--------+---------+     +--------+---------+     +-----------+-----------+
          |                        |                           |
          v                        |                           |
 +------------------+              |                           |
 | CloudWatch Logs  |              +-------------+-------------+
 | & Custom Metrics |                            |
 +--------+---------+                            v
          | (Metric Filter /            +--------------------+
          |  High-Res Metric)           | Amazon EventBridge |
          v                             | (Event Pattern)    |
 +------------------+                   +----+---------+-----+
 | CloudWatch Alarm |                        |         |
 | (o Composite)    |------------------------+         |
 +--------+---------+                                  |
          | (Azioni Dirette)                           v
          +--> EC2 Recover (System Check)     +------------------+
          +--> EC2 Reboot  (Instance Check)   | SSM Automation / |
          +--> ASG Scale   / SNS / OpsItem    | AWS Lambda       |
                                              +--------+---------+
                                                       |
                                                       v
                                              [Self-Healing / Audit]
                                              (Revoca SG, Quarantena,
                                               Snapshot EBS, Patching)
```

---

## 2. Matrici Decisionali "Quando Usare X vs Y" (Tutte le Coppie Critiche)

### 2.1 Systems Manager: Run Command vs State Manager vs Automation vs Patch Manager
| Caratteristica | **Run Command** | **State Manager** | **SSM Automation** | **Patch Manager** |
| :--- | :--- | :--- | :--- | :--- |
| **Scopo principale** | Esecuzione *ad-hoc* / one-shot di script su flotte EC2 | Mantenimento continuo dello stato desiderato (anti-drift OS) | Workflow/Runbook multi-step su **risorse AWS** (anche EC2 spente, S3, SG, RDS) | Patching OS/app basato su **Patch Baselines** e **Patch Groups** |
| **Richiede SSM Agent attivo?** | Sì | Sì | Solo per step `aws:runCommand`; **No** per API AWS | Sì |
| **Rate Control (`MaxConcurrency`/`MaxErrors`)** | Sì | Sì | Sì | Sì (via Maintenance Window) |
| **Caso tipico d'esame** | "Carica log su S3 durante Termination Lifecycle Hook" | "Assicura che il CloudWatch Agent sia sempre aggiornato ogni 24h" | "Auto-remediation AWS Config per chiudere porta 22 o fare AMI baking" | "Applica patch critiche approvate da 7 giorni ogni domenica 02:00" |

### 2.2 Sicurezza e Audit: CloudTrail vs AWS Config vs GuardDuty vs Inspector vs Security Hub
| Domanda d'Esame ("Chi / Cosa / Come?") | Servizio Esatto | Note / Edge-Case |
| :--- | :--- | :--- |
| **"CHI ha chiamato `DeleteBucket` ieri alle 14:20?"** | **AWS CloudTrail** | Management Events (90g gratis in Event History); per `s3:GetObject` servono **Data Events** |
| **"COM'ERA configurato il Security Group martedì scorso e se oggi è conforme?"** | **AWS Config** | Cronologia configurazioni (Configuration Timeline) + Rules + Auto-Remediation SSM |
| **"Un'istanza EC2 sta facendo crypto-mining o comunicando con un IP C2?"** | **Amazon GuardDuty** | Analisi ML di CloudTrail, VPC Flow Logs, DNS Logs, S3 Data Events, EBS Malware (zero agent!) |
| **"Quali pacchetti Linux/Windows o immagini ECR hanno vulnerabilità CVE note?"** | **Amazon Inspector** | Usa **SSM Agent** su EC2 + scansione continua ECR e Lambda + Network Reachability |
| **"Voglio un unico cruscotto multi-account con punteggio CIS / PCI-DSS"** | **AWS Security Hub** | Aggrega GuardDuty, Inspector, Macie, Config, IAM Access Analyzer |
| **"Quali bucket S3 o KMS key sono condivisi pubblicamente o con account esterni?"** | **IAM Access Analyzer** | Analisi matematica delle Resource Policies + generazione policy least-privilege da CloudTrail |

### 2.3 Rete: VPC Reachability Analyzer vs Flow Logs vs Traffic Mirroring vs Network Access Analyzer
| Strumento | Invia Traffico Live? | Livello di Analisi | Quando Sceglierlo all'Esame |
| :--- | :---: | :--- | :--- |
| **VPC Reachability Analyzer** | **No** (statico) | Control Plane (Route Table, SG, NACL, TGW, Endpoints) | "Trova quale SG/NACL/Rotta blocca EC2→RDS **senza generare pacchetti**" |
| **VPC Flow Logs** | Passivo (metadati L3/L4) | Header IP/Porta + `ACCEPT`/`REJECT` | "Diagnostica NACL stateless (`ACCEPT` in / `REJECT` out) o audit traffico storico" |
| **VPC Traffic Mirroring** | Sì (clona payload L2–L7) | Deep Packet Inspection (IDS/IPS) | "Ispeziona il **contenuto completo dei pacchetti** con Suricata/Zeek" |
| **VPC Network Access Analyzer** | **No** (statico) | Audit compliance percorsi di rete VPC | "Verifica che **nessuna** risorsa in subnet DB sia raggiungibile da un IGW" |

### 2.4 Ottimizzazione Costi & Governance FinOps
| Esigenza FinOps | Servizio Esatto | Dettaglio Chiave |
| :--- | :--- | :--- |
| Bloccare automaticamente il lancio di nuove EC2 se il budget supera il 100% | **AWS Budgets Actions** | Applica IAM Policy `Deny`, SCP o ferma istanze EC2/RDS |
| Rilevare automaticamente picchi imprevisti di spesa (es. loop Lambda) via ML | **AWS Cost Anomaly Detection** | Nessuna soglia statica da indovinare; alert giornalieri/immediati SNS |
| Rightsizing EC2/EBS/Lambda con utilizzo **RAM** incluso | **AWS Compute Optimizer** + **CW Unified Agent** | Senza CW Agent, Compute Optimizer non vede la RAM! |
| Visualizzare spesa per team/progetto e forecast a 12 mesi | **AWS Cost Explorer** + **Cost Allocation Tags** | I Cost Allocation Tags vanno **attivati manualmente** nella console Billing (e non sono retroattivi!) |
| Identificare EIP inutilizzati, EBS unattached, LB idle e Service Quotas > 80% | **AWS Trusted Advisor** | Controlli completi richiedono Business/Enterprise Support; per le quote integrare con **Service Quotas** |

---

## 3. Playbook di Troubleshooting Passo-Passo (Scenari ad Alta Frequenza)

### Playbook A — CloudFormation Bloccato (`UPDATE_ROLLBACK_FAILED` / `DELETE_FAILED`)
1. **Caso `DELETE_FAILED` su S3 Bucket**:
   - *Causa*: Il bucket contiene oggetti o versioni nascoste / Delete Markers.
   - *Fix*: Svuotare tutte le versioni (via S3 Empty / CLI `list-object-versions` + `delete-objects`), poi rilanciare `delete-stack`. In alternativa usare `--retain-resources <LogicalId>` al secondo tentativo di `delete-stack`.
2. **Caso `DELETE_FAILED` su Security Group o VPC**:
   - *Causa*: Esiste un ENI orfano (es. Lambda in VPC o risorsa creata fuori stack) che referenzia ancora il Security Group.
   - *Fix*: `aws ec2 describe-network-interfaces --filters Name=group-id,Values=<sg-id>`, rimuovere la dipendenza, ripetere `delete-stack`.
3. **Caso `UPDATE_ROLLBACK_FAILED`**:
   - *Causa*: Una risorsa è stata modificata o cancellata manualmente fuori da CloudFormation, quindi il rollback non riesce a ripristinarla allo stato precedente.
   - *Fix*: `aws cloudformation continue-update-rollback --stack-name <name> --resources-to-skip <LogicalResourceId>`.
4. **Caso `Export ... cannot be deleted as it is in use by ...`**:
   - *Causa*: Un altro stack importa quel valore tramite `Fn::ImportValue`.
   - *Fix*: Rimuovere prima l'import dallo stack consumer, poi aggiornare/eliminare lo stack esportatore.

### Playbook B — ALB Restituisce 502 / 503 / 504 in Produzione
```text
Errore ALB rilevato
  |
  +---> HTTP 503 (Service Unavailable)
  |       1. Controlla Target Group -> Registered Targets (tutti Unhealthy o 0 target?)
  |       2. Verifica Health Check Path (/health -> risponde 200 OK?), Porta e Timeout
  |       3. Verifica SG del Target: consente traffico dalla sorgente = SG dell'ALB?
  |       4. Verifica NACL della subnet dei Target (Inbound porta app + Outbound 1024-65535)
  |
  +---> HTTP 504 (Gateway Timeout)
  |       1. Backend lento > ALB Idle Timeout (default 60s) -> controlla TargetResponseTime
  |       2. Verifica se SG/NACL blocca silenziosamente (DROP) i pacchetti tra ALB e Target
  |       3. Fix: ottimizza query DB/app oppure aumenta ALB Idle Timeout (fino a 4000s)
  |
  +---> HTTP 502 (Bad Gateway)
          1. Risposta HTTP malformata o header > 16 KB dal backend
          2. Race condition Keep-Alive: imposta keepalive_timeout del backend > ALB Idle Timeout (es. 65s > 60s)
          3. Errore TLS/certificato se Target Group è HTTPS
```

### Playbook C — Storage & Compute Throttling (EC2 T3, EBS gp2, EFS, RDS)
1. **EC2 `t3.*` lenta dopo 2 ore di carico**:
   - Controlla `CPUCreditBalance` (sceso a 0) e `CPUSurplusCreditBalance`.
   - Soluzione immediata: `modify-instance-credit-specification` → `unlimited` (attenzione ai costi extra se il carico resta stabilmente sopra baseline!).
   - Soluzione strutturale: migra a istanza non-burstable (`m6i`, `c6i`, `r6i`).
2. **EBS `gp2` con latenza improvvisa**:
   - *Internals*: `gp2` fornisce 3 IOPS/GB (min 100 IOPS, max 16.000 IOPS) + bucket burst da 5,4 milioni di crediti I/O fino a 3.000 IOPS per volumi < 1 TB. Quando `BurstBalance` scende a 0, il volume crolla alla baseline!
   - *Fix zero-downtime*: `aws ec2 modify-volume --volume-type gp3` (3.000 IOPS e 125 MB/s di baseline **gratuiti** per qualsiasi dimensione, senza dipendere dal burst!).
3. **EFS lento con carico irregolare**:
   - *Internals*: In modalità *Bursting Throughput*, la banda dipende dalla dimensione memorizzata; file system piccoli esauriscono `BurstCreditBalance` rapidamente.
   - *Fix*: Passa a **Elastic Throughput** (scala automaticamente con il carico senza capacity planning) o **Provisioned Throughput**.
4. **RDS CPU al 100% / Connessioni esaurite**:
   - Controlla **RDS Performance Insights** (`DBLoad` vs vCPU, Top SQL, Wait Events) + **Enhanced Monitoring** (metriche OS a granularità 1s).
   - Se `DatabaseConnections` è saturo (es. da funzioni Lambda) → inserisci **RDS Proxy** (connection pooling + failover fino al 66% più veloce!).

---

## 4. Edge-Case e Numeri Magici da Ricordare Prima dell'Esame

| Servizio | Numero / Limite / Comportamento Critico |
| :--- | :--- |
| **CloudWatch Metrics Retention** | `<60s`: 3 ore \| `1 min`: 15 giorni \| `5 min`: 63 giorni \| `1 ora`: **15 mesi** |
| **CloudWatch Logs Retention** | Default: **Never Expire** (impostare retention esplicita per FinOps!) |
| **ASG Lifecycle Hook Timeout** | Default **3600s (1 ora)**, estendibile via `record-lifecycle-action-heartbeat` fino a 48 ore (o 100x heartbeat) |
| **RDS Automated Backups** | Retention **1–35 giorni** (`0` disabilita PITR e Read Replicas); log su S3 ogni **5 minuti** |
| **DynamoDB PITR** | Ultimi **35 giorni** con granularità al **secondo** (ripristina sempre in una **nuova tabella**) |
| **S3 Replication Time Control (RTC)** | SLA **99,99% entro 15 minuti**; non replica oggetti già esistenti (usa **S3 Batch Replication**) |
| **KMS Key Deletion** | Waiting period obbligatorio **7–30 giorni** (default 30); impossibile cancellare istantaneamente |
| **AWS Backup Vault Lock** | Compliance Mode diventa irrevocabile dopo il cooling-off period (`--changeable-for-days` **min 3 giorni**) |
| **EBS `modify-volume` Cooldown** | **6 ore** tra una modifica e la successiva sullo stesso volume |
| **ACM Certificati** | Rinnovo automatico solo per certificati **emessi da ACM** (con CNAME DNS mantenuto); i certificati **importati** richiedono monitoraggio su `DaysToExpiry` |
| **VPC Flow Logs** | Non catturano traffico verso `169.254.169.254` (IMDS), `169.254.169.123` (Amazon Time Sync), DNS Amazon `.2` e traffico DHCP |
| **Route 53 Alias vs CNAME** | Al **Zone Apex** (`esempio.it`) si può usare solo **Alias** (mai CNAME); Alias verso risorse AWS è gratuito |
| **CloudFront Invalidations** | Prime **1.000 path/mese gratuite**; wildcard `/*` conta come 1 singolo path |
