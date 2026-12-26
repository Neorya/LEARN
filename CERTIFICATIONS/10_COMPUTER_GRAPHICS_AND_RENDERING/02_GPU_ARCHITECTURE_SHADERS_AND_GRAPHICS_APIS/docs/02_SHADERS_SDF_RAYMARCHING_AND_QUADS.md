# 02 — Shaders (GLSL/HLSL/WGSL), SDF, Raymarching, Derivate & Quad Overdraw

---

## 1. Ecosistema dei Linguaggi Shader e Bytecode Intermedi

Nessun engine AAA spedisce codice sorgente shader in chiaro agli utenti finali: gli shader vengono precompilati in **IR (Intermediate Representation)** binarie verificate.

| Linguaggio | API Native | Bytecode / IR | Note Architetturali |
| :--- | :--- | :--- | :--- |
| **GLSL** | OpenGL, Vulkan | **SPIR-V** (via `glslangValidator` / `shaderc`) | Sintassi C-like, `vec3`, `mat4`, `layout(binding=...)` |
| **HLSL** | DirectX 11/12, Vulkan (via DXC) | **DXIL** (DX12), DXBC (DX11), **SPIR-V** | Standard AAA multipiattaforma grazie a **DXC** (LLVM-based) |
| **WGSL** | **WebGPU** | Compilato dal browser in DXIL/SPIR-V/MSL | Sintassi Rust-like, memory-safe, zero UB |
| **MSL** | Apple Metal | Metal AIR (LLVM IR) | C++14-based, puntatori espliciti `device`/`threadgroup` |

*(Slang di NVIDIA sta emergendo come successore moderno di HLSL con generics, moduli e differenziazione automatica.)*

---

## 2. Signed Distance Fields (SDF) 2D & 3D

Una **Signed Distance Function** $f(\mathbf{p}) : \mathbb{R}^3 \to \mathbb{R}$ restituisce la **distanza euclidea minima** dal punto $\mathbf{p}$ alla superficie di un oggetto, con segno:
- $f(\mathbf{p}) > 0$: punto all'**esterno**
- $f(\mathbf{p}) = 0$: esattamente sulla **superficie**
- $f(\mathbf{p}) < 0$: punto all'**interno**

### Primitive Esatte Fondamentali (Inigo Quilez)
```glsl
// Sfera centrata in origine di raggio r
float sdSphere(vec3 p, float r) {
    return length(p) - r;
}

// Box di semi-dimensioni b
float sdBox(vec3 p, vec3 b) {
    vec3 q = abs(p) - b;
    return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0);
}

// Toro di raggio maggiore t.x e raggio tubo t.y
float sdTorus(vec3 p, vec2 t) {
    vec2 q = vec2(length(p.xz) - t.x, p.y);
    return length(q) - t.y;
}
```

### Operatori CSG Booleani, Smooth Blending & Domain Repetition
La vera magia delle SDF è combinare forme complesse con una sola riga di matematica:
- **Unione:** `min(d1, d2)`
- **Intersezione:** `max(d1, d2)`
- **Sottrazione (`d1 - d2`):** `max(d1, -d2)`
- **Smooth Minimum (`smin`, fusione organica polinomiale):**
  ```glsl
  float smin(float a, float b, float k) {
      float h = max(k - abs(a - b), 0.0) / k;
      return min(a, b) - h * h * k * 0.25;
  }
  ```
- **Domain Repetition (infiniti oggetti in $O(1)$!):**
  ```glsl
  vec3 q = p - period * round(p / period); // ripete la scena all'infinito!
  ```

---

## 3. Sphere Tracing (Raymarching)

Per renderizzare una scena SDF senza triangoli si usa lo **Sphere Tracing** (John C. Hart, 1996): poiché $f(\mathbf{p})$ garantisce che non esiste alcuna superficie all'interno della sfera di raggio $d = f(\mathbf{p})$, possiamo avanzare lungo il raggio esattamente di $d$ in completa sicurezza!

```mermaid
flowchart LR
    O["Origine O"] -->|"Passo d0 = sdf(p0)"| P1["p1"]
    P1 -->|"Passo d1 = sdf(p1)"| P2["p2"]
    P2 -->|"Passo d2 < 0.001"| HIT["HIT Superficie!"]
```

```glsl
float raymarch(vec3 ro, vec3 rd) {
    float t = 0.0;
    for (int i = 0; i < 128; ++i) {
        vec3 p = ro + rd * t;
        float d = mapScene(p);
        if (d < 0.001) return t;   // Colpito!
        t += d;
        if (t > 100.0) break;      // Miss (sfondo)
    }
    return -1.0;
}

// Calcolo della normale tramite gradiente al tetraedro (solo 4 valutazioni SDF!)
vec3 calcNormal(vec3 p) {
    const float h = 0.0005;
    const vec2 k = vec2(1.0, -1.0);
    return normalize(
        k.xyy * mapScene(p + k.xyy * h) +
        k.yyx * mapScene(p + k.yyx * h) +
        k.yxy * mapScene(p + k.yxy * h) +
        k.xxx * mapScene(p + k.xxx * h)
    );
}

// Soft Shadows gratuite con SDF (penombra realistica in un solo raggio!)
float calcSoftShadow(vec3 ro, vec3 rd, float tmin, float tmax, float k) {
    float res = 1.0;
    float t = tmin;
    for (int i = 0; i < 48 && t < tmax; ++i) {
        float h = mapScene(ro + rd * t);
        if (h < 0.001) return 0.0;
        res = min(res, k * h / t);
        t += clamp(h, 0.01, 0.25);
    }
    return clamp(res, 0.0, 1.0);
}
```

> **Uso reale nei motori AAA:** le SDF non servono solo su Shadertoy! **Unreal Engine 5 (Lumen & Distance Field Shadows)** usa Global e Mesh SDF 3D in texture volume per calcolare ombre morbide, ambient occlusion e raymarching della Global Illumination in tempo reale!

---

## 4. Derivate Schermo (`dFdx`/`dFdy`), 2×2 Quads e Quad Overdraw

Questa è una delle domande **più frequenti ai colloqui Senior Graphics Programmer**.

### 4.1 Come Funzionano `dFdx` e `dFdy` nell'Hardware GPU?
Le GPU **non rasterizzano mai singoli pixel isolati**: il rasterizer genera sempre blocchi atomici di **2×2 pixel chiamati Quads**. I 4 pixel di un Quad risiedono in 4 lane adiacenti dello stesso Warp/Wavefront.
Quando uno shader chiama `dFdx(v)` (o `ddx(v)` in HLSL) — oppure implicitamente quando fa un `texture(tex, uv)` per scegliere il **Mipmap Level (LoD)**! — l'hardware calcola la differenza finita tra lane adiacenti del Quad usando istruzioni shuffle intra-warp:

$$\text{dFdx}(v) = v_{(x+1, y)} - v_{(x, y)}, \qquad \text{dFdy}(v) = v_{(x, y+1)} - v_{(x, y)}$$

$$\text{fwidth}(v) = |\text{dFdx}(v)| + |\text{dFdy}(v)|$$

### 4.2 Trappola 1 — Derivate dentro Branch Non-Uniformi (Undefined Behavior!)
Se scrivi:
```glsl
if (somePerPixelCondition) {
    color = texture(myTex, uv); // PERICOLO! texture() usa dFdx/dFdy impliciti!
}
```
Se un pixel del Quad 2×2 entra nell'`if` e il suo vicino **no**, la lane inattiva non aggiorna `uv` e la derivata `dFdx(uv)` leggerà spazzatura producendo **artefatti a blocchi 2×2 (mipmaps corrotti)**!
**Soluzione:** calcolare le derivate *fuori* dal branch e usare `textureGrad(myTex, uv, ddx, ddy)` o `textureLod(myTex, uv, 0.0)`.

### 4.3 Trappola 2 — Helper Lanes e Quad Overdraw
Cosa accade sul bordo di un triangolo che copre solo **1 pixel** di un Quad 2×2?
La GPU lancia comunque il Fragment Shader su **tutti e 4 i pixel** del Quad! Gli altri 3 pixel sono **Helper Lanes** (eseguono lo shader solo per fornire valori validi a `dFdx`/`dFdy`, poi i loro risultati vengono scartati prima del ROP).

```mermaid
flowchart TB
    subgraph BigTri["Triangolo Grande (1000 px)"]
        B1["Interno: 4/4 pixel attivi\nEfficienza ~95%"]
    end
    subgraph MicroTri["Micro-Triangolo (1 px)"]
        M1["1 pixel attivo + 3 Helper Lanes\nEfficienza = 25% (75% SPRECATO!)"]
    end
```

**Conseguenza devastante (Quad Overdraw):** se renderizzi una mesh ad altissima densità lontana dalla camera senza **LOD** (triangoli grandi 1–2 pixel), fino al **75% della potenza ALU della GPU viene sprecato in Helper Lanes**! Inoltre, se 4 micro-triangoli cadono nello stesso Quad 2×2, quel Quad viene eseguito **4 volte** (overdraw 4×).
Ecco perché Unreal Engine 5 **Nanite** usa un *Software Compute Rasterizer* per i micro-triangoli (evitando i Quad 2×2 hardware!) e lascia alla pipeline hardware solo i triangoli grandi!
