# Capitolo 02 — Reliability, High Availability, Backup e Disaster Recovery

> **Dominio coperto**: Dominio 2 – *Reliability and Business Continuity* (**16%** dell'esame).

---

## 1. Elasticità e Resilienza con Auto Scaling Groups (ASG)

Un SysOps Administrator deve saper configurare e fare troubleshooting approfondito degli **Auto Scaling Groups**.

### Ciclo di Vita di un'Istanza ASG e Lifecycle Hooks

```mermaid
flowchart LR
    Launch[Pending] --> H1[Pending:Wait\nLifecycle Hook\nes. installa agent]
    H1 --> InService[InService]
    InService --> H2[Terminating:Wait\nLifecycle Hook\nes. salva log su S3]
    H2 --> Term[Terminated]
```

- **Lifecycle Hooks**: Mettono in pausa il lancio (`Pending:Wait`) o la terminazione (`Terminating:Wait`) fino a 1 ora (estendibile via heartbeat) per eseguire azioni custom (es. inviare log applicativi residui su S3 prima che l'istanza venga distrutta, tramite EventBridge + SSM Run Command / Lambda).
- **Default Termination Policy** (ordine di valutazione):
  1. Seleziona l'AZ con **più istanze** (per ribilanciare le AZ).
  2. In quell'AZ, seleziona l'istanza con il **Launch Template/Configuration più vecchio**.
  3. Se a pari merito, termina l'istanza **più vicina alla prossima ora di fatturazione** (per istanze Windows/Linux orarie).
- **Scale-In Protection**: Protegge singole istanze critiche dalla terminazione durante uno scale-in automatico.
- **Health Check Grace Period**: Tempo di attesa (default 300s) dopo il lancio durante il quale ASG ignora i controlli di salute per dare all'applicazione il tempo di avviarsi. *Errore classico*: Grace Period troppo corto → loop infinito di lancio e terminazione (*thrashing*).
- **Suspended Processes**: Durante troubleshooting su un'istanza di un ASG, sospendi `HealthCheck`, `ReplaceUnhealthy` o `Terminate` (oppure metti l'istanza in stato **`Standby`**) per evitare che ASG la distrugga mentre la stai analizzando!

---

## 2. Alta Disponibilità Database: RDS, Aurora e DynamoDB

### RDS Backup, Snapshot e Point-in-Time Recovery (PITR)
- **Automated Backups**: Abilitati di default (retention 1–35 giorni). Consistono in uno snapshot giornaliero + transaction logs continui su S3 ogni 5 minuti → abilitano **Point-in-Time Recovery (PITR)** al secondo!
  - *Attenzione*: Eliminando il DB RDS, gli Automated Backups vengono eliminati (a meno che non si scelga *Retain automated backups*), mentre i **Manual Snapshots** rimangono finché non li cancelli esplicitamente.
- **Failover Test su RDS Multi-AZ**: Puoi testare il failover con `Reboot with Failover`. Durante il failover, AWS aggiorna il record DNS CNAME dell'endpoint RDS verso il nuovo Primary (60–120s).
- **Promozione Read Replica**: Per DR cross-region, promuovi manualmente una Read Replica Cross-Region a DB standalone (interrompe la replica) e aggiorna l'endpoint applicativo (o usa Route 53).

### Aurora & DynamoDB Resilienza
- **Aurora Backtrack**: Riporta un cluster Aurora MySQL indietro nel tempo (es. 10 minuti fa dopo un `DROP TABLE` accidentale) **senza dover ripristinare uno snapshot** su un nuovo cluster.
- **Aurora Fast Cloning**: Crea un clone completo di un database TB-scale in pochi secondi usando *Copy-on-Write* (paghi solo per i blocchi modificati), ideale per test di produzione senza impattare il Primary.
- **DynamoDB PITR**: Ripristino al secondo negli ultimi **35 giorni** (crea sempre una nuova tabella). **On-Demand Backups** per archiviazione a lungo termine senza impatto su RCU/WCU.

---

## 3. AWS Backup e Backup Centralizzato

**AWS Backup** centralizza e automatizza i backup di EC2, EBS, RDS, Aurora, DynamoDB, EFS, FSx, Storage Gateway e S3 in un'unica console, anche **cross-account** (tramite AWS Organizations) e **cross-region**.

### Componenti Chiave di AWS Backup
1. **Backup Plan**: Definisce frequenza (es. ogni 12 ore), finestra di backup, lifecycle (sposta in Cold Storage dopo 30 giorni, elimina dopo 1 anno) e **Cross-Region / Cross-Account Copy**.
2. **Resource Assignment**: Seleziona le risorse automaticamente tramite **Tag** (es. `Backup=Daily`) — fondamentale per garantire che ogni nuova risorsa venga inclusa automaticamente!
3. **Backup Vault**: Contenitore cifrato con KMS che ospita i recovery point.
4. **AWS Backup Vault Lock (WORM)**: Rende i backup **immutabili** (Compliance Mode): protezione contro ransomware ed eliminazione accidentale o malevola anche da parte di amministratori.
5. **AWS Backup Audit Manager**: Controlla automaticamente se i backup rispettano le policy aziendali (es. crittografia, frequenza, Vault Lock) e genera report di compliance.

---

## 4. Amazon S3 Resilienza e Data Protection

- **S3 Versioning**: Protegge da cancellazioni accidentali (inserisce un *Delete Marker*) e sovrascritture. Una volta abilitato, può solo essere *Sospeso*, mai disabilitato.
- **S3 Replication Time Control (RTC)**: Aggiunge uno **SLA garantito** alla replica S3 (CRR/SRR): il 99,99% degli oggetti replicato entro **15 minuti** (spesso in pochi secondi), con metriche CloudWatch dedicate per monitorare il ritardo di replica.
- **S3 MFA Delete**: Richiede autenticazione MFA dell'account **Root** per eliminare permanentemente una versione di un oggetto o cambiare lo stato di Versioning.
- **EFS Backup**: EFS è già Multi-AZ (Regional), ma per protezione da cancellazione logica/corruzione abilita **Automatic Backups** (gestiti da AWS Backup).

---

## 5. Matrice Strategica RPO / RTO per SysOps

| Requisito Operativo | Soluzione AWS Consigliata |
| :--- | :--- |
| Protezione ransomware su backup centralizzati multi-servizio | **AWS Backup** + **Backup Vault Lock** + copia Cross-Account |
| Ripristino accidentale `DELETE` su Aurora MySQL in pochi minuti | **Aurora Backtrack** |
| Replica S3 Cross-Region con SLA garantito < 15 minuti | **S3 CRR + Replication Time Control (RTC)** |
| DR veloce per VM on-premises o EC2 con replica continua a blocchi | **AWS Elastic Disaster Recovery (DRS)** |
| Investigare un'istanza difettosa in un ASG senza farla terminare | Mettere l'istanza in stato **`Standby`** (o sospendere `ReplaceUnhealthy`) |
| Raccogliere i log da un'istanza EC2 prima che l'ASG la termini | **ASG Termination Lifecycle Hook** + EventBridge + SSM Run Command |

---

## 6. Internals di ASG: Warm Pools, Health Checks e Lifecycle Hook CLI

### Architettura di un ASG Termination Lifecycle Hook (ASCII)

```text
  [ASG Scale-In Trigger]
            |
            v
  +-----------------------+       EventBridge Rule:
  | Istanza in stato      | ----> "EC2 Instance-terminate Lifecycle Action"
  | Terminating:Wait      |                 |
  | (max 1h / heartbeat)  |                 v
  +-----------------------+       [Lambda / SSM Automation]
            ^                       1. SSM Run Command -> tar & aws s3 cp /var/log/ s3://logs/
            |                       2. record-lifecycle-action-heartbeat (se serve piu' tempo)
            |                       3. complete-lifecycle-action (--lifecycle-action-result CONTINUE)
            +-------------------------------+
            |
            v
  [Terminating:Proceed] -> [Terminated]
```

### Comandi CLI Operativi per ASG, RDS e AWS Backup

```bash
# 1. Creare un Termination Lifecycle Hook sull'ASG (timeout 600s, default CONTINUE)
aws autoscaling put-lifecycle-hook \
  --lifecycle-hook-name "DrainLogsBeforeTerminate" \
  --auto-scaling-group-name "prod-web-asg" \
  --lifecycle-transition "autoscaling:EC2_INSTANCE_TERMINATING" \
  --heartbeat-timeout 600 \
  --default-result "CONTINUE"

# 2. Completare manualmente il Lifecycle Hook dopo il salvataggio log
aws autoscaling complete-lifecycle-action \
  --lifecycle-hook-name "DrainLogsBeforeTerminate" \
  --auto-scaling-group-name "prod-web-asg" \
  --instance-id "i-0123456789abcdef0" \
  --lifecycle-action-result "CONTINUE"

# 3. Isolare un'istanza ASG per troubleshooting senza farla terminare (Standby)
aws autoscaling enter-standby \
  --instance-ids "i-0123456789abcdef0" \
  --auto-scaling-group-name "prod-web-asg" \
  --should-decrement-desired-capacity

# 4. Sospendere i processi ASG durante manutenzione o debug
aws autoscaling suspend-processes \
  --auto-scaling-group-name "prod-web-asg" \
  --scaling-processes HealthCheck ReplaceUnhealthy Terminate

# 5. Testare failover RDS Multi-AZ senza downtime prolungato
aws rds reboot-db-instance \
  --db-instance-identifier "prod-orders-db" \
  --force-failover

# 6. Abilitare AWS Backup Vault Lock in Compliance Mode (immutabile dopo Cooling-off Period)
aws backup put-backup-vault-lock-configuration \
  --backup-vault-name "Prod-Immutable-Vault" \
  --min-retention-days 30 \
  --max-retention-days 365 \
  --changeable-for-days 3
```

> **Trappola d'Esame — AWS Backup Vault Lock**: Il parametro `--changeable-for-days` (minimo 3 giorni, *cooling-off period*) è il periodo di grazia prima che il lock diventi **irrevocabile** (Compliance Mode). Una volta scaduto, **nemmeno l'account Root** può rimuovere il lock o eliminare i recovery point prima della loro scadenza!

---

## 7. Matrice Decisionale: Strategie di Disaster Recovery (RPO / RTO)

| Strategia DR | RPO | RTO | Costo | Architettura AWS Tipica |
| :--- | :--- | :--- | :--- | :--- |
| **Backup & Restore** | Ore | Ore | Minimo | AWS Backup Cross-Region + S3 CRR + CloudFormation/AMI per rebuild |
| **Pilot Light** | Minuti | Decine di minuti | Basso | DB replicato continuamente (RDS Read Replica / Aurora Global DB), compute spento o a capacità 0 |
| **Warm Standby** | Secondi–Minuti | Minuti | Medio | Versione ridotta dell'intero stack sempre attiva in DR Region; scale-out rapido in emergenza |
| **Multi-Site Active/Active** | Quasi 0 | Quasi 0 | Massimo | Entrambe le Region servono traffico live (Route 53 Weighted/Latency + DynamoDB Global Tables / Aurora Global DB) |

### Trappole d'Esame Frequenti (Dominio 2)
1. **ASG `HealthCheckType` = `EC2` vs `ELB`**: Di default un ASG usa `EC2` status checks. Se un'applicazione web va in crash (HTTP 500) ma il sistema operativo è vivo, l'ASG **non sostituirà mai l'istanza** finché non imposti `--health-check-type ELB`!
2. **S3 CRR non replica oggetti esistenti**: Abilitare CRR replica solo i **nuovi** oggetti caricati dopo l'attivazione della regola. Per replicare oggetti pre-esistenti occorre **S3 Batch Replication**.
3. **RDS Automated Backups vs Read Replica**: Se abiliti backup retention = `0` sul Primary, disabiliti Automated Backups, **disabiliti PITR** e **impedisci la creazione di Read Replicas** (che richiedono backup retention >= 1).
4. **Warm Pool di ASG**: Per ridurre i tempi di scale-out di applicazioni pesanti (es. boot OS + download 10 GB di artefatti), usa **EC2 Auto Scaling Warm Pools** con istanze pre-inizializzate in stato `Stopped` o `Hibernated` (paghi solo EBS, non compute).
