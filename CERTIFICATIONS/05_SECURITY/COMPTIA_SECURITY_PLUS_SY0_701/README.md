# CompTIA Security+ (SY0-701) — Manuale Completo di Preparazione all'Esame

Benvenuto nel percorso di preparazione **completo, approfondito e autosufficiente** per la certificazione **CompTIA Security+ (SY0-701)**, lo standard globale di riferimento per le competenze operative di cybersecurity.

---

## Blueprint Ufficiale dell'Esame (SY0-701)

| Attributo | Dettaglio Ufficiale |
| :--- | :--- |
| **Codice Esame** | `SY0-701` |
| **Durata** | 90 minuti |
| **Numero di Domande** | Massimo 90 domande |
| **Formato** | Scelta multipla (singola e multipla) + **PBQ** (*Performance-Based Questions*, simulazioni pratiche) |
| **Punteggio Minimo (Passing Score)** | **750** su una scala da 100 a 900 |
| **Esperienza Consigliata** | CompTIA Network+ e 2 anni di esperienza in amministrazione IT con focus su sicurezza |
| **Validità / Rinnovo** | 3 anni (rinnovabile tramite 50 CEU o certificazione superiore) |

### Distribuzione dei Domini Ufficiali

| # | Dominio Ufficiale | Peso % | Capitolo Dedicato |
| :-: | :--- | :-: | :--- |
| **1.0** | **General Security Concepts** | **12%** | [01_GENERAL_SECURITY_CONCEPTS.md](docs/01_GENERAL_SECURITY_CONCEPTS.md) |
| **2.0** | **Threats, Vulnerabilities, and Mitigations** | **22%** | [02_THREATS_VULNERABILITIES_MITIGATIONS.md](docs/02_THREATS_VULNERABILITIES_MITIGATIONS.md) |
| **3.0** | **Security Architecture** | **18%** | [03_SECURITY_ARCHITECTURE.md](docs/03_SECURITY_ARCHITECTURE.md) |
| **4.0** | **Security Operations** | **28%** | [04_SECURITY_OPERATIONS.md](docs/04_SECURITY_OPERATIONS.md) |
| **5.0** | **Security Program Management and Oversight** | **20%** | [05_SECURITY_PROGRAM_MANAGEMENT.md](docs/05_SECURITY_PROGRAM_MANAGEMENT.md) |

---

## Indice del Corso

### Manuale di Studio (`docs/`)
1. [Dominio 1 — General Security Concepts (12%)](docs/01_GENERAL_SECURITY_CONCEPTS.md)
   - Categorie e tipi di controlli di sicurezza, Triade CIA, AAA, Non-Ripudio, Zero Trust Architecture, Sicurezza Fisica, Deception & Disruption, Change Management, Crittografia applicata, PKI, HSM/TPM e Hashing.
2. [Dominio 2 — Threats, Vulnerabilities, and Mitigations (22%)](docs/02_THREATS_VULNERABILITIES_MITIGATIONS.md)
   - Threat Actors e motivazioni, vettori d'attacco, Social Engineering, Malware & Ransomware, vulnerabilità applicative e di memoria (SQLi, XSS, CSRF, Buffer Overflow, Race Condition), Supply Chain, attacchi crittografici e tecniche di hardening/mitigazione.
3. [Dominio 3 — Security Architecture (18%)](docs/03_SECURITY_ARCHITECTURE.md)
   - Modelli Cloud (IaaS/PaaS/SaaS) e Shared Responsibility, Serverless/Microservizi/Container/IaC, Network Architecture (SDN, SASE, DMZ, Segmentazione, Zero Trust), Resilienza (HA, RAID, Backup, UPS, Recovery Sites) e Data Protection (DLP, Masking, Tokenization).
4. [Dominio 4 — Security Operations (28%)](docs/04_SECURITY_OPERATIONS.md)
   - Hardening e Baseline, Asset & Vulnerability Management (CVSS, SCAP, Patching), Monitoring & Detection (SIEM, SOAR, EDR/XDR, Syslog, NetFlow), IAM & Federation (SAML, OAuth 2.0, OIDC, MFA, PAM), Automazione, Incident Response (PICERL) e Digital Forensics.
5. [Dominio 5 — Security Program Management and Oversight (20%)](docs/05_SECURITY_PROGRAM_MANAGEMENT.md)
   - Governance (Policy, Standard, Procedure, Guidelines), Risk Management (SLE, ARO, ALE), Third-Party Risk (NDA, SLA, MSA, MOU, BPA), Compliance (GDPR, PCI-DSS, HIPAA, ISO 27001, NIST CSF), Audit, Penetration Testing e Security Awareness.
6. [Deep Dive Tecnico, Configurazioni Reali, Matrici Decisionali e Scenari d'Esame](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)
   - Sintassi CLI reale (`openssl`, `dig`, `ss`, `tcpdump`, `nft`, `auditd`, `dd`), configurazioni complete (Nginx TLS 1.3/OCSP/HSTS/CSP, DNS SPF/DKIM/DMARC, `nftables`, `rsyslog` TLS 6514), diagrammi ASCII (TLS 1.3, SAML/OIDC, Kerberos, IPsec, 802.1X), matrici decisionali, 12 trappole d'esame SY0-701 e 4 playbook di troubleshooting.

### Preparazione all'Esame (`exam_prep/`)
- [Simulazione d'Esame Completa con Soluzioni Ragionate (26 Domande + Scenari PBQ)](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — PKI, Certificati X.509, TLS 1.3 e Hashing con OpenSSL](labs/lab01_openssl_pki_tls/README.md)
- [Lab 02 — Log Analysis, Hardening Linux/SSH e Incident Response Triage](labs/lab02_siem_ir_hardening/README.md)
- [Lab 03 — Email Security (SPF/DKIM/DMARC), Audit Firewall/Nginx e FIM con Chain of Custody](labs/lab03_firewall_email_auth_audit/README.md)

### Guida PDF Stampabile
- [COMPTIA_SECURITY_PLUS_SY0_701_Study_Guide.pdf](COMPTIA_SECURITY_PLUS_SY0_701_Study_Guide.pdf) *(sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))*

---

## Strategia di Studio Consigliata

1. **Parti dai fondamenti (Dominio 1)** per padroneggiare il lessico dei controlli, Zero Trust e PKI.
2. **Dedica il massimo tempo ai Domini 4 (28%) e 2 (22%)**: insieme rappresentano **il 50% dell'esame**.
3. **Esegui i tre laboratori pratici** per fissare i comandi OpenSSL, l'analisi dei log, l'audit di SPF/DKIM/DMARC e firewall ACL, il FIM e il triage IR (fondamentali per le domande **PBQ**).
4. **Studia il [Deep Dive Tecnico](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)** prima della simulazione finale per consolidare matrici decisionali, protocolli e trappole d'esame.
5. **Svolgi la simulazione d'esame (26 domande)** senza consultare gli appunti e studia ogni spiegazione, inclusi i motivi per cui i distrattori sono errati.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Dominio 1 — General Security Concepts (12%) | [MD](./docs/01_GENERAL_SECURITY_CONCEPTS.md) | [Dispensa PDF](./lezioni/01_GENERAL_SECURITY_CONCEPTS/dispensa_01_GENERAL_SECURITY_CONCEPTS.pdf) | [Slide PDF](./lezioni/01_GENERAL_SECURITY_CONCEPTS/slide_01_GENERAL_SECURITY_CONCEPTS.pdf) |
| **02** | Dominio 2 — Threats, Vulnerabilities, and Mitigations (22%) | [MD](./docs/02_THREATS_VULNERABILITIES_MITIGATIONS.md) | [Dispensa PDF](./lezioni/02_THREATS_VULNERABILITIES_MITIGATIONS/dispensa_02_THREATS_VULNERABILITIES_MITIGATIONS.pdf) | [Slide PDF](./lezioni/02_THREATS_VULNERABILITIES_MITIGATIONS/slide_02_THREATS_VULNERABILITIES_MITIGATIONS.pdf) |
| **03** | Dominio 3 — Security Architecture (18%) | [MD](./docs/03_SECURITY_ARCHITECTURE.md) | [Dispensa PDF](./lezioni/03_SECURITY_ARCHITECTURE/dispensa_03_SECURITY_ARCHITECTURE.pdf) | [Slide PDF](./lezioni/03_SECURITY_ARCHITECTURE/slide_03_SECURITY_ARCHITECTURE.pdf) |
| **04** | Dominio 4 — Security Operations (28%) | [MD](./docs/04_SECURITY_OPERATIONS.md) | [Dispensa PDF](./lezioni/04_SECURITY_OPERATIONS/dispensa_04_SECURITY_OPERATIONS.pdf) | [Slide PDF](./lezioni/04_SECURITY_OPERATIONS/slide_04_SECURITY_OPERATIONS.pdf) |
| **05** | Dominio 5 — Security Program Management and Oversight (20%) | [MD](./docs/05_SECURITY_PROGRAM_MANAGEMENT.md) | [Dispensa PDF](./lezioni/05_SECURITY_PROGRAM_MANAGEMENT/dispensa_05_SECURITY_PROGRAM_MANAGEMENT.pdf) | [Slide PDF](./lezioni/05_SECURITY_PROGRAM_MANAGEMENT/slide_05_SECURITY_PROGRAM_MANAGEMENT.pdf) |
| **06** | Deep Dive Tecnico, Configurazioni Reali, Matrici Decisionali e Scenari d'Esame — CompTIA Security+ (SY0-701) | [MD](./docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) | [Dispensa PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/dispensa_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) | [Slide PDF](./lezioni/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME/slide_99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
