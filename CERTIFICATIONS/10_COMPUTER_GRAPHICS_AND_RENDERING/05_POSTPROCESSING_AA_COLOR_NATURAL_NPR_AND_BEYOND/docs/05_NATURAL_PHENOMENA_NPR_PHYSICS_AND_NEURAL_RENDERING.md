# 05 — Natural Phenomena, NPR, Fisica Real-Time & Neural Rendering

---

## 1. Simulazione Oceano Spettrale: Tessendorf FFT in Compute Shaders

Le onde sinusoidali semplici (onde di Gerstner, 4–8 onde) sono adatte a laghi o acque stilizzate, ma un oceano realistico (come in *Assassin's Creed*, *Sea of Thieves* o *Titanic* in VFX) è la sovrapposizione di **decine di migliaia di onde stocastiche** governate dalla fisica oceanografica.

Jerry Tessendorf (*Simulating Ocean Water*, SIGGRAPH 2001) ha formulato la simulazione nel **dominio delle frequenze spaziali** sfruttando la **2D Inverse Fast Fourier Transform (IFFT)** in tempo $O(N^2 \log N)$ direttamente su GPU!

### Pipeline in 4 Compute Shader

#### 1. Spettro Iniziale $\tilde{h}_0(\mathbf{k})$ (Spettro di Phillips o JONSWAP)
Su una griglia di frequenze $N \times N$ (tipicamente $N = 256$ o $512$, tile di lato fisico $L$ metri), ogni vettore d'onda è $\mathbf{k} = \left(\frac{2\pi n}{L}, \frac{2\pi m}{L}\right)$. Lo **Spettro di Phillips** modella l'energia delle onde generate dal vento $\mathbf{w}$ di velocità $V$:

$$P_h(\mathbf{k}) = A \frac{\exp\left(-1 / (k L_w)^2\right)}{k^4} |\hat{\mathbf{k}} \cdot \hat{\mathbf{w}}|^2, \qquad L_w = \frac{V^2}{g}$$

Dove $g = 9.81\text{ m/s}^2$. Si generano numeri casuali gaussiani complessi $(\xi_r, \xi_i) \sim \mathcal{N}(0, 1)$ per costruire il campo iniziale:

$$\tilde{h}_0(\mathbf{k}) = \frac{1}{\sqrt{2}} (\xi_r + i \xi_i) \sqrt{P_h(\mathbf{k})}$$

*(In produzione moderna si sostituisce spesso Phillips con lo spettro **JONSWAP + Hasselmann**, che parametrizza fetch, profondità dell'acqua e swell in modo oceanograficamente più fedele.)*

#### 2. Evoluzione Temporale nel Dominio delle Frequenze
La **relazione di dispersione** delle onde di gravità in acque profonde lega frequenza angolare $\omega$ e numero d'onda $k = \|\mathbf{k}\|$:

$$\omega(k) = \sqrt{g k}$$

Al tempo $t$, l'ampiezza complessa (con simmetria coniugata per garantire un'altezza reale dopo l'IFFT) è:

$$\tilde{h}(\mathbf{k}, t) = \tilde{h}_0(\mathbf{k}) e^{i \omega(k) t} + \tilde{h}_0^*(-\mathbf{k}) e^{-i \omega(k) t}$$

Per ottenere creste appuntite e valli larghe (**Choppy Waves**), si calcolano in parallelo gli spettri di spostamento orizzontale $(D_x, D_z)$:

$$\tilde{\mathbf{D}}(\mathbf{k}, t) = -i \frac{\mathbf{k}}{\|\mathbf{k}\|} \tilde{h}(\mathbf{k}, t)$$

#### 3. 2D IFFT Separabile su GPU (Stockham / Cooley-Tukey Butterfly)
La 2D IFFT si scompone in **1D IFFT su tutte le righe** seguita da **1D IFFT su tutte le colonne**. In Compute Shader si eseguono $\log_2 N$ passaggi *butterfly* (per $N=256$, soli 8 stadi!) tenendo l'intera riga in **Shared Memory** (1 solo dispatch orizzontale + 1 verticale) oppure con texture ping-pong e *twiddle factor* precalcolati.

#### 4. Displacement, Normali e Schiuma tramite Determinante Jacobiano
Il vertice $(x, z)$ viene spostato in $(x + \lambda D_x,\; h,\; z + \lambda D_z)$. Quando le onde diventano troppo ripide, la superficie si ripiega su se stessa: possiamo rilevare con precisione matematica dove si forma la **schiuma (whitecaps / foam)** calcolando il **Determinante Jacobiano** $J$ della mappa di spostamento:

$$J = \left(1 + \lambda \frac{\partial D_x}{\partial x}\right)\left(1 + \lambda \frac{\partial D_z}{\partial z}\right) - \left(\lambda \frac{\partial D_x}{\partial z}\right)\left(\lambda \frac{\partial D_z}{\partial x}\right)$$

Quando $J < 0$ (o sotto una soglia $J < 0.2$), la superficie si sta comprimendo/frangendo → si accumula schiuma persistente che decade esponenzialmente nel tempo! Per eliminare il tiling visibile all'orizzonte, si sommano **3–4 cascate FFT** a scale spaziali non multiple (es. $L = 250\text{ m}, 47\text{ m}, 11\text{ m}$).

---

## 2. Separable Subsurface Scattering (SSSS) per Pelle Umana in <0.5 ms

La pelle umana non è opaca: la luce penetra nell'epidermide e nel derma, si diffonde internamente (**Subsurface Scattering — SSS**) e riemerge a qualche millimetro di distanza. Poiché l'emoglobina assorbe blu e verde ma lascia passare il rosso, i bordi delle ombre sulla pelle mostrano una caratteristica **sfumatura calda rossastra** (senza SSS, i volti 3D sembrano fatti di plastica o cera grigia).

### La Soluzione Screen-Space di Jorge Jimenez (2015)
Integrare la BSSRDF in spazio 3D (o in texture space) è troppo costoso. Jimenez approssima il profilo di diffusione $R(r)$ della pelle con una somma di gaussiane che può essere **fattorizzata in soli 2 passaggi 1D separabili in Screen Space** (1 blur orizzontale + 1 blur verticale):

1. Durante il Deferred Lighting, si separano i contributi **Diffuse** e **Specular** (lo speculare *non* subisce SSS perché riflette sullo strato oleoso superficiale!). Si marca la pelle nel **Stencil Buffer**.
2. **Pass 1 (Orizzontale)** e **Pass 2 (Verticale)**: eseguiti *solo* sui pixel marcati dallo stencil, applicano un kernel 1D di ~11–17 campioni con **pesi RGB distinti per canale** (raggio ampio sul Rosso, medio sul Verde, stretto sul Blu).
3. **Depth-Aware Scaling & Falloff**:
   - L'ampiezza del kernel in screen-space viene scalata inversamente alla profondità `1.0 / linearDepth` (così la diffusione resta costante in millimetri nel mondo reale!).
   - Se un campione vicino ha una discontinuità di profondità grande (`|z_sample - z_center|`), il suo peso viene azzerato (o sostituito col centro) per impedire alla pelle di sanguinare sullo sfondo.
4. **Costo**: meno di **0.4–0.5 ms** a 1080p/1440p con qualità quasi indistinguibile da un path tracer sui volti in primo piano!

---

## 3. Adaptive GPU Terrain con Concurrent Binary Trees (CBT — Jonathan Dupuy, 2020)

I sistemi di terreno tradizionali (Clipmap, CDLOD, Quadtree CPU) soffrono di *T-junctions* (crepe tra livelli LOD adiacenti), gestione complessa delle cuciture o latenza CPU→GPU.

I **Concurrent Binary Trees (CBT)** risolvono la suddivisione adattiva **interamente su GPU** (100% Compute Shader, zero readback CPU, zero T-junctions):
- La mesh del terreno è rappresentata da una gerarchia di triangoli rettangoli isosceli suddivisi tramite **Longest-Edge Bisection (LEB)**: tagliando sempre l'ipotenusa, ogni triangolo genera due figli perfettamente conformi; se un triangolo si suddivide, forza automaticamente la suddivisione del proprio vicino lungo l'ipotenusa condivisa → **garanzia topologica di zero crepe (crack-free)**!
- L'albero binario completo delle foglie è compattato in un **bitfield** (1 bit per nodo foglia) sormontato da un **albero di somme (sum-reduction tree)** che memorizza il numero di foglie attive in ogni sottoalbero.
- Un **Compute Shader di Update** valuta in parallelo per ogni triangolo foglia la metrica di errore proiettato sullo schermo (*screen-space error* / frustum culling) e decide se fare `split` (suddividere) o `merge` (fondere).
- La **Sum Reduction** (tipo Prefix Sum parallela) ricostruisce in microsecondi gli indici contigui per un'unica chiamata **`vkCmdDrawIndirect`** (`DrawIndirect`), ottenendo terreni planetari adattivi a dettaglio sub-pixel a 120+ FPS!

---

## 4. Non-Photorealistic Rendering (NPR): Toon Shading, Outlines & Hatching

### 4.1 Toon / Cel Shading Moderno
Invece di una sfumatura Lambertiana continua $\max(\mathbf{N}\cdot\mathbf{L}, 0)$, il Toon Shading quantizza l'irradianza in bande nette (*stepped lighting*):
- **Ramp Texture 1D** (o `smoothstep` con ampiezza derivata da `fwidth(NdotL)` per avere bordi d'ombra sempre anti-aliased indipendentemente dalla distanza!).
- **Stylized Specular**: `smoothstep(0.95, 0.96, NdotH)` per highlight netti anime-style.
- **Rim Lighting (Fresnel)**: `smoothstep(0.6, 0.65, 1.0 - NdotV) * NdotL` per staccare il personaggio dallo sfondo.
- **Shadow Color Tinting**: le ombre non sono semplicemente nero/grigio, ma tinte verso tonalità fredde (blu/viola) o calde in base all'art direction (es. *Guilty Gear Strive*, dove le normali dei volti vengono persino modificate a mano dagli artisti per controllare la forma esatta delle ombre!).

### 4.2 Tecniche di Outline: Inverted Hull vs Edge Detection vs Jump Flood (JFA)

| Tecnica | Come Funziona | Pro | Contro |
| :--- | :--- | :--- | :--- |
| **Inverted Hull (Backface Extrusion)** | Disegna la mesh una seconda volta con **Front-Face Culling**, estrudendo i vertici lungo la normale $\mathbf{P}' = \mathbf{P} + d \cdot \mathbf{N}_{\text{smooth}}$. | Semplicissimo, funziona in 3D con depth buffer, spessore variabile per vertice (vertex color). | **Spigoli vivi si staccano** se non si calcolano normali medie (*smoothed normals*) in un canale UV extra; raddoppia i vertici processati. |
| **Screen-Space Edge Detection (Sobel / Roberts Cross)** | Applica un filtro derivativo su Depth + Normal Buffer del G-Buffer. | Cattura anche pieghe interne (*crease lines*) e intersezioni geometriche; costo costante O(pixel). | Spessore limitato a 1–2 pixel; difficile ottenere linee spesse uniformi e pulite senza artefatti su angoli radenti. |
| **Jump Flood Algorithm (JFA) Outlines** | Genera una **Signed Distance Field (SDF) 2D esatta** della silhouette in screen-space in soli $\lceil \log_2 R \rceil$ passaggi (es. 5 pass per un raggio di 32 px!). | **Outlines perfettamente lisce, arrotondate e di spessore arbitrario (1–64+ px)**, ideali per selezioni UI/editor, glow e stile fumetto ultra-nitido. | Richiede una maschera/stencil dell'oggetto e $\log_2 R$ ping-pong pass (comunque <0.2 ms su GPU moderna). |

#### Come Funziona il Jump Flood Algorithm (JFA — Rong & Tan, 2006)
1. **Init Pass**: per ogni pixel dentro la silhouette dell'oggetto (seed), memorizza le proprie coordinate `(x, y)` in una texture `RG16F`; fuori dalla silhouette memorizza un valore sentinella `(-1, -1)`.
2. **JFA Passes** con passo $k = 2^{\lceil \log_2 R \rceil - 1},\; \dots,\; 4,\; 2,\; 1$: ogni pixel legge sé stesso e gli **8 vicini a distanza $k$** (`(-k,-k)` ... `(+k,+k)`) e conserva le coordinate del seed a **distanza euclidea minima**.
3. **Outline Composite Pass**: calcola `dist = length(pixelCoord - nearestSeed)` e traccia un bordo nitido anti-aliased tramite `smoothstep(width + 1.0, width - 1.0, dist)`.

### 4.3 Hatching (Tratteggio Artistico — Tonal Art Maps)
Per emulare incisioni a penna/china (*cross-hatching*):
- **Tonal Art Maps (TAM — Praun et al., SIGGRAPH 2001)**: una collezione di texture di tratteggio a densità crescente (6 livelli di tono, con mipmap personalizzati che mantengono lo spessore costante dei tratti a tutte le distanze!). Il tono di illuminazione `NdotL` seleziona e miscela i livelli di tratteggio in modo temporalmente coerente, evitando lo *shower-door effect* (tratteggio fisso allo schermo che scivola sull'oggetto).

---

## 5. Going Further: Fisica Real-Time & Neural Rendering

### 5.1 Fisica Real-Time: XPBD e Rigid Body Constraints (Erin Catto / Box2D)

#### XPBD (Extended Position Based Dynamics — Macklin, Müller & Chentanez, 2016)
Evoluzione moderna del PBD classico (usato in PhysX, Unreal Chaos, Jolt, simulazioni di stoffe, capelli, corde, soft body e fluidi):
- Lavora direttamente sulle **posizioni** $\mathbf{x}$ anziché integrare forze esplicite rigide (eliminando le esplosioni numeriche).
- Introduce un parametro fisico rigoroso di **cedevolezza (compliance)** $\alpha = 1 / k$ (inverso della rigidezza) scalato dal passo temporale $\tilde{\alpha} = \alpha / \Delta t^2$, rendendo la rigidezza **indipendente dal numero di iterazioni e dal timestep**!
- Aggiornamento del moltiplicatore di Lagrange per un vincolo $C(\mathbf{x}) = 0$:

$$\Delta \lambda = \frac{-C(\mathbf{x}) - \tilde{\alpha}\lambda}{\nabla C \, \mathbf{M}^{-1} \nabla C^T + \tilde{\alpha}}, \qquad \Delta \mathbf{x} = \mathbf{M}^{-1} \nabla C^T \Delta \lambda$$

- **Substepping**: invece di fare 20 iterazioni di solver su un singolo step $\Delta t$, eseguire 10–20 **substep** con 1 sola iterazione ciascuno aumenta drasticamente la convergenza e la stabilità con lo stesso costo computazionale!

#### Rigid Body Dynamics & Sequential Impulses (Erin Catto / Box2D)
Lo standard per i corpi rigidi (Box2D, Jolt Physics, Bullet, Havok):
- **Collision Detection**: fase *Broad-phase* (Dynamic BVH / Sweep-and-Prune) → fase *Narrow-phase* tramite **GJK** (*Gilbert-Johnson-Keerthi*) per testare intersezioni tra solidi convessi e **EPA** (*Expanding Polytope Algorithm*) / **SAT** per calcolare normale di contatto e penetrazione.
- **Sequential Impulses (Projected Gauss-Seidel)**: risolve il sistema di vincoli di velocità (contatti non-penetranti, giunti, attrito di Coulomb) applicando impulsi correttivi iterativamente a ogni contatto.
- **Warm Starting**: riutilizza gli impulsi accumulati dal frame precedente come stima iniziale per far convergere pile di casse stabili in sole 8–10 iterazioni.
- **Baumgarte Stabilization / Position Projection**: corregge gradualmente la penetrazione residua (*slop*) senza iniettare energia elastica artificiale.

### 5.2 Machine Learning & Neural Rendering

#### NeRF (Neural Radiance Fields — Mildenhall et al., ECCV 2020)
Rappresenta un'intera scena 3D come una **funzione continua implicita** approssimata da una rete neurale MLP:

$$F_\Theta : (\mathbf{x}, \mathbf{d}) \longrightarrow (\mathbf{c}, \sigma)$$

Dato un punto 3D $\mathbf{x}$ (codificato con *Positional Encoding* ad alta frequenza o *Hash Grid* come in **Instant-NGP**) e una direzione di vista $\mathbf{d}$, la rete restituisce colore emesso $\mathbf{c}$ e densità volumetrica $\sigma$. Il rendering avviene tramite **Volumetric Ray Marching** differenziabile lungo ogni raggio.
- **Pro**: qualità fotorealistica straordinaria su riflessi complessi e geometrie sottili.
- **Contro**: lento da renderizzare in real-time (centinaia di valutazioni MLP per pixel) e difficile da editare/animare.

#### 3D Gaussian Splatting (3DGS — Kerbl et al., SIGGRAPH 2023)
Ha rivoluzionato il Novel View Synthesis portando qualità NeRF a **100+ FPS in 1080p**!
Invece di una rete neurale implicita e ray marching, la scena è rappresentata esplicitamente da milioni di **Gaussiane 3D anisotrope** (ellissoidi morbidi), ciascuna parametrizzata da:
- Posizione $\boldsymbol{\mu} \in \mathbb{R}^3$
- Matrice di covarianza $\boldsymbol{\Sigma} = \mathbf{R}\mathbf{S}\mathbf{S}^T\mathbf{R}^T$ (rotazione quaternione $\mathbf{R}$ + scala 3D $\mathbf{S}$)
- Opacità $\alpha$
- Colore dipendente dalla vista codificato con **Spherical Harmonics (SH)** di grado 3.

**Rendering via Differentiable Tile-Based Rasterizer**:
1. Proietta ogni Gaussiana 3D in una Gaussiana 2D nello spazio schermo tramite approssimazione Jacobiana (**EWA Splatting**).
2. Divide lo schermo in tile `16x16` e ordina le Gaussiane per profondità con un **Radix Sort ultra-veloce su GPU**.
3. Fonde le Gaussiane *front-to-back* con alpha-blending (terminando anticipatamente appena la trasmittanza $T < \epsilon$).
- **Pro**: fotorealismo eccezionale, 100+ FPS, integrabile in pipeline di rasterizzazione tradizionali e motori di gioco (Unity/Unreal/WebGPU).

#### Neural Denoisers & Neural Frame Generation
- **Neural Denoisers (NVIDIA OptiX Denoiser, DLSS 3.5 Ray Reconstruction)**: sostituiscono gli euristici filtri spazio-temporali (SVGF/NRD) con reti neurali addestrate a ricostruire illuminazione globale, ombre morbide e riflessi speculari da **1 solo raggio per pixel (1 SPP)** usando G-Buffer (Albedo, Normal, Roughness, Depth, Motion Vectors), preservando dettagli nitidi nei riflessi in movimento.
- **Neural Frame Generation (DLSS 3/4, FSR 3)**: stima il flusso ottico bidirezionale (*Optical Flow*) tra il frame $t-1$ e il frame $t$ e sintetizza uno o più frame intermedi completi interamente su GPU, raddoppiando o quadruplicando la fluidità percepita (al costo di una lieve latenza aggiuntiva, mitigata da tecnologie come *NVIDIA Reflex* / *AMD Anti-Lag*).
