# CompTIA Security+ (SY0-701) — Simulazione d'Esame Completa (26 Domande + Scenari PBQ)

Metti alla prova la tua preparazione sui 5 domini ufficiali SY0-701. Le domande 1–18 coprono i fondamenti e gli scenari standard; le **domande 19–26** propongono scenari avanzati ad alta difficoltà (inclusi **casi pratici in stile PBQ** e troubleshooting). Per ogni domanda, seleziona la risposta migliore prima di espandere la soluzione ragionata.

---

### Domanda 1 (Dominio 1 — Security Controls)
Un'azienda dispone di un'applicazione industriale legacy non più supportata dal produttore e impossibile da aggiornare. Per ridurre il rischio, il team di sicurezza isola il server in una VLAN dedicata senza accesso a Internet e posiziona un IPS inline davanti al segmento. Che tipo di controllo rappresenta questa soluzione rispetto al patching?
- A) Deterrent
- B) Compensating
- C) Directive
- D) Corrective

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Compensating**
Un controllo **compensativo** viene implementato come alternativa quando il controllo primario (il patching del sistema) non è tecnicamente o economicamente attuabile. Isolamento VLAN + IPS compensano la vulnerabilità non patchabile.
</details>

---

### Domanda 2 (Dominio 1 — Zero Trust)
Nell'architettura Zero Trust (NIST SP 800-207), quale componente del Data Plane ha il compito diretto di stabilire, monitorare e terminare fisicamente la connessione tra un soggetto e la risorsa aziendale sulla base delle istruzioni ricevute dal Policy Administrator?
- A) Policy Engine (PE)
- B) Policy Enforcement Point (PEP)
- C) Threat Intelligence Feed
- D) Identity Provider (IdP)

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Policy Enforcement Point (PEP)**
Il **PEP** risiede nel Data Plane ed esegue concretamente l'apertura o la chiusura del canale di comunicazione su istruzione del **Policy Administrator (PA)** (Control Plane), mentre il **Policy Engine (PE)** prende la decisione logica.
</details>

---

### Domanda 3 (Dominio 1 — Crittografia & PKI)
Un amministratore web vuole velocizzare la verifica dello stato di revoca dei certificati TLS da parte dei browser dei clienti, evitando che i client contattino direttamente i server della CA e migliorando così sia latenza sia privacy. Quale tecnologia deve abilitare sul web server?
- A) CRL Distribution Point
- B) OCSP Stapling
- C) Key Escrow
- D) Certificate Pinning

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) OCSP Stapling**
Con **OCSP Stapling**, è il web server a interrogare periodicamente il responder OCSP della CA e ad allegare ("pinzare") la risposta firmata e marcata temporalmente direttamente nell'handshake TLS. I browser verificano subito lo stato senza contattare terze parti.
</details>

---

### Domanda 4 (Dominio 1 — Password Storage)
Durante un audit di sicurezza emerge che il database applicativo salva le password degli utenti usando `SHA-256` puro senza valori casuali aggiuntivi. Quale attacco è reso molto più efficace da questa configurazione e qual è la mitigazione più appropriata?
- A) Rainbow Table attack; usare salting univoco + Argon2/bcrypt
- B) Replay attack; usare TLS 1.3
- C) Downgrade attack; usare HMAC-SHA256
- D) Buffer Overflow; usare AES-256-GCM

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: A) Rainbow Table attack; usare salting univoco + Argon2/bcrypt**
Senza **salt**, due password identiche producono lo stesso hash e sono vulnerabili a tabelle precalcolate (**rainbow tables**). Inoltre SHA-256 è troppo veloce per le password: serve un algoritmo di *key stretching* memory-hard come **Argon2** o **bcrypt**.
</details>

---

### Domanda 5 (Dominio 2 — Social Engineering)
Un attaccante compromette un forum di settore molto frequentato dagli ingegneri di un'azienda aerospaziale e vi inserisce un exploit drive-by mirato. Come si definisce questa tecnica di attacco?
- A) Whaling
- B) Pretexting
- C) Watering Hole
- D) Typosquatting

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: C) Watering Hole**
Un attacco **Watering Hole** consiste nel compromettere un sito web legittimo abitualmente visitato dal gruppo target (la "pozza d'acqua"), attendendo che le vittime vi accedano spontaneamente.
</details>

---

### Domanda 6 (Dominio 2 — Application Vulnerabilities)
Un analista rileva nei log del web server numerose richieste con payload simili a `' OR '1'='1' --` nel parametro `username` del form di login. Qual è il controllo più efficace a livello di codice per eliminare alla radice questa vulnerabilità?
- A) Implementare cookie `SameSite=Strict`
- B) Utilizzare Parameterized Queries (Prepared Statements)
- C) Abilitare HSTS sul web server
- D) Disabilitare il caching HTTP

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Utilizzare Parameterized Queries (Prepared Statements)**
Il payload indica un attacco di **SQL Injection (SQLi)**. Le **Parameterized Queries** separano rigorosamente la struttura della query SQL dai dati forniti dall'utente, impedendo che l'input venga interpretato come comando SQL.
</details>

---

### Domanda 7 (Dominio 2 — Password Attacks)
I log di Active Directory mostrano un singolo tentativo di login fallito con la stessa password (`Autunno2026!`) eseguito su 450 account aziendali diversi nell'arco di 10 minuti, senza far scattare alcuna policy di account lockout. Di quale attacco si tratta?
- A) Credential Stuffing
- B) Password Spraying
- C) Dictionary Attack mirato
- D) Pass-the-Hash

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Password Spraying**
Il **Password Spraying** ("spruzzatura") testa una o pochissime password comuni su centinaia di account diversi in modo orizzontale, aggirando deliberatamente le soglie di blocco account (lockout).
</details>

---

### Domanda 8 (Dominio 3 — Cloud Shared Responsibility)
Un'azienda migra il proprio CRM aziendale su una piattaforma **SaaS** (es. Salesforce o Microsoft 365). Di quali aspetti rimane comunque responsabile il cliente secondo lo Shared Responsibility Model?
- A) Patching del sistema operativo dei server e sicurezza fisica del data center
- B) Configurazione degli hypervisor e firewall perimetrale del provider
- C) Classificazione dei dati, gestione delle identità/accessi (IAM) e configurazione di sicurezza del tenant
- D) Nessuno, nel modello SaaS il provider è responsabile del 100% della sicurezza

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: C) Classificazione dei dati, gestione delle identità/accessi (IAM) e configurazione di sicurezza del tenant**
In ogni modello cloud (incluso SaaS), il cliente resta sempre responsabile dei propri dati, degli account utente, dell'MFA, dei permessi e della corretta configurazione lato cliente.
</details>

---

### Domanda 9 (Dominio 3 — Resilience & Backup)
Un'azienda vuole proteggere i propri backup da un attacco ransomware che potrebbe compromettere anche le credenziali dell'amministratore di dominio. Quale combinazione architetturale offre la migliore resilienza?
- A) Backup incrementali salvati su una cartella condivisa SMB dello stesso dominio AD
- B) Strategia 3-2-1 con almeno una copia offsite immutabile (WORM / air-gapped) e credenziali separate
- C) RAID 10 sui server di produzione senza backup esterni
- D) Snapshot locali sullo stesso storage SAN di produzione

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Strategia 3-2-1 con almeno una copia offsite immutabile (WORM / air-gapped) e credenziali separate**
RAID e snapshot locali non proteggono da ransomware o cancellazione malevola. Una copia **offsite e immutabile/air-gapped** con autenticazione disgiunta da AD garantisce il ripristino anche in caso di compromissione totale del dominio.
</details>

---

### Domanda 10 (Dominio 3 — Network Architecture)
Un'organizzazione vuole ispezionare tutto il traffico HTTPS in uscita generato dai dipendenti verso Internet per bloccare siti malevoli e prevenire la fuga di dati sensibili tramite DLP. Quale componente architetturale è più indicato?
- A) Reverse Proxy in DMZ
- B) Forward Proxy / Secure Web Gateway (SWG) con TLS inspection
- C) Bastion Host / Jump Server
- D) Load Balancer Layer 4

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Forward Proxy / Secure Web Gateway (SWG) con TLS inspection**
Il **Forward Proxy** (o SWG in architettura SASE/SSE) gestisce il traffico *in uscita* dai client verso Internet, consentendo URL filtering, DLP e ispezione TLS (SSL/TLS decryption). Il Reverse Proxy gestisce invece il traffico *in entrata* verso i server aziendali.
</details>

---

### Domanda 11 (Dominio 4 — Email Security)
Un amministratore di posta ha già configurato correttamente i record DNS SPF e DKIM, ma desidera istruire i server di posta riceventi affinché **rifiutino** qualsiasi email che fallisce i controlli di allineamento e gli inviino report giornalieri sui tentativi di spoofing. Quale record deve pubblicare?
- A) `DMARC` con policy `p=reject` e tag `rua`
- B) `SPF` con meccanismo `+all`
- C) `DNSSEC` con chiave KSK
- D) `MX` con priorità 0

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: A) `DMARC` con policy `p=reject` e tag `rua`**
**DMARC** combina SPF e DKIM, definisce l'azione da intraprendere in caso di fallimento (`p=none`, `p=quarantine`, `p=reject`) e permette di ricevere report aggregati (`rua`) e forensi (`ruf`).
</details>

---

### Domanda 12 (Dominio 4 — IAM & Federation)
Un team di sviluppo deve integrare il login "Accedi con Google" in una nuova app mobile, ottenendo sia l'autenticazione dell'utente tramite un `ID Token` in formato JSON (JWT) sia l'autorizzazione delegata per leggere il calendario. Quale coppia di protocolli è più appropriata?
- A) Kerberos e RADIUS
- B) OpenID Connect (OIDC) su OAuth 2.0
- C) TACACS+ e LDAP
- D) SAML 2.0 e SNMPv3

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) OpenID Connect (OIDC) su OAuth 2.0**
**OAuth 2.0** gestisce l'autorizzazione delegata (Access Token), mentre **OpenID Connect (OIDC)** aggiunge lo strato di autenticazione restituendo un **ID Token** in formato JWT. SAML 2.0 usa invece XML ed è orientato principalmente a SSO enterprise web.
</details>

---

### Domanda 13 (Dominio 4 — Incident Response)
Un analista SOC conferma che una workstation del reparto contabilità è stata infettata da un trojan bancario che sta comunicando con un server Command & Control (C2) esterno. Qual è il **primo** passo da eseguire immediatamente dopo aver confermato l'incidente?
- A) Formattare subito la workstation per eliminare il malware
- B) Isolare la workstation dalla rete tramite EDR o porta switch (Containment)
- C) Tenere la riunione di Lessons Learned con il CISO
- D) Aggiornare le firme dell'antivirus su tutti gli altri PC

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Isolare la workstation dalla rete tramite EDR o porta switch (Containment)**
Secondo il ciclo **PICERL**, dopo Detection & Analysis si passa subito al **Containment** per bloccare la comunicazione C2 e impedire il movimento laterale, preservando al contempo le prove (formattare subito distruggerebbe le evidenze forensi).
</details>

---

### Domanda 14 (Dominio 4 — Digital Forensics)
Un analista forense interviene su un server Linux compromesso ancora acceso. Secondo l'**Order of Volatility (RFC 3227)**, quale di questi artefatti deve essere acquisito **per primo**?
- A) Immagine bit-a-bit del disco SSD
- B) Nastri di backup settimanali
- C) Memoria RAM, processi attivi e connessioni di rete correnti
- D) Log archiviati sul server SIEM remoto

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: C) Memoria RAM, processi attivi e connessioni di rete correnti**
I dati più volatili (cache, RAM, processi in esecuzione, tabella ARP/routing, connessioni di rete) scompaiono al riavvio o cambiano di secondo in secondo e devono essere raccolti prima dei supporti persistenti (dischi, backup).
</details>

---

### Domanda 15 (Dominio 5 — Quantitative Risk Math)
Un server e-commerce ha un Asset Value (AV) di €100.000. Un grave attacco DDoS provocherebbe un Exposure Factor (EF) del 25% e si stima possa verificarsi 2 volte l'anno (ARO = 2). Qual è l'Annualized Loss Expectancy (ALE)?
- A) €25.000
- B) €50.000
- C) €75.000
- D) €200.000

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) €50.000**
- $\text{SLE} = \text{AV} \times \text{EF} = €100.000 \times 0.25 = €25.000$
- $\text{ALE} = \text{SLE} \times \text{ARO} = €25.000 \times 2 = €50.000$
</details>

---

### Domanda 16 (Dominio 5 — Third-Party Agreements)
Due aziende decidono di collegare direttamente le proprie reti tramite una VPN site-to-site permanente per scambiare dati finanziari. Quale documento specifico definisce i requisiti tecnici di cifratura, responsabilità di sicurezza e gestione incidenti per questa connessione?
- A) NDA (Non-Disclosure Agreement)
- B) ISA (Interconnection Security Agreement)
- C) BPA (Business Partnership Agreement)
- D) MOU (Memorandum of Understanding)

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) ISA (Interconnection Security Agreement)**
L'**ISA** specifica i requisiti tecnici e operativi di sicurezza per l'interconnessione diretta di due sistemi o reti appartenenti a organizzazioni diverse.
</details>

---

### Domanda 17 (Dominio 5 — Governance Documents)
Il CISO pubblica un documento obbligatorio che stabilisce: *"Tutti i database contenenti dati PII devono utilizzare cifratura AES-256-GCM e rotazione automatica delle chiavi ogni 365 giorni"*. Come viene classificato questo documento nella gerarchia della governance?
- A) Guideline
- B) Standard
- C) Procedure (SOP)
- D) Risk Register

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Standard**
Uno **Standard** è obbligatorio e definisce requisiti tecnici specifici e misurabili (algoritmo `AES-256-GCM`, rotazione `365 giorni`) per attuare una Policy di alto livello.
</details>

---

### Domanda 18 (Dominio 5 — Penetration Testing)
Prima di avviare un penetration test esterno, il CISO e la società di consulenza firmano un documento che elenca gli intervalli IP in scope, le fasce orarie consentite, il divieto di eseguire attacchi DoS e i numeri di emergenza del SOC. Di quale documento si tratta?
- A) BIA (Business Impact Analysis)
- B) Rules of Engagement (RoE)
- C) Acceptable Use Policy (AUP)
- D) Chain of Custody

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Rules of Engagement (RoE)**
Le **Rules of Engagement (RoE)** definiscono formalmente confini, autorizzazioni legali, scope tecnico, limiti operativi e canali di escalation di un penetration test.
</details>

---

## Sezione Avanzata — Scenari ad Alta Difficoltà e Casi Pratici PBQ (Domande 19–26)

### Domanda 19 (PBQ / Troubleshooting — Dominio 1: PKI & TLS)
Dopo aver installato un nuovo certificato TLS emesso da una CA commerciale su un reverse proxy Nginx, i browser dei clienti mostrano un errore di certificato non fidato. Un analista esegue `openssl s_client -connect portal.azienda.it:443 -servername portal.azienda.it` e rileva:
```text
depth=0 CN = portal.azienda.it
verify error:num=20:unable to get local issuer certificate
verify return:1
```
Il certificato ha date di validità corrette e include `DNS:portal.azienda.it` nell'estensione SAN. Qual è la causa più probabile e come risolvere?
- A) La Root CA del browser è scaduta; generare un certificato self-signed
- B) Il server sta inviando solo il certificato *leaf* senza il certificato della **Intermediate CA**; configurare il bundle `fullchain.pem` in `ssl_certificate`
- C) Manca il record DNS CAA; aggiungere un record TXT SPF
- D) Il server sta usando TLS 1.3 che non supporta i certificati X.509 v3

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: B) Il server sta inviando solo il certificato *leaf* senza il certificato della **Intermediate CA**; configurare il bundle `fullchain.pem` in `ssl_certificate`**
- **Motivazione**: L'errore `unable to get local issuer certificate` con `depth=0` indica che il client non riesce a collegare il certificato leaf a una Root CA fidata perché manca l'anello intermedio (**Intermediate CA**) nella catena inviata dal server.
- **Perché i distrattori sono errati**:
  - *A*: Un certificato self-signed peggiorerebbe il problema (non è fidato da alcun browser pubblico).
  - *C*: CAA controlla quali CA possono emettere certificati ma non causa `num=20` in handshake; SPF riguarda la posta elettronica.
  - *D*: TLS 1.3 usa normalmente certificati X.509 v3.
</details>

---

### Domanda 20 (PBQ / Log & Header Analysis — Dominio 4: Email Security)
Il SOC analizza una email di **Business Email Compromise (BEC)** recapitata con successo alla casella del CFO con mittente visibile `From: ceo@azienda.it`. Gli header mostrano:
```text
Return-Path: <promo@mailer-esterno.example>
Authentication-Results: mx.azienda.it;
    spf=pass smtp.mailfrom=mailer-esterno.example;
    dkim=fail header.d=azienda.it;
    dmarc=fail (p=NONE dis=NONE) header.from=azienda.it
```
Perché l'email è passata nonostante `spf=pass` e quale azione impedisce questo attacco in futuro?
- A) `spf=pass` verifica solo il dominio `Return-Path` (non allineato al `From:`), DKIM ha fallito e DMARC è in modalità solo monitoraggio (`p=none`); aggiornare DMARC a `p=reject`
- B) Il server SMTP non supporta TLS; abilitare STARTTLS risolve lo spoofing del campo `From:`
- C) Il record SPF di `azienda.it` usa `-all` invece di `+all`; cambiarlo in `+all`
- D) È necessario disabilitare DKIM perché va in conflitto con SPF

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: A) `spf=pass` verifica solo il dominio `Return-Path` (non allineato al `From:`), DKIM ha fallito e DMARC è in modalità solo monitoraggio (`p=none`); aggiornare DMARC a `p=reject`**
- **Motivazione**: SPF convalida l'IP rispetto al dominio dell'envelope (`Return-Path`), che l'attaccante controlla (`mailer-esterno.example`). DMARC richiede **allineamento** tra `From:` e almeno uno tra SPF o DKIM. Poiché l'allineamento fallisce (`dmarc=fail`), ma la policy è `p=none` (`dis=NONE`), l'email viene comunque consegnata. Portare DMARC a `p=reject` (dopo verifica dei report `rua`) blocca lo spoofing.
- **Perché i distrattori sono errati**:
  - *B*: STARTTLS cifra il transito SMTP, ma non verifica l'autenticità del dominio mittente.
  - *C*: `+all` autorizza **chiunque** a inviare email per il dominio (configurazione gravemente insicura).
  - *D*: SPF e DKIM sono complementari e lavorano insieme sotto DMARC.
</details>

---

### Domanda 21 (PBQ / Firewall Rule Ordering — Dominio 3: Security Architecture)
Un amministratore configura la seguente ACL stateless/stateful (valutata dall'alto verso il basso, *first-match*) su un firewall perimetrale:
```text
Rule 10: ALLOW  WAN (any)           -> DMZ (172.16.10.20)  TCP 443
Rule 20: ALLOW  DMZ (172.16.10.20)  -> LAN_DB (10.20.30.50) TCP 5432
Rule 30: ALLOW  ANY                 -> ANY                  ANY
Rule 40: DENY   WAN (198.51.100.44) -> ANY                  ANY
```
Durante un audit emerge che l'IP malevolo `198.51.100.44` riesce ancora a raggiungere `172.16.10.20:443` e persino a scansionare `LAN_DB`. Quali due correzioni sono indispensabili?
- A) Spostare la Rule 40 **sopra** la Rule 10 (risolvendo il *rule shadowing*) e cambiare la Rule 30 in `DENY ANY -> ANY` (*Implicit Deny*)
- B) Invertire solo la Rule 10 e la Rule 20 lasciando invariata la Rule 30
- C) Aggiungere una Rule 50 `DENY WAN -> LAN_DB` alla fine della tabella
- D) Sostituire TCP 443 con UDP 443 nella Rule 10

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: A) Spostare la Rule 40 **sopra** la Rule 10 (risolvendo il *rule shadowing*) e cambiare la Rule 30 in `DENY ANY -> ANY` (*Implicit Deny*)**
- **Motivazione**: Le ACL firewall sono valutate sequenzialmente (*top-down*). La Rule 30 (`ALLOW ANY -> ANY`) cattura tutto il traffico non già gestito, rendendo la Rule 40 irraggiungibile (**rule shadowing**) e permettendo scansioni dirette da WAN a `LAN_DB`. Inoltre, anche rimuovendo la Rule 30, la Rule 40 deve stare **prima** della Rule 10 affinché `198.51.100.44` venga bloccato anche sulla porta 443.
- **Perché i distrattori sono errati**:
  - *B e C*: Qualsiasi regola posizionata sotto `ALLOW ANY -> ANY` (Rule 30) è completamente inefficace.
  - *D*: HTTPS tradizionale opera su TCP 443 (QUIC/HTTP3 usa UDP 443, ma non risolve il problema di sicurezza dell'ACL).
</details>

---

### Domanda 22 (PBQ / SIEM Correlation & IAM — Dominio 4: Security Operations)
Il SIEM genera un alert critico per l'account di un responsabile HR (`m.rossi@azienda.it`):
- `09:02 UTC`: 14 notifiche MFA push rifiutate dall'utente (origine IP: `185.220.x.x`, estero)
- `09:05 UTC`: 1 notifica MFA push approvata; login riuscito da `185.220.x.x` (mentre l'utente risultava connesso dalla sede di Milano alle `08:55 UTC`)
- `09:07 UTC`: Creata nuova regola di inoltro email verso un indirizzo esterno e registrata una seconda app authenticator

Quale attacco si è verificato e quali azioni immediate di **Containment** deve eseguire il SOC?
- A) Brute Force offline; cambiare solo la password dell'utente
- B) **MFA Fatigue (Prompt Bombing)** con compromissione account; **revocare tutti i token/sessioni attive**, disabilitare l'account, rimuovere il dispositivo MFA non autorizzato e la regola di inoltro email
- C) Kerberoasting; riavviare il Domain Controller
- D) ARP Spoofing; abilitare Dynamic ARP Inspection sullo switch della sede di Milano

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: B) **MFA Fatigue (Prompt Bombing)** con compromissione account; **revocare tutti i token/sessioni attive**, disabilitare l'account, rimuovere il dispositivo MFA non autorizzato e la regola di inoltro email**
- **Motivazione**: La sequenza di 14 push rifiutate seguite da un'approvazione è il pattern classico di **MFA Fatigue**, confermato da *Impossible Travel* e persistenza (nuovo metodo MFA + regola inbox forwarding). Cambiare solo la password **non basta** perché i Refresh Token / session cookie già emessi restano validi finché non vengono revocati esplicitamente nell'IdP.
- **Perché i distrattori sono errati**:
  - *A*: Non è un brute force offline e il solo cambio password lascia attiva la sessione dell'attaccante.
  - *C*: Kerberoasting riguarda i Service Ticket (TGS) di Active Directory, non le notifiche push cloud.
  - *D*: ARP Spoofing è un attacco LAN Layer 2, non compatibile con accessi da IP estero.
</details>

---

### Domanda 23 (Dominio 2 & 3 — Cloud Security, SSRF e IaC)
Durante un security assessment di un'applicazione web ospitata su AWS EC2, un tester scopre che un endpoint di anteprima URL accetta richieste verso `http://169.254.169.254/latest/meta-data/iam/security-credentials/` restituendo le chiavi temporanee del ruolo IAM associato all'istanza. Di quale vulnerabilità si tratta e qual è la mitigazione cloud-native più efficace?
- A) Stored XSS; aggiungere `HttpOnly` ai cookie
- B) **Server-Side Request Forgery (SSRF)**; abilitare **IMDSv2** (che richiede session token PUT), validare con allow-list gli URL in uscita e applicare *Least Privilege* al ruolo IAM
- C) SQL Injection; abilitare cifratura TDE sul database RDS
- D) VM Escape; aggiornare il BIOS del laptop dello sviluppatore

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: B) **Server-Side Request Forgery (SSRF)**; abilitare **IMDSv2** (che richiede session token PUT), validare con allow-list gli URL in uscita e applicare *Least Privilege* al ruolo IAM**
- **Motivazione**: L'IP link-local `169.254.169.254` è l'**Instance Metadata Service (IMDS)** dei principali provider cloud. Sfruttare il server per fargli interrogare risorse interne è una **SSRF**. **IMDSv2** blocca la maggior parte degli attacchi SSRF semplici richiedendo una richiesta `PUT` con header custom per ottenere un token di sessione, affiancata da input validation e IAM least privilege.
- **Perché i distrattori sono errati**:
  - *A*: XSS viene eseguito nel browser della vittima, non lato server verso IP interni.
  - *C*: Non coinvolge query SQL né cifratura a riposo del DB.
  - *D*: VM Escape riguarda la fuga verso l'hypervisor, non chiamate HTTP al metadata service.
</details>

---

### Domanda 24 (Dominio 4 — Asset Disposal & Sanitization)
Un'azienda dismette 30 server di produzione dotati esclusivamente di unità **NVMe SSD** cifrate con Full-Disk Encryption (AES-256) contenenti dati sanitari sensibili (PHI). I dischi devono essere sanitizzati secondo **NIST SP 800-88 (livello Purge)** prima del riutilizzo o della dismissione. Quale metodo è tecnicamente corretto?
- A) Passare tutti gli SSD in un **degausser** magnetico ad alta potenza
- B) Eseguire **Cryptographic Erasure (Crypto-Shredding)** distruggendo le chiavi di cifratura (o comando hardware NVMe Sanitize/Crypto Erase), oppure procedere a distruzione fisica (*Destroy*) con *Certificate of Destruction*
- C) Eseguire una formattazione rapida (*Quick Format*) dal sistema operativo
- D) Eliminare i file con `rm -rf` e svuotare il cestino

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: B) Eseguire **Cryptographic Erasure (Crypto-Shredding)** distruggendo le chiavi di cifratura (o comando hardware NVMe Sanitize/Crypto Erase), oppure procedere a distruzione fisica (*Destroy*) con *Certificate of Destruction***
- **Motivazione**: Gli SSD usano celle flash NAND con *wear leveling* (che rende inaffidabile la semplice sovrascrittura logica) e **non sono magnetici**. Per NIST SP 800-88, il livello **Purge** su SSD cifrati si ottiene tramite **Crypto-Shredding** (distruzione crittografica della chiave che rende illeggibili tutti i blocchi cifrati) o comandi hardware di sanitizzazione dedicati.
- **Perché i distrattori sono errati**:
  - *A*: **Trappola classica d'esame!** Il degaussing funziona **solo su supporti magnetici** (HDD, nastri) ed è completamente inefficace sugli SSD.
  - *C e D*: Rimovono solo i puntatori nel file system; i dati restano recuperabili forensicamente.
</details>

---

### Domanda 25 (Dominio 5 — Quantitative Risk & Safeguard ROI)
Un sistema ERP ha un Asset Value (AV) di €500.000. Un attacco ransomware avrebbe un Exposure Factor (EF) del 60% con una frequenza attesa di 1 volta ogni 2 anni ($\text{ARO} = 0.5$). Il CISO valuta l'acquisto di una piattaforma EDR + backup immutabili al costo annuo (**ACS**) di €45.000, che ridurrebbe l'ARO a `0.1` (1 volta ogni 10 anni) mantenendo invariato l'EF. Il controllo è economicamente giustificato e qual è il beneficio netto annuo?
- A) No, comporta una perdita netta di €15.000/anno
- B) Sì, genera un risparmio netto di **€75.000/anno**
- C) Sì, genera un risparmio netto di **€120.000/anno**
- D) No, perché $\text{ALE}_{\text{dopo}}$ è ancora superiore a zero

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: B) Sì, genera un risparmio netto di €75.000/anno**
- **Calcolo passo-passo**:
  1. $\text{SLE} = \text{AV} \times \text{EF} = €500.000 \times 0.60 = €300.000$
  2. $\text{ALE}_{\text{prima}} = \text{SLE} \times \text{ARO}_{\text{prima}} = €300.000 \times 0.5 = €150.000/\text{anno}$
  3. $\text{ALE}_{\text{dopo}} = \text{SLE} \times \text{ARO}_{\text{dopo}} = €300.000 \times 0.1 = €30.000/\text{anno}$
  4. $\text{Valore Controllo (ROI)} = \text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}} - \text{ACS} = €150.000 - €30.000 - €45.000 = +€75.000/\text{anno}$
- **Perché i distrattori sono errati**:
  - *A*: Errore aritmetico; il beneficio è ampiamente positivo.
  - *C*: €120.000 è la sola riduzione del rischio ($\text{ALE}_{\text{prima}} - \text{ALE}_{\text{dopo}}$) senza sottrarre il costo annuo della contromisura (**ACS** = €45.000).
  - *D*: Il rischio residuo non è quasi mai zero; un controllo è giustificato quando riduce l'ALE più di quanto costa.
</details>

---

### Domanda 26 (Dominio 4 & 5 — Legal Hold, Forensics & Chain of Custody)
L'ufficio legale notifica al team IT che un ex dirigente è indagato per furto di proprietà intellettuale e impone un **Legal Hold** immediato sul suo laptop aziendale e sulla sua casella email cloud. La policy aziendale standard prevede la cancellazione automatica delle email dopo 90 giorni e il wipe del laptop al termine del rapporto. Cosa deve fare l'amministratore della sicurezza?
- A) Procedere comunque con il wipe automatico del laptop per rispettare la policy di data retention
- B) Sospendere immediatamente le policy di cancellazione automatica/wipe per quell'account e quel dispositivo, creare un'immagine forense bit-a-bit usando un **write blocker**, calcolare l'hash SHA-256 e avviare la **Chain of Custody**
- C) Accedere direttamente al laptop con le proprie credenziali admin per copiare i documenti su una chiavetta USB
- D) Inviare il laptop al fornitore esterno per il degaussing

<details>
<summary>Mostra Risposta e Spiegazione (inclusi distrattori)</summary>

**Risposta corretta: B) Sospendere immediatamente le policy di cancellazione automatica/wipe per quell'account e quel dispositivo, creare un'immagine forense bit-a-bit usando un **write blocker**, calcolare l'hash SHA-256 e avviare la **Chain of Custody****
- **Motivazione**: Un **Legal Hold** prevale sulle normali policy di retention/cancellazione per evitare la distruzione di prove (*spoliation of evidence*). L'acquisizione tramite **write blocker**, verifica crittografica (**SHA-256**) e **Chain of Custody** garantisce l'integrità e l'ammissibilità legale delle prove.
- **Perché i distrattori sono errati**:
  - *A e D*: Distruggere prove sotto Legal Hold espone l'azienda a gravi sanzioni legali.
  - *C*: Avviare e navigare sul disco originale altera metadati, timestamp e file temporanei, contaminando la prova forense.
</details>
