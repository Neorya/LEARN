# Dominio 6 — Security Assessment and Testing (12%)

Il Dominio 6 esamina come verificare oggettivamente che i controlli di sicurezza progettati siano davvero efficaci nel tempo: strategie di audit, report SOC, vulnerability assessment, penetration testing, test del software (SAST/DAST/IAST) e metriche di sicurezza (KPI/KRI).

---

## 6.1 Strategie di Audit e Report SOC (AICPA)

### Tipologie di Audit
- **Internal Audit (First-Party)**: eseguito dal team di audit interno per verificare conformità alle policy aziendali (indipendente dall'IT, ma interno all'azienda).
- **External / Second-Party Audit**: eseguito da un cliente o partner commerciale su un fornitore.
- **Third-Party Independent Audit**: eseguito da ente certificatore o revisore indipendente (massima oggettività; richiesto per ISO 27001, PCI-DSS, SOC 2).

### Report SOC (System and Organization Controls — Cruciale per il CISSP!)

| Report | Scope Principale | Destinatari |
| :--- | :--- | :--- |
| **SOC 1** | Controlli interni rilevanti per il **Financial Reporting (ICFR)** | Revisori contabili e clienti aziendali (uso ristretto) |
| **SOC 2** | **Trust Services Criteria**: *Security* (obbligatorio), *Availability, Processing Integrity, Confidentiality, Privacy* | Clienti, partner, CISO e revisori sotto **NDA** (report dettagliato con controlli e risultati dei test) |
| **SOC 3** | Stessi criteri di SOC 2, ma in formato **sintetico pubblico** (sigillo di fiducia marketing) | **Pubblico generale** (senza dettagli tecnici sensibili) |

### SOC 2 Type 1 vs SOC 2 Type 2 (Domanda Classicissima!)
- **Type 1**: valuta l'adeguatezza della **progettazione (design)** dei controlli in un **preciso istante temporale** (*point-in-time*, es. 30 novembre 2026). Non dimostra che i controlli abbiano funzionato nel tempo!
- **Type 2**: valuta sia la progettazione sia l'**efficacia operativa (operating effectiveness)** dei controlli lungo un **periodo continuativo** (tipicamente **6–12 mesi**). **Offre un livello di garanzia nettamente superiore** nella valutazione di un fornitore cloud/SaaS!

---

## 6.2 Vulnerability Assessment vs Penetration Testing

- **Vulnerability Assessment**: scansione sistematica e automatizzata per identificare e prioritizzare le vulnerabilità note su tutta la superficie d'attacco (preferire *Authenticated/Credentialed Scan* per accuratezza).
- **Penetration Testing**: simulazione controllata di un attacco reale per dimostrare l'effettiva sfruttabilità e l'impatto sul business.
  - **Fasi**: Planning & Scoping (**Rules of Engagement + Autorizzazione Scritta obbligatoria!**) $\rightarrow$ Reconnaissance $\rightarrow$ Discovery/Scanning $\rightarrow$ Exploitation $\rightarrow$ Reporting & Remediation Verification.
  - **Approcci**: *White/Crystal Box* (piena conoscenza, più approfondito ed efficiente), *Gray Box* (conoscenza parziale, simula insider), *Black Box* (zero conoscenza, simula attaccante esterno).
- **Breach and Attack Simulation (BAS)**: piattaforme automatizzate che eseguono continuamente simulazioni di TTP (MITRE ATT&CK) per verificare l'efficacia di SIEM, EDR e firewall.

---

## 6.3 Software Security Testing: SAST, DAST, IAST e Fuzzing

| Tecnica | Approccio | Come Funziona | Punti di Forza / Limiti |
| :--- | :---: | :--- | :--- |
| **SAST** (*Static*) | White-Box | Analizza codice sorgente o bytecode **senza eseguirlo** | Trova bug molto presto nell'SDLC (Shift Left), indica la riga esatta; può generare falsi positivi e non rileva errori runtime/config |
| **DAST** (*Dynamic*) | Black-Box | Testa l'applicazione **in esecuzione** dall'esterno (HTTP/API) | Rileva problemi runtime, auth, configurazione; non vede il codice sorgente e interviene più tardi |
| **IAST** (*Interactive*) | Gray-Box | Strumenta l'applicazione dall'interno tramite agenti durante i test funzionali/QA | Combina visibilità del codice + contesto runtime; bassissimi falsi positivi |
| **SCA** (*Software Composition Analysis*) | Dipendenze | Analizza librerie open-source/terze parti rispetto a CVE e licenze; produce **SBOM** | Essenziale contro attacchi *Supply Chain* |
| **Fuzzing** | Dinamico | Invia enormi volumi di input casuali, malformati o mutati (*Mutation* vs *Generation Fuzzing*) | Scopre crash, memory leak, Buffer Overflow e bug zero-day |

- **Code Coverage Analysis**: misura la percentuale di codice testato (*Statement, Branch, Condition, Path Coverage*).
- **Misuse Case Testing / Abuse Cases**: progettare test specifici su come un attaccante potrebbe abusare delle funzionalità legittime dell'applicazione.
- **Test Data**: **MAI utilizzare dati reali di produzione (PII/PCI) negli ambienti di sviluppo o test!** Usare dati sintetici o anonimizzati.

---

## 6.4 Raccolta Dati di Processo, KPI e KRI

- **KPI (Key Performance Indicator)**: misura l'efficienza operativa di un processo di sicurezza (es. *Tempo medio di patching vulnerabilità critiche*, *% di dipendenti che ha completato il training*, *MTTR degli incidenti*).
- **KRI (Key Risk Indicator)**: segnale precoce di un aumento dell'esposizione al rischio (es. *numero di sistemi critici con patch scadute > 30 giorni*, *tasso di clic su phishing simulato > 10%*, *aumento tentativi di esfiltrazione DLP*).
- **Management Review & Reporting**: tradurre i dati tecnici in metriche comprensibili al **Board of Directors** per guidare budget, investimenti e decisioni sul Risk Appetite.
