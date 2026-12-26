# 01 — Textures, Compressione Hardware (BCn/ASTC), Sampling, Mipmapping & Triplanar Mapping

---

## 1. Perché la Compressione delle Texture è Obbligatoria su GPU

Una texture `4096 x 4096` non compressa in formato `RGBA8` occupa:

$$4096 \times 4096 \times 4\text{ byte} = 67\,108\,864\text{ byte} = 64\text{ MiB}$$

Con la catena di mipmap (+33%), una singola mappa sale a **85.3 MiB**. In una scena AAA con centinaia di materiali PBR (Albedo, Normal, ORM — Occlusion/Roughness/Metallic, Emissive), texture non compresse saturerebbero istantaneamente sia la **VRAM** sia — fattore ancora più critico — la **banda di memoria (memory bandwidth)** e le **cache L1/L2 delle Texture Mapping Unit (TMU)**.

A differenza di PNG o JPEG (che richiedono decompressione sequenziale dell'intera immagine su CPU prima dell'upload in VRAM), i formati **Block Compression (BCn)** e **ASTC** sono progettati per:
1. **Accesso casuale O(1)** a qualunque texel `(u, v)` direttamente in hardware dentro la TMU.
2. **Tasso di compressione fisso** (fixed bit-rate per blocco di pixel, tipicamente blocchi `4x4`).
3. **Decompressione on-the-fly** nella cache texture, mantenendo i dati compressi sia in VRAM che lungo il bus di memoria.

---

## 2. Formati BCn (DirectX / Vulkan / Desktop GPU) e ASTC (Mobile & Moderno)

Tutti i formati **BC1–BC7** (noti anche come DXTC / S3TC / RGTC / BPTC in OpenGL/Vulkan) comprimono blocchi di **4x4 texel (16 pixel)** in **8 byte (4 bpp — bit per pixel)** oppure **16 byte (8 bpp)**.

### Tabella Comparativa dei Formati BC1–BC7

| Formato | OpenGL/Vulkan | Dimensione blocco 4x4 | Bit/Pixel (bpp) | Canali | Precisione & Caratteristiche | Uso Tipico in Produzione |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **BC1** | DXT1 | 8 byte | 4 bpp | RGB (+1-bit Alpha opz.) | 2 endpoint RGB565 + indici 2-bit (4 colori) | Albedo opache legacy, maschere semplici |
| **BC2** | DXT3 | 16 byte | 8 bpp | RGBA | RGB come BC1 + Alpha esplicito 4-bit per pixel | Quasi obsoleto (transizioni alpha nette) |
| **BC3** | DXT5 | 16 byte | 8 bpp | RGBA | RGB come BC1 + Alpha interpolato (2 endpoint 8-bit + indici 3-bit) | Albedo con alpha morbido (legacy) |
| **BC4** | RGTC1 | 8 byte | 4 bpp | R (1 canale) | 2 endpoint 8-bit + indici 3-bit (8 livelli interpolati) | Heightmap, Roughness, AO, Metallic singoli |
| **BC5** | RGTC2 | 16 byte | 8 bpp | RG (2 canali) | Due blocchi BC4 indipendenti (X e Y alta precisione) | **Tangent-Space Normal Maps** (Z ricostruito: $z = \sqrt{1 - x^2 - y^2}$) |
| **BC6H** | BPTC_FLOAT | 16 byte | 8 bpp | RGB (HDR Float16) | Half-float 16-bit signed/unsigned, fino a 14 modalità di partizione | **HDR Environment Maps, Lightmaps, Skybox** |
| **BC7** | BPTC_UNORM | 16 byte | 8 bpp | RGB / RGBA | 8 modalità (1–3 partizioni), endpoint ad alta precisione, opz. alpha separato | **Standard moderno AAA** per Albedo sRGB, RGBA e PBR packed |

### Come Funziona la Compressione a Blocchi (Esempio BC1 vs BC7)

In **BC1**, ogni blocco `4x4` memorizza due colori estremi (*endpoints*) $c_0$ e $c_1$ in formato `RGB565` (16 bit ciascuno = 32 bit totali). L'hardware genera due colori intermedi per interpolazione lineare lungo il segmento in spazio RGB:

$$c_2 = \frac{2}{3} c_0 + \frac{1}{3} c_1, \qquad c_3 = \frac{1}{3} c_0 + \frac{2}{3} c_1$$

I restanti 32 bit contengono **16 indici da 2 bit** (uno per texel) che selezionano $\{c_0, c_1, c_2, c_3\}$. Il limite di BC1 è che tutti i 16 pixel del blocco devono giacere su una singola retta nello spazio RGB: se un blocco contiene contemporaneamente un bordo rosso e uno verde, si verificano gravi artefatti di *color bleeding* e *blocking*.

**BC7** risolve questo problema introducendo **partizioni geometriche (subset)**: un blocco `4x4` può essere suddiviso in 2 o 3 regioni (es. diagonale, verticale, angolare) ciascuna con la propria coppia di endpoint, scegliendo dinamicamente tra **8 modalità** per ottimizzare il rapporto precisione-endpoint vs precisione-indici. Inoltre BC7 gestisce correttamente **sRGB** (decodifica hardware lineare *dopo* la decompressione degli endpoint).

### Perché le Normal Map usano BC5 (e NON BC1/BC3)?

In BC1/BC3 i canali R, G, B sono compressi insieme su un'unica retta 3D e con soli 5 bit per R e B (RGB565). Questo introduce artefatti di quantizzazione visibilissimi sui riflessi speculari PBR. Con **BC5**:
- I canali `X` e `Y` della normale in tangent space sono memorizzati in due canali 8-bit completamente indipendenti (indici da 3 bit = 8 livelli per canale).
- Il canale `Z` (sempre positivo in tangent space) viene ricostruito nello shader con una sola istruzione:

```glsl
vec3 decodeNormalBC5(vec2 rg) {
    vec2 xy = rg * 2.0 - 1.0;
    float z = sqrt(max(0.0, 1.0 - dot(xy, xy)));
    return vec3(xy, z);
}
```

### ASTC (Adaptive Scalable Texture Compression)

Sviluppato da ARM e adottato da Vulkan, OpenGL ES 3.2, Metal e GPU mobile/desktop moderne (Apple Silicon, Qualcomm Adreno, ARM Mali, Intel Arc), **ASTC** supera il vincolo fisso `4x4`:
- Ogni blocco occupa sempre **128 bit (16 byte)**, ma la dimensione del blocco può variare da **`4x4` (8.0 bpp, qualità massima)** fino a **`12x12` (0.89 bpp, compressione estrema)**, inclusi blocchi 3D (es. `4x4x4` per texture volumetriche).
- Supporta nativamente 1, 2, 3 o 4 canali, sRGB, HDR e Dual-Plane (es. per normal map o alpha decorrelato).

---

## 3. Teorema di Nyquist-Shannon, Aliasing di Texture e Moiré

Quando una texture ad alta frequenza (es. una scacchiera, una griglia metallica o mattoni distanti) viene proiettata su pochi pixel dello schermo, la frequenza spaziale del segnale supera la **frequenza di Nyquist** della griglia di pixel:

$$f_{\text{signal}} > f_{\text{Nyquist}} = \frac{1}{2} f_{\text{sampling}}$$

Le alte frequenze non campionabili si "ripiegano" (*folding*) nello spettro visibile come false basse frequenze: nascono **pattern di Moiré** e **shimmering / sparkling temporale** appena la camera si muove di una frazione di pixel.

Per eliminare l'aliasing in fase di minificazione, è necessario applicare un **filtro passa-basso (pre-filtering)** proporzionale all'impronta (*footprint*) del pixel proiettato nello spazio UV della texture. Calcolare l'integrale esatto dell'impronta al volo per ogni pixel sarebbe proibitivo: la soluzione hardware universale è il **Mipmapping**.

---

## 4. Mipmapping, Derivate Screen-Space (`dFdx`/`dFdy`) e Pixel Quads

Una **mipmap chain** (dal latino *multum in parvo*) è una piramide pre-calcolata di versioni dimezzate della texture: livello 0 ($N \times N$), livello 1 ($N/2 \times N/2$), ..., livello $\log_2 N$ ($1 \times 1$).

### Overhead di Memoria
La somma geometrica delle aree dei mipmap è:

$$\sum_{i=0}^{\infty} \left(\frac{1}{4}\right)^i = 1 + \frac{1}{4} + \frac{1}{16} + \dots = \frac{1}{1 - 1/4} = \frac{4}{3}$$

Quindi una catena completa di mipmap aumenta l'occupazione di memoria di esattamente **+33.3%**, ma migliora drasticamente la **coerenza della cache texture** (poiché oggetti lontani campionano livelli piccoli che stanno interamente in L1).

> **Nota sulla generazione dei mipmap**: un semplice **box filter** (`2x2` media) introduce attenuazione eccessiva o aliasing residuo; in produzione si preferiscono filtri **Kaiser** o **Lanczos** in **spazio lineare** (mai mediare valori sRGB direttamente, altrimenti le texture lontane si scuriscono!). Per le **Normal Map** e le **Roughness Map**, mediare le normali riduce la lunghezza del vettore medio $\|\bar{\mathbf{n}}\| < 1$: questo segnale di varianza deve essere convertito in un incremento della Roughness del mipmap corrispondente (**Toksvig / LEAN / Kaplanyan Normal-to-Roughness Filtering**) per evitare che gli oggetti lontani diventino artificialmente lucidi o "scintillanti".

### Come la GPU Calcola il Livello Mip (LOD): i 2x2 Pixel Quads

Le GPU eseguono sempre i Fragment Shader a gruppi di **2x2 pixel adiacenti** chiamati **Pixel Quads** (anche sui bordi dei triangoli, usando *helper lanes* scartati prima del blending). Questo permette alle ALU di calcolare le **derivate parziali screen-space** con una singola sottrazione tra lane adiacenti nel warp/wavefront:

$$\frac{\partial \mathbf{u}}{\partial x} = \texttt{dFdx}(\mathbf{u}), \qquad \frac{\partial \mathbf{u}}{\partial y} = \texttt{dFdy}(\mathbf{u})$$

Moltiplicando per la risoluzione della texture $(W, H)$, otteniamo i vettori del footprint in texel:

$$\mathbf{J}_x = \left(W \frac{\partial u}{\partial x},\; H \frac{\partial v}{\partial x}\right), \qquad \mathbf{J}_y = \left(W \frac{\partial u}{\partial y},\; H \frac{\partial v}{\partial y}\right)$$

Il filtro **Trilineare** (isotropico) sceglie il livello di dettaglio $\lambda$ (LOD) in base alla norma massima (o alla lunghezza del lato maggiore):

$$\rho = \max\left(\|\mathbf{J}_x\|_2,\; \|\mathbf{J}_y\|_2\right), \qquad \lambda = \log_2(\rho)$$

Il sampler campiona i due livelli interi $\lfloor \lambda \rfloor$ e $\lceil \lambda \rceil$ con filtraggio bilineare (4 texel ciascuno) e li interpola linearmente usando $\text{fract}(\lambda)$ (totale: 8 texel).

> **Trappola classica nei Compute Shader e nei Branch Divergenti**:
> 1. Nei **Compute Shader** non esistono 2x2 pixel quads automatici, quindi `texture()` (LOD implicito) non è disponibile: occorre usare `textureLod()` o `textureGrad()` calcolando analiticamente le derivate.
> 2. Se un `if` divergente separa i 4 pixel di un quad e solo alcuni chiamano `texture()`, le derivate `dFdx`/`dFdy` risultano corrotte (causando seam visibili o mip errati). Usare `textureGrad()` calcolando `dFdx`/`dFdy` *fuori* dal branch!

---

## 5. Filtraggio Anisotropico (AF)

Quando una superficie (es. una strada o un pavimento) viene osservata ad **angolo radente (grazing angle)**, un pixel quadrato sullo schermo si proietta nello spazio UV come un **trapezio molto allungato** (approssimato da un'ellisse con asse maggiore $\rho_{\max}$ e asse minore $\rho_{\min}$, con $\rho_{\max} \gg \rho_{\min}$).

- Il **filtraggio trilineare isotropico** sceglie $\lambda = \log_2(\rho_{\max})$: questo previene l'aliasing lungo l'asse lungo, ma **sfoca eccessivamente** la texture lungo l'asse corto (il pavimento diventa una poltiglia sfocata a pochi metri dalla camera).
- Il **filtraggio anisotropico (2x, 4x, 8x, 16x)** sceglie invece il livello mip basato sull'**asse minore** $\rho_{\min}$:

$$N_{\text{aniso}} = \min\left(\left\lceil \frac{\rho_{\max}}{\rho_{\min}} \right\rceil,\; N_{\max}\right), \qquad \lambda_{\text{aniso}} = \log_2\left(\frac{\rho_{\max}}{N_{\text{aniso}}}\right)$$

e distribuisce $N_{\text{aniso}}$ campioni trilineari equidistanti lungo l'asse maggiore dell'ellisse (approssimazione hardware del filtro teoricamente ottimale **EWA — Elliptical Weighted Average** di Heckbert). Con `16x AF` il costo prestazionale sulle GPU moderne è trascurabile rispetto all'enorme guadagno di nitidezza sulle superfici oblique.

---

## 6. Triplanar Mapping & Triplanar Normal Mapping

Su terreni procedurali, pareti rocciose verticali, grotte (Marching Cubes / Voxel) o mesh senza coordinate UV pulite, la proiezione UV planare causa grave **texture stretching** sui pendii ripidi.

Il **Triplanar Mapping** proietta la texture lungo i tre assi cardinali del mondo (`YZ`, `XZ`, `XY`) e fonde i tre risultati usando pesi derivati dalla normale geometrica in world-space $\mathbf{N}_w$:

```glsl
vec3 computeTriplanarWeights(vec3 worldNormal, float sharpness) {
    vec3 w = pow(abs(worldNormal), vec3(sharpness));
    return w / max(w.x + w.y + w.z, 1e-5);
}
```

### Il Problema delle Normal Map in Triplanar Mapping

Fondere tre *albedo* con `albedoX * w.x + albedoY * w.y + albedoZ * w.z` funziona banalmente. Ma per le **Normal Map** (che sono in *tangent space* locale di ciascuna proiezione), fare una media naive o ruotarle in modo errato produce normali invertite sulle facce negative (`-X`, `-Y`, `-Z`) e appiattimento del rilievo sulle zone di transizione.

La soluzione di riferimento industriale (Ben Golus, *Normal Mapping for a Triplanar Shader*) usa il **Whiteout Blending** (o **RNM — Reoriented Normal Mapping**) applicato a ciascuno dei 3 piani, tenendo conto del segno dell'asse:

```glsl
// Whiteout Triplanar Normal Mapping (World Space)
vec3 sampleTriplanarNormal(sampler2D normalMap, vec3 worldPos, vec3 worldNormal, float scale, float sharpness) {
    vec3 blend = pow(abs(worldNormal), vec3(sharpness));
    blend /= max(blend.x + blend.y + blend.z, 1e-5);

    // Coordinate UV per i 3 piani (con correzione flip opzionale per coerenza)
    vec2 uvX = worldPos.zy * scale;
    vec2 uvY = worldPos.xz * scale;
    vec2 uvZ = worldPos.xy * scale;

    // Decode normali tangent-space [-1, 1]
    vec3 tnormalX = texture(normalMap, uvX).xyz * 2.0 - 1.0;
    vec3 tnormalY = texture(normalMap, uvY).xyz * 2.0 - 1.0;
    vec3 tnormalZ = texture(normalMap, uvZ).xyz * 2.0 - 1.0;

    // Swizzle della normale di superficie nello spazio locale di ciascun piano
    // e combinazione Whiteout (preserva i dettagli della superficie base)
    vec3 axisSign = sign(worldNormal); // attenzione: gestire 0 -> +1 se necessario
    axisSign = vec3(
        worldNormal.x >= 0.0 ? 1.0 : -1.0,
        worldNormal.y >= 0.0 ? 1.0 : -1.0,
        worldNormal.z >= 0.0 ? 1.0 : -1.0
    );

    // Proiezione X (piano ZY)
    tnormalX = vec3(tnormalX.xy + worldNormal.zy, abs(tnormalX.z) * worldNormal.x);
    // Proiezione Y (piano XZ)
    tnormalY = vec3(tnormalY.xy + worldNormal.xz, abs(tnormalY.z) * worldNormal.y);
    // Proiezione Z (piano XY)
    tnormalZ = vec3(tnormalZ.xy + worldNormal.xy, abs(tnormalZ.z) * worldNormal.z);

    // Riportiamo in coordinate World (XYZ) e fondiamo
    vec3 worldN = normalize(
        tnormalX.zyx * blend.x +
        tnormalY.xzy * blend.y +
        tnormalZ.xyz * blend.z
    );
    return worldN;
}
```

### Trade-off Prestazionali del Triplanar
- Richiede **3 texture fetch** per ogni mappa (Albedo + Normal + ORM = 9 campionamenti anziché 3).
- **Ottimizzazione comune**: usare un *early-out* branch o **Biplanar Mapping** (Inigo Quilez), che campiona solo i 2 assi dominanti della normale riducendo il costo del 33% con qualità visiva quasi indistinguibile, oppure calcolare `dFdx`/`dFdy` esplicitamente se si usano branch dinamici.

---

## 7. Checklist Diagnostica da Graphics Programmer

- [ ] Le texture di colore (Albedo, Emissive) sono caricate con formato `*_SRGB` (`BC7_SRGB` / `ASTC_SRGB`) mentre Normal, Roughness, Metallic, AO e maschere usano formati lineari `*_UNORM` (`BC5_UNORM`, `BC4_UNORM`, `BC7_UNORM`)?
- [ ] I mipmap sono stati generati in **spazio lineare** e le normal map applicano filtraggio roughness-aware (Toksvig/LEAN)?
- [ ] Il filtraggio anisotropico (`maxAnisotropy = 8.0` o `16.0`) è abilitato su tutte le superfici ambientali?
- [ ] In caso di Moiré persistente su dettagli geometrici o texture ad alto contrasto, si è verificato in RenderDoc che le derivate `dFdx`/`dFdy` non siano alterate da branch divergenti o coordinate non continue (es. `fract()` su atlas senza `textureGrad`)?
