# Dominio 1: ETSI EN 303 645 — Le 13 Disposizioni & ETSI TS 103 701

## 1. Panoramica dello Standard ETSI EN 303 645 (v2.1.1)

**ETSI EN 303 645** (*Cyber Security for Consumer Internet of Things: Baseline Requirements*) è lo standard europeo di riferimento per la sicurezza di base dei dispositivi **Consumer IoT** (smart home, telecamere IP, wearable, smart TV, elettrodomestici connessi, giocattoli connessi, gateway domestici). Costituisce la base tecnica per:
- Schemi di certificazione **TÜV SÜD CSC (Cyber Security Certified)** e **UL Solutions IoT Security Rating**;
- Normative nazionali come lo **UK PSTI Act (Product Security and Telecommunications Infrastructure Act 2022)** (che rende obbligatorie le Provisions 5.1, 5.2 e 5.3-13);
- La mappatura iniziale verso i requisiti essenziali del **RED Delegated Act (EN 18031)** e del **Cyber Resilience Act (CRA)**.

Lo standard è strutturato in **13 categorie di disposizioni di sicurezza (Provisions 5.1 – 5.13)** più **1 sezione sulla protezione dei dati personali (Section 6 — Data Protection Provisions)**, per un totale di **68 disposizioni** suddivise in:
- **Mandatory (Obbligatorie)**: devono essere implementate sempre (o quando la condizione di applicabilità è soddisfatta).
- **Recommended (Raccomandate)**: best practice fortemente consigliate, valutate in audit di livello avanzato (es. TÜV SÜD livello High/Plus o UL Diamond/Platinum).
- **Conditional (Condizionali)**: obbligatorie o raccomandate solo se il dispositivo possiede una determinata caratteristica (es. usa password, supporta aggiornamenti software, raccoglie telemetria).

> **Trappola d'esame**: La sezione 6 (Data Protection, disposizioni 6.1–6.5) è spesso confusa con la Provision 5.8 (Ensure that personal data is secure). La **5.8** riguarda la sicurezza *tecnica* dei dati personali in transito e a riposo (crittografia), mentre la **Sezione 6** riguarda trasparenza, consenso e privacy by design (allineamento GDPR).

---

## 2. Le 13 Disposizioni (Provisions 5.1 – 5.13)

| Provision | Titolo Ufficiale | Requisiti Chiave (Mandatory / Core) |
| :---: | :--- | :--- |
| **5.1** | **No universal default passwords** | **5.1-1 (M)**: Se si usano password, devono essere uniche per dispositivo (*unique per device*) o definite dall'utente al primo avvio. **5.1-2 (M)**: Se pre-installate e uniche, generate con meccanismo sicuro (non derivabili da MAC/serial). **5.1-5 (M)**: Protezione da brute-force (rate limiting / lockout). |
| **5.2** | **Implement a means to manage reports of vulnerabilities** | **5.2-1 (M)**: Pubblicare una policy di Vulnerability Disclosure (contatto pubblico, tempi di risposta/acknowledgement, stato della risoluzione). **5.2-2 (R)**: Agire tempestivamente sulle segnalazioni. **5.2-3 (R)**: Monitorare continuamente le vulnerabilità dei componenti (inclusi 3rd-party). |
| **5.3** | **Keep software updated** | **5.3-1 (R)**: Tutti i componenti software dovrebbero essere aggiornabili in modo sicuro. **5.3-2 (M-cond)**: Aggiornamenti sicuri e meccanismo di verifica crittografica. **5.3-13 (M)**: Pubblicare in modo trasparente il **Defined Support Period** (periodo minimo di supporto per aggiornamenti di sicurezza). **5.3-16 (M)**: Per dispositivi vincolati (*constrained*) non aggiornabili, spiegare chiaramente il motivo e la data di fine supporto. |
| **5.4** | **Securely store sensitive security parameters** | **5.4-1 (M)**: Credenziali, chiavi private, token API e certificati devono essere archiviati in **Persistent Storage** sicuro (TPM, Secure Element, TEE/TrustZone, HSM o filesystem cifrato con chiave hardware). Vietato hardcoding in chiaro nel firmware (**5.4-2 (M)**). |
| **5.5** | **Communicate securely** | **5.5-1 (M)**: Usare crittografia best-practice (es. TLS 1.2/1.3, DTLS 1.2/1.3, AES-GCM, ChaCha20) per dati sensibili e controllo. **5.5-5 (M)**: Validazione dei certificati server (no `InsecureSkipVerify`) e protezione credenziali in transito (**5.5-7 (M)**). |
| **5.6** | **Minimize exposed attack surfaces** | **5.6-1 (M)**: Tutte le interfacce di rete e logiche non utilizzate devono essere disabilitate di default. **5.6-2 (M)**: Principio del minimo privilegio per servizi e processi. **5.6-3 (R)**: Disabilitare/proteggere interfacce di debug fisiche (JTAG, SWD, UART) in produzione. **5.6-6 (M)**: Codice eseguito con privilegi minimi necessari. |
| **5.7** | **Ensure software integrity** | **5.7-1 (R)**: Verificare l'integrità del software tramite **Secure Boot** (chain of trust basata su Hardware Root of Trust). **5.7-2 (R)**: In caso di manomissione rilevata, il dispositivo dovrebbe avvisare l'utente/amministratore e non connettersi a reti di fiducia. |
| **5.8** | **Ensure that personal data is secure** | **5.8-1 (M)**: Confidenzialità dei dati personali in transito tra dispositivo e servizi associati con crittografia appropriata. **5.8-2 (M)**: Confidenzialità dei dati personali sensibili archiviati. **5.8-3 (M)**: Tutti i dispositivi esterni/sensori che scambiano dati personali devono essere autenticati. |
| **5.9** | **Make systems resilient to outages** | **5.9-1 (R)**: Resilienza a interruzioni di rete e alimentazione (fail-safe). **5.9-2 (R)**: Funzionalità locali essenziali operative anche senza connessione cloud. **5.9-3 (R)**: Riconnessione ordinata (*exponential backoff + jitter*) per evitare DDoS involontari al cloud al ripristino. |
| **5.10** | **Examine system telemetry data** | **5.10-1 (R)**: Se il dispositivo raccoglie telemetria, analizzarla per rilevare anomalie di sicurezza (es. tentativi di accesso anomali, crash ripetuti, picchi di traffico) rispettando la privacy. |
| **5.11** | **Make it easy for users to delete user data** | **5.11-1 (M)**: Fornire una funzionalità chiara e semplice (es. Factory Reset) per cancellare tutti i dati utente dal dispositivo. **5.11-2 (R)**: Facilitare la rimozione dei dati dai servizi associati (app/cloud). **5.11-3 (M)**: Fornire istruzioni chiare su come eseguire la cancellazione. |
| **5.12** | **Make it easy to install and maintain devices** | **5.12-1 (R)**: Installazione e manutenzione con minimo input utente. **5.12-2 (R)**: Seguire best practice di usabilità per sicurezza (evitare configurazioni complesse che inducano l'utente a disabilitare la sicurezza). **5.12-3 (R)**: Verificare facilmente lo stato di sicurezza (es. versione firmware). |
| **5.13** | **Validate input data** | **5.13-1 (M)**: Validare tutti i dati ricevuti tramite interfacce utente, API, protocolli di rete e bus locali (prevenzione buffer overflow, command injection, SQLi, deserializzazione non sicura). |

> **Trappola d'esame**: Le Provision **5.7 (Software Integrity / Secure Boot)**, **5.9 (Resilience)**, **5.10 (Telemetry)** e **5.12 (Easy Install)** contengono esclusivamente disposizioni **Recommended** (nessuna Mandatory nella v2.1.1)! Tuttavia, molti di questi requisiti (come Secure Boot e resilienza) diventano **obbligatori** sotto il **CRA (Allegato I)** e **EN 18031**.

---

## 3. Metodologia di Test: ETSI TS 103 701 (v1.1.1)

Mentre **ETSI EN 303 645** definisce *cosa* deve essere sicuro, **ETSI TS 103 701** (*Cyber Security for Consumer Internet of Things: Conformance Assessment of Baseline Requirements*) definisce *come* un laboratorio accreditato **ISO/IEC 17025** (come TÜV SÜD o UL) verifica la conformità del **DUT (Device Under Test)**.

### Artefatti Obbligatori del Fabbricante prima del Test

```
+-------------------------------------------------------------------+
|               FLUSSO DI VALUTAZIONE ETSI TS 103 701               |
+-------------------------------------------------------------------+
|  1. Manufacturer prepara:                                         |
|     - ICS (Implementation Conformance Statement) -> Cosa supporta |
|     - IXIT (Implementation eXtra Information for Testing)         |
|       -> Dettagli tecnici, credenziali test, URL CVD, architettura|
|                               |                                   |
|                               v                                   |
|  2. Test Lab (ISO/IEC 17025) seleziona i Test Cases (TC):         |
|     - Conceptual Assessment (CA): Analisi documentale & design    |
|     - Functional Assessment (FA): Test pratici black/grey-box DUT |
|                               |                                   |
|                               v                                   |
|  3. Verdetti per ciascuna Provision:                              |
|     - PASS | FAIL | INCONCLUSIVE | NOT APPLICABLE (N/A)           |
+-------------------------------------------------------------------+
```

### Tipologie di Valutazione in ETSI TS 103 701

| Tipo di Test | Sigla | Scopo | Esempio Concreto |
| :--- | :---: | :--- | :--- |
| **Conceptual Assessment** | `CA` | Verifica documentale dell'architettura, policy, processi e design dichiarati nell'IXIT | Verifica che la policy CVD (5.2-1) contenga contatto, SLA di risposta e sia pubblicamente raggiungibile; analisi generazione password uniche (5.1-2) |
| **Functional Assessment** | `FA` | Verifica empirica diretta sul DUT (rete, firmware, interfaccia utente, cloud API) | Tentativo di login con credenziali di default o brute-force (5.1-1/5.1-5); scansione porte aperte (5.6-1); verifica firma aggiornamento OTA (5.3-2); ispezione TLS (5.5-1) |

### Esempio di Estratto ICS / IXIT (Formato JSON/Tabellare per Audit)

```json
{
  "dut_identification": {
    "manufacturer": "EuroSmart IoT S.r.l.",
    "model": "ES-GW-400",
    "hardware_version": "rev2.1",
    "firmware_version": "3.4.2-prod",
    "defined_support_period_until": "2031-12-31"
  },
  "ics_declarations": {
    "5.1_uses_passwords": true,
    "5.3_supports_software_updates": true,
    "5.4_stores_sensitive_parameters": true,
    "5.10_collects_telemetry": false
  },
  "ixit_references": {
    "5.1_password_generation_algo": "CSPRNG TRNG at factory provisioning, 12-char alphanumeric, printed on device label",
    "5.2_cvd_policy_url": "https://eurosmart.example.eu/.well-known/security.txt",
    "5.3_ota_signature_scheme": "ECDSA P-256 + SHA-256 verified by MCU bootloader",
    "5.4_secure_storage": "ATECC608B Secure Element (I2C) + TrustZone-M",
    "5.6_debug_interfaces": "SWD/JTAG permanently disabled via eFuse (RDP Level 2)"
  }
}
```

---

## 4. Comandi CLI di Verifica Tecnica (Pre-Audit del Laboratorio)

Durante il pre-audit interno (prima di inviare il DUT a TÜV SÜD / UL), gli ingegneri eseguono verifiche riproducibili sulle disposizioni tecniche principali:

### Verifica Provision 5.5 (Communicate Securely — TLS/Cipher Suite)
```bash
# Verifica versione TLS supportata e assenza di protocolli deprecati (TLS 1.0/1.1)
openssl s_client -connect 192.168.10.50:443 -tls1_2 -brief
openssl s_client -connect 192.168.10.50:443 -tls1_3 -brief

# Controllo scadenza e catena di certificazione del DUT o dell'endpoint cloud
openssl s_client -connect api.iot-device.example:443 -servername api.iot-device.example </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

### Verifica Provision 5.6 (Minimize Attack Surface — Inventario Porte e Servizi)
```bash
# Inventario difensivo delle porte TCP/UDP esposte sul DUT in rete locale di test
nmap -sT -sV --top-ports 1000 192.168.10.50 -oN /tmp/dut_ports_5_6_1.txt

# Verifica sul DUT Linux embedded dei socket in ascolto e relativi privilegi (5.6-2 / 5.6-6)
ss -tulnp
ps -eo user,pid,comm,args | grep -E "root|daemon|iot"
```

### Verifica Provision 5.4 (Secure Storage) e 5.3 (Firmware Signature)
```bash
# Controllo assenza di chiavi private o credenziali hardcoded in un'immagine firmware di test
strings -n 8 firmware_es_gw_400.bin | grep -iE "BEGIN RSA PRIVATE KEY|BEGIN EC PRIVATE KEY|password=|api_key="

# Verifica firma crittografica di un pacchetto OTA (Provision 5.3-2)
openssl dgst -sha256 -verify ota_pubkey.pem -signature firmware_v3.4.2.sig firmware_v3.4.2.bin
```

### Verifica Provision 5.2 (CVD Policy & RFC 9116)
```bash
# Controllo raggiungibilità e validità della policy CVD pubblicata dal fabbricante
curl -fsSL https://eurosmart.example.eu/.well-known/security.txt
```

---

## 5. Confronto: Quando usare ETSI EN 303 645 vs Altri Schemi

| Criterio | ETSI EN 303 645 (+ TS 103 701) | UK PSTI Act 2022 | RED DA (EN 18031) |
| :--- | :--- | :--- | :--- |
| **Natura giuridica** | Standard volontario (usato come base per certificazioni TÜV SÜD / UL) | Legge obbligatoria UK (dal 29 aprile 2024) | Requisito obbligatorio CE UE (dal 1° agosto 2025) |
| **Ambito prodotti** | Consumer IoT | Consumer connectable products venduti in UK | Dispositivi radio connessi a Internet / dati personali / finanziari |
| **Copertura disposizioni** | Tutte le 13 Provisions (68 requisiti) | Subset obbligatorio: 5.1-1, 5.1-2, 5.2-1, 5.3-13 | Requisiti normativi più stringenti su autenticazione, aggiornamenti, crittografia |
| **Metodologia di test** | ETSI TS 103 701 (ICS/IXIT + CA/FA) | Statement of Compliance del produttore | Valutazione di conformità (autovalutazione o Notified Body) |

> **Trappola d'esame**: Un certificato **ETSI EN 303 645** rilasciato da TÜV SÜD o UL **non conferisce automaticamente la presunzione di conformità legale** né per il RED Delegated Act né per il Cyber Resilience Act (CRA). Tuttavia, riduce drasticamente il *gap analysis* e fornisce evidenze tecniche riutilizzabili nel Fascicolo Tecnico.

---

## 6. Scenario Reale d'Audit

**Scenario**: Un produttore europeo di termostati Wi-Fi invia il DUT al laboratorio accreditato ISO/IEC 17025 per la certificazione ETSI EN 303 645. Nell'IXIT dichiara che la password Wi-Fi/Admin è unica per dispositivo (Provision 5.1-1). Durante il **Functional Assessment (FA)**, il valutatore nota che su tre campioni con MAC `AA:BB:CC:11:22:01`, `...02` e `...03`, le password stampate sull'etichetta sono `Therm_112201`, `Therm_112202`, `Therm_112203`.

**Esito dell'Audit**: **FAIL su Provision 5.1-2 (Mandatory)**. Anche se le password sono formalmente diverse tra un dispositivo e l'altro, sono generate con un meccanismo **prevedibile e derivabile da informazioni pubbliche** (il MAC address). Per superare il test, il produttore deve generare password con un CSPRNG/TRNG ad alta entropia non correlato a identificativi pubblici e ripresentare l'evidenza di provisioning di fabbrica.
