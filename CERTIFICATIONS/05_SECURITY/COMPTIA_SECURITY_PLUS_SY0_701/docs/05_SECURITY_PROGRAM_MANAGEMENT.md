# Dominio 5 — Security Program Management and Oversight (20%)

Il Dominio 5 collega la tecnica al business: governance, gestione del rischio, terze parti, conformità normativa, audit, penetration testing e cultura della sicurezza.

---

## 5.1 Governance della Sicurezza

### Gerarchia Documentale

| Documento | Obbligatorietà | Scopo ed Esempi |
| :--- | :---: | :--- |
| **Policy** | **Obbligatoria** | Dichiarazione di alto livello del management ("Cosa" fare e "Perché"): *AUP (Acceptable Use Policy)*, *Information Security Policy*, *Password Policy*, *BYOD Policy* |
| **Standard** | **Obbligatorio** | Requisiti specifici e misurabili per attuare una policy ("Come" in termini di tecnologia/parametri): "Tutte le password >= 14 caratteri", "Cifratura AES-256" |
| **Procedure (SOP)** | **Obbligatoria** | Istruzioni passo-passo dettagliate per eseguire un'attività operativa (es. procedura di onboarding o ripristino backup) |
| **Guideline** | **Raccomandata** | Consigli flessibili e best practice quando non esiste uno standard rigido |

### Ruoli e Responsabilità nella Governance
- **Board of Directors / Senior Management**: responsabilità ultima (*accountability*) per la sicurezza e l'approvazione del budget e del *Risk Appetite*.
- **CISO (Chief Information Security Officer)**: guida la strategia e il programma di sicurezza.
- **Data Owner**: dirigente/business owner responsabile della classificazione dei dati e della definizione di chi può accedervi.
- **Data Custodian**: team IT/DBA che implementa tecnicamente i controlli, i backup e la protezione decisi dal Data Owner.
- **Data Controller vs Data Processor (GDPR)**: il *Controller* determina finalità e mezzi del trattamento; il *Processor* (es. provider cloud o payroll) tratta i dati per conto del Controller.
- **DPO (Data Protection Officer)**: supervisiona la conformità privacy/GDPR in modo indipendente.
- **Steering Committee / Security Committee**: comitato interfunzionale che allinea le iniziative di sicurezza agli obiettivi di business.

---

## 5.2 Processo di Risk Management

### Fasi della Gestione del Rischio
1. **Risk Identification**: individuare asset, minacce (*threats*), vulnerabilità e impatti.
2. **Risk Assessment**: stimare probabilità e impatto (*Qualitative* vs *Quantitative*).
3. **Risk Analysis & Risk Register**: documentare ogni rischio nel **Risk Register** (descrizione, proprietario, probabilità, impatto, punteggio, piano di trattamento, stato).
4. **Risk Tolerance & Risk Appetite**:
   - **Risk Appetite**: livello complessivo di rischio che l'organizzazione è disposta ad accettare per perseguire i propri obiettivi strategici.
   - **Risk Tolerance**: variazione accettabile rispetto al risk appetite per uno specifico obiettivo/sistema.

### Valutazione Qualitativa vs Quantitativa

- **Qualitativa**: usa giudizi descrittivi (Alto/Medio/Basso, matrice 5x5) basati su esperienza ed esperti (es. metodo Delphi). Rapida, soggettiva.
- **Quantitativa**: assegna valori monetari precisi tramite formule standard:

$$\text{SLE} = \text{AV} \times \text{EF}$$
$$\text{ALE} = \text{SLE} \times \text{ARO}$$
$$\text{Valore della Contromisura} = \text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}} - \text{ACS}$$

Dove:
- **AV (Asset Value)**: valore monetario dell'asset (es. €200.000).
- **EF (Exposure Factor)**: percentuale di perdita subita in un singolo evento (es. 40% = 0.40).
- **SLE (Single Loss Expectancy)**: perdita stimata per un singolo incidente (€200.000 × 0.40 = €80.000).
- **ARO (Annualized Rate of Occurrence)**: frequenza annua attesa (es. 1 volta ogni 4 anni = 0.25).
- **ALE (Annualized Loss Expectancy)**: perdita annua attesa (€80.000 × 0.25 = €20.000/anno).
- **ACS (Annualized Cost of Safeguard)**: costo annuo della contromisura. Se il controllo costa meno della riduzione dell'ALE, è economicamente giustificato!

### Strategie di Trattamento del Rischio
1. **Mitigate (Reduce)**: implementare controlli tecnici/organizzativi per ridurre probabilità o impatto.
2. **Transfer (Share)**: trasferire l'impatto finanziario a terzi (es. **Cyber Insurance**, outsourcing con penali SLA). *Nota: la responsabilità legale/reputazionale non si trasferisce mai completamente!*
3. **Avoid**: eliminare completamente l'attività o il sistema rischioso.
4. **Accept**: accettare formalmente il rischio residuo quando il costo della mitigazione supera il danno potenziale (richiede approvazione formale del management).

> **Rischio Inerente vs Rischio Residuo**: il rischio **inerente** è il rischio prima dei controlli; il rischio **residuo** è ciò che rimane dopo l'applicazione dei controlli.

### Business Impact Analysis (BIA) e Metriche di Continuità
- **MTD / MTPD (Maximum Tolerable Downtime)**: tempo massimo di fermo sopportabile prima di danni irreversibili al business.
- **RTO (Recovery Time Objective)**: tempo target entro cui ripristinare il sistema ($\text{RTO} \le \text{MTD}$).
- **RPO (Recovery Point Objective)**: massima perdita di dati tollerabile espressa in tempo (determina la frequenza dei backup; es. RPO = 1 ora -> backup/replica ogni ora).
- **MTBF (Mean Time Between Failures)**: tempo medio tra due guasti (misura l'affidabilità).
- **MTTR (Mean Time To Repair)**: tempo medio necessario per riparare un sistema guasto.

---

## 5.3 Gestione del Rischio Terze Parti (Third-Party & Supply Chain)

### Valutazione dei Fornitori
- **Vendor Assessment**: penetration test report, certificazioni indipendenti (**SOC 2 Type 2**, **ISO 27001**), **Right-to-Audit Clause**, questionari di sicurezza (SIG, CAIQ), monitoraggio continuo e verifica di **due diligence**.

### Accordi Legali e Contrattuali Fondamentali

| Accordo | Sigla | Scopo Principale |
| :--- | :---: | :--- |
| **Service Level Agreement** | **SLA** | Definisce metriche misurabili di servizio (uptime 99.95%, tempi di risposta) e penali |
| **Memorandum of Understanding** | **MOU** | Accordo informale di intenti e obiettivi comuni tra due parti (generalmente non vincolante) |
| **Memorandum of Agreement** | **MOA** | Più formale del MOU; definisce ruoli e impegni operativi specifici tra partner |
| **Master Service Agreement** | **MSA** | Contratto quadro di lungo termine che stabilisce termini legali generali per progetti futuri |
| **Statement of Work** | **SOW** | Allegato operativo (spesso sotto MSA) che descrive deliverable, tempistiche e costi di un singolo progetto |
| **Non-Disclosure Agreement** | **NDA** | Accordo di riservatezza che vieta la divulgazione di informazioni confidenziali |
| **Business Partnership Agreement** | **BPA** | Definisce quote, profitti, responsabilità e governance di una partnership commerciale |
| **Interconnection Security Agreement** | **ISA** | Specifica requisiti tecnici e di sicurezza per collegare direttamente due reti aziendali |

---

## 5.4 Compliance, Privacy e Framework

- **GDPR (General Data Protection Regulation)**: normativa UE sulla protezione dei dati personali. Principi: liceità, minimizzazione, consenso esplicito, diritto all'oblio (*Right to be Forgotten*), portabilità, notifica data breach all'autorità entro **72 ore**, sanzioni fino a €20M o 4% del fatturato globale.
- **PCI-DSS**: standard di sicurezza dell'industria delle carte di pagamento per chi archivia, elabora o trasmette dati di carte (obbligo contrattuale, non legge statale).
- **HIPAA**: normativa USA per la tutela dei dati sanitari (**PHI**).
- **ISO/IEC 27001**: standard internazionale certificabile per implementare un **ISMS** (*Information Security Management System*).
- **NIST CSF (Cybersecurity Framework 2.0)**: 6 funzioni chiave — **Govern, Identify, Protect, Detect, Respond, Recover**.
- **Conseguenze della Non-Conformità**: multe e sanzioni legali, perdita di licenze/certificazioni, danno reputazionale, perdita di fiducia dei clienti, clausole penali contrattuali.

---

## 5.5 Audit, Valutazioni e Penetration Testing

### Tipologie di Audit e Attestazioni
- **Internal Audit**: svolto da personale interno per verificare aderenza a policy interne (minore indipendenza).
- **External / Third-Party Audit**: svolto da revisori indipendenti per certificazioni (ISO 27001, SOC 2) o obblighi normativi.
- **Attestation**: dichiarazione formale basata su prove che un'organizzazione soddisfa determinati criteri di sicurezza.

### Penetration Testing
- **Known Environment (White/Crystal Box)**: il tester ha piena conoscenza di codice, architettura e credenziali.
- **Partially Known Environment (Gray Box)**: conoscenza parziale (simula un insider o un attaccante con accesso iniziale).
- **Unknown Environment (Black Box)**: nessuna informazione preventiva (simula un attaccante esterno puro).
- **Rules of Engagement (RoE)**: documento contrattuale vincolante che definisce *scope*, IP/sistemi autorizzati, orari, tecniche vietate (es. no DoS) e contatti di emergenza.
- **Reconnaissance**: *Passive* (OSINT, DNS pubblico, LinkedIn senza toccare i sistemi target) vs *Active* (port scanning, banner grabbing).
- **Red Team** (attacco simulato), **Blue Team** (difesa SOC), **Purple Team** (collaborazione attiva tra Red e Blue per migliorare le difese).

---

## 5.6 Security Awareness e Cultura della Sicurezza

- **Phishing Campaigns**: simulazioni periodiche di phishing per misurare il *click rate* e il *reporting rate*, seguite da micro-formazione mirata (*just-in-time training*).
- **User Guidance & Training**: onboarding iniziale, formazione annuale obbligatoria, training specifico per ruolo (es. secure coding per sviluppatori, BEC training per il reparto Finance/HR).
- **Riconoscimento Anomalie**: educare gli utenti a segnalare prontamente email sospette, dispositivi sconosciuti, richieste anomale di bonifico e accessi fisici non autorizzati.
- **Metriche di Efficacia**: tasso di completamento corsi, riduzione clic su phishing simulato, aumento segnalazioni al SOC, riduzione incidenti causati da errore umano.
