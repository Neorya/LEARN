# Deep Dive Tecnico & Scenari d'Esame — CompTIA Network+ (N10-009)

Questo documento integra i 5 moduli ufficiali con **internals di protocollo**, **sintassi CLI reale con flag completi**, **file di configurazione di produzione**, **matrici decisionali**, **trappole d'esame N10-009** e **playbook operativi di troubleshooting** pensati specificamente per le domande situazionali e le **PBQ (Performance-Based Questions)**.

---

## 1. Internals dei Protocolli e Architetture (Diagrammi ASCII)

### 1.1 Incapsulamento L2–L4 e Tag IEEE 802.1Q (Byte-Level)

Comprendere dove si trovano gli header e perché l'MTU è `1500` byte evita errori critici su trunking, VPN e PMTUD.

```text
+------------------+------------------+----------+------+------------------+------------------+---------+
| Preamble + SFD   | Dest MAC (6 B)   | Src MAC  | 802.1Q| EtherType (2 B) | IPv4 Packet      | FCS     |
| (8 B, Layer 1)   |                  | (6 B)    | (4 B) | 0x0800=IPv4     | (MTU = 1500 B)   | (4 B)   |
+------------------+------------------+----------+------+------------------+------------------+---------+
                                                   |
                   +-------------------------------+-------------------------------+
                   | TPID = 0x8100 (2 B) | PCP (3b QoS) | DEI (1b) | VID (12b VLAN)|
                   +-------------------------------+-------------------------------+
                     * 12 bit VID = 4096 valori: 0 e 4095 riservati; 1..4094 utilizzabili.
                     * Frame Ethernet standard: 1518 B (untagged) -> 1522 B (con tag 802.1Q).
```

#### Header IPv4 (20 B) + TCP (20 B) e Overhead Tunnel
- **IPv4 Header minimo:** `20 byte` (TTL, Protocol `6`=TCP / `17`=UDP / `1`=ICMP, Flag `DF` Don't Fragment, Source/Dest IP).
- **TCP Header minimo:** `20 byte` → **MSS (Maximum Segment Size)** su Ethernet standard = `1500 - 20 (IP) - 20 (TCP) = 1460 byte`.
- **ICMP Ping Payload massimo senza frammentazione su MTU 1500:** `1500 - 20 (IP) - 8 (ICMP) = 1472 byte`.
- **Overhead VPN (IPsec ESP / GRE / WireGuard / VXLAN):** Aggiunge da `36` a `80` byte di header esterni → l'MTU effettiva del tunnel scende tipicamente a `1400–1420` byte. Se un firewall blocca **ICMP Type 3 Code 4 (Fragmentation Needed)**, si verifica un **PMTUD Blackhole**.

### 1.2 Architettura Data Center Spine-Leaf (East-West vs North-South)

```text
                 [ Core / WAN Edge / Firewall ]   <-- Traffico North-South (verso Internet/Utenti)
                        /              \
               +----------+          +----------+
               |  SPINE 1 |          |  SPINE 2 |   (L3 Routing ECMP - Nessun link Spine-Spine!)
               +----------+          +----------+
                /   |    \            /   |    \
               /    |     \          /    |     \   <-- Full-Mesh Spine <-> Leaf (Latenza uniforme: 2 hop)
              /     |      \        /     |      \
         +------+ +------+ +------+
         |LEAF 1| |LEAF 2| |LEAF 3|                 (Top-of-Rack Switch - Nessun link Leaf-Leaf!)
         +------+ +------+ +------+
            |        |        |
         [Srv A]  [Srv B]  [Srv C]                  <-- Traffico East-West (Server-to-Server / VM / Storage)
```
- **Perché Spine-Leaf sostituisce il 3-Tier (Core/Distribution/Access) nei Data Center moderni:**
  - Elimina i link bloccati da **STP** usando routing Layer 3 **ECMP (Equal-Cost Multi-Path)** su tutti gli uplink.
  - Garantisce latenza deterministica (sempre esattamente 2 hop tra qualsiasi coppia di server su Leaf diversi).
  - Scala orizzontalmente: aggiungere banda = aggiungere uno Spine; aggiungere porte server = aggiungere un Leaf.

### 1.3 Flusso IEEE 802.1X + RADIUS + NAC (Posture Assessment)

```text
[ Supplicant ]            [ Authenticator ]              [ Authentication Server ]
 (PC / Laptop)            (Switch / Wi-Fi AP)             (RADIUS / ISE / NPS)
      |                           |                                |
      |--- 1. EAPoL-Start ------->| (Porta in stato UNAUTHORIZED:  |
      |<-- 2. EAP-Request/ID -----|  passa SOLO traffico EAPoL!)   |
      |--- 3. EAP-Response/ID --->|--- 4. RADIUS Access-Request -->| (UDP 1812)
      |                           |<-- 5. RADIUS Access-Challenge -| (Certificato TLS / Credenziali)
      |<== 6. Scambio EAP-TLS ===>|=== 6. Scambio EAP-TLS ========>|
      |                           |<-- 7. RADIUS Access-Accept ----| + Attributi: VLAN ID / ACL
      |                           |    (o Quarantine VLAN se       |
      |   [Porta AUTHORIZED]      |     Posture NAC non conforme)  |
      |<======= Traffico Dati ===>|                                |
```

### 1.4 IPsec VPN: AH vs ESP e Tunnel Mode vs Transport Mode

| Modalità / Protocollo | Cifratura Payload | Integrità & Autenticazione | Funziona con NAT (NAT-T UDP 4500)? | Caso d'Uso Principale |
| :--- | :---: | :---: | :---: | :--- |
| **AH (IP Proto 51)** | No | Sì (include IP header esterno) | **No** (NAT modifica l'IP e invalida l'hash!) | Solo autenticità/integrità senza NAT |
| **ESP (IP Proto 50)** | **Sì (AES-GCM)** | **Sì (HMAC-SHA2)** | **Sì** (con NAT-T UDP 4500) | **Standard di produzione per VPN IPsec** |
| **Tunnel Mode** | Cifra l'intero pacchetto IP originale + nuovo header IP esterno | Sì | Sì | **Site-to-Site VPN** tra gateway/firewall |
| **Transport Mode** | Cifra solo il payload L4+, mantiene l'header IP originale | Sì | Sì | Comunicazione **Host-to-Host** end-to-end |

- **IKE (Internet Key Exchange — UDP 500, NAT-T UDP 4500):** Negozia le **SA (Security Associations)** e le chiavi simmetriche tramite Diffie-Hellman (Fase 1 = tunnel di gestione IKE SA; Fase 2 = tunnel dati IPsec SA). Preferire sempre **IKEv2**.

### 1.5 OSPF vs BGP Internals (Livello Esame N10-009)
- **OSPF (IP Proto 89, Multicast `224.0.0.5` / `224.0.0.6`):**
  - **Stati di adiacenza:** `Down` → `Init` → `2-Way` (elezione DR/BDR su reti broadcast) → `ExStart` → `Exchange` → `Loading` → **`Full`**.
  - **Requisiti per formare adiacenza (cause classiche di mancato neighbor):** Stessa **Area ID**, stessi **Hello/Dead Timer** (default 10s/40s su Ethernet), stessa **Subnet Mask**, stessa **Autenticazione**, stessa **MTU** (altrimenti resta bloccato in `ExStart/Exchange`!).
  - **Metrica (Costo):** $\text{Cost} = \frac{\text{Reference Bandwidth}}{\text{Interface Bandwidth}}$.
- **BGP (TCP 179):**
  - **eBGP** (tra Autonomous Systems diversi, AD = `20`, TTL = `1`) vs **iBGP** (dentro lo stesso AS, AD = `200`).
  - **Attributi principali:** `Local Preference` (sceglie il punto di **uscita** dall'AS, più alto = preferito), `AS_PATH` (percorso con meno AS hop = preferito; anti-loop), `MED` (suggerisce il punto di **ingresso** a un AS vicino, più basso = preferito).

---

## 2. Sintassi CLI Esatta con Flag Reali

### 2.1 `tcpdump` — Analisi Pacchetti e Filtri BPF Avanzati
```bash
# Cattura completa con indirizzi MAC (-e), senza risoluzione DNS/porte (-nn), verbose (-vvv):
sudo tcpdump -i eth0 -nn -e -vvv

# Solo pacchetti con tag 802.1Q VLAN 20:
sudo tcpdump -i eth0 -nn -e 'vlan 20'

# Solo handshake TCP (SYN o RST) per diagnosticare firewall/port scanning:
sudo tcpdump -i eth0 -nn 'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'

# Solo messaggi ICMP Fragmentation Needed (PMTUD) o Destination Unreachable:
sudo tcpdump -i eth0 -nn 'icmp[icmptype] == icmp-unreach'

# Cattura traffico ARP per rilevare ARP Spoofing (risposte duplicate per lo stesso IP):
sudo tcpdump -i eth0 -nn -e 'arp'

# Salva cattura su file PCAP (max 500 pacchetti) per apertura in Wireshark, poi rileggi:
sudo tcpdump -i eth0 -nn -c 500 -w /tmp/capture.pcap 'host 10.10.20.5 and (port 53 or port 443)'
tcpdump -nn -r /tmp/capture.pcap
```

### 2.2 `dig` — Diagnostica DNS Professionale
```bash
# Output pulito solo con la sezione Answer:
dig @8.8.8.8 example.com A +noall +answer

# Verifica DNSSEC (flag 'ad' = Authenticated Data nell'header risposta):
dig @1.1.1.1 cloudflare.com A +dnssec +multiline

# Record SRV (es. Active Directory Kerberos / LDAP o SIP):
dig _ldap._tcp.dc._msdcs.azienda.local SRV +short

# Verifica record SPF/DKIM/DMARC (TXT) e Reverse DNS (PTR):
dig azienda.it TXT +short
dig _dmarc.azienda.it TXT +short
dig -x 203.0.113.25 +short

# Forza trasporto TCP (utile per testare DNSSEC / risposte > 512B o firewall TCP 53):
dig +tcp @10.0.0.53 azienda.local ANY

# Traccia delega gerarchica completa dalla Root Zone (.):
dig +trace www.comptia.org
```

### 2.3 Diagnostica Rete Linux & Windows (Flag Essenziali d'Esame)
```bash
# Linux: statistiche errori RX/TX dettagliate per interfaccia (CRC, dropped, collisions):
ip -s -s link show dev eth0

# Linux: verifica velocità, duplex, auto-negotiation e stato link fisico (L1):
ethtool eth0

# Linux: verifica quale rotta esatta e quale IP sorgente vengono usati per una destinazione:
ip route get 198.51.100.42

# Linux: test Path MTU Discovery (Don't Fragment -M do, payload 1472B -> IP 1500B):
ping -M do -s 1472 -c 3 10.50.0.1

# Linux: MTR (traceroute + ping continuo per individuare packet loss per singolo hop):
mtr -n -r -c 20 8.8.8.8

# Linux: verificare certificato TLS, scadenza e catena CA su porta 443 o 636 (LDAPS):
openssl s_client -connect server.azienda.local:636 -servername server.azienda.local </dev/null 2>/dev/null | openssl x509 -noout -dates -subject -issuer

# Linux: Nmap scansione SYN (-sS), versioni servizi (-sV) senza ping discovery (-Pn):
sudo nmap -sS -sV -Pn -p 22,53,80,443,636,3389 10.10.20.10

# Windows equivalenti d'esame:
# ipconfig /all  |  ipconfig /flushdns  |  ipconfig /release && ipconfig /renew
# ping -f -l 1472 10.50.0.1             (Don't Fragment su Windows!)
# tracert -d 8.8.8.8                    (-d evita reverse DNS lento)
# pathping 8.8.8.8                      (equivalente Windows di mtr)
# netstat -ano | findstr :443           (mostra PID processo su Windows)
# Test-NetConnection -ComputerName 10.10.20.10 -Port 636  (PowerShell)
```

---

## 3. File di Configurazione Completi (Riferimento di Produzione)

### 3.1 Server DHCP (`isc-dhcp-server` — `/etc/dhcp/dhcpd.conf`)
```conf
# Impostazioni globali
authoritative;
default-lease-time 28800;   # 8 ore
max-lease-time 86400;       # 24 ore
option domain-name "corp.local";
option domain-name-servers 10.10.10.53, 10.10.10.54;

# Scope VLAN 20 (Uffici) - Exclusion implicita: .1-.50 esclusi dal range!
subnet 10.10.20.0 netmask 255.255.255.0 {
    range 10.10.20.51 10.10.20.240;
    option routers 10.10.20.1;
    option broadcast-address 10.10.20.255;
    option ntp-servers 10.10.10.123;
}

# Reservation statica legata al MAC address (fuori dal pool dinamico!)
host stampante-piano2 {
    hardware ethernet 00:1a:2b:3c:4d:5e;
    fixed-address 10.10.20.25;
}
```

### 3.2 Syslog Centralizzato Sicuro (`/etc/rsyslog.d/50-network-central.conf`)
```conf
# Abilita ricezione UDP 514 (legacy) e TCP 514
module(load="imudp")
input(type="imudp" port="514")

module(load="imtcp")
input(type="imtcp" port="514")

# Template per salvare i log per hostname e giorno
template(name="RemoteLogs" type="string" string="/var/log/network/%HOSTNAME%/%$YEAR%-%$MONTH%-%$DAY%.log")

# Salva solo messaggi da Warning (4) in su (0=Emerg .. 4=Warning) dai dispositivi di rete
if ($fromhost-ip startswith '10.10.99.') and ($syslogseverity <= 4) then {
    action(type="omfile" dynaFile="RemoteLogs")
    stop
}
```

### 3.3 Client NTP con Sicurezza NTS (`/etc/chrony/chrony.conf`)
```conf
# Server NTP esterni con autenticazione crittografica NTS (Network Time Security)
server time.cloudflare.com iburst nts
server nts.netnod.se iburst nts

# Consenti ai dispositivi nella Management VLAN di sincronizzarsi da questo server Stratum 2
allow 10.10.99.0/24
driftfile /var/lib/chrony/chrony.drift
makestep 1.0 3
```

### 3.4 Hardening Switch Layer 2 (Modello Logico Vendor-Neutral / Stile IOS Standard)
```text
! 1. Creazione VLAN dedicate (mai lasciare utenti o Native VLAN sulla VLAN 1!)
vlan 20  name USERS
vlan 99  name NATIVE_BLACKHOLE
vlan 100 name MANAGEMENT

! 2. Access Port con difesa completa Layer 2 (PortFast, BPDU Guard, Port Security, 802.1X)
interface GigabitEthernet0/1
  switchport mode access
  switchport access vlan 20
  spanning-tree portfast
  spanning-tree bpduguard enable
  switchport port-security
  switchport port-security maximum 2
  switchport port-security violation restrict

! 3. Trunk Uplink verso Core Switch con LACP + lista VLAN esplicita + Native VLAN sicura
interface Port-channel1
  switchport mode trunk
  switchport trunk native vlan 99
  switchport trunk allowed vlan 20,100
  ip dhcp snooping trust
  ip arp inspection trust

! 4. Difese globali anti-Rogue DHCP e anti-ARP Poisoning
ip dhcp snooping
ip dhcp snooping vlan 20
ip arp inspection vlan 20
```

---

## 4. Matrici Decisionali ("Quando usare X vs Y")

### 4.1 Mezzi Trasmissivi (Rame vs Fibra vs DAC)

| Requisito di Scenario | Soluzione Migliore | Perché scartare le alternative |
| :--- | :--- | :--- |
| `10 Gbps` in rame su **80 metri** in controsoffitto aerazione | **Cat 6A Plenum (CMP)** | Cat 6 fa 10G solo fino a 55 m; Cat 8 solo 30 m; PVC/Riser vietato nei plenum |
| `10/25/100 Gbps` tra server e Top-of-Rack dentro lo stesso rack (`3 m`) | **DAC Twinax (SFP+/QSFP28)** | Più economico, latenza inferiore e consumo minore rispetto a transceiver ottici + fibra |
| `10 Gbps` tra MDF e IDF nello stesso edificio (`220 m`) | **MMF OM3/OM4 (guaina acqua) + `10GBASE-SR`** | Economica rispetto a SMF; OM3 copre 300 m, OM4 fino a 400–550 m |
| `10 Gbps` tra due campus distanti **4 km** | **SMF OS2 (guaina gialla) + `10GBASE-LR`** | MMF limitata a ~550 m per dispersione modale; LR copre fino a 10 km |
| Ambiente industriale con motori elettrici / forte EMI | **Fibra Ottica** (o STP con messa a terra se rame breve) | La fibra è totalmente immune a EMI/RFI e ground loop |
| Collegamento fibra ma è disponibile **un solo filamento** | **Transceiver BiDi (WDM)** | Trasmette e riceve su 1 fibra usando 2 lunghezze d'onda diverse |

### 4.2 Sicurezza, Controllo Accessi e Monitoraggio

| Scelta | Opzione A | Opzione B | Regola Decisionale d'Esame |
| :--- | :--- | :--- | :--- |
| **AAA** | **RADIUS** (UDP 1812/1813) | **TACACS+** (TCP 49) | **RADIUS** per accesso utente (802.1X, Wi-Fi, VPN); **TACACS+** per amministrazione CLI dispositivi di rete (cifra tutto + autorizza singoli comandi) |
| **Intrusion** | **IDS** (Passivo via SPAN/TAP) | **IPS** (Inline) | **IDS** se vuoi solo visibilità/alert senza rischiare blocchi falsi positivi; **IPS** se devi **bloccare** attivamente il traffico malevolo |
| **Proxy** | **Forward Proxy** | **Reverse Proxy** | **Forward** protegge/filtra i **client interni** verso Internet; **Reverse** protegge/bilancia i **server interni** esposti a Internet |
| **VPN** | **Full Tunnel** | **Split Tunnel** | **Full Tunnel** per massima sicurezza/ispezione di tutto il traffico; **Split Tunnel** per ridurre la saturazione della banda WAN aziendale |
| **Visibilità** | **NetFlow / sFlow / IPFIX** | **PCAP (SPAN / Network TAP)** | **NetFlow/IPFIX** per *top talkers* e volumi (solo metadati); **PCAP** quando serve ispezionare il **payload** / header esatti dei pacchetti |
| **Cavo guasto** | **TDR** / **Cable Tester** | **OTDR** / **Certifier** | **TDR** misura distanza guasto su **rame**; **OTDR** su **fibra**; **Certifier** certifica conformità standard (NEXT, attenuazione, MHz) |
| **Sito DR** | **Cold / Warm Site** | **Hot Site** | **RTO in minuti + RPO quasi zero** → **Hot Site**; RTO ore/1-2 giorni → **Warm Site**; RTO settimane/budget minimo → **Cold Site** |

---

## 5. Edge-Case e Top 15 Trappole d'Esame (N10-009)

1. **Longest Prefix Match vince SEMPRE su Administrative Distance e Metrica:** Un router ha una rotta statica `10.10.0.0/16` (AD `1`) e una rotta OSPF `10.10.20.0/24` (AD `110`). Per il pacchetto destinato a `10.10.20.5`, il router sceglie **OSPF (`/24`)** perché `/24` è più specifico di `/16`! L'AD si confronta **solo** a parità di prefisso esatto.
2. **Syslog Severity Levels — Ordine Inverso!** `0` (**Emergency**) è la più grave, `7` (**Debug**) è la meno grave. Memorizza il mnemonico: *"Every Awesome Cisco Engineer Will Need Icecream Daily"* (`0` Emerg, `1` Alert, `2` Crit, `3` Err, `4` Warn, `5` Notice, `6` Info, `7` Debug).
3. **DNSSEC NON cifra il traffico DNS:** DNSSEC garantisce **integrità e autenticità** (firme crittografiche anti-DNS Poisoning), ma le query restano leggibili. Per la **riservatezza (cifratura)** servono **DoH (TCP 443)** o **DoT (TCP 853)**.
4. **RPO vs RTO invertiti:** **RPO** = *Point in time* = quanti **dati** puoi perdere (determina la frequenza dei backup). **RTO** = *Time to recover* = quanto **tempo** puoi stare offline (determina Cold/Warm/Hot site).
5. **MTBF vs MTTR:** Un valore alto di **MTBF** è **positivo** (si rompe raramente); un valore alto di **MTTR** è **negativo** (ci metti troppo a ripararlo).
6. **Cat 6 a 10 Gbps:** Supporta `10GBASE-T` solo fino a **55 metri**, NON 100 metri! Sopra i 55 m serve **Cat 6A**.
7. **Fibra UPC (Blu) vs APC (Verde):** Mai collegare un connettore UPC (piatto) in un adattatore APC (inclinato 8°): causa elevata attenuazione/riflessione e può danneggiare la ferula.
8. **PoE Budget Totale vs Singola Porta:** Uno switch può avere 24 porte `802.3at` (30W ciascuna), ma un alimentatore con **PoE Budget totale di 370W**: se colleghi 20 dispositivi da 25W (`500W`), gli ultimi non si accenderanno!
9. **`traceroute` con `* * *` intermedio:** Se gli hop successivi rispondono e la destinazione è raggiunta, l'hop con `* * *` **non è guasto**: sta solo bloccando/limitando ICMP Time Exceeded.
10. **APIPA (`169.254.0.0/16`) ≠ Cavo Scollegato:** APIPA appare quando l'interfaccia è UP (Layer 1 OK) ma il client non riceve `DHCP Offer` (manca DHCP Relay, pool esaurito, porta sulla VLAN sbagliata, DHCP Snooping mal configurato).
11. **Metodologia 7 Passi — Passo 3 Fallito:** Se il test della teoria **fallisce**, NON si implementa un workaround e NON si chiude il ticket: si torna al **Passo 2 (Nuova Teoria)** oppure si **escala**. Inoltre il **Rollback Plan** si definisce al **Passo 4** (prima dell'implementazione al Passo 5).
12. **Jumbo Frames (MTU 9000):** Funzionano solo se abilitati su **ogni singolo hop** (NIC server, porte switch, router/SVI). Un solo switch lasciato a `1500` scarterà silenziosamente i frame giganti (*Giants*).
13. **Adjacent-Channel Interference (ACI) vs Co-Channel Interference (CCI):** Sul 2.4 GHz, mettere due AP sui canali `1` e `3` (ACI) è **peggio** che metterli entrambi sul canale `1` (CCI), perché nel CCI i dispositivi riescono a coordinarsi con CSMA/CA, mentre nell'ACI il segnale sovrapposto appare come puro rumore distruttivo.
14. **Duplex Mismatch — Sintomi Asimmetrici:** Il lato in **Half-Duplex** registra **Late Collisions**; il lato in **Full-Duplex** registra **CRC / FCS Errors** e **Runts**.
15. **DHCP Reservation vs Static IP:** Una **Reservation** assegna sempre lo stesso IP via DHCP in base al MAC (centralizzato, facile cambiare DNS/Gateway); un **Static IP** configurato a mano sull'host richiede sempre una **DHCP Exclusion** per evitare conflitti IP.

---

## 6. Playbook di Troubleshooting Passo-Passo (Runbook Operativi)

### Playbook A — "L'utente non accede a un'applicazione/sito web" (Divide-and-Conquer)
1. **Verifica stato link & IP (`ip a` / `ipconfig /all`):**
   - Link `DOWN` → Problema L1 (cavo, porta switch `shutdown`/`err-disabled`, SFP).
   - IP `169.254.x.x` → Problema **DHCP** (VLAN, DHCP Relay, scope esaurito).
2. **Test Gateway (`ping <default_gateway>`):**
   - Fallisce → Controlla Subnet Mask, VLAN porta switch, ARP (`ip neigh` / `arp -a`), ACL locale.
3. **Test IP esterno (`ping 8.8.8.8`):**
   - Gateway OK, `8.8.8.8` KO → Controlla tabella di routing (`ip route`), NAT/PAT sul router, firewall in uscita, uplink WAN.
4. **Test DNS (`dig @<dns> <dominio>` / `nslookup`):**
   - `8.8.8.8` OK, nome dominio KO → Problema **DNS** (server DNS errato/down, UDP/TCP 53 bloccato, record A/CNAME errato).
5. **Test Porta Applicativa (`nc -zv <host> 443` / `Test-NetConnection` / `ss -tulnp`):**
   - DNS OK, browser KO → Firewall applicativo/porta chiusa, certificato TLS scaduto, servizio in ascolto solo su `127.0.0.1`, oppure **MTU/PMTUD** (`ping -M do -s 1472`).

### Playbook B — "Rete Lenta / VoIP a Scatti / Packet Loss"
1. **Controlla Contatori Interfaccia (`ip -s -s link` / `ethtool` / `show interface`):**
   - `CRC Errors` + `Late Collisions` → **Duplex Mismatch** (forza auto-negotiation su entrambi i lati) o cavo danneggiato/EMI.
   - `TX/RX Drops` / `Overruns` → Congestione banda o buffer saturo (verifica **QoS/DSCP** per VoIP e *top talkers* via **NetFlow**).
2. **Esegui `mtr -n -r -c 30 <dest>`:** Identifica l'esatto hop in cui inizia il packet loss o il picco di latenza (ricorda: loss su un solo hop intermedio che non prosegue agli hop finali = rate-limiting ICMP, non guasto reale).
3. **Esegui `iperf3 -c <server> -u -b 50M -t 10`:** Verifica **Jitter** (per VoIP ideale `< 30 ms`) e **Packet Loss** (`< 1%`).

### Playbook C — "Wi-Fi Degradato in Ufficio Affollato"
1. **Misura RSSI e SNR:**
   - RSSI `-55 dBm` ma SNR `< 15 dB` → Il segnale è forte, ma il **Noise Floor** è altissimo (interferenza non-Wi-Fi: microonde, radar, dispositivi BT → usa **Spectrum Analyzer**).
   - RSSI `< -78 dBm` → Zona morta / copertura insufficiente / ostacolo metallico o cemento armato.
2. **Controlla Mappa Canali:**
   - Su 2.4 GHz usa SOLO `1, 6, 11` a `20 MHz` (mai channel bonding `40 MHz` su 2.4 GHz!).
   - Su 5 GHz verifica eventi **DFS Radar** che costringono gli AP a cambiare canale improvvisamente.
3. **Sticky Clients:** Se i client restano attaccati a un AP lontano, **riduci** la potenza TX degli AP (invece di aumentarla!) e abilita **802.11k/v/r**.
