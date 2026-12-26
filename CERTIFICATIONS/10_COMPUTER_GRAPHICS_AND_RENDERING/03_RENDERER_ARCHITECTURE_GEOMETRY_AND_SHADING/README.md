# 03 — Renderer Architecture, Geometry, Culling & Shading

> **Livello:** Manuale AAA Engine & Cinema/VFX Production  
> **Prerequisiti:** Matematica 3D/Algebra Lineare, C++/GLSL/HLSL, Architettura GPU e API moderne (Vulkan / DX12)  
> **Obiettivo:** Progettare e implementare l'architettura core di un motore di rendering moderno (GPU-driven, Visibility Buffer, Render Graph, Nanite-style virtualized geometry, PBR/OpenPBR, ombre ibride e Area Lights).

---

## Blueprint del Corso

Questo corso è completamente indipendente e autosufficiente. Copre l'intera pipeline di rasterizzazione e shading dei motori AAA contemporanei (Unreal Engine 5, Frostbite, id Tech, Decima) e degli standard di shading cinematografici (Disney Principled BSDF, OpenPBR, MaterialX).

```mermaid
flowchart LR
    A[01. Renderer Arch & FrameGraph] --> B[02. Geometry, Culling & Nanite]
    B --> C[03. Physics of Light, PBR & OpenPBR]
    C --> D[04. Lighting, Shadows & Area Lights]
    D --> E[05. AAA & VFX Production Case Studies]
    E --> F[Labs & Mock Exam 18Q]
```

---

## Obiettivi di Apprendimento

Al termine di questo corso sarai in grado di:
1. **Confrontare e progettare architetture di rendering**: Forward, Deferred, Forward+/Tiled, Clustered Shading (3D froxels), Visibility Buffer e GPU-Driven Rendering (`MultiDrawIndirect`).
2. **Implementare un Render Graph (FrameGraph)**: compilazione DAG dei render pass, inserimento automatico delle pipeline barrier (Vulkan/DX12) e transient memory aliasing.
3. **Costruire pipeline geometriche moderne**: Frustum & Two-Pass Hi-Z Occlusion Culling su GPU, Meshlets e Task/Mesh Shaders, ottimizzazione vertex cache (`meshoptimizer`) e principi di Virtualized Geometry (Nanite DAG & micro-triangle software rasterization).
4. **Padroneggiare la fisica dello shading**: Radiometria, teoria microfacet, Cook-Torrance GGX, Smith Height-Correlated, Fresnel-Schlick, compensazione multi-scattering, Disney Principled BSDF / OpenPBR (Clearcoat, Anisotropy, Sheen) e IBL Split-Sum.
5. **Progettare sistemi di illuminazione e ombre AAA**: Shadow Mapping senza acne/peter-panning, CSM, PCF, PCSS, VSM/EVSM/MSM, Virtual Shadow Maps e Area Lights con Linearly Transformed Cosines (LTC).

---

## Indice dei Contenuti

### Teoria e Architettura (`docs/`)
| # | Modulo | Argomenti Principali | Link |
|---|---|---|---|
| 01 | **Renderer Architectures & FrameGraph** | Forward, Deferred, G-Buffer Packing, Tiled/Clustered Shading, Render Graph, GPU-Driven, Visibility Buffer | [01_RENDERER_ARCHITECTURES_AND_FRAMEGRAPH.md](docs/01_RENDERER_ARCHITECTURES_AND_FRAMEGRAPH.md) |
| 02 | **Geometry, Culling, Meshlets & Nanite** | Frustum & Two-Pass Hi-Z Culling, Meshlets, Task/Mesh Shaders, `meshoptimizer`, Nanite Virtualized Geometry | [02_GEOMETRY_CULLING_MESHLETS_AND_NANITE.md](docs/02_GEOMETRY_CULLING_MESHLETS_AND_NANITE.md) |
| 03 | **Physics of Light, PBR & Cinema BSDFs** | Radiometria, Cook-Torrance GGX, Multi-Scattering, Disney Principled BSDF, OpenPBR, IBL Split-Sum | [03_PHYSICS_OF_LIGHT_PBR_AND_CINEMA_BSDFS.md](docs/03_PHYSICS_OF_LIGHT_PBR_AND_CINEMA_BSDFS.md) |
| 04 | **Lighting, Shadows & Area Lights** | Shadow Acne/Bias, CSM, PCF, PCSS, VSM/EVSM/MSM, Virtual Shadow Maps, Area Lights LTC | [04_LIGHTING_SHADOWS_AND_AREA_LIGHTS.md](docs/04_LIGHTING_SHADOWS_AND_AREA_LIGHTS.md) |
| 05 | **AAA & VFX Production Case Studies** | Frostbite, Unreal Engine 5 (Nanite/VSM), id Tech 7, Decima, Pixar RenderMan & OpenPBR LookDev | [05_PRODUCTION_CASE_STUDIES_AAA_AND_VFX.md](docs/05_PRODUCTION_CASE_STUDIES_AAA_AND_VFX.md) |

### Laboratori Pratici (`labs/`)
- **Lab 01:** [Clustered Shading, PBR GGX & Cascaded Shadow Maps](labs/LAB_01_CLUSTERED_PBR_AND_CSM/README.md) — Implementazione guidata di Clustered Light Culling, Cook-Torrance GGX + IBL e CSM con PCF/PCSS.
- **Lab 02:** [GPU-Driven Two-Pass Hi-Z Culling & Visibility Buffer](labs/LAB_02_GPU_DRIVEN_HIZ_AND_VISIBILITY_BUFFER/README.md) — Pipeline `MultiDrawIndirect`, piramide Hi-Z in Compute Shader e decodifica baricentrica da Visibility Buffer.

### Verifica e Guida PDF (`exam_prep/` & PDF)
- **Mock Exam (18 Domande Avanzate con Soluzioni):** [MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Stampabile:** [03_RENDERER_ARCH_GEOMETRY_SHADING_Study_Guide.pdf](03_RENDERER_ARCH_GEOMETRY_SHADING_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Roadmap Consigliata (4 Settimane)

1. **Settimana 1:** Modulo 01 + analisi G-Buffer vs Visibility Buffer + progettazione di un mini Render Graph.
2. **Settimana 2:** Modulo 02 + Lab 02 (GPU-Driven Culling, Hi-Z e Visibility Buffer).
3. **Settimana 3:** Modulo 03 + Modulo 04 + Lab 01 (PBR, IBL, CSM e Clustered Shading).
4. **Settimana 4:** Modulo 05 + Mock Exam (18 domande da colloquio Rendering Engineer) + ripasso su PDF Study Guide.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Renderer Architectures, FrameGraph, GPU-Driven & Visibility Buffer | [MD](./docs/01_RENDERER_ARCHITECTURES_AND_FRAMEGRAPH.md) | [Dispensa PDF](./lezioni/01_RENDERER_ARCHITECTURES_AND_FRAMEGRAPH/dispensa_01_RENDERER_ARCHITECTURES_AND_FRAMEGRAPH.pdf) | [Slide PDF](./lezioni/01_RENDERER_ARCHITECTURES_AND_FRAMEGRAPH/slide_01_RENDERER_ARCHITECTURES_AND_FRAMEGRAPH.pdf) |
| **02** | 02 — Geometry, Culling, Meshlets, Mesh Shaders & Nanite | [MD](./docs/02_GEOMETRY_CULLING_MESHLETS_AND_NANITE.md) | [Dispensa PDF](./lezioni/02_GEOMETRY_CULLING_MESHLETS_AND_NANITE/dispensa_02_GEOMETRY_CULLING_MESHLETS_AND_NANITE.pdf) | [Slide PDF](./lezioni/02_GEOMETRY_CULLING_MESHLETS_AND_NANITE/slide_02_GEOMETRY_CULLING_MESHLETS_AND_NANITE.pdf) |
| **03** | 03 — Physics of Light, PBR BRDF, Disney/OpenPBR & IBL | [MD](./docs/03_PHYSICS_OF_LIGHT_PBR_AND_CINEMA_BSDFS.md) | [Dispensa PDF](./lezioni/03_PHYSICS_OF_LIGHT_PBR_AND_CINEMA_BSDFS/dispensa_03_PHYSICS_OF_LIGHT_PBR_AND_CINEMA_BSDFS.pdf) | [Slide PDF](./lezioni/03_PHYSICS_OF_LIGHT_PBR_AND_CINEMA_BSDFS/slide_03_PHYSICS_OF_LIGHT_PBR_AND_CINEMA_BSDFS.pdf) |
| **04** | 04 — Lighting, Shadows & Area Lights (LTC) | [MD](./docs/04_LIGHTING_SHADOWS_AND_AREA_LIGHTS.md) | [Dispensa PDF](./lezioni/04_LIGHTING_SHADOWS_AND_AREA_LIGHTS/dispensa_04_LIGHTING_SHADOWS_AND_AREA_LIGHTS.pdf) | [Slide PDF](./lezioni/04_LIGHTING_SHADOWS_AND_AREA_LIGHTS/slide_04_LIGHTING_SHADOWS_AND_AREA_LIGHTS.pdf) |
| **05** | 05 — Production Case Studies: AAA Engines & Cinema VFX | [MD](./docs/05_PRODUCTION_CASE_STUDIES_AAA_AND_VFX.md) | [Dispensa PDF](./lezioni/05_PRODUCTION_CASE_STUDIES_AAA_AND_VFX/dispensa_05_PRODUCTION_CASE_STUDIES_AAA_AND_VFX.pdf) | [Slide PDF](./lezioni/05_PRODUCTION_CASE_STUDIES_AAA_AND_VFX/slide_05_PRODUCTION_CASE_STUDIES_AAA_AND_VFX.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
