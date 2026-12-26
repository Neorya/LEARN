# Dominio 4: Network Security (14%)

Il Dominio 4 (14% dell'esame N10-009) copre i principi di sicurezza logica e fisica, controllo degli accessi, difesa perimetrale e interna, riconoscimento degli attacchi di rete più diffusi e hardening dei dispositivi.

---

## 1. Principi di Sicurezza, Zero Trust, AAA e 802.1X

### Concetti Chiave
- **Triade CIA:** *Confidentiality* (cifratura), *Integrity* (hash SHA-256, firme digitali), *Availability* (ridondanza, protezione DDoS).
- **Defense in Depth (Difesa in Profondità):** Applicare controlli di sicurezza multipli e stratificati (fisico, perimetrale, rete interna, host, applicazione, dati).
- **Least Privilege & Separation of Duties:** Concedere solo i permessi minimi necessari; dividere operazioni critiche tra più persone.
- **Zero Trust Architecture (ZTA):** *"Never trust, always verify"*. Nessun utente o dispositivo è attendibile per il solo fatto di trovarsi dentro la LAN aziendale; ogni richiesta viene autenticata, autorizzata e verificata continuamente (micro-segmentazione, verifica postura del dispositivo).

### Autenticazione, Autorizzazione, Accounting (AAA) e NAC
- **RADIUS (UDP 1812/1813):** Standard aperto, cifra solo la password, usato per **802.1X** (Wi-Fi Enterprise, porte Ethernet) e VPN utenti.
- **TACACS+ (TCP 49):** Proprietario Cisco, cifra tutto il pacchetto, autorizza singoli comandi, usato per **amministrazione CLI** di router/switch.
- **IEEE 802.1X (Port-Based Network Access Control):** Blocca la porta switch/AP finché il **Supplicant** (client) non si autentica tramite l'**Authenticator** (Switch/AP) presso il server **RADIUS**.
- **NAC (Network Access Control):** Oltre all'identità, verifica la **postura di sicurezza** dell'endpoint (antivirus aggiornato, OS patchato, firewall attivo) prima di ammetterlo in rete; i dispositivi non conformi vengono spostati in una **Quarantine VLAN**.
- **PKI (Public Key Infrastructure):** Certificati digitali X.509 emessi da una **CA (Certificate Authority)** per TLS/HTTPS, VPN, 802.1X EAP-TLS.

---

## 2. Segmentazione, Firewall, IDS/IPS e Sicurezza Layer 2

### Controlli Perimetrali e di Segmentazione
- **Screened Subnet (DMZ):** Zona di rete isolata tra firewall esterno e interno che ospita servizi esposti a Internet (Web Server, Mail Gateway, DNS pubblico), proteggendo la LAN interna in caso di compromissione.
- **Air-Gapped Network:** Rete fisicamente disconnessa da Internet (ambienti industriali SCADA/OT, difesa).
- **Stateful Firewall vs NGFW:**
  - *Stateless (ACL):* Valuta ogni pacchetto isolatamente (IP/porte).
  - *Stateful:* Mantiene una tabella delle sessioni attive (consente automaticamente il traffico di ritorno).
  - *NGFW (Layer 7):* Deep Packet Inspection (DPI), riconoscimento applicazioni, IPS integrato, filtraggio URL/SSL inspection.
- **IDS vs IPS:**
  - **IDS (Intrusion Detection System):** Passivo (collegato via SPAN/TAP), **rileva e genera alert** ma non blocca.
  - **IPS (Intrusion Prevention System):** Inline nel percorso del traffico, **rileva e blocca attivamente** i pacchetti malevoli.
- **Proxy Server (Forward vs Reverse):** Il *Forward Proxy* protegge i client in uscita (caching, content filtering); il *Reverse Proxy* protegge i server web in ingresso (TLS termination, WAF, load balancing).

### Difese Layer 2 sugli Switch
- **Port Security:** Limita i MAC autorizzati su una porta switch (mitiga MAC Flooding e dispositivi non autorizzati).
- **DHCP Snooping:** Blocca **Rogue DHCP Server** marcando le porte client come *untrusted* e solo quella del server legittimo come *trusted*.
- **Dynamic ARP Inspection (DAI):** Verifica i pacchetti ARP contro la DHCP Snooping Binding Table (mitiga **ARP Poisoning / Spoofing**).
- **BPDU Guard / Root Guard:** Impediscono la manipolazione della topologia Spanning Tree.

---

## 3. Attacchi di Rete Comuni e Contromisure

| Attacco | Meccanismo | Contromisura Principale |
| :--- | :--- | :--- |
| **DoS / DDoS** | Esaurimento banda (amplificazione DNS/NTP) o risorse (SYN Flood) | Rate limiting, scrubbing/CDN anti-DDoS, SYN cookies |
| **ARP Poisoning / Spoofing** | Invio di ARP reply falsificate per dirottare traffico (MitM) | **DAI (Dynamic ARP Inspection)** + DHCP Snooping |
| **DNS Poisoning / Spoofing** | Inserimento record IP falsi nella cache DNS | **DNSSEC**, DoH/DoT |
| **VLAN Hopping** | *Switch Spoofing* (DTP) o *Double Tagging* (Native VLAN 1) | Disabilitare DTP (`nonegotiate`), cambiare Native VLAN, porte non usate in VLAN parcheggio |
| **Rogue AP / Evil Twin** | AP non autorizzato (Rogue) o con stesso SSID aziendale (Evil Twin) | WIDS/WIPS, **802.1X (EAP-TLS)** con verifica certificato server, site survey periodici |
| **Deauthentication Attack** | Invio frame deauth 802.11 spoofati per disconnettere client Wi-Fi | **WPA3 / PMF (802.11w Protected Management Frames)** |
| **On-Path (MitM)** | Intercettazione e modifica del traffico tra due host | TLS/HTTPS, SSH, IPsec VPN, DAI |
| **Social Engineering / Phishing** | Manipolazione psicologica (Phishing, Vishing, Tailgating) | Formazione continua, MFA, badge/mantrap fisici |

---

## 4. Hardening dei Dispositivi e Sicurezza Fisica

### Checklist di Hardening di Rete
1. **Cambiare tutte le credenziali di default** e usare password complesse + MFA.
2. **Disabilitare protocolli in chiaro e servizi inutilizzati:** No Telnet, HTTP, FTP, SNMPv1/v2c → usare **SSHv2, HTTPS, SFTP, SNMPv3 (`authPriv`)**.
3. **Disabilitare porte switch non utilizzate** (`shutdown`) e assegnarle a una VLAN isolata (*blackhole/parking VLAN*).
4. **Applicare patch firmware/OS** regolarmente (seguendo il processo di Change Management).
5. **Limitare l'accesso di gestione** tramite ACL su VTY/interfaccia di management (Management VLAN dedicata).

### Sicurezza Fisica (Data Center e Armadi MDF/IDF)
- **Controllo Accessi:** Badge RFID, biometria, **Access Control Vestibule (Mantrap)** contro il *Tailgating / Piggybacking*, registri visitatori.
- **Monitoraggio:** Telecamere CCTV, sensori di movimento, **Tamper Detection** (allarmi su apertura rack), lucchetti/armadi chiusi a chiave.
