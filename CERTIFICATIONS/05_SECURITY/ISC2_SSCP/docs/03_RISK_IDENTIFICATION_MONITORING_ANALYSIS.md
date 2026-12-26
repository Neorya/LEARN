# Dominio 3 — Risk Identification, Monitoring, and Analysis (15%)

Il Dominio 3 copre la gestione operativa del rischio, la valutazione delle vulnerabilità, il monitoraggio continuo, l'analisi dei log e la correlazione degli eventi di sicurezza.

---

## 3.1 Fondamenti di Risk Management

### Relazione tra Concetti Chiave
- **Asset**: qualsiasi risorsa di valore per l'organizzazione (dati, server, reputazione, persone).
- **Threat (Minaccia)**: qualsiasi evento o attore con potenziale di causare danno (es. ransomware, incendio, errore umano).
- **Vulnerability (Vulnerabilità)**: debolezza o assenza di controllo che può essere sfruttata da una minaccia.
- **Risk (Rischio)**: probabilità che una minaccia sfrutti una vulnerabilità moltiplicata per l'impatto risultante:
  $$\text{Risk} = \text{Likelihood} \times \text{Impact}$$
- **Risk Appetite vs Risk Tolerance**: l'*appetite* è la propensione strategica al rischio; la *tolerance* è la deviazione accettabile su singoli sistemi.
- **Inherent Risk vs Residual Risk**: rischio prima dei controlli vs rischio residuo dopo l'implementazione dei controlli.

### Analisi Qualitativa vs Quantitativa

| Aspetto | Analisi Qualitativa | Analisi Quantitativa |
| :--- | :--- | :--- |
| **Metodo** | Matrici (Alto/Medio/Basso), scenari, metodo Delphi | Valori monetari oggettivi e statistiche storiche |
| **Pro** | Rapida, non richiede dati finanziari esatti | Facilita l'analisi Cost-Benefit (ROI) per il management |
| **Contro** | Soggettiva, difficile calcolare il ROI dei controlli | Complessa, richiede stime affidabili di AV, EF, ARO |

**Formule Quantitative Fondamentali**:
$$\text{SLE} = \text{AV} \times \text{EF}$$
$$\text{ALE} = \text{SLE} \times \text{ARO}$$
$$\text{Valore Netto Controllo} = (\text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}}) - \text{ACS}$$

### Opzioni di Trattamento del Rischio
1. **Mitigate (Reduce)**: applicare controlli tecnici, fisici o amministrativi.
2. **Transfer (Share)**: assicurazione cyber o outsourcing (l'accountability resta comunque in capo all'azienda).
3. **Avoid**: interrompere o non avviare l'attività rischiosa.
4. **Accept**: accettazione formale documentata del rischio residuo (solo se entro il Risk Appetite).

### Framework di Gestione del Rischio
- **NIST RMF (SP 800-37)**: Prepare $\rightarrow$ Categorize $\rightarrow$ Select $\rightarrow$ Implement $\rightarrow$ Assess $\rightarrow$ Authorize $\rightarrow$ Monitor.
- **ISO/IEC 31000** e **ISO/IEC 27005**: standard internazionali per il Risk Management.

---

## 3.2 Security Assessment e Vulnerability Management

### Vulnerability Assessment vs Penetration Testing
- **Vulnerability Scanning**: processo automatizzato per identificare vulnerabilità note, patch mancanti e misconfigurazioni (es. OpenVAS, Nessus, Qualys).
  - *Credentialed Scan*: accede all'host con credenziali dedicate; riduce drasticamente falsi positivi e falsi negativi.
  - *Non-Credentialed Scan*: simula la vista di un attaccante esterno senza credenziali.
- **Penetration Testing**: simulazione autorizzata di un attacco reale per verificare l'**effettiva sfruttabilità** (*exploitability*) delle vulnerabilità e concatenarle (*attack chaining*). Richiede sempre **autorizzazione scritta** e **Rules of Engagement (RoE)**.

### Standard e Prioritizzazione
- **CVE** (identificatore univoco), **CWE** (classe di debolezza software), **CVSS v3.1/v4.0** (gravità 0.0–10.0), **EPSS** (*Exploit Prediction Scoring System* — stima la probabilità di sfruttamento attivo).
- **Falsi Positivi vs Falsi Negativi**:
  - *False Positive*: alert generato su attività legittima (genera *alert fatigue*).
  - *False Negative*: minaccia reale non rilevata (**molto più pericoloso** per la sicurezza!).
- **Remediation**: Patching, Hardening, Compensating Controls (es. Virtual Patching WAF) o Risk Acceptance documentata.

---

## 3.3 Continuous Monitoring, SIEM e Analisi dei Log

### Architettura di Logging Sicura
1. **Raccolta centralizzata**: inviare tutti i log (OS, AD, Firewall, IDS/IPS, Proxy, CloudTrail, DB) a un server centrale protetto.
2. **Sincronizzazione Temporale (NTP)**: indispensabile per correlare eventi su sistemi diversi e ricostruire timeline forensi accurate.
3. **Protezione dei Log**: cifratura in transito (Syslog over TLS — TCP 6514), storage **WORM / immutabile** (append-only) e accesso *least privilege* affinché un attaccante non possa cancellare le proprie tracce.
4. **Log Retention**: conservazione conforme a policy aziendali e obblighi legali/normativi.

### Tecnologie di Monitoraggio
- **SIEM (Security Information and Event Management)**: aggregazione, normalizzazione, indicizzazione, regole di correlazione e alerting in tempo reale.
- **SOAR**: orchestrazione e automazione della risposta tramite playbook.
- **UEBA (User and Entity Behavior Analytics)**: utilizza Machine Learning per creare una baseline comportamentale di utenti/dispositivi e rilevare anomalie (es. insider threat, account compromessi che scaricano volumi insoliti di file alle 03:00).
- **FIM (File Integrity Monitoring)**: monitora hash e permessi di file critici di sistema.
- **Network Monitoring**: **NetFlow / IPFIX** (metadati di traffico), **Full Packet Capture (PCAP)**, **IDS/IPS** (Signature-based vs Anomaly-based vs Heuristic-based).
- **Threat Intelligence**: consumo di feed **IoC** (IP, domini, hash) e **TTP** (*MITRE ATT&CK*) tramite formati **STIX/TAXII**.
