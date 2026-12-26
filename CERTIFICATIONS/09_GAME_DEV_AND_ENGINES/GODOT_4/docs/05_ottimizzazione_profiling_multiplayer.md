# Capitolo 05: Ottimizzazione, Profiling e High-Level Multiplayer

## 1. Profiling e Frame Budget

Prima di ottimizzare una sola riga di codice, **misura sempre** (*"Premature optimization is the root of all evil"* — Donald Knuth).
Per mantenere **60 FPS** stabili, l'intero frame (CPU + Fisica + GPU) deve completarsi in **`16.67 ms`** (`8.33 ms` per 120 FPS).

### Gli Strumenti di Profiling Integrati in Godot 4
1. **Debugger -> Monitors:** Grafici in tempo reale di FPS, Process Time, Physics Time, Static Memory, **Draw Calls** (`Total Draw Calls`), Vertices/Primitives e **Orphan Nodes** (memory leak di nodi rimossi dall'albero ma mai liberati con `queue_free()`!).
2. **Debugger -> Profiler (CPU):** Mostra esattamente quali funzioni GDScript/C# consumano più millisecondi (*Self Time* vs *Inclusive Time*).
3. **Debugger -> Visual Profiler (GPU):** Misura il costo in millisecondi di ogni passata di rendering (Shadow Map, Opaque Pass, Transparent Pass, Post-Processing).

---

## 2. Tecniche di Ottimizzazione CPU, GPU e Memoria

### 2.1 Ottimizzazione GPU (Draw Calls & Geometria)
- **`MultiMeshInstance2D/3D` (GPU Instancing):** Disegna 10.000 fili d'erba, alberi, proiettili o asteroidi in **1 singola Draw Call** anziché 10.000 nodi separati.
- **Mesh LOD (Level of Detail):** Godot 4 genera automaticamente livelli LOD al momento dell'importazione di file `.glb`/`.gltf`, riducendo i triangoli in base alla distanza dalla camera.
- **Occlusion Culling (`OccluderInstance3D`):** Non renderizza gli oggetti nascosti dietro muri ed edifici (fondamentale in interni densi o città 3D).
- **Visibility Enablers (`VisibleOnScreenEnabler2D/3D`):** Disattiva automaticamente `_process`, `_physics_process` e animazioni dei nemici/effetti quando sono fuori dall'inquadratura della camera.

### 2.2 Ottimizzazione CPU & Caricamento Asincrono
- **Background Loading (`ResourceLoader.load_threaded_request`):** Evita il freeze dello schermo durante il cambio livello caricando le scene `.tscn` su un thread secondario con barra di caricamento fluida.
- **`WorkerThreadPool`:** Esegue calcoli pesanti (es. generazione procedurale chunk) su più core CPU; per modificare il Scene Tree dal thread secondario, usa sempre **`call_deferred()`** (il Scene Tree non è thread-safe!).

```gdscript
# Caricamento asincrono di un livello senza freeze
var _loading_path: String = "res://levels/level_02.tscn"
var _progress: Array = []

func start_async_load() -> void:
    ResourceLoader.load_threaded_request(_loading_path)

func _process(_delta: float) -> void:
    var status: ResourceLoader.ThreadLoadStatus = ResourceLoader.load_threaded_get_status(_loading_path, _progress)
    if status == ResourceLoader.THREAD_LOAD_LOADED:
        var packed_scene: PackedScene = ResourceLoader.load_threaded_get(_loading_path) as PackedScene
        get_tree().change_scene_to_packed(packed_scene)
```

---

## 3. High-Level Multiplayer API in Godot 4

Godot 4 dispone di una **High-Level Multiplayer API** riscritta da zero, progettata attorno a un'architettura **Client-Server Autorevole** (dove il Server ha sempre l'ID peer **`1`**).

```mermaid
flowchart TD
    Server["SERVER (Peer ID = 1)\nAutorita sullo Stato del Mondo\nENetMultiplayerPeer.create_server()"]
    C1["Client A (Peer ID = 482910)\nENetMultiplayerPeer.create_client()"]
    C2["Client B (Peer ID = 910342)\nENetMultiplayerPeer.create_client()"]

    C1 <-->|"Input / RPC / State Sync"| Server
    C2 <-->|"Input / RPC / State Sync"| Server
```

### 3.1 Trasporti Disponibili (`MultiplayerPeer`)
- **`ENetMultiplayerPeer`:** Protocollo UDP affidabile/non-affidabile a bassissima latenza (standard per giochi d'azione PC/LAN/Server dedicati).
- **`WebSocketMultiplayerPeer`:** Basato su TCP/WebSocket (obbligatorio per export Web HTML5).
- **`WebRTCMultiplayerPeer`:** Comunicazione P2P/NAT traversal per browser e giochi casual.

### 3.2 Connessione Host / Client in GDScript

```gdscript
# network_manager.gd
extends Node

const PORT: int = 7777
const MAX_CLIENTS: int = 8

func host_game() -> Error:
    var peer: ENetMultiplayerPeer = ENetMultiplayerPeer.new()
    var err: Error = peer.create_server(PORT, MAX_CLIENTS)
    if err == OK:
        multiplayer.multiplayer_peer = peer
    return err

func join_game(ip: String = "127.0.0.1") -> Error:
    var peer: ENetMultiplayerPeer = ENetMultiplayerPeer.new()
    var err: Error = peer.create_client(ip, PORT)
    if err == OK:
        multiplayer.multiplayer_peer = peer
    return err
```

---

## 4. `@rpc`, `MultiplayerSpawner` e `MultiplayerSynchronizer`

### 4.1 Annotazione `@rpc` (Remote Procedure Calls)
Ogni metodo invocabile in rete viene decorato con `@rpc(...)` specificando **chi può chiamarlo**, **se gira anche in locale** e **la modalità di trasporto**:

| Parametro `@rpc` | Opzioni | Significato |
| :--- | :--- | :--- |
| **Permesso** | `"authority"` (default) / `"any_peer"` | `"authority"`: solo il peer che possiede l'autorità del nodo può chiamare l'RPC. `"any_peer"`: qualsiasi client può inviarla (usato per richieste Client -> Server). |
| **Locale** | `"call_remote"` (default) / `"call_local"` | `"call_local"` esegue la funzione anche sul chiamante stesso (utile per listen-server/host-giocatore). |
| **Affidabilità** | `"unreliable"`, `"unreliable_ordered"`, `"reliable"` | `"reliable"` garantisce consegna e ordine (danni, chat, spawn). `"unreliable_ordered"` scarta pacchetti vecchi senza ritrasmissioni bloccanti (input, posizioni continue). |

```gdscript
# Esempio di RPC sicura Client -> Server
@rpc("any_peer", "call_local", "reliable")
func request_fire_weapon(aim_dir: Vector2) -> void:
    # Solo il server valida e crea il proiettile!
    if not multiplayer.is_server():
        return
    var sender_id: int = multiplayer.get_remote_sender_id()
    if sender_id != get_multiplayer_authority():
        return  # Anti-cheat: impedisce a un client di sparare per conto di un altro!
    _spawn_server_projectile(aim_dir.normalized())
```

### 4.2 `MultiplayerSpawner`
Replica automaticamente l'**istanziazione e distruzione** di nodi dal Server a tutti i Client connessi (e anche ai giocatori che si connettono a partita già iniziata — *late join*!):
1. Imposta `Spawn Path` sul nodo contenitore (es. `../Players` o `../Projectiles`).
2. Registra le scene autorizzate nella **Auto Spawn List** (es. `res://entities/player.tscn`).
3. Quando il **Server** esegue `players_container.add_child(player_instance)`, il `MultiplayerSpawner` crea istantaneamente la stessa istanza su tutti i Client!

### 4.3 `MultiplayerSynchronizer`
Replica automaticamente le **proprietà** di un nodo (es. `position`, `rotation`, `velocity`, `hp`) dal peer che detiene l'**Autorità** (`set_multiplayer_authority(peer_id)`) a tutti gli altri peer, tramite la **`SceneReplicationConfig`**:
- **Spawn (`spawn = true`):** Proprietà sincronizzata una sola volta allo spawn / late-join (es. nome del giocatore, colore team).
- **Always (`Sync`):** Inviata ad ogni `replication_interval` (ideale per trasformazioni continue come `position`).
- **On Change (`Watch`):** Inviata solo quando il valore cambia (ideale per `hp`, `ammo`, `is_alive`, risparmiando banda!).

---

## 5. Sicurezza Multiplayer e Server Authority

**Regola d'oro del Networking:** **"Never Trust the Client"**.
- Un client modificato può inviare posizioni false, HP infiniti o chiamare RPC per conto di altri giocatori.
- **Autorità corretta:** Il **Server** (`multiplayer.is_server()`) decide sempre danni, collisioni dei proiettili, raccolta loot e punteggi. Il Client invia solo *intenzioni/input* e può gestire *effetti puramente visivi* o *Client-Side Prediction*.
- Controllare sempre `multiplayer.get_remote_sender_id()` dentro ogni `@rpc("any_peer")`.

---

## 6. Anti-Pattern Comuni in Ottimizzazione e Multiplayer

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **10.000 `MeshInstance3D` per l'erba** | 10.000 draw call e 10.000 nodi nel Scene Tree uccidono sia CPU che GPU. | Usare un singolo **`MultiMeshInstance3D`** (1 draw call). |
| **Modificare il Scene Tree da un Thread** | Chiamare `add_child()` dentro un `WorkerThreadPool` causa race condition e crash casuali. | Usare sempre `call_deferred("add_child", node)`. |
| **Sincronizzare `position` in modalità `reliable`** | Un singolo pacchetto perso blocca la coda TCP-like (*Head-of-Line Blocking*), causando lag spike. | Usare **`unreliable_ordered`** o `MultiplayerSynchronizer` in modalità `Always` (UDP). |
| **Fidarsi del Danno Inviato dal Client** | `@rpc("any_peer") func apply_damage(target, 99999)` permette ai cheater di uccidere l'intera lobby. | Il client invia solo `"ho premuto sparo"`; il **Server** simula il colpo e applica il danno. |
| **Orphan Nodes (Memory Leak)** | Chiamare `remove_child(node)` senza `queue_free()` lascia il nodo in RAM per sempre. | Monitorare `Object -> Orphan Nodes` nel Debugger e liberare sempre i nodi inutilizzati. |

---

## 7. Checklist di Revisione del Capitolo
- [ ] Qual è il budget in millisecondi per un frame a 60 FPS e quali tre strumenti offre Godot per misurarlo?
- [ ] Quando conviene usare `MultiMeshInstance3D` e quando `call_deferred()`?
- [ ] Che differenza c'è tra `MultiplayerSpawner` e `MultiplayerSynchronizer`?
- [ ] Perché dentro un `@rpc("any_peer")` è essenziale verificare `multiplayer.is_server()` e `multiplayer.get_remote_sender_id()`?
