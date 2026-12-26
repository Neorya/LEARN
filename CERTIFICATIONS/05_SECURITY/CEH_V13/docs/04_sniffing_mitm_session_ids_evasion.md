# 04 — Sniffing, Social Engineering, DoS, Session Hijacking & IDS Evasion (Moduli 08–12)

Questo capitolo raggruppa i cinque moduli focalizzati sugli attacchi di rete, sull'elemento umano, sulla disponibilità dei servizi, sul furto di sessione e sulle architetture di rilevamento e difesa perimetrale.

---

## 1. Sniffing & MITM (Modulo 08)

Lo **Sniffing** consiste nell'intercettazione e nell'analisi dei pacchetti in transito su un segmento di rete ponendo la scheda di rete in **Promiscuous Mode** (su reti cablate) o **Monitor Mode** (su Wi-Fi).

### 1.1 Sniffing Passivo vs Attivo
| Tipologia | Ambiente Tipico | Funzionamento |
| :--- | :--- | :--- |
| **Passivo** | Hub (broadcast) o porta SPAN/Mirror di uno switch | Ascolto silenzioso senza iniettare traffico in rete; difficile da rilevare. |
| **Attivo** | Reti switchate (Layer 2 moderno) | Iniezione di pacchetti manipolati per deviare il traffico verso l'analista/attaccante (es. ARP Spoofing, MAC Flooding, DHCP Starvation). |

### 1.2 Protocolli Vulnerabili in Chiaro vs Alternative Sicure
| Protocollo In Chiaro | Porta | Alternativa Cifrata | Porta |
| :--- | :--- | :--- | :--- |
| Telnet | 23 | **SSH** | 22 |
| HTTP | 80 | **HTTPS (TLS 1.3)** | 443 |
| FTP | 21 | **SFTP / FTPS** | 22 / 990 |
| POP3 / IMAP / SMTP | 110 / 143 / 25 | **POP3S / IMAPS / SMTPS** | 995 / 993 / 465 |
| SNMPv1 / v2c | 161 | **SNMPv3 (`authPriv`)** | 161 |

### 1.3 Meccanismi di Attacco Layer 2 e Contromisure Switch
```text
   [ Vittima ] <--- ARP Reply falsificata ("Io sono il Gateway") --- [ MITM ]
   [ Gateway ] <--- ARP Reply falsificata ("Io sono la Vittima") --- [ MITM ]
          ==> Tutto il traffico attraversa il nodo MITM prima di uscire <==
```

- **ARP Spoofing / Poisoning**: ARP è un protocollo *stateless* (senza autenticazione). Un nodo può inviare risposte ARP non richieste (*Gratuitous ARP*) per associare il proprio indirizzo MAC all'IP del gateway.
  - **Contromisura**: **DAI (Dynamic ARP Inspection)** sugli switch gestiti + **DHCP Snooping** (che costruisce la tabella di binding fidata IP-MAC-Porta).
- **MAC Flooding (CAM Table Overflow)**: Saturazione della tabella CAM dello switch con migliaia di indirizzi MAC casuali finché lo switch entra in modalità *fail-open* (comportandosi come un hub).
  - **Contromisura**: **Port Security** (limitare il numero massimo di indirizzi MAC per porta, es. `switchport port-security maximum 2`).
- **DHCP Starvation & Rogue DHCP**: Esaurimento del pool IP del server DHCP legittimo seguito dall'attivazione di un DHCP server malevolo che assegna un gateway/DNS controllato.
  - **Contromisura**: **DHCP Snooping** (solo le porte `trusted` possono inviare risposte `DHCP Offer/Ack`).
- **VLAN Hopping (Switch Spoofing / Double Tagging)**: Sfrutta porte lasciate in modalità `Dynamic Auto/Desirable` (DTP) o la VLAN nativa condivisa.
  - **Contromisura**: Disabilitare DTP (`switchport nonegotiate`), impostare porte client in `access` esplicito, cambiare la VLAN nativa (non usare VLAN 1) e taggarla.

### 1.4 Filtri Wireshark e `tcpdump` Essenziali per l'Esame
Nelle domande `312-50` e nel `CEH Practical` l'analisi PCAP è centrale. Distingui bene **Capture Filter** (sintassi BPF, usata in `tcpdump` e prima della cattura) e **Display Filter** (usata in Wireshark dopo la cattura).

```bash
# Cattura traffico su interfaccia eth0 verso file PCAP (tcpdump / BPF)
sudo tcpdump -i eth0 -w /tmp/capture.pcap "tcp port 80 or port 53"

# Analisi da terminale con tshark (estrazione query HTTP)
tshark -r /tmp/capture.pcap -Y "http.request" -T fields -e ip.src -e http.host -e http.request.uri
```

| Obiettivo di Analisi | Wireshark Display Filter |
| :--- | :--- |
| Pacchetti da/verso un IP specifico | `ip.addr == 192.168.10.50` |
| Solo richieste TCP SYN (senza ACK) — rilevamento SYN Scan | `tcp.flags.syn == 1 and tcp.flags.ack == 0` |
| Richieste HTTP POST (es. form di login) | `http.request.method == "POST"` |
| Anomalie DNS / query sospette | `dns.qry.name contains "corp"` |
| Traffico ARP (rilevamento ARP poisoning) | `arp.duplicate-address-detected or arp.opcode == 2` |
| Ricerca stringa nel payload | `frame contains "password"` |

> **Trappola d'esame**: In Wireshark l'operatore di uguaglianza è `==` (es. `ip.src == 10.0.0.1`), mentre nei Capture Filter BPF (e `tcpdump`) si usa la sintassi testuale (es. `src host 10.0.0.1 and port 443`).

---

## 2. Social Engineering (Modulo 09)

Il **Social Engineering** sfrutta la psicologia umana (principi di autorità, urgenza, scarsità, reciprocità, fiducia) per aggirare i controlli tecnici.

### 2.1 Tassonomia delle Tecniche Principali
- **Human-Based**: Impersonation, **Pretexting** (creazione di uno scenario credibile), **Tailgating / Piggybacking** (accesso fisico accodandosi a personale autorizzato), Shoulder Surfing, Dumpster Diving, Eavesdropping.
- **Computer-Based**:
  - **Phishing**: Email di massa con link o allegati malevoli.
  - **Spear Phishing**: Mirato a un singolo individuo o reparto usando dati OSINT.
  - **Whaling**: Spear phishing diretto a dirigenti di alto livello (C-level: CEO, CFO).
  - **Vishing / Smishing**: Phishing via telefono (VoIP/deepfake vocale) o SMS.
  - **Watering Hole**: Compromissione di un sito web legittimo frequentato abitualmente dal gruppo target.
  - **Business Email Compromise (BEC)**: Compromissione o spoofing di email aziendali per autorizzare bonifici fraudolenti.
- **Contromisure**: Security Awareness Training continuo, simulazioni di phishing, autenticazione **MFA FIDO2/WebAuthn** (resistente al phishing AitM), protocolli email **SPF + DKIM + DMARC (`p=reject`)**, controllo accessi fisici con *mantrap* e badge.

---

## 3. Denial of Service — DoS & DDoS (Modulo 10)

Gli attacchi **DoS/DDoS** colpiscono la **Disponibilità (Availability)** esaurendo banda di rete, risorse di stato TCP o CPU/memoria applicativa.

### 3.1 Categorie Principali
| Categoria | Livello OSI | Esempi Classici | Meccanismo |
| :--- | :--- | :--- | :--- |
| **Volumetric** | L3 / L4 | UDP Flood, ICMP Flood, **DNS/NTP/Memcached Amplification** | Satura la banda Internet usando botnet e *IP spoofing* verso server riflettori (piccola richiesta -> risposta enorme). |
| **Protocol / State Exhaustion** | L3 / L4 | **SYN Flood**, Ping of Death, Smurf, Fraggle | Esaurisce le tabelle di stato di firewall/server (es. metà handshake TCP senza mai inviare `ACK`). |
| **Application Layer** | L7 | **HTTP GET/POST Flood**, **Slowloris** | Consuma thread/socket del web server con traffico apparentemente legittimo e a bassissima banda (Slowloris mantiene aperte connessioni HTTP parziali). |

> **Trappola d'esame**: **Smurf Attack** usa **ICMP Echo Request** inviati a un indirizzo di broadcast con IP sorgente spoofato della vittima; **Fraggle Attack** è la variante identica ma basata su **UDP** (porte 7 Echo / 19 Chargen).

- **Contromisure DoS/DDoS**: **SYN Cookies** (evita allocazione memoria prima del completamento handshake), *Ingress/Egress Filtering* (**BCP 38 / uRPF** contro IP spoofing), Rate Limiting, Anycast/CDN scrubbing (Cloudflare, Akamai, AWS Shield), timeout stretti sulle connessioni HTTP lente (anti-Slowloris).

---

## 4. Session Hijacking (Modulo 11)

Il **Session Hijacking** consiste nel prendere il controllo di una sessione utente autenticata appropriandosi o prevedendo il **Session Token / Cookie** (Livello Applicativo) oppure desincronizzando i numeri di sequenza TCP (Livello Rete).

### 4.1 Tecniche Concettuali di Furto Sessione
- **Session Sniffing**: Intercettazione di cookie di sessione su HTTP non cifrato.
- **Session Fixation**: L'attaccante induce la vittima ad autenticarsi usando un `Session ID` predefinito dall'attaccante; se l'applicazione **non rigenera il Session ID al login**, l'attaccante eredita la sessione autenticata.
- **Session Sidejacking / XSS Token Theft**: Lettura di cookie privi del flag `HttpOnly` tramite script nel browser.
- **Cross-Site Request Forgery (CSRF)**: Induzione del browser della vittima a inviare richieste autenticate involontarie sfruttando l'invio automatico dei cookie.

### 4.2 Difese Obbligatorie sui Cookie di Sessione (Esame CEH)
Un header `Set-Cookie` conforme alle best practice di sicurezza deve includere:
```http
Set-Cookie: SESSIONID=<token_crittograficamente_casuale>; Secure; HttpOnly; SameSite=Strict; Path=/
```
- **`Secure`**: Il cookie viene trasmesso **solo su HTTPS**.
- **`HttpOnly`**: Impedisce l'accesso al cookie via JavaScript (`document.cookie`), mitigando il furto da XSS.
- **`SameSite=Strict` o `Lax`**: Limita l'invio del cookie nelle richieste cross-site, mitigando il **CSRF**.
- **Rigenerazione ID**: Generare sempre un nuovo token ad alta entropia al momento del login e invalidarlo lato server al logout.

---

## 5. Architetture di Difesa: IDS, IPS, Firewall, WAF & Honeypot (Modulo 12)

Il Modulo 12 analizza le difese perimetrali e di rete, i loro limiti architetturali (es. frammentazione, traffico cifrato non ispezionato) e le strategie per progettare una detection resiliente.

### 5.1 Confronto tra Tecnologie di Controllo
| Tecnologia | Posizionamento | Azione | Metodologia di Analisi |
| :--- | :--- | :--- | :--- |
| **IDS (NIDS / HIDS)** | Out-of-band (porta SPAN/TAP) | **Passivo** (solo alert e log) | Signature-based (pattern noti, es. Snort/Suricata) o Anomaly-based (deviazioni da baseline). |
| **IPS (NIPS)** | **Inline** (sul percorso del traffico) | **Attivo** (drop/reset/block) | Ispezione pacchetti in tempo reale; può causare impatto se genera falsi positivi. |
| **Firewall (Stateful / NGFW)** | Perimetro / Segmentazione | Permette o blocca flussi | NGFW integra L7 application awareness, TLS inspection e IPS integrato. |
| **WAF (Web App Firewall)** | Davanti ai Web Server (L7) | Blocca richieste HTTP anomale | Ispeziona parametri HTTP/JSON/XML contro SQLi, XSS, bot e abusi API. |
| **Honeypot / Honeynet** | Isolato in DMZ / Rete interna | **Deception** e intelligence | Sistema esca privo di dati reali; qualsiasi traffico verso di esso è intrinsecamente sospetto (altissima fedeltà di alert). |

### 5.2 Concetti di Evasione e Contromisure Difensive
Gli analisti devono conoscere i limiti classici dei sistemi di rilevamento per configurare correttamente IDS/IPS moderni:
- **Frammentazione IP / TCP Segmentation**: Dividere pacchetti su più frammenti per aggirare sistemi che non riassemblano lo stream. *Difesa*: Abilitare il **TCP stream reassembly** e normalizzazione del traffico su Suricata/Snort/NGFW.
- **Traffico Cifrato / Tunneling (DNS, ICMP, HTTPS)**: Nascondere traffico C2 o esfiltrazione dentro protocolli consentiti. *Difesa*: **TLS Inspection** controllata, monitoraggio anomalie DNS (lunghezza sottodomini, entropia, volume), egress filtering restrittivo.
- **Living off the Land / Traffico Lento**: Ridurre la frequenza delle sonde sotto le soglie di alert. *Difesa*: Correlazione su finestre temporali lunghe nel **SIEM** e telemetria endpoint (**EDR**).

### 5.3 Anatomia di una Regola Snort/Suricata (Molto Frequente all'Esame)
```text
alert tcp any any -> $HOME_NET 80 (msg:"Possibile scansione o richiesta anomala HTTP"; flow:to_server,established; content:"/admin"; http_uri; sid:1000001; rev:1;)
```
- **Rule Header**: `action` (`alert`, `drop`, `log`), `protocol` (`tcp`, `udp`, `icmp`, `ip`), `src_ip src_port`, `direction` (`->` o `<>`), `dst_ip dst_port`.
- **Rule Options**: Racchiuse tra parentesi `(...)`, separate da `;` — `msg` (descrizione alert), `content` (stringa/byte cercati), `sid` (ID univoco regola, `>= 1000000` per regole custom), `rev` (revisione).
