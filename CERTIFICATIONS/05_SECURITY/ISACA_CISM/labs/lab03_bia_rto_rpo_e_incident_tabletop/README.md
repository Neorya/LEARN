# Lab 03 — BIA Calculator (RTO/RPO/MTD), Incident Playbook & Forensics Readiness

## Obiettivo del Laboratorio
Eseguire una **Business Impact Analysis (BIA)** automatizzata verificando il vincolo fondamentale `RTO + WRT <= MTD`, simulare la scelta del sito di Disaster Recovery in base ai target del business e praticare un flusso di **Forensics Readiness & Chain of Custody** con integrità `SHA-256`.

- **Domini CISM coperti**: Dominio 4 (Incident Management — 30%).
- **Prerequisiti**: Linux/macOS con `bash`, `python3`, `dd`, `sha256sum`.
- **Workspace**: `/tmp/cism_lab03`

---

## Step 1 — BIA Input & Validazione Vincolo `RTO + WRT <= MTD`

```bash
mkdir -p /tmp/cism_lab03/{bia,forensics}
cd /tmp/cism_lab03

cat << 'EOF' > /tmp/cism_lab03/bia/business_processes.json
[
  { "process": "Gateway Pagamenti Online", "owner": "VP Payments", "mtd_hours": 4, "rto_hours": 2, "wrt_hours": 1.5, "rpo_minutes": 15, "loss_per_hour_eur": 45000 },
  { "process": "Portale Ordini B2B", "owner": "Sales Director", "mtd_hours": 24, "rto_hours": 18, "wrt_hours": 8, "rpo_minutes": 240, "loss_per_hour_eur": 8000 },
  { "process": "Archivio HR Storico", "owner": "HR Director", "mtd_hours": 168, "rto_hours": 96, "wrt_hours": 24, "rpo_minutes": 1440, "loss_per_hour_eur": 500 }
]
EOF

cat << 'EOF' > /tmp/cism_lab03/bia/bia_validator.py
import json

with open("/tmp/cism_lab03/bia/business_processes.json") as f:
    procs = json.load(f)

print("=== CISM BIA & DR SITE RECOMMENDATION ===\n")
for p in procs:
    total_recovery = p["rto_hours"] + p["wrt_hours"]
    compliant = total_recovery <= p["mtd_hours"]
    if p["rto_hours"] <= 4:
        site = "Hot Site / Active-Active Cloud DR"
    elif p["rto_hours"] <= 48:
        site = "Warm Site / Cloud Warm Standby"
    else:
        site = "Cold Site / Backup & Restore"

    status = "VALID (RTO+WRT <= MTD)" if compliant else "GAP! VIOLATES MTD"
    print(f"Processo: {p['process']} (Owner: {p['owner']})")
    print(f"  MTD: {p['mtd_hours']}h | RTO: {p['rto_hours']}h + WRT: {p['wrt_hours']}h = {total_recovery}h -> [{status}]")
    print(f"  RPO: {p['rpo_minutes']} min | Perdita max a MTD: EUR {p['mtd_hours']*p['loss_per_hour_eur']:,.0f}")
    print(f"  DR Site consigliato: {site}\n")
EOF

python3 /tmp/cism_lab03/bia/bia_validator.py
```

---

## Step 2 — Simulazione Acquisizione Forense & Chain of Custody

Simula l'acquisizione bit-a-bit di un'evidenza (un disco/volume simulato da 2 MB), calcola l'hash `SHA-256`, crea una copia di lavoro e registra la **Chain of Custody**:

```bash
# 1. Crea un disco sorgente simulato (evidenza originale)
dd if=/dev/urandom of=/tmp/cism_lab03/forensics/suspect_disk.raw bs=1M count=2 status=none

# 2. Acquisizione forense bit-a-bit (working copy) + timestamp UTC
dd if=/tmp/cism_lab03/forensics/suspect_disk.raw of=/tmp/cism_lab03/forensics/CASE-2026-09_img.dd bs=1M conv=noerror,sync status=none

# 3. Calcolo hash crittografico SHA-256 (prova di integrità)
sha256sum /tmp/cism_lab03/forensics/suspect_disk.raw /tmp/cism_lab03/forensics/CASE-2026-09_img.dd > /tmp/cism_lab03/forensics/evidence.sha256
cat /tmp/cism_lab03/forensics/evidence.sha256

# 4. Registrazione Chain of Custody
HASH=$(awk 'NR==2 {print $1}' /tmp/cism_lab03/forensics/evidence.sha256)
cat << EOF > /tmp/cism_lab03/forensics/chain_of_custody.log
CASE_ID: CASE-2026-09
EVIDENCE_FILE: CASE-2026-09_img.dd
ACQUIRED_BY: CSIRT Lead (CISM)
ACQUIRED_UTC: $(date -u +"%Y-%m-%dT%H:%M:%SZ")
SHA256: $HASH
STORAGE: Write-Protected Evidence Vault (Read-Only)
STATUS: Sealed - Pending Legal Counsel Review
EOF

cat /tmp/cism_lab03/forensics/chain_of_custody.log
```

---

## Output Atteso

1. Dal `bia_validator.py`:
   - **Gateway Pagamenti Online**: `2h + 1.5h = 3.5h <= 4h` $\rightarrow$ `VALID`, consigliato `Hot Site / Active-Active Cloud DR`.
   - **Portale Ordini B2B**: `18h + 8h = 26h > 24h` $\rightarrow$ `GAP! VIOLATES MTD` (il manager deve ridurre RTO o WRT, oppure negoziare con il Business Owner).
   - **Archivio HR Storico**: `96h + 24h = 120h <= 168h` $\rightarrow$ `VALID`, consigliato `Cold Site`.
2. Dalla sezione forense: i due hash `SHA-256` di `suspect_disk.raw` e `CASE-2026-09_img.dd` coincidono al 100%, garantendo ammissibilità probatoria.

---

## Step 3 — Verifica Finale Integrità Evidenze

```bash
sha256sum -c /tmp/cism_lab03/forensics/evidence.sha256
```

Se entrambi i file riportano `OK`, l'integrità forense è verificata.

**Domanda di verifica CISM**: Perché nel `Portale Ordini B2B` non possiamo ignorare il `WRT` di 8 ore? Perché il ripristino tecnico del server (`RTO = 18h`) non equivale al ritorno operativo del business: se il team di business impiega 8 ore per verificare i dati e reinserire gli ordini (`WRT = 8h`), il tempo totale di fermo è **26 ore**, superando la soglia critica `MTD = 24h`.
