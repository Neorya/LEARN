# 05 — Diagnostica, Commissioning & Troubleshooting

> **Dominio d'Esame**: Diagnostics, Commissioning & Troubleshooting (~15% dell'esame teorico + sezione cruciale dell'esame pratico ETS6)

---

## 1. Group Monitor vs Bus Monitor in ETS6

Uno dei temi più testati sia all'esame teorico sia in quello pratico è la distinzione esatta tra **Group Monitor** e **Bus Monitor** nel pannello *Diagnostics* di ETS6:

| Caratteristica | **Group Monitor** | **Bus Monitor** |
| :--- | :--- | :--- |
| **Livello di Analisi** | **Livello Applicativo** (telegrammi di gruppo già decodificati) | **Livello Data Link / Fisico** (telegrammi raw bit-per-bit sul bus) |
| **Connessione Interfaccia** | Usa la normale connessione Tunneling/USB (ETS può continuare a lavorare/scaricare) | **Richiede modalità dedicata** sull'interfaccia (blocca il normale download durante la cattura!) |
| **Mostra ACK / NACK / BUSY?** | **NO** | **SÌ** (mostra `ACK`, `NACK`, `BUSY` o mancato ACK) |
| **Mostra Telegrammi Ripetuti / Corrotti?** | **NO** (i duplicati/errori di basso livello vengono filtrati) | **SÌ** (mostra flag `Repeated`, errori di parità/checksum, collisioni) |
| **Mostra Telegrammi Point-to-Point (Indirizzi Fisici)?** | Solo limitatamente | **SÌ** (tutti i telegrammi di sistema, programmazione, lettura memoria) |
| **Permette di inviare comandi (`Read` / `Write`)?** | **SÌ** (simulazione diretta di GroupValueWrite e GroupValueRead!) | **NO** (è puramente passivo / read-only!) |
| **Precisione Temporale** | Millisecondi (timestamp PC) | Microsecondi / timestamp hardware dell'interfaccia |
| **Quando usarlo** | Testare luci/tapparelle, verificare DPT/valori, simulare un sensore mancante, testare Filter Table | Indagare **problemi elettrici**, telegrammi persi, ripetizioni, `NACK`, dispositivi difettosi o sovraccarico bus |

> **Trappola d'esame**: Se durante un'analisi sul bus noti continue **ripetizioni** dello stesso telegramma (bit Repeat = `0`) seguite da assenza di `ACK` o `NACK`, **solo il Bus Monitor** te le mostrerà chiaramente! Nel Group Monitor potresti vedere un solo telegramma o nulla, perdendo l'indizio del problema fisico o del dispositivo spento/non indirizzato.

---

## 2. Strumenti di Diagnostica Integrati in ETS6

Nel menu **Diagnostics** di ETS6 sono disponibili strumenti essenziali per il commissioning sul campo:

1. **Individual Addresses -> Devices in Programming Mode**:
   - Invia un telegramma broadcast `0/0/0` per elencare tutti i dispositivi con il **LED di programmazione rosso acceso**.
   - **Regola pratica**: deve apparire **UN SOLO dispositivo** prima di premere *Download Individual Address*! Se ne appaiono 2 o più, ETS si rifiuta di scrivere l'indirizzo (errore *"More than one device in programming mode"*).
2. **Individual Addresses -> Check if Individual Address Exists**:
   - Verifica se un indirizzo fisico (es. `1.1.12`) risponde sul bus. Utile per scoprire indirizzi duplicati o dispositivi non alimentati.
3. **Device Info (`Read Device Info`)**:
   - Legge dal dispositivo reale: **Mask Version** (versione BCU/stack, es. `07B0` = System B), **Manufacturer ID**, **Application Program** attualmente caricato, **Serial Number**, **Group Address Table** e **Association Table** residenti in memoria.
4. **Line Scan (`Scan Line`)**:
   - Scansiona una linea (es. `1.1.1`..`1.1.255`) e confronta i dispositivi fisicamente presenti con quelli definiti nel progetto ETS6 (segnalando dispositivi mancanti, extra o con applicativo diverso).
5. **Unload Device (Application / Address + Application)**:
   - Cancella il programma applicativo (e opzionalmente riporta l'indirizzo a `15.15.255`) per riutilizzare un dispositivo già programmato in un altro impianto.
6. **Filter Table Preview (su Line/Area Coupler)**:
   - Tasto destro sul Coupler -> *Preview Filter Table*: mostra l'elenco esatto dei Group Addresses che attraverseranno quel Coupler. Indispensabile per verificare perché un comando dalla Linea `1.1` non raggiunge la Linea `1.2`!

---

## 3. Verifica del Carico Elettrico e del Traffico Bus (Bus Load)

### A. Verifica Carico Elettrico (Corrente in mA)
Prima di alimentare una linea, sommare sempre l'assorbimento dichiarato nei datasheet:
```text
Corrente Totale Linea = Somma(I_dispositivi) + I_LineCoupler_lato_secondario
```
- **Regola di dimensionamento**: mantenere un **margine di sicurezza del 20%** rispetto alla corrente nominale della PSU.
  - Esempio: con una PSU da **`640 mA`**, il carico continuo massimo consigliato è `640 * 0.80 = 512 mA` (~50 dispositivi standard da 10 mA).
- **Verifica tensione a fine linea**: misurare con multimetro in DC ai morsetti del dispositivo più lontano dalla PSU -> deve essere **>= 21 V DC** (tipicamente 27–29 V DC). Se scende sotto 21 V DC, verificare lunghezza cavo (> 350 m?), cattivi contatti sui morsetti WAGO o sovraccarico PSU.

### B. Verifica Carico Traffico Dati (Bus Load %)
Su KNX TP1 (9600 bps), la capacità teorica massima è ~40–50 telegrammi/secondo (100% bus load).
- **Valore normale di esercizio**: **< 10–20%** (in un impianto ben configurato a riposo è spesso < 2%).
- **Soglia di attenzione**: **> 30–50%** continuo -> latenza percepibile nell'accensione luci, perdita di reattività nei dimming, rischi di `BUSY` sui coupler.
- **Cause tipiche di Bus Load anomalo**:
  1. Invio ciclico troppo frequente di sonde (es. temperatura/potenza inviata ogni 1 secondo invece che ogni 5–10 minuti o solo su variazione di ±0,5 °C!).
  2. Flag **`T`** erroneamente attivo su un oggetto che riceve anche **`W`** in una logica ciclica (creazione di un **loop infinito di telegrammi**!).
  3. Line Coupler configurato in modalità **"Route All"** (nessun filtro) in un edificio grande.

---

## 4. Gli 8 Errori Tipici dell'Esame Pratico ETS6 (e Come Risolverli)

Questa tabella riassume i guasti più frequenti durante la prova pratica KNX Partner e la loro diagnostica immediata:

| # | Sintomo sul Pannello / ETS6 | Causa Principale | Diagnosi & Soluzione Immediata |
| :-: | :--- | :--- | :--- |
| **1** | Il pulsante sulla Linea `1.1` non comanda la luce sulla Linea `1.2` (ma localmente su `1.1` funziona) | **Filter Table non aggiornata** sui Line Coupler `1.1.0` e `1.2.0` | Verificare *Preview Filter Table* e fare **Download Partial** su **entrambi** i Line Coupler! |
| **2** | Il tasto fisico è stato premuto ma ETS6 dice *"More than one device in programming mode"* | Due dispositivi sul pannello hanno il LED rosso acceso | Eseguire *Diagnostics -> Devices in Programming Mode*, individuare i due dispositivi e spegnere il LED di quello sbagliato. |
| **3** | Il LED di stato sul pulsante non si accende quando la luce cambia stato da un altro punto o da scenario | Oggetto *Status* dell'attuatore non collegato al GA di stato, oppure Flag **`U`/`W`** disattivo sul LED, oppure Flag **`T`** disattivo sullo Status dell'attuatore | Creare un GA dedicato allo stato (es. `1/1/101`), collegare *Status* attuatore (`C,R,T`) e *LED Status* pulsante (`C,W,U`). |
| **4** | La tapparella si muove al contrario (premi SU e scende) | Cablaggio invertito dei motori 230 V AC **oppure** configurazione invertita del pulsante (`DPT 1.008`: `0`=UP, `1`=DOWN) | Verificare nel Group Monitor cosa invia il pulsante (`0` o `1`). Se invia `0` (UP) e la tapparella scende, invertire il parametro o i fili motore. |
| **5** | La luce si accende ma lo scenario "Cinema" richiama la luce sbagliata (off-by-one) | Confusione tra **numero scena ETS (1..64)** e **valore bus (0..63)** nel `DPT 18.001` | Ricordare: Scena 1 in ETS = `0x00` sul bus. Allineare il numero di scena sia sul pulsante sia su ogni attuatore. |
| **6** | Premendo il pulsante Toggle una volta non succede nulla; premendo una seconda volta la luce si spegne | Flag **`W`** disattivo sull'oggetto *Switch* del pulsante Toggle (il pulsante non sa che la luce era già stata accesa da un altro pulsante o scenario!) | Attivare il flag **`W`** sul Group Object di comando del pulsante (o collegare il GA di stato come *Listening GA* secondario sul pulsante). |
| **7** | ETS6 rifiuta di collegare due Group Objects allo stesso Group Address | **Mismatch di dimensione (bit/byte)** tra i due oggetti (es. `1 bit` vs `1 byte`) | Controllare i parametri dei dispositivi: abilitare il tipo corretto (es. *Absolute Dimming 1 byte* invece di *Relative Dimming 4 bit*). |
| **8** | Nel Bus Monitor appaiono telegrammi con `Repeat=0` (ripetuti 3 volte) e **nessun ACK** | Nessun dispositivo sulla linea riconosce il destinatario (dispositivo spento, indirizzo fisico errato, o GA non presente in nessun dispositivo della linea) | Controllare tensione bus (29 V DC), polarità rosso/nero, e verificare che il dispositivo destinatario abbia ricevuto il *Download Application*. |

---

## 5. Analisi Diagnostica da CLI Linux (knxd / knxtool / tcpdump)

In ambienti di laboratorio, gateway Linux o BMS (Building Management System), si usano frequentemente `knxd` (`knxtool`) e `tcpdump` per diagnosticare il traffico KNXnet/IP (`UDP 3671`):

```bash
# 1. Cattura live del traffico KNXnet/IP Routing multicast (224.0.23.12:3671)
sudo tcpdump -i eth0 -n -X 'udp port 3671 and host 224.0.23.12'

# 2. Group Monitor testuale con knxtool (collegato a un demone knxd locale)
knxtool vbusmonitor1 ip:127.0.0.1

# 3. Invio di un comando GroupValueWrite (DPT 1.001 = ON) al GA 1/2/3
knxtool groupswrite ip:127.0.0.1 1/2/3 1

# 4. Invio di una richiesta GroupValueRead sul GA di stato 1/2/103
knxtool groupread ip:127.0.0.1 1/2/103

# 5. Invio valore percentuale (DPT 5.001 = 50% -> 0x80 = 128) al dimmer 1/2/10
knxtool groupwrite ip:127.0.0.1 1/2/10 80
```

Esempio di output `knxtool vbusmonitor1` (equivalente a Bus Monitor):
```text
LPDU: BC 11 05 0A 03 E1 00 81 2D :L_Data low from 1.1.5 to 1/2/3 hops: 06 T_DATA_XXX_REQ A_GroupValue_Write (small) 01
LPDU: BC 11 10 0A 67 E1 00 81 5F :L_Data low from 1.1.16 to 1/2/103 hops: 06 T_DATA_XXX_REQ A_GroupValue_Write (small) 01
```
Notare: `1.1.5` (pulsante) invia `01` a `1/2/3` (`hops: 06`), e subito dopo `1.1.16` (attuatore) risponde pubblicando lo stato `01` sul GA di feedback `1/2/103`.

---

## 6. Checklist Rapida del Capitolo

- [ ] Conosco perfettamente la differenza tra **Group Monitor** (applicativo, può inviare Write/Read, non mostra ACK/NACK/ripetizioni) e **Bus Monitor** (raw, solo lettura, mostra ACK/NACK/BUSY/ripetizioni/errori).
- [ ] So verificare il **carico elettrico** (margine 20% su PSU, tensione >= 21 V DC a fine linea) e le cause di **Bus Load anomalo** (invii ciclici ravvicinati, loop `W+T`, coupler senza filtro).
- [ ] Ricordo la regola d'oro dell'esame pratico ETS6: **scaricare sempre i Line Coupler** dopo aver modificato Group Addresses inter-linea.
- [ ] So interpretare i log raw `LPDU` / `cEMI` (Control, Source, Dest, Hops, APCI, Payload).
