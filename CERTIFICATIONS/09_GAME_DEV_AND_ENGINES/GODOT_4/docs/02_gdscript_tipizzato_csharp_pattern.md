# Capitolo 02: GDScript 2.0 Tipizzato, C# (.NET 8) e Design Pattern

## 1. GDScript 2.0: Tipizzazione Statica e Prestazioni

In Godot 4, **GDScript 2.0** è stato completamente riscritto. Sebbene resti opzionalmente dinamico, abilitare la **tipizzazione statica stretta** offre tre enormi benefici:
1. **Prestazioni della VM (20%–50%+ più veloce):** Quando il compilatore conosce i tipi a compile-time, genera istruzioni bytecode specializzate (es. somma diretta tra `int`/`float` senza *Variant lookup* dinamico).
2. **Errori catturati nell'Editor:** Rileva typo di proprietà, firme errate e mismatch di tipo prima ancora di lanciare il gioco.
3. **Autocompletamento perfetto** e documentazione integrata con `##` (doc-comments).

> **Best Practice di Progetto:** Attiva *Project Settings -> Debug -> GDScript -> Untyped Declaration = Error (o Warn)* per forzare la tipizzazione statica su tutto il team.

### 1.1 Sintassi Tipizzata Completa in GDScript 2.0

```gdscript
class_name InventoryManager
extends Node

enum ItemRarity { COMMON, RARE, EPIC, LEGENDARY }

@export var max_slots: int = 20
@export var starting_items: Array[ItemData] = []  # Array tipizzato!

var _items: Dictionary = {}  # Godot 4.4 supporta anche Dictionary[StringName, int]
var _gold: int = 0:
    set(value):
        _gold = maxi(0, value)
        gold_changed.emit(_gold)
    get:
        return _gold

signal gold_changed(new_amount: int)

func add_item(item: ItemData, quantity: int = 1) -> bool:
    if item == null or quantity <= 0:
        return false
    var current: int = _items.get(item.id, 0)
    _items[item.id] = current + quantity
    return true
```

### 1.2 `Callable`, Lambda e `await` (Coroutines)
In Godot 4, le funzioni sono oggetti `Callable` di prima classe, con supporto a lambda anonime e `await` su segnali o coroutine:

```gdscript
# Lambda + Callable + Tween
func flash_and_destroy(sprite: Sprite2D) -> void:
    var tween: Tween = create_tween()
    tween.tween_property(sprite, "modulate:a", 0.0, 0.35)
    await tween.finished  # Sospende la funzione senza bloccare il thread!
    queue_free()

# Filtraggio funzionale con lambda tipizzata
func get_rare_items(list: Array[ItemData]) -> Array[ItemData]:
    return list.filter(func(i: ItemData) -> bool: return i.rarity == ItemRarity.RARE)
```

### 1.3 `@tool` Scripts (Esecuzione nell'Editor)
Aggiungendo `@tool` in cima a uno script, il codice gira **direttamente nella viewport dell'Editor** (ideale per preview di piattaforme mobili, shader preview, strumenti di level design).
**Regola fondamentale:** Proteggi sempre la logica di gameplay con `if Engine.is_editor_hint(): return` affinché i nemici non camminino via mentre editi il livello!

---

## 2. C# (.NET 8) in Godot 4 e Interoperabilità

Godot 4 (.NET Edition) integra nativamente **.NET 8 / C# 12**.

| Criterio | GDScript 2.0 Tipizzato | C# (.NET 8) |
| :--- | :--- | :--- |
| **Velocità CPU pura (calcolo intenso)** | Buona per logica di gioco, più lenta in loop da 100k iterazioni | **Molto elevata** (JIT compilato, `Span<T>`, `struct`, SIMD) |
| **Iterazione & Integrazione Editor** | Immediata, zero build step, hot-reload fluido | Richiede compilazione MSBuild (1–4s), IDE esterno (Rider/VS Code) |
| **Ecosistema Librerie** | Limitato a plugin Godot/GDExtension | Intero ecosistema NuGet (LINQ, JSON, networking, AI) |
| **Garbage Collection** | Reference counting deterministico (zero GC spikes) | Generational GC (richiede attenzione a non allocare in `_Process`) |
| **Export Web (HTML5)** | Supporto completo | Supporto ancora sperimentale/limitato in Godot 4 |

### 2.1 Esempio Equivalente in C# (Godot 4)

```csharp
using Godot;

[GlobalClass]
public partial class HealthComponent : Node
{
    [Signal]
    public delegate void HealthChangedEventHandler(int currentHp, int maxHp);

    [Signal]
    public delegate void DiedEventHandler();

    [Export]
    public int MaxHp { get; set; } = 100;

    public int CurrentHp { get; private set; }

    public override void _Ready()
    {
        CurrentHp = MaxHp;
    }

    public void TakeDamage(int amount)
    {
        if (amount <= 0 || CurrentHp <= 0) return;
        CurrentHp = Mathf.Max(CurrentHp - amount, 0);
        EmitSignal(SignalName.HealthChanged, CurrentHp, MaxHp);
        if (CurrentHp == 0)
            EmitSignal(SignalName.Died);
    }
}
```

### 2.2 Strategia Ibrida (GDScript + C#)
Godot permette di mescolare GDScript e C# nello stesso progetto: usa **GDScript** per UI, dialoghi, cutscenes e glue code rapido, e **C#** (o **GDExtension C++**) per sistemi CPU-bound come generazione procedurale voxel, pathfinding custom su migliaia di unità o simulazioni economiche pesanti.

---

## 3. Design Pattern Fondamentali in Godot 4

### 3.1 Node-Based Finite State Machine (FSM)
Anziché un enorme blocco `match state:` da 500 righe dentro `Player.gd`, in Godot la best practice è rappresentare ogni stato come un **Nodo figlio** di un `StateMachine` node.

```mermaid
flowchart TD
    SM["StateMachine (Node)\n@export initial_state"]
    SM --> Idle["IdleState"]
    SM --> Run["RunState"]
    SM --> Jump["JumpState"]
    SM --> Fall["FallState"]
    SM --> Dash["DashState"]

    Idle -->|"input move"| Run
    Run -->|"input jump"| Jump
    Jump -->|"velocity.y > 0"| Fall
    Fall -->|"is_on_floor()"| Idle
```

```gdscript
# state.gd (Classe base astratta)
class_name State
extends Node

signal transitioned(state: State, new_state_name: StringName)

func enter(_prev_state: StringName, _data: Dictionary = {}) -> void: pass
func exit() -> void: pass
func update(_delta: float) -> void: pass
func physics_update(_delta: float) -> void: pass
```

```gdscript
# state_machine.gd
class_name StateMachine
extends Node

@export var initial_state: State
var current_state: State
var states: Dictionary = {}

func _ready() -> void:
    for child: Node in get_children():
        if child is State:
            states[child.name.to_lower()] = child
            child.transitioned.connect(_on_state_transitioned)
    if initial_state:
        current_state = initial_state
        current_state.enter(&"")

func _process(delta: float) -> void:
    if current_state:
        current_state.update(delta)

func _physics_process(delta: float) -> void:
    if current_state:
        current_state.physics_update(delta)

func _on_state_transitioned(state: State, new_state_name: StringName) -> void:
    if state != current_state:
        return
    var new_state: State = states.get(new_state_name.to_lower())
    if new_state == null:
        push_warning("Stato non trovato: " + str(new_state_name))
        return
    var prev_name: StringName = current_state.name
    current_state.exit()
    current_state = new_state
    current_state.enter(prev_name)
```

### 3.2 Object Pooling (Evitare Spike di Istanziazione)
In giochi *bullet-hell* o sparatutto con centinaia di proiettili al secondo, chiamare continuamente `instantiate()` e `queue_free()` causa frame drop. Soluzione: pre-allocare un pool di N proiettili, disattivarli (`visible = false`, `set_physics_process(false)`, `collision_layer = 0`) e riciclarli al bisogno.

---

## 4. Salvataggio Dati e Sicurezza (`user://`)

I dati utente vanno sempre salvati nel prefisso **`user://`** (mai in `res://`, che è in sola lettura nei pacchetti esportati `.pck`!).

| Formato | Classe Godot | Pro | Rischi / Note di Sicurezza |
| :--- | :--- | :--- | :--- |
| **JSON** | `FileAccess` + `JSON` | Sicuro, leggibile, multipiattaforma, facile da migrare tra versioni. | Non serializza nativamente `Vector2`/`Color` (richiede conversione). |
| **ConfigFile** | `ConfigFile` | Perfetto per impostazioni (volume, risoluzione, keybinding). | Non adatto a grafi di oggetti complessi. |
| **Resource (`.tres`/`.res`)** | `ResourceSaver` / `ResourceLoader` | Salva strutture Godot complesse in 2 righe. | **PERICOLO SICUREZZA:** Una risorsa `.tres` manomessa da un attaccante può contenere script GDScript incorporati che eseguono codice arbitrario al caricamento! Non usare per file condivisi tra utenti senza validazione. |

---

## 5. Anti-Pattern Comuni in GDScript e C#

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **Codice Completamente Non Tipizzato** | Variabili senza tipo (`var x = ...`), bug silenziosi a runtime e perdita di performance VM. | Usare sempre tipizzazione esplicita (`var speed: float = 300.0`) e `Array[Tipo]`. |
| **`await` su Nodi Distrutti** | Una funzione in `await get_tree().create_timer(2.0).timeout` riprende dopo che il nodo è stato liberato, causando errori. | Controllare `if not is_instance_valid(self): return` oppure usare un nodo `Timer` figlio (che muore col padre). |
| **Allocazioni C# in `_Process`** | Usare LINQ (`list.Where(...).ToList()`) o concatenazione di stringhe ad ogni frame genera pause del Garbage Collector. | Usare cicli `for` su array/liste pre-allocate e `struct` nei percorsi caldi. |
| **Salvataggio con `ResourceLoader` non fidato** | Caricare `.tres` provenienti da mod o utenti esterni permette *Remote Code Execution*. | Usare **JSON** (o formato binario custom) per savegame e dati condivisi. |

---

## 6. Checklist di Revisione del Capitolo
- [ ] Perché la tipizzazione statica in GDScript 2.0 migliora sia la sicurezza del codice sia le prestazioni?
- [ ] Perché una State Machine basata su Nodi è più manutenibile di un unico blocco `match` in `Player.gd`?
- [ ] Quale grave vulnerabilità di sicurezza comporta caricare file `.tres` non fidati tramite `ResourceLoader`?
- [ ] Quando conviene scegliere C# (.NET 8) rispetto a GDScript 2.0 in un progetto Godot 4?
