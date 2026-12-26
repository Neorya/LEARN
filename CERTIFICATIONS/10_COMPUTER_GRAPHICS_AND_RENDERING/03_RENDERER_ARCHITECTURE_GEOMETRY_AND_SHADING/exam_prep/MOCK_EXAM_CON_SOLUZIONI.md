# Mock Exam — Renderer Architecture, Geometry, Culling & Shading (18 Domande AAA Interview)

Simulazione di colloquio tecnico per ruoli **Senior Rendering Engineer / Graphics Programmer** (AAA Studios & VFX). Prova a rispondere prima di aprire le soluzioni in `<details>`.

---

### Domanda 1 — G-Buffer Bandwidth & Position Reconstruction
Perché nei motori Deferred AAA non si memorizza quasi mai `WorldPosition` (`RGB32F`) nel G-Buffer, e quale vantaggio specifico offre il **Reverse-Z** (`1.0` al near plane, `0.0` al far plane) nella ricostruzione?

<details>
<summary>Soluzione</summary>

1. **Bandwidth:** Un target `RGB32F` (o `RGBA32F` per allineamento hardware) aggiunge **128 bit (16 byte)** per pixel in scrittura + lettura (32 B/px), cioè ~16 GB/s extra in 4K @ 60 FPS, sprecando cache L2 e memoria VRAM. La posizione si ricostruisce con 1 moltiplicazione matrice-vettore dal `Depth Buffer` (`D32_SFLOAT`) già obbligatorio.
2. **Reverse-Z:** La proiezione prospettica concentra la maggior parte della precisione vicino al near plane ($1/z$). Con il floating-point IEEE-754, l'esponente concentra la massima precisione vicino a `0.0`. Invertendo il depth range (`near = 1.0`, `far = 0.0`), la non-linearità di $1/z$ e la distribuzione logaritmica dell'esponente floating-point **si compensano quasi esattamente**, distribuendo la precisione in modo quasi uniforme fino all'infinito ed eliminando lo *Z-fighting* sulle grandi distanze.
</details>

---

### Domanda 2 — Tiled vs Clustered Shading
Qual è il limite critico del Tiled Shading (Forward+ / Tiled Deferred) in presenza di discontinuità di profondità, e come lo risolve il Clustered Shading?

<details>
<summary>Soluzione</summary>

Nel Tiled Shading 2D, un tile che contiene sia un oggetto vicinissimo (es. l'arma del giocatore a 0.5 m) sia lo sfondo (es. una montagna a 500 m) produce un range `[minZ, maxZ]` enorme, includendo tutte le luci nello spazio vuoto intermedio (**depth discontinuity problem**). Inoltre non supporta nativamente gli oggetti trasparenti (assenti nel depth pre-pass).
Il **Clustered Shading** suddivide il frustum in una griglia 3D (es. `16x9x24`) con slice **logaritmiche lungo Z** ($z_k = z_{\text{near}} (z_{\text{far}}/z_{\text{near}})^{k/N_z}$). Le luci vengono cullate contro gli AABB dei cluster indipendentemente dalla geometria: niente false inclusioni da discontinuità, supporto nativo per trasparenti e volumetrici, e possibilità di eseguire il culling in Async Compute.
</details>

---

### Domanda 3 — FrameGraph / Render Graph Memory Aliasing
In un Render Graph, come viene determinato se due texture temporanee `TexA` e `TexB` possono condividere la stessa memoria fisica GPU (Transient Memory Aliasing) e quale precauzione di sincronizzazione è necessaria tra i due usi?

<details>
<summary>Soluzione</summary>

Durante la **Compile Phase**, il Render Graph calcola l'intervallo di vita (`lifetime = [firstPassIndex, lastPassIndex]`) di ogni risorsa nell'ordine topologico dei pass. Se gli intervalli di `TexA` e `TexB` sono **strettamente disgiunti** (es. `lastPass(TexA) < firstPass(TexB)`), possono essere allocate allo stesso offset su un heap di memoria GPU condiviso (`vkBindImageMemory` / `CreatePlacedResource`).
**Precauzione di sincronizzazione:** È obbligatorio inserire una **Aliasing Barrier** (in DX12 `D3D12_RESOURCE_BARRIER_TYPE_ALIASING`, in Vulkan una `vkCmdPipelineBarrier2` con `oldLayout = VK_IMAGE_LAYOUT_UNDEFINED` e `srcAccessMask/dstAccessMask` appropriati) prima che `TexB` venga scritta, e inizializzare `TexB` con `LOAD_OP_CLEAR` o `LOAD_OP_DONT_CARE` (mai `LOAD_OP_LOAD`), perché i bit residui di `TexA` (e i metadata di compressione DCC/HTILE) devono essere invalidati.
</details>

---

### Domanda 4 — GPU-Driven Rendering & Draw Compaction
Perché nel GPU-Driven Rendering si usa `vkCmdDrawIndexedIndirectCount` (o `ExecuteIndirect` con count buffer) invece di lasciare `instanceCount = 0` nei comandi cullati?

<details>
<summary>Soluzione</summary>

Scrivere `instanceCount = 0` per 50.000 oggetti cullati obbliga comunque il Command Processor (CP) della GPU a leggere, decodificare e scartare 50.000 comandi indiretti vuoti (overhead di Command Processor non trascurabile su console e GPU desktop). Con **Draw Compaction** (usando `atomicAdd` su un contatore globale o subgroup `ballot` + prefix sum) si scrivono solo i comandi degli oggetti visibili in un array contiguo e si passa il contatore reale a `vkCmdDrawIndexedIndirectCount`, così il CP processa solo i draw effettivi.
</details>

---

### Domanda 5 — Visibility Buffer & Derivate delle Texture
Nel Visibility Buffer, il material shading viene spesso eseguito in un Compute Shader che legge `InstanceID` e `TriangleID`. Perché non è possibile usare `dFdx`/`dFdy` (o `ddx`/`ddy`) per il mipmap selection delle texture, e come si risolve?

<details>
<summary>Soluzione</summary>

1. Nei Compute Shader non esiste il concetto hardware di *2x2 pixel quads* (o, anche in un fullscreen fragment shader, pixel adiacenti del quad 2x2 possono appartenere a **triangoli o mesh completamente diversi**, producendo derivate UV enormi ed errate che selezionano il mipmap più basso — artefatti di bordi sfocati!).
2. **Soluzione:** Si calcolano le **derivate analitiche** delle coordinate baricentriche perspective-correct $(\frac{\partial \lambda_i}{\partial x}, \frac{\partial \lambda_i}{\partial y})$ direttamente dalle coordinate clip-space dei 3 vertici del triangolo corrente (usando la regola del quoziente), si derivano $\frac{\partial \text{uv}}{\partial x}, \frac{\partial \text{uv}}{\partial y}$ e si campiona la texture con `textureGrad(tex, uv, duvdx, duvdy)`.
</details>

---

### Domanda 6 — Two-Pass Hi-Z Occlusion Culling
Perché un sistema Hi-Z a singolo pass basato sul depth buffer del frame precedente causa artefatti visivi (pop-in), e come li elimina il Two-Pass Hi-Z Culling?

<details>
<summary>Soluzione</summary>

Se la camera ruota velocemente o un oggetto esce da dietro un muro (*disocclusion*), la piramide Hi-Z del frame $N-1$ contiene ancora il vecchio muro: un culling a singolo pass scarterebbe l'oggetto appena rivelato per 1 frame, creando un buco visibile (pop-in / flash).
Il **Two-Pass Hi-Z** disegna prima (Pass 1) gli oggetti che erano visibili al frame $N-1$, costruisce la **nuova piramide Hi-Z del frame $N$** da questi occluder aggiornati, e nel **Pass 2** ritesta **solo** gli oggetti scartati al Pass 1 contro la nuova Hi-Z, disegnando quelli che risultano effettivamente visibili nel frame corrente. Zero pop-in e zero latenza!
</details>

---

### Domanda 7 — Conservatività della Piramide Hi-Z su Risoluzioni Non Potenza di 2
Se il Depth Buffer è `1920x1080` (non potenza di 2), perché un semplice downsampling 2x2 (`min` dei 4 texel) produce **falsi negativi** (oggetti visibili erroneamente cullati)?

<details>
<summary>Soluzione</summary>

Quando una dimensione è dispari (es. `1080 -> 540 -> 270 -> 135 -> 67`), `floor(135 / 2) = 67`, quindi l'ultima riga/colonna di texel (indice `134`) viene tagliata fuori da un filtro 2x2! Se un occluder è profondo lì, il valore `min` non viene propagato correttamente.
**Soluzioni:** (a) Usare un campionamento **3x3** sui bordi quando la dimensione sorgente è dispari, oppure (b) allocare la piramide Hi-Z alla **potenza di 2 inferiore** (es. `1024x512`) facendo il primo passaggio con copertura conservativa (min su tutti i texel del depth buffer che ricadono nel texel della piramide).
</details>

---

### Domanda 8 — Meshlets & Normal Cone Backface Culling
Spiega la formula del Normal Cone Culling nei Task Shaders e quando un meshlet **non può** essere cullato con questo metodo.

<details>
<summary>Soluzione</summary>

Un meshlet memorizza la Bounding Sphere $(C, R)$, l'asse medio delle normali $\mathbf{a}$ e il $\text{cutoff} = \sin(\theta_{\max})$ (dove $\theta_{\max}$ è l'angolo massimo tra una normale del meshlet e $\mathbf{a}$). È garantito che tutti i triangoli siano backfacing se:
$$\frac{C - P_{\text{cam}}}{\|C - P_{\text{cam}}\|} \cdot \mathbf{a} \ge \text{cutoff} + \frac{R}{\|C - P_{\text{cam}}\|}$$
**Quando non può essere cullato:** (1) Se le normali del meshlet coprono più di un emisfero ($\theta_{\max} \ge 90^\circ$, es. una sfera chiusa o fogliame double-sided), in quel caso si imposta `cutoff = 1.0` (disabilitando il cone culling); (2) Se la camera è **dentro** la bounding sphere ($\|C - P_{\text{cam}}\| \le R$).
</details>

---

### Domanda 9 — Nanite: Perché il Software Rasterizer Batte l'Hardware sui Micro-Triangoli?
Quali sono i due motivi architetturali per cui il Compute Shader Software Rasterizer di Nanite è fino a 3x più veloce del rasterizzatore hardware su triangoli di 1–4 pixel?

<details>
<summary>Soluzione</summary>

1. **Eliminazione delle Helper Lanes (2x2 Quads):** Il rasterizzatore hardware deve sempre generare quad `2x2` per supportare le derivate nei fragment shader. Un triangolo che copre 1 solo pixel attiva comunque 4 thread (75% sprecati!). Il compute shader software rasterizer itera solo sui pixel effettivamente coperti dal triangolo (zero helper lanes).
2. **Throughput triangoli & Atomic Visibility Write:** Il hardware rasterizer ha un limite fisso di setup (es. 2–4 triangoli/clock per Shader Engine), mentre un Compute Shader sfrutta tutti gli ALU/SIMT della GPU in parallelo (migliaia di triangoli simultanei) e risolve depth test + scrittura Visibility Buffer in una singola istruzione `InterlockedMax` su `R64_UINT` (`(Depth << 32) | VisID`), evitando il costo della pipeline ROP.
</details>

---

### Domanda 10 — Nanite DAG & Assenza di Cracks tra LOD
Come fa Nanite a cambiare livello di dettaglio da un cluster all'altro senza generare fessure (*cracks*) lungo i bordi condivisi?

<details>
<summary>Soluzione</summary>

Invece di semplificare ogni cluster singolarmente (che sposterebbe i vertici di bordo creando fessure), Nanite **raggruppa 4–8 cluster adiacenti**, **blocca i vertici sul perimetro esterno del gruppo** e semplifica solo gli edge interni/condivisi del gruppo, ridividendo poi il risultato in nuovi cluster padre (formando un **DAG**). A runtime, tutti i cluster di un gruppo condividono lo **stesso errore del gruppo padre**, quindi vengono sempre sostituiti insieme dal loro padre (o mantenuti insieme come figli): i bordi esterni sono identici al bit, garantendo continuità geometrica totale senza stitching né geomorphing.
</details>

---

### Domanda 11 — Cook-Torrance GGX: Perché $G_2$ Height-Correlated e Non Separabile?
Qual è la differenza fisica tra la funzione di shadowing-masking separabile $G_1(\mathbf{l})G_1(\mathbf{v})$ e la Smith Height-Correlated $G_2(\mathbf{l}, \mathbf{v}) = \frac{1}{1 + \Lambda(\mathbf{l}) + \Lambda(\mathbf{v})}$?

<details>
<summary>Soluzione</summary>

La forma separabile $G_1(\mathbf{l})G_1(\mathbf{v})$ assume che il fatto che un microfacet sia visibile dalla luce e il fatto che sia visibile dalla camera siano **eventi statisticamente indipendenti**. In realtà sono correlati dall'**altezza** del microfacet sulla superficie: un microfacet in cima a un picco è molto probabilmente visibile sia dalla luce che dalla camera, mentre uno in fondo a una valle è probabilmente occluso da entrambi. La forma separabile **sovrastima l'oscuramento** (soprattutto quando $\mathbf{l} \approx \mathbf{v}$, retro-riflessione), mentre la **Height-Correlated** (Heitz 2014) è fisicamente più fedele e persino più economica da valutare in forma di Visibility term $V$.
</details>

---

### Domanda 12 — Perdita di Energia in Single-Scattering PBR
Perché una sfera metallica (`metallic = 1.0`, `baseColor = (1, 1, 1)`) con `roughness = 1.0` renderizzata con Cook-Torrance GGX standard appare grigia scura invece che bianca nel *White Furnace Test*, e come si risolve?

<details>
<summary>Soluzione</summary>

Nel *White Furnace Test* (ambiente uniformemente bianco $L_i = 1$), un conduttore perfetto con $F_0 = 1$ dovrebbe riflettere il 100% della luce e risultare indistinguibile dallo sfondo bianco. Cook-Torrance modella solo **single-scattering**: a roughness alta, una grande frazione di fotoni colpisce altri microfacet dopo il primo rimbalzo (*multiple scattering*) e viene scartata dal termine $G_2$, causando una perdita di energia fino al 40–50%.
**Soluzione:** Multi-Scattering Energy Compensation (Kulla-Conty 2017 / Turquin 2019), che reintegra l'energia persa $E_{\text{ms}} = 1 - E(\mu_o)$ moltiplicando lo speculare per $\left(1 + F_0 \left(\frac{1}{E(\mu_o)} - 1\right)\right)$ usando l'albedo direzionale $E(\mu_o)$ già presente nella BRDF LUT.
</details>

---

### Domanda 13 — OpenPBR / Disney Principled: Interazione tra Clearcoat e Base Layer
In un materiale OpenPBR con uno strato di Clearcoat (`coat_weight = 1.0`, `coat_ior = 1.5`) sopra un substrato metallico o dielettrico, quali due effetti fisici modifica il Clearcoat sulla luce che raggiunge il substrato?

<details>
<summary>Soluzione</summary>

1. **Attenuazione di Fresnel:** Solo la frazione trasmessa $(1 - F_{\text{coat}}(\mathbf{v} \cdot \mathbf{h}))$ attraversa lo strato di vernice e raggiunge il base layer (conservazione dell'energia).
2. **Darkening / Desaturazione interna & Aumento della Roughness apparente:** A causa della riflessione interna totale all'interfaccia vernice-aria e della rifrazione secondo la legge di Snell, i colori del substrato appaiono più saturi/scuri (effetto "superficie bagnata") e la roughness effettiva del substrato sotto una vernice ruvida aumenta (modellata combinando le varianze delle normali).
</details>

---

### Domanda 14 — IBL Split-Sum Approximation: Qual è l'Errore Introdotto?
Quale ipotesi semplificativa viene fatta nella Split-Sum Approximation (Epic Games) per pre-filtrare la cubemap ambientale, e quale artefatto visivo produce agli angoli radenti (*grazing angles*)?

<details>
<summary>Soluzione</summary>

Per pre-filtrare la cubemap senza dipendere dalla direzione di vista $\mathbf{v}$, si assume **$\mathbf{v} = \mathbf{n} = \mathbf{r}$** (lobo isotropo centrato sul vettore riflesso).
**Artefatto:** Nella realtà, un lobo GGX a grazing angle ($\mathbf{n}\cdot\mathbf{v} \to 0$) si **allunga anisotropicamente** verso il basso/orizzonte (pensiamo al riflesso allungato del sole sull'acqua o sull'asfalto bagnato). L'assunzione $\mathbf{v} = \mathbf{n}$ produce invece un riflesso troppo largo e simmetrico a grazing angles. In parte si mitiga spostando la direzione di campionamento dal vettore riflesso $\mathbf{r}$ verso la normale $\mathbf{n}$ (dominant specular direction di Lagarde/Frostbite) al crescere della roughness.
</details>

---

### Domanda 15 — CSM Shadow Swimming & Bounding Sphere
Perché nel Cascaded Shadow Mapping si usa la **Bounding Sphere** del frustum della cascata (invece dell'AABB stretto in light-space) prima di applicare il Texel Snapping?

<details>
<summary>Soluzione</summary>

Se si calcola l'AABB del frustum in light-space, quando la camera **ruota** sul posto le dimensioni `width` e `height` dell'AABB cambiano continuamente! Questo modifica la dimensione del texel $s_{\text{texel}}$ a ogni frame, facendo "respirare" e sfarfallare i bordi delle ombre (*shadow swimming*) anche se il centro è snappato. La **Bounding Sphere** del sub-frustum ha invece raggio $R$ **costante e invariante alla rotazione della camera**: mantenendo fissa la larghezza del frustum ortografico a $2R$ e snappando il centro a multipli di $2R / \text{res}$, le ombre diventano 100% stabili durante rotazione e traslazione.
</details>

---

### Domanda 16 — Variance Shadow Maps (VSM) & Light Bleeding
Spiega matematicamente perché le Variance Shadow Maps soffrono di **Light Bleeding** quando due occluder a profondità molto diverse si sovrappongono lungo il raggio della luce.

<details>
<summary>Soluzione</summary>

VSM usa la disuguaglianza di Chebyshev: $p_{\max}(t) = \frac{\sigma^2}{\sigma^2 + (t - \mu)^2}$, che fornisce un **limite superiore** alla probabilità che un pixel sia illuminato. Quando un filtro blur mescola un occluder molto vicino ($z_1$) e uno molto lontano ($z_2$), la varianza $\sigma^2 = E[z^2] - E[z]^2$ esplode proporzionalmente a $(z_2 - z_1)^2$. Di conseguenza, per un ricevitore subito dietro al secondo occluder ($t \approx z_2$), il rapporto $\frac{\sigma^2}{\sigma^2 + (t - \mu)^2}$ rimane alto (es. 0.6–0.8) anche se il pixel è completamente in ombra -> **luce che "sanguina" attraverso l'ombra**! EVSM e MSM (4 momenti) mitigano fortemente questo fenomeno.
</details>

---

### Domanda 17 — PCSS: Perché Serve il Blocker Search Prima del PCF?
In Percentage Closer Soft Shadows (PCSS), perché non basta applicare un PCF a raggio grande ovunque, e come funziona la formula dei triangoli simili?

<details>
<summary>Soluzione</summary>

Un PCF a raggio fisso grande sfoca anche le **ombre di contatto** (es. i piedi di un personaggio sul pavimento), facendolo sembrare fluttuante. Nella fisica reale, la penombra dipende dalla distanza tra occluder e ricevitore: per similitudine di triangoli, $w_{\text{penumbra}} = \frac{d_{\text{receiver}} - d_{\text{blocker}}}{d_{\text{blocker}}} \cdot w_{\text{light}}$. Il **Blocker Search** trova $d_{\text{blocker}}$ (profondità media dei soli occluder, ignorando i texel dietro il ricevitore!): se $d_{\text{receiver}} \approx d_{\text{blocker}}$, $w_{\text{penumbra}} \to 0$ (ombra nitida al contatto); più il ricevitore è lontano dal blocker, più il raggio del PCF si allarga producendo una penombra morbida e fisicamente credibile.
</details>

---

### Domanda 18 — Area Lights con LTC (Linearly Transformed Cosines)
Perché LTC permette di integrare una BRDF GGX su una luce rettangolare in tempo $O(1)$ senza ray tracing né Monte Carlo, e perché è necessario il clipping al piano dell'orizzonte ($z \ge 0$)?

<details>
<summary>Soluzione</summary>

1. **Integrazione $O(1)$:** LTC mappa il lobo GGX complesso a una semplice distribuzione coseno clampata $D_0$ tramite una matrice $M^{-1}$ pre-calcolata in una LUT 2D (64x64). Per cambio di variabile, l'integrale della GGX sul poligono $P$ è identico all'integrale del coseno $D_0$ sul poligono trasformato $P_0 = M^{-1} P$, che ha una **formula analitica chiusa** basata solo sui vertici del poligono (teorema di Stokes / formula di Baum).
2. **Clipping a $z \ge 0$:** La formula analitica di Baum integra $\cos\theta$ sull'intera sfera, assumendo che il poligono si trovi nell'emisfero superiore ($z \ge 0$). Se una parte della luce d'area scende sotto il piano tangente della superficie ($z < 0$), senza clipping contribuirebbe con valori negativi errati. (In alternativa al clipping esatto, si può usare l'approssimazione *Horizon Proxy Sphere* di Heitz/Hill per risparmiare branch in shader).
</details>
