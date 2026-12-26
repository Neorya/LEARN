# 03 — Software Rasterization da Zero (TinyRenderer Deep Dive)

Costruire un **Software Rasterizer** su CPU senza OpenGL né Vulkan è il modo migliore per capire davvero cosa accade dentro il silicio di una GPU. In questo capitolo ripercorriamo l'intera pipeline di rasterizzazione, dal singolo pixel fino al normal mapping prospetticamente corretto.

---

## 1. Architettura della Pipeline di Software Rasterization

```mermaid
flowchart TD
    V["Vertex Buffer\n(pos, normal, uv)"] --> VS["Vertex Shader\nClipPos = MVP * pos"]
    VS --> CLIP["Homogeneous Clipping\n(6 piani del frustum)"]
    CLIP --> PD["Perspective Divide\nNDC = clip.xyz / clip.w\nSalva invW = 1 / clip.w"]
    PD --> VP["Viewport Transform\nNDC -> Screen (x,y,z)"]
    VP --> CULL["Back-Face Culling\nSigned Area 2D"]
    CULL --> RAST["Triangle Rasterizer\nEdge Functions + Top-Left Rule"]
    RAST --> ZT["Z-Buffer Test\nz < zbuffer[x,y]"]
    ZT --> INTERP["Perspective-Correct\nInterpolation (uv, N, pos)"]
    INTERP --> FS["Fragment Shader\nBlinn-Phong / Normal Map"]
    FS --> FB["Framebuffer\n(TGA / PPM)"]
```

---

## 2. Disegno di Linee: Algoritmo di Bresenham

Disegnare una linea tra $(x_0, y_0)$ e $(x_1, y_1)$ con `float` e divisioni per pixel è lento e impreciso. L'**algoritmo di Bresenham** usa **solo aritmetica intera** (addizioni e confronti) tracciando l'errore accumulato rispetto alla retta ideale.

```cpp
void drawLine(Framebuffer& fb, int x0, int y0, int x1, int y1, uint32_t color) {
    bool steep = std::abs(x0 - x1) < std::abs(y0 - y1);
    if (steep) { std::swap(x0, y0); std::swap(x1, y1); }
    if (x0 > x1) { std::swap(x0, x1); std::swap(y0, y1); }

    int dx = x1 - x0;
    int dy = y1 - y0;
    int derror2 = std::abs(dy) * 2;
    int error2 = 0;
    int y = y0;
    int ystep = (y1 > y0) ? 1 : -1;

    for (int x = x0; x <= x1; ++x) {
        if (steep) fb.setPixel(y, x, color);
        else       fb.setPixel(x, y, color);
        error2 += derror2;
        if (error2 > dx) {
            y += ystep;
            error2 -= dx * 2;
        }
    }
}
```

---

## 3. Rasterizzazione di Triangoli: Edge Functions & Coordinate Baricentriche

Le GPU moderne **non** usano più algoritmi *scanline* (che gestiscono male il parallelismo). Usano le **Edge Functions** di Juan Pineda (1988), perfette per valutare intere tile di pixel in parallelo (SIMD / GPU Quads).

### 3.1 Edge Function (Signed Area 2×)
Dati due vertici $A = (x_A, y_A)$, $B = (x_B, y_B)$ e un punto di test $P = (x_P, y_P)$ (il centro del pixel $(i + 0.5, j + 0.5)$):

$$E_{AB}(P) = (P_x - A_x)(B_y - A_y) - (P_y - A_y)(B_x - A_x)$$

Geometricamente $E_{AB}(P)$ è il determinante 2×2 (il prodotto vettoriale 2D) tra $\vec{AB}$ e $\vec{AP}$:
- $E_{AB}(P) > 0$: $P$ è a destra (o a sinistra, a seconda del sistema di coordinate screen $Y$-down vs $Y$-up).
- $E_{AB}(P) = 0$: $P$ giace esattamente sul lato $AB$.

Per un triangolo $(V_0, V_1, V_2)$ con area doppia $A_{2} = E_{V_0 V_1}(V_2)$:
- **Back-Face Culling:** se $A_2 \le 0$ (per winding CCW in coordinate Y-up, o $\ge 0$ in Y-down), il triangolo è rivolto lontano dalla camera o è degenere → **scartato immediatamente**!
- **Coordinate Baricentriche:**
  $$w_0 = \frac{E_{V_1 V_2}(P)}{A_2}, \qquad w_1 = \frac{E_{V_2 V_0}(P)}{A_2}, \qquad w_2 = \frac{E_{V_0 V_1}(P)}{A_2}$$
  con $w_0 + w_1 + w_2 = 1$. Il punto $P$ è interno al triangolo se e solo se $w_0 \ge 0 \land w_1 \ge 0 \land w_2 \ge 0$.

### 3.2 Top-Left Fill Rule (Zero Cracks, Zero Double-Drawing)
Cosa succede se il centro di un pixel cade **esattamente** sul bordo condiviso tra due triangoli adiacenti ($E = 0$)?
- Se lo scartiamo ($E > 0$), compaiono **buchi (cracks)** di 1 pixel nella mesh!
- Se lo accettiamo sempre ($E \ge 0$), il pixel viene disegnato **due volte** (disastroso con alpha blending trasparente!).

La soluzione standard DirectX/Vulkan/OpenGL è la **Top-Left Rule**: un pixel sul bordo ($E = 0$) appartiene al triangolo **solo se** quel lato è un:
- **Top Edge:** perfettamente orizzontale ($e_y = 0$) e orientato nella direzione del top (in screen space Y-down con winding CW, $e_x > 0$).
- **Left Edge:** orientato verso l'alto ($e_y < 0$ in Y-down).

In pratica si aggiunge un bias intero `-1` (in coordinate sub-pixel fixed-point) ai lati che *non* sono top-left, così il test resta un semplice `>= 0` senza branch nel loop interno!

```cpp
// In coordinate screen Y-down, winding CW (V0 -> V1 -> V2):
inline bool isTopLeft(const Vec2& a, const Vec2& b) noexcept {
    Vec2 edge = { b.x - a.x, b.y - a.y };
    bool isTop  = (edge.y == 0.0f && edge.x > 0.0f);
    bool isLeft = (edge.y < 0.0f);
    return isTop || isLeft;
}
```

### 3.3 Ottimizzazione Incrementale
Poiché $E_{AB}(x, y)$ è una funzione **affine** di $x$ e $y$:
$$E_{AB}(x + 1, y) = E_{AB}(x, y) + (B_y - A_y), \qquad E_{AB}(x, y + 1) = E_{AB}(x, y) - (B_x - A_x)$$
Nel loop interno per pixel bastano **3 addizioni** invece di moltiplicazioni!

---

## 4. Z-Buffer e Depth Testing

L'algoritmo del pittore (ordinare i triangoli dal più lontano al più vicino) fallisce con triangoli che si intersecano o formano cicli di sovrapposizione. Lo **Z-Buffer** risolve la visibilità per singolo pixel in $O(1)$ spazio per pixel:
- Si mantiene un array `float zbuffer[width * height]` inizializzato a $+\infty$ (o `1.0f` standard / `0.0f` Reverse-Z).
- Per ogni pixel coperto dal triangolo si interpola la profondità $z_P = w_0 z_0 + w_1 z_1 + w_2 z_2$ (nota: $z_{\text{ndc}}$ è già $1/z_{\text{view}}$ lineare nello spazio schermo, quindi si interpola **linearmente** con le baricentriche 2D!).
- Se $z_P < \text{zbuffer}[x, y]$, aggiorniamo `zbuffer[x, y] = z_P` e invochiamo il Fragment Shader (questo è esattamente l'**Early-Z**).

---

## 5. Perspective-Correct Interpolation (Errore Classico!)

Un errore da principiante è interpolare le coordinate UV o le normali direttamente con le baricentriche 2D dello schermo:
$$\text{uv}_{\text{sbagliata}} = w_0 \text{uv}_0 + w_1 \text{uv}_1 + w_2 \text{uv}_2 \quad (\text{DISTORTA!})$$

Perché? Perché la proiezione prospettica **non preserva i rapporti lineari** (un pavimento a scacchiera appare distorto come nei giochi PS1!). Ciò che varia linearmente nello spazio schermo è il rapporto $\frac{A}{w_{\text{clip}}}$ e $\frac{1}{w_{\text{clip}}}$.

### Formula Esatta della Perspective-Correct Interpolation
Durante il perspective divide salviamo $q_i = \frac{1}{w_{\text{clip}, i}}$ per ciascuno dei tre vertici $i \in \{0, 1, 2\}$. Per ogni pixel con baricentriche 2D $(w_0, w_1, w_2)$:

$$q_P = w_0 q_0 + w_1 q_1 + w_2 q_2 = \frac{1}{w_{\text{clip}, P}}$$

$$A_P = \frac{w_0 (A_0 q_0) + w_1 (A_1 q_1) + w_2 (A_2 q_2)}{q_P}$$

dove $A$ può essere qualsiasi attributo di vertice (`uv`, `worldPos`, `normal`, `color`).

```cpp
// Pre-calcolati una sola volta per vertice: invW[i] = 1.0f / clipPos[i].w
float invW = b0 * v0.invW + b1 * v1.invW + b2 * v2.invW;
float wRecip = 1.0f / invW;

Vec2 uv = (v0.uv * (b0 * v0.invW) +
           v1.uv * (b1 * v1.invW) +
           v2.uv * (b2 * v2.invW)) * wRecip;
```

---

## 6. Clipping in Homogeneous Clip Space

Cosa succede se un vertice di un triangolo è **dietro la camera** ($z_{\text{view}} > 0 \implies w_{\text{clip}} < 0$)?
Se eseguiamo la divisione prospettica $x/w$, le coordinate **si invertono di segno** esplodendo all'infinito e corrompendo tutto il frame!

Per questo il **Clipping** avviene **prima** del perspective divide, in **Homogeneous Clip Space**, contro i 6 piani del frustum:
- $-w \le x \le w$ (Left / Right)
- $-w \le y \le w$ (Bottom / Top)
- $0 \le z \le w$ (Near / Far in Vulkan/DX) oppure $-w \le z \le w$ (OpenGL)

Si applica l'algoritmo di **Sutherland–Hodgman**: per ciascun piano (in particolare il **Near Plane** $z \ge 0$ che è obbligatorio per evitare $w \le 0$), se un lato $AB$ attraversa il piano con distanze con segno $d_A$ e $d_B$, il parametro di intersezione è:
$$t = \frac{d_A}{d_A - d_B}, \qquad V_{\text{new}} = \text{lerp}(V_A, V_B, t)$$
interpolando linearmente sia `clipPos` sia tutti gli attributi di vertice (poiché prima della divisione per $w$ tutto è ancora perfettamente lineare!). Il poligono risultante viene poi ritriangolato a ventaglio (*triangle fan*).

---

## 7. Shading: Flat, Gouraud, Blinn-Phong e Normal Mapping

| Modello | Dove si calcola la luce | Qualità | Costo |
| :--- | :--- | :--- | :--- |
| **Flat** | 1 volta per triangolo | Sfaccettata | Minimo |
| **Gouraud** | Nel Vertex Shader, poi interpolato | Perde gli highlight speculari al centro di triangoli grandi | Basso |
| **Blinn-Phong** | Per pixel (Fragment Shader) con normale interpolata | Highlight fluidi e realistici | Medio |

### Modello Blinn-Phong
Dato il vettore luce $\mathbf{L}$, vista $\mathbf{V}$, normale $\mathbf{N}$ e **halfway vector** $\mathbf{H} = \text{normalize}(\mathbf{L} + \mathbf{V})$:
$$I = k_a I_a + k_d I_l \max(0, \mathbf{N}\cdot\mathbf{L}) + k_s I_l \left(\max(0, \mathbf{N}\cdot\mathbf{H})\right)^{p}$$

### Tangent-Space Normal Mapping (Matrice TBN)
Per simulare micro-dettagli geometrici senza aggiungere triangoli, memorizziamo perturbazioni della normale in una texture RGB nello **Tangent Space** (dove la superficie piatta ha normale $(0, 0, 1)$, cioè blu `RGB(128,128,255)`).
Per trasformare la normale campionata dalla texture in World Space costruiamo la matrice ortonormale $\mathbf{TBN} = [\mathbf{T}\;\mathbf{B}\;\mathbf{N}]$, dove **Tangent** $\mathbf{T}$ e **Bitangent** $\mathbf{B}$ sono allineati alle direzioni $+U$ e $+V$ della texture UV:

$$\begin{pmatrix} T_x & T_y & T_z \\ B_x & B_y & B_z \end{pmatrix} = \frac{1}{\Delta u_1 \Delta v_2 - \Delta u_2 \Delta v_1} \begin{pmatrix} \Delta v_2 & -\Delta v_1 \\ -\Delta u_2 & \Delta u_1 \end{pmatrix} \begin{pmatrix} E_{1x} & E_{1y} & E_{1z} \\ E_{2x} & E_{2y} & E_{2z} \end{pmatrix}$$
con $\mathbf{E}_1 = \mathbf{P}_1 - \mathbf{P}_0$, $\mathbf{E}_2 = \mathbf{P}_2 - \mathbf{P}_0$. Nel Fragment Shader:
```cpp
Vec3 nTan = sampleNormalMap(uv) * 2.0f - Vec3{1.0f, 1.0f, 1.0f};
Vec3 nWorld = normalize(T * nTan.x + B * nTan.y + N * nTan.z);
```
