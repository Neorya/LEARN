# 01 — Standard ISFCE, Etica, Ammissibilità Legale & Metodologia Forense

> **Peso indicativo d'esame**: ~15% (scritto) + requisito trasversale eliminatorio nei 3 Practical Test Media.
> **Obiettivo**: Padroneggiare gli standard scientifici e legali che rendono una perizia informatica forense ammissibile in tribunale, il Codice Etico ISFCE, la gestione rigorosa della Chain of Custody e la validazione dei tool forensi.

---

## 1. Principi Fondamentali della Digital Forensics e Standard ISFCE

La **Digital Forensics** (Computer Forensics secondo la terminologia ISFCE) è l'applicazione di metodi scientifici, ripetibili e verificabili per l'identificazione, la preservazione, l'acquisizione, l'analisi e la presentazione di evidenze digitali in modo giuridicamente ammissibile.

I **4 pilastri metodologici ISFCE** (allineati anche a ISO/IEC 27037, SWGDE e ACPO Guidelines):
1. **Non alterazione dell'evidenza originale (*Preservation*)**: nessuna azione intrapresa dall'esaminatore deve modificare i dati originali sul supporto sequestrato.
2. **Competenza e Tracciabilità (*Auditability*)**: se in circostanze eccezionali (es. acquisizione live di RAM o sistemi cifrati accesi) l'accesso ai dati originali comporta inevitabilmente una variazione, l'esaminatore deve essere competente a giustificarla e documentarne l'impatto esatto.
3. **Ripetibilità e Riproducibilità (*Repeatability & Reproducibility*)**:
   - **Ripetibilità**: lo stesso esaminatore, usando gli stessi tool sulle stesse immagini, ottiene risultati identici.
   - **Riproducibilità**: un **terzo esaminatore indipendente**, usando anche tool diversi ma validati, ottiene le medesime evidenze e conclusioni.
4. **Obiettività scientifica (*Unbiased Analysis*)**: l'esaminatore CCE è un testimone dei fatti tecnici, **non** un avvocato di parte. Deve riportare sia le evidenze a carico (*inculpatory*) sia quelle a discarico (*exculpatory*).

---

## 2. Codice Etico e Responsabilità Professionale ISFCE

Tutti i candidati e titolari di certificazione CCE sottoscrivono il **CCE Code of Ethics and Professional Responsibility**. La violazione comporta la revoca della certificazione.

| Principio Etico ISFCE | Comportamento Obbligatorio | Violazione Tipica (Bocciatura / Revoca) |
| :--- | :--- | :--- |
| **Integrità e Imparzialità** | Riportare i fatti oggettivi senza distorsioni, omissioni o pressioni del cliente/procura. | Omettere un artefatto che scagiona l'indagato su richiesta del committente. |
| **Limiti di Competenza** | Dichiarare onestamente i propri limiti tecnici e rifiutare incarichi fuori competenza. | Presentarsi come esperto di chip-off mobile forensics senza formazione né attrezzatura. |
| **Riservatezza (*Confidentiality*)** | Proteggere dati sensibili e prove del caso; non divulgare dettagli senza autorizzazione legale. | Condividere immagini del caso o dei test pratici CCE su forum o repository pubblici. |
| **Accuratezza delle Credenziali** | Non falsificare qualifiche, certificazioni o esperienza in CV o in tribunale (*perjury*). | Usare il titolo "CCE" mentre si è ancora in fase d'esame o con certificazione scaduta. |
| **Trasparenza Metodologica** | Documentare limitazioni dei tool, errori commessi e dati non recuperabili. | Nascondere un errore di acquisizione o un settore illeggibile (*bad sector*) nel report. |

> **Trappola d'esame**: Nei test pratici ISFCE, **discutere, condividere o chiedere aiuto** a colleghi o AI/forum sulle immagini dei Practical Test Media costituisce violazione grave del Codice Etico e comporta l'esclusione permanente dal programma CCE.

---

## 3. Ammissibilità Legale delle Prove Digitali (Daubert, Frye, FRE)

Sebbene ISFCE sia un ente internazionale, l'esame scritto CCE verifica con precisione gli standard statunitensi di ammissibilità scientifica (universalmente adottati come benchmark forense).

### Confronto: Frye Standard vs Daubert Standard

| Criterio | **Frye Standard** (*Frye v. United States*, 1923) | **Daubert Standard** (*Daubert v. Merrell Dow*, 1993) |
| :--- | :--- | :--- |
| **Principio cardine** | **General Acceptance**: la metodologia scientifica deve essere generalmente accettata dalla comunità scientifica di riferimento. | **Gatekeeper Role**: il giudice valuta l'affidabilità e la rilevanza scientifica del metodo secondo 5 fattori (*FRE Rule 702*). |
| **Fattori valutati** | Unico criterio: consenso nella comunità scientifica. | 1) **Testability** (verificabile/falsificabile); 2) **Peer Review & Publication**; 3) **Known or Potential Error Rate**; 4) **Existence of Standards & Controls**; 5) **General Acceptance**. |
| **Ambito attuale** | Ancora usato in alcuni tribunali statali USA (es. New York, California, Illinois, Washington). | Standard nei tribunali **federali USA** e nella maggioranza degli stati. |
| **Impatto forense** | Impone l'uso di procedure consolidate (es. hashing crittografico, write-blocking). | Impone **tool validation documentata**, tassi di errore noti (es. NIST CFTT) e metodologie pubblicate (SWGDE). |

### Federal Rules of Evidence (FRE) rilevanti per il CCE
- **FRE Rule 702 (Testimony by Expert Witnesses)**: l'esperto può testimoniare se la conoscenza tecnica aiuta il giudice/giuria, si basa su fatti sufficienti, deriva da principi/metodi affidabili ed è applicata correttamente al caso.
- **FRE Rule 803(6) (Records of a Regularly Conducted Activity)**: eccezione alla regola dell'*Hearsay* (prova de relato) per log generati automaticamente e regolarmente nel corso dell'attività aziendale (es. log di sistema, firewall, database).
- **FRE Rule 901 (Authenticating or Identifying Evidence)**: richiede prova che l'oggetto digitale sia autentico e inalterato (dimostrato tramite **Chain of Custody + Hash Verification**).
- **FRE Rule 902(13) & 902(14)**: prove elettroniche certificate (*Certified Records Generated by an Electronic Process* e *Certified Data Copied from an Electronic Device*) — autenticabili tramite certificazione di un soggetto qualificato con **hash verification** senza necessità di testimonianza orale preliminare.
- **FRE Rule 1001–1003 (Best Evidence Rule)**: per i dati digitali, una stampa o una copia forense bit-stream verificata mediante hash ha il medesimo valore legale dell'**originale** (*Original / Duplicate*).

> **Trappola d'esame**: La *Best Evidence Rule* (FRE 1001-1003) **NON** obbliga a portare in aula il disco rigido fisico originale per eseguire l'analisi live su di esso. Un'immagine forense bit-for-bit con hash identico all'originale soddisfa pienamente la Best Evidence Rule come *Duplicate* ammissibile.

---

## 4. Chain of Custody (Catena di Custodia)

La **Chain of Custody (CoC)** è la documentazione cronologica e ininterrotta che traccia ogni singola persona che ha avuto possesso, controllo, trasferimento, accesso o custodia di un reperto (fisico o digitale) dal momento del sequestro fino alla presentazione in tribunale e alla restituzione/distruzione.

```
[Scena / Sequestro] ---> [Sigillatura & Tag] ---> [Trasporto Sicuro] ---> [Evidence Vault]
         |                                                                       |
  (CoC Entry #1)                                                          (CoC Entry #2)
                                                                                 v
[Archiviazione/Tribunale] <--- [Evidence Vault] <--- [Lab Analysis] <--- [Check-Out Lab]
         |                            |                    |                     |
  (CoC Entry #6)               (CoC Entry #5)       (Working Copy)        (CoC Entry #3)
```

### Campi Obbligatori di un Modulo Chain of Custody CCE
1. **Case Number** e **Unique Evidence Identifier / Item Number** (es. `CASE-2026-042 / ITEM-01`).
2. **Descrizione fisica dettagliata**: produttore, modello, numero di serie (**S/N**), capacità, interfaccia (SATA/NVMe/USB), stato fisico (graffi, sigilli manomessi), etichette presenti.
3. **Dettagli del sequestro**: data e ora (con fuso orario / UTC), luogo esatto, nome e firma di chi ha repertato.
4. **Registro dei trasferimenti (*Transfer Log*)**: per ogni passaggio — Data/Ora, *Released By* (nome + firma), *Received By* (nome + firma), *Purpose of Transfer* (es. "Forensic Imaging", "Return to Evidence Locker").
5. **Hash di acquisizione**: valore MD5/SHA-1/SHA-256 registrato al momento dell'imaging per estendere la Chain of Custody dal reperto fisico al contenitore digitale.

### Protezione Fisica dei Supporti
- **Sacchetti antistatici (*ESD / Anti-static bags*)** per HDD, SSD, schede SD e RAM.
- **Buste di Faraday (*Faraday bags*)** per dispositivi mobili (smartphone, tablet, laptop in sleep) per impedire comandi di *remote wipe* via rete cellulare/Wi-Fi/Bluetooth.
- **Tamper-evident evidence tape**: sigillo anti-manomissione firmato e datato a cavallo tra nastro e busta.

---

## 5. Validazione dei Tool Forensi (Tool Validation & NIST CFTT)

Nessun tool forense è infallibile: bug nel parsing di file system NTFS, gestione errata dei fusi orari o firme file mancanti possono invalidare un'indagine. Secondo Daubert e gli standard SWGDE/ISFCE, l'esaminatore deve **validare i propri strumenti** prima e durante l'uso.

### Programmi di Riferimento
- **NIST CFTT (Computer Forensics Tool Testing)**: pubblica specifiche di test formali e report di validazione per categorie di tool (Disk Imaging, Write Blockers, Deleted File Recovery, String Search, Mobile Acquisition).
- **SWGDE (Scientific Working Group on Digital Evidence)**: pubblica best practice su *Validation of Forensic Tools* e *Digital Evidence Examination*.
- **DFTT (Digital Forensics Tool Testing Images — Brian Carrier)**: immagini di test note (es. FAT/NTFS keyword search, deleted file recovery) per testare autonomamente i propri tool in laboratorio.

### Procedura Pratica di Tool Validation in Laboratorio
1. Creare un'immagine di controllo con dati noti (es. file creati, rinominati, cancellati, timestamp noti in UTC, firme note).
2. Eseguire il tool da validare (es. `Autopsy 4.21`, `dc3dd 7.2.646`, `FTK Imager 4.7.1`) sull'immagine di controllo.
3. Confrontare l'output con il *ground truth* (mediante verifica manuale in Hex Editor o secondo tool indipendente).
4. Registrare versione del tool, OS host, data, esito del test e anomalie note nel **Tool Validation Log** del laboratorio.

```bash
# Esempio: verifica versioni e integrità binari dei tool prima dell'esame
sha256sum /usr/bin/dc3dd /usr/bin/ewfacquire /usr/bin/fls /usr/bin/icat > /tmp/tool_hashes.txt
dc3dd --version | head -n 2
ewfacquire -V
fls -V
```

### Dual-Tool Verification (Verifica Incrociata)
Nei casi reali e nei 3 Practical Test Media del CCE, ogni evidenza critica (es. timestamp di creazione/modifica, contenuto di file recuperato, offset esadecimale, hash) dovrebbe essere confermata con **almeno due metodi indipendenti**:
- Esempio: file recuperato da Autopsy/FTK -> verificato manualmente via `istat`/`icat` (The Sleuth Kit) oppure ispezione diretta con Hex Editor (`HxD` / `xxd`).

---

## 6. Documentazione Ripetibile e Note di Laboratorio (*Contemporaneous Notes*)

Le **Contemporaneous Notes** (appunti presi in tempo reale durante l'esame) sono essenziali per:
- Ricostruire l'esatta sequenza di operazioni in caso di controinterrogatorio (*cross-examination*) mesi o anni dopo.
- Garantire che ogni comando, filtro, keyword search, fuso orario impostato e hash calcolato sia tracciato.

### Best Practice di Documentazione Operativa
- Usare sempre **UTC (Coordinated Universal Time)** come riferimento temporale primario, indicando esplicitamente il fuso orario originale del sistema esaminato (es. `SYSTEM\CurrentControlSet\Control\TimeZoneInformation`).
- Registrare **BIOS/UEFI Clock Offset**: confrontare l'orologio hardware del sistema sequestrato con una sorgente NTP/atomica attendibile (es. `time.nist.gov`) annotando lo scarto (es. *BIOS clock ahead by +00:03:14*).
- Conservare log automatici di acquisizione (`dc3dd log=...`, file `.txt` di FTK Imager/EnCase) e integrare gli output hash nel report finale.

> **Trappola d'esame**: Se l'orologio BIOS del computer sequestrato è avanti di 10 minuti rispetto all'ora reale, **NON modificare mai l'orologio del BIOS** prima dell'acquisizione e **NON alterare i timestamp nell'immagine**. Annota semplicemente lo scarto (*clock skew / offset*) nelle note di acquisizione e nel report finale, applicando la correzione analitica solo nella timeline interpretativa.
