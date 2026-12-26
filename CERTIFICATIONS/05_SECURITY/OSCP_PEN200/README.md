# OSCP — OffSec Certified Professional (PEN-200)

Guida di studio strutturata in italiano per la preparazione alla certificazione **OffSec Certified Professional (OSCP / PEN-200)**, focalizzata su metodologia di valutazione della sicurezza, analisi architetturale delle vulnerabilità e contromisure difensive.

## Scheda Ufficiale Esame

| Campo | Dettaglio |
| :--- | :--- |
| **Codice Esame** | PEN-200 (OSCP / OSCP+) |
| **Ente Certificatore** | OffSec (Offensive Security) |
| **Formato** | Esame pratico proctored (23 ore e 45 minuti) + 24 ore per la stesura del report professionale |
| **Struttura Ambiente** | 1 ambiente Active Directory (40 punti) + 3 macchine standalone (20 punti ciascuna, 60 punti totali) |
| **Passing Score** | 70 / 100 punti |
| **Restrizioni** | Uso limitato di framework automatizzati (Metasploit consentito su un singolo target standalone); vietati scanner automatici di vulnerabilità commerciali |
| **Prerequisiti Consigliati** | Reti TCP/IP, amministrazione Linux e Windows, scripting di base (Bash/Python), fondamenti di sicurezza applicativa |
| **Validità** | OSCP: senza scadenza; OSCP+: 3 anni con rinnovo tramite formazione continua |

## Domini Ufficiali e Moduli del Corso

| # | Modulo | Area Tematica | Peso Indicativo | Documento |
| :---: | :--- | :--- | :---: | :--- |
| 01 | Metodologia & Enumeration | Ricognizione strutturata di rete, servizi e superfici esposte | 15% | [01_metodologia_enumeration.md](docs/01_metodologia_enumeration.md) |
| 02 | Web Application Security | Analisi architetturale di vulnerabilità web e mitigazioni | 20% | [02_web_application_security.md](docs/02_web_application_security.md) |
| 03 | Memory Safety & Code Review | Gestione della memoria, analisi binaria e revisione codice | 10% | [03_memory_safety_code_review.md](docs/03_memory_safety_code_review.md) |
| 04 | Linux Privilege Model & Hardening | Controllo accessi POSIX, capability, container e audit | 15% | [04_linux_privilege_hardening.md](docs/04_linux_privilege_hardening.md) |
| 05 | Windows Privilege Model & Hardening | Token di sicurezza, servizi, ACL e configurazioni di sistema | 15% | [05_windows_privilege_hardening.md](docs/05_windows_privilege_hardening.md) |
| 06 | Active Directory & Network Segmentation | Architettura di dominio, Kerberos, trust e segmentazione | 25% | [06_active_directory_segmentation.md](docs/06_active_directory_segmentation.md) |

## Laboratori Pratici

1. [Lab 01 — Audit Servizi di Rete e Baseline Configurazione](labs/lab01_network_service_audit/README.md)
2. [Lab 02 — Hardening e Audit dei Privilegi Linux](labs/lab02_linux_privilege_audit/README.md)
3. [Lab 03 — Analisi Architetturale Web e Segmentazione](labs/lab03_web_and_segmentation_review/README.md)

## Preparazione Esame e Study Guide

- **Scenari di Simulazione d'Esame**: [MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Compilata**: [OSCP_PEN200_Study_Guide.pdf](./OSCP_PEN200_Study_Guide.pdf)

## Piano di Studio Consigliato (12 Settimane)

| Settimane | Focus Principale | Obiettivi Chiave |
| :---: | :--- | :--- |
| **1–2** | Metodologia & Servizi di Rete | Standardizzare note, checklist di verifica e inventario dei servizi TCP/UDP |
| **3–4** | Web Application Security | Comprendere cause radice di injection, gestione input e serializzazione |
| **5–6** | Memory Safety & Scripting | Analisi del ciclo di vita della memoria e lettura/adattamento di codice Python/C |
| **7–8** | Linux & Windows Hardening | Audit dei permessi, servizi, token e isolamento dei processi |
| **9–10** | Active Directory & Reti Interne | Modellazione dei grafi di delega, autenticazione Kerberos e routing sicuro |
| **11–12** | Simulazioni & Reporting | Gestione del tempo su 24h, documentazione riproducibile e revisione report |

### Strategia d'Esame
- **Gestione del tempo**: Suddividere le 24 ore in blocchi da 2–3 ore con pause regolari; documentare ogni evidenza in tempo reale.
- **Documentazione**: Raccogliere screenshot puliti, hostname, indirizzi IP e passi riproducibili fin dall'inizio per facilitare la fase di reporting.
- **Prioritizzazione**: Affrontare in modo ordinato l'ambiente Active Directory (40 punti) e le macchine standalone, evitando di bloccarsi su un singolo vettore senza rivedere l'inventario iniziale.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Metodologia & Enumeration Sistematica | [MD](./docs/01_metodologia_enumeration.md) | [Dispensa PDF](./lezioni/01_metodologia_enumeration/dispensa_01_metodologia_enumeration.pdf) | [Slide PDF](./lezioni/01_metodologia_enumeration/slide_01_metodologia_enumeration.pdf) |
| **02** | 02 — Web Application Security | [MD](./docs/02_web_application_security.md) | [Dispensa PDF](./lezioni/02_web_application_security/dispensa_02_web_application_security.pdf) | [Slide PDF](./lezioni/02_web_application_security/slide_02_web_application_security.pdf) |
| **03** | 03 — Memory Safety & Code Review | [MD](./docs/03_memory_safety_code_review.md) | [Dispensa PDF](./lezioni/03_memory_safety_code_review/dispensa_03_memory_safety_code_review.pdf) | [Slide PDF](./lezioni/03_memory_safety_code_review/slide_03_memory_safety_code_review.pdf) |
| **04** | 04 — Linux Privilege Model & Hardening | [MD](./docs/04_linux_privilege_hardening.md) | [Dispensa PDF](./lezioni/04_linux_privilege_hardening/dispensa_04_linux_privilege_hardening.pdf) | [Slide PDF](./lezioni/04_linux_privilege_hardening/slide_04_linux_privilege_hardening.pdf) |
| **05** | 05 — Windows Privilege Model & Hardening | [MD](./docs/05_windows_privilege_hardening.md) | [Dispensa PDF](./lezioni/05_windows_privilege_hardening/dispensa_05_windows_privilege_hardening.pdf) | [Slide PDF](./lezioni/05_windows_privilege_hardening/slide_05_windows_privilege_hardening.pdf) |
| **06** | 06 — Active Directory & Network Segmentation | [MD](./docs/06_active_directory_segmentation.md) | [Dispensa PDF](./lezioni/06_active_directory_segmentation/dispensa_06_active_directory_segmentation.pdf) | [Slide PDF](./lezioni/06_active_directory_segmentation/slide_06_active_directory_segmentation.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
