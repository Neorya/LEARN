# Dominio 4 — Incident Management (30%)

Il Dominio 4 vale il **30% dell'esame CISM (circa 45 domande su 150)**. Non si concentra sull'analisi malware di basso livello, ma sulla **capacità manageriale di preparare l'organizzazione, rilevare e contenere gli incidenti, garantire la continuità operativa (BCP/DRP) e apprendere dagli eventi**.

---

## 1. Event vs Incident & Incident Management Lifecycle

- **Event**: qualsiasi occorrenza osservabile in un sistema o rete (es. un login fallito, un pacchetto bloccato dal firewall).
- **Adverse Event / Security Event**: evento con potenziale conseguenza negativa.
- **Incident**: evento (o serie di eventi) che **compromette realmente o minaccia in modo imminente** la *Confidentiality, Integrity o Availability* (CIA) delle risorse o viola le policy di sicurezza.

### Ciclo di Vita dell'Incident Response (ISACA / NIST SP 800-61)

```
+-------------------+     +-------------------+     +-------------------+
|  1. PREPARATION   | --> |   2. DETECTION    | --> |  3. CONTAINMENT   |
|  Policy, IRP,     |     |   & ANALYSIS      |     |  Isolamento       |
|  CSIRT, Tools     |     |  Triage, Classify |     |  (Short/Long term)|
+-------------------+     +-------------------+     +---------+---------+
          ^                                                   |
          |                                                   v
+-------------------+     +-------------------+     +-------------------+
| 6. POST-INCIDENT  | <-- |    5. RECOVERY    | <-- |  4. ERADICATION   |
|  Lessons Learned  |     |  Restore, Verify  |     |  Root Cause Fix,  |
|  Update IRP/Risk  |     |  Monitor Closely  |     |  Remove Malware   |
+-------------------+     +-------------------+     +-------------------+
```

> **Trappola d'esame**: Qual è la fase **PIÙ critica** (e più trascurata) dell'Incident Management?
> - Per il successo complessivo: **Preparation** (senza preparazione, piano, ruoli e escalation, la risposta fallisce).
> - Dopo un incidente attivo: **Containment** viene *prima* di Eradication (ferma l'emorragia prima di operare), ma **prima** di spegnere un server infetto valuta sempre la preservazione delle prove volatili (RAM) se c'è potenziale azione legale!
> - Per il miglioramento continuo: **Post-Incident Review (Lessons Learned)**, che alimenta il Risk Register e aggiorna l'IRP.

---

## 2. Business Impact Analysis (BIA) & Metriche di Continuità

La **BIA (Business Impact Analysis)** è il fondamento di BCP e DRP: identifica i **processi di business critici**, le loro dipendenze (IT, persone, fornitori) e l'impatto finanziario/operativo del downtime nel tempo.

### Relazione Fondamentale tra MTD, RTO, WRT e RPO (Diagramma ASCII)

```
  Ultimo Backup          INCIDENTE!        Sistemi IT        Processi Business
    Valido                 (T0)            Ripristinati         Operativi
      |                     |                   |                   |
      |<------- RPO ------->|<------ RTO ------>|<------ WRT ------>|
      |   (Perdita dati     |  (Ripristino      |  (Verifica dati,  |
      |    accettabile)     |   infrastruttura) |   test business)  |
      |                     |<============= MTD / MTPD ============>|
      |                     |     (Tempo massimo tollerabile        |
      |                     |      prima di danno irreparabile)     |
```

### Formula e Definizioni Essenziali

$$
\text{RTO} + \text{WRT} \le \text{MTD (o MTPD)}
$$

| Acronimo | Nome Completo | Significato Manageriale |
| :--- | :--- | :--- |
| **MTD / MTPD** | *Maximum Tolerable Downtime / Period of Disruption* | Tempo massimo in cui un processo critico può restare fermo prima di causare danni inaccettabili o mettere a rischio la sopravvivenza aziendale. |
| **RTO** | *Recovery Time Objective* | Tempo target entro cui i **sistemi IT / applicazioni** devono essere ripristinati dopo un disastro. |
| **WRT** | *Work Recovery Time* | Tempo necessario dopo il ripristino IT per **verificare l'integrità dei dati**, reinserire transazioni perse e tornare operativi. |
| **RPO** | *Recovery Point Objective* | Quantità massima di **perdita dati accettabile**, espressa in tempo (determina la frequenza dei backup/repliche: RPO = 15 min $\rightarrow$ replica ogni 15 min). |
| **SDO / MOR** | *Service Delivery Objective / Minimum Operating Requirements* | Livello minimo di servizio accettabile durante la fase di continuità in modalità degradata. |

> **Trappola d'esame**: **Chi definisce RTO, RPO e MTD?** I **Business Process Owners** (durante la BIA), approvati dal Senior Management — **MAI l'IT o il CISO da soli!** L'IT ha il compito di progettare l'architettura tecnica (es. Warm Site vs Hot Site, replica sincrona vs asincrona) per soddisfare i target richiesti dal business e comunicarne i costi.

---

## 3. IRP vs BCP vs DRP — Quando usare cosa

| Piano | Scopo Principale | Trigger Tipico | Relazione Gerarchica |
| :--- | :--- | :--- | :--- |
| **IRP** *(Incident Response Plan)* | Gestire eventi di sicurezza (rilevamento, contenimento, eradicazione, escalation) | Ransomware, data breach, intrusione, phishing massivo | Può attivare il BCP/DRP se l'incidente supera una soglia di gravità |
| **BCP** *(Business Continuity Plan)* | Mantenere operativi i **processi critici di business** durante e dopo una grave interruzione | Incendio sede, pandemia, blackout prolungato, ransomware su ERP | Piano ombrello strategico (include persone, sedi, fornitori, comunicazioni) |
| **DRP** *(Disaster Recovery Plan)* | Ripristinare l'**infrastruttura IT, dati e applicazioni** entro RTO/RPO | Guasto datacenter, corruzione database, distruzione server | **Sottoinsieme tecnico** del BCP focalizzato sui sistemi IT |

### Siti di Ripristino (Recovery Sites) — Trade-off Costo vs RTO

| Tipo di Sito | Stato | RTO Tipico | Costo | Quando sceglierlo |
| :--- | :--- | :--- | :---: | :--- |
| **Cold Site** | Solo locale, elettricità, HVAC (nessun hardware) | Settimane | Basso | Processi non critici con MTD molto alto |
| **Warm Site** | Hardware/rete presenti, mancano dati aggiornati/config | Giorni (24–72h) | Medio | Buon compromesso costo/velocità per sistemi importanti |
| **Hot Site** | Infrastruttura completa e replica dati quasi real-time | Ore (o minuti) | Molto Alto | Processi mission-critical (pagamenti, ospedali, trading) |
| **Cloud DR (DRaaS)** | Infrastruttura *pilot light* o *warm standby* scalabile on-demand | Minuti–Ore | Variabile (OpEx) | Alta flessibilità e scalabilità senza CapEx fisso |
| **Reciprocal Agreement** | Accordo tra due aziende per ospitarsi a vicenda | Variabile | Bassissimo | **Sconsigliato** da ISACA (rischio capacità insufficiente, sicurezza/privacy, disastri regionali simultanei) |

---

## 4. Tipologie di Test di BCP / DRP / IRP (Ordine di Complessità)

Un piano non testato è un piano che fallirà durante un disastro reale. ISACA classifica i test dal meno al più invasivo:

| # | Tipo di Test | Descrizione | Rischio Operativo |
| :-: | :--- | :--- | :---: |
| **1** | **Checklist Review** | Distribuzione del piano ai responsabili per verificare contatti, ruoli e completezza | Nullo |
| **2** | **Structured Walkthrough** | Riunione in cui il team legge passo-passo il piano per individuare lacune logiche | Nullo |
| **3** | **Tabletop / Simulation** | Simulazione guidata di uno scenario realistico (es. ransomware) in sala riunioni; testa decisioni e escalation | Nullo |
| **4** | **Parallel Test** | Attivazione reale del sito di DR e test dei sistemi in parallelo **senza spegnere la produzione** | Basso |
| **5** | **Full Interruption Test** | Spegnimento effettivo della produzione e failover completo sul sito di DR | **Molto Alto** |

> **Trappola d'esame**: **Qual è il test PIÙ efficace e sicuro per validare tecnicamente un DRP senza rischiare un'interruzione della produzione?** Il **Parallel Test**! Il *Full Interruption Test* è il più realistico, ma comporta il rischio maggiore di causare un vero disservizio (*self-inflicted outage*) e richiede esplicita approvazione del Senior Management.

---

## 5. Comunicazione di Crisi & Forensics Readiness

### Comunicazione durante un Incidente
- Definire **in anticipo** chi è autorizzato a parlare con: Board, dipendenti, clienti, media/PR, autorità garanti (es. Garante Privacy entro **72 ore** per GDPR) e forze dell'ordine (*Law Enforcement*).
- **Mai improvvisare comunicazioni esterne**: ogni dichiarazione esterna deve essere approvata da **Legal Counsel** e **PR/Executive Management**.
- Prevedere **canali di comunicazione Out-of-Band (OOB)** (es. telefonia satellitare, app cifrate separate) nel caso l'email aziendale o Active Directory siano compromessi.

### Forensics Readiness & Chain of Custody
Se un incidente potrebbe portare a procedimenti legali o disciplinari, l'integrità delle prove digitali è fondamentale:
1. **Order of Volatility (RFC 3227)**: acquisire prima i dati più volatili (Registri CPU/Cache $\rightarrow$ **RAM** $\rightarrow$ stato rete/processi $\rightarrow$ **Disco** $\rightarrow$ log remoti $\rightarrow$ backup/archivi).
2. **Bit-stream Image & Hash Crittografico**: lavorare sempre su una copia forense (mai sull'originale) e calcolare immediatamente hash `SHA-256` per provarne l'integrità.
3. **Chain of Custody**: registro cronologico firmato che documenta *chi* ha raccolto la prova, *quando*, *dove*, *come* è stata conservata e *chiunque* l'abbia manipolata.

### Comandi Reali di Acquisizione e Integrità Evidenze (Linux CLI)

```bash
# 1. Acquisizione immagine forense bit-a-bit (esempio su file/device di test)
dd if=/dev/sdb1 of=/mnt/forensics/case2026_01.img bs=4M conv=noerror,sync status=progress

# 2. Calcolo immediato hash SHA-256 per Chain of Custody
sha256sum /mnt/forensics/case2026_01.img > /mnt/forensics/case2026_01.img.sha256

# 3. Verifica integrità prima dell'analisi su copia di lavoro
sha256sum -c /mnt/forensics/case2026_01.img.sha256
```

---

## 6. Scenario Reale d'Esame (Dominio 4)

**Scenario**: Il SOC rileva che un server applicativo critico sta comunicando con un indirizzo IP esterno sospetto e teme un'esfiltrazione di dati clienti. Un analista propone di spegnere immediatamente il server per fermare l'attacco. Cosa deve fare **PRIMA** l'Information Security Manager?

**Analisi ISACA**:
- Seguire l'**Incident Response Plan (IRP)**: **validare e contenere** isolando il server a livello di rete (es. quarantena VLAN / blocco egress) **senza spegnerlo bruscamente**, così da preservare le prove volatili in RAM per l'analisi forense e valutare l'impatto di business prima di qualsiasi azione distruttiva.
- Attivare l'escalation prevista (CSIRT, Business Owner, Legal se confermato data breach).
