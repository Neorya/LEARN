# 01 — Modern C++, Data-Oriented Design, Cache Locality & Bit Twiddling

Nel Graphics Programming ad alte prestazioni il collo di bottiglia raramente è la sola potenza aritmetica della ALU: quasi sempre è la **banda di memoria** e la **latenza delle cache**. Un singolo *cache miss* fino alla RAM principale costa circa **200–300 cicli di clock**, durante i quali una CPU moderna potrebbe eseguire oltre 600 operazioni floating-point SIMD.

---

## 1. Gerarchia di Memoria CPU e Cache Locality

| Livello | Capacità tipica (per core / condivisa) | Latenza approssimativa | Cicli di clock (~4 GHz) |
| :--- | :--- | :--- | :--- |
| Registri CPU (GPR / XMM / YMM) | ~2–8 KB | ~0.25 ns | 1 ciclo |
| Cache L1d (dati) | 32–48 KB / core | ~1 ns | 4 cicli |
| Cache L2 | 256 KB – 2 MB / core | ~3–5 ns | 12–16 cicli |
| Cache L3 (LLC, condivisa) | 16–96 MB | ~10–20 ns | 40–60 cicli |
| RAM Principale (DDR5) | 16–128 GB | ~60–100 ns | 240–400 cicli |

La CPU **non legge mai un singolo byte** dalla RAM: trasferisce intere **Cache Lines** da **64 byte** (128 byte su Apple Silicon). Sfruttare questa realtà richiede due tipi di località:
- **Spatial Locality:** accedere ad indirizzi di memoria contigui (`arr[i]`, `arr[i+1]`), così da sfruttare tutti i 64 byte già caricati e attivare l'*hardware prefetcher*.
- **Temporal Locality:** riutilizzare i dati già presenti in L1/L2 prima che vengano espulsi (*evicted*).

---

## 2. Data-Oriented Design (DOD): AoS vs SoA vs AoSoA

Nella programmazione Object-Oriented (OOP) classica si tende a modellare ogni entità (es. un triangolo, una particella o un nodo di scena) come una classe con funzioni virtuali (`vtable`) allocata separatamente sullo heap (`std::vector<std::unique_ptr<Entity>>`). In grafica questo è **catastrofico**:
1. *Pointer chasing* su indirizzi sparsi nello heap distrugge il prefetcher.
2. Campi "freddi" (*cold data*, come il nome stringa o l'ID di debug) inquinano le cache line usate dal loop caldo (*hot loop*, come il frustum culling o il ray-AABB test).
3. Le chiamate virtuali impediscono l'*inlining* e la vettorizzazione SIMD.

### Confronto dei Layout di Memoria

```mermaid
flowchart TB
    subgraph AoS["Array of Structures (AoS) - Scarso per SIMD"]
        A1["[x0 y0 z0 | r0 g0 b0 | flags0 | pad]"]
        A2["[x1 y1 z1 | r1 g1 b1 | flags1 | pad]"]
    end
    subgraph SoA["Structure of Arrays (SoA) - Ottimo per SIMD"]
        S1["X: [x0, x1, x2, x3, x4, x5, x6, x7]"]
        S2["Y: [y0, y1, y2, y3, y4, y5, y6, y7]"]
        S3["Z: [z0, z1, z2, z3, z4, z5, z6, z7]"]
    end
    subgraph AoSoA["Array of Structures of Arrays (AoSoA, blocco 8)"]
        B1["Blocco 0: [x0..x7][y0..y7][z0..z7]"]
        B2["Blocco 1: [x8..x15][y8..y15][z8..z15]"]
    end
```

```cpp
#include <cstdint>
#include <vector>
#include <immintrin.h> // AVX2 su x86_64

// --- 1. AoS (Array of Structures): 64 byte per particella, ma per aggiornare pos
//        carichiamo inutilmente colore, lifetime e metadata!
struct ParticleAoS {
    float x, y, z;
    float vx, vy, vz;
    float r, g, b, a;
    float lifetime;
    uint32_t materialId;
    char debugName[16];
};

// --- 2. SoA (Structure of Arrays): separazione Hot / Cold data
struct ParticlesSoA {
    std::vector<float> x, y, z;
    std::vector<float> vx, vy, vz;
    // Cold data separati (usati solo in rendering/debug)
    std::vector<uint32_t> colorRGBA8;
    std::vector<float> lifetime;

    void integrate(float dt) noexcept {
        const size_t n = x.size();
        // Auto-vettorizzabile dal compilatore (AVX2/NEON) senza gather/scatter!
        for (size_t i = 0; i < n; ++i) {
            x[i] += vx[i] * dt;
            y[i] += vy[i] * dt;
            z[i] += vz[i] * dt;
        }
    }
};

// --- 3. AoSoA: ideale per BVH wide (BVH4 / BVH8 in Embree)
struct alignas(32) AABB8 {
    float minX[8], minY[8], minZ[8];
    float maxX[8], maxY[8], maxZ[8];
};
```

> **Trappola di Performance — False Sharing:**
> Se due thread scrivono su due variabili distinte `counterA` e `counterB` che risiedono nella **stessa cache line da 64 byte**, il protocollo di coerenza MESI invaliderà continuamente la cache line tra i core (*cache line bouncing*). Soluzione C++17+:
> ```cpp
> struct alignas(std::hardware_destructive_interference_size) ThreadStats {
>     uint64_t raysTraced = 0;
>     uint64_t bvhNodesVisited = 0;
> };
> ```

---

## 3. Modern C++20/23 per Graphics Engines

Non tutto il C++ moderno ha costo zero se usato impropriamente. Ecco i costrutti essenziali e sicuri in un renderer:

1. **`std::span<T>` (C++20):** vista non-owning contigua `{ptr, size}`. Sostituisce `const std::vector<T>&` nelle interfacce evitando allocazioni e permettendo di passare array statici, sotto-slice o buffer raw.
2. **`constexpr` / `consteval`:** calcolo a tempo di compilazione di tabelle trigonometriche, matrici costanti, hash di stringhe per asset ID (es. FNV-1a).
3. **`std::bit_cast<To>(from)` (C++20):** reinterpreta i bit di un `float` come `uint32_t` **senza Undefined Behavior** (a differenza del punning con `reinterpret_cast` o `union` che viola lo *strict aliasing*).
4. **`[[likely]]` / `[[unlikely]]` e `noexcept`:** guidano la predizione dei salti e permettono a `std::vector` di usare il *move constructor* invece della copia durante la riallocazione.
5. **Evitare eccezioni e RTTI (`-fno-exceptions -fno-rtti`)** nei loop di rendering critici per ridurre overhead di codice e dimensioni binarie.

---

## 4. Allocatori Custom (Zero `malloc`/`new` per Frame)

Chiamare `new` o `malloc` durante il rendering di un frame introduce lock globali, frammentazione e latenza imprevedibile. Un engine grafico usa allocatori specializzati:

### Linear / Arena Allocator (per dati temporanei di un singolo frame)

```cpp
#include <cstddef>
#include <cstdint>
#include <cassert>

class FrameArena {
    uint8_t* m_base = nullptr;
    size_t   m_capacity = 0;
    size_t   m_offset = 0;

public:
    FrameArena(void* memory, size_t capacity)
        : m_base(static_cast<uint8_t*>(memory)), m_capacity(capacity) {}

    void* allocate(size_t size, size_t alignment = alignof(std::max_align_t)) noexcept {
        // Formula bit-twiddling di allineamento (alignment deve essere potenza di 2)
        const size_t alignedOffset = (m_offset + (alignment - 1)) & ~(alignment - 1);
        assert(alignedOffset + size <= m_capacity && "FrameArena OOM");
        void* ptr = m_base + alignedOffset;
        m_offset = alignedOffset + size;
        return ptr;
    }

    template <typename T, typename... Args>
    T* emplace(Args&&... args) {
        void* mem = allocate(sizeof(T), alignof(T));
        return new (mem) T(std::forward<Args>(args)...);
    }

    // O(1) reset a fine frame: nessun free() necessario!
    void reset() noexcept { m_offset = 0; }
};
```

| Allocatore | Complessità Alloc | Complessità Free | Uso tipico in Grafica |
| :--- | :--- | :--- | :--- |
| **Linear / Arena** | $O(1)$ | $O(1)$ (reset totale) | Draw commands per frame, liste temporanee culling |
| **Stack Allocator** | $O(1)$ | $O(1)$ (LIFO) | Risorse temporanee annidate, traversal stack |
| **Pool / Slab Allocator** | $O(1)$ | $O(1)$ (free-list) | Nodi BVH, Materiali, Texture Handles, Particelle |
| **TLSF / Buddy** | $O(1)$ / $O(\log N)$ | $O(1)$ / $O(\log N)$ | Allocazione VRAM GPU (VMA / D3D12MA) |

---

## 5. Bit Twiddling & Rappresentazione IEEE-754

In computer grafica la manipolazione a livello di bit è fondamentale per compressione di vertici, indicizzazione spaziale, packing di colori e comprensione degli errori di precisione.

### 5.1 IEEE-754 Single Precision (`float`, 32 bit)

Un `float` è composto da:
- **1 bit di segno** $S$ (bit 31)
- **8 bit di esponente** $E$ con bias 127 (bit 30..23)
- **23 bit di mantissa** $M$ con bit implicito `1.` per numeri normalizzati (bit 22..0)

$$\text{valore} = (-1)^S \times \left(1 + \frac{M}{2^{23}}\right) \times 2^{E - 127}$$

**Proprietà cruciale per la grafica:** la densità dei numeri rappresentabili è **logaritmica**! Ci sono tanti `float` tra $0.5$ e $1.0$ quanti ce ne sono tra $1.0$ e $2.0$, o tra $0.0001$ e $0.0002$. È esattamente questa proprietà a rendere il **Reverse-Z** (Capitolo 2) enormemente più preciso dello Z-Buffer standard.

### 5.2 Bit Twiddling Essenziale in C++20

```cpp
#include <bit>
#include <cstdint>

// 1. Verifica potenza di 2 (es. dimensioni texture mipmap)
constexpr bool isPowerOfTwo(uint32_t x) noexcept {
    return x != 0 && (x & (x - 1)) == 0;
}

// 2. Arrotondamento alla prossima potenza di 2 (C++20 <bit>)
constexpr uint32_t nextPow2(uint32_t x) noexcept {
    return std::bit_ceil(x);
}

// 3. Calcolo numero di Mipmap levels da dimensione massima texture
constexpr uint32_t calcMipLevels(uint32_t width, uint32_t height) noexcept {
    uint32_t maxDim = width > height ? width : height;
    return maxDim == 0 ? 0 : static_cast<uint32_t>(std::bit_width(maxDim));
}

// 4. Packing/Unpacking colore RGBA8888 (little-endian: 0xAABBGGRR)
constexpr uint32_t packRGBA8(uint8_t r, uint8_t g, uint8_t b, uint8_t a = 255) noexcept {
    return uint32_t(r) | (uint32_t(g) << 8) | (uint32_t(b) << 16) | (uint32_t(a) << 24);
}

// 5. Morton Code 3D (Z-Order Curve) per BVH LBVH e Texture Swizzling
//    Interlaccia 10 bit per ciascuna coordinata (x, y, z) in un uint32_t a 30 bit
constexpr uint32_t expandBits10(uint32_t v) noexcept {
    v = (v * 0x00010001u) & 0xFF0000FFu;
    v = (v * 0x00000101u) & 0x0F00F00Fu;
    v = (v * 0x00000011u) & 0xC30C30C3u;
    v = (v * 0x00000005u) & 0x49249249u;
    return v;
}

constexpr uint32_t morton3D(uint32_t x, uint32_t y, uint32_t z) noexcept {
    return (expandBits10(x) << 2) | (expandBits10(y) << 1) | expandBits10(z);
}

// 6. Next representable float (utile per ray origin offset contro shadow acne!)
inline float nextFloatUp(float v) noexcept {
    if (v == -0.0f) v = 0.0f;
    uint32_t ui = std::bit_cast<uint32_t>(v);
    ui = (v >= 0.0f) ? (ui + 1) : (ui - 1);
    return std::bit_cast<float>(ui);
}
```

### Perché i Morton Codes sono ovunque in Grafica?
Una matrice 2D memorizzata per righe (*row-major*) ha ottima località lungo $X$, ma pessima lungo $Y$: leggere il pixel $(x, y+1)$ può saltare di diversi kilobyte causando un *cache miss*. Le **Z-Order Curves (Morton Codes)** mappano coordinate 2D/3D in 1D preservando la località in tutte le dimensioni. Le GPU usano esattamente questo principio (*Tiled / Swizzled Texture Memory*) per rendere velocissimo il filtraggio bilineare 2x2 e per costruire alberi **LBVH** (Linear BVH) in parallelo tramite *radix sort* sui Morton codes dei centroidi.

---

## 6. Trappole di Performance Comuni in C++ Grafico

1. **Denormal / Subnormal Floats:** numeri vicinissimi a zero ($< 1.175 \times 10^{-38}$) possono causare penalità fino a 100x su vecchie CPU se non si abilita FTZ/DAZ (*Flush-To-Zero / Denormals-Are-Zero*).
2. **Branch Misprediction nei loop interni:** una condizione imprevedibile (es. 50% hit / 50% miss nel ray-tracing) svuota la pipeline CPU (~15–20 cicli persi). Preferire operazioni *branchless* (`std::min`, `std::max`, `cmov`, maschere SIMD).
3. **`std::pow` e `std::sqrt` superflui:** per confrontare distanze usa sempre la distanza al quadrato (`dot(d, d) < r*r`). Per `pow(x, 5.0f)` in Schlick Fresnel usa 3 moltiplicazioni: `float x2 = x*x; return x2*x2*x;`.
4. **Copie involontarie e Padding:** ordina sempre i membri di una `struct` dal più grande al più piccolo (`double`/`ptr` → `float`/`uint32_t` → `uint16_t` → `uint8_t`) per minimizzare i byte di padding invisibili.
