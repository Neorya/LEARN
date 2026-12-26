# Dominio 2: Network Access (20%)

Il Dominio 2 copre tutta l'infrastruttura di accesso Layer 2 cablata e wireless: switching Ethernet, VLAN, Trunking 802.1Q, Inter-VLAN Routing, EtherChannel, Spanning Tree Protocol (STP/RSTP) e reti Wi-Fi gestite da WLC tramite CAPWAP.

---

## 1. Switching Ethernet e Tabella MAC (CAM Table)

Uno switch Layer 2 esegue 3 azioni principali sui frame Ethernet:
1. **Learning:** Esamina il **MAC Sorgente** di ogni frame in ingresso e lo associa alla porta e alla VLAN nella MAC Address Table (aging time default: **300 secondi**).
2. **Forwarding / Filtering:** Esamina il **MAC Destinazione**:
   - Se presente nella tabella su una porta diversa → inoltra (*Forward*) solo su quella porta.
   - Se presente sulla stessa porta di ingresso → scarta (*Filter*).
3. **Flooding:** Se il MAC Destinazione è **Unknown Unicast**, **Broadcast** (`FFFF.FFFF.FFFF`) o **Multicast** (senza IGMP Snooping), lo switch replica il frame su **tutte le porte della stessa VLAN tranne quella di ingresso**.

```ios
Switch# show mac address-table
Switch# show mac address-table dynamic vlan 10
Switch# clear mac address-table dynamic
```

---

## 2. VLAN, 802.1Q Trunking, Native VLAN e DTP

### Cos'è una VLAN (Virtual LAN)
Una VLAN segmenta logicamente uno switch fisico in più **domini di broadcast indipendenti** (ognuno associato tipicamente a una subnet IPv4/IPv6 distinta).
- **VLAN 1:** VLAN di default (non eliminabile).
- **Normal Range:** VLAN `1`–`1005` (salvate in `vlan.dat`; `1002`–`1005` riservate a Token Ring/FDDI).
- **Extended Range:** VLAN `1006`–`4094` (salvate solo in `running-config` in modalità VTP Transparent/Off).
- **Data VLAN vs Voice VLAN:** Una singola porta di accesso può trasportare traffico dati PC (untagged) e traffico VoIP di un telefono IP Cisco (tagged con CoS 5) tramite `switchport voice vlan <id>`.

### IEEE 802.1Q Trunking e Native VLAN
Per trasportare il traffico di più VLAN su un singolo link tra due switch (o tra switch e router) si usa un **Trunk 802.1Q**, che inserisce un **Tag di 4 byte** nell'header Ethernet (contenente TPID `0x8100`, 3 bit PCP/CoS, 1 bit DEI e **12 bit VLAN ID** = 4096 VLAN possibili).
- **Native VLAN (default VLAN 1):** I frame appartenenti alla Native VLAN attraversano il trunk **SENZA tag 802.1Q** (*untagged*).
- **Attenzione sicurezza ed esame:** Entrambi i lati di un trunk devono avere la **stessa Native VLAN**, altrimenti si genera un *Native VLAN Mismatch* (segnalato da CDP/STP) che può causare perdite di traffico e vulnerabilità di *VLAN Hopping*. Best practice: spostare la Native VLAN su una VLAN inutilizzata (es. VLAN 999) e disabilitare DTP.

### DTP (Dynamic Trunking Protocol)
Protocollo proprietario Cisco che negozia automaticamente lo stato Access/Trunk:

| Lato A \ Lato B | `dynamic auto` | `dynamic desirable` | `trunk` | `access` |
| :--- | :---: | :---: | :---: | :---: |
| **`dynamic auto`** | Access | **Trunk** | **Trunk** | Access |
| **`dynamic desirable`** | **Trunk** | **Trunk** | **Trunk** | Access |
| **`trunk`** | **Trunk** | **Trunk** | **Trunk** | Errore (Limited) |
| **`access`** | Access | Access | Errore (Limited) | Access |

> **Best Practice:** Configurare sempre manualmente `switchport mode access` o `switchport mode trunk` e aggiungere **`switchport nonegotiate`** sulle porte trunk per disattivare DTP.

### Configurazione Cisco IOS — VLAN e Trunk
```ios
Switch(config)# vlan 10
Switch(config-vlan)# name VENDITE
Switch(config)# vlan 20
Switch(config-vlan)# name VOICE_VOIP

Switch(config)# interface range GigabitEthernet0/1 - 12
Switch(config-if-range)# switchport mode access
Switch(config-if-range)# switchport access vlan 10
Switch(config-if-range)# switchport voice vlan 20

Switch(config)# interface GigabitEthernet0/24
Switch(config-if)# switchport trunk encapsulation dot1q   ! (solo su switch L3/vecchi IOS)
Switch(config-if)# switchport mode trunk
Switch(config-if)# switchport trunk native vlan 999
Switch(config-if)# switchport trunk allowed vlan 10,20,99
Switch(config-if)# switchport nonegotiate

Switch# show vlan brief
Switch# show interfaces trunk
Switch# show interfaces GigabitEthernet0/24 switchport
```

---

## 3. Inter-VLAN Routing (ROAS e Multilayer Switch SVI)

Host su VLAN diverse non possono comunicare direttamente a Layer 2; serve un dispositivo Layer 3.

### Metodo 1: Router-on-a-Stick (ROAS)
Un router si collega a uno switch tramite un singolo cavo **trunk 802.1Q** e usa **subinterface logiche**:
```ios
Router(config)# interface GigabitEthernet0/0
Router(config-if)# no shutdown

Router(config)# interface GigabitEthernet0/0.10
Router(config-subif)# encapsulation dot1Q 10
Router(config-subif)# ip address 192.168.10.1 255.255.255.0

Router(config)# interface GigabitEthernet0/0.999
Router(config-subif)# encapsulation dot1Q 999 native
```

### Metodo 2: Switch Layer 3 con SVI (Consigliato in Enterprise)
Lo switch L3 instrada in hardware tra le VLAN tramite interfacce virtuali `interface vlan <id>`:
```ios
L3Switch(config)# ip routing
L3Switch(config)# interface vlan 10
L3Switch(config-if)# ip address 192.168.10.1 255.255.255.0
L3Switch(config-if)# no shutdown

! Porta routed pura (es. verso un router WAN):
L3Switch(config)# interface GigabitEthernet0/24
L3Switch(config-if)# no switchport
L3Switch(config-if)# ip address 10.0.0.1 255.255.255.252
```

---

## 4. Protocolli di Discovery: CDP e LLDP

- **CDP (Cisco Discovery Protocol):** Proprietario Cisco, Layer 2, invia messaggi multicast ogni **60 secondi** (holdtime 180s). Attivo di default.
- **LLDP (Link Layer Discovery Protocol — IEEE 802.1AB):** Standard aperto multi-vendor, Layer 2, timer default **30 secondi** (holdtime 120s). Disattivo di default su Cisco (`lldp run`).
- **Sicurezza:** Disabilitare CDP/LLDP sulle porte verso host esterni o ISP (`no cdp enable`, `no lldp transmit`).
- **Verifica:** `show cdp neighbors [detail]`, `show lldp neighbors [detail]`.

---

## 5. EtherChannel (Link Aggregation: LACP, PAgP, Statico)

Aggrega fino a **8 link fisici attivi** (fino a 16 configurati in LACP con 8 in standby) in un unico link logico (**Port-Channel**), aumentando la banda, offrendo failover istantaneo ed evitando che STP blocchi i link ridondanti.

| Protocollo | Standard | Modalità che si accoppiano per formare il canale |
| :--- | :--- | :--- |
| **LACP** | IEEE 802.3ad (Aperto) | `active` + `active`, oppure `active` + `passive` (*NO `passive`+`passive`*) |
| **PAgP** | Proprietario Cisco | `desirable` + `desirable`, oppure `desirable` + `auto` (*NO `auto`+`auto`*) |
| **Static (On)** | Nessun protocollo | `on` + `on` (*pericoloso: non verifica coerenza cablaggio*) |

**Requisiti obbligatori di compatibilità su tutte le porte del bundle:** Stessa velocità, stesso duplex, stessa modalità (Access o Trunk), stessa VLAN di accesso / stesse Allowed VLAN e Native VLAN.

```ios
Switch(config)# interface range GigabitEthernet0/1 - 2
Switch(config-if-range)# channel-group 1 mode active
Switch(config)# interface Port-channel 1
Switch(config-if)# switchport mode trunk

Switch# show etherchannel summary
```
> **Output `show etherchannel summary` da ricordare per l'esame:** `(SU)` = Layer 2 In Use; `(RU)` = Layer 3 In Use; `(P)` = porta bundled nel port-channel; `(I)` = stand-alone (errore di configurazione/mismatch); `(D)` = down.

---

## 6. Spanning Tree Protocol (STP 802.1D) e Rapid STP (RSTP 802.1w)

Senza STP, collegamenti ridondanti Layer 2 causano **Broadcast Storms**, **instabilità della MAC Table** e **frame duplicati**. STP crea una topologia logica ad albero priva di loop.

### Elezione del Root Bridge e Ruoli delle Porte (Algoritmo Passo-Passo)
1. **Elezione del Root Bridge:** Vince lo switch con il **Bridge ID (BID) PIÙ BASSO**:
   $$\text{BID} = \text{Bridge Priority (default 32768)} + \text{Extended System ID (VLAN ID)} + \text{Base MAC Address}$$
   *Nota:* La priorità deve essere un multiplo di **4096** (`0, 4096, 8192, ..., 32768`).
2. **Root Port (RP):** Ogni switch **non-Root** elegge **UNA sola Root Port** (il percorso migliore verso il Root Bridge), usando questi 4 tie-breaker in ordine rigoroso:
   1. **Lowest Root Path Cost** (somma dei costi STP fino al Root).
   2. **Lowest Sender Bridge ID** (BID dello switch upstream).
   3. **Lowest Sender Port ID** (Priority.PortNumber dello switch upstream, es. `128.1` batte `128.2`).
   4. **Lowest Local Port ID** (usato solo se connessi via hub).
3. **Designated Port (DP):** Su ogni singolo segmento/link fisico viene eletta **UNA Designated Port** (tutte le porte del Root Bridge sono sempre DP!). Vince lo switch con il costo verso il Root più basso (a parità, BID più basso).
4. **Blocking / Alternate Port:** Tutte le porte rimanenti vengono poste in stato di blocco (non inoltrano traffico dati, ma continuano a ricevere BPDU).

### Costi delle Porte STP (IEEE 802.1D vs 802.1t)
- **10 Mbps:** 100 (short) / 2,000,000 (long)
- **100 Mbps:** **19** (short) / 200,000 (long)
- **1 Gbps:** **4** (short) / 20,000 (long)
- **10 Gbps:** **2** (short) / 2,000 (long)

### Confronto STP (802.1D) vs RSTP (802.1w)

| Caratteristica | STP 802.1D (PVST+) | RSTP 802.1w (Rapid PVST+) |
| :--- | :--- | :--- |
| **Tempo di Convergenza** | 30–50 secondi (Max Age 20s + Listen 15s + Learn 15s) | **1–2 secondi** (meccanismo Proposal/Agreement) |
| **Stati delle Porte** | Disabled, Blocking, Listening, Learning, Forwarding | **Discarding**, **Learning**, **Forwarding** |
| **Ruoli delle Porte** | Root, Designated, Non-Designated (Blocking) | Root, Designated, **Alternate** (backup RP), **Backup** (backup DP su hub) |
| **Tipi di Link RSTP** | N/A | **Point-to-Point** (Full-Duplex), **Shared** (Half-Duplex), **Edge** (PortFast) |

### Protezioni STP Obbligatorie per l'Esame
- **PortFast:** Applicato alle porte di accesso verso PC/server; salta Listening/Learning passando subito a **Forwarding** e non genera TCN (Topology Change Notification) quando il PC si riavvia.
- **BPDU Guard:** Applicato insieme a PortFast sulle porte edge. Se riceve un BPDU (es. qualcuno collega uno switch abusivo), mette immediatamente la porta in stato **`err-disabled`**.
- **Root Guard:** Impedisce che una porta downstream possa diventare Root Port se uno switch esterno annuncia un BID inferiore (pone la porta in stato `root-inconsistent`).

```ios
Switch(config)# spanning-tree mode rapid-pvst
Switch(config)# spanning-tree vlan 10 root primary        ! abbassa priority a 24576 (o 4096 sotto il root attuale)
Switch(config)# spanning-tree vlan 10 root secondary      ! imposta priority a 28672

! Abilitazione globale PortFast e BPDU Guard su tutte le porte access:
Switch(config)# spanning-tree portfast default
Switch(config)# spanning-tree portfast bpduguard default

Switch# show spanning-tree vlan 10
```

---

## 7. Architetture Wireless, CAPWAP e WLC

### Banda di Frequenza e Canali Wi-Fi (IEEE 802.11)
- **2.4 GHz (802.11b/g/n/ax):** Maggiore portata e penetrazione muri, ma solo **3 canali non sovrapposti: 1, 6, 11** (20 MHz ciascuno). Alta interferenza (Bluetooth, microonde).
- **5 GHz (802.11a/n/ac/ax):** Più di 20 canali non sovrapposti, supporto channel bonding (40/80/160 MHz), velocità molto più elevate, portata inferiore.
- **6 GHz (Wi-Fi 6E / Wi-Fi 7 — 802.11ax/be):** Spettro pulito con canali fino a 160/320 MHz.

### Architetture Cisco Wireless
1. **Autonomous AP:** Ogni AP è gestito singolarmente via CLI/GUI (non scalabile).
2. **Split-MAC (Lightweight AP + WLC):** L'AP gestisce funzioni real-time (beacon, frame ACK, cifratura/decifratura RF), mentre il **WLC (Wireless LAN Controller)** gestisce autenticazione, roaming, QoS, RF Management (RRM) e policy.
3. **CAPWAP (Control and Provisioning of Wireless Access Points):**
   - **Control Tunnel (UDP 5246):** Cifrato DTLS, trasporta configurazione e gestione tra AP e WLC.
   - **Data Tunnel (UDP 5247):** Trasporta il traffico client incapsulato dall'AP al WLC (cifratura opzionale).
4. **FlexConnect:** Usato nelle filiali remote (branch): se cade la WAN verso il WLC centrale, l'AP continua a commutare localmente il traffico client (*local switching*).
5. **Cloud-Managed (Cisco Meraki):** Gestione completa via dashboard cloud senza WLC locale.

### Connessione di un AP Lightweight allo Switch
- Un **AP in modalità Local (Split-MAC)** si collega a una porta switch **ACCESS** (tutto il traffico client delle varie VLAN viaggia incapsulato dentro il singolo tunnel CAPWAP fino al WLC!).
- Il **WLC** si collega allo switch tramite una porta **TRUNK 802.1Q** (per mappare ciascun SSID/WLAN sulla VLAN aziendale corretta).
- Un **AP Autonomous** o **FlexConnect (local switching)** richiede una porta **TRUNK** sullo switch.

---

## Riepilogo Rapido per l'Esame (Dominio 2)
- `dynamic auto` + `dynamic auto` = **Access** (non forma trunk!).
- EtherChannel LACP: almeno un lato deve essere `active`.
- STP Root Bridge = **BID più basso** (Priority + VLAN + MAC); Costo 1 Gbps = `4`, 100 Mbps = `19`.
- RSTP riduce gli stati a 3: **Discarding, Learning, Forwarding**; convergenza 1–2s.
- **PortFast + BPDU Guard** su porte access: un BPDU ricevuto manda la porta in `err-disabled`.
- **CAPWAP:** UDP `5246` (Control, DTLS) e UDP `5247` (Data). AP Lightweight = porta Access; WLC = porta Trunk.
