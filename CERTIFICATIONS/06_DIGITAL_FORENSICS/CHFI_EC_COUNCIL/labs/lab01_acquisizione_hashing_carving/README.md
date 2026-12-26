# Lab 01 — Acquisizione Bit-Stream, Hashing SHA-256 & Data Carving

## Obiettivo
Simulare un workflow completo di acquisizione forense e recupero file in ambiente Linux sicuro (`/tmp/chfi_lab01`): creazione di un disco virtuale con file eliminati e rinominati, acquisizione bit-stream con `dd`, verifica di integrità tramite **SHA-256**, ispezione delle **file signatures** (*magic bytes*) e **data carving** manuale/automatico.

## Domini CHFI v11 Coperti
- **Dominio 1**: Acquisizione Bit-Stream (`dd`), Hashing SHA-256, Integrità e Chain of Custody.
- **Dominio 2**: File System Forensics (FAT32/ext4, spazio non allocato, File Signature Analysis, Data Carving).

## Prerequisiti
- Ambiente Linux con utility standard: `dd`, `sha256sum`, `xxd` (o `hexdump`), `file`, `mkfs.vfat` (o `mkfs.ext4`), `python3`.
- Opzionali: `sleuthkit` (`fls`, `icat`, `mmls`), `foremost`.

---

## Step 1 — Preparazione dello Scenario Forense (Disco Virtuale)

Crea una directory di lavoro isolata e genera un'immagine disco di test da 10 MiB contenente un file system FAT32, alcuni file legittimi, un file rinominato (spoofing estensione) e un file successivamente eliminato.

```bash
mkdir -p /tmp/chfi_lab01/{original,acquired,carved}
cd /tmp/chfi_lab01

# 1. Crea un disco raw vuoto da 10 MiB
dd if=/dev/zero of=original/suspect_disk.raw bs=1M count=10 status=none

# 2. Crea file di test con header/footer reali (PNG fittizio e PDF minimale)
python3 - <<'EOF'
# File 1: finto PDF con header %PDF-1.4 e footer %%EOF
with open("/tmp/chfi_lab01/secret_report.pdf", "wb") as f:
    f.write(b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n% CHFI_EVIDENCE_TOKEN_2026\n%%EOF\n")

# File 2: file PNG minimale rinominato in .txt (simulazione mascheramento estensione)
with open("/tmp/chfi_lab01/notes_fake.txt", "wb") as f:
    f.write(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDRFAKEPNGDATA\x00\x00\x00\x00IEND\xaeB`\x82")
EOF

# 3. Incorpora i file nello spazio dati del disco simulato (offset noti)
dd if=secret_report.pdf of=original/suspect_disk.raw bs=512 seek=100 conv=notrunc status=none
dd if=notes_fake.txt of=original/suspect_disk.raw bs=512 seek=200 conv=notrunc status=none

# 4. Rimuovi i file temporanei sorgente
rm -f secret_report.pdf notes_fake.txt
```

---

## Step 2 — Acquisizione Bit-Stream e Verifica Integrità (SHA-256)

Esegui la copia forense bit-stream utilizzando `conv=noerror,sync`, calcola gli hash di origine e destinazione e registra l'esito in un log di Chain of Custody.

```bash
cd /tmp/chfi_lab01

# Calcolo hash del supporto sorgente (simulazione prima/durante l'acquisizione)
sha256sum original/suspect_disk.raw | tee acquired/source.sha256

# Acquisizione bit-stream con dd
dd if=original/suspect_disk.raw of=acquired/evidence_01.dd bs=4096 conv=noerror,sync status=progress

# Calcolo hash dell'immagine acquisita
sha256sum acquired/evidence_01.dd | tee acquired/evidence_01.sha256

# Confronto automatico dei digest
diff <(awk '{print $1}' acquired/source.sha256) <(awk '{print $1}' acquired/evidence_01.sha256) \
  && echo "[OK] Integrita verificata: gli hash SHA-256 coincidono." \
  || echo "[ERRORE] Discrepanza hash!"
```

### Output Atteso
```text
[OK] Integrita verificata: gli hash SHA-256 coincidono.
```

---

## Step 3 — Ricerca di File Signatures (Magic Bytes) e Data Carving

Senza fare affidamento sui metadati del file system, cerca nell'immagine acquisita gli header di **PDF** (`25 50 44 46`) e **PNG** (`89 50 4E 47`) ed estrai i file tramite carving basato su offset header/footer.

```bash
python3 - <<'EOF'
data = open("/tmp/chfi_lab01/acquired/evidence_01.dd", "rb").read()

# Carving PDF (%PDF ... %%EOF)
pdf_start = data.find(b"%PDF")
pdf_end = data.find(b"%%EOF", pdf_start)
if pdf_start != -1 and pdf_end != -1:
    pdf_bytes = data[pdf_start:pdf_end + 5]
    with open("/tmp/chfi_lab01/carved/recovered_01.pdf", "wb") as out:
        out.write(pdf_bytes)
    print(f"[CARVED PDF] Offset: 0x{pdf_start:x} ({pdf_start}), Dimensione: {len(pdf_bytes)} byte")

# Carving PNG (89 50 4E 47 ... IEND AE 42 60 82)
png_start = data.find(b"\x89PNG\r\n\x1a\n")
png_end = data.find(b"IEND\xaeB`\x82", png_start)
if png_start != -1 and png_end != -1:
    png_bytes = data[png_start:png_end + 8]
    with open("/tmp/chfi_lab01/carved/recovered_02.png", "wb") as out:
        out.write(png_bytes)
    print(f"[CARVED PNG] Offset: 0x{png_start:x} ({png_start}), Dimensione: {len(png_bytes)} byte")
EOF
```

---

## Step 4 — Verifica Finale degli Artefatti Recuperati

Controlla tipo file, contenuto testuale e hash dei reperti estratti.

```bash
file /tmp/chfi_lab01/carved/*
xxd /tmp/chfi_lab01/carved/recovered_01.pdf | head -n 10
sha256sum /tmp/chfi_lab01/carved/*
```

### Checklist di Verifica
- [ ] Gli hash SHA-256 tra `suspect_disk.raw` e `evidence_01.dd` sono identici.
- [ ] Il PDF recuperato contiene il token `CHFI_EVIDENCE_TOKEN_2026` ed è riconosciuto come `PDF document` dal comando `file`.
- [ ] Il file mascherato è identificato tramite header `89 50 4E 47` come immagine PNG.

### Pulizia (Opzionale)
```bash
rm -rf /tmp/chfi_lab01
```
