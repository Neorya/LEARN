# ISC2 CISSP — Simulazione d'Esame Completa (28 Domande "Think Like a Manager / Risk Advisor" + Scenari Avanzati & PBQ)

Queste 28 domande coprono tutti gli 8 domini ufficiali CISSP (incluse 8 domande avanzate di troubleshooting, PBQ e trappole CAT) e allenano la vera mentalità d'esame: **ragionare come un CISO / Risk Advisor**, non come un tecnico operativo. Prima di aprire ogni soluzione, chiediti sempre: *"Quale opzione risolve il problema alla radice, rispetta la governance, protegge prima la vita umana e massimizza il valore per il business?"*

---

### Domanda 1 (Dominio 1 — Think Like a Manager / Governance)
Il CEO vuole lanciare una nuova piattaforma di pagamenti cloud con due settimane di anticipo rispetto alla tabella di marcia e chiede al CISO di saltare il penetration test finale per risparmiare tempo. Qual è l'azione **migliore** che il CISO dovrebbe intraprendere?
- A) Configurare personalmente un WAF davanti alla piattaforma e approvare il lancio
- B) Rifiutare categoricamente il lancio e bloccare il deploy sulla pipeline CI/CD
- C) Condurre una valutazione rapida del rischio, documentare formalmente i rischi residui e l'impatto di business, e richiedere l'accettazione scritta del rischio (Risk Acceptance) al Senior Management
- D) Eseguire solo uno scan automatico con Nmap durante la notte senza informare il CEO

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) Condurre una valutazione rapida del rischio, documentare formalmente i rischi residui e l'impatto di business, e richiedere l'accettazione scritta del rischio (Risk Acceptance) al Senior Management**
**Perché**: Il CISO è un **Risk Advisor**, non il proprietario del business! Non può bloccare arbitrariamente il CEO né assumersi la responsabilità con soluzioni tampone non valutate (A/D). Il suo ruolo è quantificare il rischio, proporre opzioni di mitigazione e far firmare formalmente al Senior Management (che detiene l'*accountability*) l'eventuale **Risk Acceptance**.
</details>

---

### Domanda 2 (Dominio 1 — Quantitative Risk Math & ROI)
Un'applicazione aziendale ha un Asset Value di €400.000. Un'interruzione causata da ransomware ha un Exposure Factor del 50% e un ARO di 0,5. Un fornitore propone una soluzione di sicurezza dal costo annuo (ACS) di €120.000 che ridurrebbe l'ARO a 0,1. Come Risk Advisor, cosa dovresti raccomandare al CFO?
- A) Acquistare la soluzione perché riduce il rischio di 5 volte
- B) Rifiutare la soluzione perché il costo annuo (€120.000) supera il beneficio annuo (€80.000) e cercare un controllo più conveniente
- C) Acquistare la soluzione perché l'SLE è di €200.000
- D) Trasferire il 100% della responsabilità legale al fornitore

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Rifiutare la soluzione perché il costo annuo (€120.000) supera il beneficio annuo (€80.000) e cercare un controllo più conveniente**
- $\text{SLE} = €400.000 \times 0.50 = €200.000$
- $\text{ALE}_{\text{prima}} = €200.000 \times 0.5 = €100.000$
- $\text{ALE}_{\text{dopo}} = €200.000 \times 0.1 = €20.000$
- $\text{Beneficio annuo} = €100.000 - €20.000 = €80.000$
- $\text{Valore Netto} = €80.000 - €120.000 = -€40.000/\text{anno}$. Regola CISSP: non spendere mai più del beneficio generato dalla contromisura!
</details>

---

### Domanda 3 (Dominio 1 — Due Care vs Due Diligence)
Il Board approva una nuova Information Security Policy (Due Care). Quale delle seguenti attività rappresenta al meglio la **Due Diligence**?
- A) Installare un nuovo firewall perimetrale
- B) Eseguire audit periodici, vulnerability assessment e revisioni continue dei controlli per verificare che la policy sia effettivamente rispettata e funzionante
- C) Scrivere una Acceptable Use Policy (AUP)
- D) Acquistare una polizza di assicurazione cyber

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Eseguire audit periodici, vulnerability assessment e revisioni continue dei controlli per verificare che la policy sia effettivamente rispettata e funzionante**
**Due Care** è implementare i controlli ("do the right thing"); **Due Diligence** è l'attività investigativa e di verifica continua ("do the thing right") per assicurarsi che i controlli siano adeguati e operativi.
</details>

---

### Domanda 4 (Dominio 1 — GDPR & Ruoli)
Un'azienda europea di e-commerce (Azienda A) affida l'elaborazione delle paghe dei propri dipendenti a una società esterna SaaS (Azienda B). In caso di data breach dei dati dei dipendenti sui server di Azienda B, chi è il **Data Controller** e chi detiene la responsabilità primaria verso i dipendenti e l'Autorità Garante entro 72 ore?
- A) Azienda B è il Data Controller e Azienda A è priva di responsabilità
- B) Azienda A è il Data Controller (responsabile verso i soggetti e il Garante) e Azienda B è il Data Processor (tenuto a notificare senza ritardo Azienda A)
- C) Entrambe sono Data Subjects
- D) La responsabilità passa integralmente al provider cloud sottostante

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Azienda A è il Data Controller (responsabile verso i soggetti e il Garante) e Azienda B è il Data Processor (tenuto a notificare senza ritardo Azienda A)**
Sotto il GDPR, l'azienda che decide finalità e mezzi del trattamento resta **Data Controller** e non può mai trasferire completamente la propria *accountability* legale a un **Data Processor**.
</details>

---

### Domanda 5 (Dominio 2 — Data Roles)
In una banca, chi ha l'autorità e la responsabilità di stabilire il livello di classificazione di un nuovo database clienti e di approvare chi può accedervi?
- A) Il Database Administrator (Data Custodian)
- B) Il Data Owner (Business Unit Manager)
- C) Il SOC Manager
- D) L'Internal Auditor

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Il Data Owner (Business Unit Manager)**
Il **Data Owner** decide classificazione, criteri di accesso e retention; il **Data Custodian** (DBA/IT) implementa tecnicamente i controlli decisi dal Data Owner.
</details>

---

### Domanda 6 (Dominio 2 — Data Remanence & Sanitization)
Un'organizzazione deve dismettere 50 server dotati di unità **SSD NVMe** cifrate contenenti dati classificati *Confidential*, che dovranno essere restituiti al fornitore di leasing (non possono essere distrutti fisicamente). Qual è il metodo di sanitizzazione NIST SP 800-88 più appropriato?
- A) Degaussing magnetico ad alta intensità
- B) Formattazione rapida NTFS/ext4
- C) Cryptographic Erasure (Crypto-Shredding) combinato con `NVMe Format / Secure Erase` (Purge)
- D) Cancellazione dei file con `rm -rf`

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) Cryptographic Erasure (Crypto-Shredding) combinato con `NVMe Format / Secure Erase` (Purge)**
Il **Degaussing** funziona solo su supporti magnetici (HDD/nastri), **mai su SSD**! Poiché i dischi non possono essere triturati (Destroy), il metodo *Purge* raccomandato da NIST SP 800-88 per SSD cifrati è la **Cryptographic Erasure**.
</details>

---

### Domanda 7 (Dominio 3 — Security Models)
Un'agenzia di intelligence deve implementare un sistema che impedisca assolutamente a un analista con clearance *Top Secret* di copiare o scrivere accidentalmente informazioni in un file classificato *Secret*, al fine di garantire la **Riservatezza**. Quale modello di sicurezza e quale specifica regola soddisfano questo requisito?
- A) Modello Biba — Simple Integrity Property ("No Read Down")
- B) Modello Bell-LaPadula — \*-Property ("No Write Down")
- C) Modello Clark-Wilson — Well-Formed Transactions
- D) Modello Brewer-Nash — Chinese Wall

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Modello Bell-LaPadula — \*-Property ("No Write Down")**
**Bell-LaPadula** protegge la **Confidentiality**: la **\*-Property (No Write Down)** impedisce a un soggetto di livello superiore di scrivere verso un oggetto di livello inferiore, bloccando la fuga di informazioni classificate.
</details>

---

### Domanda 8 (Dominio 3 — Security Models)
Una società di consulenza finanziaria gestisce contemporaneamente fusioni e acquisizioni per due banche concorrenti. Deve impedire che un consulente che ha appena letto i documenti riservati della Banca Alfa possa accedere successivamente ai documenti della Banca Beta. Quale modello di sicurezza è progettato esattamente per questo scenario?
- A) Bell-LaPadula
- B) Biba
- C) Brewer-Nash (Chinese Wall)
- D) Non-Interference

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) Brewer-Nash (Chinese Wall)**
Il modello **Brewer-Nash (Chinese Wall)** aggiorna dinamicamente i permessi di accesso in base alla storia degli accessi dell'utente per prevenire **conflitti di interesse** tra classi di aziende concorrenti.
</details>

---

### Domanda 9 (Dominio 3 — Physical Security & Fire Suppression)
Un CISO sta progettando un nuovo data center presidiato 24/7 da operatori umani. Quale sistema di estinzione incendi offre il miglior equilibrio tra **sicurezza della vita umana (Life Safety)**, protezione dell'hardware elettrico (Classe C) e prevenzione di allagamenti accidentali?
- A) Sistema a diluvio (Deluge Sprinkler)
- B) Sistema a gas CO₂ ad alta concentrazione
- C) Sistema Clean Agent (es. FM-200 / Novec 1230) o Sprinkler Pre-Action
- D) Sistema Wet Pipe standard

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) Sistema Clean Agent (es. FM-200 / Novec 1230) o Sprinkler Pre-Action**
La **CO₂** toglie ossigeno ed è **letale per le persone** in locali presidiati (viola Life Safety!). I **Clean Agents** sicuri per l'uomo e gli sprinkler **Pre-Action** (doppio trigger fumo + calore) proteggono sia le persone sia le apparecchiature elettriche evitando allagamenti da falsi allarmi.
</details>

---

### Domanda 10 (Dominio 3 — Cryptography & Quantum)
Quale sarà l'impatto principale di un futuro computer quantistico su larga scala sugli algoritmi crittografici odierni, e quale strategia deve pianificare un CISO già oggi per i dati con vita utile di 20 anni?
- A) L'algoritmo di Shor comprometterà RSA/ECC; iniziare inventario crittografico e pianificare la migrazione a Post-Quantum Cryptography (ML-KEM/ML-DSA) e AES-256
- B) L'algoritmo di Grover romperà istantaneamente AES-256; passare a 3DES
- C) I computer quantistici colpiscono solo le funzioni di hash SHA-256
- D) Nessun impatto finché si utilizza TLS 1.3 con RSA-2048

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: A) L'algoritmo di Shor comprometterà RSA/ECC; iniziare inventario crittografico e pianificare la migrazione a Post-Quantum Cryptography (ML-KEM/ML-DSA) e AES-256**
L'algoritmo di **Shor** rompe la crittografia asimmetrica (RSA, DH, ECC), esponendo oggi i dati alla minaccia *"Harvest Now, Decrypt Later"*. L'algoritmo di **Grover** dimezza la sicurezza simmetrica, rendendo **AES-256** (128 bit effettivi post-quantum) ancora sicuro.
</details>

---

### Domanda 11 (Dominio 4 — Network Security & IPsec)
Un'azienda utilizza una rete WAN MPLS fornita da un operatore telecom per collegare 12 filiali europee e desidera garantire la **confidenzialità crittografica end-to-end** di tutto il traffico inter-sede (inclusi gli header IP interni) senza fidarsi del carrier. Quale soluzione è più appropriata?
- A) Affidarsi all'isolamento nativo di MPLS senza ulteriori controlli
- B) Implementare IPsec AH in modalità Transport sopra MPLS
- C) Implementare IPsec ESP in modalità Tunnel (con IKEv2) sopra MPLS
- D) Abilitare NAT statico sui router di filiale

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) Implementare IPsec ESP in modalità Tunnel (con IKEv2) sopra MPLS**
MPLS isola logicamente il traffico ma **non lo cifra**; IPsec **AH** non cifra. Solo **IPsec ESP in modalità Tunnel** cifra l'intero pacchetto IP originale end-to-end tra le filiali.
</details>

---

### Domanda 12 (Dominio 4 — Zero Trust Architecture)
Il Board chiede di ridurre drasticamente il rischio di movimento laterale (*East-West*) all'interno del data center ibrido aziendale dopo aver letto di recenti attacchi ransomware. Qual è l'approccio architetturale **più efficace** in ottica Zero Trust?
- A) Rafforzare esclusivamente il firewall perimetrale esterno (North-South)
- B) Implementare microsegmentazione con autenticazione reciproca (mTLS) e policy di accesso least-privilege per singolo workload
- C) Nascondere gli indirizzi IP interni usando NAT
- D) Disabilitare il protocollo ICMP su tutta la LAN

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Implementare microsegmentazione con autenticazione reciproca (mTLS) e policy di accesso least-privilege per singolo workload**
Il modello "castello e fossato" (A) non ferma il movimento laterale una volta violato il perimetro. La **microsegmentazione Zero Trust** isola i singoli workload e autentica/autorizza ogni flusso interno.
</details>

---

### Domanda 13 (Dominio 5 — Kerberos & Active Directory)
Un attaccante riesce a estrarre l'hash NTLM dell'account `krbtgt` dal Domain Controller di Active Directory. Quale attacco può eseguire e quale azione di remediation è indispensabile?
- A) Attacco **Golden Ticket** (può forgiare TGT validi per qualsiasi utente); resettare la password di `krbtgt` **due volte** a distanza adeguata (per invalidare sia la chiave corrente sia quella precedente)
- B) Attacco **Replay**; sincronizzare NTP
- C) Attacco **CSRF**; abilitare `SameSite=Strict`
- D) Attacco **ARP Spoofing**; abilitare DAI sugli switch

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: A) Attacco Golden Ticket (può forgiare TGT validi per qualsiasi utente); resettare la password di `krbtgt` due volte a distanza adeguata (per invalidare sia la chiave corrente sia quella precedente)**
Active Directory mantiene in memoria la password corrente e la precedente di `krbtgt`: un solo reset non invalida i Golden Ticket già forgiati! Serve il **doppio reset** (attendendo la replicazione AD tra i due reset).
</details>

---

### Domanda 14 (Dominio 5 — Federation: OAuth 2.0 vs OIDC vs SAML)
Un architetto sta progettando un'applicazione web moderna e un'app mobile nativa per i clienti esterni. Deve consentire agli utenti di **autenticarsi** tramite un Identity Provider esterno ricevendo un token standard JSON firmato che attesti l'identità dell'utente. Quale protocollo deve selezionare?
- A) OAuth 2.0 puro
- B) OpenID Connect (OIDC)
- C) TACACS+
- D) RADIUS

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) OpenID Connect (OIDC)**
**OAuth 2.0** è solo per autorizzazione delegata. **OIDC** estende OAuth 2.0 aggiungendo l'**autenticazione** tramite **ID Token (JWT)** firmato, ideale per app mobile e SPA moderne.
</details>

---

### Domanda 15 (Dominio 6 — SOC 2 Type 1 vs Type 2)
Prima di firmare un contratto triennale con un nuovo fornitore SaaS che gestirà dati confidenziali HR, il CISO vuole la **massima garanzia indipendente** che i controlli di sicurezza e disponibilità del fornitore non siano solo ben progettati sulla carta, ma abbiano **funzionato efficacemente negli ultimi 12 mesi**. Quale report deve richiedere?
- A) SOC 1 Type 1
- B) SOC 2 Type 1
- C) SOC 2 Type 2
- D) SOC 3

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) SOC 2 Type 2**
Il **SOC 2** copre i *Trust Services Criteria* (Security, Availability, Confidentiality, ecc.) con dettagli completi sotto NDA, e il **Type 2** verifica l'**efficacia operativa nel tempo** (6–12 mesi), a differenza del Type 1 (*point-in-time*) e del SOC 3 (sintesi pubblica di marketing).
</details>

---

### Domanda 16 (Dominio 6 — Software Testing)
Durante la fase di QA prima del rilascio, il responsabile sicurezza vuole eseguire test che individuino vulnerabilità runtime con pochissimi falsi positivi, combinando la visibilità interna del codice con l'analisi delle richieste HTTP reali durante i test funzionali. Quale tecnologia risponde esattamente a questa esigenza?
- A) SAST
- B) DAST
- C) IAST (Interactive Application Security Testing)
- D) Penetration Test Black-Box

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) IAST (Interactive Application Security Testing)**
**IAST** utilizza agenti di strumentazione all'interno del runtime applicativo durante i test dinamici, combinando i vantaggi di SAST (visibilità del codice) e DAST (contesto runtime reale) con falsi positivi minimi.
</details>

---

### Domanda 17 (Dominio 7 — Incident Response & Legal)
Durante la gestione di un grave data breach ransomware, il team SOC sospetta fortemente il coinvolgimento di un dipendente interno e scopre che sono stati esfiltrati dati PII di 50.000 cittadini europei. Qual è la priorità **immediata** per il CISO oltre al contenimento tecnico?
- A) Interrogare personalmente il dipendente sospetto e sequestrargli il telefono privato
- B) Pubblicare subito un comunicato dettagliato sui social media aziendali
- C) Coinvolgere immediatamente Legal, DPO e Senior Management per attivare il Legal Hold, preservare la Chain of Custody e gestire la notifica GDPR entro 72 ore
- D) Pagare immediatamente il riscatto in Bitcoin per ripristinare i file

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: C) Coinvolgere immediatamente Legal, DPO e Senior Management per attivare il Legal Hold, preservare la Chain of Custody e gestire la notifica GDPR entro 72 ore**
Un manager CISSP non improvvisa interrogatori o comunicati esterni (che violano diritti legali e aggravano la responsabilità). Coinvolge subito **Legal, DPO e Senior Management** per governare aspetti normativi, probatori e di comunicazione.
</details>

---

### Domanda 18 (Dominio 7 — BCP / DRP Priority)
Un incendio scoppia nella sala server principale durante l'orario di lavoro. Qual è l'**assoluta prima azione** che deve guidare il piano di risposta all'emergenza?
- A) Eseguire il failover immediato verso il Hot Site remoto
- B) Evacuare in sicurezza tutto il personale garantendo la sicurezza della vita umana (Life Safety)
- C) Estrarre i nastri di backup dalla cassaforte ignifuga
- D) Avvisare i clienti dello stato di downtime secondo lo SLA

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Evacuare in sicurezza tutto il personale garantendo la sicurezza della vita umana (Life Safety)**
Regola d'oro assoluta dell'esame CISSP: **Human Life Safety viene SEMPRE prima di qualsiasi asset IT, dato, SLA o continuità operativa!**
</details>

---

### Domanda 19 (Dominio 8 — Database Security)
In un database classificato militare, un analista con clearance *Unclassified* esegue diverse query statistiche innocue su spedizioni logistiche e riesce a dedurre la posizione segreta di una portaerei. Di quale minaccia si tratta e quale tecnica di progettazione DB è specificamente pensata per neutralizzarla creando righe multiple con la stessa chiave primaria a diversi livelli di classificazione?
- A) SQL Injection; Parameterized Queries
- B) Inference; Polyinstantiation
- C) Race Condition; Locking
- D) Buffer Overflow; ASLR

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: B) Inference; Polyinstantiation**
L'**Inference** consiste nel dedurre dati classificati da dati non classificati. La **Polyinstantiation** consente di avere più versioni della stessa riga con livelli di classificazione diversi, restituendo un valore "di copertura" agli utenti con clearance inferiore.
</details>

---

### Domanda 20 (Dominio 8 — DevSecOps & Supply Chain)
Dopo una serie di incidenti causati da librerie open-source compromesse nelle applicazioni aziendali, il CISO vuole stabilire un controllo **sistematico e continuo** nella pipeline CI/CD per conoscere esattamente ogni dipendenza di terze parti in produzione e bloccare automaticamente le build con librerie critiche vulnerabili. Quale combinazione deve implementare?
- A) Generazione automatica di **SBOM** (Software Bill of Materials) + **SCA** (Software Composition Analysis) come quality gate nella pipeline CI/CD
- B) Sostituire tutte le applicazioni con software sviluppato internamente da zero in linguaggio C
- C) Eseguire un penetration test manuale una volta ogni due anni
- D) Disabilitare l'accesso a Internet degli sviluppatori senza aggiornare le librerie esistenti

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP)</summary>

**Risposta corretta: A) Generazione automatica di SBOM (Software Bill of Materials) + SCA (Software Composition Analysis) come quality gate nella pipeline CI/CD**
**SBOM + SCA** forniscono visibilità completa e continua sulle dipendenze di terze parti e consentono il blocco automatizzato (*Shift Left*) delle vulnerabilità nella supply chain software prima del rilascio in produzione.
</details>


---

## Sezione Avanzata — Scenari ad Alta Difficoltà, PBQ e Troubleshooting (Domande 21–28)

### Domanda 21 (PBQ / Scenario Integrato — Dominio 1 & 7: BIA, MTD/RTO/WRT e ROI DRP)
La BIA per un sistema di trading bancario stabilisce un **MTD di 6 ore**, un **WRT di 2 ore** e un **RPO di 15 minuti**. L'ALE attuale per un disastro al data center primario è di **€300.000/anno**. Il CISO valuta 3 opzioni DR:
- **Opzione 1 (Cold Site)**: RTO = 72 ore, ACS = €35.000/anno.
- **Opzione 2 (Warm Site + Remote Journaling)**: RTO = 3,5 ore, RPO = 10 minuti, ACS = €160.000/anno (riduce ALE a €40.000/anno).
- **Opzione 3 (Hot Site Active-Active)**: RTO = 15 minuti, RPO = 0, ACS = €320.000/anno (riduce ALE a €5.000/anno).

Quale opzione deve raccomandare il CISO al Board?
- A) Opzione 1 perché ha il costo annuo più basso
- B) Opzione 2 perché soddisfa `RTO + WRT <= MTD` (`3,5 + 2 = 5,5h <= 6h`), rispetta l'RPO e genera un ROI netto positivo di +€100.000/anno
- C) Opzione 3 perché garantisce RTO di 15 minuti e zero perdita dati
- D) Nessuna opzione: accettare il rischio senza piani DRP

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: B) Opzione 2 perché soddisfa `RTO + WRT <= MTD` (`3,5 + 2 = 5,5h <= 6h`), rispetta l'RPO e genera un ROI netto positivo di +€100.000/anno**
- **Calcolo BIA**: $\text{RTO}_{\max} = \text{MTD} - \text{WRT} = 6\text{h} - 2\text{h} = 4\text{h}$. L'Opzione 2 ha $\text{RTO} = 3.5\text{h} \le 4\text{h}$ e $\text{RPO} = 10\text{ min} \le 15\text{ min}$.
- **Calcolo ROI**: Beneficio Opzione 2 = $€300.000 - €40.000 = €260.000$; Valore netto = $€260.000 - €160.000 = \mathbf{+€100.000/\text{anno}}$.
- **Perché i distrattori sono errati**:
  - *A*: Viola gravemente l'MTD (72h + 2h = 74h >> 6h), causando fallimento del business.
  - *C*: Beneficio = $€295.000$, ma ACS = $€320.000 \rightarrow$ ROI netto **negativo (-€25.000/anno)**; spende più del beneficio generato.
  - *D*: Scartata perché esiste una contromisura con forte ROI positivo (+€100.000/anno).
</details>

---

### Domanda 22 (Scenario Architetturale — Dominio 3: Clark-Wilson vs Biba vs Bell-LaPadula)
Un'istituzione finanziaria sta progettando il proprio core banking ledger. I requisiti chiave sono: (1) gli utenti non devono mai poter modificare direttamente i saldi nel database, ma solo tramite procedure applicative certificate e controllate; (2) nessuna singola persona deve poter creare un beneficiario e approvare il bonifico; (3) ogni transazione deve preservare la quadratura contabile. Quale modello formale di sicurezza descrive **esattamente** questi requisiti?
- A) Bell-LaPadula (Simple Security + \*-Property)
- B) Biba (Simple Integrity + \*-Integrity)
- C) Clark-Wilson (Well-Formed Transactions, Transformation Procedures su CDI e Separation of Duties)
- D) Brewer-Nash (Chinese Wall)

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: C) Clark-Wilson (Well-Formed Transactions, Transformation Procedures su CDI e Separation of Duties)**
- **Motivazione**: **Clark-Wilson** è il modello di integrità commerciale per eccellenza: impone che i soggetti accedano ai *Constrained Data Items (CDI)* esclusivamente tramite *Transformation Procedures (TP)* validate (*Well-Formed Transactions*), integrate da *Integrity Verification Procedures (IVP)* e **Separation of Duties**.
- **Perché i distrattori sono errati**:
  - *A*: Bell-LaPadula protegge esclusivamente la **Confidentiality** (modello MAC militare), non l'integrità transazionale.
  - *B*: Biba protegge l'integrità tramite livelli gerarchici (*No Read Down / No Write Up*), ma non definisce transazioni applicative (TP/CDI) né Separation of Duties.
  - *D*: Brewer-Nash previene i conflitti di interesse dinamici tra aziende concorrenti.
</details>

---

### Domanda 23 (Troubleshooting — Dominio 4: VPN IPsec dietro NAT)
Un ingegnere di rete configura un tunnel VPN IPsec site-to-site tra la sede centrale e una nuova filiale connessa dietro un router ISP che esegue **NAT/PAT**. I log del firewall mostrano che la negoziazione IKEv2 si completa, ma tutto il traffico applicativo viene scartato all'arrivo per errore di verifica dell'integrità (*ICV mismatch*). Controllando la configurazione si scopre che il tunnel usa **IPsec AH (Protocollo 51)**. Qual è la causa radice e la soluzione corretta?
- A) AH autentica anche gli header IP esterni, che vengono modificati dal NAT invalidando l'hash; migrare a **IPsec ESP in modalità Tunnel con NAT-T (UDP 4500)**
- B) IKEv2 non supporta il NAT; effettuare il downgrade a IKEv1 Aggressive Mode
- C) Disabilitare il NAT sul router ISP e trasmettere il traffico in chiaro su MPLS
- D) Passare a IPsec AH in modalità Transport mantenendo UDP 500

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: A) AH autentica anche gli header IP esterni, che vengono modificati dal NAT invalidando l'hash; migrare a IPsec ESP in modalità Tunnel con NAT-T (UDP 4500)**
- **Motivazione**: **AH** include gli indirizzi IP esterni nel calcolo dell'ICV: qualsiasi dispositivo NAT lungo il percorso altera l'IP sorgente/destinazione e rompe l'integrità. **ESP Tunnel Mode** + **NAT-Traversal (UDP 4500)** incapsula ESP in UDP, attraversa il NAT senza errori e fornisce inoltre la **confidenzialità** (che AH non offre).
- **Perché i distrattori sono errati**:
  - *B*: IKEv2 supporta nativamente NAT-T; IKEv1 Aggressive Mode è insicuro e deprecato.
  - *C*: MPLS non cifra il traffico e non risolve la confidenzialità end-to-end.
  - *D*: Anche AH in Transport Mode autentica l'header IP e fallisce dietro NAT.
</details>

---

### Domanda 24 (Troubleshooting — Dominio 5: Kerberos v5 in Active Directory)
Dopo una migrazione di rete, gli utenti di una filiale non riescono più ad accedere ai file server e alle applicazioni interne autenticate via Active Directory. Il comando `kinit` restituisce l'errore `Clock skew too great`, mentre su altri host con orario corretto un'applicazione web legacy smette di funzionare dopo l'hardening del KDC che ha disabilitato `RC4-HMAC`. Quali sono le **due** cause radice da risolvere?
- A) Sincronizzare gli host e i KDC tramite **NTP** (scarto massimo Kerberos: **5 minuti**) e aggiornare l'applicazione legacy affinché supporti cifrari **AES-256-CTS-HMAC-SHA1-96** (evitando di riabilitare RC4)
- B) Aumentare la tolleranza di clock skew sul KDC a 24 ore e riabilitare DES/RC4 su tutto il dominio
- C) Sostituire Kerberos con RADIUS sulla LAN interna
- D) Eseguire il doppio reset dell'account `krbtgt` per risolvere il clock skew

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: A) Sincronizzare gli host e i KDC tramite NTP (scarto massimo Kerberos: 5 minuti) e aggiornare l'applicazione legacy affinché supporti cifrari AES-256-CTS-HMAC-SHA1-96 (evitando di riabilitare RC4)**
- **Motivazione**: Kerberos v5 inserisce un timestamp nell'*Authenticator* contro i Replay Attack con tolleranza predefinita di **5 minuti (300s)**, richiedendo **NTP** affidabile. Inoltre, riabilitare RC4 reintrodurrebbe una grave debolezza crittografica (facilità di cracking offline nel *Kerberoasting*): la soluzione corretta è migrare l'app a **AES-256**.
- **Perché i distrattori sono errati**:
  - *B*: Compromette la sicurezza del dominio (replay window enorme + cifrari deboli).
  - *C*: RADIUS non è progettato per sostituire Kerberos nello SSO interno AD/SMB.
  - *D*: Il doppio reset di `krbtgt` serve a invalidare un **Golden Ticket**, non risolve problemi di NTP o enctype.
</details>

---

### Domanda 25 (Scenario Audit & Privacy — Dominio 2 & 6: Riduzione Scope PCI-DSS & Vendor Assurance)
Un'azienda retail archivia attualmente i numeri di carta di credito (PAN) dei clienti in un database interno gestito da 40 server, rendendo costosissimo l'audit annuale **PCI-DSS**. Il management decide di esternalizzare la gestione delle carte a un Payment Service Provider (PSP) esterno. Quale combinazione tecnica e di audit offre la **massima riduzione dello scope PCI-DSS** e la **migliore garanzia indipendente** sul fornitore?
- A) Implementare **Tokenization** (conservando solo token privi di valore matematico internamente) e richiedere al PSP un report **SOC 2 Type 2** + attestazione **PCI-DSS AoC**
- B) Applicare solo Base64 encoding sui PAN interni e richiedere al PSP un report **SOC 3**
- C) Eseguire uno scan di vulnerabilità non autenticato sui server del PSP e firmare un NDA
- D) Richiedere al PSP un report **SOC 1 Type 1** e continuare a salvare i PAN in chiaro nei log applicativi

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: A) Implementare Tokenization (conservando solo token privi di valore matematico internamente) e richiedere al PSP un report SOC 2 Type 2 + attestazione PCI-DSS AoC**
- **Motivazione**: La **Tokenization** sostituisce il PAN con un token casuale non reversibile matematicamente, rimuovendo i sistemi interni dallo **scope PCI-DSS**. Il **SOC 2 Type 2** verifica l'efficacia operativa dei controlli di sicurezza del fornitore su 6–12 mesi (non solo *point-in-time*), integrato dall'Attestation of Compliance (AoC) PCI-DSS.
- **Perché i distrattori sono errati**:
  - *B*: Base64 è una codifica banale, non cifratura/tokenization; SOC 3 è solo una sintesi pubblica di marketing senza dettagli tecnici.
  - *C*: Uno scan non autenticato senza autorizzazione scritta è inadeguato e potenzialmente illegale; non sostituisce un audit indipendente.
  - *D*: SOC 1 riguarda il financial reporting (ICFR) e Type 1 valuta solo il design in un singolo giorno; salvare PAN nei log è una grave violazione PCI-DSS.
</details>

---

### Domanda 26 (PBQ / Scenario Forensics — Dominio 7: Order of Volatility & Malware in Memoria)
Durante un incidente critico su un server Linux di produzione, il SOC rileva un processo malevolo *fileless* che opera interamente in memoria RAM e mantiene connessioni attive verso un server esterno. Si prevede che il caso finirà in un procedimento legale penale. Qual è la sequenza **corretta** delle prime azioni forensi secondo **RFC 3227 (Order of Volatility)**?
- A) 1) Spegnere immediatamente il server staccando l'alimentazione; 2) Smontare il disco; 3) Clonare il disco con write blocker
- B) 1) Isolare il server a livello di rete (senza spegnerlo); 2) Acquisire memoria RAM, processi attivi e tabella connessioni di rete; 3) Acquisire file temporanei e dischi tramite copia bit-a-bit + hash SHA-256 e registrare la **Chain of Custody**
- C) 1) Riavviare il server per terminare il malware fileless; 2) Esportare i log dal SIEM; 3) Formattare il disco
- D) 1) Eseguire un antivirus direttamente sull'originale in produzione per cancellare i file sospetti; 2) Inviare i log via email all'avvocato

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: B) 1) Isolare il server a livello di rete (senza spegnerlo); 2) Acquisire memoria RAM, processi attivi e tabella connessioni di rete; 3) Acquisire file temporanei e dischi tramite copia bit-a-bit + hash SHA-256 e registrare la Chain of Custody**
- **Motivazione**: Secondo l'**Order of Volatility (RFC 3227)**, i dati più volatili (RAM, processi, connessioni) devono essere raccolti **per primi** — specialmente con un malware *fileless* che scomparirebbe allo spegnimento! L'hash **SHA-256** e la **Chain of Custody** garantiscono integrità e ammissibilità in tribunale.
- **Perché i distrattori sono errati**:
  - *A* e *C*: Spegnere o riavviare distrugge irreparabilmente l'evidenza del malware in RAM.
  - *D*: Eseguire tool distruttivi direttamente sul sistema originale altera le prove e compromette l'ammissibilità legale.
</details>

---

### Domanda 27 (Scenario Applicativo & Supply Chain — Dominio 8: Database Inference + DevSecOps)
Un'azienda sanitaria sviluppa internamente una piattaforma di ricerca clinica. Durante una security review emergono due problemi: (1) ricercatori esterni autorizzati a eseguire solo query statistiche aggregate riescono a dedurre la diagnosi di singoli pazienti incrociando filtri per CAP ed età; (2) gli sviluppatori importano liberamente pacchetti open-source senza verifica di vulnerabilità note. Quale coppia di controlli risolve **alla radice** entrambi i problemi?
- A) **Cell suppression / perturbation statistica** (o *Polyinstantiation* in DB multilivello) contro l'**Inference** + **SCA + SBOM** integrati come gate bloccante nella pipeline CI/CD
- B) Aggiungere un WAF davanti al database + eseguire un penetration test Black-Box ogni 18 mesi
- C) Disabilitare l'integrità referenziale sul database + passare dal modello Agile al modello Waterfall
- D) Applicare `SameSite=Strict` ai cookie + cifrare i dischi con AES-256

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: A) Cell suppression / perturbation statistica (o Polyinstantiation in DB multilivello) contro l'Inference + SCA + SBOM integrati come gate bloccante nella pipeline CI/CD**
- **Motivazione**: Dedurre dati riservati da query lecite è un attacco di **Inference**, mitigato limitando la dimensione minima dei set di risultati (*cell suppression*), aggiungendo rumore statistico (*perturbation*) o usando *Polyinstantiation*. La gestione sicura delle dipendenze open-source nell'SDLC richiede **SBOM + SCA** automatizzati in CI/CD (*Shift Left*).
- **Perché i distrattori sono errati**:
  - *B*: Un WAF non ferma query statistiche sintatticamente valide, e un pentest ogni 18 mesi non blocca librerie vulnerabili ad ogni commit.
  - *C*: Rimuovere l'integrità referenziale degrada la consistenza ACID; Waterfall non risolve la supply chain.
  - *D*: `SameSite` mitiga CSRF e la cifratura at-rest non impedisce l'Inference da utenti autorizzati.
</details>

---

### Domanda 28 (Trappola d'Esame CAT — Dominio 1 & 3: ISC2 Code of Ethics & Fail-Safe vs Fail-Secure)
Durante l'ispezione del nuovo data center aziendale, il CISO scopre che il responsabile facility ha configurato le serrature elettromagnetiche delle uscite di emergenza in modalità **Fail Closed (Fail Secure)** affinché restino bloccate in caso di blackout o incendio per evitare furti di server. Il COO insiste nel mantenerle così per ridurre il rischio di furto. Cosa impone l'**ISC2 Code of Ethics** al CISO?
- A) Obbedire al COO perché il Canone 3 impone servizio diligente ai *principals*
- B) Esigere l'immediata riconfigurazione delle porte di emergenza in modalità **Fail Open (Fail Safe)**, escalando fino al Board/autorità di sicurezza sul lavoro se necessario, perché il **Canone 1 (Proteggere la società e la vita umana)** prevale sempre su qualsiasi altro canone o asset
- C) Accettare la configurazione purché il COO firmi un documento di Risk Acceptance
- D) Installare un sistema antincendio a gas CO₂ per compensare il rischio di furto

<details>
<summary>Mostra Risposta e Spiegazione (Mentalità CISSP & Distrattori)</summary>

**Risposta corretta: B) Esigere l'immediata riconfigurazione delle porte di emergenza in modalità Fail Open (Fail Safe), escalando fino al Board/autorità di sicurezza sul lavoro se necessario, perché il Canone 1 (Proteggere la società e la vita umana) prevale sempre su qualsiasi altro canone o asset**
- **Motivazione**: I 4 Canoni dell'**ISC2 Code of Ethics** sono in **ordine gerarchico vincolante**: il **Canone 1 (Protect society, the common good... / Life Safety)** ha priorità assoluta sul Canone 3 (service to principals). Le porte di emergenza devono essere **Fail Open (Fail Safe)** per permettere l'evacuazione in caso di incendio o blackout; i server si proteggono con altri controlli (guardie, telecamere, cifratura at-rest).
- **Perché i distrattori sono errati**:
  - *A*: Viola la gerarchia del Code of Ethics mettendo il Canone 3 sopra il Canone 1.
  - *C*: Nessun dirigente può "accettare il rischio" di intrappolare persone in un incendio: la Life Safety e la legge non sono negoziabili tramite Risk Acceptance!
  - *D*: La CO₂ in locali presidiati è letale e aggrava ulteriormente il pericolo per la vita umana.
</details>
