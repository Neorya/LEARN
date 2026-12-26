# 04 — Rendering UE5 (Nanite, Lumen, Niagara) & AI (Behavior Trees, StateTree, EQS)

## 1. Nanite Virtualized Geometry & Virtual Shadow Maps (VSM)

**Nanite** è il sistema di geometria virtualizzata di UE5 che permette di importare mesh da milioni di poligoni (es. asset Quixel Megascans / ZBrush) senza dover creare manualmente catene di LOD tradizionali né bake di Normal Map per il dettaglio geometrico.

### Come Funziona Internamente
- Nanite suddivide la mesh in **Cluster** (gruppi di ~128 triangoli) organizzati in un **DAG gerarchico** (*Directed Acyclic Graph*).
- A runtime la GPU seleziona dinamicamente i cluster alla risoluzione esatta del **pixel** sullo schermo (*pixel-scale detail*), eseguendo **GPU-driven culling** (Frustum, Occlusion tramite HZB e Backface culling) prima della rasterizzazione.
- **Virtual Shadow Maps (VSM)**: lavorano in coppia con Nanite per generare ombre ad altissima risoluzione con paging virtuale (solo le pagine visibili vengono renderizzate e cachate).

### Limiti di Nanite (Domande Frequenti d'Esame!)
- **Non supportato su**: materiali **Translucent** (vetro, acqua trasparente), materiali con deformazioni non supportate, Skeletal Mesh (fino a UE 5.4 era sperimentale/limitato; in UE 5.5+ supporto in espansione ma ancora con vincoli).
- **World Position Offset (WPO)** e **Masked Materials** (foglie): supportati da UE 5.1+, ma hanno un costo prestazionale significativo (disabilitano alcune ottimizzazioni di caching VSM — impostare sempre `World Position Offset Disable Distance`).
- **Platform Target**: richiede GPU moderne con Shader Model 6 (DX12, Vulkan, Metal Apple Silicon, PS5, Xbox Series X/S). Non gira su mobile low-end o DX11.

---

## 2. Lumen Global Illumination & Reflections

**Lumen** è il sistema dinamico di **Global Illumination (GI)** e **Riflessioni** completamente in tempo reale di UE5: elimina la necessità di fare baking di Lightmap (Lightmass) per ambienti con ciclo giorno/notte o luci distruttibili.

### Software Ray Tracing vs Hardware Ray Tracing

| Modalità Lumen | Meccanismo Tecnico | Pro | Contro |
| :--- | :--- | :--- | :--- |
| **Software Ray Tracing (Default)** | Usa **Signed Distance Fields (SDF)** delle mesh + **Lumen Surface Cache** (Cards) | Gira su GPU senza core Ray Tracing (es. GTX 1070+, console), ottimo rapporto qualità/FPS | Riflessi meno precisi su geometrie complesse o Skeletal Mesh; richiede mesh modulari chiuse |
| **Hardware Ray Tracing (HWRT)** | Traccia raggi direttamente sui triangoli tramite DXR / Vulkan RT | Massima accuratezza su riflessi speculari, supporto completo Skeletal Mesh e geometrie sottili | Costo GPU maggiore, richiede hardware RT |

> **Best Practice Lumen**: Per ottenere una Surface Cache pulita in Software Ray Tracing, costruisci gli ambienti con **mesh modulari separate** (muri, soffitti, pavimenti distinti) invece di un'unica gigantesca mesh monolitica con interni cavi, e usa **Post Process Volume** per regolare `Final Gather Quality` e `Lumen Scene Lighting Quality`.

---

## 3. Niagara VFX System

**Niagara** sostituisce il vecchio sistema Cascade con un'architettura modulare programmabile a nodi e HLSL.

- **Niagara System**: contenitore di uno o più Emitter che vengono istanziati nel mondo.
- **Niagara Emitter**: definisce il ciclo di vita delle particelle attraverso fasi ordinate: *Emitter Spawn* → *Emitter Update* → *Particle Spawn* → *Particle Update* → *Render*.
- **CPU Simulation vs GPU Simulation**:
  - **CPU Sim**: supporta collisioni fisiche complesse (Raycast verso il mondo), lettura da Blueprint/C++ e spawning di eventi verso altri emitter; limite pratico ~migliaia di particelle.
  - **GPU Sim**: simula **centinaia di migliaia / milioni di particelle** in parallelo su Compute Shaders! Richiede **Fixed Bounds** configurati esplicitamente (altrimenti le particelle spariscono appena l'origine esce dal frustum della camera!).

```cpp
// Spawning di un Niagara System da C++ con User Parameters
#include "NiagaraFunctionLibrary.h"
#include "NiagaraComponent.h"

void AMyWeaponActor::SpawnMuzzleVFX(const FVector& Location, const FRotator& Rotation, FLinearColor Tint)
{
    if (UNiagaraComponent* NiagaraComp = UNiagaraFunctionLibrary::SpawnSystemAtLocation(
            GetWorld(), MuzzleFlashSystem, Location, Rotation))
    {
        NiagaraComp->SetVariableLinearColor(FName("User.MuzzleColor"), Tint);
        NiagaraComp->SetVariableFloat(FName("User.Scale"), 1.5f);
    }
}
```

---

## 4. Intelligenza Artificiale in UE5: Behavior Trees, StateTree, EQS & Perception

```mermaid
flowchart LR
    PERC["UAIPerceptionComponent<br/>Sight / Hearing / Damage"] -->|Aggiorna chiavi| BB["UBlackboardComponent<br/>Memoria condivisa (TargetActor, LastLocation)"]
    BB <--> BT["UBehaviorTree / StateTree<br/>Decision Making"]
    BT -->|Interroga spazio 3D| EQS["Environment Query System (EQS)<br/>Trova copertura / linea di tiro"]
    BT -->|Comandi movimento| AIC["AAIController -> NavMesh (Recast)"]
```

### 4.1 `AAIController`, NavMesh e `UAIPerceptionComponent`
- **`AAIController`**: possiede il `Pawn`/`Character` nemico (esiste **solo sul Server** in multiplayer!).
- **Navigation Mesh (Recast/Detour)**: generata da `ANavMeshBoundsVolume`. Usa `UNavModifierVolume` per alterare il costo di attraversamento (es. fango/fuoco) e `ANavLinkProxy` per salti/scale tra isole di NavMesh disconnesse.
- **`UAIPerceptionComponent`**: gestisce sensi configurabili (`UAISenseConfig_Sight`, `UAISenseConfig_Hearing`, `UAISenseConfig_Damage`) tramite il delegato `OnTargetPerceptionUpdated`. Per essere rilevati da un senso che non sia automatico, gli attori bersaglio usano `UAIPerceptionStimuliSourceComponent`.

### 4.2 Behavior Trees & Blackboard
- **Blackboard (`UBlackboardData`)**: dizionario chiave-valore che memorizza lo stato dell'AI (es. `TargetActor`, `PatrolPoint`, `bCanSeePlayer`).
- **Behavior Tree (`UBehaviorTree`)**: albero gerarchico valutato **da sinistra a destra, dall'alto in basso**:
  - **Composites**:
    - `Selector` (OR logico): esegue i figli finché **uno riesce** (Success).
    - `Sequence` (AND logico): esegue i figli finché **uno fallisce** (Failure).
  - **Tasks (`UBTTaskNode`)**: foglia che esegue un'azione (`ExecuteTask` → restituisce `Succeeded`, `Failed` o `InProgress`; in caso di `InProgress` bisogna chiamare `FinishLatentTask()`).
  - **Decorators (`UBTDecorator`)**: condizioni attaccate ai nodi; proprietà fondamentale **`Observer Aborts`** (`None`, `Self`, `Lower Priority`, `Both`) che permette di interrompere immediatamente un ramo di priorità inferiore (es. Patrol) appena il player entra nella visuale!
  - **Services (`UBTService`)**: tick periodici attaccati a Composite/Task per aggiornare il Blackboard (es. calcolare la distanza dal bersaglio ogni 0.25s).

### 4.3 StateTree (UE 5.1+)
**StateTree** è il framework moderno di UE5 che combina i **Selector dei Behavior Trees** con gli **Stati e Transizioni delle Finite State Machines**, risultando più performante (data-oriented, compilato in array contigui) e più intuitivo per AI complesse, Smart Objects e logica di gioco.

### 4.4 Environment Query System (EQS)
EQS risponde a domande spaziali complesse come *"Qual è il miglior punto di copertura entro 15m fuori dalla linea di vista del player ma vicino alle munizioni?"*.
1. **Generators**: generano punti o attori candidati (es. `Points: Grid`, `Points: Donut`, `ActorsOfClass`).
2. **Tests**: filtrano (`Filter Only`) e/o assegnano un punteggio (`Score Only` / `Filter and Score`) ai candidati (es. `Trace` per linea di vista, `Distance`, `PathExists` su NavMesh, `Dot`).
3. Il candidato con lo score più alto viene restituito al Behavior Tree / StateTree tramite il nodo `Run EQS Query`.

---

## 5. Riepilogo Trappole d'Esame (Capitolo 04)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Applicare Nanite a un materiale `Translucent` | Nanite non supporta materiali traslucidi (fallback automatico o non renderizzato con Nanite) | Usare materiali `Opaque` o `Masked` per Nanite; disabilitare Nanite su vetri/acqua trasparenti |
| Niagara GPU Emitter che sparisce ruotando leggermente la camera | La CPU non conosce la posizione delle particelle simulate su GPU e fa frustum culling sul bounding box di default | Abilitare **`Fixed Bounds`** sull'Emitter GPU |
| AI bloccata in stato `Patrol` anche dopo aver avvistato il Player | Il Decorator sul ramo `Combat` ha `Observer Aborts = None` | Impostare `Observer Aborts = Lower Priority` (o `Both`) sul Decorator |
| Scrivere logica `AAIController` pensando che giri sui Client | `AAIController` esiste **solo sul Server** in multiplayer | Replicare lo stato visivo/animazioni sul `Pawn`/`Character`, mai sull'`AAIController` |
| Usare una gigantesca mesh unica per un intero edificio con Lumen Software RT | La Surface Cache (Cards) ha risoluzione insufficiente → artefatti luce/macchie scure | Costruire l'edificio con **mesh modulari separate** (muri, pavimenti, soffitti) |
