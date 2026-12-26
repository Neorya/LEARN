# Dominio 5: Network Troubleshooting (24%)

Il Dominio 5 è il **dominio più pesante dell'intero esame CompTIA Network+ N10-009 (24%)**. Richiede padronanza assoluta della metodologia ufficiale CompTIA in 7 passi, della diagnostica fisica/logica/wireless e dell'interpretazione degli output dei comandi CLI Linux e Windows.

---

## 1. Metodologia Ufficiale di Troubleshooting CompTIA (7 Passi)

Devi memorizzare **l'ordine esatto** dei 7 passi — CompTIA pone spesso domande situazionali del tipo *"Il tecnico ha appena verificato la teoria in laboratorio. Qual è il PROSSIMO passo?"*:

1. **Identify the problem (Identifica il problema):** Raccogli informazioni, poni domande agli utenti, identifica i sintomi, determina cosa è cambiato di recente, duplica il problema se possibile, dividi il problema in livelli (approccio *Bottom-Up* da L1 a L7, *Top-Down* da L7 a L1, o *Divide-and-Conquer* partendo da L3 con `ping`).
2. **Establish a theory of probable cause (Formula una teoria della causa probabile):** Parti dalle cause più ovvie (non escludere il livello fisico: cavo scollegato, alimentazione), considera molteplici approcci.
3. **Test the theory to determine the cause (Testa la teoria):** Verifica se la tua ipotesi è confermata.
   - Se la teoria **È confermata** → passa al Passo 4.
   - Se **NON è confermata** → formula una **nuova teoria** (torna al Passo 2) oppure **escala** il problema!
4. **Establish a plan of action to resolve the problem and identify potential effects (Definisci un piano d'azione e i potenziali impatti):** Pianifica l'intervento considerando Change Management, Maintenance Window e **Rollback Plan**.
5. **Implement the solution or escalate as necessary (Implementa la soluzione o escala).**
6. **Verify full system functionality and, if applicable, implement preventive measures (Verifica la piena funzionalità del sistema e implementa misure preventive).**
7. **Document findings, actions, outcomes, and lessons learned (Documenta scoperte, azioni, risultati e lezioni apprese):** Aggiorna diagrammi, knowledge base e ticket.

---

## 2. Troubleshooting Layer 1 (Cablaggio Rame, Fibra e Strumenti)

### Problemi Comuni di Cablaggio
- **Attenuazione (Attenuation):** Perdita di potenza del segnale lungo la distanza (cavo rame > 100 m, fibra troppo lunga o sporca).
- **Crosstalk (NEXT / FEXT):** Interferenza elettromagnetica tra coppie adiacenti nel cavo (coppie srotolate troppo vicino al connettore RJ45, cavo non adeguato alla velocità).
- **EMI / RFI:** Interferenza da motori elettrici, neon, cavi di potenza paralleli (soluzione: usare STP o **Fibra Ottica**).
- **Open / Short / Split Pair / Reversed Pair:** Filo interrotto, cortocircuito, pin scambiati (T568A da un lato e T568B dall'altro dove non voluto).
- **Fibra Ottica:**
  - **TX/RX Reversed:** Coppia di fibre invertita → invertire i connettori LC sul patch cord.
  - **Connettori sporchi / piegatura eccessiva (Bend Radius):** Causano alta attenuazione (dB loss).
  - **Transceiver / Wavelength Mismatch:** Es. SFP `SR` (850 nm MMF) collegato a `LR` (1310 nm SMF) → il link non salirà mai!
- **Duplex / Speed Mismatch:** Prestazioni bassissime, **Late Collisions** e **CRC Errors** crescenti.

### Strumenti Diagnostici Hardware (Da Conoscere all'Esame!)

| Strumento | Utilizzo Principale |
| :--- | :--- |
| **Cable Tester (Continuity Tester)** | Verifica continuità, wiremap, open, short e split pair sui cavi RJ45 |
| **Cable Certifier** | Certifica che un cablaggio rispetti integralmente lo standard (Cat6A/fibra: NEXT, attenuazione, frequenza) |
| **TDR (Time-Domain Reflectometer)** | Misura la **lunghezza del cavo in rame** e individua la **distanza esatta** di un guasto/taglio |
| **OTDR (Optical TDR)** | Equivalente del TDR per **Fibra Ottica**: localizza giunzioni difettose, pieghe e rotture al metro |
| **Tone Generator & Probe (Fox and Hound)** | Traccia e identifica un singolo cavo dentro un fascio o un patch panel non etichettato |
| **Loopback Plug** | Testa il corretto funzionamento fisico TX/RX di una singola NIC o porta switch |
| **Optical Power Meter / Light Source** | Misura la perdita di segnale ottico (attenuazione in dB) su un collegamento in fibra |
| **Wi-Fi Analyzer / Spectrum Analyzer** | Rileva canali saturi, interferenze co-canale e fonti di rumore RF non-Wi-Fi (microonde, radar) |

---

## 3. Troubleshooting Layer 2, Layer 3 e Servizi di Rete

| Sintomo / Indizio | Causa Probabile | Verifica / Soluzione |
| :--- | :--- | :--- |
| **IP `169.254.x.x` (APIPA)** | Il client non raggiunge il server DHCP | Controllare cavo, VLAN porta switch, **DHCP Relay**, **Pool DHCP esaurito** |
| **Ping all'IP (`8.8.8.8`) OK, ma browser su `google.com` fallisce** | **Problema DNS** | Verificare server DNS su client, testare `dig` / `nslookup`, firewall su UDP/TCP 53 |
| **Ping alla LAN OK, ma nessuna rete remota / Internet** | **Default Gateway errato** o **NAT/Routing mancante** | Controllare `ip route` / `route print`, ping al gateway, tabella NAT sul router |
| **Connessione intermittente + CPU switch al 100% + LED fissi** | **Switching Loop (Broadcast Storm)** | Verificare configurazione **STP/RSTP** e cavi ridondanti collegati per errore |
| **Host sulla stessa VLAN non comunicano tra due switch** | **VLAN non consentita sul Trunk** o **Native VLAN Mismatch** | Verificare `allowed vlan` e `native vlan` su entrambi gli switch |
| **Solo alcuni pacchetti grandi (HTTPS/VPN) si bloccano, ping piccoli OK** | **MTU Mismatch / PMTUD Blackhole** | Testare con `ping -M do -s 1472 <IP>` (Linux) o `ping -f -l 1472 <IP>` (Windows) |
| **Conflitto IP ("Duplicate IP address detected")** | IP statico sovrapposto allo scope DHCP | Aggiungere l'IP statico nelle **DHCP Exclusions** |

---

## 4. Troubleshooting Wireless

- **Segnale debole / Zone morte:** Verifica ostacoli fisici (cemento armato, metallo, acqua), distanza dall'AP, potenza TX, orientamento antenne.
- **Co-Channel Interference (CCI):** Troppi AP vicini sullo stesso canale (es. tutti sul canale 6) → ridistribuire sui canali **1, 6, 11** (2.4 GHz) o passare a 5/6 GHz.
- **Adjacent-Channel Interference (ACI):** AP su canali parzialmente sovrapposti (es. canale 3 e canale 6) — peggiore della CCI!
- **Client non si associa:** Verifica SSID (case-sensitive), protocollo sicurezza (WPA2 vs WPA3 mismatch), password/certificato 802.1X, MAC filtering, limite client per AP.
- **Problemi di Roaming (Sticky Client):** Il client resta agganciato a un AP lontano con segnale debole invece di passare a quello vicino → ridurre la potenza TX eccessiva degli AP, abilitare 802.11r/k/v.

---

## 5. Guida Completa ai Comandi Diagnostici CLI (Linux & Windows)

| Obiettivo | Comando Linux | Comando Windows | Cosa Mostra / Note d'Esame |
| :--- | :--- | :--- | :--- |
| **Configurazione IP/MAC** | `ip addr show` (`ip a`) | `ipconfig /all` | IP, Subnet Mask, MAC, stato interfaccia, DHCP, DNS |
| **Rinnovare IP DHCP** | `dhclient -r && dhclient` | `ipconfig /release` & `/renew` | Rilascia e richiede un nuovo lease DHCP |
| **Test connettività L3** | `ping -c 4 <IP>` | `ping <IP>` | Invia ICMP Echo Request/Reply (latenza RTT, packet loss) |
| **Percorso hop-by-hop** | `traceroute <IP>` / `mtr <IP>` | `tracert <IP>` / `pathping` | Mostra ogni router (hop) lungo il percorso sfruttando il **TTL** |
| **Risoluzione DNS** | `dig <dominio> MX` / `nslookup` | `nslookup <dominio>` | Interroga record DNS (`A`, `AAAA`, `MX`, `TXT`, `PTR`) |
| **Tabella ARP (IP ↔ MAC)** | `ip neigh` / `arp -a` | `arp -a` | Mostra associazioni IP–MAC nella LAN (utile per rilevare ARP Spoofing!) |
| **Tabella di Routing** | `ip route` (`ip r`) | `route print` | Mostra rotte locali, statiche e Default Gateway (`0.0.0.0/0`) |
| **Porte in ascolto / Connessioni** | `ss -tulnp` / `netstat -an` | `netstat -ano` | Mostra porte TCP/UDP aperte, connessioni attive e PID processo |
| **Cattura pacchetti** | `tcpdump -i eth0 port 53` | Wireshark / `pktmon` | Analisi in tempo reale dei frame/pacchetti sul filo |
| **Test Banda / Throughput** | `iperf3 -c <server_ip>` | `iperf3 -c <server_ip>` | Misura il throughput TCP/UDP reale (Mbps/Gbps) tra due endpoint |
| **Scansione porte / Host** | `nmap -sS -p 22,80,443 <IP>` | `nmap` / `Test-NetConnection` | Verifica se una porta TCP è aperta, chiusa o filtrata da firewall |
| **Info dominio / IP pubblico** | `whois <dominio>` | `whois` | Proprietario registrato di un dominio o blocco IP (ARIN/RIPE) |

### Esempio di Lettura Output `traceroute` all'Esame
```text
 1  192.168.10.1    1.2 ms   1.1 ms   1.3 ms   <-- Gateway LAN OK
 2  10.0.12.2       4.5 ms   4.4 ms   4.6 ms   <-- Router WAN interno OK
 3  * * *                                      <-- Hop non risponde a ICMP (firewall o guasto)
 4  203.0.113.1    12.1 ms  12.0 ms  12.2 ms   <-- Destinazione raggiunta! (Hop 3 bloccava solo ICMP)
```
> **Trucco d'esame:** Se un hop mostra `* * *` ma gli hop **successivi** rispondono regolarmente, significa che quel router intermedio **non è guasto**, ma semplicemente blocca/filtra le risposte ICMP Time Exceeded! Se invece `* * *` continua all'infinito fino alla fine, il guasto o il blocco firewall è su quell'hop o subito dopo.

---

## 6. Interpretazione Contatori Errori Interfaccia e Livelli Syslog

### Contatori di Errore Interfaccia (`ip -s -s link` / `show interface`)

| Contatore | Significato Tecnico | Causa Probabile d'Esame |
| :--- | :--- | :--- |
| **CRC / FCS Errors** | Frame corrotto (checksum fallito) | **Duplex Mismatch** (lato Full-Duplex), cavo danneggiato, EMI, SFP difettoso |
| **Late Collisions** | Collisione avvenuta dopo i primi 512 bit trasmessi | **Duplex Mismatch** (lato Half-Duplex) o cavo rame oltre i 100 m |
| **Runts** | Frame più piccoli di `64 byte` | Collisioni / Duplex mismatch / NIC guasta |
| **Giants** | Frame più grandi dell'MTU (`> 1518/1522 byte`) | **Jumbo Frames** abilitati solo da un lato (MTU mismatch) |
| **Input / Output Drops** | Pacchetti scartati per buffer pieno | Congestione link, microburst, mancanza di QoS |

### Livelli di Severità Syslog (RFC 5424 — Ordine Inverso: `0` = Più Grave!)

| Livello | Nome | Descrizione |
| :-: | :--- | :--- |
| **0** | **Emergency (`emerg`)** | Sistema inutilizzabile |
| **1** | **Alert** | Azione immediata richiesta |
| **2** | **Critical (`crit`)** | Condizioni critiche (es. guasto alimentatore/ventola) |
| **3** | **Error (`err`)** | Condizioni di errore (es. interfaccia down) |
| **4** | **Warning (`warn`)** | Avviso di potenziale problema (es. soglia CPU 85%) |
| **5** | **Notice** | Evento normale ma significativo (es. cambio stato link) |
| **6** | **Informational (`info`)** | Messaggi informativi di routine |
| **7** | **Debug** | Dettagli diagnostici verbosi (mai lasciare attivo in produzione!) |

> Per sintassi CLI avanzata, configurazioni complete, matrici decisionali e playbook operativi, consulta **[Deep Dive Tecnico e Scenari d'Esame (99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)**.
