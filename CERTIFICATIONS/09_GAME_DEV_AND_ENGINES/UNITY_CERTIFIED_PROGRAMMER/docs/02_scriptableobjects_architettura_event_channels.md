# 02 — ScriptableObjects Architecture, Event Channels & Design Patterns

## 1. Che cos'è uno `ScriptableObject`

Uno `ScriptableObject` è una classe base fornita da Unity (`UnityEngine.ScriptableObject`, che eredita da `UnityEngine.Object`) progettata per creare **contenitori di dati e logica indipendenti dalle istanze di `GameObject` e dalle Scene**.

A differenza dei `MonoBehaviour`:
- Non può essere attaccato a un `GameObject`.
- Vive come **asset** nel progetto (`.asset` nel folder `Assets/`) oppure può essere istanziato in memoria a runtime con `ScriptableObject.CreateInstance<T>()`.
- **Condivisione di memoria**: se 500 nemici referenziano lo stesso `EnemyStatsSO`, i dati (HP massimi, velocità, mesh, audio clip) vengono salvati **una sola volta in memoria**, invece di essere duplicati 500 volte nei Prefab/istanze!

```mermaid
flowchart LR
    SO[EnemyStatsSO.asset<br/>Memoria: 1 sola copia]
    E1[Enemy Instance 1] -->|Ref| SO
    E2[Enemy Instance 2] -->|Ref| SO
    E3[Enemy Instance 500] -->|Ref| SO
    UI[Enemy Codex UI] -->|Ref| SO
```

### Lifecycle di `ScriptableObject`
Uno `ScriptableObject` non ha `Update()`, `FixedUpdate()` o `Start()`. Ha solo:
- `Awake()`: chiamato alla creazione dell'asset o prima istanziazione.
- `OnEnable()`: chiamato quando l'asset viene caricato in memoria (o all'avvio del Play Mode).
- `OnDisable()`: chiamato quando l'asset esce di scope o viene scaricato.
- `OnDestroy()`: chiamato alla distruzione esplicita o chiusura dell'applicazione.
- `OnValidate()`: chiamato nell'Editor ogni volta che un valore viene modificato nell'Inspector (ottimo per validare range e vincoli).

> **Trappola d'esame (Persistenza in Editor vs Build)**:
> - **In Unity Editor**: le modifiche fatte a runtime (in Play Mode) sui campi serializzati di uno `ScriptableObject` **persistono anche dopo aver premuto Stop**!
> - **In una Build standalone**: le modifiche a runtime sui campi di uno `ScriptableObject` **NON vengono salvate su disco** e si resettano al riavvio del gioco. Per la persistenza su disco in build servono `JsonUtility` / file / `PlayerPrefs` / SQLite.

---

## 2. Architettura a `ScriptableObject`: Data Containers, Runtime Sets & Event Channels

Resa celebre dal talk di Ryan Hipple (*Unite Austin — Game Architecture with Scriptable Objects*), questa architettura elimina le dipendenze rigide tra Scene e sostituisce l'abuso di Singleton globali.

### Pattern 1: Shared Variable (`FloatVariableSO`)
Consente al Player di scrivere la propria salute in un asset `PlayerHealth.asset` e alla UI (anche in una scena additiva separata!) di leggerla senza conoscere l'esistenza del `Player`.

```csharp
using System;
using UnityEngine;

[CreateAssetMenu(fileName = "NewFloatVariable", menuName = "Architecture/Variables/Float Variable")]
public class FloatVariableSO : ScriptableObject
{
    [SerializeField] private float initialValue;

    // NonSerialized evita che il valore modificato in Play Mode sporchi l'asset nell'Editor!
    [NonSerialized] private float _runtimeValue;

    public event Action<float> OnValueChanged;

    public float Value
    {
        get => _runtimeValue;
        set
        {
            if (Mathf.Approximately(_runtimeValue, value)) return;
            _runtimeValue = value;
            OnValueChanged?.Invoke(_runtimeValue);
        }
    }

    private void OnEnable()
    {
        _runtimeValue = initialValue;
    }
}
```

### Pattern 2: Event Channels (Observer Pattern Disaccoppiato)
Invece di fare in modo che `PlayerHealth` conosca `HUDController`, `AudioManager` e `AchievementSystem`, tutti referenziano lo stesso asset `OnPlayerDamaged_Event.asset`.

```mermaid
sequenceDiagram
    participant P as PlayerHealth (Scene Gameplay)
    participant EC as FloatEventChannelSO (Asset)
    participant UI as HealthBarUI (Scene UI)
    participant SFX as AudioController (Scene Persistent)

    UI->>EC: OnEnable() -> OnEventRaised += UpdateBar
    SFX->>EC: OnEnable() -> OnEventRaised += PlayHitSound
    P->>EC: RaiseEvent(25f)
    EC->>UI: UpdateBar(25f)
    EC->>SFX: PlayHitSound(25f)
```

```csharp
using System;
using UnityEngine;

[CreateAssetMenu(fileName = "NewIntEventChannel", menuName = "Architecture/Events/Int Event Channel")]
public class IntEventChannelSO : ScriptableObject
{
    public event Action<int> OnEventRaised;

    public void RaiseEvent(int value)
    {
        OnEventRaised?.Invoke(value);
    }
}

// Listener MonoBehaviour sicuro contro memory leak
public class ScoreDisplay : MonoBehaviour
{
    [SerializeField] private IntEventChannelSO scoreChangedChannel;

    private void OnEnable()
    {
        if (scoreChangedChannel != null)
            scoreChangedChannel.OnEventRaised += HandleScoreChanged;
    }

    private void OnDisable()
    {
        if (scoreChangedChannel != null)
            scoreChangedChannel.OnEventRaised -= HandleScoreChanged;
    }

    private void HandleScoreChanged(int newScore)
    {
        Debug.Log($"Nuovo punteggio UI: {newScore}");
    }
}
```

### Pattern 3: Runtime Set (`RuntimeSetSO<T>`)
Permette di tracciare dinamicamente tutti gli oggetti attivi di un certo tipo (es. tutti i nemici nella scena) senza usare `FindObjectsByType<Enemy>()` (lentissimo e generatore di allocazioni).

```csharp
using System.Collections.Generic;
using UnityEngine;

public abstract class RuntimeSetSO<T> : ScriptableObject
{
    private readonly List<T> _items = new();
    public IReadOnlyList<T> Items => _items;

    public void Add(T item)
    {
        if (!_items.Contains(item)) _items.Add(item);
    }

    public void Remove(T item)
    {
        _items.Remove(item);
    }
}
```

---

## 3. Confronto Meccanismi di Comunicazione ed Eventi in Unity

| Meccanismo | Performance | Visibile in Inspector | Disaccoppiamento | Rischi Principali |
| :--- | :--- | :---: | :---: | :--- |
| **C# `event Action<T>`** | Massima (zero boxing) | No | Medio (serve ref al publisher) | Memory leak se non si fa `-=` in `OnDisable` |
| **`UnityEvent<T>`** | Media (usa Reflection/invocazione lenta) | Sì (drag-and-drop) | Alto tra oggetti stessa scena | Allocazioni GC, refactoring difficile |
| **SO Event Channel** | Alta (basato su `Action<T>`) | Sì (asset drag-and-drop) | Massimo (anche cross-scene) | Proliferazione di asset se non organizzati |
| **`SendMessage()` / `BroadcastMessage()`** | Pessima (Reflection basata su stringhe) | No | Alto ma fragile | Errori silenti per typo, lento: **evitare in produzione** |

---

## 4. Design Pattern Fondamentali in Unity

### 4.1 Singleton vs Service Locator vs Dependency Injection
Il **Singleton** è spesso usato per manager persistenti (`DontDestroyOnLoad`), ma introduce accoppiamento globale, difficoltà nei test unitari e problemi di ordine di inizializzazione.

```csharp
// Singleton minimale sicuro per Unity (quando strettamente giustificato)
public class AudioManager : MonoBehaviour
{
    public static AudioManager Instance { get; private set; }

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }
}
```
> **Nota d'esame**: `DontDestroyOnLoad(gameObject)` funziona **solo su GameObject radice** (senza parent). Se chiamato su un figlio, Unity emette un warning e l'oggetto verrà comunque distrutto al cambio scena.

### 4.2 Finite State Machine (State Pattern)
Invece di catene `if/else` o `switch` giganteschi in `Update()`, si incapsula ogni stato in una classe che implementa un'interfaccia `IState`.

```csharp
public interface IState
{
    void Enter();
    void Tick(float deltaTime);
    void FixedTick(float fixedDeltaTime);
    void Exit();
}

public class StateMachine
{
    public IState CurrentState { get; private set; }

    public void ChangeState(IState nextState)
    {
        if (CurrentState == nextState) return;
        CurrentState?.Exit();
        CurrentState = nextState;
        CurrentState?.Enter();
    }

    public void Tick(float dt) => CurrentState?.Tick(dt);
    public void FixedTick(float fdt) => CurrentState?.FixedTick(fdt);
}
```

### 4.3 Command Pattern (Undo/Redo, Input Buffering, Replay)
Incapsula un'azione come oggetto (`ICommand` con `Execute()` e `Undo()`). Usatissimo in giochi tattici a turni, editor in-game e sistemi di replay.

### 4.4 Strategy Pattern con `ScriptableObject`
Puoi definire una classe astratta `WeaponFireStrategySO : ScriptableObject` con metodo `public abstract void Fire(Transform muzzle);` e creare asset concreti `HitscanStrategySO`, `ProjectileStrategySO`, `ShotgunSpreadStrategySO`. I game designer possono cambiare il comportamento di un'arma semplicemente trascinando un asset nell'Inspector senza toccare il codice!

---

## 5. Gestione delle Scene (`SceneManager`)

- **Single Mode (`LoadSceneMode.Single`)**: scarica tutte le scene correnti e carica la nuova.
- **Additive Mode (`LoadSceneMode.Additive`)**: carica la nuova scena in aggiunta a quelle attive. Fondamentale per architetture moderne: una scena `PersistentCore` (Audio, Input, EventSystem, Camera), una `UI_HUD`, e scene di livello caricate/scaricate dinamicamente.
- **Caricamento Asincrono**: `SceneManager.LoadSceneAsync("Level2")` restituisce un `AsyncOperation` che permette barre di caricamento (`op.progress` arriva fino a `0.9f` se `op.allowSceneActivation = false`, poi attiva la scena quando viene impostato a `true`).

---

## 6. Riepilogo Trappole d'Esame (Capitolo 02)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Modificare campi serializzati di uno `ScriptableObject` in Play Mode | In Editor la modifica rimane salvata sull'asset; in Build si perde al riavvio | Usare `[NonSerialized]` per lo stato runtime e inizializzarlo in `OnEnable()` |
| `DontDestroyOnLoad` su un GameObject figlio | Fallisce con warning; viene distrutto al cambio scena | Chiamare solo su root GameObject (o fare `transform.SetParent(null)` prima) |
| Dimenticare `-=` su un Event Channel in `OnDisable` | L'asset SO mantiene vivo il delegato → memory leak e `MissingReferenceException` | Accoppiare sempre `+=` in `OnEnable` e `-=` in `OnDisable` |
| Usare `GameObject.Find` o `FindObjectOfType` in `Update` | Scansione lineare di tutta la scena → crollo del framerate | Usare `[SerializeField]`, Runtime Sets SO o caching in `Awake()` |
| Usare `SendMessage` per notificare danni | Lento (reflection), nessuna verifica a compile-time | Usare interfacce (`IDamageable`) o Event Channels |
