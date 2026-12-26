# 02 — Gameplay Framework, Integrazione Ibrida C++ & Blueprints & Enhanced Input System

## 1. Il Gameplay Framework di Unreal Engine 5

Unreal impone una separazione architetturale pulita e ben definita tra **regole del gioco**, **stato condiviso**, **controllo del giocatore** e **rappresentazione fisica nel mondo**. Conoscere dove risiede ogni classe in Multiplayer (Server vs Client) è fondamentale per superare l'esame.

```mermaid
flowchart TB
    GI["UGameInstance<br/>Persistente tra i livelli (Locale su ogni macchina)"]
    GM["AGameModeBase / AGameMode<br/>Regole di gioco & Spawn (SOLO SERVER!)"]
    GS["AGameStateBase / AGameState<br/>Stato globale partita (Server + TUTTI i Client)"]
    PC["APlayerController<br/>Input, Camera, HUD, RPC (Server + SOLO Client Owner)"]
    PS["APlayerState<br/>Score, Ping, Nome, GAS ASC (Server + TUTTI i Client)"]
    PAWN["APawn / ACharacter<br/>Corpo fisico nel mondo (Server + TUTTI i Client)"]

    GI -.-> GM
    GM --> GS
    PC --> PS
    PC -->|Possess| PAWN
```

### Tabella Riassuntiva di Esistenza in Rete (Chi Esiste Dove?)

| Classe | Esiste sul Server? | Esiste sul Client Owner? | Esiste sugli Altri Client? | Persistenza tra Livelli |
| :--- | :---: | :---: | :---: | :--- |
| **`UGameInstance`** | Sì | Sì | Sì (locale) | **Sì** (dura per tutta la sessione dell'app) |
| **`AGameModeBase`** | **Sì (Solo qui!)** | **NO (`nullptr`)** | **NO (`nullptr`)** | No (ricreato per ogni mappa) |
| **`AGameStateBase`** | Sì | Sì | Sì | No |
| **`APlayerController`** | Sì (tutti i player) | Sì (solo il proprio) | **NO** | No (eccetto Seamless Travel) |
| **`APlayerState`** | Sì (tutti) | Sì (tutti) | Sì (tutti) | No (copiato in Seamless Travel) |
| **`APawn` / `ACharacter`** | Sì (tutti) | Sì (tutti) | Sì (tutti, se rilevanti) | No (distrutto alla morte/respawn) |
| **`AHUD` / `UUserWidget`** | No (Dedicated Server) | **Sì (Solo Client locale)** | No | No |

> **Trappola d'esame (`GetAuthGameMode()` lato Client)**: Chiamare `GetWorld()->GetAuthGameMode()` su un Client restituisce **sempre `nullptr`**, perché il `GameMode` esiste **esclusivamente sul Server** (per proteggere le regole di gioco dai cheat). Qualsiasi stato di partita che i Client devono leggere (timer, punteggio team, fase del match) va replicato dentro **`AGameStateBase`**, non in `AGameModeBase`!

### `APawn` vs `ACharacter`
- **`APawn`**: base di qualsiasi entità controllabile (`APlayerController` o `AAIController`), con movimento generico.
- **`ACharacter`**: sottoclasse di `APawn` specializzata per personaggi bipedi, che include nativamente:
  - `UCapsuleComponent` (collisione radice).
  - `USkeletalMeshComponent` (mesh animata).
  - **`UCharacterMovementComponent` (CMC)**: locomozione complessa (camminata, salto, nuoto, volo, pendenze) con **Client-Side Prediction & Server Reconciliation** integrate per il multiplayer!

---

## 2. Integrazione Ibrida C++ & Blueprints

Il mantra ufficiale di Epic Games (es. progetto *Lyra*) è: **Architettura, sistemi core, performance-critical loop e networking in C++; configurazione dati, riferimenti ad asset, VFX/SFX e logica di prototipazione/design in Blueprints**.

### Specifier `UPROPERTY` (Visibilità & Accesso)
- **Editing nell'Editor**:
  - `EditDefaultsOnly`: modificabile **solo** nel Blueprint Class Default (ottimo per statistiche classe).
  - `EditInstanceOnly`: modificabile **solo** sulle istanze piazzate nel livello.
  - `EditAnywhere`: modificabile sia nel Blueprint che sulle istanze nel livello.
  - `VisibleAnywhere` / `VisibleDefaultsOnly`: solo lettura nell'Inspector (standard per puntatori a Componenti come `TObjectPtr<UStaticMeshComponent>`, così puoi editarne le proprietà interne ma non sovrascrivere il puntatore!).
- **Accesso in Blueprint Graph**:
  - `BlueprintReadOnly`: leggibile (Get) in Blueprint, non modificabile (Set).
  - `BlueprintReadWrite`: leggibile e scrivibile in Blueprint.
  - `meta = (AllowPrivateAccess = "true")`: permette di esporre a Blueprint un membro `private:` C++ preservando l'incapsulamento!

### Specifier `UFUNCTION` (C++ ↔ Blueprint Bridge)

| Specifier | Direzione | Implementazione C++ | Override in Blueprint |
| :--- | :--- | :---: | :---: |
| **`BlueprintCallable`** | BP chiama C++ | Obbligatoria | No |
| **`BlueprintPure`** | BP chiama C++ (senza pin di esecuzione, nessun side-effect) | Obbligatoria | No |
| **`BlueprintImplementableEvent`** | C++ chiama BP | **Vietata** (generata da UHT) | Opzionale in BP |
| **`BlueprintNativeEvent`** | C++ chiama BP con fallback C++ | Obbligatoria in **`FuncName_Implementation()`** | Opzionale (può chiamare `Parent: FuncName`) |

```cpp
UCLASS()
class MYGAME_API AInteractableDoor : public AActor
{
    GENERATED_BODY()

public:
    // Implementazione solo in Blueprint (es. Timeline apertura porta + Audio)
    UFUNCTION(BlueprintImplementableEvent, Category = "Interaction")
    void OnDoorOpenedVisuals();

    // Implementazione di default in C++ (_Implementation), overridabile in Blueprint
    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
    bool CanInteract(AActor* Interactor) const;
    virtual bool CanInteract_Implementation(AActor* Interactor) const;
};

// Nel file .cpp:
bool AInteractableDoor::CanInteract_Implementation(AActor* Interactor) const
{
    return IsValid(Interactor);
}
```

### UMG (`UUserWidget`) e `meta = (BindWidget)`
Per collegare widget disegnati nel Blueprint UMG al C++ senza fragili ricerche per nome:
```cpp
UPROPERTY(meta = (BindWidget))
TObjectPtr<class UProgressBar> HealthBar; // Obbligatorio: errore compile BP se manca!

UPROPERTY(meta = (BindWidgetOptional))
TObjectPtr<class UTextBlock> OptionalSubtitle; // Opzionale
```

### Data-Driven Design: `UDataAsset` vs `UDataTable`
- **`UPrimaryDataAsset` / `UDataAsset`**: singoli asset tipizzati (es. `DA_Weapon_Rifle`), ideali per configurazioni ricche con riferimenti ad altri asset e supporto all'**Asset Manager** (`FPrimaryAssetId`).
- **`UDataTable`** (basato su `FTableRowBase`): tabelle importabili da CSV/JSON, ideali per bilanciamento numerico massivo (es. curve XP, tabelle loot, statistiche 100 armi).

---

## 3. Enhanced Input System (`EnhancedInput` Plugin)

In UE5 il vecchio Input System (`Project Settings -> Input`) è deprecato in favore dell'**Enhanced Input System**, progettato per input contestuali, rimappabili e complessi.

```mermaid
flowchart LR
    HW[Tastiera / Gamepad / Mouse] --> IMC["UInputMappingContext (IMC)<br/>Priorita' dinamiche (es. OnFoot vs Vehicle)"]
    IMC --> MOD["Modifiers<br/>Swizzle, Negate, DeadZone, Scalar"]
    MOD --> TRIG["Triggers<br/>Pressed, Hold, Tap, ChordedAction"]
    TRIG --> IA["UInputAction (IA)<br/>Bool / Axis1D / Axis2D / Axis3D"]
    IA --> BIND["UEnhancedInputComponent::BindAction"]
```

### Setup Completo in C++ (`ACharacter` / `APlayerController`)

```cpp
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputActionValue.h"

void AMyHeroCharacter::BeginPlay()
{
    Super::BeginPlay();

    // Aggiungi l'InputMappingContext al LocalPlayerSubsystem (solo Client locale!)
    if (const APlayerController* PC = Cast<APlayerController>(Controller))
    {
        if (UEnhancedInputLocalPlayerSubsystem* Subsystem =
            ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
        {
            Subsystem->AddMappingContext(DefaultMappingContext, 0); // Priorita' 0
        }
    }
}

void AMyHeroCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    if (UEnhancedInputComponent* EIC = CastChecked<UEnhancedInputComponent>(PlayerInputComponent))
    {
        EIC->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AMyHeroCharacter::HandleMove);
        EIC->BindAction(JumpAction, ETriggerEvent::Started, this, &ACharacter::Jump);
        EIC->BindAction(JumpAction, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
    }
}

void AMyHeroCharacter::HandleMove(const FInputActionValue& Value)
{
    const FVector2D MovementVector = Value.Get<FVector2D>();
    if (Controller != nullptr)
    {
        const FRotator YawRotation(0.f, Controller->GetControlRotation().Yaw, 0.f);
        const FVector ForwardDir = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X);
        const FVector RightDir   = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y);

        AddMovementInput(ForwardDir, MovementVector.Y);
        AddMovementInput(RightDir, MovementVector.X);
    }
}
```

### `ETriggerEvent` Principali
- `Started`: primo frame in cui il trigger inizia la valutazione.
- `Ongoing`: il trigger è in corso (es. `Hold` mentre tieni premuto prima di raggiungere la soglia).
- `Triggered`: il trigger ha avuto successo (per input continui come `Move`, scatta ogni frame).
- `Completed`: il trigger ha concluso il ciclo (es. rilascio tasto).
- `Canceled`: il trigger è stato interrotto prima di completarsi (es. rilascio anticipato di un `Hold`).

---

## 4. Riepilogo Trappole d'Esame (Capitolo 02)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Accedere a `GetWorld()->GetAuthGameMode()` su un Client | Restituisce `nullptr` (esiste solo sul Server) | Mettere i dati condivisi in `AGameStateBase` o `APlayerState` |
| Mettere `EditAnywhere` su un `TObjectPtr<UStaticMeshComponent>` | Permette di sostituire il puntatore nell'Editor corrompendo il componente | Usare **`VisibleAnywhere`** per i Componenti creati con `CreateDefaultSubobject` |
| Definire il corpo di una `BlueprintNativeEvent` come `MyFunc()` invece di `MyFunc_Implementation()` | Errore di link/compilazione UHT | Implementare sempre `MyFunc_Implementation()` nel `.cpp` |
| Aggiungere `AddMappingContext` su un Dedicated Server | `GetLocalPlayer()` è `nullptr` sul Server | Controllare `IsLocallyControlled()` o verificare `if (Subsystem)` prima di aggiungere l'IMC |
| Confondere `ETriggerEvent::Started` e `Triggered` per un'azione `Jump` | `Triggered` su un tasto premuto può scattare ogni frame; per one-shot usare `Started` (o `Pressed` trigger) | Usare `ETriggerEvent::Started` per salti/spari singoli, `Triggered` per movimento continuo |
