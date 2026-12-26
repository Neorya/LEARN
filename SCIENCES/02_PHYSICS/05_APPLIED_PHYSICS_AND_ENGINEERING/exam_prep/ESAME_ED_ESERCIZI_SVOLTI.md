# Esame ed Esercizi Svolti — Fisica Applicata e Ingegneria

Raccolta di **15 esercizi e problemi d'esame** di livello universitario con svolgimento passo-passo. Clicca su **"Mostra soluzione"** per visualizzare il procedimento completo.

---

## Parte I — Elettronica, Semiconduttori e RF

### Esercizio 1 — Potenziale di built-in di una giunzione p-n al Silicio
Una giunzione p-n al silicio a $T = 300\text{ K}$ ($V_T = 25.85\text{ mV}$, $n_i = 1.5 \times 10^{10}\text{ cm}^{-3}$) ha concentrazioni di drogaggio $N_a = 10^{17}\text{ cm}^{-3}$ e $N_d = 10^{16}\text{ cm}^{-3}$. Calcolare il potenziale di built-in $V_{bi}$.

<details>
<summary>Mostra soluzione</summary>

$$V_{bi} = V_T \ln\left(\frac{N_a N_d}{n_i^2}\right) = 0.02585 \cdot \ln\left(\frac{10^{17} \times 10^{16}}{(1.5 \times 10^{10})^2}\right) = 0.02585 \cdot \ln(4.444 \times 10^{12})$$
Poiché $\ln(4.444 \times 10^{12}) \approx 29.123$:
$$V_{bi} \approx 0.02585 \times 29.123 \approx 0.753\text{ V}$$
</details>

---

### Esercizio 2 — Polarizzazione di un MOSFET in saturazione
Un transistor nMOS ha $\mu_n C_{ox} = 200\ \mu\text{A/V}^2$, $W/L = 20$, $V_{th} = 0.6\text{ V}$ e $\lambda = 0$. Se $V_{GS} = 1.6\text{ V}$ e $V_{DS} = 2.0\text{ V}$, verificare la regione di funzionamento e calcolare la corrente di drain $I_D$ e la transconduttanza $g_m$.

<details>
<summary>Mostra soluzione</summary>

1. **Verifica regione**: $V_{GS} - V_{th} = 1.6 - 0.6 = 1.0\text{ V}$. Poiché $V_{DS} = 2.0\text{ V} \ge 1.0\text{ V}$, il MOSFET è in **saturazione**.
2. **Corrente di drain**:
   $$I_D = \frac{1}{2} \mu_n C_{ox} \frac{W}{L} (V_{GS} - V_{th})^2 = \frac{1}{2} (200 \times 10^{-6}) \cdot 20 \cdot (1.0)^2 = 2.0\text{ mA}$$
3. **Transconduttanza**:
   $$g_m = \frac{\partial I_D}{\partial V_{GS}} = \mu_n C_{ox} \frac{W}{L} (V_{GS} - V_{th}) = \frac{2 I_D}{V_{GS} - V_{th}} = \frac{4.0\text{ mA}}{1.0\text{ V}} = 4.0\text{ mS}$$
</details>

---

### Esercizio 3 — Potenza dinamica di un processore CMOS
Un microcontrollore CMOS opera a $V_{DD} = 1.8\text{ V}$ con clock $f = 100\text{ MHz}$, capacità commutata equivalente $\alpha C_L = 50\text{ pF}$. Calcolare la potenza dinamica. Di quanto si riduce percentualmente la potenza se si abbassa la tensione a $1.2\text{ V}$ e la frequenza a $50\text{ MHz}$ (DVFS)?

<details>
<summary>Mostra soluzione</summary>

1. **Condizione iniziale**:
   $$P_1 = \alpha C_L V_{DD1}^2 f_1 = (50 \times 10^{-12}) \times (1.8)^2 \times 10^8 = 16.2\text{ mW}$$
2. **Dopo DVFS**:
   $$P_2 = (50 \times 10^{-12}) \times (1.2)^2 \times (5 \times 10^7) = 3.6\text{ mW}$$
3. **Riduzione percentuale**:
   $$\frac{P_1 - P_2}{P_1} = 1 - \frac{3.6}{16.2} = 1 - 0.222 = 77.8\%$$
</details>

---

### Esercizio 4 — Amplificatore Operazionale e GBWP
Un amplificatore operazionale ha un prodotto guadagno-banda $\text{GBWP} = 10\text{ MHz}$. Viene collegato in configurazione non-invertente con $R_1 = 1\text{ k}\Omega$ e $R_f = 19\text{ k}\Omega$. Calcolare il guadagno in tensione ad anello chiuso $A_{CL}$ e la larghezza di banda a $-3\text{ dB}$.

<details>
<summary>Mostra soluzione</summary>

1. **Guadagno non-invertente**:
   $$A_{CL} = 1 + \frac{R_f}{R_1} = 1 + \frac{19}{1} = 20 \quad (\approx 26\text{ dB})$$
2. **Larghezza di banda**:
   $$BW = \frac{\text{GBWP}}{A_{CL}} = \frac{10\text{ MHz}}{20} = 500\text{ kHz}$$
</details>

---

### Esercizio 5 — Adattamento RF e VSWR
Una linea di trasmissione microstrip da $Z_0 = 50\ \Omega$ alimenta un'antenna con impedenza puramente resistiva $Z_L = 75\ \Omega$. Calcolare il coefficiente di riflessione $\Gamma_L$, il rapporto d'onda stazionaria (VSWR) e la percentuale di potenza riflessa verso il trasmettitore.

<details>
<summary>Mostra soluzione</summary>

1. **Coefficiente di riflessione**:
   $$\Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0} = \frac{75 - 50}{75 + 50} = \frac{25}{125} = 0.20$$
2. **VSWR**:
   $$\text{VSWR} = \frac{1 + |\Gamma_L|}{1 - |\Gamma_L|} = \frac{1.20}{0.80} = 1.50$$
3. **Potenza riflessa**: $|\Gamma_L|^2 = (0.20)^2 = 0.04 = 4\%$ (il $96\%$ della potenza viene trasferito all'antenna; Return Loss $= -20\log_{10}(0.2) \approx 14\text{ dB}$).
</details>

---

## Parte II — Fluidodinamica, Aerodinamica e Meccanica dei Continui

### Esercizio 6 — Tensione equivalente di Von Mises
Un componente strutturale in acciaio ($\sigma_y = 250\text{ MPa}$) è soggetto a uno stato di tensione piana con tensioni principali $\sigma_1 = 180\text{ MPa}$, $\sigma_2 = -90\text{ MPa}$, $\sigma_3 = 0$. Verificare se il materiale cede secondo il criterio di Von Mises e calcolare il fattore di sicurezza.

<details>
<summary>Mostra soluzione</summary>

$$\sigma_{\text{vM}} = \sqrt{\frac{1}{2}\left[(\sigma_1 - \sigma_2)^2 + (\sigma_2 - \sigma_3)^2 + (\sigma_3 - \sigma_1)^2\right]}$$
$$\sigma_{\text{vM}} = \sqrt{\frac{1}{2}\left[(180 - (-90))^2 + (-90)^2 + (-180)^2\right]} = \sqrt{\frac{1}{2}(72900 + 8100 + 32400)} = \sqrt{56700} \approx 238.1\text{ MPa}$$
Poiché $\sigma_{\text{vM}} = 238.1\text{ MPa} < \sigma_y = 250\text{ MPa}$, il componente **non snerva**, ma il fattore di sicurezza è molto basso: $FS = \frac{250}{238.1} \approx 1.05$.
</details>

---

### Esercizio 7 — Numero di Reynolds e strato limite di Blasius
Una corrente d'aria ($\nu = 1.5 \times 10^{-5}\text{ m}^2/\text{s}$) investe una lastra piana alla velocità $U_\infty = 12\text{ m/s}$. Calcolare il numero di Reynolds locale $Re_x$ e lo spessore dello strato limite laminare $\delta(x)$ a distanza $x = 0.5\text{ m}$ dal bordo d'attacco.

<details>
<summary>Mostra soluzione</summary>

1. **Numero di Reynolds locale**:
   $$Re_x = \frac{U_\infty x}{\nu} = \frac{12 \times 0.5}{1.5 \times 10^{-5}} = 4.0 \times 10^5$$
   (Poiché $Re_x < Re_{\text{crit}} \approx 5 \times 10^5$, lo strato limite è ancora laminare).
2. **Spessore di Blasius**:
   $$\delta(x) = \frac{5.0\, x}{\sqrt{Re_x}} = \frac{5.0 \times 0.5}{\sqrt{4 \times 10^5}} = \frac{2.5}{632.46} \approx 3.95 \times 10^{-3}\text{ m} \approx 4.0\text{ mm}$$
</details>

---

### Esercizio 8 — Portanza aerodinamica di un UAV
Un drone ad ala fissa ha massa $m = 4\text{ kg}$ e superficie alare $S = 0.5\text{ m}^2$. Volando in aria ($\rho = 1.225\text{ kg/m}^3$) a velocità di crociera $U_\infty = 16\text{ m/s}$, qual è il coefficiente di portanza $C_L$ necessario per mantenere il volo livellato ($L = mg$)?

<details>
<summary>Mostra soluzione</summary>

Imponendo $L = \frac{1}{2}\rho U_\infty^2 S C_L = mg$:
$$C_L = \frac{2 mg}{\rho U_\infty^2 S} = \frac{2 \times 4 \times 9.81}{1.225 \times 16^2 \times 0.5} = \frac{78.48}{156.8} \approx 0.50$$
Un valore $C_L = 0.50$ è tipico ed efficiente per un profilo alare in crociera.
</details>

---

## Parte III — Fisica Computazionale e Simulazione Numerica

### Esercizio 9 — Condizione di stabilità FTCS per l'equazione del calore
Si risolve l'equazione del calore 1D in una barra di rame ($\alpha = 1.1 \times 10^{-4}\text{ m}^2/\text{s}$) con lo schema esplicito FTCS su una griglia con passo spaziale $\Delta x = 2\text{ mm}$. Qual è il massimo passo temporale $\Delta t_{\max}$ ammissibile per garantire la stabilità numerica?

<details>
<summary>Mostra soluzione</summary>

La condizione di stabilità di Von Neumann per FTCS è $r = \frac{\alpha \Delta t}{\Delta x^2} \le \frac{1}{2}$:
$$\Delta t_{\max} = \frac{\Delta x^2}{2\alpha} = \frac{(2 \times 10^{-3})^2}{2 \times 1.1 \times 10^{-4}} = \frac{4 \times 10^{-6}}{2.2 \times 10^{-4}} \approx 0.0182\text{ s} = 18.2\text{ ms}$$
Dimezzare $\Delta x$ ridurrebbe $\Delta t_{\max}$ di un fattore 4; per questo spesso si preferisce Crank-Nicolson.
</details>

---

### Esercizio 10 — Matrice di rigidezza FEM elementare 1D
Calcolare la matrice di rigidezza locale $2\times 2$ di un singolo elemento finito lineare 1D di lunghezza $h$ (nodi $x_1 = 0, x_2 = h$, funzioni di forma $\phi_1(x) = 1 - x/h$, $\phi_2(x) = x/h$) per l'equazione $-u'' = f$.

<details>
<summary>Mostra soluzione</summary>

Le derivate delle funzioni di forma sono costanti sull'elemento: $\phi_1'(x) = -\frac{1}{h}$, $\phi_2'(x) = +\frac{1}{h}$.
Calcolando $K_{ij}^{(e)} = \int_0^h \phi_i'(x)\phi_j'(x)\,dx$:
- $K_{11} = \int_0^h \frac{1}{h^2}\,dx = \frac{1}{h}$, $K_{22} = \frac{1}{h}$
- $K_{12} = K_{21} = \int_0^h \left(-\frac{1}{h^2}\right)dx = -\frac{1}{h}$
Quindi:
$$\mathbf{K}^{(e)} = \frac{1}{h}\begin{pmatrix} 1 & -1 \\ -1 & 1 \end{pmatrix}$$
</details>

---

### Esercizio 11 — Accettazione Metropolis-Hastings nel modello di Ising 2D
In una simulazione Monte Carlo del modello di Ising 2D ($J = 1$, $k_B = 1$) alla temperatura $T = 2.5$, si propone il *flip* di uno spin $s_i = +1$ circondato da 3 vicini con spin $+1$ e 1 vicino con spin $-1$. Calcolare la variazione di energia $\Delta E$ e la probabilità di accettazione $P_{\text{acc}}$.

<details>
<summary>Mostra soluzione</summary>

1. La somma dei primi vicini è $S_{\text{nn}} = (+1) + (+1) + (+1) + (-1) = +2$.
2. L'energia locale iniziale è $E_{\text{in}} = -J s_i S_{\text{nn}} = -1 \cdot (+1) \cdot (+2) = -2$. Dopo il flip ($s_i' = -1$), $E_{\text{fin}} = +2$.
   $$\Delta E = E_{\text{fin}} - E_{\text{in}} = +4$$
3. Probabilità di accettazione di Metropolis:
   $$P_{\text{acc}} = \min(1, e^{-\Delta E / T}) = e^{-4 / 2.5} = e^{-1.6} \approx 0.2019 \quad (20.2\%)$$
</details>

---

## Parte IV — Controllo, Fotonica, DSP e Fisica Medica

### Esercizio 12 — Stabilità BIBO e controllo proporzionale
Un impianto ha funzione di trasferimento $G(s) = \frac{1}{s(s+4)}$ ed è chiuso in retroazione unitaria negativa con un controllore proporzionale $C(s) = K_p > 0$. Calcolare la funzione di trasferimento ad anello chiuso $T(s)$, la frequenza naturale $\omega_n$ e il valore di $K_p$ che garantisce uno smorzamento critico ($\zeta = 1$).

<details>
<summary>Mostra soluzione</summary>

1. **Funzione ad anello chiuso**:
   $$T(s) = \frac{K_p G(s)}{1 + K_p G(s)} = \frac{K_p}{s^2 + 4s + K_p}$$
2. Confrontando con la forma canonica del 2° ordine $\frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$:
   $$\omega_n = \sqrt{K_p}, \qquad 2\zeta\omega_n = 4 \implies \zeta = \frac{2}{\sqrt{K_p}}$$
3. Per lo smorzamento critico ($\zeta = 1$):
   $$\frac{2}{\sqrt{K_p}} = 1 \implies K_p = 4, \qquad \omega_n = 2\text{ rad/s}$$
   (Per ogni $K_p > 0$ i poli hanno parte reale negativa, quindi il sistema è sempre BIBO-stabile).
</details>

---

### Esercizio 13 — Cavità Laser Fabry-Pérot e Fibra Ottica
(a) Una cavità laser He-Ne ($n \approx 1$) ha lunghezza $L = 30\text{ cm}$. Calcolare la spaziatura in frequenza tra modi longitudinali adiacenti ($\Delta\nu_{\text{FSR}}$).
(b) Una fibra ottica a gradino ha $n_1 = 1.48$ e $n_2 = 1.46$. Calcolare l'apertura numerica $\text{NA}$ e l'angolo massimo di accettazione in aria.

<details>
<summary>Mostra soluzione</summary>

- **(a) Free Spectral Range**:
  $$\Delta\nu_{\text{FSR}} = \frac{c}{2 n L} = \frac{3.0 \times 10^8}{2 \times 1 \times 0.30} = 5.0 \times 10^8\text{ Hz} = 500\text{ MHz}$$
- **(b) Fibra ottica**:
  $$\text{NA} = \sqrt{n_1^2 - n_2^2} = \sqrt{1.48^2 - 1.46^2} = \sqrt{2.1904 - 2.1316} = \sqrt{0.0588} \approx 0.2425$$
  $$\theta_{\max} = \arcsin(\text{NA}) \approx 14.03^\circ$$
</details>

---

### Esercizio 14 — Teorema di Nyquist-Shannon e risoluzione in frequenza FFT
Un segnale audio contiene componenti utili fino a $f_{\max} = 20\text{ kHz}$ e viene campionato a $f_s = 48\text{ kHz}$. Si acquisisce una finestra di $N = 1024$ campioni per calcolare la FFT. Qual è la risoluzione in frequenza $\Delta f$ tra due bin adiacenti e quale frequenza corrisponde al bin $k = 100$?

<details>
<summary>Mostra soluzione</summary>

1. La condizione di Nyquist è rispettata ($f_s = 48\text{ kHz} > 2 f_{\max} = 40\text{ kHz}$).
2. **Risoluzione in frequenza**:
   $$\Delta f = \frac{f_s}{N} = \frac{48\,000}{1024} = 46.875\text{ Hz}$$
3. **Frequenza del bin $k = 100$**:
   $$f_{100} = 100 \times \Delta f = 4687.5\text{ Hz} \approx 4.69\text{ kHz}$$
</details>

---

### Esercizio 15 — Frequenza di Larmor in MRI e Attenuazione in TAC
(a) In uno scanner MRI da $B_0 = 3.0\text{ T}$, calcolare la frequenza di risonanza di Larmor per i protoni (${}^1\text{H}$, $\frac{\gamma}{2\pi} = 42.58\text{ MHz/T}$).
(b) In una scansione TAC, un fascio di raggi X attraversa $10\text{ cm}$ di tessuto molle con coefficiente di attenuazione lineare $\mu = 0.20\text{ cm}^{-1}$. Quale frazione dell'intensità iniziale $I_0$ emerge dal tessuto?

<details>
<summary>Mostra soluzione</summary>

- **(a) Frequenza di Larmor (MRI)**:
  $$\nu_0 = \frac{\gamma}{2\pi} B_0 = 42.58\text{ MHz/T} \times 3.0\text{ T} = 127.74\text{ MHz}$$
  (Banda radio VHF — radiazione elettromagnetica non ionizzante).
- **(b) Legge di Beer-Lambert (TAC)**:
  $$\frac{I}{I_0} = e^{-\mu x} = e^{-0.20 \times 10} = e^{-2} \approx 0.1353 \quad (13.5\%)$$
</details>
