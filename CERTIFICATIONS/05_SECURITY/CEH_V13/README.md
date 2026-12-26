# CEH v13 — Certified Ethical Hacker (EC-Council)

Corso di certificazione **completo, autosufficiente e orientato all'esame** per **EC-Council Certified Ethical Hacker (CEH v13)**, progettato per coprire integralmente sia l'esame teorico **312-50 (ANSI)** sia la prova operativa **CEH Practical** (inclusa l'integrazione delle capacità AI introdotte nella versione v13).

---

## 1. Scheda Ufficiale dell'Esame

| Parametro | CEH (Teorico / ANSI) | CEH Practical |
| :--- | :--- | :--- |
| **Codice Esame** | `312-50` (ECC EXAM / VUE) | `CEH Practical` (Aspen / CyberQ) |
| **Ente Certificatore** | EC-Council | EC-Council |
| **Durata** | **4 ore** (240 minuti) | **6 ore** (360 minuti) |
| **Numero Domande / Sfide** | **125 domande** a scelta multipla (scenario-based) | **20 sfide pratiche** in ambiente live multi-rete |
| **Passing Score** | **60% – 85%** (variabile in base al banco domande, in media ~70%) | **70%** (14 sfide su 20 completate correttamente) |
| **Prerequisiti** | Corso ufficiale EC-Council (ATC/iClass) oppure 2 anni di esperienza documentata in Information Security (con domanda di eligibilità) | Nessun prerequisito formale obbligatorio; superando entrambi si ottiene il titolo **CEH Master** |
| **Validità e Rinnovo** | **3 anni** (richiesti **120 crediti ECE** nel triennio + quota annuale) | **3 anni** (integrato nel programma ECE) |
| **Novità CEH v13** | Integrazione trasversale di **AI-Assisted Ethical Hacking**, automazione di analisi e sicurezza dei modelli AI (LLM/Prompt Injection) | Utilizzo di workflow assistiti e strumenti aggiornati su scenari Active Directory, Web, Cloud e Crypto |

---

## 2. Domini Ufficiali (Exam Blueprint 312-50) e Mappa dei 20 Moduli

Il blueprint ufficiale EC-Council suddivide l'esame `312-50` in **9 aree di conoscenza** che mappano i **20 moduli ufficiali** del corso. In questo manuale i 20 moduli sono organizzati in **6 capitoli approfonditi**:

| Capitolo / Guida | Domini Blueprint & Pesi % Indicativi | Moduli Ufficiali Coperti | File |
| :--- | :--- | :--- | :--- |
| **01. Footprint, Recon & Scanning** | Background (4%) + Analysis/Assessment (13%) + Security (16%) | Mod. 01 (Intro), Mod. 02 (Footprinting & Recon), Mod. 03 (Scanning Networks) | [01_footprint_recon_scanning.md](docs/01_footprint_recon_scanning.md) |
| **02. Enumeration & Vulnerability Analysis** | Analysis/Assessment (13%) + Tools/Systems/Programs (32%) | Mod. 04 (Enumeration), Mod. 05 (Vulnerability Analysis) | [02_enumeration_vulnerability_analysis.md](docs/02_enumeration_vulnerability_analysis.md) |
| **03. System Hacking & Privilege Escalation** | Security (16%) + Tools/Systems/Programs (32%) + Procedures/Methodology (20%) | Mod. 06 (System Hacking), Mod. 07 (Malware Threats) | [03_system_hacking_privesc.md](docs/03_system_hacking_privesc.md) |
| **04. Sniffing, MITM, Session Hijacking & IDS Evasion** | Procedures/Methodology (20%) + Security (16%) | Mod. 08 (Sniffing), Mod. 09 (Social Eng.), Mod. 10 (DoS), Mod. 11 (Session Hijacking), Mod. 12 (Evading IDS/FW/Honeypots) | [04_sniffing_mitm_session_ids_evasion.md](docs/04_sniffing_mitm_session_ids_evasion.md) |
| **05. Web App, API & Wireless Security** | Security (16%) + Tools/Systems/Programs (32%) | Mod. 13 (Web Servers), Mod. 14 (Web Apps), Mod. 15 (SQLi), Mod. 16 (Wireless), Mod. 17 (Mobile) | [05_webapp_api_wireless.md](docs/05_webapp_api_wireless.md) |
| **06. Cloud, IoT/OT, Cryptography & AI-Assisted Hacking** | Regulation/Policy (4%) + Ethics (2%) + Security (16%) + AI Integration | Mod. 18 (IoT & OT), Mod. 19 (Cloud Computing), Mod. 20 (Cryptography) + CEH v13 AI | [06_cloud_iot_ot_crypto_ai.md](docs/06_cloud_iot_ot_crypto_ai.md) |

> **Nota sui pesi ufficiali EC-Council (Blueprint v4/v5)**: *Tools/Systems/Programs (~32%)*, *Procedures/Methodology (~20%)*, *Security (~16%)*, *Analysis/Assessment (~13%)*, *Background (~4%)*, *Regulation/Policy (~4%)*, *Ethics (~2%)* — i restanti punti si distribuiscono su scenari trasversali di rete, cloud e AI.

---

## 3. Laboratori Pratici (Hands-On)

Tutti i laboratori sono progettati per essere eseguiti in modo **sicuro, isolato e riproducibile** all'interno di `/tmp/...` su una workstation Linux autorizzata (senza colpire sistemi esterni):

1. **[Lab 01 — Reconnaissance, Scanning & Enumeration Sicura](labs/lab01_recon_scanning_enumeration/README.md)**: Analisi OSINT/DNS, scansione mirata su servizi di test locali con `nmap` e `ss`, banner grabbing e reportistica di superfici esposte.
2. **[Lab 02 — Analisi PCAP, Sniffing & Audit Applicazioni Web](labs/lab02_pcap_sniffing_web_audit/README.md)**: Ispezione di traffico di rete con `tcpdump`/`tshark`, rilevamento anomalie HTTP/DNS e remediation di codice vulnerabile a SQLi, XSS e SSRF.
3. **[Lab 03 — Crittografia OpenSSL, Hardening & Audit Cloud/IoT](labs/lab03_crypto_hardening_ai_audit/README.md)**: Gestione PKI/X.509, verifica cifrari simmetrici/asimmetrici e hash con `openssl`, audit di configurazioni Linux/SSH, policy IAM cloud e sicurezza LLM.

---

## 4. Simulazione d'Esame e Study Guide PDF

- **Mock Exam completo (20 domande + scenari CEH Practical)**: [MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) — Include spiegazioni dettagliate sia della risposta corretta sia del motivo per cui ogni distrattore è errato.
- **Study Guide PDF Stampabile**: [CEH_v13_Study_Guide.pdf](./CEH_v13_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex)) — Riassunto compatto per il ripasso finale, tabelle comparative, cheat sheet dei flag e checklist pre-esame.

---

## 5. Piano di Studio Consigliato (8 Settimane)

| Settimana | Obiettivo Principale | Attività e Verifica |
| :--- | :--- | :--- |
| **Settimana 1** | Fondamenti, Legalità, Footprinting & Scanning | Studio [Cap. 01](docs/01_footprint_recon_scanning.md); memorizzare flag Nmap (`-sS`, `-sT`, `-sU`, `-sV`, `-O`, `-sA`) e fasi Cyber Kill Chain. |
| **Settimana 2** | Enumeration & Vulnerability Management | Studio [Cap. 02](docs/02_enumeration_vulnerability_analysis.md) + esecuzione [Lab 01](labs/lab01_recon_scanning_enumeration/README.md). Focus su porte/protocolli (SMB 445, SNMP 161, LDAP 389/636, DNS 53). |
| **Settimana 3** | System Hacking, Malware & Active Directory | Studio [Cap. 03](docs/03_system_hacking_privesc.md). Comprendere ciclo di vita credenziali Windows (SAM, NTDS.dit, Kerberos TGT/TGS) e privilege escalation Linux/Windows. |
| **Settimana 4** | Sniffing, Social Engineering, DoS, Session & IDS | Studio [Cap. 04](docs/04_sniffing_mitm_session_ids_evasion.md). Padroneggiare filtri Wireshark, ARP spoofing, amplificazione DDoS e differenziazione IDS/IPS/WAF/Honeypot. |
| **Settimana 5** | Web App, SQLi, API, Wireless & Mobile | Studio [Cap. 05](docs/05_webapp_api_wireless.md) + esecuzione [Lab 02](labs/lab02_pcap_sniffing_web_audit/README.md). Focus su OWASP Top 10, WPA2 vs WPA3 (SAE), tipi di SQLi e SSRF. |
| **Settimana 6** | Cloud, IoT/OT, Crittografia & AI (CEH v13) | Studio [Cap. 06](docs/06_cloud_iot_ot_crypto_ai.md) + esecuzione [Lab 03](labs/lab03_crypto_hardening_ai_audit/README.md). Ripasso PKI, algoritmi crittografici, Modbus/MQTT, OWASP LLM Top 10. |
| **Settimana 7** | Simulazione d'Esame & Analisi Errori | Svolgere [MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) in modalità cronometrata; rivedere ogni argomento con margine di dubbio. |
| **Settimana 8** | Ripasso Finale con Study Guide PDF | Lettura intensiva di [CEH_v13_Study_Guide.pdf](./CEH_v13_Study_Guide.pdf), ripasso porte TCP/UDP, flag Nmap/Wireshark e codici di stato HTTP. |

### Strategia d'Esame (312-50 & CEH Practical)
1. **Gestione del tempo (312-50)**: Con 240 minuti per 125 domande hai quasi **2 minuti a domanda**. Usa il primo passaggio per rispondere con sicurezza e flaggare le domande ambigue; dedica gli ultimi 45 minuti alla revisione.
2. **Leggi i dettagli del comando o dell'output**: Molte domande mostrano un comando `nmap`, un filtro Wireshark o una query HTTP/DNS e chiedono l'esatto effetto di un singolo flag (es. `-Pn` vs `-sn`, `-sN` vs `-sX`).
3. **Ragiona da Ethical Hacker autorizzato**: Nelle domande su etica, scope e regole di ingaggio (RoE), scegli sempre l'opzione che rispetta l'autorizzazione scritta, minimizza l'impatto operativo e protegge i dati del cliente.
4. **CEH Practical**: Documenta immediatamente ogni IP, porta, credenziale o flag trovato in un file di note strutturato; verifica sempre il formato richiesto prima di inviare la risposta sulla piattaforma CyberQ.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Footprinting, Reconnaissance & Scanning Networks (Moduli 01–03) | [MD](./docs/01_footprint_recon_scanning.md) | [Dispensa PDF](./lezioni/01_footprint_recon_scanning/dispensa_01_footprint_recon_scanning.pdf) | [Slide PDF](./lezioni/01_footprint_recon_scanning/slide_01_footprint_recon_scanning.pdf) |
| **02** | 02 — Enumeration & Vulnerability Analysis (Moduli 04–05) | [MD](./docs/02_enumeration_vulnerability_analysis.md) | [Dispensa PDF](./lezioni/02_enumeration_vulnerability_analysis/dispensa_02_enumeration_vulnerability_analysis.pdf) | [Slide PDF](./lezioni/02_enumeration_vulnerability_analysis/slide_02_enumeration_vulnerability_analysis.pdf) |
| **03** | 03 — System Hacking, Malware & Privilege Escalation (Moduli 06–07) | [MD](./docs/03_system_hacking_privesc.md) | [Dispensa PDF](./lezioni/03_system_hacking_privesc/dispensa_03_system_hacking_privesc.pdf) | [Slide PDF](./lezioni/03_system_hacking_privesc/slide_03_system_hacking_privesc.pdf) |
| **04** | 04 — Sniffing, Social Engineering, DoS, Session Hijacking & IDS Evasion (Moduli 08–12) | [MD](./docs/04_sniffing_mitm_session_ids_evasion.md) | [Dispensa PDF](./lezioni/04_sniffing_mitm_session_ids_evasion/dispensa_04_sniffing_mitm_session_ids_evasion.pdf) | [Slide PDF](./lezioni/04_sniffing_mitm_session_ids_evasion/slide_04_sniffing_mitm_session_ids_evasion.pdf) |
| **05** | 05 — Web Application, API, Wireless & Mobile Security (Moduli 13–17) | [MD](./docs/05_webapp_api_wireless.md) | [Dispensa PDF](./lezioni/05_webapp_api_wireless/dispensa_05_webapp_api_wireless.pdf) | [Slide PDF](./lezioni/05_webapp_api_wireless/slide_05_webapp_api_wireless.pdf) |
| **06** | 06 — Cloud Computing, IoT/OT, Cryptography & AI-Assisted Hacking (Moduli 18–20 + CEH v13 AI) | [MD](./docs/06_cloud_iot_ot_crypto_ai.md) | [Dispensa PDF](./lezioni/06_cloud_iot_ot_crypto_ai/dispensa_06_cloud_iot_ot_crypto_ai.pdf) | [Slide PDF](./lezioni/06_cloud_iot_ot_crypto_ai/slide_06_cloud_iot_ot_crypto_ai.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
