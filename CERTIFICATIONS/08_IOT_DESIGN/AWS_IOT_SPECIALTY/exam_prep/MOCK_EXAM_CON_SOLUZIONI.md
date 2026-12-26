# Mock Exam — AWS IoT Architecture & Specialty Engineering (20 Scenari con Soluzioni)

Simulazione d'esame ad alta difficoltà allineata ai 5 domini ufficiali (**Passing Score consigliato: ≥ 85%**, cioè almeno 17/20 risposte corrette). Ogni domanda include uno scenario realistico, la **Risposta Corretta** e la **Spiegazione dettagliata** del perché l'opzione giusta è corretta e i distrattori sono errati.

---

## Dominio 1 — AWS IoT Core, Connettività & Provisioning (Domande 1–5)

### Domanda 1 — Firewall aziendale e mTLS su porta 443
Un'azienda manifatturiera deve collegare 5.000 gateway industriali ad AWS IoT Core usando **autenticazione X.509 mTLS** e comunicazione bidirezionale MQTT. Tuttavia, il firewall corporate dei clienti consente solo traffico HTTPS in uscita sulla **porta TCP 443** e blocca la porta 8883. Quale soluzione architetturale soddisfa i requisiti con il minor impatto applicativo?

- A) Usare MQTT over WebSockets sulla porta 443 autenticandosi con certificati X.509 mTLS.
- B) Usare **MQTT over TLS sulla porta 443 abilitando l'estensione TLS ALPN con protocollo `x-amzn-mqtt-ca`**.
- C) Usare il protocollo HTTPS sulla porta 443 per publish e long-polling subscribe.
- D) Distribuire un Network Load Balancer davanti ad AWS IoT Core per fare port-forwarding da 443 a 8883.

> **Risposta Corretta: B**
> **Spiegazione**: AWS IoT Core supporta nativamente **MQTT over TLS sulla porta 443** con autenticazione X.509 mTLS quando il client invia l'estensione **TLS ALPN** impostata su `x-amzn-mqtt-ca` (e SNI).
> - **A è errata**: MQTT over WebSockets su AWS IoT Core supporta IAM SigV4, Cognito o Custom Authorizers, **non** certificati client X.509 mTLS.
> - **C è errata**: HTTPS su AWS IoT Core è *publish-only* (`POST /topics/...`) e non supporta `Subscribe`.
> - **D è errata**: non necessario e introduce complessità/costi inutili, oltre a rompere la terminazione mTLS diretta di IoT Core.

---

### Domanda 2 — JITP vs JITR con verifica ERP esterna
Un produttore di contatori intelligenti firma i certificati X.509 dei dispositivi in fabbrica con la propria **CA privata aziendale**, registrata su AWS IoT Core con auto-registration attiva. Alla prima connessione del contatore, prima di attivare il certificato e creare il Thing, è obbligatorio interrogare un'API REST del sistema **ERP aziendale** per verificare che il numero di serie sia stato venduto e non risulti rubato. Quale meccanismo devi implementare?

- A) Just-in-Time Provisioning (JITP) con Provisioning Template JSON.
- B) **Just-in-Time Registration (JITR)** con una IoT Rule sul topic `$aws/events/certificates/registered/<caCertificateId>` che invoca una **AWS Lambda** per interrogare l'ERP e chiamare `UpdateCertificate(ACTIVE)`, `CreateThing` e `AttachPolicy`.
- C) Bulk Registration (`StartThingRegistrationTask`) all'arrivo del primo pacchetto MQTT.
- D) Fleet Provisioning by Trusted User tramite Amazon Cognito.

> **Risposta Corretta: B**
> **Spiegazione**: **JITR** pubblica un evento sul topic `$aws/events/certificates/registered/<caCertificateId>` quando un certificato firmato dalla CA registrata si connette per la prima volta in stato `PENDING_ACTIVATION`. La Lambda invocata dalla Rule può eseguire chiamate API arbitrarie verso sistemi ERP esterni prima di attivare il certificato.
> - **A è errata**: JITP usa un template dichiarativo JSON e **non** supporta chiamate HTTP/Lambda custom verso ERP esterni (il Pre-provisioning Hook esiste solo per Fleet Provisioning, non per JITP).
> - **C è errata**: Bulk Registration è un processo batch offline da S3, non event-driven alla prima connessione.
> - **D è errata**: Trusted User è per app consumer con login utente, non per certificati pre-firmati da CA privata.

---

### Domanda 3 — Fleet Provisioning con Hardware Secure Element (TPM)
Un'azienda produce 200.000 dispositivi dotati di chip **ATECC608A (Secure Element)** con una politica di sicurezza rigorosa: **la chiave privata di produzione non deve mai essere generata nel cloud né transitare in rete**. Tutti i dispositivi escono dalla fabbrica con la stessa immagine firmware e un Claim Certificate temporaneo. Quale flusso di Fleet Provisioning devi configurare?

- A) Fleet Provisioning by Claim utilizzando il topic `$aws/certificates/create/json` (`CreateKeysAndCertificate`).
- B) **Fleet Provisioning by Claim utilizzando il topic `$aws/certificates/create-from-csr/json` (`CreateCertificateFromCsr`)**, generando la coppia di chiavi dentro l'ATECC608A e inviando solo il CSR.
- C) Multi-Account Registration con `register-certificate-without-ca`.
- D) Condividere il Claim Certificate come certificato permanente di produzione applicando Policy Variables.

> **Risposta Corretta: B**
> **Spiegazione**: L'API MQTT `CreateCertificateFromCsr` (`$aws/certificates/create-from-csr/json`) permette al dispositivo di generare la chiave privata internamente nel Secure Element, inviare esclusivamente il **CSR (Certificate Signing Request)** e ricevere il certificato X.509 firmato da AWS IoT CA.
> - **A è errata**: `CreateKeysAndCertificate` genera la chiave privata sul cloud AWS e la invia in rete al dispositivo, violando il requisito.
> - **C è errata**: richiede certificati già firmati esternamente.
> - **D è errata**: condividere un certificato tra 200.000 dispositivi è un grave anti-pattern (segnalato da Device Defender Audit).

---

### Domanda 4 — Troubleshooting IoT Policy (`iot:Subscribe` vs `iot:Receive`)
Un dispositivo `sensor-09` si connette correttamente ad AWS IoT Core e pubblica su `telemetry/sensor-09/temp`. Tuttavia, quando si sottoscrive a `commands/sensor-09/reboot`, la sottoscrizione viene **rifiutata** e disconnessa. Ecco la IoT Policy allegata al certificato:
```json
{
  "Effect": "Allow",
  "Action": ["iot:Subscribe", "iot:Receive"],
  "Resource": "arn:aws:iot:eu-west-1:123456789012:topic/commands/${iot:Connection.Thing.ThingName}/*"
}
```
Qual è la causa esatta del problema?

- A) Manca la variabile `${iot:ClientId}` al posto di `${iot:Connection.Thing.ThingName}`.
- B) **`iot:Subscribe` richiede un ARN di tipo `topicfilter/...` invece di `topic/...`**; inoltre conviene separare gli statement per `iot:Subscribe` (`topicfilter`) e `iot:Receive` (`topic`).
- C) Il carattere `*` non è valido nelle IoT Policies; bisogna usare `#`.
- D) AWS IoT Core non consente di usare `iot:Subscribe` sullo stesso certificato usato per `iot:Publish`.

> **Risposta Corretta: B**
> **Spiegazione**: Nelle AWS IoT Policies, `iot:Subscribe` valuta esclusivamente risorse con prefisso **`arn:aws:iot:<region>:<account>:topicfilter/<filter>`**, mentre `iot:Publish` e `iot:Receive` valutano risorse **`...:topic/<topic>`**. Mettere `iot:Subscribe` su un ARN `:topic/...` causa un deny implicito immediato.
> - **A, C, D sono errate**: `${iot:Connection.Thing.ThingName}` è la best practice ufficiale (purché il Thing sia allegato al certificato), `*` è un wildcard valido negli ARN IAM/IoT Policy, e lo stesso certificato può fare sia Publish che Subscribe.

---

### Domanda 5 — Upload di file binari su S3 senza credenziali IAM statiche
Un dispositivo Linux edge autenticato con certificato X.509 su AWS IoT Core deve caricare ogni ora file di log compressi da 50 MB direttamente su un bucket **Amazon S3** privato, senza memorizzare `AWS_ACCESS_KEY_ID` o `AWS_SECRET_ACCESS_KEY` sul dispositivo. Qual è la soluzione nativa AWS IoT?

- A) Inviare i 50 MB come singolo payload MQTT a una IoT Rule con S3 Action.
- B) **Configurare un AWS IoT Role Alias collegato a un IAM Role con permessi `s3:PutObject`, concedere `iot:AssumeRoleWithCertificate` nella IoT Policy e richiedere credenziali STS temporanee all'endpoint `iot:CredentialProvider` via mTLS**.
- C) Allegare una IAM Policy `s3:PutObject` direttamente al certificato X.509 su AWS IoT Core.
- D) Rendere pubblico il bucket S3 filtrando per IP del dispositivo.

> **Risposta Corretta: B**
> **Spiegazione**: L'**AWS IoT Credentials Provider** (tramite **Role Alias**) scambia il certificato X.509 del dispositivo con credenziali AWS STS temporanee (`AccessKeyId`, `SecretAccessKey`, `SessionToken`) per chiamare direttamente le API S3 (`PutObject` / Multipart Upload).
> - **A è errata**: il payload massimo di un messaggio MQTT su AWS IoT Core è **128 KB**, non 50 MB!
> - **C è errata**: le IoT Policies governano solo azioni `iot:*`, non possono concedere direttamente `s3:PutObject`.
> - **D è errata**: viola i principi base di sicurezza e i dispositivi hanno spesso IP dinamici.

---

## Dominio 2 — Device Shadow, Rules Engine & Data Pipeline (Domande 6–9)

### Domanda 6 — Named Shadows e Conflitti di Aggiornamento
Un veicolo connesso ha 3 sottosistemi indipendenti (`infotainment`, `hvac`, `battery_charging`) gestiti da 3 microservizi diversi. Attualmente tutti usano il Classic Shadow, ma il documento ha superato gli 8 KB e i microservizi causano continui errori `409 Version conflict` sovrascrivendosi a vicenda. Quale rifattorizzazione risolve entrambi i problemi?

- A) Aumentare il timeout MQTT del veicolo e disabilitare il campo `version`.
- B) **Migrare a tre Named Shadows separate (`.../shadow/name/infotainment`, `hvac`, `battery_charging`), ciascuna con il proprio limite di 8 KB, versioning indipendente e IoT Policy dedicata**.
- C) Spostare tutto lo stato in Amazon S3 e fare polling ogni secondo dal veicolo.
- D) Usare MQTT QoS 2 per serializzare gli aggiornamenti del Classic Shadow.

> **Risposta Corretta: B**
> **Spiegazione**: Le **Named Shadows** isolano lo stato di sottosistemi indipendenti: ogni Named Shadow ha il proprio documento JSON (fino a 8 KB), il proprio contatore `version` (eliminando i conflitti tra microservizi) e può avere autorizzazioni separate.
> - **A è errata**: non risolve il limite di 8 KB e rimuovere `version` introduce race conditions/lost updates.
> - **C è errata**: polling ogni secondo su S3 è inefficiente e costoso.
> - **D è errata**: AWS IoT Core non supporta QoS 2.

---

### Domanda 7 — Riduzione dei Costi di Ingestion ad Alto Volume (Basic Ingest)
Una flotta di 100.000 sensori ambientali invia telemetria ogni 10 secondi (solo unidirezionale: nessun altro dispositivo o client si sottoscrive a questi messaggi). I dati devono essere aggregati in formato **Apache Parquet** su **Amazon S3** per query con Amazon Athena, minimizzando i costi di AWS IoT Core. Quale architettura è ottimale?

- A) Pubblicare su topic MQTT standard -> IoT Rule -> S3 Action (un file per messaggio).
- B) **Pubblicare sul topic Basic Ingest `$aws/rules/<ruleName>/<topic>` -> IoT Rule -> Amazon Data Firehose (con conversione JSON-to-Parquet via Glue Schema) -> Amazon S3**.
- C) Pubblicare su topic MQTT standard -> IoT Rule -> AWS Lambda -> S3.
- D) Scrivere ogni telemetria nel Classic Device Shadow e leggere gli snapshot con EventBridge.

> **Risposta Corretta: B**
> **Spiegazione**: **Basic Ingest** (`$aws/rules/<ruleName>/...`) bypassa il Message Broker eliminando i costi di messaging broker per traffico ingest-only; **Amazon Data Firehose** bufferizza milioni di messaggi piccoli e li converte automaticamente in file **Parquet** ottimizzati per Athena senza gestire server.
> - **A è errata**: paga il broker MQTT e crea milioni di *tiny files* JSON su S3 (pessime performance e costi PUT elevatissimi).
> - **C è errata**: invocare Lambda 10.000 volte/sec (100k device / 10s) ha costi enormi e limiti di concurrency.
> - **D è errata**: lo Shadow è per lo stato corrente, non per ingestion di serie storiche ad alta frequenza.

---

### Domanda 8 — Scelta del Database e Arricchimento nella SQL Rules Engine
Una IoT Rule deve: (1) arricchire ogni messaggio di telemetria con la soglia di allarme specifica del cliente memorizzata in una tabella DynamoDB `DeviceThresholds`, (2) instradare i dati verso un database ottimizzato per query temporali (`INTERPOLATE`, aggregazioni su finestre di 1 ora) con tiering automatico hot/cold, e (3) salvare i messaggi che falliscono il delivery per analisi successiva. Quali componenti usi?

- A) Funzione SQL `get_dynamodb()` nella Rule -> Action verso **Amazon Timestream** -> **Error Action** verso Amazon SQS/S3.
- B) Action verso Lambda -> Amazon RDS MySQL -> CloudWatch Metrics.
- C) Funzione SQL `get_thing_shadow()` -> Amazon DynamoDB -> SNS.
- D) Republish Action sullo stesso topic -> Amazon Redshift.

> **Risposta Corretta: A**
> **Spiegazione**: `get_dynamodb()` consente l'arricchimento inline direttamente nella SQL Rule; **Amazon Timestream** è il database time-series gestito con funzioni temporali e tiering automatico Memory -> Magnetic Store; la **Error Action** cattura i fallimenti evitando perdita di dati.
> - **B è errata**: RDS non è ottimizzato per ingestion IoT serverless e tiering time-series automatico.
> - **C è errata**: lo scenario specifica che le soglie sono in una tabella DynamoDB e richiede query temporali/tiering hot-cold.
> - **D è errata**: ripubblicare sullo stesso topic crea un loop infinito!

---

### Domanda 9 — Eliminazione di un singolo attributo dallo Shadow
Un'applicazione deve rimuovere esclusivamente la proprietà `"maintenanceMode"` dalla sezione `desired` del Device Shadow di `boiler-12`, mantenendo intatti tutti gli altri 15 attributi. Quale azione deve eseguire?

- A) Pubblicare un payload vuoto sul topic `$aws/things/boiler-12/shadow/delete`.
- B) **Pubblicare `{"state": {"desired": {"maintenanceMode": null}}}` sul topic `$aws/things/boiler-12/shadow/update`**.
- C) Pubblicare `{"state": {"desired": {"maintenanceMode": ""}}}` sul topic `.../shadow/update`.
- D) Chiamare `DeleteThingShadow` passando il parametro `--attribute maintenanceMode`.

> **Risposta Corretta: B**
> **Spiegazione**: In AWS IoT Device Shadow, impostare una chiave a **`null`** in un payload `/update` elimina quella specifica chiave dal documento JSON senza toccare le altre proprietà.
> - **A e D sono errate**: `/delete` e `DeleteThingShadow` cancellano l'**intero** documento Shadow (e non accettano singoli attributi).
> - **C è errata**: imposta il valore a stringa vuota `""`, non rimuove la chiave.

---

## Dominio 3 — Edge Computing: Greengrass v2 & FreeRTOS (Domande 10–13)

### Domanda 10 — Inferenza ML a bassa latenza e aggiornamento indipendente del modello
Una fabbrica esegue rilevamento difetti tramite telecamere su un gateway NVIDIA Jetson con **AWS IoT Greengrass v2**. L'inferenza deve completarsi in < 50 ms anche senza connessione Internet, e il team Data Science aggiorna il modello ML ogni settimana mentre il team Embedded aggiorna il codice Python di inferenza ogni trimestre. Come strutturi l'architettura Greengrass v2?

- A) Impacchettare codice Python e file modello ML in un unico componente e usare AWS Lambda nel cloud come fallback.
- B) **Compilare il modello con Amazon SageMaker Neo e separare il deployment in due componenti Greengrass v2 indipendenti: un *Model Component* (artefatto su S3) e un *Inference Component* con dipendenza dichiarata sul Model Component; usare Stream Manager per caricare le immagini incerte su S3 al ritorno della rete**.
- C) Installare FreeRTOS sul Jetson e usare OTA Update per sostituire l'intera immagine OS ogni settimana.
- D) Usare Greengrass v1 con Subscription Table statica verso AWS Rekognition nel cloud.

> **Risposta Corretta: B**
> **Spiegazione**: Separare **Model Component** e **Inference Component** è la best practice ufficiale Greengrass v2: consente aggiornamenti settimanali del solo modello (ottimizzato via **SageMaker Neo**) senza toccare il codice applicativo. **Stream Manager** garantisce bufferizzazione su disco offline e upload su S3.
> - **A è errata**: viola il disaccoppiamento e la latenza offline.
> - **C è errata**: FreeRTOS è per MCU, non per NVIDIA Jetson con inferenza CV.
> - **D è errata**: Rekognition cloud non funziona offline né garantisce < 50 ms su WAN; Greengrass v1 è legacy.

---

### Domanda 11 — Comunicazione Locale per MCU senza accesso diretto a Internet
In un magazzino refrigerato, 40 sensori basati su microcontrollore **ESP32 (FreeRTOS)** devono pubblicare temperature ogni 5 secondi, ma per policy di rete **non hanno accesso diretto a Internet** e possono comunicare solo in LAN con un gateway Linux locale con **AWS IoT Greengrass v2**. Quali componenti Greengrass v2 devi distribuire sul gateway?

- A) Solo `aws.greengrass.Nucleus` e `aws.greengrass.SecretManager`.
- B) **`aws.greengrass.clientdevices.Auth`, `aws.greengrass.clientdevices.mqtt.Moquette` (o EMQX) e `aws.greengrass.clientdevices.mqtt.Bridge` (con `ShadowManager` se servono shadow locali)**.
- C) `aws.greengrass.DockerApplicationManager` e AWS IoT SiteWise Portal.
- D) AWS IoT FleetWise Edge Agent.

> **Risposta Corretta: B**
> **Spiegazione**: I componenti **Client Devices** (`Auth`, broker MQTT locale `Moquette`, e `Bridge`) trasformano il Core Device Greengrass v2 in un broker MQTT locale autenticato (via X.509) che inoltra selettivamente i messaggi dei dispositivi MCU locali verso AWS IoT Core o verso componenti IPC locali.
> - **A, C, D sono errate**: nessuno di questi fornisce un broker MQTT locale per client device FreeRTOS.

---

### Domanda 12 — Accesso sicuro a AWS Secrets Manager offline su Edge
Un componente custom su Greengrass v2 deve connettersi a un database locale PostgreSQL usando credenziali gestite centralmente in **AWS Secrets Manager**. Le credenziali devono rimanere disponibili anche se il gateway perde la connettività Internet per 48 ore e si riavvia. Quale soluzione scegli?

- A) Hardcodare le credenziali nella `DefaultConfiguration` della Recipe.
- B) **Distribuire il componente gestito `aws.greengrass.SecretManager`, configurare i permessi IPC `aws.greengrass#GetSecretValue` nella Recipe e leggere il segreto cifrato localmente**.
- C) Chiamare l'API HTTPS di AWS Secrets Manager tramite Token Exchange Service ad ogni query.
- D) Salvare la password in chiaro nel Device Shadow.

> **Risposta Corretta: B**
> **Spiegazione**: Il componente **`aws.greengrass.SecretManager`** sincronizza i segreti da AWS Secrets Manager e li **cifra localmente sul disco del Core Device**, permettendo al componente custom di recuperarli via IPC anche offline dopo un riavvio.
> - **A e D sono errate**: grave vulnerabilità di sicurezza (segreti in chiaro in Recipe o Shadow).
> - **C è errata**: fallisce completamente quando il gateway è offline per 48 ore.

---

### Domanda 13 — OTA sicuro e protezione da bricking su MCU FreeRTOS
Una flotta di 30.000 sensori STM32 con **FreeRTOS** (512 KB Flash, 128 KB RAM) richiede aggiornamenti firmware OTA. Il firmware deve essere autenticato crittograficamente prima dell'esecuzione e, se il nuovo firmware va in crash al boot e non si riconnette, il dispositivo non deve diventare inutilizzabile ("bricked"). Quale combinazione implementa questo requisito?

- A) AWS IoT Greengrass v2 con `failureHandlingPolicy: ROLLBACK`.
- B) **AWS Signer per firmare il binario su S3 + AWS IoT OTA Update (Jobs/Streams) + libreria FreeRTOS OTA con bootloader Dual-Bank (A/B) e self-test watchdog che esegue rollback automatico se il nuovo firmware non conferma lo stato `SUCCEEDED`**.
- C) Download del firmware via HTTP non cifrato e sovrascrittura in-place della partizione attiva.
- D) Usare AWS Systems Manager (SSM) Patch Manager sull'STM32.

> **Risposta Corretta: B**
> **Spiegazione**: Su MCU FreeRTOS si usa **AWS Signer** (firma ECDSA/RSA verificata tramite **corePKCS11**), trasferimento via **AWS IoT OTA Update**, e **Dual-Bank partitioning** con self-test: se il nuovo firmware non si connette e non notifica successo entro il watchdog, il bootloader ripristina la partizione precedente.
> - **A e D sono errate**: Greengrass v2 e SSM Agent richiedono sistemi operativi completi (Linux/Windows) e decine/centinaia di MB di RAM, impossibili su un STM32 con 128 KB RAM.
> - **C è errata**: insicuro e causa bricking immediato in caso di interruzione di corrente o bug.

---

## Dominio 4 — Industrial IoT, Fleet Management & Observability (Domande 14–16)

### Domanda 14 — Raccolta OPC-UA in fabbrica e calcolo OEE
Un'azienda manifatturiera ha 12 stabilimenti con PLC che espongono dati tramite server **OPC-UA**. Vuole raccogliere le metriche in modo resiliente anche in caso di caduta WAN, modellare la gerarchia `Stabilimento -> Linea -> Macchina`, calcolare automaticamente medie mobili ogni 5 minuti e offrire dashboard web agli operatori senza sviluppare codice frontend. Quale stack AWS scegli?

- A) AWS IoT Core + Lambda custom per tradurre OPC-UA + Amazon DynamoDB + React app su S3.
- B) **AWS IoT SiteWise Edge Gateway (su Greengrass v2) per ingestione OPC-UA con buffer locale -> AWS IoT SiteWise Asset Models & Hierarchies (Measurements + Metrics) -> AWS IoT SiteWise Monitor (o Amazon Managed Grafana)**.
- C) AWS IoT FleetWise con file DBC -> Amazon Timestream.
- D) Amazon Kinesis Video Streams -> Amazon Rekognition.

> **Risposta Corretta: B**
> **Spiegazione**: **AWS IoT SiteWise** è il servizio nativo per **OPC-UA** e gerarchie industriali (`Asset Models`, `Hierarchies`, `Metrics` su finestre temporali), con **SiteWise Edge** per buffering offline e **SiteWise Monitor** per portali operatori no-code.
> - **A è errata**: reinventare OPC-UA e frontend custom viola il principio di usare servizi gestiti.
> - **C è errata**: FleetWise è per veicoli connessi (CAN bus / DBC), non per fabbriche OPC-UA.
> - **D è errata**: riguarda flussi video, non telemetria PLC OPC-UA.

---

### Domanda 15 — Rollout OTA continuo con protezione da fallimenti massivi
Devi aggiornare il firmware di 80.000 dispositivi attualmente alla versione `1.x`, inclusi i dispositivi oggi spenti che si accenderanno nei prossimi mesi. Vuoi iniziare lentamente (20 device/minuto), raddoppiare la velocità ogni 200 successi, e **interrompere automaticamente l'intero rollout** se oltre il 5% dei dispositivi fallisce (dopo almeno 50 esecuzioni). Come configuri **AWS IoT Jobs**?

- A) Creare un Static Thing Group e un Job `SNAPSHOT` con `maximumPerMinute: 20`.
- B) **Creare un Dynamic Thing Group (`attributes.fwVersion:1.*`), un Job `CONTINUOUS` con `exponentialRate` (`baseRatePerMinute: 20`, `incrementFactor: 2.0`, `numberOfSucceededThings: 200`) e `abortConfig` (`failureType: FAILED`, `thresholdPercentage: 5.0`, `minNumberOfExecutedThings: 50`, `action: CANCEL`)**.
- C) Creare una IoT Rule che invia il comando OTA su `$aws/events/presence/connected/+`.
- D) Usare AWS IoT Device Shadow `desired` per forzare tutti gli 80.000 dispositivi simultaneamente.

> **Risposta Corretta: B**
> **Spiegazione**: Un **Dynamic Thing Group** + Job **`CONTINUOUS`** cattura automaticamente i dispositivi che si connettono/entrano nel gruppo in futuro; **`exponentialRate`** implementa il rollout canary progressivo; **`abortConfig`** ferma il deployment in caso di bug critico nel firmware.
> - **A è errata**: `SNAPSHOT` ignora i dispositivi che entreranno nel gruppo in seguito e non supporta incremento esponenziale/abort.
> - **C e D sono errate**: non offrono rate limiting, tracciamento stato job né abort automatico.

---

### Domanda 16 — Allarmi Stateful persistenti nel tempo & Troubleshooting remoto dietro NAT
Uno stabilimento deve: (1) generare un allarme critico **solo se** la pressione di una caldaia supera 12 bar **continuativamente per almeno 10 minuti** senza scendere sotto soglia; (2) consentire ai tecnici di aprire una sessione **SSH** sui gateway Linux in fabbrica protetti da firewall NAT aziendale **senza aprire porte in ingresso**. Quali due servizi scegli?

- A) AWS IoT Core SQL Rule per il timer di 10 minuti + VPN Site-to-Site per SSH.
- B) **AWS IoT Events (Detector Model con stato `Warning` e Timer da 10 minuti) + AWS IoT Device Management Secure Tunneling (connessione outbound TLS su porta 443)**.
- C) Amazon CloudWatch Logs Insights + apertura porta 22 sul firewall aziendale.
- D) AWS IoT Device Defender Audit + AWS Systems Manager Parameter Store.

> **Risposta Corretta: B**
> **Spiegazione**: **AWS IoT Events** gestisce macchine a stati finiti stateful con **Timers** isolati per singolo dispositivo; **Secure Tunneling** consente SSH/RDP/VNC attraverso un proxy AWS usando solo connessioni TLS in uscita sulla porta 443.
> - **A è errata**: le IoT Core Rules sono *stateless* (valutano un singolo messaggio alla volta, non possono mantenere un timer stateful di 10 minuti).
> - **C e D sono errate**: aprire la porta 22 viola il requisito NAT/firewall; Device Defender Audit non fa monitoring stateful di processo industriale né SSH.

---

## Dominio 5 — Sicurezza IoT con Device Defender & Well-Architected (Domande 17–20)

### Domanda 17 — Rilevamento botnet outbound e porte TCP aperte
Il team di sicurezza sospetta che alcuni gateway Linux IoT siano stati infettati da un malware tipo Mirai che apre la porta TCP 23 (Telnet) e genera picchi anomali di traffico outbound verso IP esterni su Internet (senza passare per AWS IoT Core). Quale configurazione di **AWS IoT Device Defender** è necessaria per rilevare l'attacco?

- A) Abilitare solo Device Defender Audit con controllo giornaliero.
- B) Abilitare Device Defender Detect usando esclusivamente Cloud-Side Metrics.
- C) **Installare il Device Defender Agent sui gateway per pubblicare Device-Side Metrics (`aws:listening-tcp-ports`, `aws:all-bytes-out`, `aws:destination-ip-addresses`) sul topic `$aws/things/<thingName>/defender/metrics/json` e associare un Security Profile con regole deterministiche + ML Detect**.
- D) Abilitare VPC Flow Logs sull'endpoint AWS IoT Core.

> **Risposta Corretta: C**
> **Spiegazione**: AWS IoT Core vede solo il traffico MQTT/HTTPS verso il broker (**Cloud-Side Metrics**). Per vedere porte TCP locali aperte (`aws:listening-tcp-ports`) e byte outbound verso Internet (`aws:all-bytes-out`), è obbligatorio il **Device Defender Agent** sul dispositivo (**Device-Side Metrics**).
> - **A è errata**: Audit controlla solo configurazioni cloud statiche, non il comportamento runtime OS/rete.
> - **B è errata**: le Cloud-Side Metrics non vedono il traffico verso altri host su Internet né le porte in ascolto.
> - **D è errata**: VPC Flow Logs non vede il traffico locale del gateway sulla rete esterna del cliente.

---

### Domanda 18 — Certificato condiviso rilevato e risposta immediata
Un report di **Device Defender Audit** segnala `DEVICE_CERTIFICATE_SHARED_CHECK` (Non-compliant) su 3 dispositivi, e contemporaneamente **Detect** segnala un'anomalia critica su `pump-077` (sospetta compromissione). Vuoi bloccare immediatamente la pubblicazione di `pump-077` sui topic di produzione **senza** perdere la possibilità di fare diagnostica/forensics sul dispositivo. Quale Mitigation Action applichi?

- A) Eliminare definitivamente il Thing `pump-077` dal Registry.
- B) **Applicare la Mitigation Action `ADD_THINGS_TO_THING_GROUP` per spostare `pump-077` in un `quarantine-group` con IoT Policy esplicita `Effect: Deny` sui topic di produzione (lasciando solo i topic di diagnostica/OTA)**, e pianificare la rotazione con certificati univoci.
- C) Cambiare il livello di CloudWatch Logging da `WARN` a `ERROR`.
- D) Eseguire `UpdateCertificate` su `INACTIVE` senza disconnettere la sessione MQTT attiva.

> **Risposta Corretta: B**
> **Spiegazione**: La quarantena tramite **`ADD_THINGS_TO_THING_GROUP`** con policy `Deny` esplicita blocca immediatamente le azioni sul broker (poiché `Deny` sovrascrive qualsiasi `Allow` in valutazione policy) preservando un canale controllato per forensics/remediation.
> - **A è errata**: distrugge metadati e impedisce la diagnostica/forensics; inoltre non revoca il certificato!
> - **C è errata**: il logging non blocca il dispositivo compromesso.
> - **D è errata**: disattivare il certificato blocca *nuove* connessioni, ma non interrompe immediatamente una sessione MQTT già aperta e comunque impedirebbe la diagnostica.

---

### Domanda 19 — Riduzione traffico cellulare per flotta automotive (Well-Architected Cost Optimization)
Una casa automobilistica gestisce 50.000 veicoli connessi via LTE. Ogni veicolo genera 200 segnali CAN bus al secondo; inviare tutto al cloud costa troppo in traffico cellulare. Gli ingegneri vogliono raccogliere dati ad alta frequenza (10 Hz) per 30 secondi **solo quando** si verifica una frenata d'emergenza (`Deceleration > 0.8g`). Quale servizio AWS è progettato esattamente per questo?

- A) AWS IoT Core Rules Engine con filtro `WHERE Deceleration > 0.8`.
- B) **AWS IoT FleetWise con Edge Agent sul veicolo, Signal Catalog (DBC) e una Campaign di tipo Condition-based Collection**.
- C) AWS IoT SiteWise Edge Gateway.
- D) Amazon Kinesis Data Streams con Enhanced Fan-Out.

> **Risposta Corretta: B**
> **Spiegazione**: **AWS IoT FleetWise** esegue la decodifica CAN/DBC **a bordo del veicolo** e supporta **Condition-based Campaigns**: i dati restano nel buffer circolare locale e vengono trasmessi su rete LTE **solo quando scatta la condizione**, abbattendo drasticamente i costi di connettività.
> - **A e D sono errate**: filtrare nel cloud significa comunque aver già trasmesso (e pagato!) tutti i dati sulla rete LTE.
> - **C è errata**: SiteWise è per impianti industriali OPC-UA, non per bus CAN automotive.

---

### Domanda 20 — Thundering Herd dopo outage di rete (Well-Architected Reliability)
Dopo un'interruzione di 15 minuti di un operatore telefonico regionale, 250.000 dispositivi IoT tentano di riconnettersi simultaneamente ad AWS IoT Core nello stesso secondo, causando throttling sulle API di connessione (`Connect.Throttle`) e sovraccarico dei database downstream. Quale pattern del **Well-Architected IoT Lens** previene questo fenomeno?

- A) Ridurre il `Keep-Alive` MQTT da 60 secondi a 5 secondi.
- B) **Implementare nel firmware una logica di riconnessione con *Exponential Backoff + Full Jitter* (ritardo casuale crescente) e interporre buffer (SQS/Kinesis) davanti a Lambda/DB downstream**.
- C) Passare da MQTT a HTTPS per ogni dispositivo.
- D) Disabilitare la verifica del certificato server TLS per velocizzare l'handshake.

> **Risposta Corretta: B**
> **Spiegazione**: Il pattern **Exponential Backoff with Jitter** distribuisce nel tempo i tentativi di riconnessione dei 250.000 dispositivi, eliminando il picco sincronizzato (*thundering herd*); bufferizzare con SQS/Kinesis protegge i sistemi downstream.
> - **A è errata**: un Keep-Alive più basso aumenta il traffico di controllo e peggiora il problema.
> - **C è errata**: HTTPS richiede un nuovo handshake TLS per ogni richiesta, peggiorando drasticamente il carico.
> - **D è errata**: gravissima vulnerabilità MITM, mai accettabile.
