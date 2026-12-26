# 06 — Cloud Computing, IoT/OT, Cryptography & AI-Assisted Hacking (Moduli 18–20 + CEH v13 AI)

Questo capitolo conclusivo copre gli ambienti moderni di infrastruttura (**IoT/OT**, **Cloud & Container**), i fondamenti di **Crittografia e PKI** e la grande novità della versione **CEH v13**: l'uso dell'**Intelligenza Artificiale** sia a supporto delle attività di ethical hacking sia come nuova superficie d'attacco da proteggere.

---

## 1. IoT & OT / ICS / SCADA Security (Modulo 18)

### 1.1 Differenze Critiche: IT vs OT (Operational Technology)
| Dimensione | Ambiente IT (Enterprise) | Ambiente OT / ICS / SCADA |
| :--- | :--- | :--- |
| **Priorità CIA** | **C**onfidentiality -> **I**ntegrity -> **A**vailability | **A**vailability & **Safety** -> **I**ntegrity -> **C**onfidentiality |
| **Patch Management** | Frequente e automatizzato | Raro (finestre di fermo impianto pianificate, sistemi legacy) |
| **Scansione Attiva** | Standard (`nmap`, Nessus) | **Pericolosa!** Può bloccare PLC/RTU; preferire **monitoring passivo** |
| **Ciclo di Vita Asset** | 3–5 anni | 15–25 anni |

### 1.2 Protocolli IoT e OT Chiave per l'Esame
- **Modbus TCP (Porta `502`)**: Protocollo industriale legacy ampiamente usato nei PLC; **privo di autenticazione e crittografia** native.
- **DNP3 (Porta `20000`)**: Usato in reti elettriche e utility; supporta estensioni di autenticazione sicura (Secure Authentication).
- **MQTT (Porte `1883` in chiaro / `8883` TLS)**: Protocollo leggero *Publish/Subscribe* tramite broker, standard de facto nell'IoT.
- **CoAP (Porta `5683` UDP / `5684` DTLS)**: Protocollo RESTful leggero per sensori vincolati.
- **Zigbee / Z-Wave / BLE**: Protocolli wireless a corto raggio e basso consumo per domotica e sensori industriali.

### 1.3 Architettura Difensiva OT: Modello Purdue
```text
 [ Livello 4-5: Enterprise IT Network (ERP, Email, Internet) ]
 ====================== IT/OT DMZ (Firewall + Jump Host) ======================
 [ Livello 3:   Site Operations (Historian, Patch Server, AD OT) ]
 [ Livello 2:   Supervisory Control (SCADA, HMI) ]
 [ Livello 1:   Basic Control (PLC, RTU, IED) ]
 [ Livello 0:   Physical Process (Sensori, Valvole, Attuatori) ]
```
- **Contromisure IoT/OT**: Segmentazione rigorosa con **DMZ IT/OT** (o *Data Diode* unidirezionali in impianti critici), cambio credenziali di default, firma digitale del firmware (*Secure Boot*), disabilitazione interfacce fisiche di debug (UART/JTAG) in produzione, IDS passivo OT-aware (Nozomi, Claroty).

---

## 2. Cloud Computing & Container Security (Modulo 19)

### 2.1 Modello di Responsabilità Condivisa (Shared Responsibility Model)
| Livello | On-Premises | IaaS (EC2/VM) | PaaS (App Engine/RDS) | SaaS (M365/Workspace) |
| :--- | :---: | :---: | :---: | :---: |
| **Dati, Identità (IAM), Configurazione Client** | Cliente | Cliente | Cliente | Cliente |
| **Applicazioni e Codice** | Cliente | Cliente | Cliente | Provider |
| **Sistema Operativo, Patch, Firewall OS** | Cliente | Cliente | Provider | Provider |
| **Hypervisor, Rete Fisica, Datacenter** | Cliente | Provider | Provider | Provider |

> **Trappola d'esame**: In **tutti** i modelli cloud (incluso **SaaS**), il **Cliente resta sempre responsabile dei propri dati, della classificazione, della gestione degli accessi utente (IAM/MFA) e della configurazione corretta dei permessi**.

### 2.2 Rischi Cloud & Container Principali e Contromisure
- **Misconfigurazioni Storage (S3 Bucket / Azure Blob / GCS)**: Bucket esposti pubblicamente senza cifratura o con ACL permissive. *Difesa*: `Block Public Access` a livello di account, cifratura at-rest (KMS), audit continuo con **CSPM** (Cloud Security Posture Management).
- **IAM Over-Privileged & Metadata Service**: Ruoli con permessi wildcard (`*:*`) o accesso non protetto al servizio metadati (`169.254.169.254`) via SSRF. *Difesa*: Principio del minimo privilegio, credenziali temporanee (STS), **IMDSv2** (richiede token di sessione PUT).
- **Sicurezza Container & Kubernetes**:
  - **Container Escape**: Esecuzione di container con flag `--privileged`, mount di `/var/run/docker.sock` o utente `root` nel container.
  - **Difese**: Immagini minimali (distroless/Alpine), esecuzione non-root (`USER 1000`), filesystem read-only, scansione immagini CI/CD (`trivy`), **Kubernetes RBAC**, **NetworkPolicies** (isolamento pod-to-pod) e **Pod Security Standards**.

---

## 3. Cryptography & PKI (Modulo 20)

La crittografia garantisce **Confidenzialità**, **Integrità**, **Autenticazione** e **Non Ripudio**.

### 3.1 Algoritmi Simmetrici vs Asimmetrici vs Hashing
| Categoria | Chiavi | Velocità | Algoritmi Moderni Raccomandati | Algoritmi Obsoleti / Insicuri | Uso Principale |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Simmetrica** | 1 chiave condivisa | Molto alta | **AES-128/256 (GCM)**, **ChaCha20-Poly1305** | DES, 3DES, RC4, Blowfish | Cifratura bulk dati (dischi, traffico TLS) |
| **Asimmetrica** | Coppia Pubblica / Privata | Lenta | **RSA (2048/4096-bit)**, **ECC (ECDSA/ECDH)**, **Diffie-Hellman (ECDHE)** | RSA < 2048-bit | Scambio chiavi, firme digitali, certificati |
| **Hashing** | Nessuna (unidirezionale) | Molto alta | **SHA-256**, **SHA-3**, **Argon2 / bcrypt** (password) | **MD5**, **SHA-1** (collisioni) | Integrità file, HMAC, storage password |

- **Firma Digitale**: Il mittente calcola l'hash del messaggio e lo firma con la propria **chiave privata**; il destinatario verifica con la **chiave pubblica** del mittente (garantisce **Integrità, Autenticazione e Non Ripudio**, non confidenzialità).
- **Crittografia Ibrida (es. TLS 1.3)**: Usa crittografia asimmetrica (**ECDHE**) per negoziare in modo sicuro una chiave di sessione temporanea (garantendo **Perfect Forward Secrecy**) e crittografia simmetrica (**AES-GCM**) per cifrare i dati ad alta velocità.

### 3.2 PKI (Public Key Infrastructure) e Revoca Certificati
- **Componenti**: **CA** (Certificate Authority — emette certificati X.509), **RA** (Registration Authority — verifica identità), **CSR** (Certificate Signing Request).
- **Revoca**:
  - **CRL (Certificate Revocation List)**: Lista periodica dei certificati revocati (può risultare non aggiornata in tempo reale).
  - **OCSP (Online Certificate Status Protocol)**: Interrogazione in tempo reale sullo stato di un certificato.
  - **OCSP Stapling**: Il web server allega direttamente la risposta OCSP firmata dalla CA nell'handshake TLS (migliora privacy e latenza).
- **Attacchi Crittografici Concettuali**:
  - **Birthday Attack**: Sfrutta il paradosso del compleanno per trovare **collisioni** di hash (riduce la complessità da $2^n$ a $2^{n/2}$).
  - **Downgrade Attack (es. POODLE, BEAST)**: Forza client e server a negoziare una versione SSL/TLS obsoleta. *Difesa*: Disabilitare SSLv3, TLS 1.0 e TLS 1.1; usare **TLS 1.2/1.3** con cifrari AEAD.
  - **Post-Quantum Cryptography (PQC)**: Standard NIST (ML-KEM / Kyber, ML-DSA / Dilithium) per resistere a futuri computer quantistici (*Harvest Now, Decrypt Later*).

```bash
# Comandi OpenSSL utili per audit certificati e cifratura (CEH Practical)
openssl s_client -connect example.org:443 -tls1_3 < /dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates
openssl dgst -sha256 documento.txt
openssl enc -aes-256-cbc -pbkdf2 -salt -in segreto.txt -out segreto.enc
```

---

## 4. AI-Assisted Ethical Hacking & AI Security (Novità CEH v13)

**CEH v13** integra l'Intelligenza Artificiale in due direzioni complementari: l'uso dell'AI per potenziare le fasi dell'ethical hacking e la difesa dei sistemi basati su modelli AI/LLM.

### 4.1 AI a Supporto delle Fasi dell'Ethical Hacking (Uso Autorizzato)
| Fase | Applicazione AI-Assisted in CEH v13 | Beneficio Principale |
| :--- | :--- | :--- |
| **Reconnaissance** | Correlazione automatizzata di dati OSINT, sintesi di superfici d'attacco e classificazione domini/asset | Riduzione drastica dei tempi di aggregazione manuale |
| **Scanning & Analysis** | Analisi di log Nmap/PCAP di grandi dimensioni, prioritizzazione contestuale di vulnerabilità | Riduzione falsi positivi e individuazione rapida anomalie |
| **Code & Config Audit** | Revisione assistita di codice sorgente (SAST), policy IAM cloud e regole firewall/Suricata | Identificazione rapida di pattern insicuri e remediation |
| **Reporting** | Generazione strutturata di Executive Summary, mappatura conformità e piani di mitigazione | Reportistica coerente e comprensibile al management |

### 4.2 Sicurezza dei Modelli AI / LLM (OWASP Top 10 for LLM)
Gli ethical hacker v13 valutano anche le vulnerabilità specifiche delle applicazioni AI aziendali:
- **Prompt Injection (Diretta e Indiretta)**: Input malevoli (o nascosti in documenti/pagine lette da un sistema RAG) che alterano le istruzioni di sistema del modello. *Difesa*: Separazione netta tra istruzioni e dati non fidati, validazione output, principio del minimo privilegio sui tool collegati all'LLM.
- **Sensitive Information Disclosure**: Rilascio accidentale di PII, segreti o dati di training nelle risposte del modello. *Difesa*: Data sanitization prima del training/RAG, filtri DLP in ingresso e uscita.
- **Data & Model Poisoning**: Contaminazione del dataset di addestramento o fine-tuning per introdurre backdoor o bias. *Difesa*: Provenienza verificata dei dataset, controllo integrità modelli (firma/hash).
- **Excessive Agency**: Concessione di permessi eccessivi a un agente AI che chiama API/database senza conferma umana (*Human-in-the-Loop*).

---

## 5. Checklist Finale di Conformità ed Etica (Modulo 01/20)
- **Normative chiave citate all'esame**: **GDPR** (protezione dati UE, notifica breach entro 72h), **PCI-DSS** (dati carte di pagamento), **HIPAA** (dati sanitari USA), **ISO/IEC 27001** (ISMS), **SOX** (integrità finanziaria).
- **Regola d'oro CEH**: Prima di qualunque test, verificare sempre **autorizzazione scritta**, **scope esatto**, **finestra temporale** e **piano di comunicazione incidenti**.
