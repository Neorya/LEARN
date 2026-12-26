# Dominio 6 — Network and Communications Security (16%)

Il Dominio 6 (insieme al Dominio 1 il più pesante dell'esame SSCP) copre la sicurezza dei modelli OSI/TCP-IP, le difese contro attacchi Layer 2/3/4/7, la segmentazione, le VPN, le reti wireless e la protezione dei protocolli infrastrutturali.

---

## 6.1 Modello OSI e Sicurezza per Livello

| Livello OSI | Unità / Protocolli | Minacce Tipiche | Contromisure Principali |
| :--- | :--- | :--- | :--- |
| **7 — Application** | HTTP/S, DNS, SMTP, SSH | SQLi, XSS, DDoS L7, DNS Spoofing | WAF, TLS 1.3, DNSSEC, SPF/DKIM/DMARC |
| **6 — Presentation** | TLS, JSON, codifiche | Attacchi di parsing, SSL Stripping | Cifratura forte, HSTS, validazione formati |
| **5 — Session** | NetBIOS, RPC, sessioni web | Session Hijacking, Replay | Token casuali, timeout sessione, cookie Secure/HttpOnly |
| **4 — Transport** | TCP, UDP | SYN Flood, Port Scanning | SYN Cookies, Stateful Firewall, Rate Limiting |
| **3 — Network** | IP, ICMP, BGP, IPsec | IP Spoofing, Smurf, BGP Hijacking | IPsec, uRPF, ACL, RPKI, anti-spoofing ingress/egress |
| **2 — Data Link** | Ethernet, ARP, VLAN, 802.11 | ARP Spoofing, MAC Flooding, VLAN Hopping | **Port Security, DAI, DHCP Snooping, 802.1X, WPA3** |
| **1 — Physical** | Cavi, fibra, RF | Wiretapping, jamming, taglio cavi | Cablaggio schermato, armadi chiusi, IDS wireless |

---

## 6.2 Difese di Rete Layer 2 e Segmentazione

### Hardening degli Switch (Layer 2)
- **MAC Flooding** (satura la tabella CAM trasformando lo switch in un hub): mitigato con **Port Security** (limite massimo di indirizzi MAC per porta).
- **ARP Spoofing / Poisoning** (attacco On-Path / MITM locale): mitigato con **DAI (Dynamic ARP Inspection)** combinato con **DHCP Snooping**.
- **Rogue DHCP Server**: mitigato con **DHCP Snooping** (solo le porte *trusted* verso il vero server DHCP possono rispondere con `DHCP Offer`).
- **VLAN Hopping** (switch spoofing / double tagging): mitigato disabilitando **DTP (Dynamic Trunking Protocol)**, impostando manualmente le porte di accesso e cambiando la **Native VLAN** da VLAN 1 a una VLAN inutilizzata.
- **802.1X (NAC — Network Access Control)**: autentica il *Supplicant* (client) tramite l'*Authenticator* (switch/AP) verso l'*Authentication Server* (RADIUS) prima di aprire la porta di rete.

### Architetture di Segmentazione e Difesa Perimetrale
- **DMZ (Screened Subnet)**: ospita servizi esposti al pubblico (Web Server, Mail Relay, Reverse Proxy) isolati sia da Internet che dalla LAN interna (idealmente tramite due firewall di vendor diversi).
- **VLAN & Microsegmentazione**: separazione logica di reparti, server DB, rete di management (*Out-of-Band*), Guest e IoT/OT per contenere il **movimento laterale (East-West)**.
- **Firewall**: Stateless, Stateful, **NGFW** (DPI Layer 7, App-ID, IPS integrato), **WAF** (protezione app HTTP/API).
- **IDS vs IPS**: IDS (passivo via SPAN/TAP, rileva) vs IPS (inline, rileva e blocca). *Fail-Open* (favorisce Availability) vs *Fail-Closed* (favorisce Security/Confidentiality).

---

## 6.3 Accesso Remoto, VPN e Wireless Security

### VPN e Accesso Remoto Sicuro
- **IPsec VPN**: usa **IKEv2** per negoziare le Security Associations (SA) e **ESP** per cifrare e autenticare il traffico (modalità *Tunnel* per site-to-site, *Transport* per host-to-host).
- **SSL/TLS VPN**: usa TCP 443 (attraversa facilmente firewall/NAT), ideale per utenti remoti (clientless o client-based).
- **WireGuard**: VPN moderna basata su crittografia avanzata (ChaCha20-Poly1305, Curve25519), leggera e ad alte prestazioni.
- **ZTNA (Zero Trust Network Access)**: sostituisce le VPN tradizionali concedendo accesso per-applicazione verificato continuamente invece dell'accesso all'intera rete LAN.
- **Split Tunneling vs Full Tunneling**: il *Full Tunnel* instrada tutto il traffico del client attraverso la VPN aziendale (più sicuro, ispezionabile dal firewall/DLP aziendale); lo *Split Tunnel* invia direttamente su Internet il traffico non aziendale (rischio di bypass dei controlli).

### Sicurezza Wireless (Wi-Fi)
- **WPA3-Personal**: utilizza **SAE (Simultaneous Authentication of Equals)** con protezione contro attacchi dizionario offline e Forward Secrecy.
- **WPA3-Enterprise**: utilizza **802.1X + EAP-TLS** (certificati digitali su client e server) con cifratura a 192 bit (Suite-B).
- **Minacce Wireless**: *Evil Twin* (AP falso con stesso SSID), *Rogue AP* (AP non autorizzato collegato alla LAN), *Deauthentication Attack* (mitigato da **802.11w Protected Management Frames**, obbligatorio in WPA3).
- **WIDS / WIPS**: rilevano e contengono automaticamente Rogue AP ed Evil Twin.

---

## 6.4 Sicurezza dei Protocolli Infrastrutturali

- **DNS Security**:
  - **DNSSEC**: firma crittograficamente i record DNS per prevenire **DNS Spoofing / Cache Poisoning** (garantisce integrità/autenticità, **non** confidenzialità).
  - **DoH (DNS over HTTPS — porta 443)** e **DoT (DNS over TLS — porta 853)**: cifrano le query DNS in transito per garantire la **confidenzialità**.
- **Email Security**: **SPF** (IP mittenti autorizzati), **DKIM** (firma crittografica del messaggio), **DMARC** (allineamento, policy `reject/quarantine` e report), **STARTTLS / MTA-STS** (cifratura server-to-server).
- **VoIP Security**: **SIPS/TLS** per proteggere la segnalazione SIP e **SRTP** per cifrare il flusso audio/video RTP; segmentare i telefoni IP in una **Voice VLAN** dedicata.
- **Mitigazione DDoS**: Content Delivery Network (CDN), scrubbing center cloud, rate limiting, SYN Cookies, Anycast routing.

---

## 6.5 Comandi Diagnostici di Rete e Trappole d'Esame (Dominio 6)

```bash
# Verifica firma crittografica DNSSEC (flag 'ad' = Authenticated Data)
dig +dnssec +multi cloudflare.com A

# Cattura traffico mirato (es. anomalie ARP o handshake TLS/IPsec) con tcpdump
tcpdump -i eth0 -nn "arp or (udp port 500 or udp port 4500)" -c 50

# Verifica porte TCP/UDP in ascolto e processi associati (Hardening host)
ss -tulnp
```

> **Trappole d'Esame Dominio 6**:
> - **DNSSEC** protegge l'**integrità** (anti-spoofing), ma **non cifra** le query; per la **confidenzialità** servono **DoH (443)** o **DoT (853)**.
> - **IPsec AH** non funziona attraverso dispositivi **NAT** perché autentica anche l'header IP esterno; in presenza di NAT usare **ESP + NAT-T (UDP 4500)**.
> - **VLAN Hopping**: non basta cambiare solo la Native VLAN, occorre anche disabilitare **DTP** (`switchport nonegotiate`) e forzare `switchport mode access` sulle porte utente. Configurazioni Cisco complete in [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
