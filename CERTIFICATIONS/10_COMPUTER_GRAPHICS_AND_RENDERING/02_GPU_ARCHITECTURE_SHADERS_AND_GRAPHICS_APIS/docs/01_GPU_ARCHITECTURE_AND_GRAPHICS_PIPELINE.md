# 01 — GPU Architecture & A Trip Through the Graphics Pipeline

Per scrivere shader e renderer davvero veloci non basta conoscere la sintassi di GLSL o Vulkan: bisogna sapere come il silicio di una GPU esegue i thread, gestisce la memoria e nasconde la latenza.

---

## 1. CPU vs GPU: Latenza vs Throughput

- **CPU (Latency-Oriented):** pochi core potentissimi, enormi cache L1/L2/L3, branch predictor sofisticati ed esecuzione *Out-of-Order* per eseguire **un singolo thread** il più velocemente possibile.
- **GPU (Throughput-Oriented):** migliaia di ALU semplici, cache L1 piccole, quasi nessun branch predictor: nasconde la latenza della VRAM (400–800 cicli!) mantenendo **decine di gruppi di thread residenti contemporaneamente** e commutando contesto in **0 cicli** (zero-overhead context switch) non appena un gruppo si ferma in attesa di una lettura in memoria.

---

## 2. A Trip Through the Graphics Pipeline

```mermaid
flowchart LR
    IA["Input Assembler\nVertex Fetch"] --> VS["Vertex Shader\n(Programmabile)"]
    VS --> PA["Primitive Assembly\nClipping & Culling"]
    PA --> RAST["Rasterizer\n2x2 Pixel Quads"]
    RAST --> EZ["Early-Z / Hi-Z\nDepth Culling"]
    EZ --> FS["Fragment / Pixel\nShader (Progr.)"]
    FS --> ROP["ROP / Output Merger\nBlending & MSAA"]
```

*(Nota moderna: nelle GPU DX12 Ultimate / Vulkan 1.3+, l'intero front-end `IA -> VS -> Tessellation -> Geometry Shader` può essere sostituito dalla pipeline **Task/Amplification Shader → Mesh Shader**, che funziona come un Compute Shader capace di fare frustum/occlusion culling per meshlet da 64–128 triangoli direttamente su GPU!)*

### Early-Z e Hi-Z (Hierarchical Z)
Prima ancora di lanciare il costoso Fragment Shader, la GPU testa la profondità del pixel (o di un'intera tile 8×8 tramite **Hi-Z**) contro il Depth Buffer.
**Attenzione — Cosa DISABILITA Early-Z?**
1. Scrivere esplicitamente `gl_FragDepth` / `SV_Depth` nel Fragment Shader (a meno di usare `layout(depth_greater)` / `conservative depth`).
2. Usare `discard` / `clip()` (alpha testing): la GPU non può aggiornare lo Z-Buffer prima dello shader perché il frammento potrebbe venire scartato!
3. Scritture UAV/SSBO/Image Store con side-effects senza `layout(early_fragment_tests) in;`.

> **Best Practice:** esegui sempre un **Depth Pre-Pass (Z-Prepass)** per la geometria opaca (o ordina gli oggetti opachi *front-to-back*), così nel pass di shading pesante quasi tutti i pixel occlusi vengono scartati da Early-Z a costo zero!

---

## 3. Architettura Hardware: SM / CU e Modello SIMT

| Concetto | NVIDIA (Ampere / Ada / Blackwell) | AMD (RDNA 2 / 3 / 4) | Apple Silicon |
| :--- | :--- | :--- | :--- |
| Unità di calcolo | **SM** (Streaming Multiprocessor) | **CU / WGP** (Workgroup Processor) | GPU Core |
| Gruppo SIMT | **Warp** (**32** thread) | **Wavefront** (**32** o **64** thread) | **SIMD-group** (**32** thread) |
| Memoria On-Chip veloce | **Shared Memory** (config. con L1, fino a 128–228 KB/SM) | **LDS** (Local Data Share, 64–128 KB/WGP) | Threadgroup Memory (32 KB) |

### 3.1 Modello SIMT e Branch Divergence
In modalità **SIMT** (*Single Instruction, Multiple Threads*), tutti i 32 thread di un Warp eseguono la **stessa istruzione contemporaneamente** (lockstep) su dati diversi.
Cosa succede se dentro un Warp c'è un `if (cond)` dove metà dei thread prende il ramo `true` e metà il ramo `false`?
- **Branch Divergence:** il Warp **serializza entrambi i rami** usando una *execution mask* a 32 bit! Prima esegue il ramo `true` (disabilitando i 16 thread del ramo `false`), poi esegue il ramo `false` (disabilitando i primi 16).
- **Costo:** se tutti i 32 thread prendono lo stesso ramo (branch **coerente** / uniforme, es. basato su una costante o su un tile uniforme), il costo della divergenza è **ZERO**! Se invece i thread divergono sullo stesso Warp (es. `if (pixelX % 2 == 0)`), il tempo di esecuzione raddoppia.

### 3.2 Occupancy & Register Pressure
L'**Occupancy** è il rapporto tra i Warp attivi residenti su uno SM e il massimo teorico supportato dall'hardware (es. 48 o 64 Warp per SM).
Ogni SM ha un **Register File** fisico di dimensione fissa (es. 65.536 registri da 32 bit = 256 KB per SM):
- Se il tuo shader usa **32 VGPR** (*Vector General Purpose Registers*) per thread → possono risiedere $65536 / (32 \times 32) = \mathbf{64\text{ Warp}}$ (100% occupancy).
- Se il tuo shader usa **128 VGPR** per thread → possono risiedere solo **16 Warp** (25% occupancy)!
- Se supera il limite massimo per thread (es. 255 registri), avviene il **Register Spilling** in VRAM (*Local Memory*): disastro totale per le performance!

*(Nota Senior: il 100% di occupancy non è sempre obbligatorio; spesso il 50% basta a nascondere la latenza di memoria, ma scendere sotto il 25% o andare in spilling è quasi sempre letale.)*

---

## 4. Gerarchia di Memoria GPU e Bank Conflicts

| Livello | Scope | Latenza | Banda | Trappola Principale |
| :--- | :--- | :--- | :--- | :--- |
| **Registri (VGPR/SGPR)** | Singolo thread / Warp | ~1 ciclo | > 20 TB/s | Register pressure & spilling |
| **Shared Memory / LDS** | Workgroup / Threadgroup | ~20–30 cicli | ~10+ TB/s | **Bank Conflicts** |
| **L1 / Texture Cache** | Per SM / CU | ~30–50 cicli | Molto alta | Thrashing, accessi random |
| **L2 Cache** | Globale (tutta la GPU) | ~150–250 cicli | ~3–6 TB/s | Contention su atomics |
| **VRAM (GDDR6X / HBM3)** | Globale | **400–800 cicli** | 0.5–3 TB/s | Accessi non coalesced |

### Memory Coalescing
Quando i 32 thread di un Warp leggono indirizzi contigui in VRAM (`buffer[threadId]`), il controller di memoria fonde tutte le 32 richieste in **una sola transazione** da 128 byte (**Coalesced Access**). Se invece leggono con stride casuali o enormi, genera fino a 32 transazioni separate sprecando il 95% della banda!

### Shared Memory / LDS Bank Conflicts
La Shared Memory è divisa in **32 banchi** da 4 byte ciascuno (`bank = (addr / 4) % 32`).
- Se 32 thread accedono a 32 banchi diversi (o allo stesso identico indirizzo → *broadcast*): **1 solo ciclo**!
- Se 32 thread accedono a indirizzi diversi nello **stesso banco** (es. `shared[tid * 32]`): **32-way Bank Conflict** → serializzazione 32× più lenta!
- **Fix classico (Padding):** dichiarare `shared float tile[32][33];` invece di `[32][32]` per sfalsare le colonne di 1 banco!

---

## 5. Compute Shaders, Barriers e Subgroup Intrinsics

I **Compute Shaders** scavalcano completamente la pipeline grafica fissa e lanciano una griglia 3D di **Workgroups** (`glDispatchCompute(gx, gy, gz)`), ciascuno formato da `local_size_x * y * z` thread (sempre multiplo di 32 o 64!).

```glsl
#version 460
#extension GL_KHR_shader_subgroup_arithmetic : require

layout(local_size_x = 64, local_size_y = 1, local_size_z = 1) in;

layout(std430, binding = 0) readonly  buffer InBuf  { float data[]; };
layout(std430, binding = 1) writeonly buffer OutBuf { float partialSums[]; };

shared float s_warpSums[2]; // 64 thread = max 2 warp da 32

void main() {
    uint gid = gl_GlobalInvocationID.x;
    uint lid = gl_LocalInvocationIndex;

    // 1. Riduzione ultra-veloce intra-warp SENZA usare Shared Memory (registri shuffle!)
    float val = data[gid];
    float warpSum = subgroupAdd(val);

    if (subgroupElect()) {
        s_warpSums[gl_SubgroupID] = warpSum;
    }

    // 2. Barriera di esecuzione + memoria nel Workgroup
    barrier();

    if (lid == 0) {
        partialSums[gl_WorkGroupID.x] = s_warpSums[0] + s_warpSums[1];
    }
}
```
I **Subgroup / Wave Intrinsics** (`subgroupAdd`, `subgroupBallot`, `subgroupShuffle` in GLSL; `WaveActiveSum`, `WaveActiveBallot` in HLSL) permettono ai thread dello stesso Warp di scambiarsi dati direttamente tra **registri**, evitando del tutto la Shared Memory e le `barrier()`.
