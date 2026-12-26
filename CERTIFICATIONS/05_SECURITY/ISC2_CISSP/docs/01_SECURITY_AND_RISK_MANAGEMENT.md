# Dominio 1 — Security and Risk Management (16%)

Il Dominio 1 è il più pesante dell'esame CISSP (16%) e definisce la bussola strategica dell'intero esame: etica professionale, governance, compliance legale, gestione quantitativa e qualitativa del rischio, threat modeling, supply chain e sicurezza del personale.

---

## 1.1 ISC2 Code of Ethics (Ordine Gerarchico Vincolante)

In ordine di **priorità assoluta**:
1. **Protect society, the common good, necessary public trust and confidence, and the infrastructure.** *(La sicurezza della vita umana prevale sempre su qualsiasi interesse aziendale o economico!)*
2. **Act honorably, honestly, justly, responsibly, and legally.**
3. **Provide diligent and competent service to principals.**
4. **Advance and protect the profession.**

---

## 1.2 Governance, Allineamento al Business, Due Care e Due Diligence

### Principi di Security Governance
- La sicurezza esiste per **abilitare e proteggere il business**, mai come fine a sé stessa.
- **Accountability ultima**: appartiene sempre al **Board of Directors / Senior Management** (si può delegare la *responsibility* operativa, ma **mai l'accountability**).
- **Due Care ("Do the right thing")**: agire in modo prudente e ragionevole implementando effettivamente policy, controlli e protezioni che una persona/azienda diligente adotterebbe.
- **Due Diligence ("Do the thing right / Investigate")**: attività continua di ricerca, verifica, audit, monitoraggio e valutazione del rischio per assicurarsi che i controlli di Due Care funzionino davvero.
  - *Regola mnemonica*: **Due Diligence** = investigare e monitorare; **Due Care** = agire e proteggere.

### Gerarchia Documentale
1. **Policy**: dichiarazione strategica obbligatoria approvata dal Senior Management.
2. **Standard**: requisiti tecnici/operativi obbligatori e misurabili (es. TLS 1.3, AES-256).
3. **Baseline**: configurazione minima sicura per un determinato sistema.
4. **Procedure (SOP)**: istruzioni operative dettagliate passo-passo.
5. **Guideline**: raccomandazioni discrezionali e best practice.

---

## 1.3 Compliance, Normative, Diritto e Privacy

### Tipologie di Diritto (Legal Systems)
- **Criminal Law**: reati contro la società (onere della prova: *beyond a reasonable doubt*; pene: carcere/multe).
- **Civil (Tort) Law**: controversie tra privati/aziende (onere della prova: *preponderance of evidence*; rimedio: risarcimento danni).
- **Administrative / Regulatory Law**: regolamenti emessi da agenzie governative (es. GDPR, HIPAA, NIS2).

### Proprietà Intellettuale (Intellectual Property)
| Tipo | Cosa Protegge | Durata / Note |
| :--- | :--- | :--- |
| **Copyright** | Espressione di opere creative (codice sorgente, libri, musica) | Vita autore + 70 anni (automatico alla creazione) |
| **Trademark** | Marchi, loghi, slogan che identificano un brand | Rinnovabile indefinitamente finché in uso |
| **Patent (Brevetto)** | Invenzioni nuove, utili e non ovvie (richiede pubblicazione pubblica) | 20 anni dal deposito |
| **Trade Secret** | Informazioni commerciali riservate che conferiscono vantaggio competitivo (es. ricetta Coca-Cola) | Indefinita finché resta segreta (protetta con NDA) |

### Normative e Standard Chiave
- **GDPR (UE)**: protezione dati personali; principi di liceità, minimizzazione, trasparenza, *Privacy by Design*, diritto all'oblio, **notifica data breach entro 72 ore** all'autorità garante; sanzioni fino a €20M o 4% del fatturato globale.
- **ISO/IEC 27001**: standard certificabile per l'**ISMS** (*Information Security Management System*) basato sul ciclo PDCA (*Plan-Do-Check-Act*).
- **NIS2 / DORA** (UE), **HIPAA / HITECH** (sanità USA), **SOX** (integrità finanziaria), **GLBA** (finanza), **PCI-DSS** (standard contrattuale carte di pagamento), **COBIT** (governance IT), **NIST CSF 2.0**.
- **Transborder Data Flow**: trasferimento di dati personali fuori dall'UE soggetto a decisioni di adeguatezza o *Standard Contractual Clauses (SCC)*.

---

## 1.4 Risk Management: Matematica Quantitativa e Qualitativa

### Concetti Fondamentali
- $\text{Risk} = \text{Threat} \times \text{Vulnerability} \times \text{Impact}$ (oppure $\text{Likelihood} \times \text{Impact}$).
- **Inherent Risk** (prima dei controlli) $\rightarrow$ Applicazione Controlli $\rightarrow$ **Residual Risk** (dopo i controlli; deve rientrare nel **Risk Appetite** del management).
- **Secondary Risk**: nuovo rischio introdotto proprio dall'adozione di una contromisura.

### Formule di Analisi Quantitativa (Essenziali per l'Esame!)

$$\text{SLE} = \text{AV} \times \text{EF}$$
$$\text{ALE} = \text{SLE} \times \text{ARO}$$
$$\text{Safeguard Value (ROI Netto)} = (\text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}}) - \text{ACS}$$

> **Regola Manageriale CISSP**: **Non spendere mai più per proteggere un asset di quanto valga l'asset stesso** (o di quanto riduca l'ALE)! Se una contromisura costa €50.000/anno (`ACS`) ma riduce l'`ALE` solo di €30.000/anno, il valore netto è `-€20.000`: va scartata (salvo obblighi di legge o sicurezza della vita umana!).

### Risposte al Rischio (Risk Treatment)
1. **Mitigation (Reduction)**: implementazione controlli.
2. **Transference (Sharing)**: assicurazione cyber, penali contrattuali (l'accountability resta all'organizzazione).
3. **Avoidance**: cessazione dell'attività rischiosa.
4. **Acceptance**: accettazione formale firmata dal Senior Management quando il rischio rientra nel Risk Appetite o il costo di mitigazione è proibitivo.

---

## 1.5 Threat Modeling, Supply Chain e Personnel Security

### Threat Modeling
Processo proattivo (ideale in fase di Design) per identificare e prioritizzare le minacce:
- **STRIDE** (Microsoft):
  - **S**poofing (viola *Authentication*)
  - **T**ampering (viola *Integrity*)
  - **R**epudiation (viola *Non-Repudiation*)
  - **I**nformation Disclosure (viola *Confidentiality*)
  - **D**enial of Service (viola *Availability*)
  - **E**levation of Privilege (viola *Authorization*)
- **PASTA** (*Process for Attack Simulation and Threat Analysis* — 7 stadi, orientato al rischio di business).
- **DREAD** (Damage, Reproducibility, Exploitability, Affected users, Discoverability — deprecato per soggettività, ma ancora citato).
- **VAST** (scalabile per Agile/DevOps) e **MITRE ATT&CK** (TTP reali degli avversari).

### Supply Chain Risk Management (SCRM)
- Valutazione fornitori prima della firma (**Due Diligence**): certificazioni ISO 27001, report **SOC 2 Type 2**, clausole **Right-to-Audit**, **SLA**, **NDA**, **SBOM** (*Software Bill of Materials*), **Hardware Root of Trust**, diversificazione fornitori contro SPOF geopolitici/operativi.

### Personnel Security & BCP Intro
- **Pre-assunzione**: Background check, verifica referenze, NDA, job description con Least Privilege.
- **Durante l'impiego**: Security Awareness/Training, Separation of Duties, Job Rotation, Mandatory Vacation.
- **Offboarding**: revoca immediata accessi (prima o contestualmente alla comunicazione in caso di licenziamento ostile!), ritiro badge/dispositivi, exit interview, richiamo agli obblighi NDA.
- **BCP**: inizia sempre con **Project Scope & Planning** e **Business Impact Analysis (BIA)** sponsorizzati dal Senior Management.
