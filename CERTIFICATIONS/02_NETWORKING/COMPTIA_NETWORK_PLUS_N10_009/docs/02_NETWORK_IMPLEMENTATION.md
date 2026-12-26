# Dominio 2: Network Implementation (20%)

Il Dominio 2 (20% dell'esame N10-009) riguarda l'implementazione pratica delle tecnologie di routing, switching, wireless e installazione fisica delle infrastrutture di rete.

---

## 1. Routing Statico, Dinamico, FHRP e NAT

### Categorie di Protocolli di Routing Dinamico
1. **Distance Vector (es. RIP):** Annuncia l'intera tabella ai vicini usando l'**Hop Count** (max 15 hop, 16 = irraggiungibile). Convergenza lenta, obsoleto.
2. **Advanced Distance Vector / Hybrid (EIGRP):** Usa metrica composita (Bandwidth + Delay), algoritmo **DUAL**, convergenza velocissima.
3. **Link-State (OSPF, IS-IS):** Ogni router conosce la topologia completa dell'area (**LSDB**) e calcola il percorso migliore con l'algoritmo **SPF (Dijkstra)** basandosi sul **Costo** (banda). Supporta architetture gerarchiche ad Aree (Area 0 = Backbone).
4. **Path Vector (BGP — Border Gateway Protocol, TCP 179):** È l'unico **EGP (Exterior Gateway Protocol)** che fa funzionare Internet tra **Autonomous Systems (AS)**. Sceglie i percorsi in base ad attributi/policy (**AS-Path**, Local Preference, MED) anziché la sola velocità.

### Administrative Distance, Route Selection e FHRP
- **Selezione percorso:** 1) **Longest Prefix Match** (subnet più specifica) → 2) **Administrative Distance** più bassa (Connected 0, Static 1, eBGP 20, EIGRP 90, OSPF 110, RIP 120) → 3) **Metrica** più bassa.
- **Default Route:** `0.0.0.0/0` (IPv4) o `::/0` (IPv6) — cattura tutto il traffico verso destinazioni sconosciute.
- **FHRP (First Hop Redundancy Protocol):** Fornisce un **Virtual IP (VIP)** condiviso tra due o più router gateway:
  - **VRRP:** Standard aperto IETF (`Master / Backup`).
  - **HSRP:** Proprietario Cisco (`Active / Standby`).
  - **CARP:** Alternativa open-source (BSD/pfSense).
- **NAT / PAT:**
  - **SNAT (Source NAT) / PAT (Overload):** Molti host privati escono su Internet condividendo 1 IP pubblico grazie alle porte sorgente.
  - **DNAT (Destination NAT / Port Forwarding):** Espone un servizio interno (es. porta 443 di un web server LAN) su un IP pubblico.

---

## 2. Switching Avanzato: VLAN, Trunking, STP, LACP, PoE e SPAN

### VLAN e 802.1Q Trunking
- Una **VLAN** isola i **domini di broadcast** a Layer 2 migliorando sicurezza e prestazioni.
- **Access Port:** Appartiene a una sola VLAN dati (più eventuale **Voice VLAN** per telefono IP); i frame verso il PC sono *untagged*.
- **Trunk Port (IEEE 802.1Q):** Trasporta più VLAN simultaneamente aggiungendo un tag di 4 byte. I frame della **Native VLAN** viaggiano *untagged* (deve coincidere su entrambi gli estremi!).
- **Inter-VLAN Routing:** Avviene tramite un **Router-on-a-Stick** (subinterface dot1Q) o uno **Switch Layer 3** con **SVI (Switched Virtual Interfaces)**.

### Spanning Tree Protocol (STP 802.1D / RSTP 802.1w)
Previene i **Switching Loop** (Broadcast Storm e MAC flapping) bloccando logicamente i percorsi ridondanti:
- Elegge un **Root Bridge** (Bridge ID più basso = Priority + MAC).
- **RSTP (802.1w)** riduce la convergenza da 30–50s a **1–2 secondi** usando gli stati *Discarding, Learning, Forwarding*.
- **PortFast / Edge Port:** Porta verso endpoint che salta subito in Forwarding. **BPDU Guard:** Disabilita la porta se riceve un BPDU imprevisto. **Root Guard:** Impedisce che uno switch non autorizzato diventi Root Bridge.

### Link Aggregation (LACP — IEEE 802.3ad / 802.1AX)
Combina più porte fisiche in un unico link logico (**LAG / Port-Channel**) per aumentare il throughput aggregato e fornire failover automatico senza blocchi STP. Modalità LACP: `Active` + `Active` oppure `Active` + `Passive`.

### Altre Funzioni Switch Essenziali
- **PoE (Power over Ethernet):** Alimenta AP, telefoni IP e telecamere sul cavo Ethernet:
  - `802.3af` (PoE): 15.4 W | `802.3at` (PoE+): 30 W | `802.3bt` (PoE++): 60 W (Type 3) / 90–100 W (Type 4).
  - **Budget PoE:** Verifica sempre che la potenza totale richiesta dai dispositivi non superi il budget dell'alimentatore dello switch!
- **Port Mirroring (SPAN / RSPAN):** Copia il traffico di una o più porte/VLAN verso una porta collegata a un analizzatore (Wireshark) o un **IDS**.
- **Jumbo Frames:** Aumentano l'MTU fino a **9000 byte** per ridurre l'overhead CPU nei Data Center/storage (devono essere abilitati **end-to-end** su tutti gli switch e NIC, altrimenti i pacchetti vengono scartati!).
- **LLDP / CDP:** Protocolli Layer 2 di scoperta dei dispositivi vicini (LLDP = standard aperto 802.1AB; CDP = Cisco).

---

## 3. Reti Wireless (Wi-Fi — IEEE 802.11)

### Evoluzione degli Standard 802.11

| Standard | Nome Wi-Fi | Banda (GHz) | Velocità Teorica Max | Tecnologie Chiave |
| :--- | :--- | :---: | :--- | :--- |
| **802.11a** | Wi-Fi 2 | 5 GHz | 54 Mbps | OFDM |
| **802.11b / g** | Wi-Fi 1 / 3 | 2.4 GHz | 11 / 54 Mbps | DSSS (b) / OFDM (g) |
| **802.11n** | **Wi-Fi 4** | 2.4 & 5 GHz | 600 Mbps | **MIMO**, Channel Bonding (40 MHz) |
| **802.11ac** | **Wi-Fi 5** | **Solo 5 GHz** | ~6.9 Gbps | **MU-MIMO** (downlink), 80/160 MHz |
| **802.11ax** | **Wi-Fi 6 / 6E** | 2.4, 5 & **6 GHz (6E)** | ~9.6 Gbps | **OFDMA**, MU-MIMO bi-dir, BSS Coloring, WPA3 |
| **802.11be** | **Wi-Fi 7** | 2.4, 5 & 6 GHz | ~46 Gbps | Canali 320 MHz, MLO (Multi-Link Operation) |

### Canali, Bande, Antenne e Progettazione RF
- **2.4 GHz:** Solo **3 canali non sovrapposti: 1, 6, 11** (20 MHz). Maggiore penetrazione muri, ma forte congestione (microonde, Bluetooth).
- **5 GHz:** Oltre 20 canali non sovrapposti (alcuni **DFS** condivisi con radar meteo/aeroportuali). **6 GHz:** Spettro pulito per Wi-Fi 6E/7.
- **Channel Bonding:** Unisce canali adiacenti (40/80/160 MHz) per raddoppiare la banda, ma riduce il numero di canali disponibili e aumenta il rischio di interferenza (*Co-Channel* e *Adjacent-Channel Interference*).
- **Metriche RF:**
  - **RSSI (Received Signal Strength Indicator):** Potenza del segnale in dBm (es. `-55 dBm` è ottimo; `-80 dBm` è scarso).
  - **SNR (Signal-to-Noise Ratio):** Differenza tra segnale e rumore di fondo (es. segnale `-60 dBm`, rumore `-90 dBm` → SNR = `30 dB`, ottimo; sotto `20 dB` prestazioni degradate).
- **Tipi di Antenne:**
  - **Omnidirezionale:** Irradia a 360° sul piano orizzontale (ideale per uffici aperti e soffitti).
  - **Direzionale (Yagi, Parabolica, Patch/Panel):** Concentra il segnale in un fascio stretto per link **Point-to-Point** tra edifici o corridoi lunghi.
- **Sicurezza e Accesso Wi-Fi:** **WPA3-Personal (SAE)**, **WPA3-Enterprise (802.1X/RADIUS)**, **Captive Portal** (pagina web di login/accettazione per reti Guest), **Site Survey** (attivo/passivo/predittivo per mappare copertura e zone morte).

---

## 4. Installazioni Fisiche, Data Center e Infrastruttura

- **MDF (Main Distribution Frame):** Sala server/armadio principale dove arrivano i collegamenti WAN dell'ISP (Demarcation Point) e risiedono i core switch/router.
- **IDF (Intermediate Distribution Frame):** Armadi di piano collegati all'MDF tramite dorsali (*backbone*) in fibra ottica.
- **Demarcation Point (Demarc):** Confine fisico di responsabilità tra il provider (ISP) e la rete del cliente.
- **Rack (Unità `1U` = 1.75 pollici / 4.45 cm):** Patch panel, cable management, **PDU** (Power Distribution Unit), **UPS** (Uninterruptible Power Supply — batteria tampone), **ATS** (Automatic Transfer Switch) per alimentatori ridondanti.
- **Controllo Ambientale Data Center:** **HVAC** (temperatura 18–27°C, umidità relativa 40–60% per evitare sia condensa sia scariche elettrostatiche **ESD**), corridoi caldi/freddi (**Hot Aisle / Cold Aisle Containment**), sensori di temperatura/allagamento, sistemi antincendio a gas inerte (es. FM-200 / Halon-free).
