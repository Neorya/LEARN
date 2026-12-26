# 02 — Ray Tracing, BVH (SAH) & Hardware Ray Tracing (Vulkan KHR / DXR)

Senza una struttura di accelerazione spaziale, testare un raggio contro $N$ triangoli costa $O(N)$: per 10 milioni di triangoli a 1080p, un singolo frame richiederebbe $2 \times 10^{13}$ test! Una **Bounding Volume Hierarchy (BVH)** riduce il costo a **$O(\log N)$** (~25–40 nodi visitati per raggio).

---

## 1. Costruzione BVH: Surface Area Heuristic (SAH) & Binned SAH

### 1.1 Perché la Surface Area Heuristic (SAH)?
La probabilità geometrica che un raggio casuale che colpisce un AABB padre $P$ colpisca anche un AABB figlio $C \subset P$ è proporzionale al rapporto delle loro **aree superficiali**:
$$P(C \mid P) = \frac{S(C)}{S(P)}, \qquad S(\text{AABB}) = 2(w h + h d + d w)$$

Di conseguenza, il costo atteso di dividere un nodo $P$ in due figli $(L, R)$ contenenti rispettivamente $N_L$ e $N_R$ primitive è:

$$\text{Cost}(L, R) = C_{\text{trav}} + \frac{S(L)}{S(P)} N_L C_{\text{isect}} + \frac{S(R)}{S(P)} N_R C_{\text{isect}}$$

Se il costo minimo trovato su tutti gli split è peggiore del costo di non dividere ($N_P \cdot C_{\text{isect}}$), il nodo diventa una **foglia**.

### 1.2 Binned SAH (Ingo Wald 2007) — $O(N \log N)$ Veloce
Valutare esattamente tutti i $3N$ piani di taglio è lento ($O(N \log^2 N)$). **Binned SAH** proietta i centroidi dei triangoli su ciascuno dei 3 assi $(X, Y, Z)$ e li raggruppa in $B$ **bin** (tipicamente $B = 8$ o $16$):
1. Un singolo passaggio lineare aggiorna `binCount[b]` e `binBounds[b]` per ogni bin.
2. Uno sweep da sinistra a destra e da destra a sinistra valuta i $B - 1$ piani di taglio in tempo $O(B)$ costante.
3. Produce BVH di qualità pari al **99%** del Full SAH con una velocità di costruzione **10x superiore**.

*(Per geometrie altamente dinamiche su GPU si usa **LBVH / HLBVH**, che ordina i centroidi lungo una **curva Z-order di Morton** a 30 bit con Radix Sort parallelo costruendo milioni di triangoli in < 2 ms).*

---

## 2. Traversal: Slab Method, Ordered Traversal & Wide BVH

### 2.1 Ray-AABB Intersection — Slab Method (Kay-Kajiya / Majercik)
Un AABB è l'intersezione di 3 coppie di piani paralleli (*slabs*). Pre-calcolando `invDir = 1.0 / ray.dir`:

```cpp
inline bool intersectAABB(
    const Vec3& orig, const Vec3& invDir, float tMax,
    const Vec3& bMin, const Vec3& bMax, float& tHit)
{
    float tx1 = (bMin.x - orig.x) * invDir.x;
    float tx2 = (bMax.x - orig.x) * invDir.x;
    float tmin = std::min(tx1, tx2);
    float tmax = std::max(tx1, tx2);

    float ty1 = (bMin.y - orig.y) * invDir.y;
    float ty2 = (bMax.y - orig.y) * invDir.y;
    tmin = std::max(tmin, std::min(ty1, ty2));
    tmax = std::min(tmax, std::max(ty1, ty2));

    float tz1 = (bMin.z - orig.z) * invDir.z;
    float tz2 = (bMax.z - orig.z) * invDir.z;
    tmin = std::max(tmin, std::min(tz1, tz2));
    tmax = std::min(tmax, std::max(tz1, tz2));

    tHit = tmin;
    // Nota: in produzione si aggiunge un margine ULP (1 + 2*gamma_3) su tmax per "waterproofness"!
    return tmax >= std::max(0.0f, tmin) && tmin < tMax;
}
```

### 2.2 Stack-Based Ordered Traversal (Near-Child First)
Durante il traversal, si testa sempre **entrambi** i figli $(L, R)$:
- Se colpisce entrambi, si fa **push sullo stack del figlio più lontano** e si scende immediatamente nel **figlio più vicino** (`nearChild`).
- **Perché è cruciale?** Trovando subito un'intersezione vicina si riduce `ray.tMax`: quando si farà pop del figlio lontano, il test `tHitFar < ray.tMax` scarterà istantaneamente interi sottoalberi senza mai visitarli!
- **Wide BVH (BVH4 / BVH8 — Embree / NVIDIA RT Cores):** Invece di 2 figli, ogni nodo ha 4 o 8 figli compressi (quantizzati a 8 bit rispetto al parent AABB, stile *Compressed Wide BVH* di Ylitie/NVIDIA), testati in parallelo con una singola istruzione SIMD (AVX2) o in hardware nei RT Cores.

---

## 3. Gerarchia a Due Livelli: BLAS & TLAS

Per animare migliaia di istanze e personaggi a 60 FPS senza ricostruire l'intera scena:

```mermaid
flowchart TD
    A[TLAS - Top-Level Acceleration Structure] --> B[Instance 0: Transform M0]
    A --> C[Instance 1: Transform M1]
    A --> D[Instance 2: Skinned Character]
    B --> E[BLAS Mesh A - Object Space]
    C --> E
    D --> F[BLAS Skinned - Refit per Frame]
```

- **BLAS (Bottom-Level Acceleration Structure):** Contiene i triangoli reali di una singola mesh nel proprio **Object Space**. Costruita una sola volta al caricamento. Per mesh deformabili (skinned), si usa **BVH Refit** (aggiorna solo gli AABB dal basso verso l'alto in < 0.2 ms, con rebuild periodico quando la topologia si degrada).
- **TLAS (Top-Level Acceleration Structure):** Contiene solo i riferimenti alle BLAS + matrice di trasformazione $3\times 4$ (`WorldToObject` / `ObjectToWorld`), `InstanceCustomIndex`, `VisibilityMask` e `SBTOffset`. Ricostruita da zero a ogni frame in pochi microsecondi!

---

## 4. Hardware Ray Tracing: Vulkan KHR & DirectX Raytracing (DXR)

Le GPU moderne (NVIDIA RTX RT Cores, AMD RDNA2/3 Ray Accelerators, Intel Arc) eseguono traversal BVH e intersezione triangoli in unità hardware dedicate. Esistono due modelli di programmazione:

### 4.1 Ray Tracing Pipeline (`VK_KHR_ray_tracing_pipeline` / DXR `TraceRay`)

```mermaid
flowchart LR
    RG[Ray Generation Shader] -->|traceRayEXT| HW[HW BVH Traversal]
    HW -->|AABB Custom| IS[Intersection Shader]
    HW -->|Triangolo non opaco| AH[Any-Hit Shader]
    HW -->|Intersezione piu' vicina| CH[Closest-Hit Shader]
    HW -->|Nessuna intersezione| MS[Miss Shader]
    CH -->|Raggio secondario| HW
    CH --> RG
    MS --> RG
```

1. **Ray Generation (`rgen`):** Entry point 2D/3D (es. 1 thread per pixel). Genera il raggio primario, chiama `traceRayEXT(...)` e scrive il risultato nell'immagine di output.
2. **Intersection (`rint`):** Solo per primitive procedurali (sfere, curve/capelli, volumi). Per triangoli è implementato in hardware fisso!
3. **Any-Hit (`rahit`):** Invocato per ogni intersezione candidata su geometria **non opaca** (es. alpha-cutout foglie). *Attenzione performance:* interrompe il traversal hardware -> marcare sempre le mesh opache con `VK_GEOMETRY_OPAQUE_BIT_KHR`!
4. **Closest-Hit (`rchit`):** Invocato una sola volta sull'intersezione più vicina. Valuta materiale, texture e lancia raggi secondari (shadow/bounce).
5. **Miss (`rmiss`):** Invocato se il raggio non colpisce nulla (es. campiona Skybox/Atmosphere).

### 4.2 Shader Binding Table (SBT)
La **SBT** è un buffer GPU che collega ciascuna geometria/istanza nella TLAS agli shader handle (`ClosestHit`, `AnyHit`, `Intersection`) e ai suoi parametri locali (*Shader Record Data*, es. puntatori a Vertex/Index Buffer e MaterialID).

La formula di indicizzazione dell'Hit Group nella SBT è (Vulkan / DXR):
$$\text{HitGroupIndex} = \text{InstanceSBTOffset} + \text{GeometryIndex} \times \text{SBTstride} + \text{SBToffset}$$
- `SBToffset` permette di avere più tipi di raggi nella stessa pipeline (es. `0` = Radiance Ray con shading completo, `1` = Shadow Ray ultraleggero).
- Gli indirizzi base delle 4 regioni della SBT (`RayGen`, `Miss`, `HitGroup`, `Callable`) devono rispettare l'allineamento hardware `shaderGroupBaseAlignment` (es. 64 byte).

### 4.3 Inline Ray Tracing (`VK_KHR_ray_query` / DXR 1.1 `RayQuery`)
Permette di tracciare raggi **direttamente dentro un Compute Shader o Fragment Shader** senza bisogno della SBT né di una Ray Tracing Pipeline dedicata! È amatissimo nei motori AAA (es. **UE5 Lumen**, *Metro Exodus Enhanced*, *Doom Eternal*) per ombre ray-traced, riflessi ibridi e probe updates (DDGI) perché evita la divergenza di shader invocation e si integra perfettamente nel Render Graph.

```glsl
// Inline Ray Tracing (GLSL VK_KHR_ray_query) per Shadow Ray in un Compute Shader
rayQueryEXT rq;
rayQueryInitializeEXT(rq, topLevelAS,
    gl_RayFlagsTerminateOnFirstHitEXT | gl_RayFlagsOpaqueEXT,
    0xFF, origin, 0.001, lightDir, lightDist);

while (rayQueryProceedEXT(rq)) { } // Traversal hardware completo

bool inShadow = (rayQueryGetIntersectionTypeEXT(rq, true) != gl_RayQueryCommittedIntersectionNoneEXT);
```
