# 03 — System Hacking, Malware & Privilege Escalation (Moduli 06–07)

Questo capitolo approfondisce i meccanismi di accesso ai sistemi, la gestione e protezione delle credenziali su Windows/Active Directory e Linux, le tecniche concettuali di **Privilege Escalation**, la tassonomia del **Malware** e le strategie di difesa e hardening.

---

## 1. Metodologia di System Hacking (Modulo 06)

Il **System Hacking** comprende quattro sotto-fasi fondamentali:
1. **Gaining Access**: Ottenimento dell'accesso iniziale (es. credenziali deboli, vulnerabilità software, configurazioni errate).
2. **Escalating Privileges**: Passaggio da un account a bassi privilegi (`User` / `www-data`) a privilegi amministrativi (`SYSTEM` / `Administrator` / `root`).
3. **Maintaining Access & Lateral Movement**: Comprensione dei meccanismi di persistenza (servizi, task pianificati, chiavi di avvio) e movimento tra host nella stessa rete per progettarne la rilevazione.
4. **Covering Tracks & Forensics**: Analisi di come i log (Event Viewer, `/var/log`, NTFS Alternate Data Streams) vengono manipolati e come proteggerli tramite log forwarding centralizzato (SIEM).

---

## 2. Autenticazione, Hashing e Protezione delle Credenziali

### 2.1 Architettura delle Credenziali Windows vs Linux
| Caratteristica | Windows (Locale & AD) | Linux |
| :--- | :--- | :--- |
| **Archivio Hash** | `C:\Windows\System32\config\SAM` (protetto da `SYSTEM` key) e `NTDS.dit` su Domain Controller | `/etc/shadow` (leggibile solo da `root`), utenti in `/etc/passwd` |
| **Processo in Memoria** | **LSASS** (`lsass.exe` — Local Security Authority Subsystem Service) | PAM (`pam_unix`, `sssd`) |
| **Algoritmi Hash** | **NTLM** (MD4 su UTF-16LE, senza salt) — LM obsoleto; Kerberos (AES-256/RC4) | `$6$` (SHA-512 crypt), `$y$` (**yescrypt**), `$2b$` (bcrypt) — tutti **con salt** |
| **Protezione Moderna** | **Credential Guard** (VBS), LSA Protection (`RunAsPPL`), Tiering AD | Permessi `0640`/`0000` su `/etc/shadow`, MFA PAM, SSH key-only |

### 2.2 Categorie di Attacchi alle Password (Concettuali)
- **Non-Electronic**: Shoulder surfing, social engineering, dumpster diving.
- **Active Online**: Password spraying (pochi tentativi su molti account per evitare lockout), brute force, dictionary attack, credential stuffing (riuso di credenziali da breach esterni).
- **Passive Online**: Wire sniffing di protocolli in chiaro (Telnet, FTP, HTTP), MITM, replay.
- **Offline**: Analisi di hash estratti tramite dizionari/regole (es. audit password con `hashcat` o `john` su hash autorizzati) o **Rainbow Tables** (tabelle precalcolate di catene di hash, neutralizzate dal **Salting**).

> **Trappola d'esame**: **Password Spraying** testa **una sola password comune su moltissimi account** (es. `Estate2026!` su 500 utenti) proprio per evitare di far scattare la soglia di **Account Lockout** su un singolo utente. Il **Credential Stuffing** invece usa coppie `email:password` già trafugate da altri siti sfruttando il riutilizzo delle password.

---

## 3. Concetti Chiave di Active Directory e Post-Accesso

In CEH v13 (e soprattutto nel CEH Practical) è essenziale comprendere l'architettura di **Kerberos** e dei protocolli Windows per riconoscere e mitigare gli abusi più diffusi.

### 3.1 Flusso Kerberos Semplificato
```text
 [ Client ] --(1) AS-REQ (Auth)----------> [ KDC: AS (Domain Controller) ]
 [ Client ] <--(2) AS-REP (TGT)----------- [ KDC: AS ]
 [ Client ] --(3) TGS-REQ (TGT + SPN)----> [ KDC: TGS ]
 [ Client ] <--(4) TGS-REP (Service Tkt)-- [ KDC: TGS ]
 [ Client ] --(5) AP-REQ (Service Tkt)---> [ Application / File Server ]
```

### 3.2 Tecniche Concettuali d'Esame e Contromisure
| Tecnica (Concetto) | Meccanismo Architetturale | Contromisura Principale |
| :--- | :--- | :--- |
| **Pass-the-Hash (PtH)** | In NTLM l'autenticazione accetta l'hash NT dell'utente senza richiedere la password in chiaro. | Disabilitare NTLM dove possibile, usare **LAPS** (password admin locali univoche), Windows Defender **Credential Guard**, gruppo *Protected Users*. |
| **Pass-the-Ticket (PtT)** | Riutilizzo di un ticket Kerberos (TGT o TGS) valido ottenuto dalla memoria di una sessione compromessa. | Ridurre la durata dei ticket Kerberos, **Credential Guard**, segmentazione amministrativa (Tier 0/1/2), monitoraggio EDR su LSASS. |
| **Kerberoasting** | Qualsiasi utente autenticato di dominio può richiedere un ticket **TGS** per un account di servizio con **SPN** (Service Principal Name); il ticket è cifrato con l'hash dell'account di servizio e analizzabile offline se la password è debole. | Usare **gMSA** (Group Managed Service Accounts) con password lunghe e ruotate automaticamente, imporre cifratura **AES-256** invece di RC4 (`RC4-HMAC`). |
| **AS-REP Roasting** | Sfrutta account configurati con `Do not require Kerberos preauthentication`: il KDC restituisce materiale cifrato senza verificare prima l'identità. | Abilitare sempre **Kerberos Pre-Authentication** su tutti gli account utente e monitorare modifiche all'attributo `userAccountControl`. |
| **Credential Dumping (es. Mimikatz concettuale)** | Lettura della memoria del processo `lsass.exe` o dei file SAM/NTDS per estrarre hash o ticket Kerberos. | Abilitare **LSA Protection (`RunAsPPL`)**, **Credential Guard**, rimuovere `SeDebugPrivilege` agli utenti non necessari, disabilitare WDigest (`UseLogonCredential=0`). |
| **Golden / Silver Ticket** | Forgiatura concettuale di un TGT (usando l'hash dell'account `krbtgt` — Golden) o di un TGS (usando l'hash di un singolo servizio — Silver). | Proteggere rigorosamente i Domain Controller (Tier 0); in caso di compromissione resettare la password di `krbtgt` **due volte** a distanza di almeno 10 ore. |

> **Trappola d'esame**: Per invalidare un **Golden Ticket** occorre cambiare la password dell'account `krbtgt` **DUE volte** (perché Active Directory conserva sia la password corrente sia la precedente per la validazione dei ticket in transito).

---

## 4. Privilege Escalation (Windows & Linux)

La **Privilege Escalation** si divide in:
- **Verticale**: Da utente standard a `root` / `SYSTEM`.
- **Orizzontale**: Da un utente standard A a un altro utente standard B con accesso a dati differenti.

### 4.1 Vettori Comuni e Verifiche Difensive su Linux
Un auditor verifica le configurazioni di sistema per individuare debolezze che consentono l'escalation locale:

```bash
# 1. Verificare privilegi sudo assegnati all'utente corrente (audit principio minimo privilegio)
sudo -l

# 2. Individuare binari con bit SUID/SGID attivi (eseguono con i permessi del proprietario)
find / -perm -4000 -type f 2>/dev/null

# 3. Controllare permessi su cron job e script pianificati
ls -la /etc/crontab /etc/cron.d/ /var/spool/cron/crontabs/ 2>/dev/null

# 4. Verificare capabilities Linux assegnate ai binari (es. cap_setuid)
getcap -r / 2>/dev/null

# 5. Verificare versione del kernel e patch level
uname -a && cat /etc/os-release
```

### 4.2 Vettori Comuni e Verifiche Difensive su Windows
- **Unquoted Service Paths**: Servizi configurati con percorsi contenenti spazi non racchiusi tra virgolette (es. `C:\Program Files\My App\service.exe`) insieme a permessi di scrittura su directory intermedie.
- **Weak Service Permissions**: Servizi modificabili da utenti non privilegiati (es. `Authenticated Users` con permesso `SERVICE_CHANGE_CONFIG`).
- **AlwaysInstallElevated**: Policy di registro (`HKLM` e `HKCU`) che consente ai pacchetti `.msi` di installarsi con privilegi `SYSTEM` — deve essere disabilitata.
- **Token Impersonation (`SeImpersonatePrivilege`)**: Privilegio spesso concesso ad account di servizio (IIS/SQL); va limitato strettamente agli account indispensabili.
- **Hardening**: Applicare *Principle of Least Privilege*, UAC al livello massimo, AppLocker / Windows Defender Application Control (WDAC) e patch management costante.

---

## 5. Malware Threats (Modulo 07)

Il Modulo 07 classifica le famiglie di malware, le loro fasi di infezione e le metodologie di **Malware Analysis** (statica e dinamica).

### 5.1 Tassonomia delle Principali Categorie
| Categoria | Caratteristica Distintiva |
| :--- | :--- |
| **Virus** | Richiede un file host e l'intervento dell'utente per replicarsi e diffondersi. |
| **Worm** | Autonomo: si propaga automaticamente sulla rete sfruttando vulnerabilità o share senza file host. |
| **Trojan (RAT)** | Si camuffa da software legittimo; non si autoreplica ma apre accesso remoto non autorizzato. |
| **Rootkit** | Nasconde la presenza di processi, file o connessioni operando in *User-Mode* (API hooking) o *Kernel-Mode* (driver/DKOM). |
| **Ransomware** | Cifra dati o blocca sistemi richiedendo un riscatto (spesso con doppia estorsione: cifratura + minaccia di pubblicazione). |
| **Fileless Malware** | Risiede esclusivamente in RAM sfruttando strumenti legittimi di sistema (*Living off the Land* — PowerShell, WMI, registro). |
| **Logic Bomb** | Codice dormiente che si attiva solo al verificarsi di una condizione specifica (data, rimozione account). |
| **Botnet / C2** | Rete di sistemi compromessi coordinati da un'infrastruttura di Command & Control (es. per DDoS o spam). |

### 5.2 Analisi Statica vs Dinamica del Malware
| Metodo | Descrizione | Strumenti Tipici |
| :--- | :--- | :--- |
| **Static Analysis (Basic/Advanced)** | Esame del campione **senza eseguirlo**: hash crittografici, stringhe, header PE/ELF, import table, entropia (rilevamento packer come UPX), disassemblaggio. | `sha256sum`, `strings`, `file`, PEStudio, Ghidra, IDA |
| **Dynamic Analysis (Behavioral)** | Esecuzione controllata in **sandbox isolata** (snapshot VM, rete simulata) osservando modifiche a file system, registro, processi e traffico DNS/HTTP. | Process Monitor (Procmon), Process Explorer, Regshot, Wireshark, INetSim |

### 5.3 Alternate Data Streams (NTFS ADS) e Steganografia
- **NTFS ADS**: Funzionalità legittima del file system NTFS che associa metadati secondari a un file (es. `Zone.Identifier` per file scaricati da Internet). Può essere ispezionata su Windows con `dir /R` o PowerShell `Get-Item -Path file.txt -Stream *`.
- **Steganografia**: Occultamento di dati all'interno di file multimediali (immagini PNG/BMP tramite tecnica **LSB — Least Significant Bit**, audio, video). La tecnica per rilevarla è la **Steganalysis** (analisi statistica e dell'istogramma).

---

## 6. Riepilogo Difensivo (System Hardening)
- **Centralizzazione Log**: Inoltrare Event Log Windows (Security, Sysmon) e syslog Linux verso un SIEM immutabile per vanificare tentativi di cancellazione locale.
- **Difesa in Profondità**: Combinare EDR comportamentale, MFA resistente al phishing (FIDO2), segmentazione di rete e backup offline/immutabili (regola 3-2-1-1-0).
