# Mock Exam AZ-220 — 20 Domande & Scenari Realistici con Soluzioni Dettagliate

> **Istruzioni**: Questo esame simulato riproduce il livello di difficoltà e lo stile ufficiale di **Microsoft Azure IoT Developer Specialty (AZ-220)** (tempo consigliato: **45 minuti**, soglia di superamento consigliata: **17/20 — 85%**). Copre tutti i 5 domini: IoT Hub, DPS, IoT Edge, Data Processing / Digital Twins e Security / Troubleshooting.

---

### Domanda 1 — Scelta del Tier IoT Hub e Cost Optimization (Dominio 1)
Un'azienda agricola deve distribuire 15.000 sensori di umidità del suolo. Ogni sensore invia 20 messaggi JSON al giorno (dimensione 1 KB ciascuno) verso Azure IoT Hub, che li instrada tramite Message Routing verso Azure Blob Storage. Non è richiesto alcun comando cloud-to-device, né gestione di configurazioni remote, né moduli IoT Edge. Quale configurazione di IoT Hub soddisfa i requisiti minimizzando i costi?

- A) 1 unità **Free (F1)**
- B) 1 unità **Basic (B1)**
- C) 1 unità **Standard (S1)**
- D) 2 unità **Basic (B1)**

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) 1 unità Basic (B1)**
- **Spiegazione**:
  - Calcolo volume giornaliero: `15.000 sensori × 20 messaggi/giorno = 300.000 messaggi/giorno`. Ogni messaggio è da 1 KB (< 4 KB di meter chunk su B1/S1, quindi conta 1 messaggio).
  - Una singola unità **Basic B1** supporta fino a **400.000 messaggi/giorno**, supporta D2C telemetry e **Message Routing** verso Blob Storage, e costa molto meno di Standard S1.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Free F1 ha un limite rigido di soli **8.000 messaggi/giorno** (e non è adatto alla produzione).
    - *C)* Standard S1 ha funzionalità bidirezionali (Twins, C2D, Direct Methods, IoT Edge) non richieste, aumentando inutilmente i costi.
    - *D)* 2 unità B1 (800.000 msg/giorno) sono sovradimensionate rispetto ai 300.000 msg/giorno richiesti.
</details>

---

### Domanda 2 — Body-Based Message Routing che Non Effettua Match (Dominio 1)
Hai configurato una rotta di Message Routing su IoT Hub con query `$body.temperature > 85` verso una Service Bus Queue. I dispositivi inviano payload validi `{"temperature": 92.5}`, ma tutti i messaggi finiscono nella **Fallback Route** invece che nella Service Bus Queue. Qual è la causa più probabile?

- A) Le query `$body.*` sono supportate solo su IoT Hub Standard S2 o superiore.
- B) I dispositivi non stanno impostando le system properties `contentType = "application/json"` e `contentEncoding = "utf-8"`.
- C) Le Service Bus Queues non supportano il routing basato sul body del messaggio.
- D) La sintassi corretta per accedere al body è `$payload.temperature > 85`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) I dispositivi non stanno impostando le system properties `contentType = "application/json"` e `contentEncoding = "utf-8"`.**
- **Spiegazione**:
  - IoT Hub valuta le query sul body (`$body.*`) **solo** se il messaggio dichiara esplicitamente `contentType=application/json` **e** `contentEncoding=utf-8` (o `utf-16`/`utf-32`) nelle system properties. Senza questi header, il body è trattato come opaco (binario) e la query fallisce silenziosamente inviando il messaggio alla Fallback Route.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Il body routing funziona su tutti i tier (F1, B1–B3, S1–S3).
    - *C)* Service Bus Queues (senza sessioni/duplicate detection) supportano pienamente le query su `$body`.
    - *D)* Il prefisso ufficiale è `$body.`, non `$payload.`.
</details>

---

### Domanda 3 — Firewall Aziendale e Direct Methods (Dominio 1)
Un parco di dispositivi Linux dietro un firewall aziendale molto restrittivo può aprire connessioni outbound **solo sulla porta TCP 443**. I dispositivi devono inviare telemetria ogni 30 secondi e rispondere in tempo reale a **Direct Methods** invocati dal backend cloud. Quale protocollo devi configurare nell'Azure IoT Device SDK?

- A) HTTPS 1.1
- B) MQTT su porta 8883
- C) MQTT over WebSockets (porta 443)
- D) AMQP su porta 5671

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **C) MQTT over WebSockets (porta 443)**
- **Spiegazione**:
  - **MQTT over WebSockets** (o AMQP over WebSockets) utilizza la porta TCP **443** attraversando firewall/proxy HTTPS, mantenendo al contempo una connessione bidirezionale persistente necessaria per **Direct Methods** e notifiche push di **Device Twin**.
  - **Perché gli altri distrattori sono errati**:
    - *A)* **HTTPS 1.1 NON supporta Direct Methods** né notifiche push delle Desired Properties.
    - *B) e D)* Le porte `8883` (MQTT nativo) e `5671` (AMQP nativo) sono bloccate dal firewall aziendale.
</details>

---

### Domanda 4 — Confronto Pattern di Comunicazione Cloud-to-Device (Dominio 1)
Un operatore deve aggiornare l'intervallo di campionamento (`telemetryIntervalSec`) su 5.000 sensori alimentati a batteria che rimangono in deep-sleep per il 95% del tempo e si connettono solo 2 volte al giorno. Inoltre l'operatore deve poter interrogare il cloud per sapere quali sensori hanno già applicato il nuovo intervallo. Quale primitiva di IoT Hub devi usare?

- A) Direct Methods
- B) Device Twin (Desired & Reported Properties)
- C) Cloud-to-Device (C2D) Messages con TTL di 48 ore
- D) File Upload Notifications

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Device Twin (Desired & Reported Properties)**
- **Spiegazione**:
  - Il **Device Twin** persiste lo stato desiderato (`properties.desired`) sul cloud indipendentemente dal fatto che il dispositivo sia online o offline. Al risveglio, il sensore legge la desired property, applica la configurazione e aggiorna `properties.reported`, permettendo query SQL aggregate sul cloud.
  - **Perché gli altri distrattori sono errati**:
    - *A)* I Direct Methods richiedono che il dispositivo sia **online** al momento dell'invocazione (altrimenti `404103`).
    - *C)* I messaggi C2D sono pensati per comandi one-way asincroni, non mantengono uno stato persistente interrogabile con query IoT Hub e scadono dopo il TTL (max 48h).
    - *D)* File Upload è solo per trasferire file binari dal dispositivo a Blob Storage.
</details>

---

### Domanda 5 — Message Enrichment dal Device Twin (Dominio 1)
Un team di analytics vuole che ogni messaggio di telemetria instradato verso Azure Data Lake Storage Gen2 includa automaticamente la proprietà applicativa `factoryId` presa dai metadati cloud del dispositivo, senza dover modificare il firmware dei 10.000 dispositivi già installati sul campo. Quale funzionalità di IoT Hub risolve il requisito?

- A) Aggiungere una regola di Message Routing con `SELECT $twin.tags.factoryId`
- B) Configurare un **Message Enrichment** con chiave `factoryId` e valore `$twin.tags.factoryId` associato all'endpoint Storage
- C) Abilitare Azure Stream Analytics per interrogare l'Identity Registry ad ogni messaggio
- D) Scrivere `factoryId` nelle `properties.reported` del Device Twin

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Configurare un Message Enrichment con chiave `factoryId` e valore `$twin.tags.factoryId` associato all'endpoint Storage**
- **Spiegazione**:
  - **Message Enrichment** permette di iniettare fino a 10 proprietà applicative in ogni messaggio instradato, estraendo dinamicamente valori dai `tags` o `properties` del Device Twin (`$twin.tags.factoryId`) senza toccare il firmware.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Le query di Message Routing filtrano soltanto (clausola booleana `WHERE`), non supportano trasformazioni `SELECT`.
    - *C)* ASA non interroga direttamente l'Identity Registry di IoT Hub per ogni evento e aggiungerebbe costi/latenza inutili.
    - *D)* Le `properties.reported` sono scritte **dal dispositivo** (richiederebbe modifica firmware), non dal cloud.
</details>

---

### Domanda 6 — DPS Attestation con Hardware TPM 2.0 (Dominio 2)
Stai progettando il provisioning zero-touch tramite **Azure IoT Hub DPS** per 2.000 gateway industriali dotati di chip hardware **TPM 2.0**. Il team di sicurezza richiede di usare l'attestation TPM 2.0 nativa. Quale tipo di enrollment devi configurare in DPS?

- A) Un singolo Group Enrollment con attestation TPM 2.0
- B) Un Individual Enrollment per ciascun dispositivo usando la sua Endorsement Key (EK) pubblica
- C) Un Group Enrollment X.509 associato alla Endorsement Key del TPM
- D) Un Group Enrollment Symmetric Key con chiave derivata dall'EK del TPM

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Un Individual Enrollment per ciascun dispositivo usando la sua Endorsement Key (EK) pubblica**
- **Spiegazione**:
  - In Azure DPS, l'attestation **TPM 2.0 è supportata ESCLUSIVAMENTE tramite Individual Enrollment** (poiché ogni chip TPM possiede una Endorsement Key univoca generata in fabbrica che non appartiene a una catena CA condivisa).
  - **Perché gli altri distrattori sono errati**:
    - *A)* DPS non supporta Group Enrollment per TPM 2.0.
    - *C) e D)* Mescolano meccanismi incompatibili e non utilizzano l'attestation TPM 2.0 nativa richiesta.
</details>

---

### Domanda 7 — Revoca di un Singolo Dispositivo in un Group Enrollment X.509 (Dominio 2)
Una flotta di 50.000 contatori smart utilizza un **Group Enrollment X.509** in DPS basato su una Intermediate CA verificata. Uno dei contatori (`meter-9941`) viene rubato e sospettato di manomissione. Devi impedire immediatamente che `meter-9941` possa fare nuovamente provisioning tramite DPS, senza impattare gli altri 49.999 dispositivi. Cosa devi fare?

- A) Eliminare la Intermediate CA da DPS e riemettere i certificati per tutti i 49.999 dispositivi
- B) Creare un **Individual Enrollment** in DPS per il certificato leaf di `meter-9941` con `provisioningStatus` impostato su **Disabled** (e disabilitare il device in IoT Hub)
- C) Impostare la Reprovisioning Policy del Group Enrollment su `never`
- D) Aggiungere `meter-9941` a una IP Filter Rule su DPS

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Creare un Individual Enrollment in DPS per il certificato leaf di `meter-9941` con `provisioningStatus` impostato su Disabled (e disabilitare il device in IoT Hub)**
- **Spiegazione**:
  - In DPS, un **Individual Enrollment ha sempre precedenza** su un Group Enrollment. Creando un Individual Enrollment disabilitato per quel certificato leaf specifico, DPS bloccherà il provisioning del singolo dispositivo compromesso lasciando intatto il resto della flotta.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Impatterebbe l'intera flotta di 49.999 dispositivi sani.
    - *C)* Impedirebbe il reprovisioning per tutti i dispositivi del gruppo, non bloccherebbe il dispositivo rubato.
    - *D)* I contatori possono avere IP dinamici (es. rete cellulare), il blocco IP è inefficace.
</details>

---

### Domanda 8 — DPS Custom Allocation Policy & Reprovisioning Multi-Tenant (Dominio 2)
Un produttore OEM vende dispositivi medici a diversi ospedali (multi-tenant). Durante il provisioning DPS, ogni dispositivo invia nel `customPayload` il codice ospedale (es. `{"hospitalId":"HOSP-IT-04"}`) e deve essere assegnato all'IoT Hub dedicato a quell'ospedale. Inoltre, se un dispositivo viene venduto a un altro ospedale, deve essere riassegnato perdendo completamente lo stato e i tag del vecchio ospedale. Quale combinazione di configurazioni DPS devi scegliere?

- A) Allocation Policy: **Lowest Latency**; Reprovisioning Policy: `reprovisionandmigratedata`
- B) Allocation Policy: **Custom (Azure Function)**; Reprovisioning Policy: `reprovisionandresetdata`
- C) Allocation Policy: **Evenly Weighted Distribution**; Reprovisioning Policy: `reprovisionandresetdata`
- D) Allocation Policy: **Custom (Azure Function)**; Reprovisioning Policy: `reprovisionandmigratedata`

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Allocation Policy: Custom (Azure Function); Reprovisioning Policy: `reprovisionandresetdata`**
- **Spiegazione**:
  - Solo la **Custom Allocation Policy (Azure Function Webhook)** può leggere `customPayload` (`hospitalId`) e selezionare programmaticamente l'IoT Hub del tenant corretto.
  - **`reprovisionandresetdata`** garantisce che, al cambio di ospedale/tenant, il vecchio Device Twin venga eliminato e ricreato pulito dall'`initialTwin`, evitando data leakage tra clienti.
  - **Perché gli altri distrattori sono errati**:
    - *A) e C)* Lowest Latency ed Evenly Weighted non possono ispezionare `customPayload` per instradare per tenant.
    - *D)* `reprovisionandmigratedata` migrerebbe i dati/tag del vecchio ospedale sul nuovo IoT Hub, violando l'isolamento multi-tenant.
</details>

---

### Domanda 9 — Proof-of-Possession (PoP) di una CA su DPS (Dominio 2)
Hai caricato il certificato pubblico `corp-root-ca.pem` in DPS e generato il Verification Code `7F8E9D0C1B2A3F4E5D6C7B8A9F0E1D2C`. Quale passo devi eseguire con OpenSSL per completare la verifica della CA?

- A) Calcolare l'HMAC-SHA256 del Verification Code usando la chiave pubblica della CA
- B) Generare un certificato X.509 con Subject Common Name (`CN`) uguale al Verification Code, firmarlo con la chiave privata di `corp-root-ca`, e caricarlo su DPS
- C) Incollare il Verification Code come estensione SAN del certificato `corp-root-ca.pem` e ricaricarlo
- D) Creare un Individual Enrollment con `registrationId` uguale al Verification Code

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Generare un certificato X.509 con Subject Common Name (`CN`) uguale al Verification Code, firmarlo con la chiave privata di `corp-root-ca`, e caricarlo su DPS**
- **Spiegazione**:
  - La procedura di **Proof-of-Possession (PoP)** in DPS/IoT Hub dimostra che possiedi la chiave privata della CA firmando un certificato leaf il cui `CN` coincide esattamente con il Verification Code emesso da DPS.
  - **Perché gli altri distrattori sono errati**:
    - *A)* HMAC-SHA256 serve per derivare chiavi simmetriche nei Group Enrollment Symmetric Key, non per X.509 PoP.
    - *C)* Non si modifica il certificato Root CA originale; si emette un certificato di verifica firmato da esso.
    - *D)* Non riguarda gli Individual Enrollment.
</details>

---

### Domanda 10 — Priorità Conflittuali in Automatic Device Management vs `edgeHub` Routes (Dominio 2 & 3)
Hai due scenari distinti:
1. Due configurazioni **Automatic Device Management (ADM)** su IoT Hub (`cfg-A` con `priority: 10`, `cfg-B` con `priority: 30`) targettizzano lo stesso dispositivo modificando la stessa desired property.
2. Due **route di `edgeHub`** in un Deployment Manifest IoT Edge (`route-X` con `priority: 0`, `route-Y` con `priority: 2`) inviano messaggi verso `$upstream` dopo una disconnessione offline.

Quale configurazione ADM prevale e quale route `edgeHub` viene trasmessa per prima?

- A) Prevale `cfg-A` (priority 10); viene trasmessa prima `route-X` (priority 0)
- B) Prevale `cfg-B` (priority 30); viene trasmessa prima `route-X` (priority 0)
- C) Prevale `cfg-B` (priority 30); viene trasmessa prima `route-Y` (priority 2)
- D) Prevale `cfg-A` (priority 10); viene trasmessa prima `route-Y` (priority 2)

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Prevale `cfg-B` (priority 30); viene trasmessa prima `route-X` (priority 0)**
- **Spiegazione**:
  - Classica trappola AZ-220! Le due convenzioni sono **opposte**:
    - In **ADM / IoT Edge Automatic Deployments**, il numero **più alto** ha priorità maggiore (`30 > 10`).
    - Nelle **route di `edgeHub`**, il numero **più basso** ha priorità maggiore (`0` è la massima priorità, prima di `1`, `2`, ecc.).
  - **Perché gli altri distrattori sono errati**: *A)*, *C)* e *D)* invertono almeno una delle due regole ufficiali Microsoft.
</details>

---

### Domanda 11 — Store-and-Forward Persistente su Azure IoT Edge (Dominio 3)
Un gateway Azure IoT Edge su una nave cargo perde connessione satellitare per 48 ore e subisce un riavvio improvviso per calo di tensione. Al riavvio, tutti i messaggi accumulati offline da `edgeHub` risultano persi, nonostante `storeAndForwardConfiguration.timeToLiveSecs` fosse impostato a `259200` (72 ore). Cosa mancava nel Deployment Manifest?

- A) Impostare `restartPolicy: "on-unhealthy"` su `edgeHub`
- B) Montare un volume host persistente tramite `HostConfig.Binds` su `edgeHub` e impostare la variabile d'ambiente `storageFolder`
- C) Abilitare `OptimizeForPerformance = false` su `edgeAgent`
- D) Cambiare il protocollo di `edgeHub` da AMQP a HTTPS

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Montare un volume host persistente tramite `HostConfig.Binds` su `edgeHub` e impostare la variabile d'ambiente `storageFolder`**
- **Spiegazione**:
  - Di default `edgeHub` memorizza lo store locale nel filesystem effimero del container: se il container viene ricreato o l'host riavviato in modo anomalo senza volume host montato, i dati vanno persi. Configurando `HostConfig.Binds` + `env.storageFolder` su disco host persistente si garantisce la durabilità offline.
  - **Perché gli altri distrattori sono errati**:
    - *A)* `restartPolicy` controlla solo il riavvio del container, non la persistenza su disco.
    - *C)* `OptimizeForPerformance` riduce l'uso di RAM in `edgeHub` (non `edgeAgent`), non risolve la perdita di filesystem effimero.
    - *D)* Il protocollo di trasporto non influisce sulla persistenza locale.
</details>

---

### Domanda 12 — Nested IoT Edge (ISA-95 / Purdue) e Pull delle Immagini Docker (Dominio 3)
In uno stabilimento conforme a **ISA-95 / Purdue**, i nodi IoT Edge di **Level 3** non hanno accesso a Internet e comunicano solo con il nodo parent di **Level 4** (DMZ). La telemetria fluisce correttamente da L3 → L4 → IoT Hub, ma quando distribuisci un nuovo modulo custom su L3, `edgeAgent` fallisce il pull dell'immagine da Azure Container Registry (ACR). Quale architettura devi implementare?

- A) Aprire la porta 443 in uscita dal firewall di Level 3 direttamente verso `*.azurecr.io`
- B) Distribuire il modulo **Azure IoT Edge API Proxy** sul nodo parent di **Level 4** e referenziare l'immagine nel manifest di Level 3 con `$upstream:443/<repo>/<image>:<tag>`
- C) Configurare `edgeHub` su Level 4 come Docker Registry mirror abilitando la porta 5000
- D) Caricare il file `.tar` dell'immagine Docker tramite IoT Hub File Upload

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Distribuire il modulo Azure IoT Edge API Proxy sul nodo parent di Level 4 e referenziare l'immagine nel manifest di Level 3 con `$upstream:443/<repo>/<image>:<tag>`**
- **Spiegazione**:
  - Nelle topologie **Nested IoT Edge**, il modulo ufficiale **Azure IoT Edge API Proxy** eseguito sul layer superiore funge da reverse proxy HTTP/HTTPS verso ACR/MCR e Azure Storage per i nodi figli isolati da Internet, risolvendo `$upstream:443` verso il `parent_hostname`.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Viola il requisito di isolamento di rete Purdue Level 3.
    - *C)* `edgeHub` è un broker MQTT/AMQP per messaggi IoT, non fa da Docker Registry proxy.
    - *D)* IoT Hub File Upload è unidirezionale (device → cloud) e non distribuisce immagini container.
</details>

---

### Domanda 13 — Sintassi Route `edgeHub` per Dispositivi Downstream (Dominio 3)
Un dispositivo Azure IoT Edge agisce da **Transparent Gateway** per 50 sensori downstream. Vuoi instradare **solo** i messaggi provenienti dai dispositivi downstream (escludendo i messaggi generati dai moduli Edge locali) verso l'input `rawIn` del modulo `edgeFilter`. Quale route di `$edgeHub` è corretta?

- A) `FROM /messages/* WHERE NOT IS_DEFINED($connectionModuleId) INTO BrokeredEndpoint("/modules/edgeFilter/inputs/rawIn")`
- B) `FROM /messages/modules/* INTO BrokeredEndpoint("/modules/edgeFilter/inputs/rawIn")`
- C) `FROM /messages/* WHERE IS_DEFINED($connectionDeviceId) INTO $upstream`
- D) `FROM /messages/downstream/* INTO BrokeredEndpoint("/modules/edgeFilter/inputs/rawIn")`

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **A) `FROM /messages/* WHERE NOT IS_DEFINED($connectionModuleId) INTO BrokeredEndpoint("/modules/edgeFilter/inputs/rawIn")`**
- **Spiegazione**:
  - I messaggi provenienti da moduli Edge hanno sempre valorizzata la system property `$connectionModuleId`, mentre i messaggi dei **dispositivi downstream** non hanno `$connectionModuleId` definita. Pertanto `WHERE NOT IS_DEFINED($connectionModuleId)` seleziona esattamente i dispositivi downstream!
  - **Perché gli altri distrattori sono errati**:
    - *B)* `/messages/modules/*` seleziona solo i moduli Edge, escludendo i dispositivi downstream.
    - *C)* Instrada verso `$upstream` (cloud) e include anche i moduli Edge (che hanno anch'essi `$connectionDeviceId`).
    - *D)* `/messages/downstream/*` non è una sintassi valida in `edgeHub`.
</details>

---

### Domanda 14 — Azure Stream Analytics: Scelta della Windowing Function (Dominio 4)
Devi scrivere una query **Azure Stream Analytics (ASA)** che analizzi un flusso di eventi di vibrazione da motori industriali. Il requisito è: *"Calcolare la media della vibrazione degli ultimi 60 secondi, aggiornando ed emettendo il risultato ogni 10 secondi"*. Quale clausola `GROUP BY` devi usare?

- A) `GROUP BY DeviceId, TumblingWindow(second, 60)`
- B) `GROUP BY DeviceId, HoppingWindow(second, 60, 10)`
- C) `GROUP BY DeviceId, SlidingWindow(second, 60)`
- D) `GROUP BY DeviceId, SessionWindow(second, 10, 60)`

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) `GROUP BY DeviceId, HoppingWindow(second, 60, 10)`**
- **Spiegazione**:
  - **`HoppingWindow(timeunit, windowsize, hopsize)`** genera finestre sovrapposte di durata fissa (`60s`) che avanzano a intervalli regolari (`10s`), emettendo un output ogni 10 secondi sulla finestra degli ultimi 60 secondi.
  - **Perché gli altri distrattori sono errati**:
    - *A)* `TumblingWindow(second, 60)` emette un risultato solo ogni 60 secondi (finestre non sovrapposte).
    - *C)* `SlidingWindow(second, 60)` emette un risultato ogni volta che un evento entra o esce dalla finestra, non a intervalli fissi di 10 secondi.
    - *D)* `SessionWindow` raggruppa burst di eventi separati da gap di inattività.
</details>

---

### Domanda 15 — Scalabilità e Parallelizzazione di Azure Stream Analytics (Dominio 4)
Un job Azure Stream Analytics legge telemetria da un IoT Hub con **16 partizioni D2C**. Hai aumentato le Streaming Units (SU) del job da 6 SU a 24 SU, ma il job non scala e l'utilizzo SU rimane bloccato con ritardi (watermark delay) crescenti. Analizzando la query noti `SELECT DeviceId, AVG(Temp) FROM IoTHubInput GROUP BY DeviceId, TumblingWindow(second, 30)`. Come risolvi il collo di bottiglia?

- A) Convertire l'output in Avro invece di JSON
- B) Aggiungere **`PARTITION BY PartitionId`** nella query (`FROM IoTHubInput PARTITION BY PartitionId` e `GROUP BY PartitionId, DeviceId, TumblingWindow(second, 30)`)
- C) Ridurre il numero di partizioni dell'IoT Hub da 16 a 4
- D) Sostituire `TumblingWindow` con `SlidingWindow`

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Aggiungere `PARTITION BY PartitionId` nella query (`FROM IoTHubInput PARTITION BY PartitionId` e `GROUP BY PartitionId, DeviceId, TumblingWindow(second, 30)`)**
- **Spiegazione**:
  - Senza `PARTITION BY PartitionId`, ASA deve fondere tutte le 16 partizioni su un unico nodo di calcolo (limite ~6 SU), impedendo la parallelizzazione. Aggiungendo `PARTITION BY PartitionId` (dato che IoT Hub garantisce che tutti i messaggi di un `DeviceId` finiscano nella stessa partizione), ASA elabora le 16 partizioni in parallelo sfruttando tutte le 24 SU.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Il formato di output non elimina il bottleneck di unione delle partizioni.
    - *C)* Non è nemmeno possibile modificare il numero di partizioni di un IoT Hub dopo la creazione!
    - *D)* `SlidingWindow` è ancora più onerosa computazionalmente e non parallelizza il job.
</details>

---

### Domanda 16 — Azure Digital Twins: DTDL & Ingestion Pipeline (Dominio 4)
Stai modellando uno smart building con **Azure Digital Twins (ADT)**. Un modello `Room` (`dtmi:com:building:Room;1`) deve:
1. Conservare lo stato corrente della temperatura (`temperature`) interrogabile via ADT Query API.
2. Collegarsi a più istanze del modello `Sensor` esistenti come twin separati nel grafo.
3. Ricevere aggiornamenti live dalla telemetria in arrivo su **Azure IoT Hub**.

Quale combinazione di elementi DTDL e architettura di ingestion è corretta?

- A) `temperature` come **Telemetry**, collegamento come **Component**; ingestion diretta IoT Hub → ADT nativa
- B) `temperature` come **Property**, collegamento come **Relationship**; ingestion tramite **IoT Hub → Event Grid → Azure Function → ADT API**
- C) `temperature` come **Property**, collegamento come **Component**; ingestion tramite **IoT Hub → Logic App → Blob Storage → ADT**
- D) `temperature` come **Telemetry**, collegamento come **Relationship**; ingestion tramite **IoT Hub → Event Grid → Azure Function → ADT API**

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) `temperature` come Property, collegamento come Relationship; ingestion tramite IoT Hub → Event Grid → Azure Function → ADT API**
- **Spiegazione**:
  - In **DTDL**, solo le **`Property`** sono persistite nello stato del twin e interrogabili tramite Query API (le `Telemetry` sono eventi transienti non salvati).
  - Per collegare **twin separati** nel grafo si usa **`Relationship`** (un `Component` è una composizione inline priva di twin separato).
  - ADT non ha un endpoint di ingestion diretto da IoT Hub: il pattern standard è **IoT Hub → Event Grid (`DeviceTelemetry`) → Azure Function → ADT `UpdateDigitalTwinAsync`**.
  - **Perché gli altri distrattori sono errati**: *A)*, *C)* e *D)* sbagliano almeno uno tra Property/Telemetry, Relationship/Component o pipeline di ingestion.
</details>

---

### Domanda 17 — Sicurezza Zero-Trust & Eliminazione Shared Access Keys (Dominio 5)
Un audit di sicurezza impone che nessun servizio backend (Azure Functions, Stream Analytics, Web App) utilizzi più Connection String o Shared Access Policies (`iothubowner`/`service`) per accedere a IoT Hub, e che nessun traffico verso IoT Hub transiti su Internet pubblico. Quali azioni devi combinare?

- A) Creare una SAS policy custom per ogni servizio e abilitare IP Filter Rules
- B) Abilitare **Managed Identity + Microsoft Entra ID RBAC** (`IoT Hub Data Contributor`) sui servizi backend, impostare `disableLocalAuth = true`, configurare **Azure Private Endpoint** con Private DNS Zone `privatelink.azure-devices.net` e impostare `publicNetworkAccess = Disabled`
- C) Passare a certificati X.509 self-signed per le Azure Functions e aprire la porta 8883 sul NSG
- D) Abilitare Microsoft Defender for IoT Micro Agent sulle Azure Functions

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Abilitare Managed Identity + Microsoft Entra ID RBAC (`IoT Hub Data Contributor`) sui servizi backend, impostare `disableLocalAuth = true`, configurare Azure Private Endpoint con Private DNS Zone `privatelink.azure-devices.net` e impostare `publicNetworkAccess = Disabled`**
- **Spiegazione**:
  - **Managed Identity + RBAC** elimina completamente i segreti/SAS token sul service plane; `disableLocalAuth = true` impedisce l'uso di Shared Access Policies; **Private Endpoint + `publicNetworkAccess = Disabled`** garantisce traffico 100% privato sulla VNet/backbone Azure.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Continua a usare SAS key e mantiene l'endpoint pubblico.
    - *C)* I certificati X.509 sono per l'autenticazione dei dispositivi (data plane), non per il RBAC dei servizi Azure PaaS.
    - *D)* Il Micro Agent è per dispositivi IoT Linux/RTOS, non per Azure Functions.
</details>

---

### Domanda 18 — Microsoft Defender for IoT in Ambiente Industriale OT Legacy (Dominio 5)
Un'azienda manifatturiera vuole rilevare anomalie di rete, scansioni di porte e comandi Modbus/S7comm non autorizzati su una linea di produzione con PLC Siemens legacy del 2008. I PLC non supportano l'installazione di alcun software di terze parti e qualsiasi traffico attivo (port scanning) potrebbe causare il blocco della linea. Quale soluzione Microsoft devi raccomandare?

- A) Microsoft Defender for IoT **Micro Agent** compilato per i PLC
- B) Microsoft Defender for IoT **OT Network Sensor (Agentless)** collegato a una porta **SPAN / Mirror / TAP** dello switch industriale
- C) Azure IoT Hub Diagnostic Settings con categoria `Connections`
- D) Azure Firewall con IDPS attivo inline davanti ai PLC

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Microsoft Defender for IoT OT Network Sensor (Agentless) collegato a una porta SPAN / Mirror / TAP dello switch industriale**
- **Spiegazione**:
  - Il sensore **Agentless OT** di Defender for IoT esegue **Deep Packet Inspection (DPI) completamente passiva** su una copia del traffico (SPAN/TAP), supportando nativamente protocolli industriali come Modbus, S7comm, DNP3, BACnet e OPC-UA con **impatto zero** sui PLC legacy.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Impossibile installare agent su PLC legacy chiusi.
    - *C)* I PLC OT non sono connessi direttamente a IoT Hub e i log `Connections` non fanno DPI Modbus/S7comm.
    - *D)* Un firewall inline introduce latenza e punto di guasto critico su reti OT real-time.
</details>

---

### Domanda 19 — Troubleshooting Codice Errore `401003` Dopo Blackout (Dominio 5)
Dopo un blackout elettrico in un impianto remoto, 300 sensori IoT basati su microcontrollori (privi di batteria RTC) si riavviano e tentano di riconnettersi a IoT Hub usando **SAS Token**. Nei Diagnostic Logs (`Connections`) di IoT Hub compaiono migliaia di errori **`401003 IoTHubUnauthorized`**, sebbene le chiavi simmetriche dei dispositivi non siano cambiate e risultino `enabled`. Qual è la causa principale e la soluzione?

- A) Superamento della quota messaggi giornaliera; aumentare le unità S1
- B) **Clock skew** (orologio interno dei dispositivi resettato al 1970/epoch) che genera SAS Token con timestamp `se` già scaduto; configurare la sincronizzazione **NTP** all'avvio prima di generare il SAS Token
- C) I dispositivi stanno usando MQTT 3.1.1 invece di AMQP 1.0
- D) Il certificato root Baltimore/DigiCert Global Root G2 è scaduto sul cloud

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Clock skew (orologio interno dei dispositivi resettato al 1970/epoch) che genera SAS Token con timestamp `se` già scaduto; configurare la sincronizzazione NTP all'avvio prima di generare il SAS Token**
- **Spiegazione**:
  - Un SAS Token contiene il campo `se` (Unix timestamp di scadenza) calcolato dall'orologio locale del dispositivo. Se il microcontrollore senza batteria RTC si resetta dopo un blackout, il timestamp `se` risulta nel passato (> 15 min di skew) e IoT Hub rifiuta la connessione con **`401003 IoTHubUnauthorized`**.
  - **Perché gli altri distrattori sono errati**:
    - *A)* Il superamento quota restituisce **`403002 IoTHubQuotaExceeded`**, non `401003`.
    - *C)* MQTT 3.1.1 è pienamente supportato con SAS Token.
    - *D)* Un errore TLS causerebbe fallimento dell'handshake SSL prima ancora della valutazione applicativa `401003`.
</details>

---

### Domanda 20 — Accesso SSH Remoto su Dispositivi Edge Dietro NAT (Dominio 5)
I tecnici devono collegarsi via **SSH (porta 22)** a dispositivi IoT Edge dislocati presso clienti terzi per fare troubleshooting di emergenza. Le policy di sicurezza dei clienti vietano rigorosamente di aprire qualsiasi porta inbound sui loro firewall e non esiste una VPN Site-to-Site. Quale funzionalità di Azure IoT Hub abilita questo scenario?

- A) Direct Methods con payload bash
- B) **Azure IoT Hub Device Streams**
- C) Cloud-to-Device (C2D) Messages su porta 22
- D) IoT Hub File Upload

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Azure IoT Hub Device Streams**
- **Spiegazione**:
  - **Azure IoT Hub Device Streams** (disponibile su Standard Tier) stabilisce un tunnel TCP sicuro attraverso IoT Hub usando **solo connessioni outbound sulla porta 443 (WebSockets)** sia dal dispositivo che dal client del tecnico, permettendo sessioni SSH/RDP senza esporre alcuna porta inbound sul firewall del cliente.
  - **Perché gli altri distrattori sono errati**:
    - *A)* I Direct Methods sono chiamate JSON singole con timeout 5–300s, non offrono una sessione TCP/SSH interattiva.
    - *C)* C2D è unidirezionale asincrono e non opera su porta 22.
    - *D)* File Upload serve solo a caricare file verso Blob Storage.
</details>

---

## Tabella di Autovalutazione

| Punteggio | Esito | Azione Consigliata |
| :---: | :---: | :--- |
| **18–20 / 20** | **Pronto per l'esame AZ-220** | Ripasso finale dello Study Guide PDF e prenotazione esame |
| **14–17 / 20** | **Quasi pronto** | Rileggi i box *Trappola d'esame* nei capitoli dove hai commesso errori |
| **< 14 / 20** | **Consolidamento necessario** | Ripeti i 3 laboratori pratici (`labs/`) e rivedi i capitoli 1–5 |
