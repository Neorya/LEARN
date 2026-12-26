# Lab 03 — File Carving, Signature Mismatch, Metadata Extraction & CCE Report

> **Domini CCE coperti**: Modulo 04 (Magic Bytes, Signature Mismatch, Header/Footer Carving, Trailing Data, Metadati) & Modulo 05 (Timeline, Dual-Tool Verification, Forensic Examination Report CCE).
> **Ambiente di esecuzione**: Linux (`/tmp/cce_lab03`) — 100% riproducibile con strumenti standard (`python3`, `xxd`, `file`, `sha256sum`, `dd`, `unzip`).

---

## 1. Obiettivo del Laboratorio

Simulare un mini **Practical Test Media** in stile ISFCE CCE contenente 3 tecniche di occultamento tipiche dell'esame:
1. **Signature Mismatch**: un archivio ZIP contenente un documento riservato rinominato con estensione ingannevole `.log`.
2. **File Carving in Unallocated Space**: un file PDF e un'immagine JPEG nascosti all'interno di un blob di spazio non allocato (`unallocated_dump.bin`) senza metadati di file system.
3. **Trailing Data (Post-Footer Hiding)**: un messaggio segreto appeso **dopo** il footer `FF D9` di un'immagine JPEG valida.
4. Estrazione, calcolo degli **hash SHA-256** di ogni reperto recuperato e compilazione della sezione **Detailed Findings** di un Forensic Report CCE.

---

## 2. Procedura Passo-Passo

### Step 1 — Generazione dello Scenario Forense Simulato
```bash
mkdir -p /tmp/cce_lab03/{evidence_files,carved,report}
cd /tmp/cce_lab03

# 1. Creiamo un archivio ZIP legittimo e lo rinominiamo in "system_update.log" (Signature Mismatch!)
echo "CONFIDENTIAL: Trasferimento EUR 250.000 verso IBAN XX99-CCE-TEST il 2026-03-10." > bonifico.txt
python3 - <<'PY'
import zipfile
with zipfile.ZipFile("evidence_files/system_update.log", "w") as zf:
    zf.write("bonifico.txt")
PY
rm -f bonifico.txt

# 2. Creiamo un blob "unallocated_dump.bin" contenente:
#    - padding casuale
#    - un file PDF valido (%PDF-1.4 ... %%EOF)
#    - padding casuale
#    - un JPEG minimo valido (FF D8 FF E0 ... FF D9) + TRAILING DATA nascosti dopo FF D9!
python3 - <<'PY'
import os

pdf_bytes = (
    b"%PDF-1.4\n1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
    b"% Metadata Author: Mario_Suspect - Project Alpha Leak\n"
    b"%%EOF\n"
)

jpeg_valid = (
    b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    b"\xFF\xFE\x00\x1ACCE_EXIF_COMMENT:LOC_MILANO"
    b"\xFF\xD9"
)
trailing_secret = b"HIDDEN_AFTER_EOF: Meeting alle 22:00 al Terminal 2."

with open("evidence_files/unallocated_dump.bin", "wb") as f:
    f.write(b"\x00" * 4096)          # Offset 0..4095
    f.write(pdf_bytes)               # Offset 4096
    f.write(os.urandom(2048))        # Rumore tra i file
    f.write(jpeg_valid)              # JPEG valido
    f.write(trailing_secret)         # Dati appesi dopo FF D9!
    f.write(b"\x00" * 2048)

print("Scenario forense Lab 03 generato con successo.")
PY
```

### Step 2 — Rilevamento Signature Mismatch
Analizziamo i magic bytes di `system_update.log` (che dichiara di essere un semplice file di log):
```bash
file /tmp/cce_lab03/evidence_files/system_update.log
xxd -l 16 /tmp/cce_lab03/evidence_files/system_update.log
```
*Output atteso*:
- `file` segnala **`Zip archive data`** (mismatch con estensione `.log`!).
- `xxd` mostra i primi 4 byte **`50 4b 03 04`** (`PK..`).

Estraiamo il contenuto in una directory separata di analisi (senza mai modificare il reperto originale) e calcoliamo gli hash:
```bash
mkdir -p /tmp/cce_lab03/carved/unzipped_log
python3 -m zipfile -e /tmp/cce_lab03/evidence_files/system_update.log /tmp/cce_lab03/carved/unzipped_log/
cat /tmp/cce_lab03/carved/unzipped_log/bonifico.txt
sha256sum /tmp/cce_lab03/evidence_files/system_update.log /tmp/cce_lab03/carved/unzipped_log/bonifico.txt
```

### Step 3 — File Carving da Unallocated Space (Header/Footer + Trailing Data Check)
Eseguiamo un carver trasparente e verificabile in Python (in laboratorio reale si incrocia con `scalpel`/`foremost` + verifica manuale `xxd`):
```bash
python3 - <<'PY'
import hashlib

with open("/tmp/cce_lab03/evidence_files/unallocated_dump.bin", "rb") as f:
    data = f.read()

# 1. Carving PDF (%PDF- ... %%EOF)
pdf_start = data.find(b"%PDF-")
pdf_end = data.find(b"%%EOF", pdf_start) + len(b"%%EOF")
pdf_carved = data[pdf_start:pdf_end]
with open("/tmp/cce_lab03/carved/carved_01.pdf", "wb") as out:
    out.write(pdf_carved)
print(f"[CARVED PDF] Offset={pdf_start}..{pdf_end} ({len(pdf_carved)}B) SHA256={hashlib.sha256(pdf_carved).hexdigest()}")

# 2. Carving JPEG (FF D8 FF E0 ... FF D9)
jpg_start = data.find(b"\xFF\xD8\xFF\xE0")
jpg_end = data.find(b"\xFF\xD9", jpg_start) + 2
jpg_carved = data[jpg_start:jpg_end]
with open("/tmp/cce_lab03/carved/carved_02.jpg", "wb") as out:
    out.write(jpg_carved)
print(f"[CARVED JPG] Offset={jpg_start}..{jpg_end} ({len(jpg_carved)}B) SHA256={hashlib.sha256(jpg_carved).hexdigest()}")

# 3. Controllo Trailing Data subito dopo il footer FF D9 (controllo critico CCE!)
trailing = data[jpg_end:jpg_end+64]
print(f"[TRAILING DATA @ offset {jpg_end}]: {trailing}")
PY
```

### Step 4 — Verifica Manuale in Hex dei Reperti Recuperati
```bash
# Verifica header/commento interno del JPEG recuperato
xxd /tmp/cce_lab03/carved/carved_02.jpg

# Verifica contenuto testuale/metadati del PDF recuperato
cat /tmp/cce_lab03/carved/carved_01.pdf
```

### Step 5 — Compilazione dell'Estratto del Forensic Examination Report (Formato CCE)
```bash
cat <<EOF > /tmp/cce_lab03/report/CCE_Detailed_Findings.md
# Detailed Forensic Findings — CASE-2026-LAB03

- **Examiner**: Candidate CCE
- **Report Timestamp**: $(date -u +"%Y-%m-%d %H:%M:%S UTC")
- **Timezone Reference**: UTC

## Exhibit A — Signature Mismatch (Hidden ZIP Archive)
- **Original Path**: \`evidence_files/system_update.log\`
- **Declared Extension vs Actual Signature**: \`.log\` vs \`ZIP (50 4B 03 04)\`
- **SHA-256 (Archive)**: \`$(sha256sum /tmp/cce_lab03/evidence_files/system_update.log | awk '{print $1}')\`
- **Extracted Artifact**: \`bonifico.txt\` — SHA-256: \`$(sha256sum /tmp/cce_lab03/carved/unzipped_log/bonifico.txt | awk '{print $1}')\`
- **Objective Finding**: L'archivio rinominato contiene un file di testo con riferimento a un trasferimento di EUR 250.000 verso IBAN \`XX99-CCE-TEST\`.

## Exhibit B — Carved PDF from Unallocated Space
- **Source Offset**: Byte 4096 (Unallocated Space)
- **SHA-256**: \`$(sha256sum /tmp/cce_lab03/carved/carved_01.pdf | awk '{print $1}')\`
- **Objective Finding**: Header \`%PDF-1.4\` e footer \`%%EOF\` intatti; metadato interno \`Author: Mario_Suspect - Project Alpha Leak\`.

## Exhibit C — Carved JPEG + Post-Footer Trailing Data
- **SHA-256 (JPEG)**: \`$(sha256sum /tmp/cce_lab03/carved/carved_02.jpg | awk '{print $1}')\`
- **Embedded Comment**: \`CCE_EXIF_COMMENT:LOC_MILANO\`
- **Trailing Data after 0xFF 0xD9**: \`HIDDEN_AFTER_EOF: Meeting alle 22:00 al Terminal 2.\`
EOF
cat /tmp/cce_lab03/report/CCE_Detailed_Findings.md
```

---

## 4. Verifica Finale

Il laboratorio è completato con successo se:
1. Hai identificato il signature mismatch di `system_update.log` (`50 4B 03 04`) ed estratto `bonifico.txt`.
2. Hai recuperato sia `carved_01.pdf` sia `carved_02.jpg` da `unallocated_dump.bin` verificandone gli offset.
3. Hai individuato sia il commento interno `CCE_EXIF_COMMENT:LOC_MILANO` sia la stringa `HIDDEN_AFTER_EOF` appesa dopo `FF D9`.
4. Il report `/tmp/cce_lab03/report/CCE_Detailed_Findings.md` contiene hash SHA-256, offset precisi, timestamp UTC e linguaggio puramente fattuale.
