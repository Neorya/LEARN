# 02 — Post-Processing HDR: Pyramidal Bloom, Bokeh DoF, Per-Object Motion Blur & Hi-Z Stochastic SSR

---

## 1. L'Architettura di una Pipeline di Post-Processing HDR

In un motore PBR moderno, la passata di lighting scrive in un **HDR Scene Color Buffer** in formato `R11G11B10_FLOAT` (32 bit/pixel, banda dimezzata, niente alpha) oppure `RGBA16F` (64 bit/pixel, se serve alpha o precisione extra), contenente **radianza lineare** $[0, +\infty)$.

L'ordine corretto degli stadi di post-processing è fisicamente e matematicamente critico:

```text
HDR Lighting Buffer (Linear, Jittered)
  ├──► Hi-Z Depth Pyramid Generation
  ├──► Hi-Z Stochastic SSR (composite in HDR Linear)
  ├──► TAA / Temporal Upscaling (FSR 2 / DLSS / XeSS)  [in Linear HDR!]
  ├──► Bokeh Depth of Field (in Linear HDR)
  ├──► Per-Object Motion Blur (in Linear HDR)
  ├──► Auto-Exposure / Luminance Histogram (Compute Shader)
  ├──► Pyramidal Bloom (Downsample + Upsample in Linear HDR)
  ├──► Tone Mapping (ACES Filmic / AgX) + Color Grading (3D LUT)
  ├──► Vignette / Chromatic Aberration / Film Grain (LDR / Display Space)
  └──► OETF sRGB / PQ ST.2084 Output -> Swapchain
```

> **Perché il Bloom, il DoF e il Motion Blur DEVONO avvenire in spazio Lineare HDR *prima* del Tone Mapping?**
> Una lampada o un riflesso solare con radianza `100.0` (20x più luminosa del muro circostante `1.0`), sfocata su un disco bokeh di 10 pixel, produce un disco luminoso (`~10.0`) che poi il tone mapper comprime morbidamente verso il bianco. Se applicassi DoF o Bloom *dopo* il tone mapping (in LDR `[0, 1]`), la lampada varrebbe solo `1.0` e il bokeh/bloom apparirebbe spento, piatto e innaturale.

---

## 2. Pyramidal Bloom — Tecnica *Call of Duty: Advanced Warfare* (Jorge Jimenez, SIGGRAPH 2014)

### Il Problema del Bloom Classico (Threshold + Gaussian Blur)
Il vecchio bloom faceva:
1. Hard threshold (`color > 1.0 ? color : 0.0`).
2. Separable Gaussian blur a 1 risoluzione.

Difetti fatali:
- **Temporal Flickering / Firefly**: un singolo pixel speculare molto luminoso (es. `1000.0`) che entra ed esce tra due frame crea un lampo accecante pulsante.
- **Halo troppo stretto o costoso**: un raggio ampio richiede decine di tap per pixel.
- **Discontinuità di soglia**: l'hard threshold crea bordi netti attorno agli oggetti semi-luminosi.

### L'Algoritmo Piramidale di CoD: Advanced Warfare

Jorge Jimenez ha introdotto lo standard moderno (oggi usato in Unreal Engine, Unity URP/HDRP, Godot 4, Frostbite): una **piramide di mipmap (tipicamente 5–7 livelli)** con **downsample personalizzato a 13 tap** e **upsample progressivo con filtro a tenda 3x3**.

#### Fase A: Downsample a 13 Tap + Karis Average (Anti-Firefly)
Per passare da mip $i$ a mip $i+1$, il filtro campiona **13 texel** (sfruttando il filtraggio bilineare hardware) organizzati in **5 quadrati sovrapposti 2x2**:
- 1 quadrato centrale (peso `0.5`)
- 4 quadrati d'angolo (peso `0.125` ciascuno)

```text
a . b . c
. d . e .
f . g . h
. i . j .
k . l . m
```
Dove i 5 gruppi `2x2` sono:
- `G0 = (d, e, i, j)` (peso `0.5`)
- `G1 = (a, b, f, g)` (peso `0.125`)
- `G2 = (b, c, g, h)` (peso `0.125`)
- `G3 = (f, g, k, l)` (peso `0.125`)
- `G4 = (g, h, l, m)` (peso `0.125`)

**Trucco fondamentale (solo sul primo passaggio Mip 0 → Mip 1)**: per uccidere definitivamente i *firefly* (sub-pixel speculari da `10000.0` che pulsano), si pesa ciascuno dei 5 gruppi tramite la **Media di Karis** (*inverse luminance weighting*):

$$w_k = \frac{1}{1 + \text{luma}(\mathbf{c}_k)}, \qquad \mathbf{c}_{\text{out}} = \frac{\sum_{k=0}^{4} p_k w_k \mathbf{c}_k}{\sum_{k=0}^{4} p_k w_k}$$

Così un singolo pixel esplosivo contribuisce in modo limitato senza creare lampi temporali, mentre un'intera area luminosa preserva la propria energia.

#### Fase B: Upsample Progressivo con Filtro a Tenda 3x3 (9-Tap Tent Filter)
Si risale dal mip più piccolo ($N-1$) fino a Mip 1, sommando (*additive blending*) il livello upsamplato al livello corrente tramite un filtro a tenda `3x3` (raggio scalato in unità di filtro):

$$\mathbf{K}_{\text{tent}} = \frac{1}{16} \begin{bmatrix} 1 & 2 & 1 \\ 2 & 4 & 2 \\ 1 & 2 & 1 \end{bmatrix}$$

```glsl
// CoD:AW Upsample 3x3 Tent Filter (additive blend su mip[i-1])
vec3 upsampleTent(sampler2D srcTex, vec2 uv, vec2 texelSize, float filterRadius) {
    vec2 d = texelSize * filterRadius;
    vec3 s = texture(srcTex, uv + vec2(-d.x,  d.y)).rgb * 1.0;
    s     += texture(srcTex, uv + vec2( 0.0,  d.y)).rgb * 2.0;
    s     += texture(srcTex, uv + vec2( d.x,  d.y)).rgb * 1.0;
    s     += texture(srcTex, uv + vec2(-d.x,  0.0)).rgb * 2.0;
    s     += texture(srcTex, uv                   ).rgb * 4.0;
    s     += texture(srcTex, uv + vec2( d.x,  0.0)).rgb * 2.0;
    s     += texture(srcTex, uv + vec2(-d.x, -d.y)).rgb * 1.0;
    s     += texture(srcTex, uv + vec2( 0.0, -d.y)).rgb * 2.0;
    s     += texture(srcTex, uv + vec2( d.x, -d.y)).rgb * 1.0;
    return s * (1.0 / 16.0);
}
```

#### Fase C: Composizione Finale Energy-Conserving
Invece di una soglia brusca e somma additiva arbitraria, il bloom fisicamente plausibile (che simula lo *scattering* nella lente e nella cornea) fonde l'immagine originale con la piramide upsamplata tramite **interpolazione lineare** con un fattore molto piccolo (`bloomStrength ≈ 0.04` — 4% di energia diffusa):

```glsl
vec3 finalHDR = mix(sceneHDR, bloomMip0, bloomStrength);
```

Questo garantisce **conservazione dell'energia** e un glow morbidissimo su più scale spaziali contemporaneamente (nucleo stretto ad alta frequenza + alone ampio a bassa frequenza) in meno di **0.3 ms** a 1440p.

---

## 3. Bokeh Depth of Field (Profondità di Campo Fisica)

### Equazione della Lente Sottile e Circle of Confusion (CoC)
Un punto a distanza $z$ dalla camera, con piano di messa a fuoco a distanza $z_f$, lunghezza focale $f$ e numero f-stop $N$ (diametro apertura $A = f / N$), produce sul sensore un disco sfocato chiamato **Circle of Confusion (CoC)** di diametro:

$$\text{CoC}(z) = \left| \frac{A \cdot f}{z_f - f} \cdot \frac{z - z_f}{z} \right| = \frac{f^2}{N (z_f - f)} \cdot \frac{|z - z_f|}{z}$$

In shader si utilizza spesso un **CoC con segno** (`signedCoC`):
- `signedCoC < 0`: **Near Field** (oggetti davanti al piano focale — devono "sbordare" sopra lo sfondo a fuoco!).
- `signedCoC == 0`: **In-Focus** (a fuoco).
- `signedCoC > 0`: **Far Field** (oggetti dietro il piano focale — NON devono contaminare un oggetto in primo piano a fuoco!).

### Architettura Gather-Based a Campi Separati (Near / Far Field)
Un blur naive sul buffer colore produce artefatti di **color bleeding** (un oggetto sfocato sullo sfondo sanguina sopra il bordo nitido di un personaggio in primo piano). La pipeline AAA risolve il problema in 4 passaggi:

1. **CoC Calculation & Downsample (Half-Res)**: calcola `signedCoC` dal depth buffer e genera una **Tile Max Near CoC** dilatata (perché il *near field* si espande verso l'esterno oltre i propri bordi geometrici).
2. **Far Field Gather**: campiona su un disco (spirale di Vogel o kernel poligonale esagonale/ottagonale per simulare le lamelle del diaframma), **pesando i campioni solo se hanno `depth >= centerDepth`** (o `farCoC > 0`) così lo sfondo non sanguina sul primo piano.
3. **Near Field Gather**: usa il raggio del **Dilated Max Near CoC** per sfocare gli oggetti vicini e calcolare un alpha di copertura morbido (`nearAlpha`) che permette al bordo sfocato di sovrapporsi realisticamente allo sfondo a fuoco.
4. **Composite**: ricombina `FarField`, `InFocus (Full-Res)` e `NearField` usando `nearAlpha` e `farCoC`.

> **Gather vs Scatter**: il *Gather* (ogni pixel legge il proprio intorno) è veloce e deterministico, ideale per 60+ FPS; lo *Scatter* (ogni pixel luminoso proietta uno sprite bokeh additivo tramite compute/instancing) produce dischi bokeh perfetti su sorgenti puntiformi ma soffre di *overdraw* enorme quando molti pixel sono fuori fuoco. I motori moderni usano spesso approcci **ibridi** (Gather per la scena + Scatter solo per i pixel con luminanza molto alta).

---

## 4. Per-Object Motion Blur (McGuire et al. 2012 — Reconstruction Filter)

Il solo **Camera Motion Blur** (calcolato riproiettando il depth buffer con la matrice View-Projection precedente) fallisce su oggetti in movimento rapido (es. una spada che fende l'aria o le ruote di un'auto). Serve il **Per-Object Motion Blur**, basato sul **Velocity Buffer** (vettori di moto screen-space `RG16F` prodotti durante il G-Buffer pass, esattamente gli stessi usati dal TAA!).

### Pipeline a 3 Passaggi (A Reconstruction Filter for Plausible Motion Blur)
1. **Tile Max Velocity**: divide lo schermo in tile `K x K` (es. `20x20` pixel, dove $K$ è il raggio massimo di blur) e trova il vettore velocità di modulo massimo in ogni tile.
2. **Neighbor Max Velocity**: per ogni tile, prende il massimo tra la tile stessa e le sue 8 vicine `3x3`. Questo garantisce che un oggetto veloce possa sfocare anche sui pixel di sfondo immediatamente adiacenti alla sua sagoma.
3. **Reconstruction Gather Pass**: per ogni pixel $X$, campiona lungo la direzione del `NeighborMaxVelocity` (con jitter per-pixel per trasformare il banding in rumore facilmente filtrabile). Ogni campione $Y$ contribuisce con un peso fisico che combina:
   - **Soft Depth Comparison** (`softDepthCompare`): un oggetto veloce in primo piano sfoca sopra lo sfondo; uno sfondo fermo non sfoca sopra un oggetto in primo piano.
   - **Cone & Cylinder Falloff**: il contributo decade con la distanza $\|X - Y\|$ rispetto alla velocità locale $\|v(Y)\|$ e $\|v(X)\|$.

---

## 5. Screen Space Reflections (SSR) & Hi-Z Stochastic SSR

Le **Screen Space Reflections (SSR)** sfruttano il G-Buffer (Normali, Roughness, Depth) e il colore della scena del frame precedente (o corrente pre-trasparenze) per tracciare raggi riflessi **direttamente nello spazio schermo**, ottenendo riflessi locali dettagliati e gratuiti rispetto al Ray Tracing hardware.

### 5.1 Linear Raymarching & Binary Refinement (SSR Classico)
Dato un punto $\mathbf{P}_v$ in View Space e il raggio riflesso $\mathbf{R}_v = \text{reflect}(\mathbf{V}_v, \mathbf{N}_v)$:
1. Si proiettano inizio e fine del raggio in Screen Space `(u, v, z)`.
2. Si avanza a passi lineari (preferibilmente in screen-space con **DDA** per non saltare pixel né sovracampionare la stessa cella).
3. Quando `rayDepth > sampledSceneDepth` (con un piccolo spessore `thickness` per evitare di colpire oggetti lontanissimi dietro una parete sottile), si rileva un'intersezione e si esegue una **ricerca binaria** (4–6 iterazioni) per raffinare il punto di contatto.

### 5.2 Accelerazione con Hierarchical-Z (Hi-Z) Depth Pyramid
Il raymarching lineare richiede 64–128 passi per coprire lunghi riflessi e può mancare geometrie sottili. **Hi-Z SSR** costruisce una piramide mipmap del depth buffer memorizzando in ogni mip il **valore minimo di profondità** (il punto più vicino alla camera nel blocco `2x2` — o il massimo in Reverse-Z!).

L'algoritmo di traversal (Uludag, *GPU Pro 5*):
- Inizia a livello mip `0` (o `2`), avanza fino al bordo della cella corrente del livello mip `level`.
- Se il raggio è **davanti** alla profondità della cella (`rayZ < cellMinZ`), significa che l'intera regione `2^level x 2^level` è vuota davanti al raggio! Si **sale di livello** (`level++`) raddoppiando istantaneamente la lunghezza del passo!
- Se il raggio interseca la profondità della cella (`rayZ >= cellMinZ`), si **scende di livello** (`level--`) per ispezionare con maggiore precisione, senza avanzare oltre l'intersezione.
- Quando si raggiunge `level == 0` con intersezione valida, si ha un **hit esatto garantito** in soli 15–30 iterazioni su tutto lo schermo!

### 5.3 Stochastic SSR (Stachowiak, SIGGRAPH 2015 — *Frostbite*)
Le superfici reali non sono specchi perfetti (`roughness > 0`). Lo **Stochastic SSR** integra le riflessioni fisicamente con il modello PBR GGX:
1. **GGX VNDF Importance Sampling**: invece di un solo raggio speculare perfetto, genera 1 raggio (a metà risoluzione) campionato stocasticamente dal lobo **GGX** in base alla `roughness` locale (usando sequenze Blue Noise per distribuire l'errore ad alta frequenza).
2. **BRDF-Weighted Spatial Reuse (Resolve Pass)**: ogni pixel raccoglie i risultati di 4–9 vicini, ripesandoli con la **PDF del proprio lobo BRDF GGX** (*Importance Resampling*). Un raggio colpito da un pixel vicino è valido anche per me se il suo angolo rientra nel mio lobo di roughness!
3. **Temporal Accumulation + Variance Clamping**: accumula nel tempo con reprojection usando la **profondità del punto riflesso (virtual hit depth)** — e non solo la profondità della superficie — per evitare lo scia-effetto (*parallax swimming*) sui riflessi di specchi piatti!
4. **Fallback Graceful**: quando il raggio esce dallo schermo, punta verso la camera o colpisce il retro di una superficie (*back-face / occlusion miss*), si effettua un fade morbido verso le **Reflection Probes / IBL Cubemap** (o Hardware RT Reflections).
