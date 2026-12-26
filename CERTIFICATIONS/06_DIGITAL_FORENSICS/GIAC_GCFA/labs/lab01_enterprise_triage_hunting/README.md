# Lab 01 — Triage Enterprise, Stacking & Lateral Movement Hunting

## Obiettivo
Simulare un'attività di **Enterprise Threat Hunting** basata su **Frequency Analysis (Stacking)** e correlazione di log di autenticazione su più endpoint, replicando il workflow analitico di **KAPE** e **Velociraptor**.

## Domini GCFA Coperti
- **Dominio 1**: Enterprise Threat Hunting & Incident Response (Scoping, Stacking, Pivoting)
- **Dominio 4**: Lateral Movement Forensics (correlazione Source -> Target)

## Prerequisiti
- Shell Linux (`bash`), `awk`, `sort`, `uniq`, `python3`
- Directory di lavoro temporanea: `/tmp/gcfa_lab01`

---

## Step 1: Creazione del Dataset Simulato Multi-Host

Crea un dataset CSV che rappresenta l'output consolidato di un hunt Velociraptor su 5 workstation aziendali (processi eseguiti + log di autenticazione).

```bash
mkdir -p /tmp/gcfa_lab01
cat << 'EOF' > /tmp/gcfa_lab01/fleet_processes.csv
Host,PID,PPID,ParentName,ProcessName,Path,User
WKSTN-01,1020,640,services.exe,svchost.exe,C:\Windows\System32\svchost.exe,SYSTEM
WKSTN-02,1044,648,services.exe,svchost.exe,C:\Windows\System32\svchost.exe,SYSTEM
WKSTN-03,1088,652,services.exe,svchost.exe,C:\Windows\System32\svchost.exe,SYSTEM
WKSTN-04,1112,660,services.exe,svchost.exe,C:\Windows\System32\svchost.exe,SYSTEM
WKSTN-05,1120,664,services.exe,svchost.exe,C:\Windows\System32\svchost.exe,SYSTEM
WKSTN-01,2200,1800,explorer.exe,chrome.exe,C:\Program Files\Google\Chrome\Application\chrome.exe,CORP\alice
WKSTN-02,2240,1812,explorer.exe,chrome.exe,C:\Program Files\Google\Chrome\Application\chrome.exe,CORP\bob
WKSTN-03,4412,920,WmiPrvSE.exe,powershell.exe,C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe,CORP\svc_backup
WKSTN-04,4890,660,services.exe,svchost.exe,C:\Users\Public\svchost.exe,SYSTEM
WKSTN-05,5120,980,wsmprovhost.exe,cmd.exe,C:\Windows\System32\cmd.exe,CORP\svc_backup
EOF

cat << 'EOF' > /tmp/gcfa_lab01/auth_events.csv
TimestampUTC,TargetHost,EventID,LogonType,Account,SourceIP
2026-11-10T08:12:00Z,WKSTN-01,4624,2,CORP\alice,127.0.0.1
2026-11-10T08:15:10Z,WKSTN-02,4624,2,CORP\bob,127.0.0.1
2026-11-10T09:40:12Z,WKSTN-03,4624,3,CORP\svc_backup,10.10.20.44
2026-11-10T09:42:05Z,WKSTN-04,4624,10,CORP\svc_backup,10.10.20.44
2026-11-10T09:45:33Z,WKSTN-05,4624,3,CORP\svc_backup,10.10.20.44
EOF
```

---

## Step 2: Eseguire Frequency Analysis (Stacking) sui Percorsi dei Processi

Applica il principio **Least Frequency of Occurrence** per identificare rapidamente gli outlier nella flotta:

```bash
tail -n +2 /tmp/gcfa_lab01/fleet_processes.csv | awk -F',' '{print $4 " -> " $5 " (" $6 ")"}' | sort | uniq -c | sort -n
```

### Output Atteso
```text
      1 services.exe -> svchost.exe (C:\Users\Public\svchost.exe)
      1 WmiPrvSE.exe -> powershell.exe (C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe)
      1 wsmprovhost.exe -> cmd.exe (C:\Windows\System32\cmd.exe)
      2 explorer.exe -> chrome.exe (C:\Program Files\Google\Chrome\Application\chrome.exe)
      5 services.exe -> svchost.exe (C:\Windows\System32\svchost.exe)
```

**Analisi**:
- `svchost.exe` in `C:\Users\Public\` è un chiaro indicatore di masquerading su `WKSTN-04`.
- `WmiPrvSE.exe -> powershell.exe` (`WKSTN-03`) indica esecuzione remota via **WMI**.
- `wsmprovhost.exe -> cmd.exe` (`WKSTN-05`) indica esecuzione remota via **WinRM**.

---

## Step 3: Scoping & Pivoting sull'Account Compromesso

Usa l'account anomalo (`CORP\svc_backup`) per determinare lo **scope** completo della compromissione e l'IP sorgente:

```bash
grep "svc_backup" /tmp/gcfa_lab01/auth_events.csv
```

### Output Atteso
```text
2026-11-10T09:40:12Z,WKSTN-03,4624,3,CORP\svc_backup,10.10.20.44
2026-11-10T09:42:05Z,WKSTN-04,4624,10,CORP\svc_backup,10.10.20.44
2026-11-10T09:45:33Z,WKSTN-05,4624,3,CORP\svc_backup,10.10.20.44
```

---

## Step 4: Verifica Finale
1. Qual è l'IP sorgente (pivot host) da cui parte il movimento laterale? -> `10.10.20.44`.
2. Quanti host risultano nel perimetro (scope) dell'incidente? -> 3 target (`WKSTN-03`, `WKSTN-04`, `WKSTN-05`) + l'host corrispondente a `10.10.20.44`.
3. Quale host ha subito un accesso **RDP** (`LogonType 10`)? -> `WKSTN-04`.

### Pulizia
```bash
rm -rf /tmp/gcfa_lab01
```
