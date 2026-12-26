# Modulo 03 — Pipeline Grafica GPU, Shaders (GLSL/HLSL), PBR & Shadow Mapping

Le GPU moderne sono processori massivamente paralleli progettati per massimizzare il **throughput** (a scapito della latenza del singolo thread). Comprendere il funzionamento dell'hardware GPU e delle API grafiche di basso livello è essenziale per evitare colli di bottiglia.

---

## 1. Architettura Hardware GPU e Pipeline Grafica

A differenza della CPU (pochi core veloci con cache enormi e branch prediction sofisticata), una GPU esegue migliaia di thread leggeri raggruppati in unità **SIMT (Single Instruction, Multiple Threads)**:
- **NVIDIA**: **Warp** (32 thread).
- **AMD**: **Wavefront** (32 o 64 thread).

> **Branch Divergence**: Se un `if/else` in un Fragment Shader fa prendere rami diversi a thread dello stesso Warp, la GPU deve **eseguire entrambi i rami serialmente** mascherando i thread inattivi.

### 1.1 Stadi della Pipeline Rasterization

```mermaid
flowchart LR
    IA["Input Assembler\n(VBO / IBO)"] --> VS["Vertex Shader\n(MVP Transform)"]
    VS --> TS["Tessellation / Geometry\n(Opzionale)"]
    TS --> RAST["Clipping & Rasterizer\n(Triangoli -> Frammenti 2x2)"]
    RAST --> FS["Fragment / Pixel Shader\n(PBR, Texture, Shadow)"]
    FS --> OM["Output Merger (ROP)\n(Depth/Stencil Test, Blending)"]
```

- **Quad 2x2 e Derivate (`dFdx`/`dFdy`)**: Il rasterizer genera sempre frammenti in blocchi $2\times 2$ (*quad*) per poter calcolare le derivate parziali delle coordinate UV necessarie alla selezione del **Mipmap**. Triangoli piccolissimi (sub-pixel) causano enorme **Quad Overdraw** (fino al 75% dei thread sprecati come *helper lanes*).
- **Early-Z / Hierarchical-Z (Hi-Z)**: La GPU scarta i frammenti occlusi *prima* di eseguire il Fragment Shader. Attenzione: usare `discard` nello shader o modificare `gl_FragDepth` disabilita Early-Z!

---

## 2. OpenGL vs Vulkan vs DirectX 12

| Caratteristica | OpenGL 4.6 | Vulkan 1.3 | DirectX 12 |
|---|---|---|---|
| **Astrazione** | Alto livello (Macchina a stati globale) | Basso livello (Esplicito) | Basso livello (Esplicito) |
| **Driver Overhead** | Alto (validazione, sincronizzazione e gestione memoria implicite) | Minimale (controllo totale all'app) | Minimale |
| **Multi-threading** | Scarso (1 contesto per thread) | **Nativo** (Command Buffers registrati in parallelo) | **Nativo** (Command Lists parallele) |
| **Pipeline State** | Mutabile a runtime (rischio **Shader Stutter**) | Immutabile (**PSO** pre-compilato) | Immutabile (**PSO** pre-compilato) |
| **Sincronizzazione** | Automatica nel driver | Esplicita (Barriers, Semaphores, Fences) | Esplicita (Resource Barriers, Fences) |
| **Shader IR** | GLSL compilato dal driver | **SPIR-V** (binario portabile) | **DXIL** (LLVM-based) |
| **Piattaforme** | Windows, Linux, (macOS deprecato) | Windows, Linux, Android, (macOS via MoltenVK) | Windows, Xbox |

> **Render Graph (Frame Graph)**: Nei motori Vulkan/DX12 moderni (es. Unreal RDG, Frostbite), gestire manualmente centinaia di `VkImageMemoryBarrier` è soggetto a errori. Un **Render Graph** dichiara i passaggi (Shadow Pass, G-Buffer, Lighting, Post-Process) e le loro dipendenze read/write, compilando automaticamente **barriere ottimali**, **memory aliasing** delle render target transitorie e **async compute**.

---

## 3. Physically Based Rendering (PBR) — Workflow Metallic-Roughness

Il PBR sostituisce i modelli empirici (Phong/Blinn-Phong) con un modello basato sulla fisica reale:
1. **Conservazione dell'energia**: la luce riflessa non può mai superare la luce incidente ($k_d + k_s \le 1$).
2. **Microfacet Theory**: ogni superficie è composta da micro-specchi orientati statisticamente secondo la **Roughness** ($\alpha = \text{roughness}^2$).
3. **Effetto Fresnel**: a angoli radenti ($\theta \to 90^\circ$), **tutti** i materiali diventano riflettenti quasi al 100%.

### 3.1 L'Equazione di Rendering (Kajiya, 1986)

$$L_o(\mathbf{p}, \omega_o) = \int_{\Omega} f_r(\mathbf{p}, \omega_i, \omega_o) \, L_i(\mathbf{p}, \omega_i) \, (\mathbf{n} \cdot \omega_i) \, d\omega_i$$

### 3.2 BRDF di Cook-Torrance (Metallic-Roughness)

La funzione di riflettanza bidirezionale $f_r$ si divide in componente diffusa (Lambert) e speculare (Cook-Torrance):

$$f_r = k_d \frac{\mathbf{c}_{\text{albedo}}}{\pi} + \frac{D(\mathbf{h}) \, F(\omega_o, \mathbf{h}) \, G(\mathbf{n}, \omega_i, \omega_o)}{4 (\mathbf{n} \cdot \omega_o)(\mathbf{n} \cdot \omega_i)}$$

dove $\mathbf{h} = \text{normalize}(\omega_i + \omega_o)$ è l'**halfway vector**:

1. **Normal Distribution Function $D$ (Trowbridge-Reitz GGX)**: stima quante micro-faccette sono allineate con $\mathbf{h}$:
   $$D_{\text{GGX}}(\mathbf{n}, \mathbf{h}, \alpha) = \frac{\alpha^2}{\pi \big((\mathbf{n} \cdot \mathbf{h})^2 (\alpha^2 - 1) + 1\big)^2}$$
2. **Fresnel $F$ (Approssimazione di Schlick)**:
   $$F(\omega_o, \mathbf{h}, \mathbf{F}_0) = \mathbf{F}_0 + (1 - \mathbf{F}_0)\big(1 - (\omega_o \cdot \mathbf{h})\big)^5$$
   Per i dielettrici (plastica, legno, pietra) $\mathbf{F}_0 \approx (0.04, 0.04, 0.04)$; per i metalli $\mathbf{F}_0 = \mathbf{c}_{\text{albedo}}$ e la componente diffusa è nulla:
   $$\mathbf{F}_0 = \text{mix}(0.04, \mathbf{c}_{\text{albedo}}, \text{metallic}), \qquad k_d = (1 - F)(1 - \text{metallic})$$
3. **Geometry Attenuation $G$ (Smith Schlick-GGX)**: modella l'auto-ombreggiamento (*masking/shadowing*) delle micro-faccette:
   $$G(\mathbf{n}, \omega_i, \omega_o, k) = G_1(\mathbf{n}, \omega_i, k) \cdot G_1(\mathbf{n}, \omega_o, k), \qquad G_1(\mathbf{n}, \mathbf{v}, k) = \frac{\mathbf{n} \cdot \mathbf{v}}{(\mathbf{n} \cdot \mathbf{v})(1 - k) + k}$$
   con $k_{\text{direct}} = \frac{(\text{roughness} + 1)^2}{8}$.

#### Fragment Shader GLSL 4.60 (Core Cook-Torrance PBR)

```glsl
#version 460 core
const float PI = 3.14159265359;

float DistributionGGX(vec3 N, vec3 H, float roughness) {
    float a  = roughness * roughness;
    float a2 = a * a;
    float NdotH  = max(dot(N, H), 0.0);
    float NdotH2 = NdotH * NdotH;
    float denom  = (NdotH2 * (a2 - 1.0) + 1.0);
    return a2 / (PI * denom * denom + 1e-6);
}

float GeometrySchlickGGX(float NdotV, float roughness) {
    float r = (roughness + 1.0);
    float k = (r * r) / 8.0;
    return NdotV / (NdotV * (1.0 - k) + k);
}

float GeometrySmith(vec3 N, vec3 V, vec3 L, float roughness) {
    return GeometrySchlickGGX(max(dot(N, V), 0.0), roughness) *
           GeometrySchlickGGX(max(dot(N, L), 0.0), roughness);
}

vec3 FresnelSchlick(float cosTheta, vec3 F0) {
    return F0 + (1.0 - F0) * pow(clamp(1.0 - cosTheta, 0.0, 1.0), 5.0);
}

vec3 evaluatePBR(vec3 N, vec3 V, vec3 L, vec3 radiance,
                 vec3 albedo, float metallic, float roughness) {
    vec3 H = normalize(V + L);
    vec3 F0 = mix(vec3(0.04), albedo, metallic);

    float D = DistributionGGX(N, H, roughness);
    float G = GeometrySmith(N, V, L, roughness);
    vec3  F = FresnelSchlick(max(dot(H, V), 0.0), F0);

    vec3 numerator = D * G * F;
    float denom = 4.0 * max(dot(N, V), 0.0) * max(dot(N, L), 0.0) + 1e-5;
    vec3 specular = numerator / denom;

    vec3 kD = (vec3(1.0) - F) * (1.0 - metallic);
    float NdotL = max(dot(N, L), 0.0);
    return (kD * albedo / PI + specular) * radiance * NdotL;
}
```

> **Gamma Correction & HDR Tone Mapping**: Tutti i calcoli PBR devono avvenire in **spazio lineare** (convertendo le texture Albedo da sRGB a Linear, solitamente via formato hardware `VK_FORMAT_R8G8B8A8_SRGB`). Alla fine del rendering in buffer HDR (`RGBA16F`), si applica un **Tone Mapper** (es. ACES Filmic) e infine l'encoding sRGB ($\gamma \approx 2.2$).

---

## 4. Shadow Mapping & Cascaded Shadow Maps (CSM)

Lo **Shadow Mapping** è una tecnica a due passaggi:
1. **Shadow Pass**: Si renderizza la scena dal punto di vista della luce scrivendo solo il **Depth Buffer** (*Shadow Map*).
2. **Lighting Pass**: Si trasforma ogni frammento nello spazio della luce (`lightSpacePos = LightVP * worldPos`) e si confronta la profondità corrente `currentDepth` con `closestDepth` campionata dalla Shadow Map.

### 4.1 Artefatti Classici e Soluzioni

| Artefatto | Causa | Soluzione |
|---|---|---|
| **Shadow Acne** (striature nere sulle superfici illuminate) | Risoluzione finita della Shadow Map + precisione Z | **Slope-Scaled Depth Bias**: `bias = max(0.005 * (1.0 - dot(N, L)), 0.0005)` e/o **Normal Offset Bias** |
| **Peter-Panning** (ombre staccate dagli oggetti) | Bias eccessivo | Ridurre il bias + usare **Front-Face Culling** durante lo Shadow Pass per mesh chiuse |
| **Aliasing / Bordi seghettati** | Bassa densità di texel della Shadow Map | **PCF (Percentage-Closer Filtering)** $3\times 3$ / Poisson Disk + **PCSS** (ombre morbide in base alla distanza) |
| **Perspective Aliasing su mondi aperti** | Una sola shadow map copre 500 m | **Cascaded Shadow Maps (CSM)**: suddivide il frustum della camera in 3–4 cascate (es. 0–15 m, 15–50 m, 50–150 m, 150–500 m), ciascuna con una propria shadow map ortografica aderente (*Texel Snapping* per evitare shimmering durante il movimento) |

---

## 5. Forward vs Deferred vs Forward+ (Tiled/Clustered)

| Architettura | Pro | Contro |
|---|---|---|
| **Forward Rendering** | MSAA nativo, trasparenze semplici, bassa banda memoria | Costo $O(\text{Oggetti} \times \text{Luci})$ |
| **Deferred Rendering** | Costo luci disaccoppiato dalla geometria $O(\text{Pixel} \times \text{Luci})$ | G-Buffer pesante in banda, niente MSAA hardware, trasparenze richiedono pass Forward separato |
| **Clustered Forward+** | Supporta migliaia di luci, MSAA, materiali eterogenei e trasparenze | Richiede Compute Shader per il culling 3D delle luci nei frustum cluster |
