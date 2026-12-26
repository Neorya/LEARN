# 05 — Production Case Studies: AAA Engines & Cinema VFX

Come si combinano tutte le tecnologie viste nei capitoli 01–04 nei motori di produzione reali? Questo capitolo analizza cinque architetture di riferimento dell'industria dei videogiochi e del cinema.

---

## 1. Unreal Engine 5 (Nanite + Visibility Buffer + VSM + Substrate)

Unreal Engine 5 rappresenta il cambio di paradigma verso una pipeline **completamente GPU-driven e orientata al Visibility Buffer**:

```mermaid
flowchart LR
    A[Render Graph RDG] --> B[Nanite Persistent-Thread BVH + Two-Pass Hi-Z]
    B --> C[SW Raster Micro-Tris + HW Raster Large-Tris]
    C --> D[64-bit Visibility Buffer]
    D --> E[Material Classification & Tile Binning]
    E --> F[BasePass Material Compute / Shade]
    F --> G[Virtual Shadow Maps 16K + Lumen GI]
    G --> H[TSR Temporal Super Resolution]
```

- **Render Graph (`FRDGBuilder`):** Ogni pass di UE5 è dichiarato nel Render Dependency Graph; gestisce automaticamente memory aliasing su console (PS5/Xbox Series X) e async compute overlaps (es. Lumen Radiance Cache in parallelo al Base Pass).
- **Visibility Buffer vs G-Buffer:** Nanite scrive nel `64-bit Visibility Buffer` e poi esegue un pass di material shading che popola il G-Buffer (o valuta direttamente il nuovo sistema **Substrate** a strati multi-lobo, equivalente real-time di OpenPBR) eseguendo lo shading **una sola volta per pixel visibile** (zero overdraw!).
- **Virtual Shadow Maps (VSM):** Integra direttamente Nanite nel rendering delle pagine 128x128 delle shadow map virtuali, usando lo stesso culling Hi-Z e software rasterizer anche per le ombre.

---

## 2. EA Frostbite (FrameGraph, Clustered Deferred & Physically Based Lighting)

Frostbite (*Battlefield*, *Star Wars Battlefront*, *Dead Space Remake*) ha definito gli standard moderni per l'ingegneria dei motori AAA:
- **FrameGraph Originale:** Nato per gestire centinaia di render pass e decine di configurazioni hardware senza bug di sincronizzazione e risparmiando oltre 500 MB di VRAM tramite aliasing.
- **Photometric Units Everywhere:** Tutte le luci in Frostbite usano unità fisiche reali (Sole: `100,000 lux`, cielo coperto: `10,000 lux`, lampadina: `1,600 lumen`) accoppiate a una camera fisica (EV100, ISO, Apertura f-stop, Shutter speed). Questo elimina il "tweaking magico" degli artisti quando si passa da interni bui a esterni soleggiati.
- **Clustered Deferred + Forward Transparents:** Un'unica struttura 3D clusterizzata (`16x9x24`) alimenta opachi, trasparenti, particelle e volumetric fog.

---

## 3. id Tech 7 (*DOOM Eternal*) — Pure Clustered Forward+

A differenza della maggioranza dei motori AAA che usano Deferred o Visibility Buffer, **id Tech 7** dimostra che un **Forward+ Clustered** puro su Vulkan può girare a **120–240 FPS** con qualità cinematografica:
- **Nessun G-Buffer pesante:** Riduce drasticamente la bandwidth VRAM. Un leggero Depth Pre-Pass + Normal/Roughness buffer serve per SSAO e Screen-Space Reflections.
- **Mega-Cluster:** Un singolo compute shader culla in una passata **luci, decalcomanie (decals) e environment probes** nei cluster 3D.
- **Zero Shader Permutations Esplosive (Uber-Shader):** Grazie a Vulkan bindless e a un'architettura di shading unificata, id Tech 7 riduce drasticamente gli stall da PSO (Pipeline State Object) compilation.
- **Virtual Texturing (Clipmaps):** Permette asset con dettagli unici senza limiti di VRAM, streammando pagine di texture solo dove la GPU le richiede.

---

## 4. Guerrilla Games Decima Engine (*Horizon Forbidden West*)

Famoso per la densità della vegetazione e dei panorami fotorealistici a 60 FPS:
- **GPU-Driven Culling Gerarchico:** Istanziano milioni di fili d'erba, rocce e foglie tramite compute shader che eseguono frustum culling, distance fade, Hi-Z culling e LOD selection, generando buffer `MultiDrawIndirect`.
- **Sub-pixel Foliage & Alpha-to-Coverage:** Per evitare l'overdraw massiccio delle foglie trasparenti, Decima usa geometria ritagliata strettamente (*tightly fitted cutouts*) e un Visibility Buffer/Deferred ibrido per il fogliame.
- **Async Compute Aggressive Overlap:** Calcolo delle nuvole volumetriche (Nubis) e culling delle luci vengono sovrapposti al rendering delle shadow map, saturando le Compute Units (CU) lasciate libere dai pass geometry-bound.

---

## 5. Cinema & VFX LookDev: Pixar RenderMan, OpenPBR & MaterialX

Nel cinema VFX (Pixar, ILM, Weta FX, Sony Imageworks), il focus non è 16.6 ms per frame ma la **fedeltà fisica assoluta** e l'**interoperabilità tra reparti e software** (Maya, Houdini, Katana, Blender, UE5):

| Aspetto | Real-Time AAA Engine | Cinema / VFX Pipeline |
|---|---|---|
| **Standard Materiali** | PBR Metallic-Roughness / UE5 Substrate | **OpenPBR Surface** / Pixar `PxrSurface` / **MaterialX** |
| **Texture Layout** | Atlases, Virtual Texturing, BC7/ASTC | **UDIM** (decine di tile 4K/8K `.exr` / `.tx` mipmapped con OpenImageIO) |
| **Geometria** | Meshlets / Nanite DAG | **OpenSubdiv** (Catmull-Clark Subdivision Surfaces) + Micro-polygon Displacement |
| **Spazio Colore** | Linear Rec.709 / ACES Filmic | **ACEScg** (AP1 primaries, scene-referred HDR lineare) |
| **Shading** | Cook-Torrance GGX + IBL Split-Sum + LTC | Path-traced multi-layer BSDF + Random-Walk SSS + Spectral / Dispersion |

### Perché OpenPBR + MaterialX + USD stanno unificando Cinema e Giochi
Con **OpenUSD** e **MaterialX**, uno studio di animazione o VFX può creare un asset con shader **OpenPBR** in Houdini/Maya, renderizzarlo in Arnold/RenderMan per il film e **importarlo direttamente in Unreal Engine 5** (via Substrate) per Virtual Production in tempo reale (LED Volume / StageCraft) con aspetto visivo quasi identico!
