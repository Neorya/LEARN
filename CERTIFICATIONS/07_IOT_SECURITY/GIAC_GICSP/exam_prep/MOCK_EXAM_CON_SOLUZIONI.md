# GIAC GICSP — Mock Exam Completo (20 Domande ad Alta Difficoltà con Soluzioni)

Simulazione realistica allineata allo stile dell'esame ufficiale **GIAC GICSP (SANS ICS410)**.
- **Tempo consigliato**: 35 minuti (modalità open-book con il tuo indice).
- **Soglia di superamento**: almeno **15/20** (75%, leggermente superiore al 71% ufficiale per margine di sicurezza).

---

## Domande

### Domanda 1 — Priorità di Sicurezza in OT (Dominio 01)
Un impianto chimico subisce un'anomalia su un server SCADA di Livello 3. Il team IT Security chiede di cifrare immediatamente tutte le comunicazioni verso i PLC e di riavviare il server per applicare una patch critica. Il Responsabile di Impianto si oppone. Qual è la gerarchia corretta delle priorità in ambiente ICS/OT?
- **A.** Confidentiality > Integrity > Availability > Safety
- **B.** Availability > Confidentiality > Safety > Integrity
- **C.** Safety > Availability > Integrity > Confidentiality
- **D.** Integrity > Confidentiality > Safety > Availability

---

### Domanda 2 — Indipendenza del SIS (Dominio 01)
Durante la progettazione di una nuova linea di processo, un system integrator propone di gestire sia il controllo normale (BPCS) sia il Safety Instrumented System (SIS) dalla stessa Engineering Workstation (EWS) connessa alla rete di Livello 3 per risparmiare licenze. Qual è la valutazione corretta secondo IEC 62443 e IEC 61511?
- **A.** Accettabile se la EWS usa un antivirus aggiornato quotidianamente.
- **B.** Non accettabile: il SIS deve essere fisicamente e logicamente separato dal BPCS per preservare l'indipendenza della sicurezza funzionale.
- **C.** Accettabile purché si utilizzi VLAN tagging 802.1Q sullo stesso switch non gestito.
- **D.** Accettabile se il SIS comunica tramite Modbus TCP su porta 502.

---

### Domanda 3 — IEC 62443 Security Levels (Dominio 01)
Un'analisi del rischio IEC 62443-3-2 stabilisce che una zona di controllo deve resistere ad attacchi intenzionali condotti da avversari con **risorse moderate, motivazione moderata e competenze specifiche sui protocolli ICS**. Quale Target Security Level (SL-T) corrisponde a questo profilo?
- **A.** SL 1
- **B.** SL 2
- **C.** SL 3
- **D.** SL 4

---

### Domanda 4 — NERC CIP Perimetri (Dominio 01)
Nel framework normativo NERC CIP applicato al Bulk Electric System (BES), come viene definito il confine logico che racchiude i BES Cyber Systems e attraverso il quale ogni connessione esterna deve transitare tramite un Electronic Access Point (EAP)?
- **A.** Physical Security Perimeter (PSP)
- **B.** Electronic Security Perimeter (ESP)
- **C.** Industrial Demilitarized Zone (IDMZ)
- **D.** Safety Integrity Boundary (SIB)

---

### Domanda 5 — DCS vs SCADA (Dominio 01)
Un operatore deve monitorare e supervisionare 180 stazioni di pompaggio idriche distribuite lungo 400 km di condotte con collegamenti radio e cellulari a bassa banda. Quale architettura è progettata specificamente per questo scenario?
- **A.** DCS (Distributed Control System)
- **B.** SCADA (Supervisory Control and Data Acquisition) con RTU remoti
- **C.** Bus PROFINET IRT isocrono
- **D.** PLC singolo stand-alone senza telemetria

---

### Domanda 6 — Comunicazioni Seriali RS-232 vs RS-485 (Dominio 02)
Devi collegare 12 sensori/RTU su un singolo bus seriale lungo 600 metri in un ambiente industriale con forti interferenze elettromagnetiche (EMI). Quale standard seriale è adatto?
- **A.** RS-232, perché supporta topologia multi-drop fino a 1.200 metri.
- **B.** RS-485, perché utilizza segnalazione differenziale ad alta immunità EMI e topologia multi-drop fino a ~1.200 metri.
- **C.** RS-232 con cavo non schermato, per ridurre la capacità parassita.
- **D.** Ethernet 1000BASE-T su rame Cat5e senza ripetitori.

---

### Domanda 7 — Analisi Pacchetto Modbus TCP (Scenario PBQ — Dominio 02)
Un sensore IDS passivo cattura il seguente output `tshark` su porta TCP/502:
```text
src=10.20.3.45  dst=10.20.1.12  proto_id=0x0000  unit_id=1  func_code=16 (0x10)
```
Sapendo che `10.20.3.45` è un server di reporting in sola lettura e `10.20.1.12` è un PLC di linea, cosa indica esattamente questo pacchetto?
- **A.** Una normale lettura di Holding Registers (`Read Holding Registers`).
- **B.** Una richiesta diagnostica innocua (`Diagnostics`).
- **C.** Un tentativo non autorizzato di **scrittura multipla di Holding Registers** (`Write Multiple Registers`, FC 16) verso il PLC.
- **D.** Un handshake TLS di Modbus/TCP Security.

---

### Domanda 8 — DNP3 Select-Before-Operate (Dominio 02)
In una sottostazione elettrica che utilizza DNP3 su TCP/20000, perché gli ingegneri configurano l'apertura di un interruttore di alta tensione in modalità **Select-Before-Operate (SBO)** anziché *Direct Operate*?
- **A.** Per cifrare il payload con AES-256.
- **B.** Per richiedere una sequenza di conferma in due fasi (Select -> conferma -> Operate), riducendo il rischio di azionamenti accidentali dovuti a errori o disturbi.
- **C.** Per eliminare la necessità di sincronizzazione temporale tra Master e Outstation.
- **D.** Per sostituire la segmentazione di rete e i firewall.

---

### Domanda 9 — OPC Classic vs OPC-UA (Dominio 02)
Un team di sicurezza vuole sostituire OPC Classic (OPC DA) con OPC-UA per trasferire dati tra Livello 3 e IDMZ. Qual è il principale vantaggio di sicurezza e networking di OPC-UA rispetto a OPC Classic?
- **A.** OPC-UA non usa TCP/IP ma solo seriale RS-485.
- **B.** OPC-UA elimina la dipendenza da Microsoft DCOM e dalle porte dinamiche RPC, usando una singola porta TCP (default 4840) con supporto nativo a certificati X.509 e SignAndEncrypt.
- **C.** OPC-UA impedisce fisicamente qualsiasi flusso di ritorno come un Data Diode.
- **D.** OPC-UA funziona esclusivamente su sistemi Windows XP/7.

---

### Domanda 10 — Architettura Data Diode (Dominio 02)
Una centrale elettrica deve inviare i log Syslog e i dati dell'Historian dal Livello 3 al SIEM aziendale (Livello 4) garantendo **fisicamente** che nessun pacchetto possa mai tornare dal Livello 4 al Livello 3. Quale soluzione soddisfa questo requisito?
- **A.** Un firewall stateful configurato con regole `ALLOW OT -> IT`.
- **B.** Un Data Diode hardware (Unidirectional Security Gateway) con coppie di proxy applicativi TX/RX su lato OT e lato IT.
- **C.** Una VLAN dedicata sullo stesso switch core aziendale.
- **D.** Un tunnel VPN IPSec bidirezionale.

---

### Domanda 11 — Monitoraggio Passivo vs IPS Inline (Dominio 02)
Il SOC aziendale propone di installare un IPS configurato in modalità **inline blocking** direttamente tra i server HMI (Livello 2) e i PLC (Livello 1) per bloccare automaticamente traffico anomalo. Qual è il rischio principale di questa architettura?
- **A.** L'IPS non è in grado di leggere pacchetti Ethernet standard.
- **B.** Un falso positivo o un guasto dell'IPS inline può bloccare comandi legittimi di controllo o arresto, causando un fermo impianto (trip) o condizioni non sicure.
- **C.** L'IPS aumenta la sicurezza fisica ma riduce la capacità di storage dell'Historian.
- **D.** Nessun rischio: l'IPS inline è sempre la prima scelta tra Livello 1 e Livello 2.

---

### Domanda 12 — Selettore a Chiave PLC (Dominio 03)
Durante un audit in stabilimento, noti che tutti i PLC critici di una linea chimica hanno il selettore fisico a chiave inserito e impostato sulla posizione **REM (Remote)**. Qual è la raccomandazione corretta?
- **A.** Lasciarli in `REM` per facilitare l'aggiornamento automatico quotidiano del firmware.
- **B.** Commutare il selettore in posizione `PROG` durante la produzione normale.
- **C.** Commutare il selettore in posizione **RUN** (e rimuovere fisicamente la chiave custodendola in modo controllato) in esercizio normale, passando a `REM`/`PROG` solo durante finestre di manutenzione approvate.
- **D.** Rimuovere il selettore e ponticellare il circuito in `REM`.

---

### Domanda 13 — Application Allowlisting in OT (Dominio 03)
Perché l'**Application Allowlisting** (es. AppLocker, WDAC, fapolicyd) è spesso preferito rispetto all'antivirus tradizionale basato su firme sugli HMI e sulle EWS?
- **A.** Perché gli endpoint OT hanno un set di software stabile e statico; l'allowlisting blocca eseguibili sconosciuti/zero-day con minimo overhead e senza richiedere aggiornamenti quotidiani delle firme.
- **B.** Perché l'allowlisting patcha automaticamente le vulnerabilità del kernel OS.
- **C.** Perché l'allowlisting non richiede mai una fase iniziale di Audit-Only.
- **D.** Perché sostituisce completamente la segmentazione di rete.

---

### Domanda 14 — Patch Management OT e Controlli Compensativi (Dominio 03)
Viene pubblicata una vulnerabilità critica (CVSS 9.8) su un HMI Windows legacy in produzione. Il vendor ICS non ha ancora certificato la patch e il prossimo fermo impianto programmato (turnaround) è tra 4 mesi. Qual è la procedura corretta?
- **A.** Installare immediatamente la patch Microsoft senza attendere il vendor.
- **B.** Spegnere l'HMI e lasciare gli operatori senza visibilità per 4 mesi.
- **C.** Implementare **controlli compensativi** immediati (restrizione ACL/segmentazione, blocco porte non necessarie, allowlisting, monitoraggio passivo mirato), testare la patch in staging non appena approvata dal vendor e applicarla nella finestra di manutenzione.
- **D.** Non fare nulla perché la rete OT è isolata da Internet.

---

### Domanda 15 — Wireless Industriale e Sicurezza (Dominio 04)
Devi implementare una rete di sensori wireless a bassissimo consumo per monitorare la temperatura di serbatoi distribuiti su un'area industriale di 5 km utilizzando **LoRaWAN**. Quale modalità di attivazione dovresti scegliere per evitare chiavi di sessione statiche hardcodate nei dispositivi?
- **A.** ABP (Activation By Personalization)
- **B.** OTAA (Over-The-Air Activation)
- **C.** WEP Open System
- **D.** WPA2-PSK con chiave condivisa unica

---

### Domanda 16 — Architettura Remote Access Vendor (Dominio 04)
Un fornitore esterno (OEM) chiede accesso remoto per diagnosticare un guasto su un PLC di Livello 1 e propone di installare un proprio router 4G cellulare direttamente nel quadro PLC. Qual è la risposta corretta?
- **A.** Approvare, perché un router 4G bypassa la rete IT riducendo la latenza.
- **B.** Rifiutare: il router 4G crea una backdoor non gestita (bypass della IDMZ). L'accesso remoto deve transitare tramite VPN con MFA verso un Jump Host/PAM nella IDMZ (Livello 3.5), con account time-boxed (Just-In-Time), session recording e supervisione locale.
- **C.** Approvare solo se il router 4G usa NAT.
- **D.** Approvare purché il fornitore usi TeamViewer direttamente sull'HMI.

---

### Domanda 17 — Sicurezza Fisica in Siti Remoti (Dominio 04)
Quale combinazione di controlli fisici è più efficace per proteggere una stazione RTU non presidiata lungo una pipeline?
- **A.** Lasciare l'armadio aperto per favorire la ventilazione e disattivare tutti gli allarmi.
- **B.** Armadio chiuso con chiavi univoche, sensore di apertura porta (door contact switch) allarmato verso lo SCADA, porte Ethernet/USB fisicamente bloccate e disabilitate sullo switch.
- **C.** Solo un cartello di divieto d'accesso sul cancello esterno.
- **D.** Utilizzare la stessa chiave universale di fabbrica per tutti gli armadi della pipeline.

---

### Domanda 18 — Risk Assessment Cyber-Fisico (Dominio 05)
Qual è il principale valore aggiunto di un **Cyber-PHA / Consequence-Driven Engineering** rispetto a un risk assessment IT tradizionale in un impianto industriale?
- **A.** Calcola esclusivamente il costo delle licenze software.
- **B.** Parte dalle conseguenze fisiche catastrofiche (es. sovrappressione, rilascio tossico), identifica quali manipolazioni cyber possono innescarle e verifica l'esistenza di barriere indipendenti (SIS e barriere fisiche meccaniche non connesse in rete).
- **C.** Sostituisce la necessità di eseguire backup offline.
- **D.** Elimina completamente tutte le vulnerabilità software dai PLC.

---

### Domanda 19 — Strategia di Backup ICS (Dominio 05)
Un attacco ransomware cifra i server Windows di Livello 3 e il NAS di backup collegato in rete (SMB) sulla stessa subnet. Come avrebbe dovuto essere progettata la strategia di backup per garantire il ripristino dei progetti PLC e degli HMI?
- **A.** Eseguire backup giornalieri sullo stesso disco locale dell'EWS.
- **B.** Adottare la regola 3-2-1-1 includendo almeno una copia **offline / air-gapped (immutabile)** dei progetti sorgenti PLC, immagini HMI e configurazioni di rete, con verifica periodica dell'integrità (`sha256sum`) e test di ripristino.
- **C.** Salvare i backup su una cartella condivisa aperta sul server Active Directory aziendale (Livello 4).
- **D.** Affidarsi solo all'upload del binario compilato dal PLC al momento dell'incidente.

---

### Domanda 20 — Incident Response OT: Contenimento Ransomware IT (Scenario PBQ — Dominio 05)
Il SOC IT rileva un'infezione ransomware in rapida diffusione sui PC e server aziendali di **Livello 4 (Enterprise IT)**. Al momento non ci sono indicatori di compromissione nella rete OT (Livello 3 e inferiori). Qual è l'azione di contenimento immediata più appropriata per proteggere l'impianto?
- **A.** Spegnere immediatamente tutti i PLC di Livello 1 staccando l'alimentazione elettrica.
- **B.** Avviare una scansione attiva aggressiva (`nmap -A`) su tutti i PLC per verificare se sono infetti.
- **C.** Attivare il contenimento a livello di **IDMZ (Livello 3.5)** disconnettendo i flussi tra Livello 4 e Livello 3 (passaggio dell'impianto in **Island Mode**), coordinandosi con il Plant Manager e verificando i log di Livello 3/3.5.
- **D.** Collegare una chiavetta USB da un PC IT di Livello 4 all'Historian di Livello 3 per copiare i log.

---

## Soluzioni e Spiegazioni Dettagliate

| # | Risposta | Spiegazione Completa |
| :-: | :-: | :--- |
| **1** | **C** | In OT la priorità è **Safety > Availability > Integrity > Confidentiality**. La sicurezza delle persone e del processo fisico supera ogni altra esigenza; riavvii o cifrature non testate possono causare incidenti. A, B e D antepongono CIA o disponibilità alla Safety. |
| **2** | **B** | Il **SIS** deve essere fisicamente e logicamente separato dal **BPCS** (IEC 61511 / IEC 62443) affinché una compromissione o un guasto comune sul controllo normale non disabiliti la protezione di sicurezza. A, C e D violano l'indipendenza. |
| **3** | **C** | In IEC 62443: **SL 1** = errore accidentale; **SL 2** = mezzi semplici/competenze generiche; **SL 3** = mezzi sofisticati, risorse moderate e **competenze specifiche ICS**; **SL 4** = risorse estese (nation-state). |
| **4** | **B** | In NERC CIP (CIP-005), l'**ESP (Electronic Security Perimeter)** è il confine logico dei BES Cyber Systems, con accessi controllati tramite EAP. Il PSP (A) è il perimetro *fisico*; IDMZ (C) è il termine Purdue; SIB (D) è un distrattore. |
| **5** | **B** | **SCADA** è progettato per supervisione geograficamente distribuita con collegamenti WAN/radio/cellulari e RTU remoti. Il DCS (A) è tipico di singoli siti continui ad alta densità di loop locali; PROFINET IRT (C) è solo LAN locale sub-ms. |
| **6** | **B** | **RS-485** supporta topologia multi-drop (fino a 32 dispositivi base), copre fino a ~1.200 m e usa segnalazione differenziale resistente a EMI. RS-232 (A, C) è point-to-point (~15 m); Ethernet rame (D) ha limite 100 m. |
| **7** | **C** | In Modbus TCP, **FC 16 (`0x10`)** è `Write Multiple Registers`. Vedere un server di reporting read-only inviare FC 16 a un PLC è un chiaro indicatore di anomalia/compromissione. FC 03 è lettura (A), FC 08 è diagnostica (B), TLS usa porta 802 (D). |
| **8** | **B** | **Select-Before-Operate (SBO)** richiede due passaggi distinti (`Select` + `Operate`) per prevenire azionamenti involontari su comandi critici. Non cifra il traffico (A), non elimina la time sync (C) e non sostituisce i firewall (D). |
| **9** | **B** | **OPC-UA** supera i limiti storici di OPC Classic (DCOM/porte dinamiche RPC/solo Windows), operando su una singola porta TCP (4840) con sicurezza nativa X.509 e `SignAndEncrypt`. A, C e D sono tecnicamente errate. |
| **10** | **B** | Solo un **Data Diode hardware** (TX ottico senza RX di ritorno) garantisce *fisicamente* l'unidirezionalità. Firewall (A), VLAN (C) e VPN (D) sono controlli logici su canali fisicamente bidirezionali. |
| **11** | **B** | Un **IPS inline** tra HMI e PLC può causare falsi positivi o diventare un single point of failure, bloccando comandi operativi critici e causando un trip impianto. In OT si preferiscono **IDS passivi su Network TAP**. |
| **12** | **C** | In produzione normale il selettore del PLC deve stare su **RUN** (bloccando modifiche remote alla logica/firmware) con chiave rimossa. `REM` (A, D) lascia aperta la modifica via rete; `PROG` (B) arresta il processo. |
| **13** | **A** | Gli endpoint OT eseguono un set fisso di software; l'**Application Allowlisting** blocca qualsiasi binario non autorizzato con basso impatto prestazionale e senza dipendere da firme giornaliere. Non patcha il kernel (B) e richiede sempre Audit-Only iniziale (C). |
| **14** | **C** | In OT si applicano **controlli compensativi** immediati (segmentazione, ACL, allowlisting, monitoraggio) e si attende l'approvazione vendor + test in staging + finestra di manutenzione. Patchare alla cieca (A), spegnere l'HMI (B) o ignorare (D) sono errori gravi. |
| **15** | **B** | In LoRaWAN, **OTAA (Over-The-Air Activation)** negozia chiavi di sessione dinamiche (`NwkSKey`, `AppSKey`) ad ogni join. ABP (A) usa chiavi statiche hardcodate; WEP/WPA2 (C, D) sono standard Wi-Fi, non LoRaWAN. |
| **16** | **B** | I router cellulari collegati direttamente ai quadri PLC creano **shadow gateways** che aggirano la IDMZ e il monitoraggio. L'accesso vendor deve passare dalla **IDMZ (Jump Host + MFA + JIT + Recording)**. A, C e D violano il Purdue Model. |
| **17** | **B** | La difesa fisica in siti remoti combina serrature con chiavi univoche, **tamper/door switch** collegati ad allarmi SCADA e blocco fisico/logico delle porte non usate. A, C e D lasciano l'asset esposto a manomissione fisica. |
| **18** | **B** | Il **Cyber-PHA** integra l'ingegneria di processo con la cybersecurity, partendo dalle conseguenze fisiche per progettare difese indipendenti (SIS, barriere meccaniche passive). A, C e D non descrivono il Cyber-PHA. |
| **19** | **B** | La regola **3-2-1-1** con copia **offline/air-gapped** protegge i backup dal ransomware di rete; inoltre servono i *file sorgenti* del progetto (non solo binario compilato come in D) verificati con `sha256sum`. A e C restano esposti a ransomware. |
| **20** | **C** | Isolare la **IDMZ (Livello 3.5)** e operare in **Island Mode** protegge l'OT dalla propagazione del ransomware IT mantenendo il processo sicuro e operativo. Spegnere i PLC (A) è pericoloso; `nmap -A` (B) può bloccare i PLC; usare USB da L4 (D) propaga il malware. |
