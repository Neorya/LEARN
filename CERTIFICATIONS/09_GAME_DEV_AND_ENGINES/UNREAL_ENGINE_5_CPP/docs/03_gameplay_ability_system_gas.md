# 03 — Gameplay Ability System (GAS): Attributes, GameplayEffects, GameplayTags & Prediction

## 1. Architettura del Gameplay Ability System (`GameplayAbilities` Plugin)

Il **Gameplay Ability System (GAS)** è il framework production-grade di Epic Games (usato in *Fortnite*, *Paragon*, *Lyra*) per costruire abilità, attributi RPG, buff/debuff, cooldown, costi e stato di combattimento **nativamente replicati e con Client-Side Prediction**.

```mermaid
flowchart TB
    ASC["UAbilitySystemComponent (ASC)<br/>Cuore del sistema (su PlayerState o Character)"]
    ATTR["UAttributeSet<br/>Health, MaxHealth, Mana, Armor"]
    GA["UGameplayAbility (GA)<br/>Logica Abilita', Cost, Cooldown, AbilityTasks"]
    GE["UGameplayEffect (GE)<br/>Modifica Attributi (Instant/Duration/Infinite) + Tag"]
    TAG["FGameplayTag / Container<br/>Stati gerarchici (State.Stunned, Ability.Fireball)"]
    GC["GameplayCues<br/>Effetti cosmetici VFX/SFX replicati a basso costo"]

    ASC --> ATTR
    ASC --> GA
    ASC --> TAG
    GA -->|Applica| GE
    GE -->|Modifica| ATTR
    GE -->|Concede| TAG
    GE -->|Trigger| GC
```

### Dove Posizionare l'`UAbilitySystemComponent` (ASC)?
Domanda **classicissima** da certificazione e colloquio senior:
1. **Su `ACharacter` (AI / Nemici / Minion)**: quando l'entità non effettua respawn e muore definitivamente. `OwnerActor = Character`, `AvatarActor = Character`.
2. **Su `APlayerState` (Giocatori Multiplayer)**: quando il personaggio può morire e fare respawn, ma attributi (XP, Livello, Cooldown, Abilità sbloccate) devono sopravvivere alla distruzione del `Pawn`! In questo caso:
   - `OwnerActor = APlayerState`
   - `AvatarActor = ACharacter`
   - Inizializzato con `ASC->InitAbilityActorInfo(PlayerState, Character)` in **`PossessedBy()`** (Server) e **`OnRep_PlayerState()`** (Client)!

### Modalità di Replicazione dell'ASC (`EGameplayEffectReplicationMode`)
- **`Full`**: replica tutti i `GameplayEffect` a tutti i client (Singleplayer).
- **`Mixed`** (**Standard per Player Multiplayer**): replica i `GameplayEffect` completi solo al Client Owner, e solo i `GameplayTag`/`GameplayCue` ai Simulated Proxies (risparmia enorme banda!). **Requisito**: l'`OwnerActor` (es. `PlayerState`) deve avere come Owner il `PlayerController`.
- **`Minimal`** (**Standard per AI/Nemici Multiplayer**): non replica i `GameplayEffect` a nessuno, solo Attributi, Tag e Cue.

---

## 2. `UAttributeSet` e Ciclo di Modifica degli Attributi

Un `UAttributeSet` contiene proprietà di tipo **`FGameplayAttributeData`**, che memorizza due valori distinti:
- **`BaseValue`**: valore permanente (modificato da `Instant` GameplayEffects, es. danno permanente agli HP o level-up).
- **`CurrentValue`**: valore effettivo attuale = `BaseValue` + tutti i modificatori attivi da `Duration`/`Infinite` GameplayEffects (es. buff temporaneo +20% attacco).

```cpp
// HeroAttributeSet.h
#pragma once

#include "CoreMinimal.h"
#include "AttributeSet.h"
#include "AbilitySystemComponent.h"
#include "HeroAttributeSet.generated.h"

#define ATTRIBUTE_ACCESSORS(ClassName, PropertyName) \
    GAMEPLAYATTRIBUTE_PROPERTY_GETTER(ClassName, PropertyName) \
    GAMEPLAYATTRIBUTE_VALUE_GETTER(PropertyName) \
    GAMEPLAYATTRIBUTE_VALUE_SETTER(PropertyName) \
    GAMEPLAYATTRIBUTE_VALUE_INITTER(PropertyName)

UCLASS()
class MYGAME_API UHeroAttributeSet : public UAttributeSet
{
    GENERATED_BODY()

public:
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Health, Category = "Attributes")
    FGameplayAttributeData Health;
    ATTRIBUTE_ACCESSORS(UHeroAttributeSet, Health)

    UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_MaxHealth, Category = "Attributes")
    FGameplayAttributeData MaxHealth;
    ATTRIBUTE_ACCESSORS(UHeroAttributeSet, MaxHealth)

    // Meta-Attribute (NON replicato!): usato sul Server per calcolare il danno prima di sottrarlo a Health
    UPROPERTY(BlueprintReadOnly, Category = "MetaAttributes")
    FGameplayAttributeData IncomingDamage;
    ATTRIBUTE_ACCESSORS(UHeroAttributeSet, IncomingDamage)

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    virtual void PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue) override;
    virtual void PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data) override;

protected:
    UFUNCTION()
    void OnRep_Health(const FGameplayAttributeData& OldHealth);

    UFUNCTION()
    void OnRep_MaxHealth(const FGameplayAttributeData& OldMaxHealth);
};
```

```cpp
// HeroAttributeSet.cpp (estratti chiave)
void UHeroAttributeSet::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    // REPNOTIFY_Always e' FONDAMENTALE per permettere al Client-Side Prediction di correggere errori!
    DOREPLIFETIME_CONDITION_NOTIFY(UHeroAttributeSet, Health, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UHeroAttributeSet, MaxHealth, COND_None, REPNOTIFY_Always);
}

void UHeroAttributeSet::OnRep_Health(const FGameplayAttributeData& OldHealth)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UHeroAttributeSet, Health, OldHealth);
}

void UHeroAttributeSet::PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue)
{
    Super::PreAttributeChange(Attribute, NewValue);
    // Ideale SOLO per clamping del CurrentValue (es. Health tra 0 e MaxHealth)
    if (Attribute == GetHealthAttribute())
    {
        NewValue = FMath::Clamp(NewValue, 0.f, GetMaxHealth());
    }
}

void UHeroAttributeSet::PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data)
{
    Super::PostGameplayEffectExecute(Data);

    // Eseguito DOPO un Instant GE sul BaseValue: posto corretto per clamping permanente, morte, UI, meta-attributi!
    if (Data.EvaluatedData.Attribute == GetIncomingDamageAttribute())
    {
        const float LocalDamage = GetIncomingDamage();
        SetIncomingDamage(0.f);
        if (LocalDamage > 0.f)
        {
            const float NewHealth = FMath::Clamp(GetHealth() - LocalDamage, 0.f, GetMaxHealth());
            SetHealth(NewHealth);
        }
    }
}
```

> **Trappola d'esame (`PreAttributeChange` vs `PostGameplayEffectExecute`)**:
> - `PreAttributeChange` viene chiamato prima che `CurrentValue` cambi (es. query di un buff): **usalo SOLO per clamping**, mai per scatenare eventi di gameplay (morte, suoni, danno), perché non modifica il `BaseValue` e viene chiamato anche durante ricalcoli di aggregatori.
> - `PostGameplayEffectExecute` viene chiamato **solo dopo modifiche `Instant` al `BaseValue`**: è qui che devi processare i **Meta-Attributes** (`IncomingDamage`), fare clamping definitivo di `Health` e notificare la morte del personaggio!

---

## 3. `UGameplayEffect` (GE)

Un `UGameplayEffect` è una classe **data-only** (configurata in Blueprint) che modifica Attributi, applica Tag e scatena Cue.

| Duration Policy | Effetto su `BaseValue` vs `CurrentValue` | Esempio |
| :--- | :--- | :--- |
| **`Instant`** | Modifica permanentemente **`BaseValue`** | Danno da spada, Pozione di cura immediata |
| **`Has Duration`** | Modifica temporaneamente **`CurrentValue`** (poi si rimuove) | Buff +30% Velocità per 5s, Cooldown abilità |
| **`Infinite`** | Modifica **`CurrentValue`** finché non viene rimosso manualmente | Effetto passivo di un equipaggiamento/armatura |
| **`Has Duration` / `Infinite` + `Period > 0`** | Applica tick **periodici** che modificano **`BaseValue`** (come tanti `Instant`!) | Veleno (DoT), Rigenerazione Mana al secondo |

### Modifiers vs Execution Calculations (`UGameplayEffectExecutionCalculation`)
- **Modifiers**: formule semplici (`Add`, `Multiply`, `Divide`, `Override`) con scalabili, `AttributeBased` o `SetByCaller` (valore passato a runtime tramite `FGameplayTag`, es. `Data.Damage`).
- **Execution Calculation (`UGameplayEffectExecutionCalculation`)**: classe C++ per formule complesse che catturano più attributi da Source e Target (es. `DannoFinale = (AttackPower * CritMultiplier) - TargetArmor`). Nota: le Execution Calculations **non** supportano Client-Side Prediction!

---

## 4. `UGameplayAbility` (GA), `FGameplayTag` e Prediction

### Proprietà Chiave di `UGameplayAbility`
- **Instancing Policy**:
  - `InstancedPerActor` (**più comune**): una sola istanza per Actor, può salvare stato tra attivazioni e usare Ability Tasks.
  - `InstancedPerExecution`: nuova istanza ad ogni attivazione (più costosa, permette attivazioni multiple concorrenti).
  - `NonInstanced`: usa il CDO, massima performance ma zero stato e niente Ability Tasks.
- **Net Execution Policy**:
  - `LocalPredicted`: il Client attiva subito l'abilità localmente (zero input lag!) e invia la richiesta al Server; se il Server rifiuta, GAS effettua **rollback** automatico!
  - `ServerOnly` / `ServerInitiated`: solo il Server può attivarla (es. abilità AI o eventi critici non predicibili).
- **Ciclo di Vita**: `CanActivateAbility()` → `ActivateAbility()` → `CommitAbility()` (applica Cost GE e Cooldown GE) → **Ability Tasks** (es. `UAbilityTask_PlayMontageAndWait`, `UAbilityTask_WaitGameplayEvent`) → **`EndAbility()`** (se dimentichi `EndAbility()`, l'abilità resta attiva per sempre bloccando se stessa!).

### `FGameplayTag` e `FGameplayTagContainer`
I **Gameplay Tags** sono etichette gerarchiche separate da punti (es. `State.Debuff.Stunned`, `Ability.Attack.Melee`) registrate nel `GameplayTagsManager` (zero errori di typo, confronto ultra-veloce).
Ogni `UGameplayAbility` gestisce nativamente:
- `AbilityTags`: identifica l'abilità.
- `ActivationBlockedTags`: impedisce l'attivazione se l'ASC possiede quel tag (es. `State.Debuff.Stunned`).
- `CancelAbilitiesWithTag`: cancella abilità attive con quel tag (es. saltare cancella `Ability.Movement.Crouch`).
- `ActivationOwnedTags`: concede temporaneamente tag all'ASC finché l'abilità è attiva.

---

## 5. Riepilogo Trappole d'Esame (Capitolo 03)

| Trappola | Comportamento Reale | Soluzione Corretta |
| :--- | :--- | :--- |
| Dimenticare `REPNOTIFY_Always` in `DOREPLIFETIME_CONDITION_NOTIFY` su un Attribute | Se il Client predice erroneamente un valore che poi torna uguale al precedente sul Server, `OnRep` non scatta e il Client resta desincronizzato | Usare sempre **`REPNOTIFY_Always`** + `GAMEPLAYATTRIBUTE_REPNOTIFY` |
| Mettere l'ASC sul `Character` per un player che fa respawn mantenendo cooldown/XP | Alla distruzione del `Character`, l'ASC e tutti gli attributi vanno persi | Mettere l'ASC su **`APlayerState`** e chiamare `InitAbilityActorInfo(PS, Char)` |
| Dimenticare di chiamare `EndAbility()` al termine di una `UGameplayAbility` | L'abilità rimane nello stato attivo impedendo riattivazioni future | Chiamare sempre `EndAbility()` in tutti i rami di uscita (inclusi `OnCancelled`/`OnInterrupted`) |
| Usare `PreAttributeChange` per triggerare la morte del personaggio | Viene invocato durante ricalcoli di `CurrentValue`, non è il punto autorevole per danni permanenti | Usare **`PostGameplayEffectExecute`** per gestire danni, Meta-Attributes e morte |
| Usare `ReplicationMode = Full` su 100 nemici AI in multiplayer | Satura la banda di rete replicando tutti i GE di tutti i nemici a tutti i client | Usare `Minimal` per AI e `Mixed` per i Player |
