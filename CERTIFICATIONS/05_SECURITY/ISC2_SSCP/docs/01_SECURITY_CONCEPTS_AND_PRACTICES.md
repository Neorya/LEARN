# Dominio 1 — Security Concepts and Practices (16%)

Il Dominio 1 stabilisce il codice etico professionale, i pilastri della sicurezza delle informazioni, l'implementazione pratica dei controlli di sicurezza, la governance operativa, il Change Management e la gestione degli asset.

---

## 1.1 ISC2 Code of Ethics

Ogni candidato e certificato ISC2 è vincolato ai **4 Canoni del Codice Etico**, elencati in **rigoroso ordine di priorità** (in caso di conflitto, il canone superiore prevale sempre su quello inferiore):

1. **Protect society, the common good, necessary public trust and confidence, and the infrastructure.** *(La sicurezza della vita umana e della società prevale su tutto, anche sul datore di lavoro!)*
2. **Act honorably, honestly, justly, responsibly, and legally.**
3. **Provide diligent and competent service to principals.** *(Principals = datori di lavoro e clienti).*
4. **Advance and protect the profession.**

> **Nota d'esame**: Se un'azienda chiede a un practitioner SSCP di nascondere una vulnerabilità critica in un dispositivo medico o di falsificare un audit normativo, il Canone 1 e il Canone 2 prevalgono sul Canone 3 (lealtà al datore di lavoro).

---

## 1.2 Concetti Fondamentali della Sicurezza

### Triade CIA + Estensioni Operative
- **Confidentiality (Riservatezza)**: protezione contro la divulgazione non autorizzata (cifratura, controllo accessi, steganografia, mascheramento).
- **Integrity (Integrità)**: protezione contro modifiche non autorizzate o accidentali (hash crittografici, HMAC, firme digitali, controllo versioni, FIM, validazione input).
- **Availability (Disponibilità)**: accesso affidabile e tempestivo per gli utenti autorizzati (ridondanza, clustering, RAID, backup, UPS, protezione DDoS).
- **Authenticity**: garanzia che un'entità o un messaggio siano genuini.
- **Non-Repudiation**: impossibilità di negare la paternità di un'azione (firma digitale + audit log protetti).
- **Privacy**: protezione dei dati personali (PII/PHI) secondo principi di minimizzazione, consenso, limitazione delle finalità e trasparenza (es. GDPR, ISO 27701).
- **Accountability**: riconducibilità univoca di ogni azione a un'identità individuale (nessun account condiviso per gli admin!).

---

## 1.3 Classificazione e Selezione dei Controlli di Sicurezza

### Per Natura (Categoria)
1. **Technical (Logical)**: implementati in sistemi/reti (firewall, EDR, MFA, crittografia, ACL, IDS/IPS).
2. **Administrative (Managerial)**: policy, standard, procedure, formazione, background check, separazione dei compiti.
3. **Physical**: recinzioni, badge, mantrap, CCTV, serrature, sistemi antincendio, HVAC.

### Per Funzione (Obiettivo)
- **Preventive**: bloccano l'evento prima che accada (firewall, MFA, mantrap).
- **Detective**: individuano l'evento durante o dopo (SIEM, IDS, log di audit, CCTV, FIM).
- **Corrective**: rimediano e ripristinano dopo l'evento (patch di emergenza, ripristino backup, isolamento EDR).
- **Deterrent**: scoraggiano l'attaccante (banner legali, cartelli di sorveglianza, luci perimetrali).
- **Recovery**: riportano i sistemi alla piena operatività (DRP, cold/warm/hot site).
- **Compensating**: sostituiscono un controllo primario non fattibile (segmentazione + WAF per server legacy non patchabile).

> **Defense in Depth (Layered Security)**: combinare controlli multipli e indipendenti (fisici, di rete, host, applicativi, dati) affinché il fallimento di un singolo strato non comprometta l'intero sistema.

---

## 1.4 Governance Operativa e Documentazione

- **Policy**: mandato obbligatorio di alto livello del senior management (definisce *cosa* e *perché*).
- **Standard**: requisito obbligatorio tecnico e misurabile (definisce *come* in termini di configurazione minima, es. TLS 1.3, AES-256).
- **Baseline**: punto di riferimento minimo di configurazione sicura per un sistema specifico (es. CIS Benchmark per Ubuntu 24.04).
- **Procedure (SOP)**: istruzioni passo-passo dettagliate e ripetibili per gli operatori.
- **Guideline**: raccomandazioni flessibili e best practice non vincolanti.

### Principi Operativi di Sicurezza
- **Least Privilege**: concedere solo i permessi strettamente necessari per svolgere la propria mansione.
- **Need-to-Know**: limitare l'accesso ai dati solo a chi ha una necessità operativa legittima.
- **Separation of Duties (SoD)**: dividere un'attività critica tra due o più persone per prevenire frodi o errori (es. chi sviluppa il codice non lo promuove in produzione).
- **Dual Control / Two-Person Integrity**: richiede la presenza/approvazione simultanea di due operatori (es. apertura cassaforte HSM o rilascio chiavi Root CA).
- **Job Rotation & Mandatory Vacation**: rotazione degli incarichi e ferie obbligatorie per scoprire frodi nascoste o dipendenze da singoli individui.

---

## 1.5 Gestione degli Asset, Change e Configuration Management

### Asset Management
- Inventario completo di asset hardware, software, dati e cloud (**CMDB**).
- Classificazione dei dati (*Public, Internal, Confidential, Restricted*) e assegnazione dei ruoli (**Data Owner** vs **Data Custodian**).
- **Data Lifecycle**: Create $\rightarrow$ Store $\rightarrow$ Use $\rightarrow$ Share $\rightarrow$ Archive $\rightarrow$ Destroy (sanitizzazione NIST SP 800-88).

### Change Management & Configuration Management
- **Change Request (RFC)** $\rightarrow$ **Impact & Security Analysis** $\rightarrow$ **CAB Approval** $\rightarrow$ **Testing in Staging** $\rightarrow$ **Implementation in Maintenance Window** $\rightarrow$ **Verification & Documentation**.
- Deve sempre esistere un **Rollback / Backout Plan** testato.
- **Emergency Change**: procedura accelerata per patch zero-day critiche, seguita comunque da revisione e documentazione post-facto del CAB.
- **Configuration Drift**: deviazione graduale rispetto alla baseline approvata; mitigata tramite **IaC** (Terraform, Ansible) e scansioni di conformità continue.

---

## 1.6 Security Awareness e Cultura della Sicurezza

- **Awareness**: sensibilizzazione generale di tutti i dipendenti (riconoscimento phishing, social engineering, gestione sicura password e dispositivi).
- **Training**: formazione tecnica mirata a ruoli specifici (es. sviluppatori su OWASP, amministratori su hardening).
- **Education**: percorso approfondito per professionisti della sicurezza (lauree, certificazioni).
- **Metriche di efficacia**: riduzione del tasso di clic nelle simulazioni phishing, aumento delle segnalazioni spontanee al SOC, tasso di completamento dei moduli.
