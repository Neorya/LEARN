# Computer Graphics & Rendering — Percorso Completo da Zero a Senior Graphics Programmer

> **Architettura del Percorso**: 5 corsi modulari, completamente indipendenti e autosufficienti in italiano, ognuno completo di **5 dispense tecniche approfondite**, **2 laboratori pratici passo-passo**, **Mock Exam con soluzioni commentate** e **Study Guide PDF stampabile** compilata in LaTeX.

---

## 1. Mappa dei 5 Corsi Interni

| # | Modulo / Corso | Argomenti Chiave | Documentazione | Study Guide PDF | Mock Exam |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **01** | **Foundations, C++20/DOD, 3D Math & Software Rendering** | C++ moderno & Data-Oriented Design, Algebra Lineare 3D, Quaternioni, Rasterizer software da zero, Ray Tracer software, Monte Carlo & Importance Sampling | [README](01_FOUNDATIONS_CPP_MATH_AND_SOFTWARE_RENDERING/README.md) | [Study Guide PDF](01_FOUNDATIONS_CPP_MATH_AND_SOFTWARE_RENDERING/01_FOUNDATIONS_AND_SOFTWARE_RENDERING_Study_Guide.pdf) | [Mock Exam](01_FOUNDATIONS_CPP_MATH_AND_SOFTWARE_RENDERING/exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) |
| **02** | **GPU Architecture, Shaders & Modern Graphics APIs** | Architettura GPU (SIMT/Warp, Memory Hierarchy, Tile-Based), Pipeline Grafica, SDF & Raymarching, OpenGL 4.6 DSA/AZDO, Vulkan 1.3, DX12, Metal, WebGPU & RenderDoc | [README](02_GPU_ARCHITECTURE_SHADERS_AND_GRAPHICS_APIS/README.md) | [Study Guide PDF](02_GPU_ARCHITECTURE_SHADERS_AND_GRAPHICS_APIS/02_GPU_SHADERS_AND_APIS_Study_Guide.pdf) | [Mock Exam](02_GPU_ARCHITECTURE_SHADERS_AND_GRAPHICS_APIS/exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) |
| **03** | **Renderer Architecture, Geometry & PBR Shading** | Forward+, Deferred, Clustered Shading, Visibility Buffer, GPU-Driven Rendering, Mesh Shaders & Nanite, PBR (Cook-Torrance GGX, IBL, Disney/Filament), Ombre (CSM, PCSS, VSM/ESM) | [README](03_RENDERER_ARCHITECTURE_GEOMETRY_AND_SHADING/README.md) | [Study Guide PDF](03_RENDERER_ARCHITECTURE_GEOMETRY_AND_SHADING/03_RENDERER_ARCH_GEOMETRY_SHADING_Study_Guide.pdf) | [Mock Exam](03_RENDERER_ARCHITECTURE_GEOMETRY_AND_SHADING/exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) |
| **04** | **Global Illumination, Path Tracing & Volumetrics** | Equazione del Rendering, BVH (SAH/TLAS/BLAS) & Hardware RT (DXR/VK\_KHR\_RT), Path Tracing, MIS, ReSTIR DI/GI, Real-Time GI (DDGI, Lumen, VXGI), Volumetria (Rayleigh/Mie, Froxel Fog, Nubi) | [README](04_GLOBAL_ILLUMINATION_PATH_TRACING_AND_VOLUMETRICS/README.md) | [Study Guide PDF](04_GLOBAL_ILLUMINATION_PATH_TRACING_AND_VOLUMETRICS/04_GI_PATH_TRACING_VOLUMETRICS_Study_Guide.pdf) | [Mock Exam](04_GLOBAL_ILLUMINATION_PATH_TRACING_AND_VOLUMETRICS/exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) |
| **05** | **Post-Processing, AA, Color Science, Natural Phenomena, NPR & Beyond** | Compressione BC1–BC7/ASTC, Mipmapping/AF/Triplanar, Pyramidal Bloom (CoD:AW), Bokeh DoF, Motion Blur, Hi-Z SSR, MSAA/SMAA/TAA, FSR 2/DLSS/XeSS, ACES/AgX, Tessendorf FFT Ocean, SSSS, CBT Terrain, NPR/JFA, XPBD, NeRF & 3DGS | [README](05_POSTPROCESSING_AA_COLOR_NATURAL_NPR_AND_BEYOND/README.md) | [Study Guide PDF](05_POSTPROCESSING_AA_COLOR_NATURAL_NPR_AND_BEYOND/05_POSTFX_AA_COLOR_NATURAL_NPR_Study_Guide.pdf) | [Mock Exam](05_POSTPROCESSING_AA_COLOR_NATURAL_NPR_AND_BEYOND/exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) |

---

## 2. Learning Path Ufficiale in 12 Passi (0 → 11)

Questo percorso progressivo porta un programmatore dalle basi matematiche fino alla progettazione di un motore di rendering AAA moderno:

| Passo | Milestone | Obiettivo Pratico | Modulo Interno |
| :---: | :--- | :--- | :---: |
| **0** | **C++ Moderno & Memoria** | Padroneggiare memoria, cache L1/L2, layout SoA vs AoS (DOD), SIMD e build system (CMake). | [Modulo 01](01_FOUNDATIONS_CPP_MATH_AND_SOFTWARE_RENDERING/README.md) |
| **1** | **Matematica 3D Intuitiva** | Vettori, prodotto scalare/vettoriale, matrici di trasformazione (MVP), coordinate omogenee, proiezione prospettica e quaternioni. | [Modulo 01](01_FOUNDATIONS_CPP_MATH_AND_SOFTWARE_RENDERING/README.md) |
| **2** | **Software Rasterizer da Zero** | Disegnare triangoli con coordinate baricentriche, interpolazione perspective-correct e Z-buffer su CPU senza alcuna API grafica. | [Modulo 01](01_FOUNDATIONS_CPP_MATH_AND_SOFTWARE_RENDERING/README.md) |
| **3** | **Software Path Tracer da Zero** | Costruire un ray tracer Monte Carlo su CPU (sfere, materiali diffusivi/metallici/dielettrici, BVH) per capire fisicamente la luce. | [Modulo 01](01_FOUNDATIONS_CPP_MATH_AND_SOFTWARE_RENDERING/README.md) |
| **4** | **Shaders & Matematica Procedurale** | Scrivere fragment shader, Signed Distance Fields (SDF), raymarching e comprendere i pixel quad 2x2 su GPU. | [Modulo 02](02_GPU_ARCHITECTURE_SHADERS_AND_GRAPHICS_APIS/README.md) |
| **5** | **Prima API Moderna & RenderDoc** | Implementare una pipeline 3D con OpenGL 4.6 DSA (o WebGPU) e imparare a profilare ogni draw call con **RenderDoc**. | [Modulo 02](02_GPU_ARCHITECTURE_SHADERS_AND_GRAPHICS_APIS/README.md) |
| **6** | **Architettura GPU & API Esplicite** | Capire SIMT/warp, barrier, memoria condivisa, descriptor indexing e costruire un renderer con **Vulkan 1.3** o **DX12**. | [Modulo 02](02_GPU_ARCHITECTURE_SHADERS_AND_GRAPHICS_APIS/README.md) |
| **7** | **PBR, Ombre & Renderer Architecture** | Implementare Cook-Torrance GGX, IBL split-sum, Cascaded Shadow Maps (CSM), Deferred/Clustered Shading e GPU-Driven culling. | [Modulo 03](03_RENDERER_ARCHITECTURE_GEOMETRY_AND_SHADING/README.md) |
| **8** | **Global Illumination & Hardware RT** | Padroneggiare BVH SAH, Hardware Ray Tracing (DXR / Vulkan RT), DDGI, ReSTIR e rendering volumetrico (atmosfera, froxel fog). | [Modulo 04](04_GLOBAL_ILLUMINATION_PATH_TRACING_AND_VOLUMETRICS/README.md) |
| **9** | **Textures, Post-Processing & Color Science** | Implementare BCn/ASTC, Pyramidal Bloom, Bokeh DoF, Motion Blur, Hi-Z SSR, Auto-Exposure ad istogramma, **ACES Filmic** e **AgX**. | [Modulo 05](05_POSTPROCESSING_AA_COLOR_NATURAL_NPR_AND_BEYOND/README.md) |
| **10** | **Anti-Aliasing Temporale & Upscaling** | Costruire un **TAA** production-ready (Halton jitter, Velocity Vectors, YCoCg Variance Clipping) e integrare **FSR 2 / DLSS / XeSS**. | [Modulo 05](05_POSTPROCESSING_AA_COLOR_NATURAL_NPR_AND_BEYOND/README.md) |
| **11** | **Specializzazione AAA & Frontiera** | Fenomeni naturali (Oceano FFT Tessendorf, SSSS, CBT Terrain), NPR (JFA Outlines, Toon), Fisica (XPBD, Box2D) e Neural Rendering (**3DGS / NeRF**). | [Modulo 05](05_POSTPROCESSING_AA_COLOR_NATURAL_NPR_AND_BEYOND/README.md) |

---

## 3. Directory Curata delle Risorse Esterne Gratuite

### Fondamenti, Matematica & Software Rendering
* **3Blue1Brown — Essence of Linear Algebra**: [YouTube Playlist](https://www.youtube.com/playlist?list=PLZHQObOWTQDPD3MizzM2xVFitgF8hE_ab) — *L'intuizione geometrica definitiva di vettori, matrici, determinanti e cambi di base.*
* **3D Math Primer for Graphics and Game Development (GameMath)**: [gamemath.com](https://gamemath.com/) — *Libro completo e gratuito online su matematica 3D, quaternioni, trasformazioni e intersezioni.*
* **Ray Tracing in One Weekend Series (Peter Shirley et al.)**: [raytracing.github.io](https://raytracing.github.io/) — *La trilogia più celebre per scrivere un path tracer C++ completo in un weekend.*
* **Tiny Renderer (Dmitry Sokolov / ssloy)**: [github.com/ssloy/tinyrenderer](https://github.com/ssloy/tinyrenderer) — *Costruire un software rasterizer estilo OpenGL in ~500 righe di C++ puro.*

### Shaders, API Grafiche, Architettura GPU & Debugging
* **LearnOpenGL (Joey de Vries)**: [learnopengl.com](https://learnopengl.com/) — *La guida gratuita più completa per OpenGL moderno, PBR, IBL, Deferred, Bloom e SSAO.*
* **The Book of Shaders (Patricio Gonzalez Vivo)**: [thebookofshaders.com](https://thebookofshaders.com/) — *Guida interattiva ai fragment shader e alla grafica procedurale 2D/3D.*
* **Inigo Quilez — Articles & Shadertoy**: [iquilezles.org/articles](https://iquilezles.org/articles/) — *Bibbia assoluta di Signed Distance Fields (SDF), raymarching, rumore procedurale e matematica grafica.*
* **RenderDoc (Baldur Karlsson)**: [renderdoc.org](https://renderdoc.org/) — *Il debugger e frame analyzer open-source indispensabile per ogni Graphics Programmer.*
* **Fabian "ryg" Giesen — A Trip Through the Graphics Pipeline**: [fgiesen.wordpress.com](https://fgiesen.wordpress.com/2011/07/09/a-trip-through-the-graphics-pipeline-2011-index/) — *Capolavoro sull'architettura hardware delle GPU moderne.*
* **Vulkan Guide (vkguide.dev — Victor Blanco)**: [vkguide.dev](https://vkguide.dev/) — *La guida moderna a Vulkan 1.3 (Dynamic Rendering, Synchronization2, GPU-Driven Rendering).*

### PBR, Global Illumination, BVH & Fenomeni Naturali
* **Google Filament — Physically Based Rendering Documentation**: [google.github.io/filament/Filament.html](https://google.github.io/filament/Filament.html) — *Specifiche industriali complete di BRDF GGX, Clearcoat, Cloth, Subsurface, Color Science e Tone Mapping.*
* **Physically Based Rendering: From Theory to Implementation (PBR Book, 4th Ed.)**: [pbr-book.org](https://pbr-book.org/) — *La "Bibbia" accademica e industriale del rendering fisico, completamente gratuita online.*
* **SIGGRAPH Advances in Real-Time Rendering in Games**: [advances.realtimerendering.com](https://advances.realtimerendering.com/) — *Le presentazioni ufficiali degli studi AAA (Unreal, Frostbite, Call of Duty, Decima, id Tech) dal 2006 a oggi.*
* **Jacco Bikker — How to Build a BVH**: [jacco.ompf2.com](https://jacco.ompf2.com/2022/04/13/how-to-build-a-bvh-part-1-basics/) — *Serie praticissima e velocissima su BVH, SAH, TLAS/BLAS e ray tracing real-time.*
* **Jerry Tessendorf — Simulating Ocean Water**: [SIGGRAPH Course Notes](https://people.computing.clemson.edu/~jtessen/reports/papers_files/coursenotes2004.pdf) — *Il paper fondamentale sulla simulazione oceanica spettrale via 2D FFT.*

### Conferenze, Blog Tecnici & Canali YouTube
* **Conferenze di Riferimento**: [SIGGRAPH](https://www.siggraph.org/) · [GDC Vault (Free Talks)](https://www.gdcvault.com/free) · [High Performance Graphics (HPG)](https://www.highperformancegraphics.org/) · [Eurographics EGSR](https://www.eg.org/)
* **Blog Tecnici Imperdibili**:
  * [Adrian Courrèges — Graphics Studies](https://www.adriancourreges.com/blog/) *(Frame breakdown leggendari di GTA V, DOOM 2016, Deus Ex)*
  * [Bart Wronski](https://bartwronski.com/) *(Signal processing, TAA, Volumetrics, Color Science)*
  * [Kostas Anagnostou — Interplay of Light](https://interplayoflight.wordpress.com/) *(GPU architecture, GI, Shadows, Rendering pipelines)*
  * [Alan Wolfe — The Blog at the Bottom of the Sea](https://blog.demofox.org/) *(Blue Noise, Monte Carlo, DSP, Ray Tracing)*
  * [Sébastien Lagarde](https://seblagarde.wordpress.com/) *(Moving Frostbite to PBR, Physical Camera EV100)*
  * [Simon Coenen](https://www.simoncoenen.com/blog) & [Alex Tardif](https://www.alextardif.com/) *(Render Graphs, Auto-Exposure, AAA Engine Architecture)*
* **Canali YouTube**:
  * [Cem Yuksel — Interactive Computer Graphics (Univ. of Utah)](https://www.youtube.com/@cem_yuksel)
  * [Freya Holmér](https://www.youtube.com/@Acegikmo) *(Shader math, spline, matematica per game dev)*
  * [Sebastian Lague](https://www.youtube.com/@SebastianLague) *(Coding Adventures: Ray Tracing, Clouds, Fluid/Ocean Sim, Atmosphere)*
  * [Two Minute Papers](https://www.youtube.com/@TwoMinutePapers) *(Aggiornamenti su SIGGRAPH, 3DGS, Neural Rendering)*
  * [Acerola](https://www.youtube.com/@Acerola_t) *(Post-processing, NPR, Color Science, FFT Ocean)*

### Community & Preparazione Colloqui da Graphics Programmer
* **Community Attive**:
  * **Graphics Programming Discord**: [discord.gg/graphicsprogramming](https://discord.gg/graphicsprogramming) *(La più grande community mondiale di ingegneri grafici, con canali dedicati a Vulkan, DX12, PBR, Math, Portfolio & Jobs)*
  * **Reddit**: [r/GraphicsProgramming](https://www.reddit.com/r/GraphicsProgramming/) · [r/vulkan](https://www.reddit.com/r/vulkan/) · [r/opengl](https://www.reddit.com/r/opengl/)
* **Guide per Colloqui & Portfolio (Graphics Programmer Interviews)**:
  * **Graphics Programming Interview Questions (GitHub)**: [github.com/timur-g/graphics-interview-questions](https://github.com/timur-g/graphics-interview-questions) *(Raccolta curata di domande su matematica, GPU pipeline, PBR, memory bandwidth e debugging)*
  * **Consigli Portfolio AAA**:
    1. **1–2 progetti profondi battono 10 demo banali**: un renderer Vulkan/DX12 con Render Graph + Clustered PBR + TAA/Bloom/AgX, oppure un path tracer C++ con BVH SAH + MIS + denoising.
    2. **Mostra i numeri e i frame breakdown**: includi grafici dei tempi GPU per pass (in ms), screenshot di **RenderDoc** (G-Buffer, Velocity Buffer, Hi-Z, Overdraw) e analisi dei bottleneck di memoria/ALU.
    3. **Scrivi brevi post tecnici (Devlog)** spiegando un bug reale risolto (es. *come ho eliminato il ghosting nel TAA* o *come ho risolto i firefly nel Bloom*): i Lead Graphics Engineer adorano vedere il tuo metodo diagnostico!
