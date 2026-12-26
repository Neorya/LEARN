# Lab 01 — Micro-Engine C++20: Fixed Timestep, Sparse-Set ECS & Arena Allocator

> **Obiettivo**: Costruire ed eseguire localmente un benchmark C++20 self-contained che implementa:
> 1. Un **Arena Allocator** allineato a 64 byte con reset $O(1)$.
> 2. Un confronto prestazionale misurato (**AoS vs SoA / Sparse-Set ECS**) su 200.000 entità.
> 3. Un **Fixed Timestep Game Loop con Accumulator** e interpolazione del rendering.

---

## Prerequisiti

- Compilatore C++20 (`g++ >= 11` o `clang++ >= 14`).
- Linux / macOS / WSL2.

---

## Passo 1 — Creare il Progetto

```bash
mkdir -p ~/lab01_dod_ecs && cd ~/lab01_dod_ecs
```

Crea il file `main.cpp` con il codice seguente:

```cpp
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>

// ============================================================
// 1. ARENA ALLOCATOR (Frame Allocator allineato)
// ============================================================
class ArenaAllocator {
    uint8_t* m_buf;
    size_t   m_cap;
    size_t   m_off = 0;
public:
    ArenaAllocator(void* mem, size_t cap) : m_buf(static_cast<uint8_t*>(mem)), m_cap(cap) {}

    void* alloc(size_t bytes, size_t align = 64) {
        uintptr_t cur = reinterpret_cast<uintptr_t>(m_buf + m_off);
        uintptr_t aligned = (cur + (align - 1)) & ~(align - 1);
        size_t pad = aligned - cur;
        if (m_off + pad + bytes > m_cap) return nullptr;
        m_off += pad + bytes;
        return reinterpret_cast<void*>(aligned);
    }
    void reset() noexcept { m_off = 0; }
    size_t used() const noexcept { return m_off; }
};

// ============================================================
// 2. AoS (Anti-Pattern) vs SoA (Data-Oriented Design)
// ============================================================
struct EntityAoS {
    float x, y, z;
    float vx, vy, vz;
    float health, armor;
    char  coldMetadata[96]; // Simula campi non usati dalla fisica
};

struct PhysicsSoA {
    std::vector<float> x, y, z;
    std::vector<float> vx, vy, vz;

    explicit PhysicsSoA(size_t n) : x(n, 0.f), y(n, 0.f), z(n, 0.f), vx(n, 1.f), vy(n, 0.5f), vz(n, -0.25f) {}
};

// ============================================================
// 3. MINI SPARSE-SET ECS POOL
// ============================================================
template <typename T>
class SparseSetPool {
    static constexpr uint32_t INVALID = UINT32_MAX;
    std::vector<uint32_t> m_sparse;
    std::vector<uint32_t> m_denseEntities;
    std::vector<T>        m_denseData;

public:
    explicit SparseSetPool(size_t maxEntities) : m_sparse(maxEntities, INVALID) {}

    void emplace(uint32_t entity, const T& val) {
        if (m_sparse[entity] != INVALID) return;
        m_sparse[entity] = static_cast<uint32_t>(m_denseData.size());
        m_denseEntities.push_back(entity);
        m_denseData.push_back(val);
    }

    void remove(uint32_t entity) {
        uint32_t idx = m_sparse[entity];
        if (idx == INVALID) return;
        uint32_t lastEntity = m_denseEntities.back();
        m_denseData[idx] = std::move(m_denseData.back());
        m_denseEntities[idx] = lastEntity;
        m_sparse[lastEntity] = idx;
        m_denseData.pop_back();
        m_denseEntities.pop_back();
        m_sparse[entity] = INVALID;
    }

    std::vector<T>& data() { return m_denseData; }
    size_t size() const { return m_denseData.size(); }
};

int main() {
    constexpr size_t N = 200'000;
    constexpr int TICKS = 120;
    constexpr float FIXED_DT = 1.0f / 60.0f;

    // --- Test 1: Arena Allocator ---
    constexpr size_t ARENA_SIZE = 1024 * 1024;
    void* backing = std::aligned_alloc(64, ARENA_SIZE);
    ArenaAllocator frameArena(backing, ARENA_SIZE);
    auto* tempFloats = static_cast<float*>(frameArena.alloc(sizeof(float) * 4096, 64));
    tempFloats[0] = 42.0f;
    std::cout << "[Arena] Used: " << frameArena.used() << " B (ptr aligned 64: "
              << (reinterpret_cast<uintptr_t>(tempFloats) % 64 == 0 ? "YES" : "NO") << ")\n";
    frameArena.reset();
    std::cout << "[Arena] After reset(): " << frameArena.used() << " B\n";
    std::free(backing);

    // --- Test 2: Benchmark AoS vs SoA ---
    std::vector<EntityAoS> aos(N);
    for (auto& e : aos) { e.vx = 1.f; e.vy = 0.5f; e.vz = -0.25f; }

    auto t0 = std::chrono::steady_clock::now();
    for (int t = 0; t < TICKS; ++t) {
        for (size_t i = 0; i < N; ++i) {
            aos[i].x += aos[i].vx * FIXED_DT;
            aos[i].y += aos[i].vy * FIXED_DT;
            aos[i].z += aos[i].vz * FIXED_DT;
        }
    }
    auto t1 = std::chrono::steady_clock::now();

    PhysicsSoA soa(N);
    auto t2 = std::chrono::steady_clock::now();
    for (int t = 0; t < TICKS; ++t) {
        for (size_t i = 0; i < N; ++i) {
            soa.x[i] += soa.vx[i] * FIXED_DT;
            soa.y[i] += soa.vy[i] * FIXED_DT;
            soa.z[i] += soa.vz[i] * FIXED_DT;
        }
    }
    auto t3 = std::chrono::steady_clock::now();

    double msAoS = std::chrono::duration<double, std::milli>(t1 - t0).count();
    double msSoA = std::chrono::duration<double, std::milli>(t3 - t2).count();
    std::cout << "[Benchmark 200k entities x 120 ticks]\n";
    std::cout << "  AoS (128B struct): " << msAoS << " ms\n";
    std::cout << "  SoA (DOD contiguo): " << msSoA << " ms  -> Speedup: " << (msAoS / msSoA) << "x\n";

    // --- Test 3: Sparse-Set Swap-and-Pop + Fixed Timestep Loop ---
    SparseSetPool<float> healthPool(1000);
    healthPool.emplace(10, 100.0f);
    healthPool.emplace(42, 75.0f);
    healthPool.emplace(99, 50.0f);
    healthPool.remove(42);
    std::cout << "[SparseSet] Active components after O(1) swap-and-pop: " << healthPool.size() << "\n";

    // Simulazione Fixed Timestep con frame time irregolari
    double simulatedFrameTimes[] = { 0.011, 0.028, 0.016, 0.045, 0.008 };
    double accumulator = 0.0;
    float prevPos = 0.0f, curPos = 0.0f;
    const float vel = 10.0f;

    std::cout << "[Fixed Timestep Loop]\n";
    for (int f = 0; f < 5; ++f) {
        accumulator += std::min(simulatedFrameTimes[f], 0.25);
        int steps = 0;
        while (accumulator >= FIXED_DT) {
            prevPos = curPos;
            curPos += vel * FIXED_DT;
            accumulator -= FIXED_DT;
            ++steps;
        }
        double alpha = accumulator / FIXED_DT;
        float renderPos = prevPos * static_cast<float>(1.0 - alpha) + curPos * static_cast<float>(alpha);
        std::cout << "  Frame " << f << " (dt=" << simulatedFrameTimes[f] << "s): steps=" << steps
                  << ", alpha=" << alpha << ", renderPos=" << renderPos << "\n";
    }
    return 0;
}
```

---

## Passo 2 — Compilazione ed Esecuzione

```bash
g++ -std=c++20 -O3 -march=native main.cpp -o lab01_dod_ecs
./lab01_dod_ecs
```

### Verifica Opzionale dei Cache Miss (Linux `perf`)
```bash
perf stat -e cache-references,cache-misses,L1-dcache-load-misses ./lab01_dod_ecs
```

---

## Passo 3 — Analisi dei Risultati & Sfide di Estensione

1. Osserva lo **speedup di SoA rispetto ad AoS** (tipicamente **3x–6x**): la struct `EntityAoS` da 128 byte carica 2 cache line per entità sprecando l'80% della banda RAM su `coldMetadata`, mentre `PhysicsSoA` permette auto-vettorizzazione **AVX2** e saturazione del prefetcher.
2. **Sfida 1**: Implementa un `PoolAllocator` con *intrusive free-list* e confrontalo con `new`/`delete` su 1.000.000 di allocazioni/deallocazioni casuali.
3. **Sfida 2**: Aggiungi un contatore generazionale (`uint32_t entity = (gen << 20) | index`) al `SparseSetPool` per rilevare l'uso di entità già distrutte.
