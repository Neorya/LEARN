# 03 — Fisica 2D/3D, Raycasting, New Input System & Animation / Blend Trees

## 1. Motori Fisici: PhysX (3D) e Box2D (2D)

Unity integra due motori fisici completamente separati: **NVIDIA PhysX** per il 3D (`Rigidbody`, `Collider`, `Physics`) e **Box2D** per il 2D (`Rigidbody2D`, `Collider2D`, `Physics2D`). **I collider 2D e 3D non interagiscono mai tra loro.**

### `FixedUpdate` vs `Update` e Timestep Fisico
- `Update()` dipende dal framerate (es. 30, 60, 144 FPS) ed usa `Time.deltaTime`.
- `FixedUpdate()` gira a intervalli fissi (`Time.fixedDeltaTime`, default `0.02s` = 50 Hz) per garantire simulazioni deterministiche e stabili.
- **Spiral of Death**: se un frame dura troppo (es. 0.5s), Unity dovrebbe eseguire 25 `FixedUpdate` per recuperare, rallentando ulteriormente il frame successivo. Per evitarlo, `Time.maximumDeltaTime` (*Maximum Allowed Timestep*, default `0.333s`) limita il tempo massimo simulato in un singolo frame.

> **Regola d'oro per l'Esame**: Leggi l'input del giocatore in `Update()` (o tramite eventi del New Input System), salvalo in una variabile di stato, e applica forze/velocità al `Rigidbody` in `FixedUpdate()`. Mai leggere `Input.GetKeyDown()` in `FixedUpdate()`, perché l'input dura un solo frame di `Update` e potrebbe essere perso o letto due volte!

### Tipi di Collider e Rigidbody

| Configurazione | Comportamento | Caso d'uso |
| :--- | :--- | :--- |
| **Static Collider** (Solo `Collider`, no `Rigidbody`) | Immobile; ottimizzato nell'albero spaziale di PhysX | Pavimenti, muri, terreno. **Mai spostarne il `Transform` a runtime** (forza il rebuild dell'albero fisico!) |
| **Dynamic Rigidbody** (`Rigidbody` con `isKinematic = false`) | Governato da gravità, forze e collisioni | Player fisico, casse, proiettili, veicoli |
| **Kinematic Rigidbody** (`Rigidbody` con `isKinematic = true`) | Non influenzato da gravità/forze, ma può spingere Dynamic Rigidbody | Piattaforme mobili, porte animate. Spostalo con `rb.MovePosition()` in `FixedUpdate()` |

### ForceMode, Interpolation & Collision Detection
- **`ForceMode`**:
  - `Force`: forza continua, considera la massa ($F = ma$). Usata in `FixedUpdate`.
  - `Acceleration`: accelerazione continua, ignora la massa.
  - `Impulse`: impulso istantaneo (salto, esplosione), considera la massa.
  - `VelocityChange`: cambio istantaneo di velocità, ignora la massa.
- **Interpolation**: `Interpolate` smussa la posizione visiva tra due tick di `FixedUpdate` usando il frame precedente (elimina lo stuttering a 144 Hz quando la fisica gira a 50 Hz).
- **Collision Detection**:
  - `Discrete`: default, controlla sovrapposizioni solo al tick fisico (oggetti veloci possono attraversare muri sottili — *tunneling*).
  - `Continuous` / `Continuous Dynamic`: sweep continuo contro statici/dinamici (costoso).
  - `Continuous Speculative`: miglior compromesso performance/precisione per oggetti veloci e rotanti.

### Matrice Trigger vs Collision
Affinché avvenga `OnCollisionEnter` o `OnTriggerEnter`:
1. Entrambi gli oggetti devono avere un `Collider`.
2. **Almeno uno dei due deve avere un `Rigidbody`**.
3. Per `OnTriggerEnter`, almeno uno dei due collider deve avere `isTrigger = true`.
4. Per `OnCollisionEnter`, nessuno dei due deve essere `isTrigger` e almeno uno deve essere un Rigidbody **non-kinematic** (Dynamic).

---

## 2. Raycasting, LayerMask Bitwise e `NonAlloc` APIs

Il **Raycasting** lancia un raggio matematico nello spazio per rilevare intersezioni con i Collider.

```csharp
using UnityEngine;

public class WeaponRaycast : MonoBehaviour
{
    [SerializeField] private LayerMask hittableLayers; // Configurabile da Inspector
    [SerializeField] private float maxRange = 100f;

    // Buffer pre-allocato per zero GC allocations
    private readonly RaycastHit[] _hitBuffer = new RaycastHit[8];

    public void FireSingle(Transform muzzle)
    {
        Ray ray = new Ray(muzzle.position, muzzle.forward);

        // QueryTriggerInteraction.Ignore evita di colpire volumi trigger invisibili
        if (Physics.Raycast(ray, out RaycastHit hit, maxRange, hittableLayers, QueryTriggerInteraction.Ignore))
        {
            Debug.Log($"Colpito {hit.collider.name} a distanza {hit.distance:F2}m");
        }
    }

    public void FirePiercing(Transform muzzle)
    {
        Ray ray = new Ray(muzzle.position, muzzle.forward);
        // RaycastNonAlloc NON alloca un nuovo array su heap ad ogni chiamata (a differenza di RaycastAll)
        int hitCount = Physics.RaycastNonAlloc(ray, _hitBuffer, maxRange, hittableLayers);

        for (int i = 0; i < hitCount; i++)
        {
            Debug.Log($"Penetrato: {_hitBuffer[i].collider.name}");
        }
    }

    // Esempio costruzione LayerMask via codice (Bitwise Shift!)
    public static int CreateMaskForLayers(string layerA, string layerB)
    {
        int maskA = 1 << LayerMask.NameToLayer(layerA);
        int maskB = 1 << LayerMask.NameToLayer(layerB);
        return maskA | maskB; // Operatore OR bitwise per combinare i layer
    }
}
```

> **Trappola d'esame (`LayerMask` vs `Layer Index`)**: `LayerMask.NameToLayer("Enemy")` restituisce un **indice** da `0` a `31` (es. `8`), **NON** una bitmask! Se passi `8` a `Physics.Raycast`, stai passando la bitmask binaria `00001000` che corrisponde al layer `3`, non al layer `8`! Devi sempre usare `1 << LayerMask.NameToLayer("Enemy")` oppure `LayerMask.GetMask("Enemy", "Wall")`.

---

## 3. New Input System (`com.unity.inputsystem`)

Il New Input System sostituisce il vecchio `UnityEngine.Input` (polling rigido) con un'architettura **event-driven, multi-dispositivo e rimappabile**.

```mermaid
flowchart LR
    DEV[Hardware: Keyboard / Gamepad / Touch] --> BIND[Bindings & Control Schemes]
    BIND --> ACT[InputAction: Move, Jump, Fire]
    ACT --> MAP[InputActionMap: Gameplay / UI]
    MAP --> ASSET[InputActionAsset .inputactions]
    ASSET --> CS[C# Generated Class / PlayerInput]
```

### Fasi di un'InputAction
Ogni azione attraversa 3 callback principali:
1. **`started`**: l'input è iniziato (es. tasto premuto).
2. **`performed`**: l'azione soddisfa la sua Interaction (es. `Hold` completato, `Tap`, oppure cambio di valore su `Value` action).
3. **`canceled`**: l'input è terminato (es. tasto rilasciato o `Hold` interrotto prima del tempo).

```csharp
using UnityEngine;
using UnityEngine.InputSystem;

public class PlayerInputHandler : MonoBehaviour
{
    private PlayerControls _controls; // Classe C# generata dall'InputActionAsset
    public Vector2 MoveInput { get; private set; }
    public bool JumpRequested { get; private set; }

    private void Awake()
    {
        _controls = new PlayerControls();
    }

    private void OnEnable()
    {
        _controls.Gameplay.Enable();
        _controls.Gameplay.Move.performed += OnMove;
        _controls.Gameplay.Move.canceled += OnMove;
        _controls.Gameplay.Jump.performed += OnJump;
    }

    private void OnDisable()
    {
        _controls.Gameplay.Move.performed -= OnMove;
        _controls.Gameplay.Move.canceled -= OnMove;
        _controls.Gameplay.Jump.performed -= OnJump;
        _controls.Gameplay.Disable();
    }

    private void OnMove(InputAction.CallbackContext ctx)
    {
        MoveInput = ctx.ReadValue<Vector2>();
    }

    private void OnJump(InputAction.CallbackContext ctx)
    {
        JumpRequested = true;
    }

    public void ConsumeJump() => JumpRequested = false;
}
```

### `PlayerInput` Notification Behaviors
- **Send Messages / Broadcast Messages**: lento (reflection), solo per prototipi rapidi.
- **Invoke Unity Events**: comodo in Inspector, discreto per progetti medi.
- **Invoke C# Events** (o classe C# generata direttamente): massima performance e type-safety (consigliato in produzione e all'esame Professional).

---

## 4. Animation System: Animator, Blend Trees, Layers e IK

Unity usa **Mecanim**, un sistema di animazione basato su **State Machines** e **Retargeting Humanoid** tramite **Avatar**.

### Componenti Chiave
- **Animation Clip (`.anim`)**: curve di animazione per proprietà (Transform, BlendShapes, materiali).
- **Animator Controller (`.controller`)**: macchina a stati finiti con parametri (`Float`, `Int`, `Bool`, `Trigger`) e transizioni.
- **Avatar**: mappa le ossa di uno scheletro 3D su uno scheletro umanoide standardizzato, permettendo di riutilizzare la stessa animazione su personaggi con proporzioni diverse.
- **Root Motion**: applica lo spostamento integrato nell'Animation Clip direttamente al `Transform` (o `Rigidbody` via `OnAnimatorMove()`). Disabilitalo se il movimento è controllato interamente via codice.

### Blend Trees (1D e 2D)
I **Blend Trees** mescolano fluidamente più animazioni in base a uno o due parametri `Float`:
- **1D Blend Tree**: un solo parametro (es. `Speed` da `0.0` Idle → `0.5` Walk → `1.0` Run).
- **2D Simple Directional / Freeform Directional / Freeform Cartesian**: due parametri (es. `VelocityX`, `VelocityZ`) per locomozione strafe in 8 direzioni.

### Animation Layers e Avatar Masks
Permettono di riprodurre animazioni indipendenti su parti diverse del corpo (es. Base Layer gestisce gambe/corsa; UpperBody Layer con `AvatarMask` solo su busto/braccia gestisce ricarica arma, con Blending `Override` o `Additive`).

### Ottimizzazione Animator: `Animator.StringToHash`
Passare stringhe a `animator.SetFloat("Speed", speed)` ad ogni frame calcola l'hash della stringa ripetutamente. In produzione (e all'esame!) si fa sempre il caching dell'hash in campi `static readonly int`:

```csharp
using UnityEngine;

public class CharacterAnimator : MonoBehaviour
{
    [SerializeField] private Animator animator;

    // Hashing una sola volta a caricamento classe
    private static readonly int SpeedHash = Animator.StringToHash("Speed");
    private static readonly int JumpTriggerHash = Animator.StringToHash("Jump");
    private static readonly int IsGroundedHash = Animator.StringToHash("IsGrounded");

    public void UpdateLocomotion(float normalizedSpeed, bool isGrounded)
    {
        // dampTime (0.1f) smussa le transizioni nel Blend Tree
        animator.SetFloat(SpeedHash, normalizedSpeed, 0.1f, Time.deltaTime);
        animator.SetBool(IsGroundedHash, isGrounded);
    }

    public void TriggerJump() => animator.SetTrigger(JumpTriggerHash);
}
```

> **Trappola d'esame (`Has Exit Time` nelle transizioni)**: Se una transizione da `Run` a `Jump` ha `Has Exit Time` spuntato, il personaggio aspetterà la fine del ciclo di corsa prima di saltare (input lag percepito!). Per transizioni reattive guidate da input, **disabilita sempre `Has Exit Time`**.

---

## 5. Riepilogo Trappole d'Esame (Capitolo 03)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Spostare un `Collider` senza `Rigidbody` via `transform.position` | Forza PhysX a ricostruire l'albero statico ad ogni frame (crollo CPU) | Aggiungere `Rigidbody` con `isKinematic = true` e usare `rb.MovePosition()` |
| Passare `LayerMask.NameToLayer("Enemy")` a `Physics.Raycast` | È un indice (0..31), non una bitmask! | Usare `1 << LayerMask.NameToLayer("Enemy")` o `LayerMask.GetMask("Enemy")` |
| Leggere `Input.GetKeyDown` in `FixedUpdate` | Perdita di input o doppia attivazione | Leggere input in `Update` / New Input System events, applicare fisica in `FixedUpdate` |
| Usare `Physics.RaycastAll` in `Update` | Alloca un nuovo array `RaycastHit[]` su heap ogni frame (GC spike) | Usare `Physics.RaycastNonAlloc` con buffer pre-allocato |
| Lasciare `Has Exit Time` attivo sulle transizioni di input | Ritardo visibile prima che parta l'animazione di salto/attacco | Disabilitare `Has Exit Time` sulle transizioni reattive |
