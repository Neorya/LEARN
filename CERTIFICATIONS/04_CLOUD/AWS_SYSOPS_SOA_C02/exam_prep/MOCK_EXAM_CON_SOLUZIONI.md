# Mock Exam — AWS Certified SysOps Administrator Associate (SOA-C02)

> **Istruzioni**: 26 domande a scenario realistiche in stile SOA-C02 (inclusi casi avanzati di troubleshooting, configurazione e domande *Multiple Response*) distribuite su tutti i 6 domini ufficiali. Tempo consigliato: **50 minuti**. Apri `<details>` dopo aver scelto la risposta per leggere l'analisi dettagliata di tutte le opzioni.

---

### Domanda 1 — Monitoraggio Memoria RAM e Spazio Disco su EC2
Un SysOps Administrator deve creare un CloudWatch Alarm che notifichi il team Ops ogni volta che l'utilizzo della **RAM** o dello **spazio disco `/var`** supera l'85% su un gruppo di 20 istanze EC2 Amazon Linux 2023. Tuttavia queste metriche non compaiono nella console CloudWatch. Cosa deve fare?

- **A)** Abilitare Detailed Monitoring (intervallo 1 minuto) sulle 20 istanze EC2.
- **B)** Installare e configurare il **CloudWatch Unified Agent** sulle istanze EC2 e associare un IAM Role con la policy `CloudWatchAgentServerPolicy`.
- **C)** Abilitare VPC Flow Logs sulla subnet delle istanze EC2.
- **D)** Creare un CloudWatch Metric Filter sui log di AWS CloudTrail.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: CloudWatch raccoglie nativamente solo metriche a livello hypervisor (CPU, rete, I/O disco). Memoria RAM e spazio disco libero sono metriche a livello OS e richiedono il **CloudWatch Unified Agent** autorizzato tramite IAM Role (`CloudWatchAgentServerPolicy`).
  - **Perché A è sbagliata**: Detailed Monitoring riduce la granularità da 5 min a 1 min per le sole metriche hypervisor, ma non aggiunge RAM né spazio disco.
  - **Perché C è sbagliata**: VPC Flow Logs registra i metadati del traffico di rete IP, non metriche di sistema operativo.
  - **Perché D è sbagliata**: CloudTrail registra chiamate API AWS, non utilizzo di memoria o disco.

</details>

---

### Domanda 2 — Ripristino Automatico EC2 su Guasto Hardware
Un'istanza EC2 critica in produzione che gestisce licenze software vincolate all'IP privato e all'Instance ID subisce periodicamente un fallimento del `StatusCheckFailed_System` a causa di degrado hardware sull'host fisico sottostante. Come configurare un ripristino automatico preservando Instance ID, IP privato, Elastic IP e volumi EBS?

- **A)** Creare un CloudWatch Alarm su `StatusCheckFailed_System >= 1` configurato con l'azione EC2 **`Recover`**.
- **B)** Creare un CloudWatch Alarm su `StatusCheckFailed_Instance >= 1` configurato con l'azione EC2 `Terminate`.
- **C)** Inserire l'istanza in un Auto Scaling Group con capacità 1 per ricrearla con un nuovo Instance ID.
- **D)** Configurare un cron job sull'istanza che esegua `sudo reboot` ogni notte.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: L'azione **EC2 Recover** su un CloudWatch Alarm per `StatusCheckFailed_System` migra automaticamente l'istanza su un nuovo host fisico sano **mantenendo identici Instance ID, IP privato, Elastic IP, metadati e volumi EBS**.
  - **Perché B è sbagliata**: `Terminate` distruggerebbe l'istanza (perdendo Instance ID e licenza) e `StatusCheckFailed_Instance` riguarda errori OS, non guasti hardware host.
  - **Perché C è sbagliata**: Un ASG crea una nuova istanza con nuovo Instance ID e nuovo IP privato, violando il vincolo di licenza.
  - **Perché D è sbagliata**: Un `reboot` mantiene l'istanza sullo **stesso** host fisico guasto.

</details>

---

### Domanda 3 — Accesso Shell Sicuro Senza Bastion Host né Porta 22
Un'azienda deve eliminare i Bastion Host pubblici e chiudere completamente la porta SSH (22) sui Security Groups di tutte le istanze EC2 situate in subnet private isolate (senza accesso Internet). Gli amministratori devono comunque aprire sessioni shell sicure con log completo di tutti i comandi su CloudWatch Logs. Qual è la soluzione?

- **A)** Configurare **AWS Systems Manager Session Manager**, associare `AmazonSSMManagedInstanceCore` alle EC2 e creare i **3 VPC Interface Endpoints** (`ssm`, `ssmmessages`, `ec2messages`).
- **B)** Abilitare EC2 Instance Connect sulle subnet private.
- **C)** Spostare le chiavi SSH `.pem` in AWS Secrets Manager e aprire la porta 22 solo al CIDR della VPC.
- **D)** Installare un server OpenVPN su una subnet pubblica.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **SSM Session Manager** fornisce accesso shell senza porta 22 aperta, senza Bastion Host e senza chiavi SSH, con logging nativo su CloudWatch/S3. In una subnet privata isolata senza NAT Gateway sono necessari i 3 VPC Interface Endpoints (`ssm`, `ssmmessages`, `ec2messages`).
  - **Perché B è sbagliata**: EC2 Instance Connect standard usa comunque SSH porta 22 (e richiede un EC2 Instance Connect Endpoint o IP pubblico) e non offre il logging nativo integrato di Session Manager.
  - **Perché C è sbagliata**: Viola il requisito di chiudere completamente la porta 22.
  - **Perché D è sbagliata**: Introduce un altro host pubblico da gestire (equivalente a un Bastion) e mantiene SSH aperto.

</details>

---

### Domanda 4 — Auto-Remediation Porta SSH 22 Aperta a Internet
Il team di sicurezza richiede che, qualora un ingegnere modifichi per errore un Security Group aprendo la porta 22 a `0.0.0.0/0`, la regola venga rimossa automaticamente entro pochi minuti senza intervento manuale. Quale combinazione di servizi usare con il minimo sforzo operativo?

- **A)** AWS CloudTrail + Amazon Athena schedulato ogni ora.
- **B)** **AWS Config** con la regola gestita `restricted-ssh` configurata con **Auto-Remediation** tramite SSM Automation (`AWS-DisableIncomingSSHOnPort22`).
- **C)** Amazon Inspector con scansione settimanale.
- **D)** AWS Shield Advanced con WAF Web ACL.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **AWS Config** rileva immediatamente la modifica non conforme tramite la regola gestita `restricted-ssh` e innesca nativamente il runbook SSM `AWS-DisableIncomingSSHOnPort22` per rimuovere la regola in autonomia.
  - **Perché A è sbagliata**: Athena è solo uno strumento di query analitica, non esegue remediation automatica.
  - **Perché C è sbagliata**: Inspector verifica vulnerabilità e raggiungibilità ma non rimuove automaticamente regole SG.
  - **Perché D è sbagliata**: Shield e WAF proteggono traffico HTTP/DDoS, non modificano Security Groups di VPC.

</details>

---

### Domanda 5 — Salvare Log Applicativi Prima della Terminazione ASG
Un'applicazione su un Auto Scaling Group scrive file di log locali temporanei. Prima che l'ASG termini un'istanza durante uno scale-in, il team Ops vuole copiare automaticamente questi log su Amazon S3. Come implementare questo comportamento?

- **A)** Configurare un **ASG Termination Lifecycle Hook** che mette l'istanza in stato `Terminating:Wait`, invia un evento a EventBridge e lancia SSM Run Command/Lambda per caricare i log su S3 prima di completare il lifecycle action.
- **B)** Aumentare il Health Check Grace Period dell'ASG a 3600 secondi.
- **C)** Abilitare Scale-In Protection su tutte le istanze dell'ASG.
- **D)** Cambiare la Termination Policy dell'ASG su `OldestInstance`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Un **Termination Lifecycle Hook** sospende la terminazione (`Terminating:Wait`), dando il tempo necessario a EventBridge + SSM Run Command/Lambda di copiare i log su S3 e poi segnalare `CompleteLifecycleAction`.
  - **Perché B è sbagliata**: Il Grace Period riguarda solo la fase di avvio (`Pending`), non la terminazione.
  - **Perché C è sbagliata**: Impedirebbe completamente lo scale-in dell'ASG.
  - **Perché D è sbagliata**: Cambia solo quale istanza viene scelta, non esegue alcuno script prima della terminazione.

</details>

---

### Domanda 6 — Troubleshooting NACL Stateless tramite VPC Flow Logs
Dopo l'applicazione di una nuova Network ACL personalizzata a una subnet web, gli utenti non riescono più a caricare il sito HTTPS (porta 443). I **VPC Flow Logs** mostrano `ACCEPT` per il traffico in ingresso sulla porta 443 verso il server, ma `REJECT` per il traffico in uscita dal server verso porte alte casuali del client (es. 51432). Qual è la causa?

- **A)** Il Security Group del server blocca il traffico di ritorno in uscita.
- **B)** La **NACL è stateless** e manca una regola **Outbound ALLOW per le porte effimere (1024–65535)** verso `0.0.0.0/0`.
- **C)** Manca una rotta verso l'Internet Gateway nella Route Table.
- **D)** L'istanza EC2 non ha un Elastic IP associato.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Le NACL sono **stateless**: consentire TCP 443 in ingresso non autorizza automaticamente i pacchetti di ritorno verso le porte effimere del client (1024–65535). Occorre aggiungere esplicitamente la regola Outbound ALLOW per le porte effimere.
  - **Perché A è sbagliata**: I Security Groups sono stateful: il traffico di risposta a una connessione inbound consentita passa sempre automaticamente.
  - **Perché C e D sono sbagliate**: Se mancasse la rotta IGW o l'IP pubblico, il pacchetto in ingresso non avrebbe raggiunto l'ENI generando `ACCEPT` e risposta `REJECT` nei Flow Logs.

</details>

---

### Domanda 7 — Rilevare Modifiche Manuali su Stack CloudFormation
Un amministratore sospetta che uno sviluppatore abbia modificato manualmente tramite Console AWS le regole di un Security Group e la classe di un'istanza RDS originariamente creati con AWS CloudFormation. Come verificare rapidamente quali proprietà sono cambiate rispetto al template?

- **A)** Eseguire **CloudFormation Drift Detection** sullo stack.
- **B)** Creare un CloudFormation Change Set con lo stesso template attuale.
- **C)** Attivare Termination Protection sullo stack.
- **D)** Esportare lo stack in un CloudFormation StackSet.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **CloudFormation Drift Detection** confronta lo stato reale delle risorse AWS con il template dello stack, evidenziando esattamente le risorse in stato `MODIFIED` o `DELETED` e il diff JSON delle proprietà.
  - **Perché B è sbagliata**: Un Change Set confronta il nuovo template con il *vecchio template* dello stack, **non** con lo stato reale modificato manualmente fuori da CloudFormation.
  - **Perché C e D sono sbagliate**: Non effettuano alcun confronto con lo stato live delle risorse.

</details>

---

### Domanda 8 — Errore ALB HTTP 503 Service Unavailable
Un Application Load Balancer restituisce improvvisamente **HTTP 503 Service Unavailable** a tutti gli utenti. Quale controllo diagnostico deve eseguire per primo il SysOps Administrator?

- **A)** Verificare lo stato dei target nel **Target Group** dell'ALB (probabilmente tutti i target sono `Unhealthy` o il Target Group è vuoto).
- **B)** Aumentare l'Idle Timeout dell'ALB da 60 a 120 secondi.
- **C)** Sostituire l'ALB con un Network Load Balancer.
- **D)** Invalidare la cache di CloudFront.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Su ALB, **HTTP 503** indica quasi sempre che **non ci sono target sani registrati** nel Target Group (health check falliti, porta/path errati o SG bloccato).
  - **Perché B è sbagliata**: Un Idle Timeout troppo basso causa **HTTP 504 Gateway Timeout**, non 503.
  - **Perché C e D sono sbagliate**: Non risolvono il problema dei backend non sani.

</details>

---

### Domanda 9 — Istanza T3 Improvvisamente Lenta Dopo Elaborazione Prolungata
Un'applicazione su una `t3.large` funziona velocemente per le prime due ore del mattino, poi le prestazioni crollano improvvisamente nonostante la CPU risulti bloccata intorno al 30% (baseline). Quale metrica CloudWatch conferma la causa e come risolvere definitivamente?

- **A)** Verificare **`CPUCreditBalance`** (sceso a 0); migrare a un'istanza non-burstable (es. `m6i.large` o `c6i.large`) oppure abilitare **T3 Unlimited**.
- **B)** Verificare `NetworkPacketsOut` e aggiungere un secondo ENI.
- **C)** Verificare `StatusCheckFailed_System` e riavviare l'istanza.
- **D)** Aumentare la dimensione del volume EBS root da 50 GB a 500 GB.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Le istanze burstable (`T2`/`T3`/`T4g`) accumulano crediti CPU quando sono sotto la baseline e li consumano nei picchi. Quando `CPUCreditBalance` arriva a **0** (in modalità Standard), la CPU viene limitata drasticamente alla baseline. Migrare a `M6i`/`C6i` risolve stabilmente il collo di bottiglia.
  - **Perché B, C e D sono sbagliate**: Non sono correlate al throttling CPU della famiglia T.

</details>

---

### Domanda 10 — Backup Immutabili Cross-Account Anti-Ransomware
Un'azienda deve implementare una strategia di backup centralizzata per EBS, RDS ed EFS su 10 account AWS in AWS Organizations. I backup devono essere copiati in un account dedicato di sicurezza e protetti contro qualsiasi eliminazione (anche da parte di un amministratore compromesso). Quale soluzione adottare?

- **A)** Script cron con `aws ec2 create-snapshot` su ogni account.
- **B)** **AWS Backup** gestito tramite AWS Organizations con Backup Plan basati su Tag, copia **Cross-Account** verso un Backup Vault protetto da **AWS Backup Vault Lock (Compliance Mode)**.
- **C)** S3 Versioning su un bucket nell'account di produzione.
- **D)** RDS Automated Backups con retention di 35 giorni.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **AWS Backup** unifica EBS, RDS ed EFS multi-account; la copia Cross-Account isola il blast radius e **Backup Vault Lock in Compliance Mode** garantisce immutabilità WORM anti-ransomware.
  - **Perché A è sbagliata**: Non gestisce RDS/EFS, non offre immutabilità WORM ed è ad altissimo sforzo operativo.
  - **Perché C è sbagliata**: S3 Versioning non fa backup nativi di EBS/RDS/EFS e non è immutabile senza Object Lock Compliance.
  - **Perché D è sbagliata**: Copre solo RDS, non è cross-account e non è protetto da eliminazione malevola del DB senza Vault Lock.

</details>

---

### Domanda 11 — Ridurre i Costi KMS su Bucket S3 ad Alto Traffico
Un bucket Amazon S3 cifrato con SSE-KMS (CMK) riceve 50 milioni di richieste `PutObject` e `GetObject` al giorno. La fattura mensile di AWS KMS è cresciuta in modo anomalo per via delle chiamate `GenerateDataKey` e `Decrypt`. Come ridurre i costi KMS fino al 99% senza indebolire la crittografia?

- **A)** Abilitare **S3 Bucket Keys** sul bucket S3.
- **B)** Passare da SSE-KMS a nessuna crittografia.
- **C)** Abilitare S3 Transfer Acceleration.
- **D)** Creare 10 diverse Customer Managed Keys in KMS.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **S3 Bucket Keys** genera una chiave a livello di bucket derivata da KMS che S3 utilizza temporaneamente per cifrare gli oggetti, riducendo il numero di chiamate API verso KMS (e i relativi costi) fino al **99%**.
  - **Perché B è sbagliata**: Viola i requisiti di sicurezza.
  - **Perché C e D sono sbagliate**: Non riducono il numero di richieste API KMS per oggetto.

</details>

---

### Domanda 12 — Route 53 Health Check per Risorsa Privata in VPC
Un'azienda vuole configurare un failover DNS automatico su Amazon Route 53 basato sullo stato di salute di un database Amazon RDS situato in una **subnet privata** (senza IP pubblico). Perché un Endpoint Health Check diretto di Route 53 fallisce e qual è l'alternativa corretta?

- **A)** I checker di Route 53 operano su Internet pubblico e non possono raggiungere IP privati; creare un **CloudWatch Alarm** sulle metriche RDS e configurare un **Route 53 Health Check che monitora lo stato del CloudWatch Alarm**.
- **B)** Assegnare un Elastic IP pubblico al database RDS in subnet privata.
- **C)** Creare un VPC Gateway Endpoint per Route 53.
- **D)** Usare un Calculated Health Check puntato all'IP privato dell'RDS.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Gli Endpoint Health Check di Route 53 provengono da server pubblici AWS. Per monitorare risorse **private**, si usa un **CloudWatch Alarm** associato a un **Route 53 Health Check basato su CloudWatch Alarm**.
  - **Perché B è sbagliata**: Esporre pubblicamente un DB RDS privato è un gravissimo errore di sicurezza (e in una subnet privata senza IGW non sarebbe comunque raggiungibile).
  - **Perché C è sbagliata**: Non esiste un Gateway Endpoint per Route 53 (solo S3 e DynamoDB).
  - **Perché D è sbagliata**: I Calculated Health Check aggregano altri health check, non raggiungono IP privati.

</details>

---

### Domanda 13 — Patching Automatico Controllato su 300 Istanze EC2
Un SysOps Administrator deve applicare ogni domenica tra le 02:00 e le 04:00 solo le patch di sicurezza critiche approvate da almeno 7 giorni su 300 istanze EC2 (Linux e Windows), garantendo che non più del 10% venga patchato contemporaneamente e interrompendo l'operazione se fallisce più del 5%. Quale configurazione SSM usare?

- **A)** **SSM Patch Manager** con una custom **Patch Baseline** (auto-approval delay 7 giorni), tag `Patch Group`, schedulato tramite **SSM Maintenance Window** con `MaxConcurrency = 10%` e `MaxErrors = 5%`.
- **B)** SSM Session Manager con uno script bash manuale su ogni server.
- **C)** AWS CodeDeploy con deployment In-Place.
- **D)** Creare una nuova AMI ogni domenica con EC2 Image Builder e riavviare manualmente tutte le 300 istanze.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **SSM Patch Manager** + custom **Patch Baseline** (ritardo 7 giorni per sole patch critiche) + **Maintenance Window** con rate control (`MaxConcurrency`/`MaxErrors`) soddisfa ogni singolo requisito in modo nativo e automatizzato.
  - **Perché B, C e D sono sbagliate**: Manuali o progettate per deploy applicativi/AMI piuttosto che patching OS con controllo di concorrenza e ritardo approvazione.

</details>

---

### Domanda 14 — Errore `DELETE_FAILED` su Stack CloudFormation
Durante la cancellazione di uno stack CloudFormation di test, l'operazione fallisce con stato `DELETE_FAILED` sulla risorsa `AWS::S3::Bucket`. Qual è la causa più comune?

- **A)** Il bucket S3 contiene ancora oggetti (o versioni di oggetti) al suo interno.
- **B)** Manca il parametro `--capabilities CAPABILITY_IAM`.
- **C)** Il bucket S3 ha il Default Encryption abilitato.
- **D)** Lo stack non è stato creato con StackSets.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: CloudFormation **non può eliminare un bucket S3 non vuoto** (inclusi oggetti versionati e Delete Markers). Occorre svuotare prima il bucket (oppure aggiungere `DeletionPolicy: Retain` se si vuole mantenerlo).
  - **Perché B è sbagliata**: `CAPABILITY_IAM` è richiesto alla creazione/aggiornamento di risorse IAM, non per cancellare S3.
  - **Perché C e D sono sbagliate**: Non impediscono l'eliminazione di un bucket S3.

</details>

---

### Domanda 15 — Self-Service Infrastrutturale Senza Permessi IAM da Admin
Gli sviluppatori devono poter creare autonomamente ambienti standardizzati (VPC + EC2 + RDS) approvati dal team sicurezza, ma **non devono possedere permessi IAM** per creare direttamente EC2 o RDS fuori dagli standard aziendali. Quale servizio AWS utilizzare?

- **A)** **AWS Service Catalog** con template CloudFormation approvati e un **Launch Constraint** (IAM Role dedicato).
- **B)** AWS CloudFormation dando agli sviluppatori `AdministratorAccess`.
- **C)** AWS Systems Manager Parameter Store.
- **D)** AWS Trusted Advisor.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **AWS Service Catalog** con **Launch Constraints** permette agli utenti finali di lanciare prodotti pre-approvati usando i permessi del ruolo associato al Launch Constraint, senza concedere loro permessi diretti sui servizi sottostanti.
  - **Perché B è sbagliata**: Viola apertamente il principio del privilegio minimo e il requisito aziendale.
  - **Perché C e D sono sbagliate**: Non sono servizi di provisioning self-service.

</details>

---

### Domanda 16 — S3 Replication con SLA Garantito di 15 Minuti
Un'applicazione regolamentata richiede che tutti i nuovi documenti caricati in un bucket S3 in `eu-west-1` siano replicati in `eu-central-1` con uno **SLA garantito del 99,99% entro 15 minuti** e con metriche CloudWatch sul ritardo di replica. Cosa abilitare?

- **A)** S3 Versioning + S3 Cross-Region Replication (CRR) + **S3 Replication Time Control (RTC)**.
- **B)** S3 Transfer Acceleration su entrambi i bucket.
- **C)** S3 Lifecycle Policy verso Glacier Instant Retrieval.
- **D)** S3 Same-Region Replication (SRR).

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **S3 Replication Time Control (RTC)** estende CRR/SRR offrendo lo SLA garantito del 99,99% degli oggetti replicati entro 15 minuti e metriche CloudWatch (`ReplicationLatency`, `OperationsPendingReplication`).
  - **Perché B è sbagliata**: Transfer Acceleration riguarda il traffico client -> S3 via Edge, non la replica tra bucket.
  - **Perché C è sbagliata**: Lifecycle cambia classe di storage, non replica tra Region.
  - **Perché D è sbagliata**: SRR replica nella stessa Region, non tra `eu-west-1` ed `eu-central-1`.

</details>

---

### Domanda 17 — Ottimizzazione Cache Hit Ratio su CloudFront
Un sito di e-commerce dietro Amazon CloudFront registra un **Cache Hit Ratio inferiore al 15%** nonostante le pagine catalogo siano identiche per tutti gli utenti. Analizzando la distribuzione, si nota che la Cache Policy inoltra all'origin tutti gli header HTTP (`All`), tutti i cookie e tutte le query string. Quale azione aumenta drasticamente il Cache Hit Ratio?

- **A)** Modificare la **Cache Policy** di CloudFront per includere nella **Cache Key** solo gli header, cookie e query string strettamente necessari per differenziare il contenuto.
- **B)** Eseguire un'invalidazione `/*` ogni 5 minuti.
- **C)** Disabilitare la compressione Gzip/Brotli su CloudFront.
- **D)** Passare da OAC a S3 Static Website pubblico.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Ogni variazione di header (es. `User-Agent`), cookie di sessione o query string inclusa nella Cache Key crea una voce di cache separata, distruggendo il Cache Hit Ratio. Minimizzare la Cache Key è la tecnica principale di tuning CloudFront.
  - **Perché B è sbagliata**: Invalidare continuamente svuota la cache e peggiora il Cache Hit Ratio (aumentando costi e carico origin).
  - **Perché C e D sono sbagliate**: Non migliorano il Cache Hit Ratio.

</details>

---

### Domanda 18 — Diagnostica Statica di Connettività in VPC
Un'istanza EC2 in Subnet A non riesce a connettersi sulla porta 3306 a un'istanza RDS in Subnet B della stessa VPC. Il team vuole verificare istantaneamente quale Security Group, NACL o Route Table blocca il traffico **senza inviare pacchetti di test reali** sulla rete di produzione. Quale strumento AWS usare?

- **A)** **VPC Reachability Analyzer**.
- **B)** VPC Traffic Mirroring.
- **C)** AWS X-Ray.
- **D)** Amazon GuardDuty.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **VPC Reachability Analyzer** esegue un'analisi statica della configurazione di rete (Route Tables, SG, NACL, TGW, Endpoints) tra sorgente e destinazione senza generare traffico reale, indicando esattamente il componente bloccante.
  - **Perché B è sbagliata**: Traffic Mirroring clona pacchetti live verso un'appliance di ispezione (richiede traffico attivo).
  - **Perché C è sbagliata**: X-Ray traccia chiamate applicative distribuite, non analizza staticamente SG/NACL.
  - **Perché D è sbagliata**: GuardDuty è un servizio di threat detection, non di troubleshooting connettività.

</details>

---

### Domanda 19 — Troubleshooting Cross-Account S3 cifrato con SSE-KMS
Un ruolo IAM `AnalyticsRole` nell'Account B deve leggere file da un bucket Amazon S3 nell'Account A cifrato con una **Customer Managed Key (CMK)** AWS KMS dell'Account A. Il team ha già configurato:
1. IAM Policy su `AnalyticsRole` (Account B) con `s3:GetObject` e `kms:Decrypt`.
2. S3 Bucket Policy (Account A) che autorizza `s3:GetObject` a `AnalyticsRole`.

Nonostante ciò, ogni chiamata `aws s3 cp` restituisce `AccessDenied`. Qual è la causa più probabile e come risolvere?

- **A)** Manca l'autorizzazione per `AnalyticsRole` (o Account B) nella **KMS Key Policy** della CMK nell'Account A per l'azione `kms:Decrypt`.
- **B)** Occorre sostituire la CMK con la chiave gestita `aws/s3` dell'Account A.
- **C)** Manca il permesso `s3:ListAllMyBuckets` nella Bucket Policy.
- **D)** Occorre abilitare S3 Versioning sul bucket dell'Account A.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Per l'accesso **cross-account** a oggetti cifrati con una KMS CMK, la IAM Policy dell'Account B da sola **non è sufficiente**: anche la **KMS Key Policy** nell'Account A deve autorizzare esplicitamente l'Account B (o il ruolo `AnalyticsRole`) a eseguire `kms:Decrypt`.
  - **Perché B è sbagliata**: Le AWS Managed Keys (`aws/s3`) **non possono essere condivise cross-account** (la loro Key Policy non è modificabile).
  - **Perché C e D sono sbagliate**: Non risolvono l'errore di decifratura KMS su `s3:GetObject`.

</details>

---

### Domanda 20 — CloudFormation Bloccato in Stato `UPDATE_ROLLBACK_FAILED`
Un aggiornamento di uno stack CloudFormation di produzione è fallito e il successivo rollback si è bloccato nello stato **`UPDATE_ROLLBACK_FAILED`** perché un amministratore aveva modificato manualmente un Security Group (`AppSG`) fuori da CloudFormation, rendendo impossibile il ripristino automatico. Come sbloccare lo stack con il minimo impatto operativo?

- **A)** Eseguire `aws cloudformation continue-update-rollback` specificando `--resources-to-skip AppSG` per completare il rollback e poi riallineare il Security Group.
- **B)** Eliminare l'intero stack con `delete-stack` e ricreare tutte le risorse da zero.
- **C)** Eseguire `detect-stack-drift` per riparare automaticamente lo stato dello stack.
- **D)** Creare un nuovo Change Set sullo stack attualmente in `UPDATE_ROLLBACK_FAILED`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Quando uno stack è bloccato in `UPDATE_ROLLBACK_FAILED`, l'operazione dedicata è **`ContinueUpdateRollback`** (`aws cloudformation continue-update-rollback --resources-to-skip <LogicalId>`), che salta la risorsa problematica e riporta lo stack in stato stabile `UPDATE_ROLLBACK_COMPLETE`.
  - **Perché B è sbagliata**: Distruggerebbe inutilmente l'intera infrastruttura di produzione.
  - **Perché C è sbagliata**: Drift Detection rileva soltanto le differenze ma non ripara né sblocca uno stack in `UPDATE_ROLLBACK_FAILED`.
  - **Perché D è sbagliata**: Non è possibile creare o eseguire un Change Set finché lo stack è in stato `UPDATE_ROLLBACK_FAILED`.

</details>

---

### Domanda 21 — Errori Intermittenti ALB HTTP 502 Bad Gateway Sotto Carico
Un'applicazione Node.js/Nginx dietro un Application Load Balancer (con Idle Timeout di default a **60 secondi**) genera errori **HTTP 502 Bad Gateway** intermittenti durante i picchi di traffico, mentre tutti i target risultano `Healthy` e le CPU sono al 25%. Analizzando i log del backend si osservano connessioni chiuse dal server applicativo dopo 5 secondi di inattività. Qual è la causa e la soluzione?

- **A)** Race condition sul **Keep-Alive Timeout**: il backend chiude la connessione TCP prima che l'ALB lo faccia; configurare il **Keep-Alive Timeout del backend a un valore superiore all'Idle Timeout dell'ALB** (es. 65 secondi).
- **B)** Aumentare l'Idle Timeout dell'ALB a 300 secondi lasciando invariato il backend a 5 secondi.
- **C)** Cambiare il Target Group dell'ALB da `instance` a `ip`.
- **D)** Aggiungere una regola WAF Rate-Based sull'ALB.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Se il Keep-Alive Timeout del backend (es. 5s su Node.js default) è **inferiore** all'Idle Timeout dell'ALB (60s), l'ALB tenta di riutilizzare una connessione TCP proprio mentre il backend invia `FIN/RST`, generando **HTTP 502 Bad Gateway**. La best practice AWS è impostare il Keep-Alive del backend **maggiore** dell'Idle Timeout dell'ALB (es. 65s vs 60s).
  - **Perché B è sbagliata**: Aumentare l'Idle Timeout dell'ALB aggrava il mismatch invece di risolverlo.
  - **Perché C e D sono sbagliate**: Non risolvono la chiusura prematura delle connessioni TCP keep-alive.

</details>

---

### Domanda 22 — (Multiple Response — Scegli 2) Troubleshooting Istanza ASG Senza Causare Downtime
Un'istanza EC2 all'interno di un Auto Scaling Group di produzione dietro un ALB mostra un memory leak intermittente. Il SysOps Administrator deve isolare l'istanza per collegarsi via SSM Session Manager e analizzare i dump di memoria **senza che l'ALB le invii nuovo traffico** e **senza che l'ASG la termini automaticamente** durante l'indagine. Quali **DUE** azioni può combinare o scegliere correttamente?

- **A)** Mettere l'istanza in stato **`Standby`** (`aws autoscaling enter-standby`), che la deregistra dall'ALB e impedisce all'ASG di terminarla per health check.
- **B)** Impostare `--should-decrement-desired-capacity` (oppure lasciare che l'ASG lanci un'istanza sostitutiva se non si decrementa la capacità) per mantenere la capacità di produzione integra.
- **C)** Ridurre l'Health Check Grace Period dell'ASG a 10 secondi.
- **D)** Abilitare Termination Protection sull'istanza EC2 (impedisce all'ASG di inviarle traffico).
- **E)** Modificare la Termination Policy dell'ASG in `NewestInstance`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposte corrette: A e B**
  - **Perché A e B sono corrette**: Mettere un'istanza in **`Standby`** la rimuove automaticamente dal Target Group dell'ALB (nessun nuovo traffico) e sospende i controlli di salute ASG su di essa. Scegliendo di **non** decrementare la desired capacity (o gestendo opportunamente `enter-standby`), l'ASG lancia subito un'istanza sostitutiva per preservare la capacità di produzione.
  - **Perché C è sbagliata**: Ridurre il Grace Period aumenta il rischio di *thrashing* sulle nuove istanze.
  - **Perché D è sbagliata**: EC2 Termination Protection non deregistra l'istanza dall'ALB e l'ASG fallirebbe comunque i tentativi di sostituzione senza togliere traffico.
  - **Perché E è sbagliata**: Cambia solo l'ordine di scale-in, non isola l'istanza dal traffico né dai health check.

</details>

---

### Domanda 23 — Risoluzione DNS Ibrida Bidirezionale tra VPC e Data Center On-Premises
Un'azienda ha collegato la propria VPC AWS al data center on-premises tramite AWS Direct Connect. Le istanze EC2 nella VPC devono risolvere i nomi del dominio interno on-premises (`corp.local`), mentre i server on-premises devono risolvere i record nella **Route 53 Private Hosted Zone** (`aws.internal`). Quale architettura implementare?

- **A)** Creare un **Route 53 Resolver Outbound Endpoint** con una **Forwarding Rule** per `corp.local` verso i DNS on-premises, e un **Route 53 Resolver Inbound Endpoint** a cui i DNS on-premises inoltrano le query per `aws.internal`.
- **B)** Creare un VPC Gateway Endpoint per Route 53 e associarlo alla Route Table privata.
- **C)** Rendere pubblica la Route 53 Hosted Zone `aws.internal` e aprire la porta UDP 53 sull'Internet Gateway.
- **D)** Configurare DHCP Option Sets nella VPC puntando solo ai DNS on-premises.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **Outbound Endpoint + Forwarding Rule** consente alle risorse in VPC di inoltrare query verso DNS on-premises (`corp.local`); **Inbound Endpoint** fornisce indirizzi IP privati (ENI) dentro la VPC a cui i server DNS on-premises possono inoltrare query per risolvere la Private Hosted Zone (`aws.internal`).
  - **Perché B è sbagliata**: Non esistono Gateway Endpoint per Route 53.
  - **Perché C è sbagliata**: Espone record DNS interni su Internet pubblico, violando la sicurezza.
  - **Perché D è sbagliata**: Se si sostituisce il DNS della VPC con soli DNS on-premises, si perde la risoluzione nativa delle Private Hosted Zones e degli endpoint privati AWS (`.2`).

</details>

---

### Domanda 24 — Scaling ASG Basato su Memoria RAM Aggregata
Un SysOps Administrator ha installato il **CloudWatch Unified Agent** su tutte le istanze di un Auto Scaling Group per raccogliere `mem_used_percent`, ma nella console CloudWatch vede la metrica solo per singola `InstanceId` e non riesce a creare un allarme/scaling policy sulla **media della RAM dell'intero ASG**. Cosa manca nel file `amazon-cloudwatch-agent.json`?

- **A)** Aggiungere `"AutoScalingGroupName": "${aws:AutoScalingGroupName}"` in `append_dimensions` e `["AutoScalingGroupName"]` in **`aggregation_dimensions`**.
- **B)** Abilitare Detailed Monitoring a 1 minuto sull'Auto Scaling Group.
- **C)** Cambiare `StorageResolution` da 60 a 1 secondo.
- **D)** Installare l'agente AWS X-Ray sulle istanze EC2.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Per aggregare metriche custom del CloudWatch Agent a livello di Auto Scaling Group (invece che solo per singola istanza), bisogna includere `${aws:AutoScalingGroupName}` in `append_dimensions` e dichiarare `["AutoScalingGroupName"]` in **`aggregation_dimensions`**.
  - **Perché B, C e D sono sbagliate**: Non abilitano l'aggregazione delle metriche OS per dimensione ASG.

</details>

---

### Domanda 25 — EBS `gp2` e EFS in Sofferenza di Throughput + Zero Downtime
Un'applicazione di elaborazione immagini su EC2 usa un volume EBS `gp2` da 100 GB per lo scratch disk e un file system Amazon EFS (in modalità *Bursting Throughput* con 15 GB di file) per condividere i risultati. Durante i picchi serali, `VolumeQueueLength` schizza in alto mentre **`BurstBalance`** su EBS e **`BurstCreditBalance`** su EFS crollano a **0**. Quale coppia di interventi risolve entrambi i colli di bottiglia **senza downtime** e con il miglior rapporto costi/prestazioni?

- **A)** Migrare online il volume EBS da `gp2` a **`gp3`** (`aws ec2 modify-volume`, 3.000 IOPS base indipendenti dalla taglia) e passare EFS alla modalità **Elastic Throughput**.
- **B)** Aumentare la dimensione del volume `gp2` a 2 TB e riempire EFS con 1 TB di file dummy per aumentare il burst credit.
- **C)** Smontare il volume EBS, creare uno snapshot, ricrearlo come `st1` e sostituire EFS con un bucket S3 montato via FUSE.
- **D)** Riavviare l'istanza EC2 ogni sera alle 19:00 per azzerare le code I/O.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: `gp3` fornisce **3.000 IOPS e 125 MB/s di baseline** indipendentemente dalla capacità (e costa ~20% in meno di `gp2`), applicabile online con zero downtime. Su EFS, **Elastic Throughput** scala automaticamente il throughput in base al carico reale senza dipendere dalla dimensione dei dati memorizzati né dai burst credits.
  - **Perché B è sbagliata**: Soluzione anti-pattern e costosissima (pagheresti TB inutili di storage).
  - **Perché C è sbagliata**: Causa downtime e `st1` non è adatto a random I/O / volumi boot.
  - **Perché D è sbagliata**: Un riavvio causa downtime e non ripristina i crediti di burst di EBS/EFS.

</details>

---

### Domanda 26 — (Multiple Response — Scegli 2) FinOps: Rightsizing con RAM e Blocco Automatico Budget
Il CFO richiede due controlli FinOps operativi in un ambiente multi-account:
1. Ottenere raccomandazioni automatiche di **rightsizing EC2** che tengano conto anche dell'utilizzo reale della **memoria RAM**.
2. Impedire automaticamente agli sviluppatori dell'account Dev di lanciare nuove istanze EC2 non appena la spesa mensile supera l'85% del budget previsto.

Quali **DUE** azioni soddisfano esattamente entrambi i requisiti?

- **A)** Abilitare **AWS Compute Optimizer** e installare il **CloudWatch Unified Agent** sulle istanze EC2 per fornire le metriche RAM.
- **B)** Configurare **AWS Budgets** con una **Budget Action** all'85% che applica una IAM Policy / SCP di `Deny` su `ec2:RunInstances`.
- **C)** Abilitare AWS CloudTrail Insights nell'account Dev.
- **D)** Creare una S3 Lifecycle Policy su AWS Cost and Usage Report (CUR).
- **E)** Abilitare AWS Trusted Advisor Basic Support per bloccare automaticamente `ec2:RunInstances`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposte corrette: A e B**
  - **Perché A e B sono corrette**: **AWS Compute Optimizer** genera raccomandazioni di rightsizing EC2 e integra nativamente la **RAM** se il **CloudWatch Unified Agent** pubblica le metriche di memoria. **AWS Budgets Actions** permette di applicare automaticamente una IAM Policy/SCP o fermare istanze al superamento della soglia di budget (85%).
  - **Perché C è sbagliata**: CloudTrail Insights rileva anomalie API, non applica blocchi di budget né fa rightsizing RAM.
  - **Perché D è sbagliata**: Riguarda solo l'archiviazione dei report di fatturazione.
  - **Perché E è sbagliata**: Trusted Advisor non applica policy `Deny` automatiche (e il piano Basic include solo controlli limitati).

</details>
