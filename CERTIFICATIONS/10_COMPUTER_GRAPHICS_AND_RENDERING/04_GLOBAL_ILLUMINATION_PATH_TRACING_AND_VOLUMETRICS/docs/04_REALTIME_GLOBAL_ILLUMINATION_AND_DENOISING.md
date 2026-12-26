# 04 — Real-Time Global Illumination & Denoising (SVGF)

Calcolare Global Illumination dinamica (rimbalzi multipli di luce indiretta + riflessi) a 60 FPS significa dover risolvere l'Equazione del Rendering con un budget di **0.5 – 2 raggi per pixel** (invece dei 4.000 raggi del cinema!). Questo capitolo analizza i 6 paradigmi moderni che rendono possibile la GI in tempo reale.

---

## 1. Radiance Cascades (Alexander Sannikov — Grinding Gear Games)

Introdotta nel 2023–2024 (*Path of Exile 2*), **Radiance Cascades** è una delle innovazioni più importanti del decennio per la GI senza rumore Monte Carlo e senza light leaking.

### Il Teorema della Penombra (Penumbra Theorem)
Osservazione fisica chiave:
- **Vicino a un oggetto (raggi corti):** La luce cambia rapidamente nello **spazio** (alte frequenze spaziali, ombre di contatto nitide), ma richiede **bassa risoluzione angolare** (pochi raggi/direzioni).
- **Lontano da un oggetto (raggi lunghi):** Le ombre sono morbide (basse frequenze spaziali -> bastano poche probe distanziate), ma servono **molte direzioni angolari** per non mancare piccole luci lontane (no ringing!).

**Funzionamento:**
Si costruisce una piramide di **Cascate** $c = 0, 1, \dots, N$:
- **Cascade 0:** Alta risoluzione spaziale (es. ogni 2x2 pixel), bassa risoluzione angolare (es. 4 direzioni), intervallo raggi $[0, t_0]$.
- **Cascade $c+1$:** Risoluzione spaziale **dimezzata** per dimensione, risoluzione angolare **raddoppiata** (o quadruplicata in 3D), intervallo raggi $[t_c, t_{c+1}]$.
- **Cascade Merging (dall'alto verso il basso):** Per ogni raggio della Cascade $c$ che **non** colpisce nulla entro $[t_c, t_{c+1}]$, si interpola bilinearmente la radianza dalla Cascade $c+1$ (sulla stessa direzione) accumulando la trasmittanza $\alpha$.
- **Risultato:** Costo costante indipendente dal numero di luci, **zero rumore stocastico** (non richiede nemmeno denoiser pesanti!) e **zero light leaking**.

---

## 2. Voxel Cone Tracing (VXGI) & DDGI

### 2.1 Voxel Cone Tracing (Crassin et al. 2011)
Voxelizza la scena dinamica in una **3D Clipmap** (es. `256^3` voxel attorno alla camera) usando hardware conservative rasterization, inietta la luce diretta nei voxel e genera mipmaps 3D anisotropi. Per calcolare la GI diffusa o speculare in un pixel, si lanciano 5–6 **coni** che campionano mipmap 3D via via più grossolani lungo la direzione del cono.
*Limiti:* Consumo elevato di VRAM/bandwidth, risoluzione limitata dei voxel (light leaking attraverso muri sottili).

### 2.2 DDGI — Dynamic Diffuse Global Illumination (Majercik / NVIDIA 2019)
Sostituisce le lightmap statiche con una griglia 3D di **Irradiance Probes** aggiornate dinamicamente via Hardware Ray Tracing:
1. A ogni frame, ogni probe lancia ~128–256 raggi sferici (sfera di Fibonacci ruotata casualmente).
2. Ogni probe memorizza **due piccole texture ottaedriche** (es. `8x8` per Irradiance, `16x16` per Visibility):
   - **Irradiance Octahedral Map:** radianza diffusa media filtrata temporalmente (hysteresis $\alpha \approx 0.97$).
   - **Chebyshev Visibility Map (`RG16F`):** memorizza distanza media $E[r]$ e distanza quadratica $E[r^2]$ per ogni direzione!
3. **Eliminazione del Light Leaking:** Durante il lookup trilineare delle 8 probe attorno a un pixel $\mathbf{x}$, DDGI usa la **disuguaglianza di Chebyshev** sulla Visibility Map della probe per pesare a zero le probe che si trovano "dall'altro lato di un muro".
4. **Probe Relocation & Classification:** Un compute shader sposta automaticamente le probe che finiscono incastrate dentro i muri e disattiva quelle nello spazio vuoto lontano dalla geometria.

---

## 3. ReSTIR (Reservoir-based Spatio-Temporal Importance Resampling)

Proposto da Bitterli, Wyman, Pharr et al. (NVIDIA / Dartmouth, SIGGRAPH 2020) e diventato il cuore di *Cyberpunk 2077 Overdrive*, *Alan Wake 2* e *RTXDI*: **ReSTIR** permette di renderizzare **milioni di luci dinamiche** (o path tracing completo) con **1 solo shadow ray per pixel**!

### 3.1 RIS (Resampled Importance Sampling) & Weighted Reservoir Sampling (WRS)
Invece di valutare tutte le $M$ luci, generiamo $M$ candidati leggeri (es. $M = 32$ luci a caso) e calcoliamo per ciascuno il peso target $w_i = \frac{\hat{p}(x_i)}{p(x_i)}$ (dove $\hat{p}$ è il contributo stimato senza shadow ray: BRDF $\times L_e \times G$).
Un **Reservoir** (solo 16–32 byte per pixel!) seleziona **1 solo campione vincente** $y$ in streaming con memoria $O(1)$:

```glsl
struct Reservoir {
    uint  sampleIdx; // Indice della luce / cammino scelto
    float wSum;      // Somma dei pesi di tutti i candidati visti
    uint  M;         // Numero totale di candidati visti
    float W;         // Peso finale unbiased: W = (1 / p_hat(y)) * (wSum / M)
};

bool updateReservoir(inout Reservoir r, uint candidateIdx, float weight, float rnd) {
    r.wSum += weight;
    r.M += 1;
    if (rnd < (weight / max(r.wSum, 1e-7))) {
        r.sampleIdx = candidateIdx;
        return true;
    }
    return false;
}
```

### 3.2 Riutilizzo Temporale e Spaziale (Il Segreto di ReSTIR)
- **Temporal Reuse:** Ogni pixel combina il proprio Reservoir con quello dello stesso punto nel **frame precedente** (via motion vectors). In pochi frame, $M$ accumula centinaia di candidati!
- **Spatial Reuse:** Ogni pixel combina il proprio Reservoir con 3–5 pixel vicini (con normali e profondità simili). I campioni "buoni" trovati da un pixel si propagano istantaneamente ai vicini -> **M efficace passa da 32 a > 10.000 candidati al costo di 1 shadow ray!**
- **Evoluzioni:** **ReSTIR DI** (Direct Illumination su milioni di luci emissive), **ReSTIR GI** (1-bounce indirect), **ReSTIR PT** (multi-bounce Path Tracing con *shift mapping* tra pixel per preservare specular/glossy senza bias!).

---

## 4. Unreal Engine 5 Lumen & Surfel GI

### 4.1 UE5 Lumen (Software + Hardware Ray Tracing Ibrido)
Lumen calcola GI dinamica multi-bounce e riflessi speculari **anche su GPU senza RT Cores** combinando 4 livelli di tracciamento in cascata:
1. **Screen Traces:** Raymarching veloce sul Depth Buffer (dettagli fini vicini, costo bassissimo).
2. **Mesh Signed Distance Fields (Mesh SDF) / Hardware RT:** Se lo screen trace fallisce o esce dallo schermo, passa ai **Mesh SDF** (o alla TLAS Hardware RT) fino a ~200 metri.
3. **Global Distance Field:** Per raggi lunghi oltre 200 m.
4. **Surface Cache (Cards) & Radiance Cache:** Per non dover eseguire material shaders complessi a ogni rimbalzo di un raggio, Lumen cattura offline/asincronamente l'albedo, normale ed emissività di ogni mesh su piccole **Cards** ortografiche (Surface Cache) e aggiorna lì la luce diretta + multi-bounce! Una **Screen-Space Radiance Cache** (probe sparse piazzate solo sui pixel visibili) filtra i raggi lunghi.

### 4.2 Surfel GI (EA SEED — *PICA PICA* / GIBS)
Piazza dinamicamente dischi orientati (**Surfels**, ~100K–500K in una hash grid 3D) sulle superfici visibili della scena. Ogni surfel accumula irradianza lanciando raggi Hardware RT con campionamento adattivo (MSME — Multi-Scale Mean Estimator), adattandosi istantaneamente a geometrie e luci dinamiche.

---

## 5. Real-Time Denoising: SVGF, NRD & Ray Reconstruction

Con 1–2 raggi per pixel, l'immagine grezza è piena di rumore. **SVGF (Spatiotemporal Variance-Guided Filtering — Schied et al. 2017)** è l'algoritmo fondamentale di denoising real-time:

```mermaid
flowchart LR
    A[Noisy 1-spp Input + Motion Vectors] --> B[Temporal Reprojection & Disocclusion Check]
    B --> C[Estimate Moments mu1, mu2 & Variance sigma2]
    C --> D[5-Pass A-Trous Wavelet Filter - Edge Stopping]
    D --> E[Albedo Demodulation / Remodulation -> Clean GI]
```

### I 4 Pilastri di SVGF
1. **Demodulazione dell'Albedo:** Si divide il segnale grezzo per l'albedo della superficie **prima** del denoising e lo si rimoltiplica **dopo**! Così si preserva il 100% della nitidezza delle texture ad alta frequenza.
2. **Temporal Accumulation:** Riproietta il pixel del frame precedente usando i Motion Vectors; scarta la storia se `Normal`, `Depth` o `MeshID` non combaciano (*disocclusion*).
3. **Variance Estimation:** Calcola media e secondo momento ($\mu_1 = E[L], \mu_2 = E[L^2] \implies \sigma^2 = \mu_2 - \mu_1^2$). Se la storia temporale è corta (< 4 frame), stima la varianza spazialmente su una finestra $7\times 7$.
4. **À-Trous Wavelet Filter (5 iterazioni, step $1, 2, 4, 8, 16$):** Un filtro bilaterale sparso con pesi **edge-stopping** su Profondità ($w_z$), Normale ($w_n$) e **Luminanza guidata dalla Varianza** ($w_l = \exp\left(-\frac{|L_p - L_q|}{\sigma_l \sqrt{\sigma^2_p} + \epsilon}\right)$): dove la varianza è alta sfoca aggressivamente, dove è già convergente preserva i dettagli fini!

*(Oggi affiancato da **NVIDIA NRD** — ReBLUR / ReLAX — e da **DLSS 3.5 Ray Reconstruction**, che sostituisce i denoiser analitici con una rete neurale addestrata su path tracer offline).*
