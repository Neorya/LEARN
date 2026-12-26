# 01 — Equazione del Rendering di Kajiya & Integrazione Monte Carlo

Tutta la sintesi di immagini fotorealistiche — dal cinema Pixar al ray tracing real-time in *Cyberpunk 2077* — consiste nel risolvere un'unica equazione integrale ricorsiva formulata da James Kajiya nel 1986.

---

## 1. Equazione del Rendering di Kajiya (1986)

### 1.1 Forma Emisferica (Solid Angle Form)
La radianza uscente $L_o(\mathbf{x}, \omega_o)$ da un punto $\mathbf{x}$ verso la direzione $\omega_o$ è la somma della luce emessa $L_e$ e dell'integrale emisferico di tutta la luce incidente $L_i$ riflessa dalla BSDF $f_r$:

$$L_o(\mathbf{x}, \omega_o) = L_e(\mathbf{x}, \omega_o) + \int_{\Omega^+} f_r(\mathbf{x}, \omega_i, \omega_o)\, L_i(\mathbf{x}, \omega_i)\, (\mathbf{n} \cdot \omega_i)\, d\omega_i$$

Poiché la radianza è invariante nel vuoto, $L_i(\mathbf{x}, \omega_i) = L_o(\text{raycast}(\mathbf{x}, \omega_i), -\omega_i)$: l'equazione è un'**equazione integrale di Fredholm di seconda specie** (ricorsiva all'infinito!).

### 1.2 Forma d'Area (Three-Point Form) e Path Integral di Veach (1997)
Cambiando variabile dall'angolo solido $d\omega_i$ all'area superficiale $dA(\mathbf{y})$ sulla scena $\mathcal{M}$, compare il **termine geometrico** $G(\mathbf{x} \leftrightarrow \mathbf{y})$:

$$d\omega_i = \frac{|\mathbf{n}_y \cdot (-\omega_i)|}{\|\mathbf{x} - \mathbf{y}\|^2}\, dA(\mathbf{y}), \qquad G(\mathbf{x} \leftrightarrow \mathbf{y}) = V(\mathbf{x} \leftrightarrow \mathbf{y}) \frac{|\mathbf{n}_x \cdot \omega_{x\to y}|\,|\mathbf{n}_y \cdot \omega_{y\to x}|}{\|\mathbf{x} - \mathbf{y}\|^2}$$

dove $V(\mathbf{x} \leftrightarrow \mathbf{y}) \in \{0, 1\}$ è la funzione di mutua visibilità.
Espandendo la ricorsione come serie di Neumann ($L = L_e + T L_e + T^2 L_e + \dots$), Eric Veach ha espresso il valore di un pixel $I_j$ come un **integrale sullo spazio di tutti i cammini di trasporto $\bar{\mathbf{x}} = (\mathbf{x}_0, \mathbf{x}_1, \dots, \mathbf{x}_k)$** di qualsiasi lunghezza $k \ge 1$:

$$I_j = \int_{\mathcal{P}} f_j(\bar{\mathbf{x}})\, d\mu(\bar{\mathbf{x}})$$

Questa formulazione unifica Path Tracing, Bidirectional Path Tracing (BDPT) e Metropolis Light Transport (MLT).

---

## 2. Integrazione Monte Carlo e Riduzione della Varianza

Integrare analiticamente in dimensioni infinite (cammini a $k$ rimbalzi) è impossibile. Lo **stimatore Monte Carlo** approssima $I = \int_\mathcal{D} g(x)\, dx$ estraendo $N$ campioni casuali $X_i \sim p(x)$ da una densità di probabilità (PDF) $p(x) > 0$:

$$\langle I \rangle_N = \frac{1}{N} \sum_{i=1}^{N} \frac{g(X_i)}{p(X_i)}$$

### Proprietà Fondamentali
1. **Unbiased (Non distorto):** $\mathbb{E}[\langle I \rangle_N] = I$ per qualsiasi $N \ge 1$ (purché $p(x) > 0$ ovunque $g(x) \neq 0$).
2. **Tasso di Convergenza:** La varianza decresce come $\text{Var}[\langle I \rangle_N] = \frac{\sigma^2}{N}$, quindi l'errore (rumore visivo, RMSE) decresce come **$O(1/\sqrt{N})$**.
   - **Conseguenza pratica:** Per **dimezzare** il rumore in un Path Tracer brute-force occorre **quadruplicare** il numero di raggi per pixel (4x tempo di render!). Ecco perché le tecniche di **Variance Reduction** sono vitali.

### 2.1 Importance Sampling (Campionamento per Importanza)
Se scegliamo una PDF $p(x) \propto g(x)$, il rapporto $g(X_i)/p(X_i)$ diventa quasi costante e la varianza crolla verso zero!
- **Diffuse (Lambertiano):** Campiona l'emisfero con PDF proporzionale al coseno: $p(\omega_i) = \frac{\cos\theta}{\pi}$ (Cosine-Weighted Hemisphere Sampling). Il termine $\cos\theta$ e $\pi$ si cancellano esattamente!
- **Speculare GGX — VNDF Sampling (Heitz 2018):** Invece di campionare tutte le microfacet normali $D(\mathbf{h})$ (che genera molti raggi sotto la superficie a grazing angles!), il **Sampling of the Distribution of Visible Normals (VNDF)** campiona solo le microfacet effettivamente visibili dalla direzione $\mathbf{v}$, riducendo drasticamente i *fireflies* e la varianza sui materiali lucidi/ruvidi.
- **Low-Discrepancy Sequences (Quasi-Monte Carlo):** Sostituire numeri pseudo-casuali indipendenti con sequenze **Sobol**, **Halton**, **Owen-Scrambled Sobol** o **Blue Noise** screen-space distribuisce i campioni in modo più uniforme, accelerando la convergenza verso $O(1/N)$ su funzioni regolari.

---

## 3. Next Event Estimation (NEE) & Multiple Importance Sampling (MIS)

### 3.1 Next Event Estimation (Direct Light Sampling)
In una stanza con una piccola lampadina, un raggio lanciato a caso dalla BRDF colpirà la lampadina forse 1 volta su 10.000 -> rumore estremo!
Con **NEE**, a ogni rimbalzo $\mathbf{x}$ dividiamo il calcolo in:
1. **Luce Diretta:** Campioniamo esplicitamente un punto $\mathbf{y}$ sulla sorgente luminosa (con PDF d'area $p_A(\mathbf{y})$, convertita in angolo solido $p_{\text{light}}(\omega_i) = p_A(\mathbf{y}) \frac{\|\mathbf{x}-\mathbf{y}\|^2}{|\mathbf{n}_y \cdot (-\omega_i)|}$) e lanciamo uno **Shadow Ray**.
2. **Luce Indiretta:** Campioniamo una direzione dalla BSDF ($p_{\text{bsdf}}(\omega_i)$) per continuare il cammino. *(Attenzione: se non usiamo MIS, dobbiamo evitare il double-counting ignorando l'emissione diretta sul rimbalzo BSDF, ma questo fallisce sugli specchi!).*

### 3.2 Multiple Importance Sampling (MIS — Eric Veach 1995)
Cosa succede se abbiamo una **luce grande** e una **superficie quasi a specchio** ($\alpha \approx 0.01$)?
- **NEE (Light Sampling)** ha varianza altissima (quasi tutti i punti sulla luce sono fuori dal picco stretto della GGX).
- **BSDF Sampling** ha varianza bassissima (il raggio riflesso colpisce quasi sempre la luce).
Viceversa, con una **luce piccola** e una **superficie diffusa**, NEE vince nettamente su BSDF Sampling!

**Soluzione MIS:** Combiniamo **entrambe** le strategie (NEE + BSDF) pesandole con la **Power Heuristic** ($\beta = 2$, dimostrata quasi-ottimale da Veach):

$$w_i(\omega) = \frac{(n_i \, p_i(\omega))^\beta}{\sum_k (n_k \, p_k(\omega))^\beta} \quad \xrightarrow{n_1=n_2=1,\; \beta=2} \quad w_{\text{light}} = \frac{p_{\text{light}}^2}{p_{\text{light}}^2 + p_{\text{bsdf}}^2}, \quad w_{\text{bsdf}} = \frac{p_{\text{bsdf}}^2}{p_{\text{light}}^2 + p_{\text{bsdf}}^2}$$

```cpp
// Core MIS Power Heuristic (beta = 2)
inline float powerHeuristic(float pdfA, float pdfB) {
    float a2 = pdfA * pdfA;
    float b2 = pdfB * pdfB;
    return a2 / (a2 + b2 + 1e-12f);
}
```
Con MIS, lo stimatore ottiene automaticamente il **meglio di entrambe le strategie** su ogni singolo pixel, rimanendo 100% **unbiased**!

---

## 4. Russian Roulette (Terminazione Unbiased)

Come fermare un path tracer senza introdurre bias (troncare forzatamente a 5 rimbalzi scurisce le scene chiuse/vetri)?
Dopo i primi 2–3 rimbalzi, si decide di continuare il cammino con probabilità $q \in (0, 1)$, tipicamente proporzionale al massimo canale del `throughput` corrente $\beta$:

$$q = \min\left(\max(\beta_r, \beta_g, \beta_b), \; 0.95\right)$$

- Con probabilità $1 - q$: il raggio termina (contributo $0$).
- Con probabilità $q$: il raggio sopravvive e il suo throughput viene **diviso per $q$**: $\beta \leftarrow \beta / q$.

**Dimostrazione che è Unbiased:**
$$\mathbb{E}[\text{Valore}] = (1 - q) \cdot 0 + q \cdot \left(\frac{\text{Valore}}{q}\right) = \text{Valore}$$
I cammini scuri che contribuiscono pochissimo vengono terminati presto (risparmiando milioni di raggi), mentre l'energia media rimane matematicamente esatta!
