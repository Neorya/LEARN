# 05 — Multiplayer Replication, `ReplicatedUsing`, RPCs & Profiling

## 1. Architettura Server-Authoritative e Network Roles

Unreal Engine adotta nativamente un modello **Client-Server Server-Authoritative** (Dedicated Server oppure Listen Server = Server + Client locale). Il **Server detiene sempre la verità** sullo stato di gioco: i Client inviano input/richieste e ricevono snapshot di stato replicati.

### `ENetRole` (LocalRole vs RemoteRole)
Ogni `AActor` replicato possiede due ruoli (`GetLocalRole()` e `GetRemoteRole()`):

| `GetLocalRole()` | Dove Accade | Significato |
| :--- | :--- | :--- |
| **`ROLE_Authority`** | Sul **Server** (o oggetti spawnati localmente solo sul Client) | Controllo autorevole: può modificare variabili replicate e decidere la logica di gameplay (`HasAuthority() == true`) |
| **`ROLE_AutonomousProxy`** | Sul **Client Owner** del proprio `Pawn`/`Character` | Il Client controlla localmente questo personaggio (input + Client-Side Prediction) |
| **`ROLE_SimulatedProxy`** | Sui **Client non-Owner** (tutti gli altri giocatori e nemici AI) | Il Client si limita a interpolare/simulare lo stato ricevuto dal Server |

> **Distinzione Cruciale (`HasAuthority()` vs `IsLocallyControlled()`)**:
> - `HasAuthority()` è `true` sul **Server** (per *tutti* i personaggi, anche quelli controllati da client remoti!).
> - `IsLocallyControlled()` è `true` sulla macchina che controlla fisicamente quel `Pawn` (Client Owner, oppure Listen Server per il proprio personaggio).
> - Su un **Listen Server**, per il personaggio dell'Host **entrambi** `HasAuthority()` e `IsLocallyControlled()` sono `true`!

---

## 2. Property Replication e `ReplicatedUsing` (`OnRep`)

Affinché un `AActor` replichi proprietà dal Server ai Client:
1. Nel costruttore dell'Actor: `bReplicates = true;` (e `SetReplicateMovement(true);` se si muove).
2. Marcare la proprietà con `UPROPERTY(Replicated)` o `UPROPERTY(ReplicatedUsing = OnRep_MyVar)`.
3. Fare l'override di `GetLifetimeReplicatedProps(...)` e registrare la variabile con `DOREPLIFETIME` o `DOREPLIFETIME_CONDITION`.

```cpp
// MyReplicatedChest.h
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MyReplicatedChest.generated.h"

UCLASS()
class MYGAME_API AMyReplicatedChest : public AActor
{
    GENERATED_BODY()

public:
    AMyReplicatedChest();

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    // Chiamato sul Server per aprire il forziere
    void OpenChest();

protected:
    UPROPERTY(ReplicatedUsing = OnRep_IsOpened, BlueprintReadOnly, Category = "Chest")
    bool bIsOpened = false;

    UFUNCTION()
    void OnRep_IsOpened();
};
```

```cpp
// MyReplicatedChest.cpp
#include "MyReplicatedChest.h"
#include "Net/UnrealNetwork.h"

AMyReplicatedChest::AMyReplicatedChest()
{
    bReplicates = true;
}

void AMyReplicatedChest::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AMyReplicatedChest, bIsOpened);
}

void AMyReplicatedChest::OpenChest()
{
    if (!HasAuthority()) return; // Solo il Server modifica stato replicato!

    bIsOpened = true;
    // ATTENZIONE: In C++ OnRep_IsOpened NON viene chiamato automaticamente sul Server!
    // Su un Listen Server dobbiamo chiamarlo manualmente se serve anche grafica/audio locale!
    OnRep_IsOpened();
}

void AMyReplicatedChest::OnRep_IsOpened()
{
    // Eseguito automaticamente sui Client quando bIsOpened cambia (inclusi Late Joiners!)
    UE_LOG(LogTemp, Log, TEXT("Stato forziere aggiornato: %s"), bIsOpened ? TEXT("Aperto") : TEXT("Chiuso"));
}
```

> **Trappola d'esame #1 (C++ `OnRep` vs Blueprint `RepNotify`)**:
> - In **Blueprint**, impostare una variabile `RepNotify` chiama `OnRep` **sia sul Server che sui Client**.
> - In **C++**, `ReplicatedUsing = OnRep_...` chiama la funzione **`OnRep` SOLO sui Client**, **MAI automaticamente sul Server**! Su un Listen Server devi invocare `OnRep_...()` manualmente dopo aver modificato la variabile sul Server.

### Condizioni di Replicazione (`DOREPLIFETIME_CONDITION`) & `FFastArraySerializer`
- `COND_OwnerOnly`: replica solo al Client Owner (es. inventario privato, munizioni dettagliate → risparmia banda e previene cheat).
- `COND_SkipOwner`: replica a tutti tranne all'Owner (es. dati che l'Owner già conosce localmente).
- `COND_InitialOnly`: replica una sola volta allo spawn iniziale.
- **`FFastArraySerializer`**: quando replichi un `TArray<FInventoryItem>` grande, la replicazione standard scansiona l'intero array; `FFastArraySerializer` replica **solo gli elementi aggiunti, rimossi o modificati (delta replication)**!

---

## 3. RPCs (Remote Procedure Calls): `Server`, `Client`, `NetMulticast`

Le RPC invocano funzioni su un'altra macchina attraverso la rete. Vanno usate per **eventi transitori** (sparo, input, esplosione), **MAI** per stato persistente (perché i *Late Joiners* non ricevono RPC passate — per lo stato persistente usa `ReplicatedUsing`!).

```mermaid
flowchart LR
    C[Client Owner] -->|Server RPC<br/>Richiede Ownership!| S[Server Authority]
    S -->|Client RPC<br/>Solo al Client Owner| C
    S -->|NetMulticast RPC<br/>Server + Tutti i Client Rilevanti| ALL[Tutti i Peer]
```

### Matrice di Esecuzione delle RPC (Domanda Garantita all'Esame!)

| Tipo RPC | Chiamata dal **Server** | Chiamata dal **Client Owner** | Chiamata da **Client non-Owner** |
| :--- | :--- | :--- | :--- |
| **`Server`** | Esegue sul Server | **Invia ed esegue sul Server** | **DROPPATA (Ignorata!)** |
| **`Client`** | **Invia ed esegue sul Client Owner** | Esegue localmente sul Client | Esegue localmente sul Client |
| **`NetMulticast`** | **Esegue su Server + tutti i Client rilevanti** | Esegue **solo localmente** sul Client | Esegue **solo localmente** sul Client |

### `Reliable` vs `Unreliable` e `WithValidation`
- **`Reliable`**: garantisce consegna e ordine (TCP-like su UDP). Usare **solo per eventi critici di gameplay** (es. morte, raccolta oggetto, attivazione abilità). Abusarne in `Tick()` satura il buffer di rete e **disconnette il Client**!
- **`Unreliable`**: può essere persa se c'è congestione, zero ritrasmissione. Usare per **effetti cosmetici** (suoni passi, particelle, aggiornamenti frequenti ad ogni frame).
- **`WithValidation`**: obbligatoria storicamente sulle `Server` RPC (richiede `MyRpc_Validate(...)` che restituisce `bool`; se ritorna `false`, il Server **disconnette immediatamente il Client** come possibile cheater!).

```cpp
// Dichiarazione in .h
UFUNCTION(Server, Reliable, WithValidation)
void ServerRequestFire(FVector_NetQuantize MuzzleLocation);

UFUNCTION(NetMulticast, Unreliable)
void MulticastPlayFireFX(FVector_NetQuantize MuzzleLocation);

// Implementazione in .cpp
bool AMyCharacter::ServerRequestFire_Validate(FVector_NetQuantize MuzzleLocation)
{
    return !MuzzleLocation.ContainsNaN();
}

void AMyCharacter::ServerRequestFire_Implementation(FVector_NetQuantize MuzzleLocation)
{
    // Logica autorevole (raycast, danno) sul Server
    MulticastPlayFireFX(MuzzleLocation);
}

void AMyCharacter::MulticastPlayFireFX_Implementation(FVector_NetQuantize MuzzleLocation)
{
    // Effetti visivi/sonori (saltare su Dedicated Server con !IsRunningDedicatedServer())
}
```

> **Trappola d'esame #2 (Ownership per Server RPC)**: Se un Client chiama una `Server` RPC su un `AActor` della scena di cui **non è Owner** (es. una leva o un forziere piazzato nel livello), la RPC viene **silenziosamente scartata**! Il Client deve sempre inviare la `Server` RPC tramite il proprio `APlayerController` o il proprio `APawn`/`ACharacter` (di cui possiede la Net Connection Ownership), passando il riferimento all'attore da interagire come parametro.

---

## 4. Ottimizzazione Networking & Profiling UE5

### Net Relevancy, Net Priority e Net Dormancy
- **Net Relevancy**: il Server invia aggiornamenti di un Actor solo ai Client entro `NetCullDistanceSquared` (o visibili), risparmiando banda e CPU. Impostare `bAlwaysRelevant = true` solo su attori globali (`GameState`, `PlayerState`).
- **Net Update Frequency**: quante volte al secondo il Server controlla le proprietà replicate (`NetUpdateFrequency`, default 100 Hz; abbassare a 10--30 Hz su oggetti lenti!).
- **Net Dormancy (`DORM_DormantAll`)**: congela la replicazione di oggetti statici/inattivi (es. porte chiuse, loot a terra) fino a chiamata esplicita di `FlushNetDormancy()`.

### Profiling: Comandi `stat` e Unreal Insights
- **`stat unit`**: mostra i tempi di **Frame**, **Game** (CPU Game Thread), **Draw** (CPU Render Thread), **GPU** e **RHIT** — il modo più rapido per capire immediatamente quale thread è il collo di bottiglia!
- **`stat net`**: monitora banda in/out (KB/s), packet loss, numero di Actor replicati e RPC al secondo.
- **`stat gpu`** / **`ProfileGPU` (`Ctrl+Shift+,`)**: dettaglio millisecondo per millisecondo dei pass di rendering GPU (Lumen, VSM, Nanite, PostProcess).
- **Unreal Insights**: profiler standalone di UE5 con tracing a bassissimo overhead (`-trace=cpu,gpu,frame,net,memory`) per analizzare frame spike, allocazioni memoria e traffico di rete in produzione.

---

## 5. Riepilogo Trappole d'Esame (Capitolo 05)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Chiamare una `Server` RPC su un attore del livello non posseduto dal Client | La RPC viene droppata silenziosamente dal motore | Chiamare la `Server` RPC sul proprio `PlayerController` o `Character` |
| Aspettarsi che `OnRep_Var()` in C++ scatti automaticamente sul Listen Server | In C++ `OnRep` scatta **solo sui Client** | Invocare `OnRep_Var()` manualmente sul Server dopo aver modificato la variabile |
| Usare `NetMulticast` per aprire una porta e mantenerla aperta | I *Late Joiners* vedranno la porta chiusa! | Usare una proprietà **`ReplicatedUsing = OnRep_IsOpen`** per lo stato persistente |
| Chiamare una RPC `Reliable` in `Tick()` | Satura il reliable buffer e forza il disconnect del Client | Usare `Unreliable` per eventi frequenti o Property Replication con `NetUpdateFrequency` |
| Non filtrare la logica cosmetica sul Dedicated Server | Spreco di CPU/memoria su server headless (tentando di spawnare VFX/UI) | Controllare `if (GetNetMode() != NM_DedicatedServer)` o `!IsRunningDedicatedServer()` |
