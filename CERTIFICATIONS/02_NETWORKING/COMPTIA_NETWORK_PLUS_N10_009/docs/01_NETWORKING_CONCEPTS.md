# Dominio 1: Networking Concepts (23%)

Il Dominio 1 (23% dell'esame N10-009) stabilisce il linguaggio comune del networking: il modello OSI, i dispositivi di rete, le porte TCP/UDP, i mezzi fisici rame e fibra, le moderne architetture cloud/SD-WAN, il subnetting IPv4/IPv6 e i servizi core DNS, DHCP e NTP.

---

## 1. Modello OSI (7 Livelli) e Incapsulamento

| Livello | Nome | PDU | Funzione Principale | Esempi di Protocolli / Dispositivi |
| :-: | :--- | :--- | :--- | :--- |
| **7** | **Application** | Data | Interfaccia tra applicazioni utente e rete | HTTP/S, DNS, DHCP, SMTP, SSH, SNMP, RDP |
| **6** | **Presentation** | Data | Formattazione, codifica, compressione, **cifratura** | TLS/SSL, JPEG, UTF-8, ASCII, MIME |
| **5** | **Session** | Data | Apertura, gestione e chiusura di sessioni/dialoghi | NetBIOS, RPC, SIP, PPTP |
| **4** | **Transport** | **Segment** (TCP) / **Datagram** (UDP) | Comunicazione end-to-end, porte, controllo flusso/errori | **TCP**, **UDP** |
| **3** | **Network** | **Packet** | Indirizzamento logico (IP) e **Routing** tra reti | Router, Switch L3; IPv4, IPv6, ICMP, OSPF, BGP, IPsec |
| **2** | **Data Link** | **Frame** | Indirizzamento fisico (**MAC**), controllo accesso al mezzo (LLC + MAC) | Switch L2, Bridge, NIC; Ethernet (802.3), 802.1Q, Wi-Fi (802.11), ARP |
| **1** | **Physical** | **Bits** | Trasmissione segnali elettrici, ottici o radio sul mezzo fisico | Hub, Repeater, Media Converter, Cavi rame/fibra, Patch Panel |

**Incapsulamento (Mittente L7 → L1):** Ogni livello aggiunge il proprio header (e a L2 anche il trailer FCS). **Decapsulamento (Destinatario L1 → L7):** Ogni livello legge e rimuove il proprio header.
- **MTU (Maximum Transmission Unit):** Dimensione massima di un pacchetto IP in un frame Ethernet standard = **1500 byte** (frame Ethernet totale 1518 byte, 1522 con tag 802.1Q). I **Jumbo Frames** arrivano fino a **9000 byte** (usati in SAN/iSCSI/Data Center).

---

## 2. Porte e Protocolli Comuni (Da Memorizzare per N10-009!)

| Porta | Protocollo | Trasporto | Funzione |
| :---: | :--- | :---: | :--- |
| **20 / 21** | FTP | TCP | File Transfer (20 Data, 21 Control — **in chiaro**) |
| **22** | SSH / SFTP / SCP | TCP | Gestione remota e trasferimento file **cifrati** |
| **23** | Telnet | TCP | Gestione remota **in chiaro** (obsoleto/insicuro) |
| **25** | SMTP | TCP | Invio email server-to-server (cifrato: SMTPS 465 / STARTTLS 587) |
| **53** | DNS | UDP / TCP | Risoluzione nomi (UDP query; TCP zone transfer / DNSSEC) |
| **67 / 68** | DHCP | UDP | Assegnazione IP dinamica (67 Server, 68 Client) |
| **69** | TFTP | UDP | Trasferimento file leggero senza autenticazione |
| **80 / 443** | HTTP / HTTPS | TCP | Web (443 cifrato con TLS) |
| **110 / 995** | POP3 / POP3S | TCP | Scaricamento email (995 TLS) |
| **123** | NTP | UDP | Sincronizzazione orologi di rete |
| **143 / 993** | IMAP / IMAPS | TCP | Gestione email sincronizzata su server (993 TLS) |
| **161 / 162** | SNMP | UDP | Monitoraggio (161 Polling; 162 Trap/Inform) |
| **389 / 636** | LDAP / LDAPS | TCP | Servizi directory (Active Directory; 636 TLS) |
| **445** | SMB / CIFS | TCP | Condivisione file e stampanti Windows |
| **514** | Syslog | UDP | Raccolta centralizzata dei log (TCP 6514 con TLS) |
| **1433 / 3306** | MS SQL / MySQL | TCP | Database relazionali |
| **3389** | RDP | TCP / UDP | Remote Desktop Protocol (Windows) |
| **5060 / 5061** | SIP | UDP / TCP | Segnalazione VoIP (5061 cifrato TLS) |

---

## 3. Cablaggi in Rame, Fibra Ottica (SMF/MMF) e Transceiver

### Cablaggio in Rame Twisted Pair (UTP / STP)
- **UTP (Unshielded Twisted Pair):** Economico, flessibile, più soggetto a interferenze elettromagnetiche (EMI).
- **STP / FTP (Shielded / Foiled):** Schermato contro EMI/RFI (ambienti industriali); richiede corretta messa a terra.
- **Plenum vs PVC (Riser):** I cavi **Plenum (CMP)** hanno guaina ignifuga a bassa emissione di fumi tossici — **obbligatori nei controsoffitti e condotti di aerazione**!

| Categoria | Velocità Max | Distanza Max | Frequenza | Note Principali |
| :--- | :--- | :---: | :---: | :--- |
| **Cat 5e** | 1 Gbps (`1000BASE-T`) | 100 m | 100 MHz | Standard minimo legacy |
| **Cat 6** | 1 Gbps (100 m) / 10 Gbps (**55 m**) | 100 m / 55 m | 250 MHz | Separatore interno anti-crosstalk |
| **Cat 6A** | **10 Gbps (`10GBASE-T`)** | **100 m** | 500 MHz | **Raccomandato per 10G su 100 m** |
| **Cat 7 / 7A** | 10 Gbps | 100 m | 600–1000 MHz | Schermatura S/FTP, connettori GG45/TERA |
| **Cat 8** | **25 / 40 Gbps** | **30 m** | 2000 MHz | Solo Data Center (Top-of-Rack ↔ Server) |

- **Standard di terminazione RJ45:** **T568A** (Bianco-Verde, Verde, Bianco-Arancio, Blu, Bianco-Blu, Arancio, Bianco-Marrone, Marrone) vs **T568B** (scambia le coppie Verde e Arancio: Bianco-Arancio, Arancio...).
- **Cavo Dritto (Straight-Through):** T568B–T568B. **Cavo Incrociato (Crossover):** T568A–T568B.
- **Twinax / DAC (Direct Attach Copper):** Cavo coassiale ad alta velocità (10/25/40/100 Gbps) con connettori SFP+/QSFP integrati per collegamenti brevi (fino a 5–7 m) dentro lo stesso rack.

### Fibra Ottica: Single-Mode (SMF) vs Multi-Mode (MMF)

| Caratteristica | Multi-Mode Fiber (MMF) | Single-Mode Fiber (SMF) |
| :--- | :--- | :--- |
| **Core / Cladding** | **50/125 µm** (OM3/OM4/OM5) o 62.5/125 µm (OM1) | **9/125 µm** (OS1/OS2) |
| **Sorgente Ottica** | LED / **VCSEL** (850 nm, 1300 nm) | **Laser** (1310 nm, 1550 nm) |
| **Distanza 10 Gbps** | OM3: 300 m / OM4: 400–550 m | **10 km (LR), 40 km (ER), 80 km (ZR)** |
| **Guaina Standard** | Arancione (OM1/2), **Acqua** (OM3/4), Verde Lime (OM5) | **Giallo** |
| **Dispersione Modale** | Presente (limita la distanza) | Assente (un solo raggio/modo) |

- **Connettori Fibra Ottica:**
  - **LC (Lucent Connector):** Piccolo formato (SFF), a scatto, il più usato sui moduli SFP/SFP+.
  - **SC (Subscriber / Standard Connector):** Quadrato push-pull (usato spesso su patch panel e FTTH).
  - **ST (Straight Tip):** A baionetta (twist-lock), legacy.
  - **MPO / MTP:** Connettore multi-fibra (12 o 24 fibre insieme) per collegamenti **40G / 100G / 400G** nei Data Center.
- **Politura (Polish):** **UPC** (blu, piatta) vs **APC** (**verde**, inclinata a 8° per ridurre la riflessione posteriore — *non mischiare mai UPC e APC!*).
- **Transceiver Modulari:** **SFP** (1 Gbps), **SFP+** (10 Gbps), **SFP28** (25 Gbps), **QSFP+** (40 Gbps), **QSFP28** (100 Gbps). **BiDi (Bidirectional):** Trasmette e riceve su una **singola fibra** usando due lunghezze d'onda diverse (WDM).

---

## 4. Architetture Moderne: Cloud, SD-WAN, SASE, Zero Trust

- **Modelli Cloud:** **IaaS** (VM, VPC, storage), **PaaS** (piattaforma runtime gestita), **SaaS** (applicazioni pronte). Deployment: Public, Private, Hybrid, Multi-Cloud.
- **VPC (Virtual Private Cloud):** Rete virtuale isolata in cloud con subnet pubbliche/private, Internet Gateway, NAT Gateway, Security Groups (stateful) e Network ACL (stateless).
- **SD-WAN:** Separa il controllo dal trasporto WAN, aggregando MPLS, fibra broadband e 5G con instradamento dinamico basato sulle prestazioni delle applicazioni (*application-aware routing*).
- **SASE (Secure Access Service Edge):** Convergenza cloud-native di **SD-WAN** + funzioni di sicurezza (**SSE**: SWG, CASB, FWaaS, ZTNA).
- **Spine-Leaf:** Architettura Data Center a 2 livelli con latenza uniforme per traffico **East-West** (server-to-server) e **North-South** (client-to-server).

---

## 5. Subnetting IPv4 (Magic Number, VLSM) e IPv6

### Regole Rapide IPv4 e Tabella CIDR d'Esame
- **Privati (RFC 1918):** `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`.
- **APIPA:** `169.254.0.0/16` (fallimento DHCP). **Loopback:** `127.0.0.0/8`. **CGNAT (RFC 6598):** `100.64.0.0/10`.
- **Magic Number:** $\text{Block Size} = 256 - \text{Ottetto Mask}$.
  - Esempio `192.168.50.100/27`: Mask `255.255.255.224` → Magic = $256 - 224 = 32$. Multipli: `0, 32, 64, 96, 128`. `100` cade nella subnet **`192.168.50.96/27`** (Host `.97`–`.126`, Broadcast `.127`, 30 host utilizzabili).
- **VLSM:** Suddivisione in sottoreti di dimensione variabile partendo sempre dal requisito con **più host**.

| CIDR | Subnet Mask | Block Size (Magic) | Indirizzi Totali | Host Utilizzabili ($2^h - 2$) | Uso Tipico |
| :-: | :--- | :-: | :-: | :-: | :--- |
| **`/24`** | `255.255.255.0` | `1` (3° ott.) | 256 | **254** | LAN standard uffici |
| **`/25`** | `255.255.255.128` | `128` | 128 | **126** | Metà /24 (due reparti) |
| **`/26`** | `255.255.255.192` | `64` | 64 | **62** | DMZ / Piccola filiale |
| **`/27`** | `255.255.255.224` | `32` | 32 | **30** | Subnet server / Management |
| **`/28`** | `255.255.255.240` | `16` | 16 | **14** | Piccola subnet firewall/DMZ |
| **`/29`** | `255.255.255.248` | `8` | 8 | **6** | Blocco IP pubblici ISP |
| **`/30`** | `255.255.255.252` | `4` | 4 | **2** | Link Point-to-Point router-router |
| **`/32`** | `255.255.255.255` | `1` | 1 | **1 (Host Route)** | Interfacce Loopback / Firewall |

### IPv6 Fondamentale (con Esempio EUI-64)
- **128 bit** (8 hextet hex). Nessun Broadcast (solo Unicast, Multicast `ff00::/8`, Anycast).
- **GUA:** `2000::/3`; **ULA:** `fc00::/7` (`fd00::/8`); **Link-Local:** `fe80::/10` (obbligatorio su ogni interfaccia); **Loopback:** `::1/128`.
- **SLAAC + NDP:** I router inviano **RA (Router Advertisement)**; gli host si autoconfigurano con prefisso `/64` + Interface ID (casuale Privacy Extensions o **EUI-64**).
  - **Esempio EUI-64:** MAC `00:1A:2B:3C:4D:5E` → dividi a metà e inserisci `FF:FE` → `001A:2BFF:FE3C:4D5E` → inverti il 7° bit del primo byte (`00` = `00000000` → `00000010` = `02`) → Interface ID **`021a:2bff:fe3c:4d5e`** → Link-Local **`fe80::21a:2bff:fe3c:4d5e`**.

---

## 6. Servizi Core di Rete: DNS, DHCP, NTP e IPAM

### Record DNS Fondamentali (Domanda Certa all'Esame!)

| Tipo Record | Funzione |
| :---: | :--- |
| **A** | Risolve FQDN → indirizzo **IPv4** |
| **AAAA** | Risolve FQDN → indirizzo **IPv6** |
| **CNAME** | Alias da un nome canonico a un altro nome (es. `www` → `web01.azienda.it`) |
| **MX** | Mail Exchanger: indica i server di posta del dominio (con priorità: **numero più basso = priorità più alta**) |
| **PTR** | Pointer: **Reverse Lookup** (risolve IP → FQDN, usato per anti-spam e log) |
| **TXT** | Testo libero usato per verifica domini e sicurezza email (**SPF**, **DKIM**, **DMARC**) |
| **NS / SOA** | Name Server autorevoli del dominio / Start of Authority (serial, refresh, retry, TTL) |
| **SRV** | Localizza servizi specifici con porta e protocollo (es. Active Directory Kerberos/LDAP, SIP) |

- **DNS Sicuro:** **DNSSEC** (firma crittografica anti-spoofing), **DoH** (DNS over HTTPS, TCP 443), **DoT** (DNS over TLS, TCP 853).

### DHCP, NTP e IPAM
- **DHCP (UDP 67/68):** **DORA** (Discover, Offer, Request, Acknowledge). **Scope** (pool IP), **Exclusion** (IP esclusi dal pool per server/router), **Reservation** (IP fisso legato al MAC address), **Lease Time**, **DHCP Relay** (inoltra broadcast tra subnet diverse).
- **NTP (UDP 123):** Sincronizza l'ora a livelli **Stratum** (0 atomico → 1..15); **NTS (Network Time Security)** aggiunge autenticazione/cifratura. **PTP (Precision Time Protocol, IEEE 1588):** Precisione al sub-microsecondo (trading finanziario, 5G).
- **IPAM (IP Address Management):** Piattaforma centralizzata che integra gestione indirizzi IP, DNS e DHCP eliminando fogli Excel manuali e conflitti IP.
