# 02 — Geometry, Culling, Meshlets, Mesh Shaders & Nanite

Nelle scene cinematografiche e nei giochi AAA next-gen (decine o centinaia di milioni di poligoni), la pipeline geometrica tradizionale (Vertex Buffer -> Input Assembler -> Vertex Shader -> Rasterizer) crolla per over-shading, inefficienza delle cache e micro-triangoli sub-pixel.

---

## 1. Frustum Culling & Two-Pass Hi-Z Occlusion Culling

### 1.1 Frustum Culling su GPU (Estrazione Piani Gribb-Hartmann)
Data la matrice combinata $M = P \cdot V$ (righe $r_0, r_1, r_2, r_3$), i 6 piani del frustum in spazio world (per clip-space Vulkan/DX12 $z \in [0, w]$) sono:
- **Left:** $r_3 + r_0 \ge 0$
- **Right:** $r_3 - r_0 \ge 0$
- **Bottom:** $r_3 + r_1 \ge 0$
- **Top:** $r_3 - r_1 \ge 0$
- **Near:** $r_2 \ge 0$ *(o $r_3 + r_2$ in OpenGL $[-w, w]$)*
- **Far:** $r_3 - r_2 \ge 0$

Ogni piano $(a, b, c, d)$ viene normalizzato dividendo per $\sqrt{a^2+b^2+c^2}$. Per testare una Bounding Sphere $(C, R)$:
$$\text{visibile} \iff \forall i \in [0, 5], \quad \mathbf{n}_i \cdot C + d_i \ge -R$$

### 1.2 Two-Pass Hi-Z Occlusion Culling (Temporal Occlusion Culling)
Il frustum culling non scarta gli oggetti nascosti dietro un muro o una montagna. Il **Two-Pass Hi-Z Culling** (usato in *Ubisoft Snowdrop*, *UE5*, *Decima*) risolve il problema interamente su GPU senza readback alla CPU e **senza pop-in di 1 frame**:

```mermaid
flowchart TD
    A[Frame N: Prev-Frame Hi-Z Pyramid] --> B[Pass 1 Compute Culling]
    B -->|Visibili al Frame N-1| C[Draw Pass 1: Occluders]
    B -->|Scartati da Prev Hi-Z| D[Lista Disoccluded Candidates]
    C --> E[Build Current-Frame Hi-Z Pyramid]
    E --> F[Pass 2 Compute Culling su Candidates]
    D --> F
    F -->|Veramente Visibili ora!| G[Draw Pass 2: Disoccluded Objects]
    G --> H[Update Final Hi-Z per Frame N+1]
```

#### Costruzione della Piramide Hi-Z (Depth Pyramid)
Si genera una catena di mipmap del Depth Buffer usando un filtro **Min** (in Reverse-Z, dove `0.0` è lontano e `1.0` è vicino; si usa **Max** in Standard-Z).
- Per ogni pixel del livello mip $m+1$, si prende il `min` dei 4 texel del livello $m$ (e dei bordi dispari con campionamento 3x3 se la risoluzione non è potenza di 2, per garantire conservatività!).

#### Test Occlusion su Hi-Z in Compute Shader
1. Proietta gli 8 vertici dell'AABB dell'oggetto (o la sfera tramite algoritmo di Mara/McGuire) in screen-space ottenendo il rettangolo `[minX, maxX] x [minY, maxY]` e la profondità più vicina `zNearest` (massima in Reverse-Z).
2. Calcola il livello mip `mipLevel` in cui il rettangolo copre al massimo `2x2` texel:
   $$\text{mipLevel} = \left\lceil \log_2\left(\max(\text{width}_{\text{px}}, \text{height}_{\text{px}})\right) \right\rceil$$
3. Campiona i 4 texel del livello `mipLevel` e prendi il valore più lontano `zOccluder = min(d0, d1, d2, d3)` (in Reverse-Z).
4. Se `zNearest < zOccluder`, l'intero AABB è più lontano del punto più lontano dell'occluder -> **CULLATO!**

```glsl
bool isOccludedHiZ(vec2 minUV, vec2 maxUV, float nearestZ_ReverseZ, sampler2D hizPyramid, vec2 hizSize) {
    vec2 sizePx = (maxUV - minUV) * hizSize;
    float mip = ceil(log2(max(sizePx.x, sizePx.y)));
    
    // Campionamento 4 angoli sul mip calcolato
    float d0 = textureLod(hizPyramid, vec2(minUV.x, minUV.y), mip).r;
    float d1 = textureLod(hizPyramid, vec2(maxUV.x, minUV.y), mip).r;
    float d2 = textureLod(hizPyramid, vec2(minUV.x, maxUV.y), mip).r;
    float d3 = textureLod(hizPyramid, vec2(maxUV.x, maxUV.y), mip).r;
    float furthestOccluderZ = min(min(d0, d1), min(d2, d3));
    
    // In Reverse-Z (1 = near, 0 = far): se l'oggetto e' piu' piccolo del depth buffer, e' dietro!
    return nearestZ_ReverseZ < furthestOccluderZ;
}
```

---

## 2. Vertex Cache Optimization (`meshoptimizer`)

Anche prima dei Mesh Shader, l'ordine dei triangoli e dei vertici nell'Index/Vertex Buffer impatta enormemente sulle prestazioni:

1. **Post-Transform Vertex Cache Optimization (Algoritmo di Forsyth / Tom Forsyth 2006):**
   - Le GPU mantengono una cache FIFO/LRU (tipicamente 16–32 vertici) dei vertici già trasformati dal Vertex Shader.
   - Metriche: **ACMR** (*Average Cache Miss Ratio*, vertici trasformati / triangoli; ideale $\approx 0.5$, pessimo $3.0$) e **ATVR** (*Average Transform to Vertex Ratio*, ideale $\approx 1.0$).
   - `meshopt_optimizeVertexCache` riordina gli indici assegnando uno score euristico ai vertici in base alla posizione nella cache e al numero di triangoli rimanenti che li usano.
2. **Overdraw Optimization (`meshopt_optimizeOverdraw`):**
   - Riordina i cluster di triangoli dall'esterno verso l'interno per massimizzare l'**Early-Z Rejection**, mantenendo l'ACMR entro una soglia (es. `1.05x`).
3. **Vertex Fetch Optimization (`meshopt_optimizeVertexFetch`):**
   - Riordina fisicamente il Vertex Buffer nell'ordine in cui i vertici vengono incontrati nell'Index Buffer per massimizzare la località della cache L1/L2 durante i memory fetch.

---

## 3. Meshlets e Task / Mesh Shaders

La pipeline classica (`IA -> VS -> Tess -> GS -> Rasterizer`) usa hardware fisso poco flessibile. Con **DX12 Mesh Shaders** e **Vulkan `VK_EXT_mesh_shader`**, l'intera fase geometrica diventa un modello **compute-like** a due stadi:

```mermaid
flowchart LR
    A[Task / Amplification Shader] -->|Culling + LOD + Emit Meshlets| B[Mesh Shader]
    B -->|Output: Max 64V / 124T| C[Hardware Rasterizer]
    C --> D[Fragment Shader]
```

### 3.1 Cosa è un Meshlet?
Una mesh viene pre-partizionata offline (es. con `meshopt_buildMeshlets`) in piccoli cluster spazialmente coerenti chiamati **Meshlets**:
- **Dimensioni ottimali hardware:**
  - **NVIDIA Turing/Ada/Blackwell:** max `64` vertici, `126` triangoli (multipli di warp 32).
  - **AMD RDNA2/3:** max `64` vertici, `124` triangoli (o 128, wavefront 32/64).
- **Struttura dati compatta:**
  - `vertexOffset`, `vertexCount` (indici globali)
  - `triangleOffset`, `triangleCount` (indici locali `uint8_t` da 0 a 63 -> solo 3 byte per triangolo!)
  - **Bounding Sphere** $(C, R)$ per Frustum & Hi-Z Culling a livello di meshlet.
  - **Normal Cone** $(\text{axis}, \text{cutoff})$ per **Cluster Backface Culling**.

### 3.2 Cluster Backface Culling (Normal Cone)
Se tutti i triangoli di un meshlet puntano lontano dalla camera, possiamo scartare l'intero meshlet (124 triangoli!) in un singolo `dot product` nel **Task Shader**!

Dato il centro della sfera $C$, il raggio $R$, la posizione della camera $P_{\text{cam}}$, l'asse medio delle normali $\mathbf{a}$ e il coseno dell'angolo massimo di apertura $\text{cutoff} = \sin(\theta_{\max})$:

$$\text{backfacing} \iff \frac{C - P_{\text{cam}}}{\|C - P_{\text{cam}}\|} \cdot \mathbf{a} \ge \text{cutoff} + \frac{R}{\|C - P_{\text{cam}}\|}$$

```glsl
// Task Shader (GLSL VK_EXT_mesh_shader)
#version 460
#extension GL_EXT_mesh_shader : require

layout(local_size_x = 32) in;

struct TaskPayload {
    uint meshletIndices[32];
};
taskPayloadSharedEXT TaskPayload payload;
shared uint visibleCount;

void main() {
    uint tid = gl_LocalInvocationID.x;
    if (tid == 0) visibleCount = 0;
    barrier();

    uint meshletID = gl_WorkGroupID.x * 32 + tid;
    if (meshletID < totalMeshlets && isMeshletVisible(meshletID)) {
        uint idx = atomicAdd(visibleCount, 1);
        payload.meshletIndices[idx] = meshletID;
    }
    barrier();

    // Lancia un workgroup di Mesh Shader per ogni meshlet sopravvissuto
    if (tid == 0) {
        EmitMeshTasksEXT(visibleCount, 1, 1);
    }
}
```

---

## 4. Nanite Virtualized Geometry (Unreal Engine 5)

**Nanite** (Brian Karis, SIGGRAPH 2021) elimina il concetto tradizionale di LOD discreti e il limite di polycount, renderizzando asset da decine di milioni di triangoli a **scala sub-pixel** (1 triangolo $\approx$ 1 pixel) a 60 FPS.

### 4.1 I 4 Pilastri di Nanite

#### 1. Cluster Hierarchy come DAG (Directed Acyclic Graph)
I LOD tradizionali su singoli cluster creano **cracks (fessure)** lungo i bordi tra cluster adiacenti a livelli di dettaglio diversi. Nanite risolve il problema costruendo un **DAG**:
1. La mesh ad alta risoluzione viene divisa in **Cluster** da ~128 triangoli (LOD 0).
2. Gruppi di 4–8 cluster adiacenti vengono uniti, **bloccando i vertici sul bordo esterno del gruppo**, e semplificati a metà triangoli (riduzione 2:1) tramite Quadric Error Metrics (QEM).
3. Il risultato viene ridiviso in 2–4 nuovi cluster padre (LOD 1).
4. Si ripete fino a raggiungere un singolo cluster radice.
Poiché i bordi condivisi tra i figli vengono fusi e semplificati insieme, i bordi esterni coincidono **esattamente** tra genitori e figli: **zero cracks senza bisogno di geomorphing o stitching!**

#### 2. Cut Dinamico del DAG in Screen-Space
A runtime, un nodo del DAG viene selezionato per il rendering se e solo se:
$$\text{Error}_{\text{screen}}(\text{Cluster}) \le \tau \quad \land \quad \text{Error}_{\text{screen}}(\text{ParentGroup}) > \tau$$
dove $\tau \approx 1\text{ pixel}$ (proiezione dell'errore geometrico 3D sulla camera). Questo garantisce che ogni cluster nel *cut* sia indipendente e decidibile in parallelo sulla GPU senza comunicazione tra nodi.

#### 3. Persistent Threads BVH Traversal + Two-Pass Hi-Z
Una gerarchia BVH di cluster viene attraversata in un Compute Shader con **Persistent Threads** (una coda di lavoro lock-free in memoria globale) eseguendo Frustum Culling, Occlusion Culling (Two-Pass Hi-Z) e LOD Cut in un'unica passata GPU.

#### 4. Software Rasterizer di Micro-Triangoli vs Hardware Rasterizer
Perché la rasterizzazione hardware è lenta sui micro-triangoli (dimensione 1–4 pixel)?
- L'hardware rasterizza sempre in **2x2 pixel quads** per calcolare le derivate `ddx/ddy`: un triangolo di 1 pixel spreca il **75% dei thread** (helper lanes).
- Inoltre, l'hardware ha limiti di throughput sui triangoli (2–4 triangoli/clock).

**Soluzione Nanite:**
Dopo il culling dei cluster, Nanite smista ogni cluster in due code:
- **Triangoli grandi (es. > 32 pixel o che intersecano il near plane):** Inviati al **Hardware Rasterizer** classico.
- **Micro-triangoli (la stragrande maggioranza!):** Rasterizzati da un **Compute Shader Software Rasterizer**!
  - Ogni thread del compute shader rasterizza un triangolo intero calcolando il bounding box in pixel e iterando i pixel coperti tramite edge functions.
  - Scrive in un **64-bit Visibility Buffer** (`R64_UINT`) impacchettando `(Depth << 32) | (ClusterID << 7) | TriangleID` con una singola istruzione atomica `InterlockedMax(visBuffer[pixel], packedValue)` (in Reverse-Z, il valore `Depth` maggiore vince automaticamente il depth test!).
  - **Risultato:** Fino a **3x più veloce** del rasterizzatore hardware su micro-triangoli, con **zero helper lanes** e zero quad overdraw!

```hlsl
// Core concettuale del Software Rasterizer 64-bit di Nanite (HLSL)
uint64_t packedVis = (uint64_t(asuint(depthReverseZ)) << 32) |
                     (uint64_t(clusterIndex) << 7) |
                     uint64_t(triangleIndex);
// Test di profondita' e scrittura Visibility Buffer in un'unica operazione atomica!
InterlockedMax(RWVisibilityBuffer64[pixelCoord], packedVis);
```

### 4.2 Streaming a Pagine e Compressione
I cluster sono raggruppati in **pagine da 128 KB** compresse (quantizzazione adattiva delle posizioni in coordinate locali del cluster a ~10–14 bit per componente + codifica differenziale degli indici). Le pagine mancanti vengono richieste asincronamente dalla CPU tramite un feedback buffer, consentendo streaming istantaneo da SSD NVMe senza caricamenti bloccanti.
