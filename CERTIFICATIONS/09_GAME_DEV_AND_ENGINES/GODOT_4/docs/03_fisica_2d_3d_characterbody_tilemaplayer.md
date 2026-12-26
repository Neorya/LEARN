# Capitolo 03: Fisica 2D/3D, CharacterBody e TileMapLayer

## 1. Architettura del Motore Fisico in Godot 4

Godot separa rigorosamente il loop di rendering (`_process`) dal loop fisico (`_physics_process`, di default **60 Hz** fissi) attraverso i server a basso livello `PhysicsServer2D` e `PhysicsServer3D`.
- **Fisica 3D:** Godot 4 supporta nativamente *Godot Physics 3D* e, dalla versione 4.4 (e tramite estensione in 4.2/4.3), **Jolt Physics** (lo stesso motore fisico usato in *Horizon Forbidden West* e *Death Stranding 2*), fortemente raccomandato per giochi 3D di produzione per stabilità, performance multi-thread e assenza di jitter sugli spigoli.
- **Physics Interpolation (Godot 4.3+):** Permette di simulare la fisica a 60 Hz costanti mentre il rendering gira in modo ultra-fluido a 120/144/240 Hz senza *stuttering* visivo.

---

## 2. Collision Layers vs Collision Masks (Bitmasking)

Ogni `CollisionObject2D/3D` dispone di **32 layer** gestiti come bitmask a 32 bit:
- **`collision_layer` (Dove SONO):** Indica su quale piano/categoria esiste questo oggetto affinché altri possano rilevarlo.
- **`collision_mask` (Cosa CERCO):** Indica quali layer questo oggetto scansiona per rilevare collisioni.

**Esempio pratico di matrice di collisione (Platformer / Action):**

| Entità | `collision_layer` (Sono...) | `collision_mask` (Collido con...) |
| :--- | :--- | :--- |
| **Mondo / Terreno** | `1 (World)` | *(nessuno, statico)* |
| **Giocatore** | `2 (Player)` | `1 (World)`, `3 (Enemy)`, `5 (Pickups)` |
| **Nemico** | `3 (Enemy)` | `1 (World)`, `2 (Player)` |
| **Proiettile Giocatore** | `4 (PlayerBullet)` | `1 (World)`, `3 (Enemy)` *(ignora il Player!)* |
| **Moneta (`Area2D`)** | `5 (Pickups)` | `2 (Player)` *(rileva solo il Player)* |

> **Best Practice:** Dai nomi parlanti ai layer in *Project Settings -> Layer Names -> 2D/3D Physics*. Nel codice, usa `set_collision_mask_value(layer_number, true/false)` (1-indexed) invece di manipolare bit grezzi a mano.

---

## 3. Tipologie di Corpi Fisici (`PhysicsBody` & `Area`)

| Nodo (2D / 3D) | Controllo Movimento | Uso Ideale |
| :--- | :--- | :--- |
| **`StaticBody2D/3D`** | Immobile | Muri, pavimenti, edifici, rocce. |
| **`AnimatableBody2D/3D`** | Mosso da script o `AnimationPlayer` (`sync_to_physics = true`) | Piattaforme mobili, ascensori, porte scorrevoli (trascina correttamente i `CharacterBody` sopra di sé!). |
| **`RigidBody2D/3D`** | Simulato dal motore fisico (forze, impulsi, coppia, gravità) | Casse impilabili, palle, detriti, veicoli fisici. **Mai** modificare direttamente `position` in `_physics_process`; usare `apply_impulse()` o `_integrate_forces()`. |
| **`CharacterBody2D/3D`** | Controllato via codice (`velocity` + `move_and_slide()`) | Giocatori, NPC, nemici che richiedono controllo preciso, scivolamento su pendenze e game feel reattivo. |
| **`Area2D/3D`** | Non blocca fisicamente (trigger / volume di rilevamento) | Hitbox/Hurtbox, zone d'acqua, trigger di dialoghi, sensori di aggro, modifica gravità locale. |

---

## 4. Padronanza di `CharacterBody2D` e `CharacterBody3D`

In Godot 4, `move_and_slide()` non accetta più argomenti come in Godot 3: legge direttamente le proprietà del nodo (`velocity`, `up_direction`, `floor_max_angle`, `floor_snap_length`).

### 4.1 Implementazione Professionale di un Platformer 2D (Coyote Time + Input Buffer + Jump Cut)

```gdscript
class_name PlayerController2D
extends CharacterBody2D

@export_group("Movement")
@export var max_speed: float = 280.0
@export var acceleration: float = 1800.0
@export var friction: float = 2200.0

@export_group("Jump Physics")
@export var jump_height: float = 110.0       # Pixel
@export var time_to_apex: float = 0.35       # Secondi
@export var fall_gravity_mult: float = 1.8
@export var coyote_time: float = 0.10        # 100 ms
@export var jump_buffer_time: float = 0.12   # 120 ms

var _jump_velocity: float
var _jump_gravity: float
var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0

func _ready() -> void:
    # Derivazione parametrica da altezza e tempo all'apice (Y verso il basso in 2D!)
    _jump_gravity = (2.0 * jump_height) / (time_to_apex * time_to_apex)
    _jump_velocity = -(2.0 * jump_height) / time_to_apex

func _physics_process(delta: float) -> void:
    # 1. Aggiorna Coyote Timer
    if is_on_floor():
        _coyote_timer = coyote_time
    else:
        _coyote_timer = maxf(_coyote_timer - delta, 0.0)

    # 2. Aggiorna Jump Buffer Timer
    if Input.is_action_just_pressed("jump"):
        _jump_buffer_timer = jump_buffer_time
    else:
        _jump_buffer_timer = maxf(_jump_buffer_timer - delta, 0.0)

    # 3. Esecuzione del Salto (Buffer + Coyote)
    if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0:
        velocity.y = _jump_velocity
        _jump_buffer_timer = 0.0
        _coyote_timer = 0.0

    # 4. Variable Jump Height (Jump Cut al rilascio)
    if Input.is_action_just_released("jump") and velocity.y < 0.0:
        velocity.y *= 0.45

    # 5. Gravita asimmetrica
    if not is_on_floor():
        var grav: float = _jump_gravity if velocity.y < 0.0 else _jump_gravity * fall_gravity_mult
        velocity.y = minf(velocity.y + grav * delta, 900.0)

    # 6. Movimento orizzontale con accelerazione/attrito
    var dir: float = Input.get_axis("move_left", "move_right")
    if dir != 0.0:
        velocity.x = move_toward(velocity.x, dir * max_speed, acceleration * delta)
    else:
        velocity.x = move_toward(velocity.x, 0.0, friction * delta)

    move_and_slide()
```

### 4.2 `CharacterBody3D`: Movimento Relativo alla Camera
In 3D, l'input bidimensionale `(x, y)` va trasformato nello spazio orientato del personaggio o della camera (`transform.basis`):

```gdscript
var input_dir: Vector2 = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
var direction: Vector3 = (camera_pivot.global_basis * Vector3(input_dir.x, 0.0, input_dir.y))
direction.y = 0.0
direction = direction.normalized()
```

---

## 5. `TileMapLayer` (Architettura Moderna Godot 4.3+)

A partire da **Godot 4.3**, il vecchio nodo monolitico `TileMap` (che gestiva più layer interni con indici numerici) è stato **deprecato** in favore del nodo dedicato **`TileMapLayer`**.

### 5.1 Vantaggi di `TileMapLayer`
- Ogni layer (Sfondo, Terreno Solido, Decorazioni, Primo Piano) è un **vero nodo indipendente** nel Scene Tree.
- Supporto nativo per `Y-Sort`, `Z-Index`, shader e `CanvasModulate` individuali per singolo layer.
- Interoperabilità pulita con `NavigationRegion2D` e `LightOccluder2D`.
- Condivisione dello stesso `TileSet` (`.tres`) tra più nodi `TileMapLayer`.

### 5.2 Funzionalità Avanzate di `TileSet` + `TileMapLayer`
1. **Physics Layers:** Disegna forme di collisione e piattaforme *one-way* direttamente sui tile nel `TileSet`.
2. **Terrains (Autotiling):** Configura bitmask di connessione (3x3 minimal o 2x2) per dipingere muri e terreni con bordi e angoli calcolati automaticamente.
3. **Custom Data Layers:** Associa metadati tipizzati a ciascun tile (es. `surface_type: String = "ice"`, `damage_per_sec: int = 10`, `footstep_sfx: String = "grass"`).

```gdscript
# Lettura di un Custom Data Layer sotto i piedi del giocatore
func get_tile_surface(tilemap: TileMapLayer, world_pos: Vector2) -> String:
    var cell: Vector2i = tilemap.local_to_map(tilemap.to_local(world_pos))
    var tile_data: TileData = tilemap.get_cell_tile_data(cell)
    if tile_data == null:
        return "default"
    return tile_data.get_custom_data("surface_type") as String
```

---

## 6. RayCast, ShapeCast e NavigationServer

- **`RayCast2D/3D`:** Lancia un raggio matematico infinitamente sottile (ottimo per *line of sight* AI, rilevamento sporgenze, armi *hitscan*). Per query one-shot da codice senza aggiungere nodi, usa `get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(from, to))`.
- **`ShapeCast2D/3D`:** Esegue lo *sweep* di una forma geometrica (cerchio, capsula, box) lungo un vettore (ideale per verificare se un personaggio può alzarsi da accovacciato o per *melee sweep* volumetrici).
- **`NavigationRegion2D/3D` + `NavigationAgent2D/3D`:** Gestisce pathfinding su NavMesh con *Avoidance* (RVO2) integrata per evitare che 30 nemici si impilino nello stesso punto.

---

## 7. Anti-Pattern Comuni nella Fisica e Mappe Godot 4

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **Scalare un `CollisionShape2D/3D`** | Modificare `scale` su un `CollisionShape` o un `PhysicsBody` rompe il solver fisico (jitter e compenetrazione). | Lasciare sempre `scale = (1, 1)` sui nodi fisici e modificare invece `shape.size` o `shape.radius`. |
| **Usare `move_and_slide()` in `_process`** | Fisica legata agli FPS: comportamento diverso tra monitor 60 Hz e 144 Hz, tunneling. | Chiamare sempre fisica e `move_and_slide()` esclusivamente dentro `_physics_process(delta)`. |
| **Teletrasportare un `RigidBody` con `position = ...`** | Combatte contro il solver fisico causando esplosioni di velocità o collisioni mancate. | Usare forze/impulsi, oppure sovrascrivere `_integrate_forces(state: PhysicsDirectBodyState3D)`. |
| **Usare il vecchio `TileMap` su progetti Godot 4.3+** | Nodo deprecato con API macchinosa basata su `layer_id` interi. | Migrare a nodi **`TileMapLayer`** dedicati che condividono un unico `TileSet`. |

---

## 8. Checklist di Revisione del Capitolo
- [ ] Qual è la differenza tra `collision_layer` e `collision_mask`?
- [ ] Perché non si deve mai modificare la proprietà `scale` di un `CollisionShape2D/3D`?
- [ ] Quali vantaggi introduce `TileMapLayer` (Godot 4.3+) rispetto al deprecato `TileMap`?
- [ ] Come si leggono i *Custom Data Layers* di un tile sotto il personaggio in GDScript?
