# Dominio 3 — Incident Response and Management (20%)

Il Dominio 3 vale il **20%** dell'esame **CompTIA CySA+ (CS0-003)**. Valuta la padronanza del ciclo di vita della gestione degli incidenti secondo **NIST SP 800-61**, le strategie di contenimento, eradicazione e ripristino, le procedure di digital forensics e il triage operativo su pacchetti di rete, log di sistema e memoria volatile.

---

## 3.1 Ciclo di Vita Incident Response (NIST SP 800-61 vs SANS PICERL)

```
  ┌─────────────────┐     ┌────────────────────────────────────────┐     ┌─────────────────────────┐
  │ 1. Preparation  │────►│ 2. Detection & Analysis                │────►│ 3. Containment,         │
  │ (Tool, Policy,  │     │    (Triage, Scoping, IoC, Validation)  │     │    Eradication &        │
  │  Training, IRP) │     │               ▲                        │     │    Recovery             │
  └─────────────────┘     │               │ (Loop iterativo)       │     └───────────┬─────────────┘
          ▲               └───────────────┴────────────────────────┘                 │
          │                                                                          ▼
          │               ┌──────────────────────────────────────────────────────────┘
          └───────────────│ 4. Post-Incident Activity (Lessons Learned, Root Cause,
                          │    Aggiornamento Playbook/Detection, Report Finale)
                          └───────────────────────────────────────────────────────────
```

### Dettaglio delle 4 Fasi NIST SP 800-61

| Fase NIST SP 800-61 | Attività Chiave | Errori Comuni all'Esame |
| :--- | :--- | :--- |
| **1. Preparation** | Creazione CSIRT, Incident Response Plan (IRP), Playbook, Jump Bag forense, contatti legali/PR, Tabletop Exercises, backup offline, centralizzazione log e sincronizzazione NTP. | Pensare che i backup o i tabletop exercise facciano parte del Recovery anziché della Preparation. |
| **2. Detection & Analysis** | Monitoraggio alert SIEM/EDR, validazione (vero vs falso positivo), determinazione dello **scope** (quali host/account sono coinvolti), classificazione della severità, raccolta iniziale di evidenze e documentazione timeline. | Passare all'eradicazione prima di aver mappato l'intero scope dell'incidente. |
| **3. Containment, Eradication & Recovery** | **Containment**: Limitare il danno (isolamento EDR, VLAN quarantena, disabilitazione account). **Eradication**: Rimuovere la causa radice (malware, persistenza, backdoor, patching vulnerabilità). **Recovery**: Ripristino da backup puliti/golden image, monitoraggio rafforzato post-ripristino. | Spegnere subito il server compromesso perdendo la RAM (evidenze volatili) o rimetterlo in produzione senza aver chiuso la vulnerabilità iniziale. |
| **4. Post-Incident Activity** | Riunione **Lessons Learned** (entro 1–2 settimane), Root Cause Analysis (RCA), aggiornamento regole SIEM/EDR/WAF, calcolo metriche (MTTD/MTTR), archiviazione evidenze secondo retention. | Trasformare il Lessons Learned in un processo di ricerca del colpevole (*blameless post-mortem*). |

---

## 3.2 Strategie di Containment: Short-Term vs Long-Term

- **Short-Term Containment (Immediato)**:
  - Isolamento logico dell'endpoint tramite **EDR Network Containment** (mantiene attivo il canale di gestione verso la console EDR ma blocca tutto il resto del traffico).
  - Spostamento della porta switch in una **VLAN di quarantena / Sinkhole**.
  - Revoca sessioni attive (OAuth/Kerberos TGT), disabilitazione account compromessi, blocco IP/domini C2 su firewall/proxy.
- **Long-Term Containment (Temporaneo ma stabile)**:
  - Applicazione di patch d'emergenza o regole WAF temporanee sui sistemi di produzione per consentire la continuità operativa mentre si ricostruiscono i sistemi puliti in parallelo.
  - Monitoraggio stretto dei sistemi adiacenti per verificare che l'attaccante non abbia un canale secondario.

> **Trappola d'esame**: Se un host compromesso mostra segni di malware in memoria (fileless) o se è richiesta un'indagine forense legale, **NON staccare la corrente (power off)**! Usa l'isolamento di rete (EDR isolate o scollegamento cavo Ethernet) per preservare la RAM e acquisire il memory dump prima di qualsiasi riavvio. Inoltre, nella fase di **Eradication**, per un sistema pesantemente compromesso (rootkit, ransomware, webshell con privilege escalation), il **re-imaging completo da Golden Image** è sempre preferibile alla rimozione manuale tramite antivirus.

---

## 3.3 Digital Forensics, Order of Volatility e Chain of Custody

### Order of Volatility (RFC 3227 — dal più volatile al meno volatile)
1. **Registri CPU e Cache**
2. **Memoria RAM** (processi attivi, connessioni di rete, chiavi di cifratura in chiaro, malware fileless, tabella di routing/ARP)
3. **File system temporanei e swap** (`/tmp`, `pagefile.sys`)
4. **Dischi fissi e storage locale** (immagine bit-a-bit con write-blocker hardware)
5. **Log remoti e dati di monitoraggio** (SIEM, NetFlow)
6. **Configurazione fisica, topologia di rete**
7. **Backup offline e supporti d'archivio** (nastri, dischi WORM)

### Integrità delle Evidenze e Chain of Custody
- **Legal Hold**: Disposizione formale dell'ufficio legale per sospendere la cancellazione automatica di log, email e backup relativi a un incidente.
- **Chain of Custody (Catena di Custodia)**: Registro cronologico che documenta *chi* ha raccolto l'evidenza, *quando* (UTC), *dove*, *come*, chi l'ha custodita/trasferita e l'**hash crittografico** (`SHA-256`) verificato a ogni passaggio.
- **Acquisizione Forense**: Lavorare sempre su una **copia forense** (mai sul disco originale!), usando un **Write Blocker** e calcolando l'hash prima e dopo la copia.

```bash
# Acquisizione forense di un dispositivo a blocchi con calcolo hash SHA-256
sha256sum /dev/sdb > /cases/inc042/original.sha256
dd if=/dev/sdb of=/cases/inc042/disk_image.raw bs=4M status=progress conv=noerror,sync
sha256sum /cases/inc042/disk_image.raw > /cases/inc042/image.sha256

# Acquisizione snapshot di sistema Linux (Live Triage)
date -u
ps auxwwf > /tmp/triage_ps.txt
ss -tunap > /tmp/triage_net.txt
lsof -nP > /tmp/triage_lsof.txt
crontab -l > /tmp/triage_cron.txt
```

---

## 3.4 Triage Tecnico: Network (PCAP), Log di Sistema e Memoria

### 1. Analisi Pacchetti di Rete (Wireshark / `tshark`)
Comandi e filtri display essenziali per individuare beaconing, esfiltrazione, SQLi e lateral movement:

```bash
# Estrarre conversazioni IP e volumi di traffico da un PCAP (ricerca esfiltrazione)
tshark -r capture.pcap -q -z conv,ip

# Filtrare richieste HTTP POST sospette e User-Agent anomali
tshark -r capture.pcap -Y "http.request.method == POST" -T fields -e ip.src -e ip.dst -e http.host -e http.request.uri -e http.user_agent

# Cercare query DNS lunghe o con molti sottodomini (DNS Tunneling)
tshark -r capture.pcap -Y "dns.flags.response == 0" -T fields -e ip.src -e dns.qry.name | awk 'length($2) > 45'

# Seguire un flusso TCP specifico (stream 3) in formato ASCII
tshark -r capture.pcap -q -z follow,tcp,ascii,3
```

**Indicatori di Rete Chiave all'Esame**:
- **Beaconing C2**: Connessioni in uscita verso lo stesso IP/dominio a intervalli regolari (es. ogni 60s ± 10% jitter) con dimensione dei pacchetti costante.
- **DNS Tunneling**: Elevato numero di query `TXT`, `NULL`, `CNAME` o `A` con etichette codificate in esadecimale/Base32 verso un singolo dominio.
- **ARP Spoofing / MitM**: Molti pacchetti ARP Reply gratuiti che associano lo stesso MAC a più IP (incluso il default gateway).
- **Port Scan / SYN Flood**: Migliaia di pacchetti con flag `SYN` senza `ACK` di completamento (half-open scan `-sS`).

### 2. Analisi Artefatti Endpoint (Windows & Linux)

| Artefatto | Piattaforma | Cosa Rivela in Incident Response |
| :--- | :--- | :--- |
| **Prefetch** (`C:\Windows\Prefetch\*.pf`) | Windows | Eseguibili avviati, numero di esecuzioni e ultimi timestamp (anche se il binario è stato cancellato). |
| **Shimcache / Amcache** | Windows | Presenza ed esecuzione di eseguibili, percorsi e hash SHA-1 (Amcache). |
| **Registry Run Keys** (`HKLM\...\CurrentVersion\Run`) | Windows | Meccanismi di **persistenza** all'avvio del sistema o al logon utente. |
| **Scheduled Tasks / Cron / Systemd Timers** | Win / Linux | Persistenza periodica (`schtasks`, `/etc/crontab`, `/etc/systemd/system/*.service`). |
| **Auth & Audit Logs** (`/var/log/auth.log`, `Security.evtx`) | Linux / Win | Brute force, password spraying, privilege escalation (`sudo`), creazione nuovi utenti (`4720`). |
| **Bash History / PowerShell ScriptBlock (`4104`)** | Linux / Win | Comandi eseguiti dall'attaccante, script offuscati in Base64 decodificati al runtime. |

### 3. Analisi della Memoria Volatile (Volatility 3)

```bash
# Elenco processi attivi e albero parent-child (ricerca processi anomali o mascherati)
vol -f memory.dmp windows.pstree

# Ricerca di codice iniettato in memoria (malfind cerca regioni PAGE_EXECUTE_READWRITE sospette)
vol -f memory.dmp windows.malfind

# Connessioni di rete attive al momento del dump
vol -f memory.dmp windows.netscan

# Linea di comando di avvio di ciascun processo (es. powershell -enc ...)
vol -f memory.dmp windows.cmdline
```

**Anomalie Classiche di Processi Windows da Riconoscere**:
- `svchost.exe` con parent diverso da `services.exe` (o eseguito fuori da `C:\Windows\System32\`).
- `lsass.exe` multipli o con parent diverso da `wininit.exe`.
- `winword.exe`, `excel.exe` o `w3wp.exe` (IIS) che generano `cmd.exe`, `powershell.exe` o `certutil.exe`.

---

## 3.5 Gestione degli Incidenti Cloud e Container

- **Cloud (AWS/Azure/GCP)**:
  - Containment: Revocare chiavi IAM temporanee/permanenti, applicare una **Deny-All SCP / IAM Policy**, isolare l'istanza EC2/VM modificando il **Security Group** (bloccando egress/ingress eccetto l'host forense), creare uno **snapshot** del volume EBS/Managed Disk prima di terminare l'istanza.
- **Container / Kubernetes**:
  - Non usare semplicemente `kubectl delete pod` (distrugge lo stato effimero). Isolare tramite **NetworkPolicy** deny-all, raccogliere `kubectl logs`, `kubectl describe pod`, e checkpoint/dump del container prima della terminazione e ricostruzione da immagine firmata.
