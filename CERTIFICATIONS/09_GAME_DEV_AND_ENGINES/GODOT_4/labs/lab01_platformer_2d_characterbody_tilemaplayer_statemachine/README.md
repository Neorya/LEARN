# Lab 01: Platformer 2D con CharacterBody2D, State Machine, TileMapLayer e Shader

## Obiettivo del Laboratorio
In questo laboratorio pratico (*Learn by Doing*) costruirai da zero in **Godot 4.3+** un prototipo di **Platformer 2D** con architettura professionale:
1. Un livello costruito con il moderno **`TileMapLayer`** (collisioni + Custom Data Layer per superfici speciali);
2. Un `Player` basato su **`CharacterBody2D`** con fisica parametrica del salto, **Coyote Time**, **Input Buffering** e **Jump Cut**;
3. Una **State Machine a Nodi** (`Idle`, `Run`, `Jump`, `Fall`) con `AnimationTree`;
4. Uno **Shader 2D (`canvas_item`)** di *Hit Flash* con `instance uniform` per il feedback visivo.

## Prerequisiti
- Godot 4.3 o 4.4 installato (Standard o .NET).
- Un nuovo progetto vuoto con renderer **Compatibility** o **Forward+** (2D).

---

## Fase 1: Configurazione Progetto, Input Map e Physics Layers

1. Crea un nuovo progetto Godot 4 chiamato `Lab01_Platformer2D`.
2. Apri **Project -> Project Settings -> Input Map** e crea le seguenti azioni:
   - `move_left` (`A`, Freccia Sinistra)
   - `move_right` (`D`, Freccia Destra)
   - `jump` (`Space`, `W`, Freccia Su)
   - `debug_hit` (`H` — per testare lo shader di danno)
3. Apri **Project Settings -> Layer Names -> 2D Physics** e nomina:
   - Layer 1: `World`
   - Layer 2: `Player`
   - Layer 3: `Hazards`
4. Apri **Project Settings -> Debug -> GDScript** e imposta `Untyped Declaration = Warn` (per abituarti alla tipizzazione statica).

---

## Fase 2: Costruzione del Livello con `TileMapLayer`

1. Crea una nuova scena con radice `Node2D` chiamata `Level01` e salvala in `res://levels/level_01.tscn`.
2. Aggiungi un nodo figlio **`TileMapLayer`** chiamato `TerrainLayer` (NON il vecchio `TileMap` deprecato!).
3. Nell'Inspector di `TerrainLayer`, crea un nuovo **`TileSet`** (`Tile Size = 32x32`):
   - Aggiungi un **Physics Layer** (`Collision Layer = 1 [World]`, `Collision Mask = 0`).
   - Aggiungi un **Custom Data Layer** chiamato `surface_type` di tipo `String`.
   - Nel pannello *TileSet* in basso, carica una texture griglia o usa `icon.svg` ridimensionata (o un semplice atlas 64x32 con due quadrati colorati: uno grigio per roccia e uno azzurro per ghiaccio).
   - Disegna il poligono di collisione sui due tile e imposta `surface_type = "rock"` sul primo e `surface_type = "ice"` sul secondo.
4. Dipingi una piattaforma di partenza, un salto di 4 tile, una piattaforma di ghiaccio e una sporgenza più alta.

---

## Fase 3: Scena `Player` con `CharacterBody2D` e State Machine a Nodi

1. Crea una nuova scena con radice **`CharacterBody2D`** chiamata `Player` (`res://entities/player.tscn`):
   - Imposta `Collision Layer = 2 (Player)`, `Collision Mask = 1 (World)`.
2. Aggiungi i seguenti nodi figli:
   - `Sprite2D` (assegna `icon.svg` con `scale = Vector2(0.4, 0.4)` — *nota: lo scale va sullo Sprite, MAI sul `CollisionShape2D`!*).
   - `CollisionShape2D` con un `RectangleShape2D` di `size = Vector2(40, 48)`.
   - `Camera2D` con `Position Smoothing = Enabled` (`Speed = 8.0`).
   - `Node` chiamato `StateMachine` con 4 figli `Node`: `Idle`, `Run`, `Jump`, `Fall`.
3. Crea gli script base `res://scripts/state.gd` e `res://scripts/state_machine.gd` seguendo il pattern del **Capitolo 02** (con segnali tipizzati `transitioned(state: State, new_state_name: StringName)`).
4. Attacca uno script `res://entities/player.gd` alla radice `Player` che espone:
   - Parametri di salto parametrici (`jump_height = 128.0`, `time_to_apex = 0.35`, `fall_gravity_mult = 1.8`).
   - Timer di `coyote_timer` (`0.10 s`) e `jump_buffer_timer` (`0.12 s`).
   - Un metodo helper `apply_horizontal_movement(delta: float, surface: String)` che riduce l'attrito dell'80% quando `surface == "ice"` (letto dal `TileMapLayer` sotto i piedi!).

### Verifica Step 3
Istanzia `player.tscn` dentro `level_01.tscn` e premi **F5**:
- Prova a correre oltre il bordo di una piattaforma e premere `Space` un istante dopo: il **Coyote Time** ti permette di saltare!
- Premi `Space` un istante prima di toccare terra: il **Jump Buffer** esegue un bunny-hop istantaneo!
- Rilascia subito `Space`: il **Jump Cut** produce un salto basso e controllato!
- Cammina sui tile azzurri (`surface_type == "ice"`): verifica che il personaggio scivoli con attrito ridotto.

---

## Fase 4: `AnimationPlayer` + `AnimationTree`

1. Aggiungi al `Player` un `AnimationPlayer` e crea 4 brevi animazioni su `Sprite2D:scale` (Squash & Stretch procedurale!):
   - `idle`: leggera respirazione `(0.40, 0.40)` <-> `(0.42, 0.38)` in loop.
   - `run`: inclinazione leggera `Sprite2D:rotation` alternata.
   - `jump`: stretch verticale `(0.32, 0.48)` -> `(0.40, 0.40)`.
   - `fall`: leggermente allungato `(0.36, 0.44)`.
2. Aggiungi un `AnimationTree` (`Anim Player = ../AnimationPlayer`, `Tree Root = AnimationNodeStateMachine`, `Active = true`).
3. Collega gli stati `idle`, `run`, `jump`, `fall` nel grafo dell'`AnimationTree` e invoca `playback.travel("...")` dentro il metodo `enter()` di ciascuno stato della tua `StateMachine` a nodi.

---

## Fase 5: Shader 2D di Hit Flash con `instance uniform`

1. Seleziona `Sprite2D` nel `Player` -> `Material -> New ShaderMaterial` -> `New Shader` (`res://shaders/hit_flash.gdshader`):

```glsl
shader_type canvas_item;

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
instance uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;

void fragment() {
    vec4 tex = texture(TEXTURE, UV);
    vec3 rgb = mix(tex.rgb, flash_color.rgb, flash_amount);
    COLOR = vec4(rgb, tex.a);
}
```

2. In `player.gd`, gestisci il tasto `debug_hit` usando un `Tween` che anima il parametro di istanza:

```gdscript
func trigger_hit_flash() -> void:
    var sprite: Sprite2D = $Sprite2D
    sprite.set_instance_shader_parameter("flash_amount", 1.0)
    var tween: Tween = create_tween()
    tween.tween_method(
        func(v: float) -> void: sprite.set_instance_shader_parameter("flash_amount", v),
        1.0, 0.0, 0.2
    )
```

---

## Criteri di Completamento
- [ ] Il livello usa `TileMapLayer` (non `TileMap`) e modifica la fisica del giocatore leggendo il Custom Data Layer `"ice"`.
- [ ] Il codice GDScript non genera warning di tipizzazione statica.
- [ ] Coyote Time, Input Buffer, Variable Jump Height e State Machine a nodi funzionano in modo fluido.
- [ ] Premendo `H` lo sprite lampeggia tramite `instance uniform` senza duplicare il `ShaderMaterial`.
