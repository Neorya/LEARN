# Lab 01 — Architettura Disaccoppiata: ScriptableObject Event Channels, ObjectPool, Fisica NonAlloc & New Input System

> **Modalità *Learn by Doing***: Questo laboratorio è un tutorial pratico passo-passo da costruire interamente da zero in un nuovo progetto Unity (Unity 2022.3 LTS o Unity 6 LTS, template **3D URP**). Non ci sono file pre-scritti: scriverai ogni classe e asset consolidando i concetti dei Capitoli 01, 02 e 03.

---

## Obiettivi del Laboratorio
Al termine del lab avrai costruito un prototipo giocabile e production-ready con:
1. **Zero Singleton**: comunicazione Player ↔ UI ↔ Audio tramite **ScriptableObject Event Channels**.
2. **Zero GC Allocations in combattimento**: proiettili gestiti con `UnityEngine.Pool.ObjectPool<T>` e hitscan con `Physics.RaycastNonAlloc`.
3. **New Input System** con Action Map `Gameplay` e classe C# generata.
4. **Rigidbody Fisica corretta**: input in `Update`/eventi, movimento fisico in `FixedUpdate` con `Interpolate`.

---

## Prerequisiti
- Unity 2022.3 LTS o Unity 6 LTS con template **3D (URP)**.
- Package `Input System` (`com.unity.inputsystem`) installato via **Window → Package Manager**.
- In **Project Settings → Player → Active Input Handling**, imposta **Input System Package (New)**.

---

## Step 1 — Creare i ScriptableObject Event Channels e Variabili Condivise

1. Crea la struttura di cartelle:
   - `Assets/Scripts/Events/`
   - `Assets/Scripts/Combat/`
   - `Assets/Scripts/Player/`
   - `Assets/Scripts/UI/`
   - `Assets/ScriptableObjects/Events/`

2. Crea `Assets/Scripts/Events/IntEventChannelSO.cs`:
   - Eredita da `ScriptableObject` con `[CreateAssetMenu(menuName = "Lab01/Events/Int Event Channel")]`.
   - Esponi `public event Action<int> OnEventRaised;` e `public void RaiseEvent(int value) => OnEventRaised?.Invoke(value);`.

3. Crea `Assets/Scripts/Events/VoidEventChannelSO.cs`:
   - Stesso pattern, ma con `public event Action OnEventRaised;` (per eventi senza payload, es. `OnPlayerFired`).

4. Nell'Editor, fai click destro in `Assets/ScriptableObjects/Events/` e crea due asset:
   - `EC_ScoreChanged.asset` (`IntEventChannelSO`)
   - `EC_WeaponFired.asset` (`VoidEventChannelSO`)

---

## Step 2 — Configurare il New Input System

1. Crea `Assets/Input/PlayerControls.inputactions`.
2. Apri l'asset e crea un Action Map chiamato **`Gameplay`** con 3 Actions:
   - `Move` (`Action Type: Value`, `Control Type: Vector2`) → aggiungi `2D Vector Composite` su `W/A/S/D` e `Left Stick [Gamepad]`.
   - `Fire` (`Action Type: Button`) → binding `Left Button [Mouse]` e `Right Trigger [Gamepad]`.
   - `Jump` (`Action Type: Button`) → binding `Space [Keyboard]`.
3. Salva l'asset, selezionalo nel Project view, spunta **Generate C# Class** nell'Inspector e clicca **Apply**.

---

## Step 3 — Movimento Player Fisico Corretto (`FixedUpdate` + `Update`)

1. Nella scena crea un `Plane` (scala `5, 1, 5`) e una `Capsule` chiamata `Player` a `(0, 1, 0)`.
2. Aggiungi a `Player` un `Rigidbody`:
   - `Interpolate`: **`Interpolate`**
   - `Collision Detection`: **`Continuous Speculative`**
   - `Constraints`: blocca `Freeze Rotation X, Y, Z`.
3. Crea `Assets/Scripts/Player/PlayerController.cs`:
   - In `Awake()` istanzia `new PlayerControls()` e fai caching di `GetComponent<Rigidbody>()`.
   - In `OnEnable()` abilita `_controls.Gameplay` e sottoscrivi `Move`, `Jump` e `Fire` (ricordandoti di disiscrivere tutto in `OnDisable()`!).
   - In `FixedUpdate()` applica la velocità orizzontale (`linearVelocity` in Unity 6 / `velocity` in 2022 LTS) mantenendo `y` invariata; se `_jumpQueued` è `true` e il player è a terra (controllo con `Physics.SphereCast`), applica `AddForce(Vector3.up * jumpImpulse, ForceMode.Impulse)` e resetta `_jumpQueued = false`.

---

## Step 4 — Object Pooling (`ObjectPool<T>`) e `RaycastNonAlloc`

1. Crea un prefab `Bullet` (`Sphere`, scala `0.2`, `Rigidbody` con `Use Gravity = false`, `Collision Detection = Continuous Dynamic`).
2. Crea `Assets/Scripts/Combat/PooledBullet.cs`:
   - Riceve `IObjectPool<PooledBullet>` tramite `Init(pool)`.
   - Al lancio, resetta `rb.linearVelocity = Vector3.zero`, `rb.angularVelocity = Vector3.zero`, poi imposta `rb.linearVelocity = transform.forward * speed`.
   - Dopo `lifeTime = 2f` (o su `OnCollisionEnter`), chiama `_pool.Release(this)` proteggendosi con un flag `bool _isReleased` per evitare doppi rilasci!
3. Crea `Assets/Scripts/Combat/WeaponSystem.cs`:
   - Usa `UnityEngine.Pool.ObjectPool<PooledBullet>` con `defaultCapacity: 20, maxSize: 100`.
   - Implementa una modalità secondaria (tasto destro o flag) con **`Physics.RaycastNonAlloc`** usando un buffer pre-allocato `private readonly RaycastHit[] _hits = new RaycastHit[4];` e una `LayerMask` configurabile da Inspector.
   - Ogni volta che colpisce un bersaglio con tag `"Target"` (usando **`CompareTag("Target")`**!), invoca `scoreChannel.RaiseEvent(10)`.

---

## Step 5 — UI Completamente Disaccoppiata e Verifica

1. Crea un `Canvas` con un `TextMeshProUGUI` chiamato `ScoreText`.
2. Crea `Assets/Scripts/UI/ScoreHudController.cs`:
   - Serializza `[SerializeField] private IntEventChannelSO scoreChannel;` e `TextMeshProUGUI scoreText;`.
   - In `OnEnable()` sottoscrivi `scoreChannel.OnEventRaised += OnScoreAdded;` e in `OnDisable()` rimuovi la sottoscrizione.
   - Nota che `ScoreHudController` **non ha nessun riferimento al Player né a `WeaponSystem`**!
3. Crea 3 cubi nella scena, assegna loro il Tag `"Target"` e il Layer `"Enemy"`.

### Checklist di Verifica Finale
- [ ] Premi Play, spara 30 proiettili in sequenza: nella Hierarchy il numero di `Bullet(Clone)` si stabilizza e vengono riutilizzati (`SetActive(true/false)`) senza nuove `Instantiate`.
- [ ] Apri **Window → Analysis → Profiler → CPU Usage** e filtra per `GC.Alloc`: sparando in modalità RaycastNonAlloc o ObjectPool, le allocazioni GC dei tuoi script devono essere **0 B** per frame.
- [ ] Disabilita e riabilita `ScoreHudController` durante il Play Mode: nessun `MissingReferenceException` e nessun doppio incremento del punteggio.
