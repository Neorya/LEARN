# Dominio 4 — Communication and Network Security (13%)

Il Dominio 4 copre l'architettura sicura delle reti aziendali e cloud, i modelli OSI e TCP/IP, i protocolli convergenti, le VPN, Zero Trust/SASE e la mitigazione degli attacchi di rete avanzati.

---

## 4.1 Modelli OSI / TCP-IP e Protocolli Sicuri

| Livello OSI | Incapsulamento | Protocolli Chiave | Controlli di Sicurezza |
| :--- | :--- | :--- | :--- |
| **7 — Application** | Data | HTTP/S, DNS, SMTP, SSH, BGP | WAF, DNSSEC, DoH/DoT, SPF/DKIM/DMARC, RPKI |
| **6 — Presentation** | Data | TLS, X.509, codifiche | TLS 1.3, HSTS, validazione formati |
| **5 — Session** | Data | RPC, NetBIOS, SIP | Token sicuri, timeout, SIPS |
| **4 — Transport** | Segment / Datagram | TCP, UDP, QUIC | Stateful Firewall, SYN Cookies, rate limiting |
| **3 — Network** | Packet | IPv4/IPv6, ICMP, IPsec | **IPsec (AH/ESP)**, ACL, uRPF, routing autenticato |
| **2 — Data Link** | Frame | Ethernet, ARP, VLAN, 802.11 | **802.1X NAC, Port Security, DAI, DHCP Snooping, MACsec, WPA3** |
| **1 — Physical** | Bit | Fibra ottica, rame, RF | Fibra ottica (immune a EMI, difficile da intercettare), armadi chiusi |

### Protocolli Convergenti e Moderni
- **FCoE (Fibre Channel over Ethernet)** e **iSCSI**: traffico storage su reti IP/Ethernet (richiede VLAN dedicate, CHAP/IPsec e isolamento dal traffico utente).
- **MPLS (Multiprotocol Label Switching)**: instradamento tramite label per WAN multi-sede (isolamento logico, ma **non cifra** nativamente $\rightarrow$ aggiungere IPsec sopra MPLS se serve confidenzialità!).
- **SDN (Software-Defined Networking)** & **VXLAN**: disaccoppiamento tra Control Plane centralizzato (orchestratore software) e Data Plane; attenzione a proteggere rigidamente il Controller SDN (SPOF critico!).
- **CDN (Content Delivery Network)** & **Anycast**: caching globale e assorbimento attacchi DDoS volumetrici.

---

## 4.2 Architetture di Rete Sicure: Zero Trust, SASE e Segmentazione

- **Zero Trust Architecture (NIST SP 800-207)**: nessuna fiducia implicita nella LAN interna; autenticazione continua e accesso per-sessione mediato da **Policy Engine (PE)**, **Policy Administrator (PA)** e **Policy Enforcement Point (PEP)**.
- **SASE (Secure Access Service Edge)**: integra **SD-WAN** con servizi di sicurezza cloud-native (**SSE**: SWG, CASB, ZTNA, FWaaS) per proteggere una forza lavoro ibrida e distribuita.
- **Microsegmentazione**: applica policy firewall granulari a livello di singolo workload/VM/container (protegge il traffico **East-West**).
- **DMZ (Screened Subnet)**: isola i server esposti a Internet dalla LAN interna tramite firewall dual-homed o doppio firewall (preferibilmente di vendor diversi per *Defense in Depth*).
- **Firewall Evoluti**:
  - *Packet Filtering (Stateless)*: L3/L4, veloce ma cieco allo stato.
  - *Stateful Inspection*: traccia la tabella di stato TCP/UDP.
  - *Application Proxy / Circuit-Level Gateway*: termina e rigenera la connessione proteggendo la topologia interna.
  - *NGFW*: DPI Layer 7, App-ID, IPS integrato, TLS decryption.
  - *WAF*: ispezione semantica HTTP/API contro OWASP Top 10.

---

## 4.3 Canali di Comunicazione Sicuri: IPsec, TLS, Wireless e NAC

### IPsec in Profondità (Classico CISSP!)
IPsec opera a **Layer 3** ed è costituito da due protocolli principali e due modalità:
- **AH (Authentication Header — Protocollo IP 51)**: fornisce integrità, autenticità e protezione anti-replay, ma **NON fornisce confidenzialità (nessuna cifratura)** e non funziona bene con il NAT.
- **ESP (Encapsulating Security Payload — Protocollo IP 50)**: fornisce **confidenzialità (cifratura)** + integrità/autenticità + anti-replay.
- **Transport Mode**: cifra solo il payload del pacchetto IP lasciando intatto l'header IP originale (uso: *host-to-host*).
- **Tunnel Mode**: incapsula e cifra l'**intero pacchetto IP originale** dentro un nuovo pacchetto IP (uso: *VPN gateway-to-gateway / site-to-site*).
- **IKEv2 (UDP 500 / 4500 NAT-T)**: negozia le **Security Associations (SA)** e le chiavi di sessione tramite Diffie-Hellman (sostituisce IKEv1 Fase 1/Fase 2).

### Sicurezza Wireless e NAC (802.1X)
- **802.1X**: architettura con 3 ruoli — **Supplicant** (endpoint), **Authenticator** (switch/AP), **Authentication Server** (RADIUS).
- **Metodi EAP**: **EAP-TLS** (massima sicurezza: certificati reciproci client + server), **PEAP / EAP-TTLS** (certificato solo sul server + tunnel TLS per proteggere le credenziali client).
- **WPA3-Personal (SAE)** vs **WPA3-Enterprise (192-bit Suite-B + 802.1X)** + **802.11w (PMF)** contro attacchi deauth.
- **Bluetooth**: evitare pairing insicuro, disabilitare quando non usato; rischi: *Bluejacking* (invio messaggi), *Bluesnarfing* (furto dati), *Bluebugging* (controllo remoto del dispositivo).

---

## 4.4 Attacchi di Rete e Contromisure

- **Layer 2**: ARP Spoofing (*DAI + DHCP Snooping*), MAC Flooding (*Port Security*), VLAN Hopping (*disabilitare DTP + cambiare Native VLAN*).
- **Routing & DNS**:
  - **BGP Hijacking**: mitigato tramite **RPKI (Resource Public Key Infrastructure)** e filtri prefissi.
  - **DNS Spoofing / Cache Poisoning**: mitigato con **DNSSEC** (firme crittografiche). Confidenzialità DNS con **DoH/DoT**.
- **DDoS**: Volumetrici (amplificazione DNS/NTP/SSDP), Protocollo (SYN Flood $\rightarrow$ *SYN Cookies*), Applicativi (HTTP Flood/Slowloris $\rightarrow$ *WAF + Rate Limiting + CDN*).
- **Email Security**: **SPF + DKIM + DMARC (`p=reject`)** + **MTA-STS / DANE** per la cifratura obbligatoria in transito.
