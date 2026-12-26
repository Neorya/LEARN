# 04 — Browser Forensics, Email & Cloud Sync Artifacts

> **Peso d'esame GCFE**: ~18% | **SANS FOR500**: Book 4 & Book 5

---

## 1. Browser Forensics: Chromium (Google Chrome & Microsoft Edge)

Sia **Google Chrome** sia **Microsoft Edge (Chromium)** condividono la stessa architettura di storage basata su **SQLite3**, file JSON e cache binarie.

### Percorsi dei Profili
- **Chrome**: `C:\Users\<user>\AppData\Local\Google\Chrome\User Data\Default\` (e `Profile 1`, `Profile 2`, ...)
- **Edge (Chromium)**: `C:\Users\<user>\AppData\Local\Microsoft\Edge\User Data\Default\`

### Database SQLite e File Forensi Chiave

| File | Formato | Tabelle / Contenuto Forense |
| :--- | :--- | :--- |
| **`History`** | SQLite3 | `urls` (URL, title, visit_count, last_visit_time), `visits` (visit_time, from_visit, **transition**), `downloads` (current_path, target_path, tab_url, total_bytes, start_time, end_time, danger_type), `downloads_url_chains` (catena redirect!), `keyword_search_terms`. |
| **`Network\Cookies`** (o `Cookies`) | SQLite3 | `cookies` (host_key, name, `encrypted_value` cifrato con DPAPI/AES-GCM via `Local State`, creation_utc, last_access_utc). |
| **`Login Data`** | SQLite3 | `logins` (origin_url, username_value, `password_value` cifrato DPAPI/AES-GCM, date_created, times_used). |
| **`Web Data`** | SQLite3 | `autofill` (campi form compilati dall'utente!), `credit_cards`, `autofill_profiles`. |
| **`Bookmarks`** | JSON | Segnalibri salvati, cartelle e `date_added` (WebKit timestamp). |
| **`Preferences` / `Secure Preferences`** | JSON | Estensioni installate (ID, nome, permessi), homepage, profilo Google/Microsoft sincronizzato (`account_info`). |
| **`Cache\Cache_Data\`** | Chromium Simple/Block Cache | `index`, `data_0..3`, `f_xxxxxx` — frammenti HTML, immagini, JS, file scaricati. Analizzabili con `ChromeCacheView` o `Hindsight`. |
| **`Sessions\`** | SNSS binario | `Session_*` e `Tabs_*`: schede aperte e chiuse di recente (utile anche dopo crash). |

### Conversione Timestamp Chromium (WebKit / Chrome Epoch)
Chrome/Edge memorizzano i timestamp come **microsecondi dal 1° gennaio 1601 00:00:00 UTC** (stessa epoca di Windows FILETIME, ma diviso per 10 perché in microsecondi anziché 100ns):

```sql
-- Query SQLite forense: Cronologia + Transizioni + Redirect su Chrome/Edge History
SELECT
    datetime((v.visit_time / 1000000) - 11644473600, 'unixepoch') AS visit_utc,
    u.url,
    u.title,
    v.from_visit,
    (v.transition & 255) AS core_transition,
    u.visit_count
FROM visits v
JOIN urls u ON v.url = u.id
ORDER BY v.visit_time DESC
LIMIT 50;

-- Query SQLite forense: Download con catena di redirect (downloads_url_chains)
SELECT
    datetime((d.start_time / 1000000) - 11644473600, 'unixepoch') AS start_utc,
    d.target_path,
    d.total_bytes,
    d.tab_url,
    c.url AS download_chain_url
FROM downloads d
JOIN downloads_url_chains c ON d.id = c.id
ORDER BY d.start_time DESC;
```

### Codici `core_transition` (`transition & 0xFF`) in Chromium
- `0` (`LINK`): utente ha cliccato un link.
- `1` (`TYPED`): utente ha **digitato manualmente** l'URL nella barra degli indirizzi (alta prova di intenzionalità!).
- `2` (`AUTO_BOOKMARK`): aperto da segnalibro.
- `5` (`GENERATED`): selezionato dai suggerimenti della barra indirizzi (es. ricerca Google).
- `7` (`FORM_SUBMIT`): invio di un form HTML.
- `8` (`RELOAD`): ricaricamento pagina.

> **Trappola d'esame**: L'offset in secondi tra il `1601-01-01` (WebKit/FILETIME) e il `1970-01-01` (Unix Epoch) è **`11644473600`**. Inoltre, ricorda di acquisire sempre i file **`-wal`** e **`-shm`** insieme ai database SQLite (es. `History-wal`, `History-shm`), altrimenti le visite recenti non ancora consolidate nel DB principale andranno perse!

---

## 2. Browser Forensics: Mozilla Firefox

- **Percorso Profilo**: `C:\Users\<user>\AppData\Roaming\Mozilla\Firefox\Profiles\<random>.default-release\`
- **Cache**: `C:\Users\<user>\AppData\Local\Mozilla\Firefox\Profiles\<random>.default-release\cache2\entries\`

### Database SQLite Principali di Firefox
| File | Tabelle Chiave | Timestamp Format |
| :--- | :--- | :--- |
| **`places.sqlite`** | `moz_places` (url, title, visit_count), `moz_historyvisits` (visit_date, from_visit, visit_type), `moz_bookmarks`, `moz_annos` (metadati download: path locale, dimensione!). | **PRTime** (microsecondi dal `1970-01-01 00:00:00 UTC`) |
| **`cookies.sqlite`** | `moz_cookies` (host, name, value, creationTime, lastAccessed, expiry). | PRTime (microsecondi) / `expiry` in secondi Unix |
| **`formhistory.sqlite`** | `moz_formhistory` (fieldname, value, timesUsed, firstUsed, lastUsed). | PRTime |
| **`logins.json` + `key4.db`** | Credenziali salvate (cifrate tramite `key4.db` / master password). | Millisecondi Unix |
| **`sessionstore-backups/`** | `recovery.jsonlz4`, `previous.jsonlz4` — schede aperte compresse in Mozilla LZ4. | Millisecondi Unix |

```sql
-- Query SQLite forense: Cronologia Firefox (places.sqlite — PRTime)
SELECT
    datetime(hv.visit_date / 1000000, 'unixepoch') AS visit_utc,
    p.url,
    p.title,
    hv.visit_type,
    p.visit_count
FROM moz_historyvisits hv
JOIN moz_places p ON hv.place_id = p.id
ORDER BY hv.visit_date DESC
LIMIT 50;
```
*(In `moz_historyvisits`, `visit_type`: `1`=Link, `2`=Typed, `3`=Bookmark, `5`=Redirect Permanent, `6`=Redirect Temporary, `7`=Download).*

---

## 3. Legacy IE / Edge & Windows ESE (`WebCacheV01.dat`)

Anche quando un utente utilizza Chrome o Firefox, Windows continua ad aggiornare **`WebCacheV01.dat`** (`C:\Users\<user>\AppData\Local\Microsoft\Windows\WebCache\WebCacheV01.dat`), un database **ESE (Extensible Storage Engine)** condiviso da WinINet, Internet Explorer, Edge Legacy, Office e vari componenti di sistema!
- **Contenuto Forense**:
  - Tabelle `Containers` (mappa `ContainerId` al nome: `History`, `Content`, `Cookies`, `iedownload`, `MSHist*`).
  - Tabelle `Container_<N>`: URL visitati, file scaricati, **file locali aperti tramite Explorer/Office (`file:///C:/...`)**!
  - **File di transazione**: `V01.log`, `V01tmp.log`, `V01.chk` (stessa regola di `SRUDB.dat`: eseguire recovery con `esentutl /r V01 /d` se dirty!).
- **Tool di analisi**: `ESEDatabaseView`, `IECacheView`, `BrowsingHistoryView`, `Hindsight` (per Chromium), `Axiom`, `Plaso`.

### Zone.Identifier (Mark of the Web — MOTW)
Quando un file viene scaricato da Internet tramite un browser moderno (Chrome, Edge, Firefox) su un volume **NTFS**, il browser crea automaticamente un **Alternate Data Stream (ADS)** chiamato **`Zone.Identifier`**:
```text
# Visualizzazione ADS Zone.Identifier in PowerShell
Get-Content -Path "C:\Users\Alice\Downloads\Invoice_2026.zip" -Stream Zone.Identifier

# Output tipico:
[ZoneTransfer]
ZoneId=3
ReferrerUrl=https://mail.corporate-example.com/
HostUrl=https://cdn.malicious-example.net/payload/Invoice_2026.zip
```
- **`ZoneId` valori**: `0`=Local Machine, `1`=Local Intranet, `2`=Trusted Sites, **`3`=Internet**, `4`=Restricted Sites.
- **Valore forense**: `HostUrl` e `ReferrerUrl` provano **da quale esatto URL** il file è stato scaricato, anche se la cronologia del browser è stata cancellata! (Nota: i file spostati su una chiavetta **FAT32/exFAT** perdono l'ADS `Zone.Identifier`).

---

## 4. Email Forensics: Microsoft Outlook (OST / PST) e Header

### Formati Client Email Windows
| Formato | Percorso Tipico | Utilizzo |
| :--- | :--- | :--- |
| **OST** (Offline Storage Table) | `C:\Users\<user>\AppData\Local\Microsoft\Outlook\*.ost` | Cache locale di cassette Exchange / Microsoft 365 / IMAP. |
| **PST** (Personal Storage Table) | `C:\Users\<user>\Documents\Outlook Files\*.pst` | Archivi locali esportati o POP3. |
| **MSG / EML** | Cartelle utente / Temp (`OLK*` in `%LOCALAPPDATA%\Microsoft\Windows\INetCache\Content.Outlook\`) | Singoli messaggi o allegati aperti temporaneamente da Outlook! |

> **Trappola d'esame**: Quando un utente apre un allegato in Outlook (doppio click senza salvarlo), Outlook lo estrae nella cartella nascosta **`Content.Outlook\<8_char_random>\`** (sotto `INetCache` o `Temporary Internet Files`). Anche se l'email viene eliminata dal server, l'allegato può rimanere lì!

### Analisi degli Email Header (Phishing & Attribution)
- I campi **`Received:`** si leggono **dal basso verso l'alto** (il `Received:` più in basso è il primo hop, generato dal server SMTP del mittente o dal primo relay; quelli in alto sono aggiunti dal server del destinatario e sono i più affidabili).
- **Controlli di autenticazione**: `Authentication-Results` (`SPF=pass/fail`, `DKIM=pass/fail`, `DMARC=pass/fail`), `Return-Path` vs `From`, `X-Originating-IP` (IP client del mittente, se presente), `Message-ID`.
- **Tool forensi PST/OST**: `libpff` (`pffexport`), `XSTReader`, `MailXaminer`, `Nucleus Kernel`, `Autopsy`.

---

## 5. Cloud Storage & Sync Forensics (OneDrive, Dropbox, Google Drive)

I client di sincronizzazione cloud sono un vettore primario sia per **esfiltrazione dati (insider threat)** sia per **distribuzione di malware**.

| Servizio | Percorsi Chiave su Windows | Artefatti Forensi Principali |
| :--- | :--- | :--- |
| **OneDrive** | `%LOCALAPPDATA%\Microsoft\OneDrive\logs\Personal\` o `Business1\`<br>`%LOCALAPPDATA%\Microsoft\OneDrive\settings\Business1\` | **File `.odl` / `.odlgz`** (OneDrive Diagnostics Logs — decodificabili con **`ODLParser`** / `OneDriveExplorer`!): tracciano file sincronizzati, upload, download, rinomine.<br>**`<CID>.ini`** e **`SyncEngineDatabase.db`** (SQLite): mappatura di tutti i file nel cloud, anche *Files On-Demand* non scaricati localmente! |
| **Dropbox** | `%LOCALAPPDATA%\Dropbox\` (o `%APPDATA%\Dropbox\`) | `info.json` (percorso cartella locale, account ID), `host.db` (Base64 del path locale), `filecache.dbx` / `aggregation.dbx` (SQLite cifrato nelle versioni moderne, ma `deleted.dbx` e log locali mantengono metadati). |
| **Google Drive for Desktop** | `%LOCALAPPDATA%\Google\DriveFS\<AccountID>\` | `metadata_sqlite_db` (SQLite: `items`, `local_relations`, `cloud_relations` — elenco completo di file locali e cloud, dimensioni, MD5, timestamp modifica), `Logs\drive_fs.txt`. |

### Tabella Riassuntiva dei Formati Timestamp Forensi (Must-Know GCFE)

| Formato | Epoca (Zero) | Risoluzione | Dove si Trova |
| :--- | :--- | :--- | :--- |
| **Windows FILETIME** | `1601-01-01 00:00:00 UTC` | 100 nanosecondi (64-bit) | `$MFT`, Registry Key LastWrite, Prefetch, LNK, BAM, `$I`, EVTX |
| **WebKit / Chrome** | `1601-01-01 00:00:00 UTC` | Microsecondi (64-bit) | Chrome/Edge `History`, `Cookies`, `Downloads`, `Bookmarks` |
| **PRTime (Mozilla)** | `1970-01-01 00:00:00 UTC` | Microsecondi (64-bit) | Firefox `places.sqlite`, `cookies.sqlite`, `formhistory.sqlite` |
| **Unix Epoch** | `1970-01-01 00:00:00 UTC` | Secondi (32/64-bit) | `SOFTWARE\...\InstallDate`, Linux/macOS, vari JSON/SQLite |
| **OLE Automation Date** | `1899-12-30 00:00:00 UTC` | Giorni (IEEE 754 float64) | SRUM (alcune tabelle), documenti Office OLE, IE/Edge ESE |
| **SYSTEMTIME** | Struttura 16 byte (Anno, Mese, Giorno, Ora...) | Millisecondi | `SOFTWARE\...\NetworkList\Profiles` (`DateCreated`, `DateLastConnected`) |
