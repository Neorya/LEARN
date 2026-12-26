# Dominio 1 — Information Security Governance (17%)

Il Dominio 1 rappresenta le fondamenta dell'intero esame CISM. Anche se vale il **17%** del punteggio diretto, i suoi principi governano le risposte corrette di tutti gli altri tre domini: **senza governance, la sicurezza è un insieme scollegato di controlli tecnici senza direzione di business**.

---

## 1. Governance vs Management

Nel linguaggio ISACA (derivato da **COBIT 2019**), la distinzione tra *Governance* e *Management* è netta e inderogabile:

| Dimensione | Governance (Board / Executive) | Management (CISO / InfoSec Manager) |
| :--- | :--- | :--- |
| **Verbi COBIT** | **EDM**: *Evaluate, Direct, Monitor* | **PBRM**: *Plan, Build, Run, Monitor* |
| **Obiettivo** | Definire la direzione strategica, il *risk appetite* e assicurare creazione di valore per gli stakeholder | Pianificare, implementare ed eseguire programmi e controlli in linea con la direzione del Board |
| **Accountability** | **Ultima (Ultimate Accountability)**: il Board of Directors / Senior Management | **Operativa / Delegata**: responsabile dell'esecuzione e del reporting verso la governance |
| **Orizzonte** | Strategico (3–5 anni) | Tattico / Operativo (trimestrale–annuale) |

> **Trappola d'esame**: Se una domanda chiede *"Who is ultimately accountable for information security?"*, la risposta NON è mai il CISO o l'IT Manager: è sempre il **Board of Directors** o il **Senior Management / Executive Management**. Il CISO è *responsible* per la gestione del programma, non *ultimately accountable*.

---

## 2. I 6 Obiettivi (Outcomes) della Security Governance

ISACA definisce **6 outcome fondamentali** di una Information Security Governance efficace:
1. **Strategic Alignment**: allineare la strategia di sicurezza agli obiettivi di business per supportare le strategie organizzative.
2. **Risk Management**: eseguire misure appropriate per gestire e mitigare i rischi e ridurre gli impatti potenziali sulle risorse informative a un livello accettabile.
3. **Value Delivery**: ottimizzare gli investimenti di sicurezza a supporto degli obiettivi di business (controlli proporzionati al valore).
4. **Resource Management**: utilizzare la conoscenza e l'infrastruttura di sicurezza in modo efficiente ed efficace.
5. **Performance Measurement**: misurare, monitorare e riportare i processi di sicurezza per verificare il raggiungimento degli obiettivi.
6. **Assurance Process Integration**: integrare tutti i fattori di assurance (audit interno, compliance, risk management, privacy, fisica) affinché operino in sinergia evitando silos.

---

## 3. Ruoli, Responsabilità e Information Security Steering Committee

```
                    +-----------------------------------+
                    |    Board of Directors / CEO       |
                    |  (Ultimate Accountability, EDM)   |
                    +-----------------+-----------------+
                                      | Approva Strategia & Risk Appetite
                                      v
                    +-----------------------------------+
                    |  Information Security Steering    |
                    |  Committee (C-Level, BU Heads,    |
                    |  Legal, HR, Audit, CISO)          |
                    +-----------------+-----------------+
                                      | Allineamento Interfunzionale
                                      v
          +---------------------------+---------------------------+
          |                           |                           |
          v                           v                           v
+-------------------+       +-------------------+       +-------------------+
|   CISO / InfoSec  |       |   Data / Process  |       |  System / Data    |
|     Manager       |       |      Owners       |       |    Custodians     |
| (Program & Risk)  |       | (Classify & Sign) |       | (Apply Controls)  |
+-------------------+       +-------------------+       +-------------------+
```

### Matrice RACI di Governance (Esempio Reale)

| Attività di Governance | Board / CEO | Steering Committee | CISO / InfoSec Mgr | Business / Data Owner | IT Custodian | Internal Audit |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Approvazione Security Strategy & Policy | **A** | **C** | **R** | **C** | **I** | **I** |
| Classificazione dei dati e approvazione accessi | **I** | **I** | **C** | **A / R** | **I** | **I** |
| Applicazione tecnica controlli (ACL, cifratura) | **I** | **I** | **C** | **A** | **R** | **I** |
| Accettazione formale del rischio residuo | **A** *(se > tolerance)* | **C** | **C** | **A / R** *(entro delega)* | **I** | **I** |
| Verifica indipendente della compliance | **I** | **I** | **C** | **C** | **C** | **A / R** |

*(R = Responsible, A = Accountable [uno solo per riga!], C = Consulted, I = Informed)*

> **Trappola d'esame**: **Chi deve presiedere o comporre lo Steering Committee?** Lo Steering Committee (ISSC) deve includere rappresentanti di **tutte le Business Unit** (Finance, HR, Legal, Operations, IT), non solo personale IT/Security. È il meccanismo **MIGLIORE** (*BEST*) per garantire l'allineamento tra sicurezza e business e il buy-in organizzativo.
> Inoltre, dove deve riportare idealmente il CISO per evitare conflitti di interesse? Al **CEO**, **COO**, **CRO** o **Board/Audit Committee** — NON al CIO/IT Director, perché l'IT ha come priorità disponibilità/velocità di delivery e può entrare in conflitto con i controlli di sicurezza.

---

## 4. Gerarchia Documentale: Policy, Standard, Baseline, Procedure, Guideline

La gerarchia documentale traduce l'intento del Board in istruzioni operative verificabili:

```
  [ High-Level / Strategico ]
            |
     1. POLICY          --> Mandatory. Cosa e Perché (intento del Senior Management). Stabile.
            |
     2. STANDARD        --> Mandatory. Requisiti specifici e misurabili (es. AES-256, TLS 1.3).
            |
     3. BASELINE        --> Mandatory. Configurazione minima di sicurezza per un sistema (es. CIS Benchmark).
            |
     4. PROCEDURE (SOP) --> Mandatory. Passo-passo operativo (Come eseguire un task).
            |
     5. GUIDELINE       --> Optional / Raccomandata. Best practice flessibili in assenza di standard.
            |
  [ Low-Level / Operativo ]
```

### Quando usare X vs Y

| Documento | Obbligatorio? | Frequenza di aggiornamento | Esempio concreto |
| :--- | :---: | :--- | :--- |
| **Policy** | Sì | Bassa (annuale o a cambio business) | *"Tutti i dati classificati Confidential devono essere cifrati at-rest e in-transit."* |
| **Standard** | Sì | Media (cambio tecnologia/normativa) | *"La cifratura at-rest deve usare AES-256-GCM con chiavi gestite su HSM FIPS 140-3."* |
| **Baseline** | Sì | Media (per OS/platform release) | *"Server Linux di produzione conformi a CIS Ubuntu 24.04 Level 1."* |
| **Procedure** | Sì | Alta (cambio tool/workflow) | *"Runbook: 1) Apri ticket IAM, 2) Ottieni approval Data Owner, 3) Esegui script provisioning."* |
| **Guideline** | **No** | Variabile | *"Si raccomanda di usare una passphrase di almeno 4 parole casuali."* |

### Artefatto Reale: Policy-as-Code (Struttura YAML per Governance Repository)

```yaml
# governance/policies/POL-SEC-004_cryptography.yaml
policy_id: POL-SEC-004
title: Enterprise Cryptography & Key Management Policy
version: "2.1"
owner: CISO
approver: Board Risk Committee
review_cycle: annual
mandatory: true
alignment:
  business_objective: "Protect customer financial records and preserve brand trust"
  frameworks:
    - ISO_27001_2022: ["A.8.24"]
    - COBIT_2019: ["APO13.01", "DSS05.02"]
    - GDPR: ["Art. 32"]
statements:
  - id: POL-SEC-004.1
    requirement: "All Confidential and Restricted data MUST be encrypted at rest and in transit."
    linked_standards: ["STD-CRYPTO-01", "STD-TLS-02"]
exception_process:
  requires_risk_assessment: true
  max_duration_days: 90
  approver: "Data Owner + CISO (compensating controls mandatory)"
```

---

## 5. Framework di Governance e Compliance

| Framework | Ente | Focus Principale | Quando usarlo in uno scenario CISM |
| :--- | :--- | :--- | :--- |
| **COBIT 2019** | ISACA | Governance & Management dell'Enterprise IT (EGIT) | Allineamento IT-Business, separazione EDM vs PBRM, KPI/KGI, stakeholder value |
| **ISO/IEC 27001:2022** | ISO/IEC | Requisiti per un **ISMS** (Information Security Management System) certificabile | Implementazione sistema di gestione strutturato, certificazione verso clienti/regolatori, ciclo PDCA |
| **ISO/IEC 27002:2022** | ISO/IEC | Catalogo di 93 controlli (4 temi: Organizational, People, Physical, Technological) | Selezione controlli operativi a supporto dell'ISMS (non certificabile da solo) |
| **NIST CSF 2.0** | NIST | 6 funzioni: **Govern**, Identify, Protect, Detect, Respond, Recover | Valutazione maturità rapida, comunicazione executive del profilo di rischio cyber |
| **ITIL 4** | Axelos | IT Service Management (Change, Incident, Problem Management) | Integrazione della sicurezza nei processi operativi IT e nel CAB (Change Advisory Board) |
| **TOGAF / SABSA** | Open Group / SABSA | Enterprise Architecture & Enterprise Security Architecture | Progettazione architettura di sicurezza business-driven (SABSA è molto amato da ISACA) |

---

## 6. Legal, Regulatory & Ethical Requirements

### Due Care vs Due Diligence
- **Due Care** (*"Do the right thing"*): adottare le misure ragionevoli e prudenti che un manager competente prenderebbe per proteggere l'organizzazione (es. implementare policy, controlli, formazione).
- **Due Diligence** (*"Verify you are doing the right thing"*): l'attività continua di investigazione, audit, monitoraggio e verifica che i controlli funzionino e che i rischi (inclusi quelli di terze parti o M&A) siano compresi prima di decidere.

### Concetti Legali Chiave per il CISM
- **Cross-Border Data Flow & Privacy (GDPR, CCPA/CPRA, HIPAA, PCI-DSS)**: il CISM deve identificare *dove* risiedono i dati e *quali giurisdizioni* si applicano. In caso di conflitto normativo, coinvolgere sempre **Legal Counsel**.
- **ISACA Code of Professional Ethics**: supportare l'implementazione di standard appropriati, svolgere il lavoro con obiettività e due diligence, servire gli interessi degli stakeholder in modo lecito, mantenere riservatezza (salvo obbligo legale), mantenere competenza (CPE) e informare le parti appropriate sui risultati.

### Controllo Rapido di Governance via CLI (Verifica Policy & Evidenze)
In contesti moderni di *Continuous Governance*, il manager verifica l'aderenza delle policy tramite controlli automatizzati:
```bash
# Verifica integrità e versione del repository delle policy approvate (Git signed tags)
git tag -v pol-sec-2026-q1

# Audit rapido di conformità baseline TLS su endpoint critico (evidenza per Due Diligence)
openssl s_client -connect api.azienda.example:443 -tls1_2 </dev/null 2>/dev/null | grep -E "Protocol|Cipher"
```

---

## 7. Scenario Reale d'Esame (Dominio 1)

**Scenario**: Un'azienda manifatturiera acquisisce una startup SaaS in un altro continente. Il CIO propone di integrare immediatamente le reti e migrare i database clienti entro 15 giorni per accelerare le sinergie commerciali. Qual è la **PRIMA** azione del Security Manager?

**Analisi ISACA**:
1. Non configurare subito firewall o VPN (azione tecnica prematura).
2. Condurre una **Due Diligence / Risk Assessment** congiunta con Legal e Business per comprendere classificazione dei dati, obblighi normativi cross-border, postura di sicurezza della startup e allineamento al *risk appetite* della capogruppo.
3. Portare i risultati allo Steering Committee / Senior Management prima dell'interconnessione.

> **Trappola d'esame**: **Policy Exception** — Un dirigente chiede un'eccezione temporanea a una policy di sicurezza per rispettare una scadenza di mercato. Il Security Manager **non** deve né bloccare arbitrariamente il business né approvare informalmente: deve **valutare il rischio**, proporre **controlli compensativi** (*compensating controls*), documentare la durata limitata dell'eccezione e ottenere l'**accettazione formale scritta** dal Data/Business Owner (o Senior Management) con scadenza predefinita.
