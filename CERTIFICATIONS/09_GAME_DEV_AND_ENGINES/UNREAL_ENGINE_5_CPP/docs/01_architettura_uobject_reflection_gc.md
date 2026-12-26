# 01 — Architettura `UObject`/`AActor`/`UActorComponent`, Reflection System & Garbage Collection

## 1. Gerarchia Fondamentale di Unreal Engine 5

A differenza del C++ standard, Unreal Engine 5 costruisce sopra il linguaggio un proprio **Object Model** dotato di Reflection a runtime, serializzazione automatica, replicazione di rete e Garbage Collection.

```mermaid
classDiagram
    class UObject {
        +GetClass() UClass*
        +GetOuter() UObject*
        +MarkAsGarbage()
    }
    class AActor {
        +RootComponent USceneComponent*
        +BeginPlay()
        +Tick(float DeltaTime)
        +EndPlay()
        +Destroy()
    }
    class UActorComponent {
        +GetOwner() AActor*
        +BeginPlay()
        +TickComponent()
    }
    class USceneComponent {
        +GetComponentTransform() FTransform
        +SetupAttachment(USceneComponent*)
    }
    class UPrimitiveComponent {
        +SetSimulatePhysics(bool)
        +OnComponentBeginOverlap
    }

    UObject <|-- AActor
    UObject <|-- UActorComponent
    UActorComponent <|-- USceneComponent
    USceneComponent <|-- UPrimitiveComponent
    AActor *-- UActorComponent : possiede 0..N
```

### Convenzioni di Prefisso UE5 (Obbligatorie per UHT!)
- **`U`**: classi che ereditano da `UObject` ma NON da `AActor` (es. `UActorComponent`, `UUserWidget`, `UDataAsset`).
- **`A`**: classi che ereditano da `AActor` (es. `ACharacter`, `APlayerController`, `AGameModeBase`).
- **`F`**: `struct` e tipi C++ puri (es. `FVector`, `FTransform`, `FHitResult`, `FString`).
- **`E`**: `enum` / `enum class` (es. `ENetRole`, `ECollisionChannel`).
- **`I`**: interfacce (`UInterface` + `IMyInterface`).
- **`T`**: template (es. `TArray<T>`, `TMap<K,V>`, `TObjectPtr<T>`, `TSubclassOf<T>`).

### Istanziazione Corretta degli Oggetti
| Tipo di Oggetto | Come Crearlo | Dove Usarlo |
| :--- | :--- | :--- |
| **Subobject / Component nel Costruttore** | `CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"))` | **Solo** nel costruttore di un `AActor` / `UObject` (CDO!) |
| **`UObject` a Runtime** | `NewObject<UMyObject>(Outer)` | Ovunque a runtime (mai usare `new` su `UObject`!) |
| **`AActor` a Runtime** | `GetWorld()->SpawnActor<AMyActor>(Class, Transform, Params)` | Ovunque a runtime (oppure `SpawnActorDeferred` + `FinishSpawning`) |
| **`UActorComponent` a Runtime** | `NewObject<UMyComp>(Actor)` + `Comp->RegisterComponent()` | Aggiunta dinamica di componenti dopo il costruttore |

> **Trappola d'esame (CDO — Class Default Object)**: Per ogni `UCLASS`, Unreal crea automaticamente un'istanza template chiamata **CDO** eseguendo il costruttore della classe **all'avvio del motore** (quando nessun `UWorld` di gioco esiste!). Nel costruttore C++ di un `AActor` non chiamare mai logica dipendente dal gameplay o `GetWorld()->SpawnActor()`: usa `PostInitializeComponents()` o `BeginPlay()`.

---

## 2. Unreal Header Tool (UHT) e Reflection System

Il C++ nativo non possiede reflection a runtime. Unreal risolve questo limite eseguendo **Unreal Header Tool (UHT)** prima del compilatore C++: UHT analizza le macro (`UCLASS`, `USTRUCT`, `UENUM`, `UPROPERTY`, `UFUNCTION`) e genera i file `*.generated.h` e `*.gen.cpp`.

```cpp
// MyWeaponActor.h
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MyWeaponActor.generated.h" // SEMPRE l'ultimo #include del file .h!

UENUM(BlueprintType)
enum class EWeaponRarity : uint8
{
    Common      UMETA(DisplayName = "Comune"),
    Rare        UMETA(DisplayName = "Raro"),
    Legendary   UMETA(DisplayName = "Leggendario")
};

USTRUCT(BlueprintType)
struct FWeaponStats
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats")
    float BaseDamage = 25.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats")
    float FireRate = 6.0f;
};

UCLASS(Abstract, Blueprintable)
class MYGAME_API AMyWeaponActor : public AActor
{
    GENERATED_BODY()

public:
    AMyWeaponActor();

    UFUNCTION(BlueprintCallable, Category = "Weapon")
    void Fire();

protected:
    // TObjectPtr<T> e' lo standard UE5 per puntatori UPROPERTY membri
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
    TObjectPtr<USkeletalMeshComponent> WeaponMesh;

    // TSubclassOf garantisce type-safety nell'Editor mostrando solo sottoclassi valide
    UPROPERTY(EditDefaultsOnly, Category = "Weapon")
    TSubclassOf<AActor> ProjectileClass;

    // Soft reference: NON carica l'asset in RAM finche' non lo richiedi esplicitamente!
    UPROPERTY(EditDefaultsOnly, Category = "Assets")
    TSoftObjectPtr<USoundBase> FireSound;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Stats")
    FWeaponStats Stats;
};
```

### Regole Critiche UHT
1. `#include "ClassName.generated.h"` deve essere **sempre l'ultimo `#include`** nell'header.
2. `GENERATED_BODY()` è obbligatorio come prima riga di ogni `UCLASS` e `USTRUCT`.
3. `MYGAME_API` (macro `MODULENAME_API`) esporta i simboli DLL per rendere la classe accessibile da altri moduli.
4. `TSoftObjectPtr<T>` / `TSoftClassPtr<T>` memorizzano solo il percorso stringa dell'asset (`FSoftObjectPath`), evitando il caricamento sincrono in RAM di tutti i riferimenti a cascata (ottimo per ottimizzare memoria e tempi di avvio; si caricano asincronamente tramite `FStreamableManager::RequestAsyncLoad`).

---

## 3. Garbage Collection (GC) e Gestione Memoria in UE5

Unreal utilizza un **Garbage Collector Mark-and-Sweep** eseguito periodicamente (di default ogni ~60 secondi, o forzato al cambio livello) **esclusivamente sugli oggetti che ereditano da `UObject`**.

### Come Funziona la Reachability (Raggiungibilità)
1. Il GC parte dal **Root Set** (`AddToRoot()`, `UGameInstance`, `UWorld`, `AActor` attivi nel livello).
2. Attraversa ricorsivamente tutti i puntatori `UObject*` / `TObjectPtr<T>` **marcati con `UPROPERTY()`** (e i container `TArray`/`TMap` di `UObject*` marcati con `UPROPERTY()`).
3. Qualsiasi `UObject` non raggiungibile dal Root Set viene marcato come spazzatura e distrutto!

```mermaid
flowchart LR
    ROOT[Root Set: UWorld / GameInstance] -->|UPROPERTY| A[AActor attivo]
    A -->|UPROPERTY TObjectPtr| B[UObject vivo - Marcato Reachable]
    A -.->|Raw pointer SENZA UPROPERTY!| C[UObject NON visto dal GC!]
    C -->|Al prossimo ciclo GC| D[DISTRUTTO -> Dangling Pointer & Crash!]
```

> **Trappola d'esame #1 (Raw `UObject*` senza `UPROPERTY()`)**: Se dichiari `UMyObject* MyObj;` come membro di una classe **senza** la macro `UPROPERTY()`, il Garbage Collector **non sa che quel puntatore esiste**. Al ciclo GC successivo (circa 60 secondi dopo!), `MyObj` verrà distrutto silenziosamente lasciandoti un **dangling pointer** che causerà un crash casuale difficile da debuggare!

### Tipi di Puntatori in UE5: Quando Usare Cosa?

| Tipo di Puntatore | Per `UObject`? | Impedisce il GC? | Caso d'Uso Principale |
| :--- | :---: | :---: | :--- |
| **`UPROPERTY() TObjectPtr<T>`** | Sì | **Sì** (Strong Ref) | Proprietà membro di `UCLASS`/`USTRUCT` in UE5 (supporta lazy loading Editor) |
| **`TWeakObjectPtr<T>`** | Sì | **No** (Weak Ref) | Riferimenti non-owning (es. target attuale di un nemico); controlla con `.IsValid()` |
| **`TStrongObjectPtr<T>`** | Sì | **Sì** (AddReferencedObjects) | Tenere vivo un `UObject` da una classe C++ pura non-`UObject` |
| **`TSoftObjectPtr<T>`** | Sì | **No** (Asset Path) | Riferimento pigro ad asset su disco (caricamento asincrono on-demand) |
| **`TUniquePtr<T>`** | **No** | N/A (RAII C++) | Ownership esclusiva di struct/classi C++ pure (non-`UObject`) |
| **`TSharedPtr<T>` / `TSharedRef<T>`** | **No** | N/A (Ref Counting) | Ownership condivisa di oggetti C++ puri (es. Slate UI, strutture dati custom) |

> **Trappola d'esame #2 (`IsValid(Obj)` vs `Obj != nullptr`)**: Controllare solo `if (MyActor != nullptr)` **NON basta** per un `UObject`/`AActor`! Quando un attore sta per essere distrutto (`Destroy()`), è marcato `PendingKill` / `Garbage`, ma il puntatore non è ancora `nullptr`. Usa sempre **`if (IsValid(MyActor))`**, che controlla sia `!= nullptr` sia che l'oggetto non sia marcato come Garbage.

> **Trappola d'esame #3**: **Mai** avvolgere un `UObject*` dentro `TSharedPtr<UObject>` o `std::shared_ptr`! I `UObject` sono gestiti esclusivamente dal GC di Unreal; usare `TSharedPtr` su un `UObject` porta a doppia distruzione o crash certi.

---

## 4. Lifecycle di un `AActor`

1. **Costruttore** → crea i default subobjects (`CreateDefaultSubobject`), imposta valori default.
2. **`PostInitializeComponents()`** → chiamato dopo che tutti i componenti dell'Actor sono stati inizializzati (prima di `BeginPlay`).
3. **`BeginPlay()`** → l'Actor entra ufficialmente nel gioco (qui il `UWorld`, il `GameMode` e gli altri attori sono pronti).
4. **`Tick(float DeltaTime)`** → eseguito ogni frame se `PrimaryActorTick.bCanEverTick = true`. **Best Practice**: disabilita `bCanEverTick = false` sugli Actor che non necessitano aggiornamento per frame!
5. **`EndPlay(const EEndPlayReason::Type Reason)`** → chiamato quando l'Actor viene distrutto, il livello scaricato o il gioco chiuso (pulisci qui i Timer `GetWorldTimerManager().ClearAllTimersForObject(this)` e i delegati!).
6. **`Destroyed()` / Garbage Collection**.

---

## 5. Riepilogo Trappole d'Esame (Capitolo 01)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Puntatore membro `UObject*` senza `UPROPERTY()` | Il GC lo distrugge dopo ~60s causando crash random | Aggiungere sempre `UPROPERTY()` (o `TStrongObjectPtr` in classi non-UObject) |
| Usare `if (Actor != nullptr)` invece di `IsValid(Actor)` | Passa il controllo anche se l'Actor è `PendingKill`/Garbage | Usare sempre `if (IsValid(Actor))` |
| Usare `new UMyObject()` o `TSharedPtr<UMyObject>` | Corrompe il sistema UObject/GC | Usare `NewObject<T>()` e `TObjectPtr<T>` / `TWeakObjectPtr<T>` |
| Chiamare `CreateDefaultSubobject` in `BeginPlay()` | Crash/Assert immediato | Usare `CreateDefaultSubobject` solo nel costruttore; a runtime usare `NewObject` + `RegisterComponent` |
| Mettere `#include "Foo.generated.h"` in cima all'header | Errore di compilazione UHT | Metterlo sempre come **ultimo** `#include` del file `.h` |
