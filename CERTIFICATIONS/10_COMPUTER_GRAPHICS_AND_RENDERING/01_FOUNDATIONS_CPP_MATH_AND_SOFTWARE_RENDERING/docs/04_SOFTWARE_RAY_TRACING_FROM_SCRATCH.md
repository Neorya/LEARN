# 04 — Software Ray Tracing da Zero: Intersezioni, Materiali e BVH

Mentre la rasterizzazione proietta i triangoli sullo schermo per trovare quali pixel coprono, il **Ray Tracing** inverte il problema: lancia raggi dalla camera attraverso ciascun pixel per scoprire quale superficie colpiscono per prima, simulando naturalmente riflessioni, rifrazioni, ombre morbide e illuminazione globale.

---

## 1. Equazione del Raggio e Camera Thin-Lens

Un raggio è una semiretta parametrica definita da origine $\mathbf{O}$ e direzione $\mathbf{D}$ (preferibilmente unitaria) per $t \in [t_{\min}, t_{\max}]$:

$$\mathbf{P}(t) = \mathbf{O} + t\mathbf{D}$$

- **Anti-Shadow Acne:** dopo un rimbalzo su una superficie, non si parte mai da $t_{\min} = 0$, altrimenti errori di arrotondamento floating-point fanno re-intersecare il raggio con la **stessa** superficie! Si usa un offset $t_{\min} = 10^{-4}$ oppure (più robusto a qualsiasi scala) si sposta $\mathbf{O}$ lungo la normale con `offsetRayOrigin` (Wächter & Binder, *Ray Tracing Gems*).
- **Depth of Field (Thin-Lens Model):** invece di far partire tutti i raggi da un singolo punto *pinhole*, campioniamo un punto casuale su un disco di raggio $r_{\text{lens}} = \text{aperture}/2$ centrato sulla camera e puntiamo il raggio verso il punto sul piano di messa a fuoco (*focus plane*) a distanza $f_{\text{dist}}$.

---

## 2. Intersezioni Analitiche Fondamentali

### 2.1 Raggio – Sfera
Sfera di centro $\mathbf{C}$ e raggio $R$: $\|\mathbf{P}(t) - \mathbf{C}\|^2 = R^2$. Posto $\mathbf{L} = \mathbf{O} - \mathbf{C}$:

$$(\mathbf{D}\cdot\mathbf{D})t^2 + 2(\mathbf{L}\cdot\mathbf{D})t + (\mathbf{L}\cdot\mathbf{L} - R^2) = 0$$

Con $a = \mathbf{D}\cdot\mathbf{D}$, $h = -\mathbf{L}\cdot\mathbf{D}$ (forma ridotta che elimina il fattore 2) e $c = \mathbf{L}\cdot\mathbf{L} - R^2$, il discriminante è $\Delta = h^2 - ac$:
- Se $\Delta < 0$: nessuna intersezione.
- Altrimenti $t = \frac{h \pm \sqrt{\Delta}}{a}$: prendiamo la radice più piccola in $[t_{\min}, t_{\max}]$.
- La normale uscente è $\mathbf{N} = (\mathbf{P}(t) - \mathbf{C}) / R$.

### 2.2 Raggio – Triangolo: Algoritmo di Möller–Trumbore (1997)
L'algoritmo più usato nell'industria: calcola intersezione e **coordinate baricentriche $(u, v)$** direttamente senza precalcolare il piano del triangolo!

Dato il triangolo $(V_0, V_1, V_2)$ con lati $\mathbf{E}_1 = V_1 - V_0$ e $\mathbf{E}_2 = V_2 - V_0$, imponiamo:
$$\mathbf{O} + t\mathbf{D} = (1 - u - v)V_0 + u V_1 + v V_2 \implies \begin{pmatrix} -\mathbf{D} & \mathbf{E}_1 & \mathbf{E}_2 \end{pmatrix} \begin{pmatrix} t \\ u \\ v \end{pmatrix} = \mathbf{O} - V_0$$

Risolvendo con la **regola di Cramer** e il prodotto misto $\det(\mathbf{a}, \mathbf{b}, \mathbf{c}) = (\mathbf{a} \times \mathbf{b}) \cdot \mathbf{c}$:

```cpp
struct HitInfo { float t, u, v; };

inline bool intersectTriangleMT(
    const Vec3& orig, const Vec3& dir,
    const Vec3& v0, const Vec3& v1, const Vec3& v2,
    float tMin, float tMax, HitInfo& out) noexcept
{
    constexpr float EPS = 1e-7f;
    const Vec3 e1 = v1 - v0;
    const Vec3 e2 = v2 - v0;
    const Vec3 pvec = cross(dir, e2);
    const float det = dot(e1, pvec);

    // Se back-face culling attivo: if (det < EPS) return false;
    if (std::fabs(det) < EPS) return false; // Raggio parallelo al triangolo

    const float invDet = 1.0f / det;
    const Vec3 tvec = orig - v0;
    const float u = dot(tvec, pvec) * invDet;
    if (u < 0.0f || u > 1.0f) return false;

    const Vec3 qvec = cross(tvec, e1);
    const float v = dot(dir, qvec) * invDet;
    if (v < 0.0f || u + v > 1.0f) return false;

    const float t = dot(e2, qvec) * invDet;
    if (t < tMin || t > tMax) return false;

    out = { t, u, v };
    return true;
}
```

### 2.3 Raggio – AABB: Metodo Slab di Kay–Kajiya (Branchless)
Un **AABB** (*Axis-Aligned Bounding Box*) è l'intersezione di 3 coppie di piani paralleli (*slabs*) lungo $X, Y, Z$. Precalcolando `invDir = 1.0f / ray.dir` una sola volta per raggio:

```cpp
struct AABB { Vec3 bmin, bmax; };

inline bool intersectAABB(const Vec3& orig, const Vec3& invDir,
                          const AABB& box, float tMin, float tMax) noexcept {
    for (int axis = 0; axis < 3; ++axis) {
        float t0 = (box.bmin[axis] - orig[axis]) * invDir[axis];
        float t1 = (box.bmax[axis] - orig[axis]) * invDir[axis];
        if (t0 > t1) std::swap(t0, t1);
        tMin = std::max(tMin, t0);
        tMax = std::min(tMax, t1);
        if (tMax < tMin) return false;
    }
    return true;
}
```

---

## 3. Materiali Fisici: Lambertian, Metal e Dielectric

### 3.1 Lambertian (Diffuso Opaco)
Una superficie idealmente diffusa riflette la luce con probabilità proporzionale a $\cos\theta$ rispetto alla normale $\mathbf{N}$. Un metodo geometrico elegante (senza trigonometria!) consiste nel generare un vettore unitario casuale sulla sfera $\mathbf{u}$ e sommarlo a $\mathbf{N}$:
$$\mathbf{D}_{\text{scatter}} = \text{normalize}(\mathbf{N} + \mathbf{u})$$
*(Attenzione al caso degenere: se $\mathbf{u} \approx -\mathbf{N}$, la somma è nulla! Controllare `nearZero()` e ripiegare su $\mathbf{N}$.)*

### 3.2 Metal (Conduttore Speculare + Fuzziness)
Un metallo riflette lungo $\mathbf{R} = \text{reflect}(\hat{\mathbf{D}}, \mathbf{N})$. Per simulare metalli spazzolati (*roughness / fuzz* $f \in [0, 1]$), perturbiamo la direzione riflessa con un punto casuale in una sfera di raggio $f$:
$$\mathbf{D}_{\text{scatter}} = \mathbf{R} + f \cdot \text{randomInUnitSphere}()$$
Se $\mathbf{D}_{\text{scatter}} \cdot \mathbf{N} \le 0$, il raggio viene assorbito.

### 3.3 Dielectric (Vetro, Acqua, Diamante): Legge di Snell & Schlick Fresnel
Quando la luce passa da un mezzo con indice di rifrazione $\eta_i$ a uno con $\eta_t$ (es. aria $\eta \approx 1.0 \to$ vetro $\eta \approx 1.5$), segue la **Legge di Snell**:
$$\eta_i \sin\theta_i = \eta_t \sin\theta_t$$

Posto $\eta = \eta_i / \eta_t$, con $\hat{\mathbf{D}}$ entrante unitario e $\cos\theta_i = \min(-\hat{\mathbf{D}}\cdot\mathbf{N}, 1.0)$:
1. **Riflessione Interna Totale (TIR):** se $\eta \sin\theta_i > 1.0$, non esiste soluzione reale per $\theta_t$: il raggio **deve** riflettersi totalmente! (È il principio delle fibre ottiche e dello scintillio dei diamanti).
2. **Riflettanza di Fresnel (Approssimazione di Schlick, 1994):** anche quando la rifrazione è possibile, una frazione $R(\theta)$ della luce viene riflessa (aumentando ad angoli radenti!):
   $$R_0 = \left(\frac{\eta_i - \eta_t}{\eta_i + \eta_t}\right)^2, \qquad R(\theta) = R_0 + (1 - R_0)(1 - \cos\theta)^5$$
3. **Vettore Rifratto:**
   $$\mathbf{R}_\perp = \eta(\hat{\mathbf{D}} + \cos\theta_i\,\mathbf{N}), \qquad \mathbf{R}_\parallel = -\sqrt{|1 - \|\mathbf{R}_\perp\|^2|}\,\mathbf{N}, \qquad \mathbf{T} = \mathbf{R}_\perp + \mathbf{R}_\parallel$$

```cpp
// In un path tracer Monte Carlo, scegliamo riflessione con probabilità R(theta)
float sinTheta = std::sqrt(std::max(0.0f, 1.0f - cosTheta * cosTheta));
bool cannotRefract = (etaRatio * sinTheta) > 1.0f;
if (cannotRefract || schlickFresnel(cosTheta, etaRatio) > rand01()) {
    scatteredDir = reflect(unitDir, normal);
} else {
    scatteredDir = refract(unitDir, normal, etaRatio);
}
```

---

## 4. Accelerazione Spaziale: BVH (Bounding Volume Hierarchy)

Testare ogni raggio contro tutti gli $N$ triangoli della scena ha complessità $O(N)$ per raggio: con 1 milione di triangoli un singolo frame impiegherebbe ore. Una **BVH** riduce la complessità a **$O(\log N)$** racchiudendo le primitive in una gerarchia ad albero di AABB.

```mermaid
flowchart TD
    R["Root AABB\n(Tutta la scena: 100k tri)"] --> L["Left Child AABB\n(50k tri)"]
    R --> RI["Right Child AABB\n(50k tri)"]
    L --> LL["Foglia A\n(4 tri)"]
    L --> LR["Foglia B\n(6 tri)"]
    RI --> RL["Foglia C\n(3 tri)"]
    RI --> RR["Foglia D\n(5 tri)"]
```

### 4.1 Costruzione con Surface Area Heuristic (SAH)
Dividere i triangoli a metà per numero (*midpoint split*) può creare box enormi e sovrapposti. La **SAH** minimizza il costo atteso di attraversamento di un raggio: la probabilità che un raggio che colpisce il nodo padre $P$ colpisca il figlio $C$ è proporzionale al rapporto delle **aree superficiali** $\frac{SA(C)}{SA(P)}$!

$$\text{Cost}(\text{split}) = C_{\text{trav}} + \frac{SA(L)}{SA(P)} N_L C_{\text{isect}} + \frac{SA(R)}{SA(P)} N_R C_{\text{isect}}$$

Con il **Binned SAH** (es. 8 o 16 bucket per ciascuno dei 3 assi) si costruisce una BVH di qualità quasi-ottimale in $O(N \log N)$.

### 4.2 Layout Cache-Friendly (32 Byte per Nodo!) e Traversal Iterativo
Un nodo BVH non deve mai usare puntatori (`BVHNode* left, *right` = 16 byte sprecati!). Si mette l'intero albero in un `std::vector<BVHNode>` piatto da **32 byte** (esattamente **2 nodi per cache line da 64 byte**):

```cpp
struct alignas(32) BVHNode {
    Vec3 aabbMin;        // 12 B
    uint32_t leftFirst;  // 4 B: se primCount==0 -> indice figlio sinistro (destro = leftFirst+1)
                         //      se primCount>0  -> primo indice nell'array di primitive
    Vec3 aabbMax;        // 12 B
    uint32_t primCount;  // 4 B: 0 = nodo interno, >0 = foglia
};
static_assert(sizeof(BVHNode) == 32);
```

### 4.3 Traversal Front-to-Back (Ordered Stack Traversal)
Invece della ricorsione (lenta e inadatta alle GPU), si usa uno stack locale fisso `uint32_t stack[64]` e si visita **per primo il figlio più vicino** (`tLeft < tRight`): se troviamo un hit nel figlio vicino, il suo `tHit` restringe `tMax` e permette di **potare (skippare)** completamente il figlio lontano!

```cpp
bool intersectBVH(const Ray& ray, HitRecord& rec) const {
    uint32_t stack[64];
    int stackPtr = 0;
    uint32_t nodeIdx = 0; // Root
    bool hitAnything = false;

    while (true) {
        const BVHNode& node = nodes[nodeIdx];
        if (node.primCount > 0) {
            for (uint32_t i = 0; i < node.primCount; ++i) {
                if (intersectPrimitive(primIndices[node.leftFirst + i], ray, rec))
                    hitAnything = true;
            }
            if (stackPtr == 0) break;
            nodeIdx = stack[--stackPtr];
        } else {
            uint32_t child1 = node.leftFirst;
            uint32_t child2 = node.leftFirst + 1;
            float dist1 = intersectAABB_Dist(ray, nodes[child1], rec.t);
            float dist2 = intersectAABB_Dist(ray, nodes[child2], rec.t);
            if (dist1 > dist2) { std::swap(dist1, dist2); std::swap(child1, child2); }
            if (dist1 == 1e30f) {
                if (stackPtr == 0) break;
                nodeIdx = stack[--stackPtr];
            } else {
                nodeIdx = child1;
                if (dist2 != 1e30f) stack[stackPtr++] = child2;
            }
        }
    }
    return hitAnything;
}
```
