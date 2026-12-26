# 02 — Protocollo Bus TP1 & Telegrammi KNX

> **Dominio d'Esame**: KNX Bus Protocol TP1, Telegram Structure, Group Addresses & Datapoint Types (~20% dell'esame)

---

## 1. Accesso al Bus: CSMA/CA con Arbitraggio a Priorità

Il bus KNX TP1 utilizza un accesso multiplo decentralizzato **CSMA/CA (Carrier Sense Multiple Access with Collision Avoidance)** con risoluzione deterministica delle collisioni **senza perdita di tempo né corruzione dei dati** (arbitraggio non distruttivo bit-a-bit).

### Meccanismo Fisico (Dominante vs Recessivo)
- **Bit logico `1` (Recessivo / Idle)**: il trasmettitore **non invia alcun impulso** sul bus (la tensione rimane a 29 V DC).
- **Bit logico `0` (Dominante / Active)**: il trasmettitore assorbe un impulso di corrente, causando una **caduta di tensione di ~5–9 V** sul bus (durata 35 µs), seguita da un impulso positivo di equalizzazione indotto dalla bobina choke (69 µs).
- **Risoluzione collisioni**: ogni dispositivo **ascolta il bus mentre trasmette**. Se due dispositivi iniziano a trasmettere nello stesso istante (dopo l'attesa di bus libero `t_free = 50 bit time` ≈ 5,2 ms):
  - Finché inviano gli stessi bit, continuano entrambi.
  - Al primo bit in cui il Dispositivo A invia `0` (dominante) e il Dispositivo B invia `1` (recessivo), il bus assume lo stato **`0`**.
  - Il Dispositivo B rileva `0` invece del proprio `1`, **cede immediatamente il bus** e ritrasmette il proprio telegramma appena il bus torna libero. Il Dispositivo A **vince l'arbitraggio senza subire alcun danno al proprio telegramma**.

### Bit Encoding e Temporizzazione (9600 bps)
- **Baud rate TP1**: **9600 bit/s** fissi.
- **Durata di 1 bit**: `1 / 9600 s` ≈ **104 µs** (35 µs impulso attivo + 69 µs fase di equalizzazione).
- **Formato del singolo carattere (UART-like, 11 bit per byte)**:
  - `1 Start bit` (logico `0`)
  - `8 Data bit` (LSB first)
  - `1 Even Parity bit` (parità pari)
  - `1 Stop bit` (logico `1`)
  - Intervallo tra byte successivi: `2 bit time` (totale **13 bit time** per byte = ~1,35 ms/byte).
- **Durata di un telegramma tipico** (es. comando ON/OFF luce, ~9 byte + ACK): **~20 ms** (fino a ~40 ms per telegrammi lunghi). Ciò consente circa **25–50 telegrammi/secondo** su una singola linea TP1.

```
  Tensione Bus (V)
  35V |            ___                   (Equalizzazione da choke: 69 us)
  29V |___________/   \_______________________________________  <-- Idle / Bit '1'
  22V |   |___|                                                 <-- Impulso Bit '0' (35 us)
      |<-- 104 us (1 bit @ 9600 bps) -->|
```

---

## 2. Priorità dei Telegrammi

Poiché il bit `0` è dominante sul bit `1`, la priorità è codificata nei bit 3 e 2 del **Control Field** (il primo byte del telegramma). Chi ha uno `0` prima vince l'arbitraggio:

| Bit Priorità (b3 b2) | Nome Priorità | Ordine di Vittoria | Utilizzo Tipico |
| :---: | :--- | :---: | :--- |
| **`00`** | **System** | 1° (Massima) | Programmazione ETS, gestione rete, configurazione coupler. |
| **`10`** | **Alarm (Urgent)** | 2° | Allarmi critici (vento forte su tapparelle, rilevazione fumi/perdite). |
| **`01`** | **High (Normal)** | 3° | Comandi prioritari utente / sicurezza secondaria. |
| **`11`** | **Low (Auto)** | 4° (Default) | Funzioni standard di automazione (luci, dimmer, tapparelle, HVAC). |

> **Trappola d'esame**: Attenzione all'ordine binario! **`10` (Alarm)** ha priorità MAGGIORE di **`01` (High)**? No — verifica l'ordine di trasmissione **LSB-first**! In KNX i byte viaggiano **dal bit 0 al bit 7**. Il bit 2 viene trasmesso **prima** del bit 3!
> - `System = 00` -> trasmette `0`, poi `0` (vince sempre!)
> - `Alarm  = 10` -> trasmette b2=`0`, poi b3=`1` (vince contro `01` e `11`!)
> - `High   = 01` -> trasmette b2=`1`, poi b3=`0` (vince contro `11`!)
> - `Low    = 11` -> trasmette b2=`1`, poi b3=`1` (perde contro tutti!)
> Ecco perché `10` (Alarm) batte `01` (High) sul filo!

---

## 3. Struttura Completa del Telegramma KNX TP1 (Standard Frame)

Un telegramma KNX TP1 Standard (payload utile fino a **15 byte**) è composto da 8 campi principali, seguiti dall'Acknowledge (ACK):

```
+---------+-------------+-------------+-----------+-----------+--------------+----------+------+-----+
| Control | Source Addr |  Dest Addr  | AT|RC|Len | TPCI|APCI | Data Payload | Checksum |  t1  | ACK |
| 1 byte  |   2 bytes   |   2 bytes   |  1 byte   |  2 bytes  | 0..14 bytes  |  1 byte  | 15bt | 1 B |
+---------+-------------+-------------+-----------+-----------+--------------+----------+------+-----+
  Bit 5=0 se ripetuto                                          (<= 6 bit in APCI)        XOR    0xCC
```

### Dettaglio dei Singoli Campi
1. **Control Field (1 byte)**:
   - Bit 7 (`1`), Bit 6 (`0`): identifica Standard Frame (`10xx xx00`). Extended Frame usa `00xx xx00` (payload fino a 254 byte, usato da KNX Data Secure).
   - Bit 5 (**Repeat Flag — `R`**): `1` = prima trasmissione; **`0` = telegramma ripetuto** (in caso di mancato ACK, il mittente ripete fino a **3 volte**, quindi max 4 invii totali).
   - Bit 3–2: **Priority** (`00` System, `10` Alarm, `01` High, `11` Low).
2. **Source Address (2 byte)**: Indirizzo Fisico `A.L.D` del mittente (es. `1.1.5` = `0x1105`).
3. **Destination Address (2 byte)**:
   - Se **Address Type (`AT`) = `1`**: è un **Group Address** (es. `1/2/3`).
   - Se **Address Type (`AT`) = `0`**: è un **Individual Address** (es. `1.1.10`, usato da ETS).
4. **NPCI — Byte 5 (1 byte)**:
   - Bit 7: **AT** (`1` = Group Address, `0` = Individual Address).
   - Bit 6–4: **Routing Counter (RC)** (3 bit: default `6`, decrementato dai coupler, `7` = no decrement).
   - Bit 3–0: **Length (L)** (4 bit: numero di byte di payload utile da `1` a `15`).
5. **TPCI / APCI + Data**:
   - **TPCI** (Transport Layer): indica se è comunicazione connectionless (multicast di gruppo) o connection-oriented (programmazione ETS).
   - **APCI** (Application Layer): indica il comando:
     - `GroupValueRead` (`0x0000`) — richiesta lettura stato
     - `GroupValueResponse` (`0x0040`) — risposta a una lettura
     - `GroupValueWrite` (`0x0080`) — scrittura valore (il comando più comune: accendi luce, imposta dimmer, ecc.)
   - **Ottimizzazione dati <= 6 bit**: per dati brevi (es. 1 bit ON/OFF o 4 bit Dimming), il valore viene impacchettato **direttamente negli ultimi 6 bit del secondo byte APCI**, senza aggiungere byte di payload!
6. **Checksum / BCC (1 byte)**:
   - Verifica di integrità verticale (XOR invertito di tutti i byte precedenti; parità dispari su ogni colonna di bit).
7. **Intervallo `t1` (15 bit time ≈ 1,56 ms)** + **Acknowledge (1 byte)**:
   - Ogni destinatario interessato al Group Address risponde **simultaneamente** (grazie al bit `0` dominante):
     - **`ACK` (`0xCC` / `11001100`)**: ricevuto correttamente.
     - **`NACK` (`0x0C` / `00001100`)**: errore di checksum/parità -> il mittente ripete il telegramma! (Poiché `0` domina su `1`, un solo `NACK` sovrascrive gli `ACK` di tutti gli altri!).
     - **`BUSY` (`0xC0` / `11000000`)**: buffer pieno -> il mittente attende e ripete.
     - **Nessun ACK (timeout)**: nessun destinatario ha riconosciuto l'indirizzo -> il mittente ripete fino a 3 volte.

### Esempio Reale di Decodifica Esadecimale
Telegramma: Sensore `1.1.5` invia `ON` (`1`) al Group Address `1/2/3` (`GroupValueWrite`, priorità Low):
```text
HEX:  BC  11 05  0A 03  E1  00 81  2D   [ACK: CC]
      │   │      │      │   │      │
      │   │      │      │   │      └── Checksum (BCC)
      │   │      │      │   └── TPCI=0x00, APCI=GroupValueWrite(0x80) + Data=1 -> 0x81
      │   │      │      └── AT=1 (Group), RC=6 (110), Length=1 -> 1_110_0001 = 0xE1
      │   │      └── Dest Group 1/2/3 -> Main=1(00001), Mid=2(010), Sub=3(00000011) = 0x0A03
      │   └── Source 1.1.5 -> Area=1, Line=1, Dev=5 = 0x1105
      └── Control: 10111100 (Standard, Repeat=1 [1st tx], Priority=11 [Low])
```

---

## 4. Indirizzi di Gruppo (Group Addresses)

I **Group Addresses** implementano il modello **Publish/Subscribe (Multicast)** di KNX: un sensore pubblica un valore su un indirizzo di gruppo; tutti gli attuatori "iscritti" a quell'indirizzo eseguono l'azione.

La rappresentazione in ETS6 è puramente logica (sul bus viaggiano sempre **16 bit**):

| Formato ETS6 | Bit Allocation | Range Numerico | Uso Consigliato |
| :--- | :---: | :---: | :--- |
| **3 Livelli (Standard)** | `5 bit Main / 3 bit Middle / 8 bit Sub` | `0..31 / 0..7 / 0..255` | **Standard d'esame ETS6** (es. `1/2/10` = Piano 1 / Luci / Soggiorno ON-OFF). |
| **2 Livelli** | `5 bit Main / 11 bit Sub` | `0..31 / 0..2047` | Impianti semplici legacy. |
| **Free Level** | Personalizzabile in ETS6 | Qualsiasi partizione di 16 bit | Grandi progetti strutturati custom. |

- **`0/0/0` (`0x0000`)** è **riservato al Broadcast** di sistema (es. ricerca dispositivi in modalità programmazione) e non può essere assegnato a funzioni utente.
- I Main Group `0..15` erano il limite dei vecchi ETS; da ETS4/5/6 il range completo è **`0..31`** (fino a 65.535 indirizzi di gruppo totali).

---

## 5. Datapoint Types (DPT) Fondamentali per l'Esame

Un **Datapoint Type (`Main.Sub`)** definisce sia la **dimensione in bit/byte** sia il **significato semantico e l'unità di misura** del dato trasportato dal telegramma. L'interoperabilità tra costruttori diversi è garantita solo se i Group Object collegati allo stesso Group Address usano lo stesso DPT.

| DPT | Dimensione | Nome Ufficiale | Codifica / Range | Utilizzo Pratico |
| :--- | :---: | :--- | :--- | :--- |
| **`1.001`** | 1 bit | `DPT_Switch` | `0` = Off, `1` = On | Accensione/spegnimento luci, prese, stati binari. |
| **`1.007`** | 1 bit | `DPT_Step` | `0` = Decrease/Up, `1` = Increase/Down | Regolazione passo-passo / orientamento lamelle tapparelle (**Stop/Step**). |
| **`1.008`** | 1 bit | `DPT_UpDown` | `0` = Up (Salita), `1` = Down (Discesa) | Movimento completo tapparelle/veneziane (**Move**). |
| **`1.010`** | 1 bit | `DPT_Start` | `0` = Stop, `1` = Start | Avvio/arresto timer o sequenze. |
| **`2.001`** | 2 bit | `DPT_Switch_Control` | Bit 1 = Control (Priority), Bit 0 = Value | Comando forzato / priorità (es. blocco manutenzione). |
| **`3.007`** | 4 bit | `DPT_Control_Dimming` | Bit 3 = Dir (`0` down, `1` up); Bit 2..0 = Step (`000`=Stop, `001`..`111`=step) | **Dimming relativo** (pressione lunga pulsante: inizia/ferma variazione). |
| **`5.001`** | 1 byte | `DPT_Scaling` | `0..255` -> **`0%..100%`** (`val * 100 / 255`) | **Dimming assoluto**, posizione tapparella (0%=aperta, 100%=chiusa), apertura valvola HVAC. |
| **`5.010`** | 1 byte | `DPT_Value_1_Ucount` | `0..255` (intero senza segno) | Contatori, selettori numerici. |
| **`9.001`** | 2 byte | `DPT_Value_Temp` | Float 16-bit KNX (`-273 °C` .. `+670760 °C`, ris. `0.01 °C`) | **Temperatura** (°C) da termostati e sonde. Formula: `(0.01 * M) * 2^E`. |
| **`14.056`** | 4 byte | `DPT_Value_Power` | IEEE 754 Single Precision Float | Potenza attiva in Watt (W) da energy meter. |
| **`16.001`** | 14 byte | `DPT_String_8859_1` | 14 caratteri ASCII/ISO-8859-1 | Testi brevi su display touch/pulsantiere. |
| **`18.001`** | 1 byte | `DPT_SceneControl` | Bit 7 = Learn (`0`=Recall, `1`=Save); Bit 5..0 = Scena **`0..63`** | **Scenari KNX** (ETS mostra 1..64, sul bus viaggia 0..63!). |
| **`20.102`** | 1 byte | `DPT_HVACMode` | `1`=Comfort, `2`=Standby, `3`=Night, `4`=Building Protection | Cambio modalità operativa termoregolazione (HVAC). |

> **Trappola d'esame**:
> 1. **DPT 18.001 (Scenari)**: Se in ETS6 configuri la **Scena 1**, sul bus viene trasmesso il byte `0x00` (valore `0`) per richiamarla e `0x80` (`128` = `0 + 128`) per salvarla! Per la **Scena 5**, sul bus viaggia `0x04` (recall) o `0x84` (save).
> 2. **DPT 5.001 (Percentuale)**: `50%` NON è il valore decimale `50`, ma `round(0.50 * 255) = 128` (`0x80`)!
> 3. **DPT 1.008 (Tapparelle)**: **`0` = UP (Su / Apri)**, **`1` = DOWN (Giù / Chiudi)**. Facile confonderli con ON/OFF!

---

## 6. Formula di Decodifica DPT 9.001 (2-Byte Float)

La temperatura (e luminosità `9.004`, velocità vento `9.005`) usa il formato 2-byte float KNX:
```text
Byte 0:  M E E E E M M M     (Bit 15 = Segno M in complemento a 2; Bit 14..11 = Esponente E [0..15])
Byte 1:  M M M M M M M M     (Bit 10..0 = Mantissa M [-2048..+2047])
Valore = (0.01 * M) * 2^E
```
**Esempio**: `0x0C 0x1A` = `0000 1100 0001 1010`:
- `E = 0001` = `1`
- `M = 100 0001 1010` = `1050`
- `Temperatura = (0.01 * 1050) * 2^1 = 10.50 * 2 = +21.00 °C`.

---

## 7. Checklist Rapida del Capitolo

- [ ] So spiegare perché il bit `0` è dominante sul bus TP1 e come questo garantisce CSMA/CA senza collisioni distruttive.
- [ ] Ricordo velocità (**9600 bps**), durata bit (**104 µs**), 11 bit/carattere + 2 bit pausa, e i 4 livelli di priorità (`00`, `10`, `01`, `11`).
- [ ] So leggere i campi di un telegramma KNX TP1 (Control, Source, Dest, AT/RC/Len, APCI, BCC, ACK/NACK/BUSY) e so che un `NACK` sovrascrive qualsiasi `ACK`.
- [ ] Conosco a memoria i DPT chiave: `1.001`, `1.007`, `1.008`, `3.007`, `5.001`, `9.001`, `18.001`, `20.102`.
