# Mock Exam KNX Partner — 20 Domande & Scenari Pratici ETS6 con Soluzioni

- **Formato**: 20 domande ad alta difficoltà (16 teorico-applicative multi-dominio + 4 scenari pratici ETS6 / analisi diagnostica).
- **Tempo consigliato**: 35 minuti.
- **Soglia target preparazione**: >= 17/20 (85%; esame ufficiale KNX Partner >= 50% su teoria e >= 50% su pratica).

---

## Domande (1–20)

### Domanda 1 — Topologia & Indirizzi Fisici
In un edificio con 2 Aree, quale dei seguenti Indirizzi Fisici (`Individual Address`) è **obbligatoriamente** assegnato a un **Line Coupler** che collega la Linea 3 dell'Area 2 alla relativa Main Line?
- **A)** `2.0.0`
- **B)** `2.3.0`
- **C)** `2.3.1`
- **D)** `0.2.3`

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) `2.3.0`**
- **Spiegazione**:
  - Un **Line Coupler** ha sempre il campo Device `D = 0` (`A.L.0`). Per la Linea 3 dell'Area 2 l'indirizzo è `2.3.0`.
  - **Perché A è errata**: `2.0.0` è l'**Area Coupler** che collega la Main Line `2.0` alla Backbone `0.0`.
  - **Perché C è errata**: `2.3.1` è un normale dispositivo (o un vecchio Line Repeater) sulla Linea `2.3`.
  - **Perché D è errata**: `0.2.3` non è valido come Line Coupler (Area 0 è riservata alla Backbone `0.0.x`).
</details>

---

### Domanda 2 — Limiti di Cablaggio KNX TP1
Un installatore cabla un singolo segmento di linea KNX TP1 con una PSU da 640 mA posta al centro del quadro. Partono due rami principali opposti: Ramo Est lungo `340 m` (con un dispositivo all'estremità) e Ramo Ovest lungo `390 m` (con un dispositivo all'estremità), più una diramazione Nord di `180 m` dal quadro. L'installazione è conforme allo standard KNX TP1?
- **A)** Sì, perché la somma totale dei cavi è `910 m` (<= 1000 m).
- **B)** No, perché viola sia il limite massimo PSU-dispositivo (`350 m`) sia il limite massimo dispositivo-dispositivo (`700 m`).
- **C)** No, perché la topologia a stella non è ammessa in KNX TP1.
- **D)** Sì, purché si installino resistenze di terminazione da 120 Ohm alle estremità dei tre rami.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - Anche se la lunghezza totale è `340 + 390 + 180 = 910 m <= 1000 m`, il Ramo Ovest misura **`390 m > 350 m`** (viola il limite PSU -> dispositivo) e la distanza tra i dispositivi estremi Est-Ovest è **`340 + 390 = 730 m > 700 m`** (viola il limite dispositivo -> dispositivo).
  - **Perché A è errata**: Tutte e tre le regole (`<= 1000 m`, `<= 700 m`, `<= 350 m`) devono essere soddisfatte simultaneamente.
  - **Perché C è errata**: Linea, Stella e Albero sono tutte ammesse (solo l'**Anello** è vietato).
  - **Perché D è errata**: KNX TP1 non richiede resistenze di terminazione.
</details>

---

### Domanda 3 — Ruolo della Bobina Choke (Drossel)
Cosa accade se si alimenta una linea bus KNX TP1 utilizzando un normale alimentatore industriale 29 V DC **privo** di bobina di disaccoppiamento (*choke*)?
- **A)** I dispositivi si bruciano immediatamente per sovratensione.
- **B)** I dispositivi si accendono (LED alimentazione OK), ma la comunicazione bus fallisce perché l'alimentatore cortocircuita gli impulsi AC del telegramma.
- **C)** La comunicazione funziona solo a 1200 bps invece che a 9600 bps.
- **D)** I dispositivi funzionano normalmente purché non ci siano più di 16 dispositivi sulla linea.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - I condensatori di uscita di un alimentatore DC standard presentano impedenza quasi nulla verso le componenti AC (gli impulsi di tensione del protocollo TP1), assorbendo/cortocircuitando il segnale dati. La choke separa la DC (che passa) dal segnale AC (alta impedenza) e genera l'impulso di equalizzazione.
  - **Perché A, C, D sono errate**: La tensione 29 V DC non danneggia i dispositivi, il baud rate TP1 è fisso a 9600 bps e il problema si verifica anche con soli 2 dispositivi.
</details>

---

### Domanda 4 — Routing Counter (Hop Count)
Un telegramma con Routing Counter iniziale impostato a `6` parte dalla Linea `1.1`, attraversa il Line Coupler `1.1.0`, l'Area Coupler `1.0.0`, l'Area Coupler `2.0.0` e il Line Coupler `2.5.0` per raggiungere un attuatore sulla Linea `2.5`. Quale valore di Routing Counter legge l'attuatore?
- **A)** `6`
- **B)** `4`
- **C)** `2`
- **D)** `0` (il telegramma viene scartato prima di arrivare)

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **C) `2`**
- **Spiegazione**:
  - Ogni Coupler (LC o AC) decrementa il Routing Counter di `1`. Il telegramma attraversa **4 Coupler** (`1.1.0` -> `5`, `1.0.0` -> `4`, `2.0.0` -> `3`, `2.5.0` -> `2`).
  - **Perché A è errata**: Il valore resta immutato solo se `RC = 7` (routing infinito).
  - **Perché B è errata**: `4` sarebbe il risultato attraversando solo 2 Line Coupler nella stessa Area.
  - **Perché D è errata**: Il telegramma verrebbe scartato solo se dovesse attraversare più di 6 coupler.
</details>

---

### Domanda 5 — CSMA/CA e Priorità dei Telegrammi TP1
Due dispositivi iniziano a trasmettere contemporaneamente su una linea KNX TP1 libera: il Dispositivo A invia un telegramma con priorità **Alarm (`10`)** e il Dispositivo B invia un telegramma con priorità **High (`01`)**. Cosa accade sul bus?
- **A)** Entrambi i telegrammi si corrompono; entrambi i dispositivi attendono un backoff casuale e ritrasmettono.
- **B)** Vince il Dispositivo B (`High`) perché `01` < `10` in binario.
- **C)** Vince il Dispositivo A (`Alarm`) senza perdita di tempo; il Dispositivo B cede immediatamente il bus e ritrasmette appena libero.
- **D)** Interviene il Line Coupler che assegna il token prima a uno e poi all'altro.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **C)**
- **Spiegazione**:
  - KNX TP1 usa **CSMA/CA non distruttivo** con bit `0` dominante e trasmissione **LSB-first** (il bit 2 viaggia prima del bit 3). Per `Alarm (10)` il bit 2 è `0`, mentre per `High (01)` il bit 2 è `1`. Quindi `Alarm` prevale immediatamente su `High` senza corruzione.
  - **Perché A è errata**: Quello è CSMA/CD (Ethernet legacy), non CSMA/CA KNX.
  - **Perché B è errata**: Trappola classica: non conta il valore numerico MSB-first, ma l'ordine LSB-first (`System 00` > `Alarm 10` > `High 01` > `Low 11`).
  - **Perché D è errata**: KNX non usa token passing né master centrale.
</details>

---

### Domanda 6 — Meccanismo ACK / NACK su Bus TP1
Un pulsante invia un `GroupValueWrite` su un Group Address ascoltato da 3 attuatori sulla stessa linea. Due attuatori ricevono correttamente il telegramma e rispondono `ACK` (`0xCC`), mentre il terzo rileva un errore di parità e risponde `NACK` (`0x0C`). Cosa vede il pulsante mittente e come si comporta?
- **A)** Vede `ACK` per maggioranza (2 contro 1) e considera conclusa la trasmissione.
- **B)** Vede `NACK` (perché i bit `0` del `NACK` dominano sui bit `1` dell'`ACK`) e **ripete** il telegramma con il bit Repeat = `0` (fino a 3 ripetizioni).
- **C)** Vede una collisione irreversibile e si mette in stato di blocco fino al reset.
- **D)** Invia un telegramma point-to-point solo al terzo attuatore.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - Poiché tutti i destinatari rispondono simultaneamente dopo `t1` (15 bit time) e il bit `0` è fisicamente dominante sul bit `1`, l'AND logico sul filo tra `ACK (11001100)` e `NACK (00001100)` produce **`00001100` (`NACK`)**. Il mittente quindi ritrasmette (max 3 ripetizioni) impostando il Repeat flag a `0`.
  - **Perché A, C, D sono errate**: Non esiste maggioranza sul bus fisico, non si blocca il dispositivo, e il mittente in multicast di gruppo non conosce gli Individual Address dei destinatari.
</details>

---

### Domanda 7 — Decodifica Datapoint Type `18.001` (Scenari)
In ETS6 hai configurato la **Scena 4 ("Relax")** su un pulsante e su un dimmer. Quale byte esadecimale viene trasmesso sul bus quando l'utente **richiama** la Scena 4, e quale quando la **salva (learn)**?
- **A)** Recall: `0x04` \| Save: `0x84`
- **B)** Recall: `0x03` \| Save: `0x83`
- **C)** Recall: `0x04` \| Save: `0x44`
- **D)** Recall: `0x03` \| Save: `0x04`

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) Recall: `0x03` | Save: `0x83`**
- **Spiegazione**:
  - Il `DPT 18.001` codifica le 64 scene ETS (`1..64`) in formato **0-based (`0..63`)** nei bit `5..0`, e usa il **bit 7 (`0x80` = 128)** come bit di apprendimento/salvataggio (`0` = Recall, `1` = Save). Quindi Scena 4 -> `4 - 1 = 3` (`0x03`); Save Scena 4 -> `3 + 128 = 131` (`0x83`).
  - **Perché A, C, D sono errate**: A dimentica l'offset `-1`; C usa il bit 6 invece del bit 7; D non imposta il bit di salvataggio.
</details>

---

### Domanda 8 — Decodifica Datapoint Type `5.001` (Scaling %)
Un attuatore dimmer riceve sul Group Address di valore assoluto (`DPT 5.001`) il byte esadecimale **`0xCC`** (decimale `204`). A quale percentuale di luminosità si imposta la lampada?
- **A)** `20,4%`
- **B)** `50%`
- **C)** `80%`
- **D)** `100%`

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **C) `80%`**
- **Spiegazione**:
  - `DPT 5.001` mappa il range `0..255` linearmente su `0%..100%`: `204 / 255 * 100 = 80.0%`.
  - **Perché A, B, D sono errate**: `50%` è `128` (`0x80`); `100%` è `255` (`0xFF`); `204` non si divide per 10.
</details>

---

### Domanda 9 — Decodifica Datapoint Type `9.001` (Temperatura)
Un termostato trasmette il payload a 2 byte `0x0C 0x1A` su un Group Address `DPT 9.001`. Ricordando che `Valore = (0.01 * M) * 2^E` (con `E` nei bit 14..11 e `M` nei bit 10..0 con segno nel bit 15), quale temperatura è rappresentata?
- **A)** `10,50 °C`
- **B)** `21,00 °C`
- **C)** `24,50 °C`
- **D)** `-21,00 °C`

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B) `21,00 °C`**
- **Spiegazione**:
  - `0x0C1A` in binario = `0 0001 10000011010`: Segno = `0` (positivo), `E = 0001` = `1`, `M = 10000011010_2 = 1024 + 16 + 8 + 2 = 1050`.
  - `Valore = (0.01 * 1050) * 2^1 = 10.50 * 2 = +21.00 °C`.
  - **Perché A, C, D sono errate**: A dimentica la moltiplicazione per `2^1`; D inverte il segno; C ha mantissa diversa.
</details>

---

### Domanda 10 — Installazione Fisica SELV e Cavo KNX
All'interno di una cassetta di derivazione sono presenti conduttori sguainati della rete 230 V AC e i fili sguainati rosso/nero del cavo bus KNX (`YCYM 2x2x0.8`). Quale requisito normativo SELV deve essere rispettato?
- **A)** I fili bus devono essere collegati allo schermo di terra della cassetta.
- **B)** Nessun requisito particolare, perché il bus è a 29 V DC.
- **C)** Deve essere garantita una distanza minima di **4 mm** tra i conduttori sguainati oppure l'inserimento di un **setto separatore isolante**.
- **D)** È obbligatorio usare un cavo separato in fibra ottica dentro tutte le cassette.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **C)**
- **Spiegazione**:
  - Quando il cavo KNX mantiene la propria guaina verde integra (isolamento 4 kV), può essere posato adiacente a cavi 230 V AC. Quando invece i singoli conduttori sono **sguainati** (in cassetta o quadro), occorrono almeno **4 mm** di separazione o un **setto isolante** per mantenere la sicurezza SELV.
  - **Perché A, B, D sono errate**: I fili bus non vanno mai a terra (e lo schermo non si collega sui dispositivi); la bassa tensione SELV richiede proprio protezione dal contatto accidentale col 230 V AC; la fibra ottica non è richiesta.
</details>

---

### Domanda 11 — KNXnet/IP Tunneling vs Routing
Devi collegare 3 palazzine diverse di un campus universitario sfruttando la rete Ethernet aziendale come Backbone KNX, mantenendo il filtraggio del traffico tra gli edifici. Quale dispositivo e quale protocollo devi utilizzare?
- **A)** 3 KNX IP Interface in modalità **Tunneling** (`UDP 3671` unicast).
- **B)** 3 KNX IP Router in modalità **Routing** (multicast **`224.0.23.12:3671`**) con Filter Table attiva.
- **C)** 3 Line Repeater collegati direttamente allo switch Ethernet.
- **D)** Un solo KNX USB Interface collegato a un server centrale.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - Solo il **KNX IP Router** supporta il protocollo **KNXnet/IP Routing** (multicast `224.0.23.12:3671`), opera come Line/Area Coupler (`A.L.0` / `A.0.0`) e dispone di **Filter Table**.
  - **Perché A è errata**: Le KNX IP Interface fanno solo Tunneling unicast (es. programmazione ETS o singolo BMS) e non collegano linee KNX tra loro né hanno Filter Table.
  - **Perché C e D sono errate**: I Line Repeater sono dispositivi TP1 (non Ethernet); USB ha un limite di 5 m e non fa backbone tra palazzine.
</details>

---

### Domanda 12 — KNX IP Secure vs KNX Data Secure
Un'azienda installa KNX IP Router con **KNX IP Secure** abilitato sulla rete LAN aziendale, ma lascia tutti i dispositivi TP1 in campo in modalità *Plain (Non-Secure)*. Un malintenzionato accede a una scatola di derivazione esterna in giardino e collega un laptop con interfaccia USB direttamente al cavo bus verde TP1. L'impianto è protetto dall'invio di comandi falsi (es. apertura cancello)?
- **A)** Sì, perché KNX IP Secure cifra l'intero impianto inclusa la linea TP1.
- **B)** Sì, perché la password di progetto ETS6 blocca automaticamente qualsiasi interfaccia USB non autorizzata.
- **C)** No, perché KNX IP Secure protegge solo il tratto Ethernet IP; per proteggere i telegrammi sul doppino TP1 serve **KNX Data Secure** (AES-128 CCM + Group Keys) sui dispositivi coinvolti.
- **D)** Sì, purché la linea esterna abbia un Line Coupler tradizionale (senza Secure).

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **C)**
- **Spiegazione**:
  - **KNX IP Secure** cifra e autentica solo i pacchetti KNXnet/IP sulla rete IP. Sul doppino TP1 i telegrammi restano in chiaro a meno che non sia abilitato **KNX Data Secure** end-to-end tra sensore e attuatore.
  - **Perché A, B, D sono errate**: IP Secure non si estende a TP1; la password di progetto ETS6 protegge il file `.knxproj` sul PC, non il bus fisico in chiaro; un Line Coupler tradizionale filtra i GA ma non autentica i mittenti.
</details>

---

### Domanda 13 — Gestione Chiavi KNX Secure (FDSK)
Durante la manutenzione di un impianto KNX Data Secure, un tecnico esegue un *Master Reset* su un attuatore sicuro ma si accorge di aver perso il cartoncino con il QR Code / **FDSK (Factory Default Setup Key)** e di non averne copia nel progetto ETS6. Qual è la conseguenza?
- **A)** ETS6 può ricalcolare automaticamente la FDSK leggendo il Serial Number dal bus.
- **B)** Il dispositivo non potrà più essere messo in servizio in modalità **KNX Secure** (poiché la FDSK univoca di fabbrica è indispensabile per il primo handshake sicuro).
- **C)** Basta impostare la FDSK di default `0000-0000-0000-0000`.
- **D)** La KNX Association invia una nuova FDSK via multicast `224.0.23.12`.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - Per sicurezza crittografica, la **FDSK** non è mai leggibile dal bus né derivabile dal Serial Number. Dopo un Master Reset, il dispositivo ripristina la FDSK di fabbrica e accetta il nuovo commissioning sicuro solo da chi dimostra di possederla.
  - **Perché A, C, D sono errate**: Tutte violerebbero il modello di sicurezza ISO 22510; non esiste alcuna FDSK universale né recupero remoto via multicast.
</details>

---

### Domanda 14 — Group Objects & Flags (`C / R / W / T / U / I`)
Hai 3 pulsanti KNX (`1.1.1`, `1.1.2`, `1.1.3`) configurati in modalità **Toggle (commutazione ON/OFF)** collegati allo stesso Group Address `1/1/1` insieme all'ingresso comando di un attuatore switch (`1.1.10`). Affinché premendo un pulsante qualsiasi la luce si accenda/spenga sempre al **primo tocco** (senza dover premere due volte), quali flag devono essere attivi sui Group Object dei **3 pulsanti**?
- **A)** `C, T` (Communication, Transmit)
- **B)** `C, R, T` (Communication, Read, Transmit)
- **C)** `C, W, T` (Communication, Write, Transmit)
- **D)** `C, W, U, I` (senza `T`)

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **C) `C, W, T`**
- **Spiegazione**:
  - Il pulsante deve trasmettere (`T`) quando premuto, ma deve anche aggiornare il proprio stato interno (`W`) quando un **altro** pulsante invia ON o OFF su `1/1/1`! Senza `W`, se `1.1.1` accende la luce, `1.1.2` crede che sia ancora spenta e al primo tocco invierebbe un altro `ON`.
  - **Perché A è errata**: Manca `W` -> desincronizzazione dei pulsanti Toggle.
  - **Perché B è errata**: Attivare `R` su tutti e 3 i pulsanti viola la regola "al massimo UN flag `R` per Group Address".
  - **Perché D è errata**: Senza `T`, il pulsante non invierebbe mai comandi sul bus.
</details>

---

### Domanda 15 — Flag `R` (Read) su Group Address
Qual è la conseguenza diretta di lasciare il flag **`R` (Read)** attivo contemporaneamente su **due dispositivi diversi** associati allo stesso Group Address?
- **A)** ETS6 impedisce il download del progetto bloccando l'operazione.
- **B)** Alla ricezione di un `GroupValueRead`, entrambi i dispositivi inviano un `GroupValueResponse`, generando traffico superfluo e potenziali stati contrastanti.
- **C)** I due dispositivi entrano in cortocircuito elettrico sul bus TP1.
- **D)** Nessun dispositivo risponde al `GroupValueRead` per evitare conflitti.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - Entrambi i dispositivi sono autorizzati a rispondere alle letture: invieranno entrambi un `GroupValueResponse` (arbitrati via CSMA/CA uno dopo l'altro). Se hanno valori diversi, l'ultimo vince in modo imprevedibile.
  - **Perché A, C, D sono errate**: ETS6 non blocca il download (è un errore logico del progettista); CSMA/CA evita danni elettrici; entrambi rispondono anziché tacere.
</details>

---

### Domanda 16 — Group Monitor vs Bus Monitor
Durante il collaudo di un impianto, sospetti che un cavo danneggiato stia causando errori di parità, `NACK` e continue ripetizioni di telegrammi. Quale strumento di ETS6 devi usare e quale limitazione comporta?
- **A)** **Group Monitor**; permette anche di inviare comandi di test mentre mostra i `NACK`.
- **B)** **Bus Monitor**; opera in sola lettura (non permette di inviare `GroupValueWrite`/`Read` né di scaricare dispositivi mentre è attivo).
- **C)** **Line Scan**; mostra tutti i `NACK` in tempo reale.
- **D)** **Device Info**; legge il registro dei `NACK` dal Power Supply.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - Solo il **Bus Monitor** mostra i frame raw di livello Data Link inclusi `ACK`, `NACK`, `BUSY`, bit `Repeat=0` ed errori di checksum/parità. Per farlo mette l'interfaccia in modalità passiva dedicata (nessun invio manuale o download contemporaneo).
  - **Perché A è errata**: Il Group Monitor NON mostra `ACK`/`NACK` né ripetizioni di basso livello.
  - **Perché C e D sono errate**: Line Scan verifica la presenza dei dispositivi; la PSU KNX standard è un dispositivo passivo privo di indirizzo bus e registri di diagnostica.
</details>

---

### Domanda 17 — Scenario Pratico ETS6: Tapparelle & Sicurezza Vento
In un progetto ETS6 configuri una tenda da sole motorizzata (attuatore tapparelle `1.1.25`) controllata da un pulsante (`1.1.4`) e protetta da una stazione meteo (`1.1.30`). Per garantire che la tenda si riavvolga in sicurezza anche se la stazione meteo si guasta o il suo cavo viene tranciato, quale funzione devi abilitare nell'attuatore?
- **A)** Flag `I` (Init) sull'oggetto `Move Up/Down`.
- **B)** **Monitoring Time (Tempo di Sorveglianza Ciclica)** sull'oggetto *Wind Alarm* dell'attuatore + invio ciclico della stazione meteo con intervallo inferiore al timeout.
- **C)** Funzione *Staircase Lighting* con durata 60 secondi.
- **D)** Impostare il Routing Counter della stazione meteo a `7`.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - È il meccanismo *fail-safe* standard KNX per tende/veneziane: la stazione meteo invia ciclicamente lo stato vento (es. ogni 10 min) e l'attuatore sorveglia la ricezione (es. timeout 25 min). Se non riceve nulla entro il timeout, assume guasto sensore e porta la tenda in posizione di sicurezza (UP) bloccando i comandi manuali.
  - **Perché A, C, D sono errate**: Il flag `I` agisce solo all'avvio; Staircase è per le luci scale; `RC=7` riguarda il routing tra coupler.
</details>

---

### Domanda 18 — Scenario Pratico ETS6: Traffico Inter-Linea Bloccato
Durante l'esame pratico ETS6 hai aggiunto un nuovo Group Address `1/3/10` per collegare un pulsante sulla Linea `1.1` (`1.1.3`) a un dimmer sulla Linea `1.2` (`1.2.12`). Hai eseguito *Download Partial* su `1.1.3` e `1.2.12`. Premendo il pulsante, nel Group Monitor collegato sulla Linea `1.1` vedi il telegramma `1.1.3 -> 1/3/10`, ma la lampada sulla Linea `1.2` non si accende. Qual è la causa più probabile?
- **A)** Non hai eseguito il *Download Partial* sui **Line Coupler `1.1.0` e `1.2.0`** per aggiornare le rispettive **Filter Table**.
- **B)** I dimmer non possono essere comandati da una linea diversa.
- **C)** Devi cambiare l'indirizzo del Group Address in `0/0/0`.
- **D)** Manca la bobina choke sulla Main Line `1.0` (anche se altri comandi tra `1.1` e `1.2` funzionano già).

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **A)**
- **Spiegazione**:
  - È l'errore n. 1 dell'esame pratico ETS6! ETS6 aggiorna automaticamente le Filter Table *nel progetto*, ma finché non esegui il **Download** su entrambi i Line Coupler coinvolti (`1.1.0` e `1.2.0`), i coupler reali sul pannello continuano a bloccare il nuovo Group Address `1/3/10`.
  - **Perché B, C, D sono errate**: I GA attraversano normalmente qualsiasi linea/area; `0/0/0` è broadcast riservato; se altri comandi inter-linea funzionano, la PSU+choke della Main Line è già OK.
</details>

---

### Domanda 19 — Scenario Pratico ETS6: Analisi Raw Frame TP1
Nel Bus Monitor osservi il seguente telegramma TP1 (esadecimale):
`9C 11 08 0A 05 E1 00 80 <BCC>`
Quale interpretazione è **completamente corretta**?
- **A)** Prima trasmissione (`R=1`), Priorità System, da `1.1.8` a GA `1/2/5`, `GroupValueWrite` valore `1` (ON).
- **B)** Telegramma **ripetuto** (`R=0`), Priorità **Low**, da `1.1.8` a GA `1/2/5`, `GroupValueWrite` valore **`0` (OFF)**, `RC=6`.
- **C)** Telegramma ripetuto (`R=0`), Priorità Alarm, da `1.1.8` a IA `1.2.5`, `GroupValueRead`.
- **D)** Prima trasmissione (`R=1`), Priorità Low, da `1.1.8` a GA `1/2/5`, `GroupValueResponse` valore `0`.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **B)**
- **Spiegazione**:
  - `0x9C` = `1001 1100`: bit 5 (`Repeat`) = **`0`** (ripetuto!), bit 3..2 (`Priority`) = **`11`** (Low).
  - `0x11 0x08` = Source IA `1.1.8`.
  - `0x0A 0x05` con `0xE1` (`AT=1`, `RC=6`, `Len=1`) = Dest GA: `0x0A` = `00001_010` -> Main `1`, Mid `2`, Sub `5` = **`1/2/5`**.
  - `0x00 0x80` = `APCI 0x0080` (`GroupValueWrite`) con 6 bit dati = **`0` (OFF)**.
  - **Perché A, C, D sono errate**: `0xBC` sarebbe prima trasmissione (non `0x9C`); `0x80` è Write con dato `0` (non Read `0x00` né Response `0x40` né dato `1` = `0x81`).
</details>

---

### Domanda 20 — Scenario Pratico ETS6: LED di Stato Pulsante Non Aggiornato
Un pulsante KNX (`1.1.2`) comanda una luce tramite `1/1/1` (`Luce Cmd`) e possiede un LED di stato collegato a `1/1/101` (`Luce Status`). Quando la luce viene accesa da un altro pulsante o da uno scenario, il relè dell'attuatore (`1.1.10`) si chiude, ma il LED su `1.1.2` rimane spento. Nel Group Monitor non appare alcun telegramma su `1/1/101`. Quale verifica risolve il problema?
- **A)** Attivare il flag **`T` (Transmit)** (e verificare abilitazione parametro *Send Status*) sull'oggetto **Status** dell'attuatore `1.1.10`.
- **B)** Attivare il flag **`T` (Transmit)** sull'oggetto **LED Status** del pulsante `1.1.2`.
- **C)** Attivare il flag **`R` (Read)** sull'oggetto **LED Status** del pulsante `1.1.2`.
- **D)** Collegare il LED del pulsante al Group Address `1/5/1` dello scenario invece che allo stato dell'attuatore.

<details>
<summary><strong>Risposta Corretta e Spiegazione</strong></summary>

- **Risposta Corretta**: **A)**
- **Spiegazione**:
  - Il fatto che **nel Group Monitor non appaia alcun telegramma su `1/1/101`** dimostra che l'attuatore `1.1.10` non sta trasmettendo il proprio stato sul bus (flag `T` disattivo o parametro *Send status on change* disabilitato in ETS6).
  - **Perché B è errata**: Un LED è un oggetto puramente ricevente (`C, W, U`), non deve mai trasmettere (`T=OFF`).
  - **Perché C è errata**: Il flag `R` va solo sull'attuatore (fonte di verità), non sul LED.
  - **Perché D è errata**: Collegare il LED a un GA di scenario (`DPT 18.001`, 1 byte) è incompatibile col `DPT 1.001` (1 bit) del LED e non rifletterebbe lo stato reale del relè.
</details>
