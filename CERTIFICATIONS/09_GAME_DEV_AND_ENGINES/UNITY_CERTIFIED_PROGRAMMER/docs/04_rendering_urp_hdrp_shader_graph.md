# 04 — Rendering URP/HDRP, Lighting & Shader Graph

## 1. Scriptable Render Pipeline (SRP): Built-in vs URP vs HDRP

La **Scriptable Render Pipeline (SRP)** sostituisce la vecchia *Built-in Render Pipeline* (codice C++ monolitico non modificabile) con un'architettura modulare controllata da C# (`RenderPipelineAsset` e `RenderPipeline`).

| Caratteristica | Built-in (Legacy) | URP (Universal Render Pipeline) | HDRP (High Definition Render Pipeline) |
| :--- | :--- | :--- | :--- |
| **Target Piattaforme** | Legacy (in deprecazione) | Tutte: Mobile, Web, VR/XR, Switch, PC, Console | Solo High-End PC, PS5, Xbox Series X/S |
| **Rendering Paths** | Forward, Deferred | Forward, **Forward+**, Deferred | Deferred (default), Forward (es. Hair/Transparent) |
| **SRP Batcher** | Non supportato | Supportato (enorme risparmio CPU) | Supportato |
| **Shader Graph** | Supporto limitato | Completo | Completo + Materiali avanzati (Subsurface, Decal, Volumetrics) |
| **Ray Tracing / Volumetric Clouds** | No | No (solo Screen Space / soluzioni custom) | Nativo (DXR / Vulkan RT) |
| **Post-Processing** | Post-Processing Stack v2 (package separato) | Volume Framework integrato | Volume Framework integrato avanzato |

### Forward vs Forward+ vs Deferred Rendering
- **Forward Rendering**: calcola l'illuminazione per ogni oggetto durante il pass di geometria. Ogni luce aggiuntiva aumenta il costo per oggetto (in URP limite di ~8 luci per oggetto). Ottimo per MSAA e mobile.
- **Forward+ (URP 14+ / Unity 6)**: suddivide lo schermo in cluster/tile 3D per assegnare le luci (Clustered Lighting), eliminando il limite di luci per oggetto mantenendo i vantaggi di Forward (MSAA, materiali trasparenti coerenti).
- **Deferred Rendering**: separa la geometria dall'illuminazione tramite il **G-Buffer** (Albedo, Normals, Smoothness, Depth). Permette **centinaia di luci dinamiche** a costo quasi indipendente dalla complessità geometrica, ma non supporta MSAA hardware e ha banda memoria elevata (sconsigliato su mobile). Gli oggetti trasparenti vengono comunque renderizzati in un pass Forward successivo.

---

## 2. Ottimizzazione Draw Calls: SRP Batcher vs GPU Instancing vs Batching

Ridurre l'overhead CPU nell'invio di comandi alla GPU (*SetPass Calls* e *Draw Calls*) è critico per mantenere 60/120 FPS.

```mermaid
flowchart TD
    Q{Cosa rende costoso<br/>il rendering lato CPU?}
    Q -->|Molti materiali diversi<br/>con stesso Shader SRP| A[SRP Batcher<br/>Persiste i dati Materiale in GPU CBUFFER]
    Q -->|Migliaia di copie identiche<br/>stessa Mesh e Materiale| B[GPU Instancing<br/>1 Draw Call per N istanze es. alberi/erba]
    Q -->|Geometria statica<br/>stesso Materiale| C[Static Batching<br/>Unisce le mesh a build-time - usa piu RAM]
```

### Regole d'Esame sul Batching
1. **SRP Batcher** (attivo di default in URP/HDRP): **non riduce il numero di Draw Calls**, ma riduce drasticamente il costo CPU tra un draw call e l'altro mantenendo i `UnityPerMaterial` CBUFFER persistenti in memoria GPU. Funziona tra materiali diversi purché usino **lo stesso Shader compatibile SRP** (tutti gli shader di Shader Graph lo sono).
2. **GPU Instancing**: disegna molte copie della **stessa Mesh + stesso Materiale** in una sola draw call (es. foreste, detriti). **Attenzione**: l'SRP Batcher ha priorità su GPU Instancing; per forzare GPU Instancing su uno shader SRP si usa `Graphics.DrawMeshInstanced` o `MaterialPropertyBlock` (che disabilita l'SRP Batcher su quel renderer).
3. **Static Batching**: combina mesh statiche con lo stesso materiale in un unico grande Vertex Buffer. **Trade-off**: aumenta significativamente l'uso di memoria RAM/VRAM.
4. **Dynamic Batching**: combina mesh piccole (<300 vertici) a runtime sulla CPU. Spesso ha più overhead CPU che benefici sui dispositivi moderni; in URP è generalmente disabilitato in favore dell'SRP Batcher.

---

## 3. Custom Rendering in URP: `ScriptableRendererFeature` e `ScriptableRenderPass`

In URP, per iniettare effetti custom (es. outline, X-Ray dietro i muri, blit fullscreen) si estende `ScriptableRendererFeature` e `ScriptableRenderPass` (in Unity 6 tramite **Render Graph API**).

```csharp
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

public class CustomOverlayFeature : ScriptableRendererFeature
{
    [SerializeField] private RenderPassEvent injectionPoint = RenderPassEvent.AfterRenderingOpaques;
    [SerializeField] private Material overlayMaterial;

    private CustomOverlayPass _pass;

    public override void Create()
    {
        _pass = new CustomOverlayPass(overlayMaterial)
        {
            renderPassEvent = injectionPoint
        };
    }

    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData renderingData)
    {
        if (overlayMaterial == null) return;
        renderer.EnqueuePass(_pass);
    }

    private class CustomOverlayPass : ScriptableRenderPass
    {
        private readonly Material _material;
        public CustomOverlayPass(Material mat) => _material = mat;

        // Nota: in Unity 6 URP il metodo consigliato e' RecordRenderGraph(RenderGraph, ContextContainer)
        public override void Execute(ScriptableRenderContext context, ref RenderingData renderingData)
        {
            CommandBuffer cmd = CommandBufferPool.Get("CustomOverlayPass");
            // Esecuzione comandi di rendering personalizzati
            context.ExecuteCommandBuffer(cmd);
            CommandBufferPool.Release(cmd);
        }
    }
}
```

---

## 4. Shader Graph e Fondamenti HLSL

**Shader Graph** permette di costruire shader visualmente compilando codice HLSL compatibile con URP e HDRP.

### Struttura di un Shader Graph
- **Blackboard**: dichiara le proprietà esposte al Material Inspector (es. `_BaseColor`, `_MainTex`, `_DissolveAmount`).
- **Vertex Stage**: eseguito per ogni vertice. Qui si modifica `Position` (es. vento sulle foglie, onde dell'acqua), `Normal` e `Tangent`. Molto più economico del Fragment Stage quando la mesh ha pochi vertici.
- **Fragment Stage**: eseguito per ogni pixel/frammento coperto dal triangolo. Qui si calcolano `Base Color`, `Metallic`, `Smoothness`, `Normal (Tangent Space)`, `Emission`, `Alpha` e `Alpha Clip Threshold`.
- **SubGraphs**: funzioni riutilizzabili condivise tra più Shader Graph.
- **Custom Function Node**: consente di scrivere codice **HLSL** inline o in file `.hlsl` esterni (es. per accedere alle informazioni della Main Light in URP).

### Performance Shader
- Evita `Alpha Clipping` (`discard`) su GPU mobile (Tile-Based Deferred Rendering come PowerVR/Adreno/Mali), perché rompe l'*Early-Z Rejection*.
- Preferisci precisione `half` (16-bit floating point) rispetto a `float` (32-bit) per colori, normali e UV su mobile.
- Riduci l'**Overdraw** (più strati di oggetti trasparenti sovrapposti, es. particelle fumo/fuoco), poiché ogni pixel viene calcolato più volte senza depth-rejection.

---

## 5. Lighting, Global Illumination (GI) e Volume Post-Processing

### Modalità di Illuminazione (`Light Mode`)
1. **Realtime**: luci dirette e ombre calcolate ogni frame. Nessuna Global Illumination indiretta (rimbalzi di luce). Costo runtime alto.
2. **Baked**: luci dirette e rimbalzi indiretti precalcolati in **Lightmap** (texture statiche). Costo runtime quasi zero, ma non illumina oggetti dinamici senza **Light Probes**.
3. **Mixed**: illuminazione diretta in tempo reale + illuminazione indiretta baked. Sottomodalità:
   - *Baked Indirect*: ombre realtime entro Shadow Distance, GI baked.
   - *Shadowmask*: ombre distanti salvate in una texture maschera (ottimo equilibrio qualità/performance per open world).
   - *Subtractive*: la più economica per mobile low-end (una sola luce direzionale realtime per ombre su dinamici).

### Probes e Volumi
- **Light Probes**: campionano l'illuminazione baked nello spazio 3D (tramite Spherical Harmonics) per illuminare in modo realistico i **personaggi/oggetti dinamici** che si muovono in una scena baked.
- **Reflection Probes**: catturano cubemap dell'ambiente per riflessi realistici su superfici metalliche/lucide.
- **Volume Framework (Post-Processing)**: usa componenti `Volume` in modalità **Global** (tutta la scena) o **Local** (con un Collider e `Blend Distance`, es. quando il player entra in una grotta o sott'acqua) per applicare Bloom, Tone Mapping (ACES), Color Grading, Vignette, Depth of Field.

---

## 6. Riepilogo Trappole d'Esame (Capitolo 04)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| "SRP Batcher riduce il numero di Draw Calls" | **Falso!** Riduce il costo CPU del *SetPass* e dei binding materiale, non il conteggio draw call | Usare GPU Instancing o Static Batching per ridurre le Draw Calls |
| Oggetti dinamici completamente bui in una scena con sole luci Baked | Le Lightmap si applicano solo a oggetti marcati `Contribute GI` (statici) | Posizionare **Light Probes** nella scena per illuminare gli oggetti dinamici |
| Usare `MaterialPropertyBlock` aspettandosi che funzioni con SRP Batcher | `MaterialPropertyBlock` **rompe** la compatibilità con SRP Batcher | In URP/HDRP istanziare materiali o usare `Shader.SetGlobal*` / GPU Instancing dedicato |
| Usare `renderer.material` in `Update` | Crea una **nuova istanza** del Material in memoria (leak!) e rompe il batching | Usare `renderer.sharedMaterial` se la modifica è globale, oppure fare caching del `material` una sola volta in `Awake()` |
| Scegliere HDRP per un gioco mobile iOS/Android | HDRP non supporta mobile (richiede Compute Shaders/DX12/Vulkan desktop) | Scegliere **URP** |
