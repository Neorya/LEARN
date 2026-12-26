# Dominio 1 — General Security Concepts (12%)

Il Dominio 1 stabilisce le fondamenta concettuali della sicurezza informatica: tassonomia dei controlli, principi fondamentali (CIA, AAA, Zero Trust), sicurezza fisica, gestione del cambiamento e crittografia applicata.

---

## 1.1 Categorie e Tipi di Controlli di Sicurezza

Un **controllo di sicurezza** è una salvaguardia o contromisura progettata per ridurre il rischio. CompTIA SY0-701 classifica i controlli lungo due dimensioni ortogonali: **Categoria** (natura del controllo) e **Funzione/Tipo** (momento e modo in cui agisce).

### Le 4 Categorie di Controlli

| Categoria | Descrizione | Esempi Concreti |
| :--- | :--- | :--- |
| **Technical (Logical)** | Implementati tramite hardware, software o firmware | Firewall, IDS/IPS, crittografia TLS/AES, ACL, MFA, EDR, SIEM |
| **Managerial (Administrative)** | Policy, procedure, governance e gestione del rischio | Security Policy, Risk Assessment, SOP, Security Awareness Training, NDA |
| **Operational** | Implementati principalmente da persone nelle attività quotidiane | Guardie giurate, turni SOC, patch management operativo, audit manuali, tabletop exercise |
| **Physical** | Proteggono l'ambiente fisico, edifici, sale server e dispositivi | Badge RFID, tornelli, mantrap, telecamere CCTV, recinzioni, lucchetti Kensington, estintori |

### I 6 Tipi (Funzioni) di Controlli

1. **Preventive (Preventivo)**: impedisce che un incidente si verifichi (es. Firewall con `deny`, ACL, MFA, recinzione alta, mantrap, cifratura).
2. **Deterrent (Deterrente)**: scoraggia l'attaccante dal tentare l'attacco (es. cartelli "Area Videosorvegliata", illuminazione perimetrale, banner legale di login, cani da guardia).
3. **Detective (Rilevativo)**: individua un evento durante o dopo che si è verificato (es. IDS, SIEM, log di audit, sensori di movimento, telecamere CCTV non monitorate in tempo reale).
4. **Corrective (Correttivo)**: ripristina il sistema o riduce l'impatto dopo un incidente (es. ripristino da backup, applicazione di una patch di emergenza, isolamento EDR di un host compromesso, estintore).
5. **Compensating (Compensativo)**: controllo alternativo adottato quando il controllo primario non è fattibile per motivi tecnici o di costo (es. segmentazione di rete rigorosa e virtual patching WAF davanti a un server legacy non più aggiornabile).
6. **Directive (Direttivo)**: istruisce, guida o impone un comportamento conforme (es. Acceptable Use Policy, segnaletica "Accesso riservato al personale autorizzato", procedure obbligatorie di gestione dati).

> **Trucco d'esame SY0-701**: Un controllo spesso appartiene a una categoria e a un tipo contemporaneamente. Ad esempio, una **guardia giurata** è un controllo *Physical/Operational* con funzione *Deterrent*, *Preventive* e *Detective*. Una **Policy** è *Managerial* e *Directive*.

---

## 1.2 Concetti Fondamentali di Sicurezza

### La Triade CIA e il Non-Ripudio

- **Confidentiality (Riservatezza)**: garantire che i dati siano accessibili solo a soggetti autorizzati. *Meccanismi*: crittografia (AES, TLS), controlli d'accesso (RBAC/ACL), steganografia, data masking.
- **Integrity (Integrità)**: garantire che i dati non siano alterati in modo non autorizzato, sia a riposo (*at rest*) che in transito (*in transit*). *Meccanismi*: funzioni di hash crittografiche (SHA-256), HMAC, firme digitali, FIM (*File Integrity Monitoring*).
- **Availability (Disponibilità)**: garantire che sistemi e dati siano accessibili quando richiesti dagli utenti autorizzati. *Meccanismi*: ridondanza, RAID, clustering HA, load balancing, failover, backup, mitigazione DDoS, UPS/generatori.
- **Non-Repudiation (Non Ripudio)**: garanzia che l'autore di un'azione o di un messaggio non possa negarne in seguito la paternità. *Meccanismo chiave*: **Firma Digitale** (hash firmato con la chiave privata del mittente, verificabile con la sua chiave pubblica tramite PKI).

### Framework AAA

| Componente | Significato | Esempi |
| :--- | :--- | :--- |
| **Authentication** | Verifica dell'identità dichiarata ("Chi sei?") | Password, smart card, biometria, certificati client, FIDO2 |
| **Authorization** | Determinazione dei permessi concessi ("Cosa puoi fare?") | RBAC, ABAC, ACL, gruppi AD, policy IAM |
| **Accounting** | Tracciamento e registrazione delle azioni svolte ("Cosa hai fatto?") | Log di sistema, RADIUS/TACACS+ accounting, audit trail, SIEM |

> Nota: **Authenticating People** (credenziali utente, MFA) differisce da **Authenticating Systems** (certificati macchina mTLS, 802.1X EAP-TLS, TPM attestation).

### Gap Analysis

La **Gap Analysis** confronta lo stato attuale della postura di sicurezza (*Current State*) con uno stato desiderato (*Target State*, es. requisiti ISO 27001, NIST CSF o PCI-DSS) per identificare le lacune (*gap*) e pianificare la roadmap di rimedio.

---

## 1.3 Zero Trust Architecture (ZTA) — NIST SP 800-207

Il paradigma **Zero Trust** elimina la fiducia implicita basata sulla posizione di rete ("Never Trust, Always Verify"). Ogni richiesta di accesso viene autenticata, autorizzata e cifrata dinamicamente indipendentemente dal fatto che provenga dalla LAN aziendale o da Internet.

### I Due Piani dell'Architettura Zero Trust

```
+-------------------------------------------------------------------+
|                         CONTROL PLANE                             |
|  [Policy Engine (PE)]  <--->  [Policy Administrator (PA)]         |
|  (Decisione: Allow/Deny       (Genera token/credenziali sessione  |
|   usando Trust Algorithm)      e istruisce il PEP)                |
+---------------------------------+---------------------------------+
                                  |
==================================|==================================
                                  v
+-------------------------------------------------------------------+
|                          DATA PLANE                               |
|  [Subject / Endpoint] ---> [Policy Enforcement Point (PEP)] --->  |
|                            (Proxy/Gateway che apre/chiude         |
|                             la connessione verso la risorsa)      |
+-------------------------------------------------------------------+
```

- **Control Plane**:
  - **Adaptive Identity**: l'identità è valutata continuamente in base al contesto (dispositivo, geolocalizzazione, postura EDR, orario).
  - **Threat Scope Reduction**: riduzione della superficie d'attacco tramite microsegmentazione e accesso *least privilege*.
  - **Policy-Driven Access Control**: accesso governato da policy centralizzate.
  - **Policy Engine (PE)**: decide se concedere, negare o revocare l'accesso usando il *Trust Algorithm* e feed esterni (SIEM, TI, EDR, PKI).
  - **Policy Administrator (PA)**: stabilisce o termina il percorso di comunicazione tra soggetto e risorsa istruendo il PEP.
- **Data Plane**:
  - **Implicit Trust Zones**: zone ristrette al minimo indispensabile (idealmente singolo workload).
  - **Subject/System**: utente, applicazione o servizio che richiede l'accesso.
  - **Policy Enforcement Point (PEP)**: punto che abilita, monitora e termina fisicamente le connessioni tra soggetto e risorsa.

---

## 1.4 Sicurezza Fisica e Tecnologie di Deception

### Controlli di Sicurezza Fisica
- **Bollards (Dissuasori)**: impediscono lo sfondamento veicolare (*ram-raiding*).
- **Access Control Vestibule (Mantrap)**: doppia porta interbloccata (la seconda si apre solo quando la prima è chiusa) per prevenire **tailgating** (ingresso non autorizzato seguendo qualcuno) e **piggybacking** (ingresso con il consenso inconsapevole di chi apre).
- **Fencing & Lighting**: controllo perimetrale e deterrenza notturna.
- **Badge / Biometrics / Video Surveillance**: controllo accessi e rilevazione.
- **Sensors**: infrarossi, pressione, microonde, umidità, temperatura, rilevatori di fumo.
- **Faraday Cage**: schermatura elettromagnetica per bloccare segnali RF e prevenire intercettazioni TEMPEST o comunicazioni cellulari/Wi-Fi.

### Deception and Disruption Technology
Tecniche di difesa attiva progettate per ingannare gli attaccanti, rallentarli e raccogliere *Threat Intelligence*:
- **Honeypot**: singolo sistema esca che simula servizi vulnerabili per attirare e studiare gli attaccanti.
- **Honeynet**: intera rete di honeypot interconnessi che simula un'infrastruttura aziendale realistica.
- **Honeyfile**: file esca (es. `passwords_admin.xlsx`) monitorato tramite FIM/SIEM; qualsiasi accesso genera un alert ad alta fedeltà.
- **Honeytoken**: credenziale falsa, API key fasulla o record DB fittizio inserito per rilevare immediatamente esfiltrazioni o movimenti laterali.

---

## 1.5 Change Management

La gestione strutturata delle modifiche previene interruzioni operative, regressioni di sicurezza e derive di configurazione (*configuration drift*).

### Processi Business del Change Management
1. **Approval Process**: revisione da parte del **CAB** (*Change Advisory Board*).
2. **Ownership**: assegnazione di un responsabile tecnico e di business.
3. **Stakeholders**: comunicazione preventiva a tutti i gruppi impattati.
4. **Impact Analysis**: valutazione dei rischi su CIA, dipendenze e SLA.
5. **Test Results**: validazione in ambiente di staging/test prima della produzione.
6. **Backout Plan (Rollback Plan)**: procedura dettagliata per tornare allo stato precedente in caso di fallimento.
7. **Maintenance Window**: finestra temporale concordata a basso impatto per eseguire la modifica.
8. **Standard Operating Procedure (SOP)**: istruzioni passo-passo ripetibili.

### Implicazioni Tecniche
- **Allow Lists / Deny Lists** aggiornate, **Restricted Activities** (es. *change freeze* durante picchi stagionali), **Downtime** pianificato, **Service Restart**, **Application Restart**, **Legacy Applications** e **Dependencies**.
- **Documentazione**: aggiornamento di diagrammi di rete, inventario asset, baseline di configurazione e version control (Git).

---

## 1.6 Soluzioni Crittografiche e PKI

### Crittografia Simmetrica vs Asimmetrica

| Caratteristica | Crittografia Simmetrica | Crittografia Asimmetrica |
| :--- | :--- | :--- |
| **Chiavi** | Una sola chiave condivisa | Coppia di chiavi (Pubblica + Privata) |
| **Velocità** | Molto veloce (ideale per grandi volumi di dati / bulk encryption) | Lenta (computazionalmente onerosa) |
| **Scalabilità** | Scambio chiave complesso ($n(n-1)/2$ chiavi) | Eccellente per scambio chiavi e firme digitali |
| **Algoritmi principali** | **AES** (128/192/256 bit, GCM/CBC), **ChaCha20**, 3DES (legacy) | **RSA**, **ECC** (ECDSA, ECDHE), **Diffie-Hellman (DH)** |

> **Crittografia Ibrida (es. TLS 1.3)**: usa la crittografia asimmetrica (ECDHE) durante l'handshake per negoziare in modo sicuro una **chiave di sessione simmetrica** effimera (garantendo *Perfect Forward Secrecy*), e poi usa la crittografia simmetrica (AES-256-GCM o ChaCha20-Poly1305) per cifrare il traffico dati.

### Livelli di Crittografia dei Dati
- **Full-Disk Encryption (FDE)**: BitLocker (Windows), FileVault (macOS), LUKS (Linux). Protegge i dati *at rest* in caso di furto fisico del disco.
- **Partition / Volume / File / Database (TDE)** e **Record-level encryption**.
- **Transport / Communication**: TLS 1.3 (HTTPS), IPsec (VPN), SSH, SRTP.

### Hardware Crittografico e Gestione delle Chiavi
- **TPM (Trusted Platform Module)**: chip hardware saldato sulla scheda madre; archivia chiavi di cifratura disco (es. BitLocker), misura l'integrità del boot (*Measured Boot* / *Remote Attestation*).
- **HSM (Hardware Security Module)**: appliance dedicata (o cloud HSM) resistente alle manomissioni fisiche (*FIPS 140-3*) per generare, custodire e utilizzare chiavi crittografiche critiche (es. Root CA) senza mai esporle in chiaro.
- **Key Management System (KMS)**: gestione centralizzata del ciclo di vita delle chiavi (generazione, distribuzione, rotazione, revoca, distruzione).
- **Secure Enclave**: area isolata a livello di processore per operazioni crittografiche sensibili (es. Apple Secure Enclave, Intel SGX).

### Hashing, Salting, Key Stretching e Firme Digitali
- **Hashing**: funzione unidirezionale che produce un digest a lunghezza fissa (**SHA-256**, **SHA-3**; evitare MD5 e SHA-1 perché vulnerabili a collisioni). Garantisce **Integrità**.
- **Salting**: aggiunta di un valore casuale univoco (*salt*) a ogni password prima dell'hashing per neutralizzare **rainbow tables** e attacchi a dizionario precalcolati.
- **Key Stretching**: algoritmi deliberatamente lenti e memory-hard (**Argon2**, **bcrypt**, **scrypt**, **PBKDF2**) che aumentano il costo computazionale degli attacchi brute-force offline.
- **HMAC (Hash-based Message Authentication Code)**: combina una funzione di hash con una chiave segreta condivisa per fornire **Integrità + Autenticità**.
- **Digital Signature**: il mittente calcola l'hash del messaggio e lo cifra con la propria **chiave privata**. Il destinatario decifra con la **chiave pubblica** del mittente e confronta l'hash. Garantisce **Integrità, Autenticità e Non-Ripudio**.

### PKI (Public Key Infrastructure)
Infrastruttura di ruoli, policy e componenti per gestire certificati digitali **X.509**:
- **CA (Certificate Authority)**: autorità fidata che emette e firma i certificati (Root CA idealmente **offline**; Intermediate/Issuing CA online).
- **RA (Registration Authority)**: verifica l'identità del richiedente prima che la CA emetta il certificato.
- **CSR (Certificate Signing Request)**: richiesta firmata contenente chiave pubblica e identità (CN, SAN) inviata alla CA.
- **Tipi di Certificati**:
  - *Wildcard* (`*.esempio.it`): copre un livello di sottodomini.
  - *SAN (Subject Alternative Name)*: elenca più domini/IP in un unico certificato.
  - *Self-signed*: firmato da sé stesso (solo per test interni, non fidato dai browser).
  - *Code Signing*: verifica l'integrità e l'autore di software/script.
- **Revoca dei Certificati**:
  - **CRL (Certificate Revocation List)**: lista periodica di certificati revocati pubblicata dalla CA.
  - **OCSP (Online Certificate Status Protocol)**: interrogazione in tempo reale sullo stato di un certificato.
  - **OCSP Stapling**: il web server allega direttamente la risposta OCSP firmata dalla CA nell'handshake TLS, migliorando privacy e latenza.
- **Key Escrow**: deposito sicuro di una copia della chiave privata presso una terza parte fidata per il recupero in caso di perdita.

### Tecnologie Emergenti e Offuscamento
- **Obfuscation**: **Steganografia** (nascondere dati in immagini/audio), **Tokenization** (sostituire dati sensibili come PAN carte di credito con token privi di valore matematico), **Data Masking** (oscurare parzialmente dati in ambienti non-prod).
- **Blockchain**: registro distribuito e immutabile basato su blocchi collegati crittograficamente tramite hash.
- **Post-Quantum Cryptography (PQC)**: algoritmi resistenti ai computer quantistici (es. basati su reticoli come **ML-KEM / Kyber** e **ML-DSA / Dilithium** standardizzati dal NIST) per contrastare la minaccia *"Harvest Now, Decrypt Later"* contro RSA ed ECC.

---

## 1.7 Comandi Rapidi & Trappole d'Esame (Dominio 1)

- **Verifica catena certificati e OCSP Stapling**:
  ```bash
  openssl s_client -connect app.esempio.it:443 -servername app.esempio.it -status -showcerts </dev/null
  ```
- **Trappola classica (Chiave Pubblica vs Privata)**: per la **confidenzialità** si cifra con la *chiave pubblica del destinatario*; per la **firma digitale / non-ripudio** si firma l'hash con la *chiave privata del mittente*.
- **Approfondimento completo**: consulta [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) per il diagramma TLS 1.3 1-RTT, configurazioni Nginx hardened e playbook di troubleshooting PKI.
