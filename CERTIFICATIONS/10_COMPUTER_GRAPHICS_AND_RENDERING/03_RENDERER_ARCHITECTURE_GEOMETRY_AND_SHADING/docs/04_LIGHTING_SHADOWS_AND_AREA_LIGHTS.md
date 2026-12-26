# 04 — Lighting, Shadows & Area Lights (LTC)

Le ombre ancorano gli oggetti nello spazio e definiscono la scala della scena. Tuttavia, lo Shadow Mapping classico soffre di aliasing di prospettiva, self-shadowing (*Shadow Acne*) e bordi duri innaturali. Questo capitolo analizza le tecniche AAA moderne per ombre robuste e luci d'area fisicamente accurate.

---

## 1. Shadow Mapping: Acne, Peter-Panning e Bias

### 1.1 Cause del Shadow Acne
Ogni texel della Shadow Map copre un'area finita (un quadrilatero piano orientato perpendicolarmente alla luce) sulla superficie della scena. Quando una superficie è inclinata rispetto alla luce di un angolo $\theta$, metà del texel si trova davanti alla superficie reale e metà dietro -> **auto-ombreggiatura a strisce (Shadow Acne)**.

### 1.2 Tecniche di Bias
1. **Constant + Slope-Scale Depth Bias:**
   $$\text{bias} = \text{bias}_{\text{const}} + \text{bias}_{\text{slope}} \cdot \tan(\theta), \qquad \tan(\theta) = \frac{\sqrt{1 - (\mathbf{n}\cdot\mathbf{l})^2}}{\mathbf{n}\cdot\mathbf{l}}$$
   *Limite:* Un bias troppo alto stacca l'ombra dalla base dell'oggetto (**Peter-Panning**).
2. **Normal Offset Bias (Best Practice AAA):**
   Invece di spostare solo la profondità Z, si sposta il punto di campionamento 3D lungo la normale geometrica $\mathbf{n}$ proporzionalmente alla dimensione di un texel in world-space $s_{\text{texel}}$ e a $\sin(\theta)$:
   $$\mathbf{P}_{\text{shadow}} = \mathbf{P}_{\text{world}} + \mathbf{n} \cdot \left(s_{\text{texel}} \cdot k \cdot \sqrt{1 - (\mathbf{n}\cdot\mathbf{l})^2}\right)$$
   Elimina quasi completamente il Peter-Panning anche su superfici radenti!
3. **Receiver Plane Depth Bias:** Calcola le derivate screen-space `ddx/ddy` della coordinata UV e Z in light-space per stimare l'inclinazione esatta del piano ricevente durante il PCF.

---

## 2. Cascaded Shadow Maps (CSM)

Per luci direzionali (il Sole in grandi mondi aperti), una singola proiezione ortografica spreca risoluzione. **CSM** suddivide il view frustum della camera lungo Z in $N$ sezioni (tipicamente 4 cascate), assegnando una shadow map dedicata (es. `2048x2048`) a ciascuna.

### 2.1 Practical Split Scheme (PSSM — Zhang et al.)
Combina una suddivisione **logaritmica** (massima densità vicino alla camera) e **uniforme** (evita sprechi estremi vicino al near plane) tramite un parametro $\lambda \in [0, 1]$ (tipicamente $\lambda = 0.75$–$0.85$):

$$C_i = \lambda \cdot \left(n \left(\frac{f}{n}\right)^{i/N}\right) + (1 - \lambda) \cdot \left(n + (f - n)\frac{i}{N}\right)$$

### 2.2 Texel Snapping (Eliminazione dello Shadow Swimming)
Quando la camera si muove, i texel della shadow map scivolano rispetto al mondo causando uno sfarfallio fastidioso sui bordi (*shimmering/swimming*).
**Soluzione:**
1. Calcola la **Bounding Sphere** (non l'AABB!) del sub-frustum della cascata -> il raggio $R$ è **invariante alla rotazione della camera** (nessuna variazione di scala dei texel ruotando la visuale!).
2. Arrotonda (*snap*) il centro della proiezione ortografica in light-space a multipli esatti della dimensione di un texel $s_{\text{texel}} = \frac{2R}{\text{shadowMapRes}}$:
   ```cpp
   float texelSize = (2.0f * radius) / float(shadowMapRes);
   lightCenter.x = std::floor(lightCenter.x / texelSize) * texelSize;
   lightCenter.y = std::floor(lightCenter.y / texelSize) * texelSize;
   ```

---

## 3. Soft Shadows: PCF, PCSS & Filtered Shadow Maps

### 3.1 PCF (Percentage Closer Filtering) con Vogel Disk & IGN
Invece di una griglia regolare 3x3 o 5x5 (che produce artefatti a scacchiera), i motori moderni campionano un **Vogel Disk** (spirale aurea) ruotato per ogni pixel usando **Interleaved Gradient Noise (IGN)** di Jorge Jimenez (poi ripulito dal TAA):

```glsl
float interleavedGradientNoise(vec2 screenPos) {
    vec3 magic = vec3(0.06711056, 0.00583715, 52.9829189);
    return fract(magic.z * fract(dot(screenPos, magic.xy)));
}

vec2 vogelDiskSample(int sampleIdx, int samplesCount, float phi) {
    const float goldenAngle = 2.399963229728653;
    float r = sqrt((float(sampleIdx) + 0.5) / float(samplesCount));
    float theta = float(sampleIdx) * goldenAngle + phi;
    return vec2(r * cos(theta), r * sin(theta));
}
```

### 3.2 PCSS (Percentage Closer Soft Shadows — Fernando 2005)
Le ombre reali sono **nitide vicino al punto di contatto** e **sfocate lontano** (penombra variabile). PCSS simula ciò in 3 passi:
1. **Blocker Search:** Campiona la shadow map in un'area proporzionale alla dimensione della luce $w_{\text{light}}$ e calcola la profondità media dei soli texel che occludono il pixel (`avgBlockerDepth`). Se non ci sono blocker, termina subito (pixel completamente illuminato).
2. **Penumbra Estimation (Triangoli Simili):**
   $$w_{\text{penumbra}} = \frac{d_{\text{receiver}} - d_{\text{blocker}}}{d_{\text{blocker}}} \cdot w_{\text{light}}$$
3. **Variable-Radius PCF:** Esegue un PCF con raggio proporzionale a $w_{\text{penumbra}}$.

### 3.3 Filtered Shadow Maps: VSM, EVSM, MSM
Le Shadow Map standard non possono essere filtrate con mipmap o blur Gaussiano perché la funzione step $z_{\text{rec}} < z_{\text{occ}}$ è non-lineare. I metodi statistici memorizzano i **momenti** della distribuzione di profondità:

| Metodo | Canali | Matematica Core | Pro | Contro |
|---|---|---|---|---|
| **VSM** (Variance) | `RG32F` ($E[z], E[z^2]$) | Disuguaglianza di Chebyshev: $P(z \ge t) \le \frac{\sigma^2}{\sigma^2 + (t - \mu)^2}$ | Mipmap, MSAA, Blur Gaussiano O(1) | **Light Bleeding** severo con più occluder sovrapposti |
| **EVSM** (Exponential) | `RGBA32F` ($e^{c_+ z}, -e^{-c_- z}$) | Warp esponenziale della profondità + Chebyshev | Riduce drasticamente il light bleeding | Precisione FP32 limitata ($c \le 40$) |
| **MSM** (Moment, Peters 2015) | `RGBA16_UNORM` ($z, z^2, z^3, z^4$) | Problema dei momenti di Hamburger (4 momenti) | Quasi zero light bleeding, 64 bit/px | Algebra più pesante in shader (Cholesky 3x3) |

### 3.4 Virtual Shadow Maps (VSM in Unreal Engine 5)
Non va confusa con *Variance* Shadow Maps! **Virtual Shadow Maps** di UE5 usa clipmap virtuali ad altissima risoluzione (**16K x 16K**) suddivise in pagine fisiche `128x128` allocate on-demand solo per le aree visibili dal depth buffer della camera. Le pagine statiche vengono **cachate tra i frame** (zero costo finché luce o geometria non si muovono), fornendo ombre a risoluzione sub-pixel perfette per Nanite.

---

## 4. Area Lights & Linearly Transformed Cosines (LTC)

Le luci puntiformi (Dirac delta) creano riflessi speculari irrealistici e puntiformi. Le luci reali hanno un'area finita (rettangoli, dischi, tubi, finestre). Integrare la BRDF GGX su un poligono luminoso analiticamente è impossibile... a meno di usare **Linearly Transformed Cosines (LTC)** (Heitz, Dupuy, Hill, Neubelt — SIGGRAPH 2016, usata in UE5, Unity HDRP, Frostbite, Filament).

### 4.1 Idea Geniale di LTC
Una distribuzione coseno clampata $D_0(\omega_0) = \frac{1}{\pi}\max(0, \cos\theta_0)$ ha una proprietà magica: il suo integrale su un poligono sferico $P$ ha una **soluzione analitica chiusa** (formula di Lambert / Baum 1989).

Heitz et al. dimostrano che, applicando una **trasformazione lineare invertibile** $M$ (matrice $3\times 3$) alla distribuzione coseno $D_0$, si ottiene una nuova distribuzione sferica $D(\omega)$ che approssima con precisione straordinaria il lobo GGX per qualsiasi coppia $(\text{roughness}, \theta_v)$:

$$\omega = \frac{M \omega_0}{\|M \omega_0\|}, \qquad D(\omega) = D_0\left(\frac{M^{-1}\omega}{\|M^{-1}\omega\|}\right) \frac{|M^{-1}|}{\|M^{-1}\omega\|^3}$$

### 4.2 Valutazione in Runtime (Costante O(1) per Poligono!)
Grazie al cambio di variabile, l'integrale del lobo GGX sul poligono della luce $P$ equivale all'integrale del **coseno semplice** $D_0$ sul poligono trasformato $P_0 = M^{-1} P$:

1. **Lookup in 2 Texture LUT 2D (64x64 `RGBA16F`):** indicizzate da `(roughness, sqrt(1 - NoV))`:
   - `LTC1`: memorizza i 4 parametri non banali della matrice inversa $M^{-1}$.
   - `LTC2`: memorizza la norma della BRDF (ampiezza speculare + termine Fresnel).
2. **Trasformazione vertici:** Porta i 4 vertici del rettangolo luminoso nello spazio tangente della superficie e moltiplicali per $M^{-1}$.
3. **Clipping:** Taglia il poligono rispetto al piano dell'orizzonte ($z \ge 0$).
4. **Integrazione di Baum (Edge Integration):** Somma il contributo di ciascun lato $(v_i, v_{i+1})$ proiettato sulla sfera unitaria:
   $$E = \frac{1}{2\pi} \sum_{i=0}^{k-1} \frac{\arccos(v_i \cdot v_{i+1})}{\|v_i \times v_{i+1}\|} (v_i \times v_{i+1})_z$$
5. **Textured Area Lights (es. Schermi TV, Finestre):** Filtrando la texture della luce in un mipmap Gaussiano e campionando il punto più vicino lungo la direzione media del poligono trasformato, LTC supporta persino luci d'area texturizzate!

```glsl
// Edge integration core per LTC (Heitz et al. 2016)
vec3 integrateEdgeVec(vec3 v1, vec3 v2) {
    float x = dot(v1, v2);
    float y = abs(x);
    // Approssimazione polinomiale veloce di acos(x)/sin(acos(x))
    float a = 0.8543985 + (0.4965155 + 0.0145206 * y) * y;
    float b = 3.4175940 + (4.1616724 + y) * y;
    float v = a / b;
    float theta_sintheta = (x > 0.0) ? v : 0.5 * inversesqrt(max(1.0 - x * x, 1e-7)) - v;
    return cross(v1, v2) * theta_sintheta;
}
```
