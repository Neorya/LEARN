# 01 — Renderer Architectures, FrameGraph, GPU-Driven & Visibility Buffer

L'architettura di un motore di rendering moderno non è determinata dalla potenza di calcolo pura (ALU FLOPS), ma dalla **larghezza di banda della memoria (Memory Bandwidth)**, dalla **coerenza dei warp/wavefront** e dalla capacità di saturare la GPU senza stalli della CPU.

---

## 1. Forward vs Deferred Shading e Bandwidth del G-Buffer

### 1.1 Forward Rendering (Classico)
Nel Forward Rendering, ogni triangolo che passa il depth test valuta tutte le luci attive nello stesso fragment shader.
- **Complessità:** $O(N_{\text{geom}} \times N_{\text{lights}})$ per pixel.
- **Pro:** Supporto nativo per MSAA, materiali arbitrari (trasparenti, peli, pelle, shader custom) senza limiti di layout di memoria, bandwidth ridotto su GPU mobile (TBDR).
- **Contro:** Overdraw catastrofico in scene complesse (anche con un Depth Pre-Pass, il costo di light loop cresce linearmente con le luci).

### 1.2 Deferred Shading e G-Buffer
Il Deferred Shading disaccoppia la **geometria** dall'**illuminazione** in due fasi:
1. **Geometry Pass:** Rasterizza tutta la geometria opaca scrivendo gli attributi di superficie in Multiple Render Targets (MRT) chiamati **G-Buffer**.
2. **Lighting Pass:** Per ogni luce (o in un unico fullscreen/compute pass), legge il G-Buffer e calcola il contributo luminoso: complessità $O(N_{\text{geom}} + N_{\text{pixels}} \times N_{\text{lights\_affecting}})$.

#### Analisi Bandwidth di un G-Buffer AAA (es. 4K `3840x2160` @ 60 FPS)
Un G-Buffer naive non compresso è un killer di performance:

| Render Target | Formato | Bit/Pixel | Contenuto |
|---|---|---|---|
| `RT0` | `RGBA8_SRGB` | 32 bit | BaseColor (RGB) + AO / Material ID (A) |
| `RT1` | `RGB10A2_UNORM` | 32 bit | World Normal codificata in **Octahedral 10+10** o 16+16 (`RG16_SNORM`) |
| `RT2` | `RGBA8_UNORM` | 32 bit | Roughness (R), Metallic (G), Specular/Reflectance (B), ShadingModelID (A) |
| `RT3` | `R11G11B10_FLOAT` | 32 bit | Emissive + Indirect GI pre-accumulata |
| `Depth` | `D32_SFLOAT` | 32 bit | Reverse-Z Depth (`1.0` near, `0.0` far) per ricostruzione posizione |
| **Totale** | — | **160 bit (20 B)** | **Scrittura + Lettura ≈ 40 B/pixel** |

A risoluzione 4K ($8.29 \times 10^6$ pixel) a 60 FPS:
$$\text{Bandwidth}_{\text{G-Buffer}} = 8.29\text{M} \times 40\text{ B} \times 60\text{ Hz} \approx 19.9\text{ GB/s solo per il G-Buffer!}$$
E questo **senza** contare motion vectors, mipmaps, overdraw, shadow maps e post-processing.

#### Ricostruzione della Posizione dal Depth Buffer (Reverse-Z)
Non si memorizza mai `WorldPosition` nel G-Buffer (risparmiando 96 bit/pixel). Si ricostruisce in shader dal depth buffer:

```glsl
vec3 reconstructWorldPos(vec2 uv, float depth, mat4 invViewProj) {
    // NDC: xy in [-1, 1], z in [0, 1] (Vulkan / DX12)
    vec4 ndc = vec4(uv * 2.0 - 1.0, depth, 1.0);
    vec4 world = invViewProj * ndc;
    return world.xyz / world.w;
}
```

#### Codifica Ottaedrica delle Normali (Octahedral Encoding)
Riduce una normale `vec3` (96 bit) a `vec2` (20–32 bit) con errore angolare $< 0.05^\circ$:

```glsl
vec2 octWrap(vec2 v) {
    return (1.0 - abs(v.yx)) * mix(vec2(-1.0), vec2(1.0), greaterThanEqual(v.xy, vec2(0.0)));
}

vec2 encodeNormalOct(vec3 n) {
    n /= (abs(n.x) + abs(n.y) + abs(n.z));
    n.xy = n.z >= 0.0 ? n.xy : octWrap(n.xy);
    return n.xy * 0.5 + 0.5;
}

vec3 decodeNormalOct(vec2 f) {
    f = f * 2.0 - 1.0;
    vec3 n = vec3(f.x, f.y, 1.0 - abs(f.x) - abs(f.y));
    float t = clamp(-n.z, 0.0, 1.0);
    n.xy += mix(vec2(t), vec2(-t), greaterThanEqual(n.xy, vec2(0.0)));
    return normalize(n);
}
```

---

## 2. Tiled Shading (Forward+) e Clustered Shading

### 2.1 Tiled Deferred & Forward+ (Tiled Forward)
Lo schermo viene suddiviso in tile 2D (tipicamente `16x16` pixel). Dopo un **Depth Pre-Pass**, un Compute Shader calcola il `minDepth` e `maxDepth` di ogni tile tramite atomic/shared-memory reduction, costruisce un frustum 3D stretto per il tile e testa tutte le luci della scena (migliaia di point/spot lights) popolando una `TileLightList`.

**Problema del Tiled Shading — Depth Discontinuity:**
Se un tile contiene un oggetto in primo piano ($z = 2\text{ m}$) e lo sfondo ($z = 500\text{ m}$), il frustum del tile si allunga da 2 m a 500 m, includendo decine di luci intermedie che non colpiscono nessun pixel reale. Inoltre, gli oggetti **trasparenti** non sono presenti nel depth pre-pass.

### 2.2 Clustered Shading (Olsson et al. 2012 — DOOM 2016 / id Tech 7 / Frostbite)
Risolve entrambi i problemi aggiungendo una **terza dimensione (Z)** ai tile, suddividendo l'intero view frustum in una griglia 3D di **Cluster (Froxels)**, tipicamente `16 x 9 x 24` = 3,456 cluster.

#### Suddivisione Logaritmica lungo Z
Una suddivisione lineare lungo Z spreca troppa risoluzione lontano dalla camera. Si usa una partizione esponenziale (proporzionale alla profondità) in modo che i cluster siano approssimativamente cubici nello spazio view:

$$z_k = z_{\text{near}} \cdot \left(\frac{z_{\text{far}}}{z_{\text{near}}}\right)^{\frac{k}{N_z}}, \qquad k \in \{0, 1, \dots, N_z\}$$

Dato un pixel con profondità lineare view-space $z > 0$, l'indice della slice $k$ si ottiene in $O(1)$:

$$k = \left\lfloor \frac{\ln(z / z_{\text{near}})}{\ln(z_{\text{far}} / z_{\text{near}})} \cdot N_z \right\rfloor = \left\lfloor \log_2(z) \cdot \text{scale} + \text{bias} \right\rfloor$$

dove:
$$\text{scale} = \frac{N_z}{\log_2(z_{\text{far}} / z_{\text{near}})}, \qquad \text{bias} = -\frac{N_z \cdot \log_2(z_{\text{near}})}{\log_2(z_{\text{far}} / z_{\text{near}})}$$

#### Vantaggi del Clustered Shading
- **Indipendente dalla geometria:** Il light culling può essere eseguito in **Async Compute** in parallelo al Shadow Pass o al Depth Pre-Pass.
- **Unifica Opachi, Trasparenti e Volumetrici:** Qualsiasi shader (Forward, Deferred, Volumetric Fog, Particelle) fa un semplice lookup 3D nella `ClusterLightGrid` usando `(pixelCoord / tileSize, sliceZ)`.

```mermaid
flowchart LR
    A[Camera Frustum] --> B[Compute: Build Cluster AABBs 16x9x24]
    B --> C[Compute: Cull Lights/Decals/Probes vs AABBs]
    C --> D[Global Light Index List + Cluster Offset/Count]
    D --> E[Opaque Shading Pass]
    D --> F[Transparent Forward Pass]
    D --> G[Volumetric Fog Pass]
```

---

## 3. Render Graph (FrameGraph)

Introdotto da Yuriy O'Donnell (EA Frostbite, GDC 2017) e adottato da Unreal Engine 5 (`FRDGBuilder`), Unity URP/HDRP e Godot, il **Render Graph** è una rappresentazione dichiarativa ad alto livello dell'intero frame come **DAG (Directed Acyclic Graph)**.

### 3.1 Le 3 Fasi di un FrameGraph
1. **Setup Phase (Dichiarazione):** Ogni pass dichiara le risorse virtuali che **crea**, **legge** e **scrive** (es. `ShadowPass` scrive `ShadowMap`, `LightingPass` legge `ShadowMap` e `GBuffer`, scrive `HDRColor`). Non viene allocata alcuna memoria GPU in questa fase!
2. **Compile Phase (Analisi & Ottimizzazione):**
   - **Dead Pass Culling:** Partendo dalla risorsa finale (`Backbuffer`), si risale il grafo all'indietro; tutti i pass i cui output non sono mai letti vengono eliminati a costo zero.
   - **Automatic Barrier Insertion:** Confrontando lo stato di utilizzo di una risorsa tra il pass $i$ (es. `COLOR_ATTACHMENT_WRITE`) e il pass $j$ (es. `SHADER_READ_ONLY_OPTIMAL`), il FrameGraph inserisce automaticamente `vkCmdPipelineBarrier2` o `D3D12_RESOURCE_BARRIER`, raggruppando più barrier in un'unica chiamata per ridurre i flush della GPU.
   - **Transient Memory Aliasing:** Calcola il *lifetime* `[firstPass, lastPass]` di ogni risorsa temporanea. Due texture con lifetime disgiunti (es. `SSAO_Temp` usata nei pass 2–3 e `Bloom_Mip0` usata nei pass 8–10) vengono mappate sullo **stesso blocco di memoria fisica GPU** (`vkBindImageMemory` / `CreatePlacedResource` su un heap condiviso), riducendo il consumo di VRAM del **40%–60%**.
   - **Async Compute Scheduling:** Pass senza dipendenze dirette sulla graphics queue (es. Cluster Light Culling, SSAO, Particle Sim) vengono spostati sulla Compute Queue con inserimento automatico di semafori/fences.
3. **Execute Phase:** Esegue i pass sopravvissuti nell'ordine topologico calcolato, registrando i command buffer (anche in multi-threading).

```cpp
// Esempio concettuale di API Render Graph (stile Frostbite / UE5 RDG)
struct GBufferData {
    RGTextureHandle albedo;
    RGTextureHandle normal;
    RGTextureHandle depth;
};

auto& gbuffer = graph.addPass<GBufferData>("GBufferPass",
    [&](RGBuilder& builder, GBufferData& data) {
        data.albedo = builder.createTexture("GBuf_Albedo", {w, h, Format::RGBA8_SRGB});
        data.normal = builder.createTexture("GBuf_Normal", {w, h, Format::RGB10A2_UNORM});
        data.depth  = builder.createTexture("MainDepth",   {w, h, Format::D32_SFLOAT});
        builder.writeColor(data.albedo, 0);
        builder.writeColor(data.normal, 1);
        builder.writeDepth(data.depth);
    },
    [=](const GBufferData& data, CommandList& cmd) {
        cmd.drawIndirect(scene.opaqueIndirectBuffer, scene.drawCount);
    });
```

---

## 4. GPU-Driven Rendering (`MultiDrawIndirect`)

Nel rendering tradizionale CPU-driven, la CPU itera su ogni mesh, fa frustum culling, ordina per materiale e invia migliaia di `vkCmdDrawIndexed`. Con 100.000 oggetti, la CPU diventa il collo di bottiglia.

Nel **GPU-Driven Rendering** (introdotto in *Assassin's Creed Unity* e perfezionato in *Horizon*, *UE5*, *Alan Wake 2*):
1. **Unificazione dei Buffer (Mega-Buffers):** Tutti i vertici e gli indici della scena risiedono in pochissimi buffer globali (`GlobalVertexBuffer`, `GlobalIndexBuffer`), mentre le texture sono indirizzate tramite **Bindless Descriptor Indexing** (`sampler2D globalTextures[]`).
2. **Compute Culling Pass:** Un singolo Compute Shader legge l'array di tutte le istanze (`InstanceData[]`), esegue Frustum Culling, Occlusion Culling (Hi-Z) e LOD Selection.
3. **Draw Compaction:** Per ogni istanza visibile, il compute shader incrementa atomicamente un contatore (`atomicAdd(drawCount, 1)`) e scrive un comando `VkDrawIndexedIndirectCommand` nel buffer indiretto.
4. **Single Indirect Draw Call:** La CPU emette **una sola** chiamata:
   ```cpp
   vkCmdDrawIndexedIndirectCount(
       cmd, indirectBuffer, 0,
       countBuffer, 0,
       maxDrawCount, sizeof(VkDrawIndexedIndirectCommand)
   );
   ```

```glsl
// Struttura standard di un comando indiretto in GLSL/Vulkan
struct DrawIndexedIndirectCommand {
    uint indexCount;
    uint instanceCount;
    uint firstIndex;
    int  vertexOffset;
    uint firstInstance; // Usato per indicizzare InstanceData[] nel Vertex Shader!
};
```

---

## 5. Visibility Buffer

Proposto da Burns & Hunt (2013) e diventato pilastro di **Unreal Engine 5 (Nanite)**, *Horizon Forbidden West* e *The Forge*, il **Visibility Buffer** sostituisce il G-Buffer pesante con un singolo render target compatto (`R32_UINT` o `R64_UINT`).

### 5.1 Come Funziona
1. **Visibility Pass (Ultra-leggero):** Rasterizza la geometria scrivendo **solo 32 o 64 bit per pixel**:
   - `DrawID / InstanceID` (es. 16–24 bit)
   - `TriangleID / PrimitiveID` (es. 8–16 bit)
   - *(Opzionale nel 64-bit Visibility Buffer di Nanite)*: `Depth` nei 32 bit alti per eseguire software rasterization tramite `InterlockedMax` atomico.
2. **Material Classification & Binning (Compute):** Analizza il Visibility Buffer, determina quali `MaterialID` sono presenti in ogni tile `8x8` o `16x16` e costruisce liste di tile (o indirect dispatch) raggruppati per materiale.
3. **Material Shading Pass (Compute / Fullscreen):** Per ogni materiale attivo, processa solo i pixel che appartengono a quel materiale:
   - Legge `InstanceID` e `TriangleID` dal Visibility Buffer.
   - Recupera i 3 vertici `v0, v1, v2` dal `GlobalVertexBuffer` + `GlobalIndexBuffer`.
   - Proietta i 3 vertici in clip-space e calcola analiticamente le **coordinate baricentriche** $(\lambda_0, \lambda_1, \lambda_2)$ e le **derivate parziali** $\left(\frac{\partial \lambda}{\partial x}, \frac{\partial \lambda}{\partial y}\right)$ per il mipmap selection delle texture (`textureGrad`), eliminando completamente le **quad overdraw penalties (2x2 pixel quads)** dei fragment shader tradizionali!

### 5.2 Confronto Architetture

| Architettura | Bandwidth G-Buf | Gestione Luci | Overdraw Shading | MSAA | Micro-Triangoli | Uso Tipico |
|---|---|---|---|---|---|---|
| **Forward** | 0 B | $O(N_{\text{lights}})$ | Alto | Nativo | Scarso (2x2 quads) | Mobile, VR, Trasparenti |
| **Forward+ / Clustered** | 0 B | $O(N_{\text{cluster}})$ | Medio | Nativo | Scarso | id Tech 7, VR AAA |
| **Deferred (Clustered)** | 16–32 B/px | $O(N_{\text{cluster}})$ | Zero | Complesso | Scarso | Frostbite, CryEngine |
| **Visibility Buffer** | **4–8 B/px** | $O(N_{\text{cluster}})$ | **Zero** | Supportabile | **Eccellente** | **UE5 Nanite, Decima** |

### Calcolo Analitico delle Baricentriche e Derivate (Visibility Buffer)
Dato il triangolo proiettato in NDC $(p_0, p_1, p_2)$ con inversi di $w$ $(w_0^{-1}, w_1^{-1}, w_2^{-1})$ e la coordinata NDC del pixel $p$:
- Si calcolano le equazioni degli edge $E_i(p) = (p - p_j) \times (p_k - p_j)$ e il determinante $D = E_0 + E_1 + E_2$.
- Le baricentriche perspective-correct sono:
  $$\lambda_i = \frac{E_i \cdot w_i^{-1}}{\sum_{j=0}^2 E_j \cdot w_j^{-1}}$$
- Le derivate $\frac{\partial \text{uv}}{\partial x}, \frac{\partial \text{uv}}{\partial y}$ si derivano analiticamente con la regola del quoziente (senza bisogno dei pixel adiacenti del quad 2x2!), permettendo `textureGrad(tex, uv, duvdx, duvdy)` direttamente in un Compute Shader.
