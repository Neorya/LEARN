# Lab 01 — Path Tracer C++17 con Binned SAH BVH, NEE, MIS & Russian Roulette

> **Modalità:** *Learn by Doing* (eseguibile in locale su Linux/macOS/Windows, zero dipendenze esterne!)  
> **Tempo stimato:** 90–120 minuti  
> **Obiettivo:** Costruire, compilare ed eseguire un **Monte Carlo Path Tracer unbiased** completo in C++17 dotato di: (1) acceleratore **BVH con Binned SAH** e **Slab Method**, (2) **Next Event Estimation (NEE)** con **MIS (Power Heuristic)**, (3) **Russian Roulette**, (4) rendering di una **Cornell Box** in `cornell_mis.ppm` con confronto diretto di rumore/tempo.

---

## Prerequisiti Locali

```bash
g++ --version   # Richiesto C++17 (supporto OpenMP opzionale con -fopenmp per 8x speedup!)
```

---

## Passo 1 — Creare la Directory di Lavoro

```bash
mkdir -p ~/lab01_bvh_pathtracer && cd ~/lab01_bvh_pathtracer
```

---

## Passo 2 — Implementare il Path Tracer (`pathtracer_bvh_mis.cpp`)

Crea il file `pathtracer_bvh_mis.cpp`: include geometria a triangoli, costruzione **Binned SAH BVH (8 bins)**, intersezione **Möller-Trumbore** + **Slab Method**, **Cosine-Weighted Hemisphere Sampling**, **NEE + MIS Power Heuristic** su Area Light e **Russian Roulette**.

```cpp
// File: pathtracer_bvh_mis.cpp
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <vector>

constexpr float PI = 3.14159265359f;
constexpr float INF = 1e30f;

struct Vec3 {
    float x, y, z;
    Vec3 operator+(const Vec3& o) const { return {x+o.x, y+o.y, z+o.z}; }
    Vec3 operator-(const Vec3& o) const { return {x-o.x, y-o.y, z-o.z}; }
    Vec3 operator*(float s) const { return {x*s, y*s, z*s}; }
    Vec3 operator*(const Vec3& o) const { return {x*o.x, y*o.y, z*o.z}; }
    float operator[](int i) const { return i == 0 ? x : (i == 1 ? y : z); }
};
inline float dot(const Vec3& a, const Vec3& b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
inline Vec3 cross(const Vec3& a, const Vec3& b) {
    return {a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x};
}
inline float length(const Vec3& v) { return std::sqrt(dot(v, v)); }
inline Vec3 normalize(const Vec3& v) { return v * (1.0f / std::max(length(v), 1e-12f)); }

// Fast PCG32 RNG (thread-safe, zero stato globale)
struct RNG {
    uint64_t state;
    explicit RNG(uint64_t seed) : state(seed * 6364136223846793005ULL + 1442695040888963407ULL) {}
    float next() {
        uint64_t old = state;
        state = old * 6364136223846793005ULL + 1ULL;
        uint32_t xorshifted = uint32_t(((old >> 18u) ^ old) >> 27u);
        uint32_t rot = uint32_t(old >> 59u);
        uint32_t r = (xorshifted >> rot) | (xorshifted << ((-rot) & 31));
        return float(r) * (1.0f / 4294967296.0f);
    }
};

struct AABB {
    Vec3 bmin{INF, INF, INF}, bmax{-INF, -INF, -INF};
    void grow(const Vec3& p) {
        bmin = {std::min(bmin.x, p.x), std::min(bmin.y, p.y), std::min(bmin.z, p.z)};
        bmax = {std::max(bmax.x, p.x), std::max(bmax.y, p.y), std::max(bmax.z, p.z)};
    }
    void grow(const AABB& o) { grow(o.bmin); grow(o.bmax); }
    float area() const {
        Vec3 e = bmax - bmin;
        return e.x < 0 ? 0.0f : 2.0f * (e.x*e.y + e.y*e.z + e.z*e.x);
    }
};

struct Tri {
    Vec3 v0, v1, v2, n, centroid;
    Vec3 albedo, emission;
    bool isLight = false;
};

struct Ray { Vec3 o, d, invD; };

// =========================================================================
// 1. BINNED SAH BVH (8 Bins) + SLAB METHOD ORDERED TRAVERSAL
// =========================================================================
struct BVHNode {
    AABB box;
    int leftFirst = 0; // Se count > 0: primo indice triangolo; altrimenti: indice figlio sinistro
    int count = 0;
};

struct BVH {
    std::vector<Tri> tris;
    std::vector<int> indices;
    std::vector<BVHNode> nodes;

    void build() {
        indices.resize(tris.size());
        for (size_t i = 0; i < tris.size(); ++i) indices[i] = int(i);
        nodes.reserve(tris.size() * 2);
        nodes.push_back({});
        nodes[0].leftFirst = 0;
        nodes[0].count = int(tris.size());
        updateBounds(0);
        subdivide(0);
    }

    void updateBounds(int idx) {
        BVHNode& n = nodes[idx];
        n.box = AABB{};
        for (int i = 0; i < n.count; ++i) {
            const Tri& t = tris[indices[n.leftFirst + i]];
            n.box.grow(t.v0); n.box.grow(t.v1); n.box.grow(t.v2);
        }
    }

    void subdivide(int idx) {
        BVHNode& n = nodes[idx];
        if (n.count <= 2) return;

        // Binned SAH (8 bins su 3 assi)
        int bestAxis = -1;
        float bestPos = 0.0f, bestCost = n.count * n.box.area();
        constexpr int BINS = 8;

        for (int axis = 0; axis < 3; ++axis) {
            float cMin = INF, cMax = -INF;
            for (int i = 0; i < n.count; ++i) {
                float c = tris[indices[n.leftFirst + i]].centroid[axis];
                cMin = std::min(cMin, c); cMax = std::max(cMax, c);
            }
            if (cMax - cMin < 1e-5f) continue;

            AABB binBox[BINS];
            int binCnt[BINS] = {};
            float scale = BINS / (cMax - cMin);
            for (int i = 0; i < n.count; ++i) {
                const Tri& t = tris[indices[n.leftFirst + i]];
                int b = std::min(BINS - 1, int((t.centroid[axis] - cMin) * scale));
                binCnt[b]++;
                binBox[b].grow(t.v0); binBox[b].grow(t.v1); binBox[b].grow(t.v2);
            }
            float leftArea[BINS - 1], rightArea[BINS - 1];
            int leftCnt[BINS - 1], rightCnt[BINS - 1];
            AABB lBox, rBox; int lSum = 0, rSum = 0;
            for (int i = 0; i < BINS - 1; ++i) {
                lSum += binCnt[i]; leftCnt[i] = lSum; lBox.grow(binBox[i]); leftArea[i] = lBox.area();
                rSum += binCnt[BINS-1-i]; rightCnt[BINS-2-i] = rSum; rBox.grow(binBox[BINS-1-i]); rightArea[BINS-2-i] = rBox.area();
            }
            float step = (cMax - cMin) / BINS;
            for (int i = 0; i < BINS - 1; ++i) {
                float cost = leftCnt[i] * leftArea[i] + rightCnt[i] * rightArea[i];
                if (cost < bestCost) { bestCost = cost; bestAxis = axis; bestPos = cMin + (i + 1) * step; }
            }
        }
        if (bestAxis == -1) return;

        int i = n.leftFirst, j = i + n.count - 1;
        while (i <= j) {
            if (tris[indices[i]].centroid[bestAxis] < bestPos) i++;
            else std::swap(indices[i], indices[j--]);
        }
        int leftCount = i - n.leftFirst;
        if (leftCount == 0 || leftCount == n.count) return;

        int leftIdx = int(nodes.size());
        nodes.push_back({}); nodes.push_back({});
        nodes[leftIdx].leftFirst = n.leftFirst; nodes[leftIdx].count = leftCount;
        nodes[leftIdx + 1].leftFirst = i; nodes[leftIdx + 1].count = n.count - leftCount;
        nodes[idx].leftFirst = leftIdx; nodes[idx].count = 0;
        updateBounds(leftIdx); updateBounds(leftIdx + 1);
        subdivide(leftIdx); subdivide(leftIdx + 1);
    }

    static float intersectAABB(const Ray& r, const AABB& b, float tMax) {
        float tx1 = (b.bmin.x - r.o.x) * r.invD.x, tx2 = (b.bmax.x - r.o.x) * r.invD.x;
        float tmin = std::min(tx1, tx2), tmax = std::max(tx1, tx2);
        float ty1 = (b.bmin.y - r.o.y) * r.invD.y, ty2 = (b.bmax.y - r.o.y) * r.invD.y;
        tmin = std::max(tmin, std::min(ty1, ty2)); tmax = std::min(tmax, std::max(ty1, ty2));
        float tz1 = (b.bmin.z - r.o.z) * r.invD.z, tz2 = (b.bmax.z - r.o.z) * r.invD.z;
        tmin = std::max(tmin, std::min(tz1, tz2)); tmax = std::min(tmax, std::max(tz1, tz2));
        return (tmax >= std::max(0.0f, tmin) && tmin < tMax) ? tmin : INF;
    }

    static bool intersectTri(const Ray& r, const Tri& t, float& tBest) {
        Vec3 e1 = t.v1 - t.v0, e2 = t.v2 - t.v0;
        Vec3 h = cross(r.d, e2);
        float a = dot(e1, h);
        if (std::abs(a) < 1e-7f) return false;
        float f = 1.0f / a;
        Vec3 s = r.o - t.v0;
        float u = f * dot(s, h);
        if (u < 0.0f || u > 1.0f) return false;
        Vec3 q = cross(s, e1);
        float v = f * dot(r.d, q);
        if (v < 0.0f || u + v > 1.0f) return false;
        float dist = f * dot(e2, q);
        if (dist > 1e-4f && dist < tBest) { tBest = dist; return true; }
        return false;
    }

    bool trace(const Ray& r, float& tHit, int& hitTri) const {
        int stack[64], sp = 0, curr = 0;
        tHit = INF; hitTri = -1;
        while (true) {
            const BVHNode& n = nodes[curr];
            if (n.count > 0) {
                for (int i = 0; i < n.count; ++i) {
                    int tid = indices[n.leftFirst + i];
                    if (intersectTri(r, tris[tid], tHit)) hitTri = tid;
                }
                if (sp == 0) break;
                curr = stack[--sp];
            } else {
                int c1 = n.leftFirst, c2 = n.leftFirst + 1;
                float d1 = intersectAABB(r, nodes[c1].box, tHit);
                float d2 = intersectAABB(r, nodes[c2].box, tHit);
                if (d1 > d2) { std::swap(d1, d2); std::swap(c1, c2); }
                if (d1 == INF) { if (sp == 0) break; curr = stack[--sp]; }
                else { curr = c1; if (d2 != INF) stack[sp++] = c2; }
            }
        }
        return hitTri != -1;
    }
};

// =========================================================================
// 2. PATH TRACER: COSINE IMPORTANCE SAMPLING + NEE + MIS + RUSSIAN ROULETTE
// =========================================================================
inline float powerHeuristic(float pA, float pB) {
    float a2 = pA * pA, b2 = pB * pB;
    return a2 / (a2 + b2 + 1e-12f);
}

Vec3 sampleCosineHemisphere(const Vec3& N, RNG& rng) {
    float r1 = rng.next(), r2 = rng.next();
    float phi = 2.0f * PI * r1;
    float r = std::sqrt(r2), z = std::sqrt(1.0f - r2);
    Vec3 up = std::abs(N.z) < 0.999f ? Vec3{0,0,1} : Vec3{1,0,0};
    Vec3 T = normalize(cross(up, N)), B = cross(N, T);
    return normalize(T * (r * std::cos(phi)) + B * (r * std::sin(phi)) + N * z);
}

void addQuad(BVH& bvh, Vec3 a, Vec3 b, Vec3 c, Vec3 d, Vec3 albedo, Vec3 emiss = {0,0,0}, bool isLight = false) {
    Vec3 n = normalize(cross(b - a, c - a));
    bvh.tris.push_back({a, b, c, n, (a+b+c)*(1.0f/3.0f), albedo, emiss, isLight});
    bvh.tris.push_back({a, c, d, n, (a+c+d)*(1.0f/3.0f), albedo, emiss, isLight});
}

int main() {
    BVH bvh;
    // Cornell Box ([-1, 1]^3)
    addQuad(bvh, {-1,-1,-1}, { 1,-1,-1}, { 1,-1, 1}, {-1,-1, 1}, {0.75f,0.75f,0.75f}); // Floor
    addQuad(bvh, {-1, 1, 1}, { 1, 1, 1}, { 1, 1,-1}, {-1, 1,-1}, {0.75f,0.75f,0.75f}); // Ceiling
    addQuad(bvh, {-1,-1,-1}, {-1, 1,-1}, { 1, 1,-1}, { 1,-1,-1}, {0.75f,0.75f,0.75f}); // Back
    addQuad(bvh, {-1,-1, 1}, {-1, 1, 1}, {-1, 1,-1}, {-1,-1,-1}, {0.70f,0.12f,0.10f}); // Left Red
    addQuad(bvh, { 1,-1,-1}, { 1, 1,-1}, { 1, 1, 1}, { 1,-1, 1}, {0.12f,0.65f,0.15f}); // Right Green
    // Cubo interno
    auto addBox = [&](Vec3 mn, Vec3 mx, Vec3 col) {
        addQuad(bvh, {mn.x,mx.y,mn.z}, {mx.x,mx.y,mn.z}, {mx.x,mx.y,mx.z}, {mn.x,mx.y,mx.z}, col);
        addQuad(bvh, {mn.x,mn.y,mx.z}, {mx.x,mn.y,mx.z}, {mx.x,mx.y,mx.z}, {mn.x,mx.y,mx.z}, col);
        addQuad(bvh, {mx.x,mn.y,mn.z}, {mn.x,mn.y,mn.z}, {mn.x,mx.y,mn.z}, {mx.x,mx.y,mn.z}, col);
        addQuad(bvh, {mn.x,mn.y,mn.z}, {mn.x,mn.y,mx.z}, {mn.x,mx.y,mx.z}, {mn.x,mx.y,mn.z}, col);
        addQuad(bvh, {mx.x,mn.y,mx.z}, {mx.x,mn.y,mn.z}, {mx.x,mx.y,mn.z}, {mx.x,mx.y,mx.z}, col);
    };
    addBox({-0.65f, -1.0f, -0.65f}, {-0.05f, 0.2f, -0.05f}, {0.8f,0.8f,0.8f});
    addBox({ 0.05f, -1.0f, -0.20f}, { 0.65f,-0.35f, 0.40f}, {0.8f,0.8f,0.8f});

    // Area Light sul soffitto (y = 0.995, x,z in [-0.35, 0.35], Area = 0.49)
    const Vec3 lightEmission = {16.0f, 14.5f, 12.0f};
    const float lightArea = 0.7f * 0.7f;
    addQuad(bvh, {-0.35f,0.995f,0.35f}, {0.35f,0.995f,0.35f}, {0.35f,0.995f,-0.35f}, {-0.35f,0.995f,-0.35f},
            {0,0,0}, lightEmission, true);

    bvh.build();
    std::cout << "[BVH Binned SAH] Costruiti " << bvh.nodes.size() << " nodi per " << bvh.tris.size() << " triangoli.\n";

    const int W = 320, H = 320, SPP = 64;
    std::vector<Vec3> fb(W * H, {0,0,0});
    auto t0 = std::chrono::steady_clock::now();

    #pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; ++y) {
        RNG rng(uint64_t(y) * 1973 + 9277);
        for (int x = 0; x < W; ++x) {
            Vec3 accum{0,0,0};
            for (int s = 0; s < SPP; ++s) {
                float u = (2.0f * (x + rng.next()) / W - 1.0f);
                float v = (1.0f - 2.0f * (y + rng.next()) / H);
                Vec3 orig{0.0f, 0.0f, 3.1f};
                Vec3 dir = normalize({u * 0.65f, v * 0.65f, -1.0f});
                Vec3 throughput{1,1,1};
                float prevBsdfPdf = 1.0f;

                for (int bounce = 0; bounce < 8; ++bounce) {
                    Ray ray{orig, dir, {1.0f/dir.x, 1.0f/dir.y, 1.0f/dir.z}};
                    float tHit; int hitId;
                    if (!bvh.trace(ray, tHit, hitId)) break;
                    const Tri& tri = bvh.tris[hitId];
                    Vec3 hitPos = orig + dir * tHit;
                    Vec3 N = dot(tri.n, dir) < 0 ? tri.n : tri.n * -1.0f;

                    // Se colpiamo la luce via BSDF sampling -> pesa con MIS!
                    if (tri.isLight) {
                        if (bounce == 0) accum = accum + throughput * tri.emission;
                        else {
                            float cosL = std::max(dot(tri.n, dir * -1.0f), 0.0f);
                            float pdfLightSolidAngle = (tHit * tHit) / std::max(cosL * lightArea, 1e-6f);
                            float wMIS = powerHeuristic(prevBsdfPdf, pdfLightSolidAngle);
                            accum = accum + throughput * tri.emission * wMIS;
                        }
                        break;
                    }

                    // --- NEXT EVENT ESTIMATION (NEE) + MIS ---
                    Vec3 lPos{-0.35f + 0.7f * rng.next(), 0.994f, -0.35f + 0.7f * rng.next()};
                    Vec3 toLight = lPos - hitPos;
                    float dist2 = dot(toLight, toLight), dist = std::sqrt(dist2);
                    Vec3 L = toLight * (1.0f / dist);
                    float cosS = dot(N, L), cosL = dot({0,-1,0}, L * -1.0f);
                    if (cosS > 0.0f && cosL > 0.0f) {
                        Ray shadow{hitPos + N * 1e-4f, L, {1.0f/L.x, 1.0f/L.y, 1.0f/L.z}};
                        float sT; int sId;
                        if (!bvh.trace(shadow, sT, sId) || sT >= dist - 2e-3f) {
                            float pdfLight = dist2 / (cosL * lightArea);
                            float pdfBsdf  = cosS / PI;
                            float wMIS = powerHeuristic(pdfLight, pdfBsdf);
                            Vec3 brdf = tri.albedo * (1.0f / PI);
                            accum = accum + throughput * brdf * lightEmission * (cosS / pdfLight) * wMIS;
                        }
                    }

                    // --- BSDF SAMPLING (Cosine-Weighted) ---
                    Vec3 nextDir = sampleCosineHemisphere(N, rng);
                    prevBsdfPdf = std::max(dot(N, nextDir), 1e-6f) / PI;
                    throughput = throughput * tri.albedo; // (albedo/PI * cos) / (cos/PI) = albedo!

                    // --- RUSSIAN ROULETTE (da bounce >= 3) ---
                    if (bounce >= 3) {
                        float q = std::min(std::max({throughput.x, throughput.y, throughput.z}), 0.95f);
                        if (rng.next() > q) break;
                        throughput = throughput * (1.0f / q);
                    }
                    orig = hitPos + N * 1e-4f;
                    dir = nextDir;
                }
            }
            fb[y * W + x] = accum * (1.0f / SPP);
        }
    }
    double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    std::cout << "[Render] " << W << "x" << H << " @ " << SPP << " spp completato in " << ms << " ms!\n";

    std::ofstream out("cornell_mis.ppm");
    out << "P3\n" << W << " " << H << "\n255\n";
    for (const auto& c : fb) {
        auto tm = [](float x) {
            x = x / (x + 1.0f);
            return int(std::clamp(std::pow(x, 1.0f/2.2f), 0.0f, 1.0f) * 255.0f);
        };
        out << tm(c.x) << " " << tm(c.y) << " " << tm(c.z) << "\n";
    }
    std::cout << "[Output] Cornell Box salvata in: cornell_mis.ppm\n";
    return 0;
}
```

---

## Passo 3 — Compilazione ed Esecuzione

```bash
g++ -O3 -std=c++17 -fopenmp pathtracer_bvh_mis.cpp -o pathtracer_bvh_mis
./pathtracer_bvh_mis
```

### Verifica dei Risultati Attesi
- In meno di 1 secondo su CPU multi-core, otterrai `cornell_mis.ppm`: una **Cornell Box** con color bleeding rosso/verde morbido sui cubi centrali e rumore bassissimo già a 64 spp grazie a **NEE + MIS**!
- **Esperimento:** Commenta il blocco NEE e rilancia a 64 spp: noterai immediatamente un aumento drastico della varianza (rumore), dimostrando sul campo il potere della Variance Reduction.
