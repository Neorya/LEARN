# Dominio 4 — Incident Response and Recovery (14%)

Il Dominio 4 prepara il practitioner SSCP a gestire l'intero ciclo di vita degli incidenti di sicurezza, preservare le evidenze forensi e supportare efficacemente i piani di Business Continuity (BCP) e Disaster Recovery (DRP).

---

## 4.1 Ciclo di Vita dell'Incident Response (NIST SP 800-61 / PICERL)

Un **Evento** è qualsiasi occorrenza osservabile in un sistema; un **Incidente** è un evento avverso che viola o minaccia concretamente la Triade CIA o le policy di sicurezza.

| Fase | Attività Operative del Practitioner |
| :--- | :--- |
| **1. Preparation** | Definire IR Policy/Plan, formare il **CSIRT**, preparare *jump kit*, playbook, logging centralizzato, contatti legali/PR, esercitazioni |
| **2. Detection & Analysis** | Triage degli alert SIEM/EDR, correlazione log, validazione (scartare falsi positivi), classificazione gravità e apertura ticket |
| **3. Containment** | Isolamento rapido (quarantena EDR, VLAN di quarantena, blocco firewall/DNS, disabilitazione account) preservando le prove |
| **4. Eradication** | Rimozione completa di malware, backdoor, persistenza, account compromessi; patching della vulnerabilità sfruttata |
| **5. Recovery** | Ripristino da immagini/backup puliti e verificati, reset credenziali, rientro controllato in produzione con monitoraggio intensivo |
| **6. Post-Incident (Lessons Learned)** | Revisione formale senza caccia alle streghe (*blameless post-mortem*), aggiornamento playbook, regole SIEM e controlli preventivi |

### Ruoli nel Team di Incident Response
- **Incident Commander / Lead**: coordina strategia, decisioni e comunicazioni.
- **SOC Analysts / Technical Responders**: eseguono contenimento, analisi e remediation.
- **Forensic Specialist**: gestisce acquisizione prove e Chain of Custody.
- **Legal / Compliance / DPO**: gestisce obblighi di notifica (es. 72h GDPR), rapporti con autorità e *Legal Hold*.
- **HR & PR/Communications**: gestiscono casi di insider threat e comunicazioni esterne/interne (solo canali approvati!).

---

## 4.2 Digital Forensics e Gestione delle Prove

### Principi Forensi Fondamentali
- **Locard's Exchange Principle**: ogni contatto lascia una traccia.
- **Mai operare sugli originali**: lavorare sempre su una **copia bit-a-bit (forensic image)** acquisita tramite **hardware write blocker**.
- **Integrità crittografica**: calcolare subito l'hash (**SHA-256**) al momento dell'acquisizione e verificarlo prima e dopo ogni analisi.
- **Chain of Custody (Catena di Custodia)**: documentazione ininterrotta di *chi*, *cosa*, *quando*, *dove* e *perché* ha manipolato la prova, inclusi trasferimenti e custodia fisica sicura.

### Order of Volatility (RFC 3227)
Raccogliere sempre gli artefatti partendo dai **più volatili** verso i **meno volatili**:
1. Registri CPU e cache.
2. Tabella di routing, ARP cache, tabella dei processi, connessioni di rete attive e **memoria RAM**.
3. File system temporanei e file di swap.
4. Dati su dischi rigidi / SSD.
5. Log remoti e dati di monitoraggio SIEM.
6. Configurazione fisica e topologia di rete.
7. Archivi e backup offline.

---

## 4.3 Business Continuity Planning (BCP) e Disaster Recovery Planning (DRP)

- **BCP**: piano strategico per mantenere operative le funzioni di business critiche durante e dopo una grave interruzione.
- **DRP**: componente tecnica del BCP focalizzata sul ripristino dell'infrastruttura IT e dei dati dopo un disastro.
- **BIA (Business Impact Analysis)**: processo che identifica le funzioni critiche di business, le loro dipendenze, l'impatto finanziario/operativo del fermo e le metriche obiettivo.

### Metriche di Continuità e Ripristino (Formula Fondamentale!)

```
|<-------------------- MTD (Maximum Tolerable Downtime) -------------------->|
|<--------- RTO (Recovery Time Objective) --------->|<-- WRT (Work Rec.) -->|
[DISASTRO] ----------------------------------------> [IT Ripristinato] ----> [Business Operativo]
     ^
     |--- RPO (Recovery Point Objective): massima perdita dati tollerabile indietro nel tempo
```

- **MTD / MTPD**: tempo massimo di indisponibilità sopportabile prima di danni fatali all'azienda.
- **RTO**: tempo obiettivo per ripristinare i sistemi IT. Deve sempre valere: $\text{RTO} + \text{WRT} \le \text{MTD}$.
- **WRT (Work Recovery Time)**: tempo necessario dopo il ripristino tecnico per verificare i dati, reinserire transazioni perse e tornare a pieno regime operativo.
- **RPO**: massima quantità di dati (in tempo) che l'organizzazione può permettersi di perdere (es. RPO = 15 minuti richiede replica continua o snapshot ogni 15 minuti).

### Strategie di Backup e Recovery Sites
- **Backup**: *Full*, *Incremental* (veloce da fare, lento da ripristinare), *Differential* (compromesso ideale: serve ultimo Full + ultimo Differential), *Snapshot/Replication*. Regola **3-2-1** con copia offsite immutabile.
- **Recovery Sites**:
  - **Hot Site**: operativo in minuti/ore, dati sincronizzati, costo massimo.
  - **Warm Site**: hardware e rete pronti, dati da caricare da backup, costo medio.
  - **Cold Site**: solo edificio, energia e raffreddamento, costo minimo, settimane per l'avvio.
  - **Cloud DR (DRaaS)** & **Mobile Site**.

### Tipologie di Test BCP/DRP (dal meno al più invasivo)
1. **Checklist Review**: verifica individuale del piano cartaceo.
2. **Structured Walkthrough / Tabletop Exercise**: il team si riunisce e discute passo-passo la risposta a uno scenario simulato.
3. **Simulation Test**: esecuzione pratica di procedure di risposta senza failover reale della produzione.
4. **Parallel Test**: attivazione reale dei sistemi sul sito di DR in parallelo alla produzione (senza interrompere quest'ultima).
5. **Full Interruption Test**: spegnimento reale del sito primario e passaggio completo al sito di DR (massimo realismo, massimo rischio operativo).
