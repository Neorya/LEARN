# Dominio 1: Network Fundamentals (20%)

Il Dominio 1 costituisce le fondamenta di tutta l'ingegneria di rete Cisco. Una padronanza assoluta dell'incapsulamento, dei dispositivi di rete, del subnetting IPv4 e dell'indirizzamento IPv6 è indispensabile per affrontare l'intero esame CCNA 200-301.

---

## 1. Modelli OSI e TCP/IP e Processo di Incapsulamento

### Confronto tra Modello OSI (7 livelli) e Modello TCP/IP (4/5 livelli)

| Livello OSI | Nome Livello OSI | PDU (Protocol Data Unit) | Modello TCP/IP (RFC 1122) | Dispositivi / Protocolli Principali |
| :-: | :--- | :--- | :--- | :--- |
| **7** | Application | Data | Application | HTTP/HTTPS, DNS, DHCP, SSH, SNMP, SMTP, FTP |
| **6** | Presentation | Data | Application | TLS/SSL, JPEG, ASCII, UTF-8, compressione |
| **5** | Session | Data | Application | NetBIOS, RPC, gestione dialoghi/sessioni |
| **4** | Transport | **Segment** (TCP) / **Datagram** (UDP) | Transport | TCP, UDP (Porte 0–65535) |
| **3** | Network | **Packet** | Internet | Router, Switch L3; IPv4, IPv6, ICMP, OSPF, IPsec |
| **2** | Data Link | **Frame** | Network Access | Switch L2, Bridge, NIC; Ethernet (802.3), 802.1Q, Wi-Fi (802.11), ARP |
| **1** | Physical | **Bits** | Network Access | Hub, Repeater, Cavi rame/fibra, Transceiver SFP |

> **Regola mnemonica OSI (dal livello 7 al livello 1):** *All People Seem To Need Data Processing* (Application, Presentation, Session, Transport, Network, Data Link, Physical).

### Processo di Incapsulamento e Decapsulamento Passo-Passo

Quando un host A (`192.168.1.10`, MAC `AAAA.AAAA.AAAA`) invia una richiesta HTTP a un server B (`10.0.0.50`, MAC `BBBB.BBBB.BBBB`) attraverso un router R1:

1. **Livello 7–5 (Application):** Il browser genera i dati HTTP (`GET /index.html HTTP/1.1`).
2. **Livello 4 (Transport):** Viene aggiunto l'**Header TCP** con Porta Sorgente effimera (es. `51422`) e Porta Destinazione `80`. Il dato diventa un **Segmento**.
3. **Livello 3 (Network):** Viene aggiunto l'**Header IP** con IP Sorgente `192.168.1.10` e IP Destinazione `10.0.0.50`. Il segmento diventa un **Pacchetto**.
4. **Livello 2 (Data Link):** Host A confronta `10.0.0.50` con la propria subnet mask: è su una rete remota! Deve quindi inviare il frame al **Default Gateway (R1)**. Aggiunge l'**Header Ethernet** (MAC Sorgente `AAAA.AAAA.AAAA`, MAC Destinazione = MAC interfaccia LAN di R1, EtherType `0x0800` per IPv4) e il **Trailer FCS** (Frame Check Sequence, CRC-32 per rilevare errori). Diventa un **Frame**.
5. **Livello 1 (Physical):** Il frame viene convertito in segnali elettrici, impulsi luminosi o onde radio (**Bit**) e trasmesso sul mezzo fisico.

**Cosa succede quando il frame attraversa il Router R1 (Routing Hop-by-Hop)?**
- R1 riceve i bit, verifica l'FCS, **rimuove (decapsula) l'Header Ethernet L2**.
- R1 legge l'IP Destinazione `10.0.0.50`, decrementa il **TTL** di 1 (se TTL=0 scarta e invia ICMP Time Exceeded), ricalcola il checksum IP, consulta la tabella di routing.
- R1 **crea un NUOVO Header Ethernet L2** con MAC Sorgente = interfaccia di uscita di R1 e MAC Destinazione = MAC del next-hop (o del server B se direttamente connesso).
- **Regola d'oro d'esame:** Durante il transito attraverso i router, **gli indirizzi IP sorgente e destinazione NON cambiano mai** (salvo NAT), mentre **gli indirizzi MAC sorgente e destinazione cambiano a ogni singolo hop Layer 3**.

---

## 2. Dispositivi di Rete e Architetture Enterprise

### Ruoli dei Dispositivi
- **Router (L3):** Interconnette reti diverse, separa i **domini di broadcast**, instrada i pacchetti basandosi sull'indirizzo IP di destinazione e sulla tabella di routing.
- **Switch Layer 2:** Interconnette host nella stessa LAN usando la **MAC Address Table (CAM Table)**. Ogni porta è un **dominio di collisione** separato, ma tutte le porte nella stessa VLAN condividono lo stesso **dominio di broadcast**.
- **Switch Layer 3 (Multilayer Switch):** Combina switching hardware L2 (ASIC) e routing L3 ad altissima velocità tramite SVI (*Switched Virtual Interfaces*) o porte *routed* (`no switchport`).
- **Next-Generation Firewall (NGFW):** Stateful packet inspection + Deep Packet Inspection (DPI), Application Visibility and Control (AVC), IPS integrato, URL filtering e protezione malware (es. Cisco Firepower / Secure Firewall).
- **Access Point (AP) e Wireless LAN Controller (WLC):** Gli AP *lightweight* creano tunnel CAPWAP verso il WLC per gestione centralizzata di SSID, canali, potenza e sicurezza.
- **Cisco DNA Center / Catalyst Center:** Controller SDN enterprise per automazione, assurance e SD-Access.

### Architetture di Rete Enterprise
1. **Two-Tier (Collapsed Core):** Composta da **Access Layer** (collegamento endpoint, PoE, Port Security) e **Distribution/Core Layer collassato** (routing inter-VLAN, policy, ridondanza). Ideale per campus piccoli e medi.
2. **Three-Tier (Hierarchical):** Separa esplicitamente:
   - **Access Layer:** Connessione dispositivi finali, VLAN, PoE.
   - **Distribution Layer:** Aggregazione degli switch di accesso, confine L2/L3, routing, ACL, QoS, FHRP (HSRP/VRRP).
   - **Core Layer:** Backbone ad altissima velocità (10/40/100 Gbps), **nessuna ACL o ispezione complessa**, priorità assoluta a bassa latenza e ridondanza.
3. **Spine-Leaf (Data Center / Clos Architecture):**
   - Ogni **Leaf switch** (dove si connettono i server) è connesso a **ogni Spine switch** (full mesh tra i due livelli).
   - Gli Spine NON si connettono tra loro; i Leaf NON si connettono tra loro.
   - **Vantaggio:** Latenza deterministica e costante (sempre 2 hop tra qualsiasi coppia di server), traffico **East-West** ottimizzato, scalabilità orizzontale immediata.
4. **SOHO (Small Office / Home Office):** Un unico dispositivo all-in-one che svolge funzioni di router, switch, AP wireless, server DHCP e firewall NAT.
5. **On-Premises vs Cloud:** IaaS, PaaS, SaaS; connessioni dedicate (Direct Connect / ExpressRoute) o VPN IPsec site-to-site verso VPC cloud.

---

## 3. Interfacce Fisiche, Cablaggi e Power over Ethernet (PoE)

### Cablaggio in Rame (Twisted Pair — UTP/STP)
- **Standard Ethernet:**
  - `10BASE-T`: 10 Mbps, Cat3, 100 m
  - `100BASE-TX` (FastEthernet): 100 Mbps, Cat5, 100 m (usa 2 coppie: pin 1-2, 3-6)
  - `1000BASE-T` (GigabitEthernet): 1 Gbps, Cat5e/Cat6, 100 m (usa tutte e 4 le coppie)
  - `10GBASE-T`: 10 Gbps, Cat6 (fino a 55 m) o **Cat6A** (fino a 100 m)
- **Straight-Through vs Crossover:**
  - *Straight-Through (dritto):* Stesso standard (T568B–T568B) ai due capi; collega dispositivi di livello diverso (PC–Switch, Switch–Router).
  - *Crossover (incrociato):* T568A–T568B; collega dispositivi simili (Switch–Switch, Router–Router, PC–Router). Oggi gestito automaticamente da **Auto-MDIX** (`mdix auto`).

### Fibra Ottica: Single-Mode (SMF) vs Multi-Mode (MMF)

| Caratteristica | Multi-Mode Fiber (MMF) | Single-Mode Fiber (SMF) |
| :--- | :--- | :--- |
| **Diametro Core** | 50 µm (OM3/OM4/OM5) o 62.5 µm (OM1) | **9 µm** |
| **Sorgente Luminosa** | LED o VCSEL (850 nm / 1300 nm) | **Laser** (1310 nm / 1550 nm) |
| **Distanza Tipica** | Fino a 300–550 m (10G su OM3/OM4) | **10 km, 40 km, 80+ km** |
| **Colore Guaina Tipico** | Arancione (OM1/OM2), **Acqua** (OM3/OM4) | **Giallo** |
| **Costo** | Transceiver e installazione più economici | Transceiver laser più costosi |
| **Standard Esempio** | `1000BASE-SX`, `10GBASE-SR` | `1000BASE-LX`, `10GBASE-LR` |

### Power over Ethernet (PoE)

| Standard IEEE | Nome Commerciale | Potenza max PSE (Switch) | Potenza garantita PD (Device) | Coppie Usate |
| :--- | :--- | :---: | :---: | :---: |
| **802.3af** | PoE | 15.4 W | 12.95 W | 2 coppie |
| **802.3at** | **PoE+** | 30.0 W | 25.5 W | 2 coppie |
| **802.3bt Type 3** | **UPoE / 4PPoE** | 60.0 W | 51.0 W | 4 coppie |
| **802.3bt Type 4** | **UPoE+ / PoE++** | 90–100 W | 71.3 W | 4 coppie |

### Errori di Interfaccia (`show interfaces`)
- **Runts:** Frame più piccoli di 64 byte con errore CRC (tipico di collisioni).
- **Giants:** Frame più grandi di 1518 byte (1522 con 802.1Q) con errore CRC.
- **CRC Errors:** Frame danneggiati durante la trasmissione (cavo difettoso, interferenze EMI, duplex mismatch).
- **Late Collisions:** Collisioni avvenute dopo i primi 64 byte (sintomo classico di **Duplex Mismatch**: un lato Half-Duplex e l'altro Full-Duplex, oppure cavo > 100 m).
- **Speed/Duplex Mismatch:** Se un lato ha `speed 1000` / `duplex full` fisso e l'altro è `auto`, l'autonegoziazione fallisce e il lato `auto` ripiega su **Half-Duplex** (per 10/100 Mbps).

---

## 4. TCP vs UDP

| Caratteristica | TCP (Transmission Control Protocol) | UDP (User Datagram Protocol) |
| :--- | :--- | :--- |
| **Tipo di Connessione** | Connection-oriented (**3-Way Handshake**: SYN → SYN-ACK → ACK) | Connectionless (nessun handshake) |
| **Affidabilità** | Sì (ACK, ritrasmissione pacchetti persi) | No (Best-Effort) |
| **Ordinamento** | Sì (Sequence Numbers) | No |
| **Controllo di Flusso** | Sì (**Windowing** dinamico / Sliding Window) | No |
| **Header Size** | 20 byte (minimo) | **8 byte** |
| **Chiusura Connessione** | 4-Way Termination (FIN/ACK) o RST | Nessuna |
| **Protocolli Tipici** | HTTP (80), HTTPS (443), SSH (22), Telnet (23), FTP (20/21), SMTP (25), BGP (179) | DNS (53), DHCP (67/68), TFTP (69), SNMP (161/162), NTP (123), Syslog (514), VoIP/RTP |

---

## 5. Indirizzamento IPv4, Subnetting Binario, Magic Number, VLSM e Summarization

### Struttura e Classi IPv4
Un indirizzo IPv4 è lungo **32 bit**, diviso in 4 ottetti da 8 bit ciascuno (`0`–`255`).

- **Indirizzi Privati (RFC 1918 — non instradabili su Internet):**
  - Classe A: `10.0.0.0/8` (`10.0.0.0` – `10.255.255.255`)
  - Classe B: `172.16.0.0/12` (`172.16.0.0` – `172.31.255.255`)
  - Classe C: `192.168.0.0/16` (`192.168.0.0` – `192.168.255.255`)
- **Indirizzi Speciali:**
  - Loopback: `127.0.0.0/8` (tipicamente `127.0.0.1`)
  - APIPA / Link-Local: `169.254.0.0/16` (assegnato automaticamente se il server DHCP non risponde)
  - Multicast: `224.0.0.0/4` (`224.0.0.0` – `239.255.255.255`)

### Tabella di Conversione Binaria e CIDR Fondamentale

I pesi degli 8 bit di un ottetto sono: `128 | 64 | 32 | 16 | 8 | 4 | 2 | 1`.

| Prefix | Subnet Mask | Ottetto Interessante | Magic Number (Block Size) | Host Utilizzabili ($2^h - 2$) |
| :-: | :--- | :---: | :---: | :---: |
| `/24` | `255.255.255.0` | 4° | 256 (0) | 254 |
| `/25` | `255.255.255.128` | 4° | **128** | 126 |
| `/26` | `255.255.255.192` | 4° | **64** | 62 |
| `/27` | `255.255.255.224` | 4° | **32** | 30 |
| `/28` | `255.255.255.240` | 4° | **16** | 14 |
| `/29` | `255.255.255.248` | 4° | **8** | 6 |
| `/30` | `255.255.255.252` | 4° | **4** | 2 (link punto-punto) |
| `/31` | `255.255.255.254` | 4° | **2** | 2 (RFC 3021 P2P) |
| `/32` | `255.255.255.255` | 4° | **1** | 1 (Host route / Loopback) |

### Metodo del Magic Number (Passo-Passo)

**Problema:** Trova Network ID, Broadcast, Primo e Ultimo Host per `172.16.75.200/20`.

1. **Converti il prefisso in Subnet Mask:** `/20` = 8 + 8 + 4 bit a `1` → `255.255.240.0` (perché `128+64+32+16 = 240`).
2. **Identifica l'ottetto interessante:** È il primo ottetto diverso da `255` (qui il **3° ottetto**, valore mask = `240`, valore IP = `75`).
3. **Calcola il Magic Number:** $\text{Magic Number} = 256 - 240 = 16$.
4. **Trova il multiplo del Magic Number $\le$ valore IP (75):**
   - Multipli di 16: `0, 16, 32, 48, 64, 80...`
   - Il multiplo più vicino senza superare 75 è **`64`**. Il successivo è `80`.
5. **Ricava i 4 parametri:**
   - **Network ID:** `172.16.64.0` (tutti gli ottetti a destra diventano `0`).
   - **Prossima Subnet:** `172.16.80.0`.
   - **Broadcast Address:** `172.16.79.255` (un indirizzo prima della prossima subnet).
   - **Range Host Utilizzabili:** `172.16.64.1` – `172.16.79.254`.
   - **Numero di host:** $32 - 20 = 12$ bit host → $2^{12} - 2 = 4094$ host.

### VLSM (Variable Length Subnet Masking)

Il VLSM consente di suddividere una rete in sottoreti di dimensioni diverse per non sprecare indirizzi.
**Regola d'oro:** **Ordina sempre i requisiti dal numero di host PIÙ GRANDE al PIÙ PICCOLO!**

**Esempio:** Blocco assegnato `192.168.10.0/24`. Requisiti:
- LAN Vendite: 100 host
- LAN IT: 50 host
- LAN Gestione: 20 host
- Link WAN R1–R2: 2 host

**Allocazione passo-passo:**
1. **Vendite (100 host):** Serve $2^h - 2 \ge 100 \Rightarrow h = 7$ ($126$ host) → `/25` (block size 128).
   - Subnet: `192.168.10.0/25` | Host: `.1`–`.126` | Broadcast: `.127`
2. **IT (50 host):** Serve $2^h - 2 \ge 50 \Rightarrow h = 6$ ($62$ host) → `/26` (block size 64).
   - Subnet: `192.168.10.128/26` | Host: `.129`–`.190` | Broadcast: `.191`
3. **Gestione (20 host):** Serve $2^h - 2 \ge 20 \Rightarrow h = 5$ ($30$ host) → `/27` (block size 32).
   - Subnet: `192.168.10.192/27` | Host: `.193`–`.222` | Broadcast: `.223`
4. **Link WAN (2 host):** Serve $2^h - 2 \ge 2 \Rightarrow h = 2$ ($2$ host) → `/30` (block size 4).
   - Subnet: `192.168.10.224/30` | Host: `.225`–`.226` | Broadcast: `.227`

### Route Summarization (Supernetting)

Riassumi le seguenti 4 reti contigue in una singola rotta: `10.1.4.0/24`, `10.1.5.0/24`, `10.1.6.0/24`, `10.1.7.0/24`.
1. Converti in binario il 3° ottetto (i primi due `10.1` sono identici = 16 bit uguali):
   - `4` = `000001 | 00`
   - `5` = `000001 | 01`
   - `6` = `000001 | 10`
   - `7` = `000001 | 11`
2. Conta i bit uguali da sinistra: `16 + 6 = 22` bit → prefisso **`/22`**.
3. Poni i bit diversi a `0`: `00000100` = `4`.
4. **Rotta Riassunta:** **`10.1.4.0/22`** (`255.255.252.0`).

---

## 6. Indirizzamento IPv6, NDP, SLAAC ed EUI-64

### Formato e Regole di Compressione IPv6
Un indirizzo IPv6 è lungo **128 bit**, scritto in 8 gruppi (hextet) da 4 cifre esadecimali separati da `:`.
- **Regola 1 (Leading Zeros):** Ometti gli zeri iniziali di ogni hextet (`0042` → `42`, `0000` → `0`).
- **Regola 2 (Double Colon `::`):** Sostituisci una singola sequenza contigua di hextet tutti a zero con `::` (**una sola volta per indirizzo!**).
- **Esempio:** `2001:0db8:0000:0000:000a:0000:0000:0001` → `2001:db8::a:0:0:1`.

### Tipi di Indirizzi IPv6

| Tipo | Prefisso | Equivalente IPv4 / Scopo |
| :--- | :--- | :--- |
| **Global Unicast (GUA)** | `2000::/3` (`2000::`–`3fff::`) | IPv4 Pubblico (instradabile su Internet) |
| **Unique Local (ULA)** | `fc00::/7` (usato `fd00::/8`) | IPv4 Privato RFC 1918 (uso interno) |
| **Link-Local (LLA)** | `fe80::/10` | Solo segmento locale; **obbligatorio** su ogni interfaccia IPv6; usato come Next-Hop dai protocolli di routing e come Default Gateway |
| **Multicast** | `ff00::/8` | `ff02::1` (All Nodes), `ff02::2` (All Routers), `ff02::5` (OSPFv3 Routers), `ff02::6` (OSPFv3 DR) |
| **Anycast** | Stesso spazio di GUA | Assegnato a più server; il pacchetto raggiunge il nodo topologicamente più vicino |
| **Loopback / Unspecified** | `::1/128` e `::/128` | `127.0.0.1` e `0.0.0.0` |

> **Nota fondamentale:** In IPv6 **non esiste il Broadcast**! È stato completamente sostituito dal **Multicast**.

### Calcolo Modified EUI-64 (Passo-Passo)
Trasforma un MAC address a 48 bit in un Interface ID IPv6 a 64 bit:
- MAC esempio: `00:1A:2B:3C:4D:5E`
1. **Dividi il MAC a metà** e inserisci `FF:FE` al centro → `001A:2BFF:FE3C:4D5E`.
2. **Inverti il 7° bit** (bit U/L, Universal/Local) del primo byte (`00`):
   - `00` in binario = `00000000` → inverti il 7° bit → `00000010` = **`02`** in hex.
   - *Scorciatoia esame:* XOR del 2° carattere esadecimale con `2` (`0`↔`2`, `1`↔`3`, `4`↔`6`, `5`↔`7`, `8`↔`A`, `9`↔`B`, `C`↔`E`, `D`↔`F`).
3. **Risultato EUI-64:** `021a:2bff:fe3c:4d5e` → con prefisso `2001:db8:1::/64` diventa `2001:db8:1::21a:2bff:fe3c:4d5e/64`.

### NDP (Neighbor Discovery Protocol) e SLAAC
In IPv6, **ARP è sostituito da NDP** (basato su ICMPv6):
- **NS (Neighbor Solicitation, Type 135) & NA (Neighbor Advertisement, Type 136):** Risolvono IPv6 → MAC ed eseguono **DAD (Duplicate Address Detection)**.
- **RS (Router Solicitation, Type 133) & RA (Router Advertisement, Type 134):** L'host invia un RS a `ff02::2`; il router risponde con un RA contenente prefisso, lunghezza `/64` e il proprio Link-Local come gateway.
- **SLAAC (Stateless Address Autoconfiguration):** L'host combina il prefisso ricevuto nel RA con un Interface ID (EUI-64 o casuale per privacy) senza bisogno di DHCPv6. Per ricevere solo il server DNS si abbina **Stateless DHCPv6** (flag `O=1, M=0` nel RA). Per gestione completa si usa **Stateful DHCPv6** (flag `M=1`).

### Comandi Cisco IOS Essenziali IPv6
```ios
Router(config)# ipv6 unicast-routing
Router(config)# interface GigabitEthernet0/0
Router(config-if)# ipv6 address 2001:db8:acad:1::1/64
Router(config-if)# ipv6 address 2001:db8:acad:2::/64 eui-64
Router(config-if)# ipv6 address fe80::1 link-local
Router(config-if)# no shutdown

Router# show ipv6 interface brief
Router# show ipv6 neighbors
```

---

## Riepilogo Rapido per l'Esame (Dominio 1)
- Router = L3 (separa domini di broadcast); Switch = L2 (separa domini di collisione, 1 dominio di broadcast per VLAN).
- IP non cambia da hop a hop (senza NAT); MAC cambia a ogni router.
- Spine-Leaf = 2 hop deterministici, ottimo per traffico East-West nei Data Center.
- Late Collisions = quasi sempre **Duplex Mismatch** o cavo troppo lungo.
- VLSM = parti sempre dalla sottorete più grande.
- IPv6 Link-Local = `fe80::/10`; All-Routers = `ff02::2`; NDP sostituisce ARP; EUI-64 inserisce `FFFE` e inverte il 7° bit.
