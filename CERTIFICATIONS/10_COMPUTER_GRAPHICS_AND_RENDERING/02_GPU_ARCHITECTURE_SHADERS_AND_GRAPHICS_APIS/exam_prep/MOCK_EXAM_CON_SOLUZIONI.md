# Mock Exam — GPU Architecture, Shaders & Graphics APIs (18 Domande)

> **Formato:** 18 domande tecniche in stile colloquio **Junior → Senior Graphics Programmer**. Prova a rispondere prima di aprire le soluzioni dettagliate nei blocchi `<details>`.

---

### Domanda 1 — SIMT & Branch Divergence
In uno shader eseguito su una GPU NVIDIA (Warp = 32 thread), hai un `if (condition) { A(); } else { B(); }`. Quando questo `if` ha costo quasi zero e quando raddoppia il tempo di esecuzione?

<details>
<summary>Soluzione</summary>

- **Costo quasi zero (Uniform / Coherent Branch):** se tutti i 32 thread del Warp valutano la stessa condizione (es. basata su un uniform, su un ID materiale di tile o su una regione coerente dello schermo), il Warp salta completamente l'altro ramo.
- **Costo raddoppiato (Divergent Branch):** se almeno un thread del Warp prende `A()` e almeno un altro prende `B()`, il Warp deve **serializzare** entrambi i rami mascherando i thread inattivi (*SIMT execution mask*), eseguendo il tempo di `A() + B()`.
</details>

---

### Domanda 2 — Occupancy & Register Spilling
Hai ottimizzato un Compute Shader aggiungendo un grosso array locale `float cache[64];` indicizzato dinamicamente per thread, ma le performance sono crollate di 5×. Cosa è successo nell'hardware?

<details>
<summary>Soluzione</summary>

Due disastri simultanei:
1. Un array locale indicizzato dinamicamente (non con indice costante a compile-time) spesso non può essere mappato nei registri VGPR e finisce in **Local Memory** (che risiede in **VRAM** lenta!).
2. Anche quando mappato nei registri, 64 float = 64 VGPR extra per thread fanno esplodere la **Register Pressure**, facendo crollare l'**Occupancy** (pochissimi Warp residenti per SM) o innescando **Register Spilling** verso la VRAM.
**Fix:** usare `shared` memory / LDS (se condivisibile) o ridurre il numero di variabili live contemporaneamente.
</details>

---

### Domanda 3 — Early-Z Disabilitato
Il tuo gioco usa foliage (foglie di alberi) con `if (alpha < 0.5) discard;` nel Fragment Shader. Il profiler mostra che il pass del foliage ha un costo altissimo nonostante molti alberi siano occlusi dietro edifici. Perché?

<details>
<summary>Soluzione</summary>

L'istruzione `discard` (o `clip()` in HLSL) impedisce all'hardware di aggiornare lo Z-Buffer durante la fase **Early-Z** (perché la GPU non sa se il pixel verrà scartato finché non esegue lo shader!). Inoltre, su molte architetture disabilita l'ottimizzazione Hi-Z per quel draw call.
**Fix:** eseguire un **Depth Pre-Pass** separato (o disegnare prima tutta la geometria opaca solida front-to-back, così l'Early-Z *rejection* funziona comunque contro gli edifici già nello Z-Buffer; per il foliage usare un cutout mesh più aderente per ridurre i pixel trasparenti).
</details>

---

### Domanda 4 — Shared Memory / LDS Bank Conflicts
In un Compute Shader per trasporre una matrice 32×32, dichiari `shared float tile[32][32];`. La scrittura per righe è velocissima, ma la lettura per colonne è 20× più lenta. Perché e qual è il fix da 1 carattere?

<details>
<summary>Soluzione</summary>

La Shared Memory ha **32 banchi** da 4 byte. Leggendo una colonna (`tile[0][col], tile[1][col], ..., tile[31][col]`), tutti i 32 thread del Warp accedono con stride di 32 float = **stesso identico banco** → **32-way Bank Conflict** (serializzazione totale!).
**Fix da 1 carattere:** `shared float tile[32][33];`! Aggiungere 1 colonna di padding sfalsa ogni riga di 1 banco, così i 32 thread di una colonna accedono a 32 banchi tutti distinti (0 conflitti).
</details>

---

### Domanda 5 — Derivate Schermo dentro Branch Non-Uniformi
Un artista segnala artefatti "a blocchetti 2×2" ai bordi di una maschera in un Fragment Shader che contiene `if (mask > 0.5) col = texture(albedo, uv);`. Qual è la causa?

<details>
<summary>Soluzione</summary>

`texture(albedo, uv)` calcola implicitamente le derivate schermo `dFdx(uv)` e `dFdy(uv)` usando i 4 pixel di un **Quad 2×2** per determinare il **Mipmap Level**. Se il branch `mask > 0.5` è divergente dentro il Quad, alcuni pixel del Quad sono inattivi e le derivate leggono valori invalidi/stale, selezionando un mipmap completamente sbagliato (spesso il mip più basso 1×1!).
**Fix:** calcolare `vec2 dx = dFdx(uv); vec2 dy = dFdy(uv);` *fuori* dall'`if`, e usare `textureGrad(albedo, uv, dx, dy)` dentro l'`if`.
</details>

---

### Domanda 6 — Quad Overdraw e Micro-Triangoli
Perché una mesh da 500.000 triangoli vista da lontano (dove ogni triangolo copre ~1 pixel) è drammaticamente più lenta da renderizzare rispetto a una mesh da 5.000 triangoli che copre la stessa identica area sullo schermo?

<details>
<summary>Soluzione</summary>

1. **Quad Overdraw & Helper Lanes:** il rasterizer hardware emette sempre **Quad 2×2** (4 pixel). Un micro-triangolo da 1 pixel attiva comunque 4 thread Fragment Shader (1 attivo + **3 Helper Lanes sprecate** = 75% di spreco ALU!). Se 4 micro-triangoli cadono nello stesso Quad 2×2, quel Quad viene eseguito 4 volte.
2. **Vertex Throughput & Primitive Setup:** il front-end deve trasformare 100× più vertici.
**Soluzione:** sistema **LOD** (Level of Detail) o **Software Compute Rasterization** per micro-triangoli (come UE5 Nanite).
</details>

---

### Domanda 7 — SDF Raymarching: Calcolo della Normale
In un motore SDF Raymarching, come si calcola la normale della superficie nel punto di hit $\mathbf{p}$ senza triangoli, e perché si preferisce il metodo del tetraedro rispetto alle differenze centrali sui 3 assi?

<details>
<summary>Soluzione</summary>

La normale di una superficie implicita $f(\mathbf{p}) = 0$ è il **gradiente normalizzato** $\mathbf{N} = \frac{\nabla f(\mathbf{p})}{\|\nabla f(\mathbf{p})\|}$.
Le differenze centrali sugli assi $(x\pm h, y\pm h, z\pm h)$ richiedono **6 valutazioni** della funzione `mapScene()`. Il **metodo del tetraedro** (Inigo Quilez) campiona ai 4 vertici di un tetraedro regolare centrato in $\mathbf{p}$, ottenendo la stessa accuratezza $O(h^2)$ con sole **4 valutazioni** (risparmio del 33%!).
</details>

---

### Domanda 8 — OpenGL DSA vs Bind-to-Edit
Qual è la differenza fondamentale tra `glGenBuffers` + `glBufferData` e `glCreateBuffers` + `glNamedBufferStorage` in OpenGL 4.5+?

<details>
<summary>Soluzione</summary>

- `glGenBuffers` riserva solo un ID; l'oggetto non esiste finché non fai `glBindBuffer`. `glBufferData` crea storage *mutabile* (riallocabile), impedendo il persistent mapping.
- `glCreateBuffers` (DSA) crea immediatamente l'oggetto senza toccare lo stato globale. `glNamedBufferStorage` crea storage **immutabile**, eliminando i controlli di riallocazione nel driver e abilitando `GL_MAP_PERSISTENT_BIT | GL_MAP_COHERENT_BIT` (fondamento di AZDO).
</details>

---

### Domanda 9 — Trappola `std140` vs `std430`
In C++ definisci `struct Data { float weights[4]; glm::vec3 color; float intensity; };` e la usi in un UBO GLSL con `layout(std140)`. Perché `color` e `intensity` contengono valori completamente corrotti nello shader?

<details>
<summary>Soluzione</summary>

In **`std140`**, ogni elemento di un array (`float weights[4]`) ha uno stride minimo arrotondato a **16 byte** (`vec4`)! Quindi `weights[4]` in GLSL occupa **64 byte** invece dei 16 byte del C++!
**Fix:** (1) passare a **SSBO con `std430`** (dove `float weights[4]` occupa 16 byte), oppure (2) in UBO `std140` impacchettare i 4 float in un singolo `vec4 weights;` (16 byte esatti in entrambi i linguaggi).
</details>

---

### Domanda 10 — GPU-Driven Rendering (`MultiDrawIndirect`)
In una pipeline GPU-Driven con `glMultiDrawElementsIndirect` (o `vkCmdDrawIndexedIndirectCount`), come fa il Vertex Shader a sapere quale matrice `Model` e quale materiale appartengono al triangolo che sta processando?

<details>
<summary>Soluzione</summary>

Tutti gli oggetti condividono un mega-VBO/EBO e le loro trasformazioni/materiali risiedono in un SSBO globale. Nel comando indiretto si imposta `baseInstance` all'ID univoco dell'oggetto (oppure si usa il built-in **`gl_DrawID`** / `SV_InstanceID`) e il Vertex Shader indicizza `ObjectData obj = objects[gl_BaseInstance];`.
</details>

---

### Domanda 11 — Vulkan Synchronization: RAW vs WAR
Un Compute Shader legge dal buffer `B`, e subito dopo un altro Compute Shader sovrascrive `B`. Che tipo di hazard è, e serve svuotare/invalidare le cache con una Memory Barrier?

<details>
<summary>Soluzione</summary>

È un hazard **WAR (Write-After-Read)**. Non serve alcuna **Memory Barrier** (nessun cache flush/invalidation): basta una **Execution Barrier** (`srcStageMask = COMPUTE`, `dstStageMask = COMPUTE`, `srcAccessMask = 0`, `dstAccessMask = 0`) per garantire che il secondo dispatch non inizi a scrivere prima che il primo abbia finito di leggere!
</details>

---

### Domanda 12 — Vulkan: Semaphore vs Fence vs Pipeline Barrier
Quale primitiva di sincronizzazione usi in ciascuno di questi 3 scenari in Vulkan?
(A) Aspettare sulla CPU che il frame `N-2` sia finito.
(B) Sincronizzare un pass su *Async Compute Queue* con un pass su *Graphics Queue*.
(C) Passare una texture da `COLOR_ATTACHMENT_OPTIMAL` a `SHADER_READ_ONLY_OPTIMAL` nella stessa coda.

<details>
<summary>Soluzione</summary>

- **(A)** **`VkFence`** (o Timeline Semaphore con `vkWaitSemaphores` lato CPU): sincronizzazione GPU → CPU.
- **(B)** **`VkSemaphore`** (binario o Timeline): sincronizzazione Inter-Queue GPU ↔ GPU.
- **(C)** **`VkImageMemoryBarrier2`** (`vkCmdPipelineBarrier2`): sincronizzazione Intra-Queue + Image Layout Transition.
</details>

---

### Domanda 13 — Bindless & `NonUniformResourceIndex`
In DX12 SM 6.6 (o Vulkan Descriptor Indexing), perché omettere `NonUniformResourceIndex(texIdx)` (`nonuniformEXT` in GLSL) può funzionare su NVIDIA ma causare artefatti gravi o crash su AMD?

<details>
<summary>Soluzione</summary>

Su GPU AMD (GCN/RDNA), i descrittori di texture vengono letti tramite registri scalari (**SGPR**), che possono contenere un solo valore per l'intero Wavefront. Se i 32/64 thread del Wavefront hanno `texIdx` diversi (non-uniformi) e il compilatore non è avvisato tramite `NonUniformResourceIndex`, leggerà solo il descrittore del primo thread per tutto il Wavefront (corrompendo gli altri pixel o accedendo a memoria non valida!). Il qualificatore istruisce il compilatore a generare un *waterfall loop* sicuro.
</details>

---

### Domanda 14 — Perché Serve VMA / D3D12MA in Vulkan/DX12?
Perché non dovresti chiamare `vkAllocateMemory` ogni volta che crei una texture o un vertex buffer?

<details>
<summary>Soluzione</summary>

1. I driver GPU impongono un limite basso al numero totale di allocazioni attive (`maxMemoryAllocationCount`, spesso solo 4096).
2. `vkAllocateMemory` è una chiamata di sistema costosa (allocazione pagine kernel/VRAM).
3. **VMA / D3D12MA** allocano grandi blocchi (es. 256 MB) e fanno sub-allocazione veloce in user-space, gestendo allineamenti, memory types (VRAM vs Staging vs ReBAR) e **Memory Aliasing** per il Render Graph.
</details>

---

### Domanda 15 — Apple Metal & Architettura TBDR
Perché su una GPU TBDR (Apple Silicon, Qualcomm Adreno, ARM Mali) impostare `LoadAction = Load` o `StoreAction = Store` su un Depth Buffer temporaneo che non ti serve dopo il pass è un grave errore di performance?

<details>
<summary>Soluzione</summary>

Le GPU TBDR renderizzano una Tile alla volta in memoria SRAM **on-chip** velocissima. Impostare `Load` costringe la GPU a caricare il vecchio depth buffer dalla RAM esterna per ogni tile; impostare `Store` la costringe a riscriverlo in RAM a fine tile, bruciando banda memoria e batteria. Impostando `Load = Clear` e `Store = DontCare` (con storage mode `memoryless` in Metal / `TRANSIENT_ATTACHMENT` in Vulkan), il depth buffer non viene nemmeno allocato in RAM!
</details>

---

### Domanda 16 — Debugging in RenderDoc: Texture Nera
In RenderDoc vedi che il Vertex Shader posiziona correttamente la mesh, il Fragment Shader viene eseguito, ma la texture campionata restituisce sempre `(0, 0, 0, 1)`. Quali sono le 3 cause più probabili da verificare in RenderDoc?

<details>
<summary>Soluzione</summary>

1. **Mipmap incompleti:** il sampler usa un filtro mipmap (es. `LINEAR_MIPMAP_LINEAR`) ma hai caricato solo il Mip 0 senza generare gli altri livelli né limitare `maxLod = 0`.
2. **Binding/Descriptor sbagliato o non bound:** nel *Pipeline State* lo slot della texture è vuoto o punta a un'immagine sbagliata.
3. **Image Layout / Barrier mancante (Vulkan/DX12):** la texture è ancora in stato `TRANSFER_DST` o `UNDEFINED` invece di `SHADER_READ_ONLY_OPTIMAL`.
</details>

---

### Domanda 17 — Nsight Graphics: Diagnosi Roofline
In NVIDIA Nsight Graphics osservi che un pass di Deferred Lighting ha **VRAM Bandwidth SOL = 88%**, **SM Compute SOL = 22%** e come principale *Warp Stall Reason* **`Long Scoreboard`**. Come ottimizzi questo pass?

<details>
<summary>Soluzione</summary>

Il pass è chiaramente **Memory-Bound** (le ALU aspettano i dati dalla VRAM). Ottimizzazioni mirate:
1. **Ridurre la dimensione del G-Buffer:** impacchettare le normali in **Octahedral Encoding (`RG16_SNORM` o `R10G10B10A2`)** invece di `RGBA16F`, usare `R8G8B8A8` per Albedo+Roughness, ricostruire `WorldPos` dal Depth Buffer invece di salvarlo in un target `RGBA32F`!
2. Usare **FP16** (`min16float` / `float16_t`) dove possibile e migliorare la coerenza spaziale (Tile-based / Clustered Light Culling in Shared Memory).
</details>

---

### Domanda 18 — Frame Pipelining & Tracy Profiler
Aprendo Tracy Profiler noti un pattern "a scacchiera": prima lavora la CPU per 8 ms mentre la GPU è completamente ferma (idle), poi lavora la GPU per 8 ms mentre la CPU è ferma su `vkQueueWaitIdle()`, risultando in 16 ms totali (62 FPS) invece di 8 ms (125 FPS). Qual è l'errore architetturale?

<details>
<summary>Soluzione</summary>

L'engine sta facendo **sincronizzazione sincrona per singolo frame** (`vkQueueWaitIdle` / `glFinish` a fine frame), serializzando CPU e GPU!
**Fix:** implementare **Frames-in-Flight = 2** (Double Buffering dei Command Pools, UBOs e Fences): mentre la GPU sta renderizzando il Frame `N`, la CPU registra già il Frame `N+1` e aspetta solo la Fence del Frame `N-1`. Così CPU e GPU si sovrappongono completamente e il frame time scende da `8 + 8 = 16 ms` a `max(8, 8) = 8 ms`!
</details>
