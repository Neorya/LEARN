# 01 — Architettura Unity, C# Internals, MonoBehaviour Lifecycle & Prefabs

## 1. Architettura Interna di Unity: Native C++ Core vs Managed C# Layer

Unity non è un motore scritto in C#: il suo core (rendering, fisica PhysX/Box2D, audio FMOD, serializzazione, gestione memoria nativa, asset loading) è scritto in **C++ altamente ottimizzato**. Gli script utente sono scritti in **C#** ed eseguiti in un runtime gestito (*Managed Layer*) che comunica con il motore nativo tramite chiamate *internal call* (Interop / marshalling).

```mermaid
flowchart TB
    subgraph Managed["Managed Layer (C# / .NET)"]
        A[Script Utente: MonoBehaviour / ScriptableObject]
        B[UnityEngine.dll Wrapper API]
        C[Garbage Collector: Boehm / Incremental GC]
    end
    subgraph Native["Native Core Engine (C++)"]
        D[Object Memory & Serialization]
        E[Rendering SRP / Graphics API]
        F[Physics: PhysX 3D / Box2D 2D]
        G[Audio / Animation / Scripting Bridge]
    end
    A --> B
    B <-->|P/Invoke & Internal Calls| G
    G --> D
    G --> E
    G --> F
    A -.-> C
```

### Mono vs IL2CPP (Scripting Backends)

| Caratteristica | Mono (JIT / AOT) | IL2CPP (Intermediate Language to C++) |
| :--- | :--- | :--- |
| **Compilazione** | C# → IL → JIT a runtime (o AOT limitato) | C# → IL → codice sorgente C++ → compilatore nativo (Clang/MSVC) |
| **Velocità di Build** | Molto veloce (ideale in sviluppo/iterazione) | Lenta (compilazione C++ completa) |
| **Performance Runtime** | Buona, ma inferiore su calcoli intensivi | Eccellente, ottimizzazioni C++ native |
| **Sicurezza / Reverse Engineering** | Facile decompilare assembly `.dll` | Molto più difficile (binario nativo) |
| **Piattaforme Obbligatorie** | Desktop dev, Android dev | iOS (Apple vieta JIT), WebGL, Console, Android 64-bit store |
| **Code Stripping** | Limitato | Aggressivo (`link.xml` necessario per Reflection) |

> **Trappola d'esame (Fake Null & `UnityEngine.Object`)**: Quando chiami `Destroy(obj)`, Unity distrugge immediatamente (a fine frame) la parte **C++ nativa**, ma il wrapper C# resta in memoria finché il GC non lo raccoglie. Per questo `UnityEngine.Object` fa l'override dell'operatore `==` in modo che `obj == null` restituisca `true` anche se il riferimento C# non è fisicamente `null`. **Mai usare `?.` (null-conditional) o `??` (null-coalescing) su `UnityEngine.Object`** (es. `myTransform?.position`), perché bypassano l'override di `==` e possono restituire un oggetto distrutto causando `MissingReferenceException`!

---

## 2. MonoBehaviour Execution Order e Lifecycle Completo

Comprendere l'ordine esatto di esecuzione degli eventi di `MonoBehaviour` è uno dei temi più testati in assoluto negli esami Unity Certified Associate e Professional.

```mermaid
flowchart TD
    A[Awake - Una sola volta, anche se componente disabilitato] --> B[OnEnable - Ogni volta che oggetto e componente sono attivi]
    B --> C[Start - Una sola volta, prima del primo Update, solo se abilitato]
    C --> D{Physics Loop - 0, 1 o N volte per frame}
    D -->|Ogni fixedDeltaTime| E[FixedUpdate]
    E --> F[Physics Simulation & OnTrigger/OnCollision]
    F --> D
    D --> G[Input Events]
    G --> H[Update - Una volta per frame]
    H --> I[Coroutines yield return null / WaitForSeconds]
    I --> J[Animation Update]
    J --> K[LateUpdate - Ideale per Camera Follow]
    K --> L[Rendering & WaitForEndOfFrame]
    L --> D
    L --> M[OnDisable - Quando disabilitato o prima di Destroy]
    M --> N[OnDestroy - A fine frame quando l'oggetto viene distrutto]
```

### Regole Critiche del Lifecycle

1. **`Awake()` vs `Start()`**:
   - `Awake()` viene chiamato quando l'istanza dello script viene caricata, **anche se il componente è disabilitato (`enabled = false`)**, purché il `GameObject` sia attivo nella gerarchia. È il posto corretto per inizializzare riferimenti interni (`GetComponent<T>()`).
   - `Start()` viene chiamato solo se il componente è abilitato, immediatamente prima del primo `Update()`. È il posto corretto per accedere a riferimenti esterni inizializzati in `Awake()` di altri oggetti.
   - **Nota**: `Awake()` di *tutti* gli oggetti nella scena viene eseguito prima di qualsiasi `Start()`.
2. **`OnEnable()` e `OnDisable()`**:
   - Vengono invocati **ogni volta** che l'oggetto/componente viene attivato/disattivato (es. Object Pooling!).
   - Sottoscrivi eventi C# (`event Action`) in `OnEnable()` e **disiscriviti sempre in `OnDisable()`** per prevenire memory leak e `MissingReferenceException`.
3. **`FixedUpdate()` vs `Update()` vs `LateUpdate()`**:
   - `FixedUpdate()`: timestep fisso (`Time.fixedDeltaTime`, default `0.02s` = 50 Hz). Usato per manipolare forze/velocità su `Rigidbody`.
   - `Update()`: timestep variabile (`Time.deltaTime`). Usato per input polling, timer, movimento non fisico, logica di gameplay.
   - `LateUpdate()`: eseguito dopo tutti gli `Update()` e dopo l'aggiornamento delle animazioni. Classico caso d'uso: **Camera Follow** (per seguire la posizione finale del personaggio senza jitter).
4. **Ordine tra script diversi**:
   - Di default è **non deterministico**. Si può forzare tramite `Project Settings -> Script Execution Order` oppure con l'attributo `[DefaultExecutionOrder(-100)]` (valori negativi eseguono prima, positivi dopo).
5. **Costruttori C# in `MonoBehaviour`**:
   - **Non usare mai** il costruttore `public MyScript()` in un `MonoBehaviour` per logica di gioco o chiamate Unity API: Unity può invocare il costruttore su thread secondari durante la serializzazione nell'Editor. Usa `Awake()` o `Reset()`.

---

## 3. Coroutines vs Async/Await (`Awaitable` in Unity 6)

Le **Coroutines** in Unity non sono multithreaded: girano sul **Main Thread** e sfruttano gli iteratori C# (`IEnumerator`) per sospendere l'esecuzione tra un frame e l'altro.

```csharp
using System.Collections;
using UnityEngine;

public class DamageOverTime : MonoBehaviour
{
    // Caching degli YieldInstruction per evitare allocazioni GC ad ogni iterazione!
    private static readonly WaitForSeconds TickWait = new WaitForSeconds(0.5f);
    private Coroutine _dotCoroutine;

    public void StartBurn(int ticks, float damagePerTick)
    {
        if (_dotCoroutine != null)
            StopCoroutine(_dotCoroutine);

        _dotCoroutine = StartCoroutine(BurnRoutine(ticks, damagePerTick));
    }

    private IEnumerator BurnRoutine(int ticks, float damagePerTick)
    {
        for (int i = 0; i < ticks; i++)
        {
            ApplyDamage(damagePerTick);
            yield return TickWait; // Zero GC allocation grazie al caching
        }
        _dotCoroutine = null;
    }

    private void ApplyDamage(float amount)
    {
        Debug.Log($"Danno da bruciatura: {amount}");
    }

    private void OnDisable()
    {
        // Le coroutine si fermano automaticamente quando il GameObject diventa inattivo,
        // ma azzeriamo il riferimento per coerenza di stato.
        _dotCoroutine = null;
    }
}
```

### Confronto Coroutines vs `async/await`

| Aspetto | Coroutines (`IEnumerator`) | `async/await` (`Task` / Unity 6 `Awaitable`) |
| :--- | :--- | :--- |
| **Thread** | Sempre Main Thread | Main Thread (default) o Background Thread (`Task.Run` / `Awaitable.BackgroundThreadAsync()`) |
| **Valore di ritorno** | Nessuno (servono callback `Action<T>`) | Nativo (`Task<T>` / `Awaitable<T>`) |
| **Gestione Eccezioni** | `try/catch` vietato attorno a `yield return` | `try/catch/finally` completo |
| **Ciclo di vita** | Si ferma se il `GameObject` è disattivato/distrutto | Continua anche dopo `Destroy` se non si passa `destroyCancellationToken`! |
| **Allocazioni GC** | Alloca stato iteratore + eventuali `new WaitForSeconds()` | `Task` alloca su heap; `Awaitable` (Unity 6) e `UniTask` sono pooled/zero-alloc |

> **Best Practice Esame**: Per interrompere una coroutine in modo sicuro e performante, salva il riferimento `Coroutine` restituito da `StartCoroutine(...)` e chiama `StopCoroutine(_ref)`. Non mescolare `StartCoroutine("MethodName")` (stringa) con `StopCoroutine(IEnumerator)`: funzionano solo se usati in coppia coerente, e le stringhe usano reflection!

---

## 4. Serializzazione in Unity

Unity usa un serializzatore nativo C++ velocissimo ma con regole molto precise, diverse dalla serializzazione `.NET`.

### Regole di Serializzazione
Un campo viene serializzato da Unity (e salvato in scene/prefab + visibile nell'Inspector) solo se:
1. È `public` OPPURE ha l'attributo `[SerializeField]`.
2. Non è `static`, `const`, né `readonly`.
3. Il suo tipo è serializzabile:
   - Tipi primitivi (`int`, `float`, `bool`, `string`), `enum`, tipi Unity (`Vector3`, `Color`, `Quaternion`, `LayerMask`, `AnimationCurve`, `Gradient`).
   - Classi che ereditano da `UnityEngine.Object` (serializzate **per riferimento**).
   - Classi/struct custom marcate con `[System.Serializable]` (serializzate **per valore**, inline, senza supporto a polimorfismo a meno di usare `[SerializeReference]`).
   - `T[]` e `List<T>` dove `T` è serializzabile. **Attenzione**: `Dictionary<K,V>` e array multidimensionali `T[,]` **NON** sono serializzabili nativamente!

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
[DisallowMultipleComponent]
public class WeaponConfig : MonoBehaviour, ISerializationCallbackReceiver
{
    [Header("Statistiche Base")]
    [SerializeField, Range(1f, 500f)] private float baseDamage = 25f;
    [SerializeField, Tooltip("Colpi al secondo")] private float fireRate = 8f;

    [Header("Dizionario Serializzato Manualmente")]
    [SerializeField] private List<string> statKeys = new();
    [SerializeField] private List<float> statValues = new();

    public Dictionary<string, float> Stats { get; private set; } = new();

    // Auto-property serializzata usando field:
    [field: SerializeField] public bool IsAutomatic { get; private set; } = true;

    public void OnBeforeSerialize()
    {
        statKeys.Clear();
        statValues.Clear();
        foreach (var kvp in Stats)
        {
            statKeys.Add(kvp.Key);
            statValues.Add(kvp.Value);
        }
    }

    public void OnAfterDeserialize()
    {
        Stats.Clear();
        int count = Mathf.Min(statKeys.Count, statValues.Count);
        for (int i = 0; i < count; i++)
        {
            Stats[statKeys[i]] = statValues[i];
        }
    }
}
```

### Attributi Chiave per l'Esame
- `[SerializeField]`: espone campi `private`/`protected` all'Inspector mantenendo l'incapsulamento OOP.
- `[HideInInspector]`: mantiene un campo `public` serializzato ma lo nasconde nell'Inspector.
- `[NonSerialized]`: impedisce la serializzazione di un campo `public`.
- `[SerializeReference]`: abilita la serializzazione polimorfica (interfacce/classi astratte) e i riferimenti condivisi su classi non-`UnityEngine.Object`.
- `[RequireComponent(typeof(T))]`: aggiunge automaticamente il componente `T` quando lo script viene attaccato a un `GameObject` e impedisce di rimuoverlo.
- `[ExecuteAlways]`: esegue `Awake`, `Update`, ecc. anche in Edit Mode.

---

## 5. Prefabs, Nested Prefabs e Prefab Variants

Il sistema di **Prefab** è la spina dorsale del workflow di produzione in Unity.

- **Prefab Asset**: un template serializzato su disco (`.prefab`) contenente una gerarchia di `GameObject` e componenti.
- **Prefab Instance**: un'istanza nella scena collegata al Prefab Asset. Le proprietà modificate sull'istanza sono salvate come **Overrides** (in grassetto con barra blu nell'Inspector) e possono essere applicate al Prefab (*Apply*) o ripristinate (*Revert*).
- **Nested Prefabs**: un Prefab può contenere al suo interno altri Prefab (es. `Vehicle.prefab` contiene 4 istanze di `Wheel.prefab`). Modificare `Wheel.prefab` aggiorna automaticamente tutte le ruote di tutti i veicoli.
- **Prefab Variants**: ereditarietà tra Prefab (es. `EnemyBase.prefab` → `EnemyFireVariant.prefab` e `EnemyIceVariant.prefab`). La variante eredita tutte le modifiche strutturali del base prefab mantenendo i propri override (materiali, statistiche, componenti extra).

> **Trappola d'esame**: Se chiami `PrefabUtility.UnpackPrefabInstance` (o *Unpack* nell'Editor), recidi il collegamento tra l'istanza e l'asset. *Unpack* scollega solo la radice mantenendo i Nested Prefabs collegati; *Unpack Completely* scollega ricorsivamente l'intera gerarchia.

---

## 6. Riepilogo Trappole d'Esame (Capitolo 01)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Usare `obj?.DoSomething()` su `MonoBehaviour` | Bypassa l'override `==` di `UnityEngine.Object`, rischia `MissingReferenceException` | Usare `if (obj != null) obj.DoSomething();` |
| Accedere a un altro componente in `Awake()` | L'altro oggetto potrebbe non aver ancora eseguito il proprio `Awake()` | Inizializza te stesso in `Awake()`, leggi gli altri in `Start()` |
| Serializzare un `Dictionary<K,V>` con `[SerializeField]` | Unity lo ignora silenziosamente | Usare `List<KeyValuePairStruct>` o `ISerializationCallbackReceiver` |
| `GameObject.SetActive(false)` con Coroutine attiva | La coroutine viene terminata permanentemente e non riprende con `SetActive(true)` | Riavviare la coroutine in `OnEnable()` se necessario |
| Modificare `MonoBehaviour` nel costruttore C# | Chiamato su thread di serializzazione in Editor → crash/eccezioni | Usare `Awake()` / `OnEnable()` / `Reset()` |
