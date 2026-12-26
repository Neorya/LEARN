# Capitolo 1 — Elettronica e Fisica dei Semiconduttori

## 1.1 La Giunzione p-n e i Diodi

Mettendo a contatto un semiconduttore drogato di tipo $p$ (concentrazione accettori $N_a$) e uno di tipo $n$ (donatori $N_d$), la diffusione dei portatori maggioritari svuota la regione di interfaccia lasciando cariche ioniche fisse scoperte (**zona di svuotamento** o *depletion region* di larghezza $W$). All'equilibrio termico il potenziale di barriera (**potenziale di built-in**) è:

$$V_{bi} = \frac{k_B T}{q} \ln\left(\frac{N_a N_d}{n_i^2}\right) = V_T \ln\left(\frac{N_a N_d}{n_i^2}\right)$$

dove $V_T = \frac{k_B T}{q} \approx 25.85\text{ mV}$ a $300\text{ K}$ (per il Si, tipicamente $V_{bi} \approx 0.6 - 0.8\text{ V}$).

### Equazione di Shockley del Diodo
Applicando una tensione esterna $V_D$, la corrente attraverso la giunzione segue la legge esponenziale di Shockley:

$$I_D = I_S \left( e^{\frac{V_D}{n V_T}} - 1 \right)$$

dove $I_S$ è la corrente di saturazione inversa ($10^{-15} - 10^{-9}\text{ A}$) e $n \in [1, 2]$ è il fattore di idealità.
- **Polarizzazione diretta ($V_D > 0$)**: la barriera si abbassa, la conduzione esplode attorno a $V_\gamma \approx 0.7\text{ V}$ (Si) o $0.3\text{ V}$ (Schottky).
- **Polarizzazione inversa ($V_D < 0$)**: $I_D \approx -I_S$, la giunzione si comporta come una capacità variabile $C_j(V_R) \propto (V_{bi} + V_R)^{-1/2}$ (*varactor*), fino alla tensione di breakdown (effetto **Zener** per tunnel quantistico sotto $5\text{ V}$, effetto **valanga** sopra $6\text{ V}$).

### Famiglie Principali di Diodi
- **Raddrizzatori / Ponte di Graetz**: conversione AC $\to$ DC.
- **Diodo Zener**: regolazione e riferimento di tensione in zona di breakdown controllato.
- **LED e Fotodiodi**: nei semiconduttori a gap diretto (GaAs, InGaN), la ricombinazione radiativa emette fotoni con $h\nu \approx E_g$; inversamente, un fotodiodo polarizzato inversamente genera una fotocorrente proporzionale all'irradianza ottica.

---

## 1.2 Transistor Bipolari (BJT) e MOSFET

### Transistor BJT (Bipolar Junction Transistor)
Struttura a tre strati $npn$ (o $pnp$): Emettitore ($E$, fortemente drogato), Base ($B$, molto sottile) e Collettore ($C$).
- **Regione attiva diretta** ($V_{BE} \approx 0.7\text{ V}$, giunzione BC inversa): il BJT opera come amplificatore di corrente controllato dalla corrente di base (o dalla tensione $V_{BE}$):
  $$I_C = I_S e^{V_{BE}/V_T} \left(1 + \frac{V_{CE}}{V_A}\right) = \beta I_B, \qquad I_E = I_C + I_B = \frac{\beta + 1}{\beta} I_C$$
  dove $\beta = h_{FE} \in [50, 300]$ è il guadagno di corrente e $V_A$ è la tensione di Early.
- **Modello di piccolo segnale ($\pi$-ibrido)**: transconduttanza $g_m = \frac{I_C}{V_T}$, resistenza di ingresso $r_\pi = \frac{\beta}{g_m}$, resistenza di uscita $r_o = \frac{V_A}{I_C}$.
- **Saturazione** ($V_{CE} \approx 0.2\text{ V}$) e **Interdizione** ($I_C \approx 0$): usate nella commutazione digitale.

### Transistor MOSFET (Metal-Oxide-Semiconductor Field-Effect Transistor)
Un terminale di **Gate ($G$)** isolato da un sottile ossido ($\text{SiO}_2$ o *high-$\kappa$* $\text{HfO}_2$, capacità per unità d'area $C_{ox} = \varepsilon_{ox}/t_{ox}$) modula per effetto di campo un canale conduttivo tra **Source ($S$)** e **Drain ($D$)**.

Per un nMOS a canale arricchito con tensione di soglia $V_{th}$ e fattore di forma $W/L$:

| Regione Operativa | Condizioni | Equazione della Corrente $I_D$ | Applicazione Tipica |
| :--- | :--- | :--- | :--- |
| **Interdizione (Cut-off)** | $V_{GS} < V_{th}$ | $I_D \approx 0$ (corrente di sottosoglia esponenziale) | Interruttore aperto |
| **Triodo (Lineare)** | $V_{GS} \ge V_{th}$ e $V_{DS} < V_{GS} - V_{th}$ | $I_D = \mu_n C_{ox} \frac{W}{L} \left[(V_{GS} - V_{th})V_{DS} - \frac{1}{2}V_{DS}^2\right]$ | Resistore controllato, switch chiuso |
| **Saturazione (Attiva)** | $V_{GS} \ge V_{th}$ e $V_{DS} \ge V_{GS} - V_{th}$ | $I_D = \frac{1}{2}\mu_n C_{ox}\frac{W}{L}(V_{GS} - V_{th})^2 (1 + \lambda V_{DS})$ | Amplificatore analogico, specchio di corrente |

---

## 1.3 Porte Logiche CMOS e Consumo Energetico

La tecnologia **CMOS** (*Complementary MOS*) combina una rete di *pull-up* a **pMOS** (verso $V_{DD}$) e una rete duale di *pull-down* a **nMOS** (verso GND).

```mermaid
graph TD
    VDD["V_DD"] --> PMOS["Rete Pull-Up (pMOS)"]
    PMOS --> OUT["Uscita Y"]
    OUT --> NMOS["Rete Pull-Down (nMOS)"]
    NMOS --> GND["GND"]
    IN["Ingressi A, B"] --> PMOS
    IN --> NMOS
```

- **Inverter NOT**: 1 pMOS + 1 nMOS.
- **NAND a 2 ingressi**: 2 pMOS in parallelo + 2 nMOS in serie (4 transistor).
- **NOR a 2 ingressi**: 2 pMOS in serie + 2 nMOS in parallelo (4 transistor).

Il grande vantaggio della logica CMOS è che in stato stazionario esiste sempre un interruttore aperto tra $V_{DD}$ e GND. La potenza dissipata totale è:

$$P_{\text{tot}} = \underbrace{\alpha C_L V_{DD}^2 f_{\text{clk}}}_{\text{Potenza Dinamica}} + \underbrace{I_{\text{leak}} V_{DD}}_{\text{Potenza Statica (leakage)}}$$

dove $\alpha$ è il fattore di attività di commutazione e $C_L$ la capacità di carico. Ridurre $V_{DD}$ abbatte quadraticamente la potenza dinamica (principio del *Dynamic Voltage and Frequency Scaling*, DVFS).

---

## 1.4 Amplificatori Operazionali (Op-Amp)

Un **Op-Amp ideale** possiede guadagno differenziale ad anello aperto $A_{OL} \to \infty$, impedenza d'ingresso $Z_{\text{in}} \to \infty$, impedenza d'uscita $Z_{\text{out}} \to 0$ e larghezza di banda infinita. In configurazione con **retroazione negativa** vale il principio del **cortocircuito virtuale**: $V_+ = V_-$ e $I_+ = I_- = 0$.

| Configurazione | Funzione di Trasferimento / Uscita | Note Progettuali |
| :--- | :--- | :--- |
| **Invertente** | $V_{\text{out}} = -\frac{R_f}{R_{\text{in}}} V_{\text{in}}$ | Impedenza di ingresso $Z_{\text{in}} = R_{\text{in}}$ |
| **Non-Invertente** | $V_{\text{out}} = \left(1 + \frac{R_f}{R_1}\right) V_{\text{in}}$ | $Z_{\text{in}} \to \infty$; se $R_f = 0$ diventa un *voltage follower* (buffer) |
| **Integratore** | $V_{\text{out}}(t) = -\frac{1}{RC} \int V_{\text{in}}(t)\,dt$ | Richiede resistore in parallelo a $C$ per stabilità in DC |
| **Filtro Passa-Basso Attivo (1° ord.)** | $H(s) = -\frac{R_f/R_{\text{in}}}{1 + s R_f C_f}$ | Frequenza di taglio $f_c = \frac{1}{2\pi R_f C_f}$ |

Negli Op-Amp reali occorre considerare il **Prodotto Guadagno-Banda (GBWP)**: $A_{CL} \cdot BW = \text{costante}$, lo **Slew Rate** ($SR = \max |\frac{dV_{\text{out}}}{dt}|$) e la tensione di offset in ingresso $V_{OS}$.

---

## 1.5 Elettronica Digitale e RF (Radiofrequenza)

### Elettronica Digitale e Interfacciamento Analogico
- **Logica Sequenziale**: Flip-Flop D sincronizzati da clock (rispettando i vincoli temporali *setup time* $t_{\text{su}}$ e *hold time* $t_h$), registri a scorrimento e macchine a stati finiti (FSM).
- **ADC e DAC**: un convertitore ADC a $N$ bit con tensione di fondo scala $V_{\text{FS}}$ ha risoluzione $\Delta V = \frac{V_{\text{FS}}}{2^N}$ e rapporto segnale-rumore di quantizzazione ideale $\text{SQNR} \approx 6.02 N + 1.76\text{ dB}$ (architetture SAR, Sigma-Delta, Flash).

### Elettronica RF e Linee di Trasmissione
Quando la lunghezza fisica $l$ di una pista PCB o di un cavo coassiale è confrontabile con la lunghezza d'onda $\lambda = \frac{v_p}{f}$ ($l \gtrsim \lambda/10$), il circuito non è più a parametri concentrati e vanno usate le **equazioni dei telegrafisti**.

- **Impedenza caratteristica** (linea senza perdite): $Z_0 = \sqrt{\frac{L'}{C'}}$ (standard RF: $50\ \Omega$; video: $75\ \Omega$; USB differenziale: $90\ \Omega$).
- **Coefficiente di riflessione** al carico $Z_L$:
  $$\Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0}, \qquad \text{VSWR} = \frac{1 + |\Gamma_L|}{1 - |\Gamma_L|}$$
  Se $Z_L = Z_0$ (**adattamento di impedenza**), $\Gamma_L = 0$ e tutta la potenza è trasferita senza onde stazionarie.
- **Carta di Smith e Parametri S (Scattering)**: la Carta di Smith mappa il piano complesso dell'impedenza normalizzata $z = Z/Z_0$ nel cerchio unitario $|\Gamma| \le 1$, semplificando il progetto di reti di adattamento a stub o L-network. I **parametri S** ($S_{11}$ return loss, $S_{21}$ guadagno/inserzione) caratterizzano reti RF multiporta tramite onde incidenti e riflesse.

---

## 1.6 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Progettazione PCB e Microcontrollori**: il pilotaggio di carichi induttivi (motori, relè) da pin GPIO richiede MOSFET logic-level e diodi di ricircolo (*flyback*) contro i picchi $L\frac{di}{dt}$; il condizionamento dei sensori analogici (celle di carico, termocoppie) si affida ad amplificatori da strumentazione (Op-Amp) prima dell'ADC integrato; i moduli wireless BLE/Wi-Fi/LoRa a $2.4\text{ GHz}$ o $868\text{ MHz}$ richiedono piste microstrip adattate a $50\ \Omega$ e reti $\pi$-match tarate con analizzatore vettoriale (VNA) sulla Carta di Smith.

### Computer Graphics
- **Architettura GPU e Scaling CMOS**: le GPU moderne integrano decine di miliardi di transistor FinFET/GAAFET CMOS. Il limite termico (*Dark Silicon*) impone architetture massivamente parallele a tensioni $V_{DD}$ ridotte ($\sim 0.8\text{ V}$) per massimizzare i FLOPS/Watt nel ray-tracing e nell'AI generativa.
