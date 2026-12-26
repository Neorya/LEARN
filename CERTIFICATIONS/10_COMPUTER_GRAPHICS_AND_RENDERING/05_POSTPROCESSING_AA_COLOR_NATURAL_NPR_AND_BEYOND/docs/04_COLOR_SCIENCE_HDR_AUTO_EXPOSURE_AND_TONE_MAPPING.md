# 04 — Color Science, HDR, Auto-Exposure & Tone Mapping (Reinhard, Uncharted 2, ACES Filmic & AgX)

---

## 1. Fondamenti di Color Science: CIE 1931 XYZ e Spazi Colore

La luce fisica è uno **spettro continuo di lunghezze d'onda** $\lambda \in [380, 750]\text{ nm}$. L'occhio umano possiede tre tipi di coni (L, M, S) che proiettano questo spettro infinito-dimensionale in uno spazio tristimolo 3D. Nel 1931 la CIE ha definito lo spazio di riferimento **CIE 1931 XYZ**, dove $Y$ corrisponde direttamente alla **luminanza** percepita e le coordinate cromatiche $(x, y) = \left(\frac{X}{X+Y+Z}, \frac{Y}{X+Y+Z}\right)$ formano il celebre diagramma a ferro di cavallo (*chromaticity diagram*).

Uno **spazio colore RGB** è definito in modo univoco da **tre componenti**:
1. **Primari cromatici** (coordinate $(x, y)$ di R, G, B nel diagramma CIE 1931 — definiscono il **Gamut**, cioè il triangolo di colori riproducibili).
2. **Punto di Bianco (White Point)** (es. `D65` ≈ 6504 K per sRGB/Rec.709/Rec.2020, `D60` per ACES).
3. **Transfer Function** (curva **EOTF / OETF**, che mappa valori codificati `[0, 1]` in luce lineare e viceversa).

### Confronto tra gli Spazi Colore Fondamentali

| Spazio Colore | Gamut (Primari) | White Point | Transfer Function | Uso Principale |
| :--- | :--- | :---: | :--- | :--- |
| **sRGB / Rec.709** | Standard SDR (~35% del visibile CIE) | D65 | Piecewise ($\gamma \approx 2.2$) | Monitor SDR, web, texture albedo (`SRGB8_ALPHA8`) |
| **Linear Rec.709** | Identico a sRGB | D65 | Lineare ($\gamma = 1.0$) | **Working Space** standard nei motori real-time |
| **Display P3** | Wide Gamut (~45% CIE, +25% vs sRGB) | D65 | sRGB / 2.2 | Display Apple, cinema digitale DCI-P3, smartphone moderni |
| **Rec.2020 (BT.2020)** | Ultra-Wide Gamut (~75% CIE) | D65 | **PQ (ST.2084)** o **HLG** | TV/Monitor **HDR10** e Dolby Vision |
| **ACEScg (AP1)** | Molto ampio (include quasi tutto Rec.2020) | D60 | Lineare ($\gamma = 1.0$) | **Working Space cinematografico** VFX/CGI (Unreal, Blender, Arnold) |
| **ACES2065-1 (AP0)** | Copre il 100% dello spettro umano CIE | D60 | Lineare ($\gamma = 1.0$) | Archiviazione e interscambio master cinematografico (EXR) |

### Perché il Rendering DEVE Avvenire in Spazio Lineare?
La percezione umana della luminosità è non-lineare (legge di Weber-Fechner / Stevens: siamo molto più sensibili alle differenze nelle ombre che nelle alte luci). Per sfruttare bene soli 8 bit per canale (`0–255`), sRGB applica una compressione simile a $V_{\text{sRGB}} \approx L^{1/2.2}$ (OETF).

Se esegui calcoli fisici di luce (somma di due luci, attenuazione $1/d^2$, BRDF PBR, interpolazione di mipmap o alpha blending) direttamente su valori sRGB **senza linearizzarli**:
- `0.5 + 0.5` in sRGB equivale a `0.214 + 0.214 = 0.428` in luce lineare, ma viene interpretato come `1.0` lineare — oltre il doppio della luce reale!
- I terminatori d'ombra diventano duri, le sfumature di luce appaiono "fangose" e le texture lontane (mipmap) si scuriscono.

**Regola d'oro della pipeline**:
1. **Input**: carica le texture di colore come `SRGB` (la GPU applica la EOTF sRGB→Linear *gratuitamente* in hardware prima del filtraggio bilineare!). Non marcare mai `SRGB` le normal map, roughness, metallic o heightmap.
2. **Lighting & Post-Processing**: tutto in **Linear HDR** (`R11G11B10F` / `RGBA16F`), preferibilmente in **Linear Rec.709** o **ACEScg (AP1)**.
3. **Output**: applica Tone Mapping e abilita la conversione hardware `GL_FRAMEBUFFER_SRGB` / swapchain `VK_FORMAT_B8G8R8A8_SRGB` (per SDR) oppure applica **PQ ST.2084** su `RGB10A2_UNORM` in spazio **Rec.2020** (per output HDR10 fino a 1000–4000 nits).

---

## 2. Auto-Exposure (Eye Adaptation) via Istogramma in Compute Shader

Nel mondo reale la luminanza spazia da $10^{-3}\text{ cd/m}^2$ (notte stellata) a $10^5\text{ cd/m}^2$ (sole diretto): oltre **8 ordini di grandezza**. Un sensore fotografico o l'occhio umano si adatta continuamente variando l'esposizione.

### Il Limite della Media Geometrica Naive (Mip Chain Average)
Calcolare la media della log-luminanza facendo downsampling dell'intera immagine fino a `1x1` ha un difetto serio: una singola sorgente luminosissima (es. il sole o un'esplosione) o enormi bordi neri (es. una finestra in una stanza buia) falsano pesantemente l'esposizione media.

### Soluzione AAA: Istogramma di Log-Luminanza in Compute Shader (256 Bin)
Usata in Unreal Engine, Frostbite e *Alex Tardif / Bruno Opsenica*:

#### Pass 1 — Costruzione Istogramma (`Compute Shader`, workgroup `16x16` = 256 thread)
1. Ogni thread legge un pixel HDR, ne calcola la luminanza $Y = \text{dot}(\mathbf{c}, (0.2126, 0.7152, 0.0722))$.
2. Mappa $\log_2(Y)$ nell'intervallo $[\text{minLogLum}, \text{maxLogLum}]$ (es. `[-10.0, +12.0]` EV) in un indice di bin $b \in [1, 255]$ (il bin `0` raccoglie i pixel neri $Y < \epsilon$).
3. Incrementa il contatore del bin in **Shared Memory (`groupshared uint histShared[256]`)** tramite `atomicAdd`, riducendo la contesa in VRAM di 256x!
4. Dopo `barrier()`, ogni thread accumula il proprio bin condiviso nel buffer globale SSBO con un singolo `atomicAdd`.

#### Pass 2 — Riduzione Istogramma, Scarto Outlier e Adattamento Temporale (`1x1x1` Compute Shader)
1. **Percentile Clamping**: ignora il **5–10% più scuro** e il **5–15% più luminoso** dell'istogramma (scartando automaticamente sole, lampioni e ombre nere totali!).
2. Calcola la log-luminanza media ponderata dei soli bin centrali e riconverte in luminanza media $Y_{\text{avg}} = 2^{\bar{L}}$.
3. **Adattamento temporale esponenziale** (asimmetrico: più veloce quando si esce al sole, più lento quando si entra al buio, esattamente come la pupilla e i bastoncelli umani):

$$Y_{\text{adapted}}(t) = Y_{\text{adapted}}(t-1) + \left(Y_{\text{target}} - Y_{\text{adapted}}(t-1)\right) \cdot \left(1 - e^{-\Delta t \cdot \tau}\right)$$

4. **Modello Fisico EV100 (Sébastien Lagarde — *Moving Frostbite to PBR*)**: converte $Y_{\text{adapted}}$ in valore d'esposizione fotografico $\text{EV}_{100}$ e moltiplicatore di esposizione lineare (con key value di grigio medio al 18%):

$$\text{EV}_{100} = \log_2\left(\frac{Y_{\text{adapted}} \cdot 100}{12.5}\right), \qquad L_{\max} = 1.2 \cdot 2^{\text{EV}_{100}}, \qquad \text{Exposure} = \frac{1.0}{L_{\max}}$$

Prima del Tone Mapping si applica semplicemente `vec3 exposedHDR = sceneHDR * exposure;`.

---

## 3. Curve di Tone Mapping: da Reinhard ad ACES Filmic e AgX

Il **Tone Mapping Operator (TMO)** comprime la gamma dinamica HDR $[0, +\infty)$ nell'intervallo visualizzabile dal display $[0, 1]$ (per SDR) preservando contrasto, percezione dei colori saturi e roll-off naturale delle alte luci.

### 3.1 Reinhard (2002) — Semplice ma "Slavato"
- **Reinhard semplice**: $T(x) = \frac{x}{1 + x}$
- **Extended Reinhard** (con punto di bianco $L_w$): $T(x) = \frac{x \left(1 + \frac{x}{L_w^2}\right)}{1 + x}$
- **Limiti**: applicato per-canale desatura e appiattisce drasticamente il contrasto (*washed-out look*); manca completamente il *toe* (schiacciamento morbido dei neri) tipico della pellicola cinematografica.

### 3.2 Uncharted 2 Filmic (John Hable, GDC 2010)
Prima curva analitica cinematografica a "S" adottata massicciamente nei videogiochi: combina un **Toe** (contrasto ricco nelle ombre), una **sezione lineare** (toni medi fedeli) e una **Shoulder** (compressione morbida delle alte luci):

$$f(x) = \frac{x(Ax + CB) + DE}{x(Ax + B) + DF} - \frac{E}{F}, \qquad T(x) = \frac{f(\text{ExposureBias} \cdot x)}{f(W)}$$

- **Pro**: contrasto cinematografico immediato, parametri artistici regolabili (`A..F`, `W`).
- **Contro**: applicata **per-canale** senza gestione dello spazio colore, distorce le tonalità sature ad alte intensità (es. rosso saturo vira al giallo/arancio innaturale).

### 3.3 ACES Filmic (Academy Color Encoding System)
Standard dell'industria cinematografica (AMPAS) composto da **RRT** (*Reference Rendering Transform*, simulazione ottica della pellicola) + **ODT** (*Output Device Transform*, adattamento al display sRGB o Rec.2020 PQ).

In real-time si usano due approssimazioni celebri:
1. **Krzysztof Narkowicz (2015)** — fit razionale super-veloce (1 riga, leggermente sovrasaturo):
   ```glsl
   vec3 ACESFilmNarkowicz(vec3 x) {
       const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
       return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
   }
   ```
2. **Stephen Hill (Baking Lab)** — molto più fedele all'RRT+ODT ufficiale: applica una matrice `sRGB -> ACES AP1 (RRT)`, la curva razionale `RRTAndODTFit`, e la matrice inversa `ACES AP1 -> sRGB`.

#### Il Difetto Noto di ACES: il "Notorious 6" (Hue Skew)
Nonostante il look estremamente cinematografico, ACES Filmic soffre di **hue skew** su luci neon/emissive molto intense:
- Il **blu puro** saturo ad alta energia tende a virare bruscamente al **viola/magenta** (o a clippare in blu elettrico).
- Il **rosso intenso** (fuoco, laser, spade laser) vira bruscamente al **giallo/arancio** invece di sfumare dolcemente verso il bianco.
- Il **verde** vira al **ciano/giallo**.

### 3.4 AgX (Troy Sobotka — Blender 4.0+, Modern Real-Time Engines)
Progettato specificamente per superare i limiti cromatici di ACES e Filmic, **AgX** è oggi considerato lo stato dell'arte per il rendering PBR e stilizzato moderno.

#### Come Funziona AgX (Architettura in 4 Fasi)
1. **Inset Matrix (Desaturazione Preventiva + Rotazione Cromaticità)**: moltiplica il colore lineare per una matrice 3x3 che "restringe" i primari verso l'interno del gamut (aggiungendo una piccola frazione degli altri canali) e applica lievi rotazioni di tinta (*inset*). In questo modo, anche un rosso puro `(100, 0, 0)` possiede componenti G e B non nulle prima della curva!
2. **Log2 Encoding**: comprime la gamma dinamica lineare in stop logaritmici normalizzati (tipicamente da `-12.47393` a `+4.026069` EV).
3. **Sigmoid Contrast Curve**: applica una curva a S morbida (approssimabile con un polinomio di grado 6 in shader real-time, senza LUT).
4. **Outset Matrix (Ripristino Saturazione nei Toni Medi)**: ri-espande i colori nei toni medi mantenendo un **path-to-white perfettamente uniforme e privo di hue-skew** nelle alte luci!

```glsl
// Approssimazione analitica real-time di AgX (Benjamin Wrensch / Troy Sobotka)
vec3 agxDefaultContrastApprox(vec3 x) {
    vec3 x2 = x * x;
    vec3 x4 = x2 * x2;
    return + 15.5     * x4 * x2
           - 40.14    * x4 * x
           + 31.96    * x4
           - 6.868    * x2 * x
           + 0.4298   * x2
           + 0.1191   * x
           - 0.00232;
}

vec3 agxToneMapping(vec3 val) {
    // 1. Inset matrix (Linear sRGB -> AgX working space)
    const mat3 agx_mat = mat3(
        0.842479062253094,  0.0423282422610123, 0.0423756549057051,
        0.0784335999999992, 0.878468636469772,  0.0784336,
        0.0792237451477643, 0.0791661274605434, 0.879142973793104
    );
    // 4. Outset matrix (AgX -> Linear sRGB)
    const mat3 agx_mat_inv = mat3(
         1.19687900512017,   -0.0528968517574562, -0.0529716355144438,
        -0.0980208811401368,  1.15190312990417,   -0.0980434501171241,
        -0.0990297440797205, -0.0989611768448433,  1.15107367264116
    );
    const float min_ev = -12.47393;
    const float max_ev =   4.026069;

    val = agx_mat * max(val, vec3(1e-10));
    val = clamp(log2(val), min_ev, max_ev);
    val = (val - min_ev) / (max_ev - min_ev);
    val = agxDefaultContrastApprox(val);
    val = agx_mat_inv * val;
    return clamp(val, 0.0, 1.0); // Nota: in uscita è già vicino a sRGB o linearizzabile via pow(val, 2.2)
}
```

### Tabella Comparativa dei Tone Mapper

| Operatore | Contrasto Ombre (Toe) | Comportamento Alte Luci (Path to White) | Hue Preservation (Luci Neon/Fuoco) | Costo GPU |
| :--- | :---: | :--- | :--- | :---: |
| **Reinhard** | Basso (slavato) | Desatura troppo presto | Mediocre (grigio spento) | Minimo |
| **Uncharted 2** | Alto (cinematografico) | Buona shoulder | Media (rosso → giallo) | Basso |
| **ACES Filmic** | Molto alto (pieno) | Shoulder filmica intensa | Bassa sui primari estremi (Notorious 6) | Basso |
| **AgX** | Equilibrato (estendibile con *Punchy Look*) | **Eccellente** (sfuma morbidamente al bianco) | **Stato dell'arte** (nessuno skew su blu/rosso) | Basso |
