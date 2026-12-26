# Modulo 05 — Post-Processing, Anti-Aliasing, Color Science, Natural Phenomena, NPR & Beyond

> **Livello**: Avanzato / Production AAA Graphics Engineering
> **Prerequisiti consigliati**: Pipeline GPU & Shader (Modulo 02), Architettura Renderer & PBR (Modulo 03), Illuminazione Globale (Modulo 04) — *tuttavia questo modulo è progettato per essere completamente indipendente e autosufficiente*.
> **Obiettivo**: Padroneggiare tutta la seconda metà di un motore di rendering moderno (dalla compressione delle texture e filtraggio fino al post-processing HDR, TAA/Upscaling temporale, Color Science cinematografica ACES/AgX, fenomeni naturali su GPU, Non-Photorealistic Rendering, simulazione fisica e Neural Rendering).

---

## Panoramica del Corso

Un renderer PBR fisicamente accurato produce un buffer HDR lineare grezzo, ancora affetto da aliasing geometrico e speculare, privo di adattamento espositivo, incapace di riprodurre fedelmente la risposta ottica di una lente reale o la percezione del sistema visivo umano. Questo modulo copre l'intera catena di trasformazione dal texel compresso su disco fino al pixel finale sul display HDR, estendendosi poi agli effetti naturali avanzati (oceani FFT, pelle umana con SSS, terreni adattivi CBT), allo stile artistico NPR (Toon, Jump Flood Outlines, Hatching) e alle frontiere contemporanee della fisica real-time (XPBD, Sequential Impulses) e del Neural Rendering (NeRF, 3D Gaussian Splatting, Neural Denoisers & Frame Generation).

---

## Materiali del Modulo

### Dispense Teoriche (`docs/`)
1. [01 — Textures, Compressione BCn/ASTC, Sampling, Mipmapping & Triplanar Mapping](docs/01_TEXTURES_COMPRESSION_SAMPLING_AND_FILTERING.md)
   * *Compressione hardware BC1–BC7 e ASTC, mipmapping e derivate screen-space (`dFdx`/`dFdy`), filtraggio anisotropico, Triplanar Normal Mapping (Whiteout/UDN/RNM), teorema di Nyquist e analisi del Moiré.*
2. [02 — Post-Processing HDR: Pyramidal Bloom, Bokeh DoF, Motion Blur & Hi-Z SSR](docs/02_POSTPROCESSING_BLOOM_DOF_MOTION_BLUR_AND_SSR.md)
   * *Pyramidal Bloom di Call of Duty: Advanced Warfare (Karis average + tent upsample), Bokeh Depth of Field (CoC, near/far field), Per-Object Motion Blur (tile max velocity), Screen Space Reflections (SSR) e Hi-Z Stochastic SSR.*
3. [03 — Anti-Aliasing & Temporal Upscaling: MSAA, SMAA, TAA, FSR 2, DLSS & XeSS](docs/03_ANTI_ALIASING_TAA_AND_TEMPORAL_UPSCALING.md)
   * *SSAA, MSAA e limiti col Deferred Shading, Alpha-to-Coverage, FXAA, SMAA, TAA (Halton jitter, Velocity Vectors, Catmull-Rom reprojection, YCoCg Variance Clipping, ghosting), Temporal Upscaling (FSR 2/3, DLSS 2/3/3.5, XeSS).*
4. [04 — Color Science, HDR, Auto-Exposure & Tone Mapping (ACES Filmic & AgX)](docs/04_COLOR_SCIENCE_HDR_AUTO_EXPOSURE_AND_TONE_MAPPING.md)
   * *Spazi colore sRGB, Linear, Rec.2020, Display P3, ACES AP0/AP1; PQ/HLG; Auto-Exposure tramite istogramma di luminanza in Compute Shader (EV100); Curve di Tone Mapping: Reinhard, Uncharted 2 Filmic, ACES Filmic e AgX.*
5. [05 — Natural Phenomena, NPR, Fisica Real-Time & Neural Rendering](docs/05_NATURAL_PHENOMENA_NPR_PHYSICS_AND_NEURAL_RENDERING.md)
   * *Tessendorf FFT Ocean in Compute Shader, Separable Subsurface Scattering (<0.5 ms), GPU Terrain con Concurrent Binary Trees (CBT), NPR (Toon, Inverted Hull vs Jump Flood Outlines, Hatching), XPBD, Rigid Body Constraints (Erin Catto/Box2D), NeRF, 3D Gaussian Splatting, Neural Denoisers & Frame Generation.*

### Guida di Studio PDF Stampabile
* [05_POSTFX_AA_COLOR_NATURAL_NPR_Study_Guide.pdf](05_POSTFX_AA_COLOR_NATURAL_NPR_Study_Guide.pdf) — *Compendio completo impaginato in LaTeX con formule, tabelle comparative, architetture di pipeline e snippet GLSL/HLSL pronti per il ripasso.* (Sorgente: [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

### Laboratori Pratici (`labs/`)
* [Lab 01 — Pipeline HDR Completa: Pyramidal Bloom, TAA con Variance Clipping, Istogramma Auto-Exposure & Tone Mapping ACES/AgX](labs/lab01_hdr_bloom_taa_and_aces_agx_pipeline/README.md)
* [Lab 02 — Simulazione Oceano FFT di Tessendorf in Compute Shader & Outlines NPR con Jump Flood Algorithm (JFA)](labs/lab02_tessendorf_fft_ocean_and_jfa_npr_outlines/README.md)

### Preparazione Esame (`exam_prep/`)
* [Mock Exam Completo con Soluzioni Commentate (18 Domande)](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

---

## Percorso di Studio Consigliato (2–3 Settimane)

| Fase | Attività | Tempo stimato |
| :--- | :--- | :---: |
| **Settimana 1** | Capitolo 01 (Textures & Sampling) + Capitolo 02 (Post-Processing & SSR) | 6–8 ore |
| **Settimana 2** | Capitolo 03 (AA, TAA & Upscaling) + Capitolo 04 (Color Science, ACES & AgX) + **Lab 01** | 8–10 ore |
| **Settimana 3** | Capitolo 05 (Ocean FFT, SSSS, CBT, NPR, Physics & Neural Rendering) + **Lab 02** + **Mock Exam** | 8–10 ore |

---

## Competenze Acquisite al Termine del Modulo

- Selezionare il formato di compressione texture ottimale (BC1–BC7 / ASTC) per albedo, normal map, roughness/metallic e HDR cubemap, diagnosticando Moiré e artifact di mipmapping via RenderDoc.
- Implementare una catena di post-processing HDR energy-conserving senza firefly, con Bloom piramidale, Bokeh DoF, Motion Blur per-oggetto e riflessioni Hi-Z Stochastic SSR.
- Progettare un sistema TAA production-ready privo di ghosting e blur eccessivo, comprendendo le architetture di FSR 2, DLSS e XeSS.
- Gestire correttamente spazi colore wide-gamut (Linear, sRGB, Rec.2020, ACEScg), auto-exposure fisica tramite istogramma GPU e operatori filmici ACES / AgX.
- Realizzare fenomeni naturali su GPU (oceani spettrali FFT, pelle SSSS, terreni CBT), stili NPR moderni (JFA outlines, toon, hatching) e orientarsi con rigore matematico tra XPBD, solver a impulsi sequenziali, NeRF e 3D Gaussian Splatting.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Textures, Compressione Hardware (BCn/ASTC), Sampling, Mipmapping & Triplanar Mapping | [MD](./docs/01_TEXTURES_COMPRESSION_SAMPLING_AND_FILTERING.md) | [Dispensa PDF](./lezioni/01_TEXTURES_COMPRESSION_SAMPLING_AND_FILTERING/dispensa_01_TEXTURES_COMPRESSION_SAMPLING_AND_FILTERING.pdf) | [Slide PDF](./lezioni/01_TEXTURES_COMPRESSION_SAMPLING_AND_FILTERING/slide_01_TEXTURES_COMPRESSION_SAMPLING_AND_FILTERING.pdf) |
| **02** | 02 — Post-Processing HDR: Pyramidal Bloom, Bokeh DoF, Per-Object Motion Blur & Hi-Z Stochastic SSR | [MD](./docs/02_POSTPROCESSING_BLOOM_DOF_MOTION_BLUR_AND_SSR.md) | [Dispensa PDF](./lezioni/02_POSTPROCESSING_BLOOM_DOF_MOTION_BLUR_AND_SSR/dispensa_02_POSTPROCESSING_BLOOM_DOF_MOTION_BLUR_AND_SSR.pdf) | [Slide PDF](./lezioni/02_POSTPROCESSING_BLOOM_DOF_MOTION_BLUR_AND_SSR/slide_02_POSTPROCESSING_BLOOM_DOF_MOTION_BLUR_AND_SSR.pdf) |
| **03** | 03 — Anti-Aliasing & Temporal Upscaling: SSAA, MSAA, SMAA, TAA, FSR 2, DLSS & XeSS | [MD](./docs/03_ANTI_ALIASING_TAA_AND_TEMPORAL_UPSCALING.md) | [Dispensa PDF](./lezioni/03_ANTI_ALIASING_TAA_AND_TEMPORAL_UPSCALING/dispensa_03_ANTI_ALIASING_TAA_AND_TEMPORAL_UPSCALING.pdf) | [Slide PDF](./lezioni/03_ANTI_ALIASING_TAA_AND_TEMPORAL_UPSCALING/slide_03_ANTI_ALIASING_TAA_AND_TEMPORAL_UPSCALING.pdf) |
| **04** | 04 — Color Science, HDR, Auto-Exposure & Tone Mapping (Reinhard, Uncharted 2, ACES Filmic & AgX) | [MD](./docs/04_COLOR_SCIENCE_HDR_AUTO_EXPOSURE_AND_TONE_MAPPING.md) | [Dispensa PDF](./lezioni/04_COLOR_SCIENCE_HDR_AUTO_EXPOSURE_AND_TONE_MAPPING/dispensa_04_COLOR_SCIENCE_HDR_AUTO_EXPOSURE_AND_TONE_MAPPING.pdf) | [Slide PDF](./lezioni/04_COLOR_SCIENCE_HDR_AUTO_EXPOSURE_AND_TONE_MAPPING/slide_04_COLOR_SCIENCE_HDR_AUTO_EXPOSURE_AND_TONE_MAPPING.pdf) |
| **05** | 05 — Natural Phenomena, NPR, Fisica Real-Time & Neural Rendering | [MD](./docs/05_NATURAL_PHENOMENA_NPR_PHYSICS_AND_NEURAL_RENDERING.md) | [Dispensa PDF](./lezioni/05_NATURAL_PHENOMENA_NPR_PHYSICS_AND_NEURAL_RENDERING/dispensa_05_NATURAL_PHENOMENA_NPR_PHYSICS_AND_NEURAL_RENDERING.pdf) | [Slide PDF](./lezioni/05_NATURAL_PHENOMENA_NPR_PHYSICS_AND_NEURAL_RENDERING/slide_05_NATURAL_PHENOMENA_NPR_PHYSICS_AND_NEURAL_RENDERING.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
