# Dominio 3 — Security Architecture and Engineering (13%)

Il Dominio 3 è il cuore tecnico-architetturale del CISSP: modelli formali di sicurezza, criteri di valutazione, architettura hardware sicura, crittografia avanzata, PKI, sicurezza dei siti fisici e sistemi antincendio.

---

## 3.1 Principi di Progettazione Sicura

- **Least Privilege & Separation of Duties**
- **Defense in Depth** (difesa a strati indipendenti)
- **Fail Secure (Fail Closed)** vs **Fail Open**: in caso di guasto, i controlli di sicurezza devono negare l'accesso (*fail closed*), tranne quando è in gioco la **vita umana** (es. porte di emergenza antincendio devono essere **fail open / fail safe**!).
- **Economy of Mechanism** (semplicità = meno bug) e **Complete Mediation** (verificare *ogni* accesso, senza fidarsi di cache non validate).
- **Open Design** (Principio di Kerckhoffs: no Security through Obscurity).
- **Zero Trust** e **Privacy by Design**.

---

## 3.2 Modelli Formali di Sicurezza (Classicissimo CISSP!)

| Modello | Obiettivo Primario | Regole Chiave (da memorizzare!) |
| :--- | :---: | :--- |
| **Bell-LaPadula (BLP)** | **Confidentiality** (MAC, militare) | **Simple Security Property ("No Read Up")**: non puoi leggere livelli superiori.<br>**\*-Property ("No Write Down")**: non puoi scrivere verso livelli inferiori (evita leak).<br>**Strong \*-Property**: lettura/scrittura solo allo stesso livello |
| **Biba** | **Integrity** (commerciale/dati) | Esatto opposto di BLP:<br>**Simple Integrity ("No Read Down")**: non leggere dati meno affidabili.<br>**\*-Integrity ("No Write Up")**: non corrompere dati di livello superiore |
| **Clark-Wilson** | **Integrity** (transazioni business) | Usa **Well-Formed Transactions** (es. partita doppia), **Separation of Duties** e **Transformation Procedures (TP)** per modificare **Constrained Data Items (CDI)**; separa utenti da dati tramite programmi fidati |
| **Brewer-Nash (Chinese Wall)** | **Conflitto di Interessi** (Consulenza/Finanza) | Controllo dinamico: se un consulente accede ai dati della Banca A, gli viene dinamicamente bloccato l'accesso ai dati della concorrente Banca B |
| **State Machine** | Transizioni sicure | Se il sistema parte in uno stato sicuro e ogni transizione preserva la sicurezza, il sistema resta sempre sicuro |
| **Non-Interference** | Isolamento flussi | Le azioni di soggetti a livello alto non devono produrre alcun effetto osservabile (neanche via *covert channels*) sui soggetti a livello basso |
| **Information Flow / Lattice** | Controllo flussi | Basato su un reticolo matematico di etichette di sicurezza |

---

## 3.3 Criteri di Valutazione e Architettura Hardware

### Common Criteria (ISO/IEC 15408)
Sostituisce gli storici TCSEC (*Orange Book*) e ITSEC:
- **TOE (Target of Evaluation)**: il prodotto valutato.
- **PP (Protection Profile)**: requisiti di sicurezza generici per una classe di prodotti (es. firewall).
- **ST (Security Target)**: dichiarazione del vendor sulle funzionalità di sicurezza specifiche del proprio prodotto.
- **EAL (Evaluation Assurance Level — da EAL1 a EAL7)**: livello di rigore della verifica (EAL1 = test funzionale base; EAL4 = progettazione metodica/commerciale; EAL7 = progettazione formalmente verificata matematicamente).

### Architettura di Sistema e Sicurezza Hardware
- **TCB (Trusted Computing Base)**: l'insieme di hardware, firmware e software critico responsabile dell'applicazione della security policy.
- **Security Perimeter**: confine che separa la TCB dal resto del sistema.
- **Reference Monitor**: concetto astratto che media ogni accesso tra soggetti e oggetti (deve essere *tamperproof*, *always invoked* e *small enough to be verified*); la sua implementazione concreta è il **Security Kernel**.
- **CPU Protection Rings**: Ring 0 (Kernel — massimo privilegio), Ring 1–2 (Driver/servizi), Ring 3 (User Mode — applicazioni).
- **TPM** (chip motherboard per chiavi/measured boot), **HSM** (appliance FIPS 140-3 per chiavi critiche), **TEE / Secure Enclave** (Intel SGX, ARM TrustZone per *Data in Use*).
- **Side-Channel Attacks**: estrazione di segreti osservando consumo elettrico (DPA), tempo di esecuzione (*Timing Attack*), emissioni elettromagnetiche (**TEMPEST** — mitigato con gabbia di Faraday) o speculazione CPU (Spectre/Meltdown).
- **Covert Channels**: canali nascosti per esfiltrare dati violando la policy (*Covert Storage Channel* vs *Covert Timing Channel*).

---

## 3.4 Crittografia Avanzata, PKI e TLS 1.3

- **Simmetrica**: **AES-256-GCM** (AEAD), ChaCha20-Poly1305. Evitare ECB, DES, 3DES, RC4.
- **Asimmetrica**: RSA (fattorizzazione), **ECC** (logaritmo discreto su curve ellittiche — chiavi molto più corte a parità di sicurezza), **ECDHE** (garantisce **Perfect Forward Secrecy**).
- **Integrità & Firme**: SHA-256/SHA-3, HMAC (integrità+autenticità), Firma Digitale (+ non-ripudio), Argon2id/bcrypt + Salt per password.
- **PKI**: Root CA (offline in HSM), Intermediate CA, RA, X.509 v3, CRL, OCSP, **OCSP Stapling**, Certificate Transparency.
- **TLS 1.3**: 1-RTT handshake, rimozione cipher deboli/statici, solo PFS e AEAD.
- **Attacchi Crittografici**: Known-Plaintext, Chosen-Plaintext, Meet-in-the-Middle (motivo per cui 2DES è debole e nacque 3DES), Birthday Attack (collisioni hash), Padding Oracle, Quantum (algoritmo di **Shor** rompe RSA/ECC; algoritmo di **Grover** dimezza la forza effettiva delle chiavi simmetriche $\rightarrow$ usare **AES-256** e **PQC** come ML-KEM/ML-DSA).

### Matrice Rapida Algoritmi Crittografici & Resistenza Post-Quantum
| Categoria | Algoritmi Raccomandati Oggi | Deprecati / Vietati | Impatto Quantum & Migrazione PQC |
| :--- | :--- | :--- | :--- |
| **Simmetrica (AEAD)** | `AES-256-GCM`, `ChaCha20-Poly1305` | DES, 3DES, RC4, AES-ECB | Grover dimezza bit effettivi $\rightarrow$ **AES-256** (128-bit effettivi) resta sicuro |
| **Key Exchange / Firma** | `ECDHE (X25519/P-384)`, `Ed25519`, `ECDSA` | RSA-1024, static RSA, DSA | Shor rompe RSA/ECC $\rightarrow$ migrare a **ML-KEM (FIPS 203)** e **ML-DSA (FIPS 204)** |
| **Hash & Password KDF** | `SHA-256`, `SHA-3`, `Argon2id` + Salt | MD5, SHA-1, unsalted hash | Usare SHA-384/512 per lunga durata; Argon2id resiste ad ASIC/GPU |

> **Approfondimento tecnico**: per comandi `openssl` reali, configurazione NGINX TLS 1.3 hardened e matrici decisionali complete vedi [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md).

---

## 3.5 Sicurezza Fisica, CPTED e Sistemi Antincendio

### CPTED (Crime Prevention Through Environmental Design)
Progettazione architettonica per scoraggiare intrusioni tramite: *Natural Surveillance* (visibilità, illuminazione), *Natural Access Control* (percorsi guidati, recinzioni, bollards, mantrap) e *Territorial Reinforcement* (confini chiari).

### Controlli Ambientali (HVAC & Energia)
- **Umidità relativa ideale nel data center**: **40%–60%** (troppo bassa $\rightarrow$ elettricità statica ESD; troppo alta $\rightarrow$ condensa e corrosione).
- **Pressione positiva** nella sala server (impedisce l'ingresso di polvere/fumo dall'esterno).
- **Anomalie Elettriche**: *Blackout* (assenza totale prolungata), *Fault* (assenza momentanea), *Brownout* (calo prolungato tensione), *Sag* (calo breve), *Surge* (picco prolungato), *Spike* (picco istantaneo). Mitigazione: **UPS** + **Generatore**.

### Classi di Incendio e Sistemi di Estinzione (Classico CISSP!)

| Classe | Combustibile | Estinguente Corretto |
| :---: | :--- | :--- |
| **A** | Materiali solidi comuni (carta, legno) | Acqua, Soda-Acid |
| **B** | Liquidi infiammabili (carburanti, oli) | CO₂, Schiuma, Halon/Clean Agents |
| **C** | **Apparecchiature elettriche sotto tensione** | **CO₂** (attenzione: soffoca le persone in locali presidiati!), **FM-200 / Halon-substitutes (Clean Agents)** |
| **D** | Metalli combustibili | Polveri secche speciali |
| **K** | Oli e grassi da cucina | Agenti chimici umidi |

- **Tipi di Sprinkler ad Acqua**:
  - *Wet Pipe*: tubi sempre pieni d'acqua (rischio congelamento/perdite accidentali).
  - *Dry Pipe*: tubi riempiti d'aria pressurizzata; l'acqua entra solo all'apertura della testina.
  - *Deluge*: testine aperte, rilascia enormi volumi d'acqua (mai nei data center!).
  - **Pre-Action (Raccomandato per Data Center)**: combina dry pipe + doppio trigger (rilevatore di fumo riempie i tubi, ma l'acqua esce solo se il calore fonde la testina sprinkler $\rightarrow$ previene allagamenti accidentali!).
