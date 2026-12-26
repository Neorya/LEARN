# Lab 03 — EVTX Threat Hunting, Volume Shadow Copies & Super-Timeline Analysis

## Obiettivo
1. Eseguire threat hunting su un export EVTX multi-log (simulando l'output di `EvtxECmd.exe`) per correlare **RDP (`1149` + `4624` Type 10/7 + `21`/`25`)**, **persistenza servizi (`7045`)**, **PowerShell (`4104`)** e **anti-forensics (`1102`)**.
2. Applicare tecniche di **time-slicing** e **rilevamento timestomping (`$SI` vs `$FN`)** su una timeline stile `MFTECmd` / `Plaso l2tcsv`.

## Domini GCFE Coperti
- **Dominio 05**: Windows Event Logs (EVTX), Volume Shadow Copies (VSS), NTFS `$MFT` Timestomping & Super-Timeline (`Plaso` / `EZTools`)

## Prerequisiti
- Ambiente Linux/macOS/WSL con `bash`, `python3`, `grep`, `awk`, `sort`.

---

## Step 1 — Generazione Dataset EVTX & Timeline in `/tmp/gcfe_lab03`

```bash
mkdir -p /tmp/gcfe_lab03/evtx /tmp/gcfe_lab03/timeline
cd /tmp/gcfe_lab03

# 1. Simulazione output CSV di EvtxECmd.exe (Security, System, TerminalServices, PowerShell)
cat << 'EOF' > /tmp/gcfe_lab03/evtx/EVTX_Merged.csv
TimeCreatedUTC,Channel,EventId,UserName,RemoteHost,PayloadData
2026-05-12 22:01:10,Microsoft-Windows-TerminalServices-RemoteConnectionManager/Operational,1149,CORP\admin_backup,198.51.100.44,User authentication succeeded (NLA)
2026-05-12 22:01:14,Security,4624,admin_backup,198.51.100.44,LogonType=10 TargetLogonId=0x4a91f
2026-05-12 22:01:15,Microsoft-Windows-TerminalServices-LocalSessionManager/Operational,21,CORP\admin_backup,198.51.100.44,SessionID=3 Logon Succeeded
2026-05-12 22:04:30,Microsoft-Windows-PowerShell/Operational,4104,CORP\admin_backup,,ScriptBlock: vssadmin.exe delete shadows /all /quiet
2026-05-12 22:05:02,System,7045,SYSTEM,,ServiceName=WinUpdateSvc ImagePath=C:\Users\Public\svc_helper.exe StartType=Auto
2026-05-12 22:08:19,Security,1102,admin_backup,,The audit log was cleared
2026-05-12 22:09:00,Microsoft-Windows-TerminalServices-LocalSessionManager/Operational,24,CORP\admin_backup,198.51.100.44,SessionID=3 Disconnected
2026-05-12 22:45:12,Security,4624,admin_backup,198.51.100.44,LogonType=7 TargetLogonId=0x5b201
2026-05-12 22:45:13,Microsoft-Windows-TerminalServices-LocalSessionManager/Operational,25,CORP\admin_backup,198.51.100.44,SessionID=3 Reconnection Succeeded
EOF

# 2. Simulazione output CSV di MFTECmd.exe ($SI vs $FN timestamps)
cat << 'EOF' > /tmp/gcfe_lab03/timeline/MFT_Sample.csv
EntryNumber,FileName,ParentPath,SI_CreatedUTC,SI_ModifiedUTC,FN_CreatedUTC,FN_ModifiedUTC
45012,notepad.exe,\Windows\System32,2024-03-10 08:00:00.1234567,2024-03-10 08:00:00.1234567,2024-03-10 08:00:00.1234567,2024-03-10 08:00:00.1234567
88219,svc_helper.exe,\Users\Public,2022-01-01 00:00:00.0000000,2022-01-01 00:00:00.0000000,2026-05-12 22:04:55.8472913,2026-05-12 22:04:55.8472913
88225,report_q2.pdf,\Users\mrossi\Downloads,2026-05-12 10:15:00.4412001,2026-05-10 09:00:00.0000000,2026-05-12 10:15:00.4412001,2026-05-12 10:15:00.4412001
EOF
```

---

## Step 2 — Hunting su EVTX: RDP, Persistenza e Anti-Forensics

Filtra gli eventi critici per ricostruire l'intera kill chain dell'attaccante da IP `198.51.100.44`:

```bash
awk -F',' 'NR==1 || $3 ~ /^(1149|4624|21|25|4104|7045|1102)$/' /tmp/gcfe_lab03/evtx/EVTX_Merged.csv \
    | column -t -s','
```

**Analisi dei risultati attesi**:
1. **Accesso RDP confermato (`22:01:10` – `22:01:15 UTC`)**:
   - `1149` (NLA) + `4624` (`LogonType=10`) + `21` (`SessionID=3`) provano l'accesso interattivo RDP da `198.51.100.44` come `admin_backup`.
2. **Distruzione VSS (`22:04:30 UTC`)**:
   - PowerShell Event ID `4104` registra `vssadmin.exe delete shadows /all /quiet`.
3. **Persistenza (`22:05:02 UTC`)**:
   - System Event ID `7045` segnala l'installazione del servizio malevolo `WinUpdateSvc` → `C:\Users\Public\svc_helper.exe` (`StartType=Auto`).
4. **Anti-Forensics (`22:08:19 UTC`)**:
   - Security Event ID `1102` registra la cancellazione del Security Log da parte di `admin_backup`.
5. **Riconnessione RDP (`22:45:12 UTC`)**:
   - Nota la **trappola GCFE**: alla riconnessione alla `SessionID=3` (Event ID **`25`**), `Security 4624` registra **`LogonType=7` (Unlock)** e **non** `LogonType=10`!

---

## Step 3 — Rilevamento Timestomping (`$SI` vs `$FN`) su `$MFT`

Esegui questo script Python per rilevare automaticamente i file dove `$SI Created < $FN Created` oppure dove i nanosecondi `$SI` sono azzerati (`.0000000`):

```bash
python3 - << 'PYEOF'
import csv

with open("/tmp/gcfe_lab03/timeline/MFT_Sample.csv") as f:
    for row in csv.DictReader(f):
        si_c = row["SI_CreatedUTC"]
        fn_c = row["FN_CreatedUTC"]
        anomalies = []
        if si_c < fn_c:
            anomalies.append("SI_Created < FN_Created (TIMESTOMPING!)")
        if si_c.endswith(".0000000"):
            anomalies.append("SI_Created zeroed nanoseconds")
        if anomalies:
            print(f"[ALERT] Entry {row['EntryNumber']} ({row['ParentPath']}\\{row['FileName']})")
            print(f"        $SI Created: {si_c} | $FN Created: {fn_c}")
            print(f"        Motivo: {', '.join(anomalies)}")
PYEOF
```

**Output atteso**:
```text
[ALERT] Entry 88219 (\Users\Public\svc_helper.exe)
        $SI Created: 2022-01-01 00:00:00.0000000 | $FN Created: 2026-05-12 22:04:55.8472913
        Motivo: SI_Created < FN_Created (TIMESTOMPING!), SI_Created zeroed nanoseconds
```
- Nota come `report_q2.pdf` abbia `$SI Modified < $SI Created` (normale per un file scaricato/copiato), mentre `$SI Created == $FN Created` (nessun timestomping).
- Per `svc_helper.exe`, il timestamp `$FN Created` (`22:04:55 UTC`) precede di **7 secondi** l'Event ID `7045` (`22:05:02 UTC`), provando esattamente quando l'attaccante ha droppato il binario prima di registrarlo come servizio!

---

## Step 4 — Comandi di Riferimento Plaso & VSS (SIFT Workstation)

Riepilogo dei comandi reali che useresti su un'immagine disco E01 per generare la Super-Timeline e verificare eventuali Shadow Copies residue:

```bash
# Verifica Shadow Copies su partizione NTFS (offset settore 2048)
# vshadowinfo -o $((2048*512)) /mnt/ewf_mount/ewf1

# Creazione Super-Timeline Plaso + Time-Slicing sulla finestra dell'incidente
# log2timeline.py --storage-file /cases/inc.plaso --parsers "win7" /mnt/evidence/HOST01.E01
# psort.py -o l2tcsv -w /cases/inc_window.csv /cases/inc.plaso \
#          "date > '2026-05-12 21:55:00' AND date < '2026-05-12 23:00:00'"
```

---

## Verifica Finale
- [x] Hai correlato RDP iniziale (`1149` + `4624 Type 10` + `21`) e riconnessione (`4624 Type 7` + `25`).
- [x] Hai identificato la distruzione VSS (`4104`), la persistenza (`7045`) e la pulizia del log (`1102`).
- [x] Hai smascherato il timestomping di `svc_helper.exe` confrontando `$SI` e `$FN` nel `$MFT`.

```bash
rm -rf /tmp/gcfe_lab03
```
