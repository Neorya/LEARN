# Unreal Engine 5 C++ & Blueprints — Percorso Completo di Certificazione

Questo percorso formativo copre integralmente la programmazione avanzata **Unreal Engine 5 in C++ e Blueprints** a livello di manuale d'esame e produzione AAA, dall'architettura `UObject`/Reflection/GC fino al Gameplay Ability System (GAS), Lumen/Nanite/Niagara, AI (Behavior Trees, StateTree, EQS) e Multiplayer Replication.

---

## Blueprint del Percorso di Certificazione

| Parametro | Dettaglio |
| :--- | :--- |
| **Target** | Gameplay Programmer, Systems Programmer, Technical Designer (Mid/Senior) |
| **Formato Esame** | Scelta multipla tecnica, analisi codice C++/UHT, debugging networking & GAS |
| **Durata Stimata** | 90--120 minuti |
| **Numero di Domande** | ~60 domande |
| **Punteggio Minimo** | 75% |
| **Versione Motore** | Unreal Engine 5.3 / 5.4 / 5.5 LTS |
| **Prerequisiti** | C++ moderno (puntatori, riferimenti, ereditarietà, template, smart pointers) |

### Domini d'Esame e Pesi Indicativi

| # | Dominio d'Esame | Peso | Capitolo di Riferimento |
| :-: | :--- | :-: | :--- |
| **1** | Architettura `UObject`/`AActor`/`UActorComponent`, UHT Reflection System & Garbage Collection | 20% | [Capitolo 01](docs/01_architettura_uobject_reflection_gc.md) |
| **2** | Gameplay Framework, Integrazione Ibrida C++ & Blueprints, UMG & Enhanced Input System | 20% | [Capitolo 02](docs/02_gameplay_framework_cpp_blueprints_input.md) |
| **3** | Gameplay Ability System (GAS): ASC, Attributes, GameplayEffects, GameplayTags & Prediction | 20% | [Capitolo 03](docs/03_gameplay_ability_system_gas.md) |
| **4** | Rendering UE5 (Nanite, Lumen, Niagara) & AI (Behavior Trees, Blackboard, StateTree, EQS) | 18% | [Capitolo 04](docs/04_rendering_lumen_nanite_niagara_ai.md) |
| **5** | Multiplayer Server-Authoritative, Property Replication (`ReplicatedUsing`), RPCs & Profiling | 22% | [Capitolo 05](docs/05_multiplayer_replication_rpc_ottimizzazione.md) |

---

## Indice del Corso

### Manuale Teorico (`docs/`)
1. [01 — Architettura UObject/AActor/UActorComponent, Reflection System & Garbage Collection](docs/01_architettura_uobject_reflection_gc.md)
   - Gerarchia `UObject` → `AActor` / `UActorComponent` / `USceneComponent`, `CreateDefaultSubobject`, `NewObject`, `SpawnActor`.
   - Unreal Header Tool (UHT), `UCLASS`, `USTRUCT`, `UENUM`, `UPROPERTY`, `UFUNCTION`, `GENERATED_BODY()`.
   - Garbage Collector Mark-and-Sweep, Reachability, `TObjectPtr<T>`, `TWeakObjectPtr<T>`, `TSoftObjectPtr<T>`, `TSubclassOf<T>` e Smart Pointers non-UObject (`TSharedPtr`/`TUniquePtr`).
2. [02 — Gameplay Framework, Integrazione Ibrida C++ & Blueprints & Enhanced Input System](docs/02_gameplay_framework_cpp_blueprints_input.md)
   - `UGameInstance`, `AGameModeBase`, `AGameStateBase`, `APlayerController`, `APlayerState`, `APawn`, `ACharacter`, `UCharacterMovementComponent`.
   - Integrazione C++ ↔ Blueprints: `BlueprintCallable`, `BlueprintPure`, `BlueprintImplementableEvent`, `BlueprintNativeEvent`, `EditDefaultsOnly` vs `EditInstanceOnly`, `meta=(BindWidget)` per UMG, `UDataAsset` e `UDataTable`.
   - Enhanced Input System: `UInputAction`, `UInputMappingContext`, Triggers, Modifiers, `UEnhancedInputLocalPlayerSubsystem`.
3. [03 — Gameplay Ability System (GAS): Attributes, GameplayEffects, GameplayTags & Prediction](docs/03_gameplay_ability_system_gas.md)
   - Architettura GAS: `UAbilitySystemComponent` (su `ACharacter` vs su `APlayerState` in multiplayer), `IAbilitySystemInterface`.
   - `UAttributeSet` (`FGameplayAttributeData`, `PreAttributeChange`, `PostGameplayEffectExecute`), `UGameplayEffect` (Instant, Duration, Infinite, Periodic, Execution Calculations).
   - `UGameplayAbility` (Instancing/Net Execution Policies, Cost/Cooldown, Ability Tasks), `FGameplayTag`, Gameplay Cues e Client-Side Prediction.
4. [04 — Rendering UE5 (Nanite, Lumen, Niagara) & AI (Behavior Trees, StateTree, EQS)](docs/04_rendering_lumen_nanite_niagara_ai.md)
   - Nanite Virtualized Geometry & Virtual Shadow Maps (VSM), Lumen Global Illumination (Software SDF vs Hardware Ray Tracing), Niagara VFX (CPU vs GPU Simulation, C++ `UNiagaraFunctionLibrary`).
   - AI in UE5: `AAIController`, NavMesh, `UAIPerceptionComponent`, Behavior Trees & Blackboard (`UBTTaskNode`, `UBTDecorator`, `UBTService`), StateTree e Environment Query System (EQS).
5. [05 — Multiplayer Replication, `ReplicatedUsing`, RPCs & Profiling](docs/05_multiplayer_replication_rpc_ottimizzazione.md)
   - Modello Server-Authoritative, `ENetRole` (`ROLE_Authority`, `ROLE_AutonomousProxy`, `ROLE_SimulatedProxy`), Ownership, Net Relevancy, Net Priority e Dormancy.
   - Property Replication (`UPROPERTY(Replicated)`, `ReplicatedUsing=OnRep_...`, `DOREPLIFETIME`, `DOREPLIFETIME_CONDITION`, `FFastArraySerializer`).
   - RPCs (`Server`, `Client`, `NetMulticast`, `Reliable` vs `Unreliable`, `WithValidation`) e Unreal Insights / `stat` commands.

### Laboratori Pratici *Learn by Doing* (`labs/`)
- [Lab 01 — Gameplay Ability System (GAS) in C++, Enhanced Input & Integrazione Blueprint/UMG](labs/lab01_gas_enhanced_input_cpp_bp/README.md)
- [Lab 02 — Multiplayer Server-Authoritative (`ReplicatedUsing` & RPCs) e Nemico AI con Perception + Behavior Tree / EQS](labs/lab02_multiplayer_replication_ai_statetree/README.md)

### Preparazione Esame (`exam_prep/`)
- [Mock Exam Completo con 18 Domande Ufficiali e Soluzioni Commentate](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)

### Guida PDF Stampabile
- [UNREAL_ENGINE_5_CPP_Study_Guide.pdf](UNREAL_ENGINE_5_CPP_Study_Guide.pdf) (sorgente LaTeX in [src_pdf/study_guide.tex](src_pdf/study_guide.tex))

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Architettura `UObject`/`AActor`/`UActorComponent`, Reflection System & Garbage Collection | [MD](./docs/01_architettura_uobject_reflection_gc.md) | [Dispensa PDF](./lezioni/01_architettura_uobject_reflection_gc/dispensa_01_architettura_uobject_reflection_gc.pdf) | [Slide PDF](./lezioni/01_architettura_uobject_reflection_gc/slide_01_architettura_uobject_reflection_gc.pdf) |
| **02** | 02 — Gameplay Framework, Integrazione Ibrida C++ & Blueprints & Enhanced Input System | [MD](./docs/02_gameplay_framework_cpp_blueprints_input.md) | [Dispensa PDF](./lezioni/02_gameplay_framework_cpp_blueprints_input/dispensa_02_gameplay_framework_cpp_blueprints_input.pdf) | [Slide PDF](./lezioni/02_gameplay_framework_cpp_blueprints_input/slide_02_gameplay_framework_cpp_blueprints_input.pdf) |
| **03** | 03 — Gameplay Ability System (GAS): Attributes, GameplayEffects, GameplayTags & Prediction | [MD](./docs/03_gameplay_ability_system_gas.md) | [Dispensa PDF](./lezioni/03_gameplay_ability_system_gas/dispensa_03_gameplay_ability_system_gas.pdf) | [Slide PDF](./lezioni/03_gameplay_ability_system_gas/slide_03_gameplay_ability_system_gas.pdf) |
| **04** | 04 — Rendering UE5 (Nanite, Lumen, Niagara) & AI (Behavior Trees, StateTree, EQS) | [MD](./docs/04_rendering_lumen_nanite_niagara_ai.md) | [Dispensa PDF](./lezioni/04_rendering_lumen_nanite_niagara_ai/dispensa_04_rendering_lumen_nanite_niagara_ai.pdf) | [Slide PDF](./lezioni/04_rendering_lumen_nanite_niagara_ai/slide_04_rendering_lumen_nanite_niagara_ai.pdf) |
| **05** | 05 — Multiplayer Replication, `ReplicatedUsing`, RPCs & Profiling | [MD](./docs/05_multiplayer_replication_rpc_ottimizzazione.md) | [Dispensa PDF](./lezioni/05_multiplayer_replication_rpc_ottimizzazione/dispensa_05_multiplayer_replication_rpc_ottimizzazione.pdf) | [Slide PDF](./lezioni/05_multiplayer_replication_rpc_ottimizzazione/slide_05_multiplayer_replication_rpc_ottimizzazione.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
