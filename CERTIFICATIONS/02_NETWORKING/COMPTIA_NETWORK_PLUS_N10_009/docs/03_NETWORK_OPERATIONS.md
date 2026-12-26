# Dominio 3: Network Operations (19%)

Il Dominio 3 (19% dell'esame N10-009) si concentra sulla gestione quotidiana, osservabilità, continuità operativa, disaster recovery e amministrazione sicura di una rete in produzione.

---

## 1. Documentazione, Processi Operativi e Metriche SLA

### Documentazione di Rete Essenziale
- **Diagramma Fisico:** Mostra rack, porte esatte, tipo di cavi, MDF/IDF, ubicazione fisica dei dispositivi.
- **Diagramma Logico:** Mostra subnet IP, VLAN, protocolli di routing, flussi di traffico, firewall e zone DMZ.
- **Wiring Schematic / Patch Panel Map:** Mappatura presa a muro ↔ porta patch panel ↔ porta switch.
- **Asset Inventory & IPAM:** Elenco hardware, numeri di serie, versioni firmware, licenze, contratti di supporto (EoL/EoS) e allocazione IP.
- **SOP (Standard Operating Procedures) & Runbook:** Procedure passo-passo standardizzate per attività ripetitive e risposta agli incidenti.

### Change Management (Gestione delle Modifiche)
Prima di applicare modifiche in produzione (es. aggiornamento firmware o nuove regole firewall):
1. **RFC (Request for Change)** con motivazione e valutazione del rischio.
2. Approvazione dal **CAB (Change Advisory Board)**.
3. **Maintenance Window** (finestra di manutenzione concordata fuori orario di picco).
4. **Rollback Plan (Backout Plan):** Piano testato per tornare allo stato precedente in caso di fallimento!
5. Esecuzione, verifica, aggiornamento documentazione e chiusura.

### Metriche di Affidabilità e Continuità (Domande Frequenti!)

| Acronimo | Nome Completo | Significato |
| :--- | :--- | :--- |
| **SLA** | Service Level Agreement | Contratto formale sui livelli di servizio garantiti (es. uptime `99.99%` = max ~52 min di downtime/anno) |
| **MTBF** | Mean Time Between Failures | Tempo medio tra due guasti consecutivi di un componente riparabile (più alto = più affidabile) |
| **MTTR** | Mean Time To Repair/Recover | Tempo medio necessario per ripristinare un servizio dopo un guasto (più basso = meglio) |
| **RPO** | **Recovery Point Objective** | **Quanti dati** l'azienda può permettersi di perdere (determina la **frequenza dei backup**: es. RPO 1 ora → backup ogni ora) |
| **RTO** | **Recovery Time Objective** | **Quanto tempo** l'azienda può restare ferma prima che il servizio debba essere ripristinato (determina il tipo di sito DR!) |

---

## 2. Monitoraggio di Rete, Telemetria e Logging

- **Baseline:** Misurazione delle prestazioni in condizioni normali (CPU, utilizzo link, latenza, pacchetti/sec) usata come riferimento per impostare **Threshold (soglie di allarme)** e rilevare anomalie.
- **SNMP (Simple Network Management Protocol — UDP 161/162):**
  - Usa **MIB** (database gerarchico di metriche) e **OID** (identificatori numerici).
  - **Polling (Get):** L'NMS interroga periodicamente i dispositivi. **Trap / Inform:** Il dispositivo invia un alert immediato su evento critico.
  - Usare sempre **SNMPv3 (`authPriv`)** con autenticazione e cifratura AES (mai SNMPv1/v2c con community string `public`/`private` in chiaro!).
- **Syslog (UDP 514 / TLS TCP 6514):** Raccoglie i log di tutti i dispositivi su un server centrale (livelli di severità `0` Emergencies → `7` Debug). **Sincronizzare sempre gli orologi con NTP!**
- **Analisi dei Flussi (NetFlow, sFlow, IPFIX):** Raccolgono **metadati** sulle conversazioni di rete (IP sorgente/destinazione, porte, protocollo, volume di byte — *non il payload!*) per individuare chi satura la banda (*top talkers*) o rilevare esfiltrazioni di dati.
- **SIEM (Security Information and Event Management):** Aggrega e correla log da firewall, switch, server e IDS in tempo reale, generando alert su pattern d'attacco complessi.
- **Packet Capture (PCAP):** Cattura completa dei frame (via Wireshark, `tcpdump`, **Network TAP** fisico o **SPAN/Port Mirroring**) per analisi approfondita.

---

## 3. Alta Disponibilità (HA) e Disaster Recovery (DR)

### Strategie di Alta Disponibilità (Eliminare i Single Point of Failure — SPOF)
- **Active-Active:** Tutti i nodi/link gestiscono traffico contemporaneamente (massima capacità + failover istantaneo).
- **Active-Passive (Active-Standby):** Un nodo è attivo, il secondo resta pronto a subentrare in caso di guasto.
- **Load Balancing (Bilanciamento del Carico):** Distribuisce il traffico tra più server (Round Robin, Least Connections, Weighted, IP Hash) con **Health Checks** continui.
- **NIC Teaming / LACP:** Ridondanza a livello di schede di rete server e link switch.
- **Alimentazione e WAN Ridondate:** Doppi alimentatori su circuiti PDU/UPS separati; doppio ISP (*Dual-Homed* / *Multi-Homed* con BGP o SD-WAN).

### Siti di Disaster Recovery (Confronto per RTO/RPO e Costo)

| Tipo di Sito DR | Infrastruttura Presente | Stato Dati | Tempo di Ripristino (RTO) | Costo |
| :--- | :--- | :--- | :--- | :---: |
| **Cold Site** | Solo spazio fisico, elettricità, HVAC (nessun hardware/dati) | Backup da portare e ripristinare | Giorni / Settimane | Basso |
| **Warm Site** | Hardware e connettività presenti, parzialmente configurati | Backup recenti da ripristinare | Ore / 1–2 Giorni | Medio |
| **Hot Site** | Replica esatta dell'ambiente di produzione sempre accesa | Sincronizzazione **real-time** | **Minuti / Quasi zero** | Molto Alto |

- **Test di DR:** *Tabletop Exercise* (simulazione teorica a tavolino), *Walkthrough*, *Simulation / Failover Test* (test pratico reale).
- **Configuration Backup:** Salvare periodicamente le configurazioni di router/switch (golden config) in repository versionati (Git / NMS) per ripristino rapido dopo sostituzione hardware.

---

## 4. Accesso Remoto e Gestione dei Dispositivi

- **In-Band Management:** Gestione attraverso la stessa rete dati di produzione (es. **SSH** TCP 22, HTTPS GUI). Semplice, ma se la rete cade perdi l'accesso!
- **Out-of-Band (OOB) Management:** Rete di gestione completamente separata (porta **Console** seriale/USB collegata a un Console Server con modem LTE/5G, oppure interfacce **BMC / iDRAC / iLO** su VLAN isolata). Permette di ripristinare un router anche quando la rete principale è completamente down!
- **Jump Host / Bastion Server:** Server indurito (*hardened*) che funge da unico punto di ingresso autorizzato (con MFA e session recording) per amministrare i dispositivi interni.
- **VPN:** **Site-to-Site IPsec** (tra sedi o verso cloud) e **Client-to-Site / Remote Access** (SSL/TLS VPN o WireGuard/IPsec). **Split Tunneling:** solo il traffico aziendale passa nella VPN, il traffico Internet esce direttamente (risparmia banda aziendale ma riduce il controllo sicurezza rispetto al *Full Tunnel*).
- **RDP (TCP 3389) / VNC (TCP 5900):** Mai esporre direttamente su Internet; accedere sempre tramite VPN o Jump Host.
