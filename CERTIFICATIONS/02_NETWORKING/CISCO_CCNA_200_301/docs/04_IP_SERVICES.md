# Dominio 4: IP Services (10%)

Il Dominio 4 copre i servizi essenziali che rendono operativa, osservabile e controllabile una rete aziendale: NAT/PAT, NTP, DHCP, DNS, SNMP, Syslog, QoS, SSH e trasferimento file.

---

## 1. NAT (Network Address Translation) e PAT (Port Address Translation)

NAT traduce indirizzi IPv4 privati (RFC 1918) in indirizzi pubblici instradabili su Internet, risolvendo l'esaurimento degli indirizzi IPv4.

### I 4 Indirizzi NAT (Terminologia Cisco Obbligatoria)

| Termine | Significato | Esempio Tipico |
| :--- | :--- | :--- |
| **Inside Local (IL)** | IP privato assegnato a un host dentro la LAN | `192.168.1.10` |
| **Inside Global (IG)** | IP pubblico con cui l'host interno appare su Internet | `203.0.113.5` |
| **Outside Global (OG)** | IP pubblico reale del server remoto su Internet | `8.8.8.8` |
| **Outside Local (OL)** | IP con cui il server esterno appare dentro la LAN (quasi sempre uguale a OG) | `8.8.8.8` |

### Le 3 Tipologie di NAT
1. **Static NAT (1:1):** Mappa permanentemente 1 IP privato a 1 IP pubblico (ideale per pubblicare un web server interno raggiungibile da Internet).
2. **Dynamic NAT (Pool M:N):** Mappa un IP privato al primo IP pubblico libero di un pool; se il pool si esaurisce, i nuovi host non navigano.
3. **PAT / NAT Overload (Molti:1):** Mappa migliaia di host privati su **un singolo IP pubblico** (o sull'interfaccia WAN), distinguendo le sessioni grazie a **numeri di porta sorgente TCP/UDP univoci** (fino a ~65.000 sessioni per IP).

### Configurazione Cisco IOS — Static NAT e PAT (Overload)
```ios
! 1. Definizione delle interfacce Inside e Outside (OBBLIGATORIO!):
Router(config)# interface GigabitEthernet0/0
Router(config-if)# ip nat inside
Router(config)# interface GigabitEthernet0/1
Router(config-if)# ip nat outside

! 2A. Static NAT (Web Server interno 192.168.1.100 -> Pubblico 203.0.113.10):
Router(config)# ip nat inside source static 192.168.1.100 203.0.113.10

! 2B. PAT / NAT Overload sull'interfaccia WAN:
Router(config)# access-list 1 permit 192.168.1.0 0.0.0.255
Router(config)# ip nat inside source list 1 interface GigabitEthernet0/1 overload

! 2C. PAT su Pool di IP pubblici:
Router(config)# ip nat pool PUB_POOL 203.0.113.10 203.0.113.14 netmask 255.255.255.248
Router(config)# ip nat inside source list 1 pool PUB_POOL overload

! Comandi di verifica:
Router# show ip nat translations
Router# show ip nat statistics
Router# clear ip nat translation *
```

---

## 2. NTP (Network Time Protocol — UDP 123)

Mantiene sincronizzati gli orologi di tutti i dispositivi di rete (fondamentale per correlare log Syslog, certificati PKI e indagini forensi).
- **Architettura a Stratum (0–15):**
  - **Stratum 0:** Sorgenti atomiche / GPS (non connesse direttamente in rete IP).
  - **Stratum 1:** Server NTP sincronizzati direttamente con uno Stratum 0.
  - **Stratum 2..15:** Client/server a $N$ hop da uno Stratum 0 (**Stratum 16 = non sincronizzato**).
  - Un router può fungere da sorgente locale con `ntp master <stratum>`.

```ios
Router(config)# ntp server 10.0.0.10 prefer
Router(config)# ntp master 3
Router# show ntp status
Router# show ntp associations
```

---

## 3. DHCP (Dynamic Host Configuration Protocol — UDP 67/68) e DNS

### Processo DORA (DHCPv4)
1. **Discover** (Client → Broadcast `255.255.255.255`, src `0.0.0.0`, dst port `67`)
2. **Offer** (Server → Client, propone IP, mask, gateway, DNS, lease time)
3. **Request** (Client → Broadcast, accetta l'offerta di uno specifico server)
4. **Acknowledge** (Server → Client, conferma finale e registra il binding)

### DHCP Relay Agent (`ip helper-address`)
Poiché i router **bloccano i broadcast** tra VLAN diverse, se il server DHCP si trova in una VLAN centralizzata (`10.0.100.10`), si configura `ip helper-address` sull'**interfaccia del router (o SVI) rivolta verso i client**: il router trasforma il broadcast DHCP Discover in un pacchetto **unicast** verso il server DHCP.

```ios
! Router come DHCP Server:
Router(config)# ip dhcp excluded-address 192.168.10.1 192.168.10.20
Router(config)# ip dhcp pool LAN_VENDITE
Router(dhcp-config)# network 192.168.10.0 255.255.255.0
Router(dhcp-config)# default-router 192.168.10.1
Router(dhcp-config)# dns-server 8.8.8.8 1.1.1.1
Router(dhcp-config)# lease 3

! Router come DHCP Relay Agent (sull'interfaccia verso i client!):
Router(config)# interface GigabitEthernet0/0.10
Router(config-subif)# ip helper-address 10.0.100.10

! Router come DHCP Client (es. verso ISP):
Router(config)# interface GigabitEthernet0/1
Router(config-if)# ip address dhcp

Router# show ip dhcp binding
```

### DNS (Domain Name System — UDP/TCP 53)
Traduce nomi FQDN in indirizzi IP (`A` per IPv4, `AAAA` per IPv6, `CNAME` alias, `MX` mail, `PTR` reverse lookup).
- **UDP 53:** Query standard. **TCP 53:** Zone transfer (AXFR/IXFR) e risposte > 512 byte (o DNSSEC).
- Su Cisco IOS: `ip domain lookup`, `ip name-server 8.8.8.8`.

---

## 4. SNMP (Simple Network Management Protocol) e Syslog

### SNMP (UDP 161 Polling / UDP 162 Trap & Inform)
Consente a un **NMS (Network Management Station)** di monitorare e gestire i dispositivi di rete tramite variabili organizzate gerarchicamente nel **MIB (Management Information Base)** identificate da **OID**.
- **Operazioni:** `Get` / `GetNext` / `GetBulk` (NMS legge l'Agent), `Set` (NMS modifica l'Agent), `Trap` (notifica asincrona non confermata dall'Agent all'NMS), `Inform` (Trap con ACK di conferma!).
- **Versioni SNMP:**
  - **SNMPv1 / SNMPv2c:** Autenticazione tramite *Community String* in chiaro (`RO` Read-Only, `RW` Read-Write) → **insicure**.
  - **SNMPv3 (Raccomandato):** Supporta modelli di sicurezza:
    - `noAuthNoPriv`: solo username, nessuna cifratura.
    - `authNoPriv`: autenticazione (SHA/MD5), nessuna cifratura.
    - **`authPriv`**: autenticazione (SHA) + cifratura payload (**AES**) → massimo livello di sicurezza!

### Syslog (UDP 514) — I 8 Livelli di Severità (0–7)

> **Regola mnemonica (0 → 7):** *Every Awesome Cisco Engineer Will Need Icecream Daily*

| Livello | Nome | Descrizione |
| :-: | :--- | :--- |
| **0** | **Emergencies** | Sistema inutilizzabile |
| **1** | **Alerts** | Azione immediata richiesta |
| **2** | **Critical** | Condizioni critiche |
| **3** | **Errors** | Condizioni di errore |
| **4** | **Warnings** | Avvisi di potenziali problemi |
| **5** | **Notifications** | Eventi normali ma significativi (es. interfaccia `up/down`) |
| **6** | **Informational** | Messaggi informativi |
| **7** | **Debugging** | Output di debug dettagliato |

> **Regola d'esame:** Se configuri `logging trap warnings` (livello 4), il dispositivo invierà al server Syslog tutti i messaggi di severità **da 0 fino a 4** (cioè i livelli numericamente **inferiori o uguali** al livello configurato!).

```ios
Router(config)# logging host 10.0.100.50
Router(config)# logging trap informational
Router(config)# service timestamps log datetime msec
Router(config)# logging buffered 16384
Router# show logging
```

---

## 5. Fondamenti di QoS (Quality of Service)

La QoS gestisce la congestione di rete dando priorità al traffico sensibile a **Latenza (Delay)**, **Jitter** (variazione della latenza) e **Packet Loss** (come **VoIP** e **Video Conferencing**, che richiedono: latenza < 150 ms, jitter < 30 ms, loss < 1%).

### I 4 Meccanismi Principali di QoS
1. **Classification & Marking (Trust Boundary):**
   - Identifica i flussi (ACL, NBAR2) e li marca il più vicino possibile alla sorgente (Telefono IP o Switch Access).
   - **Layer 2 (Frame 802.1Q):** Campo **CoS (Class of Service / PCP)** — 3 bit (valori `0`–`7`; VoIP = **CoS 5**).
   - **Layer 3 (Header IP):** Campo **DSCP (Differentiated Services Code Point)** — 6 bit (64 valori `0`–`63`):
     - **`EF` (Expedited Forwarding, DSCP 46):** Traffico **VoIP** (bassa latenza prioritaria).
     - **`AF` (Assured Forwarding, es. AF41):** Video, applicazioni critiche.
     - **`CS` (Class Selector):** Retrocompatibilità con IP Precedence (es. CS3 segnalazione VoIP).
     - **`BE` (Best Effort, DSCP 0):** Traffico dati standard.
2. **Queuing & Congestion Management:**
   - **CBWFQ (Class-Based Weighted Fair Queuing):** Garantisce banda minima a ciascuna classe.
   - **LLQ (Low Latency Queuing):** Aggiunge una **Priority Queue (PQ)** rigorosa sopra CBWFQ per VoIP/Video, evitando che la PQ monopolizzi l'intero link.
3. **Congestion Avoidance:**
   - **WRED (Weighted Random Early Detection):** Scarta selettivamente pacchetti TCP prima che la coda si riempia del tutto, prevenendo il *TCP Global Synchronization* (Tail Drop).
4. **Policing vs Shaping:**
   - **Policing:** Scarta (o rimarca) immediatamente il traffico che supera il limite (usato in ingresso/uscita dagli ISP; crea picchi a dente di sega e ritrasmissioni TCP).
   - **Shaping:** **Bufferizza (accoda)** il traffico in eccesso e lo rilascia in modo fluido nel tempo (usato solo in **uscita / egress**; riduce i drop ma aumenta leggermente la latenza).

---

## 6. Gestione Remota Sicura (SSH vs Telnet) e Trasferimento File

- **Telnet (TCP 23):** Trasmette credenziali e comandi **in chiaro** → vietato in produzione.
- **SSHv2 (TCP 22):** Cifra l'intera sessione di gestione. Requisiti su Cisco IOS:
  1. Hostname (diverso da `Router`) + `ip domain-name azienda.local`
  2. Generazione chiavi RSA (`crypto key generate rsa modulus 2048`)
  3. Utente locale (`username admin privilege 15 secret C1sc0!2026`)
  4. `ip ssh version 2`
  5. Su `line vty 0 15`: `login local` e `transport input ssh`
- **TFTP (UDP 69):** Semplice, nessuna autenticazione, nessuna cifratura (usato per piccoli trasferimenti in LAN protetta).
- **FTP (TCP 21 Control / TCP 20 Data):** Autenticazione in chiaro, affidabile (TCP).
- **SCP / SFTP (TCP 22):** Trasferimento cifrato su SSH (consigliato per backup di IOS e configurazioni).

---

## Riepilogo Rapido per l'Esame (Dominio 4)
- PAT = `ip nat inside source list <ACL> interface <OUT_IF> overload` + `ip nat inside` / `ip nat outside`.
- `ip helper-address <DHCP_SERVER_IP>` va sull'interfaccia del router **verso i client**.
- SNMPv3 **`authPriv`** = autenticazione + cifratura (AES). Trap = non confermato; Inform = confermato.
- Syslog `logging trap <livello>` invia **da 0 fino a `<livello>`** (0 = Emergencies, 7 = Debugging).
- QoS VoIP = **DSCP EF (46)** / **CoS 5** / **LLQ**. **Shaping** bufferizza (solo egress); **Policing** scarta/rimarca.
