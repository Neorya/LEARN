# 📝 Esame ed Esercizi Svolti — Corso 03 (Meccanica Quantistica e Meccanica Statistica)

> **15 problemi d'esame universitario** con soluzioni dettagliate passo-passo. Prova a risolverli autonomamente prima di aprire `<details>`.

---

### Esercizio 1 — Buca di Potenziale Infinita e Sovrapposizione di Stati
Una particella di massa $m$ in una buca infinita $[0, L]$ è preparata al tempo $t=0$ nello stato $\psi(x,0) = A\left(3\phi_1(x) + 4i\phi_2(x)\right)$. Determinare: (a) la costante di normalizzazione $A$; (b) la probabilità di misurare $E_1$ ed $E_2$; (c) il valore di aspettazione $\langle \hat{H} \rangle$; (d) l'evoluzione temporale $\psi(x,t)$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Normalizzazione** (usando l'ortonormalità $\langle \phi_n | \phi_m \rangle = \delta_{nm}$):
   $$1 = |A|^2(|3|^2 + |4i|^2) = |A|^2(9 + 16) = 25|A|^2 \implies A = \frac{1}{5}$$
2. **Probabilità**: $P(E_1) = \left|\frac{3}{5}\right|^2 = \frac{9}{25} = 36\%$, $\; P(E_2) = \left|\frac{4i}{5}\right|^2 = \frac{16}{25} = 64\%$.
3. **Energia media** ($E_n = n^2 E_1$, quindi $E_2 = 4E_1$):
   $$\langle \hat{H} \rangle = \frac{9}{25}E_1 + \frac{16}{25}(4E_1) = \frac{73}{25}E_1 = 2.92\,\frac{\hbar^2\pi^2}{2mL^2}$$
4. **Evoluzione temporale**:
   $$\psi(x,t) = \frac{3}{5}\phi_1(x)e^{-iE_1 t/\hbar} + \frac{4i}{5}\phi_2(x)e^{-4iE_1 t/\hbar}$$

</details>

---

### Esercizio 2 — Effetto Tunnel attraverso una Barriera Rettangolare
Un elettrone di energia $E = 2.0\,\text{eV}$ incide su una barriera rettangolare alta $V_0 = 5.0\,\text{eV}$ e spessa $a = 0.50\,\text{nm}$. Stimare il coefficiente di trasmissione $T$ nell'approssimazione di barriera spessa ($\kappa a \gg 1$).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Calcoliamo $\kappa = \frac{\sqrt{2m_e(V_0 - E)}}{\hbar}$ con $V_0 - E = 3.0\,\text{eV} = 4.806 \times 10^{-19}\,\text{J}$:
   $$\kappa = \frac{\sqrt{2(9.11\times 10^{-31})(4.806\times 10^{-19})}}{1.055\times 10^{-34}} \approx 8.87 \times 10^9\,\text{m}^{-1}$$
2. Esponente: $2\kappa a = 2(8.87\times 10^9)(0.50\times 10^{-9}) = 8.87$ ($\kappa a \approx 4.44 \gg 1$, approssimazione valida).
3. Prefattore: $\frac{16E(V_0 - E)}{V_0^2} = \frac{16(2)(3)}{25} = 3.84$.
4. Trasmissione:
   $$T \approx 3.84\,e^{-8.87} \approx 3.84 \times 1.40 \times 10^{-4} \approx 5.4 \times 10^{-4} \;(0.054\%)$$

</details>

---

### Esercizio 3 — Oscillatore Armonico: Indeterminazione nello Stato $|n\rangle$
Usando gli operatori di scala $a, a^\dagger$, calcolare $\langle \hat{x}^2 \rangle_n$, $\langle \hat{p}^2 \rangle_n$ e il prodotto di indeterminazione $\Delta x \cdot \Delta p$ per l'$n$-esimo autostato $|n\rangle$ dell'oscillatore armonico.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Esprimiamo $\hat{x}$ e $\hat{p}$ in termini di $a, a^\dagger$:
   $$\hat{x} = \sqrt{\frac{\hbar}{2m\omega}}(a + a^\dagger), \qquad \hat{p} = i\sqrt{\frac{m\omega\hbar}{2}}(a^\dagger - a)$$
2. Per simmetria $\langle n|\hat{x}|n\rangle = \langle n|\hat{p}|n\rangle = 0$.
3. Calcoliamo $\langle n|\hat{x}^2|n\rangle$ (solo i termini diagonali $aa^\dagger$ e $a^\dagger a$ sopravvivono):
   $$\langle n|(a+a^\dagger)^2|n\rangle = \langle n|a a^\dagger + a^\dagger a|n\rangle = (n+1) + n = 2n+1 \implies \Delta x = \sqrt{\frac{\hbar}{2m\omega}(2n+1)}$$
4. Analogamente $\langle n|-(a^\dagger - a)^2|n\rangle = \langle n|a a^\dagger + a^\dagger a|n\rangle = 2n+1 \implies \Delta p = \sqrt{\frac{m\omega\hbar}{2}(2n+1)}$.
5. Prodotto:
   $$\Delta x \cdot \Delta p = \hbar\left(n + \frac{1}{2}\right) \ge \frac{\hbar}{2}$$
   Lo stato fondamentale ($n=0$) satura esattamente il limite di Heisenberg!

</details>

---

### Esercizio 4 — Formalismo di Dirac e Spin $1/2$
Un elettrone si trova nell'autostato $|\uparrow_z\rangle = \binom{1}{0}$ di $\hat{S}_z$. Viene effettuata una misura di $\hat{S}_x = \frac{\hbar}{2}\sigma_x$. Trovare i possibili esiti, le rispettive probabilità e il valore di aspettazione $\langle \hat{S}_x \rangle$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Autovalori di $\hat{S}_x$: $\pm\frac{\hbar}{2}$, con autostati normalizzati $|\pm_x\rangle = \frac{1}{\sqrt{2}}\binom{1}{\pm 1}$.
2. Probabilità (Regola di Born):
   $$P\left(+\frac{\hbar}{2}\right) = |\langle +_x | \uparrow_z \rangle|^2 = \left|\frac{1}{\sqrt{2}}(1)\right|^2 = \frac{1}{2}, \qquad P\left(-\frac{\hbar}{2}\right) = \frac{1}{2}$$
3. Valore di aspettazione: $\langle \hat{S}_x \rangle = \frac{1}{2}\left(+\frac{\hbar}{2}\right) + \frac{1}{2}\left(-\frac{\hbar}{2}\right) = 0$.

</details>

---

### Esercizio 5 — Precessione di Larmor dello Spin in Campo Magnetico
Un elettrone con spin iniziale lungo $+x$, $|\psi(0)\rangle = |+_x\rangle$, è immerso in un campo magnetico uniforme $\mathbf{B} = B_0 \hat{\mathbf{z}}$ con Hamiltoniana $\hat{H} = \omega_L \hat{S}_z$. Trovare $|\psi(t)\rangle$ e la probabilità $P(+_x, t)$ di ritrovarlo lungo $+x$ al tempo $t$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Scriviamo $|\psi(0)\rangle$ nella base degli autostati di $\hat{H}$ ($\hat{S}_z$): $|\psi(0)\rangle = \frac{1}{\sqrt{2}}(|\uparrow\rangle + |\downarrow\rangle)$, con energie $E_\uparrow = +\frac{\hbar\omega_L}{2}$ e $E_\downarrow = -\frac{\hbar\omega_L}{2}$.
2. Evoluzione unitaria:
   $$|\psi(t)\rangle = \frac{1}{\sqrt{2}}\left(e^{-i\omega_L t/2}|\uparrow\rangle + e^{+i\omega_L t/2}|\downarrow\rangle\right)$$
3. Ampiezza di probabilità su $|+_x\rangle$:
   $$\langle +_x | \psi(t) \rangle = \frac{1}{2}\left(e^{-i\omega_L t/2} + e^{+i\omega_L t/2}\right) = \cos\left(\frac{\omega_L t}{2}\right)$$
4. Probabilità: $P(+_x, t) = \cos^2\left(\frac{\omega_L t}{2}\right)$ (oscilla con periodo $T = 2\pi/\omega_L$).

</details>

---

### Esercizio 6 — Atomo di Idrogeno: Raggio Medio dello Stato Fondamentale $1s$
Data la funzione d'onda dello stato fondamentale dell'idrogeno $\psi_{100}(r) = \frac{1}{\sqrt{\pi a_0^3}}e^{-r/a_0}$, calcolare il raggio più probabile $r_{\max}$ e il valore medio $\langle r \rangle$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Densità di probabilità radiale: $P(r) = 4\pi r^2 |\psi_{100}(r)|^2 = \frac{4}{a_0^3} r^2 e^{-2r/a_0}$.
2. **Raggio più probabile** ($\frac{dP}{dr} = 0$):
   $$\frac{d}{dr}(r^2 e^{-2r/a_0}) = \left(2r - \frac{2r^2}{a_0}\right)e^{-2r/a_0} = 0 \implies r_{\max} = a_0$$
3. **Valore medio** (usando $\int_0^\infty x^n e^{-\alpha x}dx = n!/\alpha^{n+1}$):
   $$\langle r \rangle = \int_0^\infty r P(r)\,dr = \frac{4}{a_0^3}\int_0^\infty r^3 e^{-2r/a_0}\,dr = \frac{4}{a_0^3}\cdot \frac{3!}{(2/a_0)^4} = \frac{4 \cdot 6}{16}a_0 = \frac{3}{2}a_0$$

</details>

---

### Esercizio 7 — Teoria delle Perturbazioni al 1° Ordine (Oscillatore Anarmonico)
Un oscillatore armonico 1D è perturbato dal potenziale quartico $\hat{V} = \lambda \hat{x}^4$. Calcolare la correzione all'energia dello stato fondamentale $E_0^{(1)}$ al primo ordine.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Scriviamo $\hat{x} = x_0(a + a^\dagger)$ con $x_0 = \sqrt{\frac{\hbar}{2m\omega}}$. Allora $E_0^{(1)} = \lambda x_0^4 \langle 0 | (a + a^\dagger)^4 | 0 \rangle$.
2. Applicando $(a + a^\dagger)^2 |0\rangle = (a + a^\dagger)|1\rangle = |0\rangle + \sqrt{2}|2\rangle$.
3. Poiché $(a+a^\dagger)^2$ è hermitiano:
   $$\langle 0|(a+a^\dagger)^4|0\rangle = \|(a+a^\dagger)^2|0\rangle\|^2 = 1^2 + (\sqrt{2})^2 = 3$$
4. Quindi:
   $$E_0^{(1)} = 3\lambda \left(\frac{\hbar}{2m\omega}\right)^2 = \frac{3\lambda\hbar^2}{4m^2\omega^2}$$

</details>

---

### Esercizio 8 — Perturbazione Degenere (Sistema a Due Livelli)
Un sistema con due stati degeneri di energia $E_0$ è soggetto alla perturbazione $V = \begin{pmatrix} 0 & \Delta \\ \Delta & 0 \end{pmatrix}$ ($\Delta \in \mathbb{R}$). Trovare le energie perturbate e gli autostati esatti.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Diagonalizziamo $V$: $\det(V - \varepsilon I) = \varepsilon^2 - \Delta^2 = 0 \implies \varepsilon_\pm = \pm \Delta$.
2. Le nuove energie sono $E_\pm = E_0 \pm \Delta$ (la degenerazione viene rimossa di una separazione $2\Delta$).
3. Autostati corrispondenti: $|\psi_\pm\rangle = \frac{1}{\sqrt{2}}(|1\rangle \pm |2\rangle)$.

</details>

---

### Esercizio 9 — Particelle Identiche in una Buca Infinita
Tre elettroni non interagenti sono confinati in una buca di potenziale infinita 1D di larghezza $L$. Calcolare l'energia totale dello stato fondamentale del sistema.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Gli elettroni sono fermioni di spin $1/2$: per il Principio di Esclusione di Pauli, ogni livello spaziale $E_n = n^2 E_1$ può ospitare al massimo **2 elettroni** (uno con spin $\uparrow$ e uno con spin $\downarrow$).
2. Pertanto, 2 elettroni occupano il livello $n=1$ e il 3° elettrone deve occupare il livello $n=2$.
3. Energia totale fondamentale:
   $$E_{\text{tot}} = 2E_1 + 1E_2 = 2E_1 + 4E_1 = 6E_1 = \frac{3\hbar^2\pi^2}{mL^2}$$

</details>

---

### Esercizio 10 — Entanglement e Verifica di Non-Separabilità
Dimostrare che lo stato di Bell $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$ non è separabile.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Supponiamo per assurdo che esistano $|\psi_A\rangle = a|0\rangle + b|1\rangle$ e $|\psi_B\rangle = c|0\rangle + d|1\rangle$ tali che $|\psi_A\rangle \otimes |\psi_B\rangle = |\Phi^+\rangle$:
$$ac|00\rangle + ad|01\rangle + bc|10\rangle + bd|11\rangle = \frac{1}{\sqrt{2}}|00\rangle + \frac{1}{\sqrt{2}}|11\rangle$$
Confrontando i coefficienti: $ac = 1/\sqrt{2}$, $bd = 1/\sqrt{2}$, ma $ad = 0$ e $bc = 0$. Moltiplicando le prime due si ottiene $(ac)(bd) = 1/2$, mentre dalle ultime due $(ad)(bc) = 0$: contraddizione! Lo stato è entangled.

</details>

---

### Esercizio 11 — Entropia di Boltzmann di un Solido Paramagnetico (Sistema a 2 Livelli)
Un sistema isolato consiste di $N$ spin $1/2$ indipendenti in campo magnetico, ciascuno con energia $-\epsilon$ (su) o $+\epsilon$ (giù). Siano $N_+$ gli spin nello stato eccitato ($+\epsilon$). Calcolare l'entropia $S(E)$ e dimostrare che può esistere una **temperatura assoluta negativa** per $N_+ > N/2$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Numero di microstati: $\Omega = \binom{N}{N_+} = \frac{N!}{N_+!(N-N_+)!}$.
2. Con Stirling ($\ln n! \approx n\ln n - n$), posto $x = N_+/N$:
   $$S = k_B \ln\Omega \approx -N k_B [x\ln x + (1-x)\ln(1-x)]$$
3. Poiché l'energia è $E = (2N_+ - N)\epsilon = N\epsilon(2x - 1)$, abbiamo $dE = 2N\epsilon\,dx$:
   $$\frac{1}{T} = \frac{\partial S}{\partial E} = \frac{1}{2N\epsilon}\frac{\partial S}{\partial x} = \frac{k_B}{2\epsilon}\ln\left(\frac{1-x}{x}\right)$$
4. Per inversione di popolazione ($x > 1/2$, ossia $N_+ > N/2$), $\frac{1-x}{x} < 1 \implies \ln\left(\frac{1-x}{x}\right) < 0 \implies T < 0$ (stati più "caldi" di $T = +\infty$!).

</details>

---

### Esercizio 12 — Ensemble Canonico: Funzione di Partizione di un Sistema a Due Livelli
Un sistema ha due livelli energetici $0$ ed $\varepsilon$ (non degeneri) a temperatura $T$. Calcolare la funzione di partizione $Z$, l'energia media $U$ e il calore specifico $C_V$ (Anomalia di Schottky).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Funzione di partizione: $Z = 1 + e^{-\beta\varepsilon}$.
2. Energia media:
   $$U = -\frac{\partial \ln Z}{\partial \beta} = \frac{\varepsilon e^{-\beta\varepsilon}}{1 + e^{-\beta\varepsilon}} = \frac{\varepsilon}{e^{\beta\varepsilon} + 1}$$
3. Calore specifico ($C_V = \frac{\partial U}{\partial T} = -k_B\beta^2\frac{\partial U}{\partial \beta}$):
   $$C_V = k_B (\beta\varepsilon)^2 \frac{e^{\beta\varepsilon}}{(e^{\beta\varepsilon} + 1)^2}$$
   Si annulla sia per $T \to 0$ che per $T \to \infty$, presentando un picco (anomalia di Schottky) intorno a $k_B T \approx 0.42\,\varepsilon$.

</details>

---

### Esercizio 13 — Oscillatore Armonico Quantistico nell'Ensemble Canonico
Calcolare $Z(T)$ e l'energia media $U(T)$ di un oscillatore armonico quantistico ($E_n = \hbar\omega(n + 1/2)$) a temperatura $T$, e verificarne i limiti $T \to 0$ e $k_B T \gg \hbar\omega$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Serie geometrica:
   $$Z = \sum_{n=0}^\infty e^{-\beta\hbar\omega(n+1/2)} = \frac{e^{-\beta\hbar\omega/2}}{1 - e^{-\beta\hbar\omega}} = \frac{1}{2\sinh(\beta\hbar\omega/2)}$$
2. Energia media:
   $$U = -\frac{\partial \ln Z}{\partial \beta} = \frac{1}{2}\hbar\omega + \frac{\hbar\omega}{e^{\beta\hbar\omega} - 1}$$
3. Limiti:
   - $T \to 0$ ($\beta\hbar\omega \to \infty$): $U \to \frac{1}{2}\hbar\omega$ (energia di punto zero).
   - $k_B T \gg \hbar\omega$ ($e^x - 1 \approx x$): $U \to k_B T$ (Teorema di Equipartizione classico!).

</details>

---

### Esercizio 14 — Gas di Fermi: Energia e Temperatura di Fermi del Rame
Il rame ha densità di elettroni di conduzione $n = 8.47 \times 10^{28}\,\text{m}^{-3}$. Calcolare l'Energia di Fermi $E_F$ (in eV) e la Temperatura di Fermi $T_F$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Formula dell'energia di Fermi:
   $$E_F = \frac{\hbar^2}{2m_e}(3\pi^2 n)^{2/3}$$
2. Calcolo numerico: $(3\pi^2 \times 8.47\times 10^{28})^{2/3} = (2.508 \times 10^{30})^{2/3} \approx 1.845 \times 10^{20}\,\text{m}^{-2}$.
   $$E_F = \frac{(1.055\times 10^{-34})^2}{2(9.11\times 10^{-31})}(1.845\times 10^{20}) \approx 1.127 \times 10^{-18}\,\text{J} \approx 7.04\,\text{eV}$$
3. Temperatura di Fermi:
   $$T_F = \frac{E_F}{k_B} = \frac{1.127\times 10^{-18}}{1.381\times 10^{-23}} \approx 81\,600\,\text{K}$$

</details>

---

### Esercizio 15 — Condensazione di Bose-Einstein (Frazione Condensata)
Un gas di bosoni ideali si trova alla temperatura $T = 0.25\,T_c$. Quale frazione delle particelle occupa lo stato fondamentale? Se si raddoppia la densità numerica $n = N/V$, come varia $T_c$?

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Frazione condensata:
   $$\frac{N_0}{N} = 1 - \left(\frac{T}{T_c}\right)^{3/2} = 1 - (0.25)^{3/2} = 1 - \frac{1}{8} = \frac{7}{8} = 87.5\%$$
2. Poiché $T_c \propto n^{2/3}$, raddoppiando la densità ($n' = 2n$):
   $$T'_c = 2^{2/3} T_c \approx 1.587\,T_c$$

</details>
