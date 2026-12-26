# Lab 01 — Pipeline HDR Completa: Pyramidal Bloom (CoD:AW), TAA con YCoCg Variance Clipping, Istogramma Auto-Exposure & ACES/AgX Tone Mapping

> **Durata stimata**: 3–4 ore
> **Ambiente consigliato**: OpenGL 4.6 / Vulkan 1.3 (C++ o Rust) oppure Godot 4 / WebGPU con supporto Compute Shaders + **RenderDoc** per la verifica dei buffer intermedi.
> **Obiettivo**: Costruire da zero e validare visivamente/numericamente una catena di post-processing AAA in spazio lineare HDR (`RGBA16F` / `R11G11B10F`).

---

## Architettura della Pipeline da Implementare

```text
[Scene Pass (Jittered Halton 2,3)]
   ├──► Color_HDR      (RGBA16F, Linear)
   ├──► Velocity_Buf   (RG16F, Screen-space UV delta unjittered)
   └──► Depth_Buf      (D32F, Reverse-Z consigliato)
         │
         ▼
[Pass 1: TAA Resolve]  ──► History_PingPong (RGBA16F)
         │
         ▼
[Pass 2: Auto-Exposure Histogram (2 Compute Shaders)] ──► Exposure_SSBO (float)
         │
         ▼
[Pass 3: Pyramidal Bloom (6 Mips: 13-tap Karis Downsample + 9-tap Tent Upsample)]
         │
         ▼
[Pass 4: Composite + Tone Mapping (Reinhard / ACES / AgX) + sRGB Output]
```

---

## Step 1 — Camera Jittering (Halton 2,3) e Velocity Buffer

1. Sul lato CPU, prima del frame $N$, calcola l'offset Halton 16-sample:
   ```cpp
   glm::vec2 jitterPx(halton((frame % 16) + 1, 2) - 0.5f,
                      halton((frame % 16) + 1, 3) - 0.5f);
   glm::mat4 projJittered = projUnjittered;
   projJittered[2][0] += jitterPx.x * (2.0f / float(width));
   projJittered[2][1] += jitterPx.y * (2.0f / float(height));
   ```
2. Nel **Vertex Shader** della geometria, passa entrambe le posizioni **unjittered** in clip space:
   ```glsl
   out vec4 vCurrClipPos;
   out vec4 vPrevClipPos;
   // ...
   vCurrClipPos = uUnjitteredViewProj * uModel * vec4(aPos, 1.0);
   vPrevClipPos = uPrevUnjitteredViewProj * uPrevModel * vec4(aPos, 1.0);
   gl_Position  = uJitteredViewProj * uModel * vec4(aPos, 1.0);
   ```
3. Nel **Fragment Shader**, scrivi la velocità normalizzata in UV (`RG16F`):
   ```glsl
   vec2 currUV = (vCurrClipPos.xy / vCurrClipPos.w) * 0.5 + 0.5;
   vec2 prevUV = (vPrevClipPos.xy / vPrevClipPos.w) * 0.5 + 0.5;
   outVelocity = currUV - prevUV;
   ```

---

## Step 2 — TAA Resolve con Velocity Dilation e YCoCg Variance Clipping

Crea il fragment/compute shader `taa_resolve.glsl`:

```glsl
#version 460 core
layout(binding = 0) uniform sampler2D uCurrColor;
layout(binding = 1) uniform sampler2D uHistoryColor;
layout(binding = 2) uniform sampler2D uVelocityTex;
layout(binding = 3) uniform sampler2D uDepthTex;

in vec2 vUV;
out vec4 outColor;

vec3 rgbToYCoCg(vec3 c) {
    return vec3(
         0.25 * c.r + 0.50 * c.g + 0.25 * c.b,
         0.50 * c.r              - 0.50 * c.b,
        -0.25 * c.r + 0.50 * c.g - 0.25 * c.b
    );
}

vec3 yCoCgToRgb(vec3 c) {
    float tmp = c.x - c.z;
    return vec3(tmp + c.y, c.x + c.z, tmp - c.y);
}

vec3 tonemapKaris(vec3 c) { return c / (1.0 + max(c.r, max(c.g, c.b))); }
vec3 invTonemapKaris(vec3 c) { return c / max(1e-4, 1.0 - max(c.r, max(c.g, c.b))); }

// Trova la velocity del pixel piu vicino alla camera nell'intorno 3x3 (Velocity Dilation)
vec2 getClosestVelocity(vec2 uv, vec2 texelSize) {
    float bestDepth = 1e9; // Assumendo depth standard [0=near, 1=far]
    vec2 bestOffset = vec2(0.0);
    for (int y = -1; y <= 1; ++y) {
        for (int x = -1; x <= 1; ++x) {
            vec2 off = vec2(x, y) * texelSize;
            float d = texture(uDepthTex, uv + off).r;
            if (d < bestDepth) { bestDepth = d; bestOffset = off; }
        }
    }
    return texture(uVelocityTex, uv + bestOffset).rg;
}

void main() {
    vec2 texelSize = 1.0 / vec2(textureSize(uCurrColor, 0));
    vec2 velocity = getClosestVelocity(vUV, texelSize);
    vec2 prevUV = vUV - velocity;

    vec3 curr = texture(uCurrColor, vUV).rgb;

    // Se fuori schermo, disocclusione totale -> usa solo frame corrente
    if (any(lessThan(prevUV, vec2(0.0))) || any(greaterThan(prevUV, vec2(1.0)))) {
        outColor = vec4(curr, 1.0);
        return;
    }

    // Calcola media e varianza 3x3 in spazio YCoCg (Karis-weighted)
    vec3 m1 = vec3(0.0), m2 = vec3(0.0);
    for (int y = -1; y <= 1; ++y) {
        for (int x = -1; x <= 1; ++x) {
            vec3 s = rgbToYCoCg(tonemapKaris(texture(uCurrColor, vUV + vec2(x, y) * texelSize).rgb));
            m1 += s;
            m2 += s * s;
        }
    }
    vec3 mean = m1 / 9.0;
    vec3 stddev = sqrt(max(vec3(0.0), (m2 / 9.0) - mean * mean));
    const float gamma = 1.15;
    vec3 boxMin = mean - gamma * stddev;
    vec3 boxMax = mean + gamma * stddev;

    // Campiona storia (in produzione sostituire con Catmull-Rom 5-tap!)
    vec3 hist = rgbToYCoCg(tonemapKaris(texture(uHistoryColor, prevUV).rgb));
    hist = clamp(hist, boxMin, boxMax); // Esercizio: sostituire con ray-AABB clip verso mean!

    vec3 currTM = tonemapKaris(curr);
    vec3 histTM = yCoCgToRgb(hist);
    vec3 resolved = invTonemapKaris(mix(histTM, currTM, 0.08));
    outColor = vec4(max(resolved, vec3(0.0)), 1.0);
}
```

---

## Step 3 — Auto-Exposure Histogram in Compute Shader

Implementa il Pass 1 (`histogram_build.comp`) con `local_size_x = 16, local_size_y = 16`:
1. Inizializza `shared uint sHist[256];` a `0` e chiama `barrier()`.
2. Calcola `float lum = dot(hdrColor, vec3(0.2126, 0.7152, 0.0722));`.
3. Se `lum < 1e-4`, assegna `bin = 0`; altrimenti mappa `clamp((log2(lum) - uMinLogLum) / uLogLumRange, 0.0, 1.0)` in `[1, 255]`.
4. Esegui `atomicAdd(sHist[bin], 1);`, poi `barrier()`, poi `atomicAdd(gHistogram[gl_LocalInvocationIndex], sHist[gl_LocalInvocationIndex]);`.
5. Nel Pass 2 (`histogram_average.comp`, `1x1x1`), scarta il 10% di pixel più scuri e il 10% più luminosi, calcola la luminanza media e aggiorna `gExposure` con adattamento esponenziale `1.0 - exp(-dt * tau)`.

---

## Step 4 — Pyramidal Bloom (CoD:AW)

1. Alloca una catena di **6 texture mip** (`W/2`, `W/4`, ..., `W/64`) in `R11G11B10F` con filtro `GL_LINEAR` e `GL_CLAMP_TO_EDGE`.
2. **Downsample Pass**: esegui il filtro a 13 tap (5 blocchi 2x2). Sul **solo passaggio `Mip 0 -> Mip 1`**, abilita il peso di Karis `1.0 / (1.0 + luma(group))` per sopprimere i firefly speculari.
3. **Upsample Pass**: abilita **Additive Blending** (`GL_ONE, GL_ONE`) e risali da `Mip 5` a `Mip 1` con il filtro a tenda `3x3` (`1-2-1 / 2-4-2 / 1-2-1` diviso `16`).
4. **Composite**: `vec3 hdr = mix(taaColor, bloomMip0, 0.04) * exposure;`.

---

## Step 5 — Confronto A/B in Tempo Reale: Reinhard vs ACES Filmic vs AgX

Collega un tasto (`1`, `2`, `3`) per cambiare tone mapper al volo su una scena di test contenente:
- Una sorgente emissiva **blu puro** `(0.0, 0.2, 50.0)`
- Una sorgente emissiva **rossa pura** `(50.0, 0.1, 0.0)` (fuoco / laser)
- Un materiale metallico con `roughness = 0.05` sotto una luce direzionale `intensity = 15.0`.

---

## Checklist di Verifica con RenderDoc

- [ ] **Ispettore Pixel su `Color_HDR`**: conferma che le sorgenti emissive abbiano valori `> 1.0` (es. `20.0–50.0`) e non siano clippate a `1.0`.
- [ ] **Ispettore su `Velocity_Buf`**: muovendo la camera verso destra, verifica che i vettori siano coerenti e non nulli; verifica che uno sfondo statico con camera ferma sia esattamente `(0.0, 0.0)`.
- [ ] **Confronto Firefly Bloom**: disabilita temporaneamente la *Karis Average* su Mip 0→1 e ruota lentamente la camera davanti al metallo lucido: osserva il lampeggio, poi riattivala e verifica la stabilità.
- [ ] **Confronto Hue Skew (ACES vs AgX)**: sulla sorgente blu `(0, 0.2, 50)` e rossa `(50, 0.1, 0)`, verifica come ACES viri verso viola/giallo saturo mentre AgX sfumi pulitamente verso il bianco al centro della sorgente.
