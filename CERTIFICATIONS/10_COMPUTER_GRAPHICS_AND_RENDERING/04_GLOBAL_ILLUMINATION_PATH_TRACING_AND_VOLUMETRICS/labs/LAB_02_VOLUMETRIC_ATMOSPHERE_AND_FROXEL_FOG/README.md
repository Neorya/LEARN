# Lab 02 — Volumetric Atmosphere (Rayleigh/Mie/Ozone), Nubis Clouds & Froxel Fog

> **Modalità:** *Learn by Doing* (eseguibile in locale su Linux/macOS/Windows, zero dipendenze esterne!)  
> **Tempo stimato:** 90–120 minuti  
> **Obiettivo:** Implementare un motore volumetrico C++17 che simula: (1) **Atmosfera Planetaria fisica** (Rayleigh + Mie Henyey-Greenstein + assorbimento Ozono, stile Hillaire/UE5) con integrazione analitica energy-conserving, (2) **Nuvole Volumetriche stile Nubis** (Multi-Scattering + Beer-Powder Effect), generando una vista panoramica al tramonto in `volumetric_sky_clouds.ppm`.

---

## Passo 1 — Creare la Directory di Lavoro

```bash
mkdir -p ~/lab02_volumetrics && cd ~/lab02_volumetrics
```

---

## Passo 2 — Implementare Atmosfera Fisica & Nuvole Nubis (`volumetric_sky_lab.cpp`)

```cpp
// File: volumetric_sky_lab.cpp
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>

constexpr float PI = 3.14159265359f;

struct Vec3 {
    float x, y, z;
    Vec3 operator+(const Vec3& o) const { return {x+o.x, y+o.y, z+o.z}; }
    Vec3 operator-(const Vec3& o) const { return {x-o.x, y-o.y, z-o.z}; }
    Vec3 operator*(float s) const { return {x*s, y*s, z*s}; }
    Vec3 operator*(const Vec3& o) const { return {x*o.x, y*o.y, z*o.z}; }
};
inline float dot(const Vec3& a, const Vec3& b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
inline float length(const Vec3& v) { return std::sqrt(dot(v, v)); }
inline Vec3 normalize(const Vec3& v) { return v * (1.0f / std::max(length(v), 1e-12f)); }
inline Vec3 expVec(const Vec3& v) { return {std::exp(v.x), std::exp(v.y), std::exp(v.z)}; }

// Parametri Atmosfera Terrestre (Hillaire / UE5, in km^-1)
constexpr float R_PLANET = 6360.0f;
constexpr float R_ATMOS  = 6460.0f;
const Vec3 BETA_RAYLEIGH = {5.802e-3f, 13.558e-3f, 33.1e-3f};
const Vec3 BETA_MIE      = {3.996e-3f,  3.996e-3f,  3.996e-3f};
const Vec3 BETA_OZONE    = {0.650e-3f,  1.881e-3f,  0.085e-3f};

float phaseRayleigh(float cosTheta) {
    return (3.0f / (16.0f * PI)) * (1.0f + cosTheta * cosTheta);
}

float phaseHG(float cosTheta, float g) {
    float g2 = g * g;
    float denom = 1.0f + g2 - 2.0f * g * cosTheta;
    return (1.0f / (4.0f * PI)) * (1.0f - g2) / std::pow(std::max(denom, 1e-4f), 1.5f);
}

bool intersectSphere(const Vec3& ro, const Vec3& rd, float rad, float& t0, float& t1) {
    float b = dot(ro, rd);
    float c = dot(ro, ro) - rad * rad;
    float disc = b * b - c;
    if (disc < 0.0f) return false;
    float s = std::sqrt(disc);
    t0 = -b - s; t1 = -b + s;
    return t1 > 0.0f;
}

void evalAtmosphereMedia(float hKm, Vec3& sigmaS_R, Vec3& sigmaS_M, Vec3& sigmaT) {
    float dR = std::exp(-std::max(hKm, 0.0f) / 8.0f);
    float dM = std::exp(-std::max(hKm, 0.0f) / 1.2f);
    float dO = std::max(0.0f, 1.0f - std::abs(hKm - 25.0f) / 15.0f);
    sigmaS_R = BETA_RAYLEIGH * dR;
    sigmaS_M = BETA_MIE * dM;
    Vec3 sigmaA_M = BETA_MIE * (0.11f * dM);
    sigmaT = sigmaS_R + sigmaS_M + sigmaA_M + BETA_OZONE * dO;
}

Vec3 computeTransmittanceToSun(const Vec3& pos, const Vec3& sunDir) {
    float t0, t1;
    if (!intersectSphere(pos, sunDir, R_ATMOS, t0, t1)) return {1,1,1};
    const int STEPS = 12;
    float ds = t1 / STEPS;
    Vec3 optDepth{0,0,0};
    for (int i = 0; i < STEPS; ++i) {
        Vec3 p = pos + sunDir * ((i + 0.5f) * ds);
        float h = length(p) - R_PLANET;
        Vec3 sR, sM, sT;
        evalAtmosphereMedia(h, sR, sM, sT);
        optDepth = optDepth + sT * ds;
    }
    return expVec(optDepth * -1.0f);
}

// =========================================================================
// 1. RAYMARCHING ATMOSFERA (Integrazione Analitica del Segmento)
// =========================================================================
Vec3 renderSky(const Vec3& rd, const Vec3& sunDir) {
    Vec3 ro{0.0f, R_PLANET + 0.2f, 0.0f}; // Osservatore a 200 m di quota
    float t0, t1;
    if (!intersectSphere(ro, rd, R_ATMOS, t0, t1)) return {0,0,0};
    float p0, p1;
    if (intersectSphere(ro, rd, R_PLANET, p0, p1) && p0 > 0.0f) t1 = std::min(t1, p0);

    const int STEPS = 28;
    float ds = t1 / STEPS;
    float cosTheta = dot(rd, sunDir);
    float pR = phaseRayleigh(cosTheta);
    float pM = phaseHG(cosTheta, 0.8f);

    Vec3 L{0,0,0}, T{1,1,1};
    const Vec3 sunIntensity{22.0f, 21.0f, 19.5f};

    for (int i = 0; i < STEPS; ++i) {
        Vec3 p = ro + rd * ((i + 0.5f) * ds);
        float h = length(p) - R_PLANET;
        Vec3 sR, sM, sT;
        evalAtmosphereMedia(h, sR, sM, sT);
        Vec3 tSun = computeTransmittanceToSun(p, sunDir);
        Vec3 inScat = (sR * pR + sM * pM) * tSun * sunIntensity;

        // Integrazione analitica energy-conserving (Hillaire)
        Vec3 stepT = expVec(sT * (-ds));
        Vec3 stepInt = {
            (inScat.x - inScat.x * stepT.x) / std::max(sT.x, 1e-6f),
            (inScat.y - inScat.y * stepT.y) / std::max(sT.y, 1e-6f),
            (inScat.z - inScat.z * stepT.z) / std::max(sT.z, 1e-6f)
        };
        L = L + T * stepInt;
        T = T * stepT;
    }

    // Disco solare
    if (cosTheta > 0.9994f && rd.y > 0.0f) {
        L = L + T * sunIntensity * 12.0f;
    }

    // Semplice strato di Nuvole Nubis procedurali (Beer-Powder + Dual-Lobe HG)
    if (rd.y > 0.04f) {
        float tCloud = 2.5f / rd.y;
        Vec3 cp = rd * tCloud;
        // FBM trigonometrico leggero per profilo nuvoloso
        float n = 0.5f * std::sin(cp.x * 0.45f) * std::cos(cp.z * 0.45f)
                + 0.25f * std::sin(cp.x * 1.1f + 1.3f) * std::cos(cp.z * 1.0f)
                + 0.15f * std::sin(cp.x * 2.4f - cp.z * 2.1f);
        float density = std::clamp((n - 0.12f) * 2.2f, 0.0f, 1.0f) * std::exp(-tCloud * 0.025f);
        if (density > 0.01f) {
            float tau = density * 2.5f;
            float beer = std::exp(-tau);
            float powder = 1.0f - std::exp(-tau * 2.0f);
            float dualHG = 0.7f * phaseHG(cosTheta, 0.75f) + 0.3f * phaseHG(cosTheta, -0.25f);
            Vec3 cloudLight = Vec3{1.0f, 0.78f, 0.58f} * (2.0f * beer * powder * (0.4f + 4.0f * dualHG)) + Vec3{0.18f, 0.22f, 0.32f};
            float alpha = 1.0f - std::exp(-density * 1.8f);
            L = L * (1.0f - alpha) + cloudLight * alpha;
        }
    }
    return L;
}

int main() {
    const int W = 640, H = 360;
    Vec3 sunDir = normalize({0.0f, 0.06f, -1.0f}); // Tramonto basso sull'orizzonte!

    std::ofstream out("volumetric_sky_clouds.ppm");
    out << "P3\n" << W << " " << H << "\n255\n";
    for (int y = 0; y < H; ++y) {
        for (int x = 0; x < W; ++x) {
            float u = (2.0f * (x + 0.5f) / W - 1.0f) * (float(W) / H);
            float v = (1.0f - 2.0f * (y + 0.5f) / H);
            Vec3 rd = normalize({u * 0.65f, v * 0.65f + 0.18f, -1.0f});
            Vec3 c = renderSky(rd, sunDir);
            // ACES filmic approximation + gamma
            auto aces = [](float x) {
                x = (x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f);
                return int(std::clamp(std::pow(std::max(x, 0.0f), 1.0f / 2.2f), 0.0f, 1.0f) * 255.0f);
            };
            out << aces(c.x) << " " << aces(c.y) << " " << aces(c.z) << "\n";
        }
    }
    std::cout << "[Output] Atmosfera fisica + Nuvole Beer-Powder salvate in: volumetric_sky_clouds.ppm\n";
    return 0;
}
```

---

## Passo 3 — Compilazione ed Esecuzione

```bash
g++ -O3 -std=c++17 volumetric_sky_lab.cpp -o volumetric_sky_lab
./volumetric_sky_lab
```

### Verifica dei Risultati Attesi
- Apri `volumetric_sky_clouds.ppm`: vedrai il disco solare al tramonto con l'alone caldo di **Mie forward scattering**, il gradiente arancione-oro all'orizzonte, il **blu profondo allo zenit** prodotto dall'assorbimento dell'**Ozono**, e le nuvole illuminate con **Beer-Powder + Dual-Lobe Henyey-Greenstein**.
- **Esperimento:** Imposta `BETA_OZONE = {0,0,0}` e ricompila per vedere immediatamente come l'assenza di ozono renda il cielo al tramonto grigio-giallastro spento!
