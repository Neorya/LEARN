# Capitolo 04: AnimationTree, UI, Godot Shading Language e Rendering

## 1. Sistema di Animazione: `AnimationPlayer` e `AnimationTree`

### 1.1 `AnimationPlayer`
In Godot, `AnimationPlayer` è uno strumento universale: può animare **qualsiasi proprietà di qualsiasi nodo** nella scena (frame di uno `Sprite2D`, posizione di ossa 3D, `modulate`, parametri di uno Shader, abilitazione di una `CollisionShape2D` di una hitbox) e persino invocare funzioni esatte al frame desiderato tramite **Call Method Track** (es. `play_footstep_sfx()`, `spawn_projectile()`).

### 1.2 `AnimationTree` e State Machine Grafica
Quando un personaggio possiede decine di animazioni con transizioni condizionali e blending direzionale (es. corsa in 8 direzioni + attacco della parte superiore del corpo), gestirle solo con `AnimationPlayer.play()` diventa caotico. **`AnimationTree`** risolve il problema separando i *dati delle animazioni* (`AnimationPlayer`) dalla *logica di transizione e miscelazione*:

```mermaid
flowchart LR
    Start((Start)) --> Idle["Idle / Move\n(BlendSpace2D)"]
    Idle -->|"is_jumping"| Jump["Jump"]
    Jump -->|"velocity.y > 0"| Fall["Fall"]
    Fall -->|"is_on_floor"| Land["Land (At End)"]
    Land --> Idle
    Idle -->|"attack_trigger"| Attack["Attack (OneShot / State)"]
    Attack --> Idle
```

- **`AnimationNodeStateMachine`:** Grafo visuale di stati con transizioni *Immediate*, *Sync* o *At End* e *Advance Expressions* (espressioni GDScript valutate automaticamente sullo script target!).
- **`AnimationNodeBlendSpace2D`:** Miscela fluidamente animazioni lungo un vettore `Vector2` (es. `(input_x, input_y)` per camminata/corsa in 4 o 8 direzioni in un RPG top-down o 3D).
- **`AnimationNodeBlendTree` + `OneShot`:** Permette di sovrapporre un'animazione parziale (es. ricarica arma sulla parte superiore del corpo con *Bone Mask*) sopra l'animazione di corsa delle gambe.

```gdscript
# Controllo pulito di AnimationTree da codice tipizzato
@onready var anim_tree: AnimationTree = %AnimationTree
@onready var playback: AnimationNodeStateMachinePlayback = anim_tree["parameters/playback"]

func update_animation(move_dir: Vector2, is_attacking: bool) -> void:
    if move_dir != Vector2.ZERO:
        anim_tree.set("parameters/IdleMove/blend_position", move_dir.normalized())
    if is_attacking:
        playback.travel("Attack")
```

---

## 2. Architettura UI (`Control`, Anchors, Containers e `Theme`)

L'interfaccia di Godot (usata persino per costruire l'Editor stesso di Godot!) si basa sui nodi **`Control`** (verdi):
- **Anchors & Offsets:** Definiscono la posizione relativa ai bordi del contenitore padre (es. `Full Rect`, `Top Wide`, `Center`) garantendo un layout responsive su qualsiasi aspect ratio (16:9, 21:9, 4:3, mobile).
- **Container Nodes:** Posizionano e ridimensionano automaticamente i propri figli senza coordinate manuali:
  - `VBoxContainer` / `HBoxContainer`: impilamento verticale/orizzontale.
  - `GridContainer`: griglie di inventario.
  - `MarginContainer`: margini interni puliti.
  - `PanelContainer`: sfondo adattivo al contenuto.
- **`CanvasLayer`:** Isola l'HUD dalla `Camera2D` del mondo di gioco (così la barra vita resta fissa sullo schermo anche quando la camera fa zoom o screen shake).
- **`Theme` Resource:** Centralizza font, colori e `StyleBoxFlat` su tutta l'UI come un foglio CSS.
- **Gestione Input UI:** Usa `mouse_filter` (`Stop`, `Pass`, `Ignore`) sui `Control` per evitare che un pannello trasparente invisibile blocchi i click sul mondo di gioco!

---

## 3. Godot Shading Language (2D e 3D)

Godot utilizza un linguaggio di shading dedicato, **ispirato a GLSL ES 3.0**, ma enormemente semplificato: il motore gestisce automaticamente matrici di proiezione, ombre, illuminazione PBR e compilazione multi-backend (Vulkan, Direct3D 12, Metal, OpenGL).

### 3.1 Tipi di Shader e Funzioni Principali
Ogni shader inizia con `shader_type`:
- `canvas_item`: per nodi 2D (`Sprite2D`, `TextureRect`, `TileMapLayer`, `Control`).
- `spatial`: per mesh 3D (`MeshInstance3D`).
- `particles`: per particelle GPU (`GPUParticles2D/3D`).
- `sky` / `fog`: per cieli procedurali e nebbia volumetrica.

Le tre entry point principali sono:
1. **`vertex()`:** Eseguito per ogni vertice (deformazioni geometriche, vento sull'erba, onde dell'acqua, billboarding).
2. **`fragment()`:** Eseguito per ogni pixel (colore `COLOR` in 2D; `ALBEDO`, `ROUGHNESS`, `METALLIC`, `EMISSION`, `NORMAL_MAP` in 3D).
3. **`light()`:** Opzionale, per modelli di illuminazione custom (es. *Cel Shading / Toon Shading*).

### 3.2 Esempio 2D (`canvas_item`): Hit Flash + Dissolve Procedurale

```glsl
shader_type canvas_item;

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;
uniform sampler2D noise_tex;
uniform float dissolve_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 burn_edge_color : source_color = vec4(1.0, 0.4, 0.0, 1.0);

void fragment() {
    vec4 tex_color = texture(TEXTURE, UV);
    float noise_val = texture(noise_tex, UV).r;

    // Effetto Dissolve con bordo infuocato
    if (noise_val < dissolve_amount) {
        discard;
    }
    vec3 final_rgb = tex_color.rgb;
    if (noise_val < dissolve_amount + 0.05 && dissolve_amount > 0.0) {
        final_rgb = burn_edge_color.rgb;
    }

    // Effetto Hit Flash
    final_rgb = mix(final_rgb, flash_color.rgb, flash_amount);
    COLOR = vec4(final_rgb, tex_color.a);
}
```

### 3.3 Esempio 3D (`spatial`): Onde sull'Acqua e Effetto Fresnel

```glsl
shader_type spatial;
render_mode specular_schlick_ggx;

uniform vec3 shallow_color : source_color = vec3(0.05, 0.45, 0.65);
uniform vec3 deep_color : source_color = vec3(0.01, 0.12, 0.25);
uniform float wave_speed = 1.8;
uniform float wave_height = 0.15;

void vertex() {
    VERTEX.y += sin(VERTEX.x * 2.0 + TIME * wave_speed) * wave_height;
    VERTEX.y += cos(VERTEX.z * 1.5 + TIME * wave_speed * 0.8) * wave_height;
}

void fragment() {
    // Fresnel: bordi piu luminosi ad angoli radenti
    float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
    ALBEDO = mix(deep_color, shallow_color, fresnel);
    ROUGHNESS = 0.15;
    METALLIC = 0.1;
}
```

> **Nota critica sui `ShaderMaterial`:** Proprio come le `Resource`, uno `ShaderMaterial` è condiviso tra tutte le istanze della stessa scena! Se cambi `flash_amount` su un nemico e tutti gli altri nemici lampeggiano insieme, attiva **`Resource -> Local to Scene`** sul `ShaderMaterial` oppure usa **`instance uniform`** (molto più efficiente perché non spezza il batching!).

---

## 4. Rendering Pipeline 2D/3D in Godot 4

Godot 4 offre **tre renderer** selezionabili per progetto:

| Renderer | API Grafica | Caratteristiche & Target |
| :--- | :--- | :--- |
| **Forward+** | Vulkan / D3D12 / Metal | Massima qualità 3D: SDFGI, VoxelGI, Volumetric Fog, Decal, SSR, Compute Shaders. Target: **PC Desktop & Console**. |
| **Mobile** | Vulkan / D3D12 / Metal (ottimizzato) | Single-pass forward senza effetti pesanti (niente SDFGI). Target: **Android, iOS, VR Standalone (Quest), Laptop integrati**. |
| **Compatibility** | OpenGL ES 3.0 / WebGL 2 | Massima compatibilità hardware datato e **Export Web (HTML5)**. |

### Global Illumination & Post-Processing (`WorldEnvironment`)
- **`LightmapGI`:** Illuminazione indiretta *pre-calcolata* (baked) ad altissima qualità e costo runtime quasi zero (ideale per ambienti statici).
- **`SDFGI` (Signed Distance Field GI):** Illuminazione globale dinamica in tempo reale per mondi aperti con ciclo giorno/notte (solo Forward+).
- **`WorldEnvironment`:** Controlla Tonemapping (**ACES** o **AgX** per colori cinematografici senza clipping), Glow/Bloom, SSAO/SSIL e Color Grading (LUT).

---

## 5. Anti-Pattern Comuni in Animazione, UI e Shader

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **Posizionare UI con Coordinate Fisse** | Mettere pulsanti a `(x=1500, y=900)` rompe completamente il layout su monitor 720p o ultrawide. | Usare sempre **Anchors** e **Container** (`VBox`, `HBox`, `MarginContainer`). |
| **Cambiare `uniform` su Materiale Condiviso** | Colpire un nemico fa lampeggiare tutti i nemici dello stesso tipo. | Usare **`instance uniform`** nello shader (zero duplicazione di materiale) o `local_to_scene = true`. |
| **Branching Pesante (`if/else`) nel `fragment()`** | Salti condizionali divergenti rallentano i warp/wavefront della GPU su hardware mobile. | Usare funzioni branchless come `step()`, `smoothstep()` e `mix()`. |
| **Animare `position` su un `CharacterBody2D` con `AnimationPlayer`** | Sovrascrive la fisica e fa attraversare i muri al personaggio. | Animare solo il nodo visivo figlio (`Sprite2D` / `MeshInstance3D`), mai la radice fisica! |

---

## 6. Checklist di Revisione del Capitolo
- [ ] Qual è la differenza di ruolo tra `AnimationPlayer` e `AnimationTree`?
- [ ] Perché è meglio usare `instance uniform` rispetto a duplicare uno `ShaderMaterial` per ogni nemico?
- [ ] Quale renderer di Godot 4 va scelto per un gioco destinato al Web (HTML5) e quale per un titolo 3D desktop con SDFGI?
- [ ] A cosa serve `CanvasLayer` nella gestione dell'HUD?
