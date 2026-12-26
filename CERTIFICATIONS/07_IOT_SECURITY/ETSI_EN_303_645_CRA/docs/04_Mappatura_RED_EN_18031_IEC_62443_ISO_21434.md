# Dominio 4: Mappatura con RED Delegated Act (EN 18031-1/2/3), IEC 62443-4-1/4-2 e ISO/SAE 21434

## 1. Perché la Mappatura Cross-Standard è Critica nell'Audit IoT

Un produttore di dispositivi IoT (consumer, industrial o automotive) raramente affronta un solo standard alla volta. Comprendere le sovrapposizioni e le differenze tra **ETSI EN 303 645**, **RED Delegated Act (EN 18031)**, **EU CRA**, **IEC 62443-4-1/4-2** e **ISO/SAE 21434** consente di adottare una strategia *"Design Once, Comply Many"* e di evitare duplicazioni di costi nei test di laboratorio TÜV SÜD / UL.

---

## 2. RED Delegated Act (Regolamento Delegato UE 2022/30) & Serie EN 18031

La **Radio Equipment Directive (RED — 2014/53/EU)** è stata estesa dal **Regolamento Delegato (UE) 2022/30** (con data di applicazione obbligatoria dal **1° agosto 2025**) per attivare i requisiti essenziali di cybersecurity dell'Articolo 3(3):

| Articolo RED | Standard Armonizzato | Ambito di Applicazione | Obiettivo Principale |
| :---: | :--- | :--- | :--- |
| **Art. 3(3)(d)** | **EN 18031-1** | Apparecchiature radio connesse a Internet (direttamente o tramite gateway) | Non danneggiare la rete o il suo funzionamento, né abusare delle risorse di rete (protezione rete/DDoS, accesso non autorizzato). |
| **Art. 3(3)(e)** | **EN 18031-2** | Dispositivi radio connessi che trattano **dati personali, di traffico o di localizzazione** (es. wearable, smart home, giocattoli, baby monitor) | Salvaguardare dati personali e privacy dell'utente e dell'abbonato. |
| **Art. 3(3)(f)** | **EN 18031-3** | Dispositivi radio connessi che consentono il trasferimento di **denaro, valore monetario o valuta virtuale** (es. terminali POS, hardware wallet radio) | Protezione contro le frodi finanziarie (integrità transazioni, logging, secure boot). |

### Struttura Tecnica della Serie EN 18031 (Decision Trees)
A differenza di ETSI EN 303 645 (che usa disposizioni Mandatory/Recommended), la serie **EN 18031** si basa su **meccanismi di sicurezza verificati tramite alberi decisionali (Decision Trees)** e **Asset** (Security Assets, Network Assets, Privacy Assets, Financial Assets):
- **ACM** (*Access Control Mechanism*)
- **AUM** (*Authentication Mechanism*)
- **SUM** (*Secure Update Mechanism*)
- **SSM** (*Secure Storage Mechanism*)
- **SCM** (*Secure Communication Mechanism*)
- **RLM** (*Resilience Mechanism*)
- **NMM** (*Network Monitoring Mechanism*)
- **TCM** (*Traffic Control Mechanism*)
- **LGM** (*Logging Mechanism*) & **DLM** (*Deletion Mechanism*)

### Restrizioni nella Pubblicazione su GUUE (OJEU) — Trappola Critica!
Quando la Commissione Europea ha armonizzato EN 18031-1/2/3 nella GUUE (Decisione di esecuzione UE 2025/138), ha introdotto **restrizioni specifiche** che impediscono la presunzione di conformità (e quindi **impongono un Notified Body**) in 3 casi chiave:
1. **Password opzionale**: se il produttore permette all'utente di **non impostare alcuna password** (es. skip della configurazione password), EN 18031-1/2/3 non conferisce presunzione di conformità.
2. **Parental Control su giocattoli / childcare**: per dispositivi coperti da Art. 3(3)(e) destinati a minori, se il controllo degli accessi non garantisce che solo il genitore/tutore possa gestire le impostazioni.
3. **Valutazione aggiornamenti su EN 18031-3 (Frode)**: se l'aggiornamento software non utilizza firme digitali crittografiche robuste (es. solo controllo integrità senza autenticità).

> **Trappola d'esame**: Se un dispositivo radio IoT ricade sotto RED Art. 3(3)(d)/(e)/(f) e il fabbricante **non applica integralmente** EN 18031-1/2/3 (oppure ricade in una delle restrizioni GUUE, come la password opzionale), **non può usare l'autovalutazione (Modulo A)**: deve obbligatoriamente ottenere un **EU-Type Examination Certificate (Modulo B)** da un **Notified Body RED** (es. TÜV SÜD o UL)!

---

## 3. IEC 62443-4-1 e IEC 62443-4-2 (Industrial IoT & OT)

Mentre ETSI EN 303 645 nasce per il *Consumer IoT*, per **Industrial IoT (IIoT)**, PLC, gateway industriali e componenti OT il riferimento globale è la serie **IEC 62443**, altamente compatibile con i requisiti del CRA:

| Standard | Focus | Contenuto Principale |
| :--- | :--- | :--- |
| **IEC 62443-4-1** | **Processo (Secure Product Development Lifecycle — SDL)** | 8 pratiche di sviluppo sicuro: Security Management (SM), Specification (SR), Secure by Design (SD), Secure Implementation (SI), Verification & Testing (SVV), Management of Security-Related Issues (DM — include CVD/PSIRT), Security Update Management (SUM), Security Guidelines (SG). |
| **IEC 62443-4-2** | **Prodotto (Technical Security Requirements for IACS Components)** | Requisiti tecnici raggruppati in **7 Foundational Requirements (FR 1–7)** con **Security Levels (SL 1 – SL 4)**: FR1 Identification & Authentication, FR2 Use Control, FR3 System Integrity, FR4 Data Confidentiality, FR5 Restricted Data Flow, FR6 Timely Response to Events, FR7 Resource Availability. |

### Confronto: Quando usare ETSI EN 303 645 vs IEC 62443-4-1/4-2

| Criterio | ETSI EN 303 645 | IEC 62443-4-1 / 4-2 |
| :--- | :--- | :--- |
| **Target di mercato** | Consumer IoT (smart home, consumer electronics) | Industrial IoT (IIoT), energia, manufacturing, building automation, OT |
| **Copertura processo SDL** | Minima (solo CVD e gestione aggiornamenti) | **Completa** (4-1 copre l'intero SDL, threat modeling, patch management) |
| **Livelli di robustezza** | Unico livello baseline (Mandatory + Recommended) | **4 Security Levels (SL 1 – SL 4)** basati sul profilo dell'attaccante |
| **Preparazione al CRA** | Copre buona parte dell'Allegato I per Consumer IoT | **Ottima copertura** per prodotti IIoT Default e Important Class I/II (specie combinando 4-1 + 4-2 SL2/SL3) |

---

## 4. ISO/SAE 21434 e UN R155 (Automotive Cybersecurity)

Per i dispositivi connessi veicolari (ECU, TCU, gateway telematici, infotainment), il regolamento di riferimento in Europa è **UN Regulation No. 155 (CSMS)** implementato tramite lo standard **ISO/SAE 21434** (*Road vehicles — Cybersecurity engineering*).

- **Rapporto con il CRA**: I veicoli e i relativi componenti omologati secondo il Regolamento (UE) 2019/2144 (che richiama UN R155) sono **esclusi dall'ambito del CRA** (Art. 2(2)(c)) per evitare doppie certificazioni.
- **Tuttavia**, i dispositivi aftermarket non omologati sul veicolo (es. dongle OBD-II consumer, dashcam Wi-Fi standalone, colonnine di ricarica EV) **rientrano pienamente nel CRA** (e in RED DA se radio)!
- **Contributo metodologico**: La metodologia **TARA (Threat Analysis and Risk Assessment)** di ISO/SAE 21434 (Clausola 15) è ampiamente adottata anche negli audit TÜV SÜD / UL per soddisfare il **Cybersecurity Risk Assessment** richiesto dall'Articolo 13(2) del CRA.

---

## 5. Matrice di Mappatura Cross-Standard (Cheat Sheet d'Audit)

| Area Tecnica | ETSI EN 303 645 | CRA (Allegato I) | RED (EN 18031) | IEC 62443-4-2 |
| :--- | :--- | :--- | :--- | :--- |
| **No default password / Auth** | Prov. 5.1 (5.1-1..5.1-5) | Parte I, punto (2)(d) | AUM / ACM | FR1 (CR 1.1, 1.5, 1.7) |
| **Vulnerability Disclosure (CVD)** | Prov. 5.2 (5.2-1..5.2-3) | Parte II, punti (4)–(6) | Non diretto (coperto da CRA) | IEC 62443-4-1 (DM-1..DM-6) |
| **Aggiornamenti OTA sicuri** | Prov. 5.3 (5.3-1..5.3-16) | Parte I (2)(c) + Parte II (2),(7),(8) | SUM (Secure Update) | FR3 (CR 3.4) + 4-1 (SUM) |
| **Secure Storage chiavi/credenziali** | Prov. 5.4 (5.4-1..5.4-4) | Parte I, punto (2)(e) | SSM (Secure Storage) | FR1 (CR 1.5) / FR4 (CR 4.1) |
| **Comunicazioni sicure (TLS)** | Prov. 5.5 (5.5-1..5.5-8) | Parte I, punto (2)(e)-(f) | SCM (Secure Comm.) | FR4 (CR 4.1, 4.3) |
| **Riduzione superficie di attacco** | Prov. 5.6 (5.6-1..5.6-9) | Parte I, punto (2)(i) | ACM / TCM | FR7 (CR 7.7 Least Functionality) |
| **Integrità firmware / Secure Boot** | Prov. 5.7 (5.7-1..5.7-2, R) | Parte I, punto (2)(f) | Integrità / Boot (spec. 18031-3) | FR3 (CR 3.4, 3.14) |
| **Resilienza / Anti-DoS** | Prov. 5.9 (5.9-1..5.9-3, R) | Parte I, punto (2)(h) | RLM / TCM | FR7 (CR 7.1, 7.2) |
| **Logging & Monitoraggio** | Prov. 5.10 (5.10-1, R) | Parte I, punto (2)(k) | LGM / NMM | FR6 (CR 6.1, 6.2) |
| **Cancellazione dati utente** | Prov. 5.11 (5.11-1..5.11-4) | Parte I, punto (2)(l) | DLM (18031-2) | FR4 (CR 4.2 Information Persistence) |
| **Validazione input** | Prov. 5.13 (5.13-1, M) | Parte I, punto (2)(j) | Input validation / ACM | FR3 (CR 3.5 Input Validation) |

---

## 6. Diagramma di Transizione Normativa UE (2025 -> 2027)

```
+-----------------------------------------------------------------------+
|  1° AGOSTO 2025: RED Delegated Act (EN 18031-1/2/3) OBBLIGATORIO      |
|  -> Solo dispositivi RADIO connessi (Wi-Fi, BLE, 4G/5G, Zigbee, LoRa) |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
|  11 SETTEMBRE 2026: CRA Art. 14 OBBLIGATORIO                          |
|  -> Notifiche 24h/72h/14gg a ENISA/CSIRT per TUTTI i PDE              |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
|  11 DICEMBRE 2027: CRA PIENAMENTE APPLICABILE                         |
|  -> Tutti i prodotti con elementi digitali (radio, cablati, software) |
|  -> La Commissione UE abrogherà/allineerà il RED Delegated Act        |
|     per evitare sovrapposizioni con il CRA                            |
+-----------------------------------------------------------------------+
```

> **Trappola d'esame**: Un dispositivo **solo Ethernet (cablato, senza modulo radio)** NON è soggetto al RED Delegated Act (EN 18031) nel 2025, ma **È pienamente soggetto al CRA** (notifiche dal 11/09/2026, marcatura CE CRA dal 11/12/2027). Al contrario, un dispositivo **Wi-Fi/Bluetooth** deve essere conforme sia a **RED DA dal 1° agosto 2025** sia al **CRA dal 2026/2027**.
