# 01 — Foundations: Modern C++, 3D Mathematics & Software Rendering

> **Livello:** Universitario Avanzato / Junior → Senior Graphics Programmer  
> **Prerequisiti:** Conoscenza base di C/C++, programmazione imperativa e algebra delle scuole superiori.  
> **Obiettivo:** Costruire fondamenta inscalfibili in C++ orientato alle performance, matematica 3D per la computer grafica e implementazione *from scratch* (senza GPU né API grafiche) sia di un **Software Rasterizer** sia di un **Software Path Tracer**.

---

## 🎯 Obiettivi Formativi

Al termine di questo corso sarai in grado di:
1. Scrivere codice **C++20/23 Data-Oriented** ottimizzato per la gerarchia di cache CPU (SoA vs AoS, allocatori custom, allineamento SIMD, bit twiddling, Morton codes).
2. Padroneggiare tutta la **matematica 3D**: spazi vettoriali, prodotti scalare/vettoriale, trasformazioni affini, pipeline MVP, matrice delle normali, proiezioni prospettiche, **Reverse-Z**, **Quaternioni** (evitando Gimbal Lock) e curve/spline parametriche.
3. Implementare un **Software Rasterizer** completo da zero (stile *TinyRenderer*): algoritmo di Bresenham, Edge Functions & coordinate baricentriche, regola top-left, Z-Buffer, **Perspective-Correct Interpolation**, back-face culling, clipping in spazio omogeneo e shading Phong/Normal Mapping.
4. Implementare un **Software Ray Tracer / Path Tracer** da zero (stile *Ray Tracing in One Weekend Vol. 1–3*): intersezioni Raggio-Sfera, Raggio-AABB (Slab method) e Raggio-Triangolo (**Möller–Trumbore**), materiali fisici (Lambertian, Metal, Dielectric con Legge di Snell e approssimazione di Schlick), accelerazione spaziale **BVH** con SAH.
5. Comprendere l'equazione del rendering di Kajiya, l'integrazione **Monte Carlo**, il **Cosine-Weighted Importance Sampling**, la **Multiple Importance Sampling (MIS)** e la **Russian Roulette**.

---

## 🗺️ Roadmap di Studio

```mermaid
flowchart LR
    M1["1. Modern C++ &\nData-Oriented Design"] --> M2["2. Matematica 3D\n& Proiezioni"]
    M2 --> M3["3. Software Rasterizer\n(TinyRenderer)"]
    M2 --> M4["4. Software Ray Tracer\n& BVH"]
    M4 --> M5["5. Monte Carlo &\nImportance Sampling"]
    M3 --> L1["Lab 01: Rasterizer\nC++20 da Zero"]
    M5 --> L2["Lab 02: Path Tracer\ncon BVH & MIS"]
    L1 --> EX["Mock Exam\n(18 Domande Senior)"]
    L2 --> EX
```

---

## 📚 Indice del Corso

### Capitoli Teorici (`docs/`)
1. [01 — Modern C++, Data-Oriented Design, Cache Locality & Bit Twiddling](./docs/01_MODERN_CPP_AND_DATA_ORIENTED_DESIGN.md)
2. [02 — Matematica 3D Completa per la Computer Grafica](./docs/02_3D_MATHEMATICS_FOR_GRAPHICS.md)
3. [03 — Software Rasterization da Zero (TinyRenderer Deep Dive)](./docs/03_SOFTWARE_RASTERIZATION_FROM_SCRATCH.md)
4. [04 — Software Ray Tracing da Zero: Intersezioni, Materiali e BVH](./docs/04_SOFTWARE_RAY_TRACING_FROM_SCRATCH.md)
5. [05 — Equazione del Rendering, Monte Carlo & Importance Sampling](./docs/05_MONTE_CARLO_INTEGRATION_AND_IMPORTANCE_SAMPLING.md)

### Laboratori Pratici (*Learn by Doing*) (`labs/`)
- [Lab 01 — Costruire un Software Rasterizer 3D in C++20 da Zero](./labs/lab01_software_rasterizer/README.md)
- [Lab 02 — Costruire un Software Path Tracer Multithreaded con BVH e Dielettrici](./labs/lab02_software_raytracer/README.md)

### Preparazione Colloqui & Esame (`exam_prep/`)
- [Mock Exam — 18 Domande Tecniche Junior/Senior Graphics Programmer con Soluzioni](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Dispensa PDF Stampabile
- [01_FOUNDATIONS_AND_SOFTWARE_RENDERING_Study_Guide.pdf](./01_FOUNDATIONS_AND_SOFTWARE_RENDERING_Study_Guide.pdf) *(sorgente LaTeX in [`src_pdf/study_guide.tex`](./src_pdf/study_guide.tex))*

---

## 🛠️ Requisiti Tecnici per i Laboratori

- Compilatore C++20: `g++ >= 11` o `clang++ >= 14` (o MSVC 2022)
- Visualizzatore immagini PPM/TGA (es. GIMP, ImageMagick `convert`, VS Code extension *PBM/PPM/PGM Viewer* o Python/Pillow)
- Nessuna libreria esterna richiesta: tutto è implementato con la sola Standard Library C++20.

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Modern C++, Data-Oriented Design, Cache Locality & Bit Twiddling | [MD](./docs/01_MODERN_CPP_AND_DATA_ORIENTED_DESIGN.md) | [Dispensa PDF](./lezioni/01_MODERN_CPP_AND_DATA_ORIENTED_DESIGN/dispensa_01_MODERN_CPP_AND_DATA_ORIENTED_DESIGN.pdf) | [Slide PDF](./lezioni/01_MODERN_CPP_AND_DATA_ORIENTED_DESIGN/slide_01_MODERN_CPP_AND_DATA_ORIENTED_DESIGN.pdf) |
| **02** | 02 — Matematica 3D Completa per la Computer Grafica | [MD](./docs/02_3D_MATHEMATICS_FOR_GRAPHICS.md) | [Dispensa PDF](./lezioni/02_3D_MATHEMATICS_FOR_GRAPHICS/dispensa_02_3D_MATHEMATICS_FOR_GRAPHICS.pdf) | [Slide PDF](./lezioni/02_3D_MATHEMATICS_FOR_GRAPHICS/slide_02_3D_MATHEMATICS_FOR_GRAPHICS.pdf) |
| **03** | 03 — Software Rasterization da Zero (TinyRenderer Deep Dive) | [MD](./docs/03_SOFTWARE_RASTERIZATION_FROM_SCRATCH.md) | [Dispensa PDF](./lezioni/03_SOFTWARE_RASTERIZATION_FROM_SCRATCH/dispensa_03_SOFTWARE_RASTERIZATION_FROM_SCRATCH.pdf) | [Slide PDF](./lezioni/03_SOFTWARE_RASTERIZATION_FROM_SCRATCH/slide_03_SOFTWARE_RASTERIZATION_FROM_SCRATCH.pdf) |
| **04** | 04 — Software Ray Tracing da Zero: Intersezioni, Materiali e BVH | [MD](./docs/04_SOFTWARE_RAY_TRACING_FROM_SCRATCH.md) | [Dispensa PDF](./lezioni/04_SOFTWARE_RAY_TRACING_FROM_SCRATCH/dispensa_04_SOFTWARE_RAY_TRACING_FROM_SCRATCH.pdf) | [Slide PDF](./lezioni/04_SOFTWARE_RAY_TRACING_FROM_SCRATCH/slide_04_SOFTWARE_RAY_TRACING_FROM_SCRATCH.pdf) |
| **05** | 05 — Equazione del Rendering, Monte Carlo & Importance Sampling | [MD](./docs/05_MONTE_CARLO_INTEGRATION_AND_IMPORTANCE_SAMPLING.md) | [Dispensa PDF](./lezioni/05_MONTE_CARLO_INTEGRATION_AND_IMPORTANCE_SAMPLING/dispensa_05_MONTE_CARLO_INTEGRATION_AND_IMPORTANCE_SAMPLING.pdf) | [Slide PDF](./lezioni/05_MONTE_CARLO_INTEGRATION_AND_IMPORTANCE_SAMPLING/slide_05_MONTE_CARLO_INTEGRATION_AND_IMPORTANCE_SAMPLING.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
