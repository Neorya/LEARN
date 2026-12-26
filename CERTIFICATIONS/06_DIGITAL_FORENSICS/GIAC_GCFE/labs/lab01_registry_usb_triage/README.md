# Lab 01 — Windows Registry Triage, USB Forensics & Recycle Bin `$I`/`$R`

## Obiettivo
Simulare un caso reale di **Insider Threat** su workstation Windows 10/11:
1. Decodificare entry **`UserAssist`** offuscate in ROT13 e convertirne i timestamp **FILETIME** in UTC.
2. Correlare la prima connessione di un dispositivo USB da **`setupapi.dev.log`** (Local Time → UTC) con i metadati **`USBSTOR` / `MountedDevices` / `MountPoints2`**.
3. Effettuare il **parsing binario a basso livello** di un file **`$I` del Recycle Bin** (formato Windows 10/11 v2) per recuperare percorso originale, dimensione e data di cancellazione.

## Domini GCFE Coperti
- **Dominio 01**: Windows Registry Forensics (`UserAssist`, `TimeZoneInformation`, `NTUSER.DAT`)
- **Dominio 02**: USB Forensics (`USBSTOR`, `SetupAPI.dev.log`, `MountedDevices`, `MountPoints2`) & Recycle Bin (`$I`/`$R`)

## Prerequisiti
- Ambiente Linux/macOS/WSL con `bash`, `python3`, `xxd` (o `hexdump`), `grep`.

---

## Step 1 — Creazione del Dataset Forense Sintetico in `/tmp/gcfe_lab01`

Esegui questo blocco per generare gli artefatti realistici del caso (`setupapi.dev.log`, dump JSON/testo di `UserAssist` e un vero file binario `$I` versione Windows 10 `0x02`):

```bash
mkdir -p /tmp/gcfe_lab01/recycle_bin /tmp/gcfe_lab01/logs /tmp/gcfe_lab01/registry
cd /tmp/gcfe_lab01

# 1. Generazione setupapi.dev.log (Sistema in UTC+2 CEST -> ActiveTimeBias = -120)
cat << 'EOF' > /tmp/gcfe_lab01/logs/setupapi.dev.log
[Device Install Log]
     OS Version = 10.0.19045
>>>  [Device Install (Hardware initiated) - USB\VID_0781&PID_5581\4C530001230415112345]
>>>  Section start 2026/05/12 16:15:42.218
     dvi: {Plug and Play Service: Device Install for USBSTOR\DISK&VEN_SANDISK&PROD_ULTRA&REV_1.00\4C530001230415112345&0}
     dvi: Device Status: 0x0180200a
<<<  Section end 2026/05/12 16:15:44.019
<<<  [Exit status: SUCCESS]
EOF

# 2. Generazione export UserAssist (ROT13 + RunCount + FILETIME 64-bit)
cat << 'EOF' > /tmp/gcfe_lab01/registry/userassist_export.txt
# Hive: C:\Users\mrossi\NTUSER.DAT (SID: S-1-5-21-3623811015-3361044348-30300820-1001)
# Key: Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}\Count
P:\Hfref\zebffv\Qbjaybnqf\epybfr.rkr|3|134231554000000000
P:\Cebtenz Svyrf\JvaENE\JvaENE.rkr|5|134231556450000000
R:\Gbbyf\irenpelcg.rkr|2|134231559000000000
EOF

# 3. Generazione di un vero file binario $I (Windows 10/11 Version 0x02)
python3 - << 'PYEOF'
import struct

version = 2                                # Windows 10/11 ($I v2)
orig_size = 4829184                        # ~4.6 MB
del_filetime = 134231562000000000          # Windows FILETIME UTC
orig_path = "C:\\Users\\mrossi\\Desktop\\Stipendi_2026_Confidenziale.xlsx\x00"
path_utf16 = orig_path.encode("utf-16-le")
path_char_len = len(orig_path)             # Numero caratteri UTF-16LE incluso null

data = struct.pack("<QQQI", version, orig_size, del_filetime, path_char_len) + path_utf16
with open("/tmp/gcfe_lab01/recycle_bin/$I9X4K2A.xlsx", "wb") as f:
    f.write(data)
print("Creato file binario $I9X4K2A.xlsx:", len(data), "byte")
PYEOF
```

---

## Step 2 — Analisi `setupapi.dev.log` e Conversione Local Time → UTC

Estrai i dettagli della prima installazione USB e converti il timestamp da **Local Time (UTC+2, `ActiveTimeBias = -120`)** a **UTC**:

```bash
grep -E "Hardware initiated|Section start|USBSTOR" /tmp/gcfe_lab01/logs/setupapi.dev.log
```

**Output atteso**:
```text
>>>  [Device Install (Hardware initiated) - USB\VID_0781&PID_5581\4C530001230415112345]
>>>  Section start 2026/05/12 16:15:42.218
     dvi: {Plug and Play Service: Device Install for USBSTOR\DISK&VEN_SANDISK&PROD_ULTRA&REV_1.00\4C530001230415112345&0}
```

- **Serial Number**: `4C530001230415112345` → il secondo carattere è `C` (non `&`), quindi è un **seriale hardware univoco**.
- **Conversione in UTC**: `16:15:42` (UTC+2) − 2 ore = **`2026-05-12 14:15:42 UTC`**.

---

## Step 3 — Decodifica `UserAssist` (ROT13 + FILETIME UTC)

Scrivi ed esegui uno script Python per decodificare i nomi ROT13 e convertire i FILETIME (100ns dal `1601-01-01`) in ISO-8601 UTC:

```bash
python3 - << 'PYEOF'
import codecs
from datetime import datetime, timezone, timedelta

def filetime_to_utc(ft):
    return datetime(1601, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=ft / 10)

with open("/tmp/gcfe_lab01/registry/userassist_export.txt") as f:
    for line in f:
        if line.startswith("#") or not line.strip():
            continue
        enc_path, count, ft = line.strip().split("|")
        dec_path = codecs.decode(enc_path, "rot_13")
        ts = filetime_to_utc(int(ft)).strftime("%Y-%m-%d %H:%M:%S UTC")
        print(f"[{ts}] RunCount={count} | {dec_path}")
PYEOF
```

**Output atteso**:
```text
[2026-05-12 14:16:40 UTC] RunCount=3 | C:\Users\mrossi\Downloads\rclose.exe
[2026-05-12 14:20:45 UTC] RunCount=5 | C:\Program Files\WinRAR\WinRAR.exe
[2026-05-12 14:25:00 UTC] RunCount=2 | E:\Tools\veracrypt.exe
```

*(Nota forense: su Windows con Eric Zimmerman Tools si eseguirebbe `RECmd.exe -f NTUSER.DAT --bn BatchExamples\Kroll_Batch.reb --csv C:\Out`)*

---

## Step 4 — Parsing Binario del File `$I` del Recycle Bin (Windows 10/11)

Ispeziona prima l'hex dump del file `$I9X4K2A.xlsx` e poi effettua il parsing strutturato:

```bash
xxd /tmp/gcfe_lab01/recycle_bin/\$I9X4K2A.xlsx | head -n 6
```

```bash
python3 - << 'PYEOF'
import struct
from datetime import datetime, timezone, timedelta

path = "/tmp/gcfe_lab01/recycle_bin/$I9X4K2A.xlsx"
with open(path, "rb") as f:
    raw = f.read()

ver, size, ft, char_len = struct.unpack("<QQQI", raw[:28])
orig_path = raw[28:28 + char_len * 2].decode("utf-16-le").rstrip("\x00")
del_utc = datetime(1601, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=ft / 10)

print(f"Header Version : {ver} (Windows 10/11)")
print(f"Original Size  : {size} bytes")
print(f"Deleted (UTC)  : {del_utc.strftime('%Y-%m-%d %H:%M:%S UTC')}")
print(f"Original Path  : {orig_path}")
PYEOF
```

**Output atteso**:
```text
Header Version : 2 (Windows 10/11)
Original Size  : 4829184 bytes
Deleted (UTC)  : 2026-05-12 14:30:00 UTC
Original Path  : C:\Users\mrossi\Desktop\Stipendi_2026_Confidenziale.xlsx
```

*(Equivalente su Windows: `RBCmd.exe -d C:\$Recycle.Bin --csv C:\Out`)*

---

## Verifica Finale
Ricostruisci la sequenza cronologica (tutto in **UTC**):
1. `14:15:42 UTC` — Prima connessione della chiavetta **SanDisk Ultra** (seriale univoco `4C530001230415112345`).
2. `14:20:45 UTC` — Esecuzione GUI di `WinRAR.exe` (probabile compressione dati).
3. `14:25:00 UTC` — Esecuzione di `E:\Tools\veracrypt.exe` direttamente dal volume rimovibile `E:`.
4. `14:30:00 UTC` — Cancellazione nel Cestino di `Stipendi_2026_Confidenziale.xlsx` (4.8 MB).

Pulisci la directory temporanea al termine (opzionale):
```bash
rm -rf /tmp/gcfe_lab01
```
