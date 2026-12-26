# 03 — Installazione Fisica, Mezzi Trasmissivi & Sicurezza (KNX Secure)

> **Dominio d'Esame**: Installation, Transmission Media (TP, RF, IP) & KNX Security (~15% dell'esame)

---

## 1. Installazione Fisica KNX TP1 & Norme SELV

### Cavo Bus Certificato KNX
L'unico cavo omologato dalla KNX Association per installazioni KNX TP1 è il cavo schermato con guaina esterna **verde** (tipicamente **`EIB-Y(St)Y 2x2x0.8`** o **`YCYM 2x2x0.8`**; in Italia spesso indicato anche come `CEI-UNEL 36762` grado C-4 `U0 = 400 V` per la posa promiscua con cavi di energia 230 V AC):

| Coppia Conduttori | Colore | Funzione Standard | Note Installative |
| :---: | :---: | :--- | :--- |
| **Coppia 1 (Bus)** | **Rosso (`+`)** / **Nero (`-`)** | Dati + Alimentazione Bus 29 V DC | Polarità **obbligatoria** (dispositivi protetti da inversione, ma non comunicano se invertiti!). |
| **Coppia 2 (Riserva)** | **Giallo (`+`)** / **Bianco (`-`)** | Ausiliaria 24–29 V DC SELV (senza choke) o riserva | **Mai** usare per 230 V AC! Può alimentare touch panel o restare isolata. |
| **Schermo + Filo di drenaggio** | Foglio Al + rame | Schermatura elettromagnetica | **NON collegare a terra** sui dispositivi di campo! Eventualmente isolare o mettere a terra solo secondo specifica di progetto (tipicamente **non collegato** nei quadri standard KNX per evitare loop di massa). |

### Isolamento SELV e Posa con Cavi 230/400 V AC
Il bus KNX è un circuito **SELV (Safety Extra-Low Voltage)** con tensione nominale 29 V DC e isolamento di prova **4 kV** rispetto alla rete BT 230/400 V AC:
- **In canalina/tubo**: un cavo KNX certificato (tensione di prova guaina **4 kV**) può essere posato **accanto a cavi 230 V AC isolati** (con guaina), **SENZA** distanza minima di separazione.
- **Conduttori nudi / sguainati** (es. dentro quadro elettrico o scatola di derivazione): deve essere garantita una **distanza minima in aria/superficie di 4 mm** oppure un **setto separatore isolante (barriera fisica)** tra i conduttori bus (rosso/nero) e i conduttori BT 230 V AC.
- **Morsetti di derivazione bus (WAGO KNX)**: morsetti normalizzati **nero/rosso** per il bus dati (fino a 4 conduttori rigidi da 0,6–0,8 mm per polo) e **giallo/bianco** per l'ausiliaria. Consentono di scollegare un dispositivo KNX **senza interrompere la continuità della linea bus** a valle!
- **Protezione da sovratensioni (SPD)**: nei quadri con uscite bus verso l'esterno dell'edificio (es. stazioni meteo su tetto, cancelli, sensori giardino) è fortemente raccomandato installare uno **scaricatore di sovratensione (Overvoltage Arrester)** sul bus KNX al punto di ingresso nell'edificio, e ancora meglio separare l'esterno con un **Line Coupler** dedicato.

> **Trappola d'esame**: Se devi installare una stazione meteo KNX sul tetto (zona esposta a fulminazione), la pratica corretta raccomandata da KNX è: (1) posare uno **scaricatore SPD KNX** al punto di ingresso, e (2) alimentare il ramo esterno tramite una linea separata con **Line Coupler** (isolamento galvanico), così un'eventuale sovratensione esterna non distrugge i dispositivi interni.

---

## 2. Mezzi Trasmissivi KNX (TP, RF, IP, PL)

KNX è un protocollo **media-independent**: lo stesso livello applicativo (Group Addresses, DPT) gira su diversi mezzi fisici interconnessi tramite **Media Coupler**:

| Mezzo | Banda / Velocità | Uso Principale | Vantaggi / Limiti |
| :--- | :---: | :--- | :--- |
| **KNX TP1** (Twisted Pair) | **9600 bps** su doppino 29 V DC | **95% degli impianti** nuovi e ristrutturazioni complete | Affidabilità massima, alimentazione e dati su 2 fili, nessuna batteria, 1000 m/segmento. |
| **KNX RF** (Radio Frequency) | **868.3 MHz** (SRD860, ~16.384 kbps, FSK) | Retrofit senza opere murarie, pareti in vetro, sensori mobili | Portata ~30 m indoor / ~100 m campo aperto. Richiede **Media Coupler TP/RF** per integrarsi col bus TP1. |
| **KNX IP** (KNXnet/IP) | **100 Mbps / 1 Gbps** Ethernet (UDP 3671) | Backbone ad alta velocità tra edifici/piani, programmazione ETS, supervisione SCADA/BMS | Sostituisce la Backbone TP1; richiede infrastruttura LAN gestita (IGMP snooping per multicast). |
| **KNX PL110** (Powerline) | 110 kHz su rete 230 V AC (1200 bps) | **Legacy / obsoleto** (non più sviluppato attivamente) | Richiede filtri di banda nel quadro; soppiantato da KNX RF. |

### Approfondimento KNX RF (`RF1.R` vs `RF1.M`)
- **KNX RF1.R (RF Ready)**: opera su un singolo canale a **868.3 MHz** (modalità standard per la maggior parte dei dispositivi moderni; supporta *Fast* e *Slow* per dispositivi a batteria).
- **KNX RF1.M (RF Multi)**: utilizza **5 canali** nella banda 868 MHz (3 canali Fast + 2 canali Slow) con *frequency agility* e supporto **LBT (Listen Before Talk)** e **ACK radio**, migliorando drasticamente l'affidabilità in ambienti radio affollati.
- **KNX RF Domain Address**: ogni installazione RF possiede un **Domain Address univoco a 6 byte** (es. `00:FA:12:34:56:78`) assegnato da ETS6 per evitare che i comandi radio interferiscano con l'appartamento del vicino!

---

## 3. KNXnet/IP: Tunneling vs Routing

Il protocollo **KNXnet/IP** (incapsulamento di frame **cEMI — Common External Message Interface** su **UDP porta 3671**) prevede due modalità radicalmente diverse che devi distinguere perfettamente all'esame:

```
  [ETS6 PC] === Unicast UDP:3671 (Tunneling) ===> [KNX IP Interface 1.1.250] ---> Linea TP 1.1

  [KNX IP Router 1.1.0] <== Multicast 224.0.23.12:3671 (Routing) ==> [KNX IP Router 1.2.0]
        |                                                                    |
    Linea TP 1.1                                                         Linea TP 1.2
```

### Tabella Comparativa: KNX IP Interface (Tunneling) vs KNX IP Router (Routing)

| Caratteristica | KNX IP Interface (Tunneling) | KNX IP Router (Routing) |
| :--- | :--- | :--- |
| **Trasporto di Rete** | **Unicast** UDP porta `3671` (connessione point-to-point con ACK applicativo) | **Multicast** UDP su **`224.0.23.12:3671`** (senza connessione, fire-and-forget) |
| **Ruolo in Topologia ETS6** | Dispositivo di linea (`A.L.D`, es. `1.1.250`) + canali tunneling (`1.1.251..254`) | **Line Coupler (`A.L.0`)** o **Area Coupler (`A.0.0`)** sulla Backbone IP |
| **Filter Table** | **No** (non filtra traffico tra linee) | **Sì** (filtra il traffico tra LAN IP e linea TP1 sottostante) |
| **Supporta anche Tunneling?** | Sì (è la sua unica funzione, tipicamente 4–8 connessioni simultanee) | **Sì** (quasi tutti gli IP Router integrano anche server Tunneling per ETS6) |
| **Quando usarlo** | Impianto mono-linea o solo per programmare con ETS6 / collegare un server domotico locale | Collegare **più linee/aree** tramite rete Ethernet aziendale sostituendo Main Line o Backbone TP1 |

> **Trappola d'esame**: L'indirizzo multicast riservato da IANA per KNXnet/IP Routing è **`224.0.23.12`** sulla porta **UDP `3671`**. Se in una rete aziendale con VLAN o switch managed il routing KNX IP non funziona mentre il tunneling funziona, la causa tipica è il **blocco del traffico Multicast** (mancanza di IGMP Snooping / Querier o firewall UDP 3671).

---

## 4. KNX Secure: KNX IP Secure & KNX Data Secure

Lo standard KNX tradizionale trasmette telegrammi **in chiaro** (senza cifratura né autenticazione). Per proteggere gli impianti da intercettazione (sniffing), iniezione di comandi (spoofing) e replay attack, la KNX Association ha introdotto **KNX Secure** (standard internazionale **ISO 22510**), basato su crittografia autenticata **AES-128 CCM (Counter with CBC-MAC)**.

### I Due Livelli Complementari di KNX Secure

| Caratteristica | **KNX IP Secure** | **KNX Data Secure** |
| :--- | :--- | :--- |
| **Cosa protegge** | Il **canale di comunicazione IP** (Tunneling e Routing su LAN/WAN Ethernet) | I **telegrammi end-to-end** direttamente sul bus **TP1**, su **RF** e su **IP** |
| **Livello ISO/OSI** | Incapsula l'intero pacchetto KNXnet/IP in un wrapper cifrato AES-128 CCM | Cifra il payload applicativo APCI/Data usando **Extended Frames** |
| **Chiavi usate** | **Backbone Key** (per Routing multicast) + **Tunneling Password / User Key** | **Tool Key** (ETS <-> dispositivo) + **Group Key** (una chiave per ogni Group Address sicuro) |
| **Compatibilità dispositivi legacy** | Trasparente: i dispositivi TP1 dietro l'IP Router restano non-secure | **Solo tra dispositivi Data Secure** (un dispositivo legacy non può decifrare un GA sicuro) |
| **Protezione contro Replay Attack** | Sequence Number / Timer sincronizzato su IP | **Sequence Counter (48-bit)** sincronizzato tra mittente e destinatari |

### Flusso di Commissioning KNX Secure in ETS6
1. **Password di Progetto ETS6**: obbligatoria per abilitare il keystore sicuro del progetto.
2. **FDSK (Factory Default Setup Key)** & **Device Certificate**: ogni dispositivo KNX Secure è accompagnato da un'etichetta fisica con **QR Code** (o codice alfanumerico di 36 caratteri) contenente Serial Number e FDSK univoca di fabbrica.
3. **Importazione Certificati in ETS6**: si scansionano i QR Code (o si importa il file `.knxkeys` / elenco certificati) nel progetto ETS6.
4. **Primo Download (Commissioning Sicuro)**:
   - ETS6 si autentica verso il dispositivo usando la **FDSK**.
   - ETS6 genera automaticamente una nuova **Tool Key** univoca per il progetto e la sostituisce alla FDSK (la FDSK viene disattivata finché il dispositivo non subisce un *Master Reset*).
   - ETS6 genera e distribuisce le **Group Keys** (una per ogni Group Address configurato come *Secure*) esclusivamente ai dispositivi autorizzati su quel gruppo.
5. **Esportazione chiavi per terze parti (`.knxkeys`)**: ETS6 può esportare un file **`.knxkeys`** protetto da password per visualizzatori, supervisori BMS o app mobile autorizzate.

```
  [QR Code / FDSK] ---> [ETS6 Keystore] --(1. Auth via FDSK)--> [Device Secure]
                               |                                      ^
                               +--(2. Push Tool Key + Group Keys)-----+
                               |
                               +--(3. Export .knxkeys)--> [BMS / Visualization]
```

> **Trappola d'esame**:
> 1. **Perdita della FDSK**: se smarrisci il certificato/QR Code di un dispositivo KNX Secure e lo resetti ai dati di fabbrica (*Master Reset*), **non potrai mai più programmarlo in modalità sicura**! (Molti dispositivi permettono di ricadere in modalità *Plain/Non-Secure*, ma la sicurezza è persa).
> 2. **KNX IP Secure NON cifra il cavo TP1**: se un attaccante si collega fisicamente al doppino verde TP1 in giardino con un'interfaccia USB, KNX IP Secure non lo ferma; serve **KNX Data Secure** sui Group Address sensibili (es. apertura serratura, disinserimento allarme, cancello)!

---

## 5. Checklist Rapida del Capitolo

- [ ] Conosco le caratteristiche del cavo **`YCYM 2x2x0.8`** (rosso `+`, nero `-`, giallo/bianco riserva, prova 4 kV SELV) e la regola dei **4 mm / setto separatore** sui conduttori sguainati.
- [ ] So distinguere **KNX IP Tunneling** (unicast `UDP 3671`, programmazione ETS) da **KNX IP Routing** (multicast **`224.0.23.12:3671`**, Backbone/Line Coupler con Filter Table).
- [ ] Conosco la differenza tra **KNX RF1.R** (1 canale 868.3 MHz) e **KNX RF1.M** (5 canali, LBT, ACK) e il ruolo del **Domain Address (6 byte)**.
- [ ] So spiegare **KNX IP Secure** vs **KNX Data Secure**, l'algoritmo (**AES-128 CCM**), il ruolo della **FDSK**, della **Tool Key**, delle **Group Key** e del file **`.knxkeys`**.
