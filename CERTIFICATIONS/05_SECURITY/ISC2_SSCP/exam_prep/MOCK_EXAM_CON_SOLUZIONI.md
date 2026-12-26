# ISC2 SSCP — Simulazione d'Esame Completa (26 Domande)

Metti alla prova la tua preparazione sui 7 domini ufficiali ISC2 SSCP con 26 domande e scenari operativi avanzati (inclusi casi pratici PBQ, audit di configurazione e troubleshooting) orientati al ruolo del *Security Practitioner*.

---

### Domanda 1 (Dominio 1 — ISC2 Code of Ethics)
Durante un'attività di hardening su un dispositivo medico connesso in rete, scopri una vulnerabilità critica che potrebbe mettere a rischio la vita dei pazienti. Il tuo manager ti ordina di non segnalarla per rispettare la data di lancio commerciale. Secondo l'ISC2 Code of Ethics, quale canone ha la massima priorità e deve guidare la tua decisione?
- A) Provide diligent and competent service to principals
- B) Advance and protect the profession
- C) Protect society, the common good, necessary public trust and confidence, and the infrastructure
- D) Rispettare sempre la gerarchia aziendale prima di ogni altra considerazione

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: C) Protect society, the common good, necessary public trust and confidence, and the infrastructure**
I 4 canoni ISC2 sono ordinati per priorità stretta: il **Canone 1** (protezione della società, della vita umana e dell'infrastruttura) prevale sempre sul Canone 3 (servizio diligente al datore di lavoro/principals).
</details>

---

### Domanda 2 (Dominio 1 — Security Principles)
Un'azienda bancaria richiede che le modifiche alle regole del firewall core siano proposte da un ingegnere di rete ma debbano essere revisionate e approvate da un secondo ingegnere prima dell'applicazione in produzione. Quale principio di sicurezza viene applicato?
- A) Job Rotation
- B) Separation of Duties (SoD) / Dual Control
- C) Security through Obscurity
- D) Mandatory Vacation

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Separation of Duties (SoD) / Dual Control**
Dividere un processo critico tra due soggetti indipendenti previene errori critici, abusi e frodi interne senza collusione.
</details>

---

### Domanda 3 (Dominio 2 — Biometrics)
Stai valutando due sistemi di scansione dell'iride per l'accesso al data center. Il Sistema X ha un Crossover Error Rate (CER) del 0,2%, mentre il Sistema Y ha un CER dell'1,5%. Quale sistema è complessivamente più accurato e quale metrica rappresenta il rischio maggiore per la sicurezza?
- A) Sistema X è più accurato; il FAR (False Acceptance Rate) rappresenta il rischio maggiore
- B) Sistema Y è più accurato; il FRR (False Rejection Rate) rappresenta il rischio maggiore
- C) Sistema X è più accurato; il FRR rappresenta il rischio maggiore
- D) Sono equivalenti se calibrati allo stesso livello di sensibilità

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: A) Sistema X è più accurato; il FAR (False Acceptance Rate) rappresenta il rischio maggiore**
Più basso è il **CER**, più preciso è il sistema biometrico. Il **FAR** (accettare un impostore non autorizzato) è una violazione diretta della sicurezza, mentre il FRR impatta solo l'usabilità.
</details>

---

### Domanda 4 (Dominio 2 — Authentication Protocols)
Un amministratore di rete deve centralizzare l'autenticazione, l'autorizzazione granulare per singolo comando CLI e l'accounting di tutti gli switch e router Cisco aziendali, cifrando l'intero payload della comunicazione. Quale protocollo deve implementare?
- A) RADIUS su UDP 1812
- B) TACACS+ su TCP 49
- C) LDAP su TCP 389
- D) Kerberos su UDP 88

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) TACACS+ su TCP 49**
**TACACS+** utilizza TCP (affidabile), cifra l'**intero pacchetto** (mentre RADIUS cifra solo la password) e separa completamente Authentication, Authorization e Accounting, consentendo il controllo per singolo comando sui dispositivi di rete.
</details>

---

### Domanda 5 (Dominio 2 — Access Control Models)
Un dipendente ha cambiato reparto tre volte in quattro anni (da Helpdesk a Finance e infine a Marketing) e possiede ancora l'accesso ai database finanziari e ai tool amministrativi. Come si chiama questo fenomeno e qual è il controllo amministrativo più efficace per prevenirlo?
- A) Privilege Escalation; implementare NAT
- B) Privilege Creep; eseguire Access Recertification / Review periodiche
- C) Account Lockout; abilitare SSO
- D) Tailgating; installare un mantrap

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Privilege Creep; eseguire Access Recertification / Review periodiche**
Il **Privilege Creep** è l'accumulo progressivo di permessi non più necessari dopo cambi di ruolo. Si mitiga con revisioni periodiche degli accessi (*Access Reviews*) e deprovisioning automatizzato legato a HR.
</details>

---

### Domanda 6 (Dominio 3 — Quantitative Risk Analysis)
Un database critico ha un Asset Value (AV) di €500.000. Un guasto storage causerebbe un Exposure Factor (EF) del 20% con una frequenza attesa (ARO) di 0,5 (una volta ogni due anni). Viene proposto un sistema di replica che riduce l'ARO a 0,05 al costo annuo (ACS) di €30.000. La contromisura è economicamente conveniente?
- A) Sì, genera un risparmio netto annuo di €15.000
- B) No, il costo annuo (€30.000) supera la riduzione dell'ALE (€45.000)
- C) Sì, genera un risparmio netto annuo di €45.000
- D) No, perché l'ALE iniziale è €25.000

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: A) Sì, genera un risparmio netto annuo di €15.000**
- $\text{SLE} = €500.000 \times 0.20 = €100.000$
- $\text{ALE}_{\text{prima}} = €100.000 \times 0.5 = €50.000$
- $\text{ALE}_{\text{dopo}} = €100.000 \times 0.05 = €5.000$
- $\text{Riduzione ALE} = €50.000 - €5.000 = €45.000$
- $\text{Valore Netto} = €45.000 - €30.000\text{ (ACS)} = +€15.000/\text{anno}$ (conveniente!).
</details>

---

### Domanda 7 (Dominio 3 — Logging & Monitoring)
Stai configurando un SIEM aziendale per correlare gli eventi provenienti da 200 server distribuiti in 3 fusi orari diversi. Quale configurazione infrastrutturale è assolutamente indispensabile per garantire una timeline forense accurata?
- A) Abilitare SNMPv1 su tutti i server
- B) Sincronizzare tutti gli host tramite NTP (Network Time Protocol) su riferimenti orari affidabili (UTC)
- C) Disabilitare i log informativi sui firewall
- D) Salvare i log solo localmente su ciascun server

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Sincronizzare tutti gli host tramite NTP (Network Time Protocol) su riferimenti orari affidabili (UTC)**
Senza sincronizzazione **NTP** coerente, i timestamp dei log risultano disallineati, rendendo impossibile correlare correttamente gli eventi nel SIEM o difendere la timeline in sede forense.
</details>

---

### Domanda 8 (Dominio 4 — Incident Response)
Un analista rileva un'infezione malware attiva su un file server di produzione. Perché è fondamentale completare la fase di **Containment** e acquisire le evidenze prima di passare direttamente a **Eradication** e **Recovery**?
- A) Per ridurre il costo delle licenze antivirus
- B) Per fermare la diffusione laterale senza distruggere prove volatili essenziali a comprendere causa radice e portata della compromissione
- C) Perché il containment aggiorna automaticamente tutte le patch di sistema
- D) Perché non è permesso riavviare un server senza l'autorizzazione del fornitore hardware

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Per fermare la diffusione laterale senza distruggere prove volatili essenziali a comprendere causa radice e portata della compromissione**
Cancellare o formattare prematuramente elimina RAM, processi e artefatti forensi, impedendo di capire come è entrato l'attaccante e quali altri sistemi potrebbero essere compromessi.
</details>

---

### Domanda 9 (Dominio 4 — BCP / DRP Metrics)
Dalla Business Impact Analysis (BIA) emerge che un sistema ERP critico ha un **MTD** di 8 ore, un **RTO** di 5 ore e un **RPO** di 30 minuti. Quale affermazione è corretta?
- A) L'azienda può perdere fino a 5 ore di dati transazionali
- B) Il Work Recovery Time (WRT) non può superare le 3 ore e i backup/repliche devono avvenire almeno ogni 30 minuti
- C) Il ripristino tecnico del server può richiedere fino a 8 ore, più 3 ore di verifica dati
- D) Un Cold Site è sufficiente per rispettare questi requisiti

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Il Work Recovery Time (WRT) non può superare le 3 ore e i backup/repliche devono avvenire almeno ogni 30 minuti**
Vale sempre la relazione $\text{RTO} + \text{WRT} \le \text{MTD}$: con $\text{MTD} = 8\text{h}$ e $\text{RTO} = 5\text{h}$, restano al massimo $3\text{h}$ per il WRT. L'**RPO** di 30 minuti impone che l'ultima copia valida non sia mai più vecchia di 30 minuti.
</details>

---

### Domanda 10 (Dominio 4 — DR Testing)
Il management vuole verificare concretamente il funzionamento reale dei server nel sito di Disaster Recovery senza però correre il rischio di interrompere l'operatività del data center primario. Quale tipo di test DRP è più adatto?
- A) Tabletop Exercise
- B) Parallel Test
- C) Full Interruption Test
- D) Checklist Review

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Parallel Test**
Il **Parallel Test** avvia effettivamente i sistemi sul sito secondario e processa transazioni reali o simulate in parallelo al sito primario, che rimane pienamente operativo senza downtime.
</details>

---

### Domanda 11 (Dominio 5 — Block Cipher Modes)
Durante una code review scopri che un'applicazione cifra le immagini medicali usando `AES-256-ECB`. Perché questa configurazione è considerata una grave vulnerabilità e con cosa dovresti sostituirla?
- A) ECB non cifra i metadati; sostituire con DES
- B) ECB cifra blocchi identici nello stesso modo rivelando pattern strutturali e non fornisce integrità; sostituire con AES-256-GCM (AEAD)
- C) ECB richiede chiavi asimmetriche troppo lente; sostituire con RSA-2048
- D) ECB è sicuro per file binari ma non per testo; nessuna modifica necessaria

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) ECB cifra blocchi identici nello stesso modo rivelando pattern strutturali e non fornisce integrità; sostituire con AES-256-GCM (AEAD)**
In modalità **ECB**, blocchi di plaintext identici producono blocchi di ciphertext identici (famoso effetto "pinguino di Linux"). **AES-256-GCM** utilizza un nonce univoco e garantisce sia confidenzialità sia integrità/autenticità (**AEAD**).
</details>

---

### Domanda 12 (Dominio 5 — Perfect Forward Secrecy)
Un architetto di sicurezza richiede che, anche nel caso in cui la chiave privata RSA di un web server venisse rubata tra due anni, un attaccante che ha registrato il traffico TLS oggi non sia in grado di decifrarlo. Quale meccanismo crittografico garantisce questa proprietà?
- A) Scambio chiavi statico RSA
- B) Perfect Forward Secrecy (PFS) tramite ECDHE (Ephemeral Elliptic Curve Diffie-Hellman)
- C) Utilizzo di certificati Wildcard
- D) Salting delle password con PBKDF2

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Perfect Forward Secrecy (PFS) tramite ECDHE (Ephemeral Elliptic Curve Diffie-Hellman)**
**ECDHE** genera chiavi di sessione effimere e indipendenti per ogni connessione, che vengono distrutte al termine della sessione. La chiave privata del server serve solo per autenticare l'handshake, non per derivare direttamente la chiave di sessione.
</details>

---

### Domanda 13 (Dominio 6 — Layer 2 Defenses)
Un attaccante collegato a una porta Ethernet in sala riunioni invia risposte ARP fasulle per intercettare il traffico tra le workstation e il default gateway. Quale coppia di funzionalità sugli switch aziendali mitiga efficacemente questo attacco?
- A) Port Mirroring e NAT
- B) DHCP Snooping e Dynamic ARP Inspection (DAI)
- C) Split Tunneling e HSTS
- D) DNSSEC e SPF

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) DHCP Snooping e Dynamic ARP Inspection (DAI)**
**DHCP Snooping** costruisce una tabella affidabile di mapping IP-MAC-Porta, che **DAI** utilizza per validare in tempo reale i pacchetti ARP e scartare quelli falsificati (ARP Spoofing).
</details>

---

### Domanda 14 (Dominio 6 — DNS Security)
Un'azienda vuole garantire che le query DNS inviate dai laptop dei dipendenti remoti non possano essere **lette in chiaro** dagli ISP o da attaccanti su Wi-Fi pubblici. Quale tecnologia risolve specificamente questo requisito di **confidenzialità**?
- A) DNSSEC
- B) DNS over HTTPS (DoH) o DNS over TLS (DoT)
- C) SPF
- D) ARP

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) DNS over HTTPS (DoH) o DNS over TLS (DoT)**
**DNSSEC** fornisce integrità e autenticità tramite firme digitali, ma lascia le query DNS in chiaro. **DoH (porta 443)** e **DoT (porta 853)** cifrano le query garantendo la confidenzialità in transito.
</details>

---

### Domanda 15 (Dominio 6 — VPN & IPsec)
Quale combinazione di protocollo e modalità IPsec devi configurare per creare una VPN site-to-site tra due firewall aziendali garantendo sia la **cifratura** sia l'**integrità** dell'intero pacchetto IP originale (incluso l'header IP interno)?
- A) AH in modalità Transport
- B) ESP in modalità Tunnel
- C) AH in modalità Tunnel
- D) ESP in modalità Transport

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) ESP in modalità Tunnel**
**ESP (Encapsulating Security Payload)** fornisce cifratura e integrità (mentre AH non cifra). La modalità **Tunnel** incapsula e cifra l'intero pacchetto IP originale (header + payload), standard per VPN gateway-to-gateway.
</details>

---

### Domanda 16 (Dominio 7 — Application Security Testing)
Un team DevSecOps vuole integrare nella pipeline CI/CD uno strumento che analizzi automaticamente il **codice sorgente** alla ricerca di vulnerabilità (es. SQLi, segreti hardcoded) prima ancora che l'applicazione venga compilata e distribuita. Quale strumento deve adottare?
- A) DAST (Dynamic Application Security Testing)
- B) SAST (Static Application Security Testing)
- C) WAF (Web Application Firewall)
- D) SIEM

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) SAST (Static Application Security Testing)**
**SAST** è un'analisi *white-box* sul codice sorgente/bytecode a riposo, ideale nelle prime fasi CI/CD (*Shift Left*). **DAST** testa invece l'applicazione già in esecuzione dall'esterno (*black-box*).
</details>

---

### Domanda 17 (Dominio 7 — Container Security)
Quale delle seguenti configurazioni rappresenta una best practice essenziale per ridurre il rischio di compromissione dell'host qualora un attaccante sfrutti una vulnerabilità all'interno di un container Docker in produzione?
- A) Eseguire il container con flag `--privileged`
- B) Eseguire il processo nel container come utente non-root, con filesystem root in sola lettura e immagine base minimale
- C) Montare `/var/run/docker.sock` all'interno di tutti i container applicativi
- D) Includere compilatori e strumenti di debug nell'immagine di produzione

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Eseguire il processo nel container come utente non-root, con filesystem root in sola lettura e immagine base minimale**
Eseguire come `non-root` riduce l'impatto di un eventuale container escape; `--privileged` e il montaggio di `docker.sock` equivalgono invece a consegnare il controllo completo dell'host.
</details>

---

### Domanda 18 (Dominio 7 — OT / ICS Security)
Un practitioner SSCP deve verificare le vulnerabilità presenti su una rete OT contenente vecchi PLC SCADA che controllano una linea di produzione chimica. Quale approccio è più sicuro?
- A) Eseguire una scansione attiva aggressiva con Nmap e Metasploit durante l'orario di produzione
- B) Utilizzare monitoraggio passivo del traffico, verifica offline dell'inventario firmware e segmentazione rigorosa (Purdue Model)
- C) Installare agenti EDR standard direttamente sul firmware dei PLC
- D) Collegare i PLC direttamente a Internet per ricevere aggiornamenti automatici

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta corretta: B) Utilizzare monitoraggio passivo del traffico, verifica offline dell'inventario firmware e segmentazione rigorosa (Purdue Model)**
Nei sistemi **OT/ICS**, scansioni attive possono causare crash immediati dei PLC con gravi rischi per la **Safety** fisica e l'Availability. Il monitoraggio passivo e la segmentazione sono gli approcci raccomandati.
</details>

---

## Sezione Avanzata — Scenari Operativi, PBQ e Troubleshooting (Domande 19–26)

### Domanda 19 (Dominio 1 & 2 — PBQ / Audit di Configurazione `sudoers` e PAM)
Durante un audit di sicurezza su un server Linux critico di produzione, ispezioni i seguenti estratti di configurazione:
```text
# /etc/sudoers.d/ops
%app_devs ALL=(ALL) NOPASSWD: /usr/bin/vim /etc/nginx/nginx.conf
# /etc/security/faillock.conf
deny = 0
```
Quali sono i **due rischi principali** introdotti da questa configurazione e qual è la remediation corretta?
- A) `NOPASSWD` disabilita la cifratura SSH; impostare `deny = 100` in `faillock.conf`
- B) `vim` eseguito come `root` consente l'escape in una shell root (`:!sh`), violando Least Privilege e SoD; `deny = 0` disabilita l'account lockout contro attacchi brute-force. Sostituire con `sudoedit` (con logging) e impostare es. `deny = 5`
- C) `vim` impedisce la lettura dei log di sistema; `deny = 0` blocca immediatamente l'utente `root` al primo errore
- D) La configurazione è conforme a Least Privilege perché limita `vim` a un solo file e `deny = 0` abilita MFA

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: B) `vim` eseguito come `root` consente l'escape in una shell root (`:!sh`), violando Least Privilege e SoD; `deny = 0` disabilita l'account lockout contro attacchi brute-force. Sostituire con `sudoedit` (con logging) e impostare es. `deny = 5`**
- **Perché B è corretta**: Consentire l'esecuzione di editor interattivi (`vim`, `less`, `nano`) come `root` via `sudo` permette di lanciare una shell privilegiata completa (`:!sh`), aggirando il confinamento al singolo file. `sudoedit` (o `sudo -e`) modifica una copia temporanea con i privilegi dell'utente e sovrascrive in modo sicuro il file target. Inoltre, in `pam_faillock`, `deny = 0` disabilita completamente il blocco dopo tentativi falliti.
- **Perché gli altri distrattori sono errati**:
  - *A)* `NOPASSWD` riguarda l'elevazione locale `sudo`, non la cifratura SSH; `deny = 100` è troppo permissivo.
  - *C)* `deny = 0` disabilita il lockout, non lo rende immediato (per bloccare al primo tentativo sarebbe `deny = 1`).
  - *D)* Non è affatto conforme a Least Privilege e `pam_faillock` non abilita MFA.
</details>

---

### Domanda 20 (Dominio 2 — Troubleshooting Kerberos & Identity Federation)
Dopo una migrazione infrastrutturale, gli utenti Linux autenticati verso Active Directory ricevono l'errore `kinit: Clock skew too great while getting initial credentials` (`KRB_AP_ERR_SKEW`). Contestualmente, un team di sviluppo sta integrando un'app mobile che deve **autenticare** gli utenti e ottenere i loro attributi di profilo (email, nome) tramite un **ID Token JWT** sopra OAuth 2.0. Quali sono rispettivamente la causa del problema Kerberos e il protocollo corretto per l'app mobile?
- A) Differenza di orario superiore a 5 minuti tra client e KDC (manca sincronizzazione NTP); implementare **OpenID Connect (OIDC)**
- B) Porta TCP 389 bloccata dal firewall; implementare **OAuth 2.0** puro
- C) Certificato X.509 scaduto sul KDC; implementare **RADIUS**
- D) Password `krbtgt` ruotata di recente; implementare **TACACS+**

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: A) Differenza di orario superiore a 5 minuti tra client e KDC (manca sincronizzazione NTP); implementare OpenID Connect (OIDC)**
- **Perché A è corretta**: Kerberos v5 include timestamp cifrati negli *Authenticator* per prevenire **Replay Attacks**; di default tollera uno scarto massimo di **5 minuti (300s)**, quindi richiede **NTP** (`chronyc tracking`). **OIDC** è lo strato di autenticazione costruito sopra OAuth 2.0 che emette un **ID Token** in formato JWT.
- **Perché gli altri distrattori sono errati**:
  - *B)* Kerberos usa porta 88 (non 389, che è LDAP) e **OAuth 2.0 puro è solo autorizzazione delegata**, non autenticazione.
  - *C)* Kerberos v5 standard è basato su crittografia simmetrica (non X.509 per `KRB_AP_ERR_SKEW`) e RADIUS non emette JWT.
  - *D)* Una singola rotazione `krbtgt` non causa clock skew; TACACS+ serve per l'amministrazione CLI di apparati di rete.
</details>

---

### Domanda 21 (Dominio 3 — Vulnerability Prioritization & Secure Logging)
Uno scanner di vulnerabilità *non-credentialed* riporta 2 vulnerabilità su un web server esposto a Internet:
- **CVE-A**: CVSS 9.8, ma il servizio vulnerabile è bloccato dal firewall perimetrale ed è presente un punteggio **EPSS** dello 0,2%.
- **CVE-B**: CVSS 8.1, esposta pubblicamente su TCP 443, con **EPSS** del 92% (sfruttamento attivo *in the wild*).
Inoltre, l'auditor rileva che i log del server sono inviati al SIEM via Syslog UDP 514 in chiaro. Come deve agire il practitioner SSCP?
- A) Patchare prima CVE-A perché ha CVSS maggiore e lasciare UDP 514 per minimizzare la latenza
- B) Dare priorità immediata a **CVE-B** (esposizione reale + EPSS altissimo), migrare la scansione a **Credentialed Scan** per ridurre falsi positivi/negativi e passare a **Syslog over TLS (TCP 6514)** verso storage WORM
- C) Ignorare entrambe le CVE finché un Penetration Test non fornisce un exploit funzionante
- D) Sostituire il SIEM con un firewall stateless e disabilitare la sincronizzazione NTP

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: B) Dare priorità immediata a CVE-B (esposizione reale + EPSS altissimo), migrare la scansione a Credentialed Scan per ridurre falsi positivi/negativi e passare a Syslog over TLS (TCP 6514) verso storage WORM**
- **Perché B è corretta**: La prioritizzazione basata sul rischio reale combina gravità tecnica (CVSS), **esposizione effettiva** e probabilità di sfruttamento attivo (**EPSS**). Inoltre, una **Credentialed Scan** offre visibilità profonda riducendo drasticamente falsi negativi e falsi positivi, mentre **Syslog over TLS (TCP 6514)** protegge confidenzialità/integrità dei log in transito verso un archivio immutabile (WORM).
- **Perché gli altri distrattori sono errati**:
  - *A)* Affidarsi ciecamente al solo punteggio CVSS ignora il contesto di esposizione/controlli compensativi; UDP 514 espone i log a intercettazione e perdita pacchetti.
  - *C)* Attendere un pentest per patchare una vulnerabilità sfruttata attivamente viola la gestione diligente del rischio.
  - *D)* Un firewall stateless non sostituisce il SIEM e disabilitare NTP distrugge la correlazione temporale.
</details>

---

### Domanda 22 (Dominio 4 — Incident Response Live Triage & Forensics)
Il SOC rileva un processo sospetto *fileless* che sta cifrando file su un server applicativo Linux critico con chiave tenuta esclusivamente in memoria RAM. Un amministratore junior propone di staccare subito il cavo di alimentazione del server per fermare il ransomware. Qual è la procedura corretta secondo l'**Order of Volatility (RFC 3227)** e **NIST SP 800-61**?
- A) Approvare lo spegnimento immediato: preservare i dischi ha sempre la priorità sulla memoria RAM
- B) Eseguire **Containment di rete** (isolare l'host via EDR o VLAN di quarantena senza spegnerlo), acquisire prima **connessioni di rete, processi e dump della RAM**, calcolare gli hash **SHA-256** e avviare la **Chain of Custody**
- C) Cancellare immediatamente l'eseguibile sospetto e riavviare il server per ripristinare l'Availability
- D) Eseguire un *Full Interruption Test* sul sito di DR prima di analizzare il server

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: B) Eseguire Containment di rete (isolare l'host via EDR o VLAN di quarantena senza spegnerlo), acquisire prima connessioni di rete, processi e dump della RAM, calcolare gli hash SHA-256 e avviare la Chain of Custody**
- **Perché B è corretta**: Spegnere l'host distruggerebbe immediatamente gli artefatti più volatili (**RAM**, socket attivi, processi fileless ed eventuali chiavi di decifrazione in memoria). L'isolamento di rete ferma la propagazione laterale preservando le evidenze forensi in ordine di volatilità (RFC 3227).
- **Perché gli altri distrattori sono errati**:
  - *A)* Viola l'Order of Volatility e distrugge la RAM.
  - *C)* Distrugge le prove e non garantisce l'eradicazione della persistenza (rischio reinfezione immediata).
  - *D)* Il Full Interruption Test è un'esercitazione pianificata di DRP, non una risposta a un incidente in corso.
</details>

---

### Domanda 23 (Dominio 5 — Cryptography, PKI & Nonce Reuse)
Un servizio interno cifra i record dei pazienti usando **AES-256-GCM**, ma un bug nel codice riutilizza lo stesso **Nonce/IV** per cifrare più messaggi con la stessa chiave. Inoltre, l'azienda vuole che i clienti verifichino in modo rapido e privato (senza contattare direttamente la CA ad ogni connessione) che il certificato TLS del portale non sia stato revocato. Quali sono l'impatto del bug AES-GCM e il meccanismo PKI richiesto?
- A) Il riutilizzo del Nonce in GCM è innocuo perché AES-256 è lungo 256 bit; abilitare **CRL** scaricata ad ogni richiesta
- B) Il riutilizzo del Nonce in **AES-GCM** compromette sia la confidenzialità sia l'integrità (permette di forgiare tag di autenticazione); abilitare **OCSP Stapling** sul server TLS
- C) Il riutilizzo del Nonce rallenta solo le prestazioni CPU; usare **Certificate Pinning** statico
- D) Sostituire AES-256-GCM con **AES-256-ECB** per evitare l'uso di IV; disabilitare la verifica revoca

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: B) Il riutilizzo del Nonce in AES-GCM compromette sia la confidenzialità sia l'integrità (permette di forgiare tag di autenticazione); abilitare OCSP Stapling sul server TLS**
- **Perché B è corretta**: In modalità **GCM** (basata su CTR + GHASH), riutilizzare `(Chiave, Nonce)` trasforma lo stream cifrante in un *two-time pad* (XOR dei ciphertext rivela lo XOR dei plaintext) e permette di ricavare la chiave di autenticazione GHASH per falsificare messaggi arbitrari. **OCSP Stapling** fa sì che il server TLS alleghi la risposta OCSP firmata dalla CA direttamente nell'handshake, eliminando latenza e leak di privacy verso la CA.
- **Perché gli altri distrattori sono errati**:
  - *A)* La lunghezza della chiave non protegge dal riutilizzo del Nonce in GCM/CTR; la CRL può essere molto grande e lenta.
  - *C)* È una falla crittografica catastrofica, non un problema di performance; il Pinning non verifica la revoca.
  - *D)* ECB è insicuro (rivela pattern e non ha integrità) e disabilitare la revoca accetta certificati compromessi.
</details>

---

### Domanda 24 (Dominio 6 — Switch Layer 2 Troubleshooting & IPS Fail Modes)
Dopo aver abilitato **DHCP Snooping** e **Dynamic ARP Inspection (DAI)** su uno switch di distribuzione Cisco per contrastare attacchi ARP Spoofing, una stampante di rete con indirizzo IP statico perde improvvisamente connettività e i log dello switch mostrano `DAI: invalid ARP packet dropped`. Parallelamente, il management chiede di configurare un IPS inline davanti a un sistema salvavita ospedaliero affinché un guasto hardware dell'IPS **non interrompa mai** il flusso di rete. Come devi intervenire?
- A) Disabilitare completamente DAI sulla VLAN e configurare l'IPS in modalità **Fail-Closed**
- B) Creare una **ARP ACL statica** approvata sullo switch per l'IP/MAC della stampante (mantenendo DAI attivo) e configurare l'IPS ospedaliero in modalità **Fail-Open** (privilegiando Availability/Safety)
- C) Abilitare DTP (`switchport mode dynamic desirable`) sulla porta della stampante e spostare l'IPS in modalità **Fail-Closed**
- D) Configurare la porta della stampante come `ip dhcp snooping trust` e disabilitare Port Security

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: B) Creare una ARP ACL statica approvata sullo switch per l'IP/MAC della stampante (mantenendo DAI attivo) e configurare l'IPS ospedaliero in modalità Fail-Open (privilegiando Availability/Safety)**
- **Perché B è corretta**: DAI valida i pacchetti ARP confrontandoli con la DHCP Snooping Binding Table; i dispositivi con **IP statico** non compaiono in quella tabella e vanno autorizzati tramite una **ARP ACL statica** (`arp access-list`) senza indebolire la protezione della VLAN. Per sistemi salvavita dove l'indisponibilità mette a rischio vite umane, l'IPS va configurato **Fail-Open** (con monitoraggio/allarme immediato).
- **Perché gli altri distrattori sono errati**:
  - *A)* Disabilitare DAI espone l'intera VLAN ad ARP Spoofing; Fail-Closed bloccherebbe il traffico salvavita in caso di guasto.
  - *C)* Abilitare DTP su una porta utente crea una vulnerabilità di **VLAN Hopping**.
  - *D)* Marcare una porta utente/stampante come `trust` permette a chiunque vi si colleghi di lanciare un Rogue DHCP o ARP Spoofing.
</details>

---

### Domanda 25 (Dominio 7 — Cloud SSRF, Shared Responsibility & DevSecOps)
Un'applicazione web ospitata su una VM Cloud IaaS consente agli utenti di inserire un URL per generare un'anteprima PDF. Nei log di sicurezza compare una richiesta verso `http://169.254.169.254/latest/meta-data/iam/security-credentials/`. Quale vulnerabilità è stata sfruttata, chi è responsabile della remediation secondo lo **Shared Responsibility Model** e quale coppia di controlli è più efficace?
- A) **XSS**; responsabile il Cloud Provider; abilitare DNSSEC e RAID 5
- B) **SSRF (Server-Side Request Forgery)**; responsabile il **Cliente**; validare/filtrare gli URL in uscita tramite allow-list lato server e abilitare **IMDSv2** (con token di sessione) + Least Privilege sul ruolo IAM
- C) **CSRF**; responsabile il Cloud Provider; aggiungere l'header `X-Frame-Options`
- D) **SQL Injection**; responsabile il Cliente; usare cifratura AES-256-CBC sui dischi EBS

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: B) SSRF (Server-Side Request Forgery); responsabile il Cliente; validare/filtrare gli URL in uscita tramite allow-list lato server e abilitare IMDSv2 (con token di sessione) + Least Privilege sul ruolo IAM**
- **Perché B è corretta**: L'IP link-local `169.254.169.254` è il servizio di metadata cloud (IMDS): indurre il server a interrogarlo è un classico attacco **SSRF** volto a rubare credenziali IAM temporanee. In **IaaS**, la sicurezza del codice applicativo, dell'OS guest e delle configurazioni IAM è responsabilità del **Cliente**. La difesa combina validazione rigorosa degli URL (allow-list + blocco range privati/link-local) e **IMDSv2** (che richiede un header PUT di sessione non forgiabile con una semplice GET SSRF).
- **Perché gli altri distrattori sono errati**:
  - *A)* Non è XSS (che gira nel browser della vittima) e il provider non corregge bug del codice del cliente.
  - *C)* CSRF sfrutta la sessione del browser di un utente autenticato; `X-Frame-Options` mitiga Clickjacking.
  - *D)* Non riguarda query SQL e la cifratura at-rest non ferma richieste HTTP applicative.
</details>

---

### Domanda 26 (Dominio 1, 3 & 7 — Cross-Domain: OT/ICS, Compensating Controls & Code of Ethics)
Un impianto di trattamento acque utilizza PLC SCADA legacy (non più supportati dal produttore e non patchabili) che presentano una vulnerabilità remota nota. Il responsabile di stabilimento chiede di lanciare una scansione attiva Nmap/exploit durante il turno di lavoro per "dimostrare che non succede nulla" e, se emerge un problema, di ometterlo dal report all'autorità regolatoria per evitare sanzioni. Come deve agire il practitioner SSCP?
- A) Eseguire la scansione attiva e omettere il risultato per lealtà verso il datore di lavoro (Canone 3)
- B) Rifiutare la scansione attiva sui PLC live e l'omissione del report (**Canone 1 — Protect society/infrastructure** e **Canone 2 — Act honestly/legally** prevalgono sul Canone 3); implementare **Compensating Controls** (segmentazione **Purdue Model / IDMZ**, firewall industriale allow-list e monitoraggio passivo)
- C) Spegnere immediatamente l'impianto senza avvisare nessuno e installare un antivirus desktop sui PLC
- D) Collegare i PLC a una DMZ pubblica per monitorarli meglio dal cloud

<details>
<summary>Mostra Risposta e Spiegazione (con Analisi dei Distrattori)</summary>

**Risposta corretta: B) Rifiutare la scansione attiva sui PLC live e l'omissione del report (Canone 1 — Protect society/infrastructure e Canone 2 — Act honestly/legally prevalgono sul Canone 3); implementare Compensating Controls (segmentazione Purdue Model / IDMZ, firewall industriale allow-list e monitoraggio passivo)**
- **Perché B è corretta**: Questa domanda integra 3 pilastri SSCP: (1) **ISC2 Code of Ethics**: un impianto idrico è infrastruttura critica (Canone 1) e falsificare un report viola il Canone 2 — entrambi prevalgono sul Canone 3; (2) **OT/ICS Security**: mai eseguire scansioni attive invasive su PLC live; (3) **Compensating Controls**: quando un asset legacy non è patchabile, lo si isola tramite segmentazione (Purdue Model), filtraggio stretto e monitoraggio passivo.
- **Perché gli altri distrattori sono errati**:
  - *A)* Viola gravemente i Canoni 1 e 2 e mette a rischio la continuità/sicurezza dell'impianto.
  - *C)* Un arresto non autorizzato viola Change Management e Safety; i PLC non supportano agenti AV desktop standard.
  - *D)* Esporre PLC su una DMZ pubblica aumenta drasticamente la superficie d'attacco.
</details>
