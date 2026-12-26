# Capitolo 03 — Deployment, Provisioning e Automazione (SSM & CloudFormation)

> **Dominio coperto**: Dominio 3 – *Deployment, Provisioning, and Automation* (**18%** dell'esame).

---

## 1. AWS CloudFormation: Operatività Avanzata e Troubleshooting

CloudFormation gestisce l'infrastruttura come codice (IaC) in YAML/JSON. Per SOA-C02 non basta conoscere la sintassi base: l'esame testa scenari operativi complessi di gestione degli stack.

### Funzionalità Fondamentali d'Esame

| Funzionalità | Scopo e Comportamento |
| :--- | :--- |
| **Drift Detection** | Rileva modifiche manuali fatte fuori da CloudFormation (es. modifica manuale di un Security Group via Console). *Nota*: **non corregge automaticamente** il drift; per allineare puoi re-importare o riapplicare lo stack. |
| **Change Sets** | Anteprima sicura delle modifiche che un aggiornamento applicherà (es. sapere se un DB RDS verrà *Replaced* causando perdita dati!) prima di eseguire l'update. |
| **StackSets** | Distribuisce e aggiorna lo stesso template CloudFormation su **più account AWS e più Region** da un singolo punto (integrato con AWS Organizations: *Service-Managed Permissions*). |
| **Nested Stacks** | Suddivide template grandi in componenti riutilizzabili (es. VPC stack + App stack) tramite risorsa `AWS::CloudFormation::Stack`. |
| **Cross-Stack References** | Esporta valori nella sezione `Outputs` (`Export: Name`) e li importa in altri stack con `Fn::ImportValue`. *Trappola*: non puoi eliminare lo stack esportatore finché un altro stack importa quel valore! |
| **DeletionPolicy** | Controlla cosa succede alla risorsa quando lo stack viene eliminato: `Retain` (mantiene es. S3/RDS), `Snapshot` (crea snapshot RDS/EBS prima di cancellare), `Delete` (default). |
| **Stack Policy** | Policy JSON applicata allo stack che protegge risorse critiche (es. RDS di produzione) da aggiornamenti accidentali (`Update:Replace` o `Update:Delete`). |
| **Termination Protection** | Impedisce l'eliminazione accidentale dell'intero stack. |
| **cfn-init & cfn-signal** | Helper script su EC2 per installare pacchetti (`AWS::CloudFormation::Init`) e notificare CloudFormation (`CreationPolicy` / `WaitCondition`) quando l'istanza è davvero pronta. |

### Errori Comuni di CloudFormation all'Esame
- **`DELETE_FAILED` su bucket S3**: CloudFormation non riesce a cancellare un bucket S3 **non vuoto** → svuotare prima il bucket (o usare `DeletionPolicy: Retain`).
- **`InsufficientCapabilitiesException`**: Il template crea risorse IAM (es. `AWS::IAM::Role`); occorre passare `--capabilities CAPABILITY_IAM` o `CAPABILITY_NAMED_IAM`.
- **Rollback fallito (`UPDATE_ROLLBACK_FAILED`)**: Una risorsa modificata manualmente impedisce il rollback → usa `ContinueUpdateRollback` saltando la risorsa problematica (`--resources-to-skip`).

---

## 2. AWS Systems Manager (SSM): Il Coltellino Svizzero del SysOps

Per gestire istanze EC2 (e server on-premises ibridi tramite *Hybrid Activations*) con SSM servono **3 prerequisiti obbligatori**:
1. **SSM Agent** installato e attivo (preinstallato su Amazon Linux 2/2023, Ubuntu, Windows AMI AWS).
2. **IAM Role** (Instance Profile) con la policy gestita **`AmazonSSMManagedInstanceCore`**.
3. **Connettività di rete** verso gli endpoint SSM (`ssm`, `ssmmessages`, `ec2messages`): via NAT Gateway oppure tramite **3 VPC Interface Endpoints** per subnet completamente isolate senza accesso a Internet!

```mermaid
flowchart TB
    Ops[SysOps Admin] --> SSM[AWS Systems Manager]
    SSM --> SM[Session Manager\nShell senza SSH/Bastion]
    SSM --> PM[Patch Manager\nPatch Baseline & Compliance]
    SSM --> RC[Run Command\nComandi su flotte per Tag]
    SSM --> STM[State Manager\nStato desiderato continuo]
    SSM --> AUT[Automation\nRunbook multi-step AWS]
    SSM --> MW[Maintenance Windows\nFinestre schedulate]
```

### Matrice delle Funzionalità SSM

| Strumento SSM | Cosa Fa | Vantaggio Chiave d'Esame |
| :--- | :--- | :--- |
| **Session Manager** | Accesso shell (Bash/PowerShell) e port forwarding alle istanze EC2 via browser/CLI | **Zero Bastion Host, zero porta 22/3389 aperta, zero chiavi SSH**, audit completo sessioni su CloudWatch/S3! |
| **Patch Manager** | Automatizza il patching OS/applicazioni usando **Patch Baselines** (approvazione automatica dopo *N* giorni) e **Patch Groups** (tag `Patch Group`) | Scelta standard per compliance patch su flotte Linux/Windows; eseguito dentro **Maintenance Windows** |
| **Run Command** | Esegue script/documenti SSM (es. `AWS-RunShellScript`) simultaneamente su centinaia di istanze filtrate per Tag | Supporta **Rate Control** (`Concurrency`, `MaxErrors`) per rollout sicuri |
| **State Manager** | Applica e mantiene periodicamente una configurazione desiderata (es. agente antivirus sempre aggiornato, config CloudWatch Agent) | Previene configuration drift a livello OS |
| **Automation** | Esegue **Runbook** gestiti o custom su risorse AWS (Stop/Start EC2, creazione AMI, remediation AWS Config) | Funziona anche su istanze spente o risorse non-EC2 (S3, RDS, SG) |
| **Inventory** | Raccoglie metadati di software installato, patch, configurazione rete su tutta la flotta | Visibilità centralizzata + export su S3 per query Athena |
| **Parameter Store** | Archiviazione gerarchica (`/prod/db/url`) di parametri e `SecureString` (cifrati KMS) | Standard gratuito (10.000 parametri, max 4 KB); referenziabile direttamente nei template CloudFormation |

---

## 3. Altri Servizi di Deployment & Provisioning

### AWS Elastic Beanstalk (Strategie di Deployment)

| Strategia | Downtime | Costo Extra | Velocità | Rollback |
| :--- | :---: | :---: | :---: | :--- |
| **All at once** | Sì | Nessuno | Massima | Richiede re-deploy |
| **Rolling** | No (capacità ridotta) | Nessuno | Media | Richiede re-deploy |
| **Rolling with additional batch** | No (piena capacità) | 1 batch extra temporaneo | Media | Richiede re-deploy |
| **Immutable** | **No** (nuovo ASG temporaneo) | Temporaneo (raddoppio istanze) | Lenta | **Istantaneo** (termina nuovo ASG) |
| **Blue/Green** | **No** (Swap URL tra 2 ambienti) | Ambiente parallelo | Media | **Istantaneo** (Swap URL inverso) |
| **Traffic Splitting** | **No** (Canary % via ALB) | Temporaneo | Media | Automatico su allarmi |

### AWS Service Catalog & EC2 Image Builder
- **AWS Service Catalog**: Consente agli amministratori di creare un **catalogo di prodotti IT approvati** (template CloudFormation) che gli sviluppatori possono lanciare in self-service con **Launch Constraints** (l'utente *non* ha bisogno dei permessi IAM per creare direttamente VPC/EC2/RDS; li usa il ruolo del Launch Constraint!).
- **EC2 Image Builder**: Pipeline automatizzata per costruire, testare e distribuire **Golden AMI** (e immagini container) aggiornate periodicamente su più Region e account AWS.

---

## 4. Trappole d'Esame Frequenti (Dominio 3)

1. **Istanza EC2 non appare in SSM Fleet Manager**: Controlla sempre nell'ordine: (1) IAM Role `AmazonSSMManagedInstanceCore`, (2) SSM Agent attivo, (3) connettività outbound verso i 3 endpoint SSM (`ssm`, `ssmmessages`, `ec2messages`).
2. **Patching automatico senza impattare produzione**: Combinare **Patch Manager** (con Patch Baseline + tag `Patch Group`) + **Maintenance Window** (es. domenica 02:00–04:00) + `MaxConcurrency` / `MaxErrors`.
3. **Consentire ai team Dev di creare stack standard senza dare loro permessi IAM da admin**: **AWS Service Catalog** con **Launch Constraint** IAM Role.
4. **Modifica manuale a un Security Group creato da CloudFormation**: Come individuarla? **CloudFormation Drift Detection**.

---

## 5. Configurazioni Complete: CloudFormation `cfn-init`/`CreationPolicy` e SSM Automation

### CloudFormation: Bootstrapping Affidabile con `CreationPolicy` e `cfn-signal`
Quando CloudFormation crea un'istanza EC2 o un ASG, per default considera la risorsa `CREATE_COMPLETE` appena l'istanza entra in stato `running`, **anche se UserData sta ancora installando l'applicazione o è fallito**. Per attendere il completamento reale del provisioning si usa `CreationPolicy` + `cfn-signal`:

```yaml
Resources:
  WebInstance:
    Type: AWS::EC2::Instance
    Metadata:
      AWS::CloudFormation::Init:
        config:
          packages:
            yum:
              nginx: []
          services:
            sysvinit:
              nginx:
                enabled: true
                ensureRunning: true
    CreationPolicy:
      ResourceSignal:
        Count: 1
        Timeout: PT10M
    Properties:
      ImageId: !Ref LatestAmiId
      InstanceType: t3.micro
      UserData:
        Fn::Base64: !Sub |
          #!/bin/bash -xe
          /opt/aws/bin/cfn-init -v --stack ${AWS::StackName} --resource WebInstance --region ${AWS::Region}
          /opt/aws/bin/cfn-signal -e $? --stack ${AWS::StackName} --resource WebInstance --region ${AWS::Region}
```

### Documento SSM Automation (Schema `0.3`) per Quarantena EC2 + Snapshot Forense

```yaml
schemaVersion: '0.3'
description: 'Isola un istanza EC2 compromessa e crea snapshot EBS dei volumi collegati'
assumeRole: '{{ AutomationAssumeRole }}'
parameters:
  InstanceId:
    type: String
  QuarantineSgId:
    type: String
  AutomationAssumeRole:
    type: String
mainSteps:
  - name: ApplyQuarantineSecurityGroup
    action: 'aws:executeAwsApi'
    inputs:
      Service: ec2
      Api: ModifyInstanceAttribute
      InstanceId: '{{ InstanceId }}'
      Groups:
        - '{{ QuarantineSgId }}'
  - name: CreateForensicSnapshots
    action: 'aws:executeAwsApi'
    inputs:
      Service: ec2
      Api: CreateSnapshots
      InstanceSpecification:
        InstanceId: '{{ InstanceId }}'
      Description: 'Forensic snapshot triggered by GuardDuty/EventBridge'
```

---

## 6. Comandi AWS CLI Essenziali (CloudFormation & Systems Manager)

```bash
# 1. Recuperare uno stack bloccato in UPDATE_ROLLBACK_FAILED saltando una risorsa modificata manualmente
aws cloudformation continue-update-rollback \
  --stack-name prod-network-stack \
  --resources-to-skip LegacySecurityGroup

# 2. Creare un Change Set e ispezionare se qualche risorsa verrà Replacement=True
aws cloudformation create-change-set \
  --stack-name prod-app-stack \
  --change-set-name preview-rds-upgrade \
  --template-body file://template.yaml \
  --capabilities CAPABILITY_NAMED_IAM

aws cloudformation describe-change-set \
  --stack-name prod-app-stack \
  --change-set-name preview-rds-upgrade \
  --query 'Changes[].ResourceChange.{LogicalId:LogicalResourceId,Action:Action,Replacement:Replacement}'

# 3. Port Forwarding sicuro verso un DB privato tramite SSM Session Manager (zero porta 22/Bastion!)
aws ssm start-session \
  --target i-0123456789abcdef0 \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters '{"host":["prod-db.cluster-xxxx.eu-west-1.rds.amazonaws.com"],"portNumber":["5432"],"localPortNumber":["15432"]}'

# 4. Eseguire patching immediato in modalità Scan (senza riavvio) su un Patch Group
aws ssm send-command \
  --document-name "AWS-RunPatchBaseline" \
  --targets "Key=tag:Patch Group,Values=Prod-Linux" \
  --parameters 'Operation=Scan' \
  --max-concurrency "25%" \
  --max-errors "5%"

# 5. Verificare lo stato di compliance patch di una flotta
aws ssm list-compliance-summaries \
  --filters Key=ComplianceType,Values=Patch,Type=EQUAL
```

---

## 7. Playbook Troubleshooting: "L'istanza EC2 non compare in SSM Fleet Manager"

1. **Verifica Instance Profile**: `aws ec2 describe-instances --instance-ids <id> --query 'Reservations[0].Instances[0].IamInstanceProfile'` → deve avere la policy `AmazonSSMManagedInstanceCore`.
2. **Verifica SSM Agent**: controlla i system log o Console Screenshot (`systemctl status amazon-ssm-agent`).
3. **Verifica Rete (Subnet Privata Isolata)**:
   - Se manca NAT Gateway, devono esistere **tutti e 3 i VPC Interface Endpoints**:
     - `com.amazonaws.<region>.ssm`
     - `com.amazonaws.<region>.ssmmessages`
     - `com.amazonaws.<region>.ec2messages`
   - Su questi Interface Endpoints: **Private DNS Name = Enabled**, Security Group dell'endpoint deve consentire **TCP 443 Inbound** dal CIDR della VPC (o SG dell'EC2), e la VPC deve avere `enableDnsHostnames = true` e `enableDnsSupport = true`!
4. **Verifica IMDS / Proxy**: Se `http_proxy` è configurato nell'OS senza `no_proxy=169.254.169.254`, SSM Agent non riesce a leggere le credenziali temporanee dal Metadata Service!
