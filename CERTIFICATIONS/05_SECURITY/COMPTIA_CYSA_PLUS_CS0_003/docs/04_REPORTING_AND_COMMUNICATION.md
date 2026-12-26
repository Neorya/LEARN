# Dominio 4 — Reporting and Communication (17%)

Il Dominio 4 rappresenta il **17%** dell'esame **CompTIA CySA+ (CS0-003)**. Anche se è il dominio con peso percentuale minore, le domande sono spesso molto dirette e rappresentano punti preziosi per superare la soglia di `750/900`. Copre la gestione degli stakeholder, la reportistica tecnica ed esecutiva, le metriche SOC/Vulnerability Management (**KPI, KRI, MTTD, MTTR, SLA**), la gestione delle comunicazioni durante un incidente e gli obblighi di compliance.

---

## 4.1 Comunicazione agli Stakeholder: Executive vs Technical Reporting

Un analista CySA+ deve adattare il linguaggio, il livello di dettaglio e le metriche in base al pubblico destinatario.

| Destinatario | Obiettivo del Report | Contenuto Appropriato | Cosa Evitare |
| :--- | :--- | :--- | :--- |
| **Executive / Board / CISO** | Decisioni strategiche, allocazione budget, gestione del rischio aziendale. | **Impatto sul business** (finanziario, reputazionale, operativo), trend di rischio nel tempo, stato compliance, raccomandazioni ad alto livello e costi/benefici. | Log grezzi, hash SHA-256, pacchetti PCAP, dettagli di configurazione firewall o gergo troppo tecnico. |
| **IT / System Administrators / DevOps** | Applicare patch, fix di codice e modifiche architetturali. | Asset specifici (hostname, IP, porta), CVE, **CVSS**, step di remediation chiari, versione target della patch, finestra di manutenzione e criteri di verifica. | Analisi finanziarie astratte o report generici privi di indicazioni azionabili. |
| **SOC / CSIRT / Threat Intel** | Rilevamento, contenimento e hunting continuo. | IoC/IoA, TTPs mappati su MITRE ATT&CK, regole YARA/Sigma, query SIEM, timeline dettagliata (UTC) e analisi root cause tecnica. | Sintesi troppo superficiali che omettono gli artefatti necessari alla detection. |
| **Legal / PR / HR / Regolatori** | Gestione obblighi normativi, notifiche di data breach e tutela reputazionale. | Fatti verificati (mai speculazioni!), tipologia di dati coinvolti (PII, PHI, PCI), numero stimato di interessati, timeline oggettiva e misure di contenimento adottate. | Ipotesi non confermate sull'attribuzione (*"è stato sicuramente il gruppo APT X"*) o ammissioni di colpa premature. |

> **Trappola d'esame**: In caso di sospetto **Insider Threat** o coinvolgimento di un dipendente in un incidente, l'analista deve coordinarsi con **HR (Human Resources)** e **Legal** seguendo la catena di comando stabilita dall'IRP, **senza mai avvisare il dipendente sospettato** né pubblicare dettagli su canali chat aziendali non protetti. Per le comunicazioni verso l'esterno (media, clienti, autorità), il punto di contatto autorizzato è **PR / Corporate Communications / Legal**, mai il singolo analista SOC.

---

## 4.2 Metriche Chiave di Sicurezza: KPI, KRI, SLA e SLO

### Distinzione tra KPI e KRI
- **KPI (Key Performance Indicator)**: Misura quanto **efficacemente** un processo o team sta operando (*prestazione operativa*).
  - Esempi: `% di sistemi patchati entro SLA`, `MTTD`, `MTTR`, `tasso di falsi positivi`, `numero di playbook automatizzati`.
- **KRI (Key Risk Indicator)**: Segnale anticipatore che misura il **livello di esposizione al rischio** dell'organizzazione e avvisa quando ci si avvicina alla soglia di tolleranza (*risk appetite*).
  - Esempi: `Numero di vulnerabilità critiche esposte su Internet non patchate da >30 giorni`, `% di utenti che cliccano su simulazioni di phishing`, `numero di sistemi End-of-Life (EoL) in produzione`, `account privilegiati senza MFA`.

### Metriche Temporali di Incident Response

```
  [Compromissione] ─────── Dwell Time ───────► [Rilevamento] ──► [Contenimento] ──► [Ripristino]
         │                                           │                  │                 │
         ├────────────────── MTTD ───────────────────┤                  │                 │
         │                                           ├────── MTTC ──────┤                 │
         │                                           ├─────────────── MTTR ───────────────┤
```

| Metrica | Significato | Formula / Scopo | Come Migliorarla |
| :--- | :--- | :--- | :--- |
| **MTTD** (*Mean Time to Detect*) | Tempo medio tra l'inizio dell'attacco e il rilevamento. | $\frac{\sum (T_{\text{detect}} - T_{\text{compromise}})}{N}$ | Migliore visibilità SIEM/EDR, Threat Hunting, regole comportamentali. |
| **MTTA** (*Mean Time to Acknowledge*) | Tempo medio tra la generazione dell'alert e la presa in carico da parte di un analista. | $\frac{\sum (T_{\text{ack}} - T_{\text{alert}})}{N}$ | Riduzione alert fatigue, tuning falsi positivi, turnazione SOC 24/7. |
| **MTTC** (*Mean Time to Contain*) | Tempo medio dal rilevamento al contenimento effettivo della minaccia. | $\frac{\sum (T_{\text{contain}} - T_{\text{detect}})}{N}$ | Playbook **SOAR**, isolamento host EDR automatizzato. |
| **MTTR** (*Mean Time to Respond / Remediate / Recover*) | Tempo medio per contenere, eradicare e ripristinare il servizio dopo il rilevamento. | $\frac{\sum (T_{\text{recover}} - T_{\text{detect}})}{N}$ | Backup testati, Golden Images, runbook chiari, automazione SOAR. |
| **Dwell Time** | Tempo totale in cui un attaccante rimane non rilevato all'interno della rete. | $T_{\text{detect}} - T_{\text{initial\_access}}$ | UEBA, EDR, NDR, Threat Hunting proattivo. |
| **SLA / SLO / MOU** | **SLA**: Accordo vincolante (es. patch Critical entro 7 giorni). **SLO**: Obiettivo interno. **MOU**: Accordo tra parti/dipartimenti senza vincolo contrattuale rigido. | Monitoraggio della conformità operativa (es. `% vulnerabilità Critical chiuse entro SLA`). | Escalation automatica, prioritization risk-based. |

---

## 4.3 Struttura di un Vulnerability Management Report Efficace

Un report di Vulnerability Management maturo deve includere:
1. **Executive Summary**: Punteggio di rischio complessivo, trend rispetto al mese precedente (nuove vs risolte vs scadute rispetto a SLA), top 3 rischi critici.
2. **Scope e Metodologia**: Elenco subnet/asset scansionati, tipo di scansione (credentialed/agent), data/ora e eventuali esclusioni o inibitori.
3. **Analisi Dettagliata dei Risultati**: Ordinati per **rischio effettivo** (non solo CVSS grezzo), con CVE, asset affetti, evidenze di validazione, stato KEV/EPSS.
4. **Piano di Remediation e Compensating Controls**: Azioni raccomandate, owner assegnato, scadenza SLA e eventuali eccezioni documentate (*Risk Acceptance*).
5. **Actionable Insights & Root Cause**: Invece di elencare 500 singole CVE, raggrupparle per causa comune (es. *"L'aggiornamento di Apache HTTPd alla 2.4.x risolve 42 vulnerabilità su 18 server"*).

### Inibitori alla Remediation (Remediation Inhibitors)
- **Proprietary / Legacy Systems**: Applicazioni che non supportano OS recenti o patch del vendor.
- **Change Management & Downtime**: Finestre di manutenzione rigide su sistemi mission-critical (es. sanità, finanza, manufacturing 24/7).
- **Mancanza di Ownership (Orphaned Assets)**: Sistemi senza un responsabile IT/Business chiaro.
- **SLA / Contratti di terze parti**: Software gestito da fornitori esterni che ritardano il rilascio di fix.

---

## 4.4 Compliance, Privacy e Obblighi di Notifica

| Normativa / Standard | Ambito di Applicazione | Requisiti Principali per CySA+ |
| :--- | :--- | :--- |
| **GDPR** (UE) | Dati personali (PII) dei residenti UE. | Notifica del data breach all'autorità garante entro **72 ore** dalla scoperta; principio di minimizzazione e diritto all'oblio. |
| **PCI-DSS** | Organizzazioni che trattano dati di carte di pagamento (CHD/PAN). | Scansioni trimestrali interne ed esterne (**ASV**), segmentazione CDE, logging centralizzato con retention di almeno 1 anno (3 mesi subito disponibili), WAF/code review. |
| **HIPAA** (USA) | Dati sanitari protetti (**ePHI**). | Controlli tecnici, fisici e amministrativi di sicurezza; notifica breach (60 giorni per violazioni rilevanti). |
| **SOX** (Sarbanes-Oxley) | Aziende quotate in borsa (USA) — integrità finanziaria. | Audit trail immutabili, separazione dei compiti (SoD), gestione rigorosa dei cambiamenti IT sui sistemi finanziari. |
| **ISO/IEC 27001 / NIST CSF** | Framework di gestione della sicurezza delle informazioni. | Approccio basato sul rischio, miglioramento continuo, 6 funzioni NIST CSF 2.0 (*Govern, Identify, Protect, Detect, Respond, Recover*). |

---

## 4.5 Gestione delle Comunicazioni di Crisi (Out-of-Band)

Durante un incidente grave (es. compromissione Active Directory, ransomware o accesso dell'attaccante a Microsoft 365/Exchange):
- **Mai usare i canali compromessi** (email aziendale, Teams/Slack aziendali) per coordinare la risposta: l'attaccante potrebbe leggere il piano di contenimento in tempo reale!
- Attivare **Out-of-Band (OOB) Communications**: telefonia cellulare dedicata, app cifrate esterne (es. Signal), bridge telefonico di emergenza o tenant di emergenza separato, definiti preventivamente nella fase di **Preparation**.

> **Trappola d'esame**: Se una domanda descrive un attacco in cui l'attaccante ha compromesso il server Exchange o il tenant email aziendale, e chiede come il CSIRT deve coordinarsi con il management, la risposta corretta è sempre utilizzare un **canale Out-of-Band (OOB)** pre-approvato.
