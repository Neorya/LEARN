# 03 — Anti-Aliasing & Temporal Upscaling: SSAA, MSAA, SMAA, TAA, FSR 2, DLSS & XeSS

---

## 1. Anatomia dell'Aliasing nel Rendering Real-Time

L'aliasing in grafica 3D non ha una sola causa; i motori moderni devono combattere **tre forme distinte**:
1. **Geometric (Edge) Aliasing**: le celebri "scalettature" (*jaggies*) lungo le silhouette dei triangoli, causate dalla funzione a gradino discontinua della copertura di un triangolo.
2. **Shader / Specular Aliasing**: scintillio (*shimmering*) su superfici metalliche o curve con normal map ad alta frequenza e bassa roughness, dove il lobo GGX è più stretto di un pixel.
3. **Alpha-Test Aliasing**: bordi frastagliati su fogliame, recinzioni e fili d'erba che usano `discard` (clipping binario 0/1).

---

## 2. Anti-Aliasing Spaziale & Hardware: SSAA, MSAA e Alpha-to-Coverage

### 2.1 SSAA (Supersampling Anti-Aliasing)
Renderizza l'intera scena a risoluzione moltiplicata (es. `2x2` = 4x pixel, `4x4` = 16x pixel) eseguendo il **Fragment Shader completo** per ogni sottocampione, poi applica un filtro di downsampling (es. Lanczos/Box).
- **Pro**: elimina *tutti* i tipi di aliasing (geometrico, speculare, alpha-test).
- **Contro**: costo computazionale e di banda proibitivo ($4\times$ o $16\times$).

### 2.2 MSAA (Multisample Anti-Aliasing)
L'intuizione geniale di MSAA è separare la **frequenza di visibilità/copertura** (es. 4x o 8x per pixel) dalla **frequenza di shading** (1x per pixel):
- Il **Depth/Stencil buffer** e il **Color buffer** allocano $N$ sottocampioni per pixel (disposti in pattern ruotati come *Rotated Grid* per ottimizzare i bordi quasi orizzontali/verticali).
- Il **Fragment Shader** viene eseguito **una sola volta per pixel per triangolo** (al centro del pixel, o al **centroide** dei campioni coperti se qualificato con `centroid` per evitare estrapolazioni fuori dal triangolo).
- Il colore risultante viene scritto solo nei sottocampioni coperti che superano il depth test.
- Alla fine, una passata di **Resolve** media gli $N$ sottocampioni.

#### Due Trappole Critiche di MSAA nei Motori Moderni
1. **HDR Resolve Bug**: in HDR, fare la media lineare dei sottocampioni *prima* del tone mapping fa fallire l'anti-aliasing su bordi ad altissimo contrasto! Esempio: 1 sottocampione luminoso (`100.0`) e 3 scuri (`0.0`) → media = `25.0` → dopo tone mapping è ancora `~0.98` (bianco pieno anziché grigio 25%!). **Soluzione**: applicare un **tone-map-before-resolve** (es. Karis operator $c/(1+\text{luma}(c))$), mediare, e poi invertire l'operatore!
2. **Incompatibilità con Deferred Shading**: in un G-Buffer differito, il lighting shader gira in screen-space *dopo* la rasterizzazione. Eseguire il lighting su tutti gli $N$ campioni del G-Buffer trasforma MSAA in un costoso **SSAA**, annullandone il vantaggio (servono complesse maschere di *edge detection* per eseguire il lighting per-sample solo sui bordi, rendendo il G-Buffer 4x più pesante in VRAM e banda). Inoltre MSAA **non combatte lo specular aliasing** interno ai triangoli.

### 2.3 Alpha-to-Coverage (A2C)
Per il fogliame (`alpha test`), invece di un `discard` binario che distrugge MSAA, **Alpha-to-Coverage** converte il valore `alpha` continuo `[0, 1]` prodotto dal fragment shader in una **maschera di copertura dei sottocampioni MSAA** (es. `alpha = 0.5` attiva 2 campioni su 4, con dithering spaziale). Risultato: fogliame trasparente order-independent e perfettamente anti-aliased!

---

## 3. Post-Process Morphological AA: FXAA e SMAA

Nati per risolvere il problema del Deferred Shading, lavorano sull'immagine finale (in spazio **sRGB / percettivo**, *dopo* il tone mapping) in meno di 0.5–1.0 ms.

### 3.1 FXAA (Fast Approximate Anti-Aliasing — Timothy Lottes, NVIDIA)
1. Calcola la luminanza locale (spesso nel canale Alpha o approssimata col verde `G`).
2. Confronta il contrasto locale (`lumaMax - lumaMin`) con una soglia; se basso, esce subito (*early exit*).
3. Determina se il bordo è orizzontale o verticale tramite derivate `3x3`.
4. Cammina lungo il bordo in entrambe le direzioni per trovarne gli estremi e stimare l'offset sub-pixel, quindi applica un campionamento bilineare spostato lungo la normale al bordo.
- **Pro**: velocissimo (~0.3 ms), zero memoria extra.
- **Contro**: **sfoca le texture** ad alto contrasto e il testo, non elimina lo *shimmering* temporale.

### 3.2 SMAA (Subpixel Morphological Anti-Aliasing — Jorge Jimenez)
Evoluzione ad alta precisione di MLAA:
1. **Pass 1 — Edge Detection**: rileva bordi con precisione superiore (usando Luma, Color o Depth).
2. **Pass 2 — Blending Weights**: classifica pattern geometrici precisi (`L`, `Z`, `U`, diagonali) consultando due **Look-Up Table (LUT) precalcolate**: `AreaTex` e `SearchTex`.
3. **Pass 3 — Neighborhood Blending**: miscela i pixel preservando drasticamente meglio la nitidezza di testi e texture rispetto a FXAA.
- **SMAA T2x**: combina SMAA spaziale con un frame precedente jitterato (un precursore del TAA).

---

## 4. Temporal Anti-Aliasing (TAA) — Lo Standard AAA Moderno

Il **TAA** è l'architettura dominante nell'industria videoludica contemporanea (Unreal Engine, Decima, Frostbite, id Tech, RE Engine) perché risolve contemporaneamente **aliasing geometrico**, **specular aliasing** e **alpha-test aliasing** in Deferred Rendering, ammortizzando il costo del supersampling **nel tempo** invece che nello spazio.

### I 5 Pilastri Fondamentali di un TAA Production-Ready

#### 1. Sub-Pixel Camera Jittering (Sequenza di Halton)
A ogni frame $t$, la matrice di proiezione viene traslata di un offset sub-pixel $(\Delta x_t, \Delta y_t) \in [-0.5, +0.5]$ pixel (in NDC: $\pm 1/\text{Width}, \pm 1/\text{Height}$):

```cpp
// Sequenza di Halton base 2 e base 3 (8 o 16 campioni ciclici, bassa discrepanza)
float halton(uint32_t index, uint32_t base) {
    float f = 1.0f, r = 0.0f;
    while (index > 0) {
        f /= float(base);
        r += f * float(index % base);
        index /= base;
    }
    return r;
}
// Applicazione alla matrice di proiezione (column-major)
proj[2][0] += (halton(frameIdx % 16 + 1, 2) - 0.5f) * (2.0f / width);
proj[2][1] += (halton(frameIdx % 16 + 1, 3) - 0.5f) * (2.0f / height);
```
> **Importante**: per compensare il leggero blur del TAA sulle texture, i motori applicano un **MipMap Bias negativo** (es. `mipBias = -0.5` o `-log2(upscaleRatio)`).

#### 2. Velocity Vectors (Motion Vectors)
Per trovare dove si trovava il pixel corrente nel frame precedente $t-1$, durante il G-Buffer pass si calcola per ogni vertice la posizione **unjittered** in clip space al frame corrente $\mathbf{p}_t$ e al frame precedente $\mathbf{p}_{t-1}$ (usando la `prevModelMatrix` per oggetti rigidi e i `prevBoneMatrices` per mesh skippate/animate):

$$\mathbf{v}_{\text{uv}} = \text{NDCtoUV}\left(\frac{\mathbf{p}_t.\text{xy}}{\mathbf{p}_t.w}\right) - \text{NDCtoUV}\left(\frac{\mathbf{p}_{t-1}.\text{xy}}{\mathbf{p}_{t-1}.w}\right)$$

> **Velocity Dilation**: per evitare bordi seghettati su oggetti in movimento, durante il TAA si seleziona il vettore velocità del pixel **più vicino alla camera** (min depth / max reverse-Z) nella finestra `3x3` circostante!

#### 3. History Reprojection con Filtro Bicubico Catmull-Rom (5-Tap)
Campionare il buffer di storia `historyTex` a `uv - velocity` con filtraggio **bilineare** introduce una sfocatura cumulativa devastante a ogni frame in movimento (perché la media bilineare ripetuta converge a una gaussiana sempre più larga).
Per preservare la nitidezza, la storia viene campionata con un **filtro bicubico Catmull-Rom** (ottimizzato in **5 texture fetch bilineari** invece di 16 tap scalari, trucco di *Filmic SMAA / Jorge Jimenez*).

#### 4. Neighborhood Clamping & Variance Clipping in Spazio YCoCg (Anti-Ghosting)
Cosa succede se un oggetto si sposta rivelando uno sfondo che nel frame $t-1$ era nascosto (**disocclusione**), oppure cambia luce all'improvviso? La storia riproiettata conterrà il colore del vecchio oggetto, creando una scia chiamata **Ghosting**.

Soluzione (Brian Karis — UE4 & Marco Salvi — NVIDIA GDC 2016):
1. Converte i 9 pixel dell'intorno `3x3` del frame corrente in spazio **YCoCg** (luminanza + crominanza ortogonale, molto più stretto di RGB).
2. Calcola media $\boldsymbol{\mu}$ e deviazione standard $\boldsymbol{\sigma}$ dell'intorno `3x3`:
   $$\boldsymbol{\mu} = \frac{1}{9}\sum_{i=1}^9 \mathbf{c}_i, \qquad \boldsymbol{\sigma} = \sqrt{\frac{1}{9}\sum_{i=1}^9 \mathbf{c}_i^2 - \boldsymbol{\mu}^2}$$
3. Costruisce il bounding box statistico (*Variance Clipping*, $\gamma \in [1.0, 1.25]$):
   $$\mathbf{c}_{\min} = \boldsymbol{\mu} - \gamma \boldsymbol{\sigma}, \qquad \mathbf{c}_{\max} = \boldsymbol{\mu} + \gamma \boldsymbol{\sigma}$$
4. Invece di un semplice `clamp(history, cMin, cMax)` (che schiaccia i colori sugli spigoli del cubo), esegue un **Clip lungo il segmento** tra `history` e $\boldsymbol{\mu}$ fino alla superficie dell'AABB. Questo elimina quasi del tutto il ghosting preservando la stabilità temporale.

#### 5. Accumulation & Luminance Weighting (HDR)
Per prevenire il *flickering* su pixel HDR luminosi, il blending finale (`alpha ≈ 0.05 – 0.1`, ovvero 90–95% storia + 5–10% frame corrente) viene eseguito in spazio **Reinhard-tonemapped** (o Karis-weighted) e poi riconvertito in HDR lineare:

```glsl
vec3 tonemapKaris(vec3 c) { return c / (1.0 + max(c.r, max(c.g, c.b))); }
vec3 invTonemapKaris(vec3 c) { return c / max(1e-4, 1.0 - max(c.r, max(c.g, c.b))); }

vec3 resolved = invTonemapKaris(mix(tonemapKaris(clippedHistory), tonemapKaris(current), blendFactor));
```

---

## 5. Temporal Upscaling: FSR 2/3, DLSS 2/3/3.5 e XeSS

Se il TAA accumula campioni sub-pixel jitterati su più frame a risoluzione nativa, cosa succede se renderizziamo il frame corrente a risoluzione inferiore (es. `1280x720`) e accumuliamo i campioni jitterati direttamente in un **History Buffer a risoluzione nativa** (`2560x1440` o `3840x2160`)?

Nasce il **Temporal Upscaling (Super Resolution)**: ricostruzione di immagini ad alta risoluzione sfruttando l'informazione temporale sub-pixel di più frame!

| Tecnologia | Vendor / Hardware | Algoritmo Core | Maschere & Input Richiesti | Funzionalità Extra |
| :--- | :--- | :--- | :--- | :--- |
| **AMD FSR 2 / 3** | Cross-vendor (tutto: AMD, NVIDIA, Intel, Console) | Analitico (Compute Shaders): accumulo Lanczos-like, disocclusion detection basata su depth/velocity, locking temporale | Color (HDR), Depth, Motion Vectors, **Reactive Mask** (particelle/trasparenze), **Transparency & Composition Mask** | **RCAS** (Robust Contrast Adaptive Sharpening), **FSR 3 Optical Flow Frame Generation** |
| **NVIDIA DLSS 2 / 3 / 3.5** | NVIDIA RTX (Tensor Cores) | Rete Neurale Convoluzionale / Autoencoder addestrata offline su frame 16K SSAA | Color (HDR), Depth, Motion Vectors, Exposure | **DLSS 3**: Frame Generation (Optical Flow Accelerator + AI); **DLSS 3.5**: **Ray Reconstruction** (Neural Denoiser RT) |
| **Intel XeSS** | Intel Arc (**XMX** hardware) + fallback **DP4a** (tutto) | Rete Neurale (autoencoder) con kernel accelerati XMX o istruzioni int8 `DP4a` | Color (HDR), Depth, Motion Vectors, Exposure | Supporto multi-vendor con qualità superiore su Intel Arc |
| **Unreal TSR** | Cross-vendor (built-in UE5) | Analitico avanzato (evoluzione di TAAU) con tracking anti-flicker dedicato | Color, Depth, Velocity, Translucency | Integrato nativamente nella pipeline Nanite/Lumen |

### Perché la *Reactive Mask* è Essenziale nell'Upscaling Temporale?
Effetti privi di vettori di moto affidabili — come **particelle trasparenti**, **acqua animata da UV scrolling**, **schermi TV/ologrammi animati** o **riflessi planari** — non scrivono nel depth/velocity buffer. Senza una **Reactive Mask** (che indica all'upscaler di ridurre drasticamente il peso della storia su quei pixel), particelle e schermi animati lascerebbero scie di ghosting inaccettabili.

### Regola d'Oro per il MipMap Bias con Upscaling
Quando si renderizza a risoluzione interna $R_{\text{render}}$ per upscalare a $R_{\text{display}}$, le derivate screen-space `dFdx`/`dFdy` sono più grandi di un fattore $R_{\text{display}} / R_{\text{render}}$, facendo scegliere mipmap troppo sfocati. È obbligatorio applicare:

$$\text{MipBias} = -\log_2\left(\frac{R_{\text{display}}}{R_{\text{render}}}\right)$$

(es. per Performance Mode 2x: $\text{MipBias} = -1.0$), così le texture mantengono il dettaglio della risoluzione target che l'upscaler ricostruirà nel tempo.
