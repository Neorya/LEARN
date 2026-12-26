# Lab 02 — Software Path Tracer Multithreaded con Dielettrici & Importance Sampling

> **Modalità:** *Learn by Doing* — Zero dipendenze esterne, C++20 + `<thread>`.  
> **Risultato finale:** un **Path Tracer Monte Carlo** multithreaded con RNG **PCG32**, **Cosine-Weighted Hemisphere Sampling**, materiali **Lambertian**, **Metal (con fuzz)** e **Dielectric (Legge di Snell + Schlick Fresnel + TIR)**, **Russian Roulette** e gamma correction, salvando `pathtracer.ppm`.

---

## Step 1 — Setup

```bash
mkdir -p lab02_pathtracer && cd lab02_pathtracer
touch pathtracer.cpp
```

---

## Step 2 — Implementazione Completa (`pathtracer.cpp`)

Nota il design Data-Oriented: nessun `virtual` nel loop di rendering, stato RNG PCG32 locale a ciascun thread (zero contention, zero false sharing) e Russian Roulette unbiased dopo il 3° rimbalzo.

```cpp
// pathtracer.cpp — Software Path Tracer Monte Carlo C++20 Multithreaded
// Compilazione: g++ -O3 -std=c++20 -pthread pathtracer.cpp -o pathtracer && ./pathtracer

#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <thread>
#include <vector>

constexpr float PI = 3.14159265359f;

struct Vec3 {
    float x = 0, y = 0, z = 0;
    Vec3 operator+(const Vec3& o) const { return {x+o.x, y+o.y, z+o.z}; }
    Vec3 operator-(const Vec3& o) const { return {x-o.x, y-o.y, z-o.z}; }
    Vec3 operator*(const Vec3& o) const { return {x*o.x, y*o.y, z*o.z}; }
    Vec3 operator*(float s) const { return {x*s, y*s, z*s}; }
    Vec3 operator-() const { return {-x, -y, -z}; }
};

inline float dot(const Vec3& a, const Vec3& b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
inline Vec3 normalize(const Vec3& v) { return v * (1.0f / std::sqrt(dot(v, v))); }
inline Vec3 reflect(const Vec3& v, const Vec3& n) { return v - n * (2.0f * dot(v, n)); }

// PCG32 Fast RNG (8 byte di stato, thread-local)
struct RNG {
    uint64_t state;
    explicit RNG(uint64_t seed) : state(seed | 1ULL) {}
    uint32_t nextU32() {
        uint64_t old = state;
        state = old * 6364136223846793005ULL + 1442695040888963407ULL;
        uint32_t xorshifted = static_cast<uint32_t>(((old >> 18u) ^ old) >> 27u);
        uint32_t rot = static_cast<uint32_t>(old >> 59u);
        return (xorshifted >> rot) | (xorshifted << ((-rot) & 31));
    }
    float nextFloat() { return (nextU32() >> 8) * (1.0f / 16777216.0f); }
};

// Base Ortonormale branchless (Duff et al. 2017)
inline void buildONB(const Vec3& n, Vec3& b1, Vec3& b2) {
    float s = (n.z >= 0.0f) ? 1.0f : -1.0f;
    float a = -1.0f / (s + n.z);
    float b = n.x * n.y * a;
    b1 = {1.0f + s * n.x * n.x * a, s * b, -s * n.x};
    b2 = {b, s + n.y * n.y * a, -n.y};
}

// Cosine-Weighted Hemisphere Importance Sampling (PDF = cos(theta) / PI)
inline Vec3 sampleCosineHemisphere(const Vec3& n, RNG& rng) {
    float u1 = rng.nextFloat(), u2 = rng.nextFloat();
    float phi = 2.0f * PI * u1;
    float r = std::sqrt(u2);
    float lx = r * std::cos(phi), ly = r * std::sin(phi);
    float lz = std::sqrt(std::max(0.0f, 1.0f - u2));
    Vec3 t, b;
    buildONB(n, t, b);
    return normalize(t * lx + b * ly + n * lz);
}

inline Vec3 randomInUnitSphere(RNG& rng) {
    while (true) {
        Vec3 p{rng.nextFloat()*2-1, rng.nextFloat()*2-1, rng.nextFloat()*2-1};
        if (dot(p, p) < 1.0f) return p;
    }
}

inline float schlickFresnel(float cosTheta, float etaRatio) {
    float r0 = (1.0f - etaRatio) / (1.0f + etaRatio);
    r0 = r0 * r0;
    float m = 1.0f - cosTheta;
    float m2 = m * m;
    return r0 + (1.0f - r0) * (m2 * m2 * m);
}

enum class MatType : uint8_t { Lambertian, Metal, Dielectric, Emissive };

struct Sphere {
    Vec3 center;
    float radius;
    MatType mat;
    Vec3 albedo;
    float param; // fuzz per Metal, IOR per Dielectric
};

struct Ray { Vec3 orig, dir; };

struct Hit {
    float t;
    Vec3 p, n;
    bool frontFace;
    int sphereIdx;
};

bool intersectScene(const std::vector<Sphere>& scene, const Ray& r, Hit& hit) {
    float closest = 1e30f;
    bool found = false;
    for (int i = 0; i < (int)scene.size(); ++i) {
        const auto& s = scene[i];
        Vec3 oc = r.orig - s.center;
        float halfB = dot(oc, r.dir);
        float c = dot(oc, oc) - s.radius * s.radius;
        float disc = halfB * halfB - c;
        if (disc < 0.0f) continue;
        float sqrtd = std::sqrt(disc);
        float root = -halfB - sqrtd;
        if (root < 1e-4f || root > closest) {
            root = -halfB + sqrtd;
            if (root < 1e-4f || root > closest) continue;
        }
        closest = root;
        found = true;
        hit.t = root;
        hit.p = r.orig + r.dir * root;
        Vec3 outN = (hit.p - s.center) * (1.0f / s.radius);
        hit.frontFace = dot(r.dir, outN) < 0.0f;
        hit.n = hit.frontFace ? outN : -outN;
        hit.sphereIdx = i;
    }
    return found;
}

Vec3 tracePath(const std::vector<Sphere>& scene, Ray ray, RNG& rng) {
    Vec3 radiance{0, 0, 0};
    Vec3 throughput{1, 1, 1};

    for (int depth = 0; depth < 16; ++depth) {
        Hit hit;
        if (!intersectScene(scene, ray, hit)) {
            // Sky gradient environment
            float t = 0.5f * (ray.dir.y + 1.0f);
            Vec3 sky = Vec3{1.0f, 1.0f, 1.0f} * (1.0f - t) + Vec3{0.45f, 0.68f, 1.0f} * t;
            radiance = radiance + throughput * sky * 0.7f;
            break;
        }

        const Sphere& s = scene[hit.sphereIdx];
        if (s.mat == MatType::Emissive) {
            radiance = radiance + throughput * s.albedo;
            break;
        } else if (s.mat == MatType::Lambertian) {
            // Con Cosine-Weighted Sampling, (albedo/PI)*cos / (cos/PI) = albedo!
            throughput = throughput * s.albedo;
            ray = { hit.p + hit.n * 1e-4f, sampleCosineHemisphere(hit.n, rng) };
        } else if (s.mat == MatType::Metal) {
            Vec3 refl = reflect(ray.dir, hit.n) + randomInUnitSphere(rng) * s.param;
            if (dot(refl, hit.n) <= 0.0f) break;
            throughput = throughput * s.albedo;
            ray = { hit.p + hit.n * 1e-4f, normalize(refl) };
        } else if (s.mat == MatType::Dielectric) {
            float eta = hit.frontFace ? (1.0f / s.param) : s.param;
            float cosT = std::min(dot(-ray.dir, hit.n), 1.0f);
            float sinT = std::sqrt(std::max(0.0f, 1.0f - cosT * cosT));
            bool cannotRefract = eta * sinT > 1.0f;
            Vec3 nextDir;
            if (cannotRefract || schlickFresnel(cosT, eta) > rng.nextFloat()) {
                nextDir = reflect(ray.dir, hit.n);
            } else {
                Vec3 rPerp = (ray.dir + hit.n * cosT) * eta;
                Vec3 rPar  = hit.n * (-std::sqrt(std::fabs(1.0f - dot(rPerp, rPerp))));
                nextDir = normalize(rPerp + rPar);
            }
            throughput = throughput * s.albedo;
            ray = { hit.p + nextDir * 1e-4f, nextDir };
        }

        // Russian Roulette (unbiased termination dopo 3 rimbalzi)
        if (depth >= 3) {
            float p = std::clamp(std::max({throughput.x, throughput.y, throughput.z}), 0.05f, 0.95f);
            if (rng.nextFloat() > p) break;
            throughput = throughput * (1.0f / p);
        }
    }
    return radiance;
}

int main() {
    constexpr int W = 640, H = 360, SPP = 64;
    std::vector<Sphere> scene = {
        {{ 0.0f, -100.5f, -1.0f}, 100.0f, MatType::Lambertian, {0.75f, 0.75f, 0.72f}, 0.0f},
        {{ 0.0f,    0.0f, -1.4f},   0.5f, MatType::Lambertian, {0.82f, 0.22f, 0.20f}, 0.0f},
        {{-1.1f,    0.0f, -1.3f},   0.5f, MatType::Dielectric, {0.98f, 0.99f, 1.00f}, 1.5f},
        {{ 1.1f,    0.0f, -1.3f},   0.5f, MatType::Metal,      {0.88f, 0.78f, 0.45f}, 0.12f},
        {{ 0.0f,    2.2f, -1.3f},   0.55f, MatType::Emissive,  {6.0f,  5.6f,  4.8f},  0.0f}
    };

    std::vector<uint8_t> img(W * H * 3);
    std::atomic<int> nextRow{0};
    unsigned numThreads = std::max(1u, std::thread::hardware_concurrency());
    std::vector<std::thread> workers;

    for (unsigned t = 0; t < numThreads; ++t) {
        workers.emplace_back([&, t]() {
            RNG rng(1337ULL + t * 999983ULL);
            float aspect = float(W) / H;
            for (int y = nextRow.fetch_add(1); y < H; y = nextRow.fetch_add(1)) {
                for (int x = 0; x < W; ++x) {
                    Vec3 acc{0, 0, 0};
                    for (int s = 0; s < SPP; ++s) {
                        float u = ((x + rng.nextFloat()) / W) * 2.0f - 1.0f;
                        float v = 1.0f - ((y + rng.nextFloat()) / H) * 2.0f;
                        Ray r{{0, 0.2f, 0.8f}, normalize({u * aspect * 0.7f, v * 0.7f, -1.0f})};
                        acc = acc + tracePath(scene, r, rng);
                    }
                    acc = acc * (1.0f / SPP);
                    // ACES-like Reinhard tone mapping + Gamma 2.2
                    auto encode = [](float c) -> uint8_t {
                        c = c / (1.0f + c);
                        c = std::pow(std::clamp(c, 0.0f, 1.0f), 1.0f / 2.2f);
                        return static_cast<uint8_t>(c * 255.0f + 0.5f);
                    };
                    int idx = (y * W + x) * 3;
                    img[idx+0] = encode(acc.x);
                    img[idx+1] = encode(acc.y);
                    img[idx+2] = encode(acc.z);
                }
            }
        });
    }
    for (auto& w : workers) w.join();

    std::ofstream ofs("pathtracer.ppm", std::ios::binary);
    ofs << "P6\n" << W << " " << H << "\n255\n";
    ofs.write(reinterpret_cast<const char*>(img.data()), img.size());
    std::cout << "Path Tracing completato (" << numThreads << " thread, " << SPP << " spp) -> pathtracer.ppm\n";
    return 0;
}
```

---

## Step 3 — Compilazione e Sperimentazione

```bash
g++ -O3 -std=c++20 -pthread pathtracer.cpp -o pathtracer
time ./pathtracer
```

### Esercizi di Estensione (Sfide Senior)
1. **Aggiungi Mesh Triangolari + Möller–Trumbore:** sostituisci le sfere con triangoli usando la funzione `intersectTriangleMT()` del Capitolo 4.
2. **Costruisci una BVH piatta da 32 Byte/Nodo:** genera 5.000 sfere casuali e confronta il tempo di rendering senza BVH ($O(N)$) vs con BVH iterativa ($O(\log N)$).
3. **Aggiungi Next Event Estimation (NEE):** campiona direttamente un punto sulla sfera emissiva a ogni rimbalzo diffuso e osserva il drastico calo del rumore a soli 16 spp!
