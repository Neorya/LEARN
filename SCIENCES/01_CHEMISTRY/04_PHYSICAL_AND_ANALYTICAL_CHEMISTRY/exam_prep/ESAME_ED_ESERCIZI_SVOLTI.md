# Esame ed Esercizi Svolti — Chimica Fisica e Analitica Strumentale

Raccolta di **15 esercizi e problemi d'esame universitario** con soluzioni rigorose passo-passo. Prova a risolvere ogni esercizio autonomamente prima di espandere la soluzione.

*Costanti utili*: $R = 8.3145\text{ J mol}^{-1}\text{ K}^{-1}$, $k_B = 1.38065 \times 10^{-23}\text{ J K}^{-1}$, $h = 6.62607 \times 10^{-34}\text{ J s}$, $1\text{ Ha} = 2625.5\text{ kJ mol}^{-1}$.

---

### Esercizio 1 — Spontaneità e Temperatura di Inversione
Per una reazione chimica si hanno $\Delta_r H^\circ = +112.0\text{ kJ mol}^{-1}$ e $\Delta_r S^\circ = +215.0\text{ J mol}^{-1}\text{ K}^{-1}$.
1. Calcolare $\Delta_r G^\circ$ a $298.15\text{ K}$.
2. Determinare la temperatura minima oltre la quale la reazione diventa spontanea in condizioni standard.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. A $T = 298.15\text{ K}$:
$$\Delta_r G^\circ = \Delta_r H^\circ - T\Delta_r S^\circ = 112.0\text{ kJ mol}^{-1} - (298.15\text{ K})(0.2150\text{ kJ mol}^{-1}\text{ K}^{-1})$$
$$\Delta_r G^\circ = 112.0 - 64.10 = +47.9\text{ kJ mol}^{-1} > 0 \quad (\text{non spontanea})$$
2. La reazione diventa spontanea quando $\Delta_r G^\circ < 0$, ossia:
$$T > T_{\text{inv}} = \frac{\Delta_r H^\circ}{\Delta_r S^\circ} = \frac{112000\text{ J mol}^{-1}}{215.0\text{ J mol}^{-1}\text{ K}^{-1}} = 520.9\text{ K} \approx 247.8\,^\circ\text{C}$$
</details>

---

### Esercizio 2 — Equazione di Gibbs-Helmholtz e van 't Hoff
La costante di equilibrio di una reazione endotermica raddoppia passando da $300\text{ K}$ a $315\text{ K}$. Stimare $\Delta_r H^\circ$ assumendolo costante in tale intervallo.

<details>
<summary>Mostra soluzione passo-passo</summary>

Dall'equazione integrata di van 't Hoff:
$$\ln\left(\frac{K_2}{K_1}\right) = -\frac{\Delta_r H^\circ}{R}\left(\frac{1}{T_2} - \frac{1}{T_1}\right)$$
Con $K_2/K_1 = 2$:
$$\ln 2 = 0.69315, \qquad \frac{1}{315} - \frac{1}{300} = 0.0031746 - 0.0033333 = -1.5873 \times 10^{-4}\text{ K}^{-1}$$
$$\Delta_r H^\circ = -\frac{8.3145 \times 0.69315}{-1.5873 \times 10^{-4}} = 36307\text{ J mol}^{-1} \approx +36.3\text{ kJ mol}^{-1}$$
</details>

---

### Esercizio 3 — Clausius-Clapeyron ed Entalpia di Vaporizzazione
Il benzene ha tensione di vapore $P_1 = 10.0\text{ kPa}$ a $293.15\text{ K}$ e $P_2 = 53.3\text{ kPa}$ a $333.15\text{ K}$. Calcolare $\Delta_{\text{vap}} H$ e il punto di ebollizione normale ($P = 101.325\text{ kPa}$).

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Entalpia di vaporizzazione:
$$\ln\left(\frac{53.3}{10.0}\right) = 1.67335, \qquad \frac{1}{333.15} - \frac{1}{293.15} = -4.0956 \times 10^{-4}\text{ K}^{-1}$$
$$\Delta_{\text{vap}} H = -\frac{8.3145 \times 1.67335}{-4.0956 \times 10^{-4}} = 33971\text{ J mol}^{-1} \approx 34.0\text{ kJ mol}^{-1}$$
2. Temperatura di ebollizione normale $T_b$:
$$\ln\left(\frac{101.325}{53.3}\right) = 0.64239 = -\frac{33971}{8.3145}\left(\frac{1}{T_b} - \frac{1}{333.15}\right)$$
$$\frac{1}{T_b} = \frac{1}{333.15} - \frac{0.64239}{4085.75} = 0.0030017 - 0.0001572 = 0.0028445\text{ K}^{-1}$$
$$T_b = 351.6\text{ K} \approx 78.4\,^\circ\text{C} \quad (\text{valore sperimentale: } 80.1\,^\circ\text{C})$$
</details>

---

### Esercizio 4 — Forza Ionica e Coefficiente di Attività (Debye-Hückel)
Calcolare la forza ionica $I$ e il coefficiente di attività medio $\gamma_\pm$ di una soluzione acquosa contenente $\text{CaCl}_2$ $0.0050\text{ M}$ a $298.15\text{ K}$ ($A = 0.509$).

<details>
<summary>Mostra soluzione passo-passo</summary>

La dissociazione è $\text{CaCl}_2 \to \text{Ca}^{2+} + 2\,\text{Cl}^-$, quindi $[\text{Ca}^{2+}] = 0.0050\text{ M}$ ($z_+ = +2$) e $[\text{Cl}^-] = 0.0100\text{ M}$ ($z_- = -1$).
1. Forza ionica:
$$I = \frac{1}{2}\left[(0.0050)(+2)^2 + (0.0100)(-1)^2\right] = \frac{1}{2}(0.0200 + 0.0100) = 0.0150\text{ M}$$
2. Legge limite di Debye-Hückel:
$$\log_{10}\gamma_\pm = -0.509 \cdot |(+2)(-1)| \cdot \sqrt{0.0150} = -1.018 \times 0.12247 = -0.1247$$
$$\gamma_\pm = 10^{-0.1247} = 0.750$$
</details>

---

### Esercizio 5 — Cinetica del 1° Ordine e Decadimento
Una sostanza A si decompone con cinetica del 1° ordine. Dopo $40.0\text{ min}$, il $35.0\%$ di A ha reagito. Calcolare $k$, $t_{1/2}$ e il tempo necessario affinché reagisca il $90.0\%$ di A.

<details>
<summary>Mostra soluzione passo-passo</summary>

Se il $35\%$ ha reagito, resta $[\text{A}]_t / [\text{A}]_0 = 0.650$.
1. Costante cinetica:
$$k = -\frac{\ln(0.650)}{40.0\text{ min}} = \frac{0.43078}{40.0} = 1.077 \times 10^{-2}\text{ min}^{-1} = 1.795 \times 10^{-4}\text{ s}^{-1}$$
2. Tempo di dimezzamento:
$$t_{1/2} = \frac{\ln 2}{1.077 \times 10^{-2}} = 64.4\text{ min}$$
3. Tempo per il $90\%$ di reazione ($[\text{A}]_t / [\text{A}]_0 = 0.100$):
$$t_{90\%} = -\frac{\ln(0.100)}{k} = \frac{2.3026}{1.077 \times 10^{-2}} = 213.8\text{ min}$$
</details>

---

### Esercizio 6 — Cinetica del 2° Ordine
Per la dimerizzazione $2\,\text{A} \to \text{A}_2$ ($v = -\frac{1}{2}\frac{d[\text{A}]}{dt} = k[\text{A}]^2$, oppure $-\frac{d[\text{A}]}{dt} = k_{\text{eff}}[\text{A}]^2$ con $k_{\text{eff}} = 0.045\text{ M}^{-1}\text{ s}^{-1}$), partendo da $[\text{A}]_0 = 0.20\text{ M}$, calcolare $[\text{A}]$ dopo $5.0\text{ min}$ e il primo e secondo tempo di dimezzamento.

<details>
<summary>Mostra soluzione passo-passo</summary>

Con $t = 5.0\text{ min} = 300\text{ s}$:
$$\frac{1}{[\text{A}]_t} = \frac{1}{[\text{A}]_0} + k_{\text{eff}} t = \frac{1}{0.20} + (0.045)(300) = 5.0 + 13.5 = 18.5\text{ M}^{-1}$$
$$[\text{A}]_t = \frac{1}{18.5} = 0.0541\text{ M}$$
- Primo $t_{1/2}$ (da $0.20\text{ M}$ a $0.10\text{ M}$): $t_{1/2}^{(1)} = \dfrac{1}{k_{\text{eff}}[\text{A}]_0} = \dfrac{1}{0.045 \times 0.20} = 111.1\text{ s}$.
- Secondo $t_{1/2}$ (da $0.10\text{ M}$ a $0.05\text{ M}$): $t_{1/2}^{(2)} = \dfrac{1}{0.045 \times 0.10} = 222.2\text{ s}$ (raddoppia ad ogni dimezzamento!).
</details>

---

### Esercizio 7 — Approssimazione dello Stato Stazionario (SSA)
Si consideri il meccanismo:
1. $\text{N}_2\text{O}_5 \underset{k_{-1}}{\overset{k_1}{\rightleftharpoons}} \text{NO}_2 + \text{NO}_3$
2. $\text{NO}_2 + \text{NO}_3 \xrightarrow{k_2} \text{NO} + \text{O}_2 + \text{NO}_2$
3. $\text{NO} + \text{NO}_3 \xrightarrow{k_3} 2\,\text{NO}_2$

Applicando la SSA agli intermedi $\text{NO}_3$ e $\text{NO}$, ricavare la legge cinetica per $\frac{d[\text{O}_2]}{dt}$.

<details>
<summary>Mostra soluzione passo-passo</summary>

La velocità di formazione di $\text{O}_2$ è:
$$\frac{d[\text{O}_2]}{dt} = k_2[\text{NO}_2][\text{NO}_3]$$
SSA su $[\text{NO}]$:
$$\frac{d[\text{NO}]}{dt} = k_2[\text{NO}_2][\text{NO}_3] - k_3[\text{NO}][\text{NO}_3] = 0 \implies [\text{NO}] = \frac{k_2}{k_3}[\text{NO}_2]$$
SSA su $[\text{NO}_3]$:
$$\frac{d[\text{NO}_3]}{dt} = k_1[\text{N}_2\text{O}_5] - k_{-1}[\text{NO}_2][\text{NO}_3] - k_2[\text{NO}_2][\text{NO}_3] - k_3[\text{NO}][\text{NO}_3] = 0$$
Sostituendo $k_3[\text{NO}][\text{NO}_3] = k_2[\text{NO}_2][\text{NO}_3]$:
$$k_1[\text{N}_2\text{O}_5] = (k_{-1} + 2k_2)[\text{NO}_2][\text{NO}_3] \implies [\text{NO}_2][\text{NO}_3] = \frac{k_1}{k_{-1} + 2k_2}[\text{N}_2\text{O}_5]$$
Quindi:
$$\frac{d[\text{O}_2]}{dt} = \frac{k_1 k_2}{k_{-1} + 2k_2}[\text{N}_2\text{O}_5] = k_{\text{oss}}[\text{N}_2\text{O}_5]$$
Il meccanismo spiega la cinetica sperimentale del **1° ordine** nella decomposizione di $\text{N}_2\text{O}_5$.
</details>

---

### Esercizio 8 — Equazione di Eyring e Parametri di Attivazione
Da un plot di Eyring ($\ln(k/T)$ vs $1/T$) per una reazione in soluzione si ricavano pendenza $m = -9800\text{ K}$ e intercetta $q = 14.50$ (con $k$ in $\text{s}^{-1}$ e $T$ in $\text{K}$). Calcolare $\Delta^\ddagger H^\circ$, $\Delta^\ddagger S^\circ$ e $\Delta^\ddagger G^\circ$ a $298.15\text{ K}$ ($\kappa = 1$).

<details>
<summary>Mostra soluzione passo-passo</summary>

Dall'equazione linearizzata di Eyring:
$$\ln\left(\frac{k}{T}\right) = -\frac{\Delta^\ddagger H^\circ}{R}\frac{1}{T} + \ln\left(\frac{k_B}{h}\right) + \frac{\Delta^\ddagger S^\circ}{R}$$
1. Entalpia di attivazione:
$$\Delta^\ddagger H^\circ = -m \cdot R = 9800 \times 8.3145 = 81482\text{ J mol}^{-1} \approx 81.5\text{ kJ mol}^{-1}$$
2. Entropia di attivazione (sapendo $\ln(k_B/h) = \ln(2.08366 \times 10^{10}) = 23.760$):
$$\frac{\Delta^\ddagger S^\circ}{R} = q - 23.760 = 14.50 - 23.760 = -9.260$$
$$\Delta^\ddagger S^\circ = -9.260 \times 8.3145 = -77.0\text{ J mol}^{-1}\text{ K}^{-1}$$
(Valore negativo coerente con uno stato di transizione associativo/ordinato.)
3. Energia libera di attivazione a $298.15\text{ K}$:
$$\Delta^\ddagger G^\circ = 81.48 - (298.15)(-0.0770) = 81.48 + 22.96 = 104.4\text{ kJ mol}^{-1}$$
</details>

---

### Esercizio 9 — Cinetica di Michaelis-Menten
Un enzima ($[\text{E}]_0 = 2.0 \times 10^{-8}\text{ M}$) catalizza una reazione con $K_M = 4.0 \times 10^{-5}\text{ M}$ e $V_{\max} = 1.6 \times 10^{-5}\text{ M s}^{-1}$.
1. Calcolare il numero di turnover $k_{\text{cat}}$ e l'efficienza catalitica $k_{\text{cat}}/K_M$.
2. Calcolare la velocità $v$ per $[\text{S}] = 1.0 \times 10^{-5}\text{ M}$.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Numero di turnover ed efficienza catalitica:
$$k_{\text{cat}} = \frac{V_{\max}}{[\text{E}]_0} = \frac{1.6 \times 10^{-5}}{2.0 \times 10^{-8}} = 800\text{ s}^{-1}$$
$$\frac{k_{\text{cat}}}{K_M} = \frac{800}{4.0 \times 10^{-5}} = 2.0 \times 10^7\text{ M}^{-1}\text{ s}^{-1}$$
(Valore vicino al limite controllato dalla diffusione, $10^8\text{--}10^9\text{ M}^{-1}\text{ s}^{-1}$.)
2. Velocità per $[\text{S}] = 1.0 \times 10^{-5}\text{ M}$:
$$v = \frac{1.6 \times 10^{-5} \times 1.0 \times 10^{-5}}{4.0 \times 10^{-5} + 1.0 \times 10^{-5}} = \frac{1.6 \times 10^{-10}}{5.0 \times 10^{-5}} = 3.2 \times 10^{-6}\text{ M s}^{-1}$$
</details>

---

### Esercizio 10 — Chimica Quantistica: Approssimazione BO, HF e DFT
Spiegare sinteticamente: (a) perché l'approssimazione di Born-Oppenheimer fallisce vicino a un'intersezione conica; (b) la differenza fondamentale tra l'energia di scambio in Hartree-Fock e il funzionale $E_{xc}[\rho]$ in DFT; (c) perché i funzionali GGA puri (come PBE) spesso necessitano di una correzione dispersiva (es. D3) per descrivere complessi di van der Waals.

<details>
<summary>Mostra soluzione passo-passo</summary>

- **(a) Intersezioni coniche**: Quando due superfici di energia potenziale elettroniche diventano degeneri o quasi-degeneri ($E_2(\mathbf{R}) - E_1(\mathbf{R}) \to 0$), i termini di accoppiamento non-adiabatico (proporzionali a $1/(E_2 - E_1)$) divergono. Il moto nucleare accoppia gli stati elettronici (fondamentale in fotochimica e rilassamento non radiativo).
- **(b) HF vs DFT**: Hartree-Fock tratta esattamente lo scambio (tramite l'operatore non-locale $\hat{K}$ dal determinante di Slater), ma trascura completamente la correlazione dinamica tra elettroni di spin opposto. La DFT introduce un funzionale $E_{xc}[\rho]$ che approssima simultaneamente **scambio e correlazione** (e la differenza $T - T_s$); i funzionali ibridi (es. B3LYP) mescolano una frazione di scambio esatto HF per ridurre l'errore di auto-interazione (*self-interaction error*).
- **(c) Dispersione (D3)**: I funzionali semi-locali (LDA, GGA) dipendono solo da $\rho(\mathbf{r})$ e $\nabla\rho(\mathbf{r})$ nello stesso punto $\mathbf{r}$, quindi non riescono a catturare le correlazioni elettroniche a lungo raggio ($-C_6/R^6$) responsabili delle forze di dispersione di London. Le correzioni empiriche di Grimme (D3/D4) aggiungono esplicitamente questo contributo a coppia.
</details>

---

### Esercizio 11 — Calcolo di Energia di Reazione da Output DFT
Un calcolo DFT (M06-2X/6-311+G(d,p)) fornisce per la reazione $\text{C}_2\text{H}_4 + \text{H}_2 \to \text{C}_2\text{H}_6$ le seguenti energie elettroniche con correzione ZPE (Zero-Point Energy):
- $E(\text{C}_2\text{H}_4) = -78.5410\text{ Ha}$
- $E(\text{H}_2) = -1.1680\text{ Ha}$
- $E(\text{C}_2\text{H}_6) = -79.7615\text{ Ha}$

Calcolare $\Delta E_0$ in $\text{kJ mol}^{-1}$.

<details>
<summary>Mostra soluzione passo-passo</summary>

$$\Delta E_0 = E(\text{C}_2\text{H}_6) - [E(\text{C}_2\text{H}_4) + E(\text{H}_2)]$$
$$\Delta E_0 = -79.7615 - (-78.5410 - 1.1680) = -79.7615 + 79.7090 = -0.0525\text{ Ha}$$
Convertendo in $\text{kJ mol}^{-1}$ ($1\text{ Ha} = 2625.5\text{ kJ mol}^{-1}$):
$$\Delta E_0 = -0.0525 \times 2625.5 = -137.8\text{ kJ mol}^{-1}$$
(Idrogenazione fortemente esotermica, in ottimo accordo col valore sperimentale $\approx -137\text{ kJ mol}^{-1}$.)
</details>

---

### Esercizio 12 — Statistica Analitica: Intervallo di Confidenza e Test $Q$
Cinque determinazioni replicate di ferro in un campione d'acqua (in $\text{mg/L}$) danno: $4.12, 4.18, 4.15, 4.21, 4.52$.
1. Verificare con il test $Q$ di Dixon al $95\%$ di confidenza ($Q_{\text{crit}}(n=5) = 0.710$) se $4.52$ è un *outlier*.
2. Calcolare media, deviazione standard e intervallo di confidenza al $95\%$ ($t_{0.025, 3} = 3.182$) dei dati validi.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Test $Q$ sul valore sospetto $4.52$ (valore più vicino $4.21$, minimo $4.12$):
$$Q_{\text{calc}} = \frac{|4.52 - 4.21|}{4.52 - 4.12} = \frac{0.31}{0.40} = 0.775 > Q_{\text{crit}} = 0.710$$
Il dato $4.52$ è statisticamente un **outlier** e va scartato.
2. Sui $n = 4$ dati validi ($4.12, 4.18, 4.15, 4.21$):
$$\bar{x} = \frac{4.12 + 4.18 + 4.15 + 4.21}{4} = 4.165\text{ mg/L}$$
$$s = \sqrt{\frac{(-0.045)^2 + (0.015)^2 + (-0.015)^2 + (0.045)^2}{4 - 1}} = \sqrt{\frac{0.0045}{3}} = 0.0387\text{ mg/L}$$
$$\text{IC}_{95\%} = 4.165 \pm \frac{3.182 \times 0.0387}{\sqrt{4}} = 4.165 \pm 0.062\text{ mg/L}$$
</details>

---

### Esercizio 13 — Titolazione Complessometrica con EDTA
$50.00\text{ mL}$ di una soluzione di $\text{Ca}^{2+}$ vengono tamponati a $\text{pH} = 10.0$ ($\alpha_{\text{Y}^{4-}} = 0.35$, $K_f(\text{CaY}^{2-}) = 5.0 \times 10^{10}$) e titolati con EDTA $0.0200\text{ M}$. Il punto finale viene raggiunto con $24.50\text{ mL}$ di titolante.
1. Calcolare la concentrazione iniziale di $\text{Ca}^{2+}$ (in $\text{M}$ e in $\text{mg/L}$ di $\text{CaCO}_3$, $MM = 100.09\text{ g/mol}$).
2. Calcolare $K'_f$ e $\text{pCa}$ al punto equivalente.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Stechiometria 1:1:
$$[\text{Ca}^{2+}]_0 = \frac{0.0200\text{ M} \times 24.50\text{ mL}}{50.00\text{ mL}} = 9.80 \times 10^{-3}\text{ M}$$
Durezza in $\text{mg/L}$ di $\text{CaCO}_3$: $9.80 \times 10^{-3}\text{ mol/L} \times 100.09\text{ g/mol} \times 1000 = 981\text{ mg/L}$.
2. Costante condizionale:
$$K'_f = 0.35 \times 5.0 \times 10^{10} = 1.75 \times 10^{10}$$
Al punto equivalente, $V_{\text{tot}} = 74.50\text{ mL}$, quindi $[\text{CaY}^{2-}] \approx \frac{0.0200 \times 24.50}{74.50} = 6.58 \times 10^{-3}\text{ M}$.
Dalla dissociazione $[\text{Ca}^{2+}] = C_{\text{EDTA,libero}} = x$:
$$K'_f = \frac{6.58 \times 10^{-3}}{x^2} \implies x = \sqrt{\frac{6.58 \times 10^{-3}}{1.75 \times 10^{10}}} = 6.13 \times 10^{-7}\text{ M}$$
$$\text{pCa} = -\log_{10}(6.13 \times 10^{-7}) = 6.21$$
</details>

---

### Esercizio 14 — Legge di Lambert-Beer su Miscela Bicomponente
Due coloranti X e Y in cuvetta da $b = 1.00\text{ cm}$ hanno le seguenti assorbività molari ($\text{M}^{-1}\text{ cm}^{-1}$):
- A $\lambda_1 = 450\text{ nm}$: $\varepsilon_{X,1} = 12000$, $\varepsilon_{Y,1} = 2000$
- A $\lambda_2 = 600\text{ nm}$: $\varepsilon_{X,2} = 1500$, $\varepsilon_{Y,2} = 10000$

Una miscela incognita presenta $A(\lambda_1) = 0.560$ e $A(\lambda_2) = 0.460$. Determinare $c_X$ e $c_Y$.

<details>
<summary>Mostra soluzione passo-passo</summary>

Sistema lineare dall'additività delle assorbanze ($b = 1.00\text{ cm}$):
$$\begin{cases} 12000\,c_X + 2000\,c_Y = 0.560 \\ 1500\,c_X + 10000\,c_Y = 0.460 \end{cases}$$
Moltiplicando la prima equazione per $5$:
$$60000\,c_X + 10000\,c_Y = 2.800$$
Sottraendo la seconda equazione:
$$58500\,c_X = 2.340 \implies c_X = \frac{2.340}{58500} = 4.00 \times 10^{-5}\text{ M}$$
Sostituendo nella prima equazione:
$$12000(4.00 \times 10^{-5}) + 2000\,c_Y = 0.560 \implies 0.480 + 2000\,c_Y = 0.560 \implies c_Y = 4.00 \times 10^{-5}\text{ M}$$
</details>

---

### Esercizio 15 — Cromatografia (Equazione di Van Deemter) e Spettrometria di Massa (TOF)
1. In una colonna HPLC da $L = 15.0\text{ cm}$, l'equazione di Van Deemter ha parametri $A = 0.0040\text{ cm}$, $B = 0.0020\text{ cm}^2\text{ s}^{-1}$, $C = 0.0080\text{ s}$. Calcolare la velocità lineare ottimale $u_{\text{ott}}$, l'altezza minima del piatto $H_{\min}$ e il numero massimo di piatti teorici $N_{\max}$.
2. In un analizzatore TOF da $1.00\text{ m}$ con potenziale acceleratore $V = 20.0\text{ kV}$, uno ione monocarica ($z=1$) impiega $14.4\ \mu\text{s}$. Stimare la sua massa molecolare in Dalton ($1\text{ Da} = 1.6605 \times 10^{-27}\text{ kg}$, $e = 1.6022 \times 10^{-19}\text{ C}$).

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Derivando $H(u) = A + B/u + Cu$ rispetto a $u$ e ponendo $dH/du = 0$:
$$-\frac{B}{u^2} + C = 0 \implies u_{\text{ott}} = \sqrt{\frac{B}{C}} = \sqrt{\frac{0.0020}{0.0080}} = 0.50\text{ cm s}^{-1}$$
$$H_{\min} = A + 2\sqrt{BC} = 0.0040 + 2\sqrt{0.0020 \times 0.0080} = 0.0040 + 0.0080 = 0.0120\text{ cm}$$
$$N_{\max} = \frac{L}{H_{\min}} = \frac{15.0}{0.0120} = 1250\text{ piatti}$$
2. Dalla relazione TOF $t = L\sqrt{\dfrac{m}{2zeV}}$:
$$m = \frac{2 z e V t^2}{L^2} = \frac{2 (1)(1.6022 \times 10^{-19})(20000)(14.4 \times 10^{-6})^2}{(1.00)^2} = 1.329 \times 10^{-24}\text{ kg}$$
In Dalton:
$$M = \frac{1.329 \times 10^{-24}}{1.6605 \times 10^{-27}} \approx 800\text{ Da}$$
</details>
