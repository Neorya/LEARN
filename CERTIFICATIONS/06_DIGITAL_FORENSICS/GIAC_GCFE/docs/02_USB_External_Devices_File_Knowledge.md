# 02 — USB, External Devices & File Knowledge Artifacts

> **Peso d'esame GCFE**: ~20% | **SANS FOR500**: Book 2 & Book 3

---

## 1. Analisi Forense dei Dispositivi USB (Metodologia a 7 Step FOR500)

Ricostruire il collegamento di un dispositivo USB su Windows richiede la correlazione di **più artefatti indipendenti** distribuiti tra `SYSTEM`, `SOFTWARE`, `NTUSER.DAT` e `SetupAPI.dev.log`.

```
  [1. Identificazione Device]     SYSTEM\...\Enum\USBSTOR  +  Enum\USB (VID/PID)
               │                  (Vendor, Product, Serial Number)
               ▼
  [2. Prima Connessione]          C:\Windows\inf\setupapi.dev.log (LOCAL TIME!)
               │                  + Key LastWrite / Properties {83da6326...}\0064
               ▼
  [3. Volume GUID & Lettera]      SYSTEM\MountedDevices  +  SOFTWARE\...\EMD\EMDMgmt
               │                  (Volume Name, VSN - Volume Serial Number, Drive Letter)
               ▼
  [4. Attribuzione Utente]        NTUSER.DAT\...\Explorer\MountPoints2\{GUID}
               │                  (Quale utente era loggato quando il volume è stato montato)
               ▼
  [5. Ultima Connessione/Rimoz.]  Enum\USBSTOR\...\Properties\{83da6326-97a6-4088-9453-a1923f573b29}
                                  (0064=First Install, 0066=Last Arrival, 0067=Last Removal)
```

### Step 1 — Identificazione del Dispositivo (`USBSTOR` & `USB`)
- **Percorso**: `SYSTEM\ControlSet00X\Enum\USBSTOR\<Disk&Ven_...&Prod_...&Rev_...>\<SerialNumber>`
  - Esempio: `Disk&Ven_SanDisk&Prod_Ultra&Rev_1.00\4C530001230415112345&0`
- **Serial Number Univoco vs Generato da Windows**:
  - Se il **secondo carattere** del Serial Number è `&` (es. `7&1a2b3c4d&0`), il dispositivo **NON possiede un seriale hardware univoco (iSerialNumber)**: Windows lo ha generato localmente in base alla porta USB.
  - Un seriale senza `&` in seconda posizione (es. `4C530001230415112345&0`, dove `&0` finale è solo l'istanza LUN) è un **seriale hardware univoco**, utile per provare che **quella esatta chiavetta** è stata collegata anche su altri PC.
- **VID & PID**: `SYSTEM\ControlSet00X\Enum\USB\VID_0781&PID_5581\<SerialNumber>` (es. `VID_0781` = SanDisk).

### Step 2 — Prima Connessione (`SetupAPI.dev.log` e Properties `0064`)
- **File**: `C:\Windows\inf\setupapi.dev.log` (Windows Vista/7/10/11).
- **ATTENZIONE AL FUSO ORARIO**: I timestamp in `setupapi.dev.log` sono registrati in **LOCAL TIME** del sistema, **non** in UTC!
```text
>>>  [Device Install (Hardware initiated) - USB\VID_0781&PID_5581\4C530001230415112345]
>>>  Section start 2026/05/12 09:42:18.312
     dvi: {Plug and Play Service: Device Install for USBSTOR\DISK&VEN_SANDISK&PROD_ULTRA&REV_1.00\4C530001230415112345&0}
```
- **Chiave Properties (Windows 8/10/11 — UTC)**:
  `SYSTEM\ControlSet00X\Enum\USBSTOR\<Device>\<Serial>\Properties\{83da6326-97a6-4088-9453-a1923f573b29}\`
  - **`0064`**: **First Install Date** (UTC) — corrisponde a `setupapi.dev.log`!
  - **`0066`**: **Last Arrival Date** (UTC) — ultima connessione del dispositivo.
  - **`0067`**: **Last Removal Date** (UTC) — ultima rimozione del dispositivo.

> **Trappola d'esame**: In `setupapi.dev.log` il timestamp è in **Local Time**, mentre nella chiave `Properties\{83da6326...}\0064` è in **UTC**. Inoltre, su Windows 10/11 i file `setupapi.dev.log` ruotano quando superano una certa dimensione (`setupapi.dev.YYYYMMDD_HHMMSS.log`).

### Step 3 — Mappatura Volume GUID, Drive Letter e Volume Name
1. **`SYSTEM\MountedDevices`**:
   - Contiene valori `\DosDevices\E:` (lettera di unità) e `\??\Volume{GUID}`.
   - I dati binari (UTF-16LE) dei dispositivi rimovibili contengono il percorso `USBSTOR` incluso il **Serial Number** (`_??_USBSTOR#Disk&Ven_SanDisk...#4C530001230415112345&0#{53f56307-...}`).
   - **Attenzione**: `MountedDevices` memorizza solo l'**ultima** chiavetta che ha usato la lettera `E:`, ma i valori `\??\Volume{GUID}` persistono per ogni dispositivo.
2. **`SOFTWARE\Microsoft\Windows NT\CurrentVersion\EMDMgmt`**:
   - Popolata dal servizio ReadyBoost/SysMain (se attivo). Contiene il **Volume Name** (es. `BACKUP_HR`) e il **Volume Serial Number (VSN)** in formato decimale (convertire in Hex per confrontarlo con i file `.lnk`!).
   - Esempio nome chiave: `_??_USBSTOR#Disk&Ven_SanDisk...#4C530001230415112345&0#{...}BACKUP_HR_314159265`
3. **`SOFTWARE\Microsoft\Windows Portable Devices\Devices`**:
   - Mappa il seriale del dispositivo al **Volume Name** (`FriendlyName`) o alla **Drive Letter** (utile anche per smartphone MTP/PTP).

### Step 4 — Attribuzione all'Utente (`MountPoints2`)
- **Percorso**: `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\MountPoints2\{Volume-GUID}`
- **Valore forense**: Se il `{Volume-GUID}` trovato in `SYSTEM\MountedDevices` compare dentro `NTUSER.DAT` dell'utente **Alice**, dimostra che la chiavetta era collegata durante la sessione di **Alice**. Il *LastWrite Time* della chiave `{Volume-GUID}` indica l'ultimo collegamento (o primo accesso) da parte di quell'utente.
- Anche le **share di rete mappate** compaiono qui nel formato `##ServerName#ShareName` (es. `##10.10.10.5#Confidential`).

### Event Logs Correlati ai Dispositivi USB
- **`Microsoft-Windows-DriverFrameworks-UserMode/Operational.evtx`** (se abilitato): Event ID `2003`, `2004`, `2010` (connessione), `2100`/`2102` (disconnessione).
- **`Microsoft-Windows-Partition/Diagnostic.evtx`** (Windows 10/11, abilitato di default!): **Event ID `1006`** registra **Make, Model, Serial Number, Capacity e VBR/MBR** ad ogni connessione/disconnessione!

---

## 2. File Knowledge Artifacts: LNK Files (Windows Shortcut)

I file `.lnk` (Shell Link Binary Format, magic header `4C 00 00 00`) vengono creati **automaticamente** da Windows ogni volta che un utente apre un file locale o remoto (anche se il file originale viene poi cancellato o era su USB!).

### Posizioni Principali dei file `.lnk`
- `C:\Users\<user>\AppData\Roaming\Microsoft\Windows\Recent\*.lnk`
- `C:\Users\<user>\AppData\Roaming\Microsoft\Office\Recent\*.lnk`
- Desktop, Start Menu, Taskbar.

### Anatomia Forense di un File `.lnk`
1. **Timestamps del file `.lnk` stesso (nel `$MFT`)**:
   - **Creation Time del `.lnk`** = **Prima apertura** del file target da parte dell'utente.
   - **Modification Time del `.lnk`** = **Ultima apertura** del file target da parte dell'utente.
2. **Metadati interni al file `.lnk` (relativi al file TARGET)**:
   - **Target MACB Timestamps** (Created, Accessed, Modified del file target al momento dell'apertura).
   - **Target File Size** (dimensione in byte).
   - **Volume Information**: Drive Type (`Fixed`, `Removable`, `Network`), **Volume Label** (es. `USB_DATA`), **Volume Serial Number (VSN)** in hex (es. `12B9-E401`).
   - **Local Base Path / Network Share**: percorso completo del target.
   - **Distributed Link Tracking (`TrackerDataBlock`)**:
     - **NetBIOS Machine Name** del computer su cui il file risiedeva quando è stato creato/aperto.
     - **Volume Object ID** e **File Object ID** (GUID Version 1 contenente il **MAC Address** della scheda di rete negli ultimi 6 byte + timestamp di creazione dell'Object ID!).
   - **MFT Entry Number & Sequence Number**: presenti nei `LinkTargetIDList` (`BEEF0004`)!

```powershell
# Parsing di tutti i file .lnk di un profilo utente con LECmd (Eric Zimmerman)
.\LECmd.exe -d "C:\Cases\CASE01\Users\Alice\AppData\Roaming\Microsoft\Windows\Recent" `
            --csv "C:\Cases\CASE01\CSV" --csvf "LNK_Alice.csv" --all
```

> **Trappola d'esame**: Un file `.lnk` contiene **due set distinti di timestamp**: i timestamp del **file `.lnk` su disco** (Created = *prima* apertura del documento, Modified = *ultima* apertura) e i timestamp **interni** (Created/Modified/Accessed del *file target* originale). Confonderli è uno degli errori più testati al GCFE!

---

## 3. Jump Lists (Automatic & Custom Destinations)

Introdotte da Windows 7, le Jump Lists tengono traccia dei file recenti e fissati (pinned) **per singola applicazione** (identificata da un **AppID** hash a 64-bit).

| Tipo | Percorso | Formato Interno |
| :--- | :--- | :--- |
| **Automatic Destinations** | `C:\Users\<user>\AppData\Roaming\Microsoft\Windows\Recent\AutomaticDestinations\<AppID>.automaticDestinations-ms` | **OLE Compound File (MS-CFB)**: contiene stream numerati in esadecimale (ciascuno è un **file `.lnk` completo**!) + uno stream speciale chiamato **`DestList`**. |
| **Custom Destinations** | `C:\Users\<user>\AppData\Roaming\Microsoft\Windows\Recent\CustomDestinations\<AppID>.customDestinations-ms` | File binario creato dall'applicazione stessa contenente una sequenza di strutture `.lnk` (es. file pinned o categorie custom di Chrome/Office). |

### Valore Forense dello Stream `DestList`
Lo stream `DestList` nelle Automatic Destinations aggiunge metadati non presenti nei normali `.lnk`:
- **Access Count** (quante volte quel file è stato aperto con quella specifica applicazione).
- **Last Recorded Access Timestamp** (UTC).
- **Pin Status** (se l'utente ha fissato il file nella Jump List).
- **NetBIOS Hostname** e **Droid Volume/File ID**.
- **Nota critica**: Anche se un utente svuota la cartella `Recent`, spesso le Jump Lists o le loro copie nelle VSS sopravvivono. Esempi di AppID celebri: `9b9cdc69c1c24e2b` (Notepad), `f01b4d95cf55d32a` (Windows Explorer), `5f7b5f1e01b83767` (Quick Access / Frequent Folders).

```powershell
# Parsing completo Jump Lists con JLECmd (Eric Zimmerman)
.\JLECmd.exe -d "C:\Cases\CASE01\Users\Alice\AppData\Roaming\Microsoft\Windows\Recent" `
             --csv "C:\Cases\CASE01\CSV" --csvf "JumpLists_Alice.csv" -q
```

---

## 4. Recycle Bin Forensics (`$I` e `$R`)

Quando un utente elimina un file tramite Windows Explorer (tasto `Canc`, **non** `Shift+Canc` e **non** da `cmd.exe`/`del` o da chiavetta USB rimovibile), il file viene spostato in:
`C:\$Recycle.Bin\<SID>\`

Per ogni file o cartella eliminata vengono creati **due file** con lo stesso identificativo casuale a 6 caratteri (es. `A1B2C3`):
1. **`$R<6chars>.<ext>`**: il **contenuto originale** del file (o la directory con tutto il suo contenuto).
2. **`$I<6chars>.<ext>`**: il file di **metadati** creato al momento della cancellazione.

### Struttura Binaria del File `$I` (Vista/7/8 vs Windows 10/11)

| Offset | Dimensione | Versione `0x01` (Vista / 7 / 8.1) | Versione `0x02` (Windows 10 / 11) |
| :--- | :--- | :--- | :--- |
| `0x00` | 8 byte | Header Version = `0x0000000000000001` | Header Version = `0x0000000000000002` |
| `0x08` | 8 byte | **Original File Size** (little-endian int64) | **Original File Size** (little-endian int64) |
| `0x10` | 8 byte | **Deletion Timestamp** (Windows FILETIME UTC) | **Deletion Timestamp** (Windows FILETIME UTC) |
| `0x18` | 4 byte | *(inizio path UTF-16LE, fisso 520 byte)* | **Path Length** (numero di caratteri UTF-16LE incluso null) |
| `0x1C` | Variabile | *(continuazione path)* | **Original File Path** (UTF-16LE, lunghezza variabile) |

```powershell
# Parsing Recycle Bin con RBCmd (Eric Zimmerman)
.\RBCmd.exe -d "C:\Cases\CASE01\$Recycle.Bin" --csv "C:\Cases\CASE01\CSV" --csvf "RecycleBin.csv"
```

> **Trappola d'esame**: Se un utente **svuota il Cestino**, il file `$R` viene cancellato (i suoi cluster possono essere sovrascritti), ma spesso il piccolo file `$I` (o il suo record residente nel `$MFT`) rimane recuperabile! Trovare un `$I` orfano senza `$R` dimostra comunque **quando** il file è stato cestinato, la sua **dimensione originale** e il suo **percorso completo**. Viceversa, trovare un `$R` senza `$I` accade raramente (es. ripristino parziale o cancellazione selettiva).

---

## 5. Tabella Comparativa: File & Folder Knowledge Artifacts

| Artefatto | Cosa Prova | Mostra File su USB/Rete? | Sopravvive alla Cancellazione del Target? | Contiene Access/Run Count? |
| :--- | :--- | :---: | :---: | :---: |
| **LNK Files** | Apertura di un file specifico (prima e ultima volta) | **Sì** (con VSN e NetBIOS) | **Sì** | No |
| **Jump Lists (`DestList`)** | Apertura file tramite una specifica applicazione (AppID) | **Sì** | **Sì** | **Sì** |
| **Shellbags** | Navigazione di una **cartella** in Explorer (non singoli file!) | **Sì** (anche ZIP e SMB) | **Sì** | No |
| **Recycle Bin (`$I`/`$R`)** | Cancellazione interattiva di file/cartelle locali + SID utente | No (USB non usa `$Recycle.Bin` su C:) | **`$I` sì** (anche se `$R` è rimosso) | No |
| **`RecentDocs` / `OpenSavePidlMRU`** | Apertura/salvataggio file via Explorer o Dialog Box | **Sì** | **Sì** | No (solo ordine MRU) |
