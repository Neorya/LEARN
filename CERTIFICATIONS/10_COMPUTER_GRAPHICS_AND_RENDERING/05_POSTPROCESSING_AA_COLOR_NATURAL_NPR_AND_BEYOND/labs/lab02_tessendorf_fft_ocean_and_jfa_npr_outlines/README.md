# Lab 02 — Simulazione Oceano Spettrale (Tessendorf FFT in Compute Shader) & Outlines NPR con Jump Flood Algorithm (JFA)

> **Durata stimata**: 4–5 ore
> **Ambiente consigliato**: OpenGL 4.6 / Vulkan 1.3 / WebGPU con Compute Shaders (`RGBA32F` / `RG16F` storage images).
> **Obiettivo**: Implementare due tecniche GPU avanzate di produzione: **(Parte A)** un simulatore oceanico spettrale basato su 2D IFFT in Compute Shader con onde choppy e schiuma Jacobiana, e **(Parte B)** una pipeline NPR con Toon Shading + Outlines nitidi di spessore arbitrario basati su **Jump Flood Algorithm (JFA)**.

---

## Parte A — Oceano Spettrale di Tessendorf in Compute Shader ($N = 256$)

### Architettura dei Buffer GPU
- `texH0` (`RGBA32F`, $256 \times 256$): memorizza $(\text{Re}(\tilde{h}_0(\mathbf{k})),\; \text{Im}(\tilde{h}_0(\mathbf{k})),\; \text{Re}(\tilde{h}_0^*(-\mathbf{k})),\; \text{Im}(\tilde{h}_0^*(-\mathbf{k})))$ generata una sola volta all'avvio.
- `texSpectrumY`, `texSpectrumDx`, `texSpectrumDz` (`RG32F`, $256 \times 256$): spettri evoluti al tempo $t$.
- `texPingPong` (`RG32F`, $256 \times 256$): buffer temporaneo per gli stadi butterfly IFFT.
- `texDisplacement` (`RGBA16F`, $256 \times 256$): mappa finale `(Dx, HeightY, Dz, FoamJacobian)` usata dal Vertex/Fragment shader della griglia oceanica.

### Step A1 — Spettro di Phillips (`ocean_init_h0.comp`)
1. Per ogni coordinata $(x, y) \in [0, N-1]^2$, centra gli indici in $[-N/2, N/2-1]$ e calcola il vettore d'onda $\mathbf{k} = \frac{2\pi}{L}(n, m)$.
2. Calcola lo spettro di Phillips con soppressione delle onde microscopiche $l = 0.001 L$:
   $$P_h(\mathbf{k}) = A \frac{\exp(-1/(k L_w)^2)}{k^4} |\hat{\mathbf{k}}\cdot\hat{\mathbf{w}}|^2 \exp(-k^2 l^2)$$
3. Genera una coppia gaussiana $(\xi_r, \xi_i)$ con **Box-Muller transform** a partire da un hash deterministico (es. PCG) e scrivi $\tilde{h}_0(\mathbf{k})$ e $\tilde{h}_0^*(-\mathbf{k})$ in `texH0`.

### Step A2 — Evoluzione Temporale (`ocean_time_evolve.comp`)
```glsl
#version 460 core
layout(local_size_x = 16, local_size_y = 16) in;

layout(rgba32f, binding = 0) readonly  uniform image2D uH0;
layout(rg32f,   binding = 1) writeonly uniform image2D uSpecY;
layout(rg32f,   binding = 2) writeonly uniform image2D uSpecDx;
layout(rg32f,   binding = 3) writeonly uniform image2D uSpecDz;

uniform float uTime;
uniform float uPatchSize; // es. L = 200.0 metri
uniform int   uN;         // 256

vec2 cmul(vec2 a, vec2 b) { return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }

void main() {
    ivec2 id = ivec2(gl_GlobalInvocationID.xy);
    vec2 nm = vec2(id) - float(uN) * 0.5;
    vec2 k = (2.0 * 3.14159265 / uPatchSize) * nm;
    float kLen = max(length(k), 1e-5);
    float omega = sqrt(9.81 * kLen);

    vec4 h0 = imageLoad(uH0, id);
    float c = cos(omega * uTime), s = sin(omega * uTime);
    vec2 expPos = vec2(c, s);
    vec2 expNeg = vec2(c, -s);

    // h(k, t) = h0(k)*e^(i*w*t) + conj(h0(-k))*e^(-i*w*t)
    vec2 hkt = cmul(h0.xy, expPos) + cmul(h0.zw, expNeg);

    // Spostamento choppy: D(k,t) = -i * (k / |k|) * h(k,t)
    // Moltiplicare per -i trasforma (a, b) -> (b, -a)
    vec2 minusIH = vec2(hkt.y, -hkt.x);
    vec2 dx = minusIH * (k.x / kLen);
    vec2 dz = minusIH * (k.y / kLen);

    imageStore(uSpecY,  id, vec4(hkt, 0.0, 1.0));
    imageStore(uSpecDx, id, vec4(dx,  0.0, 1.0));
    imageStore(uSpecDz, id, vec4(dz,  0.0, 1.0));
}
```

### Step A3 — 2D IFFT in Shared Memory (1 Dispatch Orizzontale + 1 Verticale)
Per $N = 256$, lancia `glDispatchCompute(1, 256, 1)` con `local_size_x = 256`:
1. Carica l'intera riga in `shared vec2 sRow[256]` (con bit-reversal iniziale o schema Stockham senza bit-reversal).
2. Esegui un ciclo `for (int stage = 0; stage < 8; ++stage)` di operazioni *butterfly* con `barrier()` a ogni stadio.
3. Ripeti per le colonne (trasponendo o con dispatch `(256, 1, 1)`).
4. Applica il fattore di segno `((id.x + id.y) & 1) ? -1.0 : 1.0` (per compensare le frequenze centrate) e normalizza per $1/N^2$.

### Step A4 — Displacement, Normali e Schiuma Jacobiana (`ocean_assemble.comp`)
Calcola le derivate centrali finite di `Dx, HeightY, Dz` tra i texel adiacenti (con wrapping modulare `% uN`):
- Costruisci i vettori tangenti $\mathbf{T}_x = (1 + \lambda \partial_x D_x,\; \partial_x H,\; \lambda \partial_x D_z)$ e $\mathbf{T}_z = (\lambda \partial_z D_x,\; \partial_z H,\; 1 + \lambda \partial_z D_z)$.
- La normale è $\mathbf{N} = \text{normalize}(\mathbf{T}_z \times \mathbf{T}_x)$.
- Il determinante Jacobiano è $J = (1 + \lambda \partial_x D_x)(1 + \lambda \partial_z D_z) - \lambda^2 (\partial_z D_x)(\partial_x D_z)$.
- Accumula la schiuma: `foam = clamp(max(prevFoam * exp(-dt * 1.2), 1.0 - smoothstep(0.0, 0.45, J)), 0.0, 1.0);`.

---

## Parte B — Outlines NPR di Spessore Arbitrario con Jump Flood Algorithm (JFA)

### Step B1 — Silhouette Mask + Seed Init (`jfa_init.frag`)
Renderizza gli oggetti selezionati o i personaggi in una maschera binaria (`R8`). Nel pass di inizializzazione (`RG16F`):
```glsl
// Se il pixel appartiene alla silhouette, memorizza le proprie coordinate pixel; altrimenti (-1, -1)
void main() {
    float mask = texelFetch(uMaskTex, ivec2(gl_FragCoord.xy), 0).r;
    outSeed = (mask > 0.5) ? gl_FragCoord.xy : vec2(-1.0);
}
```

### Step B2 — Ping-Pong Jump Flood Pass (`jfa_step.frag`)
Esegui il pass con `uStepSize = 16, 8, 4, 2, 1` (per outline fino a 32 px di spessore, soli **5 passaggi**!):
```glsl
#version 460 core
layout(binding = 0) uniform sampler2D uSeedTex;
uniform int uStepSize;
out vec2 outBestSeed;

void main() {
    vec2 p = gl_FragCoord.xy;
    ivec2 texSize = textureSize(uSeedTex, 0);
    float bestDistSq = 1e20;
    vec2 bestSeed = vec2(-1.0);

    for (int y = -1; y <= 1; ++y) {
        for (int x = -1; x <= 1; ++x) {
            ivec2 sampleCoord = clamp(ivec2(p) + ivec2(x, y) * uStepSize, ivec2(0), texSize - 1);
            vec2 seed = texelFetch(uSeedTex, sampleCoord, 0).rg;
            if (seed.x >= 0.0) {
                vec2 d = p - seed;
                float distSq = dot(d, d);
                if (distSq < bestDistSq) {
                    bestDistSq = distSq;
                    bestSeed = seed;
                }
            }
        }
    }
    outBestSeed = bestSeed;
}
```

### Step B3 — Outline Composite + Toon Shading (`npr_composite.frag`)
1. Calcola `float dist = (seed.x >= 0.0) ? distance(gl_FragCoord.xy, seed) : 1e6;`.
2. Applica un outline esterno perfettamente arrotondato e anti-aliased di spessore `uOutlineWidth` (es. `6.0` px):
   ```glsl
   float outlineAlpha = (1.0 - mask) * smoothstep(uOutlineWidth + 1.0, uOutlineWidth - 1.0, dist);
   vec3 finalRGB = mix(sceneColor, uOutlineColor, outlineAlpha);
   ```
3. Combina con uno shader **Toon** che usa `smoothstep(0.0, fwidth(NdotL), NdotL - 0.15)` per bande di luce perfettamente prive di scalettature.

---

## Obiettivi di Profiling & Verifica

- [ ] **Oceano FFT**: misura con GPU timestamp queries il tempo totale dei Compute Shader per $N = 256$ (target: **< 0.5 ms** su GPU desktop moderna). Verifica che aumentando $\lambda$ (choppiness) da `0.0` a `1.4` le creste diventino appuntite e la schiuma compaia esattamente sulle creste frangenti (`J < 0.2`).
- [ ] **JFA Outlines**: verifica che aumentando `uOutlineWidth` da `2 px` a `24 px` gli angoli rimangano perfettamente circolari e continui (nessun distacco sugli spigoli vivi a differenza dell'Inverted Hull!).
