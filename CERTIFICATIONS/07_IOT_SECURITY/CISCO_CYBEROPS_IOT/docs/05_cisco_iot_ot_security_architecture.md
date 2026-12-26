# Modulo 05 — Cisco IoT & OT Security Architecture

Questo modulo specialistico integra le competenze SOC del `200-201 CBROPS` con l'architettura **Cisco Industrial & IoT Security**. Nelle reti OT (Operational Technology — fabbriche, sottostazioni elettriche, oil & gas, trasporti), le priorità di sicurezza sono invertite rispetto all'IT: **Safety & Availability > Integrity > Confidentiality**.

---

## 1. Modello Purdue (ISA-95 / IEC 62443) e Differenze IT vs OT

```text
+-------------------------------------------------------------------+
| Level 5: Enterprise Network (Internet, Cloud, SOC, SIEM)          |  <-- IT
| Level 4: Enterprise IT (ERP, Email, Active Directory, Cisco ISE)  |
+========================= IT / OT DMZ (Level 3.5) =================+  <-- Cisco Secure Firewall (IDMZ)
| Level 3: Site Operations (Historian, Patch/Jump Server, CyberVis) |
| Level 2: Area Supervisory Control (SCADA, HMI, Engineering WS)    |  <-- OT
| Level 1: Basic Control (PLC, RTU, IED — Modbus/S7/DNP3/CIP)       |
| Level 0: Physical Process (Sensori, Attuatori, Valvole, Motori)   |
+-------------------------------------------------------------------+
```

| Aspetto | Rete IT Tradizionale | Rete OT / Industriale (ICS) |
|---|---|---|
| **Priorità CIA** | Confidentiality -> Integrity -> Availability | **Safety & Availability** -> Integrity -> Confidentiality |
| **Ciclo di vita asset** | 3–5 anni | **15–25 anni** (PLC legacy con protocolli in chiaro) |
| **Scansioni attive (Nmap/Nessus)** | Standard | **PERICOLOSE!** Possono mandare in crash PLC/RTU causando fermi impianto |
| **Patching** | Mensile / automatico | Solo durante finestre di manutenzione programmate; uso di **Virtual Patching** |
| **Protocolli tipici** | HTTP/S, SMB, DNS, SSH, LDAP | **Modbus/TCP (502)**, **S7comm (102)**, **EtherNet/IP CIP (44818)**, **DNP3 (20000)**, **OPC-UA (4840)**, **BACnet (47808)** |

> **Trappola d'esame**: In ambiente OT/ICS, per costruire l'inventario degli asset industriali **non si usano mai scansioni attive invasive**. La best practice Cisco è il **Deep Packet Inspection (DPI) passivo** tramite **Cisco Cyber Vision**.

---

## 2. Cisco Cyber Vision — Architettura e Industrial Asset Visibility

**Cisco Cyber Vision** è la piattaforma Cisco progettata per portare visibilità completa, rilevamento delle minacce e gestione delle vulnerabilità negli ambienti OT senza aggiungere appliance hardware dedicati in ogni quadro elettrico.

### 2.1 Componenti Architetturali
```text
[ PLC / HMI / Sensori OT ]
           |
           v  (Traffico OT: Modbus, S7, CIP, DNP3...)
+-------------------------------------------------------+
| Cisco Catalyst IE3300/IE3400 o IR1101/IR1800 / IC3000 |
|  +-- [ Cyber Vision Sensor (IOx App integrata) ]      |  <-- DPI Passivo al bordo!
+-------------------------------------------------------+
           |  (Metadati cifrati TLS, banda minima)
           v
+-------------------------------------------------------+
| Cisco Cyber Vision Center (On-Prem / Virtual)         |
|  - Asset Inventory (Vendor, Firmware, Serial, CVE)    |
|  - Communication Maps & Baseline OT                   |
|  - Snort IDS integrato + Risk Score (0-100)           |
+-------------------------------------------------------+
     |                    |                     |
     v (pxGrid)           v (Syslog/API)        v (Threat Intel)
[ Cisco ISE ]      [ SIEM / Splunk / QRadar ] [ Cisco Talos ]
```

1. **Cyber Vision Sensors**: applicazioni containerizzate **Cisco IOx** eseguite *direttamente dentro* gli switch industriali (**Catalyst IE3300 / IE3400 / IE9300**) e i router industriali (**IR1101 / IR1800**) o su gateway dedicati (**IC3000**). Eseguono **DPI passivo** estraendo metadati dai protocolli industriali senza interferire con il piano dati deterministico.
2. **Cyber Vision Center**: aggrega i metadati dai sensori e costruisce automaticamente:
   - **Inventario Asset OT**: modello PLC, versione firmware, numero seriale, slot hardware, MAC/IP.
   - **Mappa delle Comunicazioni**: chi parla con chi e con quale protocollo/funzione (es. Engineering Workstation che scrive ladder logic sul PLC tramite S7comm).
   - **Vulnerability & Risk Scoring (0–100)**: correla i firmware scoperti con il database CVE e le advisories ICS-CERT/Talos, evidenziando configurazioni a rischio (es. PLC in stato *PROGRAM* invece di *RUN*).
   - **Anomaly & Intrusion Detection**: motore **Snort** integrato + baseline comportamentale (rileva nuovi asset non autorizzati, comandi `Write Single Register` anomali su Modbus, cambio variabili critiche).

---

## 3. Microsegmentazione Cisco TrustSec / SGT con Cisco ISE & pxGrid

Segmentare una rete OT usando solo VLAN e ACL basate su indirizzi IP è complesso e fragile quando gli impianti crescono. Cisco risolve il problema con **Cisco TrustSec (Software-Defined Segmentation)** orchestrato da **Cisco ISE (Identity Services Engine)**.

### 3.1 Come Funziona TrustSec (Classification -> Propagation -> Enforcement)
1. **Classification (Classificazione)**: Cisco ISE assegna a ogni endpoint/asset un **SGT (Security Group Tag)** a 16 bit (es. `SGT 10 = PLC_Line1`, `SGT 20 = HMI_Operators`, `SGT 30 = Contractor_VPN`).
   - *Integrazione Cyber Vision -> ISE via **pxGrid***: Cyber Vision scopre gli attributi OT del dispositivo (es. `Siemens S7-1500 PLC`) e li pubblica su **Cisco ISE tramite pxGrid**. ISE usa questi attributi nelle *Authorization Policy* per assegnare automaticamente l'SGT corretto (anche per dispositivi OT che non supportano 802.1X, usando **MAB** — MAC Authentication Bypass + profiling Cyber Vision!).
2. **Propagation (Propagazione)**: l'SGT viene trasportato lungo la rete in due modi:
   - **Inline Tagging (CMD — Cisco Meta Data)**: inserito nell'header Ethernet Layer 2 (richiede hardware Catalyst compatibile).
   - **SXP (SGT Exchange Protocol)**: trasporto IP-to-SGT mapping su TCP porta `64999` attraverso apparati che non supportano il tagging inline.
3. **Enforcement (Applicazione Policy)**: gli switch Catalyst IE o i Cisco Secure Firewall applicano le **SGACL (Security Group ACL)** basate sulla coppia `(Source SGT -> Destination SGT)` indipendentemente dagli IP!

### 3.2 Esempio di Matrice SGACL e Configurazione Cisco IOS-XE (Catalyst IE3400)
Matrice Policy OT:
- `HMI_Operators (SGT 20)` -> `PLC_Line1 (SGT 10)`: **PERMIT** solo `TCP 502` (Modbus) e `TCP 102` (S7comm).
- `Enterprise_IT (SGT 50)` -> `PLC_Line1 (SGT 10)`: **DENY ALL**.
- `Engineering_WS (SGT 15)` -> `PLC_Line1 (SGT 10)`: **PERMIT** durante finestra di manutenzione.

```ios
! Abilitazione CTS (Cisco TrustSec) su Catalyst IE3400
Switch(config)# cts authorization list CTS-LIST
Switch(config)# cts role-based enforcement
Switch(config)# cts role-based enforcement vlan-list 10,20

! Definizione SGACL (applicata dinamicamente da ISE o localmente)
Switch(config)# ip access-list role-based RBACL-HMI-TO-PLC
Switch(config-rb-acl)# permit tcp dst eq 502
Switch(config-rb-acl)# permit tcp dst eq 102
Switch(config-rb-acl)# deny ip log

! Applicazione nella matrice CTS (Source SGT 20 -> Dest SGT 10)
Switch(config)# cts role-based permissions from 20 to 10 RBACL-HMI-TO-PLC

! Verifica mappature IP-to-SGT e statistiche SGACL
Switch# show cts role-based sgt-map all
Switch# show cts role-based permissions
Switch# show cts role-based counters
```

> **Trappola d'esame**: **pxGrid** (Platform Exchange Grid) è il protocollo Cisco basato su REST/WebSockets usato per condividere contesto di sicurezza in tempo reale tra **Cisco Cyber Vision**, **Cisco ISE**, **Cisco Secure Firewall (FMC)** e **Cisco Secure Network Analytics**. Non confonderlo con **SXP** (che propaga solo i mapping IP-to-SGT tra apparati di rete).

---

## 4. Hardening IE Switches, IR Routers & Secure Remote Access

### 4.1 Hardening Cisco Catalyst IE (IE3200 / IE3300 / IE3400)
- **Controllo fisico e L2**: disabilitare porte inutilizzate (`shutdown`), abilitare **Port Security**, **DHCP Snooping**, **DAI**, **BPDU Guard** (`spanning-tree bpduguard enable`) e **Alarm Contacts** (rilevamento apertura armadio elettrico).
- **Management Plane**: solo SSHv2 (`transport input ssh`), disabilitare Telnet/HTTP/CDP sulle porte edge, AAA centralizzato via TACACS+ (con fallback locale sicuro), Syslog verso SIEM, NTP autenticato.

### 4.2 Secure Remote Access su Industrial Routers (IR1101 / IR1800)
I tecnici esterni (OEM/vendor) devono spesso accedere da remoto a un PLC per manutenzione. Dare loro una VPN flat verso l'intera rete OT è un rischio gravissimo (vettore di ransomware industriale).

Soluzioni Cisco ufficiali:
1. **Cisco Secure Equipment Access (SEA)** (gestito da **Cisco IoT Operations Dashboard**):
   - Approccio **Zero Trust Remote Access** *agentless* (accesso browser RDP/VNC/SSH/HTTP/S verso il singolo asset OT autorizzato).
   - Eseguito come app containerizzata **IOx** direttamente sull'IR1101/IR1800 o Catalyst IE3400.
   - MFA obbligatoria, approvazione basata sul tempo (Just-In-Time access), **session recording** completo per audit e nessuna esposizione di porte pubbliche in ingresso (connessione outbound TLS verso cloud broker).
2. **IPsec FlexVPN / DMVPN (IKEv2)** su IR1101/IR1800:
   - Per collegamenti site-to-site sicuri tra siti remoti (sottostazioni, cabine LTE/5G) e il datacenter centrale (Headend), usando certificati X.509 (PKI), AES-256-GCM e SHA-256.

```ios
! Verifica tunnel IPsec IKEv2 e stato IOx (Cyber Vision / SEA) su Cisco IR1101
IR1101# show crypto ikev2 sa detailed
IR1101# show crypto ipsec sa
IR1101# show iox-service
IR1101# show app-hosting list
```

### 4.3 Tabella Comparativa: VPN Tradizionale vs Cisco Secure Equipment Access (SEA)
| Criterio | VPN Tradizionale (IPsec/SSL Client) | Cisco Secure Equipment Access (SEA) |
|---|---|---|
| **Granularità accesso** | Spesso a livello di subnet (rischio movimento laterale) | **Per singolo asset e singolo protocollo** (Zero Trust) |
| **Client sul PC del tecnico** | Richiede client VPN installato e configurato | **Clientless** (browser web) o client leggero per tool OT nativi |
| **Audit & Compliance** | Solo log di connessione IP/durata | **Registrazione video/comandi** della sessione + approvazione JIT |
| **Esposizione perimetrale** | Richiede IP pubblico/porte aperte sul router | **Nessuna porta aperta** (tunnel outbound cifrato da IOx) |
