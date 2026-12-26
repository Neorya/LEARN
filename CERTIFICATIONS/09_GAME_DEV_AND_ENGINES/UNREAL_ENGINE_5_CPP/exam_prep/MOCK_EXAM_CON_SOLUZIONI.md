# Mock Exam — Unreal Engine 5 C++ & Blueprints

**Istruzioni**: 18 domande realistiche stile certificazione avanzata Unreal Engine 5 C++ & Blueprints. Tempo consigliato: **35 minuti**. Soglia di superamento: **14/18 (78%)**. Apri `<details>` dopo aver scelto la tua risposta per leggere la spiegazione completa.

---

### Domanda 1 — Garbage Collection e `UPROPERTY()`
In un `AActor`, uno sviluppatore crea un oggetto di supporto in `BeginPlay()` con:
```cpp
// Nel file .h (SENZA macro UPROPERTY!):
UMyInventoryData* InventoryData;

// In BeginPlay():
InventoryData = NewObject<UMyInventoryData>(this);
```
Il gioco funziona correttamente per circa 60 secondi, poi improvvisamente va in crash con Access Violation quando accede a `InventoryData`. Qual è la causa?

- A) `NewObject<T>` può essere chiamato solo nel costruttore dell'Actor.
- B) Senza la macro `UPROPERTY()`, il Garbage Collector di UE5 non vede il riferimento e distrugge `InventoryData` al primo ciclo GC (~60s), lasciando un dangling pointer.
- C) Bisogna usare `TSharedPtr<UMyInventoryData>` per impedire la raccolta.
- D) `this` non è un `Outer` valido per `NewObject`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Il Garbage Collector Mark-and-Sweep di Unreal traccia la raggiungibilità dei `UObject` solo attraverso puntatori/container annotati con `UPROPERTY()` (oppure tramite `AddReferencedObjects` / `TStrongObjectPtr`). Un raw pointer `UMyInventoryData*` senza `UPROPERTY()` è invisibile al GC. **Mai** usare `TSharedPtr` per `UObject`.
</details>

---

### Domanda 2 — `IsValid()` vs `!= nullptr`
Perché in Unreal Engine 5 è best practice verificare `if (IsValid(TargetActor))` invece di `if (TargetActor != nullptr)`?

- A) `IsValid()` controlla automaticamente anche se l'Actor è replicato in rete.
- B) `IsValid()` controlla sia che il puntatore non sia `nullptr` sia che il `UObject` non sia marcato come `Garbage` / `PendingKill` (in attesa di GC dopo `Destroy()`).
- C) `!= nullptr` non compila con `TObjectPtr<T>`.
- D) `IsValid()` forza il caricamento asincrono dell'Actor se non è in memoria.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Quando chiami `Actor->Destroy()`, l'oggetto viene marcato come Garbage/PendingKill ma non viene deallocato immediatamente fino al ciclo GC; quindi `TargetActor != nullptr` resta temporaneamente `true`! `IsValid()` verifica entrambi i casi prevenendo bug e crash.
</details>

---

### Domanda 3 — Creazione di Componenti nel Costruttore vs Runtime
Vuoi aggiungere dinamicamente un `UPointLightComponent` a un `AActor` quando il giocatore raccoglie un oggetto durante il gameplay (in `BeginPlay()` o in una funzione runtime). Quale chiamata è corretta?

- A) `CreateDefaultSubobject<UPointLightComponent>(TEXT("Light"));`
- B) `NewObject<UPointLightComponent>(this)` seguito da `AttachToComponent(...)` e `RegisterComponent()`.
- C) `new UPointLightComponent();`
- D) `GetWorld()->SpawnActor<UPointLightComponent>();`

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

`CreateDefaultSubobject` funziona **solo nel costruttore** (per il CDO); chiamarlo a runtime genera un'asserzione/crash. `UPointLightComponent` è un `USceneComponent` (non un `AActor`), quindi non può essere spawnato con `SpawnActor`. A runtime si usa `NewObject<T>(this)` + `SetupAttachment`/`AttachToComponent` + **`RegisterComponent()`**.
</details>

---

### Domanda 4 — Gameplay Framework in Multiplayer
In una partita multiplayer, un Widget UMG lato Client vuole mostrare il tempo rimanente della partita e il punteggio dei due team. Lo sviluppatore chiama `Cast<AMyGameMode>(GetWorld()->GetAuthGameMode())` dal Widget, ma ottiene sempre `nullptr`. Perché?

- A) I Widget UMG non hanno accesso a `GetWorld()`.
- B) `AGameModeBase` esiste **esclusivamente sul Server** e non viene mai replicato sui Client; i dati condivisi della partita devono risiedere in **`AGameStateBase`**.
- C) Bisogna abilitare `bReplicates = true` nel costruttore di `AMyGameMode`.
- D) `GetAuthGameMode()` funziona solo in `Tick()`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Per sicurezza (anti-cheat) e architettura, `AGameModeBase` esiste solo sul Server. Qualsiasi stato globale di partita necessario ai Client (timer, punteggi, fase di gioco) va esposto e replicato in **`AGameStateBase`** (accessibile via `GetWorld()->GetGameState<AMyGameState>()`).
</details>

---

### Domanda 5 — `BlueprintImplementableEvent` vs `BlueprintNativeEvent`
Vuoi definire in C++ una funzione `OnDamageTaken(float Amount)` che abbia un comportamento di default scritto in C++ ma che i designer possano sovrascrivere (o estendere) in Blueprint. Quale dichiarazione è corretta?

- A) `UFUNCTION(BlueprintImplementableEvent) void OnDamageTaken(float Amount);` con implementazione in `.cpp`.
- B) `UFUNCTION(BlueprintNativeEvent) void OnDamageTaken(float Amount);` con implementazione C++ in `void AMyClass::OnDamageTaken_Implementation(float Amount)`.
- C) `UFUNCTION(BlueprintCallable) virtual void OnDamageTaken(float Amount);`
- D) `UFUNCTION(BlueprintPure) void OnDamageTaken(float Amount);`

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

`BlueprintImplementableEvent` **non** consente un'implementazione C++ (UHT genera il thunk e si aspetta solo Blueprint). `BlueprintNativeEvent` permette un'implementazione di default in C++ obbligatoriamente denominata `NomeFunzione_Implementation(...)` e l'override opzionale in Blueprint.
</details>

---

### Domanda 6 — `UPROPERTY` Specifier per Componenti
Nel costruttore di `AMyCharacter` crei una mesh: `WeaponMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("WeaponMesh"));`. Quale specifier `UPROPERTY` è la best practice per esporla all'Editor?

- A) `UPROPERTY(EditAnywhere, BlueprintReadWrite)`
- B) `UPROPERTY(VisibleAnywhere, BlueprintReadOnly)`
- C) `UPROPERTY(EditInstanceOnly)`
- D) `UPROPERTY(Transient)`

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Usare `EditAnywhere` su un puntatore a Componente permette di modificare il *puntatore stesso* nell'Inspector, causando comportamenti errati. **`VisibleAnywhere`** blocca la modifica del puntatore ma permette ai designer di modificare liberamente tutte le proprietà interne del componente (mesh, materiali, collisioni) nel Details Panel!
</details>

---

### Domanda 7 — Enhanced Input System
Con l'Enhanced Input System in UE5, dove devi registrare un `UInputMappingContext` (IMC) in C++ per un personaggio controllato dal giocatore in multiplayer?

- A) Nel costruttore del `Character` sul Server.
- B) Tramite `UEnhancedInputLocalPlayerSubsystem::AddMappingContext(...)` ottenuto dal `ULocalPlayer` del `APlayerController` locale (solo sul Client che controlla il Pawn).
- C) Dentro `AGameModeBase::PostLogin()`.
- D) Nel `UBlackboardComponent`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

L'input hardware esiste solo sulla macchina del `LocalPlayer`. Si ottiene `UEnhancedInputLocalPlayerSubsystem` da `ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer())` e si chiama `AddMappingContext(IMC, Priority)`.
</details>

---

### Domanda 8 — GAS: Posizionamento dell'ASC in Multiplayer
Stai sviluppando uno sparatutto multiplayer con respawn: quando un giocatore muore, il suo `ACharacter` viene distrutto e ne viene spawnato uno nuovo dopo 5 secondi, ma gli XP, il Livello e i Cooldown delle abilità devono sopravvivere. Dove devi posizionare l'`UAbilitySystemComponent` (ASC) e con quale `ReplicationMode`?

- A) Su `ACharacter` con `EGameplayEffectReplicationMode::Full`.
- B) Su **`APlayerState`** con `EGameplayEffectReplicationMode::Mixed`, inizializzando `InitAbilityActorInfo(PlayerState, Character)` in `PossessedBy` (Server) e `OnRep_PlayerState` (Client).
- C) Su `AGameModeBase` con `EGameplayEffectReplicationMode::Minimal`.
- D) Su `UGameInstance` con `EGameplayEffectReplicationMode::Mixed`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

`APlayerState` sopravvive alla distruzione/respawn del `Character` ed è replicato a tutti i client. `ReplicationMode::Mixed` è lo standard per i player in multiplayer: replica i GE completi solo al Client Owner (per UI/Prediction) e solo Tag/Cue agli altri client per risparmiare banda.
</details>

---

### Domanda 9 — GAS: `PreAttributeChange` vs `PostGameplayEffectExecute`
Nel tuo `UAttributeSet` vuoi gestire un Meta-Attribute `IncomingDamage` per sottrarre il danno da `Health`, fare clamping tra `0` e `MaxHealth` e scatenare la morte del personaggio quando `Health <= 0`. In quale callback devi scrivere questa logica?

- A) In `PreAttributeChange()`.
- B) In **`PostGameplayEffectExecute()`**.
- C) Nel costruttore di `UAttributeSet`.
- D) In `OnRep_Health()`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

`PreAttributeChange()` va usato solo per fare clamping sul `CurrentValue` (viene chiamato anche durante ricalcoli temporanei di buff). `PostGameplayEffectExecute()` viene invocato sul Server dopo modifiche `Instant` al `BaseValue`, ed è il punto autorevole per processare Meta-Attributes (`IncomingDamage`), aggiornare `Health` e notificare la morte.
</details>

---

### Domanda 10 — GAS: `REPNOTIFY_Always` e Prediction
Perché nella macro `DOREPLIFETIME_CONDITION_NOTIFY` di un attributo GAS si specifica sempre **`REPNOTIFY_Always`** invece del default `REPNOTIFY_OnChanged`?

- A) Per forzare il Server a inviare l'attributo ogni singolo frame anche se fermo.
- B) Perché con la Client-Side Prediction, il Client potrebbe aver predetto un valore diverso da quello del Server (che è rimasto uguale al valore precedente): con `REPNOTIFY_Always` il callback `OnRep` viene comunque chiamato permettendo a GAS di correggere/fare rollback del valore locale.
- C) Perché `FGameplayAttributeData` non supporta l'operatore `==`.
- D) È richiesto solo per i `GameplayTag`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Se il Server aveva `Health = 100`, il Client predice `Health = 80`, ma il Server rifiuta il danno mantenendo `100`, il valore replicato dal Server è `100`. Con `REPNOTIFY_Always`, il Client invoca `OnRep_Health` e `GAMEPLAYATTRIBUTE_REPNOTIFY` sincronizza correttamente il valore predetto.
</details>

---

### Domanda 11 — GAS: `UGameplayEffect` Duration Policy
Quale configurazione di `UGameplayEffect` modifica permanentemente il **`BaseValue`** di un attributo?

- A) `Has Duration` senza `Period`.
- B) `Infinite` senza `Period`.
- C) **`Instant`**, oppure `Has Duration` / `Infinite` configurato con un **`Period > 0`** (effetti periodici come DoT/HoT).
- D) Solo `UGameplayEffectExecutionCalculation`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: C**

I modificatori `Has Duration` e `Infinite` (senza Period) modificano solo il `CurrentValue` e vengono rimossi automaticamente allo scadere dell'effetto. Gli effetti `Instant` e gli effetti periodici (`Period > 0`) modificano invece direttamente il `BaseValue` ad ogni applicazione/tick.
</details>

---

### Domanda 12 — Nanite e Limitazioni Materiali
Hai attivato **Nanite** su tutte le Static Mesh di una scena architettonica in UE5. Tuttavia, le finestre in vetro semi-trasparente (Blend Mode: `Translucent`) non vengono renderizzate con Nanite. Qual è il motivo?

- A) Nanite richiede che i vetri abbiano almeno 1 milione di triangoli.
- B) Nanite non supporta materiali con Blend Mode **`Translucent`** (supporta `Opaque` e `Masked`).
- C) Nanite funziona solo con Lumen disattivato.
- D) Devi abilitare `Fixed Bounds` sul vetro.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

La pipeline di rasterizzazione software/hardware di Nanite si basa sul visibility buffer per geometrie `Opaque` (e `Masked` da UE 5.1+). I materiali `Translucent` non sono supportati da Nanite e vanno lasciati su rendering tradizionale.
</details>

---

### Domanda 13 — Niagara GPU Simulation
Hai convertito un Emitter Niagara di scintille da **CPU Sim** a **GPU Sim** per gestire 100.000 particelle. Ora però le particelle scompaiono improvvisamente non appena l'origine del Niagara Component esce di poco dallo schermo. Come risolvi?

- A) Tornando obbligatoriamente a CPU Sim.
- B) Impostando **`Fixed Bounds`** (Calculate Bounds Mode = Fixed) nelle Emitter Properties con un bounding box sufficientemente ampio.
- C) Disabilitando Nanite sul livello.
- D) Chiamando `SetReplicates(true)` sul Niagara Component.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Nella simulazione GPU la CPU non conosce le posizioni aggiornate delle singole particelle e non può calcolare un bounding box dinamico per il Frustum Culling. Impostare **Fixed Bounds** espliciti sull'Emitter risolve immediatamente la scomparsa prematura.
</details>

---

### Domanda 14 — AI Behavior Trees e `Observer Aborts`
In un Behavior Tree, il ramo sinistro (alta priorità) è `Combat` protetto da un Decorator `Blackboard Based Condition (TargetActor Is Set)`, mentre il ramo destro (bassa priorità) è `Patrol` con un Task `MoveTo` che dura 10 secondi. Quando il nemico avvista il player durante `Patrol`, continua a camminare fino alla fine del punto di pattuglia prima di attaccare. Cosa manca?

- A) Devi sostituire il `Selector` radice con una `Sequence`.
- B) Sul Decorator del ramo `Combat` devi impostare **`Observer Aborts = Lower Priority`** (o `Both`).
- C) Devi aumentare il Tick Interval dell'`AAIController`.
- D) Devi usare un `UBTService` per distruggere il `Blackboard`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Con `Observer Aborts = None` (default), il Decorator viene valutato solo quando l'esecuzione entra in quel nodo. Impostando **`Lower Priority`** (o **`Both`**), il Decorator monitora la chiave `TargetActor` e interrompe immediatamente qualsiasi ramo a destra (priorità inferiore, come `Patrol`) appena la condizione diventa vera!
</details>

---

### Domanda 15 — Multiplayer: C++ `ReplicatedUsing` su Listen Server
In C++ hai dichiarato `UPROPERTY(ReplicatedUsing = OnRep_Score) int32 Score;`. Sul **Listen Server**, modifichi `Score = 50;`. Cosa accade?

- A) `OnRep_Score()` viene invocata automaticamente sia sul Listen Server che su tutti i Client.
- B) `OnRep_Score()` viene invocata automaticamente **solo sui Client**, **NON sul Listen Server**; in C++ devi chiamare `OnRep_Score()` manualmente sul Server se necessario.
- C) `OnRep_Score()` viene invocata solo se `Score` è `COND_OwnerOnly`.
- D) La variabile non viene replicata se non chiami `ForceNetUpdate()`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

A differenza dei Blueprint (dove impostare una variabile `RepNotify` chiama automaticamente `OnRep` anche sul Server), in **C++** `ReplicatedUsing` attiva il callback **esclusivamente sui Client** quando ricevono l'aggiornamento dal Server. Su un Listen Server occorre chiamare esplicitamente `OnRep_Score()` dopo la modifica.
</details>

---

### Domanda 16 — Multiplayer: Ownership e `Server` RPC
Un giocatore si avvicina a una porta `ADoorActor` piazzata nel livello (il cui Owner è `nullptr`) e preme `E`. Sul Client, il codice chiama `DoorActor->ServerOpenDoor();` (una `UFUNCTION(Server, Reliable)` dichiarata su `ADoorActor`). Sul Server la funzione **non viene mai eseguita**. Perché?

- A) Le `Server` RPC possono essere solo `Unreliable`.
- B) Una `Server` RPC può essere invocata da un Client **solo su un Actor di cui quel Client detiene la Net Connection Ownership** (es. il proprio `PlayerController` o `Character`); altrimenti il motore la scarta silenziosamente.
- C) `ADoorActor` deve ereditare da `APawn` per avere RPC.
- D) Devi mettere `bAlwaysRelevant = true` su `ADoorActor`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Per ragioni di sicurezza e architettura di rete, un Client può inviare `Server` RPC solo tramite Actor nella propria catena di Ownership (`PlayerController`, `Pawn`/`Character`, o un oggetto posseduto tramite `SetOwner(PC)`). La soluzione standard è chiamare `PlayerController->ServerInteract(DoorActor)`.
</details>

---

### Domanda 17 — Multiplayer: Stato Persistente vs RPC (`Late Joiners`)
Quando una porta viene aperta sul Server, lo sviluppatore chiama una `NetMulticast` RPC `MulticastOpenDoor()` che ruota la mesh della porta. Tutto sembra funzionare, ma i giocatori che si connettono alla partita **30 secondi dopo** (*Late Joiners*) vedono la porta chiusa e ci rimbalzano contro. Qual è la soluzione corretta?

- A) Rendere `MulticastOpenDoor()` `Reliable`.
- B) Replicare lo stato con una proprietà **`UPROPERTY(ReplicatedUsing = OnRep_IsOpen) bool bIsOpen;`** invece di affidarsi a una `NetMulticast` RPC.
- C) Chiamare `MulticastOpenDoor()` ogni secondo in `Tick()`.
- D) Usare una `Client` RPC.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Le RPC (anche `Reliable`) sono eventi istantanei consegnati solo ai client connessi e rilevanti in quel preciso istante: i *Late Joiners* (e i client che entrano successivamente in Net Relevancy) non le ricevono mai. Lo **stato persistente** deve sempre essere gestito tramite **Property Replication** (`ReplicatedUsing`).
</details>

---

### Domanda 18 — Profiling UE5: `stat unit`
Durante il profiling di un livello con il comando console **`stat unit`**, leggi i seguenti tempi:
- `Frame`: 24.5 ms
- `Game`: 24.1 ms
- `Draw`: 9.2 ms
- `GPU`: 11.4 ms

Quale componente è il collo di bottiglia principale?

- A) La GPU (shader / Lumen / risoluzione).
- B) Il Render Thread (`Draw`).
- C) Il **Game Thread (CPU)**: logica di gameplay, `Tick()`, fisica, Blueprint o AI.
- D) La rete (`stat net`).

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: C**

In `stat unit`, il valore più alto tra `Game` (CPU Game Thread), `Draw` (CPU Render Thread) e `GPU` determina il `Frame` time totale. Qui `Game = 24.1 ms` è quasi identico a `Frame = 24.5 ms`, indicando un chiaro collo di bottiglia sul **CPU Game Thread** (da investigare con `stat game` o Unreal Insights).
</details>
