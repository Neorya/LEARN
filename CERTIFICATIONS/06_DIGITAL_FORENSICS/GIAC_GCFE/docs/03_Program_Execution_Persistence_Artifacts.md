# 03 — Program Execution & Persistence Artifacts

> **Peso d'esame GCFE**: ~22% | **SANS FOR500**: Book 3 & Book 4

---

## 1. La Regola d'Oro del GCFE: Esecuzione vs Presenza

Uno dei concetti più testati nell'esame GIAC GCFE è distinguere con precisione rigorosa quali artefatti **provano l'esecuzione** di un programma e quali dimostrano soltanto la **presenza/interazione** del file sul sistema.

| Artefatto | Posizione | Prova Esecuzione? | Run Count | Timestamp Principali | Note Chiave |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Prefetch (`.pf`)** | `C:\Windows\Prefetch\` | **Sì** | **Sì** | Ultima esecuzione (Win 7) / **Ultime 8 esecuzioni** (Win 8/10/11) | Include file/DLL/directory caricate nei primi 10s. Disabilitato di default su Windows Server! |
| **Shimcache (`AppCompatCache`)** | `SYSTEM\...\AppCompatCache` | **NO** (solo presenza/ispezione) | No | **Standard Info `$MFT` Modified Time** del file | Scritto solo allo shutdown/reboot. Su Win 10/11 **non** ha Execution Flag! |
| **Amcache (`Amcache.hve`)** | `C:\Windows\AppCompat\Programs\Amcache.hve` | **NO** (presenza/installazione) | No | Key LastWrite = prima registrazione; LinkDate = compilazione | Contiene **SHA-1** del binario (`FileId` senza i primi 4 zeri `0000`). |
| **SRUM (`SRUDB.dat`)** | `C:\Windows\System32\sru\SRUDB.dat` | **Sì** (con utente e rete!) | No (durata/cicli) | Intervalli orari (~30–60 giorni di retention) | Database ESE; registra byte inviati/ricevuti per processo + SID utente! |
| **BAM / DAM** | `SYSTEM\...\Services\bam\State\UserSettings\<SID>` | **Sì** | No | Ultima esecuzione (UTC) | Attribuzione diretta al **SID** utente; include GUI e CLI. |
| **UserAssist** | `NTUSER.DAT\...\UserAssist` | **Sì** (solo GUI) | **Sì** | Ultima esecuzione (UTC) | Offuscato in ROT13; ignora esecuzioni puramente CLI. |

---

## 2. Windows Prefetch (`.pf`)

Il Prefetch è una funzionalità di ottimizzazione del caricamento delle applicazioni (gestita dal servizio `SysMain` / `Superfetch`). Quando un eseguibile viene lanciato, il kernel monitora i primi **10 secondi** di attività I/O e salva un file `.pf` in `C:\Windows\Prefetch\`.

### Convenzione di Naming e Hash
Formato: `<EXECUTABLE_NAME>-<8_CHAR_HASH>.pf` (es. `MIMIKATZ.EXE-4A2B1C3D.pf`).
- L'hash a 8 caratteri esadecimali è calcolato dal **percorso completo dell'eseguibile** (es. `C:\Users\Public\mimikatz.exe`).
- **Eccezione Hosting Processes**: per processi che ospitano codice esterno (`SVCHOST.EXE`, `DLLHOST.EXE`, `RUNDLL32.EXE`, `MMC.EXE`, `BACKGROUNDTASKHOST.EXE`), l'hash include anche i **parametri della riga di comando**, generando file `.pf` separati per ciascuna invocazione!

### Versioni e Compressione (Windows 10/11)
- **Win XP/2003**: v17 (`0x11`), non compresso, signature `SCCA` a offset `0x04`.
- **Win Vista/7**: v23 (`0x17`), non compresso, 1 timestamp di ultima esecuzione.
- **Win 8/8.1**: v26 (`0x1A`), **ultimi 8 timestamp di esecuzione**, limite file alzato da 128 a **1024 file `.pf`**.
- **Win 10/11**: v30 (`0x1E`) / v31 (`0x1F`), **compresso con algoritmo XPRESS Huffman** — i primi 4 byte sono **`MAM\x04`** invece di `SCCA`!
- **Controllo Registro**: `SYSTEM\ControlSet00X\Control\Session Manager\Memory Management\PrefetchParameters\EnablePrefetcher` (`0`=Disabilitato, `1`=App, `2`=Boot, `3`=Entrambi).

### Metadati Forensi Estratti da un `.pf`
1. **Timestamp del file `.pf` su disco**: Creation Time = prima esecuzione (~+10s); Modification Time = ultima esecuzione.
2. **Timestamp interni**: fino alle **ultime 8 esecuzioni** (UTC).
3. **Run Count**: numero totale di esecuzioni.
4. **Volume Information**: Device Path (`\VOLUME{...}`), Volume Creation Time, **Volume Serial Number (VSN)** (utile per capire se l'eseguibile girava da una USB!).
5. **File & Directory References**: elenco di file, DLL, script o documenti aperti dal processo nei primi 10 secondi (es. `WINRAR.EXE-*.pf` che referenzia `C:\Users\Alice\Desktop\HR_Data.xlsx` e `E:\exfil.rar`!).

```powershell
# Parsing Prefetch con PECmd (Eric Zimmerman)
.\PECmd.exe -d "C:\Cases\CASE01\Windows\Prefetch" --csv "C:\Cases\CASE01\CSV" --csvf "Prefetch_Summary.csv" -q
```

> **Trappola d'esame**: Se trovi due file `RCLONE.EXE-1A2B3C4D.pf` e `RCLONE.EXE-9F8E7D6C.pf`, significa che `rclone.exe` è stato eseguito da **due percorsi diversi** (es. `C:\Users\Alice\Downloads\` e `E:\Tools\`). Inoltre, ricorda che su **Windows Server** il Prefetch è **disabilitato di default** (`EnablePrefetcher = 0`).

---

## 3. Shimcache (AppCompatCache)

Lo **Shimcache** (Application Compatibility Cache) traccia i file per determinare se necessitano di *shim* di compatibilità.
- **Percorso Registro**: `SYSTEM\ControlSet00X\Control\Session Manager\AppCompatCache\AppCompatCache`
- **Comportamento Critico**:
  - Le entry vengono mantenute **in RAM** e scritte nel Registro **solo allo shutdown o riavvio pulito** del sistema (in un'acquisizione live mancano le attività dall'ultimo reboot!).
  - Su Windows 10/11 ogni entry inizia con la signature **`10ts`** (Windows 10) e contiene: **Percorso file**, **Last Modified Timestamp (`$STANDARD_INFORMATION` `$MFT`)**, e dimensione dati.
  - Le entry sono ordinate cronologicamente **dalla più recente (Position 0) alla più vecchia** (max ~1024 entry).
  - **NON contiene un Execution Flag su Windows 10/11** (l'Execution Flag esisteva su Win 7/8/8.1, ma su Win 10 è stato rimosso). Un file può entrare nello Shimcache semplicemente perché Explorer ne ha letto i metadati o l'utente ha navigato la cartella!

```powershell
# Parsing Shimcache con AppCompatCacheParser (Eric Zimmerman)
.\AppCompatCacheParser.exe -f "C:\Cases\CASE01\CleanHives\SYSTEM" `
                           --csv "C:\Cases\CASE01\CSV" --csvf "Shimcache.csv"
```

> **Trappola d'esame**: Il timestamp mostrato da `AppCompatCacheParser` **NON è il tempo di esecuzione**! È il **Last Modified Time (`$SI`) del file eseguibile** al momento in cui è stato inserito in cache. Se un attaccante usa *timestomping* sul file, lo Shimcache erediterà quel timestamp manipolato, ma la **Position (0..1023)** tradirà l'ordine reale di comparsa sul sistema!

---

## 4. Amcache (`Amcache.hve`)

`Amcache.hve` (`C:\Windows\AppCompat\Programs\Amcache.hve`) è un hive di Registro introdotto da Windows 7/8 per il servizio `Application Experience` (`aeinv.dll`).
- **Chiavi Principali (Windows 10 1709+ / Windows 11)**:
  - `Root\InventoryApplicationFile`: elenca eseguibili, DLL e script con **LowerCaseLongPath**, **FileId** (i 40 caratteri esadecimali dopo `0000` sono l'**hash SHA-1** del file!), `Publisher`, `Version`, `Size`, `LinkDate` (timestamp compilazione PE), `IsOsComponent`.
  - `Root\InventoryApplication`: programmi installati (nome, versione, `InstallDate`, `UninstallString`).
  - `Root\InventoryDriverBinary`: driver kernel (`.sys`) caricati o presenti, con SHA-1 e `DriverSigned`.
  - `Root\InventoryDeviceContainer`: dispositivi collegati (inclusi USB e Bluetooth).
- **Windows 7 / Win 10 pre-1709**: usava la chiave `Root\File\{Volume-GUID}\<MFT-Ref>` (con `101` = SHA-1, `15` = Full Path).

```powershell
# Parsing Amcache.hve con AmcacheParser (Eric Zimmerman) - -i include tutti i file (non solo unassociated)
.\AmcacheParser.exe -f "C:\Cases\CASE01\Amcache.hve" -i `
                    --csv "C:\Cases\CASE01\CSV" --csvf "Amcache.csv"
```

---

## 5. SRUM (System Resource Usage Monitor)

Introdotto da Windows 8, **SRUM** (`C:\Windows\System32\sru\SRUDB.dat`, database **ESE/Extensible Storage Engine**) registra ogni ora l'utilizzo delle risorse per applicazione e utente, mantenendo **30–60 giorni** di storico (anche dopo la cancellazione dell'eseguibile!).

### Tabelle ESE Forensi Principali in `SRUDB.dat`

| GUID Tabella | Nome | Valore Investigativo |
| :--- | :--- | :--- |
| `{D10CA2FE-6FCF-4F6D-848E-B2E99266FA89}` | **Application Resource Usage** | Prova di esecuzione (`AppId`), **SID utente (`UserId`)**, `ForegroundCycleTime`, `BytesRead`, `BytesWritten`. |
| `{973F5D5C-1D90-4944-BE8E-24B94231A174}` | **Network Data Usage Monitor** | **Esfiltrazione dati!** Mostra `BytesSent` e `BytesRecvd` per singolo processo e utente, più l'interfaccia di rete (`InterfaceLuid`). |
| `{DD6636C4-8929-4683-974E-22C046A43763}` | **Network Connectivity Usage** | Durata connessione (`ConnectedTime`) e profilo di rete (`InterfaceLuid`). |
| `{FEE4E14F-02A9-4550-B5CE-5FA2DA202E37}` | **Energy Usage** | Utilizzo batteria/energia per applicazione. |

```powershell
# Parsing SRUDB.dat (fornire anche l'hive SOFTWARE per risolvere i nomi delle reti e i SID!)
.\SrumECmd.exe -f "C:\Cases\CASE01\sru\SRUDB.dat" -r "C:\Cases\CASE01\CleanHives\SOFTWARE" `
               --csv "C:\Cases\CASE01\CSV"
```

> **Trappola d'esame**: Un attaccante usa `rclone.exe` o `powershell.exe` per esfiltrare 4.2 GB verso un cloud esterno e poi cancella il binario e svuota i log di rete. **SRUM (`Network Data Usage`)** conserverà per 30–60 giorni il percorso del binario, il **SID dell'utente** e gli esatti **`BytesSent`**!

---

## 6. Meccanismi di Persistenza Windows (Triage Forense)

### 6.1 Chiavi Run / RunOnce / Winlogon
- `SOFTWARE\Microsoft\Windows\CurrentVersion\Run` (e `RunOnce`, più la variante `WOW6432Node` per 32-bit)
- `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Run` (e `RunOnce`)
- `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon`: valori `Userinit` (default: `C:\Windows\system32\userinit.exe,`) e `Shell` (default: `explorer.exe`).
- **Startup Folders**:
  - `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp`
  - `C:\Users\<user>\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup`

### 6.2 Scheduled Tasks (Operazioni Pianificate)
- **File XML su disco**: `C:\Windows\System32\Tasks\` (contengono `<Command>`, `<Arguments>`, `<Triggers>`, `<UserId>`).
- **Chiavi Registro**:
  - `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\TaskCache\Tree\<TaskName>` (contiene `Id` GUID e `SD` Security Descriptor).
  - `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\TaskCache\Tasks\{GUID}` (contiene `Actions`, `Triggers`, `DynamicInfo` con **LastRunTime** e **LastTaskResult**).
- **Event Log**: `Microsoft-Windows-TaskScheduler/Operational.evtx` (Event ID `106` Registered, `140` Updated, `141` Deleted, `200` Executed, `201` Completed) e `Security.evtx` (`4698` Created, `4702` Updated).

### 6.3 Windows Services
- **Registro**: `SYSTEM\ControlSet00X\Services\<ServiceName>`
  - `ImagePath`: comando/binario eseguito (attenzione a `cmd.exe /c ...`, `powershell -enc ...` o percorsi in `C:\Users\Public\`).
  - `Start`: `0`=Boot, `1`=System, `2`=**Automatic**, `3`=Manual, `4`=Disabled.
  - `Type`: `0x10`=Own Process, `0x20`=Share Process (`svchost.exe` → controllare subkey `Parameters\ServiceDll`).
- **Event Log**: `System.evtx` **Event ID `7045`** (Nuovo servizio installato) e `Security.evtx` **Event ID `4697`**.

### 6.4 WMI Permanent Event Subscriptions (Persistenza Fileless)
Gli attaccanti creano 3 oggetti persistenti nel repository WMI (`C:\Windows\System32\wbem\Repository\OBJECTS.DATA`):
1. **`__EventFilter`**: condizione trigger (es. ogni 60s, avvio sistema, logon utente).
2. **`__EventConsumer`** (`CommandLineEventConsumer` o `ActiveScriptEventConsumer`): il payload da eseguire.
3. **`__FilterToConsumerBinding`**: collega il filtro al consumer.

- **Event Log**: `Microsoft-Windows-WMI-Activity/Operational.evtx` (**Event ID `5861`** registra la creazione di Permanent Event Consumers!).
- **Analisi offline**: tool `PyWMIPersistenceFinder.py` su `OBJECTS.DATA` oppure `Autoruns` (`autorunsc.exe -a * -c -h -s -v`) su sistemi live.
