# Capitolo 05 — AZ-801: Migrazione Workloads, Monitoraggio Ibrido e Troubleshooting Avanzato

> **Copertura d'Esame AZ-801:** Dominio 4 (*Migrate servers and workloads in on-premises and hybrid environments*, **20–25%**) + Dominio 5 (*Monitor and troubleshoot Windows Server environments*, **20–25%**). Insieme costituiscono il **40–50% dell'esame AZ-801**.

---

## 1. Migrazione di Server e Workloads (On-Premises e Cloud)

### 1.1 Storage Migration Service (SMS)

**Storage Migration Service** è uno strumento guidato (orchestrato tramite **Windows Admin Center**) per migrare File Server legacy (Windows Server 2003–2019, cluster Failover, Linux Samba, NetApp CIFS) verso Windows Server 2019/2022 o Azure VM, **preservando dati, ACL NTFS, condivisioni SMB, utenti/gruppi locali e persino l'identità di rete (nome server e indirizzo IP)**!

#### Le 3 Fasi Obbligatorie di SMS
1. **Inventory (Inventario):** L'Orchestrator Server (WS 2019/2022 con WAC e feature `SMS`) scansiona i server sorgente elencando share, volumi, configurazione di rete e sicurezza.
2. **Transfer (Trasferimento):** Copia i file, le ACL NTFS e gli attributi verso il server destinazione (usando Robocopy multi-thread/SMB; supporta trasferimenti incrementali ripetuti prima del cutover). Su destinazioni Windows Server 2019/2022 si installa il **SMS Proxy** (`SMS-Proxy`) per raddoppiare la velocità di trasferimento.
3. **Cutover (Subentro):** Operazione finale rapidissima:
   - L'Orchestrator cambia l'IP e il nome del vecchio server sorgente (es. `FS-OLD` -> `FS-OLD-TEMP`).
   - Assegna al nuovo server destinazione l'**IP originale e il nome NetBIOS/AD originale** (`FS-OLD`).
   - Risultato: **Nessuna modifica necessaria su client, script di logon, DFS o applicazioni!**

> **Integrazione Azure File Sync:** SMS può migrare un vecchio File Server direttamente su un nuovo server Windows Server 2022 (on-prem o Azure VM) già collegato ad **Azure File Sync**, gestendo il Cloud Tiering automatico durante la migrazione se il volume locale è più piccolo dei dati sorgente.

### 1.2 Migrazione di Active Directory: In-Place Upgrade vs Migrazione Pulita e ADMT

- **Migrazione DC all'interno dello stesso dominio (Best Practice):**
  1. Verificare la salute della replica (`repadmin /replsummary`, `dcdiag`) e assicurarsi che la replica SYSVOL sia già migrata da FRS a **DFSR** (`dfsrmig /getglobalstate` = State 3 Eliminated — **Windows Server 2019/2022 NON supportano FRS!**).
  2. Promuovere nuovi DC Windows Server 2022 nel dominio esistente (esegue automaticamente `adprep /forestprep` e `adprep /domainprep`).
  3. Trasferire tutti i 5 ruoli **FSMO** sui nuovi DC (`Move-ADDirectoryServerOperationMasterRole`).
  4. Spostare servizi accessori (DNS forwarder, DHCP, NPS, certsrv) e verificare che nessun client punti agli IP dei vecchi DC.
  5. Eseguire il demote ordinato dei vecchi DC (`Uninstall-ADDSDomainController`) e, al termine, innalzare **DFL** e **FFL** (`Set-ADDomainMode`, `Set-ADForestMode`).
- **In-Place Upgrade di un DC:** Supportato (es. da WS 2016/2019 a WS 2022), ma **sconsigliato** rispetto alla migrazione pulita. Non è supportato cambiare architettura (32->64 bit), edizione (Core->Desktop Experience) o saltare più di 2 generazioni (es. 2012 R2 -> 2022 richiede passaggio intermedio).
- **ADMT (Active Directory Migration Tool):** Utilizzato per migrare utenti, gruppi e computer **tra domini o foreste diverse** (es. fusioni/acquisizioni aziendali).
  - Richiede un trust tra le foreste, configurazione di **SID History** (`sIDHistory` permette agli utenti migrati di continuare ad accedere alle risorse del vecchio dominio senza dover riscrivere subito le ACL), e **PES (Password Export Server)** per migrare le password crittografate (altrimenti vengono generate password casuali).

### 1.3 Azure Migrate (Migrazione verso Azure IaaS)

**Azure Migrate** è l'hub centrale in Azure per scoprire, valutare (sizing e costi) e migrare server **VMware**, **Hyper-V**, server **fisici** e VM AWS/GCP verso Azure VM.

```mermaid
flowchart LR
    A["1. Discovery (Azure Migrate Appliance)"] --> B["2. Assessment (Readiness, Sizing, Costi)"]
    B --> C["3. Replication (Agentless VMware/Hyper-V o Agent-based Fisici)"]
    C --> D["4. Test Migration (VNet Isolata)"]
    D --> E["5. Migration (Cutover Produzione)"]
```

- **Discovery & Assessment:**
  - **VMware e Hyper-V:** Approccio **Agentless** tramite la **Azure Migrate Appliance** leggera che comunica con vCenter Server o gli host Hyper-V.
  - **Server Fisici (o AWS/GCP):** Approccio **Agent-based** (installa Microsoft Monitoring Agent / Dependency Agent + Appliance di replica).
  - **Sizing Criterion nell'Assessment:** *As on-premises* (mantiene vCPU/RAM attuali) vs **Performance-based** (raccomandato: calcola il sizing ottimale basandosi sull'utilizzo reale CPU/RAM/IOPS raccolto per 1–30 giorni, riducendo i costi Azure).
- **Migrazione IIS verso Azure App Service o IIS su Windows Server 2022:**
  - **Web Deploy (`msdeploy.exe`):** Strumento CLI/GUI per esportare e importare siti IIS, Application Pool, certificati SSL e dipendenze da un server IIS legacy a un nuovo server IIS (`msdeploy -verb:sync -source:webserver60 -dest:package=site.zip`).
  - **Azure App Service Migration Assistant:** Valuta siti ASP.NET/PHP su IIS on-prem e li migra direttamente su **Azure App Service (PaaS)**.

---

## 2. Monitoraggio Ibrido di Windows Server

### 2.1 Strumenti Nativi On-Premises

- **Performance Monitor (`perfmon.exe`):** Monitoraggio real-time e storico tramite **Data Collector Sets (DCS)** (User Defined o System Diagnostics). Metriche critiche di troubleshooting:
  - CPU: `\Processor(_Total)\% Processor Time` (>85% sostenuto) e `\System\Processor Queue Length` (> 2x numero core).
  - Memoria: `\Memory\Available MBytes` (<10% RAM) e `\Memory\Pages/sec` (hard page faults continui = thrashing).
  - Disco: `\LogicalDisk(*)\Avg. Disk sec/Read` e `Write` (> 15–20 ms = latenza disco elevata) e `Current Disk Queue Length`.
  - Rete: `\Network Interface(*)\Output Queue Length` (>2 = congestione).
- **Windows Event Forwarding (WEF):** Consente di raccogliere centralmente gli Event Log di centinaia di Windows Server su un server **Collector** senza installare agenti di terze parti (usa WinRM porte 5985/5986).
  - *Collector-Initiated:* Il Collector interroga i sorgenti (richiede elenco statico dei server).
  - **Source-Initiated (Raccomandata su larga scala):** I server sorgente si registrano automaticamente presso il Collector tramite GPO (*Configure target Subscription Manager*); ideale per ambienti dinamici e domini grandi.

### 2.2 Monitoraggio Cloud Ibrido: Azure Monitor Agent (AMA), DCR, VM Insights e KQL

**Azure Monitor Agent (AMA)** sostituisce definitivamente i vecchi agenti legacy (Log Analytics Agent / MMA e Telegraf).

- **Data Collection Rules (DCR):** Definiscono **cosa** raccogliere (Windows Event Logs con filtri **XPath**, Performance Counters, IIS logs), **come** filtrare/trasformare i dati (riducendo i costi di ingestione) e **dove** inviarli (Log Analytics Workspace o Azure Monitor Metrics). Una stessa DCR può essere associata a più Azure VM e server **Azure Arc**.
- **VM Insights:** Abilita la raccolta automatica di metriche di performance standard (tabella `InsightsMetrics`) e, tramite il **Dependency Agent**, costruisce la **Service Map** (mappa topologica in tempo reale di processi, porte TCP e dipendenze tra server).
- **Log Analytics e KQL (Kusto Query Language):** Query essenziali da conoscere per l'esame AZ-801:

```kql
// 1. Trovare tutti gli Event ID 4625 (Failed Logon) nelle ultime 24 ore aggregati per account
SecurityEvent
| where TimeGenerated > ago(24h)
| where EventID == 4625
| summarize FailedAttempts = count() by TargetAccount, Computer, IpAddress
| where FailedAttempts > 10
| sort by FailedAttempts desc

// 2. Identificare server con utilizzo medio CPU > 85% nell'ultima ora (VM Insights / Perf)
Perf
| where TimeGenerated > ago(1h)
| where ObjectName == "Processor" and CounterName == "% Processor Time" and InstanceName == "_Total"
| summarize AvgCPU = avg(CounterValue) by Computer
| where AvgCPU > 85

// 3. Verificare server Azure Arc / VM che non inviano Heartbeat da più di 15 minuti
Heartbeat
| summarize LastHeartbeat = max(TimeGenerated) by Computer
| where LastHeartbeat < ago(15m)
```

---

## 3. Troubleshooting Avanzato di Windows Server (On-Prem & Hybrid)

### 3.1 Troubleshooting del Boot Windows, WinRE e BCD

- **Sequenza di Boot UEFI:** UEFI Firmware -> Partizione EFI (`\EFI\Microsoft\Boot\bootmgfw.efi`) -> **BCD (Boot Configuration Data)** -> `winload.efi` -> Kernel (`ntoskrnl.exe` + `hal.dll`) -> Session Manager (`smss.exe`) -> `wininit.exe` / `services.exe` / `lsass.exe`.
- **WinRE (Windows Recovery Environment):** Avviabile da ISO di installazione o automaticamente dopo 3 boot falliti; offre Startup Repair, System Restore, Uninstall Updates e Command Prompt.
- **Comandi di riparazione essenziali:**
  - `bcdedit /enum all`: Visualizza tutte le voci del Boot Configuration Data.
  - `bcdboot C:\Windows /s S: /f UEFI`: Ricrea i file di boot UEFI sulla partizione EFI (montata su `S:`).
  - `bootrec /fixmbr`, `bootrec /fixboot`, `bootrec /rebuildbcd`: Riparazione boot su sistemi BIOS/MBR (e ricostruzione BCD).
  - `sfc /scannow` e `DISM /Online /Cleanup-Image /RestoreHealth`: Riparazione file di sistema corrotti.
  - **Azure VM Boot Diagnostics & Serial Console:** In caso di mancato avvio di una Azure VM, consultare lo screenshot di **Boot Diagnostics**, usare la **Serial Console** (SAC — Special Administration Console: `cmd`, `ch -si 1`) per avviare un prompt, oppure usare **Azure VM Repair Commands** (`az vm repair create`) che scollega il disco OS, lo monta su una VM di ripristino temporanea e consente di riparare BCD/registro offline.

### 3.2 Troubleshooting Active Directory e Replicazione

```powershell
# 1. Riepilogo rapido errori di replica in tutta la foresta (primo comando da lanciare!)
repadmin /replsummary

# 2. Dettaglio stato replica di un singolo DC (partner, ultimo successo, codici errore)
repadmin /showrepl DC01.contoso.com

# 3. Forzare la sincronizzazione immediata di tutte le partizioni verso tutti i partner
repadmin /syncall /AdeP

# 4. Verificare la coda di replica e forzare il ricalcolo della topologia KCC
repadmin /queue
repadmin /kcc

# 5. Diagnostica completa salute DC (DNS, SYSVOL, NetLogon, Servizi, FSMO, Advertising)
dcdiag /v /c /d /e /s:DC01.contoso.com
dcdiag /test:DNS /v

# 6. Verifica stato replica SYSVOL (DFSR)
dfsrdiag pollad
Get-EventLog -LogName "DFS Replication" -EntryType Error -Newest 10
```

- **Errori tipici AD Replication all'esame:**
  - *Error 8614 (Tombstone Lifetime exceeded):* Un DC è rimasto offline più a lungo del Tombstone Lifetime (default 180 giorni). **Soluzione:** Demote forzato (`Uninstall-ADDSDomainController -ForceRemoval`) e Metadata Cleanup, poi ri-promozione.
  - *USN Rollback:* Causato dal ripristino di una vecchia snapshot/checkpoint Hyper-V su un DC senza **VM-GenerationID** (o su hypervisor non compatibile). Il DC entra in quarantena bloccando la replica (`Event ID 2095`). **Soluzione:** Demote e ri-promozione; mai usare snapshot standard per ripristinare DC, usare **System State Backup**!
  - *Kerberos Clock Skew (KRB_AP_ERR_SKEW):* Differenza oraria > **5 minuti** tra client/server e DC. Verificare con `w32tm /query /status` e sincronizzare il PDC Emulator con una sorgente NTP esterna affidabile (`w32tm /config /manualpeerlist:"time.windows.com,0x8" /syncfromflags:manual /reliable:YES /update`).

### 3.3 Troubleshooting Group Policy (GPO)

```powershell
# 1. Generare report HTML completo delle GPO applicate (RSoP) per utente e computer
gpresult /h C:\Temp\gporeport.html /f

# 2. Visualizzare rapidamente le GPO applicate (e quelle filtrate/rifiutate) da CLI
gpresult /r /scope:computer
gpresult /r /scope:user

# 3. Forzare aggiornamento immediato delle GPO (incluso re-apply di tutte le impostazioni)
gpupdate /force

# 4. Verificare integrità GPO tra AD DS (GPC) e SYSVOL (GPT)
Get-GPO -All | Select-Object DisplayName, GpoStatus, ModificationTime
```

### 3.4 Troubleshooting Failover Cluster (WSFC), Rete e Hyper-V

```powershell
# 1. Generare i log dettagliati del Failover Cluster (salvati in C:\Windows\Cluster\Reports\Cluster.log)
Get-ClusterLog -Destination C:\ClusterLogs -TimeSpan 60 -UseLocalTime

# 2. Verificare stato nodi, reti, risorse e dischi del cluster
Get-ClusterNode
Get-ClusterNetwork
Get-ClusterResource | Where-Object {$_.State -ne 'Online'}

# 3. Troubleshooting di rete moderno (sostituisce ping/telnet/tracert)
Test-NetConnection -ComputerName "SQL01.contoso.com" -Port 1433 -InformationLevel Detailed
Resolve-DnsName -Name "_ldap._tcp.dc._msdcs.contoso.com" -Type SRV

# 4. Verifica canale sicuro del computer verso AD DS (Error: "Trust relationship failed")
Test-ComputerSecureChannel -Verbose
Test-ComputerSecureChannel -Repair -Credential (Get-Credential)
```

---

## 4. Trappole d'Esame AZ-801 (Capitolo 05)

1. **Migrazione File Server preservando nome e IP:** Se lo scenario chiede di migrare un vecchio File Server Windows Server 2012 R2 verso Windows Server 2022 **senza dover aggiornare i percorsi UNC, le share o gli IP sui client**, la risposta è **Storage Migration Service (SMS)** con fase di **Cutover**.
2. **Promozione DC Windows Server 2022 in dominio vecchio con FRS:** Se `Install-ADDSDomainController` fallisce perché SYSVOL usa ancora **FRS**, occorre prima completare la migrazione da FRS a **DFSR** (`dfsrmig /setglobalstate 1 -> 2 -> 3`) sui vecchi DC.
3. **Migrazione VMware/Hyper-V verso Azure senza installare agenti nei guest:** Usare **Azure Migrate** con la **Azure Migrate Appliance** (agentless). Solo per **server fisici** o ambienti cloud terzi (AWS/GCP) è obbligatorio l'approccio agent-based.
4. **Azure Monitor Agent (AMA) vs MMA:** Per qualsiasi nuova architettura di monitoraggio ibrido (VM Azure + Azure Arc), usare sempre **Azure Monitor Agent (AMA)** configurato tramite **Data Collection Rules (DCR)**, mai il deprecato Log Analytics Agent (MMA/OMS).
5. **Canale sicuro danneggiato ("The trust relationship between this workstation and the primary domain failed"):** Non serve togliere la macchina dal dominio e riaggiungerla riavviando due volte! Basta eseguire **`Test-ComputerSecureChannel -Repair`** (o `Reset-ComputerMachinePassword`) con credenziali di Domain Admin.
6. **Riparazione Azure VM che non si avvia (BSOD / BCD corrotto):** Se RDP non risponde, usare **Boot Diagnostics** + **Serial Console** oppure **`az vm repair`** per montare il disco OS su una VM di ripristino e correggere il BCD offline.
7. **WSFC Troubleshooting:** Il comando corretto per raccogliere i log diagnostici consolidati di tutti i nodi di un Failover Cluster è **`Get-ClusterLog`** (non esiste `Export-ClusterLog`).

---

## 5. Riferimento Rapido CLI Avanzato (SYSVOL DFSR, WEF, Azure VM Repair)

```powershell
# 1. Migrazione SYSVOL da FRS a DFSR (sequenza stati: 0=Start -> 1=Prepared -> 2=Redirected -> 3=Eliminated)
dfsrmig /getglobalstate
dfsrmig /setglobalstate 1
dfsrmig /getmigrationstate    # Attendere "All domain controllers have migrated successfully" prima dello stato successivo
dfsrmig /setglobalstate 2
dfsrmig /setglobalstate 3

# 2. Abilitazione Windows Event Collector (WEF) sul server Collector
wecutil qc /q
wecutil es                    # Elenca le sottoscrizioni WEF attive
```

```bash
# 3. Riparazione offline disco OS di una Azure VM Windows che non si avvia (BSOD / BCD)
az vm repair create -g RG-Prod -n VM-Broken --repair-username repairadmin --repair-password 'ComplexP@ss123!'
az vm repair run -g RG-Prod -n VM-Broken --run-id win-fix-bcd --run-on-repair
az vm repair restore -g RG-Prod -n VM-Broken
```

> **Approfondimento:** Per il JSON completo di una Data Collection Rule (DCR) AMA con filtri XPath e i 5 Playbook operativi di troubleshooting consulta il [Deep Dive Tecnico Avanzato](./99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
