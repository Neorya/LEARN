# Modulo 02 — Host-Based Analysis (20% CBROPS)

Questo modulo copre il dominio **Host-Based Analysis (20%)** dell'esame `200-201 CBROPS`. Un analista SOC deve saper interpretare gli artefatti di sistema su **Windows** e **Linux**, distinguere processi legittimi da malware, analizzare file sospetti in sandbox e utilizzare soluzioni EDR come **Cisco Secure Endpoint (ex AMP for Endpoints)** e **Cisco Secure Malware Analytics (ex Threat Grid)**.

---

## 1. Architettura e Artefatti Forensi Windows

### 1.1 Processi Critici di Sistema & Albero dei Processi
Conoscere la gerarchia normale dei processi Windows permette di individuare subito processi mascherati (masquerading) o iniettati:

```text
System (PID 4)
 └── smss.exe (Session Manager)
      ├── csrss.exe (Client/Server Runtime - uno per sessione)
      ├── wininit.exe (Session 0)
      │    ├── services.exe
      │    │    └── svchost.exe (sempre figlio di services.exe, eseguito da C:\Windows\System32\)
      │    ├── lsass.exe (Local Security Authority - MAI più di 1 istanza!)
      │    └── lsm.exe
      └── winlogon.exe (Session 1)
           └── userinit.exe -> explorer.exe (shell utente)
```

Indicatori immediati di anomalia:
- `svchost.exe` **non** lanciato da `services.exe` oppure eseguito da `C:\Users\Public\` o con spelling alterato (`scvhost.exe`).
- Più di un processo `lsass.exe` attivo, oppure `lsass.exe` che genera un processo figlio (`cmd.exe` / `powershell.exe`).
- `winword.exe` o `excel.exe` che lancia `powershell.exe -enc ...`, `cmd.exe`, `mshta.exe` o `wscript.exe` (tipica catena di infezione macro/phishing).

### 1.2 Windows Event Logs & Sysmon (Event ID Fondamentali per l'Esame)
I log Windows sono memorizzati in formato `.evtx` in `C:\Windows\System32\winevt\Logs\` (`Security.evtx`, `System.evtx`, `Application.evtx`, `Microsoft-Windows-Sysmon%4Operational.evtx`).

| Event ID | Log | Significato Forense |
|---|---|---|
| **4624** | Security | **Logon riuscito**. Controlla `Logon Type`: `2`=Interactive, `3`=Network (SMB/PsExec), `7`=Unlock, `10`=RemoteInteractive (**RDP**) |
| **4625** | Security | **Logon fallito** (brute force / password spraying). Controlla `Sub Status`: `0xC000006A` (password errata), `0xC0000064` (utente inesistente) |
| **4648** | Security | Logon con credenziali esplicite (`runas`, movimento laterale) |
| **4672** | Security | Privilegi speciali assegnati al nuovo logon (es. `SeDebugPrivilege`, account admin) |
| **4688** | Security | **Creazione nuovo processo** (con command-line auditing attivo mostra i parametri completi) |
| **4698** | Security | Creazione di un nuovo **Scheduled Task** (meccanismo di persistenza comune) |
| **4720 / 4732** | Security | Creazione nuovo account utente / aggiunta utente a gruppo locale (es. `Administrators`) |
| **7045** | System | Installazione di un nuovo **Servizio Windows** (es. PsExec, malware service) |
| **1102** | Security | **Audit Log cancellato** (anti-forensics / defense evasion) |
| **Sysmon 1** | Sysmon | Process Creation (include hash SHA-256, ParentProcessId, ParentCommandLine) |
| **Sysmon 3** | Sysmon | Network Connection (associa processo locale a IP/porta remota) |
| **Sysmon 11 / 22** | Sysmon | FileCreate / DNSQuery (correla query DNS al processo esatto) |

> **Trappola d'esame**: Il **Logon Type 3** (`Network`) nell'Event ID 4624 indica autenticazione di rete (es. accesso share SMB `\\server\IPC$` o WMI), mentre **Logon Type 10** (`RemoteInteractive`) indica **RDP**. Non confondere `7045` (System log, nuovo servizio) con `4698` (Security log, nuovo scheduled task).

### 1.3 Registro di Sistema (Windows Registry) & Meccanismi di Persistenza
I 5 hive principali sono `HKLM` (Macchina), `HKCU` (Utente corrente), `HKCR`, `HKU`, `HKCC`.
Chiavi di persistenza più abusate dal malware:
- `HKLM\Software\Microsoft\Windows\CurrentVersion\Run` e `RunOnce`
- `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` e `RunOnce`
- `HKLM\System\CurrentControlSet\Services\<ServiceName>`
- `HKLM\Software\Microsoft\Windows NT\CurrentVersion\Winlogon` (`Userinit`, `Shell`)

Altri artefatti forensi Windows critici:
- **Prefetch (`C:\Windows\Prefetch\*.pf`)**: prova che un eseguibile è stato eseguito, con timestamp di ultima esecuzione e contatore di esecuzioni.
- **NTFS Alternate Data Streams (ADS)**: permettono di nascondere dati o payload in un file normale (`legit.txt:hidden.exe`). Anche il `Zone.Identifier` (Mark-of-the-Web, `ZoneId=3` = scaricato da Internet) è un ADS! Verifica da CMD: `dir /R`.
- **Master File Table (`$MFT`)**: registra tutti i file NTFS e i timestamp **MACB** (*Modified, Accessed, Changed, Born*). Tecnica anti-forense: *Timestomping* (rilevabile confrontando `$STANDARD_INFORMATION` con `$FILE_NAME`).

---

## 2. Architettura e Artefatti Forensi Linux

### 2.1 Log e File di Sistema Critici
| Percorso | Contenuto / Utilizzo in Incident Response |
|---|---|
| `/var/log/auth.log` (Debian/Ubuntu) o `/var/log/secure` (RHEL) | Autenticazioni SSH, `sudo`, `su`, `useradd`, tentativi brute-force |
| `/var/log/syslog` o `/var/log/messages` | Messaggi generali di sistema, demoni e kernel |
| `/var/log/audit/audit.log` | Log dettagliati di `auditd` (syscall, esecuzioni `EXECVE`, accessi file) |
| `/etc/passwd` & `/etc/shadow` | Account locali (cerca UID `0` anomali oltre a `root`!) e hash password |
| `/etc/crontab`, `/var/spool/cron/crontabs/*` | Persistenza tramite cron job pianificati |
| `/etc/systemd/system/*.service` | Persistenza tramite unit systemd malevole |
| `~/.ssh/authorized_keys` & `~/.bash_history` | Chiavi SSH backdoor e storico comandi (attenzione a `HISTSIZE=0` o `unset HISTFILE`) |
| `/proc/<PID>/` | File system virtuale in RAM: `exe` (symlink al binario, anche se cancellato da disco: `(deleted)`), `cmdline`, `maps`, `fd/` |

### 2.2 Comandi Linux di Live Triage (CLI Reali)
```bash
# 1. Processi attivi con gerarchia e comando completo
ps auxf

# 2. Trovare processi il cui binario su disco è stato eliminato (fileless / self-deleting malware)
ls -la /proc/*/exe 2>/dev/null | grep "(deleted)"

# 3. Connessioni di rete aperte e processi associati (socket + PID)
ss -tunap

# 4. Verificare account con UID 0 (privilegi root nascosti)
awk -F: '($3 == 0) {print $1}' /etc/passwd

# 5. Trovare file SUID/SGID (vettori di Privilege Escalation)
find / -perm -4000 -type f 2>/dev/null

# 6. Trovare file modificati nelle ultime 24 ore in /tmp o /var/tmp
find /tmp /var/tmp -mtime -1 -ls

# 7. Analisi accessi SSH falliti e riusciti
grep -E "Failed password|Accepted" /var/log/auth.log | tail -n 30
```

---

## 3. Analisi Malware, Sandbox e Cisco Secure Endpoint

### 3.1 Analisi Statica vs Dinamica
| Tipo | Tecniche | Strumenti | Rischi / Limiti |
|---|---|---|---|
| **Statica (Base/Avanzata)** | Hash (`sha256sum`), stringhe (`strings`), header PE/ELF (`readelf`, `pefile`), entropia (rileva packer come UPX), disassembling | `file`, `strings`, `sha256sum`, `YARA`, Ghidra, IDA | Fallisce o rallenta con offuscamento, packing e crittografia |
| **Dinamica (Behavioral)** | Esecuzione controllata in **Sandbox** isolata osservando chiamate API, modifiche file/registro, connessioni C2/DNS | Cisco Secure Malware Analytics (Threat Grid), Cuckoo, Any.Run, Process Monitor | Il malware può usare tecniche *anti-VM / anti-sandbox* (es. `sleep(600)`, controllo MAC VMware, verifica movimento mouse) |

### 3.2 Tipologie di Malware Principali
- **Trojan / RAT (Remote Access Trojan)**: si finge software legittimo per aprire una backdoor remota.
- **Ransomware**: cifra i file (`AES` per i file + `RSA` per la chiave simmetrica) e cancella le Volume Shadow Copies (`vssadmin delete shadows /all /quiet`).
- **Worm**: si propaga autonomamente in rete sfruttando vulnerabilità (es. EternalBlue su SMBv1) senza interazione utente.
- **Rootkit**: opera in user-mode o **kernel-mode (Ring 0)** per nascondere processi, file e socket agli strumenti del sistema operativo.
- **Fileless Malware (Living off the Land - LotL)**: risiede esclusivamente in RAM abusando di strumenti legittimi del SO (*LOLBins*: `powershell.exe`, `certutil.exe`, `bitsadmin.exe`, `wmic.exe`, `mshta.exe`).

### 3.3 Cisco Secure Endpoint (AMP) & Cisco Secure Malware Analytics
- **Cisco Secure Endpoint (ex AMP for Endpoints)**: soluzione EPP/EDR che offre:
  - **File Reputation**: controllo istantaneo dell'hash SHA-256 contro Cisco Talos cloud.
  - **Retrospective Security**: se un file inizialmente giudicato "clean" viene riclassificato come malevolo giorni dopo, Secure Endpoint invia un **Retrospective Alert** e può metterlo automaticamente in quarantena!
  - **Device Trajectory & File Trajectory**: ricostruzione visuale della catena di eventi sull'host (quale processo ha creato il file, da quale IP è arrivato, su quali altri endpoint aziendali si è propagato).
  - **Host Isolation**: isola immediatamente l'endpoint compromesso dalla rete lasciando attivo solo il canale di management con la console EDR.
- **Cisco Secure Malware Analytics (ex Threat Grid)**: sandbox cloud/on-prem integrata con Secure Endpoint, Secure Firewall ed Email Security. Produce uno **Threat Score (0–100)**, elenco di **Behavioral Indicators** (es. *Process Injection*, *Modifies Run Key*, *Connects to Tor*), PCAP della sessione sandbox e IoC esportabili (STIX/TAXII).

> **Trappola d'esame**: La **Retrospective Security** di Cisco Secure Endpoint è una domanda ricorrente! Serve specificamente a rilevare e bonificare *a posteriori* un file che al momento dell'ingresso in rete (Point-in-Time) non aveva ancora una firma malevola nota (zero-day).

### 3.4 Tipi di Attributi degli Artefatti (Host vs Network)
Ricorda come classificare gli attributi durante l'esame:
- **File Attributes**: nome, dimensione, hash (MD5/SHA-1/SHA-256), permessi, timestamp MACB, firma digitale.
- **Process Attributes**: PID, PPID (Parent PID), utente proprietario, path eseguibile, command line, DLL caricate, socket aperti.
- **Memory Attributes**: codice iniettato (`RWX` memory pages), credenziali in chiaro, chiavi di decifratura, rootkit hooks.
- **Registry / Config Attributes**: chiavi Run, servizi, scheduled tasks, modifiche `hosts` file (`C:\Windows\System32\drivers\etc\hosts`).

---

## 4. Tabella Comparativa: Antivirus Tradizionale vs HIPS vs EDR

| Caratteristica | Antivirus Tradizionale | HIPS (Host IPS) | EDR (es. Cisco Secure Endpoint) |
|---|---|---|---|
| **Meccanismo primario** | Firme statiche (hash, byte pattern) | Regole comportamentali / policy syscall | Telemetria continua + comportamentale + Threat Intel + Retrospection |
| **Efficacia su Fileless / Zero-day** | Bassa | Media | **Alta** |
| **Visibilità forense** | Solo alert di blocco | Log di violazione policy | **Completa** (process tree, trajectory, query live OSQuery/Orbital) |
| **Risposta attiva** | Quarantena file | Blocco azione/connessione | Isolamento host, kill processo, raccolta artefatti remoti, retrospection |
