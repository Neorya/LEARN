# Lab 02 — Ottimizzazione URP/Profiler, Asset Streaming con Addressables & Multiplayer con Netcode for GameObjects

> **Modalità *Learn by Doing***: Laboratorio guidato da eseguire interamente da zero in Unity (2022.3 LTS o Unity 6 LTS, template **3D URP**). Consolidi i Capitoli 04 e 05: rendering SRP Batcher, profiling reale, Addressables e Netcode for GameObjects (NGO).

---

## Obiettivi del Laboratorio
1. Verificare e ottimizzare le Draw Calls e i SetPass Calls con **Frame Debugger** e **SRP Batcher**.
2. Caricare e scaricare dinamicamente un prefab pesante tramite **Addressables** monitorando il **Memory Profiler**.
3. Costruire una scena multiplayer **Server-Authoritative** con **Netcode for GameObjects** (movimento sincronizzato, `NetworkVariable<int>` per la salute e `[Rpc(SendTo.Server)]` per il danno).

---

## Prerequisiti
Installa via **Window → Package Manager** (Unity Registry):
- `Addressables` (`com.unity.addressables`)
- `Netcode for GameObjects` (`com.unity.netcode.gameobjects`)
- `Memory Profiler` (`com.unity.memoryprofiler`)
- *(Opzionale per test locale veloce)* `Multiplayer Play Mode` (Unity 6) o `ParrelSync` (Unity 2022 LTS).

---

## Step 1 — Analisi URP, SRP Batcher e Frame Debugger

1. Crea una scena `Lab02_Rendering` con 50 cubi usando 5 materiali diversi basati tutti sullo shader `Universal Render Pipeline/Lit`.
2. Apri **Window → Analysis → Frame Debugger** e clicca **Enable**.
3. Osserva la voce **`SRP Batch`**: nonostante i 5 materiali diversi, URP li raggruppa in un unico SRP Batch perché condividono lo stesso shader compatibile SRP.
4. Crea uno script di test che su 25 cubi imposta un `MaterialPropertyBlock` (colore casuale):
   - Riapri il **Frame Debugger** e verifica come quei 25 cubi **escano dall'SRP Batch** aumentando i SetPass calls!
   - Rimuovi il `MaterialPropertyBlock` e sperimenta invece **GPU Instancing** (spunta `Enable GPU Instancing` sul materiale e disattiva temporaneamente SRP Batcher nel URP Asset per confrontare le Draw Calls).

---

## Step 2 — Caricamento Asincrono con Addressables

1. Apri **Window → Asset Management → Addressables → Groups** e clicca **Create Addressables Settings**.
2. Crea un Prefab `HeavyProp` (es. una mesh complessa con una texture 2K) e spunta la casella **Addressable** in alto nel suo Inspector. Assegna l'indirizzo logico `"props/heavy_prop"`.
3. Crea `Assets/Scripts/AssetLoader/AddressablePropLoader.cs`:
   - Serializza `[SerializeField] private AssetReferenceGameObject propRef;`.
   - Aggiungi due metodi pubblici (collegabili a due pulsanti UI `Load` e `Unload`):
     - `LoadPropAsync()`: chiama `Addressables.InstantiateAsync(propRef, Vector3.zero, Quaternion.identity)` e salva l'istanza in `_spawnedInstance`.
     - `UnloadProp()`: chiama `Addressables.ReleaseInstance(_spawnedInstance)` e imposta `_spawnedInstance = null`.
4. Apri **Window → Asset Management → Addressables → Event Viewer** (abilitando *Send Profiler Events* nelle impostazioni Addressables):
   - Premi Play, clicca `Load` e verifica che il reference count salga a `1`.
   - Clicca `Unload` e verifica che il reference count torni a `0` e la memoria venga liberata.

---

## Step 3 — Setup Netcode for GameObjects (Server-Authoritative)

1. Crea una nuova scena `Lab02_Multiplayer`.
2. Crea un GameObject `NetworkManager`, aggiungi il componente **`NetworkManager`** e seleziona **`UnityTransport`** come Network Transport.
3. Crea un Prefab `NetworkPlayer` (una `Capsule`):
   - Aggiungi **`NetworkObject`** e **`NetworkTransform`** (o `ClientNetworkTransform` se vuoi testare client authority, ma per questo lab tieni **`NetworkTransform` Server-Authoritative**).
   - Registra `NetworkPlayer` come **Player Prefab** dentro `NetworkManager`.
4. Crea `Assets/Scripts/Networking/NetworkPlayerController.cs` che eredita da `NetworkBehaviour`:
   - Dichiara `public NetworkVariable<int> Health = new(100, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Server);`.
   - In `OnNetworkSpawn()`, sottoscrivi `Health.OnValueChanged` per loggare i cambi di HP. (Ricorda `OnNetworkDespawn()` per `-=`!).
   - In `Update()`, se `!IsOwner` fai `return;`!
   - Quando l'Owner preme `WASD`, invia il vettore di input al Server via `[Rpc(SendTo.Server)] SubmitMoveRpc(Vector2 input)` affinché sia il Server a muovere il `Transform`.
   - Quando l'Owner preme `K`, invia `[Rpc(SendTo.Server)] RequestDamageRpc(int amount)` affinché il Server decrementi `Health.Value`.
5. Crea una minima UI `NetworkHud` (o `OnGUI`) con 2 bottoni: **Start Host** (`NetworkManager.Singleton.StartHost()`) e **Start Client** (`NetworkManager.Singleton.StartClient()`).

---

## Step 4 — Verifica Multiplayer (Host + Client)

1. Fai una Build Desktop (o usa **Multiplayer Play Mode** in Unity 6 per aprire un Virtual Player).
2. Avvia la prima istanza come **Host** e la seconda come **Client**.
3. Verifica i seguenti comportamenti:
   - [ ] Entrambi i player compaiono su entrambe le finestre con posizione sincronizzata.
   - [ ] Muovendo il Client con `WASD`, la richiesta passa al Server e il `NetworkTransform` replica la nuova posizione all'Host e al Client.
   - [ ] Premendo `K` sul Client, `Health.Value` diminuisce sul Server e il callback `OnValueChanged` si attiva su entrambi i peer.
   - [ ] Se un terzo Client si connette **dopo** che il danno è stato inflitto (*Late Joiner*), legge immediatamente il valore aggiornato di `Health.Value` grazie alla `NetworkVariable`.
