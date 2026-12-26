# Lab 03 — Super Timeline, NTFS Timestomping & Anti-Forensics Detection

## Obiettivo
Analizzare un estratto di `$MFT` (confrontando `$STANDARD_INFORMATION` e `$FILE_NAME`) e una mini Super Timeline per:
1. Rilevare un file binario sottoposto a **timestomping**.
2. Distinguere un file **copiato** legittimamente da un file **timestomped**.
3. Identificare attività **anti-forensics** (cancellazione shadow copies e log clearing).

## Domini GCFA Coperti
- **Dominio 3**: Super Timeline Analysis & NTFS Deep Dive
- **Dominio 5**: Anti-Forensics Detection & Kill Chain Reconstruction

## Prerequisiti
- Shell Linux (`bash`), `python3`
- Directory di lavoro temporanea: `/tmp/gcfa_lab03`

---

## Step 1: Creazione del Dataset `$MFT` e Timeline Simulati

```bash
mkdir -p /tmp/gcfa_lab03

cat << 'EOF' > /tmp/gcfa_lab03/mft_extract.csv
EntryNumber,FileName,SI_Created,SI_Modified,FN_Created,FN_Modified
41010,notepad.exe,2021-05-12T10:00:00.4182910Z,2021-05-12T10:00:00.4182910Z,2021-05-12T10:00:00.4182910Z,2021-05-12T10:00:00.4182910Z
98412,report_q4.docx,2026-11-10T08:30:11.1920441Z,2026-10-01T14:22:09.8831020Z,2026-11-10T08:30:11.1920441Z,2026-11-10T08:30:11.1920441Z
98415,updater.exe,2021-05-12T10:00:00.0000000Z,2021-05-12T10:00:00.0000000Z,2026-11-10T09:50:02.7741902Z,2026-11-10T09:50:02.7741902Z
EOF

cat << 'EOF' > /tmp/gcfa_lab03/super_timeline.csv
TimestampUTC,Source,Artifact,Detail
2026-11-10T09:50:02Z,MFT,FN_Created,C:\Windows\Temp\updater.exe (Entry 98415)
2026-11-10T09:51:10Z,PREFETCH,Execution,UPDATER.EXE-8A1F2C01.pf (RunCount: 1)
2026-11-10T09:53:44Z,EVTX,ProcessCreate,vssadmin.exe delete shadows /all /quiet
2026-11-10T09:54:01Z,EVTX,Security_1102,Audit log cleared by CORP\svc_backup
2026-11-10T09:54:05Z,EVTX,System_104,System log cleared by CORP\svc_backup
2026-11-10T09:54:20Z,USNJRNL,FILE_DELETE,C:\Windows\Temp\updater.exe
EOF
```

---

## Step 2: Script Python per Rilevazione Automatica Timestomping (`$SI` vs `$FN`)

Esegui uno script che confronta `SI_Created` con `FN_Created` e verifica l'azzeramento dei nanosecondi (`.0000000Z`):

```bash
python3 - << 'EOF'
import csv

with open("/tmp/gcfa_lab03/mft_extract.csv") as f:
    for row in csv.DictReader(f):
        si_b = row["SI_Created"]
        si_m = row["SI_Modified"]
        fn_b = row["FN_Created"]
        flags = []
        if si_b < fn_b:
            flags.append("SI_Born < FN_Born (TIMESTOMPING)")
        if si_b.endswith(".0000000Z"):
            flags.append("Zeroed nanoseconds in SI")
        if si_m < si_b and si_b == fn_b:
            flags.append("SI_Modified < SI_Born (Normal file copy)")
        status = ", ".join(flags) if flags else "Normal"
        print(f"Entry {row['EntryNumber']} | {row['FileName']:16} -> {status}")
EOF
```

### Output Atteso
```text
Entry 41010 | notepad.exe      -> Normal
Entry 98412 | report_q4.docx   -> SI_Modified < SI_Born (Normal file copy)
Entry 98415 | updater.exe      -> SI_Born < FN_Born (TIMESTOMPING), Zeroed nanoseconds in SI
```

---

## Step 3: Ricostruzione della Sequenza Anti-Forensics dalla Super Timeline

```bash
cat /tmp/gcfa_lab03/super_timeline.csv | column -t -s','
```

### Verifica Finale
1. Perché `report_q4.docx` **non** è timestomped? Perché `SI_Created == FN_Created` e `SI_Modified < SI_Created` è il comportamento standard di un file copiato su NTFS.
2. Quali 3 prove incriminano `updater.exe`?
   - `SI_Created` (`2021`) < `FN_Created` (`2026`).
   - Nanosecondi azzerati (`.0000000Z`) in `$SI`.
   - `EntryNumber` (`98415`) consecutivo a file creati nel 2026.
3. Come si dimostra l'esecuzione e la rimozione di `updater.exe` nonostante gli eventi `1102` e `104`?
   - L'esecuzione è confermata da **Prefetch** (`09:51:10Z`), e la rimozione è confermata da **`$UsnJrnl`** (`FILE_DELETE` alle `09:54:20Z`).

### Pulizia
```bash
rm -rf /tmp/gcfa_lab03
```
