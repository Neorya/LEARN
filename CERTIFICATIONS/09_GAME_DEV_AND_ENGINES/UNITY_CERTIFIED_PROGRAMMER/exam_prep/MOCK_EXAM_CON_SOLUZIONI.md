# Mock Exam — Unity Certified Professional: Programmer & Associate

**Istruzioni**: 18 domande realistiche stile certificazione ufficiale Unity (Associate + Professional). Tempo consigliato: **35 minuti**. Soglia di superamento: **13/18 (72%)**. Apri `<details>` dopo aver scelto la tua risposta per verificare la spiegazione completa.

---

### Domanda 1 — MonoBehaviour Execution Order
Un `GameObject` attivo nella scena ha un componente `HealthManager` che è **disabilitato** nell'Inspector (`enabled = false`) all'avvio della scena. Quali callback del lifecycle vengono eseguiti all'avvio della scena?

- A) `Awake()`, `OnEnable()`, `Start()`
- B) Solo `Awake()`
- C) Nessuno finché non viene impostato `enabled = true`
- D) `Awake()` e `Start()`, ma non `OnEnable()`

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B — Solo `Awake()`**

`Awake()` viene eseguito quando lo script viene caricato su un `GameObject` attivo nella gerarchia, **anche se il componente stesso è disabilitato (`enabled = false`)**. `OnEnable()` e `Start()` vengono invece eseguiti solo quando il componente viene effettivamente abilitato. Se l'intero `GameObject` fosse inattivo (`activeSelf = false`), invece, nemmeno `Awake()` verrebbe eseguito finché il `GameObject` non viene attivato.
</details>

---

### Domanda 2 — Fake Null e `UnityEngine.Object`
Osserva il seguente codice C# in Unity:
```csharp
Destroy(targetEnemy);
// Nel frame successivo:
Vector3 pos = targetEnemy?.transform.position ?? Vector3.zero;
```
Cosa accade nel frame successivo?

- A) `pos` viene impostato correttamente a `Vector3.zero` senza eccezioni.
- B) Viene lanciata una `MissingReferenceException` (o comportamento non valido) perché `?.` bypassa l'operatore `==` di `UnityEngine.Object`.
- C) `Destroy()` distrugge immediatamente l'oggetto C# sul heap prima della riga successiva.
- D) Il compilatore C# segnala errore di compilazione perché `?.` è vietato su `MonoBehaviour`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

`UnityEngine.Object` fa l'override dell'operatore `==` per controllare se il puntatore C++ nativo sottostante è stato distrutto. Gli operatori C# `?.` e `??` effettuano un controllo sul riferimento C# puro (che resta vivo finché il Garbage Collector non lo raccoglie), bypassando l'override di Unity. La forma sicura è sempre: `if (targetEnemy != null) { ... }`.
</details>

---

### Domanda 3 — Serializzazione di Dizionari
Vuoi esporre e serializzare una `Dictionary<string, int>` nell'Inspector di Unity all'interno di un `MonoBehaviour`. Qual è l'approccio corretto?

- A) Aggiungere `[SerializeField]` direttamente sopra `private Dictionary<string, int> _stats;`.
- B) Aggiungere `[System.Serializable]` sopra la dichiarazione del campo `Dictionary`.
- C) Implementare `ISerializationCallbackReceiver` convertendo il dizionario da/verso due `List<T>` (o una `List<CustomStruct>`) serializzate.
- D) Rendere il dizionario `public static`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: C**

Il serializzatore nativo di Unity **non supporta `Dictionary<K, V>`** né campi `static`. Per serializzare un dizionario occorre implementare `ISerializationCallbackReceiver` (`OnBeforeSerialize` e `OnAfterDeserialize`) appoggiandosi a strutture serializzabili come `List<T>` o array.
</details>

---

### Domanda 4 — ScriptableObject Persistenza Runtime
Uno sviluppatore memorizza gli HP del giocatore in un campo `[SerializeField] private float currentHealth;` di uno `ScriptableObject` e lo modifica durante il gioco. Cosa succede in Unity Editor rispetto a una Build Windows/Android?

- A) Le modifiche persistono su disco sia in Editor che in Build.
- B) Le modifiche non persistono né in Editor né in Build.
- C) In Editor le modifiche persistono sull'asset dopo aver fermato il Play Mode; in Build si resettano ad ogni avvio del gioco.
- D) Unity lancia un'eccezione `ReadOnlyAssetException` in Build.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: C**

Nell'Editor gli asset `ScriptableObject` vengono modificati in memoria e mantenuti tra le sessioni di Play Mode. Nelle Build standalone gli asset sono di sola lettura su disco: le modifiche in RAM durano per la sessione corrente (anche tra cambi di scena) ma vengono perse alla chiusura dell'app. Per evitare di sporcare l'asset in Editor, usa `[NonSerialized]` per lo stato runtime e inizializzalo in `OnEnable()`.
</details>

---

### Domanda 5 — Event Channels e Memory Leaks
Un pannello UI si registra in `OnEnable()` ad un `IntEventChannelSO` con `scoreChannel.OnEventRaised += UpdateUI;`, ma lo sviluppatore dimentica di fare `-=` in `OnDisable()`. La scena UI viene scaricata e ricaricata 10 volte. Qual è la conseguenza?

- A) Nessuna, Unity pulisce automaticamente gli eventi C# quando il `MonoBehaviour` viene distrutto.
- B) L'asset `ScriptableObject` mantiene un riferimento forte ai vecchi `ScoreUI` distrutti, causando memory leak e `MissingReferenceException` all'invocazione dell'evento.
- C) Il compilatore IL2CPP rimuove automaticamente i listener orfani.
- D) L'evento smette di funzionare dopo il primo cambio scena.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Un `ScriptableObject` Event Channel vive oltre il ciclo di vita della scena. Se un `MonoBehaviour` non esegue `-=` in `OnDisable()` (o `OnDestroy()`), il delegato `Action` nello `ScriptableObject` trattiene il wrapper C# del `MonoBehaviour` impedendone la raccolta dal GC e invocando metodi su un oggetto distrutto.
</details>

---

### Domanda 6 — `DontDestroyOnLoad`
Chiami `DontDestroyOnLoad(gameObject);` in `Awake()` su un `GameObject` chiamato `AudioSystem`, che nella Hierarchy è figlio di un oggetto vuoto `---MANAGERS---`. Cosa succede quando carichi una nuova scena con `LoadSceneMode.Single`?

- A) `AudioSystem` sopravvive correttamente, mentre `---MANAGERS---` viene distrutto.
- B) Entrambi sopravvivono al cambio scena.
- C) Unity emette un warning e `AudioSystem` viene distrutto insieme al parent `---MANAGERS---`.
- D) `AudioSystem` viene automaticamente spostato alla radice da Unity.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: C**

`DontDestroyOnLoad` funziona **esclusivamente su GameObject radice** (senza parent). Se chiamato su un figlio, Unity segnala un warning e l'oggetto viene comunque distrutto al cambio scena. Bisogna chiamare `transform.SetParent(null)` prima di `DontDestroyOnLoad(gameObject)`.
</details>

---

### Domanda 7 — Fisica: Static Collider vs Kinematic Rigidbody
Hai una piattaforma mobile che si muove continuamente avanti e indietro via script. Per risparmiare memoria non le hai aggiunto un `Rigidbody`, lasciando solo un `BoxCollider`, e ne aggiorni `transform.position` in `Update()`. Qual è il problema principale?

- A) Il giocatore non può salire sopra un `BoxCollider` senza `Rigidbody`.
- B) Spostare uno Static Collider a runtime forza PhysX a ricostruire la struttura spaziale statica ad ogni frame, causando un grave calo di performance CPU e attrito/collisioni imprecise.
- C) `transform.position` è di sola lettura sugli oggetti con `BoxCollider`.
- D) Non c'è alcun problema, è la pratica consigliata in Unity.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Un oggetto con `Collider` ma senza `Rigidbody` è uno **Static Collider**. PhysX assume che non si muova mai. Qualsiasi collider destinato a muoversi via codice/animazione deve avere un `Rigidbody` impostato come **`isKinematic = true`** e va spostato con `rb.MovePosition()` / `rb.MoveRotation()` in `FixedUpdate()`.
</details>

---

### Domanda 8 — `LayerMask` e `Physics.Raycast`
Un collega ha scritto il seguente codice per colpire solo oggetti sul layer `"Enemy"` (indice 8):
```csharp
int enemyLayer = LayerMask.NameToLayer("Enemy");
Physics.Raycast(origin, dir, out RaycastHit hit, 100f, enemyLayer);
```
Il raycast ignora i nemici e colpisce invece oggetti sul layer `3` (`Ignore Raycast` / custom). Perché?

- A) `Physics.Raycast` non supporta il parametro `layerMask` come `int`.
- B) `LayerMask.NameToLayer("Enemy")` restituisce l'indice del layer (`8`), ma `Physics.Raycast` richiede una **bitmask** (`1 << 8` = `256`); il valore `8` in binario è `00001000`, che corrisponde al bit 3 (layer 3).
- C) Il layer 8 è riservato internamente da Unity.
- D) Bisogna passare `~enemyLayer`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Errore classicissimo d'esame! `NameToLayer` ritorna l'indice (0–31). Per ottenere la bitmask si deve fare shift bitwise `1 << LayerMask.NameToLayer("Enemy")` oppure usare direttamente `LayerMask.GetMask("Enemy")`.
</details>

---

### Domanda 9 — `FixedUpdate` e Input Polling
Perché è sconsigliato leggere `Input.GetKeyDown(KeyCode.Space)` all'interno di `FixedUpdate()` per far saltare il personaggio?

- A) `Input.GetKeyDown` lancia un'eccezione se chiamato in `FixedUpdate`.
- B) `FixedUpdate` può essere eseguito 0 volte oppure 2+ volte durante un singolo frame di `Update`, causando salti persi o doppi salti.
- C) `FixedUpdate` gira su un thread secondario dove `Input` non è accessibile.
- D) `Rigidbody.AddForce` non funziona se chiamato nello stesso frame dell'input.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Gli stati di input vengono aggiornati al ritmo di `Update()`. Se il framerate è alto (es. 144 FPS) e la fisica gira a 50 Hz, in molti frame `FixedUpdate()` non viene chiamato affatto, perdendo il `GetKeyDown` di quel singolo frame. Viceversa, a 25 FPS `FixedUpdate()` gira due volte nello stesso frame, leggendo `true` due volte.
</details>

---

### Domanda 10 — New Input System Callback Phases
Con il New Input System, hai configurato un'azione `ChargeAttack` di tipo `Button` con una Interaction **`Hold`** (durata 1.0s). Il giocatore preme il tasto e lo rilascia dopo **0.4 secondi**. Quale sequenza di callback viene invocata?

- A) `started` → `performed` → `canceled`
- B) `started` → `canceled` (senza `performed`)
- C) Solo `canceled`
- D) Nessun callback

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Con l'interaction `Hold`, `started` scatta alla pressione del tasto; `performed` scatta solo se il tasto rimane premuto per l'intera durata (1.0s). Rilasciandolo a 0.4s, l'interaction fallisce e viene invocato direttamente `canceled`.
</details>

---

### Domanda 11 — Animator Controller e Performance
Stai ottimizzando un gioco mobile con 40 personaggi animati sullo schermo. Nel codice di aggiornamento dell'Animator vedi:
```csharp
animator.SetFloat("MoveSpeed", speed);
animator.SetBool("IsRunning", speed > 0.5f);
```
Inoltre, i giocatori lamentano un ritardo di mezzo secondo quando premono il tasto di salto durante la corsa. Quali due interventi risolvono entrambi i problemi?

- A) Usare `Animator.StringToHash` in campi `static readonly int` e disabilitare `Has Exit Time` sulla transizione verso lo stato `Jump`.
- B) Spostare le chiamate in `FixedUpdate` e abilitare `Apply Root Motion`.
- C) Sostituire `Animator` con `Animation` legacy e aumentare `Transition Duration` a 1.0s.
- D) Impostare `Culling Mode` su `Always Animate` e attivare `Write Defaults`.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: A**

`Animator.StringToHash` evita il calcolo ripetuto dell'hash della stringa ad ogni frame per ogni personaggio. Disabilitare `Has Exit Time` sulla transizione `Run -> Jump` permette all'Animator di transizionare immediatamente alla pressione del salto invece di attendere la fine del ciclo corrente di corsa.
</details>

---

### Domanda 12 — URP vs HDRP e SRP Batcher
Quale affermazione riguardo all'**SRP Batcher** in Universal Render Pipeline (URP) è **VERA**?

- A) L'SRP Batcher unisce fisicamente più mesh in una singola Draw Call.
- B) L'SRP Batcher funziona anche tra materiali diversi purché condividano uno shader SRP compatibile, riducendo l'overhead CPU dei SetPass calls mantenendo i dati materiale persistenti in GPU.
- C) L'SRP Batcher richiede l'uso di `MaterialPropertyBlock` su ogni `MeshRenderer`.
- D) L'SRP Batcher è disponibile solo in HDRP e Built-in Pipeline.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

L'SRP Batcher **non** riduce il numero di Draw Calls, ma accelera drasticamente il loop di rendering CPU evitando di ricaricare i buffer dei materiali ad ogni oggetto. Al contrario, `MaterialPropertyBlock` **disabilita** l'SRP Batcher per quel renderer.
</details>

---

### Domanda 13 — Lighting: Baked GI e Oggetti Dinamici
Una stanza interna è illuminata esclusivamente da luci con `Mode = Baked`. Le pareti e i pavimenti sono illuminati magnificamente, ma il personaggio del giocatore (dinamico) appare piatto e scurissimo. Qual è la soluzione più leggera e corretta?

- A) Cambiare tutte le luci da `Baked` a `Realtime`.
- B) Aggiungere un **Light Probe Group** nella stanza e rigenerare il lighting.
- C) Spuntare `Contribute GI` sul `SkinnedMeshRenderer` del personaggio.
- D) Aggiungere una `Directional Light` con intensità 5.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Le Lightmap baked funzionano solo su geometria statica (`Contribute GI`). Per trasmettere l'illuminazione indiretta e baked agli oggetti dinamici in movimento con costo CPU/GPU minimo si utilizzano i **Light Probes**.
</details>

---

### Domanda 14 — Profiling: CPU-Bound vs GPU-Bound
Analizzando una Development Build nel Unity Profiler, noti che il Main Thread passa il 65% del frame time all'interno di `Gfx.WaitForPresentOnGfxThread`. Cosa indica questo dato?

- A) Il gioco è pesantemente CPU-Bound a causa di script C# lenti.
- B) Il gioco è **GPU-Bound**: la CPU ha finito il lavoro del frame e sta aspettando che la GPU completi il rendering.
- C) Il Garbage Collector sta bloccando il thread di rendering.
- D) La scena ha troppi `FixedUpdate` per frame.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

`Gfx.WaitForPresentOnGfxThread` significa che la CPU attende il completamento del frame da parte della GPU (o il VSync se `WaitForTargetFPS` è presente). Per ottimizzare bisogna intervenire sul lato GPU (overdraw, shader complexity, risoluzione, ombre, numero di triangoli).
</details>

---

### Domanda 15 — Zero-Allocation C# e Garbage Collection
Quale delle seguenti istruzioni eseguite in `Update()` genera allocazioni sul Managed Heap (GC Alloc)?

- A) `if (other.CompareTag("Player"))`
- B) `int count = Physics.RaycastNonAlloc(ray, _buffer, 50f);`
- C) `if (other.tag == "Player")`
- D) `transform.position += Vector3.forward * (speed * Time.deltaTime);`

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: C**

Accedere alla proprietà `.tag` di `Component`/`GameObject` copia una nuova `string` dal layer nativo C++ al Managed Heap C# ad ogni chiamata, generando GC Alloc. `CompareTag("Player")` esegue il confronto direttamente lato nativo con **0 byte** allocati.
</details>

---

### Domanda 16 — Addressables Asset System
Quando carichi un prefab tramite `AsyncOperationHandle<GameObject> handle = Addressables.LoadAssetAsync<GameObject>(assetRef);`, cosa devi fare quando il livello finisce e l'asset non serve più?

- A) Chiamare `Resources.UnloadUnusedAssets()` e basta.
- B) Chiamare `Addressables.Release(handle)` per decrementare il reference count e liberare la memoria dell'AssetBundle.
- C) Impostare `handle = default;` affinché il GC lo liberi automaticamente.
- D) Chiamare `Destroy(handle.Result)` direttamente sul prefab asset.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

Addressables usa un **reference counting esplicito**. Ogni chiamata `LoadAssetAsync` (o `InstantiateAsync`) va bilanciata da `Addressables.Release(handle)` (o `Addressables.ReleaseInstance(go)`), altrimenti gli asset e i relativi AssetBundle restano in RAM per tutta la durata dell'applicazione.
</details>

---

### Domanda 17 — DOTS: Job System e Native Containers
Stai scrivendo un `IJobParallelFor` compilato con `[BurstCompile]` che elabora un `NativeArray<float3>` allocato per la durata di un singolo job (completato nello stesso frame o entro 2 frame). Quale `Allocator` devi usare e quale obbligo hai?

- A) `Allocator.Persistent`, liberato automaticamente dal GC.
- B) `Allocator.TempJob`, con obbligo di chiamare `.Dispose()` al completamento del Job.
- C) `Allocator.Temp`, che può essere passato ai Job asincroni multi-frame.
- D) `new float3[1000]` gestito standard, compatibile con Burst.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

`Allocator.Temp` non può essere passato ai Job asincroni (è solo per il thread corrente entro 1 frame); gli array managed `float3[]` non sono permessi in Burst/Jobs. `Allocator.TempJob` è l'allocatore ottimizzato per i Job (fino a 4 frame) e richiede **sempre** `.Dispose()` manuale dopo `jobHandle.Complete()`.
</details>

---

### Domanda 18 — Netcode for GameObjects (NGO)
In un gioco multiplayer Server-Authoritative con **Netcode for GameObjects**, un Client deve notificare al Server che il giocatore ha premuto il tasto per raccogliere un oggetto, e il Server deve aggiornare il punteggio visibile a tutti i giocatori (inclusi eventuali *Late Joiners*). Qual è l'architettura corretta?

- A) Il Client aggiorna direttamente una `NetworkVariable<int>` con `WritePermission.Everyone` e invia un `ClientRpc`.
- B) Il Client invia un `[Rpc(SendTo.Server)]` (o `[ServerRpc]`) al Server; il Server valida la raccolta e aggiorna una `NetworkVariable<int>` con `WritePermission.Server`.
- C) Il Server aggiorna una variabile `int` normale in `Update()` e tutti i Client la leggono tramite `FindObjectOfType`.
- D) Il Client invia un `[Rpc(SendTo.ClientsAndHost)]` senza passare dal Server.

<details>
<summary>Mostra Risposta e Spiegazione</summary>

**Risposta Corretta: B**

In un'architettura Server-Authoritative, il Client invia una richiesta tramite Server RPC (`[Rpc(SendTo.Server)]`), il Server verifica la legittimità (anti-cheat) e aggiorna lo stato autorevole in una `NetworkVariable<int>` (`WritePermission.Server`). Le `NetworkVariable` replicano automaticamente il valore corrente anche ai client che si connettono in ritardo (*Late Joiners*), a differenza dei semplici RPC.
</details>
