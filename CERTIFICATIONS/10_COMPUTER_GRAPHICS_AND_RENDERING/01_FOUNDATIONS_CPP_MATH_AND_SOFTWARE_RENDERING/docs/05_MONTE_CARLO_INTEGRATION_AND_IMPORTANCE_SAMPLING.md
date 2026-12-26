# 05 — Equazione del Rendering, Monte Carlo & Importance Sampling

Il terzo volume di *Ray Tracing: The Rest of Your Life* trasforma un semplice ray tracer stocastico in un **Path Tracer fisicamente corretto** capace di convergere rapidamente anche in scene complesse (es. Cornell Box con piccole luci d'area) grazie alla teoria dell'integrazione Monte Carlo.

---

## 1. L'Equazione del Rendering di Kajiya (1986)

La radianza uscente $L_o(\mathbf{p}, \boldsymbol{\omega}_o)$ da un punto $\mathbf{p}$ nella direzione $\boldsymbol{\omega}_o$ è la somma della luce emessa direttamente $L_e$ e della luce riflessa proveniente da tutte le direzioni dell'emisfero $\Omega^+$:

$$L_o(\mathbf{p}, \boldsymbol{\omega}_o) = L_e(\mathbf{p}, \boldsymbol{\omega}_o) + \int_{\Omega^+} f_r(\mathbf{p}, \boldsymbol{\omega}_i, \boldsymbol{\omega}_o)\, L_i(\mathbf{p}, \boldsymbol{\omega}_i)\, (\mathbf{n} \cdot \boldsymbol{\omega}_i)\, d\boldsymbol{\omega}_i$$

dove:
- $L_e$: radianza emessa (non nulla solo sulle sorgenti luminose).
- $f_r(\mathbf{p}, \boldsymbol{\omega}_i, \boldsymbol{\omega}_o)$: **BRDF** (*Bidirectional Reflectance Distribution Function*, unità $\text{sr}^{-1}$). Per un materiale Lambertiano con albedo $\rho \in [0, 1]$: $f_r = \frac{\rho}{\pi}$.
- $L_i(\mathbf{p}, \boldsymbol{\omega}_i)$: radianza incidente dalla direzione $\boldsymbol{\omega}_i$ (che a sua volta è $L_o$ del prossimo punto colpito → equazione ricorsiva infinita!).
- $(\mathbf{n} \cdot \boldsymbol{\omega}_i) = \cos\theta_i$: legge del coseno di Lambert (foreshortening geometrico).

---

## 2. Integrazione Monte Carlo

L'integrale sopra è multidimensionale (ogni rimbalzo aggiunge 2 dimensioni) e discontinuo (ombre, visibilità). I metodi deterministici (trapezi, Simpson) soffrono la *curse of dimensionality* ($O(N^{-1/d})$). L'**integrazione Monte Carlo** stima un integrale arbitrario campionando $N$ punti casuali $X_1, \dots, X_N$ da una **PDF** (*Probability Density Function*) $p(x)$ tale che $p(x) > 0$ ovunque $f(x) \ne 0$:

$$I = \int_D f(x)\,dx \approx \hat{I}_N = \frac{1}{N} \sum_{i=1}^{N} \frac{f(X_i)}{p(X_i)}$$

### Proprietà Fondamentali
1. **Unbiased (Non Distorto):** il valore atteso è esattamente l'integrale vero:
   $$\mathbb{E}[\hat{I}_N] = \int_D \frac{f(x)}{p(x)}\, p(x)\, dx = I$$
2. **Tasso di Convergenza $O(1/\sqrt{N})$:** indipendente dalla dimensione! Tuttavia, per dimezzare il rumore (deviazione standard), servono **4× più campioni (spp)**. Ecco perché ridurre la varianza tramite *Importance Sampling* è fondamentale.

---

## 3. Importance Sampling e Inverse Transform Sampling

L'intuizione dell'**Importance Sampling** è semplice: se scegliamo una PDF $p(x)$ **proporzionale alla funzione integranda** $f(x)$ ($p(x) = c \cdot f(x)$), allora il rapporto $\frac{f(X_i)}{p(X_i)} = \frac{1}{c}$ diventa costante e la **varianza crolla a zero**!

### 3.1 Campionamento Uniforme vs Cosine-Weighted Hemisphere
Per una superficie Lambertiana, l'integrando contiene $\cos\theta$.
- **Uniform Hemisphere:** $p(\boldsymbol{\omega}) = \frac{1}{2\pi}$. Spreco di raggi vicino all'orizzonte dove $\cos\theta \approx 0$.
- **Cosine-Weighted Hemisphere:** scegliamo $p(\boldsymbol{\omega}) = \frac{\cos\theta}{\pi}$.
  Sostituendo nello stimatore Monte Carlo per una BRDF Lambertiana $f_r = \frac{\rho}{\pi}$:
  $$\frac{f_r(\boldsymbol{\omega}_i) \, L_i(\boldsymbol{\omega}_i) \, \cos\theta}{p(\boldsymbol{\omega}_i)} = \frac{\frac{\rho}{\pi} \, L_i \, \cos\theta}{\frac{\cos\theta}{\pi}} = \rho \, L_i$$
  Il $\cos\theta$ e il $\pi$ **si cancellano esattamente**!

### 3.2 Come Generare Campioni: Inverse Transform Sampling
Dati due numeri uniformi $u_1, u_2 \in [0, 1)$, invertendo la CDF marginale e condizionata per $p(\theta, \phi) = \frac{\cos\theta \sin\theta}{\pi}$ (metodo di Malley):

```cpp
// Genera una direzione in tangent space (Z = normale) con PDF = cos(theta) / PI
inline Vec3 sampleCosineHemisphere(float u1, float u2) noexcept {
    constexpr float TWO_PI = 6.28318530718f;
    float phi = TWO_PI * u1;
    float r = std::sqrt(u2);
    float x = r * std::cos(phi);
    float y = r * std::sin(phi);
    float z = std::sqrt(std::max(0.0f, 1.0f - u2));
    return { x, y, z }; // pdf = z / PI
}
```

---

## 4. Next Event Estimation (Direct Light Sampling)

In una stanza buia illuminata da un piccolo faretto sul soffitto, il path tracing puro (*unidirectional*) fa rimbalzare raggi a caso sperando di colpire la lampadina: il 99.9% dei raggi la manca, producendo un'immagine piena di rumore (*fireflies*).

**Soluzione — Next Event Estimation (NEE):** a ogni intersezione campioniamo **direttamente un punto $\mathbf{y}$ sulla superficie della luce** (area $A$, normale $\mathbf{n}_L$) con PDF d'area $p_A(\mathbf{y}) = \frac{1}{A}$, lanciamo uno *shadow ray* per verificare la visibilità $V(\mathbf{p}, \mathbf{y}) \in \{0, 1\}$, e convertiamo la PDF d'area in PDF di angolo solido tramite lo Jacobiano geometrico:

$$p_{\omega}(\boldsymbol{\omega}_i) = p_A(\mathbf{y}) \cdot \frac{\|\mathbf{y} - \mathbf{p}\|^2}{|\mathbf{n}_L \cdot (-\boldsymbol{\omega}_i)|}$$

---

## 5. Multiple Importance Sampling (MIS — Eric Veach, 1995)

Cosa succede se abbiamo **sia** superfici quasi-speculari (dove il BRDF sampling è ottimo e il Light sampling è pessimo) **sia** luci piccole su superfici diffuse (dove il Light sampling è ottimo e il BRDF sampling è pessimo)?

Veach ha dimostrato che possiamo combinare **entrambi** gli stimatori ($p_1 = p_{\text{light}}$ e $p_2 = p_{\text{brdf}}$) pesando ciascun campione con la **Balance Heuristic** o la **Power Heuristic** ($\beta = 2$, standard de facto nei renderer di produzione come PBRT, Arnold, Cycles):

$$w_1(x) = \frac{p_1(x)^\beta}{p_1(x)^\beta + p_2(x)^\beta}, \qquad w_2(x) = \frac{p_2(x)^\beta}{p_1(x)^\beta + p_2(x)^\beta}$$

```cpp
inline float powerHeuristic(float pdfA, float pdfB) noexcept {
    float a2 = pdfA * pdfA;
    float b2 = pdfB * pdfB;
    return a2 / (a2 + b2);
}
```

| Tecnica di Sampling | Luce piccola + Superficie Diffusa | Luce grande + Specchio Lucido | Varianza Globale |
| :--- | :--- | :--- | :--- |
| Solo BRDF Sampling | Pessima (fireflies) | Ottima | Alta |
| Solo Light Sampling (NEE) | Ottima | Pessima | Alta |
| **MIS (BRDF + Light)** | **Ottima** | **Ottima** | **Minima (Robustissima)** |

---

## 6. Russian Roulette (Terminazione Unbiased)

Troncare i percorsi dopo un numero fisso di rimbalzi (es. `maxDepth = 5`) introduce **bias** (l'immagine diventa sistematicamente più scura perché si perde energia dai rimbalzi multipli, specialmente in vetro o stanze bianche).

La **Russian Roulette** termina stocasticamente i raggi a bassa energia mantenendo lo stimatore **matematicamente unbiased**:
- Dopo 2–3 rimbalzi, calcoliamo una probabilità di sopravvivenza $q = \min(\max(\text{throughput}.r, g, b), 0.95)$.
- Generiamo $\xi \in [0, 1)$:
  - Se $\xi > q$: terminiamo il percorso!
  - Se $\xi \le q$: il percorso continua e **dividiamo il throughput per $q$** (`throughput /= q`), compensando esattamente in media i percorsi terminati!

---

## 7. Quasi-Monte Carlo: Stratified & Low-Discrepancy Sampling

Usare `std::mt19937` (rumore bianco puro) crea cluster casuali di campioni e buchi vuoti. Per accelerare la convergenza senza cambiare la matematica:
- **Stratified (Jittered) Sampling:** dividere il pixel in una griglia $k \times k$ di celle e campionare un punto casuale dentro ciascuna cella.
- **Low-Discrepancy Sequences (Halton, Sobol, Blue Noise):** distribuiscono i campioni in modo quasi-uniforme evitando raggruppamenti, portando la convergenza pratica verso $O(\frac{\log N}{N})$ invece di $O(N^{-1/2})$ per funzioni regolari.
- **RNG Veloce per Path Tracing:** invece di `std::mt19937` (stato enorme da 2.5 KB!), usa **PCG32** o **Xoshiro256++** (stato 8–32 byte, 10× più veloce, eccellente qualità statistica, facilmente seeded per pixel/sample).
