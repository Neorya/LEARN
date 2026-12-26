# 05 — DirectX 11, Metal, WebGPU & GPU Debugging/Profiling (RenderDoc, Nsight, PIX, Tracy)

---

## 1. Confronto Architetturale: DX11, Apple Metal & WebGPU

| API | Livello Astrazione | Piattaforme | Punti di Forza & Peculiarità Architetturali |
| :--- | :--- | :--- | :--- |
| **DirectX 11** | Medio-Alto (Implicito) | Windows | API matura, stabile e rapidissima da prototipare. Ha *Deferred Contexts* per multithreading (spesso emulati dal driver), ma nessuna Async Compute reale e sincronizzazione automatica nascosta. |
| **Apple Metal 3** | Medio-Basso (Esplicito pulito) | macOS, iOS, iPadOS | API elegantissima e coerente. Su **Apple Silicon** sfrutta **Unified Memory** (CPU e GPU condividono la stessa RAM → zero copie PCIe!) e architettura **TBDR** (*Tile-Based Deferred Rendering* con Tile Memory on-chip velocissima e *Imageblocks* per Deferred Shading senza banda RAM). |
| **WebGPU** | Moderno Esplicito + Safe | Browser (Chrome/Firefox/Safari) & Native (`wgpu`/`Dawn`) | Successore di WebGL. Supporta **Compute Shaders**, pipeline precompilate, binding espliciti (`GPUBindGroup`), linguaggio **WGSL** memory-safe e traduzione nativa su Vulkan/DX12/Metal. |
| **Vulkan 1.3 / DX12** | Massimo Controllo | Cross-platform / Windows+Xbox | Controllo totale su memoria, barriere, Async Compute, Mesh Shaders, Hardware Ray Tracing (`VK_KHR_ray_tracing_pipeline` / DXR). |

### Architettura IMR vs TBDR (Desktop vs Mobile/Apple Silicon)
- **IMR (Immediate Mode Rendering — NVIDIA/AMD Desktop):** ogni triangolo attraversa subito Vertex → Rasterizer → Fragment → VRAM. Sfrutta enormi cache L2 (fino a 96 MB) e banda VRAM altissima.
- **TBDR (Tile-Based Deferred Rendering — Apple Silicon, Adreno, Mali):** prima esegue tutti i Vertex Shader e smista i triangoli in una griglia di **Tile** (es. 32×32 pixel) in memoria (*Binning Pass*). Poi renderizza una Tile alla volta tenendo Color + Depth completamente nella **SRAM on-chip** della GPU e scrivendo in RAM una sola volta a fine tile!
  - **Regola d'oro TBDR:** imposta sempre `LoadAction = Clear` (o `DontCare`) e `StoreAction = DontCare` per i Depth Buffer temporanei: eviti inutili trasferimenti RAM ↔ On-Chip Tile Memory!

---

## 2. Debugging Professionale di un Frame: RenderDoc

**RenderDoc** è lo strumento open-source indispensabile di ogni Graphics Programmer (supporta Vulkan, DX11, DX12, OpenGL). Cattura l'intera sequenza di comandi GPU di un singolo frame e permette di ispezionare ogni singolo bit.

### Workflow Sistematico di Analisi di un Frame in RenderDoc

```mermaid
flowchart TD
    C["1. Cattura Frame (F12)\nin RenderDoc"] --> EB["2. Event Browser\nTrova la Draw Call incriminata"]
    EB --> MV["3. Mesh Viewer\nVS Input vs VS Output\n(Clip Space / Winding / NaN)"]
    EB --> PS["4. Pipeline State\nDepth Test, Cull Mode,\nBlend, Viewport, Bindings"]
    EB --> TV["5. Texture Viewer\nIspeziona Color, Depth,\nG-Buffer, Mipmaps, sRGB"]
    TV --> PH["6. Pixel History\nTutti i draw che hanno\ntoccato il pixel (x,y)"]
    PH --> SD["7. Shader Debugger\nStep-by-step per singolo\npixel o vertice!"]
```

### Checklist Forense per i 5 Bug Grafici Più Comuni
1. **Schermo completamente nero / triangolo invisibile:**
   - Controlla **Mesh Viewer → VS Output**: le coordinate sono dentro $[-w, w]$? Ci sono `NaN`?
   - Controlla **Pipeline State → Rasterizer**: il *Cull Mode* sta scartando il triangolo per winding order invertito? Il *Viewport* ha dimensioni `(0, 0)`?
   - Usa **Pixel History** sul pixel dove dovrebbe apparire l'oggetto: ti dirà esattamente *"Failed Depth Test"*, *"Back-face culled"* o *"Discarded"*!
2. **Texture nera o corrotta:**
   - Verifica nel **Texture Viewer** se i dati sono effettivamente arrivati in VRAM.
   - Controlla i **Mipmaps**: se usi `LINEAR_MIPMAP_LINEAR` ma hai caricato solo il Mip 0 senza chiamare `GenerateMipmap`, la texture risulterà nera (incomplete texture)!
   - In Vulkan, controlla se il Layout della texture è `SHADER_READ_ONLY_OPTIMAL`.
3. **Colori troppo scuri o slavati:**
   - Doppio gamma encoding o mancata conversione `sRGB` → Linear! Verifica se il formato della texture Albedo è `RGBA8_SRGB` e se lo swapchain fa conversione automatica.
4. **Dati UBO/SSBO sballati:**
   - Apri il **Buffer Viewer** in RenderDoc e applica il layout della struct: scoprirai subito un mismatch di padding `std140` tra C++ e GLSL (`vec3` allineato a 16 byte)!
5. **Shading errato su un singolo pixel:**
   - Tasto destro sul pixel nel Texture Viewer → **Debug Pixel**: RenderDoc esegue lo shader riga per riga mostrando il valore di ogni registro (`N`, `L`, `H`, `uv`, `dFdx`)!

---

## 3. Profiling Hardware: Nsight Graphics, PIX e Tracy

RenderDoc è un **debugger di correttezza**, NON un profiler di performance (la sua cattura altera i timing). Per ottimizzare gli FPS si usano profiler hardware:

### 3.1 NVIDIA Nsight Graphics (GPU Trace & Roofline)
- **SOL (Speed-of-Light) %:** mostra la percentuale di utilizzo di ogni unità hardware (`SM Compute`, `VRAM Bandwidth`, `L1/TEX`, `ROP`, `Rasterizer`).
  - Se `VRAM % > 80%` e `SM % < 30%` → sei **Memory-Bound** (comprimi i G-Buffer, usa `FP16`, migliora cache locality/coalescing, usa mipmaps).
  - Se `SM % > 80%` e `VRAM % < 30%` → sei **Compute-Bound** (semplifica shader, riduci `sin`/`pow`/cicli, usa LUT).
- **Warp Stall Reasons:** ti dice *perché* i Warp stanno aspettando!
  - `Long Scoreboard` → in attesa di letture Texture / VRAM (latenza memoria).
  - `Short Scoreboard` → in attesa di Shared Memory / istruzioni speciali (`SFU`: `rsqrt`, `sin`).
  - `Barrier` → thread fermi su `barrier()` (workgroup sbilanciato).
  - `Math Pipe Throttle` → ALU saturate.

### 3.2 PIX on Windows (DirectX 12)
Lo strumento ufficiale Microsoft per DX12/Xbox: offre **GPU Captures** (stile RenderDoc), **Timing Captures** (timeline CPU + GPU + Async Compute + Queue waits al microsecondo) e visualizzazione diretta di **Wave Occupancy** e **Resource Barriers**.

### 3.3 Tracy Profiler (CPU + GPU Real-Time)
Profiler open-source a latenza nanosecondo integrabile direttamente nel codice C++ dell'engine:
- Traccia simultaneamente **CPU Zones** (`ZoneScoped`), lock contention, allocazioni di memoria e **GPU Zones** (`TracyVkZone` / `TracyD3D12Zone` / `TracyGpuZone`) tramite query hardware `vkCmdWriteTimestamp`.
- Ideale per individuare istantaneamente se il frame è **CPU-Bound** (es. troppe draw call o attesa `vkWaitForFences`) o **GPU-Bound**, e per verificare se CPU e GPU lavorano davvero in parallelo (*frame pipelining* con 2 frames-in-flight).
