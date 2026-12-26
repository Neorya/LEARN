# Capitolo 02 — Azure Storage, Ridondanza, Sicurezza e Migrazione

> **Dominio coperto**: Dominio 2 – *Implement and Manage Storage* (**15–20%** dell'esame).

---

## 1. Storage Accounts e Opzioni di Ridondanza

Un **Azure Storage Account** fornisce un namespace univoco globale (`<nome>.blob.core.windows.net`; solo lettere minuscole e numeri, 3–24 caratteri) per **Blob**, **Files**, **Queues** e **Tables**.

### Matrice delle Ridondanze Azure Storage (Domanda d'Esame Garantita!)

| Ridondanza | Copie | Scope Protezione | Lettura Regione Secondaria | Caso d'Uso |
| :--- | :---: | :--- | :---: | :--- |
| **LRS** (Locally Redundant) | 3 copie | 1 singolo Data Center (1 AZ) | No | Costo minimo, dati ricreabili, Dev/Test |
| **ZRS** (Zone-Redundant) | 3 copie | **3 Availability Zones** (stessa Region) | No | Alta disponibilità regionale, tolleranza guasto intera AZ |
| **GRS** (Geo-Redundant) | 6 copie | 3 copie LRS in Primaria + 3 copie asincrone in **Paired Region** | No (solo dopo failover) | Disaster Recovery geografico |
| **RA-GRS** (Read-Access GRS) | 6 copie | Come GRS | **Sì** (endpoint `-secondary`) | DR + letture ad alta disponibilità dalla Region secondaria |
| **GZRS** (Geo-Zone-Redundant) | 6 copie | **3 AZ in Primaria** + 3 copie LRS in Paired Region | No (solo dopo failover) | Massima resilienza (HA locale + DR geografico) |
| **RA-GZRS** | 6 copie | Come GZRS | **Sì** (endpoint `-secondary`) | Massima resilienza e disponibilità in lettura (99.99% read SLA) |

> **Trappola d'esame**: La replica verso la Region secondaria in GRS/GZRS è **asincrona** (RPO tipico < 15 minuti). Inoltre, per cambiare da LRS a ZRS/GZRS su account esistenti si esegue una *live migration* supportata (o replica manuale su vecchi tipi).

---

## 2. Azure Blob Storage: Access Tiers e Lifecycle Management

### Tipi di Blob
- **Block Blobs**: File testuali, immagini, video, backup (fino a ~190 TB). Default per il 95% dei casi.
- **Append Blobs**: Ottimizzati per operazioni di accodamento (`Append`) come file di log.
- **Page Blobs**: Accesso casuale a blocchi da 512 byte (usati dai dischi VHD delle VM).

### Access Tiers (Livelli di Accesso)

| Tier | Durata Minima (Early Deletion) | Costo Storage | Costo Accesso | Note d'Esame |
| :--- | :---: | :---: | :---: | :--- |
| **Hot** | Nessuna | Alto | Basso | Accesso frequente |
| **Cool** | **30 giorni** | Medio-Basso | Medio | Backup a breve termine, dati infrequenti |
| **Cold** | **90 giorni** | Basso | Medio-Alto | Accesso raro ma comunque **online** (immediato) |
| **Archive** | **180 giorni** | **Minimo** | Alto | **Offline!** Non leggibile direttamente: richiede **Rehydration** verso Hot/Cool (Standard: fino a **15 ore**; High Priority: < **1 ora** per blob < 10 GB) |

- **Lifecycle Management**: Regole JSON automatiche che spostano i blob (es. Hot → Cool dopo 30g → Archive dopo 90g → Delete dopo 365g) in base a `daysAfterModificationGreaterThan` o `daysAfterLastAccessTimeGreaterThan`.
- **Object Replication**: Replica asincrona di Block Blobs tra due Storage Account (anche in Region diverse). **Prerequisiti**: **Blob Versioning** abilitato su entrambi gli account e **Change Feed** abilitato sull'account sorgente.
- **Immutability Policies (WORM)**: Time-based retention o Legal Hold a livello di container/versione.

---

## 3. Sicurezza di Accesso: Shared Access Signatures (SAS) e RBAC

| Meccanismo | Sicurezza | Revocabilità | Quando Sceglierlo |
| :--- | :---: | :--- | :--- |
| **Access Keys (Account Keys)** | Bassa (accesso root totale) | Rigenerazione chiave (impatta tutte le app!) | Evitare in produzione; usare solo se richiesto da app legacy |
| **Microsoft Entra ID (RBAC)** | **Massima** (es. *Storage Blob Data Reader/Contributor*) | Immediata | **Best practice Microsoft** per utenti e Managed Identities |
| **User Delegation SAS** | **Alta** (firmata con credenziali Entra ID, non con Account Key) | Revocabile revocando la user delegation key | **SAS più sicura** per Blob e Data Lake Gen2 |
| **Service SAS** | Media (firmata con Account Key, scope singolo servizio/blob) | Solo con **Stored Access Policy** (o rigenerando key) | Accesso temporaneo granulare a container/blob |
| **Account SAS** | Media-Bassa (firmata con Account Key, multi-servizio) | Solo rigenerando Account Key | Operazioni a livello account |

> **Stored Access Policy (Domanda Classica!)**: Un token SAS standard *non può essere revocato* prima della scadenza senza rigenerare l'Account Key. Associando un **Service SAS** a una **Stored Access Policy** (massimo 5 per container), puoi modificare la data di scadenza o **revocare istantaneamente** il SAS cancellando la policy!

---

## 4. Azure Files, Azure File Sync e Strumenti di Trasferimento

### Azure Files
Share di file gestite accessibili via **SMB 3.0** (Windows/Linux/macOS, porta **TCP 445**) o **NFS 4.1** (solo tier Premium, Linux).
- **Autenticazione Identity-based**: Integrazione con Active Directory on-premises, Microsoft Entra Domain Services o Entra Kerberos.
- **Azure File Sync**: Trasforma un Windows Server on-premises in una **cache locale** di una Azure File Share!
  - **Cloud Tiering**: I file acceduti di rado vengono rimossi dal disco locale lasciando un puntatore trasparente (risparmia spazio sul server on-premises), mentre i file recenti restano in locale a bassa latenza.
  - **Architettura**: 1 *Storage Sync Service* → 1 *Sync Group* (composto da **1 Cloud Endpoint** = Azure File Share + *N* **Server Endpoints** = cartelle Windows Server).

### Strumenti di Trasferimento Dati
- **AzCopy**: Utility CLI ad alte prestazioni (scriptabile, parallelismo, `azcopy copy`, `azcopy sync`) per trasferire dati da/verso Blob e Azure Files, anche da AWS S3 o Google Cloud.
- **Azure Storage Explorer**: App desktop GUI multipiattaforma per navigare e gestire Storage Accounts.
- **Azure Import/Export** (propri dischi SATA) e **Azure Data Box** (appliance fornita da Microsoft: 80 TB / 1 PB) per migrazioni offline massive.

---

## 5. Protezione di Rete dello Storage Account
- **Storage Firewall**: Consente di limitare l'accesso a specifici IP pubblici o subnet tramite **Service Endpoints**. *Nota*: abilita l'eccezione *"Allow Azure services on the trusted services list"* per far funzionare Azure Backup, Site Recovery e Monitor.
- **Private Endpoint (Azure Private Link)**: Assegna un **IP privato della tua VNet** allo Storage Account, eliminando completamente l'esposizione pubblica su Internet (richiede Private DNS Zone `privatelink.blob.core.windows.net`).

---

## 6. Comandi CLI, AzCopy, Internals e Trappole d'Esame (Dominio 2)

### Comandi Operativi Essenziali (Azure CLI & AzCopy)
```bash
# 1. Generare una User Delegation SAS (la più sicura: firmata con Entra ID, non Account Key!)
END=$(date -u -d "+2 hours" '+%Y-%m-%dT%H:%MZ')
az storage blob generate-sas \
  --account-name stprod001 \
  --container-name docs \
  --name report.pdf \
  --permissions r \
  --expiry "$END" \
  --auth-mode login \
  --as-user \
  --https-only -o tsv

# 2. Avviare Rehydration ad alta priorità di un Blob in Archive Tier
az storage blob set-tier \
  --account-name stprod001 \
  --container-name archive-data \
  --name backup-2025.tar.gz \
  --tier Cool \
  --rehydrate-priority High \
  --auth-mode login

# 3. AzCopy con autenticazione Entra ID (zero SAS/Account Key!) e sincronizzazione incrementale
azcopy login --identity   # Su Azure VM con Managed Identity
azcopy sync "/var/backups/" "https://stprod001.blob.core.windows.net/backups" --recursive --delete-destination=true

# 4. Abilitare Soft Delete (Blob + Container) e Versioning (prerequisito Object Replication)
az storage account blob-service-properties update \
  --account-name stprod001 --resource-group rg-storage \
  --enable-versioning true \
  --enable-change-feed true \
  --enable-delete-retention true --delete-retention-days 14 \
  --enable-container-delete-retention true --container-delete-retention-days 7
```

### Internals Private Endpoint DNS Resolution (Trappola Frequente!)
```text
Client nella VNet (o On-Prem via DNS Forwarder)
   │  Query: stprod001.blob.core.windows.net
   ▼
Azure DNS (168.63.129.16) ──► CNAME: stprod001.privatelink.blob.core.windows.net
   │
   ▼
Private DNS Zone (privatelink.blob.core.windows.net) [collegata via VNet Link]
   │  Record A: stprod001 -> 10.20.3.4 (IP privato del Private Endpoint)
   ▼
Traffico instradato internamente sulla VNet (mai su Internet pubblico!)
```

### Trappole d'Esame Critiche (Dominio 2)
1. **Early Deletion Penalty**: Spostare un blob da **Cool** dopo 10 giorni comporta comunque l'addebito dei restanti **20 giorni** di storage Cool (minimo 30g); per **Cold** minimo **90g**; per **Archive** minimo **180g**.
2. **Account-level vs Blob-level Tier**: Lo Storage Account ha un *default access tier* (`Hot` o `Cool`), ma `Cold` e `Archive` possono essere impostati **solo a livello di singolo Blob** (mai come default dell'account).
3. **Storage Firewall + Accesso dalla stessa Region**: Se abiliti *Selected networks* sul firewall dello Storage Account, anche le VM nella **stessa Region** vengono bloccate se la loro subnet non ha un **Service Endpoint** (`Microsoft.Storage`) o un **Private Endpoint** — aggiungere l'IP pubblico della VM spesso non funziona nella stessa Region perché il traffico usa IP privati Azure!
4. **Azure File Sync — Requisiti**: Richiede un Windows Server (2016/2019/2022) con **Azure File Sync Agent** registrato, porta **TCP 443** in uscita (non serve 445 per la sincronizzazione tra server e Azure!). In un Sync Group ci può essere **un solo Cloud Endpoint** ma **più Server Endpoints** (su server diversi).
