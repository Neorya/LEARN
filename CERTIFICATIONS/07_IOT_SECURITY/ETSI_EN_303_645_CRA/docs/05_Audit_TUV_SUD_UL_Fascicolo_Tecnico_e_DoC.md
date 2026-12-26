# Dominio 5: Preparazione Audit TÜV SÜD / UL — Fascicolo Tecnico, Threat Modeling e EU DoC

## 1. Il Processo di Audit presso Enti Accreditati (TÜV SÜD / UL / ISO 17025)

Quando un fabbricante affronta una certificazione volontaria (**TÜV SÜD CSC**, **UL IoT Security Rating**) oppure una valutazione obbligatoria tramite **Notified Body** (RED Modulo B o CRA Modulo B+C / H), il processo segue 5 fasi strutturate secondo **ISO/IEC 17025** (laboratorio di prova) e **ISO/IEC 17065** (ente di certificazione):

```
[1. Scoping & Classification] -> Determinazione classe CRA / applicabilità RED / profilo ETSI
              |
[2. Documentation Review]     -> Esame Fascicolo Tecnico (Allegato VII), ICS/IXIT, TARA/STRIDE, SBOM
              |
[3. Lab Testing (ISO 17025)]  -> Functional Assessment (TS 103 701 / EN 18031) + Hardware/Firmware Pentest
              |
[4. Non-Conformity & Retest]  -> Chiusura Major/Minor Findings (CAPA) e verifica patch
              |
[5. Certification & EU DoC]   -> Rilascio Certificato / EU-Type Examination -> Firma EU DoC & Marcatura CE
```

---

## 2. Struttura del Fascicolo Tecnico CRA (Technical Documentation — Allegato VII)

Il **Fascicolo Tecnico (Technical File)** è l'insieme organizzato di evidenze che il fabbricante deve redigere **prima** di immettere il prodotto sul mercato e conservare per **almeno 10 anni** (o per l'intera durata del periodo di supporto, se superiore) a disposizione delle Autorità di Vigilanza del Mercato e del Notified Body.

### Contenuto Obbligatorio (Allegato VII CRA)
1. **Descrizione generale del prodotto**: uso previsto, versioni software che incidono sulla conformità, fotografie/schemi hardware, architettura di rete e backend cloud (*remote data processing*).
2. **Progettazione, sviluppo e processi di gestione vulnerabilità**:
   - Architettura di sicurezza e flussi dati (DFD — *Data Flow Diagram*);
   - Documentazione del ciclo di sviluppo sicuro (SDL) e della policy **CVD**;
   - **SBOM** in formato machine-readable (CycloneDX / SPDX) almeno per dipendenze top-level.
3. **Cybersecurity Risk Assessment (Art. 13(2))**: valutazione dei rischi specifici del prodotto (es. metodologia **STRIDE** o **TARA**), mappatura puntuale di come ciascun requisito essenziale dell'**Allegato I** è soddisfatto o perché non è applicabile.
4. **Periodo di supporto (Support Period)**: motivazione tecnica/commerciale della durata scelta (>= 5 anni salvo eccezioni giustificate).
5. **Elenco degli standard armonizzati / norme applicate**: es. EN 18031-1/2/3, ETSI EN 303 645, IEC 62443-4-1/4-2 (con indicazione se applicati integralmente o parzialmente).
6. **Rapporti di prova (Test Reports)**: evidenze di test funzionali, vulnerabilità, fuzzing, SAST/DAST e **pentest hardware/firmware** (eseguiti internamente o da laboratori ISO/IEC 17025).
7. **Copia della Dichiarazione di Conformità UE (EU DoC)** e copia delle **Istruzioni e Informazioni di Sicurezza per l'utente (Allegato II)**.

---

## 3. Threat Modeling per Prodotti IoT: STRIDE vs TARA

Gli auditor TÜV SÜD e UL considerano il **Threat Modeling** il pilastro del Risk Assessment (CRA Art. 13(2)). Le due metodologie più accettate in ambito europeo sono:

| Aspetto | STRIDE (Microsoft / General IoT) | TARA (ISO/SAE 21434 — Threat Analysis & Risk Assessment) |
| :--- | :--- | :--- |
| **Approccio** | Basato su 6 categorie di minaccia applicate agli elementi del DFD (**S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**oS, **E**levation of Privilege) | Basato su **Asset**, **Damage Scenarios**, **Impact Rating** (Safety, Financial, Operational, Privacy), **Attack Paths** e **Attack Feasibility** |
| **Output chiave** | Elenco minacce per trust boundary + contromisure architetturali | Matrice di rischio quantitativa/semiquantitativa + **Risk Treatment Decision** (Avoid, Reduce, Share, Retain) |
| **Quando usarlo** | Ideale per Consumer IoT, firmware applicativo, API cloud e prodotti CRA Default | Preferito da auditor TÜV SÜD / UL per prodotti **CRA Important Class I/II**, IIoT, medical e automotive |

### Esempio di Matrice Threat Model (Gateway IoT `ES-GW-400`)

| Asset | Minaccia (STRIDE) | Scenario di Danno | Contromisura Tecnica | Evidenza d'Audit |
| :--- | :--- | :--- | :--- | :--- |
| **Firmware Flash (SPI)** | Tampering | Alterazione firmware persistente con accesso fisico | Secure Boot hardware (ECDSA P-256) + RDP Level 2 su MCU | Log verifica firma bootloader + test laboratorio (Prov. 5.7) |
| **Chiave TLS Privata** | Information Disclosure | Estrazione chiave e clonazione identità dispositivo | Archiviazione in Secure Element `ATECC608B` (chiave non esportabile) | Datasheet + schema hardware + test estrazione (Prov. 5.4) |
| **Canale OTA Cloud** | Spoofing / Tampering | Distribuzione di aggiornamento non autentico | Mutual TLS (mTLS 1.3) + verifica firma pacchetto OTA offline | PCAP TLS + test rigetto firmware non firmato (Prov. 5.3 / 5.5) |
| **Interfaccia UART/JTAG** | Elevation of Privilege | Accesso root console su PCB di produzione | Disabilitazione permanente via eFuse + rimozione header | Foto PCB produzione + verifica fisica laboratorio (Prov. 5.6) |

---

## 4. Evidenze di Test: Pentest Hardware & Firmware (Prospettiva Difensiva/Audit)

Un laboratorio accreditato **ISO/IEC 17025** verifica sia la sicurezza software sia la resistenza fisica di base del DUT. Le evidenze che il produttore deve preparare e che l'auditor verifica includono:

1. **Analisi Statiche del Firmware (Firmware Hygiene)**:
   - Verifica assenza di chiavi private, password hardcoded, certificati scaduti o binary debug symbols.
   - Controllo flag di compilazione di sicurezza (PIE, Stack Canary, NX, Full RELRO) su binari ELF embedded.
2. **Verifica Interfacce Hardware di Debug**:
   - Ispezione fisica del PCB per confermare che le interfacce **JTAG/SWD** siano disabilitate (es. lock bits / eFuse attivi) e che la console **UART** non esponga una shell non autenticata.
3. **Analisi Comunicazioni di Rete e Radio**:
   - Cattura passiva del traffico tra DUT, app mobile e cloud per verificare cifratura end-to-end (TLS 1.2/1.3), assenza di fallback non cifrati, certificate pinning/validation corretta.
4. **Test Meccanismo OTA & Anti-Rollback**:
   - Verifica che il DUT rifiuti pacchetti OTA corrotti, non firmati o con versione precedente (*rollback protection* tramite contatore monotonico hardware/OTP).
5. **Test Factory Reset (Provision 5.11 / CRA Allegato I)**:
   - Verifica che dopo il ripristino alle impostazioni di fabbrica non rimangano credenziali Wi-Fi, token cloud o dati personali nella memoria flash/NVRAM.

### Comandi Difensivi di Pre-Verifica Evidenze (Prima dell'Audit)

```bash
# 1. Generazione impronta SHA-256 del firmware di riferimento consegnato al laboratorio
sha256sum ES-GW-400_v3.4.2-prod.bin > evidence/01_firmware_hash.sha256

# 2. Analisi entropia / struttura sezioni firmware (controllo cifratura/compressione)
binwalk -E -N ES-GW-400_v3.4.2-prod.bin > evidence/02_firmware_structure.txt

# 3. Controllo compilazione sicura sui binari del rootfs (hardening ELF)
readelf -l rootfs/usr/bin/iotd | grep -E "GNU_STACK|GNU_RELRO"

# 4. Verifica validità strutturale della Dichiarazione di Conformità JSON/Metadata interna
jq '.eu_doc | {product, model, cra_class, support_period_end, standards}' technical_file/metadata.json
```

---

## 5. Dichiarazione di Conformità UE (EU Declaration of Conformity — Allegato V CRA)

La **EU Declaration of Conformity (EU DoC)** è il documento legale firmato dal fabbricante (o dal suo rappresentante autorizzato nell'UE) con cui si assume la **piena responsabilità legale** della conformità del prodotto al CRA (e, se applicabile, a RED, LVD, EMC, RoHS). Può essere redatta una **Dichiarazione di Conformità UE unica** che copre tutte le normative UE applicabili al prodotto.

### Elementi Obbligatori dell'EU DoC (Allegato V CRA)
1. **Identificazione univoca del prodotto** (nome, tipo, lotto/numero di serie, versione software se applicabile).
2. **Nome e indirizzo del fabbricante** (e dell'eventuale rappresentante autorizzato).
3. **Dichiarazione di responsabilità esclusiva**: *"La presente dichiarazione di conformità è rilasciata sotto la responsabilità esclusiva del fabbricante."*
4. **Oggetto della dichiarazione** (inclusa immagine a colori se utile alla tracciabilità).
5. **Riferimento alla normativa di armonizzazione UE**: Regolamento (UE) 2024/2847 (CRA), Direttiva 2014/53/UE (RED), ecc.
6. **Riferimenti agli standard armonizzati** o specifiche comuni applicati (es. EN 18031-1:2024, EN 18031-2:2024).
7. **Dettagli del Notified Body** (se intervenuto, es. per Classe I senza standard armonizzati o Classe II): nome, numero identificativo a 4 cifre (es. TÜV SÜD NB 0123), descrizione dell'intervento e numero del certificato EU-Type Examination.
8. **Luogo, data di emissione, nome, funzione e firma** del firmatario autorizzato.

> **Trappola d'esame**: Il **Notified Body NON firma mai la EU Declaration of Conformity (EU DoC)**! Il Notified Body rilascia il *Certificate of Conformity* (es. EU-Type Examination Certificate, Modulo B). La **EU DoC** è sempre redatta e firmata esclusivamente dal **Fabbricante** (o dal suo Rappresentante Autorizzato). Inoltre, il fabbricante può fornire una **EU DoC semplificata** (Allegato VI) insieme al prodotto purché contenga l'indirizzo internet esatto dove consultare il testo completo.
