# Mock Exam Completo — Conformità ETSI EN 303 645 & EU Cyber Resilience Act (CRA)

- **Domande**: 20 scenari realistici d'esame (scelta multipla, classificazione normativa, audit ISO/IEC 17025 e PBQ pratici)
- **Passing Score consigliato**: 75% (15/20) — Target per superare l'esame con margine: 85% (17/20)
- **Copertura**: Tutti i 5 domini ufficiali (ETSI EN 303 645 & TS 103 701, CRA 2024/2847, SBOM/CVD/ENISA, RED/EN 18031/IEC 62443/ISO 21434, Audit TÜV SÜD/UL & EU DoC)

---

### Domanda 1 — ETSI EN 303 645 (Provision 5.1)
Durante un Functional Assessment (ETSI TS 103 701) su tre campioni di una smart camera IoT, l'auditor rileva che le password di fabbrica stampate sull'etichetta sono diverse per ciascun dispositivo, ma seguono lo schema `CAM-` seguito dalle ultime 6 cifre del MAC address Wi-Fi. Quale verdetto deve assegnare il laboratorio?
- A) PASS su 5.1-1 e PASS su 5.1-2, poiché le password sono uniche per dispositivo.
- B) FAIL su 5.1-2 (Mandatory), poiché le password pre-installate non possono essere derivabili da informazioni pubbliche o meccanismi prevedibili.
- C) PASS condizionato, purché l'utente possa cambiare la password dopo il primo login.
- D) NOT APPLICABLE, poiché le smart camera non rientrano nel Consumer IoT.

**Risposta Corretta**: **B**
**Spiegazione**: La Provision **5.1-2 (Mandatory)** stabilisce che le password uniche pre-installate devono essere generate con un meccanismo che riduca il rischio di attacchi automatizzati e **non siano derivabili** da dati pubblici come il MAC address o il numero di serie. A e C sono errate perché l'unicità formale non basta se lo schema è prevedibile; D è errata perché le smart camera consumer rientrano pienamente in ETSI EN 303 645.

---

### Domanda 2 — ETSI EN 303 645 (Mandatory vs Recommended)
Quale tra le seguenti Provisions di ETSI EN 303 645 v2.1.1 contiene **esclusivamente** disposizioni classificate come *Recommended* (nessuna *Mandatory*)?
- A) Provision 5.1 (No universal default passwords)
- B) Provision 5.4 (Securely store sensitive security parameters)
- C) Provision 5.7 (Ensure software integrity / Secure Boot)
- D) Provision 5.13 (Validate input data)

**Risposta Corretta**: **C**
**Spiegazione**: Nella v2.1.1 di ETSI EN 303 645, le Provisions **5.7** (Secure Boot/integrità), **5.9** (Resilience), **5.10** (Telemetry) e **5.12** (Easy install) contengono solo requisiti *Recommended*. Al contrario, 5.1 (5.1-1/5.1-2/5.1-5), 5.4 (5.4-1/5.4-2) e 5.13 (5.13-1) includono requisiti *Mandatory*.

---

### Domanda 3 — ETSI TS 103 701 (Artefatti Pre-Audit)
Prima di iniziare i test in un laboratorio accreditato ISO/IEC 17025 secondo ETSI TS 103 701, quali due documenti deve fornire il fabbricante per determinare i test case applicabili e i dettagli tecnici del DUT?
- A) EU DoC e Certificato EUCC
- B) ICS (Implementation Conformance Statement) e IXIT (Implementation eXtra Information for Testing)
- C) SBOM CycloneDX e CSAF Advisory
- D) Rapporto SAST e contratto di distribuzione

**Risposta Corretta**: **B**
**Spiegazione**: In ETSI TS 103 701, l'**ICS** dichiara quali funzionalità/disposizioni condizionali si applicano al DUT, mentre l'**IXIT** fornisce le informazioni tecniche extra necessarie per eseguire i Conceptual Assessment (CA) e Functional Assessment (FA). Gli altri artefatti (A, C, D) appartengono al CRA o alla gestione vulnerabilità ma non sono i documenti di scoping di TS 103 701.

---

### Domanda 4 — ETSI EN 303 645 (Provision 5.8 vs Sezione 6)
Un candidato afferma che la Provision 5.8 e la Sezione 6 di ETSI EN 303 645 coprono lo stesso identico requisito. Qual è la distinzione corretta?
- A) Non c'è alcuna differenza: la Sezione 6 è solo l'appendice informativa della 5.8.
- B) La Provision 5.8 riguarda la sicurezza tecnica (crittografia) dei dati personali, mentre la Sezione 6 riguarda trasparenza, consenso e privacy by design (allineamento GDPR).
- C) La Provision 5.8 si applica solo al cloud, la Sezione 6 solo al firmware.
- D) La Sezione 6 è obbligatoria per il CRA, mentre la 5.8 è deprecata.

**Risposta Corretta**: **B**
**Spiegazione**: La **5.8** impone misure tecniche di confidenzialità e autenticazione per proteggere i dati personali in transito e a riposo; la **Sezione 6** (6.1–6.5) copre aspetti di protezione dati e trasparenza verso l'interessato (consenso, comunicazione chiara di cosa viene raccolto). A, C e D sono errate.

---

### Domanda 5 — EU CRA Timeline (Regolamento UE 2024/2847)
A partire da quale data diventano **obbligatori** per i fabbricanti gli obblighi di notifica delle vulnerabilità attivamente sfruttate e degli incidenti gravi (Articolo 14 CRA)?
- A) 1° agosto 2025
- B) 10 dicembre 2024
- C) 11 settembre 2026
- D) 11 dicembre 2027

**Risposta Corretta**: **C**
**Spiegazione**: L'Articolo 14 del CRA si applica **21 mesi** dopo l'entrata in vigore (10 dicembre 2024), ovvero dall'**11 settembre 2026**. Il 1° agosto 2025 (A) è la data di applicazione del RED Delegated Act; il 10 dicembre 2024 (B) è l'entrata in vigore del CRA; l'11 dicembre 2027 (D) è la piena applicazione del CRA (36 mesi).

---

### Domanda 6 — Classificazione Prodotti CRA (Allegato III)
Un fabbricante europeo progetta una **serratura smart domestica (smart lock)** con connettività Wi-Fi/BLE. In quale categoria CRA rientra il prodotto?
- A) Default Product (sempre Modulo A)
- B) Important Product — Class I (Allegato III, Parte I)
- C) Important Product — Class II (Allegato III, Parte II)
- D) Critical Product (Allegato IV — obbligo EUCC)

**Risposta Corretta**: **B**
**Spiegazione**: I dispositivi smart home con **funzionalità di sicurezza** (serrature smart, telecamere di sicurezza, sistemi di allarme, baby monitor) sono elencati esplicitamente nell'**Allegato III, Parte I (Important — Class I)**. A è errata (vale per lampadine o termostati semplici); C include firewall/hypervisor/IDS; D include HSM e Smart Meter Gateways.

---

### Domanda 7 — Percorsi di Conformità CRA (Important Class II)
Un'azienda sviluppa un **firewall embedded industriale** (CRA Important Product — Class II). Il management chiede se può applicare integralmente i futuri standard armonizzati CRA e procedere con l'autovalutazione interna (Modulo A) per evitare i costi di un Notified Body. Qual è la risposta corretta?
- A) Sì, se applica integralmente gli standard armonizzati UE può usare il Modulo A.
- B) No, per i prodotti **Important Class II** l'autovalutazione (Modulo A) non è mai ammessa: serve obbligatoriamente un Notified Body (Modulo B+C o Modulo H) o certificazione EUCC.
- C) Sì, purché pubblichi la SBOM sul sito web aziendale.
- D) No, deve necessariamente certificarsi sotto ISO/SAE 21434.

**Risposta Corretta**: **B**
**Spiegazione**: Solo per i prodotti **Important Class I** l'applicazione integrale di standard armonizzati consente il Modulo A. Per **Important Class II** (Allegato III, Parte II), l'Articolo 32 impone sempre la valutazione di terza parte tramite **Notified Body** (Modulo B+C o Modulo H) o schema europeo di certificazione (EUCC).

---

### Domanda 8 — Esclusioni Ambito CRA (Articolo 2)
Quale tra i seguenti prodotti **RIENTRA** pienamente nell'ambito di applicazione del Cyber Resilience Act (CRA)?
- A) Un pacemaker impiantabile certificato sotto Regolamento MDR (UE) 2017/745.
- B) Una centralina ECU di fabbrica omologata su un'autovettura sotto Regolamento (UE) 2019/2144 (UN R155).
- C) Un dongle OBD-II Wi-Fi consumer venduto aftermarket su Amazon per diagnostica amatoriale.
- D) Un sistema avionico certificato sotto Regolamento (UE) 2018/1139.

**Risposta Corretta**: **C**
**Spiegazione**: MDR (A), veicoli omologati UN R155 (B) e aviazione civile (D) sono esplicitamente esclusi dall'Articolo 2 del CRA. Un dispositivo **aftermarket consumer** non omologato come componente veicolare sotto Reg. 2019/2144 rientra pienamente sia nel CRA sia nel RED Delegated Act.

---

### Domanda 9 — SLA di Notifica ENISA / CSIRT (Articolo 14 CRA)
Alle 10:00 UTC del 1° ottobre 2026 un fabbricante diventa consapevole che una vulnerabilità nel proprio gateway IoT è **attivamente sfruttata**. La patch correttiva viene resa disponibile il 6 ottobre 2026. Quali sono le scadenze corrette per Early Warning, Vulnerability Notification e Final Report?
- A) 24h (2 ott), 72h (4 ott), 14 giorni da T0 (15 ott).
- B) 24h (2 ott), 72h (4 ott), 14 giorni dalla disponibilità della patch (20 ott).
- C) 48h (3 ott), 7 giorni (8 ott), 30 giorni dalla patch (5 nov).
- D) Solo una notifica finale entro 30 giorni dalla patch, se il prodotto è Default.

**Risposta Corretta**: **B**
**Spiegazione**: Ai sensi dell'Articolo 14(2) CRA, per una vulnerabilità attivamente sfruttata i termini sono: **Early Warning entro 24 ore** da T0, **Vulnerability Notification entro 72 ore** da T0, e **Final Report entro 14 giorni dalla disponibilità della misura correttiva/mitigativa** (6 ott + 14 gg = 20 ott). A è la classica trappola (conta 14 gg da T0 invece che dalla patch).

---

### Domanda 10 — SBOM e Obblighi di Pubblicazione nel CRA
Un consulente suggerisce di pubblicare liberamente sul sito web pubblico dell'azienda la SBOM completa di ogni firmware per essere conformi al CRA. Questa interpretazione è corretta?
- A) Sì, il CRA impone la pubblicazione pubblica della SBOM per trasparenza verso tutti i consumatori.
- B) No, il CRA richiede che la SBOM sia redatta in formato machine-readable, inclusa nel Fascicolo Tecnico e fornita alle Autorità di Vigilanza del Mercato su richiesta motivata, senza obbligo di pubblicazione al pubblico.
- C) Sì, ma solo in formato PDF non modificabile.
- D) No, la SBOM è richiesta solo per i prodotti Critical (Allegato IV).

**Risposta Corretta**: **B**
**Spiegazione**: Per tutelare segreti industriali e non agevolare attaccanti, il CRA richiede la SBOM nel **Fascicolo Tecnico** in formato **machine-readable** (es. CycloneDX o SPDX) e accessibile alle autorità di vigilanza su richiesta, **non** la pubblicazione aperta al pubblico. C è errata (il PDF non è machine-readable); D è errata (vale per tutti i PDE).

---

### Domanda 11 — VEX (Vulnerability Exploitability eXchange)
Durante una scansione SBOM con Grype emerge una CVE critica in BusyBox relativa al demone `telnetd`. Il team firmware verifica che `CONFIG_TELNETD=n` e il binario non contiene quel codice. Quale artefatto e stato conviene produrre per documentare la non applicabilità verso l'auditor?
- A) Rimuovere BusyBox dalla SBOM per eliminare l'allarme.
- B) Un documento VEX con stato `not_affected` e giustificazione `code_not_present`.
- C) Un Early Warning entro 24 ore a ENISA.
- D) Una deroga firmata dal distributore.

**Risposta Corretta**: **B**
**Spiegazione**: Alterare la SBOM (A) è una non conformità grave; notificare ENISA per una vulnerabilità non presente/non sfruttabile (C) è improprio. Il documento **VEX** (`not_affected` + `code_not_present`) è lo standard di settore per attestare formalmente i falsi positivi della SBOM.

---

### Domanda 12 — Periodo di Supporto CRA (Articolo 13(8))
Qual è la regola generale del CRA per il **Periodo di Supporto (Support Period)** di un prodotto con elementi digitali?
- A) Sempre esattamente 2 anni, allineato alla garanzia legale consumer UE.
- B) Almeno 5 anni, salvo che la durata d'uso prevista del prodotto sia inferiore a 5 anni (caso in cui corrisponde a tale durata prevista e va giustificata).
- C) Almeno 10 anni obbligatori per qualsiasi prodotto IoT.
- D) Deciso liberamente dal fabbricante senza alcun minimo di legge.

**Risposta Corretta**: **B**
**Spiegazione**: L'Articolo 13(8) stabilisce un periodo di supporto di **almeno 5 anni**, con l'unica eccezione di prodotti la cui vita utile prevista (*expected product lifetime*) sia inferiore a 5 anni. Non va confuso con i **10 anni** (C), che riguardano la conservazione del Fascicolo Tecnico e della EU DoC (o la disponibilità delle patch rilasciate).

---

### Domanda 13 — RED Delegated Act (EN 18031-1/2/3) e Restrizioni GUUE
Un produttore di telecamere Wi-Fi domestiche applica EN 18031-1 e EN 18031-2, ma nella configurazione iniziale dell'app consente all'utente di cliccare "Salta" e lasciare il dispositivo **senza password**. Può avvalersi dell'autovalutazione (Modulo A) sotto RED Art. 3(3)(d)/(e)?
- A) Sì, perché l'utente ha scelto volontariamente di non impostare la password.
- B) No, perché la pubblicazione di EN 18031 su GUUE esclude la presunzione di conformità quando la password è opzionale; serve quindi un Notified Body (Modulo B).
- C) Sì, purché la telecamera usi TLS 1.3.
- D) Non applicabile, perché le telecamere Wi-Fi non ricadono sotto RED.

**Risposta Corretta**: **B**
**Spiegazione**: Le restrizioni ufficiali della Commissione UE nella GUUE per EN 18031-1/2/3 negano la presunzione di conformità se il prodotto consente all'utente di non impostare una password. Di conseguenza, il Modulo A non è utilizzabile e serve un **EU-Type Examination (Modulo B)** da parte di un Notified Body RED.

---

### Domanda 14 — Applicabilità RED vs CRA (Dispositivo Cablato)
Un produttore realizza uno switch Ethernet industriale **privo di qualsiasi interfaccia radio** (niente Wi-Fi, BLE, Zigbee, cellulare). Quali normative UE di cybersecurity si applicano?
- A) Sia RED Delegated Act (dal 1° agosto 2025) sia CRA (dal 2026/2027).
- B) Solo RED Delegated Act, ma non il CRA.
- C) Non si applica RED Delegated Act (non è un'apparecchiatura radio), ma si applica pienamente il CRA (Important Class I — switch/router).
- D) Nessuna delle due, perché è un dispositivo industriale.

**Risposta Corretta**: **C**
**Spiegazione**: La Direttiva RED copre esclusivamente le **apparecchiature radio**. Uno switch solo Ethernet non ricade sotto RED, ma è un prodotto con elementi digitali coperto dal **CRA** (Allegato III, Parte I — router, modem e switch destinati alla connessione a Internet).

---

### Domanda 15 — IEC 62443-4-1 vs IEC 62443-4-2
Un auditor TÜV SÜD chiede evidenze sul processo di sviluppo sicuro (SDL), sulla gestione delle segnalazioni di vulnerabilità (DM) e sul patch management (SUM) di un gateway IIoT. A quale standard della serie IEC 62443 fa riferimento?
- A) IEC 62443-4-2 (Technical Security Requirements for IACS Components)
- B) IEC 62443-4-1 (Secure Product Development Lifecycle Requirements)
- C) IEC 62443-2-1 (CSMS per asset owner)
- D) ETSI TS 103 701

**Risposta Corretta**: **B**
**Spiegazione**: **IEC 62443-4-1** definisce i requisiti di **processo** (SDL) per il fabbricante, incluse le pratiche DM (Defect Management) e SUM (Security Update Management). IEC 62443-4-2 (A) definisce invece i requisiti tecnici del **prodotto** (FR 1–7, SL 1–4).

---

### Domanda 16 — Open-Source Software Steward & Sanzioni CRA (Art. 24 e Art. 64)
Quale affermazione è corretta riguardo al ruolo di **Open-Source Software Steward** nel CRA?
- A) È soggetto alle stesse sanzioni fino a 15 milioni di euro previste per i fabbricanti commerciali.
- B) Deve mantenere una policy di cybersecurity e cooperare con le autorità, ma è esente dalle sanzioni amministrative pecuniarie dell'Articolo 64.
- C) Deve apporre la marcatura CE su ogni repository GitHub pubblico.
- D) Non esiste nel testo definitivo del Regolamento (UE) 2024/2847.

**Risposta Corretta**: **B**
**Spiegazione**: Il CRA introduce la figura dell'**Open-Source Software Steward** (Art. 24) con obblighi leggeri di governance e cooperazione, escludendolo esplicitamente dalle sanzioni pecuniarie dell'Articolo 64 per non penalizzare l'ecosistema open source.

---

### Domanda 17 — Dichiarazione di Conformità UE (EU DoC — Allegato V)
Al termine di un esame UE del tipo (Modulo B) su un firewall embedded (CRA Class II), chi deve redigere e firmare legalmente la **Dichiarazione di Conformità UE (EU DoC)**?
- A) Il Notified Body (es. TÜV SÜD NB 0123).
- B) Il laboratorio di prova accreditato ISO/IEC 17025.
- C) Il Fabbricante (o il suo Rappresentante Autorizzato nell'UE), citando nell'EU DoC il numero del Notified Body e del certificato Modulo B.
- D) ENISA tramite la Single Reporting Platform.

**Risposta Corretta**: **C**
**Spiegazione**: La **EU DoC** è sempre emessa sotto la **responsabilità esclusiva del Fabbricante** (o del Rappresentante Autorizzato). Il Notified Body (A) rilascia il *Certificate of Conformity* (EU-Type Examination), ma non firma mai la EU DoC.

---

### Domanda 18 — Threat Modeling (STRIDE vs TARA)
In un progetto IoT critico sottoposto ad audit UL / TÜV SÜD, l'auditor richiede di documentare gli *Asset*, i *Damage Scenarios*, l'*Impact Rating* (Safety/Financial/Operational/Privacy) e gli *Attack Paths* con *Attack Feasibility* per determinare la *Risk Treatment Decision*. Quale metodologia sta descrivendo?
- A) SAST Static Analysis
- B) TARA (Threat Analysis and Risk Assessment — ISO/SAE 21434)
- C) RFC 9116 (security.txt)
- D) Fuzzing black-box

**Risposta Corretta**: **B**
**Spiegazione**: Questa terminologia (*Asset, Damage Scenarios, Impact Rating, Attack Paths, Attack Feasibility, Risk Treatment*) è la struttura formale della metodologia **TARA** definita in **ISO/SAE 21434 (Clausola 15)**, ampiamente utilizzata anche per il Cybersecurity Risk Assessment richiesto dall'Articolo 13(2) del CRA.

---

### Domanda 19 — Scenario PBQ: Verifica Hardening e Superficie di Attacco
Un ingegnere esegue un pre-audit su un gateway IoT Linux prima dell'invio a un laboratorio ISO/IEC 17025 e rileva:
1. Porta TCP `23` (Telnet) aperta in ascolto su `0.0.0.0`.
2. Connettore UART sul PCB di produzione con shell root attiva senza autenticazione.
3. Aggiornamenti OTA scaricati via HTTP in chiaro senza verifica di firma digitale.

Quali disposizioni di ETSI EN 303 645 risultano violate?
- A) 5.10 (Telemetry), 5.12 (Easy install), 5.9 (Resilience)
- B) 5.6 (Minimize exposed attack surfaces), 5.3 (Keep software updated — secure updates), 5.5 (Communicate securely)
- C) Solo 5.2 (Vulnerability disclosure)
- D) Solo Sezione 6 (Data Protection)

**Risposta Corretta**: **B**
**Spiegazione**: Telnet aperto e UART root console violano la **Provision 5.6** (5.6-1 interfacce di rete non usate, 5.6-3 interfacce debug fisiche); OTA via HTTP senza firma viola **5.3-2** (aggiornamenti sicuri e verificati crittograficamente) e **5.5-1** (comunicazioni sicure).

---

### Domanda 20 — Scenario PBQ: Revisione Fascicolo Tecnico CRA (Allegato VII)
Stai verificando il Fascicolo Tecnico CRA di un router domestico (Important Class I) pronto per l'immissione sul mercato a gennaio 2028. Trovi: descrizione prodotto, TARA, SBOM CycloneDX, test report laboratorio ISO 17025, EU DoC firmata dal fabbricante e istruzioni utente con data di fine supporto fissata a **3 anni** dalla vendita (nonostante la vita utile prevista del router sia di **7 anni**). Quale **Non-Conformità Maggiore (Major Finding)** devi aprire?
- A) Nessuna: 3 anni sono superiori ai 2 anni della garanzia europea.
- B) Non-Conformità sull'Articolo 13(8) CRA: il periodo di supporto è inferiore al minimo obbligatorio di **5 anni**, e la vita utile prevista del prodotto (7 anni) non giustifica alcuna deroga.
- C) Non-Conformità perché la SBOM è in formato CycloneDX invece che SPDX.
- D) Non-Conformità perché l'EU DoC non è stata firmata da ENISA.

**Risposta Corretta**: **B**
**Spiegazione**: Sotto il CRA (Art. 13(8)), il periodo di supporto deve essere **almeno 5 anni**, a meno che la vita utile prevista del prodotto non sia inferiore a 5 anni. Poiché un router ha una vita utile prevista di 7 anni, fissare il supporto a 3 anni costituisce una violazione diretta del regolamento (sanzionabile fino a 15M EUR / 2,5% del fatturato). C è errata (sia CycloneDX sia SPDX sono formati machine-readable validi); D è errata (ENISA non firma le EU DoC).
