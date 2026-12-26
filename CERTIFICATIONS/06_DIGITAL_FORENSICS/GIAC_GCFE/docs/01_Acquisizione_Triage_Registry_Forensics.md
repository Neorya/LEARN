# 01 — Acquisizione, Triage & Windows Registry Forensics

> **Peso d'esame GCFE**: ~22% | **SANS FOR500**: Book 1 & Book 2

---

## 1. Acquisizione Forense, Ordine di Volatilità e Triage

Nell'analisi forense Windows moderna (SANS FOR500), non sempre si acquisisce un'immagine bit-stream completa (`dd`/`E01`) di un disco da 2 TB: spesso si combina **acquisizione della memoria volatile (RAM)** con **triage mirato** dei soli artefatti ad alto valore investigativo.

### Ordine di Volatilità (RFC 3227 adattato a Windows)
1. **Registri CPU, cache, RAM** (processi in esecuzione, chiavi BitLocker/VeraCrypt, socket di rete, fileless malware). Tool: `DumpIt`, `WinPmem`, `Magnet RAM Capture`, `FTK Imager`.
2. **Stato di rete e sessioni attive** (`netstat -anob`, ARP cache, SMB sessions `net session`).
3. **File di sistema e artefatti live bloccati** (`$MFT`, `$UsnJrnl:$J`, `$LogFile`, Registry Hive, `SRUDB.dat`, `WebCacheV01.dat`).
4. **Immagine disco completa (Dead-Box o Live)** in formato `RAW`/`dd`, `E01` (EnCase Evidence File, con compressione e hash integrati MD5/SHA-256) o `AFF4`.
5. **Backup offline, Volume Shadow Copies (VSS), log centralizzati (SIEM)**.

### Triage Rapido con KAPE (Kroll Artifact Parser and Extractor)
KAPE separa il concetto di **Targets** (cosa raccogliere dal disco live/montato, aggirando i lock di Windows via raw NTFS access) dai **Modules** (quali tool eseguire sui dati raccolti, es. Eric Zimmerman Tools).

```powershell
# Raccolta triage SANS (!SANS_Triage) + esecuzione parser Zimmerman (!EZParser) su immagine montata in E:
.\kape.exe --tsource E: --tdest C:\Cases\CASE01\Triage --tflush --target !SANS_Triage ^
           --msource C:\Cases\CASE01\Triage --mdest C:\Cases\CASE01\Parsed --mflush --module !EZParser

# Raccolta su sistema live in container VHDX compresso (preserva struttura NTFS)
.\kape.exe --tsource C: --tdest D:\Evidence\HOST01 --target KapeTriage --vhdx HOST01_Triage
```

### Acquisizione CLI con FTK Imager (Linux/Windows) e Verifica Integrità
```bash
# Acquisizione bit-stream in formato E01 con verifica hash SHA-256 e split da 2048 MB
ftkimager /dev/sdb /mnt/evidence/HOST01_disk --e01 --compress 6 --frag 2048M --verify \
          --case-number "CASE-2026-01" --evidence-number "EV01" --examiner "S.Rossi"

# Verifica hash indipendente su immagine RAW
sha256sum /mnt/evidence/HOST01_disk.raw > HOST01_disk.raw.sha256

# Montaggio in sola lettura di un file E01 su SIFT Workstation
ewfmount /mnt/evidence/HOST01_disk.E01 /mnt/ewf_mount
mmls /mnt/ewf_mount/ewf1
mount -o ro,loop,show_sys_files,streams_interface=windows,offset=$((2048*512)) \
      /mnt/ewf_mount/ewf1 /mnt/windows_mount
```

> **Trappola d'esame**: Un file di acquisizione live copiato con `xcopy` o `robocopy` standard fallisce sui file bloccati dal kernel (`$MFT`, `NTUSER.DAT`, `SYSTEM`, `SRUDB.dat`). È necessario leggere il volume in modalità raw (`\\.\C:`), usare **Volume Shadow Copies (VSS)** oppure tool triage come **KAPE**, **FTK Imager** o **Velociraptor**.

---

## 2. Architettura del Windows Registry e Transaction Logs

Il Registro di Windows è un database gerarchico costituito da file binari su disco chiamati **Hive**. Ogni hive ha un header `regf` (4096 byte) e una struttura ad albero composta da **Key Nodes (`nk`)**, **Value Keys (`vk`)** e **Subkey Lists (`lf`/`lh`/`li`/`ri`)**.

### Mappa degli Hive Principali

| Hive | Percorso su Disco | Contenuto Forense Chiave |
| :--- | :--- | :--- |
| **`SYSTEM`** | `C:\Windows\System32\config\SYSTEM` | Hardware, `CurrentControlSet`, fuso orario, hostname, servizi, dispositivi USB (`USBSTOR`, `Enum\USB`), `MountedDevices`, `AppCompatCache` (Shimcache), `BAM`/`DAM`, configurazioni di rete. |
| **`SOFTWARE`** | `C:\Windows\System32\config\SOFTWARE` | Software installato, versione OS (`CurrentVersion`), `ProfileList` (mapping SID → Username), `Run`/`RunOnce` di sistema, `NetworkList` (Wi-Fi/LAN SSID e MAC gateway), Scheduled Tasks (`TaskCache`). |
| **`SAM`** | `C:\Windows\System32\config\SAM` | Account locali, RID (es. `500` Administrator, `1001+` utenti), hash NTLM, `Last Login`, `Last Password Reset`, `Failed Login Count`, appartenenza ai gruppi locali. |
| **`SECURITY`** | `C:\Windows\System32\config\SECURITY` | Policy di audit, permessi LSA, Cached Domain Credentials (`NL$KM` / `DCC2`). |
| **`NTUSER.DAT`** | `C:\Users\<user>\NTUSER.DAT` | Profilo utente: `UserAssist`, `RecentDocs`, `TypedPaths`, `WordWheelQuery`, `RunMRU`, `MountPoints2`, `ComDlg32` (`OpenSavePidlMRU`, `LastVisitedPidlMRU`), `Run`/`RunOnce` utente, RDP `Terminal Server Client`. |
| **`UsrClass.dat`** | `C:\Users\<user>\AppData\Local\Microsoft\Windows\UsrClass.dat` | **Shellbags** (`Local Settings\Software\Microsoft\Windows\Shell\BagMRU` e `Bags`), **MUICache**, associazioni file per-utente. |
| **`Amcache.hve`** | `C:\Windows\AppCompat\Programs\Amcache.hve` | Metadati binari (SHA-1, percorso, timestamp compilazione, Publisher) di applicazioni/driver/file presenti sul sistema. |

### Dirty Hives e Transaction Logs (`.LOG1`, `.LOG2`)
Da Windows 8.1/10 in poi, le modifiche al Registro vengono scritte prima nei **Transaction Logs** (`<HIVE>.LOG1` e `<HIVE>.LOG2`) e solo periodicamente consolidate (flushed) nell'hive principale. Se si acquisisce un hive da un sistema live (o spento bruscamente), l'hive è **"dirty"** (`Primary Sequence Number != Secondary Sequence Number` nell'header `regf`).

```
   [NTUSER.DAT (Dirty)] + [NTUSER.DAT.LOG1] + [NTUSER.DAT.LOG2]
                      │
                      ▼ (Replay con rla.exe / Registry Explorer / RECmd)
            [NTUSER.DAT (Clean & Completo)]
```

```powershell
# Replay automatico dei transaction log con Eric Zimmerman rla.exe
.\rla.exe -f "C:\Cases\CASE01\SYSTEM" --out "C:\Cases\CASE01\CleanHives"

# Parsing batch di tutti gli hive con RECmd e il batch file SANS Kroll
.\RECmd.exe -d "C:\Cases\CASE01\CleanHives" --bn "BatchExamples\Kroll_Batch.reb" `
            --csv "C:\Cases\CASE01\CSV" --csvf "Registry_Kroll.csv"
```

> **Trappola d'esame**: Se si apre un hive *dirty* senza applicare `.LOG1` e `.LOG2`, si rischia di perdere **ore o giorni** di attività recente dell'utente (incluse esecuzioni `UserAssist` o chiavi USB). `Registry Explorer` e `RECmd` segnalano l'hive dirty e applicano automaticamente i log se presenti nella stessa directory.

---

## 3. Configurazione di Sistema Critica (`SYSTEM`, `SOFTWARE`, `SAM`)

### Determinare il `ControlSet` Attivo
In un hive `SYSTEM` offline **non esiste** la chiave `CurrentControlSet` (è un link simbolico creato dal kernel a runtime). Bisogna leggere:
```text
SYSTEM\Select
  ├── Current      = 0x00000001  --> ControlSet001 (in uso al momento dell'acquisizione)
  ├── Default      = 0x00000001  --> ControlSet al prossimo boot
  ├── LastKnownGood= 0x00000002  --> Ultimo boot riuscito
  └── Failed       = 0x00000000
```

### Chiavi di Identificazione Sistema, Rete e Utenti
| Artefatto | Percorso Registro | Note Forensi |
| :--- | :--- | :--- |
| **Hostname** | `SYSTEM\ControlSet00X\Control\ComputerName\ComputerName` | Valore `ComputerName`. |
| **Time Zone** | `SYSTEM\ControlSet00X\Control\TimeZoneInformation` | `ActiveTimeBias` (minuti da sottrarre a UTC: es. `-60` = UTC+1 CET), `TimeZoneKeyName`. |
| **Ultimo Shutdown** | `SYSTEM\ControlSet00X\Control\Windows\ShutdownTime` | FILETIME 64-bit little-endian (UTC). |
| **Versione OS & InstallDate** | `SOFTWARE\Microsoft\Windows NT\CurrentVersion` | `ProductName`, `CurrentBuild`, `InstallDate` (Unix epoch 32-bit UTC), `RegisteredOwner`. |
| **Profili Utente (SID → Path)** | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\<SID>` | `ProfileImagePath`, `LocalProfileLoadTimeHigh/Low`. |
| **Reti Connesse (Wi-Fi/LAN)** | `SOFTWARE\Microsoft\Windows NT\CurrentVersion\NetworkList\Profiles\<GUID>` e `Signatures\Unmanaged` | `ProfileName` (SSID), `DateCreated`, `DateLastConnected` (SYSTEMTIME 128-bit), `DefaultGatewayMac` (MAC del router!). |
| **Account Locali** | `SAM\Domains\Account\Users\<RID>` (`F` e `V` values) | `Last Login`, `Last Failed Login`, `Password Reset`, `Login Count`. |

---

## 4. Artefatti di Attività Utente nel Registro (`NTUSER.DAT` & `UsrClass.dat`)

### 4.1 UserAssist (Prova di Esecuzione GUI)
- **Percorso**: `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{GUID}\Count`
- **GUID principali**:
  - `{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}` → **Eseguibili** (`.exe`, app lanciate via Explorer GUI)
  - `{F4E57C4B-2036-45F0-A9AB-443BCFE33D9F}` → **Shortcut (`.lnk`)** cliccati dall'utente
- **Codifica**: i nomi dei valori sono offuscati con **ROT13** (`P:\Hfref\Nqzva\Qrfxgbc\zvzvxngm.rkr` → `C:\Users\Admin\Desktop\mimikatz.exe`).
- **Struttura binaria (Windows 7/10/11 — 72 byte)**:
  - Offset `0x04` (4 byte): **Run Count** (numero di esecuzioni)
  - Offset `0x0C` (4 byte): **Focus Time** (millisecondi in primo piano)
  - Offset `0x3C` (8 byte): **Last Execution Timestamp** (Windows FILETIME UTC)

> **Trappola d'esame**: `UserAssist` registra **solo programmi avviati tramite Windows Explorer GUI** (doppio click, Start Menu, Taskbar, shortcut). **Non registra** comandi eseguiti da `cmd.exe`, `powershell.exe` o servizi in background!

### 4.2 MUICache (Multilingual User Interface Cache)
- **Percorso (Win 7/10/11)**: `UsrClass.dat\Local Settings\Software\Microsoft\Windows\Shell\MuiCache`
- **Cosa registra**: il percorso completo di un'applicazione GUI e la sua descrizione (`FriendlyAppName` / `ApplicationCompany`) estratta dalle risorse del binario quando Windows la visualizza/esegue.
- **Limiti**: **nessun timestamp** per singolo valore (esiste solo il *LastWrite Time* della chiave padre `MuiCache`) e nessuna garanzia certa di esecuzione (può popolarsi anche solo visualizzando le proprietà o un menu contestuale), ma **persiste anche dopo la cancellazione del binario**.

### 4.3 BAM / DAM (Background Activity Moderator / Desktop Activity Moderator)
Introdotto da **Windows 10 Fall Creators Update (1709)**, è una fonte **ad altissima affidabilità** per la prova di esecuzione (sia GUI che CLI!):
- **Percorso (Win 10 1709–1803)**: `SYSTEM\ControlSet00X\Services\bam\UserSettings\<SID>`
- **Percorso (Win 10 1809+ / Win 11)**: `SYSTEM\ControlSet00X\Services\bam\State\UserSettings\<SID>`
- **Valori**: percorso in formato NT Device Path (`\Device\HarddiskVolume3\Users\Alice\Downloads\rclone.exe`) associato a un **FILETIME 64-bit UTC** (primi 8 byte del dato binario) che indica l'**ultima esecuzione** da parte di quello specifico **SID**.
- **Limiti**: `BAM` mantiene solo l'ultima esecuzione e viene azzerato (o parzialmente ripulito) al riavvio/dopo ~7 giorni; `DAM` è presente su sistemi con Connected Standby (Modern Standby).

### 4.4 Shellbags (Navigazione Cartelle, Anche Cancellate o su USB/Rete)
Gli **Shellbags** memorizzano le preferenze di visualizzazione di Windows Explorer (dimensione finestra, posizione, ordinamento) per **ogni cartella aperta tramite Explorer**:
- **Cartelle locali, USB, ZIP, network share**: `UsrClass.dat\Local Settings\Software\Microsoft\Windows\Shell\BagMRU` e `Bags`
- **Cartelle di rete / Desktop (legacy)**: `NTUSER.DAT\Software\Microsoft\Windows\Shell\BagMRU` e `Bags`
- **Valore forense**: dimostrano che un utente ha **aperto/navigato** una specifica directory anche se la cartella è stata **eliminata**, si trovava su una **chiavetta USB rimossa**, su un **volume cifrato VeraCrypt** o su una **share SMB** (`\\10.10.10.5\Finance`).
- **Timestamp**: il *LastWrite Time* della chiave `BagMRU` indica quando la cartella (o una sua sottocartella) è stata aggiornata; i blocchi `BEEF0004` contengono anche MACB timestamp DOS/FILETIME della cartella al momento della creazione dello Shellbag.

```powershell
# Parsing completo Shellbags con SBECmd (Eric Zimmerman)
.\SBECmd.exe -d "C:\Cases\CASE01\Users\Alice" --csv "C:\Cases\CASE01\CSV" --csvf "Shellbags_Alice.csv"
```

### 4.5 Altri MRU Utente Fondamentali in `NTUSER.DAT`

| Chiave in `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\...` | Cosa Dimostra |
| :--- | :--- |
| `RecentDocs` (+ sottokeys per estensione `.pdf`, `.xlsx`) | Ultimi file/cartelle aperti dall'utente via Explorer; ordinati tramite valore `MRUListEx`. |
| `ComDlg32\OpenSavePidlMRU` | File aperti o salvati tramite finestre di dialogo standard Windows ("Apri" / "Salva con nome", es. da browser o Office). |
| `ComDlg32\LastVisitedPidlMRU` | Applicazione usata + ultima directory visitata in una finestra Open/Save. |
| `TypedPaths` | Percorsi digitati manualmente nella barra degli indirizzi di Explorer (`\\server\share`, `C:\Temp`). |
| `WordWheelQuery` | Termini cercati nella barra di ricerca di Windows Explorer (es. `passwords`, `stipendi`). |
| `RunMRU` | Comandi digitati nella finestra `Win + R` (Run dialog), ordinati tramite `MRUList`. |

---

## 5. Tabella Comparativa: Artefatti di Attività nel Registro

| Artefatto | Hive | Prova Esecuzione? | Include CLI (`cmd`/`ps`)? | Timestamp per Singolo Elemento? | Attribuzione Utente (SID)? |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **UserAssist** | `NTUSER.DAT` | **Sì** (solo GUI) | No | Sì (Last Run UTC + Run Count) | Sì (per-user hive) |
| **BAM / DAM** | `SYSTEM` | **Sì** | **Sì** | Sì (Last Run UTC) | **Sì** (chiave `<SID>`) |
| **MUICache** | `UsrClass.dat` | Debole / Indiretta | No | No (solo LastWrite chiave) | Sì (per-user hive) |
| **Shellbags** | `UsrClass.dat` / `NTUSER.DAT` | No (prova navigazione cartella) | No | Sì (Key LastWrite + MACB `BEEF0004`) | Sì (per-user hive) |
| **RunMRU** | `NTUSER.DAT` | Sì (lancio da `Win+R`) | Sì (se lanciato via `Win+R`) | Solo LastWrite (per il più recente in `MRUList`) | Sì (per-user hive) |

---

## 6. Scenario Reale d'Indagine: Insider Threat & Anti-Forensics

**Scenario**: Un dipendente sospettato di esfiltrazione nega di aver mai aperto la cartella di rete `\\FS01\HR_Salaries` o eseguito `rclone.exe` dalla chiavetta USB `E:\Tools\`. I file sul Desktop sono stati cancellati.

**Workflow Forense FOR500**:
1. Applicare `.LOG1`/`.LOG2` su `SYSTEM`, `NTUSER.DAT` e `UsrClass.dat` con `rla.exe`.
2. Eseguire `SBECmd.exe` su `UsrClass.dat`: `BagMRU` mostra la navigazione di `\\FS01\HR_Salaries` alle `14:12:05 UTC` e di `E:\Tools` alle `14:14:20 UTC`.
3. Verificare `SYSTEM\ControlSet001\Services\bam\State\UserSettings\S-1-5-21-...-1001`: compare `\Device\HarddiskVolume5\Tools\rclone.exe` eseguito alle `14:15:02 UTC` (confermando l'esecuzione da CLI, assente in `UserAssist`).
4. Controllare `NTUSER.DAT\...\WordWheelQuery`: presenza della ricerca `"stipendi 2026"` alle `14:10:11 UTC`.
5. Correlare i timestamp in UTC verificando `TimeZoneInformation` (`ActiveTimeBias = -60`).
