# Godot 4 Engine Mastery — Percorso Completo

Benvenuto nel manuale completo e autosufficiente di **Godot 4 Engine Mastery**. Questo percorso di livello universitario/professionale copre l'architettura interna e lo sviluppo avanzato con **Godot 4 (4.3+ / 4.4)**: dallo Scene Tree orientato alla composizione e ai Signals fino a GDScript 2.0 tipizzato e C#, fisica 2D/3D con `CharacterBody` e `TileMapLayer`, `AnimationTree`, Godot Shading Language, ottimizzazione delle prestazioni e multiplayer autorevole con `MultiplayerSpawner` e `MultiplayerSynchronizer`.

---

## Obiettivi Formativi e Competenze Acquisite

Al termine di questo percorso sarai in grado di:

1. **Progettare architetture disaccoppiate in Godot 4** padroneggiando Scene Tree, ciclo di vita dei Nodi, Signals (*"Call Down, Signal Up"*), Event Bus Autoload e Custom `Resource` (`.tres`/`.res`).
2. **Scrivere codice performante e manutenibile** in **GDScript 2.0 strettamente tipizzato** e **C# (.NET 8)**, applicando pattern di composizione, State Machines a nodi, `Callable`, `await` e salvataggi sicuri.
3. **Ingegnerizzare fisica 2D/3D e livelli modulari** con Collision Layers/Masks, `CharacterBody2D/3D`, `move_and_slide()`, `TileMapLayer` (architettura Godot 4.3+), RayCast/ShapeCast e NavigationServer.
4. **Creare animazioni fluide, interfacce reattive e shader personalizzati** usando `AnimationPlayer`, `AnimationTree` (`StateMachine`, `BlendSpace2D`), sistemi `Control` responsive e Godot Shading Language (`canvas_item` e `spatial`).
5. **Profilare, ottimizzare e scalare in rete** riducendo draw call (`MultiMeshInstance3D`, LOD, Occlusion Culling), caricando risorse in background (`WorkerThreadPool`) e costruendo giochi multiplayer autorevoli con `ENetMultiplayerPeer`, `@rpc`, `MultiplayerSpawner` e `MultiplayerSynchronizer`.

---

## Struttura del Percorso

| Modulo | Titolo | Argomenti Principali | Link |
| :--- | :--- | :--- | :--- |
| **Cap. 01** | Architettura: Scene Tree, Nodes, Signals e Resources | Composizione vs Ereditarietà, Lifecycle dei Nodi, Call Down / Signal Up, Event Bus Autoload, Custom `Resource`, `%UniqueName` | [01_architettura_scene_tree_nodes_signals.md](./docs/01_architettura_scene_tree_nodes_signals.md) |
| **Cap. 02** | GDScript 2.0 Tipizzato, C# (.NET 8) e Design Pattern | Static Typing, `class_name`, `Callable`, `await`, `@tool`, Interoperabilità C#, Component Pattern, State Machine, Salvataggi sicuri | [02_gdscript_tipizzato_csharp_pattern.md](./docs/02_gdscript_tipizzato_csharp_pattern.md) |
| **Cap. 03** | Fisica 2D/3D, CharacterBody e TileMapLayer | Physics Server, Collision Layers/Masks, `CharacterBody2D/3D`, `move_and_slide()`, Coyote Time, `TileMapLayer` (4.3+), NavigationServer | [03_fisica_2d_3d_characterbody_tilemaplayer.md](./docs/03_fisica_2d_3d_characterbody_tilemaplayer.md) |
| **Cap. 04** | AnimationTree, UI, Godot Shading Language e Rendering | `AnimationPlayer`, `AnimationTree`, `BlendSpace2D`, UI `Control`/Containers, Shader 2D/3D (`VERTEX`/`FRAGMENT`), Forward+/Mobile/Compatibility | [04_animationtree_state_machines_ui_shaders.md](./docs/04_animationtree_state_machines_ui_shaders.md) |
| **Cap. 05** | Ottimizzazione, Profiling e High-Level Multiplayer | Profiler, Frame Budget, `MultiMeshInstance3D`, Threading & Async Load, `ENetMultiplayerPeer`, `@rpc`, `MultiplayerSpawner` & `MultiplayerSynchronizer` | [05_ottimizzazione_profiling_multiplayer.md](./docs/05_ottimizzazione_profiling_multiplayer.md) |

---

## Laboratori Pratici (*Learn by Doing*)

| Lab | Titolo | Focus Operativo | Link |
| :--- | :--- | :--- | :--- |
| **Lab 01** | Platformer 2D con CharacterBody2D, State Machine, TileMapLayer e Shader | Costruzione guidata di un Platformer 2D completo in Godot 4.3+ con fisica reattiva, State Machine a nodi, `TileMapLayer`, `AnimationTree` e shader 2D | [lab01_platformer_2d_characterbody_tilemaplayer_statemachine](./labs/lab01_platformer_2d_characterbody_tilemaplayer_statemachine/README.md) |
| **Lab 02** | Arena Multiplayer Autorevole con Spawner, Synchronizer e Profiling | Implementazione di un'arena 2D/3D LAN autorevole con `ENetMultiplayerPeer`, `MultiplayerSpawner`, `MultiplayerSynchronizer`, `@rpc` e profiling | [lab02_multiplayer_arena_spawner_synchronizer_profiling](./labs/lab02_multiplayer_arena_spawner_synchronizer_profiling/README.md) |

---

## Verifica e Guida PDF

- **Mock Exam (18 Scenari con Soluzioni Dettagliate):** [MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Compilata in PDF:** [GODOT_4_Study_Guide.pdf](./GODOT_4_Study_Guide.pdf)
- **Sorgente LaTeX della Guida:** [src_pdf/study_guide.tex](./src_pdf/study_guide.tex)

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01: Architettura di Godot 4 — Scene Tree, Nodes, Signals e Resources | [MD](./docs/01_architettura_scene_tree_nodes_signals.md) | [Dispensa PDF](./lezioni/01_architettura_scene_tree_nodes_signals/dispensa_01_architettura_scene_tree_nodes_signals.pdf) | [Slide PDF](./lezioni/01_architettura_scene_tree_nodes_signals/slide_01_architettura_scene_tree_nodes_signals.pdf) |
| **02** | Capitolo 02: GDScript 2.0 Tipizzato, C# (.NET 8) e Design Pattern | [MD](./docs/02_gdscript_tipizzato_csharp_pattern.md) | [Dispensa PDF](./lezioni/02_gdscript_tipizzato_csharp_pattern/dispensa_02_gdscript_tipizzato_csharp_pattern.pdf) | [Slide PDF](./lezioni/02_gdscript_tipizzato_csharp_pattern/slide_02_gdscript_tipizzato_csharp_pattern.pdf) |
| **03** | Capitolo 03: Fisica 2D/3D, CharacterBody e TileMapLayer | [MD](./docs/03_fisica_2d_3d_characterbody_tilemaplayer.md) | [Dispensa PDF](./lezioni/03_fisica_2d_3d_characterbody_tilemaplayer/dispensa_03_fisica_2d_3d_characterbody_tilemaplayer.pdf) | [Slide PDF](./lezioni/03_fisica_2d_3d_characterbody_tilemaplayer/slide_03_fisica_2d_3d_characterbody_tilemaplayer.pdf) |
| **04** | Capitolo 04: AnimationTree, UI, Godot Shading Language e Rendering | [MD](./docs/04_animationtree_state_machines_ui_shaders.md) | [Dispensa PDF](./lezioni/04_animationtree_state_machines_ui_shaders/dispensa_04_animationtree_state_machines_ui_shaders.pdf) | [Slide PDF](./lezioni/04_animationtree_state_machines_ui_shaders/slide_04_animationtree_state_machines_ui_shaders.pdf) |
| **05** | Capitolo 05: Ottimizzazione, Profiling e High-Level Multiplayer | [MD](./docs/05_ottimizzazione_profiling_multiplayer.md) | [Dispensa PDF](./lezioni/05_ottimizzazione_profiling_multiplayer/dispensa_05_ottimizzazione_profiling_multiplayer.pdf) | [Slide PDF](./lezioni/05_ottimizzazione_profiling_multiplayer/slide_05_ottimizzazione_profiling_multiplayer.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
