# Capitolo 01: Architettura di Godot 4 — Scene Tree, Nodes, Signals e Resources

## 1. La Filosofia Architetturale di Godot: Tutto è una Scena

A differenza di engine basati su *Entity-Component* (Unity `GameObject + MonoBehaviour`) o *Actor-Component* (Unreal `AActor + UActorComponent`), Godot adotta un paradigma unico basato su **Albero di Nodi (Scene Tree)** e **Scene Componibili**.

- **Node (Nodo):** L'unità atomica di funzionalità (un `Sprite2D` disegna una texture, un `AudioStreamPlayer` riproduce un suono, un `Timer` conta il tempo). Ogni nodo ha un nome, proprietà modificabili, callback di ciclo di vita e può avere nodi figli.
- **Scene (Scena — `.tscn`):** Un sotto-albero di nodi salvato su disco con una radice (*root node*). Una scena può rappresentare un intero livello, un personaggio, una singola pallottola o persino un componente riutilizzabile come `HealthComponent.tscn`.
- **Istanziazione Annidata:** Una scena può contenere istanze di altre scene. Questo favorisce la **Composizione rispetto all'Ereditarietà**: anziché creare gerarchie profonde (`Entity -> Character -> Enemy -> FlyingEnemy -> BossFlyingEnemy`), si assemblano componenti piccoli e indipendenti (`HealthComponent`, `HitboxComponent`, `VelocityComponent`).

---

## 2. Il Scene Tree e il Ciclo di Vita dei Nodi

A runtime, tutti i nodi attivi vivono dentro il **`SceneTree`**, sotto un nodo radice implicito chiamato `root` (`Window`).

```mermaid
flowchart TD
    Root["/root (Window)"]
    Root --> AL["EventBus (Autoload Singleton)"]
    Root --> Main["MainLevel (Node2D)"]
    Main --> Tile["TileMapLayer"]
    Main --> Player["Player (CharacterBody2D)"]
    Player --> Sprite["Sprite2D"]
    Player --> Col["CollisionShape2D"]
    Player --> Health["HealthComponent (Node)"]
    Main --> UI["CanvasLayer / HUD"]

    Health -.->|"Signal: health_changed / died"| Player
    Player -.->|"Signal: player_damaged"| AL
    AL -.->|"Ascolta segnale"| UI
```

### 2.1 Ordine Esatto delle Callback di Lifecycle

Comprendere l'ordine di esecuzione evita il 90% dei bug di inizializzazione (`null instance`):

1. **`_init()`**: Costruttore dell'oggetto in memoria (prima ancora che il nodo entri nel Scene Tree; i figli **non** esistono ancora!).
2. **`_enter_tree()`**: Chiamato **dall'alto verso il basso** (Padre -> Figli) quando il nodo viene aggiunto all'albero.
3. **`_ready()`**: Chiamato **dal basso verso l'alto** (prima tutti i Figli, poi il Padre!). Garantisce che quando `_ready()` del padre viene eseguito, tutti i suoi figli siano già pronti e inizializzati.
4. **`_process(delta: float)`**: Chiamato ad ogni **frame di rendering** (frequenza variabile, es. 60/144 FPS). Ideale per UI, animazioni visive, input non fisici.
5. **`_physics_process(delta: float)`**: Chiamato a **timestep fisso** (default `60 Hz`, `delta = 1/60s`). Obbligatorio per fisica, `move_and_slide()`, raycast e logica deterministica.
6. **`_exit_tree()`**: Chiamato **dal basso verso l'alto** quando il nodo lascia l'albero.
7. **`queue_free()`**: Pianifica la distruzione sicura del nodo **alla fine del frame corrente**, evitando crash da puntatori pendenti durante l'esecuzione della fisica o dei segnali. *(Non usare `free()` direttamente sui nodi attivi nel tree!)*

---

## 3. Signals e Observer Pattern ("Call Down, Signal Up")

Il principio architetturale numero uno di Godot è **"Call Down, Signal Up"**:
- **Call Down (Chiama verso il basso):** Un nodo padre può chiamare metodi direttamente sui propri figli (`$AnimationPlayer.play("run")`, `%HealthComponent.take_damage(10)`), perché il padre *possiede* i figli e ne conosce la struttura.
- **Signal Up (Segnala verso l'alto):** Un nodo figlio **non deve mai** fare riferimento diretto al padre (`get_parent().get_parent().update_hud()` — accoppiamento fragile!). Deve invece **emettere un `signal`** a cui il padre (o un altro nodo) si iscrive.

### 3.1 Sintassi Moderna dei Signals in Godot 4 (First-Class Objects)

In Godot 4, i segnali sono oggetti di prima classe (niente più stringhe fragili come in Godot 3!):

```gdscript
# HealthComponent.gd
class_name HealthComponent
extends Node

signal health_changed(current_hp: int, max_hp: int)
signal died

@export var max_hp: int = 100
var current_hp: int

func _ready() -> void:
    current_hp = max_hp

func take_damage(amount: int) -> void:
    if amount <= 0 or current_hp <= 0:
        return
    current_hp = maxi(current_hp - amount, 0)
    health_changed.emit(current_hp, max_hp)
    if current_hp == 0:
        died.emit()
```

```gdscript
# Player.gd (Padre che si connette al figlio)
extends CharacterBody2D

@onready var health: HealthComponent = %HealthComponent

func _ready() -> void:
    health.health_changed.connect(_on_health_changed)
    health.died.connect(_on_died)

func _on_health_changed(current: int, maximum: int) -> void:
    EventBus.player_health_updated.emit(current, maximum)

func _on_died() -> void:
    queue_free()
```

### 3.2 Event Bus Pattern (Autoload Singleton)
Quando due nodi lontani nel Scene Tree devono comunicare (es. `Player` nel mondo di gioco e `HealthBar` dentro `CanvasLayer/HUD`), si usa un **Event Bus** registrato in *Project Settings -> Globals -> Autoload*:

```gdscript
# event_bus.gd (Autoload: EventBus)
extends Node

signal player_health_updated(current_hp: int, max_hp: int)
signal score_added(points: int)
signal boss_defeated(boss_id: StringName)
```

> **Attenzione:** Non trasformare l'Event Bus in una discarica globale per ogni evento locale. Usalo solo per eventi di dominio cross-sistema (HUD, AudioManager, Achievement, SaveSystem). Per comunicazioni padre-figlio, usa sempre segnali locali diretti.

---

## 4. Riferimenti ai Nodi: `@onready`, `@export` e `%UniqueName`

| Tecnica | Sintassi | Pro & Contro | Quando Usarla |
| :--- | :--- | :--- | :--- |
| **Scene Unique Name** | `%HealthComponent` | Sopravvive se il nodo viene spostato nella gerarchia interna della stessa scena. | **Raccomandato** per nodi interni alla scena corrente. |
| **Exported Node Ref** | `@export var weapon: Weapon` | Esplicito nell'Inspector, zero dipendenza dal nome del nodo, ottimo per Dependency Injection. | **Raccomandato** per collegare componenti o fratelli tra loro. |
| **Shorthand `$Path`** | `$Pivot/Sprite2D` | Si rompe appena riorganizzi la gerarchia dei nodi figli. | Solo per figli diretti stabili o prototipi rapidi. |
| **`get_node("../...")`** | `get_parent().get_parent()` | Accoppiamento estremo; la scena non è più testabile in isolamento (F6). | **Anti-pattern: evitare!** |

---

## 5. Custom `Resource` (`.tres` / `.res`): Dati e Flyweight Pattern

Una **`Resource`** è un contenitore di dati serializzabile (come gli *ScriptableObject* di Unity o i *DataAsset* di Unreal) che **non vive nel Scene Tree** ed è condiviso automaticamente in memoria (**Flyweight Pattern**): se 100 nemici usano `goblin_stats.tres`, i dati esistono in RAM una sola volta!

```gdscript
# weapon_data.gd
class_name WeaponData
extends Resource

@export var display_name: String = "Spada"
@export var damage: int = 25
@export var attack_speed: float = 1.2
@export var icon: Texture2D
@export_multiline var description: String = ""
```

**Vantaggi chiave delle Custom Resources:**
1. I Game Designer possono creare e modificare `sword.tres`, `axe.tres`, `bow.tres` direttamente nell'Inspector senza toccare codice.
2. Separazione netta tra **dati statici** (`Resource`) e **stato runtime** (`Node`).
3. **Attenzione alla mutabilità condivisa:** Se modifichi una proprietà di una `Resource` a runtime (es. durabilità di un'arma), la modifica si riflette su *tutte* le istanze che la condividono, a meno di attivare `resource_local_to_scene = true` o chiamare `.duplicate()`.

---

## 6. Anti-Pattern Comuni nell'Architettura Godot

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **God Node (Player.gd da 2000 righe)** | Uno script monolitico che gestisce movimento, combattimento, inventario, audio, salvataggio e UI. | Decomporre in scene/nodi componenti (`HealthComponent`, `StateMachine`, `WeaponHolder`). |
| **`get_parent()` a catena** | I figli manipolano lo stato del padre risalendo l'albero; la scena crasha se lanciata da sola (F6). | Applicare **Call Down, Signal Up** e iniettare dipendenze tramite `@export`. |
| **Abuso di Autoload (God Singletons)** | Mettere logica di livello o stato temporaneo negli Autoload, rendendo difficile il reset tra partite. | Limitare gli Autoload a veri servizi trasversali (EventBus, AudioManager, SceneLoader) con metodo `reset()`. |
| **Modifica di Resource Condivise a Runtime** | Decrementare `stats.hp` dentro una `Resource` condivisa fa morire tutti i nemici dello stesso tipo contemporaneamente! | Copiare i valori mutabili in variabili locali del nodo in `_ready()`, oppure usare `.duplicate()`. |

---

## 7. Checklist di Revisione del Capitolo
- [ ] In quale ordine vengono chiamati `_enter_tree()` e `_ready()` tra un nodo Padre e i suoi Figli?
- [ ] Perché in Godot si usa `queue_free()` invece di `free()` sui nodi attivi?
- [ ] Cosa significa *"Call Down, Signal Up"* e quando ha senso introdurre un Event Bus Autoload?
- [ ] Qual è la differenza architetturale tra un `Node` e una `Resource` e qual è il rischio della mutazione a runtime di una `Resource`?
