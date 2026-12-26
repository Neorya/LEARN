# 📝 Esame ed Esercizi Svolti — Corso 01 (Matematica per la Fisica e Fisica Classica)

> **15 problemi d'esame universitario** con derivazioni e soluzioni passo-passo. Prova a risolvere ciascun esercizio prima di aprire il blocco `<details>`.

---

### Esercizio 1 — Teorema di Stokes e Rotore
Dato il campo vettoriale $\mathbf{F}(x,y,z) = (-y, x, z^2)$, verificare il Teorema di Stokes sulla calotta emisferica $S: x^2 + y^2 + z^2 = R^2$ con $z \ge 0$ (normale uscente).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Calcolo del rotore**:
   $$\nabla \times \mathbf{F} = \left(0, 0, \frac{\partial x}{\partial x} - \frac{\partial (-y)}{\partial y}\right) = (0, 0, 2) = 2\hat{\mathbf{k}}$$
2. **Integrale di superficie** (flusso di $2\hat{\mathbf{k}}$ attraverso l'emisfera, in coordinate sferiche $d\mathbf{S} = R^2\sin\theta\,d\theta\,d\varphi\,\hat{\mathbf{u}}_r$ e $\hat{\mathbf{k}}\cdot\hat{\mathbf{u}}_r = \cos\theta$):
   $$\iint_S (\nabla \times \mathbf{F})\cdot d\mathbf{S} = \int_0^{2\pi} d\varphi \int_0^{\pi/2} 2\cos\theta \cdot R^2\sin\theta\,d\theta = 2\pi R^2 \left[\sin^2\theta\right]_0^{\pi/2} = 2\pi R^2$$
3. **Integrale di linea** sul bordo $\partial S$ (circonferenza $x=R\cos t, y=R\sin t, z=0$, $t\in[0,2\pi]$):
   $$d\mathbf{l} = (-R\sin t, R\cos t, 0)\,dt, \qquad \mathbf{F}\cdot d\mathbf{l} = (-R\sin t)(-R\sin t) + (R\cos t)(R\cos t) = R^2\,dt$$
   $$\oint_{\partial S} \mathbf{F}\cdot d\mathbf{l} = \int_0^{2\pi} R^2\,dt = 2\pi R^2$$
I due integrali coincidono: Teorema di Stokes verificato.

</details>

---

### Esercizio 2 — Trasformata di Fourier di un Impulso Esponenziale
Calcolare la trasformata di Fourier $\hat{f}(\omega)$ della funzione $f(t) = e^{-\alpha |t|}$ con $\alpha > 0$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Spezziamo l'integrale su $(-\infty, 0)$ e $(0, +\infty)$:
$$\hat{f}(\omega) = \int_{-\infty}^0 e^{(\alpha - i\omega)t}\,dt + \int_0^{+\infty} e^{-(\alpha + i\omega)t}\,dt$$
Valutando i due integrali impropri (convergenti poiché $\alpha > 0$):
$$\hat{f}(\omega) = \frac{1}{\alpha - i\omega} + \frac{1}{\alpha + i\omega} = \frac{(\alpha + i\omega) + (\alpha - i\omega)}{\alpha^2 + \omega^2} = \frac{2\alpha}{\alpha^2 + \omega^2}$$
Si ottiene una curva **Lorentziana** (fondamentale per la larghezza spettrale di righe di emissione atomica).

</details>

---

### Esercizio 3 — Algebra Tensoriale in Notazione Indiciale
Dimostrare usando il simbolo di Levi-Civita $\varepsilon_{ijk}$ l'identità del doppio prodotto vettoriale: $\mathbf{a} \times (\mathbf{b} \times \mathbf{c}) = \mathbf{b}(\mathbf{a}\cdot\mathbf{c}) - \mathbf{c}(\mathbf{a}\cdot\mathbf{b})$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Scriviamo la componente $i$-esima:
$$[\mathbf{a} \times (\mathbf{b} \times \mathbf{c})]_i = \varepsilon_{ijk} a_j (\mathbf{b} \times \mathbf{c})_k = \varepsilon_{ijk} a_j \varepsilon_{klm} b_l c_m = \varepsilon_{kij}\varepsilon_{klm} a_j b_l c_m$$
dove abbiamo usato la simmetria ciclica $\varepsilon_{ijk} = \varepsilon_{kij}$. Applicando l'identità di contrazione $\varepsilon_{kij}\varepsilon_{klm} = \delta_{il}\delta_{jm} - \delta_{im}\delta_{jl}$:
$$[\mathbf{a} \times (\mathbf{b} \times \mathbf{c})]_i = (\delta_{il}\delta_{jm} - \delta_{im}\delta_{jl}) a_j b_l c_m = b_i (a_j c_j) - c_i (a_j b_j) = [\mathbf{b}(\mathbf{a}\cdot\mathbf{c}) - \mathbf{c}(\mathbf{a}\cdot\mathbf{b})]_i$$

</details>

---

### Esercizio 4 — Forza di Coriolis su un Corpo in Caduta Libera
Un sasso viene lasciato cadere da fermo da una torre alta $h = 100\,\text{m}$ all'equatore ($\lambda = 0$, $\omega_T = 7.29 \times 10^{-5}\,\text{rad/s}$). Calcolare lo spostamento laterale (e la direzione) dovuto alla forza di Coriolis.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Scegliamo assi locali all'equatore: $\hat{\mathbf{x}}$ verso Est, $\hat{\mathbf{y}}$ verso Nord, $\hat{\mathbf{z}}$ verso l'alto. All'equatore $\boldsymbol{\omega} = \omega_T \hat{\mathbf{y}}$.
2. In prima approssimazione la velocità verticale è $\mathbf{v}'(t) \approx -gt\hat{\mathbf{z}}$.
3. Accelerazione di Coriolis:
   $$\mathbf{a}_c = -2\boldsymbol{\omega} \times \mathbf{v}' = -2(\omega_T \hat{\mathbf{y}}) \times (-gt\hat{\mathbf{z}}) = +2\omega_T g t\,\hat{\mathbf{x}} \quad (\text{verso Est!})$$
4. Integrando due volte da $t=0$ ($x(0)=0, \dot{x}(0)=0$):
   $$x(t) = \frac{1}{3}\omega_T g t^3$$
5. Il tempo di caduta è $t_f = \sqrt{2h/g} \approx \sqrt{200/9.81} \approx 4.515\,\text{s}$. Quindi:
   $$x(t_f) = \frac{1}{3}(7.29\times 10^{-5})(9.81)(4.515)^3 \approx 0.022\,\text{m} = 2.2\,\text{cm verso Est}$$

</details>

---

### Esercizio 5 — Puro Rotolamento su Piano Inclinato
Un cilindro pieno omogeneo di massa $M$ e raggio $R$ rotola senza strisciare lungo un piano inclinato di angolo $\theta$. Calcolare l'accelerazione del centro di massa $a_{\text{CM}}$ e il coefficiente di attrito statico minimo $\mu_s$ necessario.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Equazioni cardinali ($I_{\text{CM}} = \frac{1}{2}MR^2$):
   - Traslazione lungo il piano: $Mg\sin\theta - f_s = Ma_{\text{CM}}$
   - Rotazione attorno al CM: $f_s R = I_{\text{CM}}\alpha = \frac{1}{2}MR^2 \alpha$
   - Vincolo di puro rotolamento: $a_{\text{CM}} = \alpha R \implies f_s = \frac{1}{2}Ma_{\text{CM}}$.
2. Sostituendo nella prima equazione:
   $$Mg\sin\theta = \frac{3}{2}Ma_{\text{CM}} \implies a_{\text{CM}} = \frac{2}{3}g\sin\theta$$
3. Forza di attrito statico richiesta: $f_s = \frac{1}{3}Mg\sin\theta \le \mu_s N = \mu_s Mg\cos\theta$:
   $$\mu_{s,\min} = \frac{1}{3}\tan\theta$$

</details>

---

### Esercizio 6 — Urto Pendolo Balistico (Conservazione $p$ ed $E$)
Un proiettile di massa $m = 10\,\text{g}$ colpisce orizzontalmente a velocità $v_0$ un blocco di legno di massa $M = 1.99\,\text{kg}$ appeso a un filo di lunghezza $L$, rimanendovi conficcato. Il blocco sale di un'altezza massima $h = 20\,\text{cm}$. Calcolare $v_0$ e la frazione di energia cinetica dissipata.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Fase 1 (urto completamente anelastico)**: si conserva $p$:
   $$mv_0 = (m+M)V \implies V = \frac{m}{m+M}v_0$$
2. **Fase 2 (salita del pendolo)**: si conserva l'energia meccanica:
   $$\frac{1}{2}(m+M)V^2 = (m+M)gh \implies V = \sqrt{2gh} = \sqrt{2(9.81)(0.20)} \approx 1.98\,\text{m/s}$$
3. Velocità del proiettile:
   $$v_0 = \frac{m+M}{m}V = \frac{2.00}{0.010}(1.98) = 396\,\text{m/s}$$
4. **Frazione di energia dissipata**:
   $$\frac{K_i - K_f}{K_i} = 1 - \frac{\frac{1}{2}(m+M)V^2}{\frac{1}{2}mv_0^2} = 1 - \frac{m}{m+M} = \frac{M}{m+M} = 0.995 \;(99.5\%)$$

</details>

---

### Esercizio 7 — Gravitazione e Trasferimento Orbitale (Velocità Orbitale)
Un satellite di massa $m$ percorre un'orbita circolare a quota $h = R_T$ sopra la superficie terrestre ($R_T = 6371\,\text{km}$, $g = GM_T/R_T^2 = 9.81\,\text{m/s}^2$). Calcolare la velocità orbitale e l'energia minima necessaria per farlo sfuggire dalla gravità terrestre da quell'orbita.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Il raggio dell'orbita è $r = R_T + h = 2R_T$.
2. Uguagliando forza centripeta e gravitazionale:
   $$\frac{mv^2}{r} = \frac{GM_T m}{r^2} \implies v = \sqrt{\frac{GM_T}{2R_T}} = \sqrt{\frac{gR_T}{2}} \approx \sqrt{\frac{9.81 \times 6.371 \times 10^6}{2}} \approx 5590\,\text{m/s}$$
3. Energia meccanica in orbita circolare: $E = -\frac{GM_T m}{2r} = -\frac{GM_T m}{4R_T} = -\frac{1}{4}mgR_T$.
4. Per sfuggire all'infinito serve $E_{\text{tot}} = 0$, quindi l'energia minima da fornire è:
   $$\Delta E = |E| = \frac{1}{4}mgR_T$$

</details>

---

### Esercizio 8 — Oscillatore Forzato e Risonanza
Un oscillatore di massa $m = 0.5\,\text{kg}$, costante elastica $k = 200\,\text{N/m}$ e coefficiente di smorzamento $b = 1\,\text{kg/s}$ è forzato da $F(t) = 10\cos(\omega t)\,\text{N}$. Calcolare la pulsazione propria $\omega_0$, il fattore di merito $Q$ e l'ampiezza stazionaria alla risonanza $\omega = \omega_0$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. $\omega_0 = \sqrt{k/m} = \sqrt{200/0.5} = 20\,\text{rad/s}$.
2. Parametro di smorzamento: $\gamma = \frac{b}{2m} = \frac{1}{1.0} = 1\,\text{s}^{-1}$.
3. Fattore di merito: $Q = \frac{\omega_0}{2\gamma} = \frac{20}{2} = 10$.
4. Ampiezza a $\omega = \omega_0$:
   $$A(\omega_0) = \frac{F_0/m}{2\gamma\omega_0} = \frac{10/0.5}{2(1)(20)} = \frac{20}{40} = 0.50\,\text{m}$$

</details>

---

### Esercizio 9 — Dinamica dei Fluidi (Tubo di Venturi)
Acqua ($\rho = 1000\,\text{kg/m}^3$) scorre in un condotto orizzontale che si restringe da diametro $D_1 = 10\,\text{cm}$ a $D_2 = 5\,\text{cm}$. La differenza di pressione misurata è $\Delta P = P_1 - P_2 = 15\,\text{kPa}$. Determinare la velocità $v_1$ e la portata volumetrica $Q$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Rapporto delle aree: $\frac{A_1}{A_2} = \left(\frac{D_1}{D_2}\right)^2 = 4 \implies v_2 = 4v_1$ (continuità).
2. Bernoulli su condotto orizzontale ($z_1 = z_2$):
   $$P_1 - P_2 = \frac{1}{2}\rho(v_2^2 - v_1^2) = \frac{1}{2}\rho(16v_1^2 - v_1^2) = \frac{15}{2}\rho v_1^2$$
3. Ricaviamo $v_1$:
   $$v_1 = \sqrt{\frac{2\Delta P}{15\rho}} = \sqrt{\frac{30000}{15000}} = \sqrt{2} \approx 1.414\,\text{m/s}$$
4. Portata: $Q = A_1 v_1 = \frac{\pi D_1^2}{4}v_1 = \frac{\pi (0.10)^2}{4}(1.414) \approx 0.0111\,\text{m}^3/\text{s} = 11.1\,\text{L/s}$.

</details>

---

### Esercizio 10 — Ciclo Termodinamico e Rendimento
$n = 1\,\text{mol}$ di gas ideale monoatomico ($C_V = \frac{3}{2}R$) compie un ciclo reversibile: (1→2) riscaldamento isocoro da $(P_0, V_0)$ a $(2P_0, V_0)$; (2→3) espansione isobara a $(2P_0, 2V_0)$; (3→4) raffreddamento isocoro a $(P_0, 2V_0)$; (4→1) compressione isobara a $(P_0, V_0)$. Calcolare il rendimento $\eta$ del ciclo.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Temperature nei 4 stati (posto $T_0 = P_0 V_0 / R$): $T_1 = T_0$, $T_2 = 2T_0$, $T_3 = 4T_0$, $T_4 = 2T_0$.
2. **Lavoro netto** (area del rettangolo nel piano $P$-$V$): $W_{\text{ciclo}} = (2P_0 - P_0)(2V_0 - V_0) = P_0 V_0 = RT_0$.
3. **Calore assorbito** ($Q > 0$ solo in 1→2 e 2→3):
   - $Q_{12} = C_V(T_2 - T_1) = \frac{3}{2}RT_0$
   - $Q_{23} = C_P(T_3 - T_2) = \frac{5}{2}R(2T_0) = 5RT_0$
   - $Q_{\text{ass}} = \frac{3}{2}RT_0 + 5RT_0 = \frac{13}{2}RT_0$.
4. **Rendimento**:
   $$\eta = \frac{W_{\text{ciclo}}}{Q_{\text{ass}}} = \frac{RT_0}{\frac{13}{2}RT_0} = \frac{2}{13} \approx 15.4\%$$

</details>

---

### Esercizio 11 — Relazione di Maxwell e Dipendenza di $U$ dal Volume
Dimostrare usando una Relazione di Maxwell l'equazione di stato energetica $\left(\frac{\partial U}{\partial V}\right)_T = T\left(\frac{\partial P}{\partial T}\right)_V - P$, e verificare che si annulla per un gas ideale.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Dall'identità fondamentale $dU = T\,dS - P\,dV$, dividiamo formalmente per $dV$ mantenendo $T$ costante:
   $$\left(\frac{\partial U}{\partial V}\right)_T = T\left(\frac{\partial S}{\partial V}\right)_T - P$$
2. Dalla 3ª Relazione di Maxwell (derivata da $dF = -S\,dT - P\,dV$):
   $$\left(\frac{\partial S}{\partial V}\right)_T = \left(\frac{\partial P}{\partial T}\right)_V$$
3. Sostituendo si ottiene la formula richiesta.
4. Per un gas ideale $P = nRT/V \implies \left(\frac{\partial P}{\partial T}\right)_V = \frac{nR}{V} = \frac{P}{T}$, quindi:
   $$\left(\frac{\partial U}{\partial V}\right)_T = T\left(\frac{P}{T}\right) - P = 0$$
   (cioè $U = U(T)$ dipende solo dalla temperatura).

</details>

---

### Esercizio 12 — Legge di Gauss per una Sfera Carica
Una sfera isolante di raggio $R$ possiede densità volumica di carica radiale $\rho(r) = \alpha r$ ($\alpha > 0$). Determinare il campo elettrico $\mathbf{E}(r)$ all'interno ($r < R$) e all'esterno ($r > R$).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Per simmetria sferica $\mathbf{E} = E(r)\hat{\mathbf{u}}_r$ e il flusso attraverso una sfera di raggio $r$ è $4\pi r^2 E(r) = Q_{\text{int}}(r)/\varepsilon_0$.
1. **Interno ($r < R$)**:
   $$Q_{\text{int}}(r) = \int_0^r (\alpha r')(4\pi r'^2\,dr') = 4\pi\alpha \frac{r^4}{4} = \pi\alpha r^4$$
   $$E(r) = \frac{\pi\alpha r^4}{4\pi\varepsilon_0 r^2} = \frac{\alpha r^2}{4\varepsilon_0}$$
2. **Esterno ($r > R$)**: la carica totale è $Q_{\text{tot}} = \pi\alpha R^4$, quindi:
   $$E(r) = \frac{\alpha R^4}{4\varepsilon_0 r^2}$$

</details>

---

### Esercizio 13 — Circuito RLC Serie in Corrente Alternata
Un circuito RLC serie ha $R = 10\,\Omega$, $L = 20\,\text{mH}$, $C = 50\,\mu\text{F}$, alimentato da $\mathcal{E}(t) = 100\cos(\omega t)\,\text{V}$. Trovare la frequenza di risonanza $f_0$, la corrente di picco a risonanza e lo sfasamento a $\omega = 2000\,\text{rad/s}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Pulsazione e frequenza di risonanza:
   $$\omega_0 = \frac{1}{\sqrt{LC}} = \frac{1}{\sqrt{20\times 10^{-3} \times 50\times 10^{-6}}} = \frac{1}{\sqrt{10^{-6}}} = 1000\,\text{rad/s}, \qquad f_0 = \frac{\omega_0}{2\pi} \approx 159.2\,\text{Hz}$$
2. A risonanza $|Z| = R = 10\,\Omega$, quindi $I_{\max} = \mathcal{E}_0 / R = 100/10 = 10\,\text{A}$.
3. A $\omega = 2000\,\text{rad/s}$: $X_L = \omega L = 40\,\Omega$, $X_C = \frac{1}{\omega C} = 10\,\Omega$.
   $$\tan\varphi = \frac{X_L - X_C}{R} = \frac{40 - 10}{10} = 3 \implies \varphi = \arctan(3) \approx 71.6^\circ \text{ (corrente in ritardo)}$$

</details>

---

### Esercizio 14 — Induzione di Faraday-Lenz e Corrente di Spostamento
Un campo magnetico uniforme $B(t) = B_0 e^{-t/\tau}$ è ortogonale a una spira circolare di raggio $a$ e resistenza $R$. Calcolare la corrente indotta $I(t)$ e la carica totale $Q$ che attraversa la spira per $t \in [0, \infty)$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Flusso magnetico: $\Phi_B(t) = \pi a^2 B_0 e^{-t/\tau}$.
2. Fem indotta (Faraday):
   $$\mathcal{E}(t) = -\frac{d\Phi_B}{dt} = \frac{\pi a^2 B_0}{\tau} e^{-t/\tau}$$
3. Corrente indotta: $I(t) = \frac{\mathcal{E}(t)}{R} = \frac{\pi a^2 B_0}{R\tau}e^{-t/\tau}$.
4. Carica totale:
   $$Q = \int_0^\infty I(t)\,dt = \frac{\pi a^2 B_0}{R\tau} \cdot \tau = \frac{\pi a^2 B_0}{R} = \frac{|\Delta \Phi_B|}{R}$$
   (legge di Felici: la carica indotta dipende solo dalla variazione totale di flusso, non da $\tau$).

</details>

---

### Esercizio 15 — Onde EM, Poynting e Doppia Fenditura di Young
Un laser a $\lambda = 600\,\text{nm}$ ha intensità media $I = 1.0\,\text{kW/m}^2$ e illumina una doppia fenditura con separazione $d = 0.20\,\text{mm}$ posta a $L = 2.0\,\text{m}$ da uno schermo. Calcolare: (a) l'ampiezza del campo elettrico $E_0$ del fascio; (b) la distanza tra due massimi adiacenti sullo schermo.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Ampiezza del campo elettrico** da $I = \frac{1}{2}c\varepsilon_0 E_0^2$:
   $$E_0 = \sqrt{\frac{2I}{c\varepsilon_0}} = \sqrt{\frac{2000}{(3\times 10^8)(8.854\times 10^{-12})}} \approx 868\,\text{V/m}$$
2. **Interfrangia di Young** (approssimazione piccoli angoli $\sin\theta \approx y/L$):
   $$\Delta y = \frac{\lambda L}{d} = \frac{(600\times 10^{-9}\,\text{m})(2.0\,\text{m})}{0.20\times 10^{-3}\,\text{m}} = 6.0\times 10^{-3}\,\text{m} = 6.0\,\text{mm}$$

</details>
