# ISACA CISM — Mock Exam Completo (20 Domande ad Alta Difficoltà con Soluzioni)

**Istruzioni**: Questo esame simulato riproduce il formato, i qualificatori (`FIRST`, `BEST`, `MOST`, `PRIMARY`) e i distrattori tipici dell'esame ufficiale ISACA CISM. Copre i 4 domini in modo proporzionale al blueprint ufficiale (D1: 17%, D2: 20%, D3: 33%, D4: 30%).
- **Tempo consigliato**: 32 minuti (1,6 min/domanda).
- **Soglia target**: almeno **15/20 (75%+)** per un margine solido verso il passing score 450/800.

---

### Domanda 1 *(Dominio 1 — Governance)*
Qual è il fattore **PIÙ importante** per garantire il successo a lungo termine di una strategia di Information Security Governance?
- **A.** Acquistare strumenti di monitoraggio SIEM/EDR di ultima generazione.
- **B.** Ottenere la sponsorizzazione attiva del Senior Management e l'allineamento agli obiettivi di business.
- **C.** Certificare tutto il personale IT secondo lo standard ISO/IEC 27001.
- **D.** Far riportare l'Information Security Manager direttamente al CIO.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Nella governance ISACA, senza *executive sponsorship* e *strategic alignment* agli obiettivi di business, il programma non ha autorità, budget né rilevanza aziendale.
> - **Perché i distrattori sono errati**: *A* è un approccio Tech-First; *C* è utile operativamente ma non garantisce governance strategica; *D* introduce un conflitto di interessi tra disponibilità IT (CIO) e sicurezza (CISO).

---

### Domanda 2 *(Dominio 1 — Governance)*
Chi detiene l'**accountability ultima** (*ultimate accountability*) per la protezione delle risorse informative dell'organizzazione?
- **A.** Il Chief Information Security Officer (CISO).
- **B.** Il Board of Directors / Senior Management.
- **C.** L'Information Security Steering Committee.
- **D.** L'Internal Audit Manager.

> **Risposta Corretta: B**
> - **Perché B è corretta**: La *responsibility* operativa può essere delegata, ma l'*ultimate accountability* rimane sempre in capo al Board of Directors / Senior Management.
> - **Perché i distrattori sono errati**: *A* è *responsible* per la gestione del programma; *C* è un organo consultivo/di allineamento interfunzionale; *D* fornisce assurance indipendente e non può avere accountability sui controlli che audita.

---

### Domanda 3 *(Dominio 1 — Governance)*
Un'azienda vuole assicurarsi che le politiche di sicurezza siano comprese e supportate da tutte le funzioni aziendali (HR, Finance, Legal, Operations, IT). Qual è il meccanismo **MIGLIORE**?
- **A.** Inviare le policy via email a tutti i dipendenti con conferma di lettura.
- **B.** Istituire un Information Security Steering Committee interfunzionale.
- **C.** Delegare la stesura delle policy esclusivamente al dipartimento Legal.
- **D.** Trasformare tutte le guideline in procedure tecniche obbligatorie.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Lo **Steering Committee** composto da rappresentanti di tutte le Business Unit è lo strumento primario ISACA per garantire buy-in, comunicazione bidirezionale e allineamento business-security.
> - **Perché i distrattori sono errati**: *A* garantisce solo distribuzione formale, non buy-in; *C* esclude il business e l'IT creando policy inapplicabili; *D* confonde la gerarchia documentale (le guideline sono opzionali per definizione).

---

### Domanda 4 *(Dominio 1 — Governance)*
Un vicepresidente commerciale chiede un'eccezione temporanea alla policy di cifratura per lanciare un portale promozionale in tempo per una fiera. Qual è la **PRIMA** azione dell'Information Security Manager?
- **A.** Rifiutare categoricamente l'eccezione perché le policy sono obbligatorie.
- **B.** Approvare verbalmente l'eccezione per 30 giorni per non bloccare il business.
- **C.** Condurre una valutazione del rischio, proporre controlli compensativi e richiedere l'accettazione formale scritta del rischio al Business Owner / Senior Management.
- **D.** Segnalare immediatamente il vicepresidente all'Internal Audit.

> **Risposta Corretta: C**
> - **Perché C è corretta**: Il processo di *Policy Exception* ISACA prevede: valutazione del rischio, identificazione di *compensating controls*, scadenza definita e *formal risk acceptance* firmata dal Business Owner/Senior Management.
> - **Perché i distrattori sono errati**: *A* blocca il business senza valutare il rischio (approccio rigido non-CISM); *B* crea rischio non documentato né autorizzato; *D* è un'escalation ostile e prematura.

---

### Domanda 5 *(Dominio 2 — Risk Management)*
Qual è il **PRIMO** passo da compiere nella realizzazione di un programma di Information Security Risk Management?
- **A.** Eseguire un penetration test su tutta la rete perimetrale.
- **B.** Identificare e classificare gli asset informativi in base al loro valore di business.
- **C.** Calcolare l'Annualized Loss Expectancy (ALE) di tutti i server.
- **D.** Stipulare una polizza di cyber insurance per trasferire il rischio residuo.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Non si possono valutare minacce, vulnerabilità o costi dei controlli senza prima sapere *quali asset esistono* e *quanto valgono per il business* (*Asset Inventory & Classification*).
> - **Perché i distrattori sono errati**: *A* individua vulnerabilità tecniche ma senza contesto di valore; *C* avviene nella fase di Risk Analysis (successiva); *D* è un'opzione di Risk Treatment (fase finale).

---

### Domanda 6 *(Dominio 2 — Risk Management — Calcolo Quantitativo)*
Un sistema gestionale critico ha un valore (`AV`) di €400.000. Un incidente di indisponibilità ha un `EF` del 25% e un `ARO` di 0,5. Un controllo proposto riduce l'`ARO` a 0,1 con un costo annuo (`ACS`) di €30.000. Qual è il beneficio netto annuo del controllo?
- **A.** +€10.000/anno (controllo giustificato).
- **B.** +€40.000/anno (controllo giustificato).
- **C.** -€10.000/anno (controllo NON giustificato).
- **D.** +€20.000/anno (controllo giustificato).

> **Risposta Corretta: A**
> - **Calcolo**:
>   - `SLE = €400.000 × 0.25 = €100.000`
>   - `ALE_prima = €100.000 × 0.5 = €50.000`
>   - `ALE_dopo = €100.000 × 0.1 = €10.000`
>   - `Riduzione rischio = €50.000 - €10.000 = €40.000`
>   - `Beneficio Netto = €40.000 - €30.000 (ACS) = +€10.000/anno`
> - **Perché i distrattori sono errati**: *B* dimentica di sottrarre l'`ACS` (€30.000); *C* e *D* derivano da errori aritmetici nel calcolo dell'ALE.

---

### Domanda 7 *(Dominio 2 — Risk Management)*
Un'azienda decide di esternalizzare la gestione delle buste paga a un fornitore SaaS e sottoscrive una polizza di cyber insurance. Quale affermazione è **PIÙ accurata** dal punto di vista del Risk Management?
- **A.** Sia il rischio finanziario sia la responsabilità legale verso i dipendenti sono stati trasferiti al fornitore e all'assicurazione.
- **B.** L'organizzazione ha trasferito parte dell'impatto finanziario, ma mantiene l'accountability ultima e il rischio reputazionale.
- **C.** Il rischio residuo è stato ridotto a zero.
- **D.** Non è più necessario monitorare le prestazioni di sicurezza del fornitore dopo la firma del contratto.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Il *Risk Transfer* (assicurazione/outsourcing) sposta solo una parte dell'impatto economico o dell'operatività, **mai** l'accountability legale/normativa né il danno reputazionale.
> - **Perché i distrattori sono errati**: *A* è una classica trappola CISM; *C* è falso (il rischio zero non esiste); *D* viola il principio di monitoraggio continuo dei fornitori (TPRM).

---

### Domanda 8 *(Dominio 2 — Risk Management)*
Quando si valuta un nuovo fornitore Cloud critico che tratterà dati classificati *Restricted*, quale evidenza di assurance è **PIÙ affidabile** per verificarne l'efficacia operativa dei controlli nel tempo?
- **A.** Un questionario di autovalutazione compilato dal reparto commerciale del vendor.
- **B.** Un report SOC 2 Type I datato al mese scorso.
- **C.** Un report SOC 2 Type II recente emesso da un revisore indipendente.
- **D.** La lettura dei termini standard di servizio (ToS) sul sito web del vendor.

> **Risposta Corretta: C**
> - **Perché C è corretta**: Il **SOC 2 Type II** attesta non solo il *design* dei controlli, ma la loro **efficacia operativa continuativa** su un periodo di osservazione (tipicamente 6–12 mesi), verificata da una terza parte indipendente.
> - **Perché i distrattori sono errati**: *A* non è indipendente; *B* (Type I) verifica solo il design in un singolo istante; *D* non fornisce alcuna assurance sui controlli reali.

---

### Domanda 9 *(Dominio 3 — Security Program)*
Qual è lo scopo **PRIMARIO** di un Information Security Program Charter?
- **A.** Elencare tutte le procedure tecniche di configurazione dei firewall aziendali.
- **B.** Conferire autorità formale, perimetro (scope) e mandato dal Senior Management al programma di sicurezza.
- **C.** Sostituire il Risk Register e le valutazioni di impatto sulla privacy.
- **D.** Definire i KPI giornalieri del team di Help Desk IT.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Il **Charter** è il documento di legittimazione formale emesso dal Senior Management che stabilisce autorità, obiettivi, risorse e perimetro del programma.
> - **Perché i distrattori sono errati**: *A* e *D* sono dettagli operativi/procedurali di basso livello; *C* è errato perché il Charter non sostituisce gli strumenti di Risk Management.

---

### Domanda 10 *(Dominio 3 — Security Program)*
Un CISO deve presentare al Board of Directors lo stato del programma di sicurezza. Quale combinazione di metriche è **PIÙ appropriata** per questo pubblico?
- **A.** Numero di pacchetti bloccati dal firewall e elenco delle ultime 50 CVE pubblicate.
- **B.** Trend di KGI (raggiungimento obiettivi di sicurezza), KRI (rischi emergenti oltre soglia) e allineamento budget/ROI.
- **C.** Percentuale di utilizzo CPU dei server SIEM e numero di falsi positivi giornalieri.
- **D.** Numero di ore di formazione erogate al personale del SOC.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Le metriche devono essere *audience-specific*. Il Board necessita di indicatori sintetici orientati a **obiettivi (KGI), esposizione al rischio (KRI) e valore economico (ROI/budget)**.
> - **Perché i distrattori sono errati**: *A* e *C* sono metriche tecniche per il SOC/IT Ops; *D* è una metrica di attività (output), non di valore o rischio per il Board.

---

### Domanda 11 *(Dominio 3 — Security Program)*
Quale tra le seguenti è un esempio di **KRI (Key Risk Indicator)**?
- **A.** Zero violazioni di dati clienti nell'ultimo anno fiscale.
- **B.** Tempo medio di risoluzione (MTTR) dei ticket di patching pari a 5 giorni.
- **C.** Aumento del 40% nell'ultimo mese di server esposti a Internet con patch critiche scadute oltre 15 giorni.
- **D.** Completamento del 98% del corso obbligatorio di Security Awareness.

> **Risposta Corretta: C**
> - **Perché C è corretta**: Un **KRI** è un *leading indicator* (segnale predittivo) che avvisa in anticipo che il profilo di rischio sta aumentando verso o oltre il *risk appetite*.
> - **Perché i distrattori sono errati**: *A* è un **KGI** (risultato finale passato); *B* e *D* sono **KPI** (efficienza/avanzamento di processi operativi).

---

### Domanda 12 *(Dominio 3 — Security Program)*
Qual è il modo **MIGLIORE** per misurare l'efficacia reale di un programma aziendale di Security Awareness?
- **A.** Monitorare la percentuale di dipendenti che completano il corso e-learning annuale.
- **B.** Misurare la riduzione del tasso di click su simulazioni phishing e l'aumento delle segnalazioni corrette di email sospette.
- **C.** Contare il numero di poster e newsletter di sicurezza distribuiti nell'anno.
- **D.** Verificare che tutti i dipendenti abbiano firmato l'Acceptable Use Policy (AUP) in fase di assunzione.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Lo scopo della *Security Awareness* è **modificare i comportamenti umani**. Solo metriche comportamentali dimostrano che la formazione ha prodotto un miglioramento reale.
> - **Perché i distrattori sono errati**: *A*, *C* e *D* misurano solo la *partecipazione* o la *distribuzione* (compliance amministrativa), non l'efficacia comportamentale.

---

### Domanda 13 *(Dominio 3 — Security Program)*
In quale fase dell'SDLC (Software Development Life Cycle) è **PIÙ cost-effective** introdurre i requisiti di sicurezza?
- **A.** Durante il Penetration Testing pre-produzione.
- **B.** Durante la fase di analisi dei requisiti e progettazione (Requirements & Design).
- **C.** Dopo il rilascio in produzione tramite l'installazione di un WAF.
- **D.** Durante la fase di manutenzione e patching trimestrale.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Il principio *Shift-Left Security* dimostra che individuare e prevenire difetti di sicurezza nella fase di **Requirements & Design** costa ordini di grandezza in meno rispetto alla correzione in produzione.
> - **Perché i distrattori sono errati**: *A*, *C* e *D* intervengono tardivamente quando la riscrittura del codice o l'applicazione di controlli compensativi (WAF) è molto più costosa e meno efficace.

---

### Domanda 14 *(Dominio 3 — Security Program)*
Un'organizzazione migra un'applicazione critica su una piattaforma **SaaS** (Software-as-a-Service). Quale responsabilità rimane **PRIMARIAMENTE** in carico al cliente?
- **A.** Patching del sistema operativo sottostante e sicurezza fisica del datacenter.
- **B.** Gestione degli accessi utente (IAM/MFA), configurazione del tenant e classificazione/protezione dei dati.
- **C.** Gestione dell'hypervisor e della ridondanza elettrica.
- **D.** Sviluppo delle patch di sicurezza del codice applicativo del vendor SaaS.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Nel *Shared Responsibility Model* per il SaaS, il provider gestisce l'infrastruttura e l'applicazione, ma il cliente resta responsabile di **identità/accessi, configurazione e dati**.
> - **Perché i distrattori sono errati**: *A*, *C* e *D* sono responsabilità esclusive del Cloud Service Provider (CSP) nel modello SaaS.

---

### Domanda 15 *(Dominio 4 — Incident Management)*
Qual è l'obiettivo **PRIMARIO** della Business Impact Analysis (BIA)?
- **A.** Identificare le vulnerabilità tecniche presenti sui firewall perimetrali.
- **B.** Determinare i processi critici di business, l'impatto della loro interruzione nel tempo e stabilire target come MTD, RTO e RPO.
- **C.** Acquistare un sito di Disaster Recovery di tipo Hot Site.
- **D.** Formare il team forense sulle procedure di acquisizione della RAM.

> **Risposta Corretta: B**
> - **Perché B è corretta**: La **BIA** collega la continuità al valore di business: identifica i processi vitali, quantifica i danni del downtime e produce i parametri **MTD, RTO, RPO e WRT** su cui costruire BCP e DRP.
> - **Perché i distrattori sono errati**: *A* è un Vulnerability Assessment; *C* è una scelta tecnica che può avvenire solo *dopo* aver conosciuto l'RTO dalla BIA; *D* riguarda la Forensics Readiness.

---

### Domanda 16 *(Dominio 4 — Incident Management — Scenario BIA)*
Un processo di fatturazione critica ha un **MTD di 12 ore**. L'IT stima un **RTO di 10 ore** per ripristinare i server e il Business stima un **WRT di 4 ore** per verificare i dati e riprendere l'operatività. Qual è la conclusione **CORRETTA** del CISM?
- **A.** Il piano è pienamente conforme perché `RTO (10h) < MTD (12h)`.
- **B.** Il piano NON è conforme perché `RTO (10h) + WRT (4h) = 14h`, che supera l'`MTD (12h)`.
- **C.** Il piano è conforme se l'RPO viene impostato a 2 ore.
- **D.** Il Business deve eliminare il WRT per risparmiare tempo.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Il vincolo fondamentale della continuità operativa è **`RTO + WRT <= MTD`**. Qui `10 + 4 = 14h > 12h`, quindi esiste un gap di 2 ore da colmare (riducendo RTO con tecnologia più rapida o ottimizzando WRT).
> - **Perché i distrattori sono errati**: *A* ignora il WRT (trappola classica!); *C* confonde RPO (perdita dati) con il tempo di ripristino; *D* è pericoloso perché eliminare la verifica dati compromette l'integrità aziendale.

---

### Domanda 17 *(Dominio 4 — Incident Management)*
Quale tipologia di test del Disaster Recovery Plan offre il **MIGLIOR** compromesso tra validazione tecnica realistica dei sistemi di recovery e assenza di rischio di interruzione per l'ambiente di produzione?
- **A.** Checklist Review.
- **B.** Tabletop Exercise.
- **C.** Parallel Test.
- **D.** Full Interruption Test.

> **Risposta Corretta: C**
> - **Perché C è corretta**: Il **Parallel Test** attiva realmente il sito/sistemi di DR ed elabora transazioni di test in parallelo **senza spegnere la produzione**, validando l'infrastruttura tecnica a rischio minimo.
> - **Perché i distrattori sono errati**: *A* e *B* non testano realmente l'infrastruttura tecnica; *D* (Full Interruption) è il più realistico ma comporta un rischio elevatissimo di causare un vero fermo operativo.

---

### Domanda 18 *(Dominio 4 — Incident Management)*
Durante un sospetto incidente di esfiltrazione dati su un server Linux critico, un amministratore propone di staccare subito il cavo di alimentazione per fermare l'attaccante. Qual è la risposta **MIGLIORE** dell'Information Security Manager?
- **A.** Approvare lo spegnimento immediato per ridurre i danni.
- **B.** Isolare il server dalla rete (containment) mantenendolo acceso per preservare le prove volatili in RAM secondo l'IRP.
- **C.** Formattare e reinstallare il server dal backup notturno il prima possibile.
- **D.** Contattare immediatamente la stampa per trasparenza verso i clienti.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Spegnere bruscamente distrugge la **memoria volatile (RAM)**, processi attivi e connessioni di rete fondamentali per l'analisi forense e la root cause. L'isolamento di rete contiene la minaccia preservando le evidenze.
> - **Perché i distrattori sono errati**: *A* e *C* distruggono le prove forensi e impediscono di capire la root cause (rischio reinfezione); *D* viola le regole di crisis communication (mai parlare ai media senza validazione, Legal e Senior Management).

---

### Domanda 19 *(Dominio 4 — Incident Management)*
Un analista CSIRT ha acquisito l'immagine forense di un disco coinvolto in una frode interna. Quale pratica è **PIÙ importante** per garantire che la prova sia ammissibile in un procedimento legale?
- **A.** Comprimere l'immagine con password e inviarla via email al manager.
- **B.** Calcolare l'hash crittografico (es. SHA-256) al momento dell'acquisizione e mantenere una Chain of Custody documentata e ininterrotta.
- **C.** Eseguire l'analisi direttamente sul disco originale per evitare errori di copia.
- **D.** Cancellare i log di sistema non pertinenti per rendere il file più leggibile al giudice.

> **Risposta Corretta: B**
> - **Perché B è corretta**: L'ammissibilità forense richiede di provare l'**integrità** (hash crittografico verificabile) e la **tracciabilità completa** del possesso della prova (*Chain of Custody*).
> - **Perché i distrattori sono errati**: *A* viola la catena di custodia e la sicurezza del trasporto; *C* altera l'evidenza originale (si lavora sempre su una copia bit-a-bit); *D* costituisce alterazione/manomissione di prove.

---

### Domanda 20 *(Dominio 4 — Incident Management & Mindset)*
A seguito di un grave incidente ransomware gestito e risolto con successo, qual è l'attività **PIÙ importante** nella fase di *Post-Incident Review (Lessons Learned)*?
- **A.** Individuare il dipendente colpevole del click iniziale per avviare sanzioni pubbliche.
- **B.** Analizzare la root cause, valutare l'efficacia della risposta e aggiornare IRP, controlli di sicurezza e Risk Register.
- **C.** Archiviare i ticket e chiudere definitivamente il caso senza ulteriori azioni.
- **D.** Sostituire immediatamente l'intero team CSIRT.

> **Risposta Corretta: B**
> - **Perché B è corretta**: Lo scopo del *Post-Incident Review* è il **miglioramento continuo** (blameless root cause analysis): aggiornare il Risk Register, correggere le lacune dei controlli e rafforzare l'IRP per prevenire recidive.
> - **Perché i distrattori sono errati**: *A* e *D* promuovono una cultura punitiva che scoraggia le segnalazioni future; *C* spreca l'opportunità di apprendimento organizzativo.
