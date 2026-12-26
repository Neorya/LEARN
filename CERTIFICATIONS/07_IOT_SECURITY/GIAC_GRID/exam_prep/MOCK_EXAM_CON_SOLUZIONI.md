# Mock Exam GIAC GRID — 20 Scenari Realistici con Soluzioni Commentate

Simulazione ad alta difficoltà allineata all'esame **GIAC GRID (SANS ICS515)**.  
**Tempo consigliato**: 35 minuti | **Soglia di superamento**: 14/20 (70%)

---

### Domanda 1 (Dominio 1 — Purdue Model & Safety)
Durante un audit in un impianto chimico, noti che la Engineering Workstation del Basic Process Control System (BPCS) può raggiungere via TCP il Safety Instrumented System (SIS), il cui selettore hardware è impostato su `REMOTE`. Qual è il rischio principale?
- A) Aumento della latenza nello Historian di Level 3.
- B) Compromissione dell'indipendenza del SIS con possibilità di modifica remota della logica di sicurezza.
- C) Impossibilità di eseguire backup dello SCADA Server.
- D) Perdita di confidenzialità dei report ERP in Level 4.

**Risposta Corretta**: **B**  
**Spiegazione**: Il SIS deve restare indipendente dal BPCS e con selettore fisico in `RUN` durante la produzione normale; la modalità `REMOTE` combinata con raggiungibilità di rete espone le protezioni fisiche a modifiche remote (come nel caso TRITON). A, C e D riguardano aspetti secondari non legati alla sicurezza funzionale.

---

### Domanda 2 (Dominio 1 — Architettura IDMZ)
Un team IT richiede di aprire una regola firewall diretta dalla rete Corporate (Level 4) allo Historian primario in Level 3 per alimentare una dashboard BI. Qual è l'architettura più sicura secondo il Purdue Model?
- A) Consentire il traffico HTTPS diretto da Level 4 a Level 3 con autenticazione NTLM.
- B) Posizionare un Historian Mirror in Level 3.5 (IDMZ) alimentato dal Level 3 (preferibilmente via Data Diode) e far interrogare il Mirror dal Level 4.
- C) Spostare lo Historian primario in Level 5.
- D) Disabilitare il firewall IDMZ per evitare colli di bottiglia.

**Risposta Corretta**: **B**  
**Spiegazione**: Nell'architettura Purdue nessuna connessione dovrebbe attraversare direttamente l'IDMZ da Level 4 a Level 3; un broker/mirror in Level 3.5 (o un Data Diode unidirezionale) preserva l'isolamento OT. A, C e D violano la segmentazione IT/OT.

---

### Domanda 3 (Dominio 1 — IT vs OT)
Un analista SOC appena trasferito dall'IT propone di eseguire una scansione attiva completa con `nmap -A` sulla subnet di Level 1 per aggiornare l'inventario dei PLC. Come devi rispondere?
- A) Approvare la scansione nelle ore notturne.
- B) Approvare solo se si usa `nmap -sS`.
- C) Rifiutare la scansione attiva e usare raccolta passiva (NSM su SPAN/TAP, tabelle ARP degli switch e configurazioni esistenti).
- D) Riavviare prima i PLC e poi scansionarli.

**Risposta Corretta**: **C**  
**Spiegazione**: Gli stack TCP/IP dei PLC legacy possono andare in fault o bloccarsi sotto scansioni attive, causando rischi di Safety e fermo impianto. La discovery in Level 1 deve essere passiva. A, B e D espongono il processo a interruzioni.

---

### Domanda 4 (Dominio 2 — ICS Cyber Kill Chain)
Un'azienda manifatturiera subisce un incidente ransomware sui server di fatturazione in Level 4 e decide precauzionalmente di fermare le linee produttive, sebbene nessun dispositivo OT sia stato raggiunto. Quale stadio dell'ICS Cyber Kill Chain è stato raggiunto dall'avversario?
- A) Stage 2 — Execute ICS Attack.
- B) Stage 2 — Develop & Test.
- C) Stage 1 (IT Intrusion) — lo Stage 2 non è stato raggiunto.
- D) Entrambi gli stadi perché la produzione si è fermata.

**Risposta Corretta**: **C**  
**Spiegazione**: Lo Stage 2 implica sviluppo, consegna ed esecuzione di una capacità mirata contro i sistemi di controllo OT. Un fermo precauzionale causato da un incidente IT resta confinato allo Stage 1. A, B e D confondono la conseguenza gestionale con la capacità ICS dell'avversario.

---

### Domanda 5 (Dominio 2 — Casi Storici ICS)
Quale incidente storico ha dimostrato per la prima volta un framework modulare capace di comunicare nativamente con protocolli di sottostazione elettrica (IEC 104, IEC 61850, DNP3, OPC DA) senza dover manipolare manualmente l'HMI?
- A) Stuxnet (2010)
- B) Ukraine 2015
- C) Industroyer / CrashOverride (2016)
- D) TRITON / TRISIS (2017)

**Risposta Corretta**: **C**  
**Spiegazione**: Industroyer (2016) automatizzò l'interazione nativa con i protocolli di sottostazione elettrica. Stuxnet mirava a PLC di centrifughe, Ukraine 2015 abusò di accessi remoti su HMI, mentre TRITON colpì un SIS petrolchimico.

---

### Domanda 6 (Dominio 2 — Casi Storici ICS)
Qual è la caratteristica che rende **Pipedream / INCONTROLLER (2022)** particolarmente rilevante per i difensori OT di settori diversi?
- A) Colpisce esclusivamente centrali nucleari air-gapped.
- B) È un toolkit modulare riutilizzabile progettato per interagire con protocolli e controller industriali diffusi trasversalmente (es. Modbus, OPC UA, CODESYS).
- C) Sfrutta unicamente phishing verso utenti consumer.
- D) Opera solo a Level 5 senza interazione con Level 1–2.

**Risposta Corretta**: **B**  
**Spiegazione**: A differenza di capacità costruite per un singolo impianto, Pipedream è modulare e applicabile a più settori industriali, rendendo essenziale la difesa comportamentale sui protocolli OT. A, C e D sono errati.

---

### Domanda 7 (Dominio 2 — Threat Intelligence)
Quale tipo di Threat Intelligence offre il massimo valore difensivo a lungo termine per un team GIAC GRID?
- A) Solo liste di indirizzi IP e hash SHA-256 aggiornati ogni ora.
- B) Comprensione delle capacità di Stage 2, dei protocolli presi di mira e delle relazioni con i propri *Crown Jewels* di impianto.
- C) Nomi commerciali di gruppi di minaccia senza contesto tecnico.
- D) Scansioni esterne Shodan della rete aziendale IT.

**Risposta Corretta**: **B**  
**Spiegazione**: IP e hash cambiano rapidamente; comprendere comportamenti, protocolli bersaglio e architetture vulnerabili consente di costruire controlli durevoli e ipotesi di hunting efficaci. A, C e D offrono valore tattico limitato o nullo in OT.

---

### Domanda 8 (Dominio 3 — SPAN vs TAP)
È in corso un sospetto incidente attivo in Level 2 e devi iniziare immediatamente a catturare traffico verso i PLC senza interrompere i collegamenti di rete in produzione. Quale soluzione scegli?
- A) Scollegare il cavo in fibra del PLC per inserire un TAP hardware in linea.
- B) Configurare una porta SPAN (Port Mirroring) sullo switch gestito OT verso un sensore NSM passivo.
- C) Installare un proxy inline con TLS termination davanti al PLC.
- D) Abilitare il debug verbose direttamente sul PLC.

**Risposta Corretta**: **B**  
**Spiegazione**: La porta SPAN si attiva senza interrompere il collegamento fisico; un TAP hardware è ideale ma richiede una breve disconnessione da pianificare in finestra di manutenzione. C e D introducono rischi operativi diretti.

---

### Domanda 9 (Dominio 3 — Modbus/TCP)
Analizzando un PCAP di Level 2 vedi pacchetti Modbus/TCP (porta 502) con `Function Code 06` e `Function Code 16` inviati da una workstation di Level 3 non censita come SCADA Master né EWS. Cosa indicano questi codici?
- A) Letture periodiche di stato dei sensori (Holding Registers).
- B) Operazioni di scrittura su singolo registro (`FC 06`) e registri multipli (`FC 16`), potenzialmente in grado di alterare setpoint del processo.
- C) Messaggi di keep-alive TCP standard.
- D) Richieste di autenticazione Modbus-SA.

**Risposta Corretta**: **B**  
**Spiegazione**: In Modbus/TCP, `FC 03/04` sono letture, mentre `FC 05/06/15/16` sono scritture su coil o registri. Una scrittura da sorgente non autorizzata è un segnale NSM ad altissima priorità. A, C e D sono tecnicamente errati (Modbus/TCP non ha autenticazione nativa).

---

### Domanda 10 (Dominio 3 — DNP3)
In una sottostazione elettrica che utilizza DNP3 (porta TCP 20000), perché un analista NSM monitora con particolare attenzione il `Function Code 05 (Direct Operate)` e il `Function Code 13 (Cold Restart)`?
- A) Perché servono solo per sincronizzare l'orologio NTP.
- B) Perché `Direct Operate` esegue comandi senza la fase di conferma `Select-Before-Operate`, e `Cold Restart` riavvia l'outstation potendo causare perdita di visibilità o controllo.
- C) Perché sono codici riservati esclusivamente al protocollo Siemens S7.
- D) Perché indicano normale traffico HTTPS incapsulato.

**Risposta Corretta**: **B**  
**Spiegazione**: In DNP3, il flusso sicuro per azioni critiche è `Select` (`FC 03`) seguito da `Operate` (`FC 04`); `Direct Operate` bypassa la conferma e `Cold Restart` forza il riavvio del dispositivo remoto. A, C e D sono falsi.

---

### Domanda 11 (Dominio 3 — Protocolli e Porte)
Quale associazione protocollo industriale / porta TCP di default è **corretta**?
- A) IEC 60870-5-104 → TCP 502
- B) Siemens S7comm → TCP 102
- C) Modbus/TCP → TCP 2404
- D) EtherNet/IP (Explicit) → TCP 20000

**Risposta Corretta**: **B**  
**Spiegazione**: Siemens S7comm usa ISO-TSAP su TCP `102`. Gli altri abbinamenti sono invertiti: Modbus/TCP è `502`, IEC 104 è `2404`, DNP3 è `20000`, EtherNet/IP Explicit è `44818`.

---

### Domanda 12 (Dominio 3 — Strumenti NSM)
Perché **Zeek** è ampiamente utilizzato insieme a **Suricata** nei sensori NSM di ambienti ICS?
- A) Perché Zeek blocca inline automaticamente i pacchetti Modbus anomali.
- B) Perché Zeek produce log strutturati dei metadati di protocollo (es. `conn.log`, `modbus.log`, `dnp3.log`) eccellenti per baseline e threat hunting, completando gli alert basati su firme/policy di Suricata.
- C) Perché Zeek sostituisce lo Historian di impianto.
- D) Perché Suricata non supporta il protocollo TCP.

**Risposta Corretta**: **B**  
**Spiegazione**: Zeek eccelle nella visibilità strutturata e nell'analisi storica/hunting, mentre Suricata fornisce alerting immediato basato su regole. A, C e D descrivono funzionalità inesistenti o errate.

---

### Domanda 13 (Dominio 4 — Sliding Scale of Cyber Security)
Secondo la **Sliding Scale of Cyber Security** (SANS), cosa rappresenta correttamente l'**Active Defense**?
- A) Contrattaccare i server C2 esterni dell'avversario.
- B) Analisti umani che monitorano, cercano minacce (hunting), rispondono agli incidenti e modificano l'ambiente difensivo sulla base di ciò che imparano.
- C) Acquistare un firewall perimetrale senza mai esaminarne i log.
- D) Disconnettere permanentemente l'impianto dalla rete elettrica.

**Risposta Corretta**: **B**  
**Spiegazione**: Active Defense è il lavoro continuo dei difensori all'interno del proprio perimetro (NSM, hunting, IR). Il contrattacco rientra in *Offense* (fuori scope aziendale); il firewall non monitorato è *Passive Defense*.

---

### Domanda 14 (Dominio 4 — Terminologia PLC critica)
Un ingegnere ti chiede di verificare la logica attualmente presente su un PLC sospetto confrontandola con il Golden Backup offline. Quale operazione deve essere eseguita dal software di programmazione sulla EWS pulita?
- A) **Download** dal PC al PLC.
- B) **Upload** dal PLC al PC.
- C) **Cold Restart** seguito da formattazione memoria.
- D) **Factory Reset** della CPU del PLC.

**Risposta Corretta**: **B**  
**Spiegazione**: In automazione industriale, **Upload** significa leggere la logica *dal* PLC *verso* la workstation (operazione di lettura/acquisizione), mentre **Download** sovrascrive il PLC. A, C e D altererebbero o distruggerebbero evidenze e produzione.

---

### Domanda 15 (Dominio 4 — Raccolta Artefatti HMI/EWS)
Devi effettuare il triage live di una HMI Windows di Level 2 che mostra comunicazioni anomale verso l'IDMZ, ma l'impianto è in piena produzione e l'HMI è unica (non ridondata). Qual è l'approccio corretto?
- A) Spegnere subito l'HMI e rimuovere il disco per creare un'immagine forense completa.
- B) Coordinarsi con l'Operations Manager, verificare l'operatività locale sicura ed eseguire una raccolta volatile leggera (connessioni, processi, log) minimizzando l'impatto su CPU/I/O.
- C) Eseguire un aggiornamento completo di Windows Update e riavviare.
- D) Ignorare l'anomalia fino alla manutenzione annuale.

**Risposta Corretta**: **B**  
**Spiegazione**: In OT la continuità operativa e la coordinazione con Operations sono prioritarie. Una raccolta triage leggera e non invasiva acquisisce le evidenze senza accecare l'operatore. A e C causano perdita di visibilità immediata; D lascia attiva una potenziale compromissione.

---

### Domanda 16 (Dominio 4 — Threat Hunting & MoC)
Durante una sessione di hunting sui log Zeek noti una nuova sessione `S7comm` dalla EWS verso un PLC alle 03:00 di notte. Qual è il primo passo operativo più appropriato?
- A) Spegnere immediatamente il PLC.
- B) Correlare l'evento con il registro di **Management of Change (MoC)** e contattare l'ingegnere di impianto per verificare se era pianificata una manutenzione.
- C) Reinstallare il sistema operativo della EWS senza raccogliere log.
- D) Pubblicare il PCAP su un forum pubblico per chiedere parere.

**Risposta Corretta**: **B**  
**Spiegazione**: Molte attività anomale in OT derivano da manutenzioni legittime o interventi di emergenza; la verifica MoC con Operations evita falsi allarmi distruttivi prima di escalare a IR. A, C e D sono errori operativi gravi.

---

### Domanda 17 (Dominio 5 — Collection Management Framework)
Qual è lo scopo principale del **Collection Management Framework (CMF)** in un programma di difesa ICS?
- A) Sostituire i firewall industriali tra Level 3 e Level 2.
- B) Mappare sistematicamente quali sorgenti di dati esistono in impianto, cosa raccolgono, per quanto tempo e come vi si accede durante un incidente, evidenziando i gap di visibilità.
- C) Cifrare automaticamente il traffico Modbus/TCP.
- D) Eseguire penetration test automatici sui PLC.

**Risposta Corretta**: **B**  
**Spiegazione**: Il CMF è una matrice operativa di pianificazione che collega requisiti di visibilità, asset e sorgenti log/NSM prima che accada un incidente. A, C e D non descrivono il CMF.

---

### Domanda 18 (Dominio 5 — Containment Sicuro)
Un incidente ransomware si sta diffondendo nella rete Enterprise (Level 4) e i log del firewall IDMZ mostrano tentativi di accesso verso Level 3. L'impianto può operare temporaneamente in autonomia locale (*islanded*). Qual è l'azione di contenimento prioritaria?
- A) Avviare uno shutdown di emergenza delle turbine in Level 0.
- B) Isolare il perimetro IT/OT al livello 3.5 (IDMZ) bloccando le connessioni da Level 4 verso Level 3 e monitorare passivamente la rete OT.
- C) Formattare lo Historian primario in Level 3.
- D) Scollegare i cavi tra Level 1 e Level 0.

**Risposta Corretta**: **B**  
**Spiegazione**: Tagliare il ponte IT/OT all'IDMZ contiene la propagazione dello Stage 1 senza impattare la sicurezza fisica o la continuità del processo. A, C e D causano danni operativi non necessari.

---

### Domanda 19 (Dominio 5 — Malware Analysis OT)
Trovi un binario sconosciuto su una Engineering Workstation e vuoi verificarne la natura. Perché **non** devi caricarlo immediatamente su un servizio pubblico online di analisi file?
- A) Perché i servizi online non supportano file più piccoli di 10 MB.
- B) Perché il file potrebbe contenere informazioni proprietarie, nomi di impianto o configurazioni ICS sensibili, oltre a poter avvisare l'avversario che la sua attività è stata scoperta.
- C) Perché l'upload richiede privilegi di amministratore sul PLC.
- D) Perché gli hash SHA-256 non funzionano sui file OT.

**Risposta Corretta**: **B**  
**Spiegazione**: Il triage iniziale va eseguito su una workstation offline isolata per proteggere segreti industriali/configurazioni di impianto e mantenere la sicurezza operativa (OPSEC) dell'indagine. A, C e D sono falsi.

---

### Domanda 20 (Dominio 5 — Recovery Sicuro)
Dopo aver eradicato una compromissione che ha interessato sia la Engineering Workstation sia un PLC, qual è l'ordine corretto per il ripristino sicuro?
- A) Eseguire prima il Download della logica sul PLC usando la EWS compromessa, poi formattare la EWS.
- B) Ricostruire e validare prima la EWS da immagine pulita, verificare l'integrità (hash) del firmware e del Golden Backup offline del progetto, eseguire il Download controllato sul PLC con Operations e riportare il selettore fisico in `RUN`.
- C) Riavviare semplicemente il PLC e ripristinare subito l'accesso RDP da Internet.
- D) Lasciare il selettore del PLC in `PROGRAM` per facilitare future modifiche.

**Risposta Corretta**: **B**  
**Spiegazione**: Usare una EWS compromessa per ripristinare un PLC reintrodurrebbe la minaccia; occorre ricostruire prima l'ambiente di gestione, validare i backup offline e ripristinare il selettore in `RUN` sotto monitoraggio NSM. A, C e D lasciano l'impianto esposto o re-infettato.
