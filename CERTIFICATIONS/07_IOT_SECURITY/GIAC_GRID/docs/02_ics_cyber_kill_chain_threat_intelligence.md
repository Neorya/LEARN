# 02 — ICS Cyber Kill Chain & Threat Intelligence

## 1. L'ICS Cyber Kill Chain (Assante & Lee — SANS)

I modelli tradizionali IT non descrivono adeguatamente come un avversario causi un effetto fisico in un impianto industriale. L'**ICS Cyber Kill Chain** estende il modello classico in **due stadi distinti**:

```
===================== STAGE 1: ICS INTRUSION =====================
1. Reconnaissance   --> Raccolta info su IT, vendor OT, personale
2. Delivery         --> Ingresso in rete (phishing, supply chain, VPN)
3. Exploitation     --> Accesso iniziale su host IT / IDMZ
4. Installation     --> Persistenza e movimento laterale verso OT
5. Command & Control--> Canale di gestione verso l'ambiente target
6. Act on Objectives--> Scoperta rete OT, raccolta documentazione ICS
==================================================================
                                |
                                v
============= STAGE 2: ICS ATTACK DEVELOPMENT & EXECUTION ========
7. Develop          --> Creazione capacità specifiche per il processo
8. Test             --> Validazione in laboratorio su PLC/HMI reali
9. Deliver          --> Trasferimento della capacità in rete OT
10. Install/Modify  --> Modifica logica, firmware o comandi di controllo
11. Execute ICS     --> Esecuzione dell'impatto fisico sul processo
==================================================================
```

### Principi Chiave per la Difesa
- **Stage 1 prepara il terreno**: l'avversario entra tipicamente in IT (Level 4–5), attraversa l'IDMZ e raccoglie schemi elettrici, progetti PLC e configurazioni HMI per capire il processo fisico.
- **Stage 2 richiede competenza ingegneristica**: colpire un processo fisico in modo affidabile richiede tempo, sviluppo dedicato e test. Proprio questa complessità offre ai difensori una **finestra temporale di rilevamento** preziosa tra Stage 1 e Stage 2.
- **Interrompere Stage 1** impedisce all'avversario di comprendere l'impianto; **monitorare Stage 2** (es. modifiche inattese su EWS/PLC o comandi di controllo anomali) protegge direttamente l'integrità fisica.

> **Trappola d'esame**: Un attacco che colpisce solo server IT di un'azienda energetica (es. ransomware su sistemi di fatturazione) senza interagire con dispositivi di controllo OT **non** ha raggiunto lo Stage 2 dell'ICS Cyber Kill Chain, anche se l'azienda ferma l'impianto per precauzione.

---

## 2. Threat Intelligence Orientata all'OT

La Cyber Threat Intelligence (CTI) in ambito GRID si concentra su **capacità, infrastrutture e obiettivi industriali** piuttosto che su semplici indicatori volatili (hash o IP).

### Il Diamond Model applicato agli ICS
Il **Diamond Model** collega quattro vertici:
- **Adversary**: gruppo o attività cluster (es. gruppi focalizzati sul settore energetico o manifatturiero).
- **Capability**: strumenti o conoscenze di protocollo industriale utilizzati.
- **Infrastructure**: server intermedi, VPN compromesse, host ponte in IDMZ.
- **Victim**: settore critico, vendor di controllo e architettura di processo.

### Allineamento ad Alto Livello con MITRE ATT&CK for ICS
In ambito difensivo GRID, le azioni ostili di Stage 2 ricadono principalmente in tre macro-tattiche ad alto livello:
1. **Initial Access & Lateral Movement verso OT**: abuso di relazioni di fiducia tra IT, IDMZ e workstation ingegneristiche.
2. **Inhibit Response Function**: soppressione o alterazione di allarmi HMI, funzioni di protezione o sistemi di sicurezza (SIS) per impedire l'intervento dell'operatore.
3. **Impair Process Control**: invio di comandi non autorizzati o alterazione della logica dei controller per portare il processo fisico fuori dai limiti operativi sicuri.

---

## 3. Casi Reali Fondamentali per l'Esame GIAC GRID

La comprensione storica degli incidenti ICS è centrale in SANS ICS515 / GIAC GRID perché mostra l'evoluzione delle capacità avversarie.

| Caso Storico | Anno | Settore / Target | Caratteristica Distintiva (Stage 2) | Lezione Difensiva Principale |
| :--- | :---: | :--- | :--- | :--- |
| **Stuxnet** | 2010 | Nucleare (centrifughe) | Modifica mirata della logica PLC con falsificazione simultanea della telemetria verso l'HMI ("man-in-the-middle" sul processo). | Air-gap non equivale a sicurezza; validare l'integrità della logica PLC rispetto ai backup offline. |
| **Ukraine 2015** | 2015 | Rete elettrica | Abuso di accessi remoti legittimi su HMI per aprire interruttori di sottostazione e ostacolare il ripristino. | MFA sull'accesso remoto, segmentazione rigorosa IDMZ, esercitazioni di operatività manuale. |
| **Industroyer / CrashOverride** | 2016 | Trasmissione elettrica | Framework modulare capace di parlare nativamente protocolli di sottostazione (IEC 104, IEC 61850, DNP3, OPC DA) senza bisogno di HMI. | Monitoraggio NSM dei protocolli industriali (Level 1–2) e rilevamento di master non autorizzati. |
| **TRITON / TRISIS** | 2017 | Petrolchimico (SIS) | Primo attacco mirato direttamente a un **Safety Instrumented System** (Triconex) per disabilitare le protezioni di sicurezza fisica. | Isolamento fisico/logico del SIS dal BPCS; selettore hardware del SIS mantenuto in modalità `RUN`. |
| **Pipedream / INCONTROLLER** | 2022 | Multi-settore (ICS generico) | Toolkit modulare riutilizzabile progettato per interagire con PLC e protocolli industriali diffusi (OPC UA, Modbus, CODESYS) in modo trasversale ai settori. | Difesa basata sui comportamenti di rete e sui controlli di integrità (non solo su firme note). |

### Confronto Concettuale: Attacco Opportunistico vs Attacco Mirato ICS
- **Attacco IT con ricaduta OT** (es. ransomware aziendale): si ferma tipicamente a Level 4/3, colpisce sistemi Windows generici, può indurre un fermo precauzionale per perdita di visibilità gestionale.
- **Attacco ICS Stage 2** (es. Industroyer, TRITON, Pipedream): comprende la semantica dei protocolli industriali o dei controller, punta a manipolare direttamente lo stato fisico o i sistemi di sicurezza.

---

## 4. Operationalizing Threat Intelligence (Dal CTI alla Difesa)

Per rendere utile la Threat Intelligence in un impianto, l'analista deve tradurla in **ipotesi di hunting** e **requisiti di visibilità**:

1. **Mappare i propri asset**: quali vendor (Siemens, Rockwell, Schneider, ABB) e protocolli (Modbus, DNP3, IEC 104, OPC UA) sono effettivamente presenti?
2. **Valutare i controlli preventivi e di rilevamento**: se un avversario abusasse di una EWS per inviare un nuovo progetto a un PLC, quali log o sensori NSM lo rileverebbero oggi?
3. **Prioritizzare i gap**: usare la CTI per giustificare l'inserimento di TAP passivi in Level 2/3 o la rimozione di percorsi diretti tra IT e SIS.

### Esempio Pratico: Verifica Rapida di Esposizione Architetturale
```bash
# Estrarre l'inventario degli host che comunicano su porte ICS standard da un PCAP di baseline
tshark -r plant_baseline.pcap -Y "tcp.port in {102,502,2404,20000,44818,4840}" \
  -T fields -e ip.src -e ip.dst -e tcp.dstport | sort | uniq -c | sort -rn
```
Questo inventario permette di verificare immediatamente se esistono host non autorizzati (es. provenienti da subnet IT) che parlano direttamente con i livelli bassi del Purdue Model.

> **Trappola d'esame**: La Threat Intelligence di maggior valore per un difensore OT non è una lunga lista di indirizzi IP o hash (facili da cambiare per l'avversario), ma la comprensione dei **comportamenti e delle capacità di Stage 2** rispetto ai propri processi critici.
