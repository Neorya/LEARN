# 05 — Ottimizzazione, Profiler, Object Pooling, Addressables, DOTS/ECS & Netcode

## 1. Unity Profiler e Analisi delle Performance

La regola fondamentale dell'ottimizzazione in Unity è: **non ottimizzare mai alla cieca — misura sempre prima con il Profiler su target hardware reale (Development Build)**.

### Come Capire se Sei CPU-Bound o GPU-Bound
- **`Gfx.WaitForPresentOnGfxThread`** alto sul Main Thread: la CPU sta aspettando la GPU → sei **GPU-Bound** (troppi poligoni, shader pesanti, overdraw, risoluzione alta).
- **`WaitForTargetFPS`**: VSync attivo (il gioco è già al framerate target, tempo libero).
- **`PlayerLoop` / `BehaviourUpdate` / `Physics.Processing` / `GC.Collect`** alti: sei **CPU-Bound**.
- **Deep Profiling**: instrumenta ogni singolo metodo C#. Utile per individuare hotspot precisi, ma introduce enorme overhead (non usare per misurare gli FPS assoluti; usa invece `Profiler.BeginSample("MyBlock")` / `Profiler.EndSample()`).
- **Memory Profiler (Package)**: permette di scattare snapshot della memoria (Managed Heap vs Native C++ Memory — Texture, Mesh, Audio, RenderTextures) e confrontarli (*Diff*) per trovare memory leak.

---

## 2. GC Allocations e Zero-Allocation C#

Unity utilizza il **Boehm-Demers-Weiser Garbage Collector** (con modalità **Incremental GC** per spalmare il lavoro su più frame). È un GC **non-compattante** e **non-generazionale**: ogni allocazione su Heap in `Update()` provoca prima o poi spike di framerate (`GC.Collect`).

### Fonti Comuni di Allocazioni GC (e come eliminarle)

| Anti-Pattern (Alloca GC!) | Alternativa Zero-Allocation |
| :--- | :--- |
| `if (other.tag == "Enemy")` (alloca una stringa ad ogni chiamata) | `if (other.CompareTag("Enemy"))` |
| `string s = "HP: " + hp;` in `Update` | `StringBuilder` riutilizzato o aggiornamento solo su evento `OnHealthChanged` |
| `Physics.RaycastAll(...)` / `OverlapSphere(...)` | `Physics.RaycastNonAlloc(...)` / `OverlapSphereNonAlloc(...)` |
| `GetComponents<T>()` (crea un nuovo array) | `GetComponents<T>(List<T> results)` con lista pre-allocata |
| `yield return new WaitForSeconds(1f);` in loop | Caching in `private static readonly WaitForSeconds Wait1s = new(1f);` |
| `LINQ` (`list.Where(...).ToList()`) in hot paths | Cicli `for` classici (evitano enumeratori boxed e chiusure lambda) |
| Lambda che catturano variabili locali in `Update` | Metodi istanza o `static` lambda (`static x => ...`) |
| `Camera.main` in Unity < 2020.2 (usava `FindGameObjectsWithTag`) | Cached in `Awake()` (dalla 2020.2 è cachato internamente, ma il caching locale resta best practice) |

---

## 3. Object Pooling (`UnityEngine.Pool.ObjectPool<T>`)

Chiamare continuamente `Instantiate()` e `Destroy()` (es. proiettili, particelle, nemici) causa frammentazione della memoria e picchi GC. Dal 2021 LTS Unity fornisce `UnityEngine.Pool.ObjectPool<T>` integrato.

```csharp
using UnityEngine;
using UnityEngine.Pool;

public class BulletPoolManager : MonoBehaviour
{
    [SerializeField] private Bullet bulletPrefab;
    [SerializeField] private int defaultCapacity = 50;
    [SerializeField] private int maxPoolSize = 200;

    private IObjectPool<Bullet> _pool;

    private void Awake()
    {
        _pool = new ObjectPool<Bullet>(
            createFunc: () =>
            {
                Bullet b = Instantiate(bulletPrefab);
                b.SetPool(_pool);
                return b;
            },
            actionOnGet: b => b.gameObject.SetActive(true),
            actionOnRelease: b => b.gameObject.SetActive(false),
            actionOnDestroy: b => Destroy(b.gameObject),
            collectionCheck: true, // In dev lancia eccezione se rilasci 2 volte lo stesso oggetto
            defaultCapacity: defaultCapacity,
            maxSize: maxPoolSize
        );
    }

    public Bullet SpawnBullet(Vector3 pos, Quaternion rot)
    {
        Bullet b = _pool.Get();
        b.transform.SetPositionAndRotation(pos, rot);
        b.ResetVelocity(); // Fondamentale resettare lo stato fisico!
        return b;
    }
}
```

---

## 4. Addressables Asset System (`com.unity.addressables`)

In Unity tradizionale, la cartella `Resources/` è **fortemente sconsigliata in produzione** (aumenta i tempi di avvio, include tutto nella build finale, non permette patch remote). **Addressables** è lo standard moderno costruito sopra gli `AssetBundle`.

### Concetti Chiave
- **Address**: chiave logica indipendente dal percorso fisico (locale o CDN remoto).
- **AssetReference / `AssetReferenceT<T>`**: riferimento serializzabile nell'Inspector che **non carica l'asset in memoria automaticamente** con la scena (a differenza di un riferimento diretto `GameObject`/`Texture2D`).
- **Reference Counting**: ogni `LoadAssetAsync` incrementa il contatore interno; devi **sempre** chiamare `Addressables.Release(handle)` (o `Addressables.ReleaseInstance(go)`) quando l'asset non serve più, altrimenti l'AssetBundle resta bloccato in RAM!

```csharp
using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.ResourceManagement.AsyncOperations;

public class DynamicEnemySpawner : MonoBehaviour
{
    [SerializeField] private AssetReferenceGameObject enemyAssetRef;
    private AsyncOperationHandle<GameObject> _loadHandle;

    public async void SpawnEnemyAsync(Vector3 position)
    {
        _loadHandle = Addressables.LoadAssetAsync<GameObject>(enemyAssetRef);
        GameObject prefab = await _loadHandle.Task;

        if (_loadHandle.Status == AsyncOperationStatus.Succeeded)
        {
            Instantiate(prefab, position, Quaternion.identity);
        }
    }

    private void OnDestroy()
    {
        if (_loadHandle.IsValid())
        {
            Addressables.Release(_loadHandle);
        }
    }
}
```

---

## 5. DOTS (Data-Oriented Technology Stack): ECS, Job System e Burst

La programmazione orientata agli oggetti (OOP) tradizionale sparge i `MonoBehaviour` casualmente nell'heap causando **CPU Cache Misses**. **DOTS** applica il *Data-Oriented Design* disponendo i dati contiguamente in memoria (Chunks da 16 KB) e sfruttando tutti i core della CPU.

```mermaid
flowchart LR
    subgraph DOTS["Unity DOTS Stack"]
        ECS["Entities (ECS)<br/>Archetypes & 16KB Chunks"]
        JOBS["C# Job System<br/>Multithreading Lock-Free & Safety System"]
        BURST["Burst Compiler<br/>LLVM -> Codice Nativo SIMD (AVX/NEON)"]
    end
    ECS --> JOBS --> BURST
```

- **Entity**: un semplice ID leggero (nessuna logica, nessun dato proprio).
- **Component (`IComponentData`)**: `struct` unmanaged contenente **solo dati** (es. `float Speed;`).
- **System (`ISystem`)**: logica pura che itera su tutte le Entity che possiedono un determinato set di Component (Archetype).
- **C# Job System (`IJob`, `IJobParallelFor`, `IJobEntity`)**: esegue calcoli sui Worker Threads usando `NativeArray<T>` (memoria nativa unmanaged, **zero GC**). **Obbligo**: ogni `NativeArray` deve essere liberato con `.Dispose()` (altrimenti memory leak nativo rilevato dal Safety System).
  - `Allocator.Temp`: valido 1 frame, velocissimo.
  - `Allocator.TempJob`: valido fino a 4 frame, ideale per Job.
  - `Allocator.Persistent`: durata illimitata, più lento ad allocare.
- **Burst Compiler (`[BurstCompile]`)**: compila il C# HPC# in codice macchina altamente vettorizzato **SIMD**.

---

## 6. Netcode for GameObjects (NGO)

**Netcode for GameObjects** è la soluzione multiplayer high-level ufficiale di Unity, basata su architettura **Server-Authoritative** (Dedicated Server o Host = Server + Client locale).

### Componenti Fondamentali
- **`NetworkManager`**: gestisce connessione, trasporto (`UnityTransport` su UDP), lista dei Network Prefabs e spawn dei player.
- **`NetworkObject`**: identifica univocamente un GameObject sulla rete (obbligatorio su ogni oggetto sincronizzato).
- **`NetworkBehaviour`**: classe base per script di rete (espone `IsServer`, `IsClient`, `IsHost`, `IsOwner`, `OnNetworkSpawn()`, `OnNetworkDespawn()`).
- **`NetworkVariable<T>`**: sincronizza automaticamente lo stato dal **Server (o Owner)** ai Client (anche per *Late Joiners*!). Supporta solo tipi unmanaged/serializzabili (`INetworkSerializable`).
- **RPCs (`[Rpc(SendTo.Server)]`, `[Rpc(SendTo.ClientsAndHost)]` in NGO 1.8+/2.0; o legacy `[ServerRpc]` / `[ClientRpc]`)**: invocano metodi remoti per eventi istantanei (sparo, suono, animazione).

```csharp
using Unity.Netcode;
using UnityEngine;

public class NetworkedPlayerHealth : NetworkBehaviour
{
    // Solo il Server puo' scrivere; tutti possono leggere
    public NetworkVariable<int> CurrentHealth = new NetworkVariable<int>(
        100,
        NetworkVariableReadPermission.Everyone,
        NetworkVariableWritePermission.Server
    );

    public override void OnNetworkSpawn()
    {
        CurrentHealth.OnValueChanged += OnHealthChanged;
    }

    public override void OnNetworkDespawn()
    {
        CurrentHealth.OnValueChanged -= OnHealthChanged;
    }

    private void OnHealthChanged(int previousValue, int newValue)
    {
        Debug.Log($"[Client {NetworkManager.Singleton.LocalClientId}] HP: {previousValue} -> {newValue}");
    }

    // Il Client richiede al Server di applicare un danno (Server-Authoritative!)
    [Rpc(SendTo.Server)]
    public void RequestTakeDamageRpc(int amount)
    {
        if (amount <= 0) return;
        CurrentHealth.Value = Mathf.Max(0, CurrentHealth.Value - amount);
    }
}
```

> **Trappola d'esame (NGO Lifecycle)**: In un `NetworkBehaviour`, **non inizializzare la logica di rete in `Awake()` o `Start()`** (i flag `IsOwner` e `IsServer` potrebbero non essere ancora validi!). Usa sempre `public override void OnNetworkSpawn()` e pulisci in `OnNetworkDespawn()`.

---

## 7. Riepilogo Trappole d'Esame (Capitolo 05)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Usare `Resources.Load()` in produzione | Gonfia la build, rallenta lo startup, nessun controllo granulare RAM | Usare **Addressables** con `AssetReference` e `Release()` |
| Dimenticare `.Dispose()` su `NativeArray<T>` | Memory leak in memoria nativa C++ (il GC non lo gestisce) | Chiamare sempre `.Dispose()` o usare `using var arr = new NativeArray<...>` |
| Dimenticare di resettare velocità/stato in `ObjectPool` | Il proiettile riutilizzato eredita la velocità o i trail del lancio precedente | Resettare `linearVelocity`/`angularVelocity` e stato in `actionOnGet` |
| Usare `IsOwner` in `Start()` di un `NetworkBehaviour` | Può restituire `false` prima dello spawn di rete | Usare `OnNetworkSpawn()` |
| Modificare `NetworkVariable<T>` lato Client con `WritePermission.Server` | Lancia `InvalidOperationException` | Inviare un `[Rpc(SendTo.Server)]` affinché il Server aggiorni la variabile |
