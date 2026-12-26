# Lab 02: Arena Multiplayer Autorevole con Spawner, Synchronizer e Profiling

## Obiettivo del Laboratorio
In questo laboratorio pratico (*Learn by Doing*) realizzerai una **Mini-Arena Multiplayer 2D/3D LAN autorevole** in Godot 4 utilizzando:
1. **`ENetMultiplayerPeer`** per ospitare un Server (`Peer ID = 1`) e connettere più Client in locale (multi-istanza da Godot 4);
2. **`MultiplayerSpawner`** per replicare automaticamente lo spawn dei giocatori e dei proiettili;
3. **`MultiplayerSynchronizer`** per sincronizzare posizione e salute in modo ottimizzato (`Always` vs `On Change`);
4. **`@rpc` sicuri** con validazione **Server-Authoritative** (verifica di `is_server()` e `get_remote_sender_id()`);
5. **Profiling** di Draw Calls, CPU e Orphan Nodes nel Debugger di Godot.

## Prerequisiti
- Godot 4.3+ installato.
- Conoscenza della High-Level Multiplayer API (Capitolo 05).

---

## Fase 1: Struttura del Progetto e Test Multi-Istanza

1. Crea un nuovo progetto Godot 4 chiamato `Lab02_MultiplayerArena`.
2. Configura in **Debug -> Customize Run Instances** (in alto a destra accanto al pulsante Play nell'Editor di Godot 4!) **`Enable Multiple Instances = 2`** (o 3) per lanciare automaticamente Server + Client affiancati con un solo clic su **F5**!
3. Configura l'Input Map con `move_left`, `move_right`, `move_up`, `move_down` e `fire` (Click Sinistro / Spazio).

---

## Fase 2: Scena Principale, Lobby UI e `MultiplayerSpawner`

Crea la scena `res://main.tscn` con la seguente gerarchia:
- `Main` (`Node2D`, script `main.gd`)
  - `Players` (`Node2D` — contenitore dove verranno spawnati i giocatori)
  - `Projectiles` (`Node2D` — contenitore per i proiettili)
  - `PlayerSpawner` (`MultiplayerSpawner`):
    - `Spawn Path` = `../Players`
    - `Auto Spawn List` -> aggiungi `res://entities/net_player.tscn`
  - `ProjectileSpawner` (`MultiplayerSpawner`):
    - `Spawn Path` = `../Projectiles`
    - `Auto Spawn List` -> aggiungi `res://entities/net_projectile.tscn`
  - `CanvasLayer` -> `HBoxContainer` con due `Button`: `HostButton` ("Host Server") e `JoinButton` ("Join 127.0.0.1").

In `main.gd`:
1. Al click su `HostButton`, crea `ENetMultiplayerPeer.create_server(7777)`, assegnalo a `multiplayer.multiplayer_peer`, connettiti ai segnali `multiplayer.peer_connected` e `multiplayer.peer_disconnected`, e spawna il giocatore dell'Host (ID `1`).
2. Nel callback `_on_peer_connected(peer_id: int)` (che gira sul Server), istanzia `net_player.tscn`, assegna `player.name = str(peer_id)` (**fondamentale:** il nome del nodo deve corrispondere al `peer_id` così l'autorità coincide su tutti i client!) e chiamane `players.add_child(player)`.
3. Nel callback `_on_peer_disconnected(peer_id: int)`, trova il nodo `players.get_node_or_null(str(peer_id))` e liberalo con `queue_free()` (il `MultiplayerSpawner` lo rimuoverà automaticamente da tutti i client!).

---

## Fase 3: Giocatore Replicato (`net_player.tscn`) e `MultiplayerSynchronizer`

Crea `res://entities/net_player.tscn` con radice `CharacterBody2D`:
1. Aggiungi `Sprite2D`, `CollisionShape2D`, `Label` (per mostrare Peer ID e HP) e **`MultiplayerSynchronizer`**.
2. In `net_player.gd`, sovrascrivi **`_enter_tree()`** (NON `_ready()`, perché l'autorità va impostata *prima* che il `MultiplayerSynchronizer` si inizializzi!):
   ```gdscript
   func _enter_tree() -> void:
       set_multiplayer_authority(name.to_int())
   ```
3. In `_physics_process(delta: float)`:
   - Aggiungi all'inizio `if not is_multiplayer_authority(): return` — così ogni finestra muove *solo* il proprio personaggio!
   - Calcola `velocity` dagli input e chiama `move_and_slide()`.
4. Configura la **Replication Config** del `MultiplayerSynchronizer` (pannello *Replication* in basso):
   - Aggiungi `.:position` con modalità **`Always`** (sincronizzazione continua fluida).
   - Aggiungi `.:hp` con modalità **`On Change`** (invia pacchetti solo quando la salute cambia!).

### Verifica Step 3
Avvia 2 istanze con **F5**: clicca **Host** sulla finestra 1 e **Join** sulla finestra 2.
- Verifica che compaiano entrambi i giocatori su entrambe le finestre.
- Muovi il giocatore 1 e verifica il movimento fluido sulla finestra 2 (e viceversa).

---

## Fase 4: Sparo e Danno Server-Authoritative (`@rpc`)

Implementa lo sparo in modo sicuro contro i cheat:
1. Quando il giocatore locale preme `fire`, chiama `request_fire.rpc_id(1, aim_direction)` (invia la richiesta esclusivamente al **Server**, Peer ID `1`).
2. Sul Server (`net_player.gd`):
   ```gdscript
   @rpc("any_peer", "call_local", "reliable")
   func request_fire(aim_dir: Vector2) -> void:
       if not multiplayer.is_server():
           return
       var sender_id: int = multiplayer.get_remote_sender_id()
       if sender_id != get_multiplayer_authority():
           return  # Blocca spoofing!
       var proj: Area2D = projectile_scene.instantiate() as Area2D
       proj.global_position = global_position + aim_dir.normalized() * 32.0
       proj.direction = aim_dir.normalized()
       proj.owner_peer_id = sender_id
       get_tree().current_scene.get_node("Projectiles").add_child(proj, true)
   ```
   *(Nota: `add_child(proj, true)` con `force_readable_name = true` garantisce nomi univoci replicabili dal `ProjectileSpawner`!)*
3. In `net_projectile.gd` (`Area2D` con `MultiplayerSynchronizer` sulla `position`):
   - Il rilevamento collisioni (`body_entered`) viene eseguito **solo sul Server** (`if not multiplayer.is_server(): return`).
   - Quando colpisce un altro `NetPlayer` (`body.get_multiplayer_authority() != owner_peer_id`), il Server chiama `body.apply_server_damage.rpc(20)` (oppure modifica una proprietà `hp` sincronizzata con autorità Server) e chiama `queue_free()` sul proiettile.

---

## Fase 5: Profiling & Verifica Prestazioni

1. Con 2–3 client connessi che sparano contemporaneamente, apri il pannello **Debugger** dell'Editor di Godot:
   - Controlla **Monitors -> Object -> Orphan Nodes**: deve rimanere **`0`** (verifica che nessun proiettile o giocatore disconnesso generi memory leak!).
   - Controlla **Monitors -> Time -> Process / Physics Process**: verifica di essere ampiamente sotto il budget di `16.67 ms`.
   - Controlla **Profiler -> Network Profiler**: osserva la banda in ingresso/uscita (byte/s) e verifica la differenza di traffico quando imposti `hp` su `On Change` rispetto ad `Always`.

---

## Criteri di Completamento
- [ ] Connessione Host + Client funzionante via `ENetMultiplayerPeer` su `127.0.0.1:7777`.
- [ ] Spawn e despawn di giocatori e proiettili gestiti automaticamente da `MultiplayerSpawner` (incluso *late join* di un 3° client).
- [ ] Autorità impostata in `_enter_tree()` e RPC di sparo protetta da `multiplayer.is_server()` e `get_remote_sender_id()`.
- [ ] Verifica effettuata nel Debugger con `Orphan Nodes == 0` e monitoraggio del Network Profiler.
