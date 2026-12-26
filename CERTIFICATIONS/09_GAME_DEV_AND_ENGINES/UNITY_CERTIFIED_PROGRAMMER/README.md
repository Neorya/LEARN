# Unity Certified Professional: Programmer & Associate — Percorso Completo di Certificazione

Questo percorso formativo copre integralmente il programma ufficiale delle certificazioni **Unity Certified Associate: Programmer** e **Unity Certified Professional: Programmer**, fornendo una preparazione autosufficiente di livello manuale d'esame e architettura di produzione.

---

## Blueprint Ufficiale della Certificazione

| Parametro | Unity Certified Associate: Programmer | Unity Certified Professional: Programmer |
| :--- | :--- | :--- |
| **Target** | Sviluppatori junior/mid con 1-2 anni di esperienza | Sviluppatori mid/senior con 2-4+ anni di produzione |
| **Formato Esame** | Scelta multipla, drag-and-drop, code-completion | Scelta multipla, scenari architetturali, debugging avanzato |
| **Durata** | 90 minuti | 105 minuti |
| **Numero di Domande** | ~60 domande | ~60-65 domande |
| **Punteggio Minimo** | 700 / 1000 | 700 / 1000 |
| **Versione Motore** | Unity LTS (2022.3 LTS / Unity 6 LTS) | Unity LTS (2022.3 LTS / Unity 6 LTS) |
| **Prerequisiti** | C# base, OOP, fondamenti Unity Editor | C# avanzato, design pattern, profiling, rendering SRP, networking |

### Domini d'Esame e Pesi Indicativi

| # | Dominio d'Esame | Peso | Capitolo di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | Programmazione Core C#, MonoBehaviour Lifecycle, Serializzazione & Prefabs | 22% | [Capitolo 01](docs/01_architettura_unity_csharp_lifecycle.md) |
| **2** | Architettura Software in Unity: ScriptableObjects, Event Channels & Design Patterns | 18% | [Capitolo 02](docs/02_scriptableobjects_architettura_event_channels.md) |
| **3** | Fisica 2D/3D, Raycasting, New Input System & Animation / Blend Trees | 20% | [Capitolo 03](docs/03_fisica_input_animazione.md) |
| **4** | Rendering Pipeline (URP / HDRP), Lighting, Post-Processing & Shader Graph | 18% | [Capitolo 04](docs/04_rendering_urp_hdrp_shader_graph.md) |
| **5** | Ottimizzazione, Profiler, GC/Pooling, Addressables, DOTS/ECS & Netcode for GameObjects | 22% | [Capitolo 05](docs/05_ottimizzazione_addressables_dots_netcode.md) |

---

## Indice del Corso

### Manuale Teorico (`docs/`)
1. [01 — Architettura Unity, C# Internals, MonoBehaviour Lifecycle & Prefabs](docs/01_architettura_unity_csharp_lifecycle.md)
   - Architettura C++ Core vs C# Managed Layer (Mono vs IL2CPP), Garbage Collector Boehm/Incremental.
   - MonoBehaviour Execution Order completo (`Awake`, `OnEnable`, `Start`, `FixedUpdate`, `Update`, `LateUpdate`, `OnDisable`, `OnDestroy`).
   - Coroutines vs `async/await` (`Awaitable` in Unity 6 / UniTask), serializzazione avanzata, Prefabs, Nested Prefabs e Prefab Variants.
2. [02 — ScriptableObjects Architecture, Event Channels & Design Patterns](docs/02_scriptableobjects_architettura_event_channels.md)
   - ScriptableObjects come Data Containers, Runtime Sets e Event Channels (architettura modulare senza Singleton rigidi).
   - Observer Pattern (`event Action`, `UnityEvent`, SO Event Channel), State Machine, Command, Strategy e Service Locator.
   - Gestione dello stato persistente tra scene e trappole di modifica in Play Mode nell'Editor.
3. [03 — Fisica 2D/3D, Raycasting, New Input System & Animation / Blend Trees](docs/03_fisica_input_animazione.md)
   - PhysX (3D) e Box2D (2D), `FixedUpdate` vs `Update`, `Rigidbody` (Dynamic/Kinematic/Static), Interpolation e Continuous Collision Detection.
   - Raycasting, SphereCast, `NonAlloc` APIs e `LayerMask` bitwise.
   - New Input System (`InputActionAsset`, Action Maps, Interactions/Processors, C# generated class vs `PlayerInput`).
   - Animator Controller, Blend Trees 1D/2D, Layers, Avatar Masks, IK e `Animator.StringToHash`.
4. [04 — Rendering URP/HDRP, Lighting & Shader Graph](docs/04_rendering_urp_hdrp_shader_graph.md)
   - Scriptable Render Pipeline (SRP): confronto Built-in vs URP vs HDRP, Forward, Forward+ e Deferred Rendering.
   - `ScriptableRendererFeature` e `ScriptableRenderPass`, SRP Batcher vs GPU Instancing vs Static/Dynamic Batching.
   - Shader Graph (PBR Lit/Unlit, Vertex Displacement, SubGraphs, HLSL Custom Function).
   - Global Illumination (Realtime, Mixed, Baked), Light Probes, Reflection Probes e Volume Post-Processing.
5. [05 — Ottimizzazione, Profiler, Object Pooling, Addressables, DOTS/ECS & Netcode](docs/05_ottimizzazione_addressables_dots_netcode.md)
   - Unity Profiler (CPU, GPU, Memory Profiler, Deep Profiling) e strategie Zero-Allocation C#.
   - `UnityEngine.Pool.ObjectPool<T>` e `Addressables` (Groups, Profiles, `AsyncOperationHandle`, Reference Counting).
   - DOTS: Entities (ECS), C# Job System, Burst Compiler e Native Containers.
   - Netcode for GameObjects (NGO): `NetworkManager`, `NetworkObject`, `NetworkBehaviour`, `NetworkVariable<T>`, RPCs e Ownership.

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Architettura Disaccoppiata con ScriptableObject Event Channels, ObjectPool, Fisica NonAlloc & New Input System](labs/lab01_scriptableobject_event_pool_fisica/README.md)
- [Lab 02 — Ottimizzazione URP/Profiler, Asset Streaming con Addressables & Multiplayer con Netcode for GameObjects](labs/lab02_urp_profiler_addressables_ngo/README.md)

### Preparazione Esame (`exam_prep/`)
- [Mock Exam Completo con 18 Domande Ufficiali e Soluzioni Commentate](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Guida PDF Stampabile
- [UNITY_CERTIFIED_PROGRAMMER_Study_Guide.pdf](UNITY_CERTIFIED_PROGRAMMER_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Architettura Unity, C# Internals, MonoBehaviour Lifecycle & Prefabs | [MD](./docs/01_architettura_unity_csharp_lifecycle.md) | [Dispensa PDF](./lezioni/01_architettura_unity_csharp_lifecycle/dispensa_01_architettura_unity_csharp_lifecycle.pdf) | [Slide PDF](./lezioni/01_architettura_unity_csharp_lifecycle/slide_01_architettura_unity_csharp_lifecycle.pdf) |
| **02** | 02 — ScriptableObjects Architecture, Event Channels & Design Patterns | [MD](./docs/02_scriptableobjects_architettura_event_channels.md) | [Dispensa PDF](./lezioni/02_scriptableobjects_architettura_event_channels/dispensa_02_scriptableobjects_architettura_event_channels.pdf) | [Slide PDF](./lezioni/02_scriptableobjects_architettura_event_channels/slide_02_scriptableobjects_architettura_event_channels.pdf) |
| **03** | 03 — Fisica 2D/3D, Raycasting, New Input System & Animation / Blend Trees | [MD](./docs/03_fisica_input_animazione.md) | [Dispensa PDF](./lezioni/03_fisica_input_animazione/dispensa_03_fisica_input_animazione.pdf) | [Slide PDF](./lezioni/03_fisica_input_animazione/slide_03_fisica_input_animazione.pdf) |
| **04** | 04 — Rendering URP/HDRP, Lighting & Shader Graph | [MD](./docs/04_rendering_urp_hdrp_shader_graph.md) | [Dispensa PDF](./lezioni/04_rendering_urp_hdrp_shader_graph/dispensa_04_rendering_urp_hdrp_shader_graph.pdf) | [Slide PDF](./lezioni/04_rendering_urp_hdrp_shader_graph/slide_04_rendering_urp_hdrp_shader_graph.pdf) |
| **05** | 05 — Ottimizzazione, Profiler, Object Pooling, Addressables, DOTS/ECS & Netcode | [MD](./docs/05_ottimizzazione_addressables_dots_netcode.md) | [Dispensa PDF](./lezioni/05_ottimizzazione_addressables_dots_netcode/dispensa_05_ottimizzazione_addressables_dots_netcode.pdf) | [Slide PDF](./lezioni/05_ottimizzazione_addressables_dots_netcode/slide_05_ottimizzazione_addressables_dots_netcode.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
