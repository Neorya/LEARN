# 01 — Argomenti di Sistema & Topologia KNX

> **Dominio d'Esame**: System Arguments & KNX Topology (~20% dell'esame teorico + base obbligatoria dell'esame pratico ETS6)

---

## 1. Architettura di Sistema KNX (ISO/IEC 14543-3)

**KNX** è uno standard mondiale aperto per la Building Automation (Home & Building Electronic Systems — HBES), normato a livello internazionale come **ISO/IEC 14543-3**, europeo come **EN 50090** e cinese come **GB/T 20965**.

Caratteristiche architetturali fondamentali:
- **Sistema decentralizzato (peer-to-peer)**: non esiste un controllore centrale (PLC o server master) indispensabile al funzionamento. Ogni dispositivo KNX (sensore o attuatore) integra un proprio microcontrollore e una **BCU (Bus Coupling Unit)** o **BIM (Bus Interface Module)**. Se un dispositivo si guasta, il resto dell'impianto continua a operare regolarmente.
- **Interoperabilità certificata**: oltre 500 costruttori producono dispositivi certificati KNX che comunicano nativamente tramite **ETS (Engineering Tool Software)** e **Datapoint Types (DPT)** standardizzati.
- **Unico cavo per dati e alimentazione (su KNX TP1)**: il doppino intrecciato trasporta simultaneamente l'alimentazione SELV a **29 V DC** (nominale) e il segnale dati seriale a **9600 bps**.

---

## 2. Struttura Gerarchica della Topologia KNX

Un'installazione KNX TP1 è organizzata in una gerarchia a **tre livelli**: **Backbone (Linea Principale d'Area / Area 0)**, **Aree (Areas)** e **Linee (Lines)**.

```
                         BACKBONE LINE (Area 0, Line 0)
  ================================================================================
        |                                |                                |
   [AC 1.0.0]                       [AC 2.0.0]                      [AC 15.0.0]
   Area Coupler                     Area Coupler                    Area Coupler
        |                                |                                |
   MAIN LINE 1 (1.0)                MAIN LINE 2 (2.0)               MAIN LINE 15 (15.0)
  ------+------------------+--      ------+--                       ------+--
        |                  |              |                               |
   [LC 1.1.0]         [LC 1.2.0]     [LC 2.1.0]                      [LC 15.15.0]
   Line Coupler       Line Coupler   Line Coupler                    Line Coupler
        |                  |              |                               |
   LINE 1.1           LINE 1.2       LINE 2.1                        LINE 15.15
   [1.1.1 .. 1.1.255] [1.2.1 ..]     [2.1.1 ..]                      [15.15.1 ..]
   (PSU + Choke)      (PSU + Choke)  (PSU + Choke)                   (PSU + Choke)
```

### Limiti Numerici Ufficiali della Topologia

| Elemento Topologico | Range Indirizzi | Quantità Massima | Note Critiche d'Esame |
| :--- | :---: | :---: | :--- |
| **Aree (Areas)** | `0` – `15` | **15 Aree** (`1..15`) + Backbone (`0`) | Area `0` è la Backbone Line (`0.0.x`). |
| **Linee per Area** | `0` – `15` | **15 Linee** (`1..15`) + Main Line (`0`) | Linea `0` è la Main Line dell'Area (`A.0.x`). |
| **Dispositivi per Linea** | `0` – `255` | **255** dispositivi (indirizzi `1..255`) | Indirizzo `0` è riservato al **Line Coupler** (`A.L.0`) o **Area Coupler** (`A.0.0`). |
| **Segmenti per Linea (TP1)** | 1 Linea = fino a 4 segmenti | **64 dispositivi** per segmento (standard) | Con **Line Repeater** (vecchio) o **Segment Coupler** (ETS6): fino a 4 segmenti = 256 (in realtà max 255 indirizzi + coupler). I dispositivi TP1-256 moderni supportano fino a **256 dispositivi** su un unico segmento se PSU dimensionata adeguatamente! |
| **Totale Teorico Impianto** | `0.0.1` – `15.15.255` | **> 57.000 dispositivi** (fino a ~65.535 indirizzi fisici teorici) | 15 aree × 15 linee × 255 dispositivi = 57.375 (più i dispositivi sulle Main Line e sulla Backbone Line). |

> **Trappola d'esame**: Un **Line Coupler** ha sempre `D = 0` (es. `1.1.0`), mentre un **Area Coupler** ha sempre `L = 0` e `D = 0` (es. `1.0.0`). Un **Line Repeater** (amplificatore di linea) NON ha `D = 0`, ma riceve un normale indirizzo fisico dispositivo (es. `1.1.64` o `1.1.250`) perché NON dispone di tabella di filtro e non separa logicamente la linea! Al contrario, il moderno **Segment Coupler** introdotto con ETS6 ha una propria tabella di filtro per i segmenti.

---

## 3. Indirizzo Fisico (Individual Address — `A.L.D`)

L'**Individual Address** (indirizzo individuale o fisico) identifica in modo **univoco** ogni dispositivo KNX nell'impianto. Serve esclusivamente per la **programmazione (ETS)**, la **diagnostica** e il **routing interno** dei telegrammi di sistema (non si usa per comandare luci o tapparelle durante il normale funzionamento, dove si usano i *Group Address*).

Formato a **16 bit** (`4 bit Area` + `4 bit Line` + `8 bit Device`):

```
  Bit:  15 14 13 12 | 11 10  9  8 |  7  6  5  4  3  2  1  0
       +------------+-------------+-------------------------+
       | Area (0-15)| Line (0-15) |     Device (0-255)      |
       +------------+-------------+-------------------------+
  Es:   0  0  0  1  |  0  0  1  0 |  0  0  0  0  1  1  1  1  = 0x120F  -->  1.2.15
```

- **Indirizzo di fabbrica (Factory Default)**: ogni nuovo dispositivo esce di fabbrica con l'indirizzo **`15.15.255`** (`0xFFFF`).
- **Indirizzo dell'interfaccia USB/IP di programmazione**: deve appartenere alla linea su cui è fisicamente collegata (es. `1.1.250`), altrimenti i telegrammi di programmazione diretti ad altre linee potrebbero essere gestiti in modo errato.

---

## 4. Coupler, Tabelle di Filtro e Routing Counter

I **Coupler** (Area Coupler, Line Coupler, IP Router) svolgono due funzioni essenziali:
1. **Isolamento galvanico** tra linea primaria (Main Line / Backbone) e linea secondaria (Sub-line), permettendo a ciascuna linea di avere la propria alimentazione indipendente.
2. **Filtraggio del traffico** mediante la **Filter Table** generata automaticamente da ETS6.

### Funzionamento della Filter Table
- Quando ETS6 rileva che un **Group Address** (es. `1/2/5`) è associato sia a un sensore sulla Linea `1.1` sia a un attuatore sulla Linea `1.2`, ETS inserisce `1/2/5` nella Filter Table del Line Coupler `1.1.0` e del Line Coupler `1.2.0`.
- Quando un telegramma di gruppo arriva al Coupler:
  - Se il Group Address **è presente** nella Filter Table -> **Inoltra (Route)** sull'altro lato.
  - Se il Group Address **NON è presente** nella Filter Table -> **Blocca (Block)**, evitando di congestionare il resto dell'edificio.
- Per i **Group Address >= 14/0/0** (o `16/0/0` nei coupler estesi moderni): sui vecchi coupler standard, i gruppi `14/x/x` e `15/x/x` venivano gestiti con regole speciali ("route all" o configurabili). Nei coupler moderni (ETS6, range 0..31) la Filter Table copre l'intero spazio fino a `31/7/255`.

### Quando Usare Line Coupler vs Line Repeater vs Segment Coupler vs IP Router

| Dispositivo | Indirizzo Fisico | Isolamento Galvanico | Filter Table | Routing Counter | Caso d'Uso Tipico |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Line Coupler (LC)** | `A.L.0` (es. `1.1.0`) | Sì | **Sì** | Decrementa (-1) | Collegare una Linea (`1.1`) alla Main Line (`1.0`). |
| **Area Coupler (AC)** | `A.0.0` (es. `1.0.0`) | Sì | **Sì** | Decrementa (-1) | Collegare una Main Line (`1.0`) alla Backbone (`0.0`). |
| **Line Repeater (LR)** | `A.L.D` (`D > 0`) | Sì | **No** | Non decrementa | Estendere fisicamente una linea oltre 64 dev / 1000 m (tecnologia legacy). |
| **Segment Coupler (SC)** | `A.L.D` (ETS6) | Sì | **Sì** | Non decrementa | Sostituto moderno del Repeater in ETS6: estende la linea filtrando il traffico tra segmenti. |
| **KNX IP Router** | `A.L.0` o `A.0.0` | Sì (Ethernet) | **Sì** | Decrementa (-1) | Sostituire Main Line o Backbone TP1 con rete LAN IP (multicast `224.0.23.12:3671`). |

### Routing Counter (Hop Count)
Ogni telegramma KNX contiene un campo **Routing Counter** di 3 bit (valori `0..7`):
- Valore standard emesso dai dispositivi: **`6`**.
- Ogni volta che un telegramma attraversa un Coupler (LC, AC, IP Router), il Coupler **decrementa di 1** il Routing Counter.
- Se il valore arriva a **`0`**, il Coupler **scarta** il telegramma (protezione anti-loop).
- **Valore speciale `7`**: significa **"non decrementare mai"** (routing infinito — usato solo in diagnostica/broadcast speciali; pericoloso in caso di loop!).

---

## 5. Alimentazione Bus: Power Supply (PSU) e Bobina Choke

Ogni segmento di linea KNX TP1 necessita di almeno un **Alimentatore KNX (Power Supply Unit — PSU)** dotato di **bobina di disaccoppiamento (Choke / Drossel)** integrata o esterna.

### Ruolo della Bobina Choke (Drossel)
Senza la choke, i condensatori di livellamento in uscita dell'alimentatore a 29 V DC metterebbero in **cortocircuito la componente AC (impulsi di comunicazione)** del telegramma KNX!
La bobina choke:
- Lascia passare liberamente la **corrente continua (DC)** di alimentazione verso i dispositivi.
- Presenta un'**alta impedenza agli impulsi di segnale dati**, impedendo che vengano assorbiti dalla PSU e generando l'impulso di equalizzazione positivo dopo ogni impulso negativo (bit `0`).

### Specifiche Elettriche e Dimensionamento PSU
- **Tensione nominale in uscita**: **29 V DC** (range operativo valido ai morsetti dei dispositivi: **21 V – 30 V DC**).
- **Taglie commerciali tipiche**: `160 mA`, `320 mA`, `640 mA`, `1280 mA`.
- **Assorbimento tipico di un dispositivo KNX**: **~10 mA** (un dispositivo con display/LED o interfaccia può assorbire 15–25 mA; verificare sempre il datasheet).
- **Tempo di mantenimento (Buffer time)**: la PSU garantisce almeno **200 ms** di autonomia in caso di breve mancanza di rete 230 V AC, consentendo ai dispositivi di salvare i propri stati prima dello spegnimento.
- **Due PSU sulla stessa linea**: ammesse solo se **specificato dal costruttore** (modelli idonei al funzionamento in parallelo) e rispettando la **distanza minima di cavo tra le due PSU** (regola storica KNX: **>= 200 metri** di cavo bus tra due PSU standard, salvo modelli moderni certificati per distanza minima 0 m).
- **Uscita ausiliaria (Auxiliary Output — morsetti giallo/bianco)**: molte PSU hanno una seconda uscita a 29 V DC **senza choke** (non filtrata per i dati) usata per alimentare carichi esterni (es. touch panel o LED), **MAI** per alimentare direttamente il bus dati!

---

## 6. Regole di Cablaggio e Lunghezze Massime (KNX TP1)

Le lunghezze massime su un singolo segmento di linea TP1 (cavo certificato `YCYM 2x2x0.8` mm) sono tra le domande più frequenti all'esame KNX Partner:

```
  [PSU + Choke] <====== max 350 m ======> [Device A]
        |
        +----------- max 700 m tra qualsiasi coppia di dispositivi -----------+
        |                                                                     |
  [Device B]                                                             [Device C]

  SOMMA TOTALE DI TUTTI I RAMI DI CAVO NEL SEGMENTO <= 1000 m
```

| Parametro Fisico TP1 | Limite Massimo Tassativo | Motivazione Tecnica |
| :--- | :---: | :--- |
| **Lunghezza totale del cavo per segmento** | **1000 m** | Capacità parassita del cavo (attenuazione fronte d'onda e riflessioni del segnale). |
| **Distanza max tra due dispositivi qualsiasi** | **700 m** | Ritardo di propagazione del segnale (collision avoidance CSMA/CA: i due dispositivi devono vedersi entro la finestra di bit). |
| **Distanza max tra Alimentatore (PSU) e dispositivo** | **350 m** | Caduta di tensione ohmica sul rame da 0,8 mm (garantire >= 21 V DC al dispositivo più lontano). |
| **Distanza minima tra due PSU (standard)** | **200 m** | Evitare che le impedenze delle due choke in parallelo smorzino troppo il segnale bus (salvo PSU speciali del costruttore). |

### Topologie Fisiche Ammesse e Vietate
- **AMMESSE**: **Linea** (daisy-chain), **Stella** (star), **Albero** (tree) e qualsiasi combinazione mista di queste tre.
- **TASSATIVAMENTE VIETATA**: **Anello (Ring / Loop chiuso)**! Chiudere il cavo bus ad anello provoca eco/riflessioni, deformazione degli impulsi e malfunzionamenti intermittenti gravi (e se si chiude un anello tra due linee tramite coupler, si crea una tempesta di telegrammi).
- **Resistenze di terminazione**: **NON sono richieste** sul bus KNX TP1 (a differenza di RS-485/Modbus o CAN).

> **Trappola d'esame**: Se in un quesito ti chiedono "Qual è la lunghezza massima del cavo in una linea KNX con 1 alimentatore centrale e due rami laterali da 300 m ciascuno più diramazioni da 200 m?", verifica TUTTE E TRE le condizioni:
> 1. Nessun dispositivo a > 350 m dalla PSU? (OK se 300 m <= 350 m)
> 2. Nessuna coppia di dispositivi a > 700 m tra loro? (300 m + 300 m = 600 m <= 700 m -> OK)
> 3. Somma totale di tutti gli spezzoni <= 1000 m? (300 + 300 + 200 = 800 m <= 1000 m -> OK).
> Se anche solo UNA condizione fallisce, l'installazione NON è conforme!

---

## 7. Checklist Rapida del Capitolo

- [ ] So decodificare e comporre qualsiasi Individual Address `A.L.D` (4+4+8 bit) e conosco il default di fabbrica `15.15.255`.
- [ ] Distinguo chiaramente **Area Coupler (`A.0.0`)**, **Line Coupler (`A.L.0`)**, **Line Repeater (`A.L.D`, no filter table)** e **Segment Coupler (ETS6, con filter table)**.
- [ ] Ricordo a memoria i 4 numeri chiave del cablaggio TP1: **1000 m** (totale), **700 m** (tra dispositivi), **350 m** (da PSU), **200 m** (tra due PSU standard).
- [ ] Conosco il ruolo della **choke** e so spiegare perché l'anello (ring) è vietato e perché non servono resistenze di terminazione.
