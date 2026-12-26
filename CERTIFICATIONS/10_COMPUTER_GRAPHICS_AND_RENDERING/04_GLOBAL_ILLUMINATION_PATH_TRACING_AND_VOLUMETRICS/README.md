# 04 — Global Illumination, Path Tracing & Volumetric Rendering

> **Livello:** Manuale AAA Engine & Cinema/VFX Production  
> **Prerequisiti:** Calcolo Integrale/Probabilità, PBR/Radiometria, C++/GLSL/HLSL, Vulkan/DX12  
> **Obiettivo:** Padroneggiare la matematica del trasporto della luce (Equazione di Kajiya, Monte Carlo, MIS), costruire acceleratori BVH/SAH e pipeline Hardware Ray Tracing (Vulkan KHR / DXR), comprendere i Path Tracer cinematografici (RenderMan, Arnold, Cycles), progettare algoritmi di **Real-Time GI** (Radiance Cascades, DDGI, ReSTIR, Lumen, SVGF) e implementare **Volumetric Rendering** (Sky Hillaire/UE5, Nubis Clouds, Froxel Fog).

---

## Blueprint del Corso

Questo corso è completamente indipendente e autosufficiente. Colma il divario tra la teoria fisica del Path Tracing cinematografico e le architetture di Global Illumination e Volumetria real-time a 60 FPS nei motori AAA.

```mermaid
flowchart LR
    A[01. Rendering Eq & Monte Carlo MIS] --> B[02. Ray Tracing, BVH & HW RT]
    B --> C[03. Cinema Path Tracing & VFX]
    C --> D[04. Real-Time GI & SVGF Denoising]
    D --> E[05. Volumetrics, Sky, Clouds & Fog]
    E --> F[Labs & Mock Exam 18Q]
```

---

## Obiettivi di Apprendimento

Al termine di questo corso sarai in grado di:
1. **Formulare e risolvere l'Equazione del Rendering di Kajiya**: Path Integral di Veach, integrazione Monte Carlo, Importance Sampling (Cosine, GGX VNDF), **MIS (Multiple Importance Sampling)**, Next Event Estimation (NEE) e Russian Roulette.
2. **Progettare acceleratori e pipeline Hardware Ray Tracing**: costruzione **BVH con SAH / Binned SAH**, Slab Method waterproof, gerarchie **TLAS/BLAS**, shader **Vulkan `VK_KHR_ray_tracing_pipeline` / DXR** (RayGen, ClosestHit, AnyHit, Miss) e **Shader Binding Table (SBT)**.
3. **Analizzare i Path Tracer del Cinema VFX**: Bidirectional Path Tracing (BDPT), Metropolis Light Transport (MLT), Spectral Rendering, Light Path Expressions (LPE) e architetture RenderMan / Arnold / Cycles X.
4. **Implementare Real-Time Global Illumination & Denoising**: **Radiance Cascades**, Voxel Cone Tracing (VXGI), **DDGI**, **ReSTIR** (DI/GI/PT), **UE5 Lumen & Surfel GI**, e denoising spaziotemporale **SVGF**.
5. **Simulare atmosfere, nuvole e nebbia volumetrica**: Radiative Transfer Equation, Beer-Lambert, Henyey-Greenstein, **Sky & Atmosphere (Hillaire/UE5)**, **Nubis Volumetric Clouds (Decima)** e **Froxel Volumetric Fog**.

---

## Indice dei Contenuti

### Teoria e Algoritmi (`docs/`)
| # | Modulo | Argomenti Principali | Link |
|---|---|---|---|
| 01 | **Rendering Equation & Monte Carlo** | Equazione di Kajiya, Path Integral, Monte Carlo, Importance Sampling, MIS, NEE, Russian Roulette | [01_RENDERING_EQUATION_AND_MONTE_CARLO.md](docs/01_RENDERING_EQUATION_AND_MONTE_CARLO.md) |
| 02 | **Ray Tracing, BVH & Hardware RT** | BVH SAH / Binned SAH, Slab Method, TLAS/BLAS, Vulkan KHR / DXR Pipeline & Shader Binding Table (SBT) | [02_RAY_TRACING_BVH_AND_HARDWARE_RT.md](docs/02_RAY_TRACING_BVH_AND_HARDWARE_RT.md) |
| 03 | **Cinema Path Tracing & VFX** | RenderMan, Arnold, Cycles X, BDPT, MLT, Spectral Rendering, Light Path Expressions (LPE) | [03_CINEMA_PATH_TRACING_AND_VFX_RENDERERS.md](docs/03_CINEMA_PATH_TRACING_AND_VFX_RENDERERS.md) |
| 04 | **Real-Time GI & Denoising** | Radiance Cascades, VXGI, DDGI, ReSTIR (DI/GI/PT), UE5 Lumen & Surfel GI, SVGF Denoising | [04_REALTIME_GLOBAL_ILLUMINATION_AND_DENOISING.md](docs/04_REALTIME_GLOBAL_ILLUMINATION_AND_DENOISING.md) |
| 05 | **Volumetrics: Sky, Clouds & Fog** | Beer-Lambert, Henyey-Greenstein, Sky Hillaire/UE5, Nubis Volumetric Clouds, Froxel Fog & Multi-Scattering | [05_VOLUMETRIC_RENDERING_SKY_CLOUDS_AND_FOG.md](docs/05_VOLUMETRIC_RENDERING_SKY_CLOUDS_AND_FOG.md) |

### Laboratori Pratici (`labs/`)
- **Lab 01:** [Path Tracer C++17 con Binned SAH BVH, NEE, MIS & Russian Roulette](labs/LAB_01_BVH_PATH_TRACER_WITH_MIS_AND_NEE/README.md) — Costruzione da zero di un Path Tracer unbiased multi-threaded con acceleratore BVH SAH e Cornell Box.
- **Lab 02:** [Volumetric Atmosphere (Rayleigh/Mie), Nubis Clouds & Froxel Fog](labs/LAB_02_VOLUMETRIC_ATMOSPHERE_AND_FROXEL_FOG/README.md) — Raymarching volumetrico, Beer-Lambert + Henyey-Greenstein, Powder Effect e generazione Sky Dome HDR/PPM.

### Verifica e Guida PDF (`exam_prep/` & PDF)
- **Mock Exam (18 Domande Avanzate con Soluzioni):** [MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide PDF Stampabile:** [04_GI_PATH_TRACING_VOLUMETRICS_Study_Guide.pdf](04_GI_PATH_TRACING_VOLUMETRICS_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

## Roadmap Consigliata (4 Settimane)

1. **Settimana 1:** Modulo 01 (Equazione di Kajiya, Monte Carlo, MIS, NEE) + Modulo 02 (BVH SAH e Hardware RT).
2. **Settimana 2:** Lab 01 (costruzione del Path Tracer C++17 con BVH, NEE e MIS) + Modulo 03 (Cinema VFX).
3. **Settimana 3:** Modulo 04 (Real-Time GI: Radiance Cascades, DDGI, ReSTIR, Lumen, SVGF).
4. **Settimana 4:** Modulo 05 + Lab 02 (Volumetria, Atmosfera, Nubis Clouds) + Mock Exam 18Q e ripasso PDF.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Equazione del Rendering di Kajiya & Integrazione Monte Carlo | [MD](./docs/01_RENDERING_EQUATION_AND_MONTE_CARLO.md) | [Dispensa PDF](./lezioni/01_RENDERING_EQUATION_AND_MONTE_CARLO/dispensa_01_RENDERING_EQUATION_AND_MONTE_CARLO.pdf) | [Slide PDF](./lezioni/01_RENDERING_EQUATION_AND_MONTE_CARLO/slide_01_RENDERING_EQUATION_AND_MONTE_CARLO.pdf) |
| **02** | 02 — Ray Tracing, BVH (SAH) & Hardware Ray Tracing (Vulkan KHR / DXR) | [MD](./docs/02_RAY_TRACING_BVH_AND_HARDWARE_RT.md) | [Dispensa PDF](./lezioni/02_RAY_TRACING_BVH_AND_HARDWARE_RT/dispensa_02_RAY_TRACING_BVH_AND_HARDWARE_RT.pdf) | [Slide PDF](./lezioni/02_RAY_TRACING_BVH_AND_HARDWARE_RT/slide_02_RAY_TRACING_BVH_AND_HARDWARE_RT.pdf) |
| **03** | 03 — Path Tracing nell'Industria Cinematografica & VFX | [MD](./docs/03_CINEMA_PATH_TRACING_AND_VFX_RENDERERS.md) | [Dispensa PDF](./lezioni/03_CINEMA_PATH_TRACING_AND_VFX_RENDERERS/dispensa_03_CINEMA_PATH_TRACING_AND_VFX_RENDERERS.pdf) | [Slide PDF](./lezioni/03_CINEMA_PATH_TRACING_AND_VFX_RENDERERS/slide_03_CINEMA_PATH_TRACING_AND_VFX_RENDERERS.pdf) |
| **04** | 04 — Real-Time Global Illumination & Denoising (SVGF) | [MD](./docs/04_REALTIME_GLOBAL_ILLUMINATION_AND_DENOISING.md) | [Dispensa PDF](./lezioni/04_REALTIME_GLOBAL_ILLUMINATION_AND_DENOISING/dispensa_04_REALTIME_GLOBAL_ILLUMINATION_AND_DENOISING.pdf) | [Slide PDF](./lezioni/04_REALTIME_GLOBAL_ILLUMINATION_AND_DENOISING/slide_04_REALTIME_GLOBAL_ILLUMINATION_AND_DENOISING.pdf) |
| **05** | 05 — Volumetric Rendering: Atmosphere, Nubis Clouds & Froxel Fog | [MD](./docs/05_VOLUMETRIC_RENDERING_SKY_CLOUDS_AND_FOG.md) | [Dispensa PDF](./lezioni/05_VOLUMETRIC_RENDERING_SKY_CLOUDS_AND_FOG/dispensa_05_VOLUMETRIC_RENDERING_SKY_CLOUDS_AND_FOG.pdf) | [Slide PDF](./lezioni/05_VOLUMETRIC_RENDERING_SKY_CLOUDS_AND_FOG/slide_05_VOLUMETRIC_RENDERING_SKY_CLOUDS_AND_FOG.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
