# 📝 Esame ed Esercizi Svolti — Corso 02 (Meccanica Analitica e Relatività Ristretta)

> **15 problemi d'esame universitario** con soluzioni dettagliate passo-passo. Prova a risolverli autonomamente prima di aprire `<details>`.

---

### Esercizio 1 — Macchina di Atwood con Carrucola Massiva (Eulero-Lagrange)
Due masse $m_1, m_2$ sono collegate da un filo inestensibile passante su una carrucola omogenea di massa $M$ e raggio $R$ ($I = \frac{1}{2}MR^2$) che ruota senza strisciamento. Scrivere la Lagrangiana e ricavare l'accelerazione $\ddot{x}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Scegliamo come unica coordinata generalizzata $x$ la quota di discesa di $m_1$ (quindi $m_2$ sale di $x$ e la carrucola ruota di $\theta = x/R$, $\dot{\theta} = \dot{x}/R$).
2. Energia cinetica e potenziale:
   $$T = \frac{1}{2}m_1\dot{x}^2 + \frac{1}{2}m_2\dot{x}^2 + \frac{1}{2}I\left(\frac{\dot{x}}{R}\right)^2 = \frac{1}{2}\left(m_1 + m_2 + \frac{M}{2}\right)\dot{x}^2$$
   $$U = -m_1 gx + m_2 gx = (m_2 - m_1)gx$$
3. Lagrangiana $L = T - U$. Equazione di Eulero-Lagrange $\frac{d}{dt}\frac{\partial L}{\partial \dot{x}} - \frac{\partial L}{\partial x} = 0$:
   $$\left(m_1 + m_2 + \frac{M}{2}\right)\ddot{x} + (m_2 - m_1)g = 0 \implies \ddot{x} = \frac{m_1 - m_2}{m_1 + m_2 + M/2}g$$

</details>

---

### Esercizio 2 — Particella su un Cono Verticale e Stabilità di Orbite Circolari
Una particella di massa $m$ scorre senza attrito sulla superficie interna di un cono verticale di semiapertura $\alpha$ ($z = r\cot\alpha$). Trovare la Lagrangiana in coordinate cilindriche $(r, \varphi)$, le costanti del moto e il raggio $r_0$ di un'orbita circolare stazionaria.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Poiché $z = r\cot\alpha$, $\dot{z} = \dot{r}\cot\alpha$, quindi $\dot{r}^2 + \dot{z}^2 = \dot{r}^2(1 + \cot^2\alpha) = \frac{\dot{r}^2}{\sin^2\alpha}$.
2. Lagrangiana:
   $$L = \frac{1}{2}m\left(\frac{\dot{r}^2}{\sin^2\alpha} + r^2\dot{\varphi}^2\right) - mgr\cot\alpha$$
3. $\varphi$ è ciclica $\implies$ si conserva il momento angolare $L_z = p_\varphi = mr^2\dot{\varphi} = \ell = \text{cost}$.
4. Equazione radiale di Eulero-Lagrange:
   $$\frac{m}{\sin^2\alpha}\ddot{r} - mr\dot{\varphi}^2 + mg\cot\alpha = 0 \implies \frac{m}{\sin^2\alpha}\ddot{r} = \frac{\ell^2}{mr^3} - mg\cot\alpha$$
5. Per un'orbita circolare ($\ddot{r} = 0$):
   $$\frac{\ell^2}{mr_0^3} = mg\cot\alpha \implies r_0 = \left(\frac{\ell^2 \tan\alpha}{m^2 g}\right)^{1/3}$$

</details>

---

### Esercizio 3 — Teorema di Noether su Simmetria Elicoidale
Una particella di massa $m$ si muove in 3D nel potenziale $U(\rho, z - a\varphi)$ in coordinate cilindriche $(\rho, \varphi, z)$ (simmetria elicoidale di passo $2\pi a$). Applicare il Teorema di Noether per trovare la quantità conservata.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. La Lagrangiana $L = \frac{1}{2}m(\dot{\rho}^2 + \rho^2\dot{\varphi}^2 + \dot{z}^2) - U(\rho, z - a\varphi)$ è invariante sotto la trasformazione infinitesima continua:
   $$\delta\rho = 0, \qquad \delta\varphi = \varepsilon, \qquad \delta z = a\varepsilon$$
   poiché $\delta(z - a\varphi) = a\varepsilon - a\varepsilon = 0$ e le velocità non variano ($\delta L = 0$, $\Lambda = 0$).
2. Dal Teorema di Noether, la carica conservata è $Q = \sum p_j \eta_j$:
   $$Q = p_\varphi(1) + p_z(a) = m\rho^2\dot{\varphi} + a m\dot{z} = L_z + a p_z = \text{cost.}$$

</details>

---

### Esercizio 4 — Calcolo delle Variazioni: La Brachistocrona (Impostazione)
Trovare la curva $y(x)$ che minimizza il tempo di discesa $T[y] = \int_{x_1}^{x_2} \frac{\sqrt{1 + y'^2}}{\sqrt{2gy}}\,dx$ tramite l'identità di Beltrami.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. L'integranda $f(y, y') = \sqrt{\frac{1+y'^2}{2gy}}$ non dipende esplicitamente da $x$, quindi vale l'identità di Beltrami $f - y'\frac{\partial f}{\partial y'} = C$:
   $$\frac{\sqrt{1+y'^2}}{\sqrt{y}} - \frac{y'^2}{\sqrt{y(1+y'^2)}} = \frac{1}{\sqrt{y(1+y'^2)}} = \frac{1}{\sqrt{2R}}$$
2. Quadrando: $y(1 + y'^2) = 2R$.
3. Parametrizzando con $y' = \cot(\theta/2)$ si ottiene la **cicloide**:
   $$x(\theta) = R(\theta - \sin\theta), \qquad y(\theta) = R(1 - \cos\theta)$$

</details>

---

### Esercizio 5 — Trasformata di Legendre ed Equazioni di Hamilton per il Pendolo Sferico
Data la Lagrangiana del pendolo sferico di massa $m$ e lunghezza $l$: $L = \frac{1}{2}ml^2(\dot{\theta}^2 + \sin^2\theta\,\dot{\varphi}^2) + mgl\cos\theta$, costruire l'Hamiltoniana $H(\theta, \varphi, p_\theta, p_\varphi)$ e scrivere le 4 equazioni canoniche.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Momenti coniugati:
   $$p_\theta = \frac{\partial L}{\partial \dot{\theta}} = ml^2\dot{\theta} \implies \dot{\theta} = \frac{p_\theta}{ml^2}, \qquad p_\varphi = \frac{\partial L}{\partial \dot{\varphi}} = ml^2\sin^2\theta\,\dot{\varphi} \implies \dot{\varphi} = \frac{p_\varphi}{ml^2\sin^2\theta}$$
2. Hamiltoniana $H = p_\theta\dot{\theta} + p_\varphi\dot{\varphi} - L$:
   $$H = \frac{p_\theta^2}{2ml^2} + \frac{p_\varphi^2}{2ml^2\sin^2\theta} - mgl\cos\theta$$
3. Equazioni di Hamilton:
   $$\dot{\theta} = \frac{p_\theta}{ml^2}, \qquad \dot{\varphi} = \frac{p_\varphi}{ml^2\sin^2\theta}$$
   $$\dot{p}_\theta = \frac{p_\varphi^2 \cos\theta}{ml^2\sin^3\theta} - mgl\sin\theta, \qquad \dot{p}_\varphi = 0$$

</details>

---

### Esercizio 6 — Algebra delle Parentesi di Poisson del Momento Angolare
Calcolare le parentesi di Poisson $\{L_x, L_y\}$ e $\{L_x, L^2\}$ per una particella in 3D, dove $\mathbf{L} = \mathbf{r} \times \mathbf{p}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Scriviamo $L_x = y p_z - z p_y$ e $L_y = z p_x - x p_z$.
2. Usando bilinearità, Leibniz e $\{x_i, p_j\} = \delta_{ij}$:
   $$\{L_x, L_y\} = \{y p_z - z p_y, \; z p_x - x p_z\} = y p_x \{p_z, z\} + x p_y \{z, p_z\} = -y p_x + x p_y = L_z$$
   In generale $\{L_i, L_j\} = \varepsilon_{ijk} L_k$ (algebra $\mathfrak{so}(3)$).
3. Per $\{L_x, L^2\} = \{L_x, L_x^2 + L_y^2 + L_z^2\}$:
   $$\{L_x, L^2\} = 0 + 2L_y\{L_x, L_y\} + 2L_z\{L_x, L_z\} = 2L_y L_z + 2L_z(-L_y) = 0$$

</details>

---

### Esercizio 7 — Trasformazione Canonica e Oscillatore Armonico
Verificare che la trasformazione $q = \sqrt{\frac{2P}{m\omega}}\sin Q$, $p = \sqrt{2m\omega P}\cos Q$ è canonica, e risolvere l'oscillatore armonico $H = \frac{p^2}{2m} + \frac{1}{2}m\omega^2 q^2$ nelle nuove variabili $(Q, P)$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Calcoliamo la parentesi di Poisson $\{q, p\}_{Q,P}$:
   $$\{q, p\}_{Q,P} = \frac{\partial q}{\partial Q}\frac{\partial p}{\partial P} - \frac{\partial q}{\partial P}\frac{\partial p}{\partial Q} = \left(\sqrt{\frac{2P}{m\omega}}\cos Q\right)\left(\sqrt{\frac{m\omega}{2P}}\cos Q\right) - \left(\frac{\sin Q}{\sqrt{2m\omega P}}\right)(-\sqrt{2m\omega P}\sin Q) = \cos^2 Q + \sin^2 Q = 1$$
   La trasformazione è canonica!
2. Nuova Hamiltoniana:
   $$K(Q, P) = \frac{2m\omega P \cos^2 Q}{2m} + \frac{1}{2}m\omega^2 \frac{2P}{m\omega}\sin^2 Q = \omega P$$
3. Equazioni di Hamilton: $\dot{P} = -\frac{\partial K}{\partial Q} = 0 \implies P = E/\omega = \text{cost}$; $\dot{Q} = \frac{\partial K}{\partial P} = \omega \implies Q(t) = \omega t + \varphi_0$.

</details>

---

### Esercizio 8 — Volume nello Spazio delle Fasi e Teorema di Liouville
Un oscillatore armonico 1D ha energia compresa tra $0$ ed $E$. Calcolare l'area (volume 2D) accessibile nello spazio delle fasi e verificare la relazione con il periodo $T = 2\pi/\omega$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. La curva di energia costante è l'ellisse $\frac{p^2}{2mE} + \frac{q^2}{2E/(m\omega^2)} = 1$, con semiassi $a = \sqrt{2E/(m\omega^2)}$ e $b = \sqrt{2mE}$.
2. Area nello spazio delle fasi:
   $$\Phi(E) = \pi a b = \pi \sqrt{\frac{2E}{m\omega^2}}\sqrt{2mE} = \frac{2\pi E}{\omega} = E \cdot T$$
3. Derivando rispetto a $E$: $\frac{d\Phi}{dE} = T$ (risultato generale per ogni sistema 1D periodico).

</details>

---

### Esercizio 9 — Trasformazioni di Lorentz e Relatività della Simultaneità
Due lampi di luce avvengono simultaneamente in $S$ nei punti $x_1 = 0$ e $x_2 = 600\,\text{m}$ al tempo $t = 0$. Un treno $S'$ si muove lungo $+x$ a velocità $v = 0.6c$. Quale lampo avviene prima in $S'$ e con quale ritardo $\Delta t'$?

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Fattore di Lorentz: $\beta = 0.6 \implies \gamma = \frac{1}{\sqrt{1 - 0.36}} = \frac{1}{0.8} = 1.25$.
2. Da $t' = \gamma(t - vx/c^2)$ con $t_1 = t_2 = 0$:
   $$t'_1 = 0, \qquad t'_2 = -\gamma \frac{v x_2}{c^2} = -1.25 \frac{0.6 \times 600}{3\times 10^8} = -1.5 \times 10^{-6}\,\text{s} = -1.5\,\mu\text{s}$$
3. In $S'$ il lampo in $x_2$ avviene **$1.5\,\mu\text{s}$ prima** del lampo in $x_1$.

</details>

---

### Esercizio 10 — Decadimento di Pioni Carichi (Dilatazione dei Tempi)
Un fascio di pioni carichi ($\tau_0 = 26\,\text{ns}$) viene prodotto con velocità $v = 0.99c$. Calcolare la distanza media percorsa nel laboratorio prima del decadimento, confrontandola col valore classico.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Classico: $d_{\text{cl}} = v\tau_0 = (0.99 \times 3\times 10^8)(26\times 10^{-9}) \approx 7.72\,\text{m}$.
2. Relativistico: $\gamma = \frac{1}{\sqrt{1 - 0.99^2}} = \frac{1}{\sqrt{0.0199}} \approx 7.09$.
   $$d_{\text{rel}} = \gamma v \tau_0 \approx 7.09 \times 7.72\,\text{m} \approx 54.7\,\text{m}$$

</details>

---

### Esercizio 11 — Composizione Relativistica delle Velocità
Due astronavi $A$ e $B$ si muovono in direzioni opposte rispetto alla Terra con velocità $v_A = +0.8c$ e $v_B = -0.8c$. Calcolare la velocità di $A$ misurata da $B$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Usiamo la formula di composizione relativistica (passando al riferimento di $B$):
$$u_{A|B} = \frac{v_A - v_B}{1 - \frac{v_A v_B}{c^2}} = \frac{0.8c - (-0.8c)}{1 - \frac{(0.8c)(-0.8c)}{c^2}} = \frac{1.6c}{1 + 0.64} = \frac{1.6}{1.64}c \approx 0.9756c$$

</details>

---

### Esercizio 12 — Effetto Doppler Relativistico (Redshift Cosmologico)
Una riga spettrale emessa a $\lambda_0 = 500\,\text{nm}$ da una galassia viene osservata sulla Terra a $\lambda_{\text{oss}} = 750\,\text{nm}$ (redshift $z = \Delta\lambda/\lambda_0 = 0.5$). Calcolare la velocità di recessione $\beta = v/c$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Per allontanamento, $\frac{\lambda_{\text{oss}}}{\lambda_0} = \frac{f_0}{f_{\text{oss}}} = \sqrt{\frac{1+\beta}{1-\beta}} = 1 + z = \frac{3}{2}$.
Quadrando:
$$\frac{1+\beta}{1-\beta} = \frac{9}{4} \implies 4 + 4\beta = 9 - 9\beta \implies 13\beta = 5 \implies v = \frac{5}{13}c \approx 0.385c$$

</details>

---

### Esercizio 13 — Intervallo Invariante e Cono di Luce
Nel sistema $S$, l'evento $A$ avviene in $(ct_A, x_A) = (0, 0)$ e l'evento $B$ in $(ct_B, x_B) = (3\,\text{m}, 5\,\text{m})$. (a) L'intervallo è tipo tempo o tipo spazio? (b) Trovare la velocità $v$ del riferimento $S'$ in cui $A$ e $B$ sono simultanei e la loro distanza in $S'$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. $\Delta s^2 = (3)^2 - (5)^2 = 9 - 25 = -16\,\text{m}^2 < 0 \implies$ **tipo spazio** (non causalmente connessi).
2. Condizione di simultaneità in $S'$: $c\Delta t' = \gamma(c\Delta t - \beta \Delta x) = 0 \implies \beta = \frac{c\Delta t}{\Delta x} = \frac{3}{5} = 0.6$ ($v = 0.6c$).
3. Distanza propria in $S'$: $\Delta x' = \sqrt{-\Delta s^2} = \sqrt{16} = 4\,\text{m}$.

</details>

---

### Esercizio 14 — Decadimento di un Pione Neutro in Due Fotoni
Un pione neutro $\pi^0$ di massa $m_\pi = 135\,\text{MeV}/c^2$ si muove nel laboratorio con energia totale $E_\pi = 270\,\text{MeV}$ e decade in due fotoni $\pi^0 \to \gamma + \gamma$ emessi lungo la direzione del moto (uno in avanti, uno indietro). Calcolare le energie $E_1, E_2$ dei due fotoni.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Impulso del pione: $p_\pi c = \sqrt{E_\pi^2 - (m_\pi c^2)^2} = \sqrt{270^2 - 135^2} = 135\sqrt{3} \approx 233.8\,\text{MeV}$.
2. Conservazione di energia e impulso ($p_\gamma c = E_\gamma$):
   $$\begin{cases} E_1 + E_2 = E_\pi = 270\,\text{MeV} \\ E_1 - E_2 = p_\pi c = 135\sqrt{3}\,\text{MeV} \end{cases}$$
3. Sommando e sottraendo:
   $$E_1 = \frac{270 + 135\sqrt{3}}{2} \approx 251.9\,\text{MeV}, \qquad E_2 = \frac{270 - 135\sqrt{3}}{2} \approx 18.1\,\text{MeV}$$

</details>

---

### Esercizio 15 — Urto Completamente Anelastico Relativistico
Due particelle identiche di massa $m$ si urtano frontalmente ciascuna con energia $E = \gamma mc^2$ e formano un'unica particella composta di massa $M$. Trovare $M$ e spiegare perché $M > 2m$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Quadrimpulso totale iniziale (nel CM i due impulsi si annullano): $P^\mu_{\text{in}} = (2\gamma mc, \mathbf{0})$.
2. Quadrimpulso finale (particella composta a riposo): $P^\mu_{\text{out}} = (Mc, \mathbf{0})$.
3. Per conservazione del quadrimpulso:
   $$M = 2\gamma m = 2m + \frac{2K}{c^2} > 2m$$
L'energia cinetica iniziale $2K$ si è convertita integralmente in **massa a riposo** (energia interna) della particella composta.

</details>
