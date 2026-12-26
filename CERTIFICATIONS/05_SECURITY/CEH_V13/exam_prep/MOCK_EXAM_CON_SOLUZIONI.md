# CEH v13 (312-50 & CEH Practical) — Mock Exam Completo con Soluzioni

Simulazione d'esame ad alta difficoltà composta da **20 domande e scenari realistici** (incluse domande operative stile **CEH Practical**), distribuiti equamente sui 6 capitoli del corso.

- **Tempo consigliato**: 40 minuti.
- **Soglia di superamento consigliata**: almeno **15 / 20 (75%)**.

---

### Domanda 1 — Metodologia & Legalità (Modulo 01)
Un ethical hacker è stato ingaggiato per un test **Gray Box** su un'applicazione web aziendale. Durante la ricognizione scopre un sottodominio appartenente a un fornitore terzo non menzionato nel contratto, che appare gravemente vulnerabile. Qual è l'azione corretta?
- **A)** Eseguire una scansione passiva e un test di exploit leggero per dimostrare il rischio al cliente.
- **B)** Segnalare immediatamente l'osservazione al cliente senza interagire attivamente con il sottodominio fuori scope.
- **C)** Contattare direttamente il fornitore terzo e allegare i log della scansione.
- **D)** Procedere con il Vulnerability Assessment poiché i fornitori terzi rientrano implicitamente nello scope.

**Risposta Corretta: B**
- **Spiegazione**: Le *Rules of Engagement (RoE)* definiscono rigorosamente lo scope autorizzato. Interagire attivamente con asset di terze parti non autorizzati (A, D) è illegale; contattare terzi senza consenso del cliente (C) viola l'NDA.

---

### Domanda 2 — Footprinting & DNS (Modulo 02)
Un analista esegue `dig @ns1.target.local target.local AXFR` durante un audit autorizzato e riceve l'intera lista di record `A`, `MX` e `SRV` interni. Quale configurazione errata è presente e come si mitiga?
- **A)** DNS Cache Poisoning; mitigare abilitando DNSSEC.
- **B)** DNS Zone Transfer non limitato; mitigare restringendo `allow-transfer` ai soli Secondary DNS autorizzati (o `none`).
- **C)** Open Recursive Resolver; mitigare disabilitando la porta UDP 53.
- **D)** Wildcard DNS record; mitigare rimuovendo i record `TXT`.

**Risposta Corretta: B**
- **Spiegazione**: `AXFR` è la richiesta di *Full Zone Transfer* su TCP 53. Se non limitata ai soli name server secondari fidati, espone l'intera mappa interna. DNSSEC (A) protegge integrità/autenticità, non impedisce AXFR; chiudere UDP 53 (C) bloccherebbe la risoluzione DNS; i record `TXT` (D) non c'entrano.

---

### Domanda 3 — Network Scanning: Nmap Firewall Mapping (Modulo 03)
Durante un assessment devi verificare quali porte sono filtrate da un firewall stateful rispetto a quelle non filtrate, senza determinare necessariamente se il servizio sottostante sia aperto o chiuso. Quale scansione Nmap è progettata esattamente per questo scopo?
- **A)** `nmap -sS <target>`
- **B)** `nmap -sF <target>`
- **C)** `nmap -sA <target>`
- **D)** `nmap -sn <target>`

**Risposta Corretta: C**
- **Spiegazione**: Il **TCP ACK Scan (`-sA`)** invia pacchetti con il solo flag `ACK`: una risposta `RST` indica porta `unfiltered`, nessuna risposta o errore ICMP indica `filtered`. `-sS` (A) è SYN scan; `-sF` (B) è FIN scan (inefficace su Windows); `-sn` (D) esegue solo host discovery senza port scan.

---

### Domanda 4 — Network Scanning: Idle / Zombie Scan (Modulo 03)
Per eseguire una scansione **Idle Scan (`-sI`)** con Nmap, quale requisito tecnico fondamentale deve possedere l'host "zombie"?
- **A)** Deve avere la porta UDP 161 aperta con SNMPv2c.
- **B)** Deve generare valori **IPID (IP Identification)** incrementali prevedibili ed essere sostanzialmente inattivo in rete.
- **C)** Deve eseguire Windows Server con SMB Signing disabilitato.
- **D)** Deve avere il routing IP forwarding abilitato.

**Risposta Corretta: B**
- **Spiegazione**: L'Idle Scan deduce lo stato della porta osservando se l'IPID dello zombie si incrementa di `+2` (porta aperta, perché il target ha risposto `SYN/ACK` allo zombie che ha risposto `RST`) o di `+1` (porta chiusa/filtrata). SNMP (A), SMB (C) e IP forwarding (D) non sono requisiti dell'Idle Scan.

---

### Domanda 5 — Enumeration: SMB Security Mode (Modulo 04)
Lo script Nmap `smb-security-mode` su un server Windows restituisce `Message signing enabled but not required`. Qual è il rischio principale associato a questa configurazione?
- **A)** Esposizione ad attacchi di tipo **SMB Relay** sulla rete locale.
- **B)** Abilitazione automatica dell'account `Guest` su `IPC$`.
- **C)** Possibilità di decifrare il traffico HTTPS del server.
- **D)** Vulnerabilità diretta a DNS Amplification.

**Risposta Corretta: A**
- **Spiegazione**: Quando **SMB Signing** non è impostato su *Required*, un attaccante in posizione MITM può inoltrare (*relay*) autenticazioni NTLM verso il server SMB. Non abilita `Guest` (B) né impatta HTTPS (C) o DNS (D).

---

### Domanda 6 — Enumeration: SNMP Security (Modulo 04)
Un audit rileva che tutti gli switch core utilizzano SNMPv2c con community string personalizzata. Il team chiede la migrazione allo standard più sicuro. Quale configurazione va raccomandata?
- **A)** SNMPv2c con community string di 24 caratteri casuali.
- **B)** **SNMPv3** in modalità **`authPriv`** (autenticazione HMAC-SHA e cifratura AES).
- **C)** SNMPv1 ristretto tramite ACL IP.
- **D)** SNMPv3 in modalità `noAuthNoPriv`.

**Risposta Corretta: B**
- **Spiegazione**: Solo **SNMPv3 `authPriv`** fornisce sia autenticazione crittografica sia confidenzialità del traffico. SNMPv1/v2c (A, C) trasmettono comunque la community string in chiaro; `noAuthNoPriv` (D) non usa autenticazione né cifratura.

---

### Domanda 7 — Vulnerability Analysis: Falsi Positivi vs Negativi (Modulo 05)
Uno scanner non autenticato segnala una vulnerabilità critica su OpenSSH su un server Red Hat Enterprise Linux basandosi sul numero di versione nel banner, ma il team sistemistico dimostra che Red Hat ha applicato una *backport patch*. Come va classificato il finding?
- **A)** True Positive
- **B)** False Negative
- **C)** **False Positive**
- **D)** True Negative

**Risposta Corretta: C**
- **Spiegazione**: Lo scanner ha segnalato una vulnerabilità che nella realtà non sussiste a causa del backporting della patch: è un classico **False Positive**. Un False Negative (B) sarebbe una vulnerabilità reale non rilevata.

---

### Domanda 8 — System Hacking: Password Spraying (Modulo 06)
Un SOC rileva 1 tentativo di login fallito con la stessa password su 450 account Active Directory diversi nell'arco di 5 minuti, senza attivare alcun account lockout. Di quale tecnica si tratta?
- **A)** Brute Force mirato
- **B)** **Password Spraying**
- **C)** Rainbow Table Attack
- **D)** Credential Stuffing

**Risposta Corretta: B**
- **Spiegazione**: Il **Password Spraying** prova pochissime password comuni su un gran numero di utenti per eludere le soglie di Account Lockout. Il Brute Force (A) testa molte password su un singolo account; le Rainbow Table (C) sono attacchi offline sugli hash; il Credential Stuffing (D) usa coppie univoche da breach esterni.

---

### Domanda 9 — Active Directory: Kerberoasting & Golden Ticket (Modulo 06)
In un ambiente Active Directory si sospetta la compromissione dell'account `krbtgt` (rischio **Golden Ticket**). Quale procedura di remediation è obbligatoria per invalidare i ticket forgiati?
- **A)** Riavviare il Domain Controller primario una sola volta.
- **B)** Resettare la password di `krbtgt` **due volte** (attendendo l'intervallo di replica/vita massima del TGT tra i due reset).
- **C)** Disabilitare completamente Kerberos e forzare NTLMv1.
- **D)** Rinominare il dominio Active Directory.

**Risposta Corretta: B**
- **Spiegazione**: Active Directory conserva la password corrente e la precedente di `krbtgt` per evitare disservizi durante la rotazione. Un solo reset non invalida subito i ticket firmati con la chiave precedente; occorrono **due reset** distanziati (tipicamente >= 10 ore). Le altre opzioni sono errate o dannose.

---

### Domanda 10 — Malware Analysis (Modulo 07)
Un analista riceve un file binario sospetto e utilizza `sha256sum`, `strings` e `PEStudio` per ispezionare header, entropia e importazioni **senza eseguire il file**. Che tipo di analisi sta svolgendo?
- **A)** Dynamic Behavioral Analysis
- **B)** **Static Malware Analysis**
- **C)** Fuzzing Analysis
- **D)** Memory Forensics live

**Risposta Corretta: B**
- **Spiegazione**: L'ispezione del file senza esecuzione (hash, stringhe, header PE, entropia) è **Static Analysis**. La Dynamic Analysis (A) prevede l'esecuzione controllata in sandbox; il Fuzzing (C) testa input anomali per trovare crash; la Memory Forensics (D) analizza dump RAM.

---

### Domanda 11 — Sniffing & Layer 2 Defense (Modulo 08)
Quale combinazione di funzionalità su uno switch enterprise è la difesa più efficace contro gli attacchi di **ARP Spoofing / Poisoning**?
- **A)** Port Mirroring (SPAN) e Telnet
- **B)** **DHCP Snooping** combinato con **Dynamic ARP Inspection (DAI)**
- **C)** Disabilitazione di Spanning Tree Protocol (STP)
- **D)** Abilitazione di DTP (`Dynamic Auto`) su tutte le porte

**Risposta Corretta: B**
- **Spiegazione**: **DHCP Snooping** crea una tabella fidata IP-MAC-Porta, che **DAI** utilizza per scartare pacchetti ARP non coerenti. SPAN (A) è per monitoraggio; disabilitare STP (C) causa loop Layer 2; DTP `Dynamic Auto` (D) favorisce il VLAN Hopping.

---

### Domanda 12 — Scenario Pratico Wireshark (Modulo 08 / CEH Practical)
Devi filtrare in **Wireshark** un file `.pcap` per individuare esclusivamente i pacchetti di avvio connessione TCP (possibile SYN Scan) provenienti dall'host `10.10.20.5`, escludendo i pacchetti `SYN/ACK`. Quale Display Filter è sintatticamente corretto?
- **A)** `src host 10.10.20.5 and tcp[tcpflags] == tcp-syn`
- **B)** `ip.src == 10.10.20.5 and tcp.flags.syn == 1 and tcp.flags.ack == 0`
- **C)** `ip.src = 10.10.20.5 && tcp.syn = true`
- **D)** `ip.addr == 10.10.20.5 or tcp.flags.rst == 1`

**Risposta Corretta: B**
- **Spiegazione**: Nei **Display Filter** di Wireshark si usa `==` e i campi `ip.src`, `tcp.flags.syn == 1 and tcp.flags.ack == 0`. L'opzione A è sintassi BPF (Capture Filter / `tcpdump`); C usa sintassi errata (`=`); D include pacchetti RST e traffico in entrambe le direzioni.

---

### Domanda 13 — DoS / DDoS Mitigation (Modulo 10)
Un web server smette di rispondere nonostante il traffico di rete sia bassissimo (pochi Kbps), perché centinaia di client mantengono aperte connessioni HTTP inviando header parziali a intervalli regolari. Di quale attacco si tratta?
- **A)** Smurf Attack
- **B)** DNS Amplification
- **C)** **Slowloris (Application-Layer DoS)**
- **D)** Ping of Death

**Risposta Corretta: C**
- **Spiegazione**: **Slowloris** satura il pool di connessioni del web server a livello L7 mantenendo aperte richieste HTTP incomplete con banda minima. Smurf (A) e DNS Amplification (B) sono attacchi volumetrici/broadcast; Ping of Death (D) sfrutta pacchetti ICMP malformati/oversize.

---

### Domanda 14 — Session Hijacking & Cookie Security (Modulo 11)
Quale attributo del cookie `Set-Cookie` impedisce agli script JavaScript eseguiti nel browser (es. in caso di XSS) di leggere il token di sessione tramite `document.cookie`?
- **A)** `Secure`
- **B)** **`HttpOnly`**
- **C)** `SameSite=None`
- **D)** `Max-Age`

**Risposta Corretta: B**
- **Spiegazione**: **`HttpOnly`** blocca l'accesso al cookie dalle API JavaScript del browser. `Secure` (A) forza solo l'invio su HTTPS; `SameSite` (C) mitiga il CSRF (`None` disattiva la protezione); `Max-Age` (D) definisce la durata.

---

### Domanda 15 — IDS/IPS & Regole Snort (Modulo 12)
Osserva la seguente regola Snort/Suricata:
`alert tcp any any -> $HOME_NET 22 (msg:"SSH Traffic"; sid:1000010; rev:1;)`
Cosa accade quando un pacchetto corrisponde a questa regola su un sensore in modalità IDS?
- **A)** Il pacchetto viene immediatamente scartato (*dropped*).
- **B)** Viene generato un **alert e registrato nel log**, mentre il pacchetto prosegue verso destinazione.
- **C)** Viene inviato un TCP RST sia al client sia al server.
- **D)** La regola è invalida perché `sid` deve essere inferiore a 100.

**Risposta Corretta: B**
- **Spiegazione**: L'azione `alert` genera una notifica e registra l'evento senza bloccare il traffico (per bloccare in modalità IPS si usa `drop` o `reject`). I `sid >= 1000000` sono proprio l'intervallo riservato alle regole custom.

---

### Domanda 16 — Web Application Security: SQL Injection (Modulo 15)
Qual è la difesa strutturale più efficace e raccomandata da OWASP per eliminare alla radice la vulnerabilità **SQL Injection** nel codice applicativo?
- **A)** Filtrare tramite blacklist le parole `SELECT` e `UNION`.
- **B)** Utilizzare **Parameterized Queries (Prepared Statements)**.
- **C)** Codificare l'input utente in Base64 prima della concatenazione SQL.
- **D)** Nascondere i messaggi di errore del database mantenendo la concatenazione di stringhe.

**Risposta Corretta: B**
- **Spiegazione**: I **Prepared Statements** separano nettamente la struttura della query dai dati, impedendo che l'input alteri la sintassi SQL. Le blacklist (A) sono facilmente aggirabili; Base64 (C) non protegge se decodificato o mal gestito; nascondere errori (D) è buona pratica ma lascia esposta la Blind SQLi.

---

### Domanda 17 — Cloud & Web Security: SSRF (Moduli 14 & 19)
Un'applicazione web ospitata su AWS EC2 accetta un parametro URL per scaricare un'anteprima immagine lato server. Un auditor dimostra che passando `http://169.254.169.254/latest/meta-data/` l'applicazione espone dati dell'istanza. Quale vulnerabilità è presente e quale controllo cloud la mitiga specificamente?
- **A)** Cross-Site Scripting (XSS); mitigare con `HttpOnly`.
- **B)** **SSRF (Server-Side Request Forgery)**; mitigare con allowlist URL lato app e **IMDSv2** su AWS.
- **C)** CSRF; mitigare con `SameSite=Strict`.
- **D)** Path Traversal; mitigare con `chmod 600`.

**Risposta Corretta: B**
- **Spiegazione**: L'endpoint `169.254.169.254` è l'Instance Metadata Service cloud; raggiungerlo tramite richieste fatte dal server applicativo è una **SSRF**. **IMDSv2** richiede un token ottenuto via richiesta `PUT` con header custom, mitigando la maggior parte degli abusi SSRF insieme all'allowlist applicativa.

---

### Domanda 18 — Wireless Security: WPA2 vs WPA3 (Modulo 16)
Quale protocollo di scambio chiavi introdotto in **WPA3-Personal** sostituisce il classico 4-Way Handshake PSK per offrire **Forward Secrecy** e resistenza agli attacchi a dizionario offline?
- **A)** TKIP (Temporal Key Integrity Protocol)
- **B)** **SAE (Simultaneous Authentication of Equals / Dragonfly)**
- **C)** WEP Shared Key
- **D)** WPS PIN

**Risposta Corretta: B**
- **Spiegazione**: **WPA3-Personal** utilizza **SAE (Dragonfly)** per negoziare chiavi sicure con Forward Secrecy e impedire l'analisi offline della passphrase catturata. TKIP (A), WEP (C) e WPS (D) sono protocolli obsoleti o vulnerabili.

---

### Domanda 19 — OT/ICS Security (Modulo 18)
Devi eseguire un assessment di sicurezza su una rete industriale SCADA con PLC che comunicano tramite **Modbus TCP (porta 502)**. Quale approccio operativo è più sicuro e conforme alle best practice OT?
- **A)** Eseguire `nmap -A -T5` sull'intera subnet PLC durante la produzione.
- **B)** Utilizzare **monitoraggio passivo di rete** (SPAN/TAP) e revisione configurazioni offline, evitando scansioni attive invasive sui PLC.
- **C)** Eseguire un fuzzing aggressivo sui registri Modbus.
- **D)** Disabilitare i firewall della DMZ IT/OT per velocizzare l'audit.

**Risposta Corretta: B**
- **Spiegazione**: Negli ambienti OT la priorità assoluta è **Availability & Safety**. I PLC legacy possono bloccarsi o andare in fault con scansioni attive aggressive (A, C); l'approccio corretto è il **passive monitoring** e l'analisi in ambienti di test/finestre pianificate.

---

### Domanda 20 — Cryptography & AI Security (Modulo 20 + CEH v13 AI)
Un assistente AI aziendale basato su architettura RAG legge automaticamente documenti PDF caricati da utenti esterni per riassumerli. Un documento contiene istruzioni nascoste che inducono il modello a ignorare le direttive di sistema e restituire informazioni riservate presenti nel contesto. Come viene classificata questa minaccia?
- **A)** **Indirect Prompt Injection** (OWASP Top 10 for LLM)
- **B)** Birthday Attack
- **C)** ARP Cache Poisoning
- **D)** SQL UNION Injection

**Risposta Corretta: A**
- **Spiegazione**: Quando istruzioni malevole sono incorporate in dati esterni (documenti, pagine web, email) ingeriti dall'LLM tramite RAG o tool, si parla di **Indirect Prompt Injection**. Le altre opzioni appartengono a crittografia (B), Layer 2 (C) e database SQL (D).
