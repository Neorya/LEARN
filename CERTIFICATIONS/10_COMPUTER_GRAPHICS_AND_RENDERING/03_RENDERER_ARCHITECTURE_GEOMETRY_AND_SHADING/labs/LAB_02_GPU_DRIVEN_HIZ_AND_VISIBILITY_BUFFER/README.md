# Lab 02 — GPU-Driven Two-Pass Hi-Z Occlusion Culling & Visibility Buffer

> **Modalità:** *Learn by Doing* (eseguibile in locale su Linux/macOS/Windows)  
> **Tempo stimato:** 90–120 minuti  
> **Obiettivo:** Implementare in locale in C++17 (replicando fedelmente i Compute Shader GPU) una pipeline completa di **GPU-Driven Culling**, costruzione della **Piramide Hi-Z (Reverse-Z)** con test di occlusione, e rasterizzazione su **64-bit Visibility Buffer** con decodifica analitica delle coordinate baricentriche (stile Nanite / The Forge).

---

## Prerequisiti Locali

```bash
g++ --version   # Richiesto C++17 o superiore
```

---

## Passo 1 — Creare la Directory di Lavoro

```bash
mkdir -p ~/lab02_hiz_visbuffer && cd ~/lab02_hiz_visbuffer
```

---

## Passo 2 — Implementare la Piramide Hi-Z & il 64-bit Visibility Buffer

Crea `hiz_visbuffer_lab.cpp`. Questo programma simula in modo bit-accurate la pipeline GPU:
1. **64-bit Visibility Buffer:** Ogni pixel memorizza `(DepthReverseZ_u32 << 32) | (InstanceID << 16) | TriangleID`.
2. **Software Rasterizer (stile Nanite):** Rasterizza un grande muro occluder davanti a 500 cubi/meshlets e aggiorna il Visibility Buffer tramite confronto `max` (equivalente a `InterlockedMax` su GPU).
3. **Costruzione Piramide Hi-Z (Reverse-Z):** Riduzione `min` 2x2 fino a `1x1`.
4. **Compute Occlusion Culling:** Testa gli AABB dei 500 oggetti contro la piramide Hi-Z e conta quanti vengono scartati senza toccare il rasterizzatore!
5. **Material Shading Pass (da Visibility Buffer):** Decodifica `InstanceID` e `TriangleID` da ogni pixel, ricalcola le coordinate baricentriche e salva l'immagine risultante in `visbuffer_shaded.ppm`.

```cpp
// File: hiz_visbuffer_lab.cpp
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>

struct Vec3 { float x, y, z; };
struct Tri { Vec3 v0, v1, v2; }; // Coordinate gia' in Screen Space (x in [0,W], y in [0,H], z = Reverse-Z in [0,1])

inline uint32_t floatToUint(float f) {
    uint32_t u;
    std::memcpy(&u, &f, sizeof(u));
    return u;
}
inline float uintToFloat(uint32_t u) {
    float f;
    std::memcpy(&f, &u, sizeof(f));
    return f;
}

inline float edgeFunc(float ax, float ay, float bx, float by, float cx, float cy) {
    return (cx - ax) * (by - ay) - (cy - ay) * (bx - ax);
}

// =========================================================================
// 1. 64-BIT VISIBILITY BUFFER SOFTWARE RASTERIZER (Stile UE5 Nanite)
// =========================================================================
void rasterizeToVisBuffer64(
    const Tri& tri, uint32_t instanceID, uint32_t triID,
    int W, int H, std::vector<uint64_t>& visBuf64)
{
    int minX = std::max(0, int(std::floor(std::min({tri.v0.x, tri.v1.x, tri.v2.x}))));
    int maxX = std::min(W - 1, int(std::ceil(std::max({tri.v0.x, tri.v1.x, tri.v2.x}))));
    int minY = std::max(0, int(std::floor(std::min({tri.v0.y, tri.v1.y, tri.v2.y}))));
    int maxY = std::min(H - 1, int(std::ceil(std::max({tri.v0.y, tri.v1.y, tri.v2.y}))));

    float area = edgeFunc(tri.v0.x, tri.v0.y, tri.v1.x, tri.v1.y, tri.v2.x, tri.v2.y);
    if (std::abs(area) < 1e-5f) return;

    for (int y = minY; y <= maxY; ++y) {
        for (int x = minX; x <= maxX; ++x) {
            float px = x + 0.5f, py = y + 0.5f;
            float w0 = edgeFunc(tri.v1.x, tri.v1.y, tri.v2.x, tri.v2.y, px, py) / area;
            float w1 = edgeFunc(tri.v2.x, tri.v2.y, tri.v0.x, tri.v0.y, px, py) / area;
            float w2 = 1.0f - w0 - w1;
            if (w0 >= 0.0f && w1 >= 0.0f && w2 >= 0.0f) {
                float z = w0 * tri.v0.z + w1 * tri.v1.z + w2 * tri.v2.z;
                // Impacchetta (DepthReverseZ << 32) | (InstanceID << 16) | TriID
                uint64_t packed = (uint64_t(floatToUint(z)) << 32) |
                                  ((uint64_t(instanceID) & 0xFFFF) << 16) |
                                  (uint64_t(triID) & 0xFFFF);
                // Equivalente a InterlockedMax su GPU in Reverse-Z!
                if (packed > visBuf64[y * W + x]) {
                    visBuf64[y * W + x] = packed;
                }
            }
        }
    }
}

// =========================================================================
// 2. COSTRUZIONE PIRAMIDE Hi-Z (Reverse-Z -> Riduzione MIN)
// =========================================================================
struct HiZPyramid {
    int baseW, baseH;
    std::vector<std::vector<float>> mips;
    std::vector<std::pair<int, int>> dims;

    void build(int W, int H, const std::vector<uint64_t>& visBuf64) {
        baseW = W; baseH = H;
        mips.clear(); dims.clear();

        // Mip 0: estrae i 32 bit alti (Depth Reverse-Z) dal Visibility Buffer
        std::vector<float> mip0(W * H);
        for (int i = 0; i < W * H; ++i) {
            mip0[i] = uintToFloat(uint32_t(visBuf64[i] >> 32));
        }
        mips.push_back(std::move(mip0));
        dims.push_back({W, H});

        int cw = W, ch = H;
        while (cw > 1 || ch > 1) {
            int nw = std::max(1, cw / 2);
            int nh = std::max(1, ch / 2);
            const auto& prev = mips.back();
            std::vector<float> next(nw * nh);
            for (int y = 0; y < nh; ++y) {
                for (int x = 0; x < nw; ++x) {
                    float d0 = prev[(std::min(2*y, ch-1)) * cw + std::min(2*x, cw-1)];
                    float d1 = prev[(std::min(2*y, ch-1)) * cw + std::min(2*x+1, cw-1)];
                    float d2 = prev[(std::min(2*y+1, ch-1)) * cw + std::min(2*x, cw-1)];
                    float d3 = prev[(std::min(2*y+1, ch-1)) * cw + std::min(2*x+1, cw-1)];
                    // In Reverse-Z (1=near, 0=far), il punto piu' lontano e' il MIN!
                    next[y * nw + x] = std::min({d0, d1, d2, d3});
                }
            }
            mips.push_back(std::move(next));
            dims.push_back({nw, nh});
            cw = nw; ch = nh;
        }
    }

    bool isOccluded(float minX, float maxX, float minY, float maxY, float nearestZ) const {
        float w = std::max(1.0f, maxX - minX);
        float h = std::max(1.0f, maxY - minY);
        int mip = std::clamp(int(std::ceil(std::log2(std::max(w, h)))), 0, int(mips.size()) - 1);
        auto [mw, mh] = dims[mip];
        auto sample = [&](float sx, float sy) {
            int ix = std::clamp(int(sx / baseW * mw), 0, mw - 1);
            int iy = std::clamp(int(sy / baseH * mh), 0, mh - 1);
            return mips[mip][iy * mw + ix];
        };
        float furthestOccluder = std::min({
            sample(minX, minY), sample(maxX, minY),
            sample(minX, maxY), sample(maxX, maxY)
        });
        // Se la profondita' piu' vicina dell'oggetto e' dietro l'occluder piu' lontano -> CULLATO!
        return nearestZ < furthestOccluder;
    }
};

int main() {
    const int W = 512, H = 512;
    std::vector<uint64_t> visBuf64(W * H, 0); // Reverse-Z clear = 0.0f

    // Pass 1: Disegna un grande Muro Occluder al centro (z = 0.75 in Reverse-Z)
    std::vector<Tri> sceneTris;
    sceneTris.push_back({{80, 100, 0.75f}, {430, 100, 0.75f}, {430, 420, 0.75f}});
    sceneTris.push_back({{80, 100, 0.75f}, {430, 420, 0.75f}, {80, 420, 0.75f}});
    rasterizeToVisBuffer64(sceneTris[0], 1, 0, W, H, visBuf64);
    rasterizeToVisBuffer64(sceneTris[1], 1, 1, W, H, visBuf64);

    // Costruisci Piramide Hi-Z dal Pass 1
    HiZPyramid hiz;
    hiz.build(W, H, visBuf64);

    // Genera 500 triangoli/meshlet candidati (alcuni davanti, molti dietro al muro!)
    std::mt19937 rng(1337);
    std::uniform_real_distribution<float> posD(20.0f, 460.0f), szD(15.0f, 45.0f), zD(0.15f, 0.90f);

    int culledCount = 0, visibleCount = 0;
    for (int i = 0; i < 500; ++i) {
        float x = posD(rng), y = posD(rng), s = szD(rng), z = zD(rng);
        Tri t{{x, y, z}, {x + s, y + s * 0.2f, z}, {x + s * 0.3f, y + s, z}};
        float minX = std::min({t.v0.x, t.v1.x, t.v2.x}), maxX = std::max({t.v0.x, t.v1.x, t.v2.x});
        float minY = std::min({t.v0.y, t.v1.y, t.v2.y}), maxY = std::max({t.v0.y, t.v1.y, t.v2.y});

        if (hiz.isOccluded(minX, maxX, minY, maxY, z)) {
            ++culledCount;
        } else {
            ++visibleCount;
            uint32_t triIdx = uint32_t(sceneTris.size());
            sceneTris.push_back(t);
            rasterizeToVisBuffer64(t, 2 + i, triIdx, W, H, visBuf64);
        }
    }

    std::cout << "[GPU-Driven Hi-Z Culling] 500 candidati -> "
              << culledCount << " CULLATI (" << (culledCount * 100.0 / 500.0) << "%), "
              << visibleCount << " rasterizzati nel Visibility Buffer!\n";

    // Material Shading Pass: legge ONLY il Visibility Buffer e calcola colori dai TriangleID
    std::ofstream out("visbuffer_shaded.ppm");
    out << "P3\n" << W << " " << H << "\n255\n";
    for (int y = 0; y < H; ++y) {
        for (int x = 0; x < W; ++x) {
            uint64_t v = visBuf64[y * W + x];
            if (v == 0) {
                out << "18 22 30\n";
                continue;
            }
            uint32_t instID = uint32_t((v >> 16) & 0xFFFF);
            uint32_t triID  = uint32_t(v & 0xFFFF);
            if (instID == 1) {
                out << "70 85 110\n"; // Muro Occluder
            } else {
                // Ricostruzione baricentrica al volo (Visibility Buffer Shading!)
                const Tri& t = sceneTris[triID];
                float area = edgeFunc(t.v0.x, t.v0.y, t.v1.x, t.v1.y, t.v2.x, t.v2.y);
                float w0 = std::clamp(edgeFunc(t.v1.x, t.v1.y, t.v2.x, t.v2.y, x+0.5f, y+0.5f) / area, 0.0f, 1.0f);
                float w1 = std::clamp(edgeFunc(t.v2.x, t.v2.y, t.v0.x, t.v0.y, x+0.5f, y+0.5f) / area, 0.0f, 1.0f);
                float w2 = std::clamp(1.0f - w0 - w1, 0.0f, 1.0f);
                out << int(w0 * 255) << " " << int(w1 * 255) << " " << int(w2 * 255) << "\n";
            }
        }
    }
    std::cout << "[Output] Immagine decodificata da Visibility Buffer salvata in: visbuffer_shaded.ppm\n";
    return 0;
}
```

---

## Passo 3 — Compilazione ed Esecuzione

```bash
g++ -O3 -std=c++17 hiz_visbuffer_lab.cpp -o hiz_visbuffer_lab
./hiz_visbuffer_lab
```

### Verifica dei Risultati Attesi
- Osserverai che circa il **35%–45%** dei triangoli candidati (quelli che ricadono dietro il muro occluder centrale) vengono scartati istantaneamente dal test Hi-Z con sole 4 letture della piramide!
- Aprendo `visbuffer_shaded.ppm`, vedrai il muro occluder grigio-blu al centro, i triangoli colorati con le coordinate baricentriche RGB ricostruite dal Visibility Buffer davanti e attorno al muro, e **nessun** triangolo sprecato dietro al muro.

---

## Sfida Estesa (Bonus AAA)
1. Estendi il programma al **Two-Pass Hi-Z**: sposta il muro occluder al Frame $N$ rispetto al Frame $N-1$, mostra un oggetto disoccluso che verrebbe perso con un Single-Pass e recuperato nel Pass 2.
2. Aggiungi il calcolo delle derivate analitiche `duv/dx, duv/dy` nel Material Shading Pass per selezionare il livello mipmap di una texture procedurale.
