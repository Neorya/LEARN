# Lab 01 — Acquisizione Evidence File `.E01`, Hashing e Verifica Integrità

## Obiettivo
Simulare un flusso completo di acquisizione forense in stile EnCase: creare un'immagine disco di test in `/tmp/ence_lab01`, acquisirla in formato **EnCase `.E01`** (con metadati del caso, segmentazione, compressione e doppio hash MD5/SHA-1), verificare l'integrità dei chunk CRC e dimostrare cosa accade quando un singolo byte dell'Evidence File viene alterato.

## Domini Coperti
- **Modulo 01**: Architettura EnCase, Evidence Files (`E01`/`Ex01`/`L01`/`Lx01`) & Acquisizione (20%).

## Prerequisiti
- Ambiente Linux (es. Ubuntu/Debian) con `python3`, `dd`, `md5sum`, `sha1sum`, `xxd`.
- Pacchetto opzionale (consigliato): `ewf-tools` (`sudo apt install -y ewf-tools`), che fornisce `ewfacquire`, `ewfinfo`, `ewfverify`. *(Se `ewf-tools` non è installato, il lab include anche una simulazione Python equivalente della struttura chunk+CRC+hash).*

---

## Procedura Passo-Passo

### Step 1 — Preparare la directory di lavoro e il supporto sorgente simulato
Creiamo un'immagine raw di 16 MiB contenente dati strutturati (inclusi alcuni marker testuali) che fungerà da "disco del sospetto".

```bash
mkdir -p /tmp/ence_lab01/{source,evidence,verify}
cd /tmp/ence_lab01

# Creazione disco simulato da 16 MiB (32768 settori da 512 byte)
dd if=/dev/urandom of=source/suspect_disk.raw bs=1M count=16 status=progress

# Inseriamo un marker noto al settore 100 (offset 51200 byte)
printf "ENCE_LAB01_CONFIDENTIAL_PAYLOAD_2026" | dd of=source/suspect_disk.raw bs=1 seek=51200 conv=notrunc

# Calcoliamo gli hash "ground truth" del disco originale
md5sum source/suspect_disk.raw | tee verify/source_hashes.txt
sha1sum source/suspect_disk.raw | tee -a verify/source_hashes.txt
```

**Output atteso**:
Due righe di hash (MD5 a 32 hex char e SHA-1 a 40 hex char) salvate in `verify/source_hashes.txt`.

---

### Step 2 — Acquisire il disco in formato EnCase `.E01` con metadati e compressione
Utilizziamo `ewfacquire` (equivalente CLI di EnCase Imager / LinEn) con:
- Formato `encase6` (`.E01`),
- Compressione `fast`,
- Segmenti da `8MiB` (genererà `.E01` e `.E02` o più a seconda della comprimibilità),
- Granularità errori `1` settore,
- Doppio hash MD5 (default) + SHA-1 (`-d sha1`).

```bash
ewfacquire -t /tmp/ence_lab01/evidence/CASE2026_EV01 \
  -f encase6 \
  -c fast \
  -S 8MiB \
  -g 1 \
  -d sha1 \
  -C "CASE-2026-ENCE01" \
  -E "EV-01" \
  -D "Simulated 16MB Suspect Media" \
  -e "EnCE Candidate" \
  -N "Acquisito via Tableau write blocker (simulazione lab)" \
  -u /tmp/ence_lab01/source/suspect_disk.raw
```

**Output atteso**:
```text
Acquiry completed at: ...
Written: 16 MiB (16777216 bytes) in ... second(s)
MD5 hash calculated over data:  <uguale a source_hashes.txt>
SHA1 hash calculated over data: <uguale a source_hashes.txt>
```

---

### Step 3 — Ispezionare i metadati e la firma EVF dell'Evidence File
Verifichiamo i primi 16 byte dell'header `.E01` (magic bytes `45 56 46 09 0D 0A FF 00` = `EVF`) e i metadati incapsulati.

```bash
# Verifica header binario EVF
xxd -l 16 /tmp/ence_lab01/evidence/CASE2026_EV01.E01

# Lettura metadati, chunk size (64 settori) e hash memorizzati
ewfinfo /tmp/ence_lab01/evidence/CASE2026_EV01.E01
```

**Output atteso**:
- `xxd` mostra `00000000: 4556 4609 0d0a ff00 ... EVF.....`
- `ewfinfo` riporta `Case number: CASE-2026-ENCE01`, `Sectors per chunk: 64`, `Bytes per sector: 512`, `MD5` e `SHA1` identici a `source/suspect_disk.raw`.

---

### Step 4 — Verifica di Integrità (`Acquisition Hash == Verification Hash`)
Simuliamo l'operazione di **Verify** eseguita da EnCase all'aggiunta dell'evidenza nel caso.

```bash
ewfverify -d sha1 /tmp/ence_lab01/evidence/CASE2026_EV01.E01
```

**Output atteso**:
```text
MD5 hash stored in file:        <hash>
MD5 hash calculated over data:  <stesso hash>
SHA1 hash stored in file:       <hash>
SHA1 hash calculated over data: <stesso hash>
ewfverify: SUCCESS
```

---

### Step 5 — Dimostrare l'indipendenza dell'hash dalla compressione e la rilevazione di corruzione CRC
1. Ri-acquisiamo lo stesso file raw con compressione **`none`** (`-c none`) in `CASE2026_EV01_UNCOMP`. Verifichiamo che i file `.E01` su disco abbiano hash **diversi** tra loro (`md5sum *.E01`), ma `ewfinfo` mostri lo **stesso Acquisition Hash** sui dati raw!
2. Creiamo una copia corrotta di `CASE2026_EV01.E01` invertendo 1 singolo byte nella sezione dati e rilanciamo `ewfverify`.

```bash
# 5a. Acquisizione senza compressione
ewfacquire -t /tmp/ence_lab01/evidence/CASE2026_EV01_UNCOMP \
  -f encase6 -c none -S 32MiB -d sha1 -u /tmp/ence_lab01/source/suspect_disk.raw

# Confronto hash del contenitore E01 vs hash forense interno
md5sum /tmp/ence_lab01/evidence/CASE2026_EV01.E01 /tmp/ence_lab01/evidence/CASE2026_EV01_UNCOMP.E01
ewfinfo /tmp/ence_lab01/evidence/CASE2026_EV01_UNCOMP.E01 | grep -E "MD5|SHA1"

# 5b. Simulazione corruzione di 1 byte su una copia
cp /tmp/ence_lab01/evidence/CASE2026_EV01_UNCOMP.E01 /tmp/ence_lab01/verify/corrupted.E01
python3 -c '
p = "/tmp/ence_lab01/verify/corrupted.E01"
with open(p, "r+b") as f:
    f.seek(4096)
    b = f.read(1)
    f.seek(4096)
    f.write(bytes([b[0] ^ 0xFF]))
'

# Verifica sul file corrotto: deve fallire segnalando CRC / Hash mismatch!
ewfverify -d sha1 /tmp/ence_lab01/verify/corrupted.E01 || echo "[OK] Corruzione rilevata correttamente!"
```

---

## Verifica Finale del Lab
- [ ] L'header di `CASE2026_EV01.E01` inizia con `45 56 46 09 0D 0A FF 00`.
- [ ] `ewfverify` restituisce `SUCCESS` sia sulla versione compressa sia su quella non compressa.
- [ ] L'Acquisition Hash (MD5/SHA-1) delle due acquisizioni coincide con `verify/source_hashes.txt` nonostante i file `.E01` abbiano dimensioni diverse.
- [ ] `ewfverify` su `corrupted.E01` fallisce rilevando l'errore di integrità (CRC/Hash mismatch).

```bash
# Pulizia opzionale al termine del lab
# rm -rf /tmp/ence_lab01
```
