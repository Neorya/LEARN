# Lab 01 — Costruire un Software Rasterizer 3D in C++20 da Zero

> **Modalità:** *Learn by Doing* — Zero dipendenze esterne, solo C++20 + `g++`.  
> **Risultato finale:** un programma C++ standalone che rasterizza un cubo 3D texturizzato proceduralmente (scacchiera prospetticamente corretta) con **MVP**, **Edge Functions**, **Z-Buffer**, **Perspective-Correct Interpolation**, **Back-Face Culling** e **illuminazione Blinn-Phong**, salvando `output.ppm`.

---

## Step 1 — Setup del Progetto

Crea una cartella locale e un file `rasterizer.cpp`:

```bash
mkdir -p lab01_rasterizer && cd lab01_rasterizer
touch rasterizer.cpp
```

---

## Step 2 — Matematica Base (`Vec2`, `Vec3`, `Vec4`, `Mat4`)

Copia questo codice completo in `rasterizer.cpp`. Studia con attenzione:
1. La **proiezione prospettica** con divisione per $w$ e salvataggio di `invW = 1.0f / clip.w`.
2. Il calcolo della **Edge Function** e del **Back-Face Culling**.
3. La differenza tra interpolazione affine (errata) e **Perspective-Correct Interpolation** (puoi testare l'errore PS1 commentando `invW`!).

```cpp
// rasterizer.cpp — Software Rasterizer 3D completo (C++20, zero dipendenze)
// Compilazione: g++ -O3 -std=c++20 rasterizer.cpp -o rasterizer && ./rasterizer

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <vector>

struct Vec2 { float x = 0, y = 0; };
struct Vec3 {
    float x = 0, y = 0, z = 0;
    Vec3 operator+(const Vec3& o) const { return {x + o.x, y + o.y, z + o.z}; }
    Vec3 operator-(const Vec3& o) const { return {x - o.x, y - o.y, z - o.z}; }
    Vec3 operator*(float s) const { return {x * s, y * s, z * s}; }
};
struct Vec4 { float x = 0, y = 0, z = 0, w = 1; };

inline float dot(const Vec3& a, const Vec3& b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
inline Vec3 cross(const Vec3& a, const Vec3& b) {
    return {a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x};
}
inline Vec3 normalize(const Vec3& v) {
    float len = std::sqrt(dot(v, v));
    return len > 1e-8f ? v * (1.0f / len) : Vec3{0, 0, 0};
}

struct Mat4 {
    float m[4][4] = {};
    static Mat4 identity() {
        Mat4 r; for (int i = 0; i < 4; ++i) r.m[i][i] = 1.0f; return r;
    }
    Vec4 operator*(const Vec4& v) const {
        return {
            m[0][0]*v.x + m[0][1]*v.y + m[0][2]*v.z + m[0][3]*v.w,
            m[1][0]*v.x + m[1][1]*v.y + m[1][2]*v.z + m[1][3]*v.w,
            m[2][0]*v.x + m[2][1]*v.y + m[2][2]*v.z + m[2][3]*v.w,
            m[3][0]*v.x + m[3][1]*v.y + m[3][2]*v.z + m[3][3]*v.w
        };
    }
    Mat4 operator*(const Mat4& o) const {
        Mat4 r;
        for (int i = 0; i < 4; ++i)
            for (int j = 0; j < 4; ++j)
                for (int k = 0; k < 4; ++k)
                    r.m[i][j] += m[i][k] * o.m[k][j];
        return r;
    }
};

Mat4 rotateY(float rad) {
    Mat4 r = Mat4::identity();
    float c = std::cos(rad), s = std::sin(rad);
    r.m[0][0] = c;  r.m[0][2] = s;
    r.m[2][0] = -s; r.m[2][2] = c;
    return r;
}

Mat4 rotateX(float rad) {
    Mat4 r = Mat4::identity();
    float c = std::cos(rad), s = std::sin(rad);
    r.m[1][1] = c; r.m[1][2] = -s;
    r.m[2][1] = s; r.m[2][2] = c;
    return r;
}

Mat4 translate(float x, float y, float z) {
    Mat4 r = Mat4::identity();
    r.m[0][3] = x; r.m[1][3] = y; r.m[2][3] = z;
    return r;
}

Mat4 perspective(float fovYRad, float aspect, float zn, float zf) {
    Mat4 r;
    float f = 1.0f / std::tan(fovYRad * 0.5f);
    r.m[0][0] = f / aspect;
    r.m[1][1] = f;
    r.m[2][2] = zf / (zn - zf);
    r.m[2][3] = (zf * zn) / (zn - zf);
    r.m[3][2] = -1.0f;
    return r;
}

struct Vertex { Vec3 pos; Vec3 normal; Vec2 uv; };

struct VSOut {
    Vec3 screenPos; // x, y in pixel, z in [0, 1]
    float invW;     // 1.0 / clip.w per perspective-correct interpolation
    Vec3 worldPos;
    Vec3 worldNormal;
    Vec2 uv;
};

// Edge Function 2D (area con segno)
inline float edgeFunc(const Vec3& a, const Vec3& b, float px, float py) {
    return (px - a.x) * (b.y - a.y) - (py - a.y) * (b.x - a.x);
}

int main() {
    constexpr int W = 800, H = 600;
    std::vector<uint8_t> colorBuf(W * H * 3, 25); // sfondo grigio scuro
    std::vector<float> zBuf(W * H, 1.0f);

    // Geometria: cubo 3D (6 facce, 12 triangoli, winding CCW)
    const Vec3 p[8] = {
        {-1,-1, 1}, { 1,-1, 1}, { 1, 1, 1}, {-1, 1, 1}, // front (+Z)
        {-1,-1,-1}, { 1,-1,-1}, { 1, 1,-1}, {-1, 1,-1}  // back  (-Z)
    };
    struct Face { int i[4]; Vec3 n; };
    const Face faces[6] = {
        {{0,1,2,3}, { 0, 0, 1}}, {{5,4,7,6}, { 0, 0,-1}},
        {{4,0,3,7}, {-1, 0, 0}}, {{1,5,6,2}, { 1, 0, 0}},
        {{3,2,6,7}, { 0, 1, 0}}, {{4,5,1,0}, { 0,-1, 0}}
    };
    std::vector<Vertex> tris;
    for (const auto& f : faces) {
        Vertex v0{p[f.i[0]], f.n, {0,0}}, v1{p[f.i[1]], f.n, {1,0}};
        Vertex v2{p[f.i[2]], f.n, {1,1}}, v3{p[f.i[3]], f.n, {0,1}};
        tris.insert(tris.end(), {v0, v1, v2, v0, v2, v3});
    }

    Mat4 model = rotateY(0.65f) * rotateX(0.42f);
    Mat4 view  = translate(0.0f, 0.0f, -4.2f);
    Mat4 proj  = perspective(60.0f * 3.14159265f / 180.0f, float(W) / H, 0.1f, 50.0f);
    Mat4 mvp   = proj * view * model;

    Vec3 lightDir = normalize({0.6f, 0.9f, 0.8f});
    Vec3 camPos   = {0.0f, 0.0f, 4.2f};

    auto runVS = [&](const Vertex& v) -> VSOut {
        Vec4 wPos = model * Vec4{v.pos.x, v.pos.y, v.pos.z, 1.0f};
        Vec4 wNor = model * Vec4{v.normal.x, v.normal.y, v.normal.z, 0.0f};
        Vec4 clip = mvp   * Vec4{v.pos.x, v.pos.y, v.pos.z, 1.0f};
        float invW = 1.0f / clip.w;
        float ndcX = clip.x * invW;
        float ndcY = clip.y * invW;
        float ndcZ = clip.z * invW;
        return {
            { (ndcX * 0.5f + 0.5f) * W, (1.0f - (ndcY * 0.5f + 0.5f)) * H, ndcZ },
            invW,
            {wPos.x, wPos.y, wPos.z},
            normalize({wNor.x, wNor.y, wNor.z}),
            v.uv
        };
    };

    for (size_t i = 0; i < tris.size(); i += 3) {
        VSOut v0 = runVS(tris[i]), v1 = runVS(tris[i+1]), v2 = runVS(tris[i+2]);

        // Signed area 2x in screen space (Y-down): CCW front-facing ha area < 0
        float area = edgeFunc(v0.screenPos, v1.screenPos, v2.screenPos.x, v2.screenPos.y);
        if (area >= 0.0f) continue; // Back-face culling!

        int minX = std::max(0,   int(std::floor(std::min({v0.screenPos.x, v1.screenPos.x, v2.screenPos.x}))));
        int maxX = std::min(W-1, int(std::ceil (std::max({v0.screenPos.x, v1.screenPos.x, v2.screenPos.x}))));
        int minY = std::max(0,   int(std::floor(std::min({v0.screenPos.y, v1.screenPos.y, v2.screenPos.y}))));
        int maxY = std::min(H-1, int(std::ceil (std::max({v0.screenPos.y, v1.screenPos.y, v2.screenPos.y}))));

        float invArea = 1.0f / area;

        for (int y = minY; y <= maxY; ++y) {
            for (int x = minX; x <= maxX; ++x) {
                float px = x + 0.5f, py = y + 0.5f;
                float w0 = edgeFunc(v1.screenPos, v2.screenPos, px, py) * invArea;
                float w1 = edgeFunc(v2.screenPos, v0.screenPos, px, py) * invArea;
                float w2 = edgeFunc(v0.screenPos, v1.screenPos, px, py) * invArea;
                if (w0 < 0.0f || w1 < 0.0f || w2 < 0.0f) continue;

                // Depth test (Early-Z)
                float z = w0 * v0.screenPos.z + w1 * v1.screenPos.z + w2 * v2.screenPos.z;
                int idx = y * W + x;
                if (z >= zBuf[idx]) continue;
                zBuf[idx] = z;

                // Perspective-Correct Interpolation
                float invW = w0 * v0.invW + w1 * v1.invW + w2 * v2.invW;
                float wRecip = 1.0f / invW;
                float u = (w0 * v0.uv.x * v0.invW + w1 * v1.uv.x * v1.invW + w2 * v2.uv.x * v2.invW) * wRecip;
                float v = (w0 * v0.uv.y * v0.invW + w1 * v1.uv.y * v1.invW + w2 * v2.uv.y * v2.invW) * wRecip;
                Vec3 wPos = (v0.worldPos * (w0 * v0.invW) + v1.worldPos * (w1 * v1.invW) + v2.worldPos * (w2 * v2.invW)) * wRecip;
                Vec3 N = normalize((v0.worldNormal * (w0 * v0.invW) + v1.worldNormal * (w1 * v1.invW) + v2.worldNormal * (w2 * v2.invW)) * wRecip);

                // Texture procedurale scacchiera 8x8
                bool checker = (int(std::floor(u * 8.0f)) + int(std::floor(v * 8.0f))) & 1;
                Vec3 albedo = checker ? Vec3{0.92f, 0.92f, 0.95f} : Vec3{0.18f, 0.45f, 0.78f};

                // Blinn-Phong Shading
                Vec3 V = normalize(camPos - wPos);
                Vec3 H = normalize(lightDir + V);
                float diff = std::max(0.0f, dot(N, lightDir));
                float spec = std::pow(std::max(0.0f, dot(N, H)), 48.0f);
                Vec3 col = albedo * (0.15f + 0.85f * diff) + Vec3{1,1,1} * (0.35f * spec);

                // Gamma correction (sRGB approx 2.2)
                auto toByte = [](float c) -> uint8_t {
                    c = std::pow(std::clamp(c, 0.0f, 1.0f), 1.0f / 2.2f);
                    return static_cast<uint8_t>(c * 255.0f + 0.5f);
                };
                colorBuf[idx * 3 + 0] = toByte(col.x);
                colorBuf[idx * 3 + 1] = toByte(col.y);
                colorBuf[idx * 3 + 2] = toByte(col.z);
            }
        }
    }

    std::ofstream ofs("output.ppm", std::ios::binary);
    ofs << "P6\n" << W << " " << H << "\n255\n";
    ofs.write(reinterpret_cast<const char*>(colorBuf.data()), colorBuf.size());
    std::cout << "Render completato -> output.ppm (" << W << "x" << H << ")\n";
    return 0;
}
```

---

## Step 3 — Compilazione, Verifica ed Esperimenti Guidati

```bash
g++ -O3 -std=c++20 rasterizer.cpp -o rasterizer
./rasterizer
# Per convertire in PNG (opzionale, se hai ImageMagick o Python Pillow):
# python3 -c "from PIL import Image; Image.open('output.ppm').save('output.png')"
```

### Esercizi di Estensione (Sfide Senior)
1. **Riproduci l'artefatto PS1:** sostituisci `u = w0 * v0.uv.x + w1 * v1.uv.x + w2 * v2.uv.x` (interpolazione affine senza `invW`) e osserva come la scacchiera si deforma lungo la diagonale dei triangoli!
2. **Aggiungi Wireframe con Bresenham:** implementa `drawLine()` dal Capitolo 3 e disegna gli spigoli dei triangoli in verde sopra la mesh.
3. **Implementa Near-Plane Clipping:** sposta il cubo a `z = -0.8f` (in modo che un vertice vada dietro `z_near = -0.1f`) e osserva l'esplosione geometrica; poi implementa Sutherland–Hodgman in clip space sul piano `z_clip >= 0`.
