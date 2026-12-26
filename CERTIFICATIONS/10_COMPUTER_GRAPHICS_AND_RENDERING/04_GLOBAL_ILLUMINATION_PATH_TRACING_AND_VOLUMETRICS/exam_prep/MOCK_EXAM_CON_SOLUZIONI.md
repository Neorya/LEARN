# Mock Exam — Global Illumination, Path Tracing & Volumetrics (18 Domande AAA & VFX Interview)

Simulazione di colloquio tecnico per **Ray Tracing Engineer / GI Programmer / LookDev Pipeline Engineer**. Prova a rispondere prima di aprire le soluzioni in `<details>`.

---

### Domanda 1 — Convergenza Monte Carlo & Variance Reduction
Se un Path Tracer a 64 campioni per pixel (spp) presenta ancora troppo rumore visivo, quanti campioni servono per ridurre l'errore RMSE di un fattore **4x**? Perché?

<details>
<summary>Soluzione</summary>

Servono **$64 \times 4^2 = 1.024$ spp** (16x più raggi!).
La varianza di uno stimatore Monte Carlo indipendente decresce come $\sigma^2 / N$, quindi la deviazione standard (RMSE, proporzionale al rumore percepito) decresce come **$O(1/\sqrt{N})$**. Per ridurre il rumore di un fattore $k$, occorre moltiplicare $N$ per $k^2$. Per questo Importance Sampling, MIS, NEE, sequenze Low-Discrepancy (Sobol) e Denoising sono essenziali.
</details>

---

### Domanda 2 — Multiple Importance Sampling (MIS) & Power Heuristic
Perché né NEE (Direct Light Sampling) da sola né BSDF Sampling da solo sono sufficienti in una scena con luci d'area e materiali sia diffusi che speculari? Come risolve MIS?

<details>
<summary>Soluzione</summary>

- **Luce piccola + superficie diffusa:** BSDF Sampling quasi mai colpisce la luce (varianza enorme), mentre NEE converge velocemente.
- **Luce grande + superficie quasi speculare ($\alpha \to 0$):** NEE campiona punti su tutta la luce che cadono quasi tutti fuori dal picco stretto della GGX (varianza enorme), mentre BSDF Sampling riflette esattamente verso la luce.
**MIS (Veach 1995)** valuta entrambe le strategie e le pesa con la **Power Heuristic** ($\beta=2$): $w_1 = \frac{p_1^2}{p_1^2 + p_2^2}$, $w_2 = \frac{p_2^2}{p_1^2 + p_2^2}$. Quando una strategia ha PDF piccola in una regione ad alta energia (causa dei *fireflies*), il suo peso MIS crolla a zero e domina la strategia con PDF alta, mantenendo lo stimatore 100% **unbiased**.
</details>

---

### Domanda 3 — GGX VNDF Sampling vs NDF Sampling
Qual è il vantaggio principale del campionamento **VNDF (Visible Normal Distribution Function, Heitz 2018)** rispetto al campionamento classico della NDF $D_{\text{GGX}}(\mathbf{h})$?

<details>
<summary>Soluzione</summary>

Il campionamento classico di $D(\mathbf{h})$ genera normali di microfacet sull'intero emisfero ignorando la direzione di vista $\mathbf{v}$: a *grazing angles* ($\mathbf{n}\cdot\mathbf{v} \to 0$), fino al **50% dei raggi campionati** risulta backfacing o finisce sotto la superficie (rifiutati) e il peso residuo $\frac{G_2(\mathbf{l},\mathbf{v})}{G_1(\mathbf{v})}$ esplode creando *fireflies*.
Il **VNDF Sampling** campiona esclusivamente dalla distribuzione delle microfacet effettivamente **visibili** da $\mathbf{v}$: il termine $G_1(\mathbf{v})$ si cancella analiticamente, il peso del campione è limitato superiormente da $1.0$ (zero fireflies!) e la varianza sui materiali ruvidi a grazing angles si riduce drasticamente.
</details>

---

### Domanda 4 — Russian Roulette: Perché È Unbiased e Quando Applicarla?
Dimostra matematicamente che la Russian Roulette non introduce bias e spiega perché non va applicata al primo rimbalzo (bounce 0/1) o con probabilità $q$ troppo bassa.

<details>
<summary>Soluzione</summary>

1. **Unbiased:** Con probabilità $q$ il raggio sopravvive e il throughput viene moltiplicato per $1/q$; con probabilità $1-q$ termina con contributo $0$. Il valore atteso è $\mathbb{E}[X_{\text{RR}}] = q \cdot (X / q) + (1-q) \cdot 0 = X$.
2. **Quando applicarla:** Applicare Russian Roulette troppo presto (bounce 0–1) o con $q$ troppo basso **aumenta la varianza** (pochi raggi sopravvissuti vengono scalati da un enorme $1/q$, creando *fireflies* brillanti!). Best practice: attivarla solo dopo 2–3 rimbalzi, scegliendo $q = \min(\max(\beta_r, \beta_g, \beta_b), 0.95)$.
</details>

---

### Domanda 5 — BVH Surface Area Heuristic (SAH) & Binned SAH
Perché la funzione di costo SAH usa il rapporto delle **aree superficiali** $\frac{S(C)}{S(P)}$ e non dei volumi $\frac{V(C)}{V(P)}$?

<details>
<summary>Soluzione</summary>

Per un risultato classico di geometria integrale (Teorema di Crofton), la misura dei raggi uniformemente distribuiti che intersecano un corpo convesso (come un AABB) è proporzionale alla sua **area superficiale**, non al suo volume! Un piano sottile di triangoli ha volume quasi zero ma area superficiale grande: usare il volume darebbe probabilità di hit $\approx 0$ (completamente errata), mentre l'area superficiale stima esattamente la probabilità condizionata $P(\text{hit } C \mid \text{hit } P) = S(C)/S(P)$.
</details>

---

### Domanda 6 — BVH Traversal: Perché Ordered Traversal (Near-Child First)?
Durante il traversal stack-based di una BVH, perché conviene sempre spingere sullo stack il figlio più lontano e discendere prima nel figlio più vicino?

<details>
<summary>Soluzione</summary>

Discendendo prima nel figlio più vicino (`tHitNear < tHitFar`), è molto probabile trovare subito un triangolo che accorcia `ray.tMax`. Quando successivamente si fa `pop` del figlio lontano dallo stack, si confronta il suo `tHitFar` salvato con il nuovo `ray.tMax`: se `tHitFar >= ray.tMax`, l'intero sottoalbero lontano viene **saltato (pruned)** senza mai visitarlo! *(Nota: per gli Shadow Ray con `TerminateOnFirstHit`, invece, non importa l'ordine perché qualsiasi occluder termina subito il raggio).*
</details>

---

### Domanda 7 — BLAS / TLAS: Refit vs Rebuild
In un gioco AAA con 100 personaggi animati (skinned meshes), perché si usa il **BVH Refit** sulle loro BLAS invece del rebuild completo a ogni frame, e qual è il suo limite?

<details>
<summary>Soluzione</summary>

Il **Refit** mantiene invariata la topologia dell'albero BVH e aggiorna solo gli AABB dei nodi dal basso verso l'alto (da foglie a radice) in tempo $O(N)$ velocissimo (< 0.1–0.2 ms su GPU), rispetto a un rebuild SAH $O(N \log N)$.
**Limite:** Se la mesh si deforma drasticamente (es. esplosione, tessuti che si allungano, ragdoll che si apre), gli AABB diventano enormi e si sovrappongono pesantemente, degradando il traversal fino a 3–5x. In produzione si usa refit ogni frame + rebuild periodico (o asincrono) quando la metrica SAH supera una soglia.
</details>

---

### Domanda 8 — Hardware Ray Tracing: Impatto degli Any-Hit Shaders
Perché nelle GPU RTX / RDNA2+ lasciare il flag `OPAQUE` disattivato (attivando un **Any-Hit Shader**) rallenta enormemente il ray tracing anche se l'Any-Hit accetta sempre il triangolo?

<details>
<summary>Soluzione</summary>

Il traversal BVH e l'intersezione raggio-triangolo sono eseguiti da unità hardware fisse (**RT Cores**). Ogni volta che un raggio colpisce un triangolo **non opaco**, l'RT Core deve **sospendere il traversal**, salvare il proprio stato, restituire il controllo agli Streaming Multiprocessors (Shader Cores) per eseguire l'Any-Hit Shader (con forte divergenza dei warp) e poi rientrare nell'RT Core. Impostando `VK_GEOMETRY_OPAQUE_BIT_KHR` (o `D3D12_RAYTRACING_GEOMETRY_FLAG_OPAQUE`), l'intero traversal rimane nel silicio dell'RT Core fino all'intersezione finale!
</details>

---

### Domanda 9 — Shader Binding Table (SBT) vs Inline Ray Tracing (`RayQuery`)
Qual è la differenza architetturale tra `VK_KHR_ray_tracing_pipeline` (con SBT) e `VK_KHR_ray_query` (Inline Ray Tracing), e quando preferire l'uno all'altro?

<details>
<summary>Soluzione</summary>

- **Ray Tracing Pipeline (`traceRayEXT` + SBT):** Dispatch dinamico tramite SBT che invoca automaticamente lo shader `ClosestHit` specifico del materiale colpito. Ideale per **Path Tracing completo** o riflessi multi-materiale eterogenei (con supporto SER — *Shader Execution Reordering* su NVIDIA Ada+).
- **Inline Ray Tracing (`RayQuery`):** Nessuna SBT né nuova pipeline; il traversal hardware è invocato direttamente dentro un normale Compute o Fragment Shader. Ideale per **Shadow Rays**, **Ambient Occlusion**, **DDGI probe updates** e **UE5 Lumen** (dove si legge una Surface Cache unificata senza bisogno di eseguire shader di materiali arbitrari).
</details>

---

### Domanda 10 — Cinema VFX: Perché BDPT/VCM Risolvono le Caustiche e Path Tracing No?
Spiega cosa sono i cammini `L S D E` e `L S D S E`, e perché il Path Tracing Unidirezionale con NEE fallisce su entrambi.

<details>
<summary>Soluzione</summary>

- `L S D E` (es. luce focalizzata da una lente di vetro su un tavolo diffuso): partendo dall'occhio (`E`), si colpisce il tavolo (`D`); NEE prova a connettere `D` direttamente alla luce `L`, ma il raggio è bloccato dal vetro `S` (o non rifratto); un raggio BSDF casuale da `D` ha probabilità quasi nulla di attraversare `S` e centrare esattamente una piccola luce `L`. **BDPT** risolve `L S D E` partendo dalla luce (`L -> S`) e connettendo a `D`.
- `L S D S E` (es. il fondo di una piscina visto attraverso la superficie dell'acqua): nemmeno BDPT può connettere due superfici speculari pure (`S` è una delta di Dirac!). Serve **Photon Mapping / VCM** (Vertex Merging con raggio finito $r$) o regolarizzazione della roughness.
</details>

---

### Domanda 11 — Light Path Expressions (LPE) in Compositing VFX
Scrivi le LPE per estrarre: (a) Solo luce indiretta diffusa (GI), (b) Solo riflessi speculari/glossy diretti, (c) Tutto ciò che passa attraverso un vetro (trasmissione) prima di arrivare alla camera.

<details>
<summary>Soluzione</summary>

- **(a) Indirect Diffuse (GI):** `C<RD>[DSGV]+L` (almeno un altro rimbalzo dopo il primo evento `<RD>`).
- **(b) Direct Specular/Glossy:** `C<R[GS]>L` (un solo evento di riflessione glossy o singular, poi direttamente luce `L`).
- **(c) Transmission (Vetro):** `C<T[GS]>.*L` (primo evento visto dalla camera è una trasmissione glossy/singular, seguito da qualsiasi numero di rimbalzi fino alla luce).
</details>

---

### Domanda 12 — Wavefront Path Tracing vs Megakernel su GPU
Perché Blender Cycles X e RenderMan XPU usano **Wavefront Path Tracing** su GPU invece di un singolo Megakernel?

<details>
<summary>Soluzione</summary>

In un **Megakernel**, ogni thread porta in registro lo stato per tutti i possibili materiali (diffuse, glass, SSS, volumi), causando altissima **register pressure** (bassa occupancy GPU) e grave **warp divergence** (in un warp da 32 thread, 1 thread fa SSS pesante mentre 31 aspettano o sono già terminati!).
Il **Wavefront Path Tracing** separa il loop in kernel piccoli e compatti (`Intersect`, `SortByMaterial`, `ShadeDiffuse`, `ShadeGlass`, `ShadowRays`) collegati da code: register pressure drasticamente ridotta, i thread di uno stesso warp eseguono lo stesso codice di shading e i raggi terminati vengono compattati via, ottenendo speedup di 2x–3x.
</details>

---

### Domanda 13 — Radiance Cascades: Il Teorema della Penombra
Qual è il principio matematico alla base di **Radiance Cascades** che consente di ottenere GI morbida senza rumore Monte Carlo e con costo costante?

<details>
<summary>Soluzione</summary>

Il **Penumbra Theorem**: la risoluzione spaziale richiesta per rappresentare l'ombra di un occluder è **inversamente proporzionale** alla distanza dall'occluder, mentre la risoluzione angolare richiesta per evitare artefatti di *ringing* da sorgenti lontane è **direttamente proporzionale** alla distanza.
Radiance Cascades sfrutta esattamente questo trade-off: Cascade 0 ha alta densità spaziale e pochi raggi corti; ogni cascata successiva dimezza la densità spaziale e aumenta la densità angolare coprendo intervalli di distanza sempre più lunghi. Il prodotto `(ProbeCount * RayCount)` rimane costante a ogni cascata!
</details>

---

### Domanda 14 — DDGI: Come Elimina il Light Leaking Senza Aumentare la Densità delle Probe?
In una griglia 3D di probe DDGI, se una stanza buia confina con l'esterno soleggiato tramite un muro sottile, come impedisce DDGI che le probe esterne illuminino l'interno?

<details>
<summary>Soluzione</summary>

Ogni probe DDGI memorizza, oltre alla mappa ottaedrica di irradianza, una **Visibility Map (`RG16F`)** contenente la distanza media $E[r]$ e quadratica $E[r^2]$ degli ostacoli in ogni direzione. Quando un pixel interno valuta una probe esterna a distanza $d > E[r]$, applica la **disuguaglianza di Chebyshev** $p_{\max} = \frac{\sigma^2}{\sigma^2 + (d - E[r])^2}$ (elevata a potenza per renderla più netta): poiché il muro si trova tra il pixel e la probe ($d > E[r]$), il peso di visibilità crolla vicino a `0.0`, escludendo la probe esterna dall'interpolazione trilineare!
</details>

---

### Domanda 15 — ReSTIR: Ruolo del Peso $W$ e Mitigazione del Bias
In ReSTIR, cosa rappresenta il peso finale $W = \frac{1}{\hat{p}(y)} \frac{w_{\text{sum}}}{M}$ del Reservoir, e quale fonte di **bias** nasce durante lo Spatial Reuse se non gestita correttamente?

<details>
<summary>Soluzione</summary>

1. **$W$ (Unbiased Contribution Weight):** Approssima $1 / p_{\text{actual}}(y)$ (l'inverso della vera PDF implicita con cui il campione $y$ è stato selezionato tra gli $M$ candidati), rendendo il contributo finale $f(y) \cdot W$ uno stimatore statisticamente corretto.
2. **Bias nello Spatial Reuse:** Quando il pixel $p$ riutilizza il campione $y$ trovato dal vicino $q$, quel campione potrebbe essere **occluso (in ombra)** da $p$, oppure il vicino $q$ aveva una PDF target $\hat{p}_q$ diversa da $\hat{p}_p$. Se si usa la semplice media $1/M$, si introduce **bias di oscuramento** (soprattutto lungo i bordi delle ombre). Si elimina usando **Generalized Balance Heuristic / Pairwise MIS weights** (verificando quali vicini avrebbero potuto generare $y$ con $\hat{p}_i(y) > 0$).
</details>

---

### Domanda 16 — SVGF Denoising: Perché Albedo Demodulation & Variance-Guided À-Trous?
Spiega perché SVGF demodula l'albedo prima di filtrare e perché il filtro À-Trous usa la varianza stimata $\sigma^2$ come guida.

<details>
<summary>Soluzione</summary>

1. **Albedo Demodulation:** L'illuminazione indiretta (irradianza) varia lentamente nello spazio, mentre le texture di albedo hanno dettagli ad altissima frequenza (mattoni, testo, ruggine). Filtrando la radianza intera `Albedo * Irradiance`, le texture verrebbero sfocate! Dividendo per `Albedo` prima del filtro e rimoltiplicando dopo, si sfoca solo il rumore dell'irradianza mantenendo nitidezza perfetta sulle texture.
2. **Variance-Guided À-Trous:** Il kernel `5x5` sparso con step crescente ($1, 2, 4, 8, 16$) copre una finestra effettiva di `65x65` pixel in sole 5 passate. Usare $\sqrt{\sigma^2_p}$ nel peso edge-stopping sulla luminanza permette di sfocare aggressivamente le aree appena disoccluse (alta varianza) e preservare ombre nitide e dettagli nelle aree già stabili temporalmente (bassa varianza).
</details>

---

### Domanda 17 — Sky & Atmosphere (Hillaire/UE5): Perché Serve l'Ozono?
Nella simulazione atmosferica fisica (Rayleigh + Mie), quale fenomeno visivo fondamentale manca se si omette l'assorbimento dell'**Ozono**?

<details>
<summary>Soluzione</summary>

Durante il tramonto (sole vicino o sotto l'orizzonte), i raggi solari attraversano uno strato atmosferico lunghissimo: lo scattering di Rayleigh elimina quasi tutto il blu lasciando solo rosso/arancione. Senza ozono, il cielo allo **zenit** al tramonto apparirebbe **grigio-giallastro spento**! L'ozono (banda di Chappuis, picco a 25 km di altitudine) assorbe fortemente il verde-arancione (~600 nm), facendo emergere il caratteristico **blu profondo e intenso allo zenit** durante il tramonto e l'ora blu.
</details>

---

### Domanda 18 — Volumetric Rendering: Integrazione Analitica & Beer-Powder nelle Nuvole
(a) Perché nel raymarching volumetrico si usa l'integrazione analitica del segmento invece di `L += T * S * ds`? (b) Cosa simula il termine **Powder** ($1 - e^{-2\tau}$) in Nubis?

<details>
<summary>Soluzione</summary>

- **(a) Integrazione Analitica:** Nella formula di Eulero `L += T * S * ds`, se $\sigma_t \cdot ds > 1$ (nuvole dense o passi larghi), l'in-scattering può superare $1.0$ violando la conservazione dell'energia (artefatti troppo luminosi o instabili). Integrando esattamente $\int_0^{ds} S \cdot e^{-\sigma_t s} ds = S \frac{1 - e^{-\sigma_t ds}}{\sigma_t}$, il risultato è **energy-conserving** per qualsiasi dimensione di passo $ds$!
- **(b) Beer-Powder (Nubis):** Nelle nuvole di goccioline d'acqua, i fotoni che entrano in un bordo spesso subiscono *multiple scattering* prima di riuscire: più una protuberanza è spessa (fino a una certa profondità ottica), più luce diffusa rimanda verso la camera (effetto "zucchero a velo"), mentre i bordi sottilissimi risultano traslucidi e meno brillanti in backscatter. Il fattore $(1 - e^{-2\tau})$ moltiplicato per Beer-Lambert $e^{-\tau}$ riproduce questo contrasto volumetrico tridimensionale a costo quasi zero.
</details>
