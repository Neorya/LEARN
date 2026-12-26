# Mock Exam — AWS Certified Solutions Architect Associate (SAA-C03)

> **Istruzioni**: 26 domande a scenario realistiche in stile SAA-C03 (copertura bilanciata di tutti i 4 domini, inclusi scenari avanzati Multiple Response, PBQ e Troubleshooting). Tempo consigliato: **50 minuti**. Apri il blocco `<details>` dopo aver scelto la tua risposta per leggere l'analisi completa di tutte le opzioni.

---

### Domanda 1 — Accesso S3 Cross-Account con KMS
Un'azienda ha un bucket Amazon S3 nell'Account A contenente report finanziari cifrati con SSE-KMS. Un'applicazione nell'Account B deve leggere questi oggetti tramite un IAM Role. Anche se il ruolo ha `s3:GetObject` nella propria IAM Policy e la S3 Bucket Policy consente `s3:GetObject` al ruolo dell'Account B, le richieste restituiscono `Access Denied`. Qual è la causa più probabile e come risolvere?

- **A)** Gli oggetti sono cifrati con la AWS Managed Key (`aws/s3`); ricifrarli usando una Customer Managed Key (CMK) e concedere `kms:Decrypt` sia nella KMS Key Policy sia nella IAM Policy del ruolo nell'Account B.
- **B)** Abilitare S3 Versioning e Cross-Region Replication dal bucket dell'Account A verso un bucket nell'Account B.
- **C)** Aggiungere una VPC Endpoint Policy sull'Account B per consentire il traffico KMS verso l'Account A.
- **D)** Creare una Service Control Policy (SCP) in AWS Organizations per forzare `kms:Decrypt` su entrambi gli account.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Le AWS Managed Keys (`aws/s3`) hanno una Key Policy immutabile che **non consente accessi cross-account**. Per decifrare oggetti SSE-KMS da un altro account è obbligatorio usare una **Customer Managed Key (CMK)** e autorizzare `kms:Decrypt` sia nella Key Policy (nell'Account A) sia nella IAM Policy del chiamante (nell'Account B).
  - **Perché B è sbagliata**: Versioning e CRR non risolvono un errore di autorizzazione KMS e duplicano inutilmente i dati.
  - **Perché C è sbagliata**: Una VPC Endpoint Policy restringe il traffico di rete, non concede permessi cross-account su una AWS Managed Key.
  - **Perché D è sbagliata**: Le SCP sono guardrail che definiscono il limite massimo dei permessi, **non concedono mai permessi** (*Allow* effettivo).

</details>

---

### Domanda 2 — Riduzione Costi NAT Gateway
Un'applicazione di elaborazione dati gira su un fleet di istanze EC2 in subnet private e scarica/carica circa 50 TB al mese su Amazon S3. Il team FinOps nota un costo mensile elevatissimo legato al NAT Gateway. Quale modifica architetturale elimina quasi totalmente questo costo con il minimo sforzo operativo?

- **A)** Spostare le istanze EC2 nelle subnet pubbliche e assegnare loro Elastic IP.
- **B)** Configurare un **VPC Gateway Endpoint** per Amazon S3 e aggiornare le Route Table delle subnet private.
- **C)** Sostituire il NAT Gateway con un'istanza NAT auto-gestita su EC2 `t3.micro`.
- **D)** Configurare un VPC Interface Endpoint per S3 in tutte le Availability Zone.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Un **Gateway VPC Endpoint** per Amazon S3 (e DynamoDB) è **completamente gratuito** (zero costi orari e zero costi per GB elaborato) e instrada il traffico direttamente sulla backbone AWS bypassando il NAT Gateway.
  - **Perché A è sbagliata**: Esporre istanze applicative in subnet pubbliche viola le best practice di sicurezza (superficie d'attacco) e non risolve la gestione degli IP.
  - **Perché C è sbagliata**: Un'istanza NAT `t3.micro` crea un collo di bottiglia enorme per 50 TB/mese, introduce carico operativo (patching, HA) ed è un anti-pattern moderno.
  - **Perché D è sbagliata**: Un Interface Endpoint per S3 ha costi orari per AZ e costi per GB elaborato; serve solo per casi specifici (es. accesso privato da on-premises via VPN/DX), non per risparmiare da EC2 in VPC.

</details>

---

### Domanda 3 — Rotazione Automatica Credenziali Database
Un'applicazione web ospitata su Amazon ECS Fargate si connette a un database Amazon Aurora PostgreSQL. Il team di sicurezza richiede che la password del database sia archiviata in modo cifrato e ruotata automaticamente ogni 30 giorni con il **minimo sforzo operativo**. Quale soluzione scegliere?

- **A)** Salvare la password in AWS Systems Manager Parameter Store (SecureString) e abilitare la rotazione nativa ogni 30 giorni.
- **B)** Salvare la password come variabile d'ambiente nella Task Definition di ECS cifrata con KMS.
- **C)** Archiviare le credenziali in **AWS Secrets Manager** e abilitare la rotazione automatica nativa ogni 30 giorni per Aurora.
- **D)** Salvare le credenziali in un file cifrato su Amazon S3 e usare EventBridge per triggerare uno script EC2 mensile.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: C**
  - **Perché C è corretta**: **AWS Secrets Manager** offre integrazione nativa chiavi in mano per la rotazione automatica delle credenziali di RDS, Aurora, Redshift e DocumentDB, soddisfacendo il requisito di minimo sforzo operativo.
  - **Perché A è sbagliata**: SSM Parameter Store **non ha rotazione automatica nativa**; bisognerebbe scrivere e mantenere una funzione Lambda personalizzata + EventBridge.
  - **Perché B è sbagliata**: Le variabili d'ambiente statiche non ruotano la password sul database e risultano visibili a chi può descrivere la Task Definition.
  - **Perché D è sbagliata**: Soluzione artigianale, fragile e ad alto overhead operativo.

</details>

---

### Domanda 4 — Protezione IP Statico e Failover Istantaneo per App Finanziaria
Un'azienda fintech espone un'API TCP/HTTPS in due Region AWS (`eu-west-1` e `us-east-1`). I firewall dei clienti bancari richiedono di mettere in whitelist **indirizzi IP statici** fissi e pretendono un failover regionale automatico in meno di 60 secondi senza problemi di caching DNS. Quale servizio posizionare davanti agli ALB regionali?

- **A)** Amazon CloudFront con Origin Groups.
- **B)** Amazon Route 53 con Failover Routing Policy e TTL di 60 secondi.
- **C)** **AWS Global Accelerator** con endpoint group nelle due Region.
- **D)** Network Load Balancer cross-region in `eu-west-1`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: C**
  - **Perché C è corretta**: **AWS Global Accelerator** fornisce **2 indirizzi IP Anycast statici globali** (perfetti per whitelisting), supporta TCP/UDP, instrada il traffico sulla backbone AWS ed esegue il failover tra Region in **meno di 1 minuto** bypassando completamente il caching DNS dei client.
  - **Perché A è sbagliata**: CloudFront non fornisce 2 IP statici dedicati globali standard per TCP puro (è L7 HTTP/HTTPS con range IP dinamici/ampi).
  - **Perché B è sbagliata**: Anche con TTL basso, alcuni resolver DNS aziendali ignorano il TTL causando cache stale, e Route 53 non fornisce IP statici Anycast unici per due Region.
  - **Perché D è sbagliata**: Un NLB è una risorsa regionale, non può avere target ALB in una Region diversa con failover globale Anycast.

</details>

---

### Domanda 5 — Storage Condiviso Multi-AZ per Applicazione Linux
Un'applicazione CMS basata su PHP gira su istanze EC2 Linux in un Auto Scaling Group distribuito su 3 Availability Zone. Tutti i server devono leggere e scrivere contemporaneamente sugli stessi file multimediali tramite protocollo POSIX/NFS con scalabilità elastica automatica. Quale servizio di storage scegliere?

- **A)** Amazon EBS io2 con Multi-Attach abilitato.
- **B)** **Amazon EFS** (Elastic File System) montato sulle istanze EC2 in tutte e 3 le AZ.
- **C)** Amazon FSx for Windows File Server.
- **D)** Amazon S3 montato direttamente come filesystem locale su ogni EC2.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **Amazon EFS** è un file system NFSv4 POSIX gestito, elastico e **nativamente Multi-AZ**, montabile simultaneamente da migliaia di istanze Linux in AZ diverse.
  - **Perché A è sbagliata**: EBS Multi-Attach funziona **solo all'interno di una singola AZ** (non su 3 AZ) e richiede un cluster-aware file system (non ext4/xfs standard).
  - **Perché C è sbagliata**: FSx for Windows usa il protocollo SMB per Windows/Active Directory, non NFS/POSIX per Linux.
  - **Perché D è sbagliata**: S3 è object storage, non un file system POSIX nativo per scritture concorrenti da un CMS PHP.

</details>

---

### Domanda 6 — Picco di Connessioni Lambda verso RDS
Un'applicazione serverless usa API Gateway e AWS Lambda per scrivere ordini in un database Amazon RDS for PostgreSQL. Durante i picchi promozionali, migliaia di invocazioni Lambda simultanee esauriscono il limite massimo di connessioni di PostgreSQL causando errori `Too many connections`. Qual è la soluzione più efficace con il minimo impatto sul codice?

- **A)** Aggiungere **Amazon RDS Proxy** tra le funzioni Lambda e il database RDS.
- **B)** Abilitare RDS Multi-AZ per raddoppiare il numero di connessioni in scrittura disponibili.
- **C)** Aumentare la memoria della funzione Lambda da 512 MB a 10 GB.
- **D)** Creare 5 RDS Read Replicas e indirizzare le scritture sulle repliche.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **Amazon RDS Proxy** è un proxy gestito che implementa il **connection pooling e multiplexing**, permettendo a migliaia di Lambda effimere di riutilizzare un pool controllato di connessioni verso RDS, riducendo anche i tempi di failover.
  - **Perché B è sbagliata**: RDS Multi-AZ mantiene uno standby passivo per HA; non accetta connessioni applicative né raddoppia la capacità.
  - **Perché C è sbagliata**: Aumentare la RAM della Lambda aumenta CPU/rete ma non riduce il numero di connessioni aperte verso il DB.
  - **Perché D è sbagliata**: Le Read Replicas servono solo per le **letture**, non per le scritture di nuovi ordini.

</details>

---

### Domanda 7 — Bloccare un Singolo IP Malevolo a Livello VPC
Durante un incidente di sicurezza su un'applicazione TCP proprietaria esposta su una VPC, il team SOC rileva un indirizzo IP specifico (`198.51.100.42/32`) che esegue scansioni aggressive contro una subnet applicativa. Come bloccare immediatamente questo singolo IP a livello di rete VPC?

- **A)** Aggiungere una regola `DENY` per `198.51.100.42/32` nel Security Group delle istanze EC2.
- **B)** Aggiungere una regola `DENY` con numero di regola basso (es. 50) nella **Network ACL (NACL)** associata alla subnet.
- **C)** Abilitare AWS WAF direttamente sul Security Group delle istanze EC2.
- **D)** Modificare la Route Table della subnet per instradare `198.51.100.42/32` verso l'Internet Gateway.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Le **Network ACL (NACL)** supportano regole esplicite di **DENY** valutate in ordine numerico crescente. Inserire una regola Deny con numero basso (inferiore alla regola Allow esistente) blocca istantaneamente il traffico da quell'IP verso la subnet.
  - **Perché A è sbagliata**: I Security Groups supportano **solo regole ALLOW**; non è possibile creare una regola Deny.
  - **Perché C è sbagliata**: AWS WAF lavora a Layer 7 (HTTP/HTTPS) e si associa a CloudFront, ALB, API Gateway o AppSync — non ai Security Groups né a protocolli TCP proprietari.
  - **Perché D è sbagliata**: Instradare verso l'IGW non blocca il traffico in ingresso.

</details>

---

### Domanda 8 — S3 Compliance WORM Immutabile
Una banca deve archiviare contratti firmati su Amazon S3 per 7 anni. Le normative impongono che nessun utente — **nemmeno l'account Root AWS** — possa modificare o cancellare i file prima della scadenza dei 7 anni. Come configurare S3?

- **A)** Abilitare S3 Versioning e MFA Delete sul bucket.
- **B)** Abilitare **S3 Object Lock in Compliance Mode** con un periodo di retention di 7 anni.
- **C)** Abilitare S3 Object Lock in Governance Mode con un periodo di retention di 7 anni.
- **D)** Applicare una S3 Bucket Policy con `Explicit Deny` su `s3:DeleteObject` per `Principal: "*"`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **S3 Object Lock in Compliance Mode** garantisce immutabilità WORM (Write-Once-Read-Many) assoluta: **nessuno**, incluso l'utente Root dell'account AWS, può eliminare o accorciare la retention di una versione protetta.
  - **Perché A è sbagliata**: MFA Delete richiede un token MFA ma l'utente Root dotato di MFA può comunque eliminare gli oggetti.
  - **Perché C è sbagliata**: In Governance Mode, utenti con permesso speciale (`s3:BypassGovernanceRetention`) o Root possono rimuovere il blocco.
  - **Perché D è sbagliata**: L'utente Root può sempre modificare o eliminare la Bucket Policy stessa e poi cancellare i file.

</details>

---

### Domanda 9 — Accesso S3 Imprevedibile e Cost Optimization
Un'azienda archivia 200 TB di dataset scientifici in un bucket S3. I ricercatori accedono ai file in modo del tutto imprevedibile: alcuni dataset vengono letti intensamente per settimane e poi ignorati per mesi, per poi essere riletti improvvisamente. Il team vuole ridurre i costi di storage senza impattare le prestazioni e senza gestire regole manuali. Quale classe S3 scegliere?

- **A)** S3 Standard-IA con Lifecycle verso Glacier Flexible Retrieval dopo 30 giorni.
- **B)** **S3 Intelligent-Tiering**.
- **C)** S3 One Zone-IA.
- **D)** S3 Glacier Instant Retrieval.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **S3 Intelligent-Tiering** monitora automaticamente i pattern di accesso e sposta gli oggetti tra tier Frequent, Infrequent e Archive Instant Access senza costi di recupero (*zero retrieval fees*) e senza impatto sulle prestazioni, ideale per **accessi sconosciuti o imprevedibili**.
  - **Perché A è sbagliata**: Se i file vengono riletti dopo 30 giorni, Glacier Flexible Retrieval introduce ore di attesa e retrieval fee elevate.
  - **Perché C è sbagliata**: One Zone-IA riduce la resilienza a una sola AZ e applica retrieval fee a ogni lettura.
  - **Perché D è sbagliata**: Glacier Instant Retrieval ha retrieval fee alte e durata minima di 90 giorni, svantaggioso se i file tornano ad essere letti frequentemente.

</details>

---

### Domanda 10 — Disaccoppiamento con Ordine Garantito e Zero Duplicati
Un sistema di trading invia ordini di acquisto/vendita da un frontend verso un cluster di worker backend. È fondamentale che gli ordini dello stesso cliente vengano elaborati **esattamente nell'ordine di arrivo** e **senza mai elaborare lo stesso ordine due volte**. Quale servizio scegliere?

- **A)** Amazon SQS Standard Queue con Long Polling.
- **B)** **Amazon SQS FIFO Queue** configurata con `MessageGroupId` per cliente e Deduplicazione abilitata.
- **C)** Amazon SNS Standard Topic collegato a una funzione Lambda.
- **D)** Amazon EventBridge Default Event Bus.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **SQS FIFO** garantisce l'ordinamento rigoroso (*First-In-First-Out*) all'interno di ciascun `MessageGroupId` e l'elaborazione **Exactly-Once** tramite finestra di deduplicazione di 5 minuti.
  - **Perché A è sbagliata**: SQS Standard offre consegna *At-Least-Once* (duplicati possibili) e ordinamento solo *best-effort*.
  - **Perché C è sbagliata**: SNS Standard non garantisce l'ordine né la deduplicazione.
  - **Perché D è sbagliata**: EventBridge non garantisce l'ordinamento stretto né la consegna *Exactly-Once* (è *At-Least-Once*).

</details>

---

### Domanda 11 — Calcolo HPC a Bassissima Latenza
Un istituto di ricerca deve eseguire simulazioni fluidodinamiche MPI su 16 istanze EC2 `c6i.16xlarge` che scambiano enormi volumi di dati tra nodi richiedendo la **minima latenza di rete e la massima banda possibile (fino a 100 Gbps)**. Quale configurazione EC2 scegliere?

- **A)** Distribuire le 16 istanze in un **Cluster Placement Group** all'interno di una singola AZ con Elastic Fabric Adapter (EFA).
- **B)** Distribuire le 16 istanze in uno **Spread Placement Group** su 2 AZ.
- **C)** Distribuire le 16 istanze in un **Partition Placement Group** su 3 AZ.
- **D)** Eseguire le simulazioni in un Auto Scaling Group Multi-AZ dietro un Network Load Balancer.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Il **Cluster Placement Group** posiziona le istanze vicine nello stesso rack/AZ massimizzando throughput di rete e minimizzando la latenza; abbinato a **EFA** è il gold standard per workload HPC/MPI.
  - **Perché B è sbagliata**: Spread Placement Group separa fisicamente le istanze su rack diversi (massimo 7 per AZ) aumentando la latenza, progettato per HA e non per HPC.
  - **Perché C è sbagliata**: Partition Placement Group serve per workload distribuiti fault-tolerant (HDFS, Cassandra, Kafka), non per minima latenza inter-nodo.
  - **Perché D è sbagliata**: Distribuire nodi MPI su più AZ e dietro un NLB introduce latenza inaccettabile per simulazioni HPC.

</details>

---

### Domanda 12 — Riduzione Costi e Tempi delle Query su S3
Un team di data analyst esegue ogni giorno decine di query SQL ad-hoc tramite Amazon Athena su 10 TB di log JSON non compressi salvati in un singolo prefisso S3. Le query sono lente e i costi mensili di Athena stanno esplodendo. Quali due azioni combinate risolvono meglio il problema?

- **A)** Convertire i file JSON in formato colonnare **Apache Parquet** compresso (es. Snappy) tramite AWS Glue e **partizionare** i dati su S3 per data (`year=/month=/day=`).
- **B)** Spostare tutti i file JSON su S3 Glacier Instant Retrieval.
- **C)** Abilitare S3 Transfer Acceleration sul bucket dei log.
- **D)** Replicare i file JSON in una seconda Region con S3 CRR.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Athena fattura **\$5 per TB di dati scansionati**. Convertire JSON in **Apache Parquet** (formato colonnare compresso) riduce i dati scansionati del 70–90% perché legge solo le colonne richieste nella `SELECT`; il **partizionamento** elimina intere cartelle non pertinenti nella `WHERE`.
  - **Perché B è sbagliata**: Athena non riduce i dati scansionati cambiando classe S3 (e Glacier introduce retrieval fee).
  - **Perché C è sbagliata**: Transfer Acceleration accelera upload/download via Internet da client remoti, non le query interne di Athena.
  - **Perché D è sbagliata**: CRR raddoppia i costi di storage senza migliorare le prestazioni di Athena.

</details>

---

### Domanda 13 — Connettività Scalabile per 40 VPC e Data Center On-Premises
Un gruppo industriale gestisce 40 VPC distribuite su 15 account AWS e deve connetterle tra loro (routing transitivo controllato) e al data center on-premises collegato via AWS Direct Connect. L'architettura attuale basata su VPC Peering è diventata ingestibile. Quale servizio introdurre?

- **A)** Creare una mesh completa di VPC Peering automatizzata via Lambda.
- **B)** Implementare un **AWS Transit Gateway** condiviso tra gli account tramite **AWS RAM**, collegando tutte le VPC e il Direct Connect Gateway.
- **C)** Configurare un VPC Interface Endpoint in ogni VPC.
- **D)** Creare una Site-to-Site VPN separata tra ogni VPC e il data center.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **AWS Transit Gateway** funge da router hub-and-spoke centrale altamente scalabile che supporta **routing transitivo**, segmentazione tramite Route Tables e condivisione multi-account tramite **AWS Resource Access Manager (RAM)**.
  - **Perché A è sbagliata**: Una mesh completa di 40 VPC richiede $40 \times 39 / 2 = 780$ connessioni peering, priva di routing transitivo e non connette direttamente Direct Connect in modo centralizzato.
  - **Perché C è sbagliata**: Gli Interface Endpoint espongono singoli servizi via PrivateLink, non forniscono routing IP transitivo tra 40 VPC e on-premises.
  - **Perché D è sbagliata**: 40 VPN separate non risolvono la comunicazione tra VPC e non sfruttano il Direct Connect esistente.

</details>

---

### Domanda 14 — Sicurezza S3 + CloudFront
Un'azienda distribuisce contenuti video riservati tramite Amazon CloudFront con origine un bucket Amazon S3. Un audit di sicurezza rileva che gli utenti possono ancora scaricare i file usando direttamente l'URL pubblico del bucket S3, aggirando le regole di geo-restriction e WAF configurate su CloudFront. Come correggere l'architettura?

- **A)** Abilitare S3 Static Website Hosting sul bucket e bloccare gli IP pubblici via NACL.
- **B)** Abilitare **S3 Block Public Access**, configurare **CloudFront Origin Access Control (OAC)** e aggiornare la S3 Bucket Policy per consentire l'accesso solo alla distribuzione CloudFront.
- **C)** Spostare il bucket S3 in una subnet privata della VPC.
- **D)** Generare un certificato ACM in `eu-central-1` e associarlo al bucket S3.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **Origin Access Control (OAC)** (successore moderno di OAI) consente a CloudFront di autenticarsi verso un bucket S3 completamente privato (con Block Public Access attivo), impedendo qualsiasi accesso diretto all'URL S3.
  - **Perché A è sbagliata**: Static Website Hosting richiede accesso pubblico e non supporta OAC; inoltre S3 non vive in una subnet con NACL.
  - **Perché C è sbagliata**: S3 è un servizio regionale gestito da AWS, non può essere "spostato dentro una subnet privata".
  - **Perché D è sbagliata**: I certificati ACM per CloudFront devono essere in `us-east-1`, e un certificato TLS non impedisce l'accesso diretto al bucket S3.

</details>

---

### Domanda 15 — Disaster Recovery con RTO/RPO di Pochi Minuti
Un'applicazione e-commerce mission-critical in `eu-west-1` richiede un piano di Disaster Recovery in `eu-central-1` con **RPO < 5 minuti** e **RTO < 15 minuti**, mantenendo i costi significativamente più bassi rispetto a un'architettura Active-Active completa. Quale strategia scegliere?

- **A)** Backup & Restore con snapshot giornalieri copiati in `eu-central-1`.
- **B)** **Warm Standby** (o Pilot Light con Aurora Global Database) con stack applicativo ridotto sempre attivo in `eu-central-1` e failover DNS via Route 53.
- **C)** Multi-Site Active-Active a piena capacità in entrambe le Region.
- **D)** Single-Region Multi-AZ con RDS Multi-AZ e Auto Scaling Group su 3 AZ.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: **Warm Standby** mantiene il database replicato continuamente (RPO di secondi/minuti) e una versione *scaled-down* dell'applicazione sempre accesa pronta a scalare in pochi minuti (RTO < 15 min) con costi molto inferiori al Multi-Site Active-Active.
  - **Perché A è sbagliata**: Snapshot giornalieri implicano RPO fino a 24 ore e RTO di ore per il provisioning da zero.
  - **Perché C è sbagliata**: Viola il vincolo di contenere i costi rispetto a un Active-Active completo.
  - **Perché D è sbagliata**: Multi-AZ protegge da guasti di singola AZ, **non** soddisfa un requisito di Disaster Recovery tra due Region diverse (`eu-west-1` -> `eu-central-1`).

</details>

---

### Domanda 16 — Licenze BYOL per Socket Fisico
Un'azienda sta migrando un database SQL Server Enterprise on-premises su AWS. Il contratto di licenza Microsoft esistente (BYOL) impone il conteggio per **socket fisico e core fisico del server** e richiede che le istanze girino su hardware fisico dedicato non condiviso con altri clienti. Quale opzione EC2 scegliere?

- **A)** EC2 Dedicated Instances.
- **B)** **EC2 Dedicated Hosts**.
- **C)** EC2 On-Demand Capacity Reservations.
- **D)** EC2 Reserved Instances Convertible.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Solo **EC2 Dedicated Hosts** espongono visibilità e controllo diretto su **socket fisici, core fisici e Host ID**, requisito indispensabile per licenze BYOL bound-to-hardware (Windows Server, SQL Server, Oracle).
  - **Perché A è sbagliata**: Dedicated Instances isolano l'hardware ma **non** forniscono visibilità su socket/core fisici né affinità persistente dell'host per BYOL.
  - **Perché C e D sono sbagliate**: Riguardano prenotazione capacità o sconti tariffari su hardware condiviso multi-tenant.

</details>

---

### Domanda 17 — Rilevamento Dati Sensibili PII su S3
Un'azienda sanitaria archivia milioni di documenti caricati dai pazienti in diversi bucket S3. Il Data Protection Officer (DPO) chiede un servizio AWS gestito che scansioni automaticamente i bucket S3 per scoprire file contenenti codici fiscali, numeri di carte di credito e dati sanitari (PII), generando alert in AWS Security Hub. Quale servizio abilitare?

- **A)** Amazon GuardDuty.
- **B)** Amazon Inspector.
- **C)** **Amazon Macie**.
- **D)** AWS Config.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: C**
  - **Perché C è corretta**: **Amazon Macie** utilizza Machine Learning e pattern matching per scoprire e classificare automaticamente dati sensibili (**PII**, credenziali, dati finanziari) nei bucket **Amazon S3**, inviando i finding a Security Hub ed EventBridge.
  - **Perché A è sbagliata**: GuardDuty rileva minacce di rete/account (es. crypto-mining, credenziali compromesse, accessi anomali S3), non ispeziona il contenuto testuale dei file per PII.
  - **Perché B è sbagliata**: Inspector scansiona vulnerabilità CVE su EC2, immagini ECR e Lambda.
  - **Perché D è sbagliata**: AWS Config valuta la configurazione delle risorse AWS (es. bucket pubblico o cifrato), non il contenuto dei file.

</details>

---

### Domanda 18 — Analisi Flessibile dei Costi con Compute Multi-Servizio
Un'azienda esegue un carico di lavoro costante 24/7 su istanze EC2 Linux (`m6i`) ma prevede entro 6 mesi di migrare parte dei microservizi da EC2 a **AWS Fargate** e **AWS Lambda**, cambiando eventualmente anche Region. Quale modello di sconto offre il miglior risparmio garantendo questa flessibilità?

- **A)** EC2 Instance Savings Plans a 1 anno.
- **B)** Standard Reserved Instances a 3 anni.
- **C)** **Compute Savings Plans** a 1 o 3 anni.
- **D)** Spot Instances al 100% per tutto il carico di produzione.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: C**
  - **Perché C è corretta**: I **Compute Savings Plans** (fino al 66% di sconto) si applicano automaticamente a **EC2 (qualsiasi famiglia, taglia, OS e Region), AWS Fargate e AWS Lambda**, rendendoli la scelta perfetta per una migrazione pianificata verso container/serverless.
  - **Perché A è sbagliata**: Gli EC2 Instance Savings Plans vincolano a una specifica famiglia EC2 in una singola Region e **non** coprono Fargate né Lambda.
  - **Perché B è sbagliata**: Le Standard RI non coprono Fargate/Lambda né consentono cambi di Region/famiglia.
  - **Perché D è sbagliata**: Le Spot Instances possono essere interrotte con 2 minuti di preavviso, inadatte al 100% di un workload costante critico senza fallback.

</details>

---

### Domanda 19 — Hybrid DNS Bidirezionale Multi-Account (Multiple Response — Scegli 2)
Un'azienda con 25 account AWS collegati a un data center on-premises tramite AWS Direct Connect e AWS Transit Gateway utilizza una Shared Services VPC centrale. Gli sviluppatori devono: (1) consentire ai server on-premises di risolvere i record DNS delle **Route 53 Private Hosted Zones** in AWS, e (2) consentire alle istanze EC2 in tutti i 25 account di risolvere il dominio interno aziendale `corp.local` gestito dai DNS on-premises, con il minimo sforzo operativo. Quali **DUE** azioni configurare?

- **A)** Creare un **Route 53 Resolver Inbound Endpoint** nella Shared Services VPC e configurare i DNS on-premises per inoltrare le query dei domini AWS verso gli IP dell'Inbound Endpoint.
- **B)** Creare un **Route 53 Resolver Outbound Endpoint** con una **Forwarding Rule** per `corp.local` nella Shared Services VPC e condividere la regola con gli altri 24 account tramite **AWS Resource Access Manager (RAM)**.
- **C)** Creare una Route 53 Public Hosted Zone per `corp.local` e impostare una Routing Policy Geolocation.
- **D)** Installare server BIND DNS su EC2 in ciascuno dei 25 account AWS in un Auto Scaling Group.
- **E)** Abilitare un S3 Gateway Endpoint nella Shared Services VPC per propagare le zone DNS verso on-premises.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposte corrette: A e B**
  - **Perché A è corretta**: Un **Route 53 Resolver Inbound Endpoint** crea ENI con IP privati nella VPC a cui i resolver DNS on-premises possono inoltrare le query per risolvere le Private Hosted Zones associate.
  - **Perché B è corretta**: Un **Route 53 Resolver Outbound Endpoint** abbinato a una **Forwarding Rule** inoltra le query per `corp.local` verso i server DNS on-premises; condividendo la regola via **AWS RAM**, tutti i 25 account la usano senza duplicare endpoint.
  - **Perché C è sbagliata**: Una Public Hosted Zone esporrebbe record interni su Internet e non risolve un dominio privato on-premises.
  - **Perché D è sbagliata**: Gestire 25 cluster BIND su EC2 introduce enorme overhead operativo.
  - **Perché E è sbagliata**: Un S3 Gateway Endpoint instrada solo traffico HTTP/S verso S3, non gestisce DNS.

</details>

---

### Domanda 20 — Troubleshooting PBQ: EC2 in Subnet Privata Bloccata su NACL Custom
Un ingegnere applica una **Network ACL (NACL)** personalizzata a una subnet privata contenente istanze EC2 Linux che devono scaricare aggiornamenti HTTPS (`TCP 443`) da repository esterni tramite un NAT Gateway configurato correttamente. Dopo aver applicato la NACL con le seguenti regole, `curl https://repo.example.com` va in **timeout**:

| Direzione | Rule # | Tipo | Porta | CIDR | Azione |
| :--- | :---: | :--- | :---: | :--- | :---: |
| Outbound | 100 | HTTPS (TCP) | 443 | `0.0.0.0/0` | ALLOW |
| Inbound | 100 | HTTPS (TCP) | 443 | `0.0.0.0/0` | ALLOW |
| Inbound/Outbound | `*` | ALL | ALL | `0.0.0.0/0` | DENY |

Qual è la causa esatta del timeout e come risolverlo?

- **A)** Il NAT Gateway non supporta HTTPS; sostituirlo con un Internet Gateway sulla subnet privata.
- **B)** La NACL è **stateless**: il traffico di ritorno dalla porta 443 remota arriva sulle **porte effimere (`1024–65535`)** dell'istanza EC2 e viene bloccato dalla regola Inbound `* DENY`. Aggiungere una regola **Inbound ALLOW TCP `1024–65535`** da `0.0.0.0/0`.
- **C)** Aggiungere una regola Outbound ALLOW sulla porta `1024–65535` nel Security Group dell'istanza EC2.
- **D)** Cambiare il numero della regola Inbound da `100` a `50` mantenendo la porta `443`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: A differenza dei Security Group (stateful), le **Network ACL sono stateless**. Quando l'istanza EC2 apre una connessione outbound verso porta destinazione `443`, usa una porta sorgente effimera (tipicamente `32768–60999` su Linux, range `1024–65535`). I pacchetti di ritorno dal server remoto arrivano quindi **in inbound** sulla porta effimera dell'EC2, non sulla 443, venendo scartati dal Deny implicito `*`.
  - **Perché A è sbagliata**: Il NAT Gateway supporta pienamente HTTPS/TCP/UDP; un IGW trasformerebbe la subnet in pubblica.
  - **Perché C è sbagliata**: I Security Group sono stateful (consentono automaticamente il traffico di ritorno) e il problema è in Inbound sulla NACL.
  - **Perché D è sbagliata**: Cambiare la priorità della regola sulla porta 443 non consente il traffico sulle porte effimere.

</details>

---

### Domanda 21 — Delega Creazione Ruoli IAM senza Privilege Escalation
Un'azienda vuole permettere agli sviluppatori di creare autonomamente IAM Roles per le proprie funzioni Lambda in ambiente Dev, ma il team Security deve **garantire** che nessuno sviluppatore possa creare un ruolo con privilegi di amministratore (`AdministratorAccess`) e poi assumerlo per scalare i propri privilegi. Quale combinazione architetturale implementa questa protezione?

- **A)** Creare una **IAM Permissions Boundary** che limita i permessi massimi consentiti (es. solo S3/DynamoDB/CloudWatch) e aggiungere una condizione `iam:PermissionsBoundary` nella IAM Policy degli sviluppatori che obbliga ad allegarla a ogni ruolo creato (con `Deny` sulla rimozione del boundary).
- **B)** Assegnare agli sviluppatori la managed policy `IAMFullAccess` e attivare Amazon GuardDuty per ricevere alert.
- **C)** Creare una Resource-based Policy su AWS Lambda che blocca l'azione `iam:CreateRole`.
- **D)** Usare una Session Policy sul Management Account di AWS Organizations.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: Questo è il caso d'uso canonico delle **IAM Permissions Boundaries**: anche se uno sviluppatore allega `AdministratorAccess` a un nuovo ruolo, i permessi effettivi sono l'**intersezione** tra Identity Policy e Permissions Boundary. Imponendo la condizione `StringEquals: {"iam:PermissionsBoundary": "<BoundaryArn>"}` su `iam:CreateRole`, si impedisce preventivamente qualsiasi privilege escalation.
  - **Perché B è sbagliata**: GuardDuty è *detective* (segnala dopo l'abuso), non *preventive*, e `IAMFullAccess` concede già privilegi amministrativi.
  - **Perché C è sbagliata**: Una Resource-based Policy su Lambda controlla chi può invocare la funzione, non chi crea ruoli IAM.
  - **Perché D è sbagliata**: Le Session Policy si applicano solo a una singola sessione STS e non governano la delega permanente di creazione ruoli in Dev.

</details>

---

### Domanda 22 — Troubleshooting ECS Fargate in Subnet Privata (`CannotPullContainerError`)
Un'azienda migra un microservizio su **Amazon ECS con Fargate** in subnet completamente private **senza NAT Gateway** per motivi di compliance. I task falliscono all'avvio con errore `CannotPullContainerError: pull image manifest has been retried... i/o timeout`. Quale set completo di VPC Endpoints è necessario nella VPC affinché Fargate possa scaricare l'immagine da Amazon ECR e inviare i log a CloudWatch?

- **A)** Solo un Interface Endpoint per `ecr.api` e un Interface Endpoint per `logs`.
- **B)** Interface Endpoints per **`ecr.api`**, **`ecr.dkr`**, **`logs`** (con Private DNS abilitato) **E** un **Gateway Endpoint per Amazon S3**.
- **C)** Un Gateway Endpoint per `ecr.dkr` e un Internet Gateway associato alla subnet privata.
- **D)** Un Network Load Balancer interno davanti ad Amazon ECR.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: B**
  - **Perché B è corretta**: Per scaricare un'immagine Docker da ECR privatamente (senza NAT GW) servono **entrambi** gli Interface Endpoint `ecr.api` (autenticazione/metadati) e `ecr.dkr` (Docker Registry API), **più lo S3 Gateway Endpoint** (gratuito) perché **i layer delle immagini ECR sono archiviati su Amazon S3**, oltre a `logs` per inviare i log a CloudWatch (e la corretta **Task Execution Role**).
  - **Perché A è sbagliata**: Senza `ecr.dkr` e senza il **Gateway Endpoint S3**, il download dei layer dell'immagine va in timeout!
  - **Perché C è sbagliata**: Non esiste un Gateway Endpoint per ECR (i Gateway Endpoint esistono solo per S3 e DynamoDB) e aggiungere un IGW viola il requisito di subnet privata.
  - **Perché D è sbagliata**: ECR è un servizio gestito AWS raggiungibile via PrivateLink Interface Endpoint, non tramite NLB custom.

</details>

---

### Domanda 23 — Troubleshooting Serverless: Loop di Duplicati su SQS + Lambda
Una funzione Lambda elabora batch di 10 ordini da una coda **Amazon SQS Standard**. Il timeout della Lambda è impostato a **45 secondi**, mentre il `VisibilityTimeout` della coda SQS è rimasto al default di **30 secondi**. Inoltre, quando il 9° messaggio di un batch contiene un payload corrotto e solleva un'eccezione, tutti i primi 8 ordini già elaborati vengono addebitati una seconda volta ai clienti. Quali **DUE** correzioni risolvono definitivamente entrambi i problemi? (Multiple Response — Scegli 2)

- **A)** Aumentare il `VisibilityTimeout` della coda SQS ad almeno **270 secondi** (regola `>= 6 × Lambda Timeout`) e configurare una **Dead-Letter Queue (DLQ)** con `maxReceiveCount`.
- **B)** Abilitare **`ReportBatchItemFailures`** (`--function-response-types`) sull'Event Source Mapping SQS->Lambda affinché la funzione restituisca solo gli `itemIdentifier` dei messaggi falliti.
- **C)** Ridurre `ReceiveMessageWaitTimeSeconds` da 20 a 0 secondi (Short Polling).
- **D)** Aumentare il `BatchSize` da 10 a 10.000 messaggi.
- **E)** Spostare la funzione Lambda dentro una VPC pubblica con Elastic IP.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposte corrette: A e B**
  - **Perché A è corretta**: Con `VisibilityTimeout` (30s) inferiore al timeout Lambda (45s), un messaggio ancora in elaborazione torna visibile sulla coda e viene preso in carico da una seconda invocazione Lambda (causando elaborazione duplicata). AWS raccomanda `VisibilityTimeout >= 6 × Lambda Timeout` + DLQ per isolare i *poison pills*.
  - **Perché B è corretta**: Senza **`ReportBatchItemFailures`**, un'eccezione sul 9° messaggio fa fallire **l'intero batch di 10 messaggi**, rimettendo in coda anche i primi 8 già elaborati. Con Partial Batch Response, Lambda conferma i primi 8 e rimette in coda solo il 9°.
  - **Perché C è sbagliata**: Disabilitare il Long Polling aumenta solo i costi API senza risolvere i duplicati.
  - **Perché D è sbagliata**: Il BatchSize massimo per SQS Standard è 10.000 solo con batching window, ma aumentare il batch peggiorerebbe il blast radius senza `ReportBatchItemFailures`.
  - **Perché E è sbagliata**: Le Lambda in VPC non usano Elastic IP pubblici e il problema non è di rete.

</details>

---

### Domanda 24 — Direct Connect Cifrato End-to-End verso 12 VPC Multi-Region
Un'azienda assicurativa ha una linea dedicata **AWS Direct Connect** da 10 Gbps che termina su un **Direct Connect Gateway** collegato a un **AWS Transit Gateway** con 12 VPC in 2 Region. Un nuovo regolamento impone che **tutto il traffico** che attraversa la linea fisica Direct Connect sia **cifrato in transito** (IPsec o Layer 2), mantenendo un **failover automatico** su Internet in caso di taglio del cavo fisico. Quale architettura soddisfa tutti i requisiti?

- **A)** Direct Connect è già cifrato nativamente con TLS 1.3; aggiungere solo un secondo Private VIF sulla stessa connessione fisica.
- **B)** Abilitare **AWS Direct Connect SiteLink** tra le 12 VPC senza aggiungere crittografia.
- **C)** Configurare **AWS Site-to-Site VPN (IPsec) over Direct Connect** tramite **Public VIF** (o **MACsec** sul link 10G dedicato + **Transit VIF** verso DX Gateway/TGW) e configurare una **Site-to-Site VPN di backup su Internet** collegata al Transit Gateway con routing dinamico **BGP** (AS-Path prepending / Local Preference).
- **D)** Sostituire il Transit Gateway con VPC Peering tra le 12 VPC e abilitare S3 Transfer Acceleration.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: C**
  - **Perché C è corretta**: Direct Connect è una connessione privata **non cifrata di default**. Per cifrare il traffico su DX si usa **IPsec Site-to-Site VPN over Direct Connect** (via Public VIF) oppure **MACsec** (crittografia Layer 2 nativa su connessioni dedicate 10G/100G) con **Transit VIF** verso DX Gateway -> TGW. Una **Site-to-Site VPN su Internet** collegata al TGW fornisce il failover automatico BGP in caso di guasto fisico del circuito DX.
  - **Perché A è sbagliata**: Trappola classica: Direct Connect **non** è cifrato nativamente, e un secondo VIF sulla stessa linea fisica non protegge dal taglio del cavo.
  - **Perché B è sbagliata**: SiteLink serve a instradare traffico on-premises-to-on-premises sulla backbone AWS, non cifra la tratta locale DX.
  - **Perché D è sbagliata**: VPC Peering non è transitivo e S3 Transfer Acceleration non c'entra con la connettività ibrida.

</details>

---

### Domanda 25 — RDS Multi-AZ DB Cluster vs Aurora Global Database vs DynamoDB DAX
Una piattaforma gaming globale usa **Amazon DynamoDB** per profili utente e classifiche. Durante tornei internazionali, le letture sugli stessi profili di giocatori famosi aumentano di 100×, generando picchi di costi RCU e richiedendo latenza in **microsecondi** senza riscrivere la logica applicativa che usa già l'SDK DynamoDB. Quale soluzione implementare con il minimo sforzo?

- **A)** Attivare **Amazon DynamoDB Accelerator (DAX)** davanti alla tabella DynamoDB.
- **B)** Abilitare **DynamoDB Global Tables** in 5 Region per ridurre la latenza a microsecondi.
- **C)** Migrare i profili da DynamoDB ad Amazon RDS Multi-AZ DB Cluster con 2 readable standby.
- **D)** Aggiungere 5 Global Secondary Indexes (GSI) sulla tabella DynamoDB.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: **DynamoDB Accelerator (DAX)** è una cache in-memory completamente gestita e **API-compatibile** con DynamoDB: riduce i tempi di lettura da millisecondi a **microsecondi** e assorbe i picchi di letture ripetitive (*read-heavy / hot keys*), abbattendo drasticamente il consumo di RCU con modifiche minime al codice (solo endpoint client DAX).
  - **Perché B è sbagliata**: Global Tables replica i dati multi-region (latenza di millisecondi), non riduce la latenza a microsecondi né elimina le letture ripetute sulla stessa chiave.
  - **Perché C è sbagliata**: Richiede riscrittura completa dell'applicazione (NoSQL -> SQL) e non offre latenza in microsecondi.
  - **Perché D è sbagliata**: I GSI servono per query su attributi alternativi e consumano WCU/RCU aggiuntive, non fanno caching in microsecondi.

</details>

---

### Domanda 26 — FinOps Data Lake: Abbattere i Costi di Ingestione, Storage e Query su 500 TB
Un'azienda ingerisce flussi clickstream continui da migliaia di dispositivi IoT direttamente in un bucket S3 come milioni di piccoli file JSON, che vengono poi interrogati con **Amazon Athena**. Il team FinOps segnala tre anomalie: (1) costi elevatissimi per `PutObject` S3, (2) 40 TB di costi "invisibili" dovuti a upload interrotti mai completati, e (3) query Athena lente e costosissime. Quale combinazione architetturale risolve **tutti e tre** i problemi con il minimo sforzo operativo?

- **A)** Usare **Amazon Data Firehose** per bufferizzare gli eventi e convertirli automaticamente in **Apache Parquet** compresso (partizionato per data su S3) + aggiungere una **S3 Lifecycle Rule** con `AbortIncompleteMultipartUpload` dopo 7 giorni.
- **B)** Spostare tutti i piccoli file JSON su S3 Glacier Deep Archive e interrogarli con Athena.
- **C)** Usare Amazon SQS FIFO per accodare ogni singolo click e scriverlo con Lambda 1-a-1 su S3.
- **D)** Abilitare S3 Versioning e Cross-Region Replication su un secondo bucket.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta corretta: A**
  - **Perché A è corretta**: (1) **Amazon Data Firehose** bufferizza (es. 64–128 MB o 60–300s) aggregando milioni di eventi in pochi file grandi (abbattendo i costi `PutObject`), (2) converte nativamente JSON in **Apache Parquet** + **Dynamic Partitioning** (abbattendo costi e tempi di **Athena** del 70–95%), e (3) la regola S3 Lifecycle **`AbortIncompleteMultipartUpload`** elimina automaticamente i 40 TB di frammenti di upload orfani.
  - **Perché B è sbagliata**: Athena non può interrogare direttamente oggetti archiviati in Glacier Deep Archive senza prima eseguirne il restore (12–48 ore).
  - **Perché C è sbagliata**: Scrivere 1-a-1 peggiora il problema dei piccoli file JSON e aumenta i costi Lambda/SQS/S3 PutObject.
  - **Perché D è sbagliata**: Versioning e CRR raddoppiano i costi di storage senza risolvere nessuno dei tre problemi.

</details>
