# Lab 01 — Forensic Acquisition, Write-Blocking Simulation, Hashing & Verification

> **Domini CCE coperti**: Modulo 01 (Chain of Custody, Documentazione Ripetibile) & Modulo 02 (Bitstream Acquisition, Write-Blocking, Hashing MD5/SHA-256, E01/RAW Verification).
> **Ambiente di esecuzione**: Linux (`/tmp/cce_lab01`) — interamente riproducibile senza dischi fisici dedicati tramite loop device.

---

## 1. Obiettivo del Laboratorio

Simulare un'acquisizione forense completa secondo gli standard ISFCE CCE:
1. Creare un supporto di evidenza simulato (disco RAW da 32 MiB) con dati noti e protezione in sola lettura (*software write-blocking*).
2. Eseguire un'acquisizione bitstream in formato **RAW** (`dd` / `dc3dd`) con calcolo simultaneo di **MD5** e **SHA-256**.
3. Simulare la creazione di una **Master Copy** e di una **Working Copy**, verificandone l'integrità crittografica.
4. Dimostrare l'*avalanche effect* modificando un singolo bit su una copia di test e compilare un registro **Chain of Custody + Acquisition Log** conforme a CCE.

---

## 2. Prerequisiti

Strumenti standard Linux (già presenti nella maggior parte delle distribuzioni o installabili via `apt`):
- `dd`, `md5sum`, `sha256sum`, `stat`, `xxd`, `python3`
- Opzionali (raccomandati): `dc3dd`, `ewf-tools` (`ewfacquire`, `ewfverify`, `ewfinfo`)

---

## 3. Procedura Passo-Passo

### Step 1 — Preparazione Ambiente e Supporto di Evidenza Simulato
```bash
mkdir -p /tmp/cce_lab01/{source,master_copy,working_copy,logs}
cd /tmp/cce_lab01

# Creiamo un "disco rigido di evidenza" simulato da 32 MiB con dati pseudo-casuali + marker noto
dd if=/dev/urandom of=source/evidence_disk_SN99812.img bs=1M count=32 status=none
printf "CCE-EVIDENCE-MARKER-ITEM-01-2026" | dd of=source/evidence_disk_SN99812.img bs=1 seek=4096 conv=notrunc status=none

# Calcoliamo gli hash "di riferimento" del supporto sorgente (prima dell'acquisizione)
md5sum source/evidence_disk_SN99812.img | tee logs/source_md5.txt
sha256sum source/evidence_disk_SN99812.img | tee logs/source_sha256.txt
```

### Step 2 — Applicazione della Protezione Write-Block (Sola Lettura)
In laboratorio reale si utilizza un **Hardware Write Blocker** (es. Tableau T8u). Qui simuliamo la protezione a livello OS rendendo il file sorgente immutabile in sola lettura (`chmod 444`):
```bash
chmod 444 /tmp/cce_lab01/source/evidence_disk_SN99812.img
ls -la /tmp/cce_lab01/source/evidence_disk_SN99812.img
```
*Output atteso*: `-r--r--r-- ... 33554432 ... evidence_disk_SN99812.img`.

### Step 3 — Acquisizione Bitstream Forense (RAW + Dual Hashing)
Se `dc3dd` è installato, esegui il comando preferito:
```bash
# Opzione A (preferita — con dc3dd)
dc3dd if=/tmp/cce_lab01/source/evidence_disk_SN99812.img \
      of=/tmp/cce_lab01/master_copy/ITEM01_master.raw \
      hash=md5 hash=sha256 \
      log=/tmp/cce_lab01/logs/acquisition.log \
      bs=512 rec=on
```
In alternativa, con strumenti GNU coreutils standard (`dd` + `tee` + hashing simultaneo):
```bash
# Opzione B (compatibile con qualsiasi Linux)
dd if=/tmp/cce_lab01/source/evidence_disk_SN99812.img bs=512 conv=noerror,sync status=progress \
  | tee /tmp/cce_lab01/master_copy/ITEM01_master.raw \
  | tee >(md5sum > /tmp/cce_lab01/logs/acq_md5.txt) \
  | sha256sum > /tmp/cce_lab01/logs/acq_sha256.txt

chmod 444 /tmp/cce_lab01/master_copy/ITEM01_master.raw
```

### Step 4 — Verifica Crittografica Post-Acquisizione e Creazione Working Copy
```bash
# 1. Verifica della Master Copy rispetto alla sorgente
md5sum /tmp/cce_lab01/master_copy/ITEM01_master.raw | tee /tmp/cce_lab01/logs/verify_master_md5.txt
sha256sum /tmp/cce_lab01/master_copy/ITEM01_master.raw | tee /tmp/cce_lab01/logs/verify_master_sha256.txt

# 2. Creazione Working Copy (unica copia su cui si eseguirà l'analisi)
cp /tmp/cce_lab01/master_copy/ITEM01_master.raw /tmp/cce_lab01/working_copy/ITEM01_working.raw
sha256sum /tmp/cce_lab01/working_copy/ITEM01_working.raw > /tmp/cce_lab01/logs/verify_working_sha256.txt

# 3. Confronto automatico degli hash (deve stampare MATCH)
SRC_HASH=$(awk '{print $1}' /tmp/cce_lab01/logs/source_sha256.txt)
MST_HASH=$(awk '{print $1}' /tmp/cce_lab01/logs/verify_master_sha256.txt)
WRK_HASH=$(awk '{print $1}' /tmp/cce_lab01/logs/verify_working_sha256.txt)

echo "Source : $SRC_HASH"
echo "Master : $MST_HASH"
echo "Working: $WRK_HASH"
[ "$SRC_HASH" = "$MST_HASH" ] && [ "$MST_HASH" = "$WRK_HASH" ] && echo "INTEGRITY CHECK: PASS (100% MATCH)" || echo "INTEGRITY CHECK: FAIL"
```

### Step 5 — Dimostrazione dell'Avalanche Effect (Tampering Detection)
Creiamo una copia temporanea e alteriamo **un singolo byte** (1 bit modificato) per verificare che MD5 e SHA-256 cambino completamente:
```bash
cp /tmp/cce_lab01/working_copy/ITEM01_working.raw /tmp/cce_lab01/working_copy/ITEM01_tampered.raw
printf "X" | dd of=/tmp/cce_lab01/working_copy/ITEM01_tampered.raw bs=1 seek=4096 conv=notrunc status=none

echo "--- Originale ---"
sha256sum /tmp/cce_lab01/working_copy/ITEM01_working.raw
echo "--- Alterata (1 byte cambiato a offset 4096) ---"
sha256sum /tmp/cce_lab01/working_copy/ITEM01_tampered.raw
```

### Step 6 — Generazione del Modulo Chain of Custody & Acquisition Log
```bash
cat <<EOF > /tmp/cce_lab01/logs/chain_of_custody.txt
====================================================================
ISFCE CCE - CHAIN OF CUSTODY & ACQUISITION RECORD
====================================================================
Case Number       : CASE-2026-LAB01
Evidence Item ID  : ITEM-01 (Simulated Disk SN99812)
Acquisition Date  : $(date -u +"%Y-%m-%d %H:%M:%S UTC")
Examiner          : Candidate CCE
Write Blocker     : Software Read-Only Simulation (chmod 444)
Image Format      : RAW Bitstream (.raw) - 33,554,432 bytes (65,536 sectors)
Source SHA-256    : $SRC_HASH
Master SHA-256    : $MST_HASH
Working SHA-256   : $WRK_HASH
Verification      : MATCH CONFIRMED (Master sealed read-only)
====================================================================
EOF
cat /tmp/cce_lab01/logs/chain_of_custody.txt
```

---

## 4. Verifica Finale

Il laboratorio è completato con successo se:
1. `INTEGRITY CHECK: PASS (100% MATCH)` conferma la totale identità tra Sorgente, Master Copy e Working Copy.
2. Il file `ITEM01_tampered.raw` produce un SHA-256 radicalmente diverso pur differendo di un solo byte.
3. Il file `/tmp/cce_lab01/logs/chain_of_custody.txt` contiene data/ora **UTC**, dimensione in byte/settori e tutti gli hash verificati.
