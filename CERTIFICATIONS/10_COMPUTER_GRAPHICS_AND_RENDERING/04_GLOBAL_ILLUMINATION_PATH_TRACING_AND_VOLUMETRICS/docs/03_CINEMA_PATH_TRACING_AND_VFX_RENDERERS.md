# 03 — Path Tracing nell'Industria Cinematografica & VFX

Dalla rivoluzione di *Monsters University* (2013, Pixar) e *Arnold* (Sony Pictures Imageworks), l'intera industria cinematografica e VFX ha abbandonato la rasterizzazione REYES e le shadow map per adottare il **Monte Carlo Path Tracing fisicamente basato** su scene da centinaia di milioni di poligoni e decine di migliaia di luci.

---

## 1. Limiti del Path Tracing Unidirezionale & Soluzioni Avanzate

Il Path Tracing Unidirezionale (dalla Camera verso le Luci, con NEE + MIS) è straordinariamente robusto, ma fallisce o converge lentissimamente in due casi:
1. **Caustiche Speculari (Cammini `L S+ D E`):** Es. luce che attraversa un bicchiere d'acqua e colpisce un tavolo diffuso. NEE non può connettersi attraverso una superficie puramente speculare (delta di Dirac) e i raggi diffusi quasi mai colpiscono la luce attraverso il vetro!
2. **Illuminazione Indiretta Difficile:** Es. una stanza illuminata solo attraverso lo spiraglio di una porta socchiusa.

### 1.1 Bidirectional Path Tracing (BDPT — Lafortune / Veach)
Traccia contemporaneamente **due sottocammini**:
- Un **Camera Subpath** di lunghezza $t$ partendo dall'occhio ($\mathbf{y}_0, \dots, \mathbf{y}_{t-1}$).
- Un **Light Subpath** di lunghezza $s$ partendo da una luce ($\mathbf{z}_0, \dots, \mathbf{z}_{s-1}$).
Connette poi **tutte le coppie** $(\mathbf{z}_i, \mathbf{y}_j)$ tramite shadow ray, generando cammini completi di lunghezza $k = s + t - 1$ e combinando tutte le strategie $(s, t)$ con **MIS**! Risolve brillantemente luci nascoste e caustiche parziali, ma è più complesso da parallelizzare su GPU per l'alto consumo di memoria dei sottocammini.

### 1.2 Metropolis Light Transport (MLT / PSSMLT — Veach & Guibas 1997)
Applica **Markov Chain Monte Carlo (MCMC — algoritmo di Metropolis-Hastings)** nello spazio dei cammini!
- Una volta trovato un cammino luminoso raro (es. attraverso una fessura o una caustica), MLT **muta localmente** quel cammino (perturbando leggermente i numeri casuali in *Primary Sample Space MLT*, Kelemen 2002) ed accetta la mutazione con probabilità:
  $$a(\bar{\mathbf{x}} \to \bar{\mathbf{y}}) = \min\left(1, \; \frac{I(\bar{\mathbf{y}})}{I(\bar{\mathbf{x}})}\right)$$
- **Pro:** Esplora automaticamente le regioni ad alta energia (caustiche complesse).
- **Contro:** Produce rumore spazialmente correlato ("macchie" che sfarfallano nelle animazioni video), rendendolo difficile da usare nei film animati senza estensioni avanzate.

### 1.3 Photon Mapping & Vertex Connection and Merging (VCM / UPBP)
**VCM** (Georgiev et al. 2012) unifica **BDPT** (connessioni esatte) e **Progressive Photon Mapping** (merging di fotoni in un raggio $r \to 0$) sotto un unico schema MIS, gestendo perfettamente le caustiche `SDS` (es. il fondo di una piscina visto attraverso l'acqua!).

---

## 2. Spectral Rendering (Dispersione, Metamerismo & Hero Wavelength)

I motori RGB calcolano la luce su soli 3 canali (R, G, B). Questo fallisce in presenza di:
- **Dispersione cromatica:** un prisma o diamante separa la luce bianca in arcobaleno perché l'IOR $n(\lambda)$ dipende dalla lunghezza d'onda $\lambda \in [380, 780]\text{ nm}$ (Equazione di Cauchy/Sellmeier).
- **Metamerismo & Fluorescenza:** due materiali che appaiono uguali sotto il sole possono apparire diversi sotto una lampada al sodio.
- **Iridescenza (Thin-Film Interference):** bolle di sapone, ali di farfalla, chiazze d'olio.

**Soluzione di Produzione — Hero Wavelength Spectral Sampling (Wilkie et al. 2014, usato in Weta Manuka & RenderMan):**
Invece di tracciare 1 sola lunghezza d'onda per raggio (che creerebbe rumore arcobaleno), ogni raggio trasporta un pacchetto di **4 lunghezze d'onda stratificate** $(\lambda_0, \lambda_1, \lambda_2, \lambda_3)$. La prima ($\lambda_0$, *Hero Wavelength*) guida le decisioni direzionali (rifrazione/dispersione), mentre tutte e 4 valutano l'assorbimento e la BSDF in parallelo tramite SIMD, pesate con MIS e convertite infine in **CIE XYZ $\to$ ACEScg**!

---

## 3. Light Path Expressions (LPE) & AOVs per Compositing VFX

In una pipeline VFX (es. Nuke), il lighting artist non renderizza un'unica immagine finale, ma separa l'output in decine di **AOVs (Arbitrary Output Variables)** per permettere al compositor di regolare separatamente diffuse, riflessi, caustiche o singole luci senza ri-renderizzare!

Le **Light Path Expressions (LPE)** (standardizzate in OSL, RenderMan, Arnold e Cycles) usano **espressioni regolari** per descrivere i cammini di trasporto della luce dalla Camera (`C`) alla Luce (`L`):

| Simbolo LPE | Significato |
|---|---|
| `C`, `L`, `B` | Camera, Luce (Emitter), Background |
| `R`, `T`, `V` | Reflection, Transmission, Volume scattering |
| `D`, `G`, `S` | Diffuse, Glossy, Singular (specchio perfetto) |
| `<RD>` | Evento singolo: Reflection + Diffuse |
| `.*`, `+`, `?` | Operatori regex (0 o più, 1 o più, opzionale) |

#### Esempi Reali di LPE in Produzione VFX
- **Direct Diffuse:** `C<RD>L`
- **Indirect Diffuse (GI):** `C<RD>[DSGV]+L`
- **Direct Specular/Glossy:** `C<RG>L`
- **Indirect Specular:** `C<RG>[DSGV]+L`
- **Transmission / Vetro:** `C<T[GS]>.*L`
- **Caustiche:** `C<RD>[GS]+L`
- **Solo Luce "KeyLight" (Light Group):** `C.*<'KeyLight'L>`

---

## 4. Architettura dei Renderer Cinematografici Leader

| Renderer | Studio / Uso | Integratore Principale | Punti di Forza Architetturali |
|---|---|---|---|
| **Pixar RenderMan** | Pixar (*Inside Out 2*), ILM | **RIS** (Unidirectional + VCM / Bidirectional) & **XPU** (CPU+GPU ibrido) | `PxrSurface`/OpenPBR, OSL, Light Linking, Stylized Looks, Denoiser Disney ML |
| **Autodesk Arnold** | Sony Imageworks, Marvel VFX | Unidirectional Brute-Force + Adaptive Sampling + Many-Lights Tree | Semplicità deterministica (no cache sporche), memoria out-of-core OpenImageIO `.tx`, GPU OptiX |
| **Blender Cycles X** | Open Source / VFX Indie & Studios | **Wavefront Path Tracing** su GPU (CUDA/OptiX/HIP/Metal) | **Path Guiding** (OpenPGL: impara la distribuzione della luce in scena!), OpenImageDenoise (OIDN) |
| **Weta FX Manuka** | Weta (*Avatar 2*, *Planet of the Apes*) | **Spectral** Path Tracer (Hero Wavelength) | Precisione fisica estrema, simulazione ottica di lenti reali, volumi eterogenei massivi |

### Wavefront Path Tracing (Cycles X, Karma XPU, RenderMan XPU)
Un **Megakernel** path tracer esegue l'intero loop (raygen $\to$ intersect $\to$ shade $\to$ bounce) in un unico enorme kernel GPU -> enorme **register pressure** e **warp divergence** (thread dello stesso warp colpiscono materiali diversi o terminano in momenti diversi).
Il **Wavefront Path Tracing** (Laine et al. 2013) spezza il loop in **piccoli kernel specializzati** collegati da code in memoria:
1. `GenerateRays` $\to$ 2. `IntersectBVH` (RT Cores) $\to$ 3. `SortByMaterial` $\to$ 4. `ShadeDiffuse` / `ShadeGlass` / `ShadeVolume` $\to$ 5. `ShadowRays`.
Risultato: massima coerenza dei warp, register pressure dimezzata e **2x–3x speedup** su GPU!
