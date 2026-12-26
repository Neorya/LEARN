# Modulo 06 — Incident Response & Escalation Playbooks

Questo modulo copre il ciclo di vita dell'**Incident Response (IR)**, il triage operativo nel SOC, i playbook di risposta, le regole di escalation tra Tier 1, Tier 2 e CSIRT, e la gestione della documentazione post-incidente.

---

## 1. Ciclo di Vita dell'Incident Response (NIST SP 800-61 / EC-Council)

```text
+---------------+    +--------------------------+    +------------------------------+    +----------------------+
| 1. Preparation| -> | 2. Detection & Analysis  | -> | 3. Containment, Eradication  | -> | 4. Post-Incident     |
|               |    |    (Triage & Validation) |    |    & Recovery                |    |    Activity (Lessons)|
+---------------+    +--------------------------+    +------------------------------+    +----------------------+
        ^                                                                                           |
        +----------------------------------- Feedback & Tuning -------------------------------------+
```

1. **Preparation:** Definizione policy, playbook, canali di comunicazione out-of-band, backup testati, accessi e visibilità SIEM/EDR.
2. **Detection & Analysis:** Identificazione anomalie, triage degli alert, validazione, classificazione di severità e scoping iniziale.
3. **Containment, Eradication & Recovery:**
   - **Containment (Contenimento):** Isolare l'impatto a breve termine (es. quarantena host via EDR, blocco account compromesso) preservando le evidenze.
   - **Eradication (Eradicazione):** Rimuovere la causa radice (malware, persistenza, credenziali compromesse, vulnerabilità sfruttata).
   - **Recovery (Ripristino):** Riportare i sistemi in produzione da immagini pulite/backup verificati con monitoraggio rafforzato.
4. **Post-Incident Activity:** *Lessons Learned*, aggiornamento playbook/regole SIEM, chiusura formale e reportistica di compliance.

> **Trappola d'esame**: Mai spegnere bruscamente (*hard power-off*) un sistema compromesso durante il triage se si vogliono preservare le evidenze volatili in RAM (connessioni attive, processi in memoria). La prima misura di contenimento preferita è l'**isolamento di rete** (via EDR o VLAN di quarantena).

---

## 2. Flusso Operativo di Triage (Tier 1) e Prioritizzazione

Quando un analista Tier 1 prende in carico un alert dalla coda SIEM, segue una sequenza standard:

1. **Acknowledge & Ownership:** Prendere in carico il ticket per rispettare l'MTTA ed evitare lavoro duplicato.
2. **Validazione Iniziale:** Verificare campi chiave (timestamp UTC, asset, utente, sorgente/destinazione, azione bloccata vs consentita).
3. **Arricchimento (Enrichment):** Consultare CMDB (criticità asset), Active Directory (ruolo utente), TIP (reputazione indicatori) e log correlati.
4. **Classificazione (TP / FP / Benign TP):** Determinare se l'attività è legittima o sospetta.
5. **Azione o Escalation:** Applicare contenimento autorizzato da playbook oppure effettuare handover strutturato a Tier 2.

### Matrice di Prioritizzazione (Severità vs Criticità Asset)

| Severità Tecnica \ Criticità Asset | Asset Critico (DC, DB, ERP) | Asset Medio (Server Interno) | Asset Basso (Workstation Test) |
| :--- | :---: | :---: | :---: |
| **Alta** | **P1 — Critica (Immediata)** | **P2 — Alta** | **P3 — Media** |
| **Media** | **P2 — Alta** | **P3 — Media** | **P4 — Bassa** |
| **Bassa** | **P3 — Media** | **P4 — Bassa** | **P4 — Bassa** |

---

## 3. Playbook vs Runbook e Ruolo del SOAR

| Concetto | Definizione | Esempio nel SOC |
| :--- | :--- | :--- |
| **Playbook** | Guida strategico-operativa di risposta a una specifica categoria di incidente | *Phishing Response Playbook*, *Ransomware Containment Playbook* |
| **Runbook** | Procedura tecnica passo-passo (spesso automatizzabile) per eseguire una singola azione | Procedura per bloccare un utente in AD o isolare un host via console EDR |
| **SOAR** | Piattaforma di orchestrazione e automazione che esegue runbook/playbook ripetitivi | Arricchimento automatico di IP/hash su TIP e apertura ticket arricchito |

---

## 4. Escalation e Handover Tier 1 → Tier 2

Un buon handover evita che il Tier 2 debba ripetere l'indagine da zero. Ogni ticket escalato deve includere:
- **Incident ID e Timestamp (UTC)** dell'evento iniziale e della rilevazione.
- **Asset e Utenti coinvolti** (hostname, IP, reparto, criticità).
- **Sommario delle Evidenze:** Log rilevanti allegati, esito dell'arricchimento CTI e correlazioni osservate.
- **Azioni già intraprese:** Eventuali verifiche con l'utente o blocchi temporanei già applicati.
- **Domande aperte / Ipotesi iniziale:** Motivo chiaro dell'escalation.

### Escalation Funzionale vs Gerarchica
- **Funzionale (Tecnica):** Passaggio verso competenze più specialistiche (Tier 1 → Tier 2 → Tier 3 / Forensics / System Owners).
- **Gerarchica (Gestionale):** Notifica verso SOC Manager, CISO, Legal/DPO (es. in caso di data breach con obbligo di notifica GDPR entro 72 ore) o PR.

> **Trappola d'esame**: Se un incidente comporta un potenziale **data breach di dati personali** o impatta sistemi di produzione critici, oltre all'escalation tecnica verso Tier 2/IR è obbligatoria l'**escalation gerarchica** secondo il piano di comunicazione aziendale (Management, Legal/DPO).

---

## 5. Preservazione delle Evidenze e Chain of Custody

Quando un incidente può avere risvolti legali o disciplinari:
- Seguire l'**Order of Volatility** (RFC 3227): acquisire prima i dati più volatili (registri CPU/cache, RAM, stato di rete/processi) e poi quelli persistenti (disco, log remoti, backup).
- Calcolare **hash crittografici** (es. SHA-256) delle immagini/log esportati per dimostrarne l'integrità.
- Compilare la **Chain of Custody**: chi ha raccolto l'evidenza, quando, dove, come è stata conservata e a chi è stata trasferita.

---

## 6. Checklist Rapida Modulo 06
- [ ] Conosco le 4 macro-fasi NIST dell'Incident Response e la differenza tra Containment, Eradication e Recovery.
- [ ] So prioritizzare gli alert combinando severità tecnica e criticità dell'asset.
- [ ] Distinguo Playbook, Runbook e SOAR, nonché Escalation Funzionale vs Gerarchica.
- [ ] Conosco l'Order of Volatility e i requisiti della Chain of Custody.
