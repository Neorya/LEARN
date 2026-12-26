# 03 — Windows, Linux & macOS Forensics

Questo modulo approfondisce gli artefatti specifici dei sistemi operativi richiesti dall'esame **CHFI v11**: Windows Registry hives, artefatti di esecuzione (Prefetch, Shimcache, Amcache), file LNK, Jump Lists, Event Logs (EVTX), nonché gli artefatti chiave di Linux e macOS.

---

## 1. Windows Registry Forensics

Il **Registro di Windows** è un database gerarchico che memorizza configurazioni di sistema, profili utente, dispositivi USB collegati e tracce di esecuzione. I file fisici su disco sono chiamati **Registry Hives**.

### Posizione e Valore Forense dei Principali Hives

| Hive | Percorso su Disco | Artefatti Forensi Principali |
| :--- | :--- | :--- |
| **`SAM`** | `C:\Windows\System32\config\SAM` | Account locali, RID, ultimo login, conteggio login, gruppi locali. |
| **`SECURITY`** | `C:\Windows\System32\config\SECURITY` | Policy di audit, permessi locali, LSA secrets. |
| **`SOFTWARE`** | `C:\Windows\System32\config\SOFTWARE` | Software installati, chiavi di persistenza (`Run`/`RunOnce`), profili di rete (`NetworkList`). |
| **`SYSTEM`** | `C:\Windows\System32\config\SYSTEM` | Configurazione hardware, fuso orario (`TimeZoneInformation`), dispositivi **USB** (`Enum\USBSTOR`), servizi, **Shimcache** (`AppCompatCache`), nome host. |
| **`NTUSER.DAT`** | `C:\Users\<user>\NTUSER.DAT` | Attività per-utente: `UserAssist` (programmi avviati via GUI, codificati ROT13), `RecentDocs`, `TypedURLs`, `RunMRU`, `MountPoints2`. |
| **`UsrClass.dat`** | `C:\Users\<user>\AppData\Local\Microsoft\Windows\UsrClass.dat` | **Shellbags** (cartelle esplorate dall'utente, anche su dischi esterni o eliminate in seguito). |

> **Trappola d'esame**: Per determinare quale `ControlSet` (`ControlSet001` o `ControlSet002`) era attivo prima dello spegnimento in un'immagine offline di `SYSTEM`, bisogna sempre controllare il valore `Current` sotto `SYSTEM\Select`.

### Tracciamento Dispositivi USB su Windows
1. `SYSTEM\CurrentControlSet\Enum\USBSTOR`: identifica marca, modello e **Serial Number** del dispositivo.
2. `SYSTEM\MountedDevices`: associa il dispositivo alla lettera di unità (`\DosDevices\E:`).
3. `NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\MountPoints2`: collega il GUID del dispositivo allo **specifico utente** che lo ha utilizzato.
4. `C:\Windows\inf\setupapi.dev.log`: registra il timestamp esatto della **prima installazione** del driver USB.

---

## 2. Artefatti di Esecuzione e Attività Utente su Windows

### Confronto tra Artefatti di Esecuzione (Program Execution)

| Artefatto | Percorso | Prova Esecuzione? | Dati Forniti |
| :--- | :--- | :---: | :--- |
| **Prefetch** | `C:\Windows\Prefetch\*.pf` | **Sì** | Nome eseguibile, contatore esecuzioni, fino agli ultimi 8 timestamp di esecuzione, elenco file/DLL caricati nei primi 10 secondi. |
| **Shimcache** (`AppCompatCache`) | `SYSTEM\CurrentControlSet\Control\Session Manager\AppCompatCache` | No (prova esistenza/visibilità) | Percorso file, dimensione, timestamp ultima modifica (`$SI`). Scritto su disco allo spegnimento. |
| **Amcache** | `C:\Windows\AppCompat\Programs\Amcache.hve` | Indiretta | Percorso completo, timestamp, metadati PE e **hash SHA-1** dell'eseguibile. |
| **UserAssist** | `NTUSER.DAT\...\Explorer\UserAssist` | **Sì (solo GUI)** | Programmi avviati tramite Windows Explorer, conteggio esecuzioni e ultimo avvio (nomi in **ROT13**). |
| **SRUM** | `C:\Windows\System32\sru\SRUDB.dat` | **Sì** | Utilizzo CPU, banda di rete e durata di esecuzione per applicazione/utente (storico 30–60 giorni). |

### File LNK, Jump Lists e Recycle Bin
- **LNK (Shortcut Files)** (`%APPDATA%\Microsoft\Windows\Recent\*.lnk`): creati automaticamente quando un utente apre un file. Contengono percorso originale, timestamp del target, **Volume Serial Number** e **MAC address** (nel NetBIOS/Tracker block).
- **Jump Lists** (`%APPDATA%\Microsoft\Windows\Recent\AutomaticDestinations\`): file OLE/Compound contenenti una raccolta di LNK associati a uno specifico `AppID` (es. Excel, Notepad, RDP).
- **Recycle Bin (`C:\$Recycle.Bin\<SID>\`)**: su Windows Vista/7/10/11 ogni file eliminato genera due file:
  - **`$R<6-char>.<ext>`**: il contenuto originale del file.
  - **`$I<6-char>.<ext>`**: i metadati (percorso originale, dimensione, timestamp esatto di eliminazione).

---

## 3. Windows Event Logs (EVTX)

I log di Windows si trovano in `C:\Windows\System32\winevt\Logs\*.evtx`. I canali primari sono `Security.evtx`, `System.evtx`, `Application.evtx`, `Microsoft-Windows-PowerShell%4Operational.evtx` e `Sysmon`.

### Event ID Fondamentali per l'Esame CHFI

| Event ID | Log | Significato Forense |
| :-: | :--- | :--- |
| **4624** | Security | Logon riuscito (verificare **Logon Type**: `2`=Interactive, `3`=Network, `10`=RDP). |
| **4625** | Security | Logon fallito (rilevazione brute-force / password spraying). |
| **4672** | Security | Assegnazione privilegi speciali a nuovo logon (es. `SeDebugPrivilege`). |
| **4688** | Security | Creazione nuovo processo (con command line se abilitata l'audit policy). |
| **4720 / 4726** | Security | Creazione / eliminazione di un account utente locale. |
| **1102** | Security | **Audit Log Cleared** (indicatore primario di anti-forensics). |
| **7045** | System | Installazione di un nuovo servizio Windows (tecnica comune di persistenza). |
| **4104** | PowerShell | *Script Block Logging*: registra il contenuto completo (anche deoffuscato) degli script PowerShell eseguiti. |

```bash
# Parsing di file EVTX su workstation Linux forense (es. con python-evtx o chainsaw)
evtx_dump.py Security.evtx | grep -E "EventID>4624|EventID>1102" -A 15
```

---

## 4. Linux Forensics

Su sistemi Linux, gran parte delle evidenze risiede in file di testo, database binari di logging e pseudo-filesystem live (`/proc`).

### Artefatti Linux Essenziali

| Categoria | Percorso / Comando | Contenuto Forense |
| :--- | :--- | :--- |
| **Log Autenticazione** | `/var/log/auth.log` (Debian/Ubuntu) / `/var/log/secure` (RHEL) | Login SSH, uso di `sudo`, creazioni utenti, tentativi falliti. |
| **Login Binari** | `/var/log/wtmp`, `/var/log/btmp`, `/var/log/lastlog` | Storico login (`last`), login falliti (`lastb`), ultimo login per utente (`lastlog`). |
| **Systemd Journal** | `/var/log/journal/` (`journalctl`) | Log strutturati binari del kernel e dei servizi (`journalctl -u ssh --since "2026-01-01"`). |
| **Shell History** | `~/.bash_history`, `~/.zsh_history` | Comandi eseguiti dall'utente (attenzione a `unset HISTFILE` o `HISTSIZE=0`). |
| **Persistenza** | `/etc/crontab`, `/var/spool/cron/crontabs/`, `/etc/systemd/system/`, `~/.ssh/authorized_keys` | Job pianificati, servizi malevoli, chiavi SSH aggiunte. |
| **Live Triage (`/proc`)** | `/proc/<PID>/exe`, `/proc/<PID>/cmdline`, `/proc/<PID>/maps` | Binario eseguito (anche se eliminato da disco: link marcato `(deleted)`), argomenti, librerie caricate. |

```bash
# Comandi di triage Linux su sistema live o immagine montata in sola lettura
last -f /mnt/evidence/var/log/wtmp -F
lastb -f /mnt/evidence/var/log/btmp -F
journalctl -D /mnt/evidence/var/log/journal --no-pager -p err..emerg

# Ricerca di file modificati nelle ultime 48 ore o con bit SUID anomali
find /mnt/evidence -type f -mtime -2 -ls 2>/dev/null
find /mnt/evidence -perm -4000 -type f 2>/dev/null
```

---

## 5. macOS Forensics

macOS combina fondamenta BSD/Unix con formati proprietari Apple (**Plist**, **SQLite**, **Unified Logs**).

- **Property Lists (`.plist`)**: file XML o binari (`plutil -p file.plist`) che memorizzano configurazioni di sistema e applicazioni.
- **Unified Logging** (`/var/db/diagnostics/`, `/var/db/uuidtext/`): formato binario compresso `.tracev3` interrogabile tramite `log show --predicate '...'`.
- **FSEvents** (`/.fseventsd/`): registri compressi gzip delle modifiche al file system (creazioni, spostamenti, eliminazioni) utili per la ricostruzione della timeline.
- **Persistenza macOS**:
  - `/Library/LaunchDaemons/` (eseguiti come `root` all'avvio)
  - `/Library/LaunchAgents/` e `~/Library/LaunchAgents/` (eseguiti al login utente)
- **Quarantine Events** (`~/Library/Preferences/com.apple.LaunchServices.QuarantineEventsV2`): database SQLite che traccia tutti i file scaricati da Internet (URL sorgente, timestamp, applicazione usata).
- **Spotlight** (`/.Spotlight-V100/`): indice ricco di metadati anche per file successivamente eliminati.

> **Trappola d'esame**: In Windows, la cancellazione del log di sicurezza genera l'Event ID **1102** (in `Security.evtx`), mentre la cancellazione del log di sistema genera l'Event ID **104** (in `System.evtx`). Non confondere i due codici.
