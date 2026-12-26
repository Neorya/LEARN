# Lab 02 — Multiplayer Server-Authoritative (`ReplicatedUsing` & RPCs) e Nemico AI con Perception + Behavior Tree / EQS

> **Modalità *Learn by Doing***: Laboratorio guidato da costruire da zero in un progetto **Unreal Engine 5 (C++ Third Person Template)**. Consolidi i Capitoli 04 e 05: replicazione di proprietà con `ReplicatedUsing`, `Server`/`NetMulticast` RPCs con validazione e Ownership corretta, e AI nemica Server-Authoritative con `UAIPerceptionComponent`, Behavior Tree e EQS.

---

## Obiettivi del Laboratorio
1. Costruire un oggetto interagibile replicato (`AMyReplicatedBeacon`) con stato persistente **`ReplicatedUsing = OnRep_IsActivated`** (funzionante anche per *Late Joiners* e Listen Server).
2. Implementare un'interazione sicura tramite **`Server` RPC con `WithValidation`** sul `Character` (Ownership corretta) + **`NetMulticast` `Unreliable`** per VFX/SFX.
3. Costruire un nemico AI (`AEnemyAICharacter` + `AEnemyAIController`) con **`UAIPerceptionComponent` (Sight)**, **Behavior Tree** con `Observer Aborts = Lower Priority`, e **EQS** per cercare punti tattici.
4. Profilare rete e CPU con `stat unit` e `stat net`.

---

## Step 1 — Oggetto Replicato `AMyReplicatedBeacon` (`ReplicatedUsing`)

1. Crea una classe C++ `AMyReplicatedBeacon : public AActor`:
   - Nel costruttore:
     - `bReplicates = true;`
     - `PrimaryActorTick.bCanEverTick = false;` (best practice performance!)
     - Crea un `UStaticMeshComponent` e un `UPointLightComponent` (spento di default).
   - Dichiara:
     - `UPROPERTY(ReplicatedUsing = OnRep_IsActivated) bool bIsActivated = false;`
     - `UFUNCTION() void OnRep_IsActivated();`
     - `void ActivateBeacon();` (esegue solo se `HasAuthority()`)
2. Nel `.cpp`:
   - Includi `#include "Net/UnrealNetwork.h"`.
   - Implementa `GetLifetimeReplicatedProps` con `DOREPLIFETIME(AMyReplicatedBeacon, bIsActivated);`.
   - In `ActivateBeacon()`: verifica `if (!HasAuthority() || bIsActivated) return;`, imposta `bIsActivated = true;`, e **chiama esplicitamente `OnRep_IsActivated();`** (indispensabile per il Listen Server!).
   - In `OnRep_IsActivated()`: accende la `PointLight` e cambia il colore del materiale.

---

## Step 2 — Interazione Multiplayer Sicura (Ownership + Server RPC + Multicast)

> Ricorda: il Client **NON** è Owner di `AMyReplicatedBeacon`, quindi **non può** chiamare una `Server` RPC direttamente sul Beacon!

1. Nel tuo `AMyCharacter`:
   - Dichiara `UFUNCTION(Server, Reliable, WithValidation) void ServerInteractWithBeacon(AMyReplicatedBeacon* TargetBeacon);`.
   - Dichiara `UFUNCTION(NetMulticast, Unreliable) void MulticastPlayInteractFX(FVector_NetQuantize Location);`.
2. Nel `.cpp`:
   - `ServerInteractWithBeacon_Validate`: ritorna `true` (puoi verificare che la distanza non sia NaN o non superi una soglia anti-cheat se presente).
   - `ServerInteractWithBeacon_Implementation`: verifica `IsValid(TargetBeacon)` e che `FVector::Dist(GetActorLocation(), TargetBeacon->GetActorLocation()) <= 300.f` (validazione server-side!); chiama `TargetBeacon->ActivateBeacon();` e `MulticastPlayInteractFX(TargetBeacon->GetActorLocation());`.
   - `MulticastPlayInteractFX_Implementation`: se `!IsRunningDedicatedServer()`, riproduce un suono o Niagara VFX alla `Location`.
3. Collega un tasto `E` (Enhanced Input) sul Client che fa un `LineTraceSingleByChannel`, trova il Beacon e chiama `ServerInteractWithBeacon(HitBeacon)`.

---

## Step 3 — Nemico AI con `UAIPerceptionComponent`, Behavior Tree & EQS

1. Abilita **Environment Query Editor** (`Edit → Editor Preferences → Experimental → Environment Querying System` se necessario in versioni precedenti; in UE5 è attivo di default).
2. Piazza un **`NavMeshBoundsVolume`** nel livello (premi `P` nel Viewport per visualizzare la NavMesh verde!).
3. Crea `AEnemyAIController : public AAIController` in C++:
   - Nel costruttore crea `UAIPerceptionComponent` e `UAISenseConfig_Sight` (`SightRadius = 1200.f`, `LoseSightRadius = 1500.f`, `PeripheralVisionAngleDegrees = 65.f`, rileva `bDetectEnemies/Neutrals/Friendlies = true`).
   - In `OnPossess(APawn* InPawn)`: avvia il Behavior Tree con `RunBehaviorTree(BehaviorTreeAsset);`.
   - Sottoscrivi `PerceptionComp->OnTargetPerceptionUpdated` per impostare la chiave Blackboard `"TargetActor"` quando il player è visibile (`Stimulus.WasSuccessfullySensed()`), oppure azzerarla quando viene perso.
4. Crea **`BB_Enemy`** (Blackboard) con chiavi:
   - `TargetActor` (`Object` → `AActor`)
   - `PatrolLocation` (`Vector`)
5. Crea **`EQS_FindPatrolPoint`** (Environment Query):
   - Generator: `Points: Grid` (raggio 800, spaziatura 200) attorno a `Querier`.
   - Test 1: `PathExists` (Filter Only).
   - Test 2: `Distance` (Score Only, preferisce punti lontani dalla posizione attuale).
6. Crea **`BT_Enemy`** (Behavior Tree):
   - Radice → `Selector`:
     - **Ramo Sinistro (`Sequence` — Chase)**: attacca un Decorator `Blackboard (TargetActor Is Set)` con **`Observer Aborts = Lower Priority`** → Task `Move To (TargetActor)`.
     - **Ramo Destro (`Sequence` — Patrol)**: Task `Run EQS Query (EQS_FindPatrolPoint → salva in PatrolLocation)` → Task `Move To (PatrolLocation)` → `Wait (2.0s)`.

---

## Step 4 — Verifica Multiplayer & Profiling (`stat unit` / `stat net`)

1. Imposta PIE su **Number of Players = 2** e **Net Mode = Play As Listen Server** (o **Play As Client** per testare Dedicated Server!).
2. Verifica i seguenti punti:
   - [ ] Il **Client** si avvicina al Beacon, preme `E`: il Server valida la distanza, attiva il Beacon, la luce si accende su **entrambi** (Listen Server + Client) e il VFX Multicast parte su entrambi.
   - [ ] Se il Client prova a chiamare `ServerInteractWithBeacon` da 20 metri di distanza, il Server rifiuta l'interazione (Server-Authoritative).
   - [ ] Il nemico AI pattuglia usando i punti EQS sulla NavMesh; appena il Player entra nel cono visivo, il Decorator con `Observer Aborts = Lower Priority` interrompe istantaneamente `Patrol` e il nemico insegue il Player su tutti i Client!
   - [ ] Apri la console (`~`) e digita **`stat unit`** e **`stat net`**: osserva `Game` vs `Draw` vs `GPU` ms e il traffico di rete in KB/s.
