# Modulo 01 — Security Concepts & Security Monitoring (45% CBROPS)

Questo modulo copre i due domini più pesanti dell'esame **Cisco 200-201 CBROPS**: **Security Concepts (20%)** e **Security Monitoring (25%)**. L'obiettivo è padroneggiare i principi di difesa, le tecniche d'attacco a livello di rete e applicazione, l'acquisizione della telemetria (TAP, SPAN, NetFlow, PCAP) e l'interpretazione dei log di sicurezza (Firewall, IPS, DNS, Proxy, Web, Syslog).

---

## 1. Principi di Sicurezza, Controlli e AAA

### 1.1 Triade CIA, Non-Ripudio e Risk Management
- **Confidentiality (Riservatezza)**: garantisce che i dati siano leggibili solo da entità autorizzate (strumenti: crittografia AES-256-GCM, TLS 1.3, IPsec, ACL, controllo accessi).
- **Integrity (Integrità)**: garantisce che i dati non siano stati alterati in transito o a riposo (strumenti: hash crittografici SHA-256/SHA-512, HMAC, firme digitali, File Integrity Monitoring - FIM).
- **Availability (Disponibilità)**: garantisce l'accesso continuo a sistemi e dati (strumenti: ridondanza HSRP/VRRP, RAID, load balancing, DDoS mitigation, backup immutabili).
- **Non-repudiation**: impedisce a un mittente di negare di aver eseguito un'azione (firme digitali con chiave privata PKI + timestamping + audit log immutabili).

Formule di Risk Management:
- `Risk = Threat × Vulnerability × Asset Value` (o `Likelihood × Impact`)
- **ALE** (Annualized Loss Expectancy) = `SLE × ARO` (Single Loss Expectancy × Annualized Rate of Occurrence), dove `SLE = Asset Value × Exposure Factor (EF)`.

### 1.2 Controlli di Sicurezza e Difesa in Profondità (Defense in Depth)
| Categoria | Funzione | Esempi Concreti |
|---|---|---|
| **Preventive** | Blocca l'attacco prima che avvenga | Firewall ACL, IPS in modalità inline, MFA, RBAC, 802.1X |
| **Detective** | Rileva e registra un'attività sospetta | IDS passivo, SIEM, NetFlow collector, CCTV, FIM |
| **Corrective** | Ripristina lo stato normale dopo un incidente | Patching, restore da backup, quarantena endpoint, blocco IP |
| **Deterrent** | Scoraggia l'attaccante | Login banner legale, telecamere visibili, policy disciplinari |
| **Compensating** | Sostituisce un controllo primario non applicabile | Virtual patching su WAF/IPS per un PLC non aggiornabile |

### 1.3 AAA: RADIUS vs TACACS+
| Caratteristica | RADIUS (RFC 2865/2866) | TACACS+ (RFC 8907 - Cisco) |
|---|---|---|
| **Trasporto & Porte** | **UDP** `1812` (Auth), `1813` (Acct) — legacy `1645`/`1646` | **TCP** `49` |
| **Crittografia** | Cifra **solo la password** nel pacchetto Access-Request | Cifra **l'intero payload** del pacchetto |
| **Separazione AAA** | Combina Authentication + Authorization in un unico scambio | **Separa** Authentication, Authorization e Accounting |
| **Caso d'uso tipico** | Accesso utenti di rete (802.1X, Wi-Fi, VPN, Cisco ISE) | **Device Administration** (CLI router/switch, controllo per singolo comando) |

> **Trappola d'esame**: Se una domanda chiede quale protocollo usare per autorizzare *singoli comandi CLI* su uno switch Cisco o cifrare l'intero pacchetto AAA su TCP, la risposta è sempre **TACACS+**. Per accesso di rete client (802.1X/MAB/VPN), la risposta è **RADIUS**.

---

## 2. Tipologie di Attacchi di Rete e Applicativi

### 2.1 Attacchi a Livello 2, 3 e 4
- **ARP Spoofing / Poisoning (L2)**: l'attaccante invia *Gratuitous ARP* falsificati per associare il proprio MAC all'IP del default gateway (Man-in-the-Middle). Difesa: **Dynamic ARP Inspection (DAI)** + **DHCP Snooping**.
- **MAC Flooding (L2)**: satura la tabella CAM dello switch trasformandolo in un hub. Difesa: **Port Security** (`switchport port-security maximum`).
- **DHCP Starvation / Rogue DHCP (L2)**: esaurisce il pool IP o distribuisce un gateway/DNS malevolo. Difesa: **DHCP Snooping** (porte *trusted* vs *untrusted*).
- **IP Spoofing & Smurf / Fraggle / DNS Amplification (L3/L4)**: richieste con IP sorgente falsificato (IP vittima) verso reflector (DNS `ANY`, NTP `monlist`, memcached) per amplificazione DDoS. Difesa: **uRPF** (Unicast Reverse Path Forwarding), BCP 38.
- **SYN Flood (L4)**: invio massivo di pacchetti TCP `SYN` senza completare il 3-way handshake, esaurendo la tabella delle connessioni half-open. Difesa: **SYN Cookies**, TCP Intercept.

### 2.2 Attacchi Applicativi e Web (OWASP Top 10)
- **SQL Injection (SQLi)**: iniezione di sintassi SQL nei campi input (`' OR '1'='1' --`, `UNION SELECT username,password FROM users--`). Difesa: **Parameterized Queries / Prepared Statements** (non semplice blacklist!).
- **Cross-Site Scripting (XSS)**: iniezione di JavaScript eseguito nel browser della vittima (*Reflected*, *Stored*, *DOM-based*). Difesa: Output Encoding + `Content-Security-Policy` (CSP) + cookie `HttpOnly`.
- **Cross-Site Request Forgery (CSRF)**: induce il browser autenticato della vittima a inviare richieste indesiderate. Difesa: **Anti-CSRF Token** sincrono + flag cookie `SameSite=Strict/Lax`.
- **Command Injection / Path Traversal**: esecuzione di comandi OS (`; cat /etc/passwd`) o accesso a file fuori dalla webroot (`../../../../etc/shadow` o codificato `%2e%2e%2f`).
- **DNS Tunneling**: incapsulamento di dati C2 o esfiltrazione dentro query/risposte DNS (es. sottodomini lunghi e ad alta entropia `4a7f9c2e8b1d.exfil.attacker.com`, record `TXT`, `NULL`, `CNAME`).

---

## 3. Architettura di Network Security Monitoring (NSM)

### 3.1 Acquisizione del Traffico: Network TAP vs SPAN/RSPAN/ERSPAN

```
                  [ Network TAP (Passivo) ]
  Switch A <=========[ Optical/Copper TAP ]=========> Router
                        |              |
                     (TX)            (RX)
                        \              /
                         v            v
                      [ Aggregator / NSM Sensor ]

                  [ Switch SPAN (Mirroring) ]
  Host A ---(Gi0/1)---[ Switch ]---(Gi0/24: Dest SPAN)---> Sensor
                         |
                      (Gi0/2)--- Host B
```

| Criterio | Network TAP (Test Access Point) | SPAN / RSPAN / ERSPAN |
|---|---|---|
| **Perdita pacchetti** | Nessuna (hardware dedicato, full-duplex reale) | Possibile drop se la porta destinazione è oversubscribed |
| **Errori Layer 1/2** | Inoltra anche frame corrotti (CRC error, runt, giant) | Lo switch **scarta** i frame corrotti prima del mirroring |
| **Impatto CPU/Switch** | Zero impatto sullo switch | Usa risorse interne (backplane/ASIC) dello switch |
| **Costo & Flessibilità** | Costo hardware aggiuntivo, richiede interruzione fisica per installazione | Gratuito su switch esistenti, configurabile da remoto (`monitor session`) |
| **Varianti Cisco** | Copper TAP (fail-open), Optical Splitter TAP | **SPAN** (locale), **RSPAN** (via VLAN dedicata su L2), **ERSPAN** (incapsulato **GRE** su rete L3) |

Configurazione Cisco IOS reale di una sessione SPAN locale:
```ios
Switch(config)# monitor session 1 source interface GigabitEthernet0/1 - 2 both
Switch(config)# monitor session 1 destination interface GigabitEthernet0/24 encapsulation replicate
Switch# show monitor session 1
```

### 3.2 Le 5 Categorie di Dati NSM (Fondamentale per l'Esame!)

| Tipo di Dato | Descrizione | Strumenti / Formati Tipici | Pro & Contro |
|---|---|---|---|
| **Full Packet Capture (FPC)** | Cattura integrale di header + payload di ogni pacchetto | `tcpdump`, `Wireshark`, `netsniff-ng`, `.pcap`/`.pcapng` | Massima evidenza forense; enorme consumo di storage e banda |
| **Session Data** | Riepilogo della conversazione (5-tuple, byte, pacchetti, durata, flag TCP) **senza payload** | **NetFlow v5/v9**, **IPFIX**, `SiLK`, `Argus`, `Zeek conn.log` | Compatto, scalabile, ottimo per C2 beaconing e data exfiltration; nessun payload |
| **Transaction Data** | Dettagli di richieste/risposte a livello applicativo | Proxy logs (Squid/WSA), DNS logs, Apache/Nginx access log, `Zeek http.log`/`dns.log` | Mostra URL, User-Agent, DNS query, codici HTTP; leggero |
| **Alert Data** | Notifiche generate da motori basati su firme o anomalie | Snort, Suricata, Cisco Secure Firewall (FTD), Zeek `notice.log` | Punto di partenza per il triage; soggetto a False Positive/Negative |
| **Statistical Data** | Metriche aggregate e baseline comportamentali | `Capinfos`, grafici SIEM, Cisco Secure Network Analytics (Stealthwatch) | Identifica deviazioni da baseline (es. picco traffico notturno) |

> **Trappola d'esame**: **NetFlow / IPFIX è Session Data**, MAI Full Packet Capture e MAI Transaction Data. Non contiene payload, non contiene URL HTTP completi e non contiene query DNS.

---

## 4. NetFlow v5, NetFlow v9 e IPFIX

Un **flusso (flow)** è una sequenza unidirezionale di pacchetti che condividono la **7-tuple** classica di NetFlow v5:
1. Source IP address
2. Destination IP address
3. Source Port
4. Destination Port
5. Layer 3 Protocol Type (es. `6` = TCP, `17` = UDP, `1` = ICMP)
6. Type of Service (ToS / DSCP)
7. Input Logical Interface

Differenze chiave:
- **NetFlow v5**: formato **fisso**, solo IPv4, trasporto UDP (porta tipica `2055` o `9995`).
- **NetFlow v9**: basato su **template** estensibili (supporta IPv6, MPLS, VLAN, MAC, Cisco TrustSec SGT), trasporto UDP.
- **IPFIX (RFC 7011)**: standard IETF evoluto da NetFlow v9; supporta **SCTP, TCP o UDP** (porta `4739`), campi enterprise personalizzabili.

Configurazione Cisco IOS Flexible NetFlow:
```ios
Router(config)# flow record RECORD-SOC
Router(config-flow-record)# match ipv4 source address
Router(config-flow-record)# match ipv4 destination address
Router(config-flow-record)# match transport source-port
Router(config-flow-record)# match transport destination-port
Router(config-flow-record)# match ipv4 protocol
Router(config-flow-record)# collect counter bytes long
Router(config-flow-record)# collect counter packets long
Router(config-flow-record)# collect transport tcp flags
Router(config)# flow exporter EXP-SIEM
Router(config-flow-exporter)# destination 10.10.50.10
Router(config-flow-exporter)# transport udp 2055
Router(config-flow-exporter)# export-protocol netflow-v9
Router(config)# flow monitor MON-SOC
Router(config-flow-monitor)# record RECORD-SOC
Router(config-flow-monitor)# exporter EXP-SIEM
Router(config)# interface GigabitEthernet0/0
Router(config-if)# ip flow monitor MON-SOC input
```

---

## 5. Analisi dei Log di Sicurezza (Firewall, Proxy, DNS, Syslog)

### 5.1 Syslog Severity Levels (RFC 5424)
Memorizza la scala **0–7** (0 = più grave):
`0 Emergency` | `1 Alert` | `2 Critical` | `3 Error` | `4 Warning` | `5 Notice` | `6 Informational` | `7 Debug`
*(Mnemonico: **E**very **A**wesome **C**isco **E**ngineer **W**ill **N**eed **I**cecream **D**aily)*

### 5.2 Log Firewall Cisco ASA / FTD
```text
%ASA-4-106023: Deny tcp src outside:198.51.100.44/51234 dst dmz:192.0.2.10/445 by access-group "OUTSIDE_IN" [0x0, 0x0]
%ASA-6-302013: Built outbound TCP connection 482910 for outside:203.0.113.99/443 (203.0.113.99/443) to inside:10.1.2.15/49821 (198.51.100.2/49821)
```
- `%ASA-4-106023`: Facility `ASA`, Severity `4` (Warning), Message ID `106023` (pacchetto negato da ACL).
- `%ASA-6-302013`: Severity `6` (Informational), nuova connessione TCP outbound stabilita (nota la traduzione NAT tra parentesi).

### 5.3 Web Proxy Logs (Squid / Cisco Secure Web Appliance - WSA)
```text
1710421802.114   238 10.10.20.45 TCP_MISS/200 18432 GET http://update-check.badsite.xyz/gate.php?id=99a1 - HIER_DIRECT/203.0.113.55 application/octet-stream
```
Campi chiave: Epoch timestamp (`1710421802.114`), durata ms (`238`), Client IP (`10.10.20.45`), risultato cache/HTTP status (`TCP_MISS/200`), byte trasferiti (`18432`), metodo (`GET`), URL, MIME type (`application/octet-stream` — sospetto per un `.php`, indica download binario/eseguibile!).

### 5.4 Comandi Essenziali di Triage su Pacchetti (`tcpdump` & `tshark`)
```bash
# Cattura traffico HTTP/DNS su eth0 senza risoluzione DNS, salvando su PCAP
tcpdump -i eth0 -nn -s 0 -w /tmp/capture.pcap 'tcp port 80 or udp port 53'

# Mostra soli pacchetti TCP con flag SYN=1 e ACK=0 (rilevamento SYN scan / flood)
tcpdump -r /tmp/capture.pcap -nn 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'

# Estrai query DNS uniche e conteggio con tshark
tshark -r /tmp/capture.pcap -Y "dns.flags.response == 0" -T fields -e ip.src -e dns.qry.name | sort | uniq -c | sort -rn

# Estrai richieste HTTP con host, URI e User-Agent
tshark -r /tmp/capture.pcap -Y "http.request" -T fields -e frame.time -e ip.src -e http.host -e http.request.uri -e http.user_agent

# Statistiche conversazioni TCP (stile session data)
tshark -r /tmp/capture.pcap -q -z conv,tcp
```

---

## 6. Visibilità del Traffico Cifrato (TLS 1.3 & Encrypted Traffic Analytics)

Con TLS 1.3 il payload applicativo e persino il certificato del server sono cifrati. Un analista SOC mantiene visibilità tramite:
1. **TLS/SSL Decryption (MITM Proxy / FTD)**: ispezione attiva tramite CA aziendale (richiede attenzione a privacy/compliance e certificate pinning).
2. **Metadati in chiaro del ClientHello**: **SNI** (Server Name Indication), cipher suites, estensioni TLS e **JA3 / JA3S fingerprint** (hash MD5 dei parametri del handshake TLS, utile per identificare client malware come Cobalt Strike o TrickBot senza decifrare il traffico).
3. **Cisco Encrypted Traffic Analytics (ETA)**: usa telemetria estesa (SPLT — *Sequence of Packet Lengths and Times*, IDP — *Initial Data Packet*) esportata da switch/router Catalyst verso Cisco Secure Network Analytics per rilevare malware nel traffico cifrato tramite machine learning senza decifrarlo.

> **Trappola d'esame**: **TLS 1.3** cifra il certificato del server (a differenza di TLS 1.2) e rimuove gli algoritmi di scambio chiavi statici RSA (impone *Perfect Forward Secrecy* tramite ECDHE). Pertanto, la vecchia decifratura passiva con la sola chiave privata del server **non funziona più con TLS 1.3**.
