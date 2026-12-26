# Mock Exam — CompTIA Network+ (N10-009) (28 Domande + Scenari PBQ con Soluzioni Commentate)

Svolgi tutte e 28 le domande senza consultare il manuale (tempo consigliato: **40 minuti**; le domande **21–28** simulano scenari avanzati di troubleshooting e **PBQ — Performance-Based Questions**). Apri ogni `<details>` per verificare la risposta corretta, la spiegazione tecnica e l'analisi dei distrattori.

---

### Domanda 1 — Modello OSI e Dispositivi (Dominio 1)
A quale livello del modello OSI opera uno **Switch Layer 2** quando consulta la propria MAC Address Table per inoltrare un frame Ethernet?
- A. Livello 1 (Physical)
- B. Livello 2 (Data Link)
- C. Livello 3 (Network)
- D. Livello 4 (Transport)

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Gli indirizzi MAC e i frame Ethernet appartengono al **Livello 2 (Data Link)**. I Router operano al Livello 3 (pacchetti IP), gli Hub al Livello 1 (bit).
</details>

---

### Domanda 2 — Cablaggio in Rame e Plenum (Dominio 1)
Un'azienda deve posare un nuovo cablaggio Ethernet in rame lungo **85 metri** per supportare **10 Gbps (`10GBASE-T`)** passando all'interno del controsoffitto utilizzato per il ricircolo dell'aria condizionata. Quale cavo deve scegliere il tecnico?
- A. Cat 6 PVC (Riser)
- B. Cat 6A Plenum (CMP)
- C. Cat 5e Plenum (CMP)
- D. Cat 8 PVC (Riser)

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
- **Cat 6** supporta 10 Gbps solo fino a **55 metri** (insufficiente per 85 m).
- **Cat 8** arriva al massimo a **30 metri**.
- **Cat 6A** supporta **10 Gbps fino a 100 metri**.
- Poiché passa nel controsoffitto di aerazione, la normativa antincendio impone la guaina **Plenum (CMP)** a bassa emissione di fumi tossici.
</details>

---

### Domanda 3 — Fibra Ottica SMF vs MMF (Dominio 1)
Devi collegare due edifici di un campus distanti **3,5 chilometri** a 10 Gbps. Quale combinazione di fibra ottica e transceiver è appropriata?
- A. Multi-Mode OM4 (guaina acqua) con transceiver `10GBASE-SR` (850 nm)
- B. Single-Mode OS2 (guaina gialla) con transceiver `10GBASE-LR` (1310 nm)
- C. Multi-Mode OM3 con connettori ST e transceiver `1000BASE-SX`
- D. Cavo Twinax DAC con connettori SFP+

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
La fibra Multi-Mode (OM3/OM4) raggiunge al massimo 300–550 metri a 10 Gbps. Per distanze superiori a 550 m (come 3,5 km) è obbligatoria la fibra **Single-Mode (SMF, guaina gialla, core 9 µm)** con transceiver laser **`10GBASE-LR`** (fino a 10 km).
</details>

---

### Domanda 4 — Subnetting IPv4 (Dominio 1)
Un amministratore assegna a un server l'indirizzo `192.168.40.135/28`. Qual è l'indirizzo di **Network** e qual è il **Broadcast** della sua sottorete?
- A. Network `192.168.40.128`, Broadcast `192.168.40.143`
- B. Network `192.168.40.128`, Broadcast `192.168.40.159`
- C. Network `192.168.40.132`, Broadcast `192.168.40.139`
- D. Network `192.168.40.128`, Broadcast `192.168.40.191`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: A**
- `/28` = `255.255.255.240` → Magic Number = $256 - 240 = 16$.
- Multipli di 16: `..., 112, 128, 144...`
- `135` cade tra **`128`** e **`144`**.
- Network = **`192.168.40.128`**, Broadcast = **`192.168.40.143`** (14 host utilizzabili: `.129`–`.142`).
</details>

---

### Domanda 5 — Record DNS (Dominio 1)
Un amministratore deve configurare i record **SPF** e **DKIM** per prevenire lo spoofing delle email aziendali. Quale tipo di record DNS deve creare?
- A. `MX`
- B. `PTR`
- C. `TXT`
- D. `SRV`

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
I meccanismi di autenticazione email **SPF, DKIM e DMARC** vengono pubblicati tramite record DNS di tipo **`TXT`**. `MX` indica i mail server, `PTR` esegue il reverse lookup IP→nome, `SRV` localizza servizi con porta.
</details>

---

### Domanda 6 — Porte e Protocolli (Dominio 1)
Quale porta TCP utilizza il protocollo **LDAPS** (LDAP sicuro su TLS) per le query verso Active Directory?
- A. TCP 389
- B. TCP 445
- C. TCP 636
- D. TCP 3389

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
LDAP in chiaro usa TCP `389`, mentre **LDAPS (cifrato TLS)** usa **TCP `636`**. TCP `445` è SMB, TCP `3389` è RDP.
</details>

---

### Domanda 7 — Routing Dinamico (Dominio 2)
Quale protocollo di routing è classificato come **Path Vector (EGP)** ed è utilizzato per scambiare rotte tra diversi **Autonomous Systems (AS)** su Internet?
- A. OSPF
- B. EIGRP
- C. BGP
- D. IS-IS

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
**BGP (Border Gateway Protocol, TCP 179)** è l'unico Exterior Gateway Protocol (Path Vector) usato per il routing tra Autonomous Systems su Internet. OSPF, IS-IS ed EIGRP sono IGP (Interior Gateway Protocols).
</details>

---

### Domanda 8 — Switching, Trunking e PoE (Dominio 2)
Un tecnico collega un nuovo Access Point Wi-Fi 6E ad alta potenza che richiede **45 Watt** allo switch di piano. Quale standard PoE minimo deve supportare la porta dello switch?
- A. IEEE 802.3af (PoE)
- B. IEEE 802.3at (PoE+)
- C. IEEE 802.3bt (PoE++ / Type 3)
- D. IEEE 802.3ad (LACP)

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
- `802.3af`: max 15.4 W (12.95 W al PD).
- `802.3at`: max 30 W (25.5 W al PD).
- **`802.3bt Type 3`**: fino a **60 W** (51 W garantiti al PD) — unico standard sufficiente per 45 W.
</details>

---

### Domanda 9 — Wireless e Interferenze (Dominio 2)
In un ufficio con tre Access Point che operano nella banda **2.4 GHz**, quale assegnazione di canali elimina completamente l'**Adjacent-Channel Interference**?
- A. Canali 1, 2, 3
- B. Canali 1, 5, 9
- C. Canali 1, 6, 11
- D. Canali 3, 6, 11

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
Nella banda 2.4 GHz (20 MHz per canale), gli unici tre canali completamente **non sovrapposti** sono **1, 6 e 11**.
</details>

---

### Domanda 10 — Wireless Antenne (Dominio 2)
Un'azienda vuole creare un ponte radio Wi-Fi **Point-to-Point** tra il tetto della sede principale e un magazzino a 400 metri di distanza in linea d'aria. Quale tipo di antenna è più adatta?
- A. Antenna Omnidirezionale
- B. Antenna Direzionale (Yagi o Parabolica)
- C. Antenna Dipolo interna
- D. Antenna Bluetooth Mesh

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Le **antenne direzionali (Yagi, Parabolica)** concentrano l'energia RF in un fascio stretto ad alto guadagno, ideale per collegamenti Point-to-Point a lunga distanza. Le omnidirezionali irradiano a 360° e disperdono il segnale.
</details>

---

### Domanda 11 — Metriche di Disaster Recovery (Dominio 3)
La direzione aziendale stabilisce che, in caso di disastro nel data center primario, l'azienda **non può perdere più di 15 minuti di transazioni** e i sistemi devono tornare online entro **1 ora**. Come vengono classificati rispettivamente questi due requisiti?
- A. RTO = 15 minuti; RPO = 1 ora
- B. RPO = 15 minuti; RTO = 1 ora
- C. MTBF = 15 minuti; MTTR = 1 ora
- D. SLA = 15 minuti; MTTR = 1 ora

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
- **RPO (Recovery Point Objective):** Massima perdita di dati tollerabile = **15 minuti**.
- **RTO (Recovery Time Objective):** Tempo massimo per ripristinare l'operatività = **1 ora**.
</details>

---

### Domanda 12 — Monitoraggio di Rete (Dominio 3)
Un amministratore vuole identificare quali host e quali applicazioni stanno saturando la banda del collegamento WAN (i *top talkers*), **senza** dover catturare e archiviare l'intero contenuto (payload) dei pacchetti per motivi di privacy e spazio disco. Quale tecnologia deve implementare?
- A. Packet Capture completa (PCAP) via Network TAP
- B. NetFlow / sFlow / IPFIX
- C. SNMP Trap
- D. NTP Stratum 1

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
**NetFlow, sFlow e IPFIX** esportano solo i **metadati dei flussi** (IP sorgente/destinazione, porte, protocollo, byte trasferiti), permettendo di analizzare l'utilizzo della banda e i top talkers senza catturare il payload.
</details>

---

### Domanda 13 — Gestione Out-of-Band (Dominio 3)
Un errore di configurazione di una ACL sul router perimetrale ha bloccato tutto il traffico SSH e HTTPS dalla rete aziendale. Quale meccanismo permette al tecnico di riconnettersi al router da remoto per annullare la modifica?
- A. Out-of-Band (OOB) Management tramite Console Server con linea cellulare LTE/5G
- B. In-Band Management tramite Telnet
- C. SNMPv3 Polling sulla porta WAN
- D. Port Mirroring (SPAN)

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: A**
L'**Out-of-Band (OOB) Management** utilizza un canale di accesso completamente indipendente dalla rete dati di produzione (es. porta seriale Console collegata a un Console Server con modem LTE/5G), restando funzionante anche quando la rete principale è bloccata o down.
</details>

---

### Domanda 14 — Sicurezza di Rete: NAC e 802.1X (Dominio 4)
Un dipendente collega il proprio laptop personale a una presa Ethernet aziendale. Il sistema di sicurezza rileva che l'antivirus non è aggiornato e sposta automaticamente la porta in una **VLAN di Quarantena** con accesso limitato solo al server di aggiornamento. Quale tecnologia ha eseguito questa azione?
- A. DHCP Snooping
- B. NAC (Network Access Control) con Posture Assessment
- C. NAT Overload
- D. Split Tunneling VPN

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Il **NAC (Network Access Control)** valuta lo stato di conformità (*posture assessment*) del dispositivo (antivirus, patch, firewall) e relega automaticamente gli host non conformi in una **Quarantine/Remediation VLAN**.
</details>

---

### Domanda 15 — Attacchi Layer 2 e Mitigazioni (Dominio 4)
Un attaccante collegato alla LAN invia continuamente risposte ARP falsificate dichiarando che il proprio MAC address corrisponde all'IP del Default Gateway, intercettando tutto il traffico degli utenti. Quale coppia di funzionalità sugli switch mitiga efficacemente questo attacco?
- A. PortFast e BPDU Guard
- B. DHCP Snooping e Dynamic ARP Inspection (DAI)
- C. LACP e Jumbo Frames
- D. SPAN e SNMPv3

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
L'attacco descritto è **ARP Poisoning / Spoofing (MitM)**. La contromisura Layer 2 standard è attivare **DHCP Snooping** (che costruisce la tabella attendibile IP↔MAC) combinato con **DAI (Dynamic ARP Inspection)**, che scarta ogni pacchetto ARP non coerente con la tabella.
</details>

---

### Domanda 16 — Metodologia CompTIA 7 Passi (Dominio 5)
Un tecnico sta indagando su un problema di connettività in un reparto. Ha identificato il problema, formulato una teoria (switch di piano guasto) e testato la teoria scoprendo che lo switch funziona perfettamente. Secondo la metodologia CompTIA in 7 passi, qual è il **PROSSIMO** passo?
- A. Documentare i risultati e chiudere il ticket.
- B. Formulare una nuova teoria della causa probabile (o escalare il problema).
- C. Implementare un piano d'azione sostituendo comunque lo switch.
- D. Verificare la piena funzionalità del sistema.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Al Passo 3 (*Test the theory*), se la teoria **non è confermata**, la metodologia CompTIA prevede di tornare al Passo 2 per **formulare una nuova teoria** (oppure escalare se fuori dalle proprie competenze).
</details>

---

### Domanda 17 — Strumenti Hardware di Troubleshooting (Dominio 5)
Un collegamento in fibra ottica sotterraneo lungo 1,2 km tra due edifici si interrompe improvvisamente dopo alcuni lavori di scavo. Quale strumento permette di determinare la **distanza esatta in metri** del punto di rottura nella fibra?
- A. Tone Generator and Probe
- B. TDR (Time-Domain Reflectometer)
- C. OTDR (Optical Time-Domain Reflectometer)
- D. Loopback Plug

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
L'**OTDR (Optical Time-Domain Reflectometer)** invia impulsi luminosi nella fibra e misura la luce riflessa per localizzare con precisione la distanza di rotture, pieghe eccessive o giunzioni difettose. (Il TDR è solo per cavi in rame.)
</details>

---

### Domanda 18 — Troubleshooting APIPA / DHCP (Dominio 5)
Dopo aver sostituito uno switch di accesso, tutti i PC collegati alla VLAN 20 ottengono un indirizzo IP del tipo `169.254.82.14/16` e non riescono a navigare, mentre i PC nella VLAN 10 funzionano regolarmente. Il server DHCP si trova nella VLAN 99. Qual è la causa più probabile?
- A. Il server DNS è spento.
- B. Manca la configurazione DHCP Relay (`ip helper-address`) sul gateway della VLAN 20, oppure la VLAN 20 non è consentita sul trunk uplink.
- C. La MTU della VLAN 20 è impostata a 9000 byte.
- D. C'è un Duplex Mismatch sul server DHCP.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: B**
Un indirizzo `169.254.x.x` è un indirizzo **APIPA**, segno inequivocabile che i client non ricevono risposta dal server DHCP. Poiché solo la VLAN 20 è impattata dopo il cambio switch, la causa è la mancanza della VLAN 20 sul trunk verso il router/DHCP o la mancanza del DHCP Relay per quella VLAN.
</details>

---

### Domanda 19 — Troubleshooting CLI (`ping` & `dig`) (Dominio 5)
Un utente segnala che non riesce ad aprire nessun sito web dal browser (`ERR_NAME_NOT_RESOLVED`). Dal terminale dell'utente esegui `ping 1.1.1.1` e ricevi risposta regolare con `12 ms` di latenza. Qual è il problema?
- A. Il cavo Ethernet dell'utente è scollegato.
- B. Il Default Gateway dell'utente è errato.
- C. La risoluzione **DNS** non funziona (server DNS irraggiungibile/errato o porta 53 bloccata).
- D. La scheda di rete è in Half-Duplex.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
Se `ping 1.1.1.1` (IP pubblico su Internet) risponde, significa che Layer 1, Layer 2, Layer 3, Default Gateway e NAT funzionano perfettamente! Il fallimento della navigazione con `ERR_NAME_NOT_RESOLVED` indica con certezza un problema **DNS** (verificabile con `dig` / `nslookup`).
</details>

---

### Domanda 20 — Lettura Output `traceroute` (Dominio 5)
Un tecnico esegue `traceroute 198.51.100.50` e ottiene il seguente output:
```text
1  10.10.1.1       1 ms    1 ms    1 ms
2  10.10.255.2     3 ms    3 ms    3 ms
3  * * *
4  198.51.100.50  18 ms   17 ms   18 ms
```
Quale conclusione è corretta?
- A. Il pacchetto non ha raggiunto la destinazione finale.
- B. Il router all'hop 3 è spento o guasto.
- C. La destinazione è stata raggiunta correttamente; il dispositivo all'hop 3 blocca le risposte ICMP Time Exceeded.
- D. C'è un loop di routing tra l'hop 2 e l'hop 4.

<details>
<summary><strong>Mostra Soluzione</strong></summary>

**Risposta Corretta: C**
L'hop 4 è proprio la destinazione `198.51.100.50` che risponde in `18 ms`. La presenza di `* * *` solo all'hop 3 indica semplicemente che quel router/firewall intermedio inoltra normalmente il traffico ma ha disabilitato le risposte ICMP Time Exceeded per policy di sicurezza.
</details>

---

## Sezione Avanzata — Scenari ad Alta Difficoltà & Simulazione PBQ (Domande 21–28)

### Domanda 21 — PBQ: Troubleshooting 802.1Q Trunking e Inter-VLAN Routing (Dominio 2 / 5)
Due switch (`SW-CORE` e `SW-IDF2`) sono collegati tramite un link trunk `Gi0/24`. Gli utenti della **VLAN 30** su `SW-IDF2` riescono a pingare altri host della VLAN 30 sullo stesso switch, ma **non raggiungono il proprio Default Gateway (`10.30.0.1`)** configurato su `SW-CORE`, né alcun server centrale. Inoltre nei log compare periodicamente `%CDP-4-NATIVE_VLAN_MISMATCH`. Analizza gli estratti di configurazione:
```text
[SW-CORE] interface Gi0/24             [SW-IDF2] interface Gi0/24
  switchport mode trunk                  switchport mode trunk
  switchport trunk native vlan 99        switchport trunk native vlan 1
  switchport trunk allowed vlan 10,20,99 switchport trunk allowed vlan 10,20,30,99
```
Quale coppia di modifiche risolve **entrambi** i problemi in modo conforme alle best practice di sicurezza?
- A. Aggiungere la VLAN `30` alla lista `allowed vlan` su `SW-CORE` e impostare `native vlan 99` su `SW-IDF2`.
- B. Impostare `native vlan 1` su `SW-CORE` e abilitare `spanning-tree portfast` su entrambi gli estremi del trunk.
- C. Rimuovere il comando `switchport mode trunk` da `SW-IDF2` e configurare la porta in `mode access vlan 30`.
- D. Abilitare `ip dhcp snooping trust` su `SW-IDF2` e cambiare la MTU a `9000` byte sul link trunk.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: A**
- **Spiegazione:** Su `SW-CORE`, la VLAN `30` manca nella lista `allowed vlan` (`10,20,99`), impedendo ai frame taggati VLAN 30 di raggiungere il gateway su `SW-CORE`. Inoltre `SW-CORE` usa `native vlan 99` mentre `SW-IDF2` usa ancora la `native vlan 1` di default: allineare `SW-IDF2` alla VLAN `99` risolve il Native VLAN Mismatch e rispetta la best practice di sicurezza (non usare mai la VLAN 1 come Native VLAN per prevenire VLAN Hopping / Double Tagging).
- **Perché i distrattori sono errati:**
  - *B:* Tornare alla Native VLAN `1` viola le best practice anti-VLAN Hopping; inoltre **mai** abilitare `portfast` su un link trunk tra switch (rischio di switching loop temporanei!).
  - *C:* Convertire il trunk in access port VLAN 30 interromperebbe immediatamente le VLAN `10`, `20` e `99`.
  - *D:* DHCP Snooping e Jumbo Frames non hanno alcun legame con una VLAN filtrata sul trunk né con il Native VLAN mismatch.
</details>

---

### Domanda 22 — PBQ: Route Selection (Longest Prefix Match vs Administrative Distance) (Dominio 2)
Un router aziendale ha le seguenti quattro rotte attive nella propria RIB (Routing Information Base):
```text
1) S   172.16.0.0/16     [1/0]     via 10.0.0.1   (Static Route)
2) B   172.16.32.0/20    [20/0]    via 10.0.0.2   (eBGP)
3) O   172.16.40.0/24    [110/20]  via 10.0.0.3   (OSPF)
4) D   172.16.40.64/26   [90/3072] via 10.0.0.4   (EIGRP)
```
Verso quale Next-Hop verrà inoltrato un pacchetto con IP destinazione **`172.16.40.130`**?
- A. `10.0.0.1` (Static Route — Administrative Distance `1` più bassa)
- B. `10.0.0.2` (eBGP — AD `20`)
- C. `10.0.0.3` (OSPF — `/24` è il prefisso più specifico che contiene `.130`)
- D. `10.0.0.4` (EIGRP — `/26` è il prefisso più lungo in tabella)

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: C**
- **Spiegazione:** La regola di selezione del router applica **SEMPRE prima il Longest Prefix Match (LPM)** tra le rotte che *fanno effettivamente match* con l'IP di destinazione, ignorando l'Administrative Distance finché i prefissi sono diversi!
  - Verifichiamo la rotta 4 (`172.16.40.64/26`): `/26` ha block size `64`, quindi copre `172.16.40.64` – `172.16.40.127`. L'IP **`172.16.40.130` NON rientra** in questa subnet!
  - Verifichiamo la rotta 3 (`172.16.40.0/24`): copre `172.16.40.0` – `172.16.40.255` → **MATCH!**
  - Anche `/20` (`.32.0`–`.47.255`) e `/16` fanno match, ma `/24` è più specifico di `/20` e `/16`, quindi vince **OSPF (`10.0.0.3`)** nonostante abbia AD `110`!
- **Perché i distrattori sono errati:**
  - *A e B:* Trappola classica: l'AD (`1` o `20`) vince **solo** se due protocolli annunciano esattamente lo stesso prefisso (es. entrambi `/24`).
  - *D:* Trappola matematica di subnetting: `/26` è il prefisso più lungo in tabella, ma `.130` cade fuori dal blocco `.64`–`.127`!
</details>

---

### Domanda 23 — Troubleshooting Avanzato: Contatori Interfaccia & Duplex Mismatch (Dominio 5)
Gli utenti collegati all'armadio `IDF-3` lamentano trasferimenti lentissimi (meno di 5 Mbps su link Gigabit) e frequenti disconnessioni VoIP. L'amministratore ispeziona l'uplink in rame Cat6A (lungo 40 m) lato `SW-IDF3` e legge:
```text
Interface GigabitEthernet0/1 is up, line protocol is up
  Half-duplex, 1000Mb/s, media type is 1000BaseTX
  Input errors: 1240, CRC: 1190, Frame: 0, Overrun: 0, Runts: 48, Giants: 0
  Output errors: 8930, Collisions: 8930, Late collisions: 7620
```
Qual è la causa radice più probabile e l'intervento risolutivo corretto?
- A. **MTU Mismatch (Jumbo Frames):** impostare `mtu 9000` su `SW-IDF3`.
- B. **Duplex Mismatch:** uno dei due estremi è stato forzato manualmente in Full-Duplex mentre l'altro è sceso in Half-Duplex; impostare `auto-negotiation` (o `duplex full` esplicito) su entrambi gli estremi.
- C. **Attenuazione per distanza eccessiva:** sostituire il cavo Cat6A da 40 m con fibra Single-Mode OS2.
- D. **Broadcast Storm Layer 2:** attivare `DHCP Snooping` sulla porta uplink.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
- **Spiegazione:** La combinazione di **Half-duplex**, **Late collisions** elevatissime (`7620`), **CRC errors** (`1190`) e **Runts** (`48`) è la firma inconfondibile di un **Duplex Mismatch** (tipicamente avviene quando un lato è forzato a Full-Duplex e l'altro è in Auto-Negotiation, che per standard fallback scende in Half-Duplex).
- **Perché i distrattori sono errati:**
  - *A:* Un MTU mismatch con Jumbo Frames mostrerebbe contatori **Giants** in crescita (qui sono `0`), non Late Collisions.
  - *C:* Un cavo Cat6A supporta 1G/10G fino a `100 m`; `40 m` è ampiamente nei limiti.
  - *D:* Una Broadcast Storm causerebbe CPU al 100% e traffico broadcast massiccio su tutte le porte, e comunque si mitiga con **STP/RSTP**, non con DHCP Snooping.
</details>

---

### Domanda 24 — PBQ Sicurezza: Analisi `arp -a` e `tcpdump` (Attacco Layer 2) (Dominio 4 / 5)
Un analista SOC sospetta un'intercettazione On-Path (MitM) nella VLAN Utenti (`10.20.10.0/24`, Gateway `10.20.10.1`) e raccoglie il seguente output da una workstation Windows e dallo switch:
```text
C:\> arp -a
  Internet Address      Physical Address      Type
  10.20.10.1            de-ad-be-ef-00-99     dynamic
  10.20.10.14           00-50-56-8a-11-02     dynamic
  10.20.10.77           de-ad-be-ef-00-99     dynamic
```
Quale attacco è in corso e **quale combinazione** sullo switch lo blocca in modo definitivo?
- A. **MAC Flooding** → abilitare `BPDU Guard` e `Root Guard`.
- B. **ARP Poisoning / Spoofing** → abilitare **DHCP Snooping** + **Dynamic ARP Inspection (DAI)** (con uplink verso router/DHCP marcati `trusted`).
- C. **VLAN Hopping** → cambiare la Native VLAN e disabilitare DTP.
- D. **DNS Cache Poisoning** → abilitare **DNSSEC** sul server DNS interno.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
- **Spiegazione:** L'output di `arp -a` mostra che l'IP del Gateway (`10.20.10.1`) e l'IP di un host utente (`10.20.10.77`) hanno **lo stesso indirizzo MAC (`de-ad-be-ef-00-99`)**: l'host `.77` sta eseguendo **ARP Poisoning (Spoofing)** per dirottare verso di sé tutto il traffico diretto al gateway. **DAI (Dynamic ARP Inspection)** valida ogni pacchetto ARP sulle porte *untrusted* confrontandolo con la **DHCP Snooping Binding Table** (quindi entrambi vanno abilitati insieme).
- **Perché i distrattori sono errati:**
  - *A:* `BPDU Guard` e `Root Guard` proteggono STP, non mitigano né MAC Flooding (che richiede Port Security) né ARP Spoofing.
  - *C e D:* Mitigano attacchi reali ma completamente diversi da quello evidenziato nella tabella ARP.
</details>

---

### Domanda 25 — Wireless Design & Troubleshooting RF Avanzato (Dominio 2 / 5)
In un ufficio open-space, gli utenti Wi-Fi sulla banda **2.4 GHz** segnalano disconnessioni frequenti e throughput inferiore a 3 Mbps nonostante l'indicatore di segnale sul laptop mostri 4 tacche su 5. Un tecnico esegue un'analisi RF e rileva:
- **RSSI:** `-60 dBm` | **Noise Floor:** `-72 dBm`
- 4 Access Point adiacenti configurati sui canali `1`, `3`, `6`, `9` con larghezza canale `40 MHz` e potenza TX al 100%.

Quali **DUE** azioni correttive miglioreranno maggiormente le prestazioni RF? *(Scegli 2 risposte)*
- A. Riallocare i canali 2.4 GHz usando esclusivamente i canali **1, 6, 11** con larghezza canale **20 MHz** per eliminare l'Adjacent-Channel Interference (ACI).
- B. Aumentare la larghezza del canale a `80 MHz` sulla banda 2.4 GHz per raddoppiare il throughput.
- C. Usare uno **Spectrum Analyzer** per identificare la fonte di rumore RF (SNR attuale è solo `12 dB`, gravemente degradato) e migrare i client compatibili su **5 GHz / 6 GHz**.
- D. Sostituire le antenne omnidirezionali da soffitto con antenne paraboliche ad alto guadagno.
- E. Disabilitare WPA3 e passare a WEP per ridurre l'overhead crittografico.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: A e C**
- **Spiegazione:**
  - **Calcolo SNR:** $\text{SNR} = \text{RSSI} - \text{Noise Floor} = (-60) - (-72) = \mathbf{12\text{ dB}}$. Un SNR sotto i `20 dB` causa continue ritrasmissioni e cadute di velocità anche se l'RSSI (`-60 dBm`) sembra buono! Serve uno **Spectrum Analyzer** per individuare la fonte di interferenza non-Wi-Fi (es. microonde, dispositivi industriali) e spostare i client sulle bande pulite 5/6 GHz (**C**).
  - Inoltre i canali `1, 3, 6, 9` a `40 MHz` su 2.4 GHz creano una devastante **Adjacent-Channel Interference (ACI)**: sulla 2.4 GHz si devono usare solo i canali `1, 6, 11` a `20 MHz` (**A**).
- **Perché i distrattori sono errati:**
  - *B:* La banda 2.4 GHz è larga in totale circa 80 MHz: usare canali da 80 MHz è tecnicamente impossibile/non supportato su 2.4 GHz e peggiorerebbe la congestione.
  - *D:* Le antenne paraboliche servono per link Point-to-Point a lunga distanza, non per coprire un open-space.
  - *E:* WEP è gravemente insicuro/obsoleto e non risolve interferenze di livello fisico RF.
</details>

---

### Domanda 26 — Alta Disponibilità Gateway (FHRP) e Rete Dual-Homed (Dominio 2 / 3)
Un'azienda dispone di due router perimetrali di vendor **diversi** (un router Linux/FRR e un firewall hardware di un altro produttore) collegati alla stessa subnet LAN `10.10.10.0/24` e a due ISP indipendenti. L'architetto vuole fornire un singolo **Default Gateway virtuale (`10.10.10.1`)** con failover automatico senza lock-in proprietario e, contemporaneamente, propagare automaticamente il prefisso pubblico aziendale `/24` a entrambi gli ISP. Quale coppia di protocolli deve implementare?
- A. **HSRP** lato LAN e **OSPF** verso entrambi gli ISP.
- B. **VRRP** lato LAN e **eBGP** verso entrambi gli ISP.
- C. **LACP** lato LAN e **RIPv2** verso entrambi gli ISP.
- D. **CARP** lato LAN e **IS-IS** verso entrambi gli ISP.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
- **Spiegazione:**
  - Poiché i due router sono di **vendor diversi**, serve lo standard aperto IETF per la ridondanza del primo hop: **VRRP (Virtual Router Redundancy Protocol)** (HSRP è proprietario Cisco!).
  - Per annunciare il proprio prefisso IP pubblico verso due ISP esterni (Autonomous Systems differenti), l'unico protocollo di routing standard su Internet è **eBGP (TCP 179)**.
- **Perché i distrattori sono errati:**
  - *A:* HSRP è proprietario Cisco (non interoperabile multi-vendor) e OSPF è un IGP interno, mai usato per scambiare rotte Internet con ISP esterni.
  - *C:* LACP aggrega link Layer 2 verso uno stesso switch (non fornisce un Virtual IP L3 tra due router indipendenti) e RIPv2 è obsoleto e IGP.
  - *D:* IS-IS è un IGP (usato internamente dagli ISP, non per peering BGP cliente-ISP).
</details>

---

### Domanda 27 — Sicurezza DNS (DNSSEC vs DoH/DoT) e Email Delivery (Dominio 1 / 4)
Un'azienda implementa un nuovo mail server interno con IP pubblico `198.51.100.25`. Gli utenti riescono a ricevere email dall'esterno, ma molte email inviate verso domini esterni (Gmail, Outlook) vengono rifiutate come spam con l'errore `550 Reverse DNS check failed / SPF fail`. Parallelamente, il CISO richiede che le query DNS in uscita dai laptop dei dipendenti remoti siano **cifrate** per impedirne l'intercettazione su Wi-Fi pubblici. Quali azioni risolvono entrambi i requisiti?
- A. Creare un record **`PTR`** per `198.51.100.25` e aggiornare il record **`TXT` (SPF)** per la posta; abilitare **DoH (TCP 443)** o **DoT (TCP 853)** sui client per cifrare le query DNS.
- B. Creare un record **`CNAME`** per l'IP pubblico e abilitare **DNSSEC** sui laptop per cifrare le query DNS.
- C. Cambiare la priorità del record **`MX`** da `10` a `100` e aprire la porta **UDP 69 (TFTP)**.
- D. Creare un record **`SRV`** per la posta e spostare il DNS sulla porta **UDP 161**.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: A**
- **Spiegazione:**
  - I server antispam verificano che l'IP sorgente abbia un record **Reverse DNS (`PTR`)** valido e che sia autorizzato nel record **`TXT` (SPF)** del dominio.
  - Per **cifrare** (riservatezza) le query DNS dei client remoti su reti non fidate servono **DoH (DNS over HTTPS, TCP 443)** o **DoT (DNS over TLS, TCP 853)**.
- **Perché i distrattori sono errati:**
  - *B:* **Trappola d'esame classica!** **DNSSEC** fornisce firme crittografiche per **integrità/autenticità** (previene DNS Poisoning), ma **NON cifra** le query DNS! Inoltre `CNAME` non mappa un IP a un nome (serve `PTR`).
  - *C:* `MX` controlla la posta in *ingresso* (e priorità più alta = numero più basso!), mentre UDP 69 è TFTP.
  - *D:* UDP 161 è SNMP, non DNS.
</details>

---

### Domanda 28 — Operations: Change Management, Rollback Plan e Metodologia 7 Passi (Dominio 3 / 5)
Durante una finestra di manutenzione approvata dal CAB, un ingegnere applica un aggiornamento firmware su uno switch core. Subito dopo il riavvio, il routing inter-VLAN smette di funzionare e l'azienda ha un **RTO di 30 minuti** per i sistemi ERP. L'ingegnere ha confermato che la causa è un bug del nuovo firmware (Passo 3 confermato). Qual è la **migliore azione immediata** secondo le best practice CompTIA (Change Management & Troubleshooting)?
- A. Documentare l'incidente nel ticketing system (Passo 7) e attendere la mattina seguente per contattare il supporto del vendor.
- B. Eseguire immediatamente il **Rollback Plan** (ripristino del firmware e della *golden config* precedente), verificare la piena funzionalità dei servizi ERP (Passo 6) e solo dopo documentare scoperte e *lessons learned* (Passo 7).
- C. Disabilitare il firewall perimetrale per verificare se il traffico ERP riprende a passare.
- D. Attivare il **Cold Site** di Disaster Recovery per trasferire l'intera azienda in un'altra sede.

<details>
<summary><strong>Mostra Soluzione e Analisi Distrattori</strong></summary>

**Risposta Corretta: B**
- **Spiegazione:** Quando una modifica in finestra di manutenzione provoca un disservizio confermato e vige un RTO stringente (`30 minuti`), la procedura corretta di Change Management è eseguire il **Rollback Plan** preparato prima dell'intervento (Passo 4/5), quindi **verificare la piena funzionalità del sistema** (Passo 6) e infine **documentare** l'accaduto e le lezioni apprese (Passo 7).
- **Perché i distrattori sono errati:**
  - *A:* Documentare prima di risolvere e aspettare la mattina viola l'RTO di 30 minuti e inverte i passi CompTIA.
  - *C:* Disabilitare il firewall perimetrale introduce una gravissima vulnerabilità di sicurezza senza alcun legame con un bug firmware dello switch core.
  - *D:* Un Cold Site richiede **giorni o settimane** per essere operativo (incompatibile con RTO di 30 minuti) ed è sproporzionato per un rollback firmware locale.
</details>
