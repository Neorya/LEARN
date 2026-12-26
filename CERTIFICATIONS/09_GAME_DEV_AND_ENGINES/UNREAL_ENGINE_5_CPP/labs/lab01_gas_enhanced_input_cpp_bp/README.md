# Lab 01 — Gameplay Ability System (GAS) in C++, Enhanced Input & Integrazione Blueprint/UMG

> **Modalità *Learn by Doing***: Questo laboratorio è un tutorial pratico passo-passo da realizzare da zero in un nuovo progetto **Unreal Engine 5 (C++ Third Person Template)**. Non sono presenti file pre-scritti: implementerai l'intera pipeline C++ ↔ Blueprints ↔ GAS ↔ Enhanced Input consolidando i Capitoli 01, 02 e 03.

---

## Obiettivi del Laboratorio
Al termine del lab avrai realizzato:
1. Un `APlayerState` proprietario dell'`UAbilitySystemComponent` (`EGameplayEffectReplicationMode::Mixed`) e di un `UAttributeSet` replicato (`Health`, `MaxHealth`, `Mana`, `IncomingDamage`).
2. Un `UGameplayEffect` di danno con `SetByCaller` e clamping autorevole in `PostGameplayEffectExecute()`.
3. Una `UGameplayAbility` (`GA_Fireball` o `GA_Heal`) con **Cost**, **Cooldown** e **GameplayTags**, attivata tramite **Enhanced Input System**.
4. Un Widget UMG collegato al C++ tramite `meta = (BindWidget)` che reagisce in tempo reale ai cambi di attributi.

---

## Prerequisiti
1. Crea un progetto **UE 5.3+ C++ — Third Person**.
2. Abilita il plugin **Gameplay Abilities** (`Edit → Plugins → Gameplay Abilities`) e riavvia l'Editor.
3. Apri `Source/MyProject/MyProject.Build.cs` e aggiungi i moduli a `PublicDependencyModuleNames`:
   - `"GameplayAbilities"`, `"GameplayTags"`, `"GameplayTasks"`, `"EnhancedInput"`, `"UMG"`.
4. Rigenera i file di progetto (Visual Studio / Rider) e compila.

---

## Step 1 — Creare `UHeroAttributeSet` con `REPNOTIFY_Always`

1. Crea una nuova classe C++ `UHeroAttributeSet` che eredita da `UAttributeSet`.
2. Definisci la macro `ATTRIBUTE_ACCESSORS(ClassName, PropertyName)` nell'header.
3. Dichiara gli attributi:
   - `FGameplayAttributeData Health;` (`ReplicatedUsing = OnRep_Health`)
   - `FGameplayAttributeData MaxHealth;` (`ReplicatedUsing = OnRep_MaxHealth`)
   - `FGameplayAttributeData IncomingDamage;` (**non replicato**, Meta-Attribute!)
4. Implementa:
   - `GetLifetimeReplicatedProps`: usa `DOREPLIFETIME_CONDITION_NOTIFY(..., COND_None, REPNOTIFY_Always);`.
   - `OnRep_Health` / `OnRep_MaxHealth`: chiama `GAMEPLAYATTRIBUTE_REPNOTIFY(...)`.
   - `PreAttributeChange`: esegui solo il clamp di `NewValue` tra `0.f` e `GetMaxHealth()`.
   - `PostGameplayEffectExecute`: se `Data.EvaluatedData.Attribute == GetIncomingDamageAttribute()`, sottrai `IncomingDamage` da `Health`, resetta `IncomingDamage` a `0`, e fai clamp di `Health` tra `0` e `MaxHealth`.

---

## Step 2 — Posizionare l'ASC su `APlayerState` e Collegarlo al `Character`

1. Crea una classe C++ `AHeroPlayerState` che eredita da `APlayerState` e implementa `IAbilitySystemInterface`:
   - Nel costruttore:
     - `AbilitySystemComponent = CreateDefaultSubobject<UAbilitySystemComponent>(TEXT("ASC"));`
     - `AbilitySystemComponent->SetIsReplicated(true);`
     - `AbilitySystemComponent->SetReplicationMode(EGameplayEffectReplicationMode::Mixed);`
     - `AttributeSet = CreateDefaultSubobject<UHeroAttributeSet>(TEXT("AttributeSet"));`
     - `NetUpdateFrequency = 100.0f;` (importante: il default di `PlayerState` è basso e rallenterebbe GAS!).
2. Nella classe `AMyCharacter` (che implementa anch'essa `IAbilitySystemInterface` delegando al `PlayerState`):
   - In **`PossessedBy(AController* NewController)`** (Server): chiama `InitAbilityActorInfo(PS, this)` e concede le abilità iniziali con `ASC->GiveAbility(FGameplayAbilitySpec(AbilityClass, 1))`.
   - In **`OnRep_PlayerState()`** (Client): chiama `InitAbilityActorInfo(PS, this)` per inizializzare l'ASC anche sul Client!
3. Configura `AHeroPlayerState` come Player State Class nel tuo `GameMode`.

---

## Step 3 — GameplayTags, GameplayEffects e GameplayAbility

1. In **Project Settings → GameplayTags**, aggiungi i tag gerarchici:
   - `Ability.Action.Heal`
   - `Cooldown.Action.Heal`
   - `State.Debuff.Stunned`
   - `Data.Damage`
2. Crea due Blueprint derivati da `UGameplayEffect`:
   - **`GE_Heal`**: `Duration Policy = Instant`, Modifier su `HeroAttributeSet.Health`, Operation `Add`, Magnitude `+25.0`.
   - **`GE_Heal_Cooldown`**: `Duration Policy = Has Duration` (`3.0s`), componente `Target Tags Gameplay Effect Component` che concede `Cooldown.Action.Heal`.
3. Crea una `UGameplayAbility` (in C++ o Blueprint `GA_Heal`):
   - `Instancing Policy = InstancedPerActor`, `Net Execution Policy = LocalPredicted`.
   - Imposta `AbilityTags = Ability.Action.Heal`, `ActivationBlockedTags = State.Debuff.Stunned`, `CooldownGameplayEffectClass = GE_Heal_Cooldown`.
   - In `ActivateAbility`: chiama **`CommitAbility()`**; se `true`, applica `GE_Heal` a te stesso (`ApplyGameplayEffectToOwner`) e chiama sempre **`EndAbility()`**!

---

## Step 4 — Attivazione via Enhanced Input & HUD UMG (`BindWidget`)

1. Crea un `UInputAction` chiamato **`IA_Heal`** (`Value Type: Digital (bool)`) e mappalo al tasto **`H`** nel tuo `IMC_Default`.
2. In `AMyCharacter::SetupPlayerInputComponent`, collega `IA_Heal` su `ETriggerEvent::Started` ad una funzione che invoca `ASC->TryActivateAbilitiesByTag(FGameplayTagContainer(FGameplayTag::RequestGameplayTag("Ability.Action.Heal")))`.
3. Crea una classe C++ `UHeroHudWidget : public UUserWidget` con:
   - `UPROPERTY(meta = (BindWidget)) TObjectPtr<UProgressBar> HealthBar;`
   - In `NativeConstruct()`, registra un listener `ASC->GetGameplayAttributeValueChangeDelegate(UHeroAttributeSet::GetHealthAttribute()).AddUObject(this, &UHeroHudWidget::OnHealthChanged);` per aggiornare la percentuale `Health / MaxHealth`.
4. Crea il Blueprint Widget `WBP_HeroHUD` figlio di `UHeroHudWidget`, aggiungi una `ProgressBar` chiamata esattamente **`HealthBar`** e aggiungilo al Viewport nel `PlayerController`.

### Checklist di Verifica Finale
- [ ] Premi Play in PIE (**Net Mode: Play As Listen Server**, 2 Player).
- [ ] Apri la console (`~`) e digita **`showdebug abilitysystem`**: verifica che `Health`, `MaxHealth` e `GA_Heal` compaiano nell'overlay GAS.
- [ ] Premi `H`: `Health` aumenta di +25, la `HealthBar` UMG si aggiorna istantaneamente, e premendo nuovamente `H` entro 3 secondi l'abilità viene bloccata dal tag `Cooldown.Action.Heal`.
- [ ] Distruggi e respawna il `Character` sul Server: l'`ASC` sul `PlayerState` preserva lo stato senza errori!
