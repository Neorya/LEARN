# Capitolo 05 — Networking Troubleshooting, Content Delivery e Cost/Performance Optimization

> **Domini coperti**: Dominio 5 – *Networking and Content Delivery* (**18%**) e Dominio 6 – *Cost and Performance Optimization* (**12%**).

---

## 1. Troubleshooting Sistematico di Rete su AWS

Quando un'applicazione in VPC non riesce a comunicare, un SysOps Administrator segue un metodo diagnostico strutturato.

### Strumenti Diagnostici Chiave
1. **VPC Reachability Analyzer**: Analisi **statica** (non invia pacchetti reali!) del percorso tra una sorgente (es. IGW o ENI) e una destinazione (es. ENI EC2 o RDS). Identifica istantaneamente quale **Security Group, NACL o Route Table** sta bloccando la connessione!
2. **VPC Flow Logs**: Catturano i metadati del traffico IP (`ACCEPT` / `REJECT`) a livello VPC, Subnet o ENI.
   - *Sintomo classico*: Traffico in ingresso `ACCEPT`, traffico di ritorno `REJECT` → **NACL Stateless** a cui mancano le **porte effimere (1024–65535)** in uscita!
3. **Route 53 Resolver Query Logs**: Registra tutte le query DNS fatte dalle istanze dentro la VPC (utile per diagnosticare errori di risoluzione privata/ibrida).

### Checklist di Troubleshooting Rapido

| Sintomo / Errore | Causa Più Probabile | Soluzione |
| :--- | :--- | :--- |
| Connessione in timeout verso EC2 in subnet pubblica | Manca rotta `0.0.0.0/0 -> igw` nella Route Table, oppure manca IP pubblico, oppure SG blocca la porta | Verificare Route Table, IP pubblico/EIP, SG e NACL |
| Istanza in subnet privata non scarica aggiornamenti Internet | Manca rotta `0.0.0.0/0 -> nat-gw` nella Route Table privata, oppure il NAT GW è stato creato per errore in una subnet privata! | Posizionare NAT GW in **Public Subnet** con EIP e puntare la Route Table privata al NAT GW |
| ALB restituisce **HTTP 502 Bad Gateway** | Risposta malformata dal backend EC2 o reset TCP improvviso / timeout keep-alive | Verificare keep-alive app (> idle timeout ALB 60s) e log applicativi |
| ALB restituisce **HTTP 503 Service Unavailable** | **Nessun target sano** nel Target Group (tutti `Unhealthy`) | Controllare path/porta/codice HTTP dell'Health Check e SG tra ALB e Target |
| ALB restituisce **HTTP 504 Gateway Timeout** | Il backend EC2 impiega più dell'Idle Timeout dell'ALB (default 60s) a rispondere | Ottimizzare backend/query DB o aumentare l'Idle Timeout dell'ALB |
| Risorsa privata in VPC non raggiunge DNS on-premises | Manca integrazione DNS ibrida | Configurare **Route 53 Resolver Outbound Endpoint** + Forwarding Rules |

---

## 2. Route 53 Failover & Health Checks

### Tipi di Route 53 Health Check
1. **Endpoint Health Check**: Controlla IP pubblico o dominio HTTP/HTTPS/TCP ogni 10s o 30s da checker globali. *Nota*: per funzionare, l'endpoint deve essere raggiungibile pubblicamente (o aprire SG/firewall agli IP dei Route 53 Health Checker).
2. **Calculated Health Check**: Combina fino a 256 health check figli (es. "sano se almeno 2 su 3 sono sani").
3. **CloudWatch Alarm Health Check**: Unico modo per fare health check su **risorse private dentro una VPC** (es. stato di un RDS privato o metrica custom), poiché i checker esterni di Route 53 non possono raggiungere IP privati!

```mermaid
flowchart LR
    User((Utente)) --> R53[Route 53 Failover Record\napp.azienda.it]
    R53 -->|Primary Healthy| ALB1[ALB Region Primaria\neu-west-1]
    R53 -.->|Primary Unhealthy| ALB2[ALB Region DR / S3 Static\neu-central-1]
    HC[Route 53 Health Check] -.-> ALB1
```

---

## 3. Amazon CloudFront: Caching, Invalidazioni e Troubleshooting

- **Cache Hit Ratio basso**: Causato spesso dall'inclusione di troppi header (es. `User-Agent`, `Accept-Language`), cookie o query string nella **Cache Policy**. Soluzione: inoltrare solo i parametri strettamente necessari nella Cache Key!
- **Aggiornare contenuti statici in cache**:
  - **Best practice (gratuita)**: **Versionamento dei file** (es. `app-v2.js`, `logo-2026.png`).
  - **Emergenza**: **CloudFront Invalidation** (`/*` o `/images/*`; prime 1.000 path/mese gratuite).
- **CloudFront Signed URLs vs Signed Cookies**:
  - **Signed URL**: accesso a un **singolo file** privato (es. download software/PDF).
  - **Signed Cookies**: accesso a **molti file** contemporaneamente (es. streaming HLS a segmenti o area abbonati) senza cambiare gli URL.
- **Errore 403 AccessDenied da S3 Origin**: Verificare che **OAC** sia configurato, che la Bucket Policy consenta `cloudfront.amazonaws.com` e — se il file non esiste — che CloudFront abbia `s3:ListBucket` (altrimenti S3 restituisce 403 invece di 404).

---

## 4. Cost & Performance Optimization (Dominio 6 — 12%)

### Ottimizzazione Prestazioni Compute & Storage

| Sintomo Prestazionale | Metrica CloudWatch da Controllare | Azione Correttiva |
| :--- | :--- | :--- |
| Istanza `t3.medium` improvvisamente lentissima dopo picco prolungato | **`CPUCreditBalance` vicino a 0** | Abilitare **T3 Unlimited** (temporaneo) oppure cambiare famiglia verso **M6i/C6i** (non burstable) |
| Volume EBS `gp2` satura I/O durante picchi | **`VolumeQueueLength` alta** e **`BurstBalance` a 0** | Migrare online (zero downtime!) a **`gp3`** (3.000 IOPS base indipendenti dalla taglia) o **`io2`** |
| File system EFS rallenta drasticamente | **`BurstCreditBalance` a 0** o `PercentIOLimit` al 100% | Passare da *Bursting* a **Elastic Throughput** (o Provisioned Throughput) e abilitare **EFS Lifecycle** verso IA |
| Query RDS lente con picchi CPU | **RDS Performance Insights** (`DBLoad`, Top SQL, Wait Events) | Aggiungere indici SQL, creare **Read Replicas** per traffico di lettura, o inserire **ElastiCache Redis** |

### FinOps Operativo per SysOps
- **AWS Compute Optimizer**: Identifica istanze EC2 sovradimensionate (*Over-provisioned*), volumi EBS e funzioni Lambda con RAM eccessiva. *Tip*: installa il **CloudWatch Agent** per includere anche l'utilizzo della **RAM** nelle raccomandazioni di Compute Optimizer!
- **AWS Budgets Actions**: Non solo alert email/SNS, ma può eseguire azioni automatiche al superamento della soglia (es. applicare una IAM Policy `Deny` per impedire il lancio di nuove EC2 o fermare istanze Dev).
- **Cost Anomaly Detection**: Usa Machine Learning per segnalare picchi di spesa imprevisti (es. un loop infinito Lambda o un attacco crypto-mining) prima di fine mese.
- **AWS Trusted Advisor**: Verifica risorse idle (Load Balancer senza target, Elastic IP non associati, volumi EBS non collegati, RDS inattivi) e Service Quotas prossime al limite (> 80%).
- **Tagging Policy (AWS Organizations)**: Enforce automatico dei tag obbligatori (`Environment`, `Owner`, `CostCenter`) per attivare i **Cost Allocation Tags** nel Billing.

---

## 5. Internals di Rete: VPC Flow Logs v2/v5, DNS Ibrido e ALB Keep-Alive

### Anatomia di una Riga VPC Flow Log (Formato Default v2)
```text
<version> <account-id> <interface-id> <srcaddr> <dstaddr> <srcport> <dstport> <protocol> <packets> <bytes> <start> <end> <action> <log-status>
2 111122223333 eni-0a1b2c3d4e5f 203.0.113.45 10.0.1.25 51432 443 6 12 1840 1733240000 1733240060 ACCEPT OK
2 111122223333 eni-0a1b2c3d4e5f 10.0.1.25 203.0.113.45 443 51432 6 4 240 1733240000 1733240060 REJECT OK
```
- `protocol = 6` (TCP), `17` (UDP), `1` (ICMP).
- `log-status`: `OK` (normale), `NODATA` (nessun traffico nella finestra), `SKIPDATA` (alcuni record omessi per capacità interna).
- **Diagnosi istantanea**: la prima riga (`203.0.113.45:51432 -> 10.0.1.25:443`) è `ACCEPT`, mentre la risposta (`10.0.1.25:443 -> 203.0.113.45:51432`) è `REJECT` → **NACL Stateless** senza regola Outbound `ALLOW TCP 1024-65535`!

### Architettura DNS Ibrida: Route 53 Resolver Inbound vs Outbound (ASCII)
```text
  [On-Premises Data Center]                 [AWS VPC (10.0.0.0/16)]
  DNS Server (corp.local)                   Route 53 Private Hosted Zone (aws.internal)
       |                                         ^
       | (1) Risolve app.aws.internal            |
       +---- VPN/DX ---> [Inbound Endpoint] -----+
                              (ENI in VPC)

  [EC2 in VPC] ---> [Route 53 Resolver (.2)]
                         |
                         | (2) Forwarding Rule: corp.local
                         v
                    [Outbound Endpoint] ---- VPN/DX ---> [On-Premises DNS]
```

### Comandi AWS CLI Essenziali (Networking, CloudFront, EBS/FinOps)

```bash
# 1. Creare e avviare un'analisi statica con VPC Reachability Analyzer (zero pacchetti live!)
PATH_ID=$(aws ec2 create-network-insights-path \
  --source eni-0aaa1111222233334 \
  --destination eni-0bbb5555666677778 \
  --protocol tcp \
  --destination-port 3306 \
  --query 'NetworkInsightsPath.NetworkInsightsPathId' --output text)

ANALYSIS_ID=$(aws ec2 start-network-insights-analysis \
  --network-insights-path-id "$PATH_ID" \
  --query 'NetworkInsightsAnalysis.NetworkInsightsAnalysisId' --output text)

aws ec2 describe-network-insights-analyses \
  --network-insights-analysis-ids "$ANALYSIS_ID" \
  --query 'NetworkInsightsAnalyses[0].{Status:Status,PathFound:NetworkPathFound,Explanations:Explanations[].ExplanationCode}'

# 2. Migrare online (zero downtime) un volume EBS da gp2 a gp3 con 6000 IOPS e 250 MB/s
aws ec2 modify-volume \
  --volume-id vol-0123456789abcdef0 \
  --volume-type gp3 \
  --iops 6000 \
  --throughput 250

# 3. Abilitare T3 Unlimited su un'istanza EC2 in sofferenza di CPUCreditBalance
aws ec2 modify-instance-credit-specification \
  --instance-credit-specifications '[{"InstanceId":"i-0123456789abcdef0","CpuCredits":"unlimited"}]'

# 4. Invalidare un percorso specifico su CloudFront (emergenza)
aws cloudfront create-invalidation \
  --distribution-id E1A2B3C4D5E6F7 \
  --paths "/static/app.js" "/index.html"

# 5. Recuperare raccomandazioni EC2 over-provisioned da AWS Compute Optimizer
aws compute-optimizer get-ec2-instance-recommendations \
  --filters name=Finding,values=OVER_PROVISIONED \
  --query 'instanceRecommendations[].{Id:instanceArn,Current:currentInstanceType,Recommended:recommendationOptions[0].instanceType}'
```

---

## 6. Trappole d'Esame Frequenti (Domini 5 & 6)

1. **ALB HTTP 502 intermittenti sotto carico**: Spesso causati da **Keep-Alive Timeout race condition**: il backend chiude la connessione TCP *prima* dell'Idle Timeout dell'ALB (60s). Regola d'oro: imposta il **Keep-Alive Timeout del backend (Nginx/Node/Apache) più alto** dell'Idle Timeout dell'ALB (es. 65s vs 60s).
2. **Gateway Endpoint vs Interface Endpoint (PrivateLink)**: Solo **S3** e **DynamoDB** supportano **Gateway Endpoints** (gratuiti, funzionano tramite entry nella Route Table, **non** raggiungibili da on-premises via VPN/DX). Per accedere a S3 da on-premises in modo privato serve un **S3 Interface Endpoint** (PrivateLink).
3. **EBS `modify-volume` limiti**: Dopo aver modificato un volume EBS (`gp2` → `gp3` o resize), AWS impone un **cooldown di 6 ore** prima di poter eseguire una nuova modifica sullo stesso volume; inoltre, dopo un aumento di dimensione, è necessario estendere partizione e filesystem nell'OS (`growpart` + `resize2fs`/`xfs_growfs`).
4. **S3 Intelligent-Tiering vs Lifecycle Policies**: Se il pattern di accesso è **imprevedibile o variabile**, usa **S3 Intelligent-Tiering** (nessuna retrieval fee, sposta automaticamente tra Frequent/Infrequent/Archive Instant Access). Se il pattern è **prevedibile** (es. archivio dopo 30 giorni, Glacier Deep Archive dopo 180 giorni), usa **S3 Lifecycle Policies**.
