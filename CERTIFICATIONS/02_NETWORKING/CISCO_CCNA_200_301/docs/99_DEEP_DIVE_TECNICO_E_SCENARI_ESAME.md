# Deep Dive Tecnico, Internals e Scenari d'Esame — Cisco CCNA 200-301 v1.1

Questo documento di approfondimento copre gli **internals dei protocolli**, la **sintassi CLI Cisco IOS/IOS-XE esatta**, le **matrici decisionali architetturali**, le **trappole d'esame (Exam Traps)** più frequenti e i **playbook di troubleshooting passo-passo** indispensabili per superare con margine i Performance-Based Labs (PBQ) e le domande avanzate del CCNA 200-301 v1.1.

---

## 1. Internals dei Protocolli e Architettura dei Frame/Pacchetti

### 1.1 Anatomia del Frame Ethernet II vs IEEE 802.1Q (Tagging)

```text
Ethernet II (Untagged - 18 byte overhead, payload 46-1500 byte, totale 64-1518 byte):
+---------------+---------------+-----------+----------------------+----------+
| Dest MAC (6B) | Src MAC (6B)  | Type (2B) |  Payload (46-1500B)  | FCS (4B) |
+---------------+---------------+-----------+----------------------+----------+
                                  0x0800=IPv4, 0x0806=ARP, 0x86DD=IPv6

IEEE 802.1Q Tagged Frame (+4 byte -> max 1522 byte; Baby Giant su vecchi switch):
+---------------+---------------+-----------------+-----------+---------------+----------+
| Dest MAC (6B) | Src MAC (6B)  | 802.1Q Tag (4B) | Type (2B) | Payload       | FCS (4B) |
+---------------+---------------+-----------------+-----------+---------------+----------+
                                 /               \
               +----------------+-----+-----+-----+----------------+
               | TPID = 0x8100 (16b)  | PCP | DEI | VLAN ID (12b)  |
               |                      | (3b)| (1b)| 0..4095        |
               +----------------------+-----+-----+----------------+
                                        ^
                                  CoS (0-7, VoIP=5)
```

- **Internals critico:** Quando uno switch inserisce o rimuove il tag 802.1Q, deve **ricalcolare l'FCS (CRC-32)** del frame.
- **VLAN riservate:** `0` (priority-tagged only) e `4095` (riservata di sistema) non sono utilizzabili; quindi le VLAN configurabili sono `1–4094`.

### 1.2 Architettura CAPWAP (Split-MAC) e Flusso di Join di un Lightweight AP

```text
+-------------------+          Switch Access (VLAN 100 Mgmt)           +------------------+
|  Lightweight AP   | -----------------------------------------------> |  Core / L3 SW    |
| (Real-Time MAC:   |   1. DHCP + Option 43 (IP WLC) o DNS CISCO-CAPWAP|  Trunk 802.1Q    |
|  Beacon, Probe,   |   2. CAPWAP Discovery Request (UDP 5246)         |  VLAN 10,20,100  |
|  ACK, RF Crypto)  |   3. DTLS Handshake + CAPWAP Join Req/Resp       +--------+---------+
+-------------------+   4. Image Download (se necessario) + Config              | Trunk
          |             5. RUN State:                                           v
          |                - Control Tunnel (UDP 5246, DTLS cifrato)   +------------------+
          |                - Data Tunnel    (UDP 5247, opz. DTLS)      |   Cisco WLC      |
          v                                                            | (9800 / AireOS)  |
   [ Client Wi-Fi ]  <--- SSID "CORP" mappato su VLAN 10 dal WLC ----> | Auth, Roaming,   |
                     <--- SSID "GUEST" mappato su VLAN 20 dal WLC ---> | RRM, QoS, Policy |
                                                                       +------------------+
```

- **Ordine di scoperta WLC da parte dell'AP (AP Discovery Algorithm):**
  1. Broadcast Layer 3 sulla subnet locale (`255.255.255.255` UDP 5246).
  2. Indirizzi WLC salvati in NVRAM (Primary/Secondary/Tertiary).
  3. **DHCP Option 43** (vendor-specific, contiene l'IP del WLC).
  4. **DNS resolution** del record `CISCO-CAPWAP-CONTROLLER.<local-domain>`.
- **Trappola d'esame Wireless:** Se un AP *FlexConnect* è in modalità **Local Switching**, la porta switch verso l'AP deve essere **TRUNK** (con la VLAN di gestione come Native VLAN), a differenza della modalità **Local** (central switching) dove la porta è **ACCESS**.

### 1.3 Ordine di Operazioni Cisco IOS: NAT vs Routing vs ACL

Una delle trappole più sottili dell'esame CCNA riguarda l'interazione tra **ACL** e **NAT** sullo stesso router:

```text
TRAFFICO INSIDE -> OUTSIDE (Uscita verso Internet):
[Ingresso G0/0 (inside)]
   1. Input ACL (ip access-group ... in)  --> Valuta IP SORGENTE PRIVATO (Inside Local)!
   2. Routing Table Lookup                --> Determina interfaccia di uscita (G0/1 outside)
   3. NAT Inside-to-Outside               --> Traduce Inside Local -> Inside Global
   4. Output ACL (ip access-group ... out)--> Valuta IP SORGENTE PUBBLICO (Inside Global)!
[Uscita G0/1 (outside)]

TRAFFICO OUTSIDE -> INSIDE (Ritorno da Internet):
[Ingresso G0/1 (outside)]
   1. Input ACL (ip access-group ... in)  --> Valuta IP DESTINAZIONE PUBBLICO (Inside Global)!
   2. NAT Outside-to-Inside               --> Traduce Inside Global -> Inside Local
   3. Routing Table Lookup                --> Determina interfaccia di uscita (G0/0 inside)
   4. Output ACL (ip access-group ... out)--> Valuta IP DESTINAZIONE PRIVATO (Inside Local)!
[Uscita G0/0 (inside)]
```

> **Regola salvavita per l'esame:** Se applichi una ACL in uscita (`out`) sull'interfaccia WAN (`outside`) per filtrare gli IP privati `192.168.10.0/24`, **NON farà mai match** perché il pacchetto è già stato tradotto in NAT nell'IP pubblico! La ACL per filtrare la LAN va applicata **`in` sull'interfaccia LAN (`inside`)**.

### 1.4 Macchina a Stati OSPFv2 (FSM) e Pacchetti

```text
  [Down] --(Invio Hello)--> [Init] --(Ricevo Hello con mio RID)--> [2-Way]
                                                                      |
               (Solo se DR/BDR o link Point-to-Point;                 |
                DROTHER <-> DROTHER si fermano qui!)                  v
                                                                  [ExStart] <-- BLOCCO MTU MISMATCH!
                                                                      | (Negoziazione Master/Slave:
                                                                      |  vince RID piu alto)
                                                                      v
                                                                 [Exchange] (Scambio DBD)
                                                                      |
                                                                      v
                                                                  [Loading] (LSR -> LSU -> LSAck)
                                                                      |
                                                                      v
                                                                   [Full]   (LSDB sincronizzata!)
```

---

## 2. Matrici Decisionali ("Quando usare X vs Y")

### 2.1 Inter-VLAN Routing: Router-on-a-Stick (ROAS) vs Switch Layer 3 (SVI)

| Criterio | Router-on-a-Stick (ROAS) | Switch Layer 3 (SVI + `ip routing`) |
| :--- | :--- | :--- |
| **Prestazioni / Collo di bottiglia** | Limitato dalla banda del singolo link trunk (traffico entra ed esce dallo stesso cavo) | **Wire-speed in hardware (ASIC/CEF)**, nessun collo di bottiglia |
| **Scalabilità** | Piccole sedi / branch (pochi Mbps, poche VLAN) | Campus enterprise e Data Center (decine/centinaia di VLAN) |
| **Comandi chiave** | `interface G0/0.10` + `encapsulation dot1Q 10` | `ip routing` + `interface vlan 10` + `no shutdown` |
| **Quando sceglierlo** | Budget ridotto, router esistente con 1 sola porta disponibile | Ogni volta che serve alta velocità inter-VLAN e bassa latenza |

### 2.2 OSPF Network Types su Ethernet: Broadcast vs Point-to-Point

| Criterio | `broadcast` (Default Ethernet) | `point-to-point` (`ip ospf network point-to-point`) |
| :--- | :--- | :--- |
| **Elezione DR / BDR** | **Sì** (attesa Wait Timer = Dead Timer 40s alla prima accensione) | **No** (convergenza immediata) |
| **LSA generati** | Type 1 (Router) + **Type 2 (Network LSA)** | Solo Type 1 (LSDB più leggera) |
| **Indirizzi Multicast** | `224.0.0.5` e `224.0.0.6` | Solo `224.0.0.5` |
| **Quando usarlo** | Segmenti Ethernet condivisi con 3+ router | **Best Practice** su tutti i link Ethernet `/30` o `/31` tra esattamente 2 router |

> **Trappola d'esame:** Se un lato di un link Ethernet è configurato `broadcast` e l'altro `point-to-point`, **l'adiacenza OSPF arriva comunque a `FULL`**, ma **le rotte NON vengono installate nella tabella di routing** perché l'SPF trova un'incoerenza tra LSA Type 1 e Type 2!

### 2.3 FHRP: HSRP vs VRRP vs GLBP

| Scenario Aziendale | Protocollo Corretto | Motivazione Tecnica |
| :--- | :--- | :--- |
| Rete 100% Cisco, 1 gateway attivo e 1 di backup, controllo manuale del ritorno ad Active | **HSRP v2** | Proprietario Cisco, preemption disabilitata di default (`standby X preempt` esplicito), supporta fino a 4096 gruppi |
| Rete **multi-vendor** (es. Router Cisco + Firewall Palo Alto/Juniper) | **VRRP** (RFC 5798) | Unico standard aperto IETF tra i tre; Master/Backup; preemption attiva di default; può usare l'IP reale dell'interfaccia come VIP |
| Rete 100% Cisco che richiede **load balancing automatico** tra più gateway senza creare gruppi multipli per VLAN | **GLBP** | Un AVG risponde alle richieste ARP assegnando VMAC diversi (fino a 4 AVF) in round-robin/weighted |

### 2.4 QoS: Policing vs Shaping

| Caratteristica | **Traffic Policing** | **Traffic Shaping** |
| :--- | :--- | :--- |
| **Azione sul traffico in eccesso** | **Scarta (Drop)** o **Rimarca (Remark DSCP)** immediatamente | **Accoda (Bufferizza)** e rilascia a ritmo costante |
| **Direzione supportata** | **Ingress (in)** ed **Egress (out)** | **Solo Egress (out)** |
| **Effetto su Latenza/Jitter** | Nessun ritardo aggiuntivo, ma causa **ritrasmissioni TCP** | Aumenta leggermente latenza/jitter per via delle code, ma evita drop |
| **Caso d'uso tipico** | Provider ISP in ingresso (enforcement SLA contrattuale) | Router aziendale CE in uscita verso link WAN con CIR inferiore alla velocità fisica |

### 2.5 Automation & Management: NETCONF vs RESTCONF vs Ansible vs Terraform

| Esigenza Operativa | Strumento / Protocollo | Dettaglio Chiave d'Esame |
| :--- | :--- | :--- |
| Configurare 50 switch Cisco IOS senza installare agenti, tramite SSH e file leggibili | **Ansible** | Agentless, Push, SSH, Playbook **YAML** + Inventory |
| Effettuare una chiamata HTTP `PATCH` con payload **JSON** per modificare una descrizione interfaccia su IOS-XE | **RESTCONF** | HTTPS (TCP 443), modelli **YANG**, payload JSON/XML |
| Transazioni atomiche di configurazione (`candidate` datastore, rollback, `lock`) su SSH | **NETCONF** | SSH (TCP **830**), modelli **YANG**, payload **XML** |
| Provisioning dichiarativo di VPC, subnet, firewall e istanze su AWS/Azure/GCP | **Terraform** | Agentless, Push, linguaggio **HCL**, gestione dello *state* |

---

## 3. Configurazioni Complete di Riferimento (Cisco IOS-XE & Ansible)

### 3.1 Hardening Completo + Inter-VLAN + OSPF + HSRP + NAT + ACL (Estratto Produzione)

```ios
hostname R1-DIST
service password-encryption
no ip domain-lookup
ip domain-name corp.internal
username netadmin privilege 15 algorithm-type scrypt secret C1sc0_CCNA!2026
crypto key generate rsa modulus 2048
ip ssh version 2
ip ssh time-out 60
ip ssh authentication-retries 3

!--- Protezione VTY ---
ip access-list standard MGMT_VTY
 permit 10.0.99.0 0.0.0.255
 deny any log

line vty 0 15
 access-class MGMT_VTY in
 transport input ssh
 login local
 exec-timeout 10 0

!--- Interfaccia LAN con HSRP v2 + Object Tracking + DHCP Relay ---
track 1 interface GigabitEthernet0/1 line-protocol

interface GigabitEthernet0/0.10
 description LAN_VENDITE
 encapsulation dot1Q 10
 ip address 192.168.10.2 255.255.255.0
 ip helper-address 10.0.99.10
 ip nat inside
 ip access-group VENDITE_IN in
 standby version 2
 standby 10 ip 192.168.10.1
 standby 10 priority 110
 standby 10 preempt
 standby 10 track 1 decrement 20

!--- Link Uplink P2P verso Core/Edge ---
interface GigabitEthernet0/1
 description UPLINK_R3_EDGE
 ip address 10.0.13.1 255.255.255.252
 ip ospf 1 area 0
 ip ospf network point-to-point
 ip nat outside
 no shutdown

!--- OSPF con Reference Bandwidth 10G e Passive Default ---
router ospf 1
 router-id 1.1.1.1
 auto-cost reference-bandwidth 10000
 passive-interface default
 no passive-interface GigabitEthernet0/1
```

### 3.2 Playbook Ansible per Backup e Configurazione VLAN su Cisco IOS

```yaml
---
- name: Configurazione VLAN e NTP su Switch Cisco IOS
  hosts: campus_switches
  gather_facts: false
  connection: ansible.netcommon.network_cli
  vars:
    ansible_network_os: cisco.ios.ios

  tasks:
    - name: Crea VLAN 10 e 20
      cisco.ios.ios_vlans:
        config:
          - vlan_id: 10
            name: VENDITE
            state: active
          - vlan_id: 20
            name: IT_ADMIN
            state: active
        state: merged

    - name: Configura server NTP e salva startup-config
      cisco.ios.ios_config:
        lines:
          - ntp server 10.0.99.10 prefer
          - logging host 10.0.99.50
          - logging trap warnings
        save_when: modified
```

---

## 4. Top 12 Trappole d'Esame CCNA 200-301 (Exam Traps)

| # | Trappola Classica all'Esame | Comportamento Reale Cisco IOS |
| :-: | :--- | :--- |
| 1 | **`switchport trunk allowed vlan 30`** su un trunk già configurato con `10,20` | **SOVRASCRIVE** la lista rimuovendo 10 e 20! Per aggiungere si usa **`switchport trunk allowed vlan add 30`**. |
| 2 | **`spanning-tree vlan 10 root primary`** | Non imposta sempre `24576`! È una macro: se il Root attuale ha priority `32768`, la imposta a `24576`; se il Root attuale ha priority `< 24576` (es. `16384`), la imposta a **`root_attuale - 4096`** (`12288`). |
| 3 | **OSPF `network 10.1.1.0 0.0.0.255 area 0`** | NON annuncia direttamente quella subnet! **Seleziona le interfacce** il cui IP corrisponde a indirizzo+wildcard; OSPF poi annuncia la **subnet mask reale dell'interfaccia** (anche se fosse `/26` o `/30`). |
| 4 | **`default-information originate`** senza rotta `0.0.0.0/0` in tabella | OSPF **NON** genera la default route `O*E2` se il router non ha già una `0.0.0.0/0` in RIB, a meno di aggiungere la keyword **`always`**. |
| 5 | **Stateless vs Stateful DHCPv6 (Flag RA)** | `M=0, O=0` = solo SLAAC; `M=0, O=1` = SLAAC + Stateless DHCPv6 (solo DNS); **`M=1`** = Stateful DHCPv6 (IP + DNS dal server). |
| 6 | **IPv6 Static Route con Link-Local Next-Hop** | `ipv6 route 2001:db8:2::/64 fe80::2` **FALLISCE**! I Link-Local non sono univoci tra interfacce: è obbligatorio specificare l'interfaccia di uscita (`ipv6 route 2001:db8:2::/64 G0/0 fe80::2`). |
| 7 | **Dimenticare `ipv6 unicast-routing`** | Senza questo comando globale, un router Cisco IOS **non inoltra pacchetti IPv6** e non invia Router Advertisement (RA). |
| 8 | **DHCP Snooping Option 82 su switch di accesso** | Di default su IOS, DHCP Snooping inserisce **Option 82** e imposta `giaddr = 0.0.0.0`; i router DHCP Relay/Server scartano il pacchetto se non vedono `no ip dhcp snooping information option` sullo switch! |
| 9 | **Ordine di valutazione ACL e `implicit deny`** | Inserire una nuova riga senza sequence number la mette in fondo (dopo un `permit any` o prima dell'implicit deny). Usare sempre **Named ACL con sequence number** (`10`, `20`, `30`). |
| 10 | **DAI (Dynamic ARP Inspection) e Host con IP Statico** | Se un server ha IP statico, non esiste nella DHCP Snooping Binding Table → DAI scarta tutti i suoi ARP! Soluzione: creare una **`arp access-list`** statica e applicarla con `ip arp inspection filter <ACL> vlan <ID>`. |
| 11 | **Ripristino di una porta in `err-disabled`** | Non basta collegare un altro cavo! Servono `shutdown` seguito da `no shutdown` (oppure `errdisable recovery cause <causa>` + `errdisable recovery interval <sec>`). |
| 12 | **PBQ Labs all'esame Pearson VUE** | **Salva sempre la configurazione** con `copy running-config startup-config` (o `wr`) su ogni dispositivo modificato, e verifica con i comandi `show` prima di cliccare *Next* (non si può tornare indietro!). |

---

## 5. Playbook di Troubleshooting Passo-Passo

### 5.1 Decodifica Rapida di `show ip interface brief` (Status / Protocol)

| Status (Layer 1) | Protocol (Layer 2) | Significato e Causa Probabile |
| :--- | :--- | :--- |
| `administratively down` | `down` | Interfaccia spenta manualmente (`shutdown`). Esegui `no shutdown`. |
| `down` | `down` | Problema fisico: cavo scollegato/guasto, porta remota spenta, SFP incompatibile. |
| `up` | `down` | Layer 1 OK, problema Layer 2: mismatch incapsulamento (es. PPP/HDLC su serial), keepalive mancanti, porta in `err-disabled` (su alcuni switch appare `down/down` con `(err-disabled)` in `show int status`). |
| `up` | `up` | Layer 1 e Layer 2 operativi. Passare al troubleshooting Layer 3 (IP, mask, routing, ACL). |

### 5.2 Playbook: Adiacenza OSPF NON si forma o è bloccata

1. **Verifica base:** `show ip ospf interface brief` → L'interfaccia è elencata? È marcata `passive-interface`?
2. **Stato `DOWN` (nessun neighbor in `show ip ospf neighbor`):**
   - Verifica IP e **Subnet Mask** sui due lati (`show ip interface brief` / `show run int`).
   - Verifica **Area ID** identico (`show ip ospf interface G0/0`).
   - Verifica **Timer Hello / Dead** (`Hello 10, Dead 40`).
   - Verifica che nessuna **ACL** blocchi il protocollo IP **89** o multicast `224.0.0.5`.
   - Verifica **Router ID** duplicati (`show ip ospf`).
3. **Stato `INIT` (unidirezionale):**
   - Il vicino invia Hello ma non vede i tuoi → controlla ACL inbound sul vicino, link fibra unidirezionale o mismatch autenticazione.
4. **Stato `2-WAY` permanente:**
   - Se entrambi sono `DROTHER` su rete Ethernet → **comportamento NORMALE**!
   - Se *tutti* i router sulla subnet hanno `ip ospf priority 0` → nessun DR eletto, restano tutti in `2-Way`! Alza la priorità almeno su un router.
5. **Stato `EXSTART` / `EXCHANGE` bloccato:**
   - **MTU Mismatch** tra le due interfacce! Verifica con `show interfaces G0/0 | include MTU` e uniforma (`ip mtu 1500`) o usa `ip ospf mtu-ignore`.
6. **Stato `FULL` ma rotte assenti in `show ip route`:**
   - Controlla **Network Type Mismatch** (`broadcast` vs `point-to-point`) con `show ip ospf interface`.
   - Controlla se una rotta statica/EIGRP con **AD inferiore a 110** sta mascherando OSPF.

### 5.3 Playbook: EtherChannel NON si aggrega (`show etherchannel summary`)

1. Esegui `show etherchannel summary`:
   - `Po1(SD)` = Layer 2 Down; `(I)` = Stand-alone; `(s)` = Suspended; `(D)` = Down.
2. Verifica compatibilità protocollo e modalità:
   - LACP: `active+active` o `active+passive` (MAI `passive+passive`, MAI `active+on`).
   - PAgP: `desirable+desirable` o `desirable+auto`.
3. Confronta i parametri delle interfacce fisiche (`show running-config interface G0/1` e `G0/2`):
   - Stessa **speed** e **duplex**.
   - Stessa modalità (**access** o **trunk**).
   - Stessa **Native VLAN** e identica lista **`allowed vlan`**.
4. Se una porta è `(err-disabled)` per *channel-misconfig*: correggi il lato remoto, poi `shutdown` / `no shutdown` sull'interfaccia `Port-channel`.
