# Mock Exam — Godot 4 Engine Mastery (18 Scenari con Soluzioni)

Questo esame simulato comprende **18 domande a scenario e problemi di architettura in Godot 4**. Formula prima la tua risposta e poi apri la sezione `<details>` per verificare la soluzione tecnica completa.

---

### Domanda 1 — Ordine di Esecuzione nel Scene Tree (`_enter_tree` vs `_ready`)
Hai una scena `Player` con un figlio `Weapon`. Se metti un `print()` dentro `_enter_tree()` e `_ready()` sia di `Player` che di `Weapon`, in quale ordine esatto verranno stampati i 4 messaggi quando `Player` viene aggiunto al Scene Tree?

<details>
<summary>Mostra Soluzione</summary>

1. `Player._enter_tree()` (dall'alto verso il basso: Padre -> Figlio)
2. `Weapon._enter_tree()`
3. `Weapon._ready()` (dal basso verso l'alto: prima tutti i Figli!)
4. `Player._ready()` (il Padre è pronto solo quando tutti i suoi figli sono già pronti)

*Implicazione pratica:* In `Player._ready()` puoi accedere in sicurezza a tutti i nodi figli (`@onready`), mentre in `Weapon._ready()` non dovresti mai presumere che `Player._ready()` abbia già finito di inizializzarsi!

</details>

---

### Domanda 2 — "Call Down, Signal Up" e Disaccoppiamento
Uno sviluppatore junior scrive dentro `Coin.gd` la seguente riga: `get_parent().get_parent().get_node("CanvasLayer/HUD").add_score(10)`. Quando testa la scena `Coin.tscn` da sola (F6) o sposta le monete dentro una cartella `Node2D` chiamata `Collectibles`, il gioco crasha con `null instance`. Come rifattorizzi questa architettura secondo le best practice di Godot 4?

<details>
<summary>Mostra Soluzione</summary>

Applicando **Signal Up** (e opzionalmente un **Event Bus Autoload**):
1. `Coin.gd` non conosce né il padre né l'HUD: si limita a emettere un segnale `collected(value: int)` (oppure chiama `EventBus.coin_collected.emit(value)`).
2. Il livello padre (o l'HUD iscritto all'`EventBus`) ascolta il segnale e aggiorna il punteggio.
3. In questo modo `Coin.tscn` è completamente autonoma, testabile in isolamento (F6) e immune a qualsiasi riorganizzazione del Scene Tree.

</details>

---

### Domanda 3 — Mutazione di Custom `Resource` Condivise (Flyweight Bug)
Hai creato una Custom `Resource` chiamata `EnemyStats` (`goblin.tres`) con `@export var hp: int = 50` e l'hai assegnata a 10 istanze di `Goblin.tscn` nel livello. Quando il giocatore colpisce un singolo Goblin eseguendo `stats.hp -= 50`, **tutti e 10 i Goblin muoiono simultaneamente**. Perché succede e quali sono le due soluzioni corrette?

<details>
<summary>Mostra Soluzione</summary>

Le `Resource` in Godot sono condivise per riferimento in memoria (**Flyweight Pattern**): tutti e 10 i Goblin puntano esattamente allo stesso oggetto `goblin.tres` in RAM.
- **Soluzione 1 (Consigliata — Separazione Dati/Stato):** Trattare `EnemyStats` come dati statici in sola lettura (`max_hp = 50`) e copiare lo stato mutabile in una variabile locale del nodo (`var current_hp: int = stats.max_hp` in `_ready()`).
- **Soluzione 2 (Se serve mutare la risorsa stessa):** Attivare `Resource -> Local to Scene = true` nell'Inspector oppure chiamare `stats = stats.duplicate()` in `_ready()`.

</details>

---

### Domanda 4 — `queue_free()` vs `free()`
Perché la documentazione ufficiale di Godot sconsiglia vivamente di chiamare `free()` su un nodo attivo durante `_physics_process()` o dentro il callback di un segnale come `body_entered`, imponendo invece `queue_free()`?

<details>
<summary>Mostra Soluzione</summary>

Chiamare `free()` distrugge immediatamente l'oggetto in memoria mentre il motore fisico o il dispatcher dei segnali potrebbe avere ancora riferimenti pendenti a quel nodo nello stesso frame, causando crash o errori di accesso a memoria liberata. `queue_free()` accoda la distruzione in modo sicuro **alla fine del frame corrente**, dopo che tutti i segnali e i calcoli fisici sono terminati.

</details>

---

### Domanda 5 — GDScript 2.0: Tipizzazione Statica e Sicurezza dei Salvataggi
Un team salva i progressi dei giocatori (e permette di condividere mappe create dagli utenti) usando `ResourceSaver.save(data, "user://save.tres")` e `ResourceLoader.load("user://save.tres")`. Quale grave vulnerabilità di sicurezza espone questo approccio se gli utenti si scambiano file `.tres`? Quale alternativa va usata?

<details>
<summary>Mostra Soluzione</summary>

I file `.tres` (e `.res`) possono contenere **script GDScript incorporati** (`sub_resource type="GDScript"`) che vengono eseguiti automaticamente al momento del caricamento tramite `ResourceLoader.load()`, esponendo i giocatori a **Remote Code Execution (RCE)**!
- **Alternativa sicura:** Serializzare i savegame e i file condivisi in **JSON** (`JSON.stringify()` / `JSON.parse_string()` con `FileAccess` su `user://`), oppure `ConfigFile` per semplici impostazioni, validando i dati letti.

</details>

---

### Domanda 6 — GDScript `await` e Nodi Liberati
In un nemico scrivi:
```gdscript
func stun() -> void:
    is_stunned = true
    await get_tree().create_timer(2.0).timeout
    is_stunned = false
    $Sprite2D.modulate = Color.WHITE
```
Se il nemico viene ucciso e rimosso con `queue_free()` dopo 0.5 secondi, cosa accade allo scadere dei 2.0 secondi e come previeni l'errore?

<details>
<summary>Mostra Soluzione</summary>

Il `SceneTreeTimer` appartiene al `SceneTree`, non al nemico: allo scadere dei 2.0 secondi il timer emette comunque `timeout` e la funzione riprende su un nodo già distrutto (`previously freed instance`), generando un errore a runtime.
- **Soluzione A:** Usare un nodo **`Timer` figlio** del nemico (quando il nemico muore, anche il `Timer` viene distrutto e non emette più `timeout`).
- **Soluzione B:** Verificare `if not is_instance_valid(self): return` subito dopo `await`.

</details>

---

### Domanda 7 — C# vs GDScript: GC Spikes
Un gioco Godot 4 scritto in C# (.NET 8) gira a 120 FPS ma subisce micro-freeze di 15 ms ogni 4 secondi. Nel codice `_Process(double delta)` di 50 nemici è presente `var nearby = allEnemies.Where(e => e.Position.DistanceTo(Position) < 100).ToList();`. Qual è la causa esatta e come si risolve?

<details>
<summary>Mostra Soluzione</summary>

**Garbage Collection (GC) Spikes.** LINQ (`.Where()`, `.ToList()`, lambda con closure) alloca nuovi oggetti sull'heap gestito ad ogni singolo frame per tutti e 50 i nemici (6.000+ allocazioni al secondo!), costringendo il Garbage Collector .NET a pause periodiche.
- **Soluzione:** Sostituire LINQ nei percorsi caldi (`_Process`/`_PhysicsProcess`) con un normale ciclo `for`, usare `DistanceSquaredTo()` (evitando la radice quadrata `sqrt`), oppure delegare il rilevamento di prossimità a un `Area2D/3D` gestito nativamente in C++ dal PhysicsServer.

</details>

---

### Domanda 8 — Collision Layers vs Masks (Proiettile che Colpisce il Proprio Sparatore)
Nel tuo shooter 2D, i Layer sono: `1 = World`, `2 = Player`, `3 = Enemy`, `4 = PlayerBullet`. Appena il giocatore spara, il proiettile esplode istantaneamente addosso al giocatore stesso. Come devono essere configurati `collision_layer` e `collision_mask` del proiettile (e del giocatore) per risolvere definitivamente il problema?

<details>
<summary>Mostra Soluzione</summary>

- **PlayerBullet (`Area2D`):** `collision_layer = 4 (PlayerBullet)`, `collision_mask = 1 (World) | 3 (Enemy)`. Non include il Layer `2 (Player)` nella propria mask!
- **Player (`CharacterBody2D`):** `collision_layer = 2 (Player)`, `collision_mask = 1 (World) | 3 (Enemy)` (non include il Layer `4`).
In questo modo il proiettile rileva solo muri e nemici, ignorando completamente il giocatore.

</details>

---

### Domanda 9 — Scaling di `CollisionShape2D/3D`
Un designer ridimensiona un nemico gigante modificando `Scale = (3.0, 3.0, 3.0)` direttamente sul nodo `CollisionShape3D` (o sul `CharacterBody3D`). Il nemico inizia a vibrare, affondare nel pavimento e mancare le collisioni. Perché?

<details>
<summary>Mostra Soluzione</summary>

I motori fisici (Godot Physics e Jolt) non supportano in modo affidabile scale non uniformi o scale applicate ai nodi di collisione/corpi fisici: distorcono i tensori d'inerzia e gli algoritmi di rilevamento collisioni (GJK/EPA).
- **Soluzione:** Mantenere sempre **`scale = (1, 1, 1)`** su `PhysicsBody` e `CollisionShape`, e ridimensionare invece i parametri intrinseci della forma (`shape.radius`, `shape.height`, `shape.size`), applicando lo `scale` solo alle mesh/sprite puramente visivi figli.

</details>

---

### Domanda 10 — `RigidBody` vs `CharacterBody` vs `AnimatableBody`
Devi costruire una **piattaforma mobile** che si sposta avanti e indietro lungo un percorso predefinito e deve trasportare stabilmente il giocatore (`CharacterBody2D`) sopra di sé senza che il giocatore scivoli via. Quale tipo di PhysicsBody scegli e quale proprietà chiave attivi?

<details>
<summary>Mostra Soluzione</summary>

Scegli **`AnimatableBody2D`** (con `sync_to_physics = true`), mosso tramite `AnimationPlayer` o `Tween` in modalità fisica. A differenza di uno `StaticBody2D`, l'`AnimatableBody2D` calcola automaticamente la propria velocità lineare/angolare tra un tick fisico e il successivo, permettendo a `CharacterBody2D.move_and_slide()` di ereditare correttamente il movimento della piattaforma (*constant velocity / platform snapping*).

</details>

---

### Domanda 11 — Migrazione a `TileMapLayer` (Godot 4.3+)
Stai iniziando un nuovo progetto 2D in Godot 4.3+. Quali sono i 3 vantaggi principali nell'usare nodi multipli `TileMapLayer` al posto del vecchio nodo `TileMap` deprecato?

<details>
<summary>Mostra Soluzione</summary>

1. **Controllo granulare per nodo nel Scene Tree:** Ogni layer (Sfondo, Terreno, Decorazioni, Foreground) può avere il proprio `Z-Index`, `Y-Sort`, `ShaderMaterial`, `CanvasModulate` o visibilità indipendente.
2. **Architettura più pulita:** Niente più chiamate macchinose con indici interi `layer_id` (es. `get_cell_tile_data(0, coords)` -> ora semplicemente `get_cell_tile_data(coords)`).
3. **Condivisione dello stesso `TileSet` e migliore integrazione:** Più `TileMapLayer` possono condividere lo stesso file `TileSet.tres` ed essere organizzati liberamente dentro `CanvasLayer` o `NavigationRegion2D` separati.

</details>

---

### Domanda 12 — `AnimationTree` e Animazione di `CharacterBody`
Un artista anima il movimento di uno scatto (dash) spostando direttamente la proprietà `position` della radice `CharacterBody2D` dentro `AnimationPlayer`. Di conseguenza, il personaggio attraversa i muri durante il dash. Come si corregge il problema?

<details>
<summary>Mostra Soluzione</summary>

Modificare direttamente `position` tramite `AnimationPlayer` teletrasporta il nodo scavalcando completamente il solver fisico!
- **Soluzione:** La logica di movimento del dash va eseguita in `_physics_process()` impostando `velocity` e chiamando **`move_and_slide()`** (così rispetta sempre i muri). L'`AnimationPlayer` / `AnimationTree` deve animare esclusivamente proprietà estetiche sui nodi figli visivi (`Sprite2D`, `MeshInstance3D`, shader, particelle) o invocare *Call Method Tracks*.

</details>

---

### Domanda 13 — Shader 2D: `ShaderMaterial` Condiviso vs `instance uniform`
Hai 30 nemici nella scena con uno shader di *Hit Flash*. Quando colpisci un nemico e imposti `material.set_shader_parameter("flash_amount", 1.0)`, tutti e 30 i nemici diventano bianchi insieme. Perché accade e qual è la soluzione più performante in Godot 4?

<details>
<summary>Mostra Soluzione</summary>

Lo `ShaderMaterial` è una `Resource` condivisa da tutte le istanze.
- **Soluzione più performante (Godot 4):** Dichiarare il parametro nello shader come **`instance uniform float flash_amount = 0.0;`** e aggiornarlo sul singolo nodo con `sprite.set_instance_shader_parameter("flash_amount", 1.0)`. In questo modo tutte le 30 istanze condividono lo stesso identico materiale in memoria e non spezzano il batching GPU! (Alternativa meno efficiente: attivare `Local to Scene` sul materiale, che duplica il materiale 30 volte).

</details>

---

### Domanda 14 — Scelta del Renderer di Godot 4
Devi pubblicare un gioco 2D/3D leggero giocabile direttamente nel **browser (HTML5 / WebAssembly)** su PC e Chromebook scolastici. Quale dei tre renderer di Godot 4 (`Forward+`, `Mobile`, `Compatibility`) devi scegliere fin dall'inizio del progetto e perché?

<details>
<summary>Mostra Soluzione</summary>

Devi scegliere **`Compatibility`**, perché si basa su **OpenGL ES 3.0 / WebGL 2**, l'unico backend supportato dai browser web attuali per l'export HTML5 di Godot 4 (mentre `Forward+` e `Mobile` richiedono Vulkan / D3D12 / Metal, non supportati su WebGL 2).

</details>

---

### Domanda 15 — Ottimizzazione Draw Calls: `MultiMeshInstance3D`
Un ambiente forestale 3D ha 5.000 ciuffi d'erba creati come 5.000 nodi `MeshInstance3D` separati. Gli FPS crollano a 18 FPS e nel Debugger `Total Draw Calls` supera quota 5.200. Qual è il nodo corretto da usare e perché risolve il collo di bottiglia?

<details>
<summary>Mostra Soluzione</summary>

Sostituire i 5.000 `MeshInstance3D` con un singolo **`MultiMeshInstance3D`** (GPU Instancing). In questo modo:
1. Le 5.000 draw call collassano in **1 singola Draw Call**;
2. L'overhead CPU del Scene Tree per 5.000 nodi sparisce completamente;
3. È comunque possibile variare trasformazione, colore (`INSTANCE_COLOR`) e dati custom (`INSTANCE_CUSTOM`) per ogni singolo filo d'erba nello shader!

</details>

---

### Domanda 16 — Threading e `call_deferred()`
Stai generando una mappa procedurale pesante dentro un task eseguito da `WorkerThreadPool.add_task()`. Al termine del calcolo, il thread chiama direttamente `add_child(generated_chunk)` e Godot crasha in modo intermittente. Qual è la causa e come si risolve?

<details>
<summary>Mostra Soluzione</summary>

Il **Scene Tree di Godot non è thread-safe**: aggiungere, rimuovere o modificare nodi attivi nel Scene Tree da un thread secondario causa *race condition* e crash.
- **Soluzione:** Costruire la scena/risorsa in memoria nel thread secondario, e poi invocare **`add_child.call_deferred(generated_chunk)`** (o `call_deferred("add_child", generated_chunk)`), che accoda l'operazione affinché venga eseguita in modo sicuro sul **Main Thread** alla fine del frame.

</details>

---

### Domanda 17 — Multiplayer: Impostazione dell'Autorità in `_enter_tree()`
In un gioco multiplayer con `MultiplayerSpawner` e `MultiplayerSynchronizer`, uno sviluppatore chiama `set_multiplayer_authority(name.to_int())` dentro `_ready()` del nodo `Player`. Risultato: il `MultiplayerSynchronizer` genera errori di autorità e non sincronizza le posizioni dei client. Perché?

<details>
<summary>Mostra Soluzione</summary>

Ricordando il ciclo di vita dei nodi (Domanda 1), `_ready()` viene chiamato **dal basso verso l'alto**: il figlio `MultiplayerSynchronizer._ready()` viene eseguito **prima** di `Player._ready()`! Di conseguenza, il Synchronizer si inizializza credendo che l'autorità sia ancora il default (`1` = Server).
- **Soluzione:** Chiamare sempre `set_multiplayer_authority(name.to_int())` dentro **`_enter_tree()`** (che viene eseguito **dall'alto verso il basso**, prima dei figli!).

</details>

---

### Domanda 18 — Sicurezza Multiplayer e `@rpc`
Analizza questo codice di uno shooter multiplayer:
```gdscript
@rpc("any_peer", "reliable")
func deal_damage(target_path: NodePath, amount: int) -> void:
    get_node(target_path).hp -= amount
```
Individua **due gravi falle di sicurezza** e descrivi come riscrivere il flusso secondo il principio **Server-Authoritative**.

<details>
<summary>Mostra Soluzione</summary>

**Falle di sicurezza:**
1. **Nessun controllo `multiplayer.is_server()`:** Qualsiasi client malevolo può invocare `deal_damage.rpc(...)` su tutti i peer passando `amount = 99999` per uccidere istantaneamente qualunque giocatore.
2. **Fiducia nei parametri del client (`target_path` e `amount`):** Il client decide chi è stato colpito e quanto danno infliggere, rendendo banale l'hacking (*damage hack / kill-all*).

**Riscrittura Server-Authoritative:**
- Il client invia al Server (`rpc_id(1, ...)`) solo l'**intenzione di sparare** (es. `request_fire(aim_direction)`).
- Sul Server, la RPC verifica `if not multiplayer.is_server(): return` e `if multiplayer.get_remote_sender_id() != get_multiplayer_authority(): return`.
- Il **Server** verifica cooldown/munizioni, esegue il raycast o spawna il proiettile autorevole, calcola il danno dalle tabelle server-side e aggiorna la proprietà `hp` (replicata ai client via `MultiplayerSynchronizer` con autorità Server).

</details>
