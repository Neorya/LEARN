# Lab 03 — Monitoraggio Ibrido (AMA/DCR), Windows LAPS & RBCD, Storage Replica e Incident Troubleshooting

> **Modalità:** *Learn by Doing* avanzato e **riproducibile ovunque**.
> Include sia i **comandi reali PowerShell / Azure CLI (`az`)** per un ambiente Windows Server 2022 + Azure, sia un **generatore di dataset e configurazioni in `/tmp/az800_az801_lab03`** eseguibile su qualsiasi workstation Linux/WSL/macOS per validare file DCR JSON, policy WDAC XML, log WSFC (`Cluster.log`), output `repadmin` e dataset eventi `SecurityEvent`.
> **Copertura d'Esame:** AZ-800 (Dominio 2) & AZ-801 (Domini 1, 2, 3, 5).

---

## Architettura del Laboratorio

```text
[Sito A - Milano (10.10.1.0/24)]         RTT: 2.2 ms         [Sito B - Torino (10.20.1.0/24)]
┌──────────────────────────────┐  <==== SMB 3.0 Sync ====>   ┌──────────────────────────────┐
│ DC01 (Windows LAPS + DFL2016)│                             │ NODE-B1 (Storage Replica Dst)│
│ NODE-A1 (Storage Replica Src)│                             │ SQL01 (RBCD Back-End Target) │
│ WEB01 (RBCD Front-End + AMA) │                             └──────────────┬───────────────┘
└──────────────┬───────────────┘                                            │ HTTPS 443
               └──────────────────────┬─────────────────────────────────────┘
                                      ▼
                    [Microsoft Azure - Region: westeurope]
                    ├── Azure Arc-enabled Servers (azcmagent)
                    ├── Azure Monitor Agent (AMA) + DCR (XPath Filtering)
                    ├── Log Analytics Workspace (KQL: SecurityEvent / Perf)
                    └── Azure Cloud Witness (Blob Storage Account)
```

---

## Fase 0 — Generazione Riproducibile di Configurazioni e Dataset in `/tmp/az800_az801_lab03`

Esegui questo blocco in una shell Bash (Linux/WSL) per creare l'intero workspace di laboratorio in `/tmp/az800_az801_lab03` con artefatti realistici pronti per la validazione e il troubleshooting:

```bash
mkdir -p /tmp/az800_az801_lab03/{configs,logs,reports}

# 1. File Data Collection Rule (DCR) JSON con filtro XPath per AMA
cat <<'EOF' > /tmp/az800_az801_lab03/configs/dcr_hybrid_security.json
{
  "location": "westeurope",
  "properties": {
    "description": "DCR-Lab03-Hybrid-Security-And-Cluster",
    "dataSources": {
      "windowsEventLogs": [
        {
          "name": "secCriticalEvents",
          "streams": ["Microsoft-SecurityEvent"],
          "xPathQueries": [
            "Security!*[System[(EventID=4625 or EventID=4740 or EventID=4688)]]"
          ]
        },
        {
          "name": "wsfcOperationalErrors",
          "streams": ["Microsoft-Event"],
          "xPathQueries": [
            "Microsoft-Windows-FailoverClustering/Operational!*[System[(Level=1 or Level=2)]]"
          ]
        }
      ],
      "performanceCounters": [
        {
          "name": "corePerf",
          "streams": ["Microsoft-Perf"],
          "samplingFrequencyInSeconds": 60,
          "counterSpecifiers": [
            "\\Processor(_Total)\\% Processor Time",
            "\\Memory\\Available MBytes",
            "\\LogicalDisk(*)\\Avg. Disk sec/Write"
          ]
        }
      ]
    },
    "destinations": {
      "logAnalytics": [
        {
          "workspaceResourceId": "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/RG-AZ801-Lab/providers/Microsoft.OperationalInsights/workspaces/LAW-Hybrid-Lab03",
          "name": "law-lab03"
        }
      ]
    },
    "dataFlows": [
      {
        "streams": ["Microsoft-SecurityEvent", "Microsoft-Event", "Microsoft-Perf"],
        "destinations": ["law-lab03"]
      }
    ]
  }
}
EOF

# 2. Policy WDAC XML di base (con Audit Mode = Option 3 attiva)
cat <<'EOF' > /tmp/az800_az801_lab03/configs/wdac_base_policy.xml
<?xml version="1.0" encoding="utf-8"?>
<SiPolicy xmlns="urn:schemas-microsoft-com:sipolicy" PolicyType="Base Policy">
  <VersionEx>10.0.0.0</VersionEx>
  <PolicyID>{A244370E-44C9-4C06-B551-F6016E563076}</PolicyID>
  <BasePolicyID>{A244370E-44C9-4C06-B551-F6016E563076}</BasePolicyID>
  <Rules>
    <Rule><Option>Enabled:UMCI</Option></Rule>
    <Rule><Option>Enabled:Audit Mode</Option></Rule>
    <Rule><Option>Enabled:Unsigned System Integrity Policy</Option></Rule>
  </Rules>
</SiPolicy>
EOF

# 3. Dataset eventi SecurityEvent (JSON Lines) simulato per analisi brute-force / lockout
cat <<'EOF' > /tmp/az800_az801_lab03/logs/security_events.jsonl
{"TimeGenerated":"2026-05-10T09:10:01Z","Computer":"DC01.contoso.com","EventID":4625,"TargetAccount":"CONTOSO\\adm_mario","IpAddress":"10.10.1.99","SubStatus":"0xC000006A"}
{"TimeGenerated":"2026-05-10T09:10:04Z","Computer":"DC01.contoso.com","EventID":4625,"TargetAccount":"CONTOSO\\adm_mario","IpAddress":"10.10.1.99","SubStatus":"0xC000006A"}
{"TimeGenerated":"2026-05-10T09:10:07Z","Computer":"DC01.contoso.com","EventID":4625,"TargetAccount":"CONTOSO\\adm_mario","IpAddress":"10.10.1.99","SubStatus":"0xC000006A"}
{"TimeGenerated":"2026-05-10T09:10:11Z","Computer":"DC01.contoso.com","EventID":4625,"TargetAccount":"CONTOSO\\adm_mario","IpAddress":"10.10.1.99","SubStatus":"0xC000006A"}
{"TimeGenerated":"2026-05-10T09:10:15Z","Computer":"DC01.contoso.com","EventID":4625,"TargetAccount":"CONTOSO\\adm_mario","IpAddress":"10.10.1.99","SubStatus":"0xC000006A"}
{"TimeGenerated":"2026-05-10T09:10:16Z","Computer":"DC01.contoso.com","EventID":4740,"TargetAccount":"CONTOSO\\adm_mario","CallerComputer":"WKSTN-99"}
{"TimeGenerated":"2026-05-10T09:11:02Z","Computer":"WEB01.contoso.com","EventID":4625,"TargetAccount":"CONTOSO\\svc_web","IpAddress":"10.10.1.50","SubStatus":"0xC000006A"}
{"TimeGenerated":"2026-05-10T09:12:44Z","Computer":"SQL01.contoso.com","EventID":4688,"TargetAccount":"CONTOSO\\adm_luca","NewProcessName":"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"}
EOF

# 4. Log Cluster.log simulato di un incidente Stretch Cluster (Heartbeat loss + CSV Redirected)
cat <<'EOF' > /tmp/az800_az801_lab03/logs/cluster_incident.log
00001a20.00001b44::2026/05/10-09:14:01.102 INFO  [NM] Received heartbeat from node NODE-B1 (id 2) on 10.20.1.41:3343
00001a20.00001b44::2026/05/10-09:14:12.450 WARN  [NETFT] Route from 10.10.1.41 to 10.20.1.41 missed 10 consecutive heartbeats (CrossSubnetThreshold=20)
00001a20.00001b44::2026/05/10-09:14:22.890 ERR   [NETFT] Route from 10.10.1.41 to 10.20.1.41 marked DOWN after 20 missed heartbeats
00001a20.00001b44::2026/05/10-09:14:23.012 WARN  [RCM] Group 'CSV-SQL-Data' entering FileSystemRedirectedMode (Reason: StorageConnectivityLost)
00001a20.00001b44::2026/05/10-09:14:23.118 INFO  [QUORUM] Cloud Witness 'stwitnesslab03' arbitration succeeded (Votes: 2/3 -> Partition ONLINE)
00001a20.00001b44::2026/05/10-09:14:23.510 ERR   [GEM] Node NODE-B1 (id 2) evicted from active membership
EOF

# 5. Output repadmin /showrepl simulato con Error 8614 (Tombstone Lifetime) ed Error 1722 (RPC)
cat <<'EOF' > /tmp/az800_az801_lab03/logs/repadmin_incident.txt
Site-Rome\RO-DC03
DSA Options: IS_GC
DC=contoso,DC=com
    Site-Milan\DC01 via RPC
        Last attempt @ 2026-05-10 09:05:12 failed, result 8614 (0x21a6):
        The Active Directory Domain Services cannot replicate with this server because the time since the last replication with this server has exceeded the tombstone lifetime.
        142 consecutive failure(s).
    Site-Turin\TO-DC02 via RPC
        Last attempt @ 2026-05-10 09:08:40 failed, result 1722 (0x6ba):
        The RPC server is unavailable.
        8 consecutive failure(s).
EOF

ls -la /tmp/az800_az801_lab03/{configs,logs}
```

---

## Fase 1 — Validazione DCR JSON, Deployment AMA su Azure Arc e Query KQL

### Passo 1.1: Validare sintassi JSON e struttura XPath della DCR (Locale su `/tmp`)
```bash
python3 - <<'PY'
import json
with open("/tmp/az800_az801_lab03/configs/dcr_hybrid_security.json") as f:
    dcr = json.load(f)
xpaths = [q for ds in dcr["properties"]["dataSources"]["windowsEventLogs"] for q in ds["xPathQueries"]]
streams = [s for df in dcr["properties"]["dataFlows"] for s in df["streams"]]
assert "Microsoft-SecurityEvent" in streams, "Stream SecurityEvent mancante!"
assert any("4625" in q and "4740" in q for q in xpaths), "Filtro XPath 4625/4740 mancante!"
print("DCR JSON VALIDO! Streams:", streams)
print("XPath Queries:", xpaths)
PY
```

### Passo 1.2: Deployment su Azure e associazione a server Azure Arc (Azure CLI reale)
```bash
# 1. Creare la Data Collection Rule in Azure
az monitor data-collection rule create \
  --name "DCR-Lab03-Hybrid-Security" \
  --resource-group "RG-AZ801-Lab" \
  --location "westeurope" \
  --rule-file "/tmp/az800_az801_lab03/configs/dcr_hybrid_security.json"

# 2. Installare l'estensione Azure Monitor Agent (AMA) su un server Windows Azure Arc
az connectedmachine extension create \
  --machine-name "WEB01" \
  --resource-group "RG-AZ801-Lab" \
  --location "westeurope" \
  --name "AzureMonitorWindowsAgent" \
  --publisher "Microsoft.Azure.Monitor" \
  --type "AzureMonitorWindowsAgent" \
  --enable-auto-upgrade true

# 3. Associare la DCR al server Azure Arc
az monitor data-collection rule association create \
  --name "assoc-web01-dcr-lab03" \
  --rule-id "/subscriptions/<SUB_ID>/resourceGroups/RG-AZ801-Lab/providers/Microsoft.Insights/dataCollectionRules/DCR-Lab03-Hybrid-Security" \
  --resource "/subscriptions/<SUB_ID>/resourceGroups/RG-AZ801-Lab/providers/Microsoft.HybridCompute/machines/WEB01"
```

### Passo 1.3: Query KQL in Log Analytics (e simulazione equivalente sul dataset `/tmp`)
**Query KQL ufficiale (Log Analytics / Microsoft Sentinel):**
```kql
SecurityEvent
| where EventID in (4625, 4740)
| summarize FailedLogons = countif(EventID == 4625), Lockouts = countif(EventID == 4740) by TargetAccount
| where FailedLogons >= 5 or Lockouts > 0
```

**Esecuzione riproducibile sul dataset locale `/tmp/az800_az801_lab03/logs/security_events.jsonl`:**
```bash
python3 - <<'PY'
import json
from collections import defaultdict

stats = defaultdict(lambda: {"4625": 0, "4740": 0})
with open("/tmp/az800_az801_lab03/logs/security_events.jsonl") as f:
    for line in f:
        ev = json.loads(line)
        if ev["EventID"] in (4625, 4740):
            stats[ev["TargetAccount"]][str(ev["EventID"])] += 1

for acct, c in stats.items():
    if c["4625"] >= 5 or c["4740"] > 0:
        print(f"[ALERT] Account={acct} | FailedLogons(4625)={c['4625']} | Lockouts(4740)={c['4740']}")
PY
```
**Output atteso:** `[ALERT] Account=CONTOSO\adm_mario | FailedLogons(4625)=5 | Lockouts(4740)=1`.

---

## Fase 2 — Hardening AD DS: Windows LAPS Encrypted, RBCD e Audit WDAC

### Passo 2.1: Abilitare Windows LAPS con AD DS Encryption & DSRM Backup (PowerShell su `DC01`)
```powershell
# Verifica che il Domain Functional Level sia almeno Windows2016Domain (obbligatorio per AD DS Password Encryption!)
(Get-ADDomain).DomainMode

# Estensione schema e delega permessi su OU=Servers e OU=Domain Controllers
Import-Module LAPS
Update-LapsADSchema
Set-LapsADComputerSelfPermission -Identity "OU=Servers,DC=contoso,DC=com"
Set-LapsADComputerSelfPermission -Identity "OU=Domain Controllers,DC=contoso,DC=com"
Set-LapsADReadPasswordPermission -Identity "OU=Servers,DC=contoso,DC=com" -AllowedPrincipals "CONTOSO\Tier1_Admins"

# Configurazione RBCD sul server BACK-END (SQL01) per consentire delega da WEB01 senza Domain Admin
$webFrontEnd = Get-ADComputer -Identity "WEB01"
Set-ADComputer -Identity "SQL01" -PrincipalsAllowedToDelegateToAccount $webFrontEnd
Get-ADComputer -Identity "SQL01" -Properties PrincipalsAllowedToDelegateToAccount |
    Select-Object Name, PrincipalsAllowedToDelegateToAccount
```

### Passo 2.2: Verifica della Policy WDAC XML in `/tmp` (passaggio da Audit Mode a Enforce)
Verifica se la policy `/tmp/az800_az801_lab03/configs/wdac_base_policy.xml` è ancora in *Audit Mode* e genera la versione *Enforce* rimuovendo `<Option>Enabled:Audit Mode</Option>`:
```bash
python3 - <<'PY'
import xml.etree.ElementTree as ET
ns = {"si": "urn:schemas-microsoft-com:sipolicy"}
ET.register_namespace("", "urn:schemas-microsoft-com:sipolicy")
tree = ET.parse("/tmp/az800_az801_lab03/configs/wdac_base_policy.xml")
root = tree.getroot()
rules = root.find("si:Rules", ns)
for r in list(rules):
    opt = r.find("si:Option", ns)
    if opt is not None and opt.text == "Enabled:Audit Mode":
        rules.remove(r)
tree.write("/tmp/az800_az801_lab03/configs/wdac_enforce_policy.xml", encoding="utf-8", xml_declaration=True)
print("Generata policy WDAC Enforce in /tmp/az800_az801_lab03/configs/wdac_enforce_policy.xml")
PY
```

---

## Fase 3 — Storage Replica Sincrona in Stretch Cluster e Force Quorum

Su **`NODE-A1`** (Windows Server 2022 Datacenter, con volume dati `F:` NTFS 50 GB e volume log `L:` SSD 10 GB replicati verso `NODE-B1`):
```powershell
# 1. Installazione feature Storage Replica su entrambi i nodi
Install-WindowsFeature -Name Storage-Replica, FS-FileServer -IncludeManagementTools -Restart

# 2. Validazione topologia e misurazione latenza RTT (deve essere <= 5 ms per Synchronous!)
Test-SRTopology -SourceComputerName "NODE-A1" -SourceVolumeName "F:" -SourceLogVolumeName "L:" `
    -DestinationComputerName "NODE-B1" -DestinationVolumeName "F:" -DestinationLogVolumeName "L:" `
    -DurationInMinutes 5 -ResultPath "C:\Temp\SRTopologyReport"

# 3. Creazione partnership sincrona (RPO = 0)
New-SRPartnership -SourceComputerName "NODE-A1" -SourceRGName "RG-SiteA" `
    -SourceVolumeName "F:" -SourceLogVolumeName "L:" `
    -DestinationComputerName "NODE-B1" -DestinationRGName "RG-SiteB" `
    -DestinationVolumeName "F:" -DestinationLogVolumeName "L:" `
    -ReplicationMode Synchronous -LogSizeInBytes 8GB

# 4. Verifica stato replica (atteso: ContinuouslyReplicating)
Get-SRGroup -ComputerName "NODE-A1" | Format-Table Name, ReplicationStatus, ReplicationMode -AutoSize
```

---

## Fase 4 — Incident Triage sui Log `/tmp/az800_az801_lab03/logs/`

### Passo 4.1: Diagnosi Incidente WSFC (`cluster_incident.log`)
```bash
grep -E "WARN |ERR |QUORUM" /tmp/az800_az801_lab03/logs/cluster_incident.log
```
**Domande di analisi (stile Case Study AZ-801):**
1. *Perché `NODE-B1` è stato espulso?* -> Ha perso **20 heartbeat consecutivi** sulla route cross-subnet `10.10.1.41 -> 10.20.1.41` raggiungendo `CrossSubnetThreshold=20`.
2. *Perché il cluster è rimasto online nel Sito A?* -> L'arbitrato sul **Cloud Witness (`stwitnesslab03`)** ha garantito **2 voti su 3** (maggioranza).
3. *Perché il CSV è passato in `FileSystemRedirectedMode`?* -> Per perdita di connettività storage diretta (`StorageConnectivityLost`).

### Passo 4.2: Diagnosi Incidente Replica AD DS (`repadmin_incident.txt`)
```bash
grep -E "failed, result|exceeded|RPC server" /tmp/az800_az801_lab03/logs/repadmin_incident.txt
```
**Azioni di remediation corrette (AZ-801):**
- **Error `8614` (`0x21a6` — Tombstone Lifetime exceeded) su `RO-DC03`:** Non forzare la replica! Eseguire **demote forzato** (`Uninstall-ADDSDomainController -ForceRemoval`), **Metadata Cleanup** in AD Sites and Services / `ntdsutil`, e ri-promozione pulita di `RO-DC03`.
- **Error `1722` (`0x6ba` — RPC Server Unavailable) verso `TO-DC02`:** Verificare risoluzione DNS SRV (`dcdiag /test:DNS`), connettività TCP `135` + porte dinamiche RPC `49152–65535` (`Test-NetConnection -Port 135`) e stato del servizio `NTDS`.

---

## Fase 5 — Checklist di Verifica Finale (Automated Check)

Esegui questo controllo finale per verificare che tutti gli artefatti del Lab 03 in `/tmp/az800_az801_lab03` siano stati generati e validati correttamente:

```bash
bash -c '
set -e
test -f /tmp/az800_az801_lab03/configs/dcr_hybrid_security.json
test -f /tmp/az800_az801_lab03/configs/wdac_enforce_policy.xml
! grep -q "Enabled:Audit Mode" /tmp/az800_az801_lab03/configs/wdac_enforce_policy.xml
grep -q "4740" /tmp/az800_az801_lab03/logs/security_events.jsonl
grep -q "Cloud Witness" /tmp/az800_az801_lab03/logs/cluster_incident.log
grep -q "result 8614" /tmp/az800_az801_lab03/logs/repadmin_incident.txt
echo "TUTTI I CONTROLLI DEL LAB 03 SUPERATI CON SUCCESSO!"
'
```

| # | Obiettivo di Verifica | Esito Atteso |
| :-: | :--- | :--- |
| 1 | DCR JSON valida con stream `Microsoft-SecurityEvent` e filtro XPath `4625`/`4740` | Superato |
| 2 | Analisi dataset `security_events.jsonl` rileva brute-force + lockout su `CONTOSO\adm_mario` | Superato |
| 3 | Policy WDAC convertita da *Audit Mode* a *Enforce* (`wdac_enforce_policy.xml`) | Superato |
| 4 | Diagnosi corretta di `CrossSubnetThreshold`, `Cloud Witness` e `FileSystemRedirectedMode` | Superato |
| 5 | Distinzione remediation tra AD Replication Error `8614` (Demote + Metadata Cleanup) e `1722` (DNS/RPC) | Superato |
