# Modulo 03 — Hardening Sistemi Windows/Linux ICS & Controllori

Questo modulo approfondisce la messa in sicurezza degli endpoint e dei controllori industriali: **Engineering Workstations (EWS)**, **HMI**, **Historian**, sistemi **Windows/Linux OT**, **PLC/RTU**, gestione controllata delle patch e **Application Allowlisting**.

---

## 1. Principi di Hardening in Ambiente OT

L'hardening in OT segue il principio del **Least Functionality** (rimuovere servizi, porte e software non necessari), ma deve sempre rispettare i vincoli di **supporto del vendor** e **determinismo del processo**.

### Asset Critici e Profilo di Rischio
1. **Engineering Workstation (EWS)**:
   - Contiene i software di programmazione (es. TIA Portal, Studio 5000), i file di progetto PLC e spesso credenziali amministrative.
   - **Hardening prioritario**: isolamento di rete (accesso solo via VLAN dedicata o fisicamente disconnessa quando non in uso), nessuna navigazione Internet/email, blocco porte USB (tranne media sanitizzati), MFA locale/di dominio OT, Application Allowlisting.
2. **Human-Machine Interface (HMI)**:
   - Spesso opera in modalità **Kiosk** (auto-login con account operatore a privilegi minimi).
   - **Hardening prioritario**: disabilitare combinazioni di uscita dal kiosk (`Ctrl+Alt+Del`, `Alt+Tab`, `Win+R`), bloccare accesso a PowerShell/CMD/Explorer per l'account operatore, disabilitare autorun USB, limitare comunicazioni di rete ai soli PLC di competenza.
3. **Data Historian**:
   - Ponte tipico tra Livello 3 e Livello 4.
   - **Hardening prioritario**: architettura **Tiered Historian** (Historian primario in Livello 3 che spinge i dati a un Historian Mirror nella IDMZ Livello 3.5; gli utenti IT interrogano solo il Mirror).

---

## 2. Hardening Sistemi Windows ICS

Molti HMI, EWS e server SCADA girano su Windows (inclusi sistemi legacy). I controlli chiave verificati in GICSP includono:

### 2.1 Application Allowlisting (Whitelisting) vs Antivirus Tradizionale
In ambiente OT, gli applicativi installati su HMI ed EWS cambiano raramente (**ambiente statico**). Per questo l'**Application Allowlisting** è generalmente superiore all'antivirus basato su firme:

| Criterio | Antivirus Tradizionale (Denylist) | Application Allowlisting (Allowlist) |
| :--- | :--- | :--- |
| **Logica** | Blocca il malware noto tramite firme | Consente **solo** eseguibili/script esplicitamente autorizzati (hash, firma digitale, percorso) |
| **Aggiornamenti** | Richiede aggiornamenti firme quotidiani (difficile in OT air-gapped) | Richiede aggiornamenti solo quando cambia il software autorizzato |
| **Impatto CPU / I/O** | Scansioni in tempo reale possono introdurre latenze su HMI/SCADA | Overhead minimo e prevedibile |
| **Protezione Zero-Day** | Bassa senza cloud/euristica invasiva | **Alta**: impedisce l'esecuzione di binari sconosciuti |
| **Strumenti Tipici** | Defender (configurato con esclusioni vendor) | **Windows AppLocker**, **WDAC (Windows Defender Application Control)**, Trellix Application Control |

### 2.2 Controlli Operativi Windows (PowerShell / GPO)
```powershell
# 1. Verificare i servizi attivi non necessari (es. Spooler, RemoteRegistry, WinRM se non usato)
Get-Service | Where-Object {$_.Status -eq 'Running'} | Select-Object Name, DisplayName

# 2. Disabilitare SMBv1 (vettore critico di propagazione laterale in OT)
Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force

# 3. Verificare la configurazione corrente delle policy AppLocker
Get-AppLockerPolicy -Effective -Xml

# 4. Abilitare PowerShell Script Block Logging (Event ID 4104) via registro per audit OT
# HKLM\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging -> EnableScriptBlockLogging = 1
```

> **Trappola d'esame**: Prima di attivare un antivirus o una policy di allowlisting in modalità **Enforce** su un server SCADA/HMI in produzione, è obbligatorio eseguirlo in modalità **Audit-Only** durante un ciclo operativo completo (e consultare le esclusioni ufficiali del vendor ICS) per evitare che file di database real-time o processi HMI vengano bloccati o messi in quarantena.

---

## 3. Hardening Sistemi Linux ICS (Gateway, RTU Linux-based, Server SCADA)

Molti gateway industriali, server SCADA moderni e RTU utilizzano Linux (RHEL, Debian, Ubuntu, Yocto embedded).

### Controlli Fondamentali su Linux OT
1. **Minimizzazione dei servizi e porte in ascolto**:
   ```bash
   # Elenco porte aperte e processi associati
   ss -tulpn

   # Disabilitare servizi non necessari (es. avahi-daemon, cups, telnet)
   sudo systemctl disable --now avahi-daemon cups
   ```
2. **Hardening SSH (`/etc/ssh/sshd_config`)**:
   ```text
   PermitRootLogin no
   PasswordAuthentication no
   PubkeyAuthentication yes
   AllowUsers otadmin@10.35.0.10
   MaxAuthTries 3
   ClientAliveInterval 300
   ClientAliveCountMax 0
   ```
3. **Hardening Kernel (`sysctl`)** in `/etc/sysctl.d/99-ot-hardening.conf`:
   ```ini
   # Disabilitare IP forwarding se l'host non è un router
   net.ipv4.ip_forward = 0
   # Ignorare ICMP redirects
   net.ipv4.conf.all.accept_redirects = 0
   net.ipv4.conf.all.send_redirects = 0
   # Protezione SYN flood
   net.ipv4.tcp_syncookies = 1
   # Protezione ASLR
   kernel.randomize_va_space = 2
   ```
4. **Application Allowlisting su Linux**: utilizzo di **fapolicyd** (File Access Policy Daemon) o **IMA/EVM** (Integrity Measurement Architecture) per consentire l'esecuzione solo di binari firmati o presenti nel database RPM/dpkg verificato.
5. **Auditd per tracciare modifiche critiche**:
   ```bash
   # Monitorare modifiche ai file di configurazione critici e autenticazione
   sudo auditctl -w /etc/ssh/sshd_config -p wa -k ot_ssh_config
   sudo auditctl -w /opt/ics/config/ -p wa -k ot_ics_config
   ```

---

## 4. Hardening dei Controllori (PLC / RTU / IED)

I PLC e gli RTU hanno risorse limitate e spesso mancano di controlli di sicurezza moderni; l'hardening combina **controlli fisici, configurazione e controlli compensativi**.

### Checklist di Hardening PLC/RTU
- **Selettore Fisico a Chiave (Key Switch)**: molti PLC (es. Rockwell ControlLogix) dispongono di una chiave fisica a 3 posizioni:
  - `RUN`: esegue la logica; **blocca** modifiche remote a logica e firmware (posizione raccomandata in esercizio normale!).
  - `REM` (Remote): consente modifiche e cambi di stato via rete (pericoloso se lasciato permanentemente in produzione).
  - `PROG`: arresta il processo per consentire la programmazione.
- **Disabilitazione servizi inutilizzati**: spegnere server web integrati (HTTP/80), FTP (21), Telnet (23), SNMP v1/v2c se non strettamente indispensabili.
- **Cambio credenziali di default e livelli di protezione**: impostare password di protezione lettura/scrittura del progetto PLC (es. Siemens Protection Levels) ove supportato.
- **Integrità del Firmware**: scaricare firmware solo da portali ufficiali del vendor verificando sempre l'hash crittografico (`sha256sum`) prima dell'installazione offline.
- **Chiusura porte fisiche**: utilizzare blocchi fisici (RJ45 port blockers, USB port locks) e disabilitare le porte switch non utilizzate (`shutdown` + VLAN parcheggio).

> **Trappola d'esame**: Lasciare il selettore a chiave di un PLC in posizione **REM (Remote)** in esercizio normale permette a chiunque raggiunga il PLC in rete (es. tramite una EWS compromessa) di modificare la logica ladder o fermare il controllore. In produzione normale, la chiave deve rimanere in posizione **RUN** (e rimossa fisicamente).

---

## 5. Gestione delle Patch in Ambiente OT

Il patching automatico (es. WSUS con riavvio automatico) è **inaccettabile** in OT perché un riavvio improvviso o una regressione software può fermare l'impianto o compromettere il controllo.

### Ciclo di Vita del Patch Management OT
1. **Inventario e Monitoraggio Advisory**: tracciare versioni OS/firmware e monitorare bollettini vendor e **CISA ICS-CERT Advisories**.
2. **Valutazione del Rischio e Applicabilità**: verificare se la vulnerabilità è realmente sfruttabile nel contesto segmentato dell'impianto.
3. **Approvazione del Vendor ICS**: confermare che la patch OS non invalidi la certificazione o il supporto del software SCADA/HMI.
4. **Test in Ambiente di Staging / Laboratorio (FAT/SAT)**: testare la patch su una replica dell'impianto per verificare assenza di regressioni.
5. **Backup Verificato Pre-Patch**: eseguire backup completo di configurazioni, immagini disco e progetti PLC prima dell'intervento.
6. **Applicazione in Finestra di Manutenzione Programmata**: installare tramite server di staging nella IDMZ durante un fermo pianificato (turnaround).
7. **Controlli Compensativi (se non patchabile)**: quando un sistema legacy non può essere patchato, applicare **Virtual Patching** (regole firewall/DPI), segmentazione stretta, allowlisting e monitoraggio passivo continuo.

```text
[Advisory CISA/Vendor] -> [Verifica Vendor ICS] -> [Test in Staging]
                                                          |
   +--- (Se NON patchabile) ---> [Controlli Compensativi] | (Se OK)
   |                                                      v
   |                               [Backup Offline] -> [Maintenance Window]
   v                                                      |
[Monitoraggio Passivo + Segmentazione] <------------------+
```

> **Trappola d'esame**: Alla domanda "Un PLC critico presenta una vulnerabilità nota, ma la prossima finestra di manutenzione è tra 6 mesi. Cosa devi fare subito?", la risposta corretta non è "patchare subito" né "ignorare", bensì **implementare controlli compensativi** (segmentazione di rete, restrizione ACL, monitoraggio passivo mirato) e pianificare la patch nella finestra di manutenzione approvata.
