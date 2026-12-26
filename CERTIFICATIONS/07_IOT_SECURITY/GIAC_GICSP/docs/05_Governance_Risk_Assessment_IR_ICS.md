# Modulo 05 — Governance, Risk Assessment ICS & Incident Response Base

Questo modulo copre la governance integrata IT/OT, le metodologie di valutazione del rischio cyber-fisico (**PHA / HAZOP / Cyber-PHA**), la gestione dei **backup offline** delle configurazioni di impianto, la **Supply Chain Security OT** e i fondamenti di **Incident Response in ambiente ICS**.

---

## 1. Governance OT/IT e Gestione del Cambiamento

Una governance ICS efficace richiede un comitato congiunto tra **Ingegneria di Processo / Operations** (che conosce il processo fisico e la sicurezza funzionale) e **Cybersecurity / IT** (che conosce le minacce e i controlli).

### Pilastri della Governance ICS
- **Ruoli e Responsabilità (RACI)**: chi ha l'autorità di fermare l'impianto in caso di incidente cyber? **Sempre il Plant Manager / Responsabile di Operazione**, mai unilateralmente il SOC IT.
- **Change Management (Gestione delle Modifiche — MOC, Management of Change)**: ogni modifica a logica PLC, configurazione firewall, versione HMI o firmware richiede approvazione formale, valutazione d'impatto su Safety/Security, piano di rollback e documentazione aggiornata.
- **Asset Management & Configuration Baseline**: mantenere una *Golden Baseline* verificata di hardware, software, firmware, regole firewall e topologia di rete (requisito chiave di IEC 62443 e NERC CIP-010).

---

## 2. Risk Assessment Cyber-Fisico: PHA, HAZOP e Cyber-PHA

A differenza del risk assessment IT (che valuta principalmente perdita di dati o downtime applicativo), il risk assessment ICS parte dalle **conseguenze fisiche catastrofiche** (esplosioni, rilasci tossici, blackout, danneggiamento macchinari).

### 2.1 Metodologie di Analisi del Rischio di Processo
- **PHA (Process Hazard Analysis)**: metodologia ingegneristica sistematica per identificare pericoli fisici, scenari incidentali e barriere di protezione esistenti (es. valvole di sfogo meccaniche, SIS).
- **HAZOP (Hazard and Operability Study)**: tecnica strutturata basata su **parole guida (Guide Words)** applicate ai parametri di processo (es. *More Pressure*, *No Flow*, *Reverse Flow*, *High Temperature*) per identificare deviazioni pericolose.
- **Cyber-PHA (Consequence-Driven Cyber-Informed Engineering / CCE)**: estende PHA/HAZOP chiedendosi: *"Quale evento cyber intenzionale potrebbe causare questa specifica deviazione fisica (es. sovrappressione), e quali barriere fisiche/meccaniche indipendenti (es. disco di rottura, valvola meccanica di sicurezza) impedirebbero la catastrofe anche se il PLC fosse compromesso?"*
- **LOPA (Layer of Protection Analysis)**: metodo semi-quantitativo per valutare se gli strati di protezione indipendenti (**IPL — Independent Protection Layers**) sono sufficienti a ridurre il rischio a un livello accettabile.

```text
Strati di Protezione (IPL) in un Impianto Industriale:
  1. Design intrinsecamente sicuro (chimica/meccanica del processo)
  2. Controllo di processo base (BPCS: PLC/DCS) + Controlli Cyber
  3. Allarmi critici e intervento manuale operatore
  4. Sistema Strumentato di Sicurezza (SIS — indipendente dal BPCS)
  5. Barriere fisiche passive (valvole meccaniche di sfogo, vasche di contenimento)
  6. Piano di emergenza di impianto e comunità
```

> **Trappola d'esame**: Un attaccante compromette il BPCS (PLC) e tenta di causare una sovrappressione in un serbatoio. La protezione ultima più affidabile contro un attacco cyber sofisticato è una **barriera fisica meccanica non connessa in rete** (es. valvola di sicurezza meccanica a molla / disco di rottura) insieme a un **SIS fisicamente segregato**.

---

## 3. Backup Offline e Disaster Recovery per Configurazioni ICS

In caso di ransomware su Livello 3 o corruzione di un PLC, la capacità di ripristinare rapidamente l'impianto dipende da **backup completi, offline e testati**.

### Cosa includere nel Backup ICS
1. **Progetti e Logica PLC/RTU**: file sorgenti (con commenti e simboli, non solo upload binario compilato), configurazione I/O, tabelle di configurazione rete.
2. **Immagini Complete (Bare-Metal / Golden Images)**: di HMI, EWS, server SCADA e Historian.
3. **Configurazioni di Rete**: backup di firewall industriali, switch gestiti (VLAN, ACL), router e jump host.
4. **Firmware Verificati**: archivio offline delle versioni firmware certificate per ogni modello di PLC/RTU.

### Regola 3-2-1-1 Adattata all'OT
- **3** copie dei dati critici.
- **2** supporti differenti.
- **1** copia off-site / sicura.
- **1** copia **offline / air-gapped (immutabile)**, scollegata dalla rete e protetta fisicamente in cassaforte ignifuga, con **verifica periodica dell'integrità (`sha256sum`)** e test di ripristino su hardware di laboratorio.

```bash
# Esempio: creazione archivio di configurazione e generazione manifesto SHA-256 verificabile
tar -czf /backup/ot_offline/PLC_LINE01_2026-12-03.tar.gz /opt/ics/projects/line01/
sha256sum /backup/ot_offline/PLC_LINE01_2026-12-03.tar.gz > /backup/ot_offline/PLC_LINE01_2026-12-03.sha256

# Verifica integrità prima di un ripristino in laboratorio o produzione
sha256sum -c /backup/ot_offline/PLC_LINE01_2026-12-03.sha256
```

---

## 4. Sicurezza della Supply Chain OT

Gli attacchi alla supply chain colpiscono il software SCADA, gli aggiornamenti firmware o i componenti hardware prima che arrivino nell'impianto (cfr. **NERC CIP-013** e **IEC 62443-4-1**).

### Controlli Fondamentali Supply Chain OT
- **SBOM (Software Bill of Materials)**: richiedere ai vendor l'elenco dei componenti software/librerie open-source inclusi nei prodotti OT per reagire rapidamente a vulnerabilità note.
- **Verifica Integrità e Provenienza**: verificare firme digitali e checksum crittografici (SHA-256) di ogni pacchetto software e firmware tramite canali out-of-band prima di importarlo nella rete OT.
- **Valutazione di Sicurezza del Vendor**: verificare la certificazione **IEC 62443-4-1** (Secure Product Development Lifecycle) e le politiche di gestione vulnerabilità (PSIRT / Coordinated Vulnerability Disclosure).
- **Quarantena e Staging**: non installare mai un nuovo PLC o aggiornamento direttamente in produzione senza prima ispezionarlo e testarlo in un banco di prova isolato (FAT — *Factory Acceptance Test* / SAT — *Site Acceptance Test*).

---

## 5. Incident Response (IR) Base in Ambiente ICS

La risposta agli incidenti in OT adatta il ciclo classico (**Preparation, Identification, Containment, Eradication, Recovery, Lessons Learned**) ai vincoli fisici dell'impianto.

### Differenze Chiave tra IR IT e IR OT

| Fase IR | Approccio IT Standard | Approccio OT / ICS |
| :--- | :--- | :--- |
| **Preparation** | Playbook SOC, EDR, log centralizzati | **Playbook congiunti IT + Operations**, diagrammi fisici/rete aggiornati, **modalità di esercizio manuale (Island Mode)**, backup offline |
| **Identification** | Alert EDR/SIEM, analisi endpoint | Correlazione tra **alert IDS passivo** e **anomalie fisiche di processo** (allarmi HMI, scostamenti Historian). Attenzione: un'anomalia può essere un guasto meccanico, non un attacco! |
| **Containment** | Isolare subito l'host / spegnere il server | **MAI spegnere o isolare ciecamente un PLC/HMI in esercizio** senza valutazione con gli ingegneri di processo! Preferire l'**isolamento della IDMZ** (tagliare il ponte IT <-> OT) mantenendo l'impianto in sicurezza |
| **Evidence Collection** | Acquisizione disco/RAM immediata | Priorità a log passivi, PCAP da TAP, log Historian e firewall; l'acquisizione su PLC vivi può causare crash o watchdog trip |
| **Recovery** | Re-imaging rapido da rete | Ripristino controllato da **backup offline verificati**, validazione integrità logica PLC (confronto offline/online), riavvio graduale coordinato con Operations |

### Concetti Chiave di Incident Response OT per l'Esame
- **Island Mode (Funzionamento ad Isola)**: capacità di disconnettere completamente la rete OT dalla rete IT (chiudendo la IDMZ) permettendo all'impianto di continuare a operare in sicurezza senza dipendenze da servizi corporate (AD aziendale, ERP, licenze cloud).
- **Tabletop Exercises (Simulazioni da Tavolo)**: esercitazioni periodiche congiunte tra team Cybersecurity, IT, Ingegneri di Automazione, Operatori di Sala Controllo e Sicurezza Fisica per testare i playbook senza rischi per la produzione.
- **Perdita di Visibilità vs Perdita di Controllo**:
  - *Loss of View*: gli operatori non vedono più lo stato reale sull'HMI (ma il PLC potrebbe ancora controllare il processo).
  - *Loss of Control*: gli operatori non riescono più a inviare comandi o il processo non risponde come atteso (situazione ad altissima criticità che può richiedere arresto sicuro tramite SIS o manovra manuale locale).

> **Trappola d'esame**: Durante un sospetto attacco ransomware scoperto sui server IT di Livello 4, qual è la prima azione di contenimento consigliata a protezione dell'impianto OT? **Isolare l'impianto a livello di IDMZ (Livello 3.5)** bloccando i flussi tra Livello 4 e Livello 3 (passaggio in *Island Mode*), verificando che non vi siano compromissioni nei server di Livello 3. **Non** spegnere i PLC di Livello 1!
