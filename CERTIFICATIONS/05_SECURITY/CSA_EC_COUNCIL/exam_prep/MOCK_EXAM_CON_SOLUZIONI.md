# Mock Exam — CSA Certified SOC Analyst (312-39)

**Istruzioni:** 20 scenari realistici distribuiti sui 6 moduli ufficiali dell'esame **EC-Council CSA (312-39)**. Tempo consigliato: **35 minuti**. Passing score simulato: **70% (14/20)**.

---

### Domanda 1 (Modulo 01 — SOC Operations)
Un'azienda di medie dimensioni dispone di 2 analisti interni per il turno diurno ma necessita di monitoraggio 24/7 per requisiti normativi senza sostenere i costi di un intero team interno su turni. Quale modello SOC è il più appropriato?
- **A)** Dedicated In-House SOC
- **B)** Co-Managed (Hybrid) SOC
- **C)** Command SOC
- **D)** Virtual SOC senza copertura notturna

**Risposta Corretta:** **B**  
**Spiegazione:** Il modello **Co-Managed (Hybrid)** combina il team interno (contesto di business diurno) con un MSSP esterno per la copertura 24/7. *A* è troppo oneroso; *C* coordina più SOC multi-sede; *D* non garantisce la copertura 24/7 richiesta.

---

### Domanda 2 (Modulo 01 — Ruoli SOC)
Un analista SOC riceve un alert critico sul SIEM, verifica che non si tratti di un falso positivo, raccoglie i metadati iniziali dell'host e dell'utente, ma l'indagine richiede analisi forense approfondita e contenimento coordinato. A chi deve passare il ticket?
- **A)** Tier 1 Analyst
- **B)** Tier 2 Incident Responder
- **C)** CISO
- **D)** Amministratore di backup

**Risposta Corretta:** **B**  
**Spiegazione:** Il **Tier 2** gestisce indagini deep-dive, correlazione avanzata e contenimento. *A* è lo stesso livello di triage; *C* è un ruolo manageriale/esecutivo (escalation gerarchica, non operativa); *D* non conduce indagini di sicurezza.

---

### Domanda 3 (Modulo 01 — Metriche SOC)
Quale metrica misura il tempo medio che intercorre tra la generazione di un alert nel SIEM e la sua presa in carico iniziale da parte di un analista?
- **A)** MTTD
- **B)** MTTA
- **C)** MTTR
- **D)** Dwell Time

**Risposta Corretta:** **B**  
**Spiegazione:** **MTTA (Mean Time to Acknowledge)** misura il tempo di presa in carico. *A* misura il tempo fino alla rilevazione; *C* fino alla risoluzione/contenimento; *D* il tempo totale di permanenza dell'attaccante nell'ambiente.

---

### Domanda 4 (Modulo 02 — Attack Frameworks)
Il SOC Manager vuole verificare se le attuali regole SIEM coprono adeguatamente i comportamenti post-compromissione (es. persistenza e movimento laterale). Quale framework è più adatto per questa gap analysis?
- **A)** MITRE ATT&CK
- **B)** Cyber Kill Chain
- **C)** PCI-DSS
- **D)** NIST CSF

**Risposta Corretta:** **A**  
**Spiegazione:** **MITRE ATT&CK** offre una matrice dettagliata di tattiche e tecniche post-compromissione ideale per la mappatura delle detection. *B* è più lineare e orientata al perimetro iniziale; *C* e *D* sono framework di compliance/governance.

---

### Domanda 5 (Modulo 02 — IoC vs IoA)
Quale dei seguenti elementi rappresenta un **Indicator of Attack (IoA)** anziché un semplice Indicator of Compromise (IoC)?
- **A)** L'hash SHA-256 di un file binario malevolo
- **B)** Un indirizzo IP esterno presente in una blacklist
- **C)** Una sequenza comportamentale anomala di processi eseguiti su un endpoint in tempo reale
- **D)** Un dominio registrato da un gruppo noto

**Risposta Corretta:** **C**  
**Spiegazione:** Un **IoA** cattura l'intento e il comportamento in corso indipendentemente dagli artefatti statici. *A*, *B* e *D* sono classici **IoC** statici.

---

### Domanda 6 (Modulo 02 — Cyber Kill Chain)
Nella Cyber Kill Chain di Lockheed Martin, in quale fase l'attaccante stabilisce un canale bidirezionale persistente per impartire istruzioni all'host compromesso?
- **A)** Delivery
- **B)** Exploitation
- **C)** Command & Control (C2)
- **D)** Reconnaissance

**Risposta Corretta:** **C**  
**Spiegazione:** **Command & Control (C2)** è la fase dedicata al canale di controllo remoto. *A* consegna il payload; *B* sfrutta la vulnerabilità; *D* raccoglie informazioni preliminari.

---

### Domanda 7 (Modulo 03 — Concetti di Logging)
Perché la sincronizzazione tramite **NTP** in fuso orario **UTC** è un requisito fondamentale nell'architettura di logging di un SOC?
- **A)** Per ridurre la dimensione su disco dei file di log
- **B)** Per garantire una correlazione temporale accurata tra eventi provenienti da sorgenti distribuite
- **C)** Per cifrare i log durante il transito verso il SIEM
- **D)** Per impedire la cancellazione locale dei log

**Risposta Corretta:** **B**  
**Spiegazione:** Senza timestamp coerenti in UTC, ricostruire la sequenza di un incidente tra firewall, AD ed endpoint diventa inaffidabile. *A*, *C* e *D* riguardano compressione, cifratura e centralizzazione/integrità.

---

### Domanda 8 (Modulo 03 — Windows Logging)
Un analista SOC indaga su un sospetto attacco di password spraying contro un Domain Controller Windows. Quale coppia di eventi del registro **Security** è più rilevante per distinguere tentativi falliti da un accesso riuscito?
- **A)** `4625` (Logon Failure) e `4624` (Logon Success)
- **B)** `7045` e `4720`
- **C)** `4688` e `4697`
- **D)** `1102` e `4726`

**Risposta Corretta:** **A**  
**Spiegazione:** `4625` registra gli accessi falliti e `4624` quelli riusciti. *B* riguarda servizi e creazione account; *C* creazione processi e servizi; *D* pulizia log e cancellazione account.

---

### Domanda 9 (Modulo 03 — Linux Logging)
Su un server Linux Debian/Ubuntu, quale file contiene tipicamente gli eventi di autenticazione SSH e l'utilizzo di `sudo`?
- **A)** `/var/log/kern.log`
- **B)** `/var/log/auth.log`
- **C)** `/var/log/dmesg`
- **D)** `/var/log/boot.log`

**Risposta Corretta:** **B**  
**Spiegazione:** Su Debian/Ubuntu `/var/log/auth.log` (equivalente a `/var/log/secure` su RHEL) registra PAM, SSH e `sudo`. *A*, *C* e *D* riguardano kernel e fase di avvio.

---

### Domanda 10 (Modulo 03 — Network Telemetry)
Un alert IDS segnala una richiesta HTTP sospetta proveniente da una workstation interna verso un sito esterno. Quale sorgente di log fornisce il dettaglio completo di URL, User-Agent e codice di risposta HTTP?
- **A)** Switch Layer 2
- **B)** Web Proxy
- **C)** DHCP Server
- **D)** Active Directory

**Risposta Corretta:** **B**  
**Spiegazione:** Il **Web Proxy** opera a livello applicativo HTTP/HTTPS e registra URL, metodi, User-Agent e status code. *A*, *C* e *D* non ispezionano il traffico web applicativo.

---

### Domanda 11 (Modulo 04 — Pipeline SIEM)
Quale fase della pipeline SIEM trasforma campi eterogenei di vendor diversi (es. `src`, `sourceAddress`, `client_ip`) in un unico schema comune (es. `src_ip`)?
- **A)** Aggregation
- **B)** Parsing & Normalization
- **C)** Retention
- **D)** Archiving

**Risposta Corretta:** **B**  
**Spiegazione:** **Parsing & Normalization** estrae i campi e li mappa su uno schema comune (CEF/LEEF/ECS) per consentire correlazioni uniformi. *A* deduplica eventi simili; *C* e *D* riguardano conservazione storica.

---

### Domanda 12 (Modulo 04 — Raccolta Log SIEM)
Qual è il principale vantaggio della raccolta log **Agent-Based** rispetto a quella **Agentless** su server critici?
- **A)** Non richiede alcuna installazione o manutenzione sull'endpoint
- **B)** Offre buffering locale, cifratura nativa e filtraggio prima dell'invio al SIEM
- **C)** Elimina la necessità di normalizzazione nel SIEM
- **D)** Funziona solo su dispositivi di rete legacy

**Risposta Corretta:** **B**  
**Spiegazione:** Gli agenti gestiscono **buffering locale** (evitando perdite in caso di disconnessione temporanea), compressione e trasporto cifrato. *A* descrive l'agentless; *C* e *D* sono errati.

---

### Domanda 13 (Modulo 04 — Matrice di Confusione)
Un attaccante compromette un server web ed esfiltra dati, ma il SIEM non genera alcun alert. Come viene classificato questo esito?
- **A)** True Positive
- **B)** False Positive
- **C)** False Negative
- **D)** True Negative

**Risposta Corretta:** **C**  
**Spiegazione:** Un **False Negative (FN)** si verifica quando una minaccia reale non viene rilevata. *A* è rilevazione corretta; *B* è un falso allarme; *D* è attività benigna correttamente ignorata.

---

### Domanda 14 (Modulo 04 — SIEM Tuning)
Ogni notte alle 02:00 uno scanner di vulnerabilità autorizzato genera 500 alert di scansione porte nel SIEM, causando alert fatigue. Qual è l'azione di tuning più corretta?
- **A)** Disattivare completamente la regola di rilevazione port-scanning
- **B)** Creare un'eccezione mirata per l'IP verificato dello scanner limitata alla finestra di scansione autorizzata
- **C)** Bloccare lo scanner sul firewall aziendale
- **D)** Ignorare manualmente gli alert ogni mattina

**Risposta Corretta:** **B**  
**Spiegazione:** Un'esclusione **stretta e contestuale** (IP + finestra oraria/ruolo) elimina il rumore senza creare punti ciechi. *A* introduce False Negatives; *C* interrompe un processo di sicurezza legittimo; *D* non risolve l'alert fatigue.

---

### Domanda 15 (Modulo 05 — Tipi di Threat Intelligence)
Il CISO richiede un report trimestrale sui trend globali di attacco nel settore bancario per orientare gli investimenti del prossimo anno. Quale tipologia di CTI è richiesta?
- **A)** Technical Intelligence
- **B)** Strategic Intelligence
- **C)** Tactical Intelligence
- **D)** Operational Intelligence

**Risposta Corretta:** **B**  
**Spiegazione:** La **Strategic CTI** è orientata ai decisori esecutivi con orizzonte di lungo periodo. *A* fornisce IoC immediati; *C* descrive TTP; *D* riguarda campagne imminenti/attive.

---

### Domanda 16 (Modulo 05 — Pyramid of Pain)
Secondo la **Pyramid of Pain** di David Bianco, quale categoria di indicatori è più difficile (*Tough*) da modificare per un attaccante una volta rilevata dal SOC?
- **A)** Hash Values
- **B)** IP Addresses
- **C)** Domain Names
- **D)** TTPs (Tactics, Techniques, and Procedures)

**Risposta Corretta:** **D**  
**Spiegazione:** Le **TTP** si trovano al vertice della piramide perché richiedono all'attaccante di riprogettare metodi e strumenti. *A*, *B* e *C* si trovano nei livelli inferiori e sono facili da sostituire.

---

### Domanda 17 (Modulo 05 — Standard CTI)
Un team SOC vuole automatizzare lo scambio di indicatori strutturati tra la propria piattaforma MISP e il SIEM utilizzando gli standard OASIS. Quale abbinamento è corretto?
- **A)** STIX per il trasporto, TAXII per il formato dati
- **B)** STIX per descrivere strutturalmente la minaccia, TAXII per il trasporto su HTTPS
- **C)** CEF per il trasporto, Syslog per la tassonomia TTP
- **D)** TAXII per il calcolo degli hash, STIX per la cifratura TLS

**Risposta Corretta:** **B**  
**Spiegazione:** **STIX** definisce lo schema/formato JSON della minaccia; **TAXII** è il protocollo applicativo di trasporto su HTTPS. Le altre opzioni invertono o mescolano ruoli errati.

---

### Domanda 18 (Modulo 06 — Incident Response Containment)
Un analista conferma un sospetto malware attivo su una workstation aziendale critica e deve eseguire il contenimento iniziale preservando le evidenze volatili per l'analisi forense. Qual è l'azione migliore?
- **A)** Spegnere immediatamente il PC staccando il cavo di alimentazione
- **B)** Formattare subito il disco rigido
- **C)** Isolare l'host dalla rete tramite console EDR o VLAN di quarantena mantenendolo acceso
- **D)** Riavviare il sistema in modalità provvisoria

**Risposta Corretta:** **C**  
**Spiegazione:** L'**isolamento di rete** blocca propagazione e comunicazioni esterne preservando RAM e processi attivi. *A*, *B* e *D* distruggono le evidenze volatili (e *B* anche quelle persistenti).

---

### Domanda 19 (Modulo 06 — Order of Volatility)
Durante la raccolta forense su un sistema compromesso secondo RFC 3227 (*Order of Volatility*), quale artefatto va acquisito **per primo**?
- **A)** Backup offline su nastro
- **B)** Contenuto della memoria RAM e stato delle connessioni di rete attive
- **C)** Immagine completa del disco rigido
- **D)** Log archiviati sul SIEM remoto

**Risposta Corretta:** **B**  
**Spiegazione:** Si acquisiscono prima i dati più volatili (cache/RAM/connessioni di rete), che andrebbero persi allo spegnimento o col passare del tempo. *A*, *C* e *D* sono persistenti.

---

### Domanda 20 (Modulo 06 — Scenario di Escalation)
Un alert mostra una connessione in uscita consentita (`ALLOW`) da un database clienti verso un IP con alta confidenza CTI di esfiltrazione. Oltre all'escalation tecnica verso Tier 2/IR, quale ulteriore azione è richiesta dal processo SOC?
- **A)** Chiudere il ticket dopo aver aggiunto l'IP alla blacklist
- **B)** Avviare l'escalation gerarchica verso SOC Manager / CISO / Legal-DPO secondo il piano di gestione data breach
- **C)** Pubblicare l'IP sui social media per avvisare altre aziende
- **D)** Attendere la fine del mese per includerlo nel report KPI

**Risposta Corretta:** **B**  
**Spiegazione:** Un potenziale data breach su database clienti richiede sia **escalation tecnica** (Tier 2/IR) sia **escalation gerarchica** per obblighi normativi e di comunicazione aziendale. *A*, *C* e *D* violano i protocolli IR.
