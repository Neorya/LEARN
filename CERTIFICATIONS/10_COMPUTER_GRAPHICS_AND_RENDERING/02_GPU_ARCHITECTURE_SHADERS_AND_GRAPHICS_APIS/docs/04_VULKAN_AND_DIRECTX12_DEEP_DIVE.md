# 04 — Vulkan 1.3+ & DirectX 12: Command Queues, Synchronization, Bindless & VMA

**Vulkan** e **DirectX 12** sono API **esplicite (low-overhead)**: rimuovono tutta la "magia" nascosta del driver (tracking automatico delle dipendenze, allocazioni implicite, compilazione shader al volo durante il draw, gestione single-thread del contesto) e la affidano al programmatore. Il guadagno? Zero stutter imprevisti, registrazione **multithreaded** dei comandi, **Async Compute** e controllo totale sulla VRAM.

---

## 1. Command Buffers, Command Pools e Multi-Queue Execution

In OpenGL esiste un solo contesto legato a un solo thread. In Vulkan/DX12 la registrazione dei comandi è completamente disaccoppiata dalla loro sottomissione alla GPU:

| Concetto | Vulkan 1.3+ | DirectX 12 |
| :--- | :--- | :--- |
| Registratore comandi | `VkCommandBuffer` | `ID3D12GraphicsCommandList` |
| Allocatore memoria comandi (1 per thread!) | `VkCommandPool` | `ID3D12CommandAllocator` |
| Coda hardware di esecuzione | `VkQueue` | `ID3D12CommandQueue` |
| Stato compilato della pipeline | `VkPipeline` | `ID3D12PipelineState` (PSO) |

### Le 3 Famiglie di Queue Hardware
1. **Graphics Queue (`GRAPHICS | COMPUTE | TRANSFER`):** fa tutto.
2. **Async Compute Queue (`COMPUTE | TRANSFER`):** esegue compute shader (es. SSAO, culling, lighting, fisica, particelle) **in parallelo** con i pass grafici pesanti (es. Shadow Map pass che usa solo ALU vertex/rasterizer lasciando libere le unità compute!).
3. **Dedicated Transfer / Copy Queue (`TRANSFER`):** usa i motori DMA hardware sul bus PCIe per streaming di texture e mesh in background senza rallentare il rendering.

---

## 2. Sincronizzazione Profonda (Il Cuore di Vulkan & DX12)

La GPU è una macchina massivamente parallela e **out-of-order**: comandi registrati uno dopo l'altro nello stesso Command Buffer possono sovrapporsi o persino completare fuori ordine! Se non inserisci le barriere corrette ottieni **race condition (flickering, texture corrotte, GPU hang / TDR)**.

### I 3 Tipi di Pipeline Hazards
- **RAW (Read-After-Write):** Compute Shader scrive una texture → Fragment Shader la legge. Serve sia **Execution Barrier** sia **Memory Barrier** (flush della cache L1/L2 di scrittura + invalidazione cache di lettura!).
- **WAR (Write-After-Read):** Fragment Shader legge un buffer → Compute Shader lo sovrascrive. Basta una **Execution Barrier** (nessun flush di cache necessario!).
- **WAW (Write-After-Write):** Due pass scrivono sullo stesso target. Serve sia Execution sia Memory Barrier.

### Primitive di Sincronizzazione a Confronto

| Primitiva | Scope | Uso Principale |
| :--- | :--- | :--- |
| **Pipeline Barrier** (`vkCmdPipelineBarrier2` / `ResourceBarrier`) | Intra-Queue (stessa coda) | Dipendenze tra draw/dispatch, **Image Layout Transitions** (es. `COLOR_ATTACHMENT` → `SHADER_READ_ONLY`) |
| **Binary / Timeline Semaphore** (`VkSemaphore` / `ID3D12Fence` GPU-wait) | **Inter-Queue** (GPU ↔ GPU) | Sincronizzare Graphics ↔ Async Compute, o Swapchain `acquire` → `submit` → `present` |
| **Fence** (`VkFence` / `ID3D12Fence` CPU-wait) | **GPU → CPU** | Aspettare sulla CPU che il Frame `N-2` abbia finito prima di riutilizzare il suo Command Pool |

### Vulkan 1.3 Synchronization2 (`VkImageMemoryBarrier2`)
Sempre usare **Synchronization2** (core in Vulkan 1.3) invece della vecchia `vkCmdPipelineBarrier`, perché accoppia in modo chiaro e preciso `srcStageMask`+`srcAccessMask` con `dstStageMask`+`dstAccessMask`:

```cpp
// Transizione da Compute Write (UAV/Storage Image) a Fragment Shader Read (Sampled)
VkImageMemoryBarrier2 barrier{};
barrier.sType         = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER_2;
barrier.srcStageMask  = VK_PIPELINE_STAGE_2_COMPUTE_SHADER_BIT;
barrier.srcAccessMask = VK_ACCESS_2_SHADER_STORAGE_WRITE_BIT;
barrier.dstStageMask  = VK_PIPELINE_STAGE_2_FRAGMENT_SHADER_BIT;
barrier.dstAccessMask = VK_ACCESS_2_SHADER_SAMPLED_READ_BIT;
barrier.oldLayout     = VK_IMAGE_LAYOUT_GENERAL;
barrier.newLayout     = VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL;
barrier.image         = gbufferImage;
barrier.subresourceRange = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 };

VkDependencyInfo depInfo{};
depInfo.sType                   = VK_STRUCTURE_TYPE_DEPENDENCY_INFO;
depInfo.imageMemoryBarrierCount = 1;
depInfo.pImageMemoryBarriers    = &barrier;
vkCmdPipelineBarrier2(cmd, &depInfo);
```

*(In DirectX 12, le moderne **Enhanced Barriers** di Agility SDK replicano esattamente questo modello Sync/Access/Layout di Vulkan 1.3, superando le vecchie `D3D12_RESOURCE_STATES`!)*

> **Trappola di Performance — Over-Synchronization:**
> Usare `ALL_COMMANDS_BIT` / `MEMORY_WRITE_BIT` ovunque svuota l'intera pipeline GPU (*pipeline bubble*) e fa crollare gli FPS. Raggruppa sempre più barriere in un'unica chiamata (`barrierCount > 1`) e usa gli stage più specifici possibili.

---

## 3. Dynamic Rendering (`VK_KHR_dynamic_rendering`, Core 1.3)

In Vulkan 1.0–1.2, iniziare a disegnare richiedeva una verbosissima danza di `VkRenderPass`, `VkSubpassDescription`, `VkSubpassDependency` e `VkFramebuffer` rigidi.
Con **Vulkan 1.3 Dynamic Rendering**, esattamente come in DX12/Metal, non servono più né `VkRenderPass` né `VkFramebuffer`: si passa direttamente l'array di `VkRenderingAttachmentInfo` a `vkCmdBeginRendering(cmd, &renderingInfo)` e si chiude con `vkCmdEndRendering(cmd)`.
*(Eccezione: su GPU mobile TBDR — Qualcomm Adreno, ARM Mali — i RenderPass/Subpasses espliciti o `VK_KHR_dynamic_rendering_local_read` restano fondamentali per tenere il G-Buffer in memoria tile on-chip senza scrivere in RAM!)*

---

## 4. Bindless Rendering (SM 6.6 & Vulkan Descriptor Indexing)

Il modello tradizionale di binding (1 Descriptor Set per materiale → migliaia di `vkCmdBindDescriptorSets` per frame) non scala con il GPU-Driven Rendering.

Il **Bindless Rendering** cambia completamente paradigma:
1. All'avvio si crea **un unico enorme Descriptor Array globale** (es. 100.000 texture con `VK_DESCRIPTOR_BINDING_PARTIALLY_BOUND_BIT | UPDATE_AFTER_BIND_BIT` in Vulkan, oppure **`ResourceDescriptorHeap`** in DX12 Shader Model 6.6!).
2. Si fa il bind di quel Descriptor Set **UNA SOLA VOLTA per frame**.
3. Ogni materiale/oggetto memorizza semplicemente un **`uint32_t albedoTexIndex`**, passato allo shader tramite **Push Constants** / **Root Constants** o Buffer Device Address (BDA, `uint64_t` puntatore GPU diretto!).

```hlsl
// DirectX 12 — Shader Model 6.6 True Bindless (zero Root Signature tables per texture!)
struct PushConstants { uint albedoIdx; uint samplerIdx; };
ConstantBuffer<PushConstants> pc : register(b0);

float4 PSMain(PSInput input) : SV_Target {
    Texture2D tex     = ResourceDescriptorHeap[NonUniformResourceIndex(pc.albedoIdx)];
    SamplerState samp = SamplerDescriptorHeap[pc.samplerIdx];
    return tex.Sample(samp, input.uv);
}
```
> **Attenzione a `NonUniformResourceIndex` (`nonuniformEXT` in GLSL):** se thread diversi dello stesso Warp accedono a indici di texture **diversi**, omettere questo qualificatore causa **Undefined Behavior / GPU crash** su GPU AMD GCN/RDNA (che richiedono un *waterfall loop* per scalarizzare l'accesso al descrittore)!

---

## 5. Gestione VRAM: VMA & D3D12MA

Chiamare `vkAllocateMemory` per ogni singola texture o buffer è **illegale in produzione**: i driver impongono un limite severo (`maxMemoryAllocationCount`, spesso solo **4096 allocazioni totali** su tutta la GPU!) e ogni chiamata è lentissima.

**Soluzione industriale:** usare **VMA (Vulkan Memory Allocator)** o **D3D12MA** (entrambi open-source di AMD):
- Allocano grossi blocchi di VRAM (es. 256 MB) dal driver e gestiscono internamente la **sub-allocazione** tramite algoritmi TLSF in $O(1)$.
- Supportano **Memory Aliasing**: risorse temporanee del Render Graph la cui durata non si sovrappone (es. buffer di Shadow Map usato a inizio frame e buffer di Bloom usato a fine frame) condividono **la stessa memoria fisica VRAM**, risparmiando centinaia di MB!
- Gestiscono automaticamente **ReBAR / SAM** (`DEVICE_LOCAL | HOST_VISIBLE` su PCIe Resizable BAR) per scrivere direttamente in VRAM dalla CPU senza staging buffer.
