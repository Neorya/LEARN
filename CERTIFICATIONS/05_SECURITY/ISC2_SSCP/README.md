# ISC2 SSCP (Systems Security Certified Practitioner) — Manuale Completo di Preparazione

Benvenuto nel percorso di preparazione **completo, approfondito e autosufficiente** per la certificazione **ISC2 SSCP** (*Systems Security Certified Practitioner*), la certificazione di riferimento per i professionisti tecnici che implementano, monitorano e amministrano quotidianamente le infrastrutture IT secondo le migliori pratiche di sicurezza.

---

## Blueprint Ufficiale dell'Esame (ISC2 SSCP)

| Attributo | Dettaglio Ufficiale |
| :--- | :--- |
| **Ente Certificatore** | ISC2 |
| **Durata** | 3 ore (180 minuti — esame CAT) / 4 ore (formato lineare ove applicabile) |
| **Numero di Domande** | **100–150 domande** (CAT — *Computerized Adaptive Testing*) |
| **Formato** | Scelta multipla e scenari operativi avanzati |
| **Punteggio Minimo (Passing Score)** | **700** su una scala da 0 a 1000 |
| **Requisito Esperienza** | Almeno **1 anno** di esperienza lavorativa cumulativa in uno o più dei 7 domini SSCP (o laurea in cybersecurity) |
| **Mantenimento** | 60 CPE ogni 3 anni + adesione all'ISC2 Code of Ethics |

### Distribuzione dei 7 Domini Ufficiali

| # | Dominio Ufficiale | Peso % | Capitolo Dedicato |
| :-: | :--- | :-: | :--- |
| **1** | **Security Concepts and Practices** | **16%** | [01_SECURITY_CONCEPTS_AND_PRACTICES.md](docs/01_SECURITY_CONCEPTS_AND_PRACTICES.md) |
| **2** | **Access Controls** | **15%** | [02_ACCESS_CONTROLS.md](docs/02_ACCESS_CONTROLS.md) |
| **3** | **Risk Identification, Monitoring, and Analysis** | **15%** | [03_RISK_IDENTIFICATION_MONITORING_ANALYSIS.md](docs/03_RISK_IDENTIFICATION_MONITORING_ANALYSIS.md) |
| **4** | **Incident Response and Recovery** | **14%** | [04_INCIDENT_RESPONSE_AND_RECOVERY.md](docs/04_INCIDENT_RESPONSE_AND_RECOVERY.md) |
| **5** | **Cryptography** | **9%** | [05_CRYPTOGRAPHY.md](docs/05_CRYPTOGRAPHY.md) |
| **6** | **Network and Communications Security** | **16%** | [06_NETWORK_AND_COMMUNICATIONS_SECURITY.md](docs/06_NETWORK_AND_COMMUNICATIONS_SECURITY.md) |
| **7** | **Systems and Application Security** | **15%** | [07_SYSTEMS_AND_APPLICATION_SECURITY.md](docs/07_SYSTEMS_AND_APPLICATION_SECURITY.md) |

---

## Indice del Corso

### Manuale di Studio (`docs/`)
1. [Dominio 1 — Security Concepts and Practices (16%)](docs/01_SECURITY_CONCEPTS_AND_PRACTICES.md)
2. [Dominio 2 — Access Controls (15%)](docs/02_ACCESS_CONTROLS.md)
3. [Dominio 3 — Risk Identification, Monitoring, and Analysis (15%)](docs/03_RISK_IDENTIFICATION_MONITORING_ANALYSIS.md)
4. [Dominio 4 — Incident Response and Recovery (14%)](docs/04_INCIDENT_RESPONSE_AND_RECOVERY.md)
5. [Dominio 5 — Cryptography (9%)](docs/05_CRYPTOGRAPHY.md)
6. [Dominio 6 — Network and Communications Security (16%)](docs/06_NETWORK_AND_COMMUNICATIONS_SECURITY.md)
7. [Dominio 7 — Systems and Application Security (15%)](docs/07_SYSTEMS_AND_APPLICATION_SECURITY.md)
8. [Deep Dive Tecnico — Internals, Configurazioni Reali, Matrici Decisionali, Trappole d'Esame e Playbook](docs/99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md)

### Preparazione all'Esame (`exam_prep/`)
- [Simulazione d'Esame Completa con Soluzioni Ragionate e Analisi Distrattori (26 Domande)](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Access Control, RBAC/sudoers, PAM e Hardening SSH/Firewall](labs/lab01_access_control_hardening/README.md)
- [Lab 02 — Incident Response Live Triage, Order of Volatility, Chain of Custody e BCP/DRP](labs/lab02_incident_response_forensics/README.md)
- [Lab 03 — PKI X.509, Crittografia AEAD (AES-GCM vs ECB), FIM e Correlazione Log SIEM](labs/lab03_pki_tls_crypto_siem_triage/README.md)

### Guida PDF Stampabile
- [ISC2_SSCP_Study_Guide.pdf](ISC2_SSCP_Study_Guide.pdf) *(sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))*

---

## Mentalità d'Esame SSCP vs CISSP

Mentre il **CISSP** richiede la mentalità strategica del *Manager / Risk Advisor*, lo **SSCP** valuta la competenza del **Security Practitioner operativo**: colui che sa **implementare, configurare, monitorare e mantenere** correttamente controlli di accesso, crittografia, reti, sistemi e procedure di risposta agli incidenti nel rispetto delle policy aziendali e dell'ISC2 Code of Ethics.
