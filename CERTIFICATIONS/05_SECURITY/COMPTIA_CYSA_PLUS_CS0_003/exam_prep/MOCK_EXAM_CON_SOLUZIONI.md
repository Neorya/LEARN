# CompTIA CySA+ (CS0-003) — Mock Exam Completo (20 Domande + PBQ + Soluzioni)

**Istruzioni**: Questo esame simulato comprende **20 domande ad alta difficoltà** (17 MCQ basate su scenari reali + 3 PBQ — *Performance-Based Questions*), distribuite secondo i pesi ufficiali del blueprint **CS0-003** (Security Operations 33%, Vulnerability Management 30%, Incident Response 20%, Reporting & Communication 17%). Tempo consigliato: **45 minuti**. Passing score simulato: **17/20 (85%)**.

---

## Sezione A — Performance-Based Questions (PBQ)

### Domanda 1 (PBQ — Log Analysis & Attack Identification | Dominio 1 & 3)
Analizza il seguente estratto dal log di un web server Apache (`access.log`):
```text
198.51.100.22 - - [03/Dec/2026:11:02:10 +0000] "GET /products.php?id=4 HTTP/1.1" 200 1840 "-" "Mozilla/5.0"
198.51.100.22 - - [03/Dec/2026:11:02:14 +0000] "GET /products.php?id=4' HTTP/1.1" 500 520 "-" "sqlmap/1.8"
198.51.100.22 - - [03/Dec/2026:11:02:19 +0000] "GET /products.php?id=4+UNION+SELECT+1,user(),version()-- HTTP/1.1" 200 2910 "-" "sqlmap/1.8"
198.51.100.22 - - [03/Dec/2026:11:03:05 +0000] "POST /uploads/cmd.php HTTP/1.1" 200 112 "-" "curl/8.4.0"
```
**Compito PBQ**:
1. Identifica l'attacco iniziale e stabilisci se è riuscito.
2. Identifica la remediation **strutturale** più efficace a livello applicativo.
3. Indica la prima azione di **containment** sul server.

> **Risposta Corretta**:
> 1. **SQL Injection (SQLi)** riuscita (la query `UNION SELECT` ha restituito `200 OK` con dimensione maggiore rispetto alla pagina base, seguita dal caricamento/accesso a una webshell `cmd.php` con `200 OK`).
> 2. **Parameterized Queries / Prepared Statements** nel codice PHP di `products.php` (oltre a disabilitare l'esecuzione PHP nella directory `/uploads/`).
> 3. **Isolare il web server dalla rete** (EDR isolation o rimozione dal load balancer / VLAN quarantena) preservando la RAM per l'analisi forense.
>
> **Spiegazione**: L'errore `500` sull'apice singolo (`4'`) conferma l'errore di sintassi SQL, mentre il successivo `200 OK` su `UNION SELECT` e il `POST /uploads/cmd.php` (`200 OK`) provano la compromissione. Una semplice blacklist di caratteri o il solo blocco IP non risolvono la vulnerabilità alla radice; i *Prepared Statements* separano codice SQL e dati utente.

---

### Domanda 2 (PBQ — Risk-Based Vulnerability Prioritization | Dominio 2)
Devi stabilire quale delle seguenti 4 vulnerabilità ha la **massima priorità di remediation immediata** in azienda:

| Asset | Esposizione | Criticità | Vettore CVSS v3.1 | Score | CISA KEV | EPSS |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **A** (`dev-sandbox`) | Air-Gapped | Low | `AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H` | 10.0 | No | 1% |
| **B** (`vpn-gw-01`) | Internet-Facing | Critical | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` | 9.8 | **Sì** | 96% |
| **C** (`print-srv`) | Internal LAN | Medium | `AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` | 7.8 | No | 12% |
| **D** (`hr-portal`) | Internal LAN | High | `AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N` | 6.1 | No | 8% |

> **Risposta Corretta**: **Asset B (`vpn-gw-01`)**.
>
> **Spiegazione**: Sebbene l'Asset A abbia un punteggio CVSS Base leggermente superiore (`10.0` vs `9.8`), è un sistema `dev-sandbox` air-gapped a bassa criticità senza exploit noti. L'Asset B è un gateway VPN **esposto su Internet**, critico, pre-auth (`PR:N/UI:N`), attivamente sfruttato (**CISA KEV = Sì**) e con **EPSS 96%**. Gli Asset C (locale `AV:L`) e D (XSS `UI:R`, interno) presentano un rischio operativo nettamente inferiore.

---

### Domanda 3 (PBQ — Analisi Query SIEM & Detection | Dominio 1 & Deep Dive)
Un analista scrive la seguente query KQL in Microsoft Sentinel:
```kql
SecurityEvent
| where TimeGenerated > ago(10m)
| where EventID == 4625
| summarize UniqueAccounts = dcount(TargetUserName), Attempts = count() by IpAddress
| where UniqueAccounts >= 15 and Attempts <= 30
```
**Domanda**: Quale tecnica di attacco specifica rileva questa query, e perché è stato inserito il filtro `UniqueAccounts >= 15 and Attempts <= 30`?

> **Risposta Corretta**: **Password Spraying**.
>
> **Spiegazione**: Il `EventID == 4625` indica logon Windows falliti. Cercare un alto numero di account distinti (`dcount >= 15`) con pochissimi tentativi per ciascuno (`Attempts <= 30`, circa 1-2 tentativi per utente) isola esattamente il **Password Spraying**, che evita deliberatamente le policy di Account Lockout. Un brute-force tradizionale avrebbe invece `UniqueAccounts == 1` e `Attempts` molto elevato.

---

## Sezione B — Multiple-Choice Questions (Scenari ad Alta Difficoltà)

### Domanda 4 (Dominio 1 — Security Operations)
Un SOC rileva 25 workstation che eseguono query DNS regolari ogni 90 secondi verso sottodomini casuali lunghi 50 caratteri di `sync-metrics[.]top`. Quale azione permette **contemporaneamente** di interrompere la comunicazione con il C2 e identificare rapidamente tutti gli host interni compromessi senza interrompere il traffico DNS legittimo?
- A. Bloccare la porta UDP 53 in uscita sul firewall perimetrale.
- B. Configurare un **DNS Sinkhole** sul resolver interno per `sync-metrics[.]top`.
- C. Aggiungere gli hash SHA-256 dei processi in una blacklist su tutte le workstation.
- D. Disabilitare il servizio DHCP nella subnet delle workstation.

> **Risposta Corretta**: **B**
>
> **Spiegazione**: Il **DNS Sinkholing** risolve il dominio malevolo verso un IP interno controllato dal SOC, bloccando l'accesso al C2 reale e registrando tutti gli IP client che tentano di connettersi. (A) causerebbe un'interruzione totale della rete (DoS); (C) richiede di conoscere già gli hash di tutti i campioni; (D) non ferma le connessioni già attive e causa disservizio.

---

### Domanda 5 (Dominio 1 — Threat Intelligence)
Due organizzazioni del settore finanziario desiderano automatizzare lo scambio continuo di indicatori di compromissione (IoC) strutturati in formato JSON attraverso un protocollo HTTPS sicuro. Quale combinazione di standard è progettata esattamente per questo scopo?
- A. CVSS e CPE
- B. STIX e TAXII
- C. OVAL e SCAP
- D. YARA e Sigma

> **Risposta Corretta**: **B**
>
> **Spiegazione**: **STIX** definisce il formato JSON strutturato della Threat Intelligence, mentre **TAXII** è il protocollo applicativo su HTTPS/REST per lo scambio automatizzato di dati STIX. (A) riguarda vulnerabilità e nomi di prodotti; (C) riguarda automazione di configurazioni/compliance; (D) sono linguaggi per regole di detection su file (YARA) e log (Sigma).

---

### Domanda 6 (Dominio 1 — Email Security)
Un'azienda riceve segnalazioni di email di phishing inviate usando esattamente il proprio dominio aziendale nel campo `From`. Attualmente ha pubblicato record **SPF** (`-all`) e **DKIM**, ma le email spoofate continuano a raggiungere le caselle di posta esterne. Quale configurazione manca per imporre ai server riceventi di rifiutare i messaggi non allineati?
- A. Aggiungere un record `PTR` per il server SMTP.
- B. Pubblicare un record **DMARC** con policy `p=reject`.
- C. Abilitare `STARTTLS` sul gateway di posta.
- D. Cambiare il record SPF da `-all` a `?all`.

> **Risposta Corretta**: **B**
>
> **Spiegazione**: SPF e DKIM da soli non indicano al ricevente cosa fare se il campo visibile `Header From` non è allineato; **DMARC** (`_dmarc.dominio.com` con `p=reject`) verifica l'allineamento e istruisce il server ricevente a scartare le email spoofate. (A) è reverse DNS; (C) cifra solo il trasporto; (D) indebolisce SPF rendendolo neutrale.

---

### Domanda 7 (Dominio 1 — SOAR vs SIEM)
Un team SOC soffre di grave *alert fatigue*: gli analisti impiegano 20 minuti per ogni alert di phishing per interrogare manualmente VirusTotal, verificare i log del proxy e aprire un ticket Jira. Quale soluzione è la **MIGLIORE** per ridurre il **MTTR** automatizzando questo workflow ripetitivo?
- A. UEBA
- B. NDR
- C. **SOAR**
- D. DLP

> **Risposta Corretta**: **C**
>
> **Spiegazione**: Una piattaforma **SOAR** (*Security Orchestration, Automation, and Response*) orchestra API esterne (VirusTotal, proxy, EDR, Jira) tramite **Playbook** automatizzati, riducendo drasticamente il MTTR e l'alert fatigue. (A) rileva anomalie comportamentali; (B) monitora il traffico di rete; (D) previene la perdita di dati.

---

### Domanda 8 (Dominio 2 — Vulnerability Scanning)
Dopo una scansione di vulnerabilità su un cluster di server Red Hat Enterprise Linux, lo scanner segnala una CVE critica su OpenSSH `7.4`. Il team Linux dimostra però che il pacchetto RPM è aggiornato con la patch di sicurezza più recente rilasciata da Red Hat. Qual è la causa più probabile e come risolvere il problema per le scansioni future?
- A. Falso negativo; passare a una scansione passiva.
- B. **Falso positivo dovuto a backported patches; eseguire una credentialed scan**.
- C. Errore di configurazione del firewall; disabilitare Safe Checks.
- D. Vulnerabilità zero-day; applicare virtual patching sul WAF.

> **Risposta Corretta**: **B**
>
> **Spiegazione**: Le distribuzioni Linux enterprise (RHEL, Debian, Ubuntu) applicano **backport** delle patch di sicurezza mantenendo invariato il numero di versione esposto nel banner. Una scansione *non-credentialed* legge solo il banner e genera un **falso positivo**. La **credentialed scan** interroga direttamente il database dei pacchetti (`rpm`/`dpkg`) eliminando l'errore.

---

### Domanda 9 (Dominio 2 — OT/ICS Scanning)
Un analista deve valutare le vulnerabilità di una rete industriale **OT/SCADA** contenente PLC legacy molto sensibili alla latenza e ai pacchetti malformati. Quale metodo di raccolta dati è il **PIÙ SICURO** da adottare?
- A. Scansione attiva Nmap aggressiva (`-A -T4`).
- B. Installazione di agenti di vulnerability management su ogni PLC.
- C. **Scansione passiva** tramite mirror port (SPAN/TAP).
- D. Fuzzing automatizzato sui protocolli Modbus/TCP.

> **Risposta Corretta**: **C**
>
> **Spiegazione**: In ambienti OT/ICS la disponibilità e la sicurezza fisica (*safety*) sono prioritarie; la **scansione passiva** analizza il traffico senza iniettare pacchetti attivi che potrebbero mandare in crash i PLC. (A) e (D) possono causare downtime catastrofici; (B) non è tecnicamente supportato su PLC proprietari.

---

### Domanda 10 (Dominio 2 — CVSS v3.1 Vector)
Quale delle seguenti affermazioni descrive correttamente una vulnerabilità con vettore `CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N`?
- A. Richiede accesso fisico al dispositivo e causa una totale perdita di disponibilità.
- B. È sfruttabile da remoto senza autenticazione, ma richiede interazione dell'utente e impatta un componente diverso da quello vulnerabile.
- C. Richiede privilegi di amministratore locale e non richiede alcuna interazione utente.
- D. È una vulnerabilità zero-click che compromette totalmente riservatezza, integrità e disponibilità.

> **Risposta Corretta**: **B**
>
> **Spiegazione**: `AV:N` (Network/remoto), `PR:N` (nessun privilegio/autenticazione), `UI:R` (User Interaction Required), `S:C` (Scope Changed — l'impatto si propaga a un altro componente, tipico di XSS nel browser vittima), `C:L/I:L/A:N` (basso impatto su riservatezza/integrità, nullo su disponibilità).

---

### Domanda 11 (Dominio 2 — Application Security)
Un team di sviluppo vuole rilevare automaticamente nella pipeline CI/CD librerie open-source di terze parti con CVE note (come Log4j) e generare un **SBOM** (*Software Bill of Materials*). Quale strumento deve integrare?
- A. DAST
- B. **SCA (Software Composition Analysis)**
- C. WAF
- D. Fuzzing

> **Risposta Corretta**: **B**
>
> **Spiegazione**: **SCA** analizza manifest di dipendenze (`pom.xml`, `package.json`, `requirements.txt`), identifica librerie open-source vulnerabili e produce l'SBOM. (A) testa l'app in esecuzione dall'esterno; (C) filtra traffico HTTP in produzione; (D) invia input casuali per trovare crash.

---

### Domanda 12 (Dominio 2 — Cloud & SSRF)
Un'applicazione web ospitata su AWS EC2 accetta un parametro URL (`?url=...`) per generare anteprime di pagine esterne. Nei log compare la richiesta `?url=http://169.254.169.254/latest/meta-data/iam/security-credentials/`. Quale attacco è in corso e qual è la mitigazione cloud-native più efficace?
- A. CSRF; abilitare cookie `SameSite=Strict`.
- B. **SSRF (Server-Side Request Forgery); imporre IMDSv2 e validazione allowlist degli URL**.
- C. Directory Traversal; disabilitare il directory listing.
- D. Stored XSS; implementare Content-Security-Policy (CSP).

> **Risposta Corretta**: **B**
>
> **Spiegazione**: L'IP link-local `169.254.169.254` è l'**Instance Metadata Service (IMDS)** cloud, bersaglio classico di **SSRF** per rubare credenziali IAM temporanee. **IMDSv2** richiede un token di sessione ottenuto tramite richiesta `PUT` con header specifico, neutralizzando gli SSRF basati su semplici `GET`.

---

### Domanda 13 (Dominio 2 — Risk Management & Governance)
Un server applicativo legacy critico per la fatturazione presenta una vulnerabilità High, ma l'applicazione non supporta la patch OS senza un refactoring di 6 mesi. L'analista ha proposto un virtual patching su WAF e una ACL restrittiva. Chi ha l'autorità finale per approvare formalmente la **Risk Acceptance** residua?
- A. L'analista SOC Tier 2 che ha eseguito la scansione.
- B. L'amministratore di sistema del server legacy.
- C. **Il Senior Management / Business Risk Owner**.
- D. Il vendor dello scanner di vulnerabilità.

> **Risposta Corretta**: **C**
>
> **Spiegazione**: Solo il **Risk Owner / Senior Management** può accettare formalmente un rischio aziendale residuo. L'analista di sicurezza (A) e il sistemista (B) hanno il compito di valutare il rischio e implementare controlli tecnici/compensativi, mai di firmare eccezioni di rischio in autonomia.

---

### Domanda 14 (Dominio 3 — Incident Response & Forensics)
Un analista EDR rileva un malware *fileless* attivo nella memoria di un server finanziario Linux. L'ufficio legale ha già emesso un **Legal Hold** per una possibile azione giudiziaria. Quale deve essere la **PRIMA** azione sul server compromesso?
- A. Spegnere immediatamente il server staccando l'alimentazione per fermare il malware.
- B. Eseguire un reboot del server per svuotare la RAM malevola.
- C. **Isolare il server dalla rete e acquisire un dump della memoria RAM**.
- D. Formattare il disco e ripristinare il backup della notte precedente.

> **Risposta Corretta**: **C**
>
> **Spiegazione**: Secondo l'**Order of Volatility (RFC 3227)**, la RAM è estremamente volatile e contiene l'unica evidenza di un malware fileless. Isolare il server dalla rete contiene l'incidente preservando la memoria per l'acquisizione forense. (A), (B) e (D) distruggerebbero le evidenze volatili violando il Legal Hold.

---

### Domanda 15 (Dominio 3 — Windows Process Analysis)
Durante il triage della memoria con Volatility (`windows.pstree`), quale delle seguenti relazioni **Parent -> Child** rappresenta l'indicatore più forte di compromissione?
- A. `services.exe` -> `svchost.exe`
- B. `explorer.exe` -> `chrome.exe`
- C. **`w3wp.exe` -> `cmd.exe` -> `whoami.exe`**
- D. `wininit.exe` -> `lsass.exe`

> **Risposta Corretta**: **C**
>
> **Spiegazione**: `w3wp.exe` è il worker process del web server Microsoft IIS. Il fatto che generi `cmd.exe` e poi `whoami.exe` è un chiaro **Indicator of Attack (IoA)** di sfruttamento di una **webshell** o RCE web. (A), (B) e (D) sono normali relazioni legittime di Windows.

---

### Domanda 16 (Dominio 3 — NIST SP 800-61 Phases)
Dopo aver rimosso una backdoor, applicato la patch alla vulnerabilità iniziale e ripristinato il server in produzione da una Golden Image, il CSIRT convoca una riunione per analizzare cosa ha funzionato, aggiornare i playbook e colmare i gap di rilevamento. A quale fase del **NIST SP 800-61** appartiene questa attività?
- A. Preparation
- B. Detection and Analysis
- C. Containment, Eradication, and Recovery
- D. **Post-Incident Activity (Lessons Learned)**

> **Risposta Corretta**: **D**
>
> **Spiegazione**: La riunione di **Lessons Learned**, l'analisi della causa radice e il miglioramento continuo di regole/playbook costituiscono la fase 4 (**Post-Incident Activity**). I risultati di questa fase alimentano poi nuovamente la fase 1 (*Preparation*) per gli incidenti futuri.

---

### Domanda 17 (Dominio 3 — Cloud Incident Response)
Un alert AWS GuardDuty segnala che una chiave IAM compromessa sta lanciando istanze EC2 per cryptomining. Qual è la sequenza di containment **PIÙ APPROPRIATA**?
- A. Eliminare subito l'account AWS dell'azienda.
- B. **Disabilitare/revocare la chiave IAM compromessa, isolare le istanze con un Security Group deny-all e creare snapshot dei volumi prima della terminazione**.
- C. Spegnere le istanze senza raccogliere CloudTrail o snapshot.
- D. Attendere 24 ore per osservare il comportamento dell'attaccante prima di revocare la chiave.

> **Risposta Corretta**: **B**
>
> **Spiegazione**: Revocare la chiave ferma immediatamente la creazione di nuove risorse; isolare tramite Security Group e scattare snapshot EBS preserva le evidenze forensi prima di eradicare le istanze. (A) è distruttivo; (C) perde evidenze; (D) aumenta i danni economici e il rischio di movimento laterale.

---

### Domanda 18 (Dominio 4 — Reporting & Crisis Communication)
Un incidente ransomware ha compromesso il Domain Controller e il server Exchange aziendale. Il CISO chiede al CSIRT di inviare aggiornamenti orari sulla strategia di contenimento al comitato di crisi. Quale canale di comunicazione deve essere utilizzato?
- A. Email aziendale interna con oggetto `[CONFIDENTIAL]`.
- B. Canale privato su Microsoft Teams / chat aziendale collegata ad Active Directory.
- C. **Canale Out-of-Band (OOB) pre-approvato (es. bridge telefonico o app cifrata esterna)**.
- D. Un documento condiviso sul file server interno.

> **Risposta Corretta**: **C**
>
> **Spiegazione**: Con Active Directory ed Exchange compromessi, l'attaccante può leggere email, chat e file server interni. L'uso di comunicazioni **Out-of-Band (OOB)** impedisce all'avversario di anticipare le mosse del team di risposta.

---

### Domanda 19 (Dominio 4 — KPI vs KRI)
Il CISO deve presentare al Consiglio di Amministrazione un indicatore che segnali in anticipo un aumento dell'esposizione al rischio aziendale (*Key Risk Indicator — KRI*). Quale tra le seguenti metriche è un **KRI** piuttosto che un KPI?
- A. Tempo medio di chiusura dei ticket SOC (MTTR = 4 ore).
- B. Percentuale di analisti che hanno completato il training annuale (95%).
- C. **Numero di server esposti su Internet con vulnerabilità critiche non patchate da oltre 30 giorni**.
- D. Numero totale di log ingeriti dal SIEM al giorno (1,2 TB).

> **Risposta Corretta**: **C**
>
> **Spiegazione**: Un **KRI** misura l'esposizione al rischio e l'avvicinamento alla soglia di tolleranza (*risk appetite*). (A) e (B) sono **KPI** (misurano efficienza/prestazione operativa); (D) è una metrica operativa di volume/capacità.

---

### Domanda 20 (Dominio 4 — Compliance & Data Breach Notification)
Durante l'analisi di un incidente, il CSIRT conferma l'esfiltrazione di un database contenente nomi, indirizzi email e codici fiscali di 12.000 clienti residenti nell'Unione Europea. Quale scadenza normativa deve essere immediatamente comunicata all'ufficio Legal/DPO ai sensi del **GDPR**?
- A. Notifica all'autorità garante entro **72 ore** dalla scoperta della violazione.
- B. Notifica entro 30 giorni lavorativi.
- C. Nessuna notifica richiesta se l'attaccante non ha chiesto un riscatto.
- D. Notifica entro 180 giorni dopo la chiusura del Lessons Learned.

> **Risposta Corretta**: **A**
>
> **Spiegazione**: L'Articolo 33 del **GDPR** impone al titolare del trattamento di notificare la violazione di dati personali all'autorità di controllo competente **entro 72 ore** dal momento in cui ne viene a conoscenza, indipendentemente dalla presenza di una richiesta di riscatto.
