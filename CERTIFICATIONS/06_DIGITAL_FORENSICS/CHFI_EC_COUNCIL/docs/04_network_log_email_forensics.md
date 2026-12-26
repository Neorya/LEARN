# 04 — Network, Log & Email Forensics

Questo modulo copre l'investigazione del traffico di rete (**PCAP/Wireshark/tshark**, **NetFlow**), la correlazione dei log centralizzati (SIEM/Syslog/NTP), la forensica degli attacchi Web e l'analisi approfondita degli **header SMTP/Email** (SPF, DKIM, DMARC).

---

## 1. Network Forensics: Full Packet Capture (PCAP) vs NetFlow

### Confronto Operativo

| Caratteristica | Full Packet Capture (PCAP / PCAPNG) | NetFlow / IPFIX / sFlow |
| :--- | :--- | :--- |
| **Contenuto** | Header + **intero payload** di ogni pacchetto | Solo metadati di flusso (5-tuple: IP src/dst, porte, protocollo, byte, pacchetti, timestamp) |
| **Spazio di Storage** | Molto elevato (GB/TB al giorno) | Compatto (ideale per retention di mesi) |
| **Ricostruzione File** | Sì (`Follow TCP Stream`, export HTTP/SMB) | No |
| **Utilizzo Forense** | Analisi profonda di exploit, esfiltrazione payload, C2 | Rilevazione movimenti laterali, beaconing, volumi anomali, scoping dell'incidente |

### Cattura e Analisi con `tcpdump` e `tshark` / Wireshark

```bash
# Cattura completa su interfaccia eth0 con snaplen=0 (pacchetto intero)
sudo tcpdump -i eth0 -s 0 -w /cases/capture.pcap not port 22

# Statistiche conversazioni TCP e gerarchia protocolli con tshark
tshark -r capture.pcap -q -z conv,tcp
tshark -r capture.pcap -q -z io,phs

# Estrazione di richieste HTTP sospette (metodo, host, URI, user-agent)
tshark -r capture.pcap -Y "http.request" -T fields \
  -e frame.time_utc -e ip.src -e http.request.method -e http.host -e http.request.uri

# Estrazione di query DNS (ricerca di DNS tunneling o domini DGA)
tshark -r capture.pcap -Y "dns.flags.response == 0" -T fields \
  -e frame.time_utc -e ip.src -e dns.qry.name

# Esportazione oggetti HTTP estratti dal PCAP in una cartella
tshark -r capture.pcap --export-objects "http,/tmp/http_objects"
```

### Filtri Display Wireshark Essenziali per l'Esame
- `tcp.flags.syn == 1 && tcp.flags.ack == 0`: rilevazione SYN scan / nuove connessioni.
- `http.request.method == "POST"`: individuazione upload/esfiltrazione o invio credenziali.
- `tls.handshake.extensions_server_name`: estrazione del dominio **SNI** in traffico HTTPS cifrato.
- `dns.qry.name contains "suspicious"`: filtro su domini specifici.
- `smb2.filename`: tracciamento di file trasferiti via SMB (movimento laterale Windows).

---

## 2. Log Management, Correlazione e Sincronizzazione Temporale

La correlazione multi-sorgente (firewall, proxy, IDS, server, endpoint) è affidabile solo se i clock di rete sono sincronizzati tramite **NTP (Network Time Protocol — UDP 123)** e normalizzati in **UTC**.

### Architettura di Logging Sicuro
- **Syslog (RFC 5424)**: utilizza **UDP 514** (non affidabile, in chiaro) oppure **TCP 6514 con TLS** (raccomandato per integrità e confidenzialità).
- **Log Tampering Mitigation**: invio immediato a un server **SIEM** centrale su storage **WORM** (*Write Once Read Many*) con firma/hashing periodico dei log.
- **Time Skew Forensics**: se un host non era sincronizzato con NTP, l'investigatore deve documentare l'offset (*clock drift*) confrontando l'ora locale della macchina con un riferimento UTC affidabile prima di costruire la timeline.

> **Trappola d'esame**: Se i log del firewall e del web server mostrano lo stesso evento con 2 ore di differenza, la causa più probabile non è un attacco di *timestomping*, ma una **mancata normalizzazione del fuso orario (Local Time vs UTC)** o un **clock skew** (assenza di NTP).

---

## 3. Web Attack Forensics (Analisi Log Apache / Nginx / IIS)

Formato tipico **Combined Log Format** (Apache/Nginx):
```text
198.51.100.42 - - [03/Dec/2026:14:22:10 +0000] "GET /products.php?id=1%20UNION%20SELECT... HTTP/1.1" 200 4821 "-" "Mozilla/5.0"
```

### Indicatori di Attacchi Web nei Log HTTP

| Attacco | Indicatori nei Log Web (`access.log` / `error.log`) |
| :--- | :--- |
| **SQL Injection (SQLi)** | Pattern URL-encoded (`%27`, `%20UNION%20`, `OR%201=1`, `SLEEP(`) nei parametri GET/POST; codici `500` seguiti da `200` con dimensione risposta anomala. |
| **Cross-Site Scripting (XSS)** | Tag script o gestori eventi (`%3Cscript%3E`, `onerror=`, `javascript:`) nei parametri query. |
| **Path Traversal / LFI** | Sequenze `../` o `%2e%2e%2f` dirette a `/etc/passwd`, `win.ini`, `boot.ini`. |
| **Web Shell / Command Injection** | Richieste POST/GET ripetute a file anomali in cartelle scrivibili (`/uploads/img.php?cmd=...`), User-Agent assente o anomalo, risposte di dimensione variabile. |
| **Brute Force / Credential Stuffing** | Elevato volume di richieste `POST /login` con codici `401`/`302` dallo stesso IP o da più IP verso lo stesso account. |

```bash
# Ricerca rapida di indicatori di path traversal e SQLi in access.log
grep -Ei "(\.\./|%2e%2e|union.*select|sleep\(|etc/passwd)" /var/log/apache2/access.log
```

---

## 4. Email Forensics (SMTP, Header & Autenticazione)

Un messaggio email è composto da **Header** (metadati di routing e autenticazione) e **Body** (contenuto MIME ed eventuali allegati).

### Regola di Lettura degli Header `Received:`
Gli header `Received:` vengono aggiunti **in cima** al messaggio da ciascun server SMTP attraversato. Pertanto, la sequenza cronologica reale del percorso va letta **DAL BASSO VERSO L'ALTO** (*Bottom-Up*):

```text
[CIMA]    Received: from mail.dest.com ...     <-- Ultimo hop (server destinatario, affidabile)
          Received: from relay.isp.net ...     <-- Hop intermedio
[FONDO]   Received: from [203.0.113.10] ...    <-- Origine reale (attenzione: righe sotto il
                                                   proprio MX possono essere falsificate!)
```

### Campi Header Critici
- **`From:`**: indirizzo visualizzato dal client (facilmente falsificabile / *spoofed*).
- **`Return-Path:`** (`Envelope-From` / `MAIL FROM`): indirizzo a cui vengono inviati i bounce; usato dal controllo **SPF**.
- **`Reply-To:`**: indirizzo a cui finirà la risposta dell'utente (spesso diverso da `From:` in attacchi BEC/phishing).
- **`Message-ID:`**: identificatore univoco generato dal server di invio; un dominio incoerente nel `Message-ID` è un forte indizio di spoofing.
- **`X-Originating-IP:`**: IP del client mittente (se inserito dal provider).
- **`Authentication-Results:`**: riepilogo dei risultati di verifica **SPF**, **DKIM** e **DMARC** eseguiti dal server ricevente.

### Meccanismi di Autenticazione Email: SPF, DKIM e DMARC

| Protocollo | Record DNS | Cosa Verifica | Limite / Protezione |
| :--- | :--- | :--- | :--- |
| **SPF** (*Sender Policy Framework*) | `TXT` (`v=spf1 ...`) | Autorizza gli **IP dei server** abilitati a inviare email per il dominio dell'`Envelope-From` (`Return-Path`). | Non protegge l'header `From:` visibile all'utente e può fallire nei forwarding. |
| **DKIM** (*DomainKeys Identified Mail*) | `TXT` (`<selector>._domainkey.<domain>`) | Verifica la **firma crittografica** (chiave pubblica DNS) di header selezionati e del body del messaggio. | Garantisce **integrità** in transito e autenticità del dominio firmatario. |
| **DMARC** | `TXT` (`_dmarc.<domain>`) | Impone **alignment** tra il dominio `From:` e SPF/DKIM, definendo la policy (`p=none`, `p=quarantine`, `p=reject`) e i report (`rua`/`ruf`). | Colma il divario tra `Envelope-From` e `Header From`, contrastando lo spoofing diretto. |

> **Trappola d'esame**: Un'email può avere `spf=pass` ma essere comunque phishing spoofato se l'attaccante usa un proprio dominio legittimo nel `Return-Path` e falsifica l'header `From:`. Solo **DMARC** (che richiede *identifier alignment*) rileva e blocca questa discrepanza.
