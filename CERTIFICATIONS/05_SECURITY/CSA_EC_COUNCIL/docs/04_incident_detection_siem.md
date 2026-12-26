# Modulo 04 — Incident Detection with SIEM

Il **SIEM (Security Information and Event Management)** è la piattaforma centrale del SOC. Questo modulo rappresenta il peso maggiore dell'esame CSA (~25%) e copre architettura, pipeline di ingestione, normalizzazione, correlazione, use cases e riduzione dei falsi positivi.

---

## 1. Architettura e Pipeline SIEM

Un SIEM moderno combina **SIM** (archiviazione storica, reporting, compliance) e **SEM** (monitoraggio real-time, correlazione e alerting).

```text
[ Log Sources ] -> [ Collection ] -> [ Parsing & Normalization ] -> [ Aggregation & Enrichment ]
     (Host,            (Agent /           (Common Schema:                (Deduplica, GeoIP,
    Net, Cloud)       Agentless)          CEF / LEEF / ECS)               Asset DB, CTI)
                                                                               |
                                                                               v
[ Dashboards & Ticketing ] <--- [ Alerting ] <--- [ Correlation Engine ] <--- [ Indexing/Storage ]
```

### Fasi Critiche della Pipeline
1. **Collection:** Raccolta **Agent-based** (software installato sull'endpoint, supporto buffering locale e filtri) vs **Agentless** (Syslog, WMI/WEF, API cloud).
2. **Parsing & Normalization:** Estrazione dei campi da log eterogenei e mappatura verso uno schema comune (es. `src_ip`, `dst_ip`, `user`, `action`), utilizzando formati standard come **CEF** (Common Event Format) o **LEEF**.
3. **Aggregation (Deduplication):** Raggruppamento di eventi identici ravvicinati per ridurre volume di storage e carico di elaborazione (EPS — *Events Per Second*).
4. **Enrichment:** Aggiunta di contesto (criticità dell'asset da CMDB, reparto dell'utente da AD, reputazione IP da feed CTI).
5. **Correlation:** Applicazione di regole logiche o statistiche per collegare eventi separati in un alert significativo.

| Modalità di Raccolta | Pro | Contro | Quando usarla |
| :--- | :--- | :--- | :--- |
| **Agent-Based** | Buffering locale, compressione, cifratura nativa, visibilità profonda | Overhead di gestione/aggiornamento agenti | Server critici, endpoint Windows/Linux |
| **Agentless** | Nessun software sull'host, deploy rapido | Rischio perdita log se la rete cade (specie UDP), minor filtro | Apparati di rete (firewall, switch, router), SaaS via API |

---

## 2. Regole di Correlazione e Use Cases Principali

Una regola di correlazione SIEM si basa tipicamente su uno dei seguenti approcci:
- **Rule-Based (Soglia / Sequenza):** Es. *N* tentativi di login falliti seguiti da un login riuscito dallo stesso IP in una finestra di 5 minuti.
- **Vulnerability-Contextualized:** Correlazione tra un tentativo di attacco rilevato da IDS e la reale presenza della vulnerabilità sull'asset target (da scanner VA).
- **Statistical / Behavioral (UEBA):** Rilevazione di deviazioni rispetto alla *baseline* storica di un utente o host (es. accesso da posizione geografica impossibile o picco anomalo di dati trasferiti).

### Esempi Concettuali di Use Case SIEM
1. **Autenticazione Anomala:** Molteplici fallimenti su account diversi dalla stessa sorgente (*password spraying*) o login riuscito dopo numerosi errori (*brute-force*).
2. **Accesso Privilegiato Fuori Policy:** Uso di account amministrativi fuori orario lavorativo o su sistemi non autorizzati.
3. **Trasferimento Dati Anomalo:** Volume insolitamente alto di traffico in uscita verso destinazioni esterne non categorizzate.

```text
# Pseudo-query SIEM generica (stile SPL / KQL concettuale) per triage autenticazioni fallite
index=auth_logs action="failure"
| stats count as failed_attempts, dc(user) as distinct_users by src_ip
| where failed_attempts >= 15 OR distinct_users >= 5
| sort -failed_attempts
```

> **Trappola d'esame**: Prima di scrivere o attivare nuove regole di correlazione, assicurati sempre che **normalizzazione** e **sincronizzazione temporale (NTP)** funzionino correttamente; regole perfette su campi non normalizzati o timestamp disallineati producono falsi negativi.

---

## 3. Matrice di Confusione e Riduzione dei Falsi Positivi

| Classificazione | Minaccia Reale Presente | Nessuna Minaccia Reale |
| :--- | :--- | :--- |
| **Alert Generato** | **True Positive (TP)** — Rilevazione corretta | **False Positive (FP)** — Falso allarme (rumore) |
| **Nessun Alert** | **False Negative (FN)** — Minaccia mancata (rischio critico) | **True Negative (TN)** — Traffico normale ignorato |

### Tecniche di SIEM Tuning
- **Baseline & Whitelisting Mirato:** Escludere account di servizio noti o scanner di vulnerabilità autorizzati (usando combinazioni specifiche come `src_ip + user + finestra oraria`, mai esclusioni troppo ampie).
- **Aggiustamento delle Soglie:** Calibrare conteggi e finestre temporali in base ai volumi reali dell'organizzazione.
- **Asset Criticality Weighting:** Aumentare la priorità degli alert che coinvolgono Domain Controller, database finanziari o server esposti.
- **Feedback Loop Tier 1 → Engineering:** Ogni chiusura di FP ricorrente deve generare una richiesta di tuning della regola.

> **Trappola d'esame**: Un **False Negative (FN)** è operativamente più pericoloso di un **False Positive (FP)** perché implica una compromissione reale non rilevata; tuttavia, un eccesso incontrollato di FP porta all'*alert fatigue*, che indirettamente causa FN.

---

## 4. Checklist Rapida Modulo 04
- [ ] Conosco l'ordine esatto della pipeline SIEM (Collection → Parsing/Normalization → Aggregation/Enrichment → Correlation → Alerting).
- [ ] So scegliere tra raccolta Agent-based e Agentless.
- [ ] Distinguo TP, FP, TN, FN e conosco le tecniche corrette di tuning senza creare punti ciechi.
- [ ] Comprendo il ruolo di UEBA e della correlazione basata su contesto di vulnerabilità.
