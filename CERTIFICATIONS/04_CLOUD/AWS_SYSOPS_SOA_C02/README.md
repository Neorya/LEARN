# AWS Certified SysOps Administrator – Associate (SOA-C02)

Corso completo, approfondito e autosufficiente in italiano per la preparazione all'esame **AWS Certified SysOps Administrator – Associate (SOA-C02)**. Focalizzato su operatività quotidiana, osservabilità, automazione con Systems Manager e CloudFormation, remediation automatica, troubleshooting di rete, business continuity e FinOps.

---

## Blueprint Ufficiale d'Esame

| Caratteristica | Dettaglio |
| :--- | :--- |
| **Codice Esame** | `SOA-C02` |
| **Livello** | Associate |
| **Durata** | 130 minuti (+30 min ESL accommodation per non madrelingua inglesi) |
| **Formato** | 65 domande (50 valutate + 15 unscored): Multiple Choice (1 su 4) e Multiple Response (2+ su 5+) |
| **Passing Score** | **720 / 1000** (scala 100–1000, scoring compensativo) |
| **Validità** | 3 anni |
| **Costo Indicativo** | \$150 USD |
| **Modalità** | Pearson VUE (in sede o online proctored) |

### Domini e Pesi Percentuali

| # | Dominio Ufficiale | Peso % | Capitoli di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | **Monitoring, Logging, and Remediation** | **20%** | [Cap. 01](docs/01_Monitoring_Logging_Remediation.md) |
| **2** | **Reliability and Business Continuity** | **16%** | [Cap. 02](docs/02_Reliability_Backup_DR.md) |
| **3** | **Deployment, Provisioning, and Automation** | **18%** | [Cap. 03](docs/03_Deployment_Automation_SSM_CFN.md) |
| **4** | **Security and Compliance** | **16%** | [Cap. 04](docs/04_Security_Compliance_Governance.md) |
| **5** | **Networking and Content Delivery** | **18%** | [Cap. 05](docs/05_Networking_Troubleshooting_FinOps.md) |
| **6** | **Cost and Performance Optimization** | **12%** | [Cap. 05](docs/05_Networking_Troubleshooting_FinOps.md) |

---

## Indice del Corso

### Manuale Teorico (`docs/`)
1. [Capitolo 01 — Monitoring, Logging e Remediation Automatica](docs/01_Monitoring_Logging_Remediation.md)
   - CloudWatch Metrics & Unified Agent (RAM/Disk), Metric Filters, Logs Insights, Composite Alarms, EventBridge Remediation, SSM Automation, X-Ray, AWS Health.
2. [Capitolo 02 — Reliability, High Availability, Backup e Disaster Recovery](docs/02_Reliability_Backup_DR.md)
   - Auto Scaling Lifecycle Hooks, Termination Policies, RDS/Aurora Failover, AWS Backup & Vault Lock, S3 CRR/RTC, Strategie DR (RPO/RTO), Elastic DR.
3. [Capitolo 03 — Deployment, Provisioning e Automazione (SSM & CloudFormation)](docs/03_Deployment_Automation_SSM_CFN.md)
   - CloudFormation Drift Detection, StackSets, Nested Stacks, DeletionPolicy, Systems Manager (Session Manager, Patch Manager, Run Command, State Manager, Maintenance Windows), Elastic Beanstalk.
4. [Capitolo 04 — Sicurezza, Audit e Compliance Operativa](docs/04_Security_Compliance_Governance.md)
   - AWS Config Rules & Auto-Remediation, CloudTrail Insights, IAM Access Analyzer, KMS Key Policies, Secrets Manager, GuardDuty, Inspector, Security Hub.
5. [Capitolo 05 — Networking Troubleshooting, Content Delivery e Cost/Performance Optimization](docs/05_Networking_Troubleshooting_FinOps.md)
   - VPC Reachability Analyzer, Flow Logs (anatomia v2), Route 53 Health Checks & Resolver DNS Ibrido, CloudFront Troubleshooting, ALB 502/503/504 & Keep-Alive, FinOps (Budgets Actions, Cost Explorer, Compute Optimizer), Tuning EC2/EBS/EFS/RDS.
6. [99 — Deep Dive Tecnico, Matrici Decisionali e Playbook d'Esame](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)
   - Architettura ASCII di Auto-Remediation, matrici decisionali "Quando usare X vs Y" (SSM, Security, Rete, FinOps), playbook passo-passo (CloudFormation bloccato, ALB 502/503/504, throttling EBS/EFS/T3, Cross-Account KMS) e tabella dei Numeri Magici d'esame.

### Verifica d'Esame (`exam_prep/`)
- [Mock Exam Completo con Soluzioni Commentate (26 scenari, inclusi Multiple Response e Troubleshooting)](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Auto-Remediation End-to-End: CloudWatch Alarm → EventBridge → Lambda/SSM](labs/lab01_cloudwatch_eventbridge_ssm_remediation/README.md)
- [Lab 02 — CloudFormation Drift Detection, Stack Policy e Audit Operativo](labs/lab02_cloudformation_drift_and_backup_audit/README.md)
- [Lab 03 — Troubleshooting Operativo Avanzato: VPC Flow Logs, CloudWatch Agent, SSM & Audit IAM/FinOps](labs/lab03_vpc_flowlogs_ssm_patch_finops_audit/README.md)

### Guida PDF Compilata
- [AWS_SYSOPS_SOA_C02_Study_Guide.pdf](AWS_SYSOPS_SOA_C02_Study_Guide.pdf) *(sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))*

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Monitoring, Logging e Remediation Automatica | [MD](./docs/01_Monitoring_Logging_Remediation.md) | [Dispensa PDF](./lezioni/01_Monitoring_Logging_Remediation/dispensa_01_Monitoring_Logging_Remediation.pdf) | [Slide PDF](./lezioni/01_Monitoring_Logging_Remediation/slide_01_Monitoring_Logging_Remediation.pdf) |
| **02** | Capitolo 02 — Reliability, High Availability, Backup e Disaster Recovery | [MD](./docs/02_Reliability_Backup_DR.md) | [Dispensa PDF](./lezioni/02_Reliability_Backup_DR/dispensa_02_Reliability_Backup_DR.pdf) | [Slide PDF](./lezioni/02_Reliability_Backup_DR/slide_02_Reliability_Backup_DR.pdf) |
| **03** | Capitolo 03 — Deployment, Provisioning e Automazione (SSM & CloudFormation) | [MD](./docs/03_Deployment_Automation_SSM_CFN.md) | [Dispensa PDF](./lezioni/03_Deployment_Automation_SSM_CFN/dispensa_03_Deployment_Automation_SSM_CFN.pdf) | [Slide PDF](./lezioni/03_Deployment_Automation_SSM_CFN/slide_03_Deployment_Automation_SSM_CFN.pdf) |
| **04** | Capitolo 04 — Sicurezza, Audit e Compliance Operativa | [MD](./docs/04_Security_Compliance_Governance.md) | [Dispensa PDF](./lezioni/04_Security_Compliance_Governance/dispensa_04_Security_Compliance_Governance.pdf) | [Slide PDF](./lezioni/04_Security_Compliance_Governance/slide_04_Security_Compliance_Governance.pdf) |
| **05** | Capitolo 05 — Networking Troubleshooting, Content Delivery e Cost/Performance Optimization | [MD](./docs/05_Networking_Troubleshooting_FinOps.md) | [Dispensa PDF](./lezioni/05_Networking_Troubleshooting_FinOps/dispensa_05_Networking_Troubleshooting_FinOps.pdf) | [Slide PDF](./lezioni/05_Networking_Troubleshooting_FinOps/slide_05_Networking_Troubleshooting_FinOps.pdf) |
| **06** | 99 — Deep Dive Tecnico, Matrici Decisionali e Playbook d'Esame (SOA-C02) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
