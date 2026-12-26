# Dominio 5: Security Fundamentals (15%)

Il Dominio 5 affronta la sicurezza della rete a 360 gradi: concetti di rischio e minacce, AAA, VPN IPsec, Access Control List (ACL) con Wildcard Mask, protezione Layer 2 (Port Security, DHCP Snooping, DAI) e sicurezza Wireless (WPA2/WPA3).

---

## 1. Concetti Fondamentali di Sicurezza, Minacce e AAA

### Triade CIA e Terminologia
- **Confidentiality (Riservatezza):** Solo gli autorizzati accedono ai dati (cifratura, ACL).
- **Integrity (Integrità):** I dati non vengono alterati in transito o a riposo (hashing SHA-256, HMAC).
- **Availability (Disponibilità):** Servizi sempre raggiungibili (ridondanza, FHRP, protezione DDoS).
- **Terminologia:** *Vulnerability* (debolezza) → *Exploit* (tecnica/codice che la sfrutta) → *Threat* (potenziale pericolo) → *Risk* (probabilità × impatto).
- **Principi chiave:** *Least Privilege* (privilegio minimo), *Defense in Depth* (difesa a strati), *MFA* (Multi-Factor Authentication: qualcosa che sai, qualcosa che hai, qualcosa che sei).

### AAA (Authentication, Authorization, Accounting): TACACS+ vs RADIUS

| Caratteristica | TACACS+ (Cisco) | RADIUS (Standard IETF) |
| :--- | :--- | :--- |
| **Protocollo / Porta** | **TCP 49** | **UDP 1812** (Auth) / **UDP 1813** (Acct) *(legacy 1645/1646)* |
| **Cifratura Pacchetto** | **Intero payload cifrato** | **Solo la password** è cifrata |
| **Separazione A-A-A** | **Separati** (controllo granulare per singolo comando CLI!) | Autenticazione e Autorizzazione **combinate** |
| **Uso Tipico** | **Device Administration** (accesso CLI admin a router/switch) | **Network Access** (802.1X Wi-Fi, VPN utenti remoti) |

---

## 2. VPN: Site-to-Site IPsec e Remote Access

Una **VPN (Virtual Private Network)** crea un tunnel cifrato su una rete pubblica (Internet) garantendo riservatezza, integrità e autenticazione.
- **Site-to-Site VPN (IPsec):** Collega due reti aziendali tramite gateway (router/firewall). Trasparente agli utenti finali.
  - **IKE (Internet Key Exchange, UDP 500 / 4500 NAT-T):** Negozia le chiavi e le Security Association (SA) in 2 fasi (Phase 1 tunnel di controllo, Phase 2 tunnel dati IPsec).
  - **ESP (Encapsulating Security Payload — IP Proto 50):** Fornisce **cifratura (AES)** + integrità + autenticazione. *(AH, Proto 51, fornisce solo integrità, niente cifratura!)*
- **Remote Access VPN (SSL/TLS o IPsec):** Collega un singolo utente remoto (es. tramite **Cisco Secure Client / AnyConnect**) alla rete aziendale usando **TLS/HTTPS (TCP 443)** o DTLS (UDP 443).

---

## 3. Access Control Lists (ACL) IPv4 e Calcolo della Wildcard Mask

Una ACL è una lista ordinata di regole (*ACE — Access Control Entries*) valutata **dall'alto verso il basso (Top-Down)** fino al **primo match**!
- **Implicit Deny Any:** Alla fine di ogni ACL esiste una regola invisibile **`deny any`**! Se una ACL contiene solo regole `deny`, bloccherà **tutto** il traffico!

### Calcolo Rapido della Wildcard Mask
Nella Wildcard Mask, **`0` = il bit DEVE coincidere** (*match*), **`1` = ignora il bit** (*don't care*).
$$\text{Wildcard Mask} = 255.255.255.255 - \text{Subnet Mask}$$
- `/24` (`255.255.255.0`) → Wildcard **`0.0.0.255`**
- `/26` (`255.255.255.192`) → Wildcard **`0.0.0.63`**
- `/20` (`255.255.240.0`) → Wildcard **`0.0.15.255`**
- Singolo host (`/32`): `0.0.0.0` (keyword **`host 10.1.1.5`**)
- Qualsiasi IP (`/0`): `255.255.255.255` (keyword **`any`**)

### Standard ACL vs Extended ACL (Regole di Posizionamento!)

| Caratteristica | Standard ACL | Extended ACL |
| :--- | :--- | :--- |
| **Numeri** | `1–99` e `1300–1999` (o Named) | `100–199` e `2000–2699` (o Named) |
| **Cosa Filtra** | **Solo IP Sorgente** | Protocollo (IP/TCP/UDP/ICMP), IP Sorgente, IP Destinazione, **Porte Sorgente/Destinazione** |
| **Posizionamento** | **Il più vicino possibile alla DESTINAZIONE** (per non bloccare traffico legittimo verso altre reti) | **Il più vicino possibile alla SORGENTE** (per scartare subito il traffico indesiderato senza fargli attraversare la rete) |

### Configurazione Cisco IOS — Extended Named ACL
```ios
! Bloccare solo HTTP (80) dalla subnet 192.168.10.0/24 verso il server 10.0.50.10, permettere tutto il resto:
Router(config)# ip access-list extended BLOCK_WEB
Router(config-ext-nacl)# 10 deny tcp 192.168.10.0 0.0.0.255 host 10.0.50.10 eq 80
Router(config-ext-nacl)# 20 permit ip any any

! Applicazione sull'interfaccia (1 ACL per interfaccia, per protocollo, per direzione in/out):
Router(config)# interface GigabitEthernet0/0
Router(config-if)# ip access-group BLOCK_WEB in

! Applicazione di una Standard ACL sulle linee VTY (gestione SSH):
Router(config)# access-list 10 permit 10.0.99.0 0.0.0.255
Router(config)# line vty 0 15
Router(config-line)# access-class 10 in

Router# show access-lists
```

---

## 4. Sicurezza Layer 2: Port Security, DHCP Snooping e DAI

Le reti switched Layer 2 sono vulnerabili a MAC Flooding, Rogue DHCP Server e ARP Spoofing (Man-in-the-Middle). Ecco le 3 difese Cisco fondamentali per l'esame:

### 1. Port Security (Difesa contro MAC Flooding / Dispositivi non autorizzati)
Limita il numero di indirizzi MAC consentiti su una porta **Access** (default max = **1**, default violation = **Shutdown**).

| Modalità di Violazione | Scarta Frame? | Invia Syslog/SNMP? | Incrementa Contatore? | Mette Porta in `err-disabled`? |
| :--- | :---: | :---: | :---: | :---: |
| **Protect** | Sì | No | No | No |
| **Restrict** | Sì | **Sì** | **Sì** | No |
| **Shutdown** *(default)* | Sì | **Sì** | **Sì** | **Sì** (richiede `shutdown` / `no shutdown`) |

```ios
Switch(config)# interface GigabitEthernet0/1
Switch(config-if)# switchport mode access
Switch(config-if)# switchport port-security
Switch(config-if)# switchport port-security maximum 2
Switch(config-if)# switchport port-security mac-address sticky
Switch(config-if)# switchport port-security violation restrict

Switch# show port-security interface GigabitEthernet0/1
```

### 2. DHCP Snooping (Difesa contro Rogue DHCP Server & DHCP Starvation)
Divide le porte dello switch in:
- **Untrusted (default su TUTTE le porte):** Blocca i messaggi server DHCP (**Offer, ACK, NAK**); accetta solo richieste client (Discover, Request).
- **Trusted:** Configurata esplicitamente verso il vero server DHCP (e sugli uplink trunk verso gli altri switch).
- **DHCP Snooping Binding Table:** Registra automaticamente `MAC + IP + VLAN + Interfaccia + Lease` per ogni client legittimo.

```ios
Switch(config)# ip dhcp snooping
Switch(config)# ip dhcp snooping vlan 10,20
Switch(config)# no ip dhcp snooping information option   ! importante se non c'è Option 82
Switch(config)# interface GigabitEthernet0/24
Switch(config-if)# ip dhcp snooping trust
Switch(config)# interface range GigabitEthernet0/1 - 12
Switch(config-if-range)# ip dhcp snooping limit rate 15

Switch# show ip dhcp snooping binding
```

### 3. Dynamic ARP Inspection — DAI (Difesa contro ARP Spoofing / MitM)
Intercetta ogni pacchetto ARP sulle porte **Untrusted** e verifica che la coppia `IP Sorgente ↔ MAC Sorgente` corrisponda esattamente alla **DHCP Snooping Binding Table** (o a una ARP ACL statica per host con IP statico). Se non coincide, **scarta il pacchetto ARP**!
```ios
Switch(config)# ip arp inspection vlan 10,20
Switch(config)# interface GigabitEthernet0/24
Switch(config-if)# ip arp inspection trust
Switch# show ip arp inspection statistics
```

> **Edge-Case DAI & Port Security (Trappole d'Esame):**
> - **Host con IP statico sotto DAI:** Non comparendo nella DHCP Snooping Binding Table, DAI scarterà i suoi pacchetti ARP. Soluzione: configurare una **`arp access-list`** statica (`permit ip host <IP> mac host <MAC>`) e applicarla con `ip arp inspection filter <NOME_ACL> vlan <ID>`.
> - **Ripristino automatico `err-disabled`:** Oltre al reset manuale (`shutdown` / `no shutdown`), è possibile abilitare il recupero automatico: `errdisable recovery cause psecure-violation` (o `bpduguard`) e `errdisable recovery interval 300`.
> - **Ordine ACL + NAT:** In uscita (`inside` → `outside`), la **Input ACL** sulla LAN vede l'IP **privato**, mentre la **Output ACL** sulla WAN vede già l'IP **pubblico tradotto** dal NAT! Applicare sempre le Extended ACL in ingresso (`in`) sull'interfaccia LAN.

---

## 5. Sicurezza Wireless: WPA2, WPA3 e 802.1X

| Standard | Cifratura / Integrità | Modalità Personal (PSK/SAE) | Modalità Enterprise (802.1X) |
| :--- | :--- | :--- | :--- |
| **WEP / WPA (TKIP)** | RC4 (Obsoleti/Compromessi) | Mai usare | Mai usare |
| **WPA2** (802.11i) | **AES-CCMP** | Pre-Shared Key (vulnerabile a offline dictionary attack) | **802.1X / EAP** + server **RADIUS** (credenziali individuali/certificati) |
| **WPA3** (Attuale) | **AES-GCMP** (192-bit in Enterprise) | **SAE (Simultaneous Authentication of Equals / Dragonfly)**: blocca attacchi offline + **Forward Secrecy** + **PMF obbligatorio** | 802.1X / EAP con suite crittografica 192-bit |

- **802.1X Ruoli:** **Supplicant** (client/PC) → **Authenticator** (Switch o AP/WLC) → **Authentication Server** (Server **RADIUS**, es. Cisco ISE).

---

## Riepilogo Rapido per l'Esame (Dominio 5)
- **TACACS+** = TCP 49, cifra tutto, separa AAA, ideale per **Device Admin**; **RADIUS** = UDP 1812/1813, cifra solo password, ideale per **802.1X / Network Access**.
- **Standard ACL** = vicino alla **Destinazione**; **Extended ACL** = vicino alla **Sorgente**; sempre `implicit deny any` alla fine.
- **Port Security:** `Protect` (scarta silenziosamente), `Restrict` (scarta + log + contatore), `Shutdown` (default, porta in `err-disabled`).
- **DHCP Snooping** costruisce la **Binding Table** che viene poi usata da **DAI** per bloccare l'ARP Spoofing; le porte verso il server DHCP e gli uplink vanno marcate `trust`.
- **WPA3 Personal** usa **SAE** (protegge da attacchi a dizionario offline) e richiede **PMF** (Protected Management Frames).
