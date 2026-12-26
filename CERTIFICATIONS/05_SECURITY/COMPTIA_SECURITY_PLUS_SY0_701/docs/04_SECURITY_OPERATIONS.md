# Dominio 4 — Security Operations (28%)

Il Dominio 4 è il **più pesante dell'intero esame SY0-701 (28%)**. Copre la sicurezza operativa quotidiana: hardening, gestione asset e vulnerabilità, monitoraggio SIEM/SOAR/EDR, Identity & Access Management (IAM), automazione, Incident Response e Digital Forensics.

---

## 4.1 Tecniche di Sicurezza Operativa e Hardening

### Baseline di Sicurezza e Hardening
Una **Security Baseline** è la configurazione minima sicura standardizzata per un sistema (es. **CIS Benchmarks**, **DISA STIG**).
- **Hardening OS e Server**: rimozione servizi e porte inutili, disabilitazione account di default, abilitazione firewall host, patch automatiche, logging centralizzato, **SELinux / AppArmor** (Linux), **Group Policy (GPO)** (Windows).
- **Wireless Security**:
  - **WPA3-Personal (SAE — Simultaneous Authentication of Equals)**: resiste agli attacchi dizionario offline e garantisce Forward Secrecy.
  - **WPA3-Enterprise (802.1X + RADIUS + EAP-TLS)**: autenticazione tramite certificati digitali per ogni utente/dispositivo.
  - Evitare WEP, WPA, WPA2-TKIP e WPS; usare **Site Survey** e regolazione potenza RF per limitare la copertura fuori dall'edificio.
- **Mobile Device Management (MDM) & Deployment Models**:
  - **BYOD** (Bring Your Own Device), **COPE** (Corporate-Owned, Personally Enabled), **CYOD** (Choose Your Own Device), **COBO** (Corporate-Owned, Business Only).
  - Controlli MDM/UEM: containerizzazione dati aziendali, remote wipe, cifratura forzata, geofencing, rilevamento jailbreak/root, VPN always-on.
- **Application Security**: input validation, parametrized queries, code signing, sandboxing, static/dynamic code analysis (SAST/DAST).

---

## 4.2 Gestione degli Asset (Asset Management)

Il ciclo di vita degli asset garantisce visibilità completa ("non puoi proteggere ciò che non conosci"):
1. **Acquisition / Procurement**: valutazione di sicurezza del fornitore e conformità hardware/software.
2. **Assignment / Accounting**: inventario centralizzato (**CMDB**), etichettatura (asset tag), assegnazione di un proprietario (*asset owner*).
3. **Monitoring / Asset Tracking**: tracciamento MDM, scanner di rete per rilevare *rogue devices*.
4. **Disposal / Decommissioning**:
   - **Sanitization (NIST SP 800-88)**: *Clear* (sovrascrittura logica), *Purge* (degaussing per dischi magnetici, cryptographic erasure / crypto-shredding per SSD), *Destroy* (triturazione, incenerimento, polverizzazione).
   - **Certification of Destruction**: documento formale che attesta l'avvenuta distruzione conforme.
   - **Data Retention**: rispetto dei tempi legali minimi/massimi di conservazione prima della distruzione.

---

## 4.3 Vulnerability Management

### Ciclo di Gestione delle Vulnerabilità
```
1. Identification (Scan, Threat Feed, Bug Bounty, Audit)
        |
        v
2. Analysis & Prioritization (CVSS, Asset Criticality, Exploitability/EPSS, False Positives)
        |
        v
3. Remediation / Mitigation (Patching, Compensating Controls, Virtual Patching, Segmentation)
        |
        v
4. Validation (Rescan, Verification, Audit) & Reporting
```

### Tipi di Scansione e Standard
- **Credentialed (Authenticated) vs Non-Credentialed Scan**: la scansione autenticata accede al sistema con credenziali di sola lettura per ispezionare patch, registro e pacchetti locali (molto più accurata e con meno falsi negativi).
- **Passive vs Active Scanning**: passiva ascolta il traffico (sicura per OT/SCADA); attiva invia probe diretti.
- **CVE (Common Vulnerabilities and Exposures)**: identificativo univoco di una vulnerabilità (es. `CVE-2024-3094`).
- **CVSS (Common Vulnerability Scoring System)**: punteggio da `0.0` a `10.0`:
  - `0.1–3.9` Low | `4.0–6.9` Medium | `7.0–8.9` High | `9.0–10.0` Critical.
  - Composto da metriche *Base* (Attack Vector, Attack Complexity, Privileges Required, User Interaction, Scope, CIA Impact), *Temporal/Threat* ed *Environmental*.
- **SCAP (Security Content Automation Protocol)**: suite NIST per automatizzare gestione vulnerabilità e conformità (include CVE, CVSS, CPE, OVAL, XCCDF).
- **Threat Intelligence**: **OSINT** (fonti aperte), **ISAC** (Information Sharing and Analysis Centers), **STIX/TAXII** (formato e protocollo standard per scambiare IoC).

---

## 4.4 Security Alerting, Monitoring e Strumenti Operativi

### Ecosystem di Monitoraggio
- **SIEM (Security Information and Event Management)**: raccoglie, normalizza, aggrega e correla log da firewall, server, AD, EDR e cloud per generare alert e dashboard.
- **SOAR (Security Orchestration, Automation, and Response)**: estende il SIEM eseguendo **playbook automatizzati** (es. arricchimento IP su VirusTotal, isolamento automatico host su EDR, blocco IP su firewall).
- **EDR / XDR**: monitoraggio comportamentale continuo sugli endpoint (EDR) ed esteso a rete, email e cloud (XDR).
- **FIM (File Integrity Monitoring)**: rileva modifiche non autorizzate a file di sistema critici (es. `/etc/passwd`, binari di sistema) tramite confronto di hash.
- **Protocolli di Logging e Monitoraggio**:
  - **Syslog** (UDP 514, TCP/TLS 6514) per log Linux/network.
  - **Windows Event Viewer** (Security, System, Application logs).
  - **SNMPv3** (monitoraggio dispositivi con autenticazione e cifratura; evitare SNMPv1/v2c).
  - **NetFlow / IPFIX / sFlow**: metadati sui flussi di rete (IP sorgente/destinazione, porte, byte, durata) senza payload completo.
  - **Packet Capture (`tcpdump`, Wireshark)**: analisi approfondita del payload.
- **Email Security**:
  - **SPF (Sender Policy Framework)**: record DNS TXT che elenca gli IP autorizzati a inviare email per un dominio.
  - **DKIM (DomainKeys Identified Mail)**: firma crittografica dell'email verificabile tramite chiave pubblica pubblicata nel DNS.
  - **DMARC**: policy DNS che combina SPF e DKIM indicando al destinatario come gestire le email non conformi (`none`, `quarantine`, `reject`) e inviando report.

---

## 4.5 Identity and Access Management (IAM)

### Provisioning, Deprovisioning e Modelli di Accesso
- **Provisioning / Deprovisioning**: creazione tempestiva degli account all'assunzione e **revoca immediata** al licenziamento/cambio ruolo (*Access Recertification / Attestation* periodica).
- **Modelli di Controllo Accessi**:
  - **MAC (Mandatory Access Control)**: etichette di classificazione gestite dal sistema (ambito militare/governativo; es. SELinux).
  - **DAC (Discretionary Access Control)**: il proprietario dell'oggetto decide i permessi (es. permessi NTFS/Unix standard).
  - **RBAC (Role-Based Access Control)**: permessi assegnati a **ruoli** aziendali (es. "Analyst", "HR Manager").
  - **ABAC (Attribute-Based Access Control)**: decisioni dinamiche basate su attributi di soggetto, risorsa, azione e contesto (es. "solo dipendenti del reparto Finance, da laptop aziendale, tra le 08:00 e le 18:00").
  - **Rule-Based Access Control**: regole condizionali (es. ACL firewall).
- **PAM (Privileged Access Management)**:
  - **Just-in-Time (JIT)** e **Just-Enough-Access (JEA)**: elevazione temporanea dei privilegi solo quando serve.
  - **Password Vaulting**: rotazione automatica e registrazione delle sessioni amministrative (*session recording*).
  - **Ephemeral Credentials**: credenziali a breve scadenza generate dinamicamente.

### Autenticazione, MFA e Federazione
- **Fattori di Autenticazione**:
  1. *Something you know* (password, PIN).
  2. *Something you have* (smart card, token hardware FIDO2/YubiKey, app TOTP).
  3. *Something you are* (biometria: impronta, iride, volto).
  4. *(Opzionali)* *Somewhere you are* (geolocalizzazione), *Something you do* (comportamento/keystroke dynamics).
- **Federation & Single Sign-On (SSO)**:
  - **SAML 2.0**: formato **XML**; standard enterprise per SSO tra **Identity Provider (IdP)** e **Service Provider (SP)**.
  - **OAuth 2.0**: framework di **autorizzazione delegata** (usa JSON/REST e *Access Token*); consente a un'app di accedere a risorse senza condividere la password.
  - **OpenID Connect (OIDC)**: livello di **autenticazione** costruito sopra OAuth 2.0 (usa **ID Token** in formato **JWT**).
  - **LDAP / LDAPS (porta 389 / 636)**: interrogazione directory aziendali (Active Directory).
  - **Kerberos (porta 88)**: autenticazione basata su ticket simmetrici (TGT, Service Ticket) tramite **KDC** (AS + TGS).
  - **RADIUS** (UDP 1812/1813, cifra solo la password) vs **TACACS+** (TCP 49, separa AAA, cifra l'intero payload; preferito per amministrazione apparati di rete).

---

## 4.6 Automazione, Orchestrazione e Incident Response

### Automazione nella Sicurezza
- Casi d'uso: provisioning utenti, guard rail CI/CD, esecuzione playbook SOAR, ticketing automatico, patching programmato, rotazione credenziali.
- Benefici: velocità di risposta, riduzione errore umano, coerenza. Rischi: complessità, singolo punto di errore, propagazione rapida di bug/misconfigurazioni.

### Ciclo di Vita dell'Incident Response (PICERL — NIST SP 800-61)

| Fase | Obiettivo e Azioni Chiave |
| :--- | :--- |
| **1. Preparation** | Creare IR Plan, playbook, team CSIRT, jump bag, logging centralizzato, formazione ed esercitazioni |
| **2. Detection & Analysis (Identification)** | Identificare eventi anomali (SIEM/EDR), validare l'incidente, determinare scope e gravità, aprire il ticket IR |
| **3. Containment** | Fermare l'emorragia: isolamento rete/EDR dell'host compromesso, revoca sessioni/account, blocco IoC (breve termine e lungo termine) |
| **4. Eradication** | Rimuovere completamente la causa radice: eliminare malware, persistenza, account rogue e chiudere la vulnerabilità sfruttata |
| **5. Recovery** | Ripristinare sistemi puliti da backup verificati, applicare patch, monitorare attentamente al rientro in produzione |
| **6. Lessons Learned (Post-Incident Activity)** | Riunione post-mortem entro pochi giorni: analisi root cause, aggiornamento playbook/controlli e report finale |

### Digital Forensics
- **Legal Hold**: ordine formale di conservare tutti i dati/log/email rilevanti senza cancellarli.
- **Chain of Custody (Catena di Custodia)**: registro cronologico rigoroso che documenta chi ha raccolto, trasferito, analizzato e custodito ogni prova (data, ora, firma, hash SHA-256) per garantirne l'ammissibilità in tribunale.
- **Order of Volatility (RFC 3227)** — raccogliere dai dati **più volatili** ai **meno volatili**:
  1. Registri CPU e cache
  2. Tabella di routing, ARP cache, tabella dei processi, statistiche kernel e **memoria RAM**
  3. File system temporanei (`/tmp`)
  4. Dischi fissi / SSD (creare sempre una copia bit-a-bit usando un **write blocker** hardware e verificare l'hash!)
  5. Log remoti e dati di monitoraggio
  6. Configurazione fisica e topologia di rete
  7. Archivi e nastri di backup
- **Data Acquisition & Preservation**: acquisizione forense tramite `dd` / FTK Imager su copie di lavoro (mai analizzare l'originale), timestamp sincronizzati via **NTP**, **e-Discovery** e analisi dei metadati.

---

## 4.7 Comandi Rapidi & Trappole d'Esame (Dominio 4)

- **Verifica record Email Security (`dig`) e socket in ascolto (`ss`)**:
  ```bash
  dig +short TXT esempio.it | grep "v=spf1"
  dig +short TXT _dmarc.esempio.it
  ss -tulnp
  ```
- **Trappola classica (Sanitizzazione SSD)**: il *degaussing* non funziona sugli SSD; usare **Crypto-Shredding** (Purge) o distruzione fisica (Destroy).
- **Trappola classica (Containment vs Eradication)**: su un host compromesso attivo, **isola dalla rete prima** (Containment) e acquisisci RAM/processi; non formattare o spegnere subito.
- **Approfondimento completo**: consulta [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) per i diagrammi SAML/OIDC/Kerberos/802.1X, matrici IAM e playbook IR completi.
