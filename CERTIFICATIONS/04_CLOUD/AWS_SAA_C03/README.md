# AWS Certified Solutions Architect – Associate (SAA-C03)

Corso completo, approfondito e autosufficiente in italiano per la preparazione all'esame **AWS Certified Solutions Architect – Associate (SAA-C03)**. Progettato come manuale d'esame completo con diagrammi architetturali Mermaid e ASCII, policy JSON reali, comandi AWS CLI v2, matrici decisionali, 20 trappole d'esame, playbook di troubleshooting, 26 domande a scenario commentate, 3 laboratori pratici e guida PDF stampabile.

---

## Blueprint Ufficiale d'Esame

| Caratteristica | Dettaglio |
| :--- | :--- |
| **Codice Esame** | `SAA-C03` |
| **Livello** | Associate |
| **Durata** | 130 minuti (+30 min ESL accommodation per non madrelingua inglesi) |
| **Formato** | 65 domande (50 valutate + 15 unscored sperimentali): Multiple Choice (1 su 4) e Multiple Response (2+ su 5+) |
| **Passing Score** | **720 / 1000** (scala 100–1000, scoring compensativo) |
| **Validità** | 3 anni |
| **Costo Indicativo** | \$150 USD |
| **Modalità** | Pearson VUE (in sede o online proctored) |

### Domini e Pesi Percentuali

| # | Dominio Ufficiale | Peso % | Capitoli di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | **Design Secure Architectures** | **30%** | [Cap. 01](docs/01_IAM_Sicurezza_Crittografia.md), [Cap. 02](docs/02_Networking_VPC_Connettivita.md) |
| **2** | **Design Resilient Architectures** | **26%** | [Cap. 02](docs/02_Networking_VPC_Connettivita.md), [Cap. 03](docs/03_Compute_Serverless_Container_Scalabilita.md), [Cap. 04](docs/04_Storage_Database_Analytics.md), [Cap. 05](docs/05_Disaccoppiamento_DR_Cost_Optimization.md) |
| **3** | **Design High-Performing Architectures** | **24%** | [Cap. 03](docs/03_Compute_Serverless_Container_Scalabilita.md), [Cap. 04](docs/04_Storage_Database_Analytics.md), [Cap. 05](docs/05_Disaccoppiamento_DR_Cost_Optimization.md) |
| **4** | **Design Cost-Optimized Architectures** | **20%** | [Cap. 03](docs/03_Compute_Serverless_Container_Scalabilita.md), [Cap. 04](docs/04_Storage_Database_Analytics.md), [Cap. 05](docs/05_Disaccoppiamento_DR_Cost_Optimization.md) |

---

## Indice del Corso

### Manuale Teorico (`docs/`)
1. [Capitolo 01 — IAM, Sicurezza, Governance e Crittografia](docs/01_IAM_Sicurezza_Crittografia.md)
   - Policy Evaluation Logic, STS, IAM Roles, Organizations & SCP, KMS, Secrets Manager, Cognito, WAF, Shield, GuardDuty, Macie, Inspector, Security Hub.
2. [Capitolo 02 — Networking, VPC, Connettività Ibrida e Edge](docs/02_Networking_VPC_Connettivita.md)
   - CIDR/Subnetting, IGW vs NAT Gateway, Security Groups vs NACL, VPC Peering vs Transit Gateway, Gateway vs Interface Endpoints, PrivateLink, Site-to-Site VPN vs Direct Connect, Route 53, CloudFront, Global Accelerator.
3. [Capitolo 03 — Compute, Load Balancing, Serverless e Container](docs/03_Compute_Serverless_Container_Scalabilita.md)
   - Famiglie EC2, modelli d'acquisto, Placement Groups, ALB vs NLB vs GWLB, Auto Scaling Policies, Lambda, API Gateway, ECS/Fargate vs EKS, Step Functions.
4. [Capitolo 04 — Storage, Database e Analytics](docs/04_Storage_Database_Analytics.md)
   - S3 (classi, Lifecycle, Replication, Object Lock), EBS (gp3/io2/st1/sc1), EFS vs FSx, Storage Gateway, RDS Multi-AZ vs Read Replicas, Aurora, DynamoDB, ElastiCache, Redshift, Athena.
5. [Capitolo 05 — Disaccoppiamento, Disaster Recovery e Cost Optimization](docs/05_Disaccoppiamento_DR_Cost_Optimization.md)
   - SQS Standard vs FIFO (`ReportBatchItemFailures`), SNS, EventBridge, Kinesis, strategie DR (RPO/RTO), FinOps (Savings Plans, RI, Compute Optimizer), Well-Architected Framework.
6. [Capitolo 99 — Deep Dive Tecnico, Internals, CLI v2, Trappole d'Esame e Playbook di Troubleshooting](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)
   - Diagrammi ASCII di internals (KMS Envelope Encryption, IMDSv2 vs SSRF, TGW Inspection VPC/GWLB, Aurora 4/6 Quorum & RDS Proxy, SQS+Lambda Partial Batch), configurazioni JSON complete, 5 matrici decisionali avanzate, 20 trappole d'esame e 5 playbook di troubleshooting.

### Verifica d'Esame (`exam_prep/`)
- [Mock Exam Completo con Soluzioni Commentate (26 scenari, inclusi Multiple Response, PBQ e Troubleshooting)](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Architettura 3-Tier Altamente Disponibile in VPC con Terraform e AWS CLI](labs/lab01_vpc_ha_tier_architecture/README.md)
- [Lab 02 — Pipeline Serverless Event-Driven (S3, SQS, Lambda, DynamoDB) su LocalStack](labs/lab02_serverless_event_driven_pipeline/README.md)
- [Lab 03 — Hardening IAM/KMS/S3 (WORM, Lifecycle, Pre-Signed URL) & Audit FinOps/Security su `/tmp/saa-lab03`](labs/lab03_security_iam_kms_s3_finops_audit/README.md)

### Guida PDF Compilata
- [AWS_SAA_C03_Study_Guide.pdf](AWS_SAA_C03_Study_Guide.pdf) *(sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))*

---

## Strategia di Studio Consigliata

1. **Leggi i 5 capitoli + il Deep Dive 99** soffermandoti sulle **Matrici Decisionali**, sulle **20 Trappole d'Esame** e sui **Playbook di Troubleshooting**: SAA-C03 testa la scelta dell'architettura migliore dati vincoli di sicurezza, resilienza, prestazioni e costi.
2. **Esegui i 3 laboratori** (tutti testabili in locale con Terraform, LocalStack e `/tmp/saa-lab03`) per consolidare la sintassi pratica di VPC, IAM/KMS, S3 WORM/Lifecycle, SQS, Lambda e audit FinOps.
3. **Svolgi il Mock Exam (26 domande)** cronometrandoti (massimo 2 minuti a domanda) e studia attentamente la spiegazione di *tutte* le opzioni.
4. **Ripassa con la Study Guide PDF** negli ultimi giorni prima dell'esame.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — IAM, Sicurezza, Governance e Crittografia | [MD](./docs/01_IAM_Sicurezza_Crittografia.md) | [Dispensa PDF](./lezioni/01_IAM_Sicurezza_Crittografia/dispensa_01_IAM_Sicurezza_Crittografia.pdf) | [Slide PDF](./lezioni/01_IAM_Sicurezza_Crittografia/slide_01_IAM_Sicurezza_Crittografia.pdf) |
| **02** | Capitolo 02 — Networking, VPC, Connettività Ibrida e Edge | [MD](./docs/02_Networking_VPC_Connettivita.md) | [Dispensa PDF](./lezioni/02_Networking_VPC_Connettivita/dispensa_02_Networking_VPC_Connettivita.pdf) | [Slide PDF](./lezioni/02_Networking_VPC_Connettivita/slide_02_Networking_VPC_Connettivita.pdf) |
| **03** | Capitolo 03 — Compute, Load Balancing, Serverless e Container | [MD](./docs/03_Compute_Serverless_Container_Scalabilita.md) | [Dispensa PDF](./lezioni/03_Compute_Serverless_Container_Scalabilita/dispensa_03_Compute_Serverless_Container_Scalabilita.pdf) | [Slide PDF](./lezioni/03_Compute_Serverless_Container_Scalabilita/slide_03_Compute_Serverless_Container_Scalabilita.pdf) |
| **04** | Capitolo 04 — Storage, Database e Analytics | [MD](./docs/04_Storage_Database_Analytics.md) | [Dispensa PDF](./lezioni/04_Storage_Database_Analytics/dispensa_04_Storage_Database_Analytics.pdf) | [Slide PDF](./lezioni/04_Storage_Database_Analytics/slide_04_Storage_Database_Analytics.pdf) |
| **05** | Capitolo 05 — Disaccoppiamento, Disaster Recovery e Cost Optimization | [MD](./docs/05_Disaccoppiamento_DR_Cost_Optimization.md) | [Dispensa PDF](./lezioni/05_Disaccoppiamento_DR_Cost_Optimization/dispensa_05_Disaccoppiamento_DR_Cost_Optimization.pdf) | [Slide PDF](./lezioni/05_Disaccoppiamento_DR_Cost_Optimization/slide_05_Disaccoppiamento_DR_Cost_Optimization.pdf) |
| **06** | Capitolo 99 — Deep Dive Tecnico, Internals, CLI v2, Trappole d'Esame e Playbook di Troubleshooting (SAA-C03) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
