# Mock Exam — Cisco CCNA 200-301 (28 Domande con Soluzioni Commentate e Scenari PBQ)

Svolgi tutte e 28 le domande senza consultare i moduli teorici (tempo consigliato: **40 minuti**). Le domande 21–28 sono **scenari avanzati, troubleshooting multi-output e PBQ (Performance-Based Questions)** modellati sulla difficoltà reale dell'esame CCNA 200-301 v1.1. Al termine, apri ogni `<details>` per verificare la risposta corretta e leggere la spiegazione dettagliata di tutti i distrattori.

---

### Domanda 1 — Incapsulamento (Dominio 1)
Un host `192.168.1.10` invia un pacchetto HTTP a un server remoto `10.50.0.20` attraversando tre router (R1, R2, R3). Assumendo che non venga applicato NAT lungo il percorso, cosa cambia nel pacchetto/frame quando esce dal router R2 verso R3?
- A. Cambiano l'IP sorgente e il MAC sorgente.
- B. Cambiano il MAC sorgente e il MAC destinazione, mentre IP sorgente e IP destinazione restano invariati.
- C. Cambiano solo il MAC destinazione e l'IP destinazione.
- D. Restano invariati sia gli indirizzi MAC sia gli indirizzi IP fino alla destinazione finale.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Durante il routing Layer 3 hop-by-hop (senza NAT), gli indirizzi **IP sorgente e destinazione non cambiano mai** (end-to-end). A ogni router, l'header Ethernet Layer 2 viene rimosso e ricreato: il nuovo **MAC sorgente** è quello dell'interfaccia di uscita di R2, e il nuovo **MAC destinazione** è quello dell'interfaccia di ingresso di R3 (oltre al decremento del TTL IP).
</details>

---

### Domanda 2 — Subnetting IPv4 / Magic Number (Dominio 1)
A quale sottorete appartiene l'indirizzo IP `172.16.142.77/19` e qual è il suo indirizzo di broadcast?
- A. Network `172.16.128.0`, Broadcast `172.16.159.255`
- B. Network `172.16.128.0`, Broadcast `172.16.143.255`
- C. Network `172.16.140.0`, Broadcast `172.16.143.255`
- D. Network `172.16.136.0`, Broadcast `172.16.167.255`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: A**
- `/19` = `255.255.224.0` (8 + 8 + 3 bit a 1; $128+64+32 = 224$).
- Ottetto interessante: 3° ottetto (`142`).
- Magic Number = $256 - 224 = 32$.
- Multipli di 32: `0, 32, 64, 96, 128, 160...`
- `142` cade tra **`128`** e **`160`**.
- Network ID = **`172.16.128.0`**; Prossima subnet = `172.16.160.0`; Broadcast = **`172.16.159.255`**.
</details>

---

### Domanda 3 — VLSM (Dominio 1)
Devi assegnare una subnet a un reparto con **58 host** riducendo al minimo lo spreco di indirizzi IPv4. Quale subnet mask devi utilizzare?
- A. `/25` (`255.255.255.128`)
- B. `/26` (`255.255.255.192`)
- C. `/27` (`255.255.255.224`)
- D. `/28` (`255.255.255.240`)

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Serve $2^h - 2 \ge 58$.
- Con $h = 5$ (`/27`): $2^5 - 2 = 30$ host (insufficiente).
- Con $h = 6$ (`/26`): $2^6 - 2 = 62$ host (perfetto, minimo spreco).
`/26` corrisponde a `255.255.255.192`.
</details>

---

### Domanda 4 — IPv6 EUI-64 (Dominio 1)
Un router ha MAC address `00:24:9B:11:22:33` sull'interfaccia `G0/0` configurata con `ipv6 address 2001:db8:10::/64 eui-64`. Quale indirizzo IPv6 completo viene generato?
- A. `2001:db8:10::24:9bff:fe11:2233`
- B. `2001:db8:10::224:9bff:fe11:2233`
- C. `2001:db8:10::24:9bfe:ff11:2233`
- D. `2001:db8:10::224:9bfe:ff11:2233`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
1. Inserisci `FF:FE` al centro del MAC: `0024:9BFF:FE11:2233`.
2. Inverti il 7° bit del primo byte (`00` → `00000010` = `02`): `0224:9bff:fe11:2233`.
3. Ometti lo zero iniziale dell'hextet `0224` → **`224`**.
Risultato: **`2001:db8:10::224:9bff:fe11:2233`**.
</details>

---

### Domanda 5 — Cablaggio e Diagnostica Fisica (Dominio 1)
Controllando `show interfaces GigabitEthernet0/1` su uno switch, noti un rapido aumento di **Late Collisions** e **CRC Errors**, mentre la porta remota è configurata staticamente su `100 Mbps / Full-Duplex`. Qual è la causa più probabile?
- A. La Native VLAN non coincide tra i due dispositivi.
- B. La porta locale è in autonegoziazione e ha ripiegato su Half-Duplex (Duplex Mismatch).
- C. Il cavo è di tipo Crossover invece di Straight-Through.
- D. STP ha bloccato la porta per un loop Layer 2.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Quando un lato è forzato manualmente a `100 Full` (disabilitando l'autonegoziazione) e l'altro lato resta in `auto`, il lato in `auto` rileva la velocità (100 Mbps) ma per standard IEEE ripiega su **Half-Duplex**, causando un **Duplex Mismatch** caratterizzato da *Late Collisions* e *CRC Errors*.
</details>

---

### Domanda 6 — Trunking e DTP (Dominio 2)
Due switch Cisco sono collegati tra loro. Sullo Switch A la porta `G0/1` è configurata con `switchport mode dynamic auto`. Sullo Switch B la porta `G0/1` è anch'essa configurata con `switchport mode dynamic auto`. In quale stato operativo si troverà il collegamento?
- A. Trunk 802.1Q
- B. Access
- C. Err-disabled
- D. Trunk ISL

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Con DTP, `dynamic auto` attende passivamente che l'altro lato inizi la negoziazione del trunk. Se **entrambi** i lati sono `dynamic auto`, nessuno inizia la negoziazione e il link resta in modalità **Access**. Serve almeno un lato `dynamic desirable` o `trunk`.
</details>

---

### Domanda 7 — Spanning Tree Protocol (Dominio 2)
Tre switch sono connessi a triangolo con link GigabitEthernet (costo 4) sulla VLAN 10:
- SW1: Priority `32768`, MAC `AAAA.0000.0001`
- SW2: Priority `24576`, MAC `CCCC.0000.0002`
- SW3: Priority `32768`, MAC `BBBB.0000.0003`

Quale switch viene eletto **Root Bridge** e quale porta viene bloccata sul link tra SW1 e SW3?
- A. Root = SW1; viene bloccata la porta su SW3 verso SW1.
- B. Root = SW2; viene bloccata la porta su SW3 verso SW1.
- C. Root = SW2; viene bloccata la porta su SW1 verso SW3.
- D. Root = SW3; viene bloccata la porta su SW2 verso SW1.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
1. **Root Bridge:** Vince il BID più basso → **SW2** ha Priority `24576` (inferiore a `32768` di SW1 e SW3), quindi SW2 è il Root Bridge (tutte le sue porte sono Designated).
2. **Root Port:** Sia SW1 sia SW3 hanno costo 4 diretto verso SW2 → le loro porte verso SW2 sono Root Port.
3. **Link SW1–SW3:** Entrambi hanno costo 4 verso il Root; il tie-breaker è il **BID più basso**. A parità di Priority (`32768`), SW1 ha MAC `AAAA...` < `BBBB...` di SW3. Quindi la porta di **SW1** diventa **Designated Port (Forwarding)**, mentre la porta di **SW3 verso SW1** diventa **Alternate/Blocking**.
</details>

---

### Domanda 8 — EtherChannel LACP (Dominio 2)
Quale combinazione di comandi `channel-group` forma correttamente un EtherChannel utilizzando lo standard aperto **IEEE 802.3ad (LACP)**?
- A. Switch1: `mode desirable` / Switch2: `mode auto`
- B. Switch1: `mode passive` / Switch2: `mode passive`
- C. Switch1: `mode active` / Switch2: `mode passive`
- D. Switch1: `mode active` / Switch2: `mode on`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
LACP usa le modalità `active` e `passive`, e richiede almeno un lato `active` (`active`+`active` oppure `active`+`passive`). `desirable`/`auto` appartengono a PAgP (Cisco); `passive`+`passive` non forma mai il canale; `active`+`on` è incompatibile.
</details>

---

### Domanda 9 — Wireless e CAPWAP (Dominio 2)
In una rete enterprise con AP Cisco Lightweight (modalità Local / Split-MAC) gestiti da un WLC centrale, come devono essere configurate rispettivamente la porta dello switch verso l'AP e la porta dello switch verso il WLC?
- A. AP = Trunk; WLC = Access
- B. AP = Access; WLC = Trunk
- C. Entrambe = Access
- D. Entrambe = Trunk con Native VLAN 1

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Un AP Lightweight incapsula tutto il traffico di tutti gli SSID dentro il tunnel **CAPWAP** (UDP 5246/5247) verso il WLC, usando un solo indirizzo IP di gestione: si collega quindi a una porta **Access**. Il **WLC** decapsula il traffico e lo smista nelle diverse VLAN aziendali tramite una porta **Trunk 802.1Q**.
</details>

---

### Domanda 10 — Lettura `show ip route` e Longest Prefix Match (Dominio 3)
Un router ha le seguenti rotte in tabella:
```text
S*   0.0.0.0/0 [1/0] via 203.0.113.1
O    10.10.0.0/16 [110/20] via 10.0.0.2
D    10.10.4.0/22 [90/28160] via 10.0.0.6
R    10.10.5.0/24 [120/2] via 10.0.0.10
```
Attraverso quale next-hop verrà inoltrato un pacchetto destinato a **`10.10.5.42`**?
- A. `203.0.113.1` (Static ha AD 1)
- B. `10.0.0.6` (EIGRP ha AD 90, migliore di RIP e OSPF)
- C. `10.0.0.10` (Longest Prefix Match `/24`)
- D. `10.0.0.2` (OSPF ha la metrica più bassa: 20)

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
Il router applica **SEMPRE prima il Longest Prefix Match**! Tutti e quattro i prefissi contengono `10.10.5.42`, ma `/24` (`10.10.5.0/24`) è il prefisso più lungo (più specifico) rispetto a `/22`, `/16` e `/0`. Administrative Distance e Metrica si valutano solo quando due rotte hanno esattamente lo stesso prefisso.
</details>

---

### Domanda 11 — Floating Static Route (Dominio 3)
Un router apprende la rete `192.168.50.0/24` tramite **OSPF**. Vuoi configurare una rotta statica di backup verso `10.99.99.2` che entri in tabella **solo se OSPF smette di annunciare la rete**. Quale comando è corretto?
- A. `ip route 192.168.50.0 255.255.255.0 10.99.99.2 90`
- B. `ip route 192.168.50.0 255.255.255.0 10.99.99.2 110`
- C. `ip route 192.168.50.0 255.255.255.0 10.99.99.2 120`
- D. `ip route 192.168.50.0 255.255.255.0 10.99.99.2 1`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
OSPF ha una Administrative Distance (AD) di **110**. Perché la rotta statica sia una *Floating Static Route* (di backup), deve avere una AD **strettamente maggiore di 110** (es. `120` o `115`). Con AD 90 o 1 sovrascriverebbe OSPF immediatamente.
</details>

---

### Domanda 12 — OSPF Stati di Adiacenza (Dominio 3)
Due router OSPF collegati su un link Ethernet restano bloccati nello stato **`ExStart/DR`** e **`ExStart/BDR`** senza mai raggiungere `Full`. Qual è la causa più probabile?
- A. I timer Hello e Dead non coincidono.
- B. Le due interfacce appartengono ad Aree OSPF diverse.
- C. C'è un MTU Mismatch tra le due interfacce.
- D. Entrambi i router hanno `ip ospf priority 0`.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
Se i timer Hello/Dead o l'Area ID non coincidessero, i router non supererebbero nemmeno lo stato `Down`/`Init`. Il blocco in **`ExStart`** (durante lo scambio dei primi pacchetti DBD) è il sintomo classico di un **MTU Mismatch** tra le interfacce (risolvibile uniformando la MTU o con `ip ospf mtu-ignore`).
</details>

---

### Domanda 13 — OSPF DR/BDR Election (Dominio 3)
In una LAN Ethernet OSPF sono già attivi R1 (`Priority 1`, `RID 1.1.1.1`, stato `DR`) e R2 (`Priority 1`, `RID 2.2.2.2`, stato `BDR`). Viene collegato un nuovo router R3 configurato con `ip ospf priority 200` e `RID 3.3.3.3`. Cosa succede immediatamente dopo che R3 completa l'adiacenza?
- A. R3 diventa immediatamente il nuovo DR e R1 passa a BDR.
- B. R3 diventa immediatamente il nuovo DR e R1 passa a DROTHER.
- C. R1 rimane DR, R2 rimane BDR e R3 assume il ruolo di DROTHER.
- D. R3 diventa BDR sostituendo R2.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
L'elezione DR/BDR in OSPF **NON è preemptive**! Finché R1 (DR) e R2 (BDR) restano attivi e il processo OSPF non viene riavviato, R3 entra nella rete come **`DROTHER`** nonostante abbia priorità e RID superiori.
</details>

---

### Domanda 14 — FHRP (HSRP vs VRRP) (Dominio 3)
Quale affermazione confronta correttamente **HSRP** e **VRRP**?
- A. HSRP è uno standard aperto IETF con preemption abilitata di default.
- B. VRRP è uno standard aperto IETF che usa i ruoli Master/Backup con preemption abilitata di default.
- C. Entrambi eseguono load balancing automatico dei client su un singolo gruppo tramite un AVG.
- D. HSRP usa l'indirizzo multicast `224.0.0.18`.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
**VRRP** (RFC 5798) è standard aperto, usa i ruoli **Master/Backup**, multicast `224.0.0.18` e ha la **preemption abilitata di default**. HSRP è proprietario Cisco (`Active/Standby`, preemption disabilitata di default). Il load balancing con AVG è tipico di GLBP.
</details>

---

### Domanda 15 — NAT/PAT e DHCP Relay (Dominio 4)
Un server DHCP aziendale ha IP `10.10.99.5` nella VLAN 99. Gli host nella VLAN 10 (`10.10.10.0/24`) non riescono a ottenere un indirizzo IP. Dove e quale comando devi configurare sul router/switch L3 che funge da gateway?
- A. Sulla `interface vlan 99`: `ip helper-address 10.10.10.1`
- B. Sulla `interface vlan 10`: `ip helper-address 10.10.99.5`
- C. In configurazione globale: `ip dhcp relay 10.10.99.5`
- D. Sulla `interface vlan 10`: `ip nat inside`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Il comando **`ip helper-address <IP_DHCP_SERVER>`** va configurato sull'interfaccia Layer 3 (o SVI) che riceve i pacchetti broadcast `DHCP Discover` dai client — quindi sulla **`interface vlan 10`** — puntando all'IP del server DHCP (`10.10.99.5`).
</details>

---

### Domanda 16 — Syslog e QoS (Dominio 4)
Su un router viene configurato `logging trap 3`. Quali livelli di messaggi Syslog verranno inviati al server Syslog?
- A. Solo il livello 3 (Errors).
- B. I livelli 3, 4, 5, 6 e 7.
- C. I livelli 0 (Emergencies), 1 (Alerts), 2 (Critical) e 3 (Errors).
- D. Tutti i livelli da 0 a 7.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
In Syslog, un numero più basso indica maggiore severità. `logging trap 3` (o `logging trap errors`) invia tutti i messaggi di severità **uguale o più grave**, ovvero **0, 1, 2 e 3**.
</details>

---

### Domanda 17 — Extended ACL e Wildcard Mask (Dominio 5)
Devi consentire l'accesso **SSH** esclusivamente agli host della subnet `172.16.32.0/22` verso il server `10.1.1.100`, bloccando tutto il resto. Quale riga ACL è corretta?
- A. `permit tcp 172.16.32.0 0.0.3.255 host 10.1.1.100 eq 22`
- B. `permit udp 172.16.32.0 0.0.3.255 host 10.1.1.100 eq 22`
- C. `permit tcp 172.16.32.0 0.0.4.255 host 10.1.1.100 eq 23`
- D. `permit tcp 172.16.32.0 255.255.252.0 host 10.1.1.100 eq 22`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: A**
- SSH usa **TCP porta 22** (non UDP e non 23 che è Telnet).
- Subnet mask `/22` = `255.255.252.0`.
- Wildcard Mask = `255.255.255.255 - 255.255.252.0` = **`0.0.3.255`**.
</details>

---

### Domanda 18 — Layer 2 Security: Port Security & DAI (Dominio 5)
Una porta Access configurata con Port Security deve **scartare** i frame provenienti da MAC non autorizzati, **inviare un messaggio Syslog** e incrementare il contatore di violazione, **senza però disabilitare (err-disable) la porta**. Quale modalità di violazione va configurata?
- A. `shutdown`
- B. `protect`
- C. `restrict`
- D. `bpduguard`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
- `protect`: scarta silenziosamente (nessun log, nessun contatore).
- **`restrict`**: scarta, invia Syslog/SNMP e incrementa il contatore, lasciando la porta `up/up`.
- `shutdown` (default): mette la porta in `err-disabled`.
</details>

---

### Domanda 19 — AAA e Wireless Security (Dominio 5)
Un'azienda vuole centralizzare l'accesso CLI degli amministratori ai router Cisco, cifrando l'intero pacchetto di gestione e controllando quali singoli comandi ogni amministratore può eseguire. Quale protocollo deve scegliere?
- A. RADIUS su UDP 1812
- B. TACACS+ su TCP 49
- C. WPA3-SAE
- D. SNMPv2c

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
**TACACS+** (TCP 49) cifra l'intero payload del pacchetto e separa Authentication, Authorization e Accounting, consentendo l'autorizzazione granulare **per singolo comando CLI**. RADIUS (UDP 1812/1813) cifra solo la password e combina autenticazione e autorizzazione.
</details>

---

### Domanda 20 — Automazione, REST API e Ansible (Dominio 6)
Quale strumento di Configuration Management è **Agentless**, opera in modalità **Push** tramite **SSH** e utilizza file di configurazione scritti in **YAML** (Playbook)?
- A. Puppet
- B. Chef
- C. Ansible
- D. Terraform

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
**Ansible** è agentless, usa SSH (modello push) e YAML Playbooks. Puppet e Chef sono agent-based in modello pull (Puppet DSL / Ruby); Terraform è agentless ma usa HCL ed è focalizzato sul provisioning IaC.
</details>

---

## Sezione Avanzata — Troubleshooting, Edge-Case e Scenari PBQ (Domande 21–28)

### Domanda 21 — Troubleshooting Trunking 802.1Q (Dominio 2 — Exam Trap)
Su un trunk `G0/24` tra SW1 e SW2 sono attualmente consentite le VLAN `10,20,99` (`switchport trunk allowed vlan 10,20,99`). Un tecnico esegue su SW1 il comando:
```ios
SW1(config-if)# switchport trunk allowed vlan 30
```
Cosa accade immediatamente al traffico delle VLAN 10, 20 e 99 su quel link trunk?
- A. Le VLAN 10, 20 e 99 continuano a passare insieme alla nuova VLAN 30.
- B. Il traffico delle VLAN 10, 20 e 99 viene immediatamente bloccato sul trunk perché la lista viene sovrascritta con la sola VLAN 30.
- C. La porta entra in stato `err-disabled` per mismatch con SW2.
- D. Solo la VLAN 99 viene rimossa, mentre 10 e 20 restano attive.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
Senza la keyword **`add`**, il comando `switchport trunk allowed vlan 30` **sostituisce completamente** la lista delle VLAN consentite! La sintassi corretta per aggiungere una VLAN senza causare un disservizio in produzione è **`switchport trunk allowed vlan add 30`**.
- *Perché A è errata:* L'aggiunta non è il comportamento predefinito; occorre `add`.
- *Perché C è errata:* Un mismatch nelle *allowed VLAN* non manda la porta in `err-disabled` (a differenza di BPDU Guard o Port Security Shutdown).
- *Perché D è errata:* Vengono rimosse tutte le VLAN precedenti (`10,20,99`), non solo la 99.
</details>

---

### Domanda 22 — Troubleshooting OSPFv2: Adiacenza FULL ma Rotte Assenti (Dominio 3)
Analizza i seguenti output tra `R1` e `R2` collegati su un link Ethernet `/30`:
```text
R1# show ip ospf neighbor
Neighbor ID   Pri   State        Dead Time   Address      Interface
2.2.2.2         1   FULL/DR      00:00:34    10.0.12.2    GigabitEthernet0/0

R1# show ip ospf interface GigabitEthernet0/0 | include Network Type
  Process ID 1, Router ID 1.1.1.1, Network Type POINT_TO_POINT, Cost: 1

R2# show ip ospf interface GigabitEthernet0/0 | include Network Type
  Process ID 1, Router ID 2.2.2.2, Network Type BROADCAST, Cost: 1
```
Gli utenti dietro `R1` non raggiungono le reti annunciate da `R2`, nonostante l'adiacenza sia `FULL`. Qual è la causa e come si risolve?
- A. Manca `auto-cost reference-bandwidth 10000` su R2.
- B. C'è un **OSPF Network Type Mismatch** (`POINT_TO_POINT` vs `BROADCAST`): le adiacenze arrivano a `FULL` (stessi timer 10/40), ma l'algoritmo SPF non installa le rotte per incoerenza tra LSA Type 1 e Type 2. Bisogna uniformare il network type su entrambi i router.
- C. R2 ha `ip ospf priority 1`, che impedisce il calcolo SPF.
- D. È presente un MTU Mismatch tra R1 e R2.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
Sia `point-to-point` sia `broadcast` usano gli stessi timer default (`Hello 10s / Dead 40s`), quindi i due router completano lo scambio DBD/LSA fino a **`FULL`**. Tuttavia, `R2` (Broadcast) genera un **Network LSA (Type 2)** che `R1` (Point-to-Point) non si aspetta, impedendo all'algoritmo SPF di installare le rotte in RIB!
- *Perché A è errata:* La reference bandwidth influisce solo sul calcolo del costo (metrica), non blocca l'installazione delle rotte.
- *Perché C è errata:* `Priority 1` è il valore di default su Ethernet e permette normalmente elezione DR e calcolo SPF.
- *Perché D è errata:* Un MTU Mismatch blocca l'adiacenza nello stato **`ExStart`**, non in `FULL`.
</details>

---

### Domanda 23 — Ordine di Operazioni NAT + Extended ACL (Dominio 4 & 5 — Troubleshooting)
Su un router Edge `R1` con `G0/0` (`ip nat inside`, LAN `192.168.10.0/24`) e `G0/1` (`ip nat outside`, IP pubblico `203.0.113.2/30`), il PAT Overload funziona correttamente. Un amministratore applica poi questa ACL su `G0/1`:
```ios
ip access-list extended ONLY_CORP_WEB
 10 permit tcp 192.168.10.0 0.0.0.255 any eq 443
 20 permit tcp 192.168.10.0 0.0.0.255 any eq 80
interface GigabitEthernet0/1
 ip access-group ONLY_CORP_WEB out
```
Subito dopo, **nessun PC della LAN riesce più a navigare su HTTP/HTTPS**. Perché?
- A. Le porte 80 e 443 usano UDP, non TCP.
- B. In direzione `inside -> outside`, il router esegue **NAT prima della Output ACL**: quando il pacchetto raggiunge `G0/1 out`, l'IP sorgente è già stato tradotto in `203.0.113.2` e viene bloccato dall'implicit `deny any`.
- C. Manca il comando `ip nat outside` su `G0/0`.
- D. Le Extended ACL non possono essere applicate in direzione `out`.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
Secondo l'ordine di operazioni Cisco IOS, sul traffico `inside -> outside`: `Input ACL` → `Routing` → **`NAT`** → `Output ACL`. Applicando `ONLY_CORP_WEB` in uscita (`out`) su `G0/1`, il pacchetto ha già IP sorgente `203.0.113.2` (Inside Global) e non corrisponde più a `192.168.10.0/24`. La soluzione corretta è applicare la Extended ACL **`in` su `G0/0`** (vicino alla sorgente, prima del NAT).
- *Perché A è errata:* HTTP (80) e HTTPS (443) usano TCP.
- *Perché C è errata:* `G0/0` è la LAN, quindi deve restare `ip nat inside`.
- *Perché D è errata:* Le Extended ACL possono tecnicamente essere applicate sia `in` sia `out`, ma la best practice e l'ordine NAT impongono `in` sull'interfaccia sorgente.
</details>

---

### Domanda 24 — PBQ Scenario: Static Routing IPv6 con Link-Local Next-Hop (Dominio 3)
Devi configurare su `R1` una rotta statica IPv6 verso la rete remota `2001:db8:cafe:30::/64` raggiungibile tramite il router vicino `R2`, il cui indirizzo Link-Local sull'interfaccia collegata a `G0/1` di `R1` è `fe80::2`. Inoltre `R1` ha appena subito un reset di fabbrica. Quale sequenza di comandi è **strettamente necessaria e valida**?
- A.
  ```ios
  ipv6 route 2001:db8:cafe:30::/64 fe80::2
  ```
- B.
  ```ios
  ipv6 unicast-routing
  ipv6 route 2001:db8:cafe:30::/64 GigabitEthernet0/1 fe80::2
  ```
- C.
  ```ios
  ip routing
  ipv6 route 2001:db8:cafe:30::/64 fe80::2 GigabitEthernet0/1
  ```
- D.
  ```ios
  ipv6 unicast-routing
  ipv6 route 2001:db8:cafe:30::/64 GigabitEthernet0/1
  ```

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
1. Su un router Cisco IOS appena resettato, il routing IPv6 è disabilitato di default: è obbligatorio **`ipv6 unicast-routing`**.
2. Quando il next-hop è un **Link-Local (`fe80::2`)**, lo stesso indirizzo può esistere su più interfacce; Cisco IOS richiede la sintassi **`ipv6 route <prefisso> <exit-interface> <link-local-next-hop>`** (prima l'interfaccia, poi il Link-Local).
- *Perché A è errata:* Manca `ipv6 unicast-routing` e manca l'interfaccia di uscita (IOS rifiuta il comando).
- *Perché C è errata:* `ip routing` abilita IPv4, non IPv6; inoltre l'ordine `fe80::2 GigabitEthernet0/1` è invertito rispetto alla sintassi IOS.
- *Perché D è errata:* Su un link Ethernet multi-accesso, specificare solo l'interfaccia di uscita senza next-hop non funziona correttamente con NDP se il vicino non fa proxy NDP.
</details>

---

### Domanda 25 — Layer 2 Security: DAI e Server con IP Statico (Dominio 5)
Su uno switch Access hai abilitato `ip dhcp snooping vlan 10` e `ip arp inspection vlan 10`, marcando `trust` l'uplink verso il router/DHCP server. I PC che ricevono IP via DHCP funzionano perfettamente, ma un **server applicativo con IP statico** (`192.168.10.50`, MAC `0050.56ab.1234`) collegato sulla porta `G0/5` (untrusted) **ha perso completamente la connettività di rete**. Qual è la soluzione corretta che mantiene attiva la sicurezza DAI?
- A. Disabilitare DHCP Snooping sulla VLAN 10.
- B. Creare una `arp access-list` statica per `192.168.10.50` ↔ `0050.56ab.1234` e applicarla alla VLAN 10 con `ip arp inspection filter <ACL> vlan 10`.
- C. Configurare `ip dhcp snooping trust` sulla porta `G0/5` del server.
- D. Configurare `switchport port-security violation protect` su `G0/5`.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
**Dynamic ARP Inspection (DAI)** confronta i pacchetti ARP ricevuti sulle porte untrusted con la **DHCP Snooping Binding Table**. Poiché un server con IP statico non esegue mai il processo DORA, non esiste alcuna entry nella Binding Table e DAI scarta tutti i suoi ARP! La soluzione Cisco raccomandata è creare una **`arp access-list`** (`permit ip host 192.168.10.50 mac host 0050.56ab.1234`) e applicarla con **`ip arp inspection filter <NOME> vlan 10`** (senza la keyword `static`, così i client DHCP continuano a usare la Binding Table).
- *Perché A è errata:* Comprometterebbe la sicurezza contro Rogue DHCP e romperebbe DAI per tutta la VLAN.
- *Perché C è errata:* `ip dhcp snooping trust` non bypassa DAI (serve `ip arp inspection trust`, che però aprirebbe la porta ad ARP spoofing) e non dovrebbe mai essere messo su una porta endpoint non-DHCP.
- *Perché D è errata:* Port Security non risolve il drop dei pacchetti ARP operato da DAI.
</details>

---

### Domanda 26 — HSRP v2 + Object Tracking e Preemption (Dominio 3 — Scenario PBQ)
Due router `R1` e `R2` forniscono ridondanza HSRP v2 sulla LAN `192.168.10.0/24` (VIP `192.168.10.1`):
- **R1:** `standby 10 priority 110`, `standby 10 preempt`, `standby 10 track 1 decrement 20` (dove `track 1` monitora l'uplink WAN `G0/1`).
- **R2:** `standby 10 priority 100` (default), **senza** `standby 10 preempt`.

L'interfaccia WAN `G0/1` di `R1` cade (`down/down`). Cosa accade al ruolo Active HSRP?
- A. La priorità di R1 scende a `90` e R2 diventa immediatamente Active.
- B. La priorità di R1 scende a `90`, ma **R1 rimane Active** perché su R2 **manca il comando `standby 10 preempt`**!
- C. Entrambi i router diventano Active (split-brain).
- D. R1 spegne automaticamente anche l'interfaccia LAN `G0/0`.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
Questa è una delle trappole HSRP più celebri dell'esame! Anche se la priorità di `R1` scende da `110` a `90` (inferiore a `100` di `R2`), in HSRP la **preemption è disabilitata di default**. Finché `R1` continua a inviare Hello HSRP sulla LAN, `R2` **non prenderà mai il ruolo Active** se su `R2` non è configurato **`standby 10 preempt`**!
- *Perché A è errata:* Accadrebbe solo se `R2` avesse `standby 10 preempt` configurato.
- *Perché C è errata:* Il link LAN è attivo, quindi i due router si scambiano regolarmente Hello HSRP.
- *Perché D è errata:* Il tracking HSRP decrementa la priorità, non esegue `shutdown` dell'interfaccia LAN.
</details>

---

### Domanda 27 — Troubleshooting EtherChannel (`show etherchannel summary`) (Dominio 2)
Osserva l'output di `show etherchannel summary` su `SW1`:
```text
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         LACP      Gi0/1(I)  Gi0/2(I)
```
Quale delle seguenti configurazioni sul peer `SW2` spiega **esattamente** perché `Po1` è `(SD)` e le porte fisiche sono `(I)`?
- A. Su `SW2` le porte `Gi0/1` e `Gi0/2` sono configurate con `channel-group 1 mode active`.
- B. Su `SW2` le porte `Gi0/1` e `Gi0/2` sono configurate con `channel-group 1 mode on` (oppure `passive` mentre anche `SW1` è `passive`).
- C. Su `SW2` è configurato `spanning-tree mode rapid-pvst`.
- D. Su `SW2` il numero di `channel-group` è `2` invece di `1` (`channel-group 2 mode active`).

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
Nell'output `show etherchannel summary`, `(SD)` significa **Layer 2 Down** e `(I)` significa **Stand-alone** (le porte non ricevono PDU LACP valide dal peer e operano come singole porte indipendenti). Ciò avviene tipicamente quando `SW2` è configurato in modalità statica `on` (non invia LACP) oppure entrambi i lati sono `passive` (nessuno inizia la negoziazione LACP).
- *Perché A è errata:* `mode active` su `SW2` negozierebbe correttamente LACP sia con `active` sia con `passive` su `SW1` → stato `(SU)` e `(P)`.
- *Perché C è errata:* Rapid PVST+ è pienamente compatibile con LACP.
- *Perché D è errata:* Il numero di `channel-group` è **localmente significativo**: `SW1` può usare `Po1` e `SW2` può usare `Po2` senza alcun problema!
</details>

---

### Domanda 28 — RESTCONF, Codici HTTP e AI/ML nelle Reti (Dominio 6 — CCNA v1.1)
Un ingegnere di rete invia una richiesta RESTCONF `PATCH` verso `https://10.0.99.1/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet1` per aggiornare la sola descrizione dell'interfaccia, usando un account con `privilege 5` (sola lettura), e riceve **`HTTP 403 Forbidden`**. Quale affermazione è corretta, e quale capacità di **Cisco Catalyst Center** sfrutta il **Machine Learning** (CCNA v1.1)?
- A. `403` indica credenziali errate; il Machine Learning serve a sostituire OSPF sul Data Plane.
- B. `403` indica che l'utente è autenticato ma **non autorizzato** a modificare la risorsa (manca `privilege 15`); **Catalyst Center Assurance** usa Predictive AI/ML per costruire baseline storiche e rilevare anomalie di rete prima del disservizio.
- C. `403` indica sintassi JSON errata; il Machine Learning genera automaticamente chiavi RSA SSH.
- D. `403` indica URI inesistente; `PATCH` elimina l'intera interfaccia.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
- **`401 Unauthorized`** = autenticazione fallita/mancante; **`403 Forbidden`** = credenziali valide (utente autenticato), ma privilegi insufficienti per l'operazione richiesta (`PATCH` richiede `privilege 15` su IOS-XE).
- Nel blueprint **CCNA 200-301 v1.1**, il Machine Learning / Predictive AI in **Cisco Catalyst Center Assurance** analizza la telemetria continua per creare baseline dinamiche e identificare anomalie (es. degradazione Wi-Fi, interferenze RF, problemi DHCP/AAA) proattivamente.
- *Perché A è errata:* Credenziali errate restituiscono `401`, non `403`; ML non sostituisce OSPF sul Data Plane.
- *Perché C è errata:* Sintassi JSON errata restituisce `400 Bad Request`.
- *Perché D è errata:* URI inesistente restituisce `404 Not Found`; per eliminare si usa `DELETE`, non `PATCH`.
</details>
