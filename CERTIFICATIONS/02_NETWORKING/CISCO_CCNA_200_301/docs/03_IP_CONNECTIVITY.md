# Dominio 3: IP Connectivity (25%)

Il Dominio 3 è il **più pesante dell'intero esame CCNA (25%)**. Qui si concentrano le domande di lettura della tabella di routing (`show ip route`), scelta del percorso migliore, configurazione di rotte statiche IPv4/IPv6, OSPFv2 Single-Area e protocolli di ridondanza del gateway (FHRP).

---

## 1. Anatomia della Tabella di Routing e Selezione del Percorso

Quando un router riceve un pacchetto IP, sceglie la rotta seguendo una gerarchia rigorosa che **devi memorizzare alla perfezione**:

### Regola 1: Longest Prefix Match (SEMPRE al primo posto!)
Il router confronta l'IP destinazione con tutte le rotte in tabella e sceglie **SEMPRE la rotta con la subnet mask più lunga (più specifica)**, **indipendentemente da Administrative Distance o Metrica!**
- *Esempio:* Per raggiungere `10.1.5.20`, tra:
  - `O 10.1.0.0/16 [110/2]`
  - `S 10.1.5.0/24 [1/0]`
  - `R 10.1.5.16/28 [120/3]`
  Vince **`10.1.5.16/28`** (RIP, AD 120) perché `/28` è più specifico di `/24` e `/16`!

### Regola 2: Administrative Distance (AD) — a parità di prefisso esatto
Se due protocolli diversi offrono **esattamente lo stesso prefisso** (es. entrambi `10.1.5.0/24`), il router installa nella tabella di routing solo quello con **AD più bassa** (più affidabile):

| Sorgente della Rotta | Codice `show ip route` | Administrative Distance (AD) |
| :--- | :---: | :---: |
| Connected | `C` | **0** |
| Static Route | `S` | **1** |
| eBGP (External BGP) | `B` | **20** |
| Internal EIGRP | `D` | **90** |
| **OSPF** | `O` | **110** |
| IS-IS | `i` | **115** |
| RIP | `R` | **120** |
| External EIGRP | `D EX` | **170** |
| iBGP (Internal BGP) | `B` | **200** |
| Unknown / Unreachable | — | **255** (mai installata) |

### Regola 3: Metrica — a parità di prefisso e di protocollo
Se lo **stesso protocollo** (es. OSPF) conosce due percorsi per `10.1.5.0/24`, sceglie quello con la **metrica più bassa** (per OSPF = Costo; per RIP = Hop Count; per EIGRP = Bandwidth + Delay). Se le metriche sono identiche, OSPF esegue automaticamente **ECMP (Equal-Cost Multi-Path)** Load Balancing (default fino a 4 percorsi).

### Leggere `show ip route`
```text
Gateway of last resort is 203.0.113.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 203.0.113.1
      10.0.0.0/8 is variably subnetted, 3 subnets, 2 masks
C        10.0.1.0/24 is directly connected, GigabitEthernet0/0
L        10.0.1.1/32 is directly connected, GigabitEthernet0/0
O        10.0.2.0/24 [110/65] via 10.0.1.2, 00:14:32, GigabitEthernet0/0
```
- **`C` (Connected):** Rete dell'interfaccia attiva (`up/up`).
- **`L` (Local):** Indirizzo `/32` dell'interfaccia stessa del router.
- **`S*`:** Rotta statica candidata a **Default Route** (`0.0.0.0/0`).
- **`[110/65]`:** `[Administrative Distance / Metrica]`.

---

## 2. Static Routing IPv4 e IPv6 (Incluso Floating Static)

### Sintassi IPv4
```ios
! Rotta statica verso rete specifica (con next-hop IP — raccomandato su Ethernet):
Router(config)# ip route 192.168.20.0 255.255.255.0 10.0.0.2

! Default Route (Gateway of Last Resort):
Router(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1

! Host Route (/32):
Router(config)# ip route 172.16.1.50 255.255.255.255 10.0.0.2

! Floating Static Route (backup di OSPF: AD = 115 > 110 di OSPF!):
Router(config)# ip route 192.168.20.0 255.255.255.0 10.0.99.2 115
```
> **Floating Static Route:** Rimane nascosta finché la rotta primaria (es. OSPF AD 110) è presente. Se OSPF cade, la rotta statica con AD 115 entra automaticamente in tabella!

### Sintassi IPv6
```ios
Router(config)# ipv6 unicast-routing
Router(config)# ipv6 route 2001:db8:2::/64 2001:db8:12::2
Router(config)# ipv6 route ::/0 2001:db8:12::2

! Se il next-hop è un indirizzo Link-Local (fe80::), DEVI specificare l'interfaccia di uscita!
Router(config)# ipv6 route 2001:db8:2::/64 GigabitEthernet0/0 fe80::2
```

---

## 3. OSPFv2 Single-Area (Open Shortest Path First)

OSPFv2 (RFC 2328) è un protocollo di routing dinamico **Link-State**, classless, standard aperto, che utilizza l'algoritmo **SPF (Dijkstra)** per calcolare il percorso più breve costruendo una mappa topologica completa (**LSDB — Link-State Database**) identica su tutti i router della stessa Area (`Area 0` = Backbone Area).

### Router ID (RID) — Ordine di Elezione
Un identificativo a 32 bit (formato IPv4) unico per ogni router OSPF:
1. Comando manuale **`router-id X.X.X.X`** (priorità massima).
2. Indirizzo IPv4 **più alto** tra le interfacce **Loopback** attive (`up/up`).
3. Indirizzo IPv4 **più alto** tra le interfacce **fisiche** attive (`up/up`).
*(Il cambio di RID ha effetto solo dopo `clear ip ospf process` o riavvio.)*

### I 5 Tipi di Pacchetti OSPF (Protocollo IP 89)
1. **Hello (Type 1):** Scopre i vicini e mantiene le adiacenze (Multicast `224.0.0.5`).
2. **DBD (Database Description, Type 2):** Sommario degli LSA presenti nella propria LSDB.
3. **LSR (Link-State Request, Type 3):** Richiesta dettagliata di specifici LSA mancanti o più recenti.
4. **LSU (Link-State Update, Type 4):** Invio completo degli LSA richiesti (contiene gli LSA veri e propri).
5. **LSAck (Link-State Acknowledgment, Type 5):** Conferma di ricezione degli LSU.

### I 7 Stati di Adiacenza OSPF (Fondamentale per l'Esame!)

| # | Stato | Cosa Accade |
| :-: | :--- | :--- |
| 1 | **Down** | Nessun pacchetto Hello ricevuto dal vicino. |
| 2 | **Init** | Ricevuto un Hello dal vicino, ma il proprio Router ID **non** è ancora nella lista dei vicini del pacchetto ricevuto. |
| 3 | **2-Way** | Ricevuto un Hello che contiene il proprio Router ID: comunicazione bidirezionale confermata! **Qui avviene l'elezione di DR e BDR** su reti Broadcast/NBMA. Due `DROTHER` restano permanentemente in stato **`2-Way`** tra loro (è normale!). |
| 4 | **ExStart** | Negoziazione Master/Slave (vince il RID più alto) e numero di sequenza iniziale per lo scambio DBD. *(Spesso bloccato qui per **MTU Mismatch**!)* |
| 5 | **Exchange** | Scambio dei pacchetti DBD (sommario della LSDB). |
| 6 | **Loading** | Invio di LSR per gli LSA mancanti, ricezione di LSU e conferma con LSAck. |
| 7 | **Full** | Le LSDB sono completamente sincronizzate; adiacenza completa! |

### Elezione DR (Designated Router) e BDR (Backup Designated Router)
Su reti multi-accesso **Broadcast** (Ethernet), per evitare $N(N-1)/2$ adiacenze complete e tempeste di LSA:
- Tutti i `DROTHER` formano adiacenza **FULL** solo con il **DR** e il **BDR** (inviando aggiornamenti a `224.0.0.6`). Il DR ridistribuisce poi gli LSA a tutti i router su `224.0.0.5`.
- **Criterio di elezione:**
  1. **OSPF Interface Priority PIÙ ALTA** (default `1`, range `0`–`255`; `0` esclude il router dall'elezione).
  2. A parità di priorità, **Router ID PIÙ ALTO**.
- **NON è Preemptive!** Se entra un nuovo router con priorità o RID più alto, NON sostituisce il DR attuale finché il DR (e il BDR) non cadono o si resetta il processo OSPF.

### Requisiti Obbligatori per Formare un'Adiacenza OSPF
Affinché due router diventino vicini OSPF, devono coincidere:
1. **Stessa Subnet e Subnet Mask** (su reti Broadcast/Point-to-Point).
2. **Stesso Area ID** (es. entrambi Area 0).
3. **Stessi Timer Hello e Dead** (default Broadcast/P2P: Hello `10s`, Dead `40s`; NBMA: `30s`/`120s`).
4. **Stessa Autenticazione** (tipo e password).
5. **Stesso Stub Area Flag** e **Stessa MTU** (altrimenti restano bloccati in `ExStart`).
6. **Router ID diversi** (se duplicati, nessuna adiacenza!).

### Calcolo del Costo OSPF
$$\text{Cost} = \frac{\text{Reference Bandwidth (default 100 Mbps)}}{\text{Interface Bandwidth}}$$
- Poiché il costo è un intero $\ge 1$, con il default `100 Mbps` tutte le interfacce FastEthernet (100M), GigabitEthernet (1G) e 10G hanno **Costo = 1**!
- **Soluzione:** Aumentare la Reference Bandwidth su **tutti** i router OSPF (es. `auto-cost reference-bandwidth 10000` per reti fino a 10 Gbps: 10G=1, 1G=10, 100M=100) oppure impostare il costo manualmente sull'interfaccia (`ip ospf cost <valore>`).

### Tipi di Rete OSPF e Passive Interface
- **Broadcast** (default su Ethernet): Elegge DR/BDR, Hello 10s / Dead 40s.
- **Point-to-Point** (default su Serial, configurabile su link Ethernet P2P con `ip ospf network point-to-point`): **NESSUNA elezione DR/BDR** (convergenza più veloce!), Hello 10s / Dead 40s.
- **Passive Interface (`passive-interface g0/1`):** Impedisce l'invio/ricezione di Hello su interfacce LAN verso gli utenti finali (sicurezza e risparmio banda), **continuando però ad annunciare la subnet** in OSPF!

### Configurazione e Verifica OSPFv2 (Cisco IOS)
```ios
Router(config)# router ospf 1
Router(config-router)# router-id 1.1.1.1
Router(config-router)# auto-cost reference-bandwidth 10000
Router(config-router)# passive-interface default
Router(config-router)# no passive-interface GigabitEthernet0/0
Router(config-router)# network 10.0.12.0 0.0.0.3 area 0
Router(config-router)# default-information originate    ! propaga la rotta statica 0.0.0.0/0

! Metodo moderno per-interfaccia (alternativo al comando network):
Router(config)# interface GigabitEthernet0/1
Router(config-if)# ip ospf 1 area 0
Router(config-if)# ip ospf priority 200
Router(config-if)# ip ospf network point-to-point

! Comandi di verifica:
Router# show ip ospf neighbor
Router# show ip ospf interface brief
Router# show ip ospf interface GigabitEthernet0/1
Router# show ip ospf database
Router# show ip route ospf
```

### Edge-Case e Trappole OSPF da Conoscere all'Esame
- **Wildcard nel comando `network`:** Il comando `network 10.0.12.0 0.0.0.3 area 0` **non annuncia quella subnet direttamente**, ma seleziona le interfacce locali il cui IP rientra nel range; OSPF annuncia poi la **subnet mask reale** configurata sull'interfaccia.
- **`default-information originate` vs `always`:** Senza `always`, il router inietta la default route `O*E2 0.0.0.0/0` **solo se possiede già una `0.0.0.0/0` attiva** nella propria tabella di routing. Con `always`, la inietta incondizionatamente.
- **Network Type Mismatch (`broadcast` vs `point-to-point`):** I due router possono raggiungere lo stato `FULL` (se Hello/Dead coincidono), ma **le rotte non compaiono in `show ip route`** per incoerenza tra LSA Type 1 e Type 2 nell'algoritmo SPF!
- **HSRP Object Tracking (`standby 10 track 1 decrement 20`):** Se cade l'uplink WAN di R1 (Active, priority 110), la priorità scende automaticamente a `90` (< `100` di R2) consentendo a R2 (con `preempt`) di subentrare come Active.

---

## 4. First Hop Redundancy Protocols (FHRP): HSRP, VRRP, GLBP

Se un'azienda ha due router verso Internet ma gli host hanno un solo Default Gateway configurato, la caduta del router primario isola la LAN. I protocolli **FHRP** condividono un **Virtual IP (VIP)** e un **Virtual MAC (VMAC)** tra più router: gli host puntano al VIP e, se il router attivo cade, quello di standby subentra in pochi secondi.

| Caratteristica | HSRP (Hot Standby Router Protocol) | VRRP (Virtual Router Redundancy Protocol) | GLBP (Gateway Load Balancing Protocol) |
| :--- | :--- | :--- | :--- |
| **Standard** | Proprietario Cisco | **Standard Aperto (IETF RFC 5798)** | Proprietario Cisco |
| **Ruoli** | **Active** / **Standby** | **Master** / **Backup** | **AVG** (Active Virtual Gateway) + fino a 4 **AVF** |
| **Load Balancing** | Solo multi-gruppo (manuale per VLAN) | Solo multi-gruppo | **Nativo** (l'AVG risponde alle ARP con VMAC diversi) |
| **Priorità Default** | 100 (più alta vince) | 100 (più alta vince) | 100 (più alta vince) |
| **Preemption Default** | **Disabilitata** (`standby X preempt`) | **Abilitata** di default | Disabilitata per AVG |
| **Virtual MAC** | v1: `0000.0c07.acXX` / v2: `0000.0c9f.fXXX` | `0000.5e00.01XX` | `0007.b400.XXYY` |
| **Multicast IP** | v1: `224.0.0.2` / v2: `224.0.0.102` (UDP 1985) | `224.0.0.18` (IP Proto 112) | `224.0.0.102` (UDP 3222) |

### Configurazione HSRP v2 (Cisco IOS)
```ios
! Router 1 (Active):
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ip address 192.168.10.2 255.255.255.0
R1(config-if)# standby version 2
R1(config-if)# standby 10 ip 192.168.10.1
R1(config-if)# standby 10 priority 110
R1(config-if)# standby 10 preempt

! Router 2 (Standby):
R2(config)# interface GigabitEthernet0/0
R2(config-if)# ip address 192.168.10.3 255.255.255.0
R2(config-if)# standby version 2
R2(config-if)# standby 10 ip 192.168.10.1

R1# show standby brief
```

---

## Riepilogo Rapido per l'Esame (Dominio 3)
- Ordine di selezione rotta: **1. Longest Prefix Match** → **2. Administrative Distance più bassa** → **3. Metrica più bassa**.
- AD chiave: Connected `0`, Static `1`, eBGP `20`, EIGRP `90`, OSPF `110`, RIP `120`.
- OSPF `DROTHER` ↔ `DROTHER` restano in **`2-Way`** (normale); bloccati in **`ExStart`** = probabile **MTU Mismatch**.
- Elezione DR/BDR: Priority più alta (0 = mai DR), poi RID più alto; **non è preemptive**.
- HSRP = Cisco (`Active/Standby`, preempt OFF di default); VRRP = Standard aperto (`Master/Backup`, preempt ON di default); GLBP = Cisco con Load Balancing nativo (AVG/AVF).
