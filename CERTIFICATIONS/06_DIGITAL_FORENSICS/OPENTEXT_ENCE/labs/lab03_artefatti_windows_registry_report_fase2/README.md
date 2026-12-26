# Lab 03 — Artefatti Windows (`$I` Recycle Bin, UserAssist ROT13, Chrome SQLite) & Report Fase II

## Obiettivo
Simulare una mini-indagine pratica in stile **EnCE Fase II** in `/tmp/ence_lab03`: decodificare un file metadati del Cestino Windows (`$I`), decodificare chiavi `UserAssist` in **ROT13**, interrogare un database browser **Chrome SQLite (`History`)** convertendo i timestamp WebKit (microsecondi dal 1601) in UTC, e compilare un **Forensic Examination Report** strutturato secondo gli standard OpenText EnCE.

## Domini Coperti
- **Modulo 04**: Windows Artifacts, Registry, Email & Internet Artifacts con EnCase (20%).
- **Modulo 05**: Bookmarking, Reporting & Preparazione Fase I e Fase II Pratica EnCE (15%).

## Prerequisiti
- Linux con `python3` e `sqlite3` (`sudo apt install -y sqlite3`).

---

## Procedura Passo-Passo

### Step 1 — Generare il dataset forense simulato (Artefatti Windows + Chrome SQLite)
Creiamo:
1. Un file `$I4F9A2B.docx` binario in formato **Windows 10/11 Recycle Bin v2** (header `0x02`, dimensione originale, timestamp `FILETIME` UTC, percorso UTF-16LE).
2. Un estratto di chiavi `UserAssist` codificate in **ROT13**.
3. Un database SQLite `History` compatibile con Google Chrome (tabelle `urls`, `visits`, `downloads` con timestamp WebKit).

```bash
mkdir -p /tmp/ence_lab03/{artifacts,report}
cd /tmp/ence_lab03

python3 - << 'EOF'
import struct, sqlite3, codecs

# 1. Generazione file binario $I4F9A2B.docx (Windows 10/11 Recycle Bin Version 2)
# Data eliminazione: 2026-04-12 14:32:10 UTC -> FILETIME (100ns dal 1601-01-01)
# Epoch diff 1601->1970 = 11644473600 sec; 2026-04-12 14:32:10 UTC = 1776004330 unix sec
unix_ts = 1776004330
filetime = (unix_ts + 11644473600) * 10_000_000
orig_path = "C:\\Users\\jdoe\\Documents\\Listino_Clienti_2026.docx"
path_utf16 = (orig_path + "\x00").encode("utf-16le")
header = struct.pack("<QQQI", 2, 245760, filetime, len(orig_path) + 1)
open("artifacts/$I4F9A2B.docx", "wb").write(header + path_utf16)

# 2. Generazione estratto UserAssist (ROT13)
raw_entries = [
    ("C:\\Program Files\\7-Zip\\7zFM.exe", 4),
    ("E:\\Tools\\sdelete64.exe", 2),
    ("C:\\Windows\\System32\\notepad.exe", 11),
]
with open("artifacts/userassist_raw.txt", "w") as f:
    for path, count in raw_entries:
        f.write(f"{codecs.encode(path, 'rot_13')}|{count}\n")

# 3. Generazione database SQLite Chrome History
conn = sqlite3.connect("artifacts/History")
cur = conn.cursor()
cur.execute("CREATE TABLE urls (id INTEGER PRIMARY KEY, url TEXT, title TEXT, visit_count INTEGER)")
cur.execute("CREATE TABLE visits (id INTEGER PRIMARY KEY, url INTEGER, visit_time INTEGER)")
cur.execute("CREATE TABLE downloads (id INTEGER PRIMARY KEY, target_path TEXT, tab_url TEXT, start_time INTEGER, total_bytes INTEGER)")

def to_webkit(unix_sec):
    return (unix_sec + 11644473600) * 1_000_000

cur.execute("INSERT INTO urls VALUES (1, 'https://cloud.competitor.example/upload', 'Secure Upload Portal', 3)")
cur.execute("INSERT INTO urls VALUES (2, 'https://mail.company.example/inbox', 'Company Webmail', 15)")
cur.execute("INSERT INTO visits VALUES (1, 1, ?)", (to_webkit(1776004100),)) # 14:28:20 UTC
cur.execute("INSERT INTO visits VALUES (2, 2, ?)", (to_webkit(1776003000),)) # 14:10:00 UTC
cur.execute("INSERT INTO downloads VALUES (1, 'C:\\Users\\jdoe\\Downloads\\sdelete64.zip', 'https://live.sysinternals.com/sdelete64.zip', ?, 512400)", (to_webkit(1776004200),)) # 14:30:00 UTC

conn.commit()
conn.close()
print("[OK] Artefatti simulati generati in /tmp/ence_lab03/artifacts/")
EOF
```

---

### Step 2 — Parsing del file `$I` del Recycle Bin (Verifica Binaria & Timestamp UTC)
Analizziamo `$I4F9A2B.docx` estraendo versione, dimensione originale, data di eliminazione in UTC e percorso originale.

```bash
python3 - << 'EOF'
import struct, datetime

raw = open("/tmp/ence_lab03/artifacts/$I4F9A2B.docx", "rb").read()
version, orig_size, filetime, path_len = struct.unpack("<QQQI", raw[:28])
unix_sec = (filetime / 10_000_000) - 11644473600
del_utc = datetime.datetime.fromtimestamp(unix_sec, tz=datetime.timezone.utc)
orig_path = raw[28:28 + path_len * 2].decode("utf-16le").rstrip("\x00")

print(f"Recycle Bin Version : {version} (Windows 10/11)")
print(f"Original File Size  : {orig_size} bytes")
print(f"Deleted Timestamp   : {del_utc.strftime('%Y-%m-%d %H:%M:%S UTC')}")
print(f"Original Full Path  : {orig_path}")
EOF
```

**Output atteso**:
- `Deleted Timestamp : 2026-04-12 14:32:10 UTC`
- `Original Full Path : C:\Users\jdoe\Documents\Listino_Clienti_2026.docx`

---

### Step 3 — Decodifica `UserAssist` (ROT13)
Decodifichiamo le chiavi `UserAssist` come fa il Windows Artifact Parser di EnCase.

```bash
python3 - << 'EOF'
import codecs
for line in open("/tmp/ence_lab03/artifacts/userassist_raw.txt"):
    enc, cnt = line.strip().split("|")
    print(f"RunCount={cnt:2s} | Decoded: {codecs.decode(enc, 'rot_13')}")
EOF
```

**Output atteso**:
Evidenzia l'esecuzione di `7zFM.exe` (4 volte) e soprattutto di **`E:\Tools\sdelete64.exe`** (2 volte — tool di wipe/anti-forensics da unità rimovibile `E:`!).

---

### Step 4 — Interrogazione Forense di Chrome `History` (SQLite + Conversione WebKit Epoch)
```bash
sqlite3 -header -column /tmp/ence_lab03/artifacts/History "
SELECT
  datetime(v.visit_time / 1000000 - 11644473600, 'unixepoch') AS visit_utc,
  u.url,
  u.title
FROM visits v JOIN urls u ON v.url = u.id
ORDER BY v.visit_time ASC;
"

sqlite3 -header -column /tmp/ence_lab03/artifacts/History "
SELECT
  datetime(start_time / 1000000 - 11644473600, 'unixepoch') AS download_utc,
  target_path,
  tab_url,
  total_bytes
FROM downloads;
"
```

---

### Step 5 — Redazione del Mini Forensic Report (Standard EnCE Fase II)
Generiamo il file `/tmp/ence_lab03/report/Forensic_Report_CASE2026.md` includendo hash di verifica, metodologia, timeline consolidata in UTC e conclusioni **oggettive**.

```bash
sha1sum /tmp/ence_lab03/artifacts/* > /tmp/ence_lab03/report/artifact_hashes.sha1

cat << 'EOF' > /tmp/ence_lab03/report/Forensic_Report_CASE2026.md
# Forensic Examination Report — CASE-2026-ENCE03

## 1. Executive Summary
Su incarico ricevuto, è stata condotta l'analisi degli artefatti Windows e browser dell'account `jdoe`. Tutti i timestamp sono normalizzati in **UTC**.

## 2. Metodologia & Verifica Integrità
- Verifica integrità artefatti eseguita tramite SHA-1 (vedere `artifact_hashes.sha1`).
- Strumenti utilizzati: analisi binaria `$I` (v2), decodifica ROT13 `UserAssist`, query SQLite `History` (conversione WebKit epoch `1601-01-01`).

## 3. Timeline Consolidata degli Eventi (UTC)
| Timestamp (UTC) | Fonte Artefatto | Evento Rilevato |
|---|---|---|
| `2026-04-12 14:10:00` | Chrome `History` (`visits`) | Accesso a `https://mail.company.example/inbox` |
| `2026-04-12 14:28:20` | Chrome `History` (`visits`) | Accesso a `https://cloud.competitor.example/upload` |
| `2026-04-12 14:30:00` | Chrome `History` (`downloads`) | Download di `sdelete64.zip` (512.400 byte) |
| `2026-04-12 14:32:10` | Recycle Bin (`$I4F9A2B.docx`) | Eliminazione di `C:\Users\jdoe\Documents\Listino_Clienti_2026.docx` (245.760 byte) |
| N/D (RunCount: 2) | Registry `UserAssist` (ROT13) | Esecuzione di `E:\Tools\sdelete64.exe` da volume `E:` |

## 4. Conclusioni Oggettive
Gli artefatti evidenziano in sequenza ravvicinata (22 minuti) l'accesso a un portale di upload esterno, il download dell'utility di cancellazione sicura `sdelete64.zip`, la sua esecuzione da unità `E:` e l'eliminazione del documento `Listino_Clienti_2026.docx`.
EOF

cat /tmp/ence_lab03/report/Forensic_Report_CASE2026.md
```

---

## Verifica Finale del Lab
- [ ] Il file `$I4F9A2B.docx` è stato decodificato ottenendo percorso originale e timestamp `2026-04-12 14:32:10 UTC`.
- [ ] `UserAssist` ha rivelato `E:\Tools\sdelete64.exe` dopo decodifica ROT13.
- [ ] Le query SQLite hanno convertito correttamente i timestamp WebKit in UTC.
- [ ] Il report finale include timeline coerente, hash SHA-1 e linguaggio forense oggettivo.

```bash
# Pulizia opzionale al termine del lab
# rm -rf /tmp/ence_lab03
```
