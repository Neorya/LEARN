# Modulo 01 — Security Operations & Management

Questo modulo copre le fondamenta organizzative e operative di un **Security Operations Center (SOC)**: ruoli, modelli di gestione, triade *People-Process-Technology*, KPI/SLA e ciclo di maturità.

---

## 1. Cos'è un SOC e i Tre Pilastri (People, Process, Technology)

Un **SOC** è una funzione centralizzata che monitora, rileva, analizza e risponde agli incidenti di sicurezza informatica in modo continuo (spesso 24/7/365).

```text
                +-------------------------------------+
                |         SECURITY OPERATIONS         |
                |             CENTER (SOC)            |
                +-------------------------------------+
                   /               |               \
                  v                v                v
          +--------------+  +--------------+  +--------------+
          |    PEOPLE    |  |   PROCESS    |  |  TECHNOLOGY  |
          +--------------+  +--------------+  +--------------+
          | Tier 1 / 2/3 |  | Playbooks    |  | SIEM / SOAR  |
          | SOC Manager  |  | SLA / KPI    |  | EDR / IDS    |
          | Threat Hunt  |  | Escalation   |  | TIP / Logs   |
          +--------------+  +--------------+  +--------------+
```

- **People (Persone):** Competenze tecniche, turnazione anti-burnout, formazione continua.
- **Process (Processi):** Standard Operating Procedures (SOP), Runbook, Playbook, gestione dei ticket, escalation path e *lessons learned*.
- **Technology (Tecnologia):** SIEM, SOAR, EDR, NDR, Threat Intelligence Platform (TIP), ticketing system.

> **Trappola d'esame**: All'esame CSA, se una domanda chiede quale sia la causa più frequente di fallimento di un SOC appena implementato, la risposta riguarda spesso **processi immaturi o alert fatigue** (eccesso di tecnologia non governata da processi e personale), non la semplice assenza di un tool costoso.

---

## 2. Struttura a Livelli (SOC Tiers) e Ruoli

| Livello / Ruolo | Responsabilità Principali | Deliverable Tipico |
| :--- | :--- | :--- |
| **Tier 1 — Alert Analyst (Triage)** | Monitoraggio continuo console SIEM, validazione iniziale (True Positive vs False Positive), arricchimento base, chiusura FP noti, escalation dei casi sospetti | Ticket arricchito con contesto base e severità iniziale |
| **Tier 2 — Incident Responder** | Indagine approfondita (deep-dive), correlazione multi-sorgente, contenimento ed eradicazione guidata, coordinamento con IT/System Owners | Root Cause Analysis (RCA) e piano di remediation |
| **Tier 3 — Threat Hunter / SME** | Threat hunting proattivo, analisi avanzata di artefatti sospetti, progettazione nuovi use case SIEM e miglioramenti architetturali | Nuove detection logic e report di hunting |
| **SOC Manager** | Supervisione operativa, gestione budget/turni, reporting verso CISO/Management, revisione SLA/KPI | Dashboard esecutive e audit di conformità |

### Quando usare Escalation Tier 1 → Tier 2 vs Chiusura Diretta

| Scenario | Azione Corretta Tier 1 | Motivazione |
| :--- | :--- | :--- |
| Alert scattato da scanner di vulnerabilità autorizzato in finestra di manutenzione | Chiusura come **Benign True Positive / False Positive** documentato | Comportamento atteso e verificabile tramite change ticket |
| Attività anomala su account privilegiato fuori orario non giustificata | **Escalation immediata a Tier 2** con evidenze raccolte | Impatto potenziale elevato; richiede indagine approfondita e contenimento |
| Dubbio su comportamento sospetto senza evidenza certa di benignità | **Escalation a Tier 2** con note chiare | Mai chiudere un alert incerto per ridurre la coda |

---

## 3. Modelli Operativi di SOC

| Modello SOC | Descrizione | Pro | Contro | Quando sceglierlo |
| :--- | :--- | :--- | :--- | :--- |
| **Dedicated (In-House)** | Team interno dedicato 24/7 | Controllo totale, profonda conoscenza del business | Costi elevati di staffing e retention | Grandi enterprise e infrastrutture critiche |
| **Virtual SOC** | Team distribuito senza sala fisica, spesso part-time | Basso costo fisso | Reattività limitata per eventi 24/7 | Piccole organizzazioni o fase iniziale |
| **Co-Managed (Hybrid)** | Team interno affiancato da MSSP esterno | Copertura 24/7 ottimizzando costi e competenze | Richiede confini chiari (RACI) e SLA rigorosi | Medie-grandi aziende in crescita |
| **Managed SOC (MSSP / MDR)** | Monitoraggio completamente esternalizzato | Avvio rapido, accesso a competenze specialistiche | Minore visibilità sul contesto interno | Aziende senza budget per team 24/7 interno |
| **Command SOC (SOC of SOCs)** | Coordina più SOC regionali/settoriali | Visione strategica unificata | Complessità organizzativa elevata | Multinazionali o grandi gruppi governativi |

---

## 4. Metriche Operative: KPI, SLA e Generazioni SOC

### Metriche Fondamentali
- **MTTD (Mean Time to Detect):** Tempo medio dall'inizio dell'evento anomalo alla sua rilevazione.
- **MTTA (Mean Time to Acknowledge):** Tempo medio tra la generazione dell'alert e la presa in carico da parte dell'analista.
- **MTTR (Mean Time to Respond / Remediate):** Tempo medio necessario per contenere e risolvere l'incidente.
- **Dwell Time:** Tempo complessivo in cui un attaccante permane nell'ambiente prima di essere scoperto.
- **False Positive Rate (FPR):** Percentuale di alert che non rappresentano minacce reali; un FPR elevato genera *alert fatigue*.

> **Trappola d'esame**: Non confondere **MTTA** (presa in carico iniziale del ticket) con **MTTR** (contenimento/risoluzione completa). Gli SLA contrattuali verso il business misurano spesso entrambi separatamente per severità (Critical, High, Medium, Low).

### Generazioni di SOC (Evoluzione)
1. **1ª Generazione:** Monitoraggio reattivo basato su log isolati e antivirus tradizionali.
2. **2ª Generazione:** Introduzione di SIEM centralizzati e raccolta log strutturata.
3. **3ª Generazione:** Integrazione di Threat Intelligence (CTI) e detection comportamentale.
4. **4ª Generazione:** Analisi avanzata (UEBA), automazione (SOAR) e cloud visibility.
5. **5ª Generazione:** SOC proattivo basato su threat hunting continuo, orchestrazione automatizzata e integrazione DevSecOps.

---

## 5. Scenario Pratico d'Esame

**Scenario:** Un'azienda finanziaria di medie dimensioni ha un team di sicurezza interno di 3 persone che lavora in orario d'ufficio (9:00–18:00), ma i requisiti normativi impongono monitoraggio 24/7 e tempi di risposta garantiti durante la notte e i weekend.

**Analisi:** Assumere un intero team in-house 24/7 (minimo 8–12 analisti per coprire turni, ferie e malattie) supera il budget. Il modello più adatto è il **Co-Managed SOC (Hybrid)**: il team interno gestisce contesto di business, tuning e incidenti diurni, mentre un MSSP garantisce monitoraggio e triage notturno/festivo secondo una matrice RACI condivisa.

---

## 6. Checklist Rapida Modulo 01
- [ ] Conosco esattamente la differenza tra Tier 1, Tier 2, Tier 3 e SOC Manager.
- [ ] So scegliere il modello SOC corretto (In-House, Hybrid, MSSP, Virtual, Command) dato uno scenario di business.
- [ ] Distinguo chiaramente MTTD, MTTA, MTTR e Dwell Time.
- [ ] Comprendo il ruolo di SOP, Playbook e matrice RACI nella gestione quotidiana.
