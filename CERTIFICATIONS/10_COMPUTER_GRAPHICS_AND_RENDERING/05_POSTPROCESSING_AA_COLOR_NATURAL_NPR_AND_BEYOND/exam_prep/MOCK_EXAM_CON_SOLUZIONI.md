# Mock Exam — Post-Processing, Anti-Aliasing, Color Science, Natural Phenomena, NPR & Beyond

> **Formato**: 18 domande a risposta multipla (stile colloquio Senior Graphics Programmer & certificazione tecnica).
> **Soglia di padronanza**: $\ge 15 / 18$ risposte corrette (83%).
> **Istruzioni**: Rispondi prima a tutte le domande, poi apri il blocco `<details>` sotto ciascuna domanda per verificare la soluzione e il razionale tecnico.

---

### Domanda 1 — Compressione Texture BCn per Normal Map
Quale formato di compressione hardware desktop è lo standard per memorizzare **Tangent-Space Normal Maps** ad alta qualità e perché?

- A) `BC1` (4 bpp), perché memorizza tutti e 3 i canali XYZ con 16 bit totali.
- B) `BC5` (8 bpp), perché comprime indipendentemente i canali X e Y ad alta precisione (due blocchi BC4) permettendo di ricostruire $Z = \sqrt{1 - x^2 - y^2}$ nello shader.
- C) `BC6H` (8 bpp), perché le normali richiedono valori HDR float superiori a `1.0`.
- D) `BC2` (8 bpp), perché usa un canale alpha esplicito a 4 bit per il canale Z.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: `BC5` (RGTC2) dedica 8 byte al canale R e 8 byte al canale G in modo totalmente indipendente (2 endpoint 8-bit + indici 3-bit per canale). Poiché le normali in tangent space sono versori con $Z \ge 0$, ricostruire $Z = \sqrt{\max(0, 1 - x^2 - y^2)}$ elimina gli artefatti di quantizzazione e cross-channel bleeding tipici di BC1/BC3. `BC6H` è destinato a texture HDR (skybox/lightmap), non a normal map.
</details>

---

### Domanda 2 — Mipmapping, Derivate Screen-Space e Branch Divergenti
Durante il rendering di un terreno con texture atlas, noti delle linee luminose/sfocate anomale (*seam*) esattamente lungo il bordo dove cambia il materiale dentro un `if` del Fragment Shader. Qual è la causa più probabile?

- A) Il filtro anisotropico non funziona con i Fragment Shader.
- B) Le derivate `dFdx`/`dFdy` calcolate nei 2x2 pixel quad sono corrotte dalla divergenza del branch o dalla discontinuità delle coordinate UV dell'atlas, selezionando il mipmap più basso (`1x1`).
- C) La memoria VRAM delle mipmap supera il 50% della texture base.
- D) Le GPU non supportano `if` nei Fragment Shader.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: La GPU calcola `dFdx(uv)` e `dFdy(uv)` sottraendo le coordinate tra pixel adiacenti di un quad `2x2`. Se due pixel del quad saltano da una tile dell'atlas a un'altra (o divergono in un branch), la derivata esplode a un valore enorme e la TMU seleziona il mipmap più piccolo. La soluzione è calcolare `dFdx`/`dFdy` sulle UV continue *prima* del wrapping/branch e usare `textureGrad()`. Inoltre le mipmap occupano solo il +33.3% di memoria, non >50%.
</details>

---

### Domanda 3 — Filtraggio Anisotropico vs Trilineare
Perché un pavimento osservato ad angolo radente appare molto più sfocato con il filtraggio Trilineare rispetto al Filtraggio Anisotropico 16x?

- A) Il filtraggio Trilineare non usa mipmap.
- B) Il filtraggio Trilineare sceglie il livello mip basandosi sull'asse **maggiore** del footprint ellittico del pixel, sovra-sfocando l'asse minore; il filtraggio Anisotropico usa l'asse **minore** e campiona più volte lungo l'asse maggiore.
- C) Il filtraggio Anisotropico raddoppia la risoluzione della texture in VRAM.
- D) Il filtraggio Trilineare funziona solo su texture `BC1`.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Ad angoli radenti il footprint di un pixel nello spazio UV è un'ellisse molto allungata ($\rho_{\max} \gg \rho_{\min}$). Il filtro trilineare è isotropico e usa $\lambda = \log_2(\rho_{\max})$ per evitare aliasing sull'asse lungo, distruggendo però i dettagli sull'asse corto. L'anisotropico sceglie il mip sull'asse corto e distribuisce fino a 16 tap lungo l'asse lungo (approssimazione EWA).
</details>

---

### Domanda 4 — Triplanar Normal Mapping
Quale problema si verifica se si fondono le tre normali tangent-space campionate dai piani YZ, XZ e XY con una semplice media pesata lineare (`nX*w.x + nY*w.y + nZ*w.z`)?

- A) Le normali sono già in world space, quindi funziona perfettamente.
- B) La normale tangent-space di ciascun piano è definita nel sistema di riferimento locale del piano (non in world space) e ignora la normale geometrica sottostante e il segno delle facce negative (`-X, -Y, -Z`).
- C) Il Triplanar Mapping non può mai usare normal map.
- D) Causa automaticamente overflow del depth buffer.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Per ottenere illuminazione corretta su tutte e 6 le direzioni (`±X, ±Y, ±Z`) preservando la curvatura della mesh base, occorre eseguire lo swizzle corretto per ciascun piano, gestire il segno dell'asse e combinare la normale della mappa con la normale geometrica usando **Whiteout** o **Reoriented Normal Mapping (RNM)** prima di normalizzare in world space.
</details>

---

### Domanda 5 — Pyramidal Bloom (Call of Duty: Advanced Warfare)
Nel Pyramidal Bloom di Jorge Jimenez, qual è lo scopo specifico dell'applicazione della **Media di Karis (inverse luminance weighting)** sul solo passaggio `Mip 0 → Mip 1`?

- A) Aumentare la saturazione dei colori del bloom.
- B) Sostituire completamente il Tone Mapping.
- C) Eliminare i *firefly* (pulsazioni temporali dovute a singoli sub-pixel HDR ad altissima intensità speculare) senza spegnere le aree luminose estese.
- D) Ridurre il numero di tap del downsample da 13 a 4.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: C**
- **Spiegazione**: Pesare i 5 gruppi `2x2` con $w_k = 1 / (1 + \text{luma}(\mathbf{c}_k))$ impedisce che un singolo pixel speculare con valore `10000.0` domini completamente il texel downsamplato generando flash intermittenti al minimo movimento di camera.
</details>

---

### Domanda 6 — Bokeh Depth of Field (Near vs Far Field)
Perché un filtro Depth of Field di qualità AAA separa esplicitamente il **Near Field** dal **Far Field** e dilata la tile max CoC del Near Field?

- A) Perché gli oggetti nel Far Field devono sovrapporsi sopra gli oggetti a fuoco in primo piano.
- B) Perché gli oggetti sfocati nel **Near Field** si espandono semi-trasparenti sopra lo sfondo a fuoco, mentre gli oggetti nel **Far Field** non devono "sanguinare" (*bleed*) sopra il bordo nitido di un oggetto in primo piano a fuoco.
- C) Per risparmiare memoria evitando di leggere il Depth Buffer.
- D) Perché il Circle of Confusion è sempre negativo per oggetti lontani.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: La separazione Near/Far evita il classico *foreground bleeding* (sfondo sfocato che contamina un personaggio nitido) e permette al bordo sfocato degli oggetti vicini alla lente di espandersi realisticamente (tramite la dilated max near CoC) sopra la scena dietro di essi.
</details>

---

### Domanda 7 — Per-Object Motion Blur
Nel filtro di ricostruzione per Per-Object Motion Blur (McGuire et al. 2012), perché viene calcolato il buffer `NeighborMaxVelocity` (massimo su una finestra `3x3` di tile)?

- A) Per rendere più veloce il frustum culling.
- B) Perché un pixel di sfondo statico adiacente a un oggetto in rapido movimento ha velocità propria `0`, ma deve comunque campionare lungo la direzione del moto dell'oggetto vicino affinché l'oggetto si sfumi correttamente sopra lo sfondo.
- C) Per comprimere il Velocity Buffer da `RG16F` a `R8`.
- D) Per calcolare il Circle of Confusion del Depth of Field.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Se un pixel di sfondo statico campionasse solo lungo la propria velocità (`0`), la silhouette di un oggetto veloce risulterebbe tagliata netta invece di sfumare nello spazio circostante. `NeighborMaxVelocity` propaga la direzione dominante del moto alle tile vicine.
</details>

---

### Domanda 8 — Hi-Z Stochastic SSR
In che modo la piramide **Hierarchical-Z (Hi-Z)** accelera il raymarching delle Screen Space Reflections?

- A) Elimina la necessità del G-Buffer.
- B) Memorizza la profondità minima (o massima in Reverse-Z) di blocchi `2^k x 2^k`: quando il raggio è davanti al minimo di una cella, può saltare l'intera regione vuota salendo di livello mip, riducendo drasticamente i passi senza mancare geometrie sottili.
- C) Sostituisce lo screen-space raymarching con una struttura BVH su CPU.
- D) Rende visibili oggetti fuori dal frustum della camera.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Hi-Z funge da struttura gerarchica *empty-space skipping* in spazio schermo: finché il raggio sta davanti a `minZ` della cella `mip`, non può esserci alcuna intersezione in quell'intera regione, permettendo passi esponenzialmente più lunghi e scendendo a `mip 0` solo vicino alle superfici reali.
</details>

---

### Domanda 9 — MSAA, HDR Resolve e Deferred Shading
Quali sono i due motivi principali per cui **MSAA** è stato ampiamente sostituito dal **TAA** nei motori AAA con pipeline Deferred?

- A) MSAA non è supportato da Vulkan e DirectX 12.
- B) In Deferred Shading il lighting su ogni sottocampione del G-Buffer è costoso quasi quanto SSAA (moltiplicando la banda VRAM) e MSAA non risolve comunque lo **specular/shader aliasing** interno ai triangoli.
- C) MSAA funziona solo in bianco e nero.
- D) MSAA introduce sempre ghosting temporale sugli oggetti in movimento.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: MSAA fa supersampling solo della copertura geometrica (visibilità), non dello shading. In Deferred richiede un G-Buffer $N\times$ più grande e shading per-sample sui bordi, lasciando comunque irrisolto lo scintillio speculare PBR interno ai poligoni.
</details>

---

### Domanda 10 — TAA: Ghosting e Disocclusione
Quale combinazione di tecniche nel TAA è responsabile di eliminare quasi completamente il **ghosting** (scie lasciate da oggetti in movimento o disocclusioni) evitando al contempo il blur eccessivo della storia?

- A) Bilinear history sampling + aumento del blend factor a `0.99`.
- B) **Catmull-Rom bicubic history sampling** (per nitidezza) + **YCoCg Variance Clipping** dell'intorno `3x3` del frame corrente + **Velocity Dilation** (pixel più vicino alla camera).
- C) Disabilitare il jittering Halton quando la camera si muove.
- D) Applicare FXAA prima di calcolare il Velocity Buffer.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Il campionamento Catmull-Rom previene l'accumulo di sfocatura bilineare, la Velocity Dilation mantiene nitidi i bordi mobili, e il Variance Clipping in spazio YCoCg ($\boldsymbol{\mu} \pm \gamma\boldsymbol{\sigma}$) rifiuta la storia incoerente in caso di disocclusione o cambio luce.
</details>

---

### Domanda 11 — Temporal Upscaling (FSR 2 / DLSS / XeSS)
In un'integrazione di **AMD FSR 2** (o altro temporal upscaler) in modalità Performance (risoluzione interna `1080p` → output `4K`), quali due accorgimenti sono fondamentali per evitare texture sfocate e ghosting su particelle/trasparenze?

- A) MipMap Bias positivo (`+1.0`) e disattivazione dei Motion Vectors.
- B) **MipMap Bias negativo** (`-log2(displayRes / renderRes) = -1.0`) e compilazione corretta della **Reactive Mask** per particelle/effetti privi di motion vectors affidabili.
- C) Renderizzare la UI prima dell'upscaler.
- D) Usare `BC1` per il depth buffer.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: A risoluzione interna dimezzata, le derivate `dFdx`/`dFdy` sono doppie, quindi serve un bias negativo `-1.0` per mantenere il livello di dettaglio target. La Reactive Mask segnala all'upscaler di non accumulare storia vecchia su particelle o animazioni UV prive di vettori di moto.
</details>

---

### Domanda 12 — Color Science e Linear Workflow
Cosa accade se le texture Albedo (authoring in sRGB) vengono caricate in formato lineare `RGBA8_UNORM` invece di `SRGB8_ALPHA8` in un motore PBR con output sRGB abilitato?

- A) Le texture appaiono troppo scure.
- B) Le texture vengono trattate come lineari ma erano già gamma-compresse (~`x^(1/2.2)`): applicando nuovamente l'OETF sRGB in uscita, i colori risultano **slavati, troppo chiari e desaturati** (doppia applicazione del gamma).
- C) Non cambia nulla visivamente.
- D) Le normal map si invertono lungo l'asse Z.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Un grigio medio sRGB (`0.5`, che corrisponde a `~0.214` lineare) letto come `0.5` lineare è più del doppio più luminoso del previsto; riconvertito poi in sRGB in uscita diventa `~0.73`, rendendo l'intera scena slavata e priva di contrasto.
</details>

---

### Domanda 13 — Auto-Exposure via Istogramma in Compute Shader
Perché un sistema di Auto-Exposure basato su **Istogramma di Log-Luminanza** (256 bin) in Compute Shader è superiore a una semplice media tramite catena di mipmap?

- A) Perché permette di **scartare gli outlier tramite percentile clamping** (ignorando es. il 10% più scuro e il 10% più luminoso, come il disco solare o bordi neri) e usa shared memory per minimizzare la contesa atomica.
- B) Perché non richiede il calcolo della luminanza RGB.
- C) Perché funziona solo in spazio LDR `[0, 1]`.
- D) Perché elimina la necessità dell'adattamento temporale.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: A**
- **Spiegazione**: Con una semplice media (anche geometrica), una singola sorgente intensissima o grandi zone nere spostano drasticamente l'esposizione. L'istogramma permette di tagliare le code estreme (percentili basso/alto) garantendo esposizione stabile e cinematografica.
</details>

---

### Domanda 14 — ACES Filmic vs AgX Tone Mapping
Quale limite noto di **ACES Filmic** viene risolto dall'architettura **Inset → Log2 → Sigmoid → Outset** di **AgX**?

- A) ACES non può comprimere valori superiori a `2.0`.
- B) Il **"Notorious 6" / Hue Skew**: in ACES i primari molto saturi ad alta intensità virano bruscamente di tonalità (es. blu → viola, rosso → giallo), mentre la matrice *Inset* di AgX garantisce una transizione morbida e uniforme verso il bianco (*path-to-white*).
- C) ACES richiede una GPU con Tensor Cores.
- D) AgX non applica alcuna curva di contrasto.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Desaturando leggermente i primari verso l'interno del gamut *prima* della curva sigmoidea (Inset matrix) e ripristinando la saturazione nei toni medi dopo la curva (Outset matrix), AgX evita che un singolo canale saturi a 1 mentre gli altri restano a 0, eliminando gli skew cromatici su neon, fuoco e laser.
</details>

---

### Domanda 15 — Tessendorf FFT Ocean Simulation
Nella simulazione oceanica spettrale di Tessendorf con onde *choppy* (spostamento orizzontale $D_x, D_z$), come si individua matematicamente dove generare la **schiuma (whitecaps)** sulle creste frangenti?

- A) Ovunque l'altezza $h > 0$.
- B) Calcolando il **Determinante Jacobiano** $J$ della mappa di spostamento orizzontale: dove $J$ diventa piccolo o negativo ($J < 0$), la superficie si sta comprimendo/ripiegando su se stessa (frangente).
- C) Usando solo un rumore di Perlin 2D casuale.
- D) Dove la relazione di dispersione $\omega(k) = \sqrt{gk}$ è negativa.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Il Determinante Jacobiano misura la variazione di area locale della superficie deformata. Quando le onde choppy diventano ripide, i vertici si avvicinano e si incrociano ($J \le 0$): questo segnala fisicamente la rottura dell'onda e guida la generazione della schiuma.
</details>

---

### Domanda 16 — Separable Subsurface Scattering (SSSS) & CBT Terrain
Quale affermazione descrive correttamente **Separable SSS** (Jorge Jimenez) e **Concurrent Binary Trees (CBT)** (Jonathan Dupuy)?

- A) SSSS esegue un blur 3D volumetrico in 5 ms; CBT richiede il ricalcolo dei LOD su CPU ogni frame.
- B) SSSS approssima il profilo di diffusione della pelle con **due passaggi 1D separabili depth-aware** (solo sulla componente diffusa, <0.5 ms); CBT suddivide terreni su GPU tramite **Longest-Edge Bisection (LEB)** garantendo assenza topologica di T-junctions/crepe senza readback CPU.
- C) SSSS va applicato anche al riflesso speculare della pelle; CBT usa quadtree non conformi.
- D) Entrambe le tecniche funzionano esclusivamente offline in path tracing.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Lo speculare della pelle riflette in superficie e non va sfocato da SSSS; i due passaggi 1D depth-aware (mascherati da stencil) costano <0.5 ms. CBT mantiene un bitfield + sum-reduction tree su GPU con bisection dell'ipotenusa (LEB), rendendo i terreni crack-free e guidati da `DrawIndirect`.
</details>

---

### Domanda 17 — NPR Outlines: Inverted Hull vs Jump Flood Algorithm (JFA)
Perché il **Jump Flood Algorithm (JFA)** è preferito rispetto all'**Inverted Hull** quando si richiedono outlines spessi (es. 12–32 pixel), arrotondati e privi di spaccature sugli spigoli vivi di un cubo o di una mesh low-poly?

- A) Perché JFA estrude i vertici senza usare normali.
- B) Perché JFA costruisce una **Distance Field 2D esatta in screen-space** in soli $\lceil \log_2 R \rceil$ passaggi, generando bordi perfettamente continui e arrotondati di spessore arbitrario indipendentemente dalla topologia o dagli spigoli della mesh.
- C) Perché l'Inverted Hull non funziona con il depth buffer.
- D) Perché JFA richiede 0 texture e 0 passaggi di post-processing.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: Nell'Inverted Hull, facce adiacenti con normali divergenti (spigoli vivi) si separano durante l'estrusione lasciando buchi nell'outline (a meno di pre-calcolare normali mediate). JFA lavora sulla silhouette 2D generando un campo di distanza esatto in tempo logaritmico rispetto al raggio.
</details>

---

### Domanda 18 — Fisica Real-Time (XPBD) & Neural Rendering (3D Gaussian Splatting)
Qual è il principale vantaggio introdotto da **XPBD** rispetto a PBD classico, e qual è il motivo per cui **3D Gaussian Splatting (3DGS)** raggiunge 100+ FPS rispetto a un **NeRF** standard?

- A) XPBD usa solo forze esplicite di Euler; 3DGS usa una rete MLP più profonda di NeRF.
- B) XPBD introduce il parametro fisico di **compliance** $\tilde{\alpha} = \alpha / \Delta t^2$ rendendo la rigidezza **indipendente da iterazioni e timestep**; 3DGS sostituisce il lento volumetric ray marching MLP con la **rasterizzazione tile-based esplicita** di milioni di Gaussiane 3D ordinate per profondità su GPU.
- C) XPBD funziona solo per corpi rigidi; 3DGS non supporta effetti dipendenti dalla vista (riflessi).
- D) Entrambi richiedono hardware ray tracing dedicato per girare in real-time.

<details>
<summary><strong>Mostra Soluzione e Spiegazione</strong></summary>

**Risposta corretta: B**
- **Spiegazione**: In PBD classico la rigidezza dipendeva dal numero di iterazioni e dal $\Delta t$; XPBD risolve questo problema con la compliance $\alpha$. In 3DGS, l'assenza di query MLP per-sample e l'uso di un rasterizzatore differenziabile tile-based (con Radix Sort su GPU + Spherical Harmonics per view-dependency) abbattono i tempi di frame di due ordini di grandezza rispetto ai NeRF originali.
</details>
