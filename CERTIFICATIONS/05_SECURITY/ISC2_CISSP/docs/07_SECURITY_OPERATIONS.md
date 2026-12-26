# Dominio 7 — Security Operations (13%)

Il Dominio 7 copre la conduzione quotidiana sicura dell'infrastruttura, le indagini e la Digital Forensics, il monitoraggio SIEM/SOAR, l'Incident Management (PICERL), la gestione di patching/configurazioni e il Disaster Recovery / Business Continuity Planning.

---

## 7.1 Indagini (Investigations) e Digital Forensics

### Tipologie di Indagini e Standard Probatori
1. **Administrative (Internal)**: violazioni di policy aziendali (es. AUP); standard di prova più basso, gestite da HR/Security.
2. **Criminal**: violazioni di legge penale; condotte dalle forze dell'ordine (*Law Enforcement*); standard altissimo (**Beyond a Reasonable Doubt**).
3. **Civil**: controversie contrattuali o risarcimento danni; standard **Preponderance of Evidence** (più probabile che no).
4. **Regulatory**: condotte da autorità (es. Garante Privacy/GDPR, autorità finanziarie).

### Digital Forensics, Ammissibilità delle Prove e Order of Volatility
Affinché una prova digitale sia ammissibile in tribunale deve essere **Rilevante, Autentica, Completa, Affidabile e Credibile**:
- **Chain of Custody**: registro cronologico ininterrotto di raccolta, conservazione, trasferimento e analisi, corredato da hash **SHA-256**.
- **Locard's Exchange Principle**: ogni contatto lascia una traccia.
- **Acquisizione Forense**: usare sempre **hardware write blocker**, lavorare esclusivamente su copie bit-a-bit verificate via hash, applicare **Legal Hold** per sospendere le policy di cancellazione automatica.
- **Order of Volatility (RFC 3227)**:
  1. Registri CPU e cache
  2. Tabella routing, ARP cache, processi attivi, connessioni di rete e **RAM**
  3. File temporanei e swap
  4. Dischi rigidi / SSD
  5. Log remoti e SIEM
  6. Configurazione fisica e topologia di rete
  7. Archivi e nastri di backup
- **e-Discovery**: processo legale di identificazione, preservazione, raccolta, revisione e produzione di dati elettronici (ESI) richiesti in un contenzioso.

---

## 7.2 Logging, Monitoring, Configuration & Patch Management

- **SIEM + SOAR + Threat Hunting**: raccolta centralizzata su storage **WORM immutabile**, sincronizzazione **NTP**, Syslog over TLS (6514), playbook SOAR per automatizzare il triage, **Threat Hunting** proattivo basato su ipotesi (MITRE ATT&CK) per scovare minacce sfuggite agli alert automatici.
- **Egress Monitoring & DLP**: monitorare il traffico in uscita per rilevare beaconing C2, DNS tunneling ed esfiltrazioni dati.
- **Configuration & Change Management**: prevenire *configuration drift* tramite baseline, IaC, **CAB**, test in staging, maintenance window e rollback plan.
- **Patch Management**: inventario $\rightarrow$ valutazione rischio/CVSS/EPSS $\rightarrow$ test in staging $\rightarrow$ rollout graduale $\rightarrow$ verifica. Se una patch non è applicabile, applicare un **Compensating Control** (es. virtual patching WAF, microsegmentazione).
- **Need-to-Know, Least Privilege, Separation of Duties, Job Rotation, Mandatory Vacation** e gestione sicura degli account privilegiati.

---

## 7.3 Incident Management (PICERL — NIST SP 800-61)

1. **Preparation**: policy, IR Plan, CSIRT, playbook, jump bag, formazione, contratti di retainer forense, linee di comunicazione fuori banda (*out-of-band*).
2. **Detection & Analysis**: triage alert, validazione incidente, determinazione gravità e impatto business.
3. **Containment**: limitare immediatamente il danno (isolamento EDR/VLAN, revoca token/account, blocco C2) senza distruggere le prove volatili.
4. **Eradication**: eliminare malware, backdoor, persistenza e chiudere la causa radice (*root cause*).
5. **Recovery**: ripristinare sistemi puliti da backup verificati, ruotare credenziali, monitorare intensivamente al rientro.
6. **Lessons Learned (Post-Incident)**: riunione post-mortem formale per aggiornare controlli, policy e playbook.

> **Mentalità CISSP sull'Incident Response**: Se un incidente coinvolge dati personali (GDPR) o potenziali reati, coinvolgere immediatamente **Legal / DPO / Senior Management** prima di comunicare all'esterno o contattare le forze dell'ordine!

---

## 7.4 Business Continuity (BCP) e Disaster Recovery (DRP)

### Priorità Assoluta
In qualsiasi disastro (incendio, terremoto, attacco terroristico, incidente chimico), la **priorità numero uno è SEMPRE la sicurezza della vita umana (Life Safety)** — mai i server o i dati!

### Metriche BIA / DRP Fondamentali
- **MTD / MTPD (Maximum Tolerable Downtime)**: durata massima di interruzione sostenibile dal business.
- **RTO (Recovery Time Objective)**: tempo target di ripristino tecnico IT.
- **WRT (Work Recovery Time)**: tempo post-ripristino IT per verificare dati e riprendere il business.
  $$\text{RTO} + \text{WRT} \le \text{MTD}$$
- **RPO (Recovery Point Objective)**: massima perdita di dati accettabile (espressa in tempo).
- **MTBF** (affidabilità media tra guasti) e **MTTR** (tempo medio di riparazione).

### Siti di Ripristino e Strategie di Backup
- **Hot Site**: pronto in minuti/ore, dati sincronizzati (costo massimo).
- **Warm Site**: hardware e rete pronti, dati da ripristinare da backup (costo medio).
- **Cold Site**: solo spazio fisico con energia e HVAC (costo minimo, settimane).
- **Reciprocal Agreement (Mutual Aid)**: accordo tra due aziende simili per ospitarsi a vicenda (economico ma rischioso: difficile da testare, problemi di capacità/riservatezza).
- **Backup**: **3-2-1** con copia offsite **immutabile / air-gapped**; *Full*, *Incremental*, *Differential*, *Electronic Vaulting* (batch remoto), *Remote Journaling* (invio continuo transaction log), *Database Shadowing* (replica sincrona in tempo reale).

### Tipologie di Test DRP (in ordine crescente di realismo e rischio)
1. **Read-Through / Checklist Review**
2. **Walkthrough / Tabletop Exercise**
3. **Simulation Test**
4. **Parallel Test** (attiva il sito DR senza spegnere la produzione)
5. **Full Interruption Test** (spegne realmente il sito primario — massima verifica, massimo rischio)

### Confronto Strategie di Backup e Tempi di Ripristino
| Strategia | Cosa Copia | Velocità Backup | Velocità Ripristino | Bit di Archivio |
| :--- | :--- | :---: | :---: | :---: |
| **Full** | Tutti i dati selezionati | Lenta | **Veloce** (1 solo set) | Azzerato (`0`) |
| **Incremental** | Solo file modificati dall'**ultimo backup qualsiasi** | **Velocissima** | Lenta (Full + tutti gli incrementali in ordine) | Azzerato (`0`) |
| **Differential** | Tutti i file modificati dall'**ultimo backup Full** | Media | Media (Full + ultimo differenziale) | **NON azzerato** |

> **Approfondimento tecnico**: per playbook operativi passo-passo (PICERL, forensics CLI `dd`/`sha256sum`/`auditctl`, regole `auditd` immutabili e trappole CAT) vedi [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).
