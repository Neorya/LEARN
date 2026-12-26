# Esame ed Esercizi Svolti — Chimica Applicata

Raccolta di **15 esercizi e problemi d'esame universitario** dedicati a Biochimica, Materiali & Polimeri, Chimica Farmaceutica e Ingegneria Chimica / Green Chemistry.

---

### Esercizio 1 — Punto Isoelettrico ($\text{pI}$) della Lisina
La lisina ha $\text{p}K_{a1}(\alpha\text{-COOH}) = 2.18$, $\text{p}K_{a2}(\alpha\text{-NH}_3^+) = 8.95$, $\text{p}K_{aR}(\varepsilon\text{-NH}_3^+) = 10.53$. Calcolare il suo punto isoelettrico $\text{pI}$ e indicare la carica netta prevalente a $\text{pH} = 7.4$.

<details>
<summary>Mostra soluzione passo-passo</summary>

La lisina è un amminoacido basico:
- $\text{pH} < 2.18$: carica $+2$
- $2.18 < \text{pH} < 8.95$: carica $+1$
- $8.95 < \text{pH} < 10.53$: carica $0$ (specie zwitterionica neutra)
- $\text{pH} > 10.53$: carica $-1$

Pertanto il punto isoelettrico è la media dei due $\text{p}K_a$ più alti:
$$\text{pI} = \frac{8.95 + 10.53}{2} = 9.74$$
A pH fisiologico ($7.4 < 8.95$), la lisina ha carica netta prevalente **$+1$** (migra verso il catodo in elettroforesi).
</details>

---

### Esercizio 2 — Inibizione Enzimatica Competitiva
Un enzima segue Michaelis-Menten con $K_M = 2.0\text{ mM}$ e $V_{\max} = 100\ \mu\text{M min}^{-1}$. In presenza di $5.0\text{ mM}$ di un inibitore competitivo con $K_I = 2.5\text{ mM}$, calcolare $K_M^{\text{app}}$, $V_{\max}^{\text{app}}$ e la velocità $v$ per $[\text{S}] = 6.0\text{ mM}$.

<details>
<summary>Mostra soluzione passo-passo</summary>

Il fattore di inibizione competitiva è:
$$\alpha = 1 + \frac{[\text{I}]}{K_I} = 1 + \frac{5.0}{2.5} = 3.0$$
- $V_{\max}^{\text{app}} = V_{\max} = 100\ \mu\text{M min}^{-1}$ (invariata).
- $K_M^{\text{app}} = \alpha K_M = 3.0 \times 2.0 = 6.0\text{ mM}$.
- Velocità a $[\text{S}] = 6.0\text{ mM}$:
$$v = \frac{100 \times 6.0}{6.0 + 6.0} = 50.0\ \mu\text{M min}^{-1}$$
(Senza inibitore sarebbe stata $v = \frac{100 \times 6.0}{2.0 + 6.0} = 75.0\ \mu\text{M min}^{-1}$.)
</details>

---

### Esercizio 3 — Termodinamica del Folding Proteico
Una proteina globulare si ripiega con $\Delta H_{\text{fold}} = -180\text{ kJ mol}^{-1}$ e $\Delta S_{\text{fold}} = -520\text{ J mol}^{-1}\text{ K}^{-1}$ (assunti costanti). Calcolare $\Delta G_{\text{fold}}$ a $298\text{ K}$ e la temperatura di denaturazione (melting) $T_m$.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. A $298\text{ K}$:
$$\Delta G_{\text{fold}} = -180 - (298)(-0.520) = -180 + 154.96 = -25.0\text{ kJ mol}^{-1}$$
(Stabile allo stato nativo.)
2. Alla temperatura di denaturazione $T_m$, il $50\%$ è ripiegato e $\Delta G_{\text{fold}} = 0$:
$$T_m = \frac{\Delta H_{\text{fold}}}{\Delta S_{\text{fold}}} = \frac{-180000}{-520} = 346.2\text{ K} \approx 73.0\,^\circ\text{C}$$
</details>

---

### Esercizio 4 — Bilancio Energetico della Respirazione Cellulare
Calcolare l'efficienza termodinamica della produzione di ATP dall'ossidazione completa di $1\text{ mol}$ di glucosio ($\Delta G^{\circ\prime}_{\text{ox}} = -2870\text{ kJ mol}^{-1}$), assumendo una resa di $32\text{ mol}$ di ATP e $\Delta G_{\text{sintesi,cell}}(\text{ATP}) = +50\text{ kJ mol}^{-1}$.

<details>
<summary>Mostra soluzione passo-passo</summary>

Energia immagazzinata sotto forma di ATP:
$$\Delta G_{\text{ATP}} = 32 \times 50\text{ kJ mol}^{-1} = 1600\text{ kJ mol}^{-1}$$
Efficienza biologica:
$$\eta = \frac{1600}{2870} \times 100 = 55.7\%$$
(Straordinariamente alta rispetto a un motore termico tipico $\sim 25\text{--}35\%$; il resto viene dissipato come calore per mantenere la temperatura corporea.)
</details>

---

### Esercizio 5 — Pesi Molecolari di un Polimero e PDI
Un campione polimerico è composto da $40\text{ mol}$ di catene da $M_1 = 20\,000\text{ g mol}^{-1}$ e $60\text{ mol}$ di catene da $M_2 = 80\,000\text{ g mol}^{-1}$. Calcolare $M_n$, $M_w$ e l'indice di polidispersità $\text{PDI}$.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Peso molecolare medio numerico:
$$M_n = \frac{40(20000) + 60(80000)}{40 + 60} = \frac{8.0 \times 10^5 + 4.8 \times 10^6}{100} = 56\,000\text{ g mol}^{-1}$$
2. Peso molecolare medio ponderale:
$$M_w = \frac{40(20000)^2 + 60(80000)^2}{40(20000) + 60(80000)} = \frac{1.6 \times 10^{10} + 3.84 \times 10^{11}}{5.6 \times 10^6} = \frac{4.00 \times 10^{11}}{5.6 \times 10^6} = 71\,429\text{ g mol}^{-1}$$
3. Indice di polidispersità:
$$\text{PDI} = \frac{M_w}{M_n} = \frac{71429}{56000} = 1.28$$
</details>

---

### Esercizio 6 — Equazione di Carothers (Polimerizzazione a Condensazione)
Nella policondensazione stechiometrica per ottenere PET ($MM_{\text{unità ripetitiva}} = 192\text{ g mol}^{-1}$), si desidera un $M_n = 28\,800\text{ g mol}^{-1}$. Quale conversione $p$ dei gruppi funzionali deve essere raggiunta?

<details>
<summary>Mostra soluzione passo-passo</summary>

Grado medio di polimerizzazione richiesto:
$$\overline{X}_n = \frac{M_n}{M_0} = \frac{28800}{192} = 150$$
Dall'equazione di Carothers ($r = 1$):
$$150 = \frac{1}{1 - p} \implies 1 - p = \frac{1}{150} = 0.00667 \implies p = 0.9933 \quad (99.33\%)$$
</details>

---

### Esercizio 7 — Capacità Specifica Teorica di un Elettrodo Li-Ion
Calcolare la capacità specifica teorica (in $\text{mAh g}^{-1}$) del catodo $\text{LiFePO}_4$ ($MM = 157.76\text{ g mol}^{-1}$) per l'estrazione completa di $1\text{ mol}$ di $\text{Li}^+$ ($F = 96485\text{ C mol}^{-1} = 26801\text{ mAh mol}^{-1}$).

<details>
<summary>Mostra soluzione passo-passo</summary>

Reazione: $\text{LiFePO}_4 \to \text{FePO}_4 + \text{Li}^+ + e^-$ ($n = 1$).
$$C_{\text{teor}} = \frac{n F}{3.6 \cdot MM} = \frac{1 \times 26801\text{ mAh mol}^{-1}}{157.76\text{ g mol}^{-1}} = 169.9\text{ mAh g}^{-1} \approx 170\text{ mAh g}^{-1}$$
</details>

---

### Esercizio 8 — Semiconduttori e Lunghezza d'Onda di Assorbimento
Il carburo di silicio (SiC) ha un band gap $E_g = 3.0\text{ eV}$, mentre il silicio ha $E_g = 1.12\text{ eV}$. Calcolare la lunghezza d'onda massima $\lambda_{\max}$ di un fotone capace di promuovere un elettrone dalla banda di valenza alla banda di conduzione in entrambi i materiali ($hc = 1240\text{ eV}\cdot\text{nm}$).

<details>
<summary>Mostra soluzione passo-passo</summary>

Dalla relazione $E_g = \frac{hc}{\lambda_{\max}}$:
- **SiC**: $\lambda_{\max} = \dfrac{1240}{3.0} = 413\text{ nm}$ (violetto/UV vicino — trasparente al visibile).
- **Si**: $\lambda_{\max} = \dfrac{1240}{1.12} = 1107\text{ nm}$ (vicino infrarosso — assorbe tutto lo spettro visibile, quindi appare grigio-nero metallico ed è eccellente per il fotovoltaico).
</details>

---

### Esercizio 9 — Regola del 5 di Lipinski e Progettazione Farmaceutica
Valutare rispetto alla Regola del 5 di Lipinski due candidati farmaci:
- **Composto A**: $MW = 385\text{ Da}$, $\text{cLogP} = 3.2$, $\text{HBD} = 2$, $\text{HBA} = 5$.
- **Composto B**: $MW = 640\text{ Da}$, $\text{cLogP} = 6.1$, $\text{HBD} = 6$, $\text{HBA} = 11$.

Quale ha miglior profilo di biodisponibilità orale e quali strategie di Chimica Farmaceutica suggeriresti per migliorare B?

<details>
<summary>Mostra soluzione passo-passo</summary>

- **Composto A**: 0 violazioni ($MW \le 500$, $\text{cLogP} \le 5$, $\text{HBD} \le 5$, $\text{HBA} \le 10$) $\implies$ **ottimo profilo drug-like orale**.
- **Composto B**: **4 violazioni su 4** $\implies$ altissimo rischio di scarso assorbimento orale e scarsa solubilità acquosa.
- **Strategie di ottimizzazione per B**: semplificazione molecolare (rimuovere porzioni non farmacoforiche per ridurre $MW$), ridurre lipofilia sostituendo anelli fenilici con eterocicli azotati o gruppi polari moderati, mascherare HBD tramite N-metilazione o legame H intramolecolare, oppure valutare formulazioni parenterali / profarmaci.
</details>

---

### Esercizio 10 — Farmacocinetica ADME: Biodisponibilità e Dose di Mantenimento
Un farmaco viene somministrato per via endovenosa ($100\text{ mg}$) dando $\text{AUC}_{\text{iv}} = 50\text{ mg}\cdot\text{h/L}$, e per via orale ($250\text{ mg}$) dando $\text{AUC}_{\text{orale}} = 75\text{ mg}\cdot\text{h/L}$.
1. Calcolare la biodisponibilità orale $F$.
2. Calcolare la clearance totale $CL$.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Biodisponibilità orale:
$$F = \frac{\text{AUC}_{\text{orale}} \cdot \text{Dose}_{\text{iv}}}{\text{AUC}_{\text{iv}} \cdot \text{Dose}_{\text{orale}}} = \frac{75 \times 100}{50 \times 250} = \frac{7500}{12500} = 0.60 \quad (60\%)$$
2. Clearance totale (dalla dose EV dove $F = 1$):
$$CL = \frac{\text{Dose}_{\text{iv}}}{\text{AUC}_{\text{iv}}} = \frac{100\text{ mg}}{50\text{ mg}\cdot\text{h/L}} = 2.0\text{ L/h}$$
</details>

---

### Esercizio 11 — Farmacodinamica: Occupazione Recettoriale e Cheng-Prusoff
Un recettore viene esposto a un agonista con $K_d = 10\text{ nM}$.
1. Calcolare l'occupazione frazionaria $\theta$ a $[L] = 40\text{ nM}$.
2. Un antagonista competitivo ha $IC_{50} = 150\text{ nM}$ quando saggiato in presenza di $[L] = 40\text{ nM}$ dell'agonista. Calcolare $K_i$ dell'antagonista.

<details>
<summary>Mostra soluzione passo-passo</summary>

1. Equazione di Clark:
$$\theta = \frac{[L]}{K_d + [L]} = \frac{40}{10 + 40} = 0.80 \quad (80\%)$$
2. Equazione di Cheng-Prusoff:
$$K_i = \frac{IC_{50}}{1 + [L]/K_d} = \frac{150\text{ nM}}{1 + 40/10} = \frac{150}{5} = 30\text{ nM}$$
</details>

---

### Esercizio 12 — Reattoristica: Confronto CSTR vs PFR (2° Ordine)
Per una reazione del 2° ordine $\text{A} \to \text{P}$ ($-r_A = k C_A^2$) con $k = 0.50\text{ L mol}^{-1}\text{ min}^{-1}$, $C_{A,0} = 2.0\text{ mol L}^{-1}$ e portata $v_0 = 5.0\text{ L min}^{-1}$, calcolare il volume di un CSTR e di un PFR per ottenere una conversione $X = 0.80$.

<details>
<summary>Mostra soluzione passo-passo</summary>

Poiché $C_A = C_{A,0}(1 - X)$ e $F_{A,0} = v_0 C_{A,0} = 10.0\text{ mol min}^{-1}$:
1. **CSTR**:
$$V_{\text{CSTR}} = \frac{F_{A,0} X}{k C_{A,0}^2 (1 - X)^2} = \frac{v_0 X}{k C_{A,0} (1 - X)^2} = \frac{5.0 \times 0.80}{0.50 \times 2.0 \times (0.20)^2} = \frac{4.0}{0.040} = 100\text{ L}$$
2. **PFR**:
$$V_{\text{PFR}} = \frac{v_0}{k C_{A,0}} \int_0^X \frac{dX'}{(1 - X')^2} = \frac{v_0}{k C_{A,0}} \left(\frac{X}{1 - X}\right) = \frac{5.0}{0.50 \times 2.0}\left(\frac{0.80}{0.20}\right) = 5.0 \times 4.0 = 20\text{ L}$$
Per il 2° ordine all'$80\%$ di conversione, il CSTR è ben **5 volte più grande** del PFR!
</details>

---

### Esercizio 13 — Bilancio Energetico di un Reattore Adiabatico
Una reazione esotermica ($\Delta_r H = -80\text{ kJ mol}^{-1}$) avviene in un reattore adiabatico con alimentazione $F_{A,0} = 2.0\text{ mol s}^{-1}$ a $T_0 = 300\text{ K}$. La capacità termica complessiva del flusso è $\dot{m} C_p = 4.0\text{ kJ s}^{-1}\text{ K}^{-1}$. Calcolare la temperatura di uscita per una conversione $X = 0.75$.

<details>
<summary>Mostra soluzione passo-passo</summary>

Dal bilancio energetico adiabatico:
$$T = T_0 + \frac{(-\Delta_r H) F_{A,0} X}{\dot{m} C_p} = 300 + \frac{(80)(2.0)(0.75)}{4.0} = 300 + \frac{120}{4.0} = 330\text{ K}$$
(Aumento adiabatico di temperatura $\Delta T = +30\text{ K}$.)
</details>

---

### Esercizio 14 — Distillazione Binaria (Equazione di Fenske)
Una miscela benzene/toluene con volatilità relativa media $\alpha = 2.40$ deve essere separata ottenendo un distillato con $x_D = 0.98$ e un residuo di coda con $x_B = 0.02$. Calcolare il numero minimo di stadi teorici $N_{\min}$ a riflusso totale.

<details>
<summary>Mostra soluzione passo-passo</summary>

Dall'equazione di Fenske:
$$N_{\min} = \frac{\ln\left[\dfrac{0.98 / 0.02}{0.02 / 0.98}\right]}{\ln(2.40)} = \frac{\ln(49 \times 49)}{\ln(2.40)} = \frac{\ln(2401)}{0.8755} = \frac{7.7836}{0.8755} = 8.89 \approx 9\text{ stadi teorici}$$
(Incluso il ribollitore parziale.)
</details>

---

### Esercizio 15 — Green Chemistry: Economia Atomica ed E-Factor
Confrontare la sintesi dell'ossido di etilene ($\text{C}_2\text{H}_4\text{O}$, $MM = 44.05\text{ g mol}^{-1}$) via ossidazione catalitica diretta ($\text{C}_2\text{H}_4 + \frac{1}{2}\text{O}_2 \xrightarrow{\text{Ag}} \text{C}_2\text{H}_4\text{O}$) rispetto alla vecchia via cloridrina (che impiega $\text{Cl}_2$ e $\text{Ca(OH)}_2$ generando $\text{CaCl}_2$ e $\text{H}_2\text{O}$ come sottoprodotti). Calcolare l'Economia Atomica della via catalitica e l'E-Factor di un processo farmaceutico che produce $50\text{ kg}$ di principio attivo generando $1850\text{ kg}$ di rifiuti (solventi + sali).

<details>
<summary>Mostra soluzione passo-passo</summary>

1. **Economia Atomica (ossidazione catalitica diretta)**:
$$MM(\text{C}_2\text{H}_4) = 28.05, \quad MM(\tfrac{1}{2}\text{O}_2) = 16.00 \implies \sum MM_{\text{reagenti}} = 44.05\text{ g mol}^{-1}$$
$$\text{AE} = \frac{44.05}{44.05} \times 100 = \mathbf{100\%}$$
(La vecchia via cloridrina aveva $\text{AE} \approx 25\%$, dimostrando il Principio 2 e il Principio 9 della Green Chemistry.)
2. **E-Factor del processo farmaceutico**:
$$E = \frac{1850\text{ kg}}{50\text{ kg}} = \mathbf{37.0}$$
(E $\text{PMI} = E + 1 = 38.0$, tipico della chimica farmaceutica fine.)
</details>
