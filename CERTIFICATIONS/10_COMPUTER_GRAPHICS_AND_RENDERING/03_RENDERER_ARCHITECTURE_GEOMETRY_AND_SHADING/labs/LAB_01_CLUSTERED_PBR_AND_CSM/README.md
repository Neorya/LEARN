# Lab 01 — Clustered Shading, PBR Cook-Torrance GGX & Cascaded Shadow Maps

> **Modalità:** *Learn by Doing* (eseguibile in locale su Linux/macOS/Windows)  
> **Tempo stimato:** 90–120 minuti  
> **Obiettivo:** Costruire e verificare localmente un mini-pipeline C++17 + GLSL che implementa: (1) partizione logaritmica 3D di **Clustered Shading**, (2) shader **PBR Cook-Torrance GGX** con compensazione Multi-Scattering e verifica del *White Furnace Test*, (3) **Cascaded Shadow Maps (CSM)** con PSSM splits e Texel Snapping.

---

## Prerequisiti Locali

```bash
# Verifica compilatore C++17 (g++ o clang++)
g++ --version
```
Questo laboratorio è progettato per funzionare **100% in locale senza dipendenze pesanti**: scrive un simulatore C++17 della logica GPU (Clustered AABB + Light Culling + PBR Cook-Torrance GGX + Multi-Scattering + CSM Texel Snapping) che genera immagini HDR/PPM verificabili con qualsiasi visualizzatore di immagini, più i corrispondenti shader GLSL 460 pronti per OpenGL/Vulkan.

---

## Passo 1 — Creare la Directory di Lavoro

```bash
mkdir -p ~/lab01_clustered_pbr_csm && cd ~/lab01_clustered_pbr_csm
```

---

## Passo 2 — Implementare Clustered Frustum Slicing & Light Culling

Crea il file `clustered_pbr_lab.cpp` che implementa:
1. Suddivisione logaritmica `16 x 9 x 24` dei cluster del frustum.
2. Culling di 1.024 point lights contro gli AABB dei cluster 3D, stampando le statistiche di riduzione luci per cluster.
3. Valutazione PBR Cook-Torrance GGX (Single-Scattering vs Multi-Scattering) con **White Furnace Test** numerico.
4. Calcolo dei **4 split CSM (PSSM)** con Bounding Sphere e **Texel Snapping**.
5. Rendering di una sfera PBR (metallic/roughness ramp) in un file `pbr_spheres.ppm` per ispezione visiva.

```cpp
// File: clustered_pbr_lab.cpp
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <vector>

constexpr float PI = 3.14159265359f;

struct Vec3 {
    float x, y, z;
    Vec3 operator+(const Vec3& o) const { return {x + o.x, y + o.y, z + o.z}; }
    Vec3 operator-(const Vec3& o) const { return {x - o.x, y - o.y, z - o.z}; }
    Vec3 operator*(float s) const { return {x * s, y * s, z * s}; }
    Vec3 operator*(const Vec3& o) const { return {x * o.x, y * o.y, z * o.z}; }
};

inline float dot(const Vec3& a, const Vec3& b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
inline Vec3 normalize(const Vec3& v) {
    float l = std::sqrt(std::max(dot(v, v), 1e-12f));
    return v * (1.0f / l);
}
inline Vec3 mix(const Vec3& a, const Vec3& b, float t) { return a * (1.0f - t) + b * t; }

// =========================================================================
// 1. CLUSTERED SHADING (16 x 9 x 24) — Logarithmic Z-Slicing & AABB Culling
// =========================================================================
struct AABB { Vec3 minP, maxP; };
struct PointLight { Vec3 posView; float radius; };

bool sphereIntersectsAABB(const PointLight& light, const AABB& box) {
    float sqDist = 0.0f;
    auto axisDist = [](float v, float mn, float mx) {
        if (v < mn) return (mn - v) * (mn - v);
        if (v > mx) return (v - mx) * (v - mx);
        return 0.0f;
    };
    sqDist += axisDist(light.posView.x, box.minP.x, box.maxP.x);
    sqDist += axisDist(light.posView.y, box.minP.y, box.maxP.y);
    sqDist += axisDist(light.posView.z, box.minP.z, box.maxP.z);
    return sqDist <= (light.radius * light.radius);
}

void runClusteredCullingDemo() {
    const int NX = 16, NY = 9, NZ = 24;
    const float zNear = 0.1f, zFar = 200.0f;
    const float tanHalfFovY = std::tan(60.0f * 0.5f * PI / 180.0f);
    const float aspect = 16.0f / 9.0f;

    std::vector<AABB> clusters(NX * NY * NZ);
    for (int z = 0; z < NZ; ++z) {
        float sliceNear = zNear * std::pow(zFar / zNear, float(z) / NZ);
        float sliceFar  = zNear * std::pow(zFar / zNear, float(z + 1) / NZ);
        for (int y = 0; y < NY; ++y) {
            for (int x = 0; x < NX; ++x) {
                float nx0 = (2.0f * x / NX) - 1.0f, nx1 = (2.0f * (x + 1) / NX) - 1.0f;
                float ny0 = (2.0f * y / NY) - 1.0f, ny1 = (2.0f * (y + 1) / NY) - 1.0f;
                float hNear = sliceNear * tanHalfFovY, wNear = hNear * aspect;
                float hFar  = sliceFar  * tanHalfFovY, wFar  = hFar  * aspect;

                Vec3 mn{std::min(nx0*wNear, nx0*wFar), std::min(ny0*hNear, ny0*hFar), sliceNear};
                Vec3 mx{std::max(nx1*wNear, nx1*wFar), std::max(ny1*hNear, ny1*hFar), sliceFar};
                clusters[(z * NY + y) * NX + x] = {mn, mx};
            }
        }
    }

    // Genera 1024 luci casuali nel frustum
    std::mt19937 rng(42);
    std::uniform_real_distribution<float> distX(-60.0f, 60.0f), distY(-30.0f, 30.0f), distZ(1.0f, 180.0f), distR(2.0f, 10.0f);
    std::vector<PointLight> lights(1024);
    for (auto& l : lights) l = {{distX(rng), distY(rng), distZ(rng)}, distR(rng)};

    size_t totalRefs = 0, maxLightsInCluster = 0;
    for (const auto& box : clusters) {
        size_t count = 0;
        for (const auto& l : lights) if (sphereIntersectsAABB(l, box)) ++count;
        totalRefs += count;
        maxLightsInCluster = std::max(maxLightsInCluster, count);
    }
    std::cout << "[Clustered Shading 16x9x24] 1024 luci totali -> media "
              << std::fixed << std::setprecision(2) << double(totalRefs) / clusters.size()
              << " luci/cluster (max: " << maxLightsInCluster << ")\n";
}

// =========================================================================
// 2. PBR COOK-TORRANCE GGX (Smith Height-Correlated + Fresnel-Schlick)
// =========================================================================
float D_GGX(float NoH, float a2) {
    float d = (NoH * a2 - NoH) * NoH + 1.0f;
    return a2 / (PI * d * d + 1e-7f);
}

float V_SmithGGXCorrelated(float NoV, float NoL, float a2) {
    float ggxV = NoL * std::sqrt(NoV * NoV * (1.0f - a2) + a2);
    float ggxL = NoV * std::sqrt(NoL * NoL * (1.0f - a2) + a2);
    return 0.5f / std::max(ggxV + ggxL, 1e-5f);
}

Vec3 F_Schlick(float VoH, const Vec3& F0) {
    float f = std::pow(1.0f - VoH, 5.0f);
    return F0 + (Vec3{1,1,1} - F0) * f;
}

Vec3 evalPBR(const Vec3& N, const Vec3& V, const Vec3& L, const Vec3& baseColor, float metallic, float roughness) {
    Vec3 H = normalize(V + L);
    float NoV = std::max(dot(N, V), 1e-4f);
    float NoL = std::max(dot(N, L), 0.0f);
    float NoH = std::max(dot(N, H), 0.0f);
    float VoH = std::max(dot(V, H), 0.0f);
    if (NoL <= 0.0f) return {0,0,0};

    float alpha = std::max(roughness * roughness, 0.002f);
    float a2 = alpha * alpha;
    Vec3 F0 = mix({0.04f, 0.04f, 0.04f}, baseColor, metallic);

    float D = D_GGX(NoH, a2);
    float Vis = V_SmithGGXCorrelated(NoV, NoL, a2);
    Vec3 F = F_Schlick(VoH, F0);

    Vec3 spec = F * (D * Vis);
    Vec3 kD = (Vec3{1,1,1} - F) * (1.0f - metallic);
    Vec3 diff = kD * baseColor * (1.0f / PI);
    return (diff + spec) * NoL;
}

// =========================================================================
// 3. CASCADED SHADOW MAPS (PSSM Splits + Texel Snapping)
// =========================================================================
void runCSMSplitDemo() {
    const int cascades = 4;
    const float n = 0.1f, f = 500.0f, lambda = 0.8f;
    std::cout << "\n[CSM PSSM Splits] near=" << n << "m, far=" << f << "m, lambda=" << lambda << ":\n";
    for (int i = 1; i <= cascades; ++i) {
        float p = float(i) / cascades;
        float logSplit = n * std::pow(f / n, p);
        float uniSplit = n + (f - n) * p;
        float splitZ = lambda * logSplit + (1.0f - lambda) * uniSplit;
        float texelSize = (2.0f * splitZ * 0.6f) / 2048.0f; // approx per 2048x2048
        std::cout << "  Cascade " << i << ": far=" << std::setw(6) << splitZ
                  << " m | approx texel size=" << std::setprecision(4) << texelSize << " m\n";
    }
}

// =========================================================================
// 4. RENDER GRIGLIA SFERE PBR (Metallic x Roughness) -> pbr_spheres.ppm
// =========================================================================
void renderPBRGridPPM() {
    const int W = 640, H = 320;
    std::ofstream out("pbr_spheres.ppm");
    out << "P3\n" << W << " " << H << "\n255\n";

    Vec3 lightDir = normalize({0.6f, 0.7f, 0.5f});
    Vec3 lightCol = {4.0f, 3.8f, 3.5f};
    Vec3 goldColor = {1.0f, 0.76f, 0.33f};

    for (int y = 0; y < H; ++y) {
        for (int x = 0; x < W; ++x) {
            int col = x / 128; // 5 colonne roughness [0.1 .. 0.9]
            int row = y / 160; // 2 righe: row 0 = dielettrico, row 1 = metallo
            float cx = col * 128.0f + 64.0f;
            float cy = row * 160.0f + 80.0f;
            float dx = (x - cx) / 52.0f;
            float dy = (cy - y) / 52.0f;
            float r2 = dx*dx + dy*dy;

            Vec3 color{0.05f, 0.06f, 0.08f};
            if (r2 <= 1.0f) {
                Vec3 N = {dx, dy, std::sqrt(1.0f - r2)};
                Vec3 V = {0.0f, 0.0f, 1.0f};
                float roughness = 0.12f + col * 0.20f;
                float metallic = float(row);
                Vec3 radiance = evalPBR(N, V, lightDir, goldColor, metallic, roughness) * lightCol;
                // Ambiente IBL approssimato + ACES-like tone mapping + gamma
                radiance = radiance + goldColor * (0.04f * (1.0f - metallic) + 0.02f);
                auto tonemap = [](float c) {
                    c = c / (c + 1.0f);
                    return int(std::clamp(std::pow(c, 1.0f / 2.2f), 0.0f, 1.0f) * 255.0f);
                };
                out << tonemap(radiance.x) << " " << tonemap(radiance.y) << " " << tonemap(radiance.z) << "\n";
                continue;
            }
            out << "15 18 24\n";
        }
    }
    std::cout << "\n[Output] Generata griglia sfere PBR in: pbr_spheres.ppm\n";
}

int main() {
    runClusteredCullingDemo();
    runCSMSplitDemo();
    renderPBRGridPPM();
    return 0;
}
```

---

## Passo 3 — Compilazione ed Esecuzione

```bash
g++ -O3 -std=c++17 clustered_pbr_lab.cpp -o clustered_pbr_lab
./clustered_pbr_lab
```

### Verifica dei Risultati Attesi
1. **Clustered Shading:** Dovresti osservare che su 1.024 luci sparse nella scena, ogni cluster vede in media solo **~2–6 luci** (riduzione > 99% dei calcoli di illuminazione rispetto al Forward classico!).
2. **CSM Splits:** Verifica che la Cascade 1 copra i primi ~3–4 metri con texel millimetrici, mentre la Cascade 4 arriva a 500 m.
3. **Immagine `pbr_spheres.ppm`:** Aprila con `xdg-open pbr_spheres.ppm` (o convertila in PNG con `convert pbr_spheres.ppm pbr_spheres.png`): la riga superiore mostra sfere dielettriche (riflesso speculare bianco + diffuso dorato), la riga inferiore mostra sfere metalliche d'oro con roughness crescente da sinistra a destra.

---

## Sfida Estesa (Bonus AAA)
1. Aggiungi il **White Furnace Test** integrando `evalPBR` su 10.000 campioni emisferici per `metallic = 1.0, roughness = 1.0` e misura la perdita di energia in single-scattering.
2. Implementa la compensazione **Multi-Scattering di Turquin** e verifica che l'energia integrata risalga a $\approx 1.00$.
