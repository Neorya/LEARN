# 05 — Windows Event Logs (EVTX), Volume Shadow Copies (VSS) & Timeline Creation

> **Peso d'esame GCFE**: ~18% | **SANS FOR500**: Book 5 & Book 6

---

## 1. Windows Event Logs (EVTX) Forensics

Da Windows Vista in poi, i log di sistema sono salvati in formato XML binario (**EVTX**, header `ElfFile\0`, chunk da 64 KB) nella directory:
`C:\Windows\System32\winevt\Logs\`

Tutti i timestamp interni ai record EVTX (`TimeCreated SystemTime`) sono memorizzati in **UTC**.

### Mappa degli Event ID Critici per il GCFE

#### A. Autenticazione, Account & Logon (`Security.evtx`)
| Event ID | Descrizione | Dettagli Forensi Critici |
| :---: | :--- | :--- |
| **`4624`** | **Successful Logon** | Controllare sempre **`LogonType`**, `TargetUserName`, `IpAddress`, `WorkstationName`, `LogonProcessName` e `TargetLogonId` (per correlare con `4634`/`4647`). |
| **`4625`** | **Failed Logon** | Brute-force / password spraying. Controllare `Status`/`SubStatus` (`0xC000006A` password errata, `0xC0000064` utente inesistente, `0xC0000234` account bloccato). |
| **`4634` / `4647`** | **Logoff** (`4634` sessione terminata, `4647` user-initiated logoff) | Correlare tramite `TargetLogonId` con `4624` per calcolare la durata della sessione. |
| **`4648`** | **Logon Using Explicit Credentials** | `runas`, movimento laterale con credenziali diverse, RDP outbound. |
| **`4672`** | **Special Privileges Assigned to New Logon** | Indica logon con privilegi amministrativi (`SeDebugPrivilege`, `SeBackupPrivilege`). |
| **`4688`** | **A New Process Has Been Created** | Richiede audit abilitato; con command-line logging attivo mostra **`CommandLine`** e `ParentProcessName`. |
| **`4720` / `4726` / `4732`** | **User Created / Deleted / Added to Local Group** | Creazione account backdoor e aggiunta al gruppo `Administrators` (`S-1-5-32-544`). |
| **`1102`** | **Audit Log Was Cleared** (`Security.evtx`) | Anti-forensics! Registra `SubjectUserName` e `SubjectUserSid` di chi ha cancellato il log. |

#### Logon Types di `4624` / `4625` (Da Memorizzare!)
- **`2` (Interactive)**: logon fisico da tastiera/console locale.
- **`3` (Network)**: accesso via rete (SMB share `\\host\C$`, PsExec, WMI, WinRM, IIS).
- **`4` (Batch)**: Scheduled Task.
- **`5` (Service)**: avvio di un servizio Windows.
- **`7` (Unlock)**: sblocco workstation (anche riconnessione a sessione RDP già esistente!).
- **`8` (NetworkCleartext)**: autenticazione di rete in chiaro (es. IIS Basic Auth, alcuni script).
- **`9` (NewCredentials)**: `runas /netonly` (es. pass-the-hash / strumenti offensivi con credenziali alternate).
- **`10` (RemoteInteractive)**: **RDP / Terminal Services** (nuova sessione interattiva remota).
- **`11` (CachedInteractive)**: logon con credenziali di dominio in cache (laptop offline).

#### B. RDP (Remote Desktop Protocol) — Correlazione Multi-Log
Un accesso RDP lascia tracce in **4 log distinti**:
1. **`Microsoft-Windows-TerminalServices-RemoteConnectionManager/Operational.evtx` — ID `1149`**: autenticato a livello di rete (NLA/RDP) — registra **Source IP**, Domain e Username (avviene *prima* del completamento del logon!).
2. **`Security.evtx` — ID `4624` (LogonType `10` o `7`)**: conferma il logon riuscito.
3. **`Microsoft-Windows-TerminalServices-LocalSessionManager/Operational.evtx` — ID `21` / `22` / `23` / `24` / `25`**:
   - `21`: Session Logon Succeeded (con **Source Network Address**!)
   - `22`: Shell Start (`explorer.exe` avviato)
   - `23`: Session Logoff
   - `24`: Session Disconnected
   - `25`: **Session Reconnection Succeeded** (cruciale: genera LogonType `7` in Security, non `10`!)
4. **`Microsoft-Windows-TerminalServices-RDPClient/Operational.evtx` — ID `1024` / `1102`**: connessioni **RDP in uscita (outbound)** da questa macchina verso un altro host!

#### C. Sistema, Servizi, PowerShell & Anti-Forensics
- **`System.evtx`**:
  - **`7045`**: Nuovo servizio installato (indica `ServiceName`, `ImagePath`, `ServiceType`, `StartType`).
  - **`7036`**: Servizio avviato/fermato.
  - **`104`**: Un Event Log (diverso da Security) è stato cancellato (`System`, `Application`, ecc.).
  - **`6005` / `6006` / `6008`**: Avvio Event Log (boot), arresto pulito, arresto imprevisto.
- **`Microsoft-Windows-PowerShell/Operational.evtx`**:
  - **`4103`**: Module Logging (pipeline execution).
  - **`4104`**: **Script Block Logging** — registra il **codice deoffuscato** eseguito in memoria da PowerShell!
- **`Windows PowerShell.evtx`** (legacy): **`400`** (Engine Started — mostra `HostApplication`), **`800`** (Pipeline Execution).

```powershell
# Parsing EVTX con EvtxECmd (Eric Zimmerman) e uso delle Maps integrate
.\EvtxECmd.exe -d "C:\Cases\CASE01\Windows\System32\winevt\Logs" `
               --csv "C:\Cases\CASE01\CSV" --csvf "EVTX_All.csv"

# Parsing selettivo di soli Event ID critici
.\EvtxECmd.exe -f "C:\Cases\CASE01\Logs\Security.evtx" --inc 4624,4625,4648,4672,4720,1102 `
               --csv "C:\Cases\CASE01\CSV" --csvf "Security_Triage.csv"
```

> **Trappola d'esame**: Un **Event ID `1149`** in `RemoteConnectionManager` **NON** prova da solo che l'utente abbia ottenuto una sessione RDP attiva (può comparire anche se la connessione si interrompe dopo NLA o se l'utente non ha il diritto *Allow log on through Remote Desktop Services*). Va sempre correlato con `Security 4624` (Type 10/7) e `LocalSessionManager 21/25`!

---

## 2. Volume Shadow Copies (VSS) Forensics

Le **Volume Shadow Copies (VSS)** sono snapshot incrementali (copy-on-write) creati automaticamente da Windows (es. prima di aggiornamenti, installazioni MSI o punti di ripristino) e memorizzati in `System Volume Information\`.

### Perché le VSS sono Oro Forense
- Permettono di recuperare **versioni storiche** di `NTUSER.DAT`, `SYSTEM`, `SAM`, `Amcache.hve`, `History` del browser, file cancellati dal disco o cifrati da ransomware (se l'attaccante non ha eseguito `vssadmin delete shadows /all /quiet`).
- Consentono il **diff temporale** tra ieri e oggi (es. cosa esisteva prima che l'utente eseguisse `CCleaner` o cancellasse i log).

### Gestione e Montaggio delle VSS (Windows & Linux/SIFT)
```powershell
# Su sistema Windows live o immagine montata (come Administrator)
vssadmin list shadows

# Creazione di un link simbolico per navigare/eseguire KAPE su una Shadow Copy specifica
mklink /d C:\VSS_Mount_1 \\?\GLOBALROOT\Device\HarddiskVolumeShadowCopy1\
# Poi si può puntare KAPE o EZ Tools direttamente su C:\VSS_Mount_1 !
```

```bash
# Su Linux / SIFT Workstation usando libvshadow (vshadowinfo + vshadowmount)
vshadowinfo -o $((2048*512)) /mnt/ewf_mount/ewf1
vshadowmount -o $((2048*512)) /mnt/ewf_mount/ewf1 /mnt/vss_raw/

# Montare lo snapshot vss1 in sola lettura per analizzarlo
mount -o ro,loop,show_sys_files,streams_interface=windows /mnt/vss_raw/vss1 /mnt/vss1_mount
```

---

## 3. NTFS `$MFT`, `$UsnJrnl` e Creazione di Timeline

### `$MFT` (Master File Table) & Timestomping Detection
Ogni file/directory su NTFS ha un record da 1024 byte nel `$MFT` con **due attributi di timestamp**:
1. **`$STANDARD_INFORMATION` (`0x10`, `$SI`)**: modificabile da strumenti user-mode (es. `timestomp`, PowerShell `(Get-Item).CreationTime = ...`). È quello mostrato da Windows Explorer.
2. **`$FILE_NAME` (`0x30`, `$FN`)**: aggiornato **solo dal kernel NTFS** (alla creazione, rinomina o spostamento tra volumi). Non è facilmente modificabile da user-mode.

**Regola Forense Anti-Timestomping**:
- Se **`$SI Created < $FN Created`** → forte indicatore di **timestomping** (l'attaccante ha retrodatato `$SI`) oppure di copia del file (attenzione: su Windows, quando si *copia* un file, `$SI Modified` viene preservato dal file sorgente mentre `$SI Created` diventa l'ora della copia, quindi **`$SI Modified < $SI Created`** è normale per file copiati o scaricati!).
- Se i **nanosecondi di `$SI`** sono tutti zeri (`.0000000`) mentre `$FN` ha frazioni di secondo reali → probabile manipolazione via API/tool.

```powershell
# Parsing completo $MFT con MFTECmd (Eric Zimmerman)
.\MFTECmd.exe -f "C:\Cases\CASE01\$MFT" --csv "C:\Cases\CASE01\CSV" --csvf "MFT.csv"

# Generazione file bodyfile (formato Sleuth Kit) da $MFT per mactime
.\MFTECmd.exe -f "C:\Cases\CASE01\$MFT" --body "C:\Cases\CASE01\Timeline" --bodyf "mft.body" --bdl C

# Parsing USN Journal ($UsnJrnl:$J) correlato al $MFT per avere i percorsi completi!
.\MFTECmd.exe -f "C:\Cases\CASE01\$J" -m "C:\Cases\CASE01\$MFT" `
              --csv "C:\Cases\CASE01\CSV" --csvf "USNJ.csv"
```

---

## 4. Super-Timeline con Plaso (`log2timeline.py` & `psort.py`)

La **Super-Timeline** fonde in un'unica sequenza cronologica UTC tutti gli artefatti: `$MFT`, Registry Hive, EVTX, Prefetch, LNK, Jump Lists, Browser SQLite, Recycle Bin, SetupAPI.

```
   [Immagine E01 / Directory Triage]
                  │
                  ▼  log2timeline.py (Estrazione multi-parser)
          [case01.plaso]  (Storage SQLite/Plaso compresso)
                  │
                  ▼  psort.py (Filtraggio temporale & Export CSV/L2TCSV)
     [timeline_window.csv]  ──►  Timeline Explorer / Excel / grep
```

### Comandi Reali Plaso (SIFT Workstation)
```bash
# 1. Creazione dello storage .plaso da immagine E01 (o directory KAPE triage)
log2timeline.py --storage-file /cases/case01.plaso --parsers "win7" /mnt/evidence/HOST01.E01

# In alternativa su directory triage KAPE con fuso orario esplicito
log2timeline.py --storage-file /cases/case01.plaso --timezone "UTC" /cases/CASE01/Triage/

# 2. Ispezione rapida dello storage Plaso
pinfo.py /cases/case01.plaso

# 3. Filtraggio per finestra temporale (time-slicing) ed export in formato l2tcsv
psort.py -o l2tcsv -w /cases/timeline_incident.csv /cases/case01.plaso \
         "date > '2026-05-12 08:00:00' AND date < '2026-05-12 18:00:00'"
```

### Quando Usare Plaso vs Eric Zimmerman Tools

| Criterio | **Eric Zimmerman Tools (`MFTECmd`, `PECmd`, `RECmd`, `EvtxECmd`)** | **Plaso (`log2timeline.py` / `psort.py`)** |
| :--- | :--- | :--- |
| **Velocità & Triage** | Estremamente veloce (secondi/minuti), perfetto con **KAPE** e **Timeline Explorer**. | Più lento (minuti/ore su immagini grandi), ideale per analisi approfondite. |
| **Profondità singolo artefatto** | **Massima** (supporto immediato a nuove build Win 11, `.LOG1`/`.LOG2`, mappe EVTX, output CSV puliti per artefatto). | Ottima copertura multi-OS (Windows, Linux, macOS), ma alcuni campi granulari sono aggregati nel campo `desc`. |
| **Vista Unificata (Super-Timeline)** | Richiede unione manuale dei CSV (o `Timeline Explorer` / `MFTECmd --body`). | **Nativa**: un unico file cronologico unificato con `MACB` e filtro SQL-like via `psort.py`. |
| **Uso in Esame GCFE (CyberLive)** | **Strumenti principali** sulle VM Windows d'esame (`EZTools` + `Registry Explorer` + `Timeline Explorer`). | Testato su concetti, comandi CLI (`log2timeline.py`, `psort.py`, `mactime`) e lettura formato `l2tcsv`. |
