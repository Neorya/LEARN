# Deep Dive Tecnico — Analisi Log, Regex, YARA, Sigma e KQL/SPL

Questo capitolo trasversale è **decisivo** per superare **CompTIA CySA+ (CS0-003)**, in particolare per i **PBQ (Performance-Based Questions)** e le domande basate su scenari reali di analisi log, detection engineering e triage.

---

## 5.1 Analisi dei Log Critici: Web, Windows, Sysmon, Linux e Firewall

### 1. Log Web Server (Apache / Nginx Combined Log Format)
Formato standard:
```text
198.51.100.77 - - [03/Dec/2026:14:22:10 +0000] "GET /search.php?q=1'+UNION+SELECT+username,password+FROM+users-- HTTP/1.1" 200 4812 "-" "sqlmap/1.8.2"
```
**Campi da leggere immediatamente all'esame**:
- **IP sorgente**: `198.51.100.77`
- **Metodo & URI**: `GET /search.php?q=...` -> Riconoscimento immediato di **SQL Injection** (`UNION SELECT`, `' OR 1=1--`, `%27` = `'`, `%20` = spazio).
- **Status Code HTTP**:
  - `200 OK`: Richiesta riuscita (se associata a payload SQLi/LFI o webshell, indica probabile **sfruttamento riuscito**!).
  - `301/302`: Redirect.
  - `401 Unauthorized` / `403 Forbidden`: Autenticazione fallita / accesso negato (molti `401` rapidi = brute-force/credential stuffing).
  - `404 Not Found`: Molti `404` rapidi su path diversi (`/admin`, `/backup.zip`, `/.env`) = **directory enumeration / fuzzing** (Gobuster, Nikto, Dirb).
  - `500 Internal Server Error`: Spesso generato durante tentativi di SQLi o exploit che causano eccezioni lato server.
- **Bytes Sent** (`4812`): Una risposta `200` insolitamente grande rispetto alla baseline di una pagina di errore segnala estrazione di dati.
- **User-Agent**: `sqlmap/1.8.2`, `Nikto`, `Nmap Scripting Engine`, `curl/`, o stringhe vuote `"-"` indicano tool automatizzati.

### 2. Windows Security & Sysmon Event IDs Fondamentali

| Sorgente | Event ID | Descrizione | Cosa Cercare (Indicatori di Attacco) |
| :--- | :---: | :--- | :--- |
| **Security** | `4624` | Successful Logon | `Logon Type 3` (Network/SMB), `10` (RDP), `2` (Interactive). Logon in orari anomali o da IP esterni. |
| **Security** | `4625` | Failed Logon | Picchi rapidi su un utente (Brute Force) o 1-2 tentativi su molti utenti (Password Spraying). |
| **Security** | `4672` | Special Privileges Assigned | Assegnazione privilegi `SeDebugPrivilege` / Admin al logon. |
| **Security** | `4688` | Process Creation | Esecuzione di `powershell.exe -enc`, `cmd.exe`, `whoami`, `net user` (abilitare Command Line Logging). |
| **Security** | `4720` / `4732` | Account Created / Added to Local Group | Creazione backdoor account e aggiunta al gruppo `Administrators`. |
| **System** | `7045` | New Service Installed | Installazione di servizi malevoli o tool di movimento laterale (es. `PSEXESVC`). |
| **PowerShell** | `4104` | Script Block Logging | Registra lo script PowerShell **de-offuscato** prima dell'esecuzione. |
| **Sysmon** | `1` | Process Creation | ParentImage vs Image, CommandLine completa, Hash SHA-256 del binario. |
| **Sysmon** | `3` | Network Connection | Processo che apre connessioni in uscita (es. `notepad.exe` o `powershell.exe` verso IP esterno). |
| **Sysmon** | `11` | FileCreate | Creazione di eseguibili/script in `C:\Users\Public\`, `%TEMP%`, o cartelle webroot (`inetpub\wwwroot`). |
| **Sysmon** | `13` | RegistryEvent (Value Set) | Modifica di chiavi `Run`/`RunOnce` per persistenza. |
| **Sysmon** | `22` | DNSEvent | Query DNS correlate direttamente al processo (`Image`) che le ha generate. |

### 3. Log Linux Essenziali (`/var/log/auth.log`, `/var/log/secure`, `auditd`)
```bash
# Individuare brute-force SSH e IP top attaccanti
grep "Failed password" /var/log/auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn | head -n 10

# Verificare login SSH riusciti da IP esterni dopo molti fallimenti
grep "Accepted " /var/log/auth.log

# Cercare esecuzioni sudo sospette o aggiunta utenti
grep -E "sudo:|useradd|usermod" /var/log/auth.log
```

---

## 5.2 Regular Expressions (Regex) per Threat Hunting e Parsing

Le Regex (PCRE/ERE) vengono usate nei SIEM, in `grep -E`, in Snort/Suricata e negli script di parsing per estrarre IoC o filtrare log.

| Metacarattere | Significato | Esempio Pratico |
| :--- | :--- | :--- |
| `^` / `$` | Inizio / Fine riga | `^Failed` (riga inizia con `Failed`) |
| `.` | Qualsiasi singolo carattere (eccetto newline) | `c.d` corrisponde a `cmd`, `c1d` |
| `*` / `+` / `?` | 0 o più / 1 o più / 0 o 1 occorrenza | `[0-9]+` (una o più cifre) |
| `{n,m}` | Da `n` a `m` ripetizioni | `[a-fA-F0-9]{64}` (hash **SHA-256** esatto) |
| `\d` / `\w` / `\s` | Cifra / Alfanumerico+`_` / Spazio | `\d{1,3}(\.\d{1,3}){3}` (pattern IPv4) |
| `(a\|b)` | Alternanza (OR) | `(UNION\|SELECT\|DROP)` |
| `\.` | Escape del punto letterale | `192\.168\.1\.10` |

### Esempi Pratici con `grep -Eo`
```bash
# Estrarre tutti gli indirizzi IPv4 da un file di log
grep -Eo '([0-9]{1,3}\.){3}[0-9]{1,3}' /var/log/nginx/access.log | sort -u

# Cercare tentativi di SQL Injection o Directory Traversal nei log web
grep -Ei "(union(\+|%20)select|(\.\./|\.\.%2f){2,}|/etc/passwd)" /var/log/nginx/access.log

# Individuare comandi PowerShell codificati (-enc / -EncodedCommand)
grep -Ei "powershell(\.exe)?.*-(e|en|enc|encodedcommand)\s+[A-Za-z0-9+/=]{20,}" sysmon.log
```

---

## 5.3 Regole YARA (Analisi Malware & Identificazione File)

**YARA** è lo standard per classificare e identificare file malevoli (binari, script, memory dump) combinando stringhe di testo, pattern esadecimali e condizioni logiche.

```yara
rule Detect_Suspicious_Webshell_PHP
{
    meta:
        author = "SOC Detection Team"
        description = "Rileva pattern tipici di webshell PHP con esecuzione comandi"
        severity = "high"
        mitre_attack = "T1505.003"

    strings:
        $php_tag = "<?php" nocase
        $exec1   = "system(" nocase
        $exec2   = "shell_exec(" nocase
        $exec3   = "passthru(" nocase
        $eval_b64 = /eval\s*\(\s*base64_decode\s*\(/ nocase
        $magic_hex = { 3C 3F 70 68 70 }

    condition:
        filesize < 500KB and
        ($php_tag or $magic_hex at 0) and
        (any of ($exec*) or $eval_b64)
}
```
**Struttura chiave da ricordare**: `meta` (descrittiva, non influisce sul match), `strings` (testo `"..."`, hex `{ AA BB ?? CC }`, regex `/.../`), `condition` (espressione booleana: `all of them`, `2 of ($s*)`, `filesize < 1MB`, `uint16(0) == 0x5A4D` per eseguibili Windows PE `MZ`).

```bash
# Esecuzione scansione YARA ricorsiva su una directory web
yara -r webshell_rules.yar /var/www/html/
```

---

## 5.4 Regole Sigma (Detection Agnostica per SIEM)

**Sigma** sta ai file di log come YARA sta ai file binari e Snort/Suricata sta al traffico di rete. È un formato **YAML vendor-agnostic** convertibile automaticamente (`sigma-cli` / `pySigma`) in query Splunk SPL, Microsoft Sentinel KQL, Elastic EQL/Lucene, QRadar AQL.

```yaml
title: Suspicious PowerShell Encoded Command Execution
id: 9b2f1c7a-4e82-4a6b-9f11-8c3e12a0f441
status: stable
description: Rileva l'esecuzione di PowerShell con flag di offuscamento Base64 e finestra nascosta.
logsource:
    category: process_creation
    product: windows
detection:
    selection_img:
        Image|endswith:
            - '\powershell.exe'
            - '\pwsh.exe'
    selection_cli:
        CommandLine|contains:
            - ' -enc '
            - ' -EncodedCommand '
            - ' -w hidden'
    filter_legit:
        ParentImage|endswith: '\SCCMClient.exe'
    condition: selection_img and selection_cli and not filter_legit
falsepositives:
    - Script amministrativi legacy lanciati da tool di deployment
level: high
tags:
    - attack.execution
    - attack.defense_evasion
```

---

## 5.5 Query SIEM a Confronto: Splunk SPL vs Microsoft Sentinel KQL

| Operazione | Splunk **SPL** | Microsoft Sentinel / Defender **KQL** |
| :--- | :--- | :--- |
| **Selezione sorgente & filtro** | `index=win_sec EventCode=4625` | `SecurityEvent \| where EventID == 4625` |
| **Filtro temporale** | `earliest=-24h latest=now` | `\| where TimeGenerated > ago(24h)` |
| **Aggregazione / Conteggio** | `\| stats count by src_ip, user` | `\| summarize FailedCount=count() by IpAddress, Account` |
| **Filtro su aggregato** | `\| where count > 10` | `\| where FailedCount > 10` |
| **Ordinamento & Limite** | `\| sort -count \| head 10` | `\| top 10 by FailedCount desc` |
| **Proiezione colonne** | `\| table _time, src_ip, user, count` | `\| project TimeGenerated, IpAddress, Account, FailedCount` |

### Esempio Reale — Rilevamento Password Spraying

**Splunk SPL**:
```spl
index=windows sourcetype=WinEventLog:Security EventCode=4625 earliest=-15m
| stats dc(TargetUserName) as unique_users, count as total_fails by IpAddress
| where unique_users >= 10 AND total_fails >= 15
| sort -unique_users
```

**Microsoft Sentinel KQL**:
```kql
SecurityEvent
| where TimeGenerated > ago(15m)
| where EventID == 4625
| summarize UniqueUsers = dcount(TargetUserName), TotalFails = count() by IpAddress
| where UniqueUsers >= 10 and TotalFails >= 15
| sort by UniqueUsers desc
```

> **Trappola d'esame**: Nota la differenza tra **Brute Force** (molti tentativi falliti su **1 singolo account** -> `count` alto, `dcount(user) == 1`) e **Password Spraying** (pochi tentativi per account su **molti account diversi** per evitare il lockout -> `dcount(user)` alto con poche password comuni). Saper distinguere i due pattern nei log o nelle query SPL/KQL è un classico di CySA+ CS0-003!
