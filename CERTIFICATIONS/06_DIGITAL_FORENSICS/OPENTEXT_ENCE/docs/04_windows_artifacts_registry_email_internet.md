# Modulo 04 — Windows Artifacts, Registry, Email & Internet Artifacts con EnCase

## 1. Windows Registry Forensics nel Registry Viewer di EnCase

In EnCase, i file Registry hive (header `regf` = `72 65 67 66`) sono **Compound Files**: espandendoli tramite *View File Structure* o l'Evidence Processor, EnCase li monta nel Tree Pane consentendo di esplorare chiavi, valori e soprattutto il **Last Written Timestamp** di ciascuna chiave (memorizzato in UTC `FILETIME`).

### Posizione dei File Hive Principali su Windows

| Hive | Percorso su Disco | Valore Investigativo Principale |
|---|---|---|
| **`SYSTEM`** | `C:\Windows\System32\config\SYSTEM` | ComputerName, TimeZoneInformation, USBSTOR, MountedDevices, Servizi, Rete |
| **`SOFTWARE`** | `C:\Windows\System32\config\SOFTWARE` | Versione OS, installazione software, ProfileList (mapping SID -> Utente), Run/RunOnce, NetworkList (Wi-Fi) |
| **`SAM`** | `C:\Windows\System32\config\SAM` | Account locali, RID, Last Login Time, Password Reset Time, Failed Login Count, gruppi locali |
| **`SECURITY`** | `C:\Windows\System32\config\SECURITY` | Policy di audit, LSA Secrets |
| **`NTUSER.DAT`** | `C:\Users\<User>\NTUSER.DAT` | Attività specifica utente: RecentDocs, TypedPaths, RunMRU, UserAssist (ROT13!), WordWheelQuery, MountPoints2 |
| **`UsrClass.dat`** | `C:\Users\<User>\AppData\Local\Microsoft\Windows\UsrClass.dat` | **ShellBags** (cartelle esplorate, anche su chiavette USB o cartelle poi eliminate!) |
| **`Amcache.hve`** | `C:\Windows\AppCompat\Programs\Amcache.hve` | Eseguibili presenti/eseguiti sul sistema con hash **SHA-1** e metadati PE |

### Chiavi di Registro ad Alta Frequenza negli Esami EnCE

1. **Identificazione ControlSet Attivo**:
   `SYSTEM\Select` -> valore **`Current`** (es. `1` = `ControlSet001`; `CurrentControlSet` **non esiste** su disco nell'hive `SYSTEM` offline, è un link simbolico a runtime!).
2. **Time Zone del Sistema**:
   `SYSTEM\ControlSet00X\Control\TimeZoneInformation` -> `TimeZoneKeyName`, `ActiveTimeBias` (minuti rispetto a UTC: es. `-60` = UTC+1).
3. **Dispositivi USB Collegati (USB Forensics)**:
   - `SYSTEM\ControlSet00X\Enum\USBSTOR` -> Vendor, Product, Revision, Serial Number (se il secondo carattere del seriale è `&`, il dispositivo non ha un iSerialNumber univoco hardware e Windows ne ha generato uno locale).
   - `SYSTEM\MountedDevices` -> mappa lettera di unità (`\DosDevices\E:`) al Serial Number/Volume GUID.
   - `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\MountPoints2` -> identifica **quale utente** ha montato il Volume GUID USB.
   - `C:\Windows\inf\setupapi.dev.log` -> data/ora di **prima installazione** del dispositivo USB!
4. **Esecuzione di Programmi da Parte dell'Utente**:
   - **UserAssist**: `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}\Count` — i nomi dei file sono codificati in **ROT13** (EnCase li decodifica automaticamente nell'Artifact Parser); contiene conteggio esecuzioni e ultima data/ora di lancio via Explorer GUI.
   - **Prefetch**: `C:\Windows\Prefetch\<EXE>-<HASH>.pf` — fino a **8 timestamp** di ultime esecuzioni (Windows 8/10/11), run count, file/directory referenziati dall'eseguibile.

> **Trappola d'esame**: In un hive `SYSTEM` analizzato offline in EnCase, `CurrentControlSet` **non è presente**. Devi sempre leggere `SYSTEM\Select\Current` per determinare se esaminare `ControlSet001` o `ControlSet002`.

---

## 2. Artefatti Windows Critici: LNK, Jump Lists, Recycle Bin ed Event Logs

### Windows Shortcut Files (`.lnk`) e Jump Lists
- **Percorso LNK**: `C:\Users\<User>\AppData\Roaming\Microsoft\Windows\Recent\*.lnk`
- **Percorso Jump Lists**: `...\Recent\AutomaticDestinations\*.automaticDestinations-ms` (compound OLE2) e `CustomDestinations`.
- **Dati forensi contenuti in un `.lnk`** (header `4C 00 00 00`):
  - **Target File MACB Timestamps** (date del file di destinazione al momento della creazione/aggiornamento del link).
  - **Target File Size** e **Percorso locale/UNC di rete**.
  - **Volume Serial Number**, Drive Type (Removable/Fixed/Network) e **Volume Label**.
  - **MachineID (NetBIOS name)** e **MAC Address** (nel Tracker Data Block) del computer su cui il file risiedeva — prova fondamentale anche se il file originale o la chiavetta USB non esistono più!

### Windows Recycle Bin (`$Recycle.Bin`)
Dalla versione Windows Vista fino a Windows 11, ogni utente ha una sottocartella nominata con il proprio **SID** (`C:\$Recycle.Bin\S-1-5-21-...-1001\`).
Quando un file viene cestinato, Windows crea una **coppia di file** con lo stesso identificatore casuale di 6 caratteri (es. `XYZ123`):

| File | Funzione | Struttura Interna |
|---|---|---|
| **`$I<random>.<ext>`** | **Metadati di eliminazione** | Header versione (`0x01` Vista-8.1, `0x02` Win10/11), Original File Size (8 B), **Deletion Timestamp UTC** (`FILETIME`, 8 B), Original Path completo (UTF-16LE). |
| **`$R<random>.<ext>`** | **Contenuto reale del file** | Copia esatta del file originale rinominato. |

> **Trappola d'esame**: Un file eliminato con **`Shift + Canc`** (o da una chiavetta USB / share di rete / prompt `del`) **NON** passa dal `$Recycle.Bin` e quindi **non** genera file `$I`/`$R`. Inoltre, se l'utente svuota il Cestino, i file `$I` e `$R` vengono marcati come eliminati nella `$MFT` ma possono spesso essere recuperati finché non sovrascritti!

### Windows Event Logs (`.evtx`)
- **Percorso**: `C:\Windows\System32\winevt\Logs\*.evtx` (header `ElfFile\0`).
- **Event ID essenziali (Security.evtx)**:
  - **`4624`** / **`4625`**: Logon riuscito / Logon fallito (verificare **Logon Type**: `2` = Interactive locale, `3` = Network/SMB, `7` = Unlock, `10` = RemoteInteractive/RDP).
  - **`4634`** / **`4647`**: Logoff.
  - **`4688`**: Creazione nuovo processo (con command line se abilitata).
  - **`4720`** / **`4726`**: Account utente creato / eliminato.
  - **`1102`**: Audit Log cancellato (*Security log was cleared*) — indicatore classico di anti-forensics!
- **System.evtx**: `6005`/`6006` (avvio/arresto Event Log Service), `7045` (nuovo servizio installato).

---

## 3. Email Forensics in EnCase (`.pst`, `.ost`, `.eml`, `.mbox`)

EnCase supporta nativamente l'espansione di archivi email tramite il modulo **Find Email** / **Expand Compound Files**:
- **Microsoft Outlook**:
  - **`.pst`** (*Personal Storage Table*): archivio locale/POP3/esportazione (header `!BDN` = `21 42 44 4E`).
  - **`.ost`** (*Offline Storage Table*): cache locale Exchange/Microsoft 365 (stesso header `!BDN`).
  - **`.msg`**: singolo messaggio esportato (compound OLE2).
- **Mozilla Thunderbird / Apple Mail**: **`.mbox`** (testo piatto concatenato separato da `From `), **`.eml`** (RFC 5322).

### Analisi degli Header Email (Anti-Spoofing)
I campi `From:`, `To:`, `Subject:` e `Date:` possono essere facilmente falsificati dal mittente. L'esaminatore deve sempre analizzare i campi **`Received:`** leggendoli **dal basso verso l'alto** (dal primo server che ha originato l'email fino al server ricevente finale), correlando IP sorgente, `Message-ID`, e risultati **`SPF`**, **`DKIM`** e **`DMARC`** nell'header `Authentication-Results`.

---

## 4. Internet & Browser Artifacts (SQLite & Cache)

I browser moderni memorizzano la quasi totalità degli artefatti in database **SQLite 3** (header `SQLite format 3\0`). EnCase offre il parser integrato (**Internet Artifacts**), ma per l'esame è essenziale conoscere percorsi, tabelle e **formati timestamp**!

| Browser | Percorso Profilo (Windows) | Database Chiave | Formato Timestamp |
|---|---|---|---|
| **Google Chrome / Edge (Chromium)** | `C:\Users\<User>\AppData\Local\Google\Chrome\User Data\Default\` | `History`, `Cookies`, `Login Data`, `Web Data`, `Bookmarks` (JSON) | **WebKit / Chrome Epoch**: microsecondi dal **1° gennaio 1601** UTC |
| **Mozilla Firefox** | `C:\Users\<User>\AppData\Roaming\Mozilla\Firefox\Profiles\<id>.default\` | `places.sqlite` (History + Bookmarks + Downloads), `cookies.sqlite`, `formhistory.sqlite` | **PRTime**: microsecondi dal **1° gennaio 1970** UTC |
| **Safari (macOS)** | `~/Library/Safari/` | `History.db`, `Downloads.plist` | **Mac Absolute Time**: secondi dal **1° gennaio 2001** UTC |
| **IE / Legacy Edge** | `C:\Users\<User>\AppData\Local\Microsoft\Windows\WebCache\` | `WebCacheV01.dat` (ESE / JET Blue DB) | Windows `FILETIME` (100 ns dal 1601) |

### Query SQLite Reali per Analisi Forense Browser (Chrome `History`)
```sql
-- Estrazione cronologia URL visitati con conversione WebKit epoch -> UTC leggibile
SELECT
    datetime(v.visit_time / 1000000 - 11644473600, 'unixepoch') AS visit_utc,
    u.url,
    u.title,
    u.visit_count
FROM visits v
JOIN urls u ON v.url = u.id
ORDER BY v.visit_time DESC
LIMIT 50;

-- Estrazione file scaricati (tabella downloads)
SELECT
    datetime(start_time / 1000000 - 11644473600, 'unixepoch') AS start_utc,
    target_path,
    tab_url,
    total_bytes,
    state
FROM downloads
ORDER BY start_time DESC;
```
*(Nota: `11644473600` è esattamente il numero di secondi tra il 1° gennaio 1601 e il 1° gennaio 1970!)*

> **Trappola d'esame**: Un file SQLite può contenere record **eliminati** ancora recuperabili nei *freelist pages* o nel file companion **WAL (`-wal`)** / **Journal (`-journal`)**! Non esaminare mai solo `History` dimenticando `History-wal` e `History-shm`.

---

## 5. Conditions, Filters ed EnScripts in EnCase

### Conditions vs Filters
- **Conditions**: criteri logici costruiti graficamente (o in sintassi EnScript-like) per filtrare gli oggetti nella Table Pane **senza modificare l'evidenza** (es. `File Ext = "pdf" AND Logical Size > 100000 AND IsDeleted = true`).
- **Filters**: condizioni predefinite o salvate riutilizzabili tra casi diversi (es. *Find Alias Signatures*, *Show Only Notable Hash Matches*).

### EnScript (Linguaggio di Scripting di EnCase)
**EnScript** è un linguaggio compilato orientato agli oggetti simile a **C++ / Java** integrato in EnCase, usato per automatizzare parsing, estrazione artefatti, decodifiche custom e creazione automatica di bookmark.

```cpp
// Esempio concettuale di EnScript: trova file con Signature == "Alias" e crea Bookmark
class MainClass {
  void Main(CaseClass c) {
    if (!c) return;
    BookmarkClass root = new BookmarkClass(c.BookmarkRoot(), "Signature_Alias_Hits", NodeClass::FOLDER);
    ItemIteratorClass iter(c);
    while (EntryClass e = iter.GetNextEntry()) {
      if (e.SignatureResult() == EntryClass::SIG_ALIAS) {
        Console.WriteLine("Alias trovato: " + e.FullPath() + " [Ext: " + e.Extension() + "]");
        new BookmarkDataClass(root, e.Name(), 0, e);
      }
    }
  }
}
```
- **EnPack (`.EnPack`)**: pacchetto compilato/distribuito di EnScript, moduli o librerie (distribuiti anche via OpenText AppWorks / EnCase App Central).

---

## 6. Riepilogo Rapido per l'Esame (Modulo 04)
- **Registry offline**: usare `SYSTEM\Select\Current` per sapere quale `ControlSet00X` è attivo.
- **UserAssist**: memorizzato in `NTUSER.DAT`, nomi codificati in **ROT13**.
- **Recycle Bin**: `$I` = metadati (path originale + data eliminazione UTC); `$R` = dati reali; `Shift+Canc` bypassa il cestino.
- **Event Log**: `4624` (logon ok), `4625` (logon fail), `1102` (log cleared).
- **Browser Timestamps**: Chrome/Edge = microsecondi dal 1601; Firefox = microsecondi dal 1970; Safari = secondi dal 2001.
- **EnScript**: sintassi C++/Java per automazione forense e bookmarking massivo.
