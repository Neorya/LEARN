# Capitolo 05 — Azure Monitor, KQL, Backup e Site Recovery

> **Dominio coperto**: Dominio 5 – *Monitor and Maintain Azure Resources* (**10–15%** dell'esame).

---

## 1. Azure Monitor: Architettura, Metriche, Log e Alert

**Azure Monitor** è la piattaforma unificata di osservabilità di Azure che raccoglie due categorie principali di telemetria:
1. **Metrics**: Valori numerici time-series leggeri in tempo reale (es. `Percentage CPU`, `Available Memory Bytes`). Retention predefinita: **93 giorni**.
2. **Logs**: Dati strutturati/testuali raccolti in un **Log Analytics Workspace** e interrogabili con **KQL (Kusto Query Language)**.

### Componenti Principali di Raccolta e Allerta
- **Azure Monitor Agent (AMA)** + **Data Collection Rules (DCR)**: Sostituisce il vecchio agente MMA/OMS. Le DCR definiscono *quali* eventi Windows/Syslog e contatori performance raccogliere da VM Azure o server ibridi (Azure Arc) e *dove* inviarli.
- **Activity Log**: Log a livello di **Subscription** (Control Plane: chi ha creato/eliminato una VM, Service Health, Policy). Retention gratuita **90 giorni**; per conservarlo più a lungo configura un **Diagnostic Setting** verso Log Analytics, Storage Account o Event Hub.
- **Diagnostic Settings**: Abilitano la raccolta di **Resource Logs** (Data Plane di Storage, Key Vault, NSG, App Gateway, SQL) verso Log Analytics / Storage / Event Hub.
- **Alert Rules & Action Groups**:
  - **Metric Alerts**: Veloci (near real-time), soglie statiche o **dinamiche** (ML).
  - **Log Search Alerts**: Basati su query KQL schedulate.
  - **Activity Log Alerts**: Scattano su eventi control plane (es. eliminazione risorsa o *Azure Service Health*).
  - **Action Groups**: Definiscono **chi notificare** (Email, SMS, Push, Voice) e **quale azione automatizzata eseguire** (Azure Function, Logic App, Webhook, Automation Runbook, ITSM).
  - **Alert Processing Rules**: Sopprimono notifiche durante finestre di manutenzione pianificate o aggiungono Action Groups dinamicamente.

### Query KQL Essenziali per AZ-104

```kusto
// 1. Ultimi 10 errori critici Windows (EventLog) nelle ultime 24 ore
Event
| where TimeGenerated > ago(24h)
| where EventLevelName == "Error"
| summarize ErrorCount = count() by Computer, EventID
| top 10 by ErrorCount desc

// 2. Utilizzo medio CPU per VM nell'ultima ora in intervalli di 5 minuti
Perf
| where TimeGenerated > ago(1h)
| where ObjectName == "Processor" and CounterName == "% Processor Time"
| summarize AvgCPU = avg(CounterValue) by Computer, bin(TimeGenerated, 5m)
| render timechart

// 3. Controllo Heartbeat: trovare VM che non inviano segnali negli ultimi 10 minuti
Heartbeat
| summarize LastHeartbeat = max(TimeGenerated) by Computer
| where LastHeartbeat < ago(10m)
```

- **VM Insights**: Monitoraggio avanzato di prestazioni guest OS + **Service Map** delle dipendenze di rete tra processi e server.
- **Application Insights**: APM (Application Performance Management) per codice applicativo (tempi risposta HTTP, eccezioni, dipendenze SQL, live metrics).

---

## 2. Azure Backup e Recovery Services Vault

**Azure Backup** protegge VM Azure (IaaS), Azure Files, SQL in Azure VM, SAP HANA e server on-premises (tramite agente **MARS** per file/cartelle o **MABS/DPM** per intere VM Hyper-V/VMware).

```mermaid
flowchart LR
    VM[Azure VM] -->|Snapshot + Transfer| RSV[Recovery Services Vault\nLRS / ZRS / GRS]
    FS[Azure File Share] --> RSV
    OnPrem[Windows Server On-Prem\nMARS Agent] --> RSV
    RSV -.-> SD[Soft Delete\n14+ giorni protezione ransomware]
```

### Regole Critiche di Azure Backup per AZ-104
- **Regione del Vault**: Un **Recovery Services Vault** può eseguire il backup **solo di VM situate nella stessa Region** del Vault!
- **Ridondanza dello Storage del Vault**: Di default è **GRS** (Geo-Redundant); può essere cambiata in LRS/ZRS **solo prima di registrare il primo elemento di backup** (altrimenti va creato un nuovo Vault). Supporta anche **Cross-Region Restore (CRR)** se il Vault è GRS.
- **Soft Delete**: Abilitato di default e consigliato **Always On**: anche se un attaccante o un admin elimina i backup, i dati vengono conservati per **almeno 14 giorni** (estendibile fino a 180 giorni) gratuitamente e recuperabili con un clic.
- **Instant Restore**: I backup VM mantengono gli snapshot locali dei dischi per **1–5 giorni** (default 2) permettendo ripristini rapidissimi senza dover riscaricare tutto dal Vault.
- **Azure Backup Reports**: Richiede l'invio dei Diagnostic Settings del Vault a un **Log Analytics Workspace** per generare dashboard Power BI/Workbooks.
- **Backup Vault vs Recovery Services Vault**: Il nuovo **Backup Vault** protegge carichi moderni come **Azure Disks**, **Azure Blobs**, **Azure Database for PostgreSQL** e **AKS**; il **Recovery Services Vault** protegge **Azure VM**, **Azure Files**, **SQL in VM**, **MARS/ASR**.

---

## 3. Azure Site Recovery (ASR) — Disaster Recovery

Mentre **Azure Backup** protegge da cancellazione/corruzione dati (RPO tipico 24h), **Azure Site Recovery (ASR)** offre **Business Continuity / Disaster Recovery** con **replica continua** (RPO di secondi/minuti, RTO di minuti) verso una Region secondaria!

### Flusso Operativo ASR (Azure-to-Azure)
1. **Replicate**: L'estensione *Mobility Service* sulla VM sorgente replica continuamente le scritture disco verso uno Storage Account di cache e poi sui Managed Disks nella Region target (nessuna VM accesa in DR finché non avviene il failover → costi bassi!).
2. **Test Failover**: Verifica il DR in una **VNet isolata di test** nella Region target **senza alcun impatto sulla produzione** (best practice: fare sempre *Cleanup test failover* al termine).
3. **Failover**: Avvia le VM nella Region target in caso di disastro reale (può essere orchestrato con **Recovery Plans** per rispettare l'ordine di avvio: es. prima DB, poi App, poi Web).
4. **Re-protect & Failback**: Inverte la direzione della replica (DR → Primaria) per riportare poi le VM nella Region originale quando torna operativa.

---

## 4. Azure Advisor e Azure Service Health

- **Azure Advisor**: Consulente gratuito personalizzato basato sulla telemetria reale della Subscription su 5 pilastri: **Cost** (VM sottoutilizzate, Reservations), **Security** (integrazione Defender for Cloud), **Reliability** (abilitare AZ/Soft Delete), **Operational Excellence** e **Performance**.
- **Azure Service Health**: Distingui sempre i 3 livelli:
  - **Azure Status**: Stato globale pubblico dei servizi Azure.
  - **Service Health**: Problemi, manutenzioni pianificate e avvisi specifici delle **tue Region e servizi** (configurabile con Activity Log Alerts!).
  - **Resource Health**: Stato di salute di una **singola risorsa specifica** (es. "La tua VM `vm-prod-01` è stata riavviata per guasto hardware host").

---

## 5. Comandi CLI Essenziali e Trappole d'Esame (Dominio 5)

### Comandi Operativi Azure CLI (Monitor, Action Groups, Backup, Vault)
```bash
# 1. Creare un Action Group (email) e una Metric Alert Rule su CPU > 85%
az monitor action-group create \
  --name ag-ops-critical --resource-group rg-monitor \
  --short-name OpsCrit \
  --action email AdminOps ops@azienda.com

az monitor metrics alert create \
  --name alert-vm-high-cpu --resource-group rg-monitor \
  --scopes "/subscriptions/<SUB>/resourceGroups/rg-compute/providers/Microsoft.Compute/virtualMachines/vm-web-01" \
  --condition "avg Percentage CPU > 85" \
  --window-size 15m --evaluation-frequency 5m --severity 2 \
  --action ag-ops-critical

# 2. Creare Recovery Services Vault, impostare ridondanza PRIMA di proteggere item, abilitare Backup VM
az backup vault create --name rsv-prod-weu --resource-group rg-backup --location westeurope
az backup vault backup-properties set \
  --name rsv-prod-weu --resource-group rg-backup \
  --backup-storage-redundancy GeoRedundant --cross-region-restore-flag true

az backup protection enable-for-vm \
  --resource-group rg-backup --vault-name rsv-prod-weu \
  --vm "/subscriptions/<SUB>/resourceGroups/rg-compute/providers/Microsoft.Compute/virtualMachines/vm-web-01" \
  --policy-name DefaultPolicy

# 3. Eseguire backup on-demand e verificare stato dei job
az backup protection backup-now \
  --resource-group rg-backup --vault-name rsv-prod-weu \
  --container-name vm-web-01 --item-name vm-web-01 --backup-management-type AzureIaasVM
az backup job list --resource-group rg-backup --vault-name rsv-prod-weu -o table
```

### Trappole d'Esame Frequenti (Dominio 5)

1. **Backup di una VM in `eastus` usando un Recovery Services Vault in `westeurope`**: **Impossibile!** Il Recovery Services Vault deve trovarsi nella **stessa Region** della VM (per copie geografiche abilita GRS + Cross-Region Restore sul Vault).
2. **Cambiare la ridondanza del Recovery Services Vault da GRS a LRS dopo aver già configurato backup**: **Non permesso!** La ridondanza va impostata *prima* di proteggere qualsiasi risorsa.
3. **MARS Agent vs MABS**: L'agente **MARS** (Microsoft Azure Recovery Services) fa backup solo di **file, cartelle e System State** su Windows direttamente su Azure (niente Linux, niente application-aware SQL/Hyper-V completo: per quelli serve **MABS**).
4. **Testare un Disaster Recovery Plan senza fermare la produzione**: Eseguire sempre un **Test Failover** in Azure Site Recovery collegato a una VNet di test isolata.
5. **Ripristino VM da Azure Backup con `Replace Existing`**: L'opzione *Replace existing* sovrascrive i dischi della VM originale solo se la VM esiste ancora, non è cifrata con ADE (in alcuni scenari) e usa Managed Disks; se la VM originale è stata eliminata, usa **Create new** (oppure **Restore disks** per creare solo i dischi e ricostruire la VM).
6. **Alert Processing Rules vs Action Groups**: Non modificare o disabilitare gli Alert Rules durante le manutenzioni notturne — crea una **Alert Processing Rule** con azione **Suppress notifications** schedulata sulla finestra di manutenzione!
