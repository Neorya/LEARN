# Lab 02 — Program Execution (Prefetch/Shimcache/SRUM) & Browser SQLite Forensics

## Obiettivo
1. Correlare output CSV di **Prefetch (`PECmd`)**, **Shimcache (`AppCompatCacheParser`)** e **SRUM (`SrumECmd`)** per distinguere file *eseguiti* da file *solo presenti* e quantificare l'esfiltrazione di rete.
2. Analizzare database **SQLite3 reali** di **Google Chrome/Edge (`History`)** e **Mozilla Firefox (`places.sqlite`)**, convertendo correttamente i timestamp **WebKit** e **PRTime** e decodificando le transizioni di navigazione.

## Domini GCFE Coperti
- **Dominio 03**: Program Execution Artifacts (`Prefetch`, `Shimcache`, `Amcache`, `SRUM`)
- **Dominio 04**: Browser Forensics (`Chrome`/`Edge` SQLite, `Firefox` SQLite, `Zone.Identifier`)

## Prerequisiti
- Ambiente Linux/macOS/WSL con `bash`, `python3`, `sqlite3`, `awk`.

---

## Step 1 — Generazione Dataset Execution & Browser SQLite in `/tmp/gcfe_lab02`

```bash
mkdir -p /tmp/gcfe_lab02/execution /tmp/gcfe_lab02/browser
cd /tmp/gcfe_lab02

# 1. Simulazione output CSV di PECmd (Prefetch) e SrumECmd (SRUM Network Data Usage)
cat << 'EOF' > /tmp/gcfe_lab02/execution/Prefetch_Summary.csv
ExecutableName,Hash,RunCount,LastRunUTC,PreviousRun0UTC,Volume0Serial,FilesLoadedCount
POWERSHELL.EXE,A1B2C3D4,14,2026-05-12 14:10:05,2026-05-12 13:55:11,12B9E401,87
RCLONE.EXE,9F8E7D6C,1,2026-05-12 14:18:22,,12B9E401,24
WINRAR.EXE,55AA11BB,5,2026-05-12 14:15:10,2026-05-11 09:12:00,12B9E401,62
EOF

cat << 'EOF' > /tmp/gcfe_lab02/execution/SRUM_NetworkUsage.csv
TimestampUTC,ExeInfo,UserSid,BytesSent,BytesRecvd,InterfaceType
2026-05-12 14:00:00,\Device\HarddiskVolume3\Program Files\Google\Chrome\Application\chrome.exe,S-1-5-21-1001,1845200,24510900,WiFi
2026-05-12 15:00:00,\Device\HarddiskVolume3\Users\mrossi\Downloads\rclone.exe,S-1-5-21-1001,4294967296,154820,WiFi
2026-05-12 15:00:00,\Device\HarddiskVolume3\Windows\System32\svchost.exe,S-1-5-18,45210,128400,WiFi
EOF

# 2. Creazione database SQLite reale stile Chrome History (WebKit Epoch: microsecondi dal 1601-01-01)
python3 - << 'PYEOF'
import sqlite3
from datetime import datetime, timezone

def to_webkit(iso_str):
    dt = datetime.fromisoformat(iso_str).replace(tzinfo=timezone.utc)
    return int((dt.timestamp() + 11644473600) * 1_000_000)

conn = sqlite3.connect("/tmp/gcfe_lab02/browser/Chrome_History")
c = conn.cursor()
c.execute("CREATE TABLE urls (id INTEGER PRIMARY KEY, url TEXT, title TEXT, visit_count INTEGER, last_visit_time INTEGER)")
c.execute("CREATE TABLE visits (id INTEGER PRIMARY KEY, url INTEGER, visit_time INTEGER, from_visit INTEGER, transition INTEGER)")
c.execute("CREATE TABLE downloads (id INTEGER PRIMARY KEY, target_path TEXT, total_bytes INTEGER, start_time INTEGER, tab_url TEXT)")

c.execute("INSERT INTO urls VALUES (1, 'https://mega.nz/login', 'MEGA Cloud', 3, ?)", (to_webkit("2026-05-12T14:05:10"),))
c.execute("INSERT INTO urls VALUES (2, 'https://rclone.org/downloads/', 'Rclone Downloads', 1, ?)", (to_webkit("2026-05-12T14:12:00"),))
c.execute("INSERT INTO visits VALUES (10, 1, ?, 0, 805306369)", (to_webkit("2026-05-12T14:05:10"),)) # 805306369 & 255 = 1 (TYPED)
c.execute("INSERT INTO visits VALUES (11, 2, ?, 10, 805306368)", (to_webkit("2026-05-12T14:12:00"),)) # 805306368 & 255 = 0 (LINK)
c.execute("INSERT INTO downloads VALUES (1, 'C:\\Users\\mrossi\\Downloads\\rclone.zip', 18450200, ?, 'https://rclone.org/downloads/')", (to_webkit("2026-05-12T14:12:35"),))
conn.commit()
conn.close()

# 3. Creazione database SQLite reale stile Firefox places.sqlite (PRTime: microsecondi dal 1970-01-01)
def to_prtime(iso_str):
    dt = datetime.fromisoformat(iso_str).replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1_000_000)

conn2 = sqlite3.connect("/tmp/gcfe_lab02/browser/places.sqlite")
c2 = conn2.cursor()
c2.execute("CREATE TABLE moz_places (id INTEGER PRIMARY KEY, url TEXT, title TEXT, visit_count INTEGER)")
c2.execute("CREATE TABLE moz_historyvisits (id INTEGER PRIMARY KEY, place_id INTEGER, visit_date INTEGER, visit_type INTEGER)")
c2.execute("INSERT INTO moz_places VALUES (1, 'https://intranet.corp.local/hr/salaries', 'HR Portal', 2)")
c2.execute("INSERT INTO moz_historyvisits VALUES (1, 1, ?, 2)", (to_prtime("2026-05-12T13:58:00"),)) # 2 = TYPED
conn2.commit()
conn2.close()
print("Database Chrome_History e Firefox places.sqlite creati con successo.")
PYEOF
```

---

## Step 2 — Correlazione Prefetch + SRUM (Individuare l'Esfiltrazione)

Identifica i processi con traffico in uscita superiore a 100 MB in `SRUM_NetworkUsage.csv` e verifica se hanno un riscontro in `Prefetch_Summary.csv`:

```bash
awk -F',' 'NR==1 || $4 > 100000000 {printf "%-20s | %-65s | Sent=%s bytes\n", $1, $2, $4}' \
    /tmp/gcfe_lab02/execution/SRUM_NetworkUsage.csv
```

**Output atteso**:
```text
TimestampUTC         | ExeInfo                                                           | Sent=BytesSent bytes
2026-05-12 15:00:00  | \Device\HarddiskVolume3\Users\mrossi\Downloads\rclone.exe         | Sent=4294967296 bytes
```
- **Interpretazione forense**: `rclone.exe` è stato eseguito alle `14:18:22 UTC` (provato da `Prefetch`, `RunCount=1`) e nella finestra oraria SRUM conclusa alle `15:00:00 UTC` ha inviato **4.0 GiB (`4294967296` byte)** dall'account con SID `S-1-5-21-1001`.

---

## Step 3 — Query SQLite Forensi su Chrome (`History`)

Esegui la query di conversione WebKit → UTC e decodifica del bitmask `transition & 255`:

```bash
sqlite3 -header -column /tmp/gcfe_lab02/browser/Chrome_History "
SELECT
    datetime((v.visit_time / 1000000) - 11644473600, 'unixepoch') AS visit_utc,
    u.url,
    CASE (v.transition & 255)
        WHEN 0 THEN 'LINK'
        WHEN 1 THEN 'TYPED'
        WHEN 2 THEN 'AUTO_BOOKMARK'
        WHEN 5 THEN 'GENERATED'
        ELSE 'OTHER'
    END AS transition_type
FROM visits v
JOIN urls u ON v.url = u.id
ORDER BY v.visit_time ASC;
"
```

Verifica anche i download registrati in `downloads`:
```bash
sqlite3 -header -column /tmp/gcfe_lab02/browser/Chrome_History "
SELECT
    datetime((start_time / 1000000) - 11644473600, 'unixepoch') AS start_utc,
    target_path,
    total_bytes,
    tab_url
FROM downloads;
"
```

**Output atteso**:
- `2026-05-12 14:05:10` | `https://mega.nz/login` | **`TYPED`** (digitato manualmente!)
- `2026-05-12 14:12:00` | `https://rclone.org/downloads/` | `LINK`
- `2026-05-12 14:12:35` | `C:\Users\mrossi\Downloads\rclone.zip` | `18450200` bytes

---

## Step 4 — Query SQLite Forense su Firefox (`places.sqlite` — PRTime)

```bash
sqlite3 -header -column /tmp/gcfe_lab02/browser/places.sqlite "
SELECT
    datetime(hv.visit_date / 1000000, 'unixepoch') AS visit_utc,
    p.url,
    p.title,
    hv.visit_type
FROM moz_historyvisits hv
JOIN moz_places p ON hv.place_id = p.id;
"
```

**Output atteso**:
- `2026-05-12 13:58:00` | `https://intranet.corp.local/hr/salaries` | `HR Portal` | `2` (`TYPED`).

---

## Verifica Finale
- [x] Hai distinto il formato timestamp **WebKit** (`- 11644473600`) da **PRTime** (nessun offset).
- [x] Hai estratto il codice transizione core usando la maschera bit-a-bit `transition & 255` (`0xFF`).
- [x] Hai correlato il download browser (`14:12:35`), l'esecuzione Prefetch (`14:18:22`) e l'esfiltrazione SRUM (4 GiB).

```bash
rm -rf /tmp/gcfe_lab02
```
