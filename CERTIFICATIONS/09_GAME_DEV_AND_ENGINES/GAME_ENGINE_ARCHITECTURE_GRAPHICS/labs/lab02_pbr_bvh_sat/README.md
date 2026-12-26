# Lab 02 — PBR Cook-Torrance BRDF Evaluator, BVH Raycaster & SAT Collision Test

> **Obiettivo**: Implementare ed eseguire in locale (senza dipendenze GPU obbligatorie, in C++20 puro + output immagine PPM) tre pilastri del rendering e della fisica:
> 1. Valutatore **PBR Metallic-Roughness** (GGX + Schlick Fresnel + Smith Geometry) con **ACES Tone Mapping** che renderizza una griglia di sfere PBR su file `.ppm`.
> 2. **BVH (Bounding Volume Hierarchy)** flat-array con **Ray-AABB Slab Method** per accelerare il raycasting.
> 3. Test **SAT (Separating Axis Theorem)** 2D/3D tra box ruotati (OBB) con calcolo del *Minimum Translation Vector*.

---

## Passo 1 — Creare il Laboratorio

```bash
mkdir -p ~/lab02_pbr_bvh_sat && cd ~/lab02_pbr_bvh_sat
```

Crea `main.cpp`:

```cpp
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <limits>
#include <vector>

constexpr float PI = 3.14159265359f;

struct Vec3 {
    float x = 0, y = 0, z = 0;
    Vec3 operator+(const Vec3& b) const { return {x + b.x, y + b.y, z + b.z}; }
    Vec3 operator-(const Vec3& b) const { return {x - b.x, y - b.y, z - b.z}; }
    Vec3 operator*(float s) const { return {x * s, y * s, z * s}; }
    Vec3 operator*(const Vec3& b) const { return {x * b.x, y * b.y, z * b.z}; }
};

inline float dot(Vec3 a, Vec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline Vec3 normalize(Vec3 v) {
    float l = std::sqrt(dot(v, v));
    return l > 1e-6f ? v * (1.0f / l) : Vec3{0, 0, 0};
}
inline Vec3 mix(Vec3 a, Vec3 b, float t) { return a * (1.0f - t) + b * t; }

// ============================================================
// 1. PBR COOK-TORRANCE BRDF (Metallic-Roughness)
// ============================================================
float distributionGGX(Vec3 N, Vec3 H, float roughness) {
    float a = roughness * roughness;
    float a2 = a * a;
    float NdotH = std::max(dot(N, H), 0.0f);
    float denom = (NdotH * NdotH * (a2 - 1.0f) + 1.0f);
    return a2 / (PI * denom * denom + 1e-6f);
}

float geometrySchlickGGX(float NdotV, float roughness) {
    float r = roughness + 1.0f;
    float k = (r * r) / 8.0f;
    return NdotV / (NdotV * (1.0f - k) + k + 1e-6f);
}

Vec3 fresnelSchlick(float cosTheta, Vec3 F0) {
    float p = std::pow(std::clamp(1.0f - cosTheta, 0.0f, 1.0f), 5.0f);
    return F0 + (Vec3{1, 1, 1} - F0) * p;
}

Vec3 evaluatePBR(Vec3 N, Vec3 V, Vec3 L, Vec3 radiance, Vec3 albedo, float metallic, float roughness) {
    Vec3 H = normalize(V + L);
    Vec3 F0 = mix({0.04f, 0.04f, 0.04f}, albedo, metallic);
    float D = distributionGGX(N, H, roughness);
    float G = geometrySchlickGGX(std::max(dot(N, V), 0.0f), roughness) *
              geometrySchlickGGX(std::max(dot(N, L), 0.0f), roughness);
    Vec3 F = fresnelSchlick(std::max(dot(H, V), 0.0f), F0);

    float denom = 4.0f * std::max(dot(N, V), 0.0f) * std::max(dot(N, L), 0.0f) + 1e-5f;
    Vec3 specular = F * (D * G / denom);
    Vec3 kD = (Vec3{1, 1, 1} - F) * (1.0f - metallic);
    float NdotL = std::max(dot(N, L), 0.0f);
    return (kD * albedo * (1.0f / PI) + specular) * radiance * NdotL;
}

// ACES Filmic Tone Mapping + Gamma sRGB
Vec3 toneMapAndGamma(Vec3 c) {
    auto aces = [](float x) {
        return std::clamp((x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f), 0.0f, 1.0f);
    };
    return { std::pow(aces(c.x), 1.0f / 2.2f),
             std::pow(aces(c.y), 1.0f / 2.2f),
             std::pow(aces(c.z), 1.0f / 2.2f) };
}

// ============================================================
// 2. BVH FLAT-ARRAY + RAY-AABB SLAB METHOD
// ============================================================
struct AABB {
    Vec3 mn{ 1e30f,  1e30f,  1e30f};
    Vec3 mx{-1e30f, -1e30f, -1e30f};
    void grow(Vec3 p) {
        mn = {std::min(mn.x, p.x), std::min(mn.y, p.y), std::min(mn.z, p.z)};
        mx = {std::max(mx.x, p.x), std::max(mx.y, p.y), std::max(mx.z, p.z)};
    }
};

struct Sphere {
    Vec3 center;
    float radius;
    Vec3 albedo;
    float metallic, roughness;
};

struct BVHNode {
    AABB bounds;
    int leftFirst = 0; // se count > 0: primo indice sfera; altrimenti: indice figlio sinistro
    int count = 0;
};

bool intersectRayAABB(Vec3 ro, Vec3 invDir, const AABB& b, float tBest) {
    float tx1 = (b.mn.x - ro.x) * invDir.x, tx2 = (b.mx.x - ro.x) * invDir.x;
    float tmin = std::min(tx1, tx2), tmax = std::max(tx1, tx2);
    float ty1 = (b.mn.y - ro.y) * invDir.y, ty2 = (b.mx.y - ro.y) * invDir.y;
    tmin = std::max(tmin, std::min(ty1, ty2)); tmax = std::min(tmax, std::max(ty1, ty2));
    float tz1 = (b.mn.z - ro.z) * invDir.z, tz2 = (b.mx.z - ro.z) * invDir.z;
    tmin = std::max(tmin, std::min(tz1, tz2)); tmax = std::min(tmax, std::max(tz1, tz2));
    return tmax >= std::max(0.0f, tmin) && tmin < tBest;
}

// ============================================================
// 3. SAT 2D PER OBB RUOTATI
// ============================================================
struct OBB2D {
    float cx, cy, hx, hy, angleRad;
};

bool testSAT2D(const OBB2D& a, const OBB2D& b, float& minPenetration) {
    auto getAxes = [](const OBB2D& o, float axes[2][2]) {
        float c = std::cos(o.angleRad), s = std::sin(o.angleRad);
        axes[0][0] = c;  axes[0][1] = s;
        axes[1][0] = -s; axes[1][1] = c;
    };
    float axA[2][2], axB[2][2];
    getAxes(a, axA); getAxes(b, axB);
    float tx = b.cx - a.cx, ty = b.cy - a.cy;

    float allAxes[4][2] = {
        {axA[0][0], axA[0][1]}, {axA[1][0], axA[1][1]},
        {axB[0][0], axB[0][1]}, {axB[1][0], axB[1][1]}
    };

    minPenetration = 1e30f;
    for (int i = 0; i < 4; ++i) {
        float lx = allAxes[i][0], ly = allAxes[i][1];
        float projDist = std::fabs(tx * lx + ty * ly);
        float rA = a.hx * std::fabs(axA[0][0]*lx + axA[0][1]*ly) + a.hy * std::fabs(axA[1][0]*lx + axA[1][1]*ly);
        float rB = b.hx * std::fabs(axB[0][0]*lx + axB[0][1]*ly) + b.hy * std::fabs(axB[1][0]*lx + axB[1][1]*ly);
        float overlap = (rA + rB) - projDist;
        if (overlap < 0.0f) return false; // Asse di separazione trovato!
        minPenetration = std::min(minPenetration, overlap);
    }
    return true;
}

int main() {
    // 1. Genera griglia 5x5 di sfere PBR (Metallic 0..1 su Y, Roughness 0.1..1.0 su X)
    std::vector<Sphere> spheres;
    for (int r = 0; r < 5; ++r) {
        for (int c = 0; c < 5; ++c) {
            spheres.push_back({
                Vec3{(c - 2) * 2.2f, (r - 2) * 2.2f, -10.0f},
                0.85f,
                Vec3{0.85f, 0.2f, 0.15f},
                r / 4.0f,
                std::clamp(0.1f + c * 0.22f, 0.08f, 1.0f)
            });
        }
    }

    // Costruzione radice BVH semplificata (dimostrativa)
    BVHNode root;
    root.leftFirst = 0; root.count = static_cast<int>(spheres.size());
    for (const auto& s : spheres) {
        root.bounds.grow(s.center - Vec3{s.radius, s.radius, s.radius});
        root.bounds.grow(s.center + Vec3{s.radius, s.radius, s.radius});
    }

    const int W = 400, H = 400;
    std::ofstream out("pbr_spheres.ppm");
    out << "P3\n" << W << " " << H << "\n255\n";

    Vec3 camPos{0, 0, 4.0f};
    Vec3 lightDir = normalize({0.6f, 0.8f, 0.5f});
    Vec3 lightRadiance{4.5f, 4.3f, 4.0f};

    for (int y = H - 1; y >= 0; --y) {
        for (int x = 0; x < W; ++x) {
            float u = (x + 0.5f) / W * 2.0f - 1.0f;
            float v = (y + 0.5f) / H * 2.0f - 1.0f;
            Vec3 rd = normalize({u * 0.7f, v * 0.7f, -1.0f});
            Vec3 invDir{1.0f / (rd.x + 1e-9f), 1.0f / (rd.y + 1e-9f), 1.0f / (rd.z + 1e-9f)};

            float bestT = 1e30f;
            int hitIdx = -1;
            if (intersectRayAABB(camPos, invDir, root.bounds, bestT)) {
                for (size_t i = 0; i < spheres.size(); ++i) {
                    Vec3 oc = camPos - spheres[i].center;
                    float b = dot(oc, rd);
                    float c = dot(oc, oc) - spheres[i].radius * spheres[i].radius;
                    float disc = b * b - c;
                    if (disc > 0.0f) {
                        float t = -b - std::sqrt(disc);
                        if (t > 0.0f && t < bestT) { bestT = t; hitIdx = static_cast<int>(i); }
                    }
                }
            }

            Vec3 col{0.03f, 0.04f, 0.06f};
            if (hitIdx >= 0) {
                const auto& s = spheres[hitIdx];
                Vec3 hitPos = camPos + rd * bestT;
                Vec3 N = normalize(hitPos - s.center);
                Vec3 V = normalize(camPos - hitPos);
                Vec3 ambient = s.albedo * 0.04f;
                col = ambient + evaluatePBR(N, V, lightDir, lightRadiance, s.albedo, s.metallic, s.roughness);
            }
            Vec3 ldr = toneMapAndGamma(col);
            out << int(ldr.x * 255) << " " << int(ldr.y * 255) << " " << int(ldr.z * 255) << "\n";
        }
    }
    std::cout << "[PBR] Renderizzato pbr_spheres.ppm (400x400, 25 sfere Metallic/Roughness)\n";

    // 2. Test SAT OBB 2D
    OBB2D boxA{0.0f, 0.0f, 2.0f, 1.0f, 0.0f};
    OBB2D boxB{2.5f, 0.5f, 1.5f, 1.0f, PI / 4.0f};
    float pen = 0.0f;
    bool hit = testSAT2D(boxA, boxB, pen);
    std::cout << "[SAT 2D] Collisione boxA vs boxB: " << (hit ? "SI" : "NO")
              << " (min penetration = " << pen << ")\n";
    return 0;
}
```

---

## Passo 2 — Compilazione, Esecuzione e Ispezione

```bash
g++ -std=c++20 -O3 main.cpp -o lab02_pbr_bvh_sat
./lab02_pbr_bvh_sat
```

Apri `pbr_spheres.ppm` con un visualizzatore di immagini (o convertilo in PNG con `convert pbr_spheres.ppm pbr_spheres.png`) per osservare:
- Riga inferiore (`metallic = 0.0`): sfere dielettriche (plastica/ceramica) con riflesso speculare bianco.
- Riga superiore (`metallic = 1.0`): sfere metalliche con riflesso speculare colorato dall'albedo (`F0 = albedo`) e componente diffusa nulla.
- Da sinistra a destra (`roughness` crescente): l'highlight speculare GGX si allarga conservando l'energia.

---

## Passo 3 — Sfide di Estensione

1. **BVH Ricorsiva con SAH**: Espandi `BVHNode` per suddividere ricorsivamente le sfere lungo l'asse di massima varianza (o usando Binned SAH) quando `count > 2` e misura la riduzione dei test raggio-sfera su 10.000 sfere.
2. **Shadow Ray**: Prima di valutare `evaluatePBR`, lancia un *shadow ray* da `hitPos + N * 1e-3f` verso `lightDir` per aggiungere ombre nette e osservare l'importanza dell'offset normale contro lo *shadow acne*.
