# Dominio 2: EU Cyber Resilience Act (CRA — Regolamento UE 2024/2847)

## 1. Ambito, Finalità e Timeline di Applicazione

Il **Regolamento (UE) 2024/2847** (*Cyber Resilience Act — CRA*) è il primo regolamento orizzontale dell'Unione Europea che impone requisiti obbligatori di cybersecurity lungo l'intero ciclo di vita per tutti i **prodotti con elementi digitali (Products with Digital Elements — PDE)** immessi sul mercato UE.

Un **Prodotto con Elementi Digitali (PDE)** comprende qualsiasi prodotto software o hardware e le sue **soluzioni di elaborazione dati remote** (*remote data processing solutions*, es. backend cloud indispensabili al funzionamento del dispositivo IoT), inclusi componenti hardware/software immessi separatamente sul mercato, che dispongano di una **connessione dati logica o fisica, diretta o indiretta**, a un dispositivo o a una rete.

### Esclusioni Esplicite (Articolo 2 — Prodotti Già Regolamentati)
Il CRA **non si applica** (per evitare duplicazioni normative) ai prodotti coperti da normative settoriali UE specifiche:
- **Dispositivi Medici e IVD**: Regolamenti (UE) 2017/745 (MDR) e 2017/746 (IVDR);
- **Veicoli a motore**: Regolamento (UE) 2019/2144 (UN R155 / ISO/SAE 21434);
- **Aviazione civile**: Regolamento (UE) 2018/1139;
- **Equipaggiamento marittimo**: Direttiva 2014/90/UE;
- **Software Open-Source non commerciale**: sviluppato o fornito al di fuori di un'attività commerciale (mentre esiste il ruolo dedicato di *Open-Source Software Steward*);
- **SaaS puro** (non legato come *remote data processing solution* a un PDE): coperto invece da **NIS2 (Direttiva UE 2022/2555)**.

### Timeline Ufficiale del CRA (Reg. UE 2024/2847)

```
20 Nov 2024         10 Dic 2024         11 Giu 2026         11 Set 2026         11 Dic 2027
    |                   |                   |                   |                   |
Pubblicazione       Entrata in         Notifica CAB /      OBBLIGO NOTIFICA    PIENA APPLICAZIONE
su GUUE             Vigore             Notified Bodies     VULNERABILITÀ       MARCATURA CE CRA
(OJEU)              (+20 gg)           (+18 mesi)          ENISA/CSIRT         (+36 mesi)
                                                           (+21 mesi, Art. 14) (Tutti gli obblighi)
```

> **Trappola d'esame**: Gli obblighi di notifica delle vulnerabilità attivamente sfruttate e degli incidenti gravi (Art. 14) entrano in vigore **15 mesi prima** della piena applicazione della marcatura CE: **11 settembre 2026** (non 11 dicembre 2027) e si applicano anche ai prodotti già immessi sul mercato se ancora supportati!

---

## 2. Classificazione dei Prodotti CRA e Percorsi di Valutazione della Conformità

Il CRA adotta un approccio basato sul rischio suddividendo i prodotti in **4 livelli** (Default + Allegato III Classe I + Allegato III Classe II + Allegato IV Critici):

| Categoria CRA | Quota Stimata | Esempi Tipici (Allegati III e IV) | Valutazione di Conformità (Art. 32) |
| :--- | :---: | :--- | :--- |
| **Default** (Non classificati) | ~90% | Smart home IoT generici (lampadine, termostati, speaker, fotocamere, giocattoli), app mobile, IDE | **Autovalutazione interna (Modulo A)** da parte del fabbricante (redazione Fascicolo Tecnico + EU DoC) |
| **Important — Class I** (Allegato III, Parte I) | ~8-9% | Password manager, browser, VPN, SIEM, boot manager, **sistemi operativi**, **router/modem/switch**, microcontrollori con funzioni di sicurezza, **dispositivi smart home con funzioni di sicurezza** (serrature smart, telecamere di sicurezza, allarmi, baby monitor) | **Modulo A** *solo se* applicati integralmente standard armonizzati UE (es. future EN CRA); altrimenti **Modulo B+C** (Esame UE del tipo tramite Notified Body) oppure **Modulo H** (Garanzia qualità totale) |
| **Important — Class II** (Allegato III, Parte II) | ~1-2% | **Hypervisor e runtime container**, **firewall**, **IDS/IPS**, microprocessori tamper-resistant | **Obbligatorio Notified Body** (terza parte): **Modulo B+C** oppure **Modulo H** (o schema EUCC equivalente). L'autovalutazione Modulo A **non è ammessa**! |
| **Critical** (Allegato IV) | <1% | Hardware devices with security boxes (HSM), **Smart Meter Gateways**, smartcard e dispositivi sicuri similari | **Certificazione europea obbligatoria** sotto **EUCC (Cybersecurity Act — Reg. 2019/881)** livello almeno *Substantial* (se previsto da atto delegato della Commissione) |

> **Trappola d'esame**: Una **serratura smart (smart lock)** o una **telecamera di sicurezza domestica** NON è un prodotto *Default*: rientra esplicitamente in **Important Products — Class I** (Allegato III, Parte I) perché è un dispositivo smart home con funzionalità di sicurezza. Al contrario, una lampadina smart o un termostato semplice è **Default**.

---

## 3. Requisiti Essenziali di Cybersecurity — Allegato I (Annex I)

L'Allegato I del CRA è il cuore tecnico del regolamento ed è diviso in **due Parti** obbligatorie:

### Parte I: Requisiti Relativi alle Proprietà di Sicurezza dei Prodotti
1. **Security by Design & Default**: progettati, sviluppati e prodotti per garantire un livello adeguato di cybersecurity basato sul rischio.
2. **Nessuna vulnerabilità sfruttabile nota** al momento dell'immissione sul mercato (*shipped without known exploitable vulnerabilities*).
3. **Configurazione sicura di default** (*secure by default*), inclusa la possibilità di ripristino allo stato originale (*factory reset*).
4. **Aggiornamenti di sicurezza automatici** abilitati di default (con meccanismo chiaro di opt-out per l'utente) e separazione tra aggiornamenti di sicurezza e aggiornamenti funzionali ove tecnicamente fattibile.
5. **Protezione da accessi non autorizzati**: autenticazione robusta, gestione identità e controllo accessi (niente password di default universali).
6. **Confidenzialità dei dati** (a riposo e in transito) tramite crittografia *state-of-the-art*.
7. **Integrità di dati, comandi, programmi e configurazioni** (es. Secure Boot, firma digitale, rilevamento manomissioni).
8. **Minimizzazione dei dati** (*data minimization*): trattare solo i dati strettamente necessari.
9. **Disponibilità e resilienza**: protezione contro attacchi DoS e degradazione controllata.
10. **Riduzione della superficie di attacco** (incluse interfacce fisiche e di rete esterne).
11. **Mitigazione dell'impatto di incidenti** tramite meccanismi di sfruttamento ridotti (ASLR, DEP/NX, sandboxing, privilege separation).
12. **Logging e monitoraggio di sicurezza**: registrazione di attività interne rilevanti (accessi, modifiche di configurazione) con possibilità di opt-out/cancellazione sicura.
13. **Cancellazione sicura** dei dati e impostazioni utente (migrazione/dismissione).

### Parte II: Requisiti di Gestione delle Vulnerabilità (Vulnerability Handling)
1. Identificare e documentare componenti e vulnerabilità tramite **SBOM (Software Bill of Materials)** in formato leggibile da macchina (*machine-readable*), almeno per le dipendenze top-level.
2. Affrontare e correggere le vulnerabilità **senza ritardo**, fornendo aggiornamenti di sicurezza gratuiti e separati da quelli funzionali.
3. Eseguire **test e revisioni di sicurezza efficaci e regolari** del prodotto.
4. Pubblicare **advisory di sicurezza** una volta reso disponibile l'aggiornamento (descrizione vulnerabilità, versione impattata, mitigazioni).
5. Implementare una policy di **Coordinated Vulnerability Disclosure (CVD)**.
6. Facilitare la condivisione di informazioni su potenziali vulnerabilità (canale di contatto dedicato).
7. Distribuire gli aggiornamenti in modo sicuro e verificabile.
8. Garantire che gli aggiornamenti di sicurezza siano resi disponibili **tempestivamente e gratuitamente** per l'intero **periodo di supporto**.

---

## 4. Obblighi degli Operatori Economici e Marcatura CE

| Ruolo Economico | Articolo CRA | Responsabilità Chiave |
| :--- | :---: | :--- |
| **Manufacturer** (Fabbricante) | Art. 13 | Risk assessment, conformità Allegato I, Fascicolo Tecnico (Allegato VII), SBOM, EU DoC (Allegato V), apposizione **marcatura CE**, notifiche ENISA/CSIRT, supporto >= 5 anni, conservazione documentazione per **10 anni** (o durata supporto se maggiore). |
| **Importer** (Importatore) | Art. 19 | Verificare prima dell'immissione sul mercato che il fabbricante abbia eseguito la valutazione di conformità, redatto il Fascicolo Tecnico, apposto il marchio CE e indicato il proprio nome/indirizzo sul prodotto. |
| **Distributor** (Distributore) | Art. 20 | Verificare presenza marchio CE, istruzioni/informazioni di sicurezza (Allegato II) e dati di fabbricante/importatore; non vendere prodotti manifestamente non conformi. |
| **Open-Source Software Steward** | Art. 24 | Entità giuridiche (es. fondazioni) che sostengono sistematicamente lo sviluppo di OSS destinato ad attività commerciali: obbligo di policy cybersecurity e cooperazione con autorità di vigilanza (ma **esenti** da sanzioni amministrative pecuniarie Art. 64). |

### Sanzioni Amministrative (Articolo 64 CRA)

| Violazione | Sanzione Massima |
| :--- | :--- |
| Non conformità ai **Requisiti Essenziali (Allegato I)** o agli **Obblighi del Fabbricante (Art. 13–14)** | Fino a **15.000.000 EUR** o **2,5% del fatturato mondiale annuo** (il valore più alto) |
| Violazione di altri obblighi CRA (es. importatori, distributori, Notified Bodies, marcatura CE errata) | Fino a **10.000.000 EUR** o **2% del fatturato mondiale annuo** |
| Fornitura di informazioni inesatte, incomplete o fuorvianti a Notified Bodies o Autorità di Vigilanza | Fino a **5.000.000 EUR** o **1% del fatturato mondiale annuo** |

---

## 5. Verifica Pratica dei Requisiti Tecnici Allegato I (Esempio Linux Embedded)

Uno script o una checklist di pre-verifica in CI/CD consente di raccogliere evidenze oggettive per l'Allegato I, Parte I (es. hardening binario, servizi minimi, configurazione sicura di default):

```bash
# 1. Verifica mitigazioni binarie (Allegato I, Parte I, punto 11 - exploitation mitigation)
checksec --file=/usr/local/bin/iot-gateway-daemon

# 2. Controllo permessi file sensibili e assenza credenziali in chiaro (Parte I, punti 5-6)
find /etc/iot-gateway -maxdepth 2 -ls
stat -c "%a %U:%G %n" /etc/iot-gateway/device_key.enc

# 3. Verifica configurazione logging sicuro (Parte I, punto 12)
journalctl -u iot-gateway.service --since "1 hour ago" -n 20 --no-pager

# 4. Verifica integrità pacchetto firmware prima della distribuzione (Parte II, punto 7)
sha256sum release/es-gw-400_v4.0.0.bin > release/es-gw-400_v4.0.0.sha256
gpg --armor --detach-sign release/es-gw-400_v4.0.0.bin
```

### Tabella Decisionale: Quando serve un Notified Body sotto il CRA?

| Scenario di Prodotto | Classe CRA | Serve Notified Body (es. TÜV SÜD)? |
| :--- | :--- | :--- |
| Sensore di temperatura Zigbee/Matter domestico | Default | **No** (Modulo A — autovalutazione interna) |
| Router Wi-Fi 7 domestico con applicazione integrale di standard armonizzati UE | Important Class I | **No** (Modulo A ammesso se gli standard armonizzati sono applicati integralmente) |
| Serratura smart con standard armonizzati UE non ancora pubblicati o applicati parzialmente | Important Class I | **Sì** (Modulo B+C o Modulo H tramite Notified Body) |
| Firewall embedded industriale / Hypervisor IoT | Important Class II | **Sì, sempre** (Modulo B+C o Modulo H obbligatorio) |
| Smart Meter Gateway | Critical (Allegato IV) | **Sì, certificazione EUCC** (schema CSA) |
