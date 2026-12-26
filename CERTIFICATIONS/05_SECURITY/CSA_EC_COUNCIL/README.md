# CSA — Certified SOC Analyst (EC-Council 312-39)

Corso completo e autosufficiente di preparazione alla certificazione **EC-Council Certified SOC Analyst (CSA)**, progettato per analisti SOC Tier 1 e Tier 2.

---

## Scheda Ufficiale Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Ente Certificatore** | EC-Council |
| **Codice Esame** | `312-39` |
| **Formato** | Multiple Choice (100 domande) |
| **Durata** | 3 ore (180 minuti) |
| **Passing Score** | 70% |
| **Prerequisiti Consigliati** | Minimo 1 anno di esperienza in Network/Security Administration o conoscenza solida di TCP/IP, Windows/Linux e fondamenti di sicurezza |
| **Validità / Rinnovo** | 3 anni (mantenimento tramite crediti ECE — EC-Council Continuing Education) |

---

## Domini Ufficiali (6 Moduli) e Guide di Studio

| Modulo | Dominio Ufficiale | Peso Indicativo | Guida in `docs/` |
| :---: | :--- | :---: | :--- |
| **01** | Security Operations & Management | ~12% | [01_security_operations_management.md](docs/01_security_operations_management.md) |
| **02** | Cyber Threats, IoCs & Attack Methodology | ~18% | [02_cyber_threats_iocs_attack_methodology.md](docs/02_cyber_threats_iocs_attack_methodology.md) |
| **03** | Incidents, Events & Logging | ~20% | [03_incidents_events_logging.md](docs/03_incidents_events_logging.md) |
| **04** | Incident Detection with SIEM | ~25% | [04_incident_detection_siem.md](docs/04_incident_detection_siem.md) |
| **05** | Enhanced Incident Detection with Threat Intelligence | ~12% | [05_threat_intelligence_enhanced_detection.md](docs/05_threat_intelligence_enhanced_detection.md) |
| **06** | Incident Response & Escalation Playbooks | ~13% | [06_incident_response_escalation.md](docs/06_incident_response_escalation.md) |

---

## Laboratori Pratici (`labs/`)

1. **[Lab 01 — Log Parsing, Normalizzazione e Ricerca Anomalie](labs/lab01_log_triage_normalization/README.md)**
   - Analisi di log simulati (autenticazione, web proxy, sistema), parsing con CLI Linux e riduzione del rumore.
2. **[Lab 02 — Correlazione SIEM e Riduzione Falsi Positivi](labs/lab02_siem_correlation_tuning/README.md)**
   - Progettazione concettuale di use case, tuning delle soglie, whitelisting e valutazione degli alert.
3. **[Lab 03 — Arricchimento Threat Intelligence e Triage Playbook](labs/lab03_ti_enrichment_ir_playbook/README.md)**
   - Correlazione IoC in formato JSON/STIX concettuale, prioritizzazione alert e compilazione ticket di escalation Tier 2.

---

## Simulazione Esame e Study Guide PDF

- **Mock Exam (20 scenari + soluzioni commentate):** [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Stampabile (PDF):** [CSA_EC_COUNCIL_Study_Guide.pdf](./CSA_EC_COUNCIL_Study_Guide.pdf) (sorgente LaTeX in `src_pdf/study_guide.tex`)

---

## Piano di Studio Consigliato (4 Settimane)

| Settimana | Focus Principale | Attività Chiave |
| :---: | :--- | :--- |
| **Settimana 1** | Moduli 01 e 02 | Architettura SOC, ruoli Tier 1/2/3, modelli di deployment, Cyber Kill Chain e tassonomie di attacco |
| **Settimana 2** | Modulo 03 + Lab 01 | Architettura di logging (Windows, Linux, Network), centralizzazione e triage su log locali |
| **Settimana 3** | Moduli 04 e 05 + Lab 02 | Pipeline SIEM (collezione, normalizzazione, correlazione), tuning alert, CTI (STIX/TAXII, Pyramid of Pain) |
| **Settimana 4** | Modulo 06 + Lab 03 + Mock | Playbook IR, escalation Tier 1 → Tier 2, ripasso con Study Guide PDF e simulazione cronometrata |

### Strategia d'Esame
- **Gestione del tempo:** 180 minuti per 100 domande (~1,8 minuti a domanda). Marca le domande lunghe basate su log e tornaci nel secondo passaggio.
- **Mentalità SOC Analyst:** Scegli sempre l'azione proporzionata al ruolo Tier 1 (validazione, arricchimento, contenimento iniziale autorizzato o escalation documentata a Tier 2/IR).
- **Attenzione ai falsi positivi:** Prima di dichiarare un incidente critico, verifica sempre contesto, baseline dell'asset e correlazione tra più sorgenti.
