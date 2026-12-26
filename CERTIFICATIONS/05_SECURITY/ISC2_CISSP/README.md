# ISC2 CISSP (Certified Information Systems Security Professional) — Manuale Completo d'Esame

Benvenuto nel percorso di preparazione **completo, approfondito e autosufficiente** per la certificazione **ISC2 CISSP** (*Certified Information Systems Security Professional*), il gold standard mondiale per i leader, architetti e manager della sicurezza delle informazioni.

---

## Blueprint Ufficiale dell'Esame (ISC2 CISSP — Versione 2024+)

| Attributo | Dettaglio Ufficiale |
| :--- | :--- |
| **Ente Certificatore** | ISC2 |
| **Formato d'Esame** | **CAT** (*Computerized Adaptive Testing*) — adattivo in tempo reale |
| **Durata Massima** | **3 ore** (180 minuti) |
| **Numero di Domande** | **100–150 domande** (include 25 domande pretest non valutate; impossibile tornare indietro!) |
| **Punteggio Minimo (Passing Score)** | **700** su una scala da 0 a 1000 (bisogna dimostrare competenza sopra la soglia in **tutti gli 8 domini**) |
| **Requisito Esperienza** | Almeno **5 anni** di esperienza lavorativa retribuita a tempo pieno in almeno **2 degli 8 domini** (riducibile a 4 anni con laurea/certificazione approvata) |
| **Mantenimento** | 120 CPE ogni 3 anni + adesione all'ISC2 Code of Ethics |

### Come Funziona il CAT (Computerized Adaptive Testing)
L'algoritmo CAT calibra la difficoltà di ogni domanda in base alle risposte precedenti:
- **Regola di confidenza (95%)**: dopo almeno 100 domande, se l'algoritmo raggiunge il 95% di confidenza che sei *sopra* (Pass) o *sotto* (Fail) la soglia in tutti i domini, l'esame termina immediatamente.
- **Impossibile tornare indietro**: una volta confermata una risposta, non può essere modificata.
- **Mentalità CISSP ("Think Like a Manager / Risk Advisor")**: non sei un tecnico che "mette subito mano al firewall", ma un **Risk Advisor / CISO** che prioritizza sempre: **1) Sicurezza della vita umana**, **2) Allineamento agli obiettivi di business**, **3) Analisi del rischio e costo-beneficio**, **4) Processi/Policy/Governance prima degli strumenti tecnici**.

### Distribuzione degli 8 Domini Ufficiali

| # | Dominio Ufficiale | Peso % | Capitolo Dedicato |
| :-: | :--- | :-: | :--- |
| **1** | **Security and Risk Management** | **16%** | [01_SECURITY_AND_RISK_MANAGEMENT.md](docs/01_SECURITY_AND_RISK_MANAGEMENT.md) |
| **2** | **Asset Security** | **10%** | [02_ASSET_SECURITY.md](docs/02_ASSET_SECURITY.md) |
| **3** | **Security Architecture and Engineering** | **13%** | [03_SECURITY_ARCHITECTURE_AND_ENGINEERING.md](docs/03_SECURITY_ARCHITECTURE_AND_ENGINEERING.md) |
| **4** | **Communication and Network Security** | **13%** | [04_COMMUNICATION_AND_NETWORK_SECURITY.md](docs/04_COMMUNICATION_AND_NETWORK_SECURITY.md) |
| **5** | **Identity and Access Management (IAM)** | **13%** | [05_IDENTITY_AND_ACCESS_MANAGEMENT.md](docs/05_IDENTITY_AND_ACCESS_MANAGEMENT.md) |
| **6** | **Security Assessment and Testing** | **12%** | [06_SECURITY_ASSESSMENT_AND_TESTING.md](docs/06_SECURITY_ASSESSMENT_AND_TESTING.md) |
| **7** | **Security Operations** | **13%** | [07_SECURITY_OPERATIONS.md](docs/07_SECURITY_OPERATIONS.md) |
| **8** | **Software Development Security** | **10%** | [08_SOFTWARE_DEVELOPMENT_SECURITY.md](docs/08_SOFTWARE_DEVELOPMENT_SECURITY.md) |

---

## Indice del Corso

### Manuale Completo per Dominio (`docs/`)
1. [Dominio 1 — Security and Risk Management (16%)](docs/01_SECURITY_AND_RISK_MANAGEMENT.md) *(Code of Ethics, Due Care/Due Diligence, Governance, GDPR/ISO 27001, Risk Math SLE/ARO/ALE, Threat Modeling STRIDE, Supply Chain, BCP)*
2. [Dominio 2 — Asset Security (10%)](docs/02_ASSET_SECURITY.md) *(Data Classification, Ruoli Owner/Controller/Processor/Custodian, Data Lifecycle, Sanitization NIST SP 800-88, Privacy/DLP/Tokenization)*
3. [Dominio 3 — Security Architecture and Engineering (13%)](docs/03_SECURITY_ARCHITECTURE_AND_ENGINEERING.md) *(Bell-LaPadula, Biba, Clark-Wilson, Brewer-Nash, Common Criteria EAL, TPM/HSM/TEE, Crittografia/PKI/TLS 1.3, Sicurezza Fisica & Antincendio)*
4. [Dominio 4 — Communication and Network Security (13%)](docs/04_COMMUNICATION_AND_NETWORK_SECURITY.md) *(OSI/TCP-IP, Zero Trust/SASE, SDN/VXLAN, IPsec AH/ESP/IKEv2, TLS 1.3, 802.1X/WPA3, DNSSEC/RPKI)*
5. [Dominio 5 — Identity and Access Management (13%)](docs/05_IDENTITY_AND_ACCESS_MANAGEMENT.md) *(Kerberos v5, RADIUS/TACACS+, SAML 2.0/OAuth 2.0/OIDC, DAC/MAC/RBAC/ABAC, IGA/PAM/JIT)*
6. [Dominio 6 — Security Assessment and Testing (12%)](docs/06_SECURITY_ASSESSMENT_AND_TESTING.md) *(SOC 1/SOC 2 Type 1 vs Type 2/SOC 3, Audit, Pentest, SAST/DAST/IAST/Fuzzing, KPI/KRI)*
7. [Dominio 7 — Security Operations (13%)](docs/07_SECURITY_OPERATIONS.md) *(Indagini, Forensics Order of Volatility & Chain of Custody, SIEM/SOAR, PICERL, BCP/DRP MTD-RTO-RPO-WRT, Recovery Sites & Testing)*
8. [Dominio 8 — Software Development Security (10%)](docs/08_SOFTWARE_DEVELOPMENT_SECURITY.md) *(SDLC/DevSecOps, CMMI/SAMM, Database Security ACID/Inference/Polyinstantiation, OWASP Top 10, STRIDE, SBOM/SCA)*
9. [Deep Dive Tecnico, Internals, CLI, Matrici Decisionali e Trappole CAT](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) *(Diagrammi ASCII Kerberos/IPsec/OIDC/Zero Trust, CLI reale OpenSSL/Kerberos/IPsec/Forensics/SBOM, Configurazioni Hardened, Matrici "X vs Y", Top 12 Trappole d'Esame, Playbook Troubleshooting)*

### Preparazione all'Esame (`exam_prep/`)
- [Simulazione d'Esame CISSP — 28 Domande "Think Like a Manager / Risk Advisor" + Scenari Avanzati & PBQ con Soluzioni](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Threat Modeling STRIDE, Calcolo Risk Math (SLE/ARO/ALE) e Analisi ROI Controlli](labs/lab01_threat_modeling_stride_risk_math/README.md)
- [Lab 02 — Verifica Enterprise PKI/TLS 1.3 con OpenSSL + Ransomware IR Tabletop & BCP/DRP](labs/lab02_openssl_pki_ir_tabletop/README.md)
- [Lab 03 — Sanitizzazione Crypto-Shredding (NIST SP 800-88), Forensics Chain of Custody e DevSecOps SBOM/Signing Gate](labs/lab03_crypto_shredding_forensics_sbom_gate/README.md)

### Guida PDF Stampabile
- [ISC2_CISSP_Study_Guide.pdf](ISC2_CISSP_Study_Guide.pdf) *(sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))*

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1 — Security and Risk Management (16%) | [MD](./docs/01_SECURITY_AND_RISK_MANAGEMENT.md) | [Dispensa PDF](./lezioni/01_SECURITY_AND_RISK_MANAGEMENT/dispensa_01_SECURITY_AND_RISK_MANAGEMENT.pdf) | [Slide PDF](./lezioni/01_SECURITY_AND_RISK_MANAGEMENT/slide_01_SECURITY_AND_RISK_MANAGEMENT.pdf) |
| **02** | Dominio 2 — Asset Security (10%) | [MD](./docs/02_ASSET_SECURITY.md) | [Dispensa PDF](./lezioni/02_ASSET_SECURITY/dispensa_02_ASSET_SECURITY.pdf) | [Slide PDF](./lezioni/02_ASSET_SECURITY/slide_02_ASSET_SECURITY.pdf) |
| **03** | Dominio 3 — Security Architecture and Engineering (13%) | [MD](./docs/03_SECURITY_ARCHITECTURE_AND_ENGINEERING.md) | [Dispensa PDF](./lezioni/03_SECURITY_ARCHITECTURE_AND_ENGINEERING/dispensa_03_SECURITY_ARCHITECTURE_AND_ENGINEERING.pdf) | [Slide PDF](./lezioni/03_SECURITY_ARCHITECTURE_AND_ENGINEERING/slide_03_SECURITY_ARCHITECTURE_AND_ENGINEERING.pdf) |
| **04** | Dominio 4 — Communication and Network Security (13%) | [MD](./docs/04_COMMUNICATION_AND_NETWORK_SECURITY.md) | [Dispensa PDF](./lezioni/04_COMMUNICATION_AND_NETWORK_SECURITY/dispensa_04_COMMUNICATION_AND_NETWORK_SECURITY.pdf) | [Slide PDF](./lezioni/04_COMMUNICATION_AND_NETWORK_SECURITY/slide_04_COMMUNICATION_AND_NETWORK_SECURITY.pdf) |
| **05** | Dominio 5 — Identity and Access Management (13%) | [MD](./docs/05_IDENTITY_AND_ACCESS_MANAGEMENT.md) | [Dispensa PDF](./lezioni/05_IDENTITY_AND_ACCESS_MANAGEMENT/dispensa_05_IDENTITY_AND_ACCESS_MANAGEMENT.pdf) | [Slide PDF](./lezioni/05_IDENTITY_AND_ACCESS_MANAGEMENT/slide_05_IDENTITY_AND_ACCESS_MANAGEMENT.pdf) |
| **06** | Dominio 6 — Security Assessment and Testing (12%) | [MD](./docs/06_SECURITY_ASSESSMENT_AND_TESTING.md) | [Dispensa PDF](./lezioni/06_SECURITY_ASSESSMENT_AND_TESTING/dispensa_06_SECURITY_ASSESSMENT_AND_TESTING.pdf) | [Slide PDF](./lezioni/06_SECURITY_ASSESSMENT_AND_TESTING/slide_06_SECURITY_ASSESSMENT_AND_TESTING.pdf) |
| **07** | Dominio 7 — Security Operations (13%) | [MD](./docs/07_SECURITY_OPERATIONS.md) | [Dispensa PDF](./lezioni/07_SECURITY_OPERATIONS/dispensa_07_SECURITY_OPERATIONS.pdf) | [Slide PDF](./lezioni/07_SECURITY_OPERATIONS/slide_07_SECURITY_OPERATIONS.pdf) |
| **08** | Dominio 8 — Software Development Security (10%) | [MD](./docs/08_SOFTWARE_DEVELOPMENT_SECURITY.md) | [Dispensa PDF](./lezioni/08_SOFTWARE_DEVELOPMENT_SECURITY/dispensa_08_SOFTWARE_DEVELOPMENT_SECURITY.pdf) | [Slide PDF](./lezioni/08_SOFTWARE_DEVELOPMENT_SECURITY/slide_08_SOFTWARE_DEVELOPMENT_SECURITY.pdf) |
| **09** | Deep Dive Tecnico, Internals, Matrici Decisionali e Scenari d'Esame (ISC2 CISSP) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
