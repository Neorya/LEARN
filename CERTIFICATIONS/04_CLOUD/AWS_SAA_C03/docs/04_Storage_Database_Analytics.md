# Capitolo 04 — Storage, Database e Analytics

> **Domini coperti**: Dominio 2 (*Resilient*), Dominio 3 (*High-Performing*), Dominio 4 (*Cost-Optimized*).

---

## 1. Amazon S3 (Simple Storage Service)

Object storage regionale con durabilità **11 nove (99.999999999%)** distribuita automaticamente su almeno 3 AZ (eccetto One Zone-IA). Dimensione massima singolo oggetto: **5 TB** (Multipart Upload obbligatorio sopra 5 GB, consigliato sopra 100 MB).

### Matrice delle Classi di Storage S3

| Classe S3 | Durabilità / AZ | Tempo di Recupero | Durata Minima | Caso d'Uso d'Esame |
| :--- | :---: | :---: | :---: | :--- |
| **S3 Standard** | 99.999999999% (≥3 AZ) | Millisecondi | Nessuna | Dati ad accesso frequente |
| **S3 Intelligent-Tiering** | 99.999999999% (≥3 AZ) | Millisecondi | Nessuna | **Pattern di accesso sconosciuto o imprevedibile** (piccola fee di monitoraggio, zero retrieval fee) |
| **S3 Standard-IA** | 99.999999999% (≥3 AZ) | Millisecondi | 30 giorni | Accesso infrequente ma immediato (backup, DR) |
| **S3 One Zone-IA** | 99.999999999% (**1 AZ**) | Millisecondi | 30 giorni | Dati ricreabili (thumbnail, copie secondarie) al 20% in meno |
| **S3 Glacier Instant Retrieval** | 99.999999999% (≥3 AZ) | **Millisecondi** | 90 giorni | Archivi acceduti 1 volta a trimestre con recupero immediato |
| **S3 Glacier Flexible Retrieval** | 99.999999999% (≥3 AZ) | 1–5 min (Expedited), 3–5 ore (Standard), 5–12 ore (Bulk) | 90 giorni | Archivi compliance, backup a lungo termine |
| **S3 Glacier Deep Archive** | 99.999999999% (≥3 AZ) | 12 ore (Standard), 48 ore (Bulk) | 180 giorni | **Storage più economico in assoluto** (archivi 7–10 anni) |

### Funzionalità Chiave S3
- **S3 Lifecycle Policies**: Transizioni automatiche tra classi di storage ed `Expiration` (cancellazione automatica di oggetti vecchi o *Incomplete Multipart Uploads*).
- **S3 Replication (CRR / SRR)**: Richiede **Versioning abilitato** su sorgente e destinazione. Replica *solo nuovi oggetti* (per oggetti esistenti usa **S3 Batch Replication**).
  - **CRR (Cross-Region)**: Compliance, bassa latenza globale, DR.
  - **SRR (Same-Region)**: Aggregazione log, replica tra Prod e Test.
- **S3 Object Lock (WORM)**: Impedisce cancellazione/sovrascrittura (richiede Versioning).
  - *Governance Mode*: utenti con permesso speciale possono rimuovere il lock.
  - *Compliance Mode*: **nessuno** (nemmeno l'utente Root!) può cancellare l'oggetto prima della data di scadenza.
- **S3 Transfer Acceleration**: Accelera upload/download da utenti geograficamente lontani instradando il traffico via **CloudFront Edge Locations** sulla backbone AWS.
- **Pre-signed URLs**: Accesso temporaneo sicuro a oggetti privati S3 (upload o download) senza esporre il bucket pubblicamente.

---

## 2. Storage a Blocchi e File: EBS, EFS, FSx e Storage Gateway

### Tipi di Volumi Amazon EBS (Vincolati a una Singola AZ!)

| Tipo | Tecnologia | Max IOPS | Max Throughput | Caso d'Uso |
| :--- | :---: | :---: | :---: | :--- |
| **gp3** | SSD General Purpose | 16.000 (3.000 base) | 1.000 MB/s | **Default moderno**: IOPS e throughput scalabili indipendentemente dalla dimensione; 20% meno di gp2 |
| **io2 / io2 Block Express** | SSD Provisioned IOPS | 64.000 / **256.000** | 4.000 MB/s | Database critici ad altissimo IOPS (SAP HANA, Oracle, SQL Server). Supporta **EBS Multi-Attach** |
| **st1** | HDD Throughput Optimized | 500 | 500 MB/s | Big Data, Data Warehouse, log processing sequenziale (non bootable) |
| **sc1** | HDD Cold | 250 | 250 MB/s | Dati sequenziali acceduti raramente al minor costo HDD (non bootable) |

> **EBS Snapshots**: Salvati in modo **incrementale su Amazon S3** (quindi regionali e durevoli). Per spostare un volume EBS in un'altra AZ o Region: crea Snapshot -> (copia nella Region target se necessario) -> crea nuovo Volume nella AZ target.
> **Instance Store**: Disco fisico NVMe locale sull'host EC2. Prestazioni altissime (milioni di IOPS), **effimero** (dati persi allo Stop/Terminate dell'istanza). Ideale per cache, buffer, scratch data.

### Matrice File Storage: EFS vs FSx

| Servizio | Protocollo | OS Target | Caratteristica Distintiva |
| :--- | :--- | :--- | :--- |
| **Amazon EFS** | **NFSv4** | **Linux** | Serverless, elastico (scala a petabyte), **Multi-AZ** nativo, montabile da migliaia di EC2/ECS/Lambda |
| **Amazon FSx for Windows File Server** | **SMB** | **Windows** | Integrazione nativa Active Directory, NTFS ACL, DFS, VSS, Multi-AZ |
| **Amazon FSx for Lustre** | POSIX / Lustre | Linux (HPC) | **Centinaia di GB/s**, latenza sub-millisecondo, integrazione nativa con **S3** per ML/HPC |
| **Amazon FSx for NetApp ONTAP** | NFS, SMB, iSCSI | Multi-OS | Migrazione ambienti NetApp on-premises, deduplica, compressione, snapshot |
| **Amazon FSx for OpenZFS** | NFS | Linux | Migrazione server ZFS on-premises, clonazione istantanea, latenza < 1 ms |

### AWS Storage Gateway (Ibrido On-Premises -> AWS)
- **S3 File Gateway**: Espone bucket S3 come share **NFS/SMB** on-premises con cache locale a bassa latenza.
- **Volume Gateway**: Volumi a blocchi **iSCSI** con backup asincroni come EBS Snapshot (*Cached* = dati su S3, cache locale; *Stored* = tutti i dati in locale, backup su S3).
- **Tape Gateway**: Sostituisce librerie a nastro fisiche (VTL) archiviando su S3 Glacier / Deep Archive.
- **AWS DataSync**: Trasferimento dati online ad alta velocità (NFS/SMB/HDFS <-> S3/EFS/FSx) con scheduling, preservazione permessi e verifica integrità. (Per trasferimenti offline di decine di TB/PB con banda lenta: **AWS Snowball Edge**).

---

## 3. Database su AWS: Relazionali, NoSQL e Caching

### Amazon RDS vs Amazon Aurora

```mermaid
flowchart TD
    DB{Tipo di Database?} --> REL[Relazionale SQL]
    DB --> NOSQL[NoSQL / Key-Value / Cache]
    REL --> RDS[Amazon RDS\nMySQL, Postgres, MariaDB,\nOracle, SQL Server]
    REL --> AUR[Amazon Aurora\nMySQL / PostgreSQL compatibile\n5x/3x più veloce]
    NOSQL --> DDB[Amazon DynamoDB\nServerless, ms, scala infinita]
    NOSQL --> EC[Amazon ElastiCache\nRedis / Memcached\nSub-millisecondo]
```

#### RDS Multi-AZ vs RDS Read Replicas (Domanda d'Esame Garantita!)

| Caratteristica | RDS Multi-AZ | RDS Read Replicas |
| :--- | :--- | :--- |
| **Scopo principale** | **Alta Disponibilità (HA) e Disaster Recovery** | **Scalabilità in lettura (Performance)** |
| **Replica** | **Sincrona** verso istanza Standby | **Asincrona** (fino a 15 repliche in Aurora, 5 in RDS) |
| **L'istanza secondaria serve letture?** | **No** (solo standby passivo; *eccezione: Multi-AZ DB Cluster con 2 readable standby*) | **Sì** (endpoint dedicato di lettura) |
| **Failover automatico** | **Sì** (60–120s, stesso DNS endpoint) | Promozione manuale (può diventare DB standalone per DR cross-region) |
| **Cross-Region** | No (stessa Region, AZ diverse) | **Sì** (ottimo per DR e letture locali globali) |

#### Amazon Aurora
- Storage distribuito auto-scalabile fino a **128 TB**, replicato automaticamente in **6 copie su 3 AZ** (tollera perdita di 2 copie in scrittura e 3 in lettura).
- **Aurora Serverless v2**: Scala istantaneamente la capacità (ACU) in frazioni di secondo; ideale per carichi intermittenti o imprevedibili.
- **Aurora Global Database**: Replica cross-region con latenza < **1 secondo** e RTO < 1 minuto per DR globale.

### Amazon DynamoDB
- Database NoSQL serverless gestito con latenza in **singoli millisecondi** a qualsiasi scala.
- **Capacity Modes**:
  - **On-Demand**: Paghi per singola lettura/scrittura; ideale per carichi imprevedibili o nuovi.
  - **Provisioned** (+ Auto Scaling): RCU/WCU pre-allocati; molto più economico per traffico prevedibile.
- **DynamoDB Accelerator (DAX)**: Cache in-memory gestita davanti a DynamoDB che riduce la latenza in lettura da millisecondi a **microsecondi** (API-compatibile).
- **DynamoDB Streams**: Cattura modifiche item-level (INSERT/MODIFY/REMOVE) per triggerare **AWS Lambda** (es. audit, notifiche, sincronizzazione OpenSearch).
- **DynamoDB Global Tables**: Replica attiva-attiva (**Multi-Region Multi-Active**) completamente gestita.
- **TTL (Time to Live)**: Scadenza ed eliminazione automatica gratuita di item vecchi (es. sessioni scadute).

### Amazon ElastiCache: Redis OSS (Valkey) vs Memcached

| Criterio | Redis / Valkey | Memcached |
| :--- | :---: | :---: |
| **Multi-AZ con Failover Automatico** | **Sì** | No |
| **Persistenza / Backup / Snapshot** | **Sì** | No |
| **Strutture dati avanzate (Sorted Sets / Leaderboard)** | **Sì** | No (solo chiave-valore semplice) |
| **Architettura multi-thread** | Single-threaded (scaling via Cluster Mode) | **Multi-threaded** |

---

## 4. Analytics Essenziale per SAA-C03

| Servizio | Cosa Fa | Quando Sceglierlo |
| :--- | :--- | :--- |
| **Amazon Athena** | Query **SQL serverless** direttamente su file in **S3** (CSV, JSON, **Parquet**). Paghi per TB scansionato. | Analisi ad-hoc su log S3 (CloudTrail, ALB, VPC Flow Logs) senza gestire server. Usa **Parquet + partizionamento** per ridurre costi e tempi! |
| **AWS Glue** | ETL serverless + **Data Catalog** (metadati schemi per Athena/Redshift). | Trasformare CSV/JSON in Parquet e catalogare data lake su S3. |
| **Amazon Redshift** | Data Warehouse colonnare OLAP (PB scale). | BI complessa, reportistica aziendale, query analitiche su enormi dataset strutturati. |
| **Amazon OpenSearch** | Motore di ricerca full-text e log analytics (ex Elasticsearch). | Ricerca full-text su cataloghi prodotti, dashboard log real-time. |
| **Amazon QuickSight** | Business Intelligence (BI) serverless. | Dashboard interattive per manager/utenti business. |

---

## 5. Trappole d'Esame Frequenti (Storage & DB)

1. **Ridurre i costi di Amazon Athena**: Convertire i dati da JSON/CSV in formato colonnare compresso (**Apache Parquet** o ORC) tramite AWS Glue e partizionare per data (`year=/month=/day=`).
2. **S3 Accesso imprevedibile**: Pattern di accesso non prevedibile con minimo sforzo → **S3 Intelligent-Tiering**.
3. **EFS vs EBS vs Instance Store**: Più istanze Linux in **AZ diverse** devono leggere/scrivere gli stessi file contemporaneamente → **Amazon EFS** (EBS Multi-Attach funziona solo nella stessa AZ e richiede un cluster filesystem!).
4. **Cifrare un DB RDS esistente non cifrato**: Non si può abilitare la crittografia "in-place". Procedura: crea Snapshot -> copia Snapshot abilitando crittografia KMS -> ripristina nuovo DB RDS dallo snapshot cifrato.

---

## 6. Approfondimento Tecnico: S3 Lifecycle, DynamoDB Internals & Comandi CLI

### 6.1 S3 Lifecycle Policy JSON (Transizione + Pulizia Multipart Uploads)
```json
{
  "Rules": [
    {
      "ID": "ArchiveAndCleanMultipart",
      "Status": "Enabled",
      "Filter": { "Prefix": "logs/" },
      "Transitions": [
        { "Days": 30, "StorageClass": "STANDARD_IA" },
        { "Days": 90, "StorageClass": "GLACIER_IR" },
        { "Days": 365, "StorageClass": "DEEP_ARCHIVE" }
      ],
      "NoncurrentVersionExpiration": { "NoncurrentDays": 90 },
      "AbortIncompleteMultipartUpload": { "DaysAfterInitiation": 7 }
    }
  ]
}
```
> **Nota sui limiti S3 Lifecycle**: Gli oggetti < **128 KB** non vengono migrati di default a Standard-IA / One Zone-IA / Intelligent-Tiering (perché fatturati comunque come 128 KB minimi); `AbortIncompleteMultipartUpload` elimina frammenti orfani che altrimenti continuano a generare costi invisibili.

### 6.2 DynamoDB: RCU / WCU, GSI vs LSI e Consistenza
- **1 WCU** = 1 scrittura al secondo per un item fino a **1 KB**.
- **1 RCU** = 1 lettura *Strongly Consistent* al secondo fino a **4 KB**, oppure **2 letture *Eventually Consistent*** al secondo fino a **4 KB** (dimezza il costo in lettura!).
- **LSI (Local Secondary Index)**: stessa Partition Key, diversa Sort Key; **creabile solo alla creazione della tabella** (max 5); condivide RCU/WCU della tabella base; supporta letture Strongly Consistent.
- **GSI (Global Secondary Index)**: Partition Key e Sort Key diverse; **creabile/eliminabile in qualsiasi momento** (max 20); ha **RCU/WCU proprie** (se un GSI viene throttled in scrittura, può fare **back-pressure** e bloccare le scritture sulla tabella base!); solo *Eventually Consistent*.

### 6.3 Comandi AWS CLI v2 Essenziali (S3, EBS, RDS, DynamoDB)
```bash
# 1. Genera un Pre-Signed URL S3 valido 15 minuti (900s) senza rendere pubblico il bucket
aws s3 presign s3://corp-private-docs/fattura-2026.pdf --expires-in 900

# 2. Applica S3 Lifecycle Configuration
aws s3api put-bucket-lifecycle-configuration \
  --bucket corp-data-lake \
  --lifecycle-configuration file://lifecycle.json

# 3. Migra live un volume EBS da gp2 a gp3 senza downtime (Elastic Volumes)
aws ec2 modify-volume \
  --volume-id vol-0123456789abcdef0 \
  --volume-type gp3 \
  --iops 6000 \
  --throughput 250

# 4. Abilita Point-in-Time Recovery (PITR, ultimi 35 giorni al secondo) su DynamoDB
aws dynamodb update-continuous-backups \
  --table-name Orders \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true

# 5. Crea un RDS Proxy per pooling connessioni Lambda -> Aurora PostgreSQL
aws rds create-db-proxy \
  --db-proxy-name orders-rds-proxy \
  --engine-family POSTGRESQL \
  --auth '[{"AuthScheme":"SECRETS","SecretArn":"arn:aws:secretsmanager:eu-west-1:111111111111:secret:aurora-prod","IAMAuth":"REQUIRED"}]' \
  --role-arn arn:aws:iam::111111111111:role/rds-proxy-role \
  --vpc-subnet-ids subnet-aaa111 subnet-bbb222 \
  --require-tls
```
