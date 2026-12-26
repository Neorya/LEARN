# Lab 02 — Analisi File System, Signature Analysis (`Alias`), File Carving e GREP

## Obiettivo
Replicare i flussi operativi dei **Moduli 02 e 03** in `/tmp/ence_lab02`: costruire un'immagine di partizione FAT32/raw contenente file attivi, file **eliminati** (`0xE5`), un file con **estensione camuffata** (JPEG salvato come `.txt` -> `Signature = Alias`) e dati nascosti in **unallocated space**, quindi eseguire ispezione MBR/FAT, Signature Analysis, File Carving e ricerche GREP mirate.

## Domini Coperti
- **Modulo 02**: Signature Analysis, File Carving, Keyword/GREP Search (20%).
- **Modulo 03**: File Systems & Low-Level Forensics — MBR, FAT32, Unallocated Space (25%).

## Prerequisiti
- Linux con `python3`, `xxd`, `grep`, `dd`, `mkfs.vfat` (pacchetto `dosfstools`) e `mtools` (`mcopy`, `mdel`) oppure `sleuthkit` (`mmls`, `fls`, `icat`). *(Tutti gli step funzionano senza permessi `root` grazie a `mtools` e `python3`!)*

---

## Procedura Passo-Passo

### Step 1 — Generare un'immagine FAT32 con artefatti forensi realistici
Creiamo un volume FAT32 da 4 MiB in `/tmp/ence_lab02` e popoliamolo con:
1. Un file legittimo `report.txt`.
2. Un file immagine JPEG camuffato come `system_notes.txt` (**Signature = Alias**).
3. Un file segreto `secret_plan.pdf` che verrà poi **eliminato** (simulando la cancellazione `0xE5` in FAT).

```bash
mkdir -p /tmp/ence_lab02/{staging,carved}
cd /tmp/ence_lab02

# 1. File di testo legittimo con pattern IP e codice cliente
cat << 'EOF' > staging/report.txt
Audit Log 2026-04-10
Server IP: 192.168.45.201
Account SSN: 123-45-6789
Status: OK
EOF

# 2. File JPEG minimale valido salvato con estensione .txt (Alias!)
python3 -c '
jpg = bytes.fromhex("FFD8FFE000104A46494600010101004800480000") + b"FAKE_JPEG_EXIF_DATA_ENCE" + bytes.fromhex("FFD9")
open("staging/system_notes.txt", "wb").write(jpg)
'

# 3. File PDF minimale che verrà poi eliminato
printf "%%PDF-1.7\n1 0 obj\n<< /Title (Progetto Confidenziale EnCE) >>\nendobj\n%%EOF\n" > staging/secret_plan.pdf

# 4. Creazione immagine FAT32 da 4 MiB senza root
dd if=/dev/zero of=usb_suspect.img bs=1M count=4 status=none
mkfs.vfat -F 32 -n "SUSPECT_USB" usb_suspect.img

# Copia file nell'immagine con mtools e cancellazione di secret_plan.pdf
mcopy -i usb_suspect.img staging/report.txt ::/report.txt
mcopy -i usb_suspect.img staging/system_notes.txt ::/system_notes.txt
mcopy -i usb_suspect.img staging/secret_plan.pdf ::/secret_plan.pdf
mdel  -i usb_suspect.img ::/secret_plan.pdf
```

---

### Step 2 — Ispezione del Volume Boot Record (VBR) e della cancellazione `0xE5`
Verifichiamo i byte del VBR (settore 0 del volume FAT32) e individuiamo l'entry cancellata (`0xE5`).

```bash
# Verifica firma boot sector 55 AA (offset 0x1FE) e label "SUSPECT_USB"
xxd -l 512 usb_suspect.img | head -n 6
xxd -s 510 -l 2 usb_suspect.img

# Se Sleuth Kit è installato, elenchiamo file attivi e cancellati (*)
if command -v fls >/dev/null 2>&1; then
  fls -r -p usb_suspect.img
fi
```

**Output atteso**:
- Offset `0x1FE`: `55aa`.
- `fls` mostra `report.txt`, `system_notes.txt` e l'entry eliminata `* _ECRET~1.PDF` / `* secret_plan.pdf` (primo byte sovrascritto con `0xE5`).

---

### Step 3 — Eseguire Signature Analysis (`Match` vs `Alias` vs `Bad` vs `Unknown`)
Scriviamo un mini-analizzatore Python che riproduce esattamente la **File Signature Analysis** di EnCase confrontando header (magic bytes) ed estensione.

```bash
python3 - << 'EOF'
import os

SIGNATURES = {
    ".jpg": bytes.fromhex("FFD8FF"),
    ".png": bytes.fromhex("89504E47"),
    ".pdf": b"%PDF-",
    ".zip": bytes.fromhex("504B0304"),
}

def classify(path):
    ext = os.path.splitext(path)[1].lower()
    data = open(path, "rb").read(16)
    matched_type = None
    for k, sig in SIGNATURES.items():
        if data.startswith(sig):
            matched_type = k
            break
    if ext in SIGNATURES:
        if matched_type == ext:
            return "Match", matched_type
        elif matched_type:
            return "Alias", matched_type
        else:
            return "Bad", None
    else:
        if matched_type:
            return "Alias", matched_type
        return "Unknown/Text", None

for fname in sorted(os.listdir("/tmp/ence_lab02/staging")):
    status, real_t = classify(os.path.join("/tmp/ence_lab02/staging", fname))
    print(f"{fname:20s} -> Signature: {status:12s} (Header rilevato: {real_t})")
EOF
```

**Output atteso**:
```text
report.txt           -> Signature: Unknown/Text (Header rilevato: None)
secret_plan.pdf      -> Signature: Match        (Header rilevato: .pdf)
system_notes.txt     -> Signature: Alias        (Header rilevato: .jpg)
```

---

### Step 4 — File Carving da Unallocated Space (Recupero di JPEG e PDF eliminato)
Simuliamo il **File Carver** di EnCase scansionando l'intera immagine grezza `usb_suspect.img` alla ricerca delle coppie header/footer (`%PDF-` ... `%%EOF` e `FF D8 FF` ... `FF D9`).

```bash
python3 - << 'EOF'
data = open("/tmp/ence_lab02/usb_suspect.img", "rb").read()

rules = [
    ("pdf", b"%PDF-", b"%%EOF"),
    ("jpg", bytes.fromhex("FFD8FFE0"), bytes.fromhex("FFD9")),
]

for ext, hdr, ftr in rules:
    start = 0
    idx = 0
    while True:
        pos = data.find(hdr, start)
        if pos == -1:
            break
        end = data.find(ftr, pos + len(hdr))
        if end != -1:
            end += len(ftr)
            out = f"/tmp/ence_lab02/carved/carved_{ext}_{idx:02d}_off{pos}.{ext}"
            open(out, "wb").write(data[pos:end])
            print(f"[CARVED] {out} ({end - pos} byte, offset fisico {pos})")
            idx += 1
            start = end
        else:
            start = pos + len(hdr)
EOF

cat /tmp/ence_lab02/carved/carved_pdf_00_*.pdf
```

**Output atteso**:
Il carver recupera sia il `.pdf` eliminato (nonostante la cancellazione FAT) sia il `.jpg` camuffato da `.txt`, indicando l'offset fisico esatto in byte.

---

### Step 5 — Raw Keyword & GREP Search (Equivalente EnCase `#` -> `[0-9]`)
In EnCase il pattern per SSN è `###-##-####` e per IPv4 è `#{1,3}\.#{1,3}\.#{1,3}\.#{1,3}`. In Linux `grep -a -o -E` usiamo `[0-9]` sull'immagine raw:

```bash
# Ricerca pattern SSN (EnCase GREP: ###-##-####)
grep -a -b -o -E '[0-9]{3}-[0-9]{2}-[0-9]{4}' /tmp/ence_lab02/usb_suspect.img

# Ricerca pattern IPv4 (EnCase GREP: #{1,3}\.#{1,3}\.#{1,3}\.#{1,3})
grep -a -b -o -E '([0-9]{1,3}\.){3}[0-9]{1,3}' /tmp/ence_lab02/usb_suspect.img

# Ricerca stringa nel PDF eliminato in unallocated space
grep -a -b -o 'Progetto Confidenziale EnCE' /tmp/ence_lab02/usb_suspect.img
```

---

## Verifica Finale del Lab
- [ ] `system_notes.txt` è stato identificato come **`Alias`** (header JPEG `FF D8 FF`).
- [ ] Il PDF eliminato (`secret_plan.pdf`) è stato recuperato tramite File Carving da `usb_suspect.img`.
- [ ] Le ricerche GREP sull'immagine raw hanno restituito gli offset fisici esatti di SSN, IPv4 e della stringa confidenziale nel file eliminato.

```bash
# Pulizia opzionale al termine del lab
# rm -rf /tmp/ence_lab02
```
