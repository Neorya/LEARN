# Modulo 02 — Architettura Engine: Fixed Timestep, Data-Oriented Design, ECS & Custom Memory Allocators

Un Game Engine AAA moderno non è una collezione di oggetti OOP che si scambiano metodi virtuali, ma una **pipeline ad alto throughput di trasformazione dati** soggetta a vincoli *soft real-time* rigorosi (16.67 ms per 60 FPS, 8.33 ms per 120 FPS).

---

## 1. Fixed Timestep Game Loop con Accumulator

### 1.1 Perché il Variable Timestep (`update(dt)`) fallisce

Passare il tempo di frame variabile `dt` direttamente al motore fisico provoca:
- **Non-determinismo**: la stessa sequenza di input produce traiettorie diverse a 30 FPS vs 144 FPS.
- **Instabilità numerica**: un singolo frame stall (es. 250 ms) fa esplodere l'integratore fisico (*tunneling* attraverso i muri o forze elastiche divergenti).

### 1.2 Architettura "Fix Your Timestep!" (Glenn Fiedler)

La simulazione avanza a passi fissi `FIXED_DT` (es. `1/60 s` o `1/120 s`) consumando un `accumulator`, mentre il rendering interpola linearmente tra lo stato precedente e quello corrente usando $\alpha = \text{accumulator} / \text{FIXED\_DT} \in [0, 1)$.

```mermaid
sequenceDiagram
    participant Clock as High-Res Clock
    participant Loop as Main Loop
    participant Phys as Physics/Logic (Fixed dt)
    participant Rend as Renderer (Variable FPS)

    loop Ogni Frame
        Clock->>Loop: frameTime = min(now - prev, 0.25s)
        Loop->>Loop: accumulator += frameTime
        loop while accumulator >= FIXED_DT
            Loop->>Phys: previousState = currentState
            Loop->>Phys: stepSimulation(currentState, FIXED_DT)
            Loop->>Loop: accumulator -= FIXED_DT
        end
        Loop->>Loop: alpha = accumulator / FIXED_DT
        Loop->>Rend: render(lerp(previousState, currentState, alpha))
    end
```

```cpp
constexpr double FIXED_DT = 1.0 / 60.0;
constexpr double MAX_FRAME_TIME = 0.25; // Protezione contro "Spiral of Death"

double accumulator = 0.0;
double currentTime = getHighResSeconds();

State previousState{}, currentState{};

while (engineRunning) {
    double newTime = getHighResSeconds();
    double frameTime = std::min(newTime - currentTime, MAX_FRAME_TIME);
    currentTime = newTime;

    pollInputEvents();
    accumulator += frameTime;

    while (accumulator >= FIXED_DT) {
        previousState = currentState;
        integratePhysics(currentState, FIXED_DT);
        accumulator -= FIXED_DT;
    }

    const double alpha = accumulator / FIXED_DT;
    State renderState = interpolate(previousState, currentState, alpha);
    renderFrame(renderState);
}
```

> **Spiral of Death**: Se `integratePhysics()` impiega più di `FIXED_DT` per essere eseguita, `accumulator` cresce all'infinito e il gioco si blocca. Il clamp `std::min(frameTime, MAX_FRAME_TIME)` (o un cap a max 4-5 substep per frame) impedisce il freeze irreversibile, degradando con grazia in *slow-motion*.

---

## 2. Data-Oriented Design (DOD) & Cache Locality

### 2.1 Il Memory Wall

Sulle CPU moderne la latenza della RAM è ordini di grandezza superiore ai cicli di calcolo:

| Livello Memoria | Latenza Tipica | Cicli CPU (~4 GHz) | Dimensione Tipica |
|---|---|---|---|
| Registri CPU | ~0.25 ns | 1 ciclo | ~KB |
| **Cache L1** (per core) | ~1 ns | 4 cicli | 32–64 KB |
| **Cache L2** (per core) | ~4 ns | 12–16 cicli | 256 KB – 2 MB |
| **Cache L3** (shared) | ~15 ns | 40–60 cicli | 16–96 MB |
| **RAM (DDR5)** | **~80–100 ns** | **300–400 cicli** | 16–128 GB |

La CPU trasferisce dati dalla RAM in blocchi contigui chiamati **Cache Line** (tipicamente **64 byte**). Quando un oggetto OOP (`GameObject*`) risiede sparso sull'heap (`pointer chasing`), ogni dereferenziazione può causare un **L3 Cache Miss** da ~350 cicli di stallo.

### 2.2 AoS (Array of Structures) vs SoA (Structure of Arrays)

```cpp
// ANTI-PATTERN (AoS): 128 byte per entità -> per aggiornare pos += vel*dt
// carichiamo in L1 anche health, aiState, name, meshHandle (spreco di banda!)
struct EntityAoS {
    float x, y, z;         // 12 B (Hot)
    float vx, vy, vz;      // 12 B (Hot)
    float health, armor;   // 8 B  (Cold in physics)
    char name[64];         // 64 B (Cold)
    uint64_t meshHandle;   // 8 B  (Cold)
    uint32_t flags[6];     // 24 B (Cold)
};

// DOD (SoA): Array contigui separati per campo -> 100% utilizzo Cache Line
// + Auto-vettorizzazione SIMD (AVX2 processa 8 float per singola istruzione!)
struct PhysicsSoA {
    std::vector<float> posX, posY, posZ;
    std::vector<float> velX, velY, velZ;
};
```

- **Hardware Prefetcher**: Scorrendo linearmente array SoA, il prefetcher della CPU predice gli accessi futuri e porta in L1 le cache line prima ancora che il loop le richieda.
- **False Sharing (Multi-threading)**: Se due thread scrivono su variabili diverse che però giacciono nella **stessa cache line da 64 byte**, il protocollo di coerenza cache (MESI/MOESI) invalida continuamente la linea tra i core. Soluzione: `alignas(64)` sui contatori/stati per-thread.

---

## 3. Entity-Component-System (ECS): Archetype vs Sparse-Set

L'ECS separa nettamente:
- **Entity**: un semplice ID intero (`uint32_t`, tipicamente diviso in `index` + `generation` per rilevare *dangling handles*).
- **Component**: dati puri (POD struct senza logica).
- **System**: funzioni che iterano su tuple di componenti.

Esistono due architetture dominanti in produzione:

```mermaid
flowchart TB
    subgraph ARCH["Archetype ECS (Unity DOTS, Flecs, Bevy)"]
        A1["Archetype: Pos + Vel\nChunk 16KB SoA contiguo"]
        A2["Archetype: Pos + Vel + Health\nChunk 16KB SoA contiguo"]
    end
    subgraph SPARSE["Sparse-Set ECS (EnTT)"]
        S1["Pool Position: Dense[] + Sparse[]"]
        S2["Pool Velocity: Dense[] + Sparse[]"]
        S3["Pool Health: Dense[] + Sparse[]"]
    end
```

### 3.1 Archetype-Based ECS (es. Unity DOTS, Flecs, Bevy)
Tutte le entità con lo **stesso esatto insieme di componenti** (firma / *Archetype*) vengono immagazzinate insieme in **Chunk** di memoria fissa (es. 16 KB) in formato SoA.
- **Vantaggi**: Iterazione teoricamente perfetta (zero salti di indice, massima banda RAM, ideale per SIMD).
- **Svantaggi**: **Structural Changes costosi**: aggiungere o rimuovere un componente sposta l'intera entità in un altro Archetype (copia di tutti i componenti + swap-and-pop). Soffre di *Archetype Fragmentation* se si usano molti tag booleani dinamici.

### 3.2 Sparse-Set ECS (es. EnTT)
Ogni tipo di componente ha una propria coppia di array:
- `dense[]`: contiene i componenti impacchettati contiguamente + `denseEntities[]`.
- `sparse[]`: indicizzato per `entityID`, contiene la posizione in `dense[]`.
- **Operazioni $O(1)$**:
  - Lookup: `dense[sparse[entity]]`.
  - Rimozione: *Swap-and-Pop* dell'ultimo elemento di `dense[]` e aggiornamento di `sparse[]`.
- **Vantaggi**: Aggiunta/rimozione di componenti istantanea ($O(1)$, nessuna copia di altri componenti), zero frammentazione da tag.
- **Svantaggi**: Iterare su più componenti (`View<Pos, Vel>`) richiede di scorrere il pool più piccolo e fare un lookup `sparse[entity]` negli altri pool (un livello di indirezione in più rispetto agli Archetype).

### 3.3 Tabella Comparativa

| Criterio | Archetype ECS | Sparse-Set ECS |
|---|---|---|
| **Velocità iterazione multi-componente** | Massima (100% sequenziale) | Alta (1 indirection per componente extra) |
| **Add / Remove Component** | Costoso (migrazione tra chunk) | **$O(1)$** (solo sul singolo pool) |
| **Gestione Tag / Stati temporanei** | Rischio frammentazione chunk | Naturale ed economica |
| **Esempi industriali** | Unity DOTS, Bevy, Flecs | EnTT (Minecraft Bedrock), Overwatch |

---

## 4. Custom Memory Allocators

Chiamare `new` / `malloc` dentro il Game Loop è uno dei principali anti-pattern nei motori real-time:
1. Latenza non deterministica (lock globali sull'heap, ricerche in free-list, possibili syscall `mmap`/`brk`).
2. **Frammentazione esterna**: dopo ore di gioco, l'heap ha memoria libera ma non blocchi contigui abbastanza grandi.
3. Scarsa località spaziale.

Un Game Engine pre-alloca un grande blocco di memoria all'avvio e lo gestisce con **allocatori specializzati per lifetime**:

### 4.1 Linear / Arena Allocator (Bump Allocator)
Un singolo puntatore `offset` avanza ad ogni allocazione. **Non supporta `free()` individuale**, ma solo un **`reset()` istantaneo in $O(1)$** (`offset = 0`).
- **Caso d'uso perfetto**: **Frame Allocator** (allocazioni temporanee di un singolo frame: command list, risultati query fisiche, stringhe UI) azzerato alla fine di ogni frame.

### 4.2 Stack Allocator
Simile all'Arena, ma supporta il rilascio in ordine rigoroso **LIFO** tramite `Marker` salvati (`freeToMarker(marker)`).
- **Caso d'uso**: Caricamento di livelli/sottosistemi annidati (carico Livello 1 -> salvo marker -> carico Sub-Area -> libero Sub-Area).

### 4.3 Pool Allocator (Fixed-Size Free-List)
Pre-alloca $N$ blocchi di dimensione fissa $B$ (es. 64 byte) e usa i primi 8 byte di ogni blocco libero come puntatore `next` (*Intrusive Free-List*).
- **Allocazione e Deallocazione**: $O(1)$ (2 istruzioni), **zero frammentazione esterna**.
- **Caso d'uso**: Particelle, proiettili, nodi di alberi (BVH/Quadtree), pacchetti di rete.

#### Implementazione C++20 di un Arena Allocator Allineato

```cpp
#include <cstddef>
#include <cstdint>
#include <cassert>

class ArenaAllocator {
    uint8_t* m_buffer;
    size_t   m_capacity;
    size_t   m_offset = 0;

public:
    ArenaAllocator(void* backingMemory, size_t capacity)
        : m_buffer(static_cast<uint8_t*>(backingMemory)), m_capacity(capacity) {}

    void* alloc(size_t size, size_t alignment = alignof(std::max_align_t)) {
        uintptr_t currentPtr = reinterpret_cast<uintptr_t>(m_buffer + m_offset);
        // Allineamento veloce per potenze di 2: (ptr + align - 1) & ~(align - 1)
        uintptr_t alignedPtr = (currentPtr + (alignment - 1)) & ~(alignment - 1);
        size_t padding = alignedPtr - currentPtr;

        if (m_offset + padding + size > m_capacity) {
            return nullptr; // Out of arena memory
        }

        m_offset += padding + size;
        return reinterpret_cast<void*>(alignedPtr);
    }

    void reset() noexcept { m_offset = 0; }
    size_t used() const noexcept { return m_offset; }
};
```

---

## 5. Anti-Pattern Architetturali

| Anti-Pattern | Perché è dannoso | Rimedio |
|---|---|---|
| **Deep OOP Inheritance (`Actor -> Pawn -> Character -> Boss`)** | *Diamond Problem*, vtable miss, cache thrashing | Composizione tramite **ECS** |
| **Virtual calls per-entity nel tight loop** | Impedisce inlining, blocca SIMD, branch misprediction | Batching per tipo / sistemi DOD su array omogenei |
| **`std::shared_ptr` su ogni entità o nodo di scena** | Contatore atomico (bus lock / cache ping-pong) + heap fragmentation | Generational Handles (`uint32_t index + generation`) |
| **Allocazioni `std::vector` / `std::string` per frame** | Stutter imprevedibili da allocator OS | Pre-allocazione (`reserve()`) + **Frame Arena Allocator** |
