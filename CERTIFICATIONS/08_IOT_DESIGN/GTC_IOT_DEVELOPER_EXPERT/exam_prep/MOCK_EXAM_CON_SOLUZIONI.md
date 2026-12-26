# Mock Exam Completo — Certified IoT Developer / Expert (GTC)

**Istruzioni**:
- **20 domande ad alta difficoltà** (4 per ciascuno dei 5 domini ufficiali, inclusi scenari architetturali, calcoli numerici e PBQ di analisi configurazioni).
- **Tempo consigliato**: 40 minuti.
- **Soglia target di sicurezza**: almeno **17/20 (85%)** prima di prenotare l'esame ufficiale.

---

## Dominio 1 — Architettura IoT & Hardware Layer (Domande 1–4)

### Domanda 1 (Calcolo ADC & Quantizzazione)
Stai progettando un nodo basato su STM32 con **ADC a 12-bit** e tensione di riferimento $V_{\text{ref}} = 3.3\text{ V}$. Un sensore analogico lineare fornisce $0\text{ V}$ a $0\ ^\circ\text{C}$ e $3.3\text{ V}$ a $100\ ^\circ\text{C}$. Qual è approssimativamente la **risoluzione in tensione (LSB)** dell'ADC e la temperatura corrispondente a una lettura grezza `raw = 2048`?
- **A)** LSB $\approx 3.22\text{ mV}$, temperatura $\approx 25\ ^\circ\text{C}$
- **B)** LSB $\approx 0.81\text{ mV}$, temperatura $\approx 50\ ^\circ\text{C}$
- **C)** LSB $\approx 1.61\text{ mV}$, temperatura $\approx 50\ ^\circ\text{C}$
- **D)** LSB $\approx 0.81\text{ mV}$, temperatura $\approx 75\ ^\circ\text{C}$

**Risposta Corretta**: **B**
- **Spiegazione**: Con 12 bit i livelli sono $2^{12} = 4096$ (valori `0..4095`). $\text{LSB} = \frac{3.3\text{ V}}{4095} \approx 0.000806\text{ V} \approx 0.81\text{ mV}$. Una lettura di `2048` corrisponde esattamente a metà fondo scala ($2048 / 4095 \approx 50\%$), quindi $50\ ^\circ\text{C}$.
- **Perché gli altri distrattori sono errati**: *A* usa il calcolo di un ADC a 10-bit ($3.3 / 1023 \approx 3.22\text{ mV}$); *C* corrisponde a 11-bit; *D* calcola erroneamente il 75% del fondo scala.

---

### Domanda 2 (Scelta Bus Hardware & Arbitraggio)
Un team deve collegare 6 sensori ambientali sullo stesso PCB usando **al massimo 2 pin GPIO** liberi sull'MCU. Dopo l'assemblaggio del prototipo, il bus rimane costantemente bloccato a `0 V` e `i2cdetect` non rileva alcun dispositivo. Quale bus è stato scelto e qual è la causa più probabile del guasto?
- **A)** Bus SPI; manca il segnale di Chip Select comune a tutti i sensori.
- **B)** Bus I2C; mancano i resistori di pull-up esterni sulle linee open-drain `SDA` e `SCL`.
- **C)** Bus UART; le linee `TX` e `RX` non sono state terminati con resistori da $120\ \Omega$.
- **D)** Bus CAN; i sensori hanno indirizzi ID duplicati che impediscono l'arbitraggio.

**Risposta Corretta**: **B**
- **Spiegazione**: I2C usa esattamente 2 linee (`SDA`, `SCL`) per collegare decine di dispositivi indirizzabili a 7-bit. Poiché le uscite I2C sono **open-drain**, possono solo tirare la linea verso massa (`0 V`); senza **resistori di pull-up** (es. 4.7 k$\Omega$ verso 3.3 V), il bus non sale mai a livello logico alto.
- **Perché gli altri distrattori sono errati**: *A* è errato perché SPI richiede almeno 3 pin comuni (`MOSI`, `MISO`, `SCLK`) + 1 pin `CS` per ogni slave (9 pin totali); *C* confonde UART (point-to-point) con la terminazione $120\ \Omega$ tipica di CAN/RS-485; *D* è errato perché CAN non usa `i2cdetect`.

---

### Domanda 3 (Power Budget & Troubleshooting Hardware)
Un nodo ESP32 su scheda di sviluppo commerciale entra correttamente in `esp_deep_sleep_start()`, ma misurando la corrente dalla batteria LiPo con un multimetro in serie rilevi **5.2 mA costanti** invece degli attesi ~15 $\mu$A. Il codice firmware spegne Wi-Fi e BLE prima dello sleep. Qual è la causa più probabile?
- **A)** La batteria LiPo ha una resistenza interna troppo alta che genera corrente parassita.
- **B)** Il timer RTC dell'ESP32 consuma 5 mA quando impostato su intervalli maggiori di 10 minuti.
- **C)** Il regolatore LDO della dev-board (es. `AMS1117`), il LED di power e il chip bridge USB-UART rimangono alimentati assorbendo corrente di quiescenza ($I_q$).
- **D)** È necessario sostituire `esp_deep_sleep_start()` con `Light Sleep` per ridurre la corrente sotto 1 mA.

**Risposta Corretta**: **C**
- **Spiegazione**: Sulle schede dev-board economiche, l'LDO lineare `AMS1117` ha una *quiescent current* di ~5 mA, cui si aggiungono LED e bridge USB-Seriale sempre attivi. In produzione su PCB custom si usa un LDO/Buck a bassissima $I_q$ (< 2 $\mu$A) e nessun bridge USB permanente.
- **Perché gli altri distrattori sono errati**: *A* è fisicamente falso; *B* è falso (l'RTC consuma pochi $\mu$A indipendentemente dall'intervallo); *D* è l'opposto della realtà (Light Sleep consuma di più del Deep Sleep, tipicamente 0.8–2 mA).

---

### Domanda 4 (MCU vs SBC — Scenario Architetturale)
Devi progettare un gateway industriale montato a bordo macchina (alimentato 24 V DC) che deve: (1) eseguire inferenza di Computer Vision (YOLOv8) su flusso video 1080p per rilevare difetti di produzione, (2) eseguire Docker con Node-RED e Mosquitto locale, (3) sincronizzare statistiche aggregate via Ethernet verso il cloud. Quale piattaforma è più appropriata?
- **A)** MCU STM32L4 con FreeRTOS.
- **B)** MCU RP2040 sfruttando le state machine PIO.
- **C)** SBC Linux con acceleratore AI/GPU (es. NVIDIA Jetson / Raspberry Pi 5 + AI HAT).
- **D)** Modulo ESP32-C6 in modalità Wi-Fi 6 TWT.

**Risposta Corretta**: **C**
- **Spiegazione**: Computer Vision su video 1080p e container Docker richiedono un OS completo (Linux), GB di RAM e accelerazione GPU/NPU, tipici di un **SBC (Single Board Computer)**. Essendo alimentato da rete 24 V DC, il consumo di 5–15 W non è un vincolo bloccante.
- **Perché gli altri distrattori sono errati**: *A*, *B* e *D* sono tutti MCU con poche centinaia di KB di RAM, incapaci di eseguire Docker o inferenza YOLOv8 1080p.

---

## Dominio 2 — Connettività & Protocolli di Rete IoT (Domande 5–8)

### Domanda 5 (LoRaWAN Classi & Duty Cycle EU868)
Un comune installa 500 **lampioni stradali intelligenti** alimentati a rete 230 V AC lungo una strada extraurbana di 6 km. I lampioni devono ricevere comandi di accensione/dimming dal centro di controllo con **latenza inferiore a 2 secondi** in qualsiasi momento, utilizzando una rete LoRaWAN privata in Europa (EU868). Quale classe LoRaWAN va configurata?
- **A)** Class A, perché è obbligatoria e garantisce latenza immediata in downlink.
- **B)** Class B, perché usa i beacon per aprire finestre di ascolto continue senza latenza.
- **C)** Class C, perché i dispositivi sono alimentati a rete e mantengono il ricevitore sempre aperto per downlink a bassissima latenza.
- **D)** Class A con attivazione ABP, eliminando le finestre RX1 e RX2.

**Risposta Corretta**: **C**
- **Spiegazione**: **LoRaWAN Class C** mantiene la radio in ascolto continuo (tranne durante l'uplink), garantendo latenza downlink quasi istantanea (< 1–2 s). È ideale per attuatori alimentati da rete elettrica come lampioni stradali.
- **Perché gli altri distrattori sono errati**: *A* è errato perché Class A apre RX1/RX2 solo dopo un uplink (latenza downlink potenzialmente di ore); *B* ha ping slot periodici sincronizzati via beacon (latenza deterministica ma non istantanea, tipicamente decine di secondi); *D* è privo di senso (ABP riguarda l'attivazione/chiavi, non elimina le finestre RX).

---

### Domanda 6 (NB-IoT vs LTE-M — Scenario Mobilità)
Un'azienda logistica deve tracciare in tempo reale 2.000 camion refrigerati che percorrono autostrade internazionali a 90 km/h, trasmettendo posizione GPS e temperatura ogni 30 secondi e supportando chiamate di emergenza vocali (VoLTE) in cabina. Quale tecnologia LPWAN cellulare è la scelta corretta?
- **A)** NB-IoT (Cat-NB1), perché offre il massimo guadagno di penetrazione (+20 dB).
- **B)** LTE-M (Cat-M1), perché supporta l'handover completo in mobilità ad alta velocità e VoLTE.
- **C)** LoRaWAN con ADR abilitato, perché regola dinamicamente lo Spreading Factor in autostrada.
- **D)** Zigbee 3.0 con mesh multi-hop tra i camion.

**Risposta Corretta**: **B**
- **Spiegazione**: **LTE-M (Cat-M1)** supporta pieno **connected-mode handover** tra celle cellulari ad alta velocità, latenza < 100 ms, bitrate fino a ~1 Mbps e **VoLTE**.
- **Perché gli altri distrattori sono errati**: *A* (**NB-IoT**) non supporta handover fluido in movimento né VoLTE (progettato per dispositivi statici come contatori); *C* è errato perché LoRaWAN non ha copertura autostradale continua globale e **ADR non funziona su nodi in rapido movimento**; *D* ha portata di poche decine di metri.

---

### Domanda 7 (Thread, 6LoWPAN e Matter)
Un produttore di termostati smart vuole realizzare un prodotto interoperabile nativamente con Apple Home, Google Home e Amazon Alexa, che operi su una rete mesh low-power IEEE 802.15.4 auto-riparante **senza Single Point of Failure** e con indirizzamento IPv6 nativo. Quale combinazione di tecnologie deve adottare?
- **A)** Zigbee 3.0 come protocollo applicativo sopra Bluetooth Classic.
- **B)** Matter come livello applicativo sopra Thread (che usa 6LoWPAN/IPv6 su 802.15.4), con BLE per il commissioning.
- **C)** 6LoWPAN come livello applicativo al posto di Matter sopra Wi-Fi 5 GHz.
- **D)** LoRaWAN Class A sopra Thread Border Router.

**Risposta Corretta**: **B**
- **Spiegazione**: **Matter** fornisce l'interoperabilità applicativa multi-ecosistema sopra IPv6; **Thread** fornisce la rete mesh 802.15.4 auto-riparante (senza SPOF, basata su 6LoWPAN/IPv6) e **BLE** viene usato per il commissioning iniziale via smartphone.
- **Perché gli altri distrattori sono errati**: *A* mescola standard incompatibili (Zigbee non gira su Bluetooth); *C* confonde i livelli (6LoWPAN è un adaptation layer IPv6 su 802.15.4, non un application layer su Wi-Fi); *D* mescola LoRaWAN (sub-GHz non-IP) con Thread (2.4 GHz IPv6).

---

### Domanda 8 (BLE GATT — Notify vs Indicate)
Un dispositivo medico BLE (pulsossimetro) deve inviare un allarme critico di desaturazione allo smartphone del paziente e avere la **certezza a livello applicativo GATT** che lo smartphone abbia ricevuto il valore prima di spegnere il buffer dell'allarme. Quale proprietà della Characteristic GATT va utilizzata?
- **A)** `READ` con polling ogni 50 ms da parte del Peripheral.
- **B)** `NOTIFY`, perché non richiede conferma riducendo la latenza.
- **C)** `INDICATE`, perché richiede una conferma esplicita (`Handle Value Confirmation` / ACK) dal Client GATT.
- **D)** `BROADCAST` su canali di advertising GAP 37/38/39.

**Risposta Corretta**: **C**
- **Spiegazione**: In BLE GATT, `INDICATE` impone al Client di inviare un ACK esplicito a livello ATT/GATT per confermare la ricezione, garantendo affidabilità end-to-end per dati critici.
- **Perché gli altri distrattori sono errati**: *A* è errato perché è il Central/Client a fare `READ`, non il Peripheral; *B* (`NOTIFY`) è uninvio unidirezionale senza ACK applicativo; *D* (`BROADCAST`) è connectionless e non garantisce consegna.

---

## Dominio 3 — Protocolli Applicativi & Messaging (Domande 9–12)

### Domanda 9 (MQTT QoS Effettivo & LWT)
Un sensore industriale pubblica un allarme con **QoS 2** sul topic `plant/line1/alarm`. Un microservizio di alerting si è sottoscritto a `plant/+/alarm` con **QoS 1**. Inoltre, il sensore ha configurato un messaggio **LWT** (`status=offline`) ma si disconnette inviando volontariamente un pacchetto `DISCONNECT` prima di andare in manutenzione. Cosa accade?
- **A)** Il microservizio riceve l'allarme con QoS 2 e il broker pubblica il LWT `status=offline`.
- **B)** Il microservizio riceve l'allarme con QoS 1 e il broker NON pubblica il LWT.
- **C)** Il microservizio non riceve nulla perché il wildcard `+` non matcha `line1`.
- **D)** Il microservizio riceve l'allarme con QoS 1 e il broker pubblica il LWT `status=offline`.

**Risposta Corretta**: **B**
- **Spiegazione**: Il QoS effettivo verso un subscriber è `min(QoS_pub, QoS_sub) = min(2, 1) = 1`. Inoltre, il **Last Will and Testament (LWT)** viene pubblicato **solo** in caso di disconnessione anomala (timeout Keep-Alive o caduta TCP), **mai** dopo un `DISCONNECT` pulito.
- **Perché gli altri distrattori sono errati**: *A* viola sia la regola del `min(QoS)` sia la semantica del LWT; *C* è errato perché `+` matcha esattamente un livello (`line1`); *D* sbaglia il comportamento del LWT su disconnessione pulita.

---

### Domanda 10 (PBQ — Analisi Topic Sparkplug B e Wildcard MQTT)
Osserva la seguente gerarchia di topic di un impianto IIoT conforme a **Eclipse Sparkplug B**:
1. `spBv1.0/milan/NBIRTH/gw01`
2. `spBv1.0/milan/NDATA/gw01`
3. `spBv1.0/milan/DDATA/gw01/plc_press01`
4. `spBv1.0/turin/NDEATH/gw02`

Quale filtro MQTT cattura **esclusivamente** i messaggi di tipo `NDATA` di **tutti** gli stabilimenti (sia `milan` sia `turin`), senza ricevere `DDATA`, `NBIRTH` o `NDEATH`?
- **A)** `spBv1.0/#/NDATA/+`
- **B)** `spBv1.0/+/NDATA/+`
- **C)** `spBv1.0/+/NDATA/#`
- **D)** `spBv1.0/+/+/gw01`

**Risposta Corretta**: **B**
- **Spiegazione**: `spBv1.0/+/NDATA/+` usa `+` per il `group_id` (`milan`, `turin`), fissa esattamente `NDATA` al terzo livello e usa `+` per `edge_node_id`. Esclude `DDATA` (4°+5° livello) e altri tipi di messaggio.
- **Perché gli altri distrattori sono errati**: *A* è **sintatticamente invalido** in MQTT perché `#` può comparire solo come ultimo carattere del filtro; *C* matcha anche eventuali livelli figli sotto `NDATA` (meno preciso, anche se in Sparkplug B `NDATA` ha 4 livelli); *D* matcha solo `gw01` e include `NBIRTH`, non `turin/gw02`.

---

### Domanda 11 (CoAP/DTLS vs HTTP/REST su Reti Constrained)
Un contatore gas su rete **NB-IoT** a batteria deve inviare 18 byte di telemetria ogni 6 ore verso un server cloud e ricevere occasionalmente conferma affidabile. Per minimizzare l'overhead di rete e il consumo energetico della radio evitando il 3-way handshake TCP, quale protocollo applicativo è ottimale?
- **A)** HTTP/1.1 POST over TLS 1.3 con header Keep-Alive.
- **B)** WebSockets (WSS) con connessione persistente 24/7.
- **C)** CoAP over UDP/DTLS utilizzando messaggi `CON` (Confirmable).
- **D)** MQTT over TCP con QoS 2 e Keep-Alive di 10 secondi.

**Risposta Corretta**: **C**
- **Spiegazione**: **CoAP** opera su **UDP** (nessun 3-way handshake TCP), ha un header fisso di soli 4 byte, protegge i dati con **DTLS** e offre affidabilità selettiva tramite messaggi `CON` (con `ACK`), ideale per nodi NB-IoT/6LoWPAN a batteria.
- **Perché gli altri distrattori sono errati**: *A*, *B* e *D* richiedono TCP e/o connessioni persistenti con keep-alive frequenti che prosciugano la batteria su NB-IoT.

---

### Domanda 12 (Serializzazione Payload: JSON vs Protobuf vs CBOR)
Un sensore LoRaWAN in EU868 opera a **SF12** (payload applicativo massimo **51 byte**). Il payload JSON attuale è lungo **84 byte** e causa il troncamento/scarto dei pacchetti. Il team vuole ridurre la dimensione sotto i 25 byte **senza dover distribuire file di schema (`.proto`) compilati** ai decoder di terze parti. Quale formato risponde meglio al requisito?
- **A)** XML compresso con indentazione ridotta.
- **B)** CBOR (RFC 8949), eventualmente con chiavi intere.
- **C)** JSON codificato in Base64.
- **D)** CSV con intestazioni ripetute in ogni pacchetto.

**Risposta Corretta**: **B**
- **Spiegazione**: **CBOR** è un formato binario *self-describing* (schema-less, a differenza di Protobuf che richiede file `.proto`) che riduce drasticamente la dimensione del payload rispetto a JSON, rientrando comodamente nei 51 byte di SF12.
- **Perché gli altri distrattori sono errati**: *A* (XML) è ancora più verboso di JSON; *C* (Base64) **aumenta** la dimensione del +33%; *D* spreca byte ripetendo intestazioni testuali.

---

## Dominio 4 — Edge Computing, Cloud Ingestion & Time-Series Data (Domande 13–16)

### Domanda 13 (InfluxDB — Series Cardinality Explosion)
Dopo 3 settimane in produzione, il server **InfluxDB** che raccoglie telemetria da 500 sensori va ripetutamente in **Out-Of-Memory (OOM)**. Analizzando lo script di ingestion trovi questa riga di **Line Protocol**:
```text
telemetry,device_id=dev01,request_uuid=9f8a7c12-4b3e,temp_val=23.41 status=1i 1733270400000000000
```
Qual è la causa esatta del crash OOM?
- **A)** Il timestamp in nanosecondi supera il limite a 32-bit di InfluxDB.
- **B)** `request_uuid` e `temp_val` sono stati inseriti come **Tags** invece che come **Fields**, causando un'esplosione della cardinalità dell'indice in RAM.
- **C)** Il suffisso `i` su `status=1i` forza l'allocazione di stringhe non compresse.
- **D)** InfluxDB non supporta più di 100 dispositivi contemporanei senza TimescaleDB.

**Risposta Corretta**: **B**
- **Spiegazione**: In InfluxDB i **Tags** (prima dello spazio) vengono indicizzati in memoria per creare *series* uniche. Inserire un UUID univoco per ogni messaggio e un float continuo (`temp_val`) nei Tags crea milioni di serie uniche (*Series Cardinality Explosion*), saturando la RAM. Vanno spostati nei **Fields** (dopo lo spazio).
- **Perché gli altri distrattori sono errati**: *A* è falso (i timestamp InfluxDB sono int64 in nanosecondi); *C* è falso (`1i` indica un intero a 64-bit, formato standard); *D* è falso.

---

### Domanda 14 (Edge Store-and-Forward & Mosquitto Bridge)
Un impianto minerario remoto usa un gateway Raspberry Pi con **Eclipse Mosquitto** configurato come bridge verso un broker Cloud via link satellitare intermittente (cadute di 2–3 ore al giorno). I dati vengono persi durante i blackout di rete. Quali parametri in `mosquitto.conf` garantiscono il funzionamento **Store-and-Forward** senza perdita di messaggi QoS 1?
- **A)** `persistence false` e `cleansession true` sul bridge, con pubblicazione QoS 0.
- **B)** `persistence true`, `persistence_location /var/lib/mosquitto/`, `cleansession false` sul bridge e pubblicazione con QoS 1.
- **C)** `allow_anonymous true` e `max_inflight_messages 0`.
- **D)** Sostituire MQTT con HTTP GET senza buffer locale.

**Risposta Corretta**: **B**
- **Spiegazione**: `persistence true` salva su disco la coda dei messaggi e lo stato sessione (resistendo anche a riavvii del gateway); `cleansession false` sul bridge mantiene la sessione persistente e accoda i messaggi **QoS 1** finché il link satellitare non torna online.
- **Perché gli altri distrattori sono errati**: *A* disabilita la persistenza e QoS 0 non viene accodato offline; *C* apre una falla di sicurezza senza risolvere il buffering su disco; *D* perde ogni dato durante i blackout.

---

### Domanda 15 (Digital Twin / Device Shadow Reconciliation)
Un sistema di irrigazione smart a batteria dorme per 4 ore. Alle 10:00 l'utente imposta dall'app mobile `valve = "OPEN"`. Alle 12:00 il dispositivo si sveglia e si riconnette al Cloud. Come apprende il dispositivo che deve aprire la valvola tramite il pattern **Device Shadow / Digital Twin**?
- **A)** L'app mobile mantiene aperta una connessione TCP diretta verso l'IP privato del sensore finché non si sveglia.
- **B)** Il Cloud salva `desired.valve = "OPEN"`, calcola il **`delta`** rispetto a `reported.valve = "CLOSED"` e lo consegna al dispositivo al risveglio; il dispositivo apre la valvola e aggiorna `reported.valve = "OPEN"`.
- **C)** Il dispositivo esegue un OTA completo del firmware per cambiare lo stato della valvola.
- **D)** Il Cloud invia un pacchetto MQTT QoS 0 alle 10:00 sperando che il sensore sia sveglio.

**Risposta Corretta**: **B**
- **Spiegazione**: Il **Device Shadow** disaccoppia lo stato desiderato (`desired`) dallo stato attuale del dispositivo (`reported`), esponendo il `delta` al dispositivo appena torna online.
- **Perché gli altri distrattori sono errati**: *A* è impossibile (dispositivo dormiente e dietro NAT); *C* è sproporzionato; *D* perde il comando perché QoS 0 non viene accodato.

---

### Domanda 16 (OTA Updates & Rollback A/B)
Durante un aggiornamento OTA di 10.000 termostati, un bug nella versione `v2.1` impedisce al dispositivo di connettersi al Wi-Fi dopo il riavvio. Quale architettura firmware evita che i termostati diventino permanentemente inutilizzabili (*bricked*)?
- **A)** Sovrascrivere direttamente la singola partizione applicativa e verificare un checksum CRC32 prima del riavvio.
- **B)** Partizionamento Flash **A/B (Dual-Bank)** con stato `PENDING_VERIFY`, self-test di connettività al boot e **rollback automatico** via bootloader/watchdog alla partizione precedente `v2.0` se il self-test fallisce.
- **C)** Disabilitare il Watchdog Timer durante il primo avvio del nuovo firmware per dargli tempo infinito di riconnettersi.
- **D)** Comprimere il firmware in formato `.zip` prima dell'invio HTTP.

**Risposta Corretta**: **B**
- **Spiegazione**: Con **A/B partitioning**, il vecchio firmware funzionante resta intatto nella partizione `ota_0`. Se `ota_1` (`PENDING_VERIFY`) non supera il self-test di rete entro il timeout del watchdog e non conferma la validità, il bootloader ripristina automaticamente `ota_0`.
- **Perché gli altri distrattori sono errati**: *A* non ha una copia di fallback (CRC32 verifica solo l'integrità del file, non l'assenza di bug logici); *C* lascerebbe il dispositivo bloccato per sempre; *D* non previene bug post-boot.

---

## Dominio 5 — Security-by-Design, Provisioning & Lifecycle (Domande 17–20)

### Domanda 17 (PKI, mTLS & Compromissione Fisica)
Un'azienda scopre che un attaccante ha smontato un sensore IoT rubato da un cantiere e sta tentando di iniettare telemetria falsa nel broker Cloud. L'architettura è stata progettata seguendo le best practice **Security-by-Design** (Secure Element + certificati X.509 univoci per dispositivo + mTLS + ACL per-device). Qual è l'impatto reale dell'incidente e qual è l'azione di contenimento corretta?
- **A)** L'intera flotta di 50.000 dispositivi è compromessa; bisogna rigenerare la Root CA e sostituire fisicamente tutti i sensori.
- **B)** La chiave privata è protetta nel Secure Element; se anche l'attaccante usasse il dispositivo fisico stesso, può accedere solo al proprio topic (ACL) e l'operatore può **revocare selettivamente il singolo certificato** senza impattare gli altri 49.999 dispositivi.
- **C)** Bisogna cambiare la password Wi-Fi condivisa su tutti i cantieri.
- **D)** L'attaccante può decifrare tutto il traffico passato degli altri 49.999 sensori.

**Risposta Corretta**: **B**
- **Spiegazione**: Con identità X.509 univoche in **Secure Element**, **mTLS** e **ACL least-privilege**, il blast radius è limitato a un singolo dispositivo, isolabile istantaneamente revocando il suo certificato.
- **Perché gli altri distrattori sono errati**: *A* descrive il fallimento catastrofico delle *chiavi condivise* ("class keys"); *C* non risolve l'autenticazione verso il broker; *D* è falso grazie a chiavi univoche e Perfect Forward Secrecy (ECDHE) di TLS 1.2/1.3.

---

### Domanda 18 (Secure Boot & Downgrade Attack)
Un attaccante intercetta un pacchetto OTA e sostituisce il firmware `v3.2` con una vecchia immagine **`v1.0` ufficialmente firmata dal produttore** due anni fa, nota per contenere una vulnerabilità critica di buffer overflow nel parser MQTT. Il dispositivo ha il **Secure Boot** attivo. Come impedisce il sistema questo attacco?
- **A)** Il Secure Boot rifiuta automaticamente qualsiasi firmware più vecchio di 12 mesi leggendo la data del file.
- **B)** Un **Anti-Rollback Monotonic Counter** memorizzato in hardware **eFuse/OTP** verifica che `security_version(v1.0) < eFuse_min_version`, bloccando il boot della vecchia immagine anche se la sua firma digitale è valida.
- **C)** La Flash Encryption impedisce l'esecuzione di firme RSA più vecchie.
- **D)** TLS impedisce al server di inviare vecchie versioni del firmware.

**Risposta Corretta**: **B**
- **Spiegazione**: La firma digitale da sola non blocca un *downgrade attack* perché la vecchia immagine è comunque firmata legittimamente. Serve un **contatore monotonico hardware (eFuse/OTP)** che avanza ad ogni patch di sicurezza impedendo l'avvio di versioni con `security_version` inferiore.
- **Perché gli altri distrattori sono errati**: *A* è errato (i MCU spesso non hanno un orologio affidabile al boot e i timestamp file non sono una difesa); *C* protegge la confidenzialità della Flash, non il rollback; *D* protegge solo il canale, non la versione del binario.

---

### Domanda 19 (PBQ — Hardening Configurazione Broker MQTT & ACL)
Un auditor di sicurezza analizza il seguente file `mosquitto.conf` di produzione e segnala **3 vulnerabilità critiche**:
```conf
listener 1883 0.0.0.0
allow_anonymous true
acl_file /etc/mosquitto/acl
```
E nel file `acl`:
```text
pattern readwrite devices/#
```
Quale intervento corregge **tutte** le vulnerabilità segnalate?
- **A)** Cambiare la porta da `1883` a `1884` per security-by-obscurity e lasciare `allow_anonymous true`.
- **B)** Abilitare listener `8883` con TLS/mTLS (`require_certificate true`, `use_identity_as_username true`), impostare `allow_anonymous false` e restringere l'ACL a `pattern readwrite devices/%u/#`.
- **C)** Rimuovere `acl_file` e attivare `persistence true`.
- **D)** Abilitare WebSockets sulla porta `80` senza TLS.

**Risposta Corretta**: **B**
- **Spiegazione**: Corregge tutte e 3 le vulnerabilità: (1) cifra e autentica con **mTLS** su porta `8883` invece di plaintext `1883`, (2) disabilita l'accesso anonimo (`allow_anonymous false`), (3) applica **least privilege** tramite `%u` (CN del certificato client) impedendo il movimento laterale tra dispositivi.
- **Perché gli altri distrattori sono errati**: *A* è security-by-obscurity senza cifratura né autenticazione; *C* peggiora la sicurezza eliminando l'ACL; *D* resta in chiaro.

---

### Domanda 20 (Provisioning Scalabile & End-of-Life)
Devi progettare il ciclo di vita di una flotta di 100.000 smart meter prodotti in una fabbrica terzista non completamente fidata, con vita utile prevista di 10 anni. Quale combinazione di pratiche copre correttamente sia il **provisioning iniziale** sia la **manutenzione/dismissione (EoL)**?
- **A)** Usare una singola password hardcoded nel firmware, certificati senza scadenza e nessuna procedura di dismissione.
- **B)** Adottare **Secure Element pre-provisionati** (o **Just-in-Time Provisioning** con CA intermedia isolata), disabilitare JTAG/SWD via eFuse in produzione, implementare **Certificate Rotation** automatica + **SBOM** per patch CVE, e prevedere revoca certificato + *crypto-shredding* al decommissioning.
- **C)** Lasciare attiva la porta UART root console per facilitare i tecnici sul campo per tutti i 10 anni.
- **D)** Generare le chiavi private sul server web della fabbrica terzista e spedirle via email al team cloud.

**Risposta Corretta**: **B**
- **Spiegazione**: Copre l'intero ciclo di vita sicuro: identità protetta fin dalla fabbrica (zero esposizione chiavi al terzista), hardening fisico (JTAG/SWD bloccati), continuità operativa su 10 anni (Certificate Rotation + SBOM/OTA) e dismissione sicura (revoca + wipe).
- **Perché gli altri distrattori sono errati**: *A* viola OWASP IoT I1 e I7; *C* viola I10 (Physical Hardening); *D* compromette l'intera catena di fiducia (chiavi private mai generate/trasmesse in chiaro da terze parti).
