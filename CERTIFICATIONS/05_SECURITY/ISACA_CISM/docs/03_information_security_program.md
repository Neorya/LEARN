# Dominio 3 — Information Security Program (33%)

Il Dominio 3 è il **più pesante dell'intero esame CISM (33% — circa 50 domande su 150)**. Traduce la strategia definita nella Governance (Dominio 1) e le priorità emerse dal Risk Management (Dominio 2) in un programma operativo sostenibile, misurabile, finanziato e integrato con IT, SDLC, Cloud e persone.

---

## 1. Program Charter, Strategy & Roadmap

### Information Security Program Charter
Il **Charter** è il documento formale emesso dal **Senior Management / Board** che conferisce **autorità, mandato, perimetro (scope) e risorse** all'Information Security Manager per costruire e gestire il programma.
- Senza un Charter approvato, il CISO non ha legittimazione formale verso le Business Unit.
- Elementi essenziali: Obiettivi allineati al business, Scope organizzativo, Autorità e linea di riporto, Ruoli chiave (Steering Committee), Budget framework, Criteri di successo.

### Gap Analysis & Roadmap (Current State vs Desired State)
```
+----------------------+       GAP ANALYSIS        +----------------------+
|    CURRENT STATE     | ------------------------> |    DESIRED STATE     |
|  (Maturity Level 2)  |  Identifica lacune in     |  (Maturity Level 4)  |
|  Controlli ad-hoc    |  People, Process, Tech    |  Programma gestito   |
+----------------------+                           +----------------------+
                                    |
                                    v
             +---------------------------------------------+
             |       SECURITY PROGRAM ROADMAP (1-3 anni)   |
             |  Q1: Quick Wins & High-Risk Mitigation      |
             |  Q2-Q3: Core Controls, IAM, SIEM, Awareness |
             |  Q4+: Optimization, Automation, ISO 27001   |
             +---------------------------------------------+
```

### Maturity Models (CMMI / COBIT Capability Levels 0–5)
- **0 — Incomplete / Non-existent**: processo assente o fallisce nel raggiungere lo scopo.
- **1 — Initial / Performed**: processo eseguito in modo ad-hoc, reattivo, dipendente dagli individui.
- **2 — Managed**: pianificato e monitorato a livello di progetto/team, ripetibile.
- **3 — Defined / Established**: standardizzato e documentato a livello aziendale (*enterprise-wide*).
- **4 — Quantitatively Managed / Predictable**: misurato con metriche quantitative e controlli statistici.
- **5 — Optimizing**: miglioramento continuo guidato da dati e innovazione.

> **Trappola d'esame**: **Il livello di maturità obiettivo è sempre 5?** **NO!** Raggiungere il livello 5 ha costi esponenziali. Il livello obiettivo deve essere **proporzionato al *risk appetite*, alla dimensione aziendale e al valore di business** (spesso livello 3 o 4 è l'ottimo economico).

---

## 2. Business Case, Budget & Financial Metrics

Per ottenere budget dal CFO/Board, il CISM deve parlare il linguaggio finanziario:

| Metrica Finanziaria | Formula / Significato | Uso nel CISM |
| :--- | :--- | :--- |
| **ROI (Return on Investment)** | $\frac{\text{Beneficio Netto}}{\text{Costo Investimento}} \times 100$ | Misura l'efficienza economica di un progetto di sicurezza |
| **ROSI (Return on Security Investment)** | $\frac{(\text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}}) - \text{ACS}}{\text{ACS}} \times 100$ | Versione specifica per la sicurezza basata su riduzione del rischio |
| **TCO (Total Cost of Ownership)** | Costo acquisto (CapEx) + licenze/manutenzione/personale/formazione (OpEx) su tutto il ciclo di vita | Evita sottostime di budget (il costo operativo supera spesso quello iniziale!) |
| **NPV (Net Present Value)** | Valore attuale dei flussi di cassa futuri meno l'investimento iniziale | Se `NPV > 0`, il progetto crea valore tenendo conto del valore temporale del denaro |
| **Payback Period** | Tempo necessario affinché i benefici cumulati coprano l'investimento iniziale | Più è breve, minore è il rischio finanziario |
| **CBA (Cost-Benefit Analysis)** | Confronto strutturato tra costi totali e benefici (tangibili + intangibili) | **Requisito primario** prima di proporre qualsiasi nuovo controllo o progetto |

> **Trappola d'esame**: Un progetto di sicurezza ha un Business Case debole. Qual è il fattore **PIÙ importante** per ottenere l'approvazione del Senior Management? Dimostrare l'**allineamento agli obiettivi di business** e il **valore/riduzione del rischio in termini di business (CBA/ROI)**, NON elencare vulnerabilità tecniche o CVE.

---

## 3. Metriche di Sicurezza: KGI, KPI, KRI (Fondamentale!)

ISACA testa ossessivamente la differenza tra **KGI**, **KPI** e **KRI**. Usa questa tabella come bussola:

| Tipo Metrica | Significato | Domanda a cui risponde | Orizzonte | Esempio Concreto |
| :--- | :--- | :--- | :--- | :--- |
| **KGI** *(Key Goal Indicator)* | Misura **SE** un obiettivo di business/sicurezza è stato raggiunto (**Lagging indicator**) | *"Abbiamo raggiunto il traguardo?"* | Passato / Risultato finale | *"Zero data breach di dati PCI-DSS nell'anno fiscale"*, *"100% conformità audit ISO 27001"* |
| **KPI** *(Key Performance Indicator)* | Misura **QUANTO BENE** sta performando un processo/controllo nel raggiungere il KGI | *"Il processo funziona bene?"* | Presente / Efficienza operativa | *"MTTR (Mean Time to Remediate) patch critiche < 7 giorni"*, *"95% dipendenti formati su phishing"* |
| **KRI** *(Key Risk Indicator)* | Segnale di **allerta precoce** che il profilo di rischio sta superando il *risk appetite* (**Leading indicator**) | *"Il rischio sta crescendo?"* | Futuro / Predittivo | *"Aumento del 35% di server senza EDR"*, *"Tasso click phishing > 15% nel team Finance"* |

### Criteri per Buone Metriche (SMART + Audience Alignment)
- **SMART**: *Specific, Measurable, Achievable, Relevant, Time-bound*.
- **Audience-specific**:
  - **Board / Executive**: poche metriche ad alto livello orientate a rischio di business, KGI, KRI e trend di budget.
  - **IT / SOC Operations**: metriche tecniche granulari (MTTD, MTTR, numero alert falsi positivi, patch compliance).

---

## 4. Security Awareness, Training & Education

Non confondere i tre livelli formativi:

| Livello | Destinatari | Obiettivo | Esempio |
| :--- | :--- | :--- | :--- |
| **Awareness** | **Tutti** i dipendenti, contractor, dirigenti | Cambiare il comportamento e creare cultura della sicurezza (*"cosa notare e cosa fare"*) | Campagne anti-phishing, poster, moduli brevi annuali, onboarding |
| **Training** | Ruoli specifici (sviluppatori, admin, help desk, IR team) | Sviluppare **competenze pratiche** specifiche per il proprio ruolo | Secure Coding OWASP per dev, gestione console SIEM per SOC |
| **Education** | Professionisti della sicurezza / management | Conoscenza teorica approfondita e strategica | Certificazioni (CISM, CISSP), master universitari |

> **Trappola d'esame**: Qual è il modo **MIGLIORE** per misurare l'efficacia di un programma di Security Awareness? **NON** il tasso di completamento del corso (*completion rate*, che misura solo la partecipazione!), bensì il **cambiamento misurabile nei comportamenti** (es. riduzione del tasso di click nei test phishing simulati, aumento delle segnalazioni corrette al SOC, riduzione degli incidenti causati da errore umano).

---

## 5. Integrazione del Programma: SDLC, DevSecOps, Change Management & Cloud

### Sicurezza nell'SDLC (Shift-Left Security)
Integrare la sicurezza fin dalle fasi iniziali dell'SDLC riduce drasticamente i costi di remediation (fino a 10–30x rispetto alla correzione in produzione):
1. **Requirements**: definizione requisiti di sicurezza, privacy by design, abuse cases.
2. **Design**: Threat Modeling (STRIDE), revisione architetturale.
3. **Implementation**: Secure coding guidelines, SAST (Static Application Security Testing), SCA (Software Composition Analysis / SBOM).
4. **Testing**: DAST (Dynamic AST), penetration testing, security regression tests.
5. **Deployment & Maintenance**: hardening, Change Management (approvazione **CAB**), monitoraggio continuo, decommissioning sicuro (sanitizzazione dati!).

### Artefatto Reale: Policy-as-Code per Security Gate in CI/CD (YAML)

```yaml
# program/sdlc/security_gate_policy.yaml
gate_id: SDLC-GATE-PROD-01
owner: Application Security Lead
enforcement: blocking
thresholds:
  sast_critical_findings: 0
  sast_high_findings: 0
  sca_critical_cves_with_fix: 0
  secrets_detected: 0
  min_security_test_coverage_pct: 80
exception_policy:
  allowed_for_severity: ["high"]
  requires_approval: ["Data Owner", "InfoSec Manager"]
  max_waiver_days: 30
```

### Cloud Security & Shared Responsibility Model
Nel Cloud (IaaS, PaaS, SaaS) la responsabilità tecnica è condivisa tra Cloud Service Provider (CSP) e Cliente, ma l'**accountability sui dati e sulla compliance resta SEMPRE al Cliente**:
- **IaaS** (es. AWS EC2, Azure VM): CSP gestisce fisico/hypervisor; Cliente gestisce OS, patch, rete virtuale, IAM, app, dati.
- **PaaS** (es. RDS, App Service): CSP gestisce fino al runtime/middleware; Cliente gestisce app, configurazioni IAM e dati.
- **SaaS** (es. M365, Salesforce): CSP gestisce l'intera piattaforma; Cliente gestisce identità/accessi (MFA/RBAC), configurazione tenant e **classificazione/protezione dei dati**.

---

## 6. Controlli Fisici, Ambientali & Operations

- **Defense in Depth** (difesa in profondità): livelli multipli indipendenti (perimetro fisico $\rightarrow$ badge/biometria $\rightarrow$ rete segmentata $\rightarrow$ host/EDR $\rightarrow$ applicazione $\rightarrow$ dati cifrati).
- **Least Privilege & Separation of Duties (SoD)**: nessun singolo individuo deve poter completare da solo un processo critico (es. chi sviluppa codice non deve poterlo promuovere in produzione senza revisione/approvazione).
- **Change Management**: ogni modifica in produzione deve passare da richiesta formale, impact/risk assessment, approvazione **CAB** (Change Advisory Board), piano di rollback e verifica post-implementazione.
- **Data Sanitization & Disposal**:
  - *Clearing*: sovrascrittura logica (dati riutilizzabili internamente).
  - *Purging / Degaussing*: rimozione resistente ad attacchi di laboratorio (es. crypto-shredding su SSD/Cloud).
  - *Destruction*: distruzione fisica (shredding, incenerimento) per dati *Restricted* a fine vita.

---

## 7. Scenario Reale d'Esame (Dominio 3)

**Scenario**: Un'azienda ha appena acquistato uno strumento SIEM avanzato, ma dopo 6 mesi il numero di incidenti non rilevati resta alto e il SOC è sommerso da migliaia di alert al giorno. Qual è la causa **PRIMARIA** più probabile?

**Analisi ISACA**:
- Mancanza di integrazione con il programma di sicurezza e di definizione di **use case basati sul rischio / asset critici** e tuning/correlazione (*lack of risk-aligned monitoring requirements and baseline tuning*).
- La tecnologia senza processo, persone formate e allineamento al rischio fallisce sempre.
