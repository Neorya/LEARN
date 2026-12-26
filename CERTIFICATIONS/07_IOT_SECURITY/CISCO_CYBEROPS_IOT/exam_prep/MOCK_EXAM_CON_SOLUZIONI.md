# Mock Exam Completo — Cisco CyberOps Associate (200-201 CBROPS) & Cisco IoT Security

- **Totale domande**: 20 (comprensive di scenari pratici su log, Snort rules, PCAP, artefatti host Windows/Linux e architettura Cisco OT/IoT).
- **Tempo consigliato**: 30 minuti.
- **Soglia di superamento consigliata**: 17/20 (85%).

---

## Domande

### Domanda 1 (Security Concepts — AAA)
Un'azienda deve configurare il controllo centralizzato degli accessi CLI sui propri switch Catalyst IE e router IR1101, richiedendo la cifratura dell'intero pacchetto AAA e la possibilità di autorizzare o negare *singoli comandi* (es. bloccare `reload` o `debug all`). Quale protocollo deve implementare?
- A) RADIUS su UDP 1812/1813
- B) TACACS+ su TCP 49
- C) LDAPv3 su TCP 389
- D) Kerberos su UDP 88

**Risposta Corretta**: **B**
**Spiegazione**: **TACACS+** usa TCP porta `49`, cifra l'intero payload del pacchetto e separa Authentication, Authorization e Accounting, permettendo il controllo granulare per singolo comando CLI. **A** è errata perché RADIUS usa UDP, cifra solo la password e unisce autenticazione e autorizzazione (adatto a 802.1X/VPN, non al per-command authorization). **C** è un protocollo directory in chiaro (senza LDAPS) e non gestisce accounting/command authorization nativo su IOS. **D** è un protocollo di autenticazione a ticket (Active Directory) senza autorizzazione comandi CLI.

---

### Domanda 2 (Security Monitoring — TAP vs SPAN)
Un analista SOC deve acquisire tutto il traffico di un link critico a 10 Gbps full-duplex per analisi forense avanzata, inclusi eventuali frame Ethernet corrotti (errori CRC/runt) senza introdurre carico sulla CPU dello switch. Quale soluzione è tecnicamente corretta?
- A) Local SPAN
- B) RSPAN su VLAN dedicata
- C) ERSPAN incapsulato in GRE
- D) Hardware Network TAP con aggregatore

**Risposta Corretta**: **D**
**Spiegazione**: Un **Network TAP** hardware opera a Layer 1, non introduce carico sullo switch, non soffre di oversubscription della porta SPAN e inoltra fedelmente anche i frame corrotti (CRC error, runt, giant). **A**, **B** e **C** sono varianti di SPAN: tutti gli switch scartano i frame con errori L1/L2 prima di fare mirroring e possono droppare pacchetti in caso di congestione.

---

### Domanda 3 (Security Monitoring — Tipi di Dati NSM)
Un analista sta investigando un possibile furto di dati notturno e consulta i record **NetFlow v9** esportati dal router perimetrale. Quale informazione **NON** può essere ricavata direttamente da NetFlow v9?
- A) Indirizzo IP sorgente e destinazione e porte TCP/UDP
- B) Volume totale di byte e pacchetti scambiati nella sessione
- C) Flag TCP aggregati (es. SYN, ACK, FIN)
- D) Il contenuto del payload HTTP e l'URI completo richiesto

**Risposta Corretta**: **D**
**Spiegazione**: NetFlow v9 / IPFIX è **Session Data**: registra metadati di connessione (IP, porte, protocollo, byte, pacchetti, durata, flag TCP), ma **non cattura mai il payload applicativo** né gli URL HTTP (che appartengono a *Transaction Data* o *Full Packet Capture*). **A**, **B** e **C** sono campi standard di NetFlow.

---

### Domanda 4 (Security Monitoring — Analisi Log Proxy)
Osserva la seguente riga di log proveniente da un Web Proxy aziendale:
`1710421802.114 238 10.10.20.45 TCP_MISS/200 184320 GET http://cdn-update.xyz/logo.png - HIER_DIRECT/203.0.113.55 application/x-dosexec`
Qual è l'indicatore di compromissione (IoC) più rilevante?
- A) Il codice `TCP_MISS/200` indica un errore di autenticazione sul proxy
- B) Il MIME type `application/x-dosexec` non corrisponde all'estensione `.png` (file eseguibile mascherato)
- C) Il campo `HIER_DIRECT` indica che il traffico è passato attraverso Tor
- D) Il tempo di risposta di `238` ms prova un attacco DDoS

**Risposta Corretta**: **B**
**Spiegazione**: Scaricare un file denominato `logo.png` il cui Content-Type / MIME type reale è `application/x-dosexec` (eseguibile Windows PE) è un classico segnale di download malware mascherato. **A** è errata: `TCP_MISS/200` significa solo che l'oggetto non era in cache ed è stato recuperato con HTTP 200 OK. **C** è errata: `HIER_DIRECT` significa connessione diretta al server di origine senza proxy parent. **D** è errata: 238 ms è una latenza del tutto normale.

---

### Domanda 5 (Security Monitoring — TLS 1.3 & Encrypted Traffic)
Dopo la migrazione dei server aziendali a **TLS 1.3**, un vecchio sensore IDS passivo configurato con la chiave privata RSA del server non riesce più a decifrare il traffico HTTPS. Qual è la causa?
- A) TLS 1.3 non usa più certificati X.509
- B) TLS 1.3 impone Perfect Forward Secrecy (ECDHE), rendendo inefficace la decifratura passiva con la sola chiave privata del server
- C) TLS 1.3 trasporta il traffico su UDP 443 invece di TCP 443
- D) TLS 1.3 cifra gli indirizzi IP sorgente e destinazione

**Risposta Corretta**: **B**
**Spiegazione**: TLS 1.3 ha rimosso gli scambi di chiave RSA statici imponendo **Ephemeral Diffie-Hellman (ECDHE)** (*Perfect Forward Secrecy*): le chiavi di sessione non possono essere derivate a posteriori dalla chiave privata del server. **A** è falsa (usa ancora certificati X.509, ora cifrati nel handshake). **C** confonde TLS 1.3 con QUIC/HTTP3. **D** è falsa (gli header IP/TCP sono sempre in chiaro).

---

### Domanda 6 (Host-Based Analysis — Windows Event ID)
Un analista SOC osserva nei log `Security.evtx` di un server Windows 50 eventi **Event ID 4625** seguiti da un **Event ID 4624** con `Logon Type: 10`, e due minuti dopo un **Event ID 7045** in `System.evtx`. Cosa descrive questa sequenza?
- A) Un accesso fisico da console locale seguito dalla creazione di un scheduled task
- B) Un tentativo di brute force su RDP riuscito, seguito dall'installazione di un nuovo servizio Windows
- C) Un accesso via share di rete SMB seguito dalla cancellazione del log di audit
- D) Una modifica delle chiavi di registro Run da parte di un amministratore locale

**Risposta Corretta**: **B**
**Spiegazione**: `4625` = Logon fallito; `4624` con `Logon Type 10` = *RemoteInteractive* (**RDP**) riuscito; `7045` (System log) = installazione di un nuovo **Servizio Windows**. **A** descrive Logon Type 2 e Event ID 4698. **C** descrive Logon Type 3 e Event ID 1102. **D** non corrisponde agli Event ID elencati.

---

### Domanda 7 (Host-Based Analysis — Process Tree Windows)
Durante il live triage su una workstation Windows 11, quale dei seguenti comportamenti di processo è l'indicatore **più forte** di compromissione?
- A) `services.exe` ha generato 12 istanze di `svchost.exe` da `C:\Windows\System32\svchost.exe`
- B) `winword.exe` ha generato `powershell.exe -nop -w hidden -enc ...`
- C) `explorer.exe` ha generato `chrome.exe`
- D) `smss.exe` ha generato `csrss.exe`

**Risposta Corretta**: **B**
**Spiegazione**: Microsoft Word (`winword.exe`) che lancia PowerShell nascosto e codificato in Base64 (`-enc`) è una tipica catena di esecuzione malware via macro/phishing. **A**, **C** e **D** rappresentano comportamenti assolutamente normali dell'albero dei processi Windows.

---

### Domanda 8 (Host-Based Analysis — Linux Live Forensics)
Su un server Linux sospetto, l'analista esegue `ls -la /proc/*/exe 2>/dev/null | grep "(deleted)"` e trova `/proc/4821/exe -> /tmp/.kworker (deleted)`. Cosa significa questo artefatto?
- A) Il processo 4821 è terminato correttamente e il kernel sta liberando la memoria
- B) Il processo 4821 è ancora in esecuzione in RAM, ma il suo eseguibile è stato cancellato dal disco (tecnica evasiva)
- C) Il kernel ha rilevato un errore hardware sul disco `/tmp`
- D) Si tratta di un normale thread del kernel Linux (`kworker`)

**Risposta Corretta**: **B**
**Spiegazione**: In Linux, se un processo è attivo in memoria e il suo file binario viene eliminato dal disco (`unlink`), `/proc/<PID>/exe` mostra `(deleted)`. Inoltre i veri thread kernel `kworker` non hanno un eseguibile su `/tmp` (hanno path vuoto in `/proc/<PID>/exe`). **A**, **C** e **D** sono errate.

---

### Domanda 9 (Host-Based Analysis — Cisco Secure Endpoint)
Un dipendente scarica un allegato PDF zero-day alle 09:00; al momento del download la reputazione su Cisco Talos è "Unknown/Clean". Alle 14:30 Talos identifica l'hash come malware e la console **Cisco Secure Endpoint** genera un alert automatico mettendo in quarantena il file sull'host. Quale funzionalità è intervenuta?
- A) Network Access Control (NAC)
- B) Retrospective Security
- C) Encrypted Traffic Analytics (ETA)
- D) Stateful Packet Inspection

**Risposta Corretta**: **B**
**Spiegazione**: La **Retrospective Security** di Cisco Secure Endpoint (AMP) monitora continuamente la traiettoria dei file già entrati in rete e invia alert/quarantena *retroattiva* appena la threat intelligence riclassifica un hash come malevolo. **A**, **C** e **D** sono tecnologie di rete non legate alla riclassificazione retrospettiva dei file su endpoint.

---

### Domanda 10 (Network Intrusion Analysis — Snort Rule Analysis - PBQ)
Analizza la seguente regola Snort:
```snort
alert tcp $EXTERNAL_NET any -> $HOME_NET 80 (msg:"SQLi Attempt"; flow:to_server,established; content:"UNION"; nocase; content:"SELECT"; distance:0; within:20; sid:1000201; rev:1;)
```
Quale payload HTTP farà scattare questa regola?
- A) Un pacchetto TCP `SYN` da `$EXTERNAL_NET` a `$HOME_NET:80` contenente `UNION SELECT`
- B) Una sessione TCP stabilita verso `$HOME_NET:80` con payload `id=1 union ALL SELECT user from db`
- C) Una sessione TCP stabilita da `$HOME_NET` verso `$EXTERNAL_NET:80` con payload `UNION SELECT`
- D) Una sessione TCP stabilita verso `$HOME_NET:80` con payload `id=1 UNION` seguito da 35 spazi e poi `SELECT`

**Risposta Corretta**: **B**
**Spiegazione**: `flow:to_server,established` richiede una sessione TCP già stabilita; `content:"UNION"; nocase;` matcha `union`; `content:"SELECT"` (case-sensitive) matcha `SELECT` entro 20 byte dalla fine di `union` (`distance:0; within:20;`, qui ` ALL SELECT` sono 11 byte <= 20). **A** è errata perché un pacchetto `SYN` non soddisfa `flow:established`. **C** è errata per direzione opposta (`$EXTERNAL_NET -> $HOME_NET`). **D** è errata perché 35 spazi + `SELECT` superano `within:20`.

---

### Domanda 11 (Network Intrusion Analysis — Snort Modifiers)
In una regola Snort/Suricata, qual è la differenza esatta tra i modificatori `offset`/`depth` e `distance`/`within`?
- A) `offset`/`depth` si applicano solo a UDP, mentre `distance`/`within` solo a TCP
- B) `offset`/`depth` sono relativi all'inizio del payload/buffer; `distance`/`within` sono relativi alla fine del `content` precedente
- C) `distance`/`within` sono usati solo con PCRE, mentre `offset`/`depth` con `content`
- D) Non c'è differenza, sono sinonimi tra Snort 2 e Snort 3

**Risposta Corretta**: **B**
**Spiegazione**: `offset` e `depth` definiscono una finestra **assoluta** dall'inizio del payload (o del buffer HTTP). `distance` e `within` definiscono una finestra **relativa** a partire dalla fine del match `content` immediatamente precedente. **A**, **C** e **D** sono false.

---

### Domanda 12 (Network Intrusion Analysis — Estrazione Artefatti PCAP)
Un analista SOC deve estrarre rapidamente tutti i file trasferiti via HTTP (es. un eseguibile malware) da un file `capture.pcap` usando la riga di comando Linux. Quale comando `tshark` è corretto?
- A) `tshark -r capture.pcap --export-objects http,/tmp/out -q`
- B) `tshark -r capture.pcap -z conv,http > /tmp/out`
- C) `tcpdump -r capture.pcap -w /tmp/out http`
- D) `tshark -i eth0 -Y "http.file" -w /tmp/out`

**Risposta Corretta**: **A**
**Spiegazione**: L'opzione `--export-objects <protocol>,<destdir>` di `tshark` ricostruisce ed estrae i file trasferiti su HTTP, SMB, DICOM, IMF o TFTP direttamente dal PCAP. **B** stampa solo statistiche. **C** salva un altro PCAP e ha filtro sintatticamente errato. **D** cattura live su `eth0` invece di leggere `capture.pcap`.

---

### Domanda 13 (Network Intrusion Analysis — Diamond Model)
Un analista utilizza l'hash SHA-256 di un malware (*Capability*) per scoprire su una piattaforma di Threat Intelligence l'indirizzo IP del server Command & Control usato nella campagna. Nel **Diamond Model of Intrusion Analysis**, verso quale vertice sta effettuando il pivoting?
- A) Victim
- B) Adversary
- C) Infrastructure
- D) Meta-Feature

**Risposta Corretta**: **C**
**Spiegazione**: Nel Diamond Model, server C2, indirizzi IP, domini e risorse di rete appartengono al vertice **Infrastructure**. **A** è il bersaglio colpito, **B** è l'operatore/gruppo minaccia, **D** sono attributi accessori come Timestamp o Phase.

---

### Domanda 14 (Network Intrusion Analysis — Confusion Matrix)
Quale esito della classificazione degli alert IDS/IPS rappresenta il rischio più critico per un'organizzazione?
- A) True Positive (TP)
- B) True Negative (TN)
- C) False Positive (FP)
- D) False Negative (FN)

**Risposta Corretta**: **D**
**Spiegazione**: Un **False Negative (FN)** significa che un attacco reale è avvenuto ma il sistema di sicurezza **non ha generato alcun alert**, lasciando l'intrusione invisibile al SOC. **A** e **B** sono comportamenti corretti; **C** genera lavoro inutile (*alert fatigue*) ma non lascia passare un attacco inosservato di per sé.

---

### Domanda 15 (Incident Response — NIST SP 800-61r2)
Secondo **NIST SP 800-61 Rev. 2**, durante la gestione di un'infezione ransomware attiva su una workstation, l'analista isola l'host tramite Cisco Secure Endpoint Host Isolation. In quale fase del ciclo di Incident Response si trova?
- A) Preparation
- B) Detection and Analysis
- C) Containment, Eradication, and Recovery
- D) Post-Incident Activity

**Risposta Corretta**: **C**
**Spiegazione**: L'isolamento dell'endpoint per arrestare la diffusione laterale è una misura di **Containment**, che nel modello a 4 fasi di NIST SP 800-61r2 fa parte della 3ª fase (*Containment, Eradication, and Recovery*). **A** precede l'incidente, **B** riguarda triage/scoping, **D** riguarda le *Lessons Learned*.

---

### Domanda 16 (Digital Forensics — RFC 3227 Order of Volatility)
Un incident responder arriva davanti a un server Linux compromesso ancora acceso. Seguendo l'**Order of Volatility (RFC 3227)**, quale evidenza deve acquisire **per prima** tra le seguenti?
- A) Immagine bit-stream del disco SSD (`/dev/sda`)
- B) Memoria RAM e tabella dei processi/connessioni di rete attive
- C) Log archiviati sul server SIEM remoto
- D) Backup settimanali su nastro offline

**Risposta Corretta**: **B**
**Spiegazione**: La RAM, i socket aperti e i processi in esecuzione sono dati altamente volatili che verrebbero persi irreversibilmente in caso di spegnimento o riavvio. Vanno acquisiti prima di dischi locali (**A**), log remoti (**C**) e backup offline (**D**).

---

### Domanda 17 (Incident Recording — Schema VERIS)
Un dipendente apre una mail di phishing e inserisce le proprie credenziali aziendali su un sito falso controllato da un gruppo cybercrime esterno. Come viene classificata l'azione principale nello schema **VERIS (4 A's)**?
- A) Actor: Internal | Action: Error | Attribute: Availability
- B) Actor: External | Action: Social | Attribute: Confidentiality
- C) Actor: Partner | Action: Misuse | Attribute: Integrity
- D) Actor: External | Action: Environmental | Attribute: Confidentiality

**Risposta Corretta**: **B**
**Spiegazione**: In VERIS, il phishing è un'azione di ingegneria sociale (**Action: Social**) condotta da un attore esterno (**Actor: External**) che compromette la riservatezza delle credenziali (**Attribute: Confidentiality**). **A**, **C** e **D** associano categorie VERIS errate.

---

### Domanda 18 (Cisco IoT/OT Security — Cisco Cyber Vision)
Un'azienda manifatturiera vuole ottenere un inventario completo dei propri PLC (modello, firmware, CVE) e mappare le comunicazioni Modbus/S7comm senza rischiare di mandare in crash dispositivi industriali legacy. Quale approccio Cisco è raccomandato?
- A) Eseguire scansioni attive `nmap -sV -A` ogni notte dalla rete Enterprise IT
- B) Distribuire sensori **Cisco Cyber Vision** (app IOx) sugli switch Catalyst IE / router IR per eseguire **DPI passivo**
- C) Installare l'agente Cisco Secure Endpoint direttamente sui PLC Modbus
- D) Abilitare Telnet sui PLC per interrogare la versione firmware via script

**Risposta Corretta**: **B**
**Spiegazione**: **Cisco Cyber Vision** utilizza sensori IOx integrati direttamente su Catalyst IE3300/IE3400 e router IR1101/IR1800 per fare **Deep Packet Inspection (DPI) passivo**, costruendo inventario asset, CVE e mappe di comunicazione senza generare traffico attivo invasivo. **A** può causare crash di PLC legacy (rischio safety/availability). **C** è impossibile (i PLC non eseguono OS Windows/Linux per agenti EDR). **D** è insicuro e non scalabile.

---

### Domanda 19 (Cisco IoT/OT Security — TrustSec, ISE & pxGrid)
In un'architettura Cisco OT microsegmentata, quale protocollo consente a **Cisco Cyber Vision** di condividere gli attributi degli asset industriali scoperti con **Cisco ISE**, affinché ISE assegni automaticamente il corretto **Security Group Tag (SGT)** ai PLC?
- A) SXP (SGT Exchange Protocol)
- B) pxGrid (Platform Exchange Grid)
- C) SNMPv2c
- D) NetFlow v5

**Risposta Corretta**: **B**
**Spiegazione**: **pxGrid** è il bus di integrazione Cisco usato per scambiare contesto di sicurezza (attributi asset OT, risk score, alert) tra Cisco Cyber Vision, Cisco ISE, Secure Firewall e SIEM. **A** (SXP) trasporta solo le mappature IP-to-SGT tra apparati di rete quando il tagging inline non è supportato. **C** e **D** non orchestrano il profiling contestuale Cyber Vision -> ISE.

---

### Domanda 20 (Cisco IoT/OT Security — Secure Remote Access)
Un fornitore esterno (OEM) deve connettersi da remoto per 2 ore a un singolo pannello HMI in fabbrica dietro un router industriale **Cisco IR1101**, senza aprire porte pubbliche in ingresso e con registrazione completa della sessione video/audit. Quale soluzione Cisco soddisfa tutti i requisiti?
- A) Port forwarding statico TCP 3389 (RDP) sul router IR1101
- B) Cisco Secure Equipment Access (SEA) tramite Cisco IoT Operations Dashboard
- C) Accesso SSH diretto con password condivisa sull'interfaccia WAN dell'IR1101
- D) Tunnel GRE in chiaro verso la sede del fornitore

**Risposta Corretta**: **B**
**Spiegazione**: **Cisco Secure Equipment Access (SEA)** gira come app IOx sull'IR1101, stabilisce un tunnel outbound cifrato (nessuna porta aperta in ingresso), fornisce accesso Zero Trust *per singolo asset*, approvazione Just-In-Time (2 ore) e **session recording** completo. **A**, **C** e **D** espongono la rete OT a gravi vulnerabilità, movimento laterale e mancanza di audit/cifratura.
