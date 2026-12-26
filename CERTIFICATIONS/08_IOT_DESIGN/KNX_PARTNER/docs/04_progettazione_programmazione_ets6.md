# 04 — Progettazione & Programmazione con ETS6

> **Dominio d'Esame**: Project Design & Programming with ETS6 (~30% dell'esame teorico + 80% dell'esame pratico)

---

## 1. Flusso di Lavoro Ufficiale in ETS6

**ETS6 (Engineering Tool Software)** è l'unico software ufficiale multi-vendor della KNX Association per progettare, configurare e mettere in servizio impianti KNX. Il flusso di lavoro rigoroso richiesto all'esame pratico segue **7 fasi ordinate**:

```
  1. Nuovo Progetto (3-Level GA, Medium TP)
         |
  2. Building View (Edificio -> Piani -> Stanze -> Quadri)
         |
  3. Importazione Cataloghi (.knxprod / Online Catalog) & Aggiunta Dispositivi
         |
  4. Topology View (Aree, Linee, Coupler, assegnazione Individual Addresses A.L.D)
         |
  5. Parametrizzazione Dispositivi (abilitazione canali, funzioni, tipi di controllo)
         |
  6. Creazione Group Addresses (Main/Middle/Sub) & Associazione Group Objects + Audit Flag
         |
  7. Commissioning / Download (Individual Address -> Application Program -> Line Couplers!)
```

### Regole Chiave su File di Progetto e Cataloghi ETS6
- **`.knxproj`**: formato di esportazione/backup completo di un progetto ETS6 (può essere protetto da password).
- **`.knxprod`**: file di catalogo prodotto fornito dal costruttore (o scaricato direttamente dall'**ETS Online Catalog**).
- **Licenze ETS6**:
  - **Demo**: max **5 dispositivi** per progetto (gratuita, ideale per studio).
  - **Lite**: max **20 dispositivi** per progetto (spesso inclusa con voucher dopo il superamento del KNX Basic Course).
  - **Home**: max **64 dispositivi** (1 solo progetto).
  - **Professional**: dispositivi e progetti **illimitati** + tutte le app e diagnostica avanzata.

---

## 2. Group Objects (Communication Objects) e Flags `C / R / W / T / U / I`

Ogni funzione esposta da un dispositivo KNX (es. "Canale A — Comando ON/OFF", "Canale A — Stato", "Pulsante 1 — Dimming") è rappresentata in ETS6 da un **Group Object** (o *Communication Object*), caratterizzato da:
- **Dimensione / DPT** (es. `1 bit — DPT 1.001`).
- **Indirizzi di Gruppo associati**: un Group Object può essere collegato a **più Group Addresses**, ma il **primo** associato è sempre il **Sending Group Address** (l'unico su cui il dispositivo *trasmette*; sugli altri *ascolta* soltanto!).
- **6 Flag di Comunicazione (`C, R, W, T, U, I`)** che governano esattamente come l'oggetto interagisce con il bus:

| Flag | Nome Inglese | Significato Operativo | Quando Abilitarlo |
| :---: | :--- | :--- | :--- |
| **`C`** | **Communication** | **Abilitazione generale** dell'oggetto sul bus. Se disattivo (`-`), l'oggetto è completamente isolato dal bus! | **Sempre ON** su ogni Group Object usato. |
| **`R`** | **Read** | L'oggetto **risponde** (`GroupValueResponse`) quando riceve una richiesta di lettura (`GroupValueRead`) sul suo GA. | **ON su UN SOLO dispositivo** per ogni Group Address (tipicamente l'oggetto *Status* dell'attuatore o il valore di un sensore di temperatura). **MAI su due dispositivi sullo stesso GA!** |
| **`W`** | **Write** | L'oggetto **accetta e aggiorna** il proprio valore quando riceve un telegramma `GroupValueWrite` sul suo GA. | **ON sugli attuatori** (ingressi comando) e sui sensori che devono tenere sincronizzato il proprio stato interno (es. pulsante Toggle). |
| **`T`** | **Transmit** | L'oggetto **invia** un telegramma `GroupValueWrite` sul bus quando il suo valore interno cambia (es. pressione tasto o cambio stato relè). | **ON sui sensori** (pulsanti, sonde) e sugli oggetti **Status Feedback** degli attuatori. **OFF** sugli ingressi comando degli attuatori! |
| **`U`** | **Update** | L'oggetto **aggiorna** il proprio valore interno quando riceve un telegramma `GroupValueResponse` (risposta a una lettura altrui). | **ON** su LED di stato, display, visualizzatori e oggetti che devono sincronizzarsi ascoltando le risposte sul bus. |
| **`I`** | **Init** *(Read on Init)* | All'accensione o dopo il ritorno tensione bus, il dispositivo invia automaticamente un `GroupValueRead` per leggere il valore corrente. | Usare con **estrema cautela** (solo se necessario su display/logiche), per evitare **tempeste di telegrammi (bus storm)** al ripristino della corrente! |

### Matrice Pratica dei Flag Tipici (Da Memorizzare per l'Esame!)

| Tipo di Group Object | `C` | `R` | `W` | `T` | `U` | `I` | Motivazione |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| **Pulsante — Comando ON/OFF (Toggle)** | **X** | - | **X** | **X** | - | - | Trasmette (`T`) alla pressione; ascolta (`W`) per sapere se la luce è stata accesa/spenta da un altro pulsante! |
| **Pulsante — LED di Stato** | **X** | - | **X** | - | **X** | - | Riceve lo stato dall'attuatore (`W`) e si aggiorna anche su eventuali risposte (`U`). Non trasmette mai (`T=OFF`). |
| **Attuatore Switch — Ingresso Comando** | **X** | - | **X** | - | - | - | Riceve comandi (`W`), non trasmette (`T=OFF`), non risponde a letture sul comando (`R=OFF`, meglio usare l'oggetto Status). |
| **Attuatore Switch — Oggetto Stato (Status)** | **X** | **X** | - | **X** | - | - | Trasmette automaticamente ogni cambio di stato (`T`) e risponde alle interrogazioni di lettura (`R`). **Unico `R` sul GA di stato!** |
| **Sensore Temperatura / Luminosità** | **X** | **X** | - | **X** | - | - | Trasmette su variazione/ciclicamente (`T`) e risponde a richieste di lettura (`R`). |

> **Trappola d'esame**:
> 1. **Flag `R` duplicato**: Se due dispositivi collegati allo stesso Group Address hanno entrambi il flag **`R` attivo**, alla ricezione di un `GroupValueRead` risponderanno entrambi! Se i loro valori differiscono, creeranno traffico ridondante e stati incoerenti nei supervisori/LED. **Regola aurea KNX: al massimo UN flag `R` per Group Address.**
> 2. **Sending Group Address**: Un pulsante può accendere solo UN Group Address per singolo Group Object (il primo associato, contrassegnato con la lettera `S` o in grassetto in ETS6). Un attuatore invece può ascoltare **più** Group Addresses (es. `1/1/1` Luce Soggiorno + `1/1/0` Spegnimento Generale Piano 1 + `0/0/1` Tutto OFF).

---

## 3. Parametrizzazione degli Attuatori Principali in ETS6

### A. Switch Actuator (Attuatore Binario On/Off)
Funzioni standard richieste in ETS6:
- **Contatto NA (Normally Open) vs NC (Normally Closed)**: definisce lo stato fisico del relè.
- **Funzione Luce Scale (Staircase Lighting)**: accensione temporizzata (es. 120 s), con opzione *re-triggerable* (riavviabile) e *pre-warning* (lampeggio prima dello spegnimento).
- **Funzione Logica (AND / OR / XOR)** e **Blocco / Priorità (Lock / Forced Operation — DPT 2.001)**: impedisce che i comandi utente sovrascrivano un blocco (es. pulizia o sicurezza).
- **Comportamento su Bus Voltage Failure / Recovery**: cosa fa il relè se manca il bus 29 V DC e cosa fa al ripristino (*No change*, *OFF*, *ON*, *State before failure*).

### B. Dimming Actuator (Attuatore Dimmer)
Un canale dimmer ben configurato utilizza tipicamente **4–5 Group Addresses distinti**:
1. **Switch (1 bit — `DPT 1.001`)**: pressione breve sul pulsante -> accende/spegne.
2. **Relative Dimming (4 bit — `DPT 3.007`)**: pressione lunga sul pulsante -> inizia dimming su/giù; al rilascio invia `Stop` (`000`).
3. **Absolute Value (1 byte — `DPT 5.001`)**: imposta direttamente una percentuale (es. `70%` = `179`) da scenario o supervisore.
4. **Status On/Off (1 bit — `DPT 1.001`)** e **Status Value (1 byte — `DPT 5.001`)**: feedback reali per LED e display.

### C. Blind / Shutter Actuator (Attuatore Tapparelle e Veneziane)
Richiede almeno **2 Group Addresses di comando** (più opzionali per posizione e sicurezza):
1. **Move Up/Down (1 bit — `DPT 1.008`)**: pressione lunga -> avvia corsa completa (`0`=Su, `1`=Giù).
2. **Stop / Step Slat (1 bit — `DPT 1.007`)**: pressione breve -> ferma il movimento se in corsa, oppure inclina passo-passo le lamelle di una veneziana.
3. **Absolute Position / Slat (1 byte — `DPT 5.001`)**: posizionamento diretto (0% = tutta aperta in alto, 100% = tutta chiusa in basso).
4. **Parametri critici**: **Tempo di corsa totale** (es. 25 s, misurato cronometrando la tapparella reale per permettere il calcolo della percentuale!), **Tempo di inversione (Pause on reversal)** (es. 500 ms per proteggere il motore 230 V AC), **Allarmi Sicurezza (Vento / Pioggia / Gelo)** con **Monitoring Time ciclico** (se la stazione meteo smette di inviare lo stato "no vento" entro il timeout, l'attuatore porta la tenda in posizione di sicurezza in alto!).

### D. HVAC / Termoregolazione
- **Modalità operative (`DPT 20.102`)**: `1` = Comfort (es. 21 °C), `2` = Standby (-2 K), `3` = Night (-4 K), `4` = Frost/Heat Protection (es. 7 °C).
- **Regolazione**:
  - **2-Point Control (On/Off con isteresi)** -> semplice, oscillazioni di temperatura più ampie.
  - **PI Continuous (0–100%, `DPT 5.001`)** -> pilota valvole proporzionali motorizzate.
  - **PI PWM (Switching 1-bit, `DPT 1.001`)** -> pilota testine elettrotermiche (es. ciclo 15 min: 50% = 7,5 min ON / 7,5 min OFF).

### E. Scenari (`DPT 18.001`)
Gli scenari KNX sono **decentralizzati**: non serve un modulo scenari centrale!
- Un **unico Group Address** (es. `1/5/1 — Scenari Soggiorno`, `DPT 18.001`) viene collegato all'oggetto *Scene* di tutti gli attuatori coinvolti (luce, dimmer, tapparella, HVAC).
- Ogni attuatore memorizza **localmente** il proprio stato desiderato per ogni numero di scena (es. Scena 1 "Cinema": Dimmer = 20%, Tapparella = 100%, Luce soffitto = OFF).
- Quando il pulsante invia `Scena 1` (telegramma `0x00`), **un solo telegramma sul bus** coordina simultaneamente decine di attuatori senza generare picchi di traffico!

---

## 4. Modalità di Download in ETS6

| Modalità Download | Cosa Scrive nel Dispositivo | Richiede Tasto Programmazione Fisico? | Quando Usarla |
| :--- | :--- | :---: | :--- |
| **Download Individual Address** | Solo l'indirizzo fisico `A.L.D` | **Sì** (premere tasto Prog -> LED rosso acceso) | Prima messa in servizio o cambio indirizzo fisico. |
| **Download Partial** | Solo le modifiche ai parametri, GA e Flag rispetto all'ultimo download | **No** | Aggiornamenti incrementali veloci (uso quotidiano). |
| **Download Application** | Intero programma applicativo + parametri + GA | **No** | Primo download applicativo o dopo cambio versione/reset applicativo. |
| **Download All (Full)** | Individual Address + Application Program completo | **Sì** (se indirizzo non ancora assegnato) | Messa in servizio da zero di un dispositivo vergine. |
| **Overwrite Individual Address** | Sostituisce l'indirizzo di un dispositivo già noto senza premere il tasto | **No** | Sostituzione/riorganizzazione remota di dispositivi già indirizzati. |

---

## 5. Checklist Rapida del Capitolo

- [ ] Conosco la sequenza completa delle 7 fasi di progettazione in ETS6 e le differenze tra `.knxproj` e `.knxprod`.
- [ ] Padronanza totale dei 6 Flag **`C, R, W, T, U, I`** (in particolare: `R` su un solo dispositivo per GA, `W+T` sui pulsanti toggle, `W+U` sui LED di stato).
- [ ] So progettare da zero i Group Addresses per Switch, Dimmer (4-5 GA), Tapparelle (Move `1.008` + Stop/Step `1.007` + tempo corsa), HVAC e Scenari (`18.001` decentralizzati).
- [ ] Distinguo le 4 modalità di download di ETS6 e so quando serve premere il tasto fisico di programmazione.
