# 02 — GPU Architecture, Shaders, Modern Graphics APIs & Profiling

> **Livello:** Universitario Avanzato / Junior → Senior Graphics Programmer  
> **Prerequisiti:** Fondamenti di C++ e Matematica 3D (Corso 01).  
> **Obiettivo:** Padroneggiare il funzionamento interno dell'hardware GPU moderno, la programmazione Shader avanzata (SDF, Raymarching, derivate schermo), le API grafiche moderne (**OpenGL 4.6 DSA/AZDO**, **Vulkan 1.3+**, **DirectX 12**, **DX11**, **Metal**, **WebGPU**) e il debugging/profiling professionale di un frame con **RenderDoc**, **Nsight**, **PIX** e **Tracy**.

---

## 🎯 Obiettivi Formativi

Al termine di questo corso sarai in grado di:
1. Spiegare **A Trip Through the Graphics Pipeline** dal vertex fetch fino al ROP, comprendendo **SM/CU**, **SIMT Warps/Wavefronts**, **Branch Divergence**, **Occupancy & Register Pressure**, **Shared Memory/LDS Bank Conflicts**, **Early-Z/Hi-Z** e **Compute Shaders**.
2. Scrivere shader ad alte prestazioni in **GLSL**, **HLSL** e **WGSL**, implementare **Signed Distance Fields (SDF)** 2D/3D e **Sphere Tracing / Raymarching**, e diagnosticare il **Quad Overdraw** legato alle derivate schermo `dFdx`/`dFdy`.
3. Progettare un renderer **OpenGL Moderno (DSA + AZDO)** con buffer persistenti, `std430` SSBO, `glMultiDrawElementsIndirect` e Bindless Textures.
4. Padroneggiare le API esplicite **Vulkan 1.3+ e DirectX 12**: Command Buffers & Queues (Graphics/Async Compute/Transfer), **Synchronization** (Pipeline Barriers, Semaphores, Fences, Hazards RAW/WAR/WAW), **Dynamic Rendering**, **Bindless SM 6.6** e allocatori **VMA / D3D12MA**.
5. Confrontare architetturalmente **DirectX 11**, **Apple Metal (TBDR & Unified Memory)** e **WebGPU**, ed eseguire l'analisi forense completa di un frame GPU con **RenderDoc**, **NVIDIA Nsight Graphics**, **PIX** e **Tracy Profiler**.

---

## 🗺️ Roadmap di Studio

```mermaid
flowchart LR
    M1["1. GPU Architecture\nSIMT, Warps & Pipeline"] --> M2["2. Shaders, SDF,\nRaymarching & Quads"]
    M1 --> M3["3. OpenGL Moderno\nDSA & AZDO"]
    M3 --> M4["4. Vulkan 1.3 &\nDirectX 12"]
    M4 --> M5["5. DX11, Metal, WebGPU\n& RenderDoc/Profiling"]
    M2 --> L1["Lab 01: Motore SDF\nRaymarching WebGL2"]
    M5 --> L2["Lab 02: Frame Debugging\nRenderDoc & Sync"]
    L1 --> EX["Mock Exam\n(18 Domande Senior)"]
    L2 --> EX
```

---

## 📚 Indice del Corso

### Capitoli Teorici (`docs/`)
1. [01 — GPU Architecture & A Trip Through the Graphics Pipeline](./docs/01_GPU_ARCHITECTURE_AND_GRAPHICS_PIPELINE.md)
2. [02 — Shaders (GLSL/HLSL/WGSL), SDF, Raymarching, Derivate & Quad Overdraw](./docs/02_SHADERS_SDF_RAYMARCHING_AND_QUADS.md)
3. [03 — OpenGL Moderno: DSA (Direct State Access), AZDO & MultiDrawIndirect](./docs/03_MODERN_OPENGL_DSA_AND_AZDO.md)
4. [04 — Vulkan 1.3+ & DirectX 12: Command Queues, Synchronization, Bindless & VMA](./docs/04_VULKAN_AND_DIRECTX12_DEEP_DIVE.md)
5. [05 — DirectX 11, Metal, WebGPU & GPU Debugging/Profiling (RenderDoc, Nsight, PIX, Tracy)](./docs/05_DX11_METAL_WEBGPU_AND_GPU_DEBUGGING.md)

### Laboratori Pratici (*Learn by Doing*) (`labs/`)
- [Lab 01 — Motore 3D SDF & Raymarching Interattivo nel Browser (WebGL2 / GLSL)](./labs/lab01_sdf_raymarching_shaders/README.md)
- [Lab 02 — Analisi Forense di un Frame con RenderDoc & Diagnosi di Pipeline Hazards](./labs/lab02_renderdoc_vulkan_pipeline_analysis/README.md)

### Preparazione Colloqui & Esame (`exam_prep/`)
- [Mock Exam — 18 Domande Tecniche Junior/Senior Graphics Programmer con Soluzioni](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Dispensa PDF Stampabile
- [02_GPU_SHADERS_AND_APIS_Study_Guide.pdf](./02_GPU_SHADERS_AND_APIS_Study_Guide.pdf) *(sorgente LaTeX in [`src_pdf/study_guide.tex`](./src_pdf/study_guide.tex))*
