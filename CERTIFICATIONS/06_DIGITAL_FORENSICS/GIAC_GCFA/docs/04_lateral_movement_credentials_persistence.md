# Dominio 4: Lateral Movement, Credential Theft & Persistence Forensics

Questo dominio copre l'investigazione forense dello spostamento laterale in ambienti Active Directory, l'analisi degli accessi remoti (**RDP, SMB/PsExec, WMI, WinRM**), il rilevamento del furto di credenziali (**Kerberos Golden/Silver Ticket, DCSync, NTDS.dit**) e i meccanismi di persistenza più comuni.

---

## 1. Analisi Forense di RDP (Remote Desktop Protocol)

L'investigazione di una sessione RDP richiede la correlazione tra l'host **sorgente** (client) e l'host **destinazione** (server).

### Ciclo di Vita degli Eventi RDP sul Target

```
Connessione Rete (Auth) ──► Sessione Avviata ──► Logon Interattivo Remoto ──► Disconnessione / Logoff
  Event ID 1149 (RCM)       Event ID 21 (LSM)     Event ID 4624 (Type 10)       Event ID 23 / 24 (LSM)
```

| Canale / Log | Event ID | Significato Forense |
| :--- | :---: | :--- |
| `TerminalServices-RemoteConnectionManager/Operational` | **1149** | Autenticazione di rete riuscita (prima del completamento del logon Windows). Registra IP sorgente e username. |
| `TerminalServices-LocalSessionManager/Operational` | **21 / 22 / 24 / 25** | Ciclo di vita della sessione: logon (21), avvio shell (22), disconnessione (24), riconnessione (25). |
| `Security.evtx` | **4624** | Logon riuscito. **Logon Type 10** = RemoteInteractive (nuova sessione RDP); **Logon Type 7** = Unlock/Riconnessione a sessione RDP esistente. |

### Artefatti RDP sull'Host Sorgente
- **Registro Utente (`NTUSER.DAT`)**: `Terminal Server Client\Default` e `Servers` mostrano gli host remoti contattati e gli username salvati.
- **Bitmap Cache** (`%LOCALAPPDATA%\Microsoft\Terminal Server Client\Cache\*.bmc`): conserva frammenti grafici (tile) delle schermate visualizzate durante le sessioni RDP, ricostruibili con strumenti come `bmc-tools.py`.

> **Trappola d'esame**: Un **Event ID 1149** indica che l'autenticazione a livello di rete RDP è avvenuta, ma **non garantisce** che l'utente abbia completato l'accesso al desktop. Per confermare il logon effettivo occorre correlare con **4624 (Type 10 o Type 7)** e **LSM Event ID 21/25**.

---

## 2. Esecuzione Remota: PsExec, WMI, WinRM e SMB

Confronto sintetico delle tracce forensi lasciate dai principali vettori di movimento laterale sul sistema destinazione:

| Vettore | Logon Type Tipico | Tracce Chiave sul Target |
| :--- | :---: | :--- |
| **SMB / PsExec** | **Type 3** (Network) | Accesso a share amministrative (`ADMIN$`, `C$`), installazione di un servizio temporaneo (es. `PSEXESVC`, Event ID 7045 / 4697), creazione di named pipe. |
| **WMI (`wmic` / PowerShell)** | **Type 3** (Network) | Il processo eseguito sul target appare sempre come **figlio di `WmiPrvSE.exe`**. Tracciabile nei log WMI-Activity e nella process creation (4688). |
| **WinRM / PowerShell Remoting** | **Type 3** (Network) | Il processo remoto viene ospitato da **`wsmprovhost.exe`**. Eventi nei log `Microsoft-Windows-WinRM/Operational` e `PowerShell/Operational`. |
| **Scheduled Tasks Remoti** | **Type 3** (Network) | Creazione di file XML in `C:\Windows\System32\Tasks` e processi avviati sotto `svchost.exe` (`Schedule`). |

```bash
# Estrazione e filtraggio rapido di Event Logs con EvtxECmd (Eric Zimmerman)
EvtxECmd.exe -d C:\Cases\HOST01\Logs --csv C:\Cases\HOST01\out --csvf evtx_parsed.csv
```

---

## 3. Credential Theft & Active Directory Forensics

Gli attaccanti puntano al compromesso del dominio tramite l'acquisizione di hash NTLM, ticket Kerberos o del database di Active Directory.

### A. Kerberos Golden Ticket vs Silver Ticket

| Caratteristica | **Golden Ticket** | **Silver Ticket** |
| :--- | :--- | :--- |
| **Tipo di Ticket Forgiato** | **TGT** (Ticket Granting Ticket) | **TGS** (Service Ticket) |
| **Chiave / Hash Richiesto** | Hash dell'account **`krbtgt`** del dominio | Hash dell'account del **singolo servizio/macchina** target |
| **Ambito di Accesso** | Qualsiasi servizio/host nel dominio | Solo lo specifico servizio (SPN) sull'host target |
| **Segnale Forense Principale** | Richieste TGS (Event ID **4769**) prive di una corrispondente richiesta TGT (Event ID **4768**), lifetime anomalo o crittografia RC4 (`0x17`) in domini AES-only | Accesso al servizio sul target senza alcun evento **4769** sul Domain Controller (il DC viene completamente bypassato) |

### B. DCSync e Compromissione di `NTDS.dit`
- **DCSync**: abusa del protocollo di replica di Active Directory (MS-DRSR) da un host non-Domain Controller per richiedere gli hash delle password direttamente al DC.
  - **Indicatore forense**: Event ID **4662** sul Domain Controller associato a un account non-DC che richiede permessi di replica (`Replicating Directory Changes` / `Replicating Directory Changes All`).
- **Estrazione di `NTDS.dit`**: il database di AD (`C:\Windows\NTDS\ntds.dit`) è bloccato dal sistema; gli attaccanti ricorrono spesso a `ntdsutil` o a snapshot Volume Shadow Copy (`vssadmin`) insieme al file di registro `SYSTEM` (che contiene la bootkey necessaria per decifrare gli hash).
  - **Indicatore forense**: creazione anomala di shadow copies, processi `ntdsutil.exe` con parametri IFM (*Install From Media*) o accessi sospetti al file `ntds.dit` e all'hive `SYSTEM`.

> **Trappola d'esame**: Per rilevare un **Silver Ticket**, guardare i log del Domain Controller è inutile perché il ticket viene presentato direttamente al server di destinazione senza mai contattare il KDC. L'analisi va condotta sul server target (es. Event ID 4624/4672 con anomalie di crittografia o account/PAC incoerenti).

---

## 4. Persistence Forensics (Macro-Categorie)

In FOR508 la persistenza viene investigata analizzando tre macro-aree architetturali:
1. **Meccanismi di Avvio Standard**: chiavi Run/RunOnce nel Registro, Scheduled Tasks e Servizi Windows (verificabili confrontando i binari registrati con firme digitali e percorsi legittimi).
2. **Persistenza WMI (Event Subscriptions)**: creazione di Filter, Consumer e Binding nel repository WMI (`OBJECTS.DATA`) per eseguire codice in modo *fileless* al verificarsi di un evento di sistema.
3. **Persistenza a Livello di Dominio**: aggiunta di account a gruppi privilegiati, manipolazione di ACL su oggetti AD o compromissione di script di logon/GPO.

---

## 5. Checklist Rapida Dominio 4
- Correlare **1149 + 21/25 + 4624 (Type 10/7)** per ricostruire sessioni RDP complete.
- Ricordare i processi genitore tipici dell'esecuzione remota: `WmiPrvSE.exe` (WMI) e `wsmprovhost.exe` (WinRM).
- Distinguere **Golden Ticket** (TGT firmato con `krbtgt`, visibile su DC tramite 4769 anomali) da **Silver Ticket** (TGS firmato con hash del servizio, bypassa il DC).
- Riconoscere **DCSync** tramite Event ID **4662** originato da un account/host che non è un Domain Controller.
