# Game Engine Architecture, Matematica 3D & Graphics Programming

> **Livello**: Manuale Universitario Avanzato / Senior Game Engine & Graphics Programmer  
> **Linguaggio di riferimento**: C++20, GLSL 4.60 / HLSL (SM 6.6), Vulkan / OpenGL 4.6 / DirectX 12  
> **Approccio**: Architettura *Data-Oriented*, rigore matematico e ingegneria delle prestazioni in tempo reale (budget **16.67 ms** @ 60 FPS / **8.33 ms** @ 120 FPS).

---

## Obiettivi Formativi

Al termine di questo percorso completamente autonomo saprai:

1. **Padroneggiare la Matematica 3D applicata al Rendering e alla Simulazione**: algebra vettoriale (Dot/Cross, basi ortonormali), trasformazioni affini in coordinate omogenee, pipeline delle matrici **MVP** (Model-View-Projection), spazi delle coordinate (LHS vs RHS, Reverse-Z), **Quaternioni**, prevenzione del *Gimbal Lock* e interpolazione **Lerp / Nlerp / Slerp**.
2. **Progettare l'Architettura Core di un Game Engine moderno**: implementare un **Fixed Timestep Game Loop con Accumulator** e interpolazione del rendering, applicare il **Data-Oriented Design (DOD)** (AoS vs SoA, *Cache Locality*, *Prefetching*, *False Sharing*), confrontare **Archetype ECS** vs **Sparse-Set ECS**, e costruire **Custom Memory Allocators** (Linear/Arena, Stack, Pool/Free-List) per eliminare `malloc`/`new` nel *hot path*.
3. **Dominare la Pipeline Grafica GPU Moderna**: comprendere l'hardware GPU (SIMD/Wavefront/Warp, registri, cache L1/L2, ROP, TMU), confrontare **OpenGL**, **Vulkan** e **DirectX 12**, scrivere shader in **GLSL/HLSL**, implementare illuminazione **PBR (Physically Based Rendering) Metallic-Roughness** con BRDF di Cook-Torrance (GGX/Trowbridge-Reitz, Schlick Fresnel, Smith Geometry), IBL e **Shadow Mapping** (PCF, Cascaded Shadow Maps, bias e *Peter-Panning*).
4. **Ingegnerizzare Sistemi di Fisica e Collision Detection**: gestire le fasi *Broad Phase* e *Narrow Phase*, implementare test **AABB**, **OBB**, **SAT (Separating Axis Theorem)** e cenni a GJK/EPA, nonché strutture di **Spatial Partitioning** (**Quadtree**, **Octree**, **BVH con SAH**).
5. **Costruire Sistemi di Navigazione e AI Spaziale**: progettare grafi di navigazione, **NavMesh** (poligoni convessi, *String Pulling / Funnel Algorithm*), **Pathfinding A\*** (euristiche ammissibili/consistenti, *Jump Point Search*, *Hierarchical Pathfinding HPA\**), integrazione con *Steering Behaviors* e ottimizzazione multi-thread tramite *Job System*.

---

## Prerequisiti Consigliati

- Conoscenza solida di **C/C++** (puntatori, allineamento in memoria, `sizeof`, `alignof`, layout di struct).
- Algebra lineare di base (vettori, matrici $4 \times 4$, sistemi di coordinate) e trigonometria.
- Familiarità con concetti base di architettura CPU (cache L1/L2/L3, cache line da 64 byte, branch prediction).

---

## Mappa del Corso

```mermaid
flowchart LR
    M1["01. Matematica 3D\nVettori, MVP, Quaternioni"] --> M2["02. Architettura Engine\nGame Loop, DOD, ECS, Allocators"]
    M2 --> M3["03. Pipeline Grafica GPU\nVulkan/DX12, Shader, PBR, Shadows"]
    M2 --> M4["04. Fisica & Collisioni\nAABB, OBB, SAT, Quadtree/BVH"]
    M4 --> M5["05. Pathfinding & AI\nA*, NavMesh, Funnel, Job System"]
    M3 --> L2["Lab 02: PBR & BVH"]
    M2 --> L1["Lab 01: ECS & Allocators"]
    M5 --> EX["Mock Exam\n18 Domande System Design"]
```

---

## Indice dei Contenuti

### Moduli Teorici (`docs/`)

| # | Modulo | Contenuti Principali | File |
|---|---|---|---|
| 1 | **Matematica 3D** | Vettori, Dot & Cross Product, Matrici MVP, Coordinate Omogenee, Reverse-Z, Quaternioni, Gimbal Lock, Lerp/Slerp | [01_MATEMATICA_3D_VETTORI_MATRICI_QUATERNIONI.md](docs/01_MATEMATICA_3D_VETTORI_MATRICI_QUATERNIONI.md) |
| 2 | **Architettura Engine, DOD, ECS & Memoria** | Fixed Timestep + Accumulator, AoS vs SoA, Cache Locality, Archetype ECS vs Sparse-Set ECS, Arena/Stack/Pool Allocators | [02_ARCHITETTURA_ENGINE_DOD_ECS_MEMORIA.md](docs/02_ARCHITETTURA_ENGINE_DOD_ECS_MEMORIA.md) |
| 3 | **Pipeline Grafica GPU, Shaders & PBR** | Architettura GPU, OpenGL vs Vulkan vs DX12, GLSL/HLSL, PBR Metallic-Roughness (Cook-Torrance GGX), Shadow Mapping & CSM | [03_PIPELINE_GRAFICA_GPU_SHADERS_PBR.md](docs/03_PIPELINE_GRAFICA_GPU_SHADERS_PBR.md) |
| 4 | **Fisica, Collision Detection & Spatial Partitioning** | Integrazione Semi-Implicit Euler/Verlet, Broad/Narrow Phase, AABB, OBB, SAT, GJK, Quadtree, Octree, BVH (SAH) | [04_FISICA_COLLISIONI_SPATIAL_PARTITIONING.md](docs/04_FISICA_COLLISIONI_SPATIAL_PARTITIONING.md) |
| 5 | **Pathfinding, NavMesh & Architetture Avanzate** | A\* (euristiche, open/closed set, binary heap), NavMesh, Recast/Detour, Funnel Algorithm, HPA\*, Local Avoidance (RVO/ORCA), Job Systems | [05_PATHFINDING_NAVMESH_SISTEMI_AVANZATI.md](docs/05_PATHFINDING_NAVMESH_SISTEMI_AVANZATI.md) |

### Laboratori Pratici (`labs/`)

| # | Laboratorio | Tecnologie | File |
|---|---|---|---|
| 1 | **Micro-Engine C++20: Fixed Timestep, Sparse-Set ECS & Arena/Pool Allocators** | C++20, `g++`/`clang++`, Benchmark Cache Miss (AoS vs SoA) | [lab01_ecs_fixed_timestep_allocator/README.md](labs/lab01_ecs_fixed_timestep_allocator/README.md) |
| 2 | **PBR Metallic-Roughness Shader + BVH Raycaster & SAT Collision Lab** | C++20 / GLSL, Software/OpenGL PBR BRDF, BVH con SAH, Test SAT 2D/3D | [lab02_pbr_bvh_sat/README.md](labs/lab02_pbr_bvh_sat/README.md) |

### Preparazione Esame & Compendio PDF

- **Mock Exam (18 Domande di System Design & Architettura Avanzata con Soluzioni)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Guida di Studio Compilata in PDF**: [GAME_ENGINE_ARCHITECTURE_GRAPHICS_Study_Guide.pdf](GAME_ENGINE_ARCHITECTURE_GRAPHICS_Study_Guide.pdf)
- **Sorgente LaTeX**: [src_pdf/study_guide.tex](src_pdf/study_guide.tex)

---

## Percorso di Studio Consigliato (4 Settimane)

1. **Settimana 1**: Modulo 1 (Matematica 3D) + derivazione manuale delle matrici View/Projection e della moltiplicazione tra quaternioni.
2. **Settimana 2**: Modulo 2 (Architettura Engine & DOD) + **Lab 01** (profiling cache locality e allocatori custom).
3. **Settimana 3**: Modulo 3 (Pipeline GPU & PBR) + Modulo 4 (Fisica & Spatial Partitioning) + **Lab 02**.
4. **Settimana 4**: Modulo 5 (Pathfinding & NavMesh) + simulazione completa del **Mock Exam** (18 scenari) + ripasso sul **PDF Study Guide**.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 01 — Matematica 3D: Vettori, Matrici MVP, Quaternioni & Interpolazione | [MD](./docs/01_MATEMATICA_3D_VETTORI_MATRICI_QUATERNIONI.md) | [Dispensa PDF](./lezioni/01_MATEMATICA_3D_VETTORI_MATRICI_QUATERNIONI/dispensa_01_MATEMATICA_3D_VETTORI_MATRICI_QUATERNIONI.pdf) | [Slide PDF](./lezioni/01_MATEMATICA_3D_VETTORI_MATRICI_QUATERNIONI/slide_01_MATEMATICA_3D_VETTORI_MATRICI_QUATERNIONI.pdf) |
| **02** | Modulo 02 — Architettura Engine: Fixed Timestep, Data-Oriented Design, ECS & Custom Memory Allocators | [MD](./docs/02_ARCHITETTURA_ENGINE_DOD_ECS_MEMORIA.md) | [Dispensa PDF](./lezioni/02_ARCHITETTURA_ENGINE_DOD_ECS_MEMORIA/dispensa_02_ARCHITETTURA_ENGINE_DOD_ECS_MEMORIA.pdf) | [Slide PDF](./lezioni/02_ARCHITETTURA_ENGINE_DOD_ECS_MEMORIA/slide_02_ARCHITETTURA_ENGINE_DOD_ECS_MEMORIA.pdf) |
| **03** | Modulo 03 — Pipeline Grafica GPU, Shaders (GLSL/HLSL), PBR & Shadow Mapping | [MD](./docs/03_PIPELINE_GRAFICA_GPU_SHADERS_PBR.md) | [Dispensa PDF](./lezioni/03_PIPELINE_GRAFICA_GPU_SHADERS_PBR/dispensa_03_PIPELINE_GRAFICA_GPU_SHADERS_PBR.pdf) | [Slide PDF](./lezioni/03_PIPELINE_GRAFICA_GPU_SHADERS_PBR/slide_03_PIPELINE_GRAFICA_GPU_SHADERS_PBR.pdf) |
| **04** | Modulo 04 — Fisica, Collision Detection (AABB/OBB/SAT) & Spatial Partitioning | [MD](./docs/04_FISICA_COLLISIONI_SPATIAL_PARTITIONING.md) | [Dispensa PDF](./lezioni/04_FISICA_COLLISIONI_SPATIAL_PARTITIONING/dispensa_04_FISICA_COLLISIONI_SPATIAL_PARTITIONING.pdf) | [Slide PDF](./lezioni/04_FISICA_COLLISIONI_SPATIAL_PARTITIONING/slide_04_FISICA_COLLISIONI_SPATIAL_PARTITIONING.pdf) |
| **05** | Modulo 05 — Pathfinding (A\*), NavMesh, Local Avoidance & Job Systems | [MD](./docs/05_PATHFINDING_NAVMESH_SISTEMI_AVANZATI.md) | [Dispensa PDF](./lezioni/05_PATHFINDING_NAVMESH_SISTEMI_AVANZATI/dispensa_05_PATHFINDING_NAVMESH_SISTEMI_AVANZATI.pdf) | [Slide PDF](./lezioni/05_PATHFINDING_NAVMESH_SISTEMI_AVANZATI/slide_05_PATHFINDING_NAVMESH_SISTEMI_AVANZATI.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
