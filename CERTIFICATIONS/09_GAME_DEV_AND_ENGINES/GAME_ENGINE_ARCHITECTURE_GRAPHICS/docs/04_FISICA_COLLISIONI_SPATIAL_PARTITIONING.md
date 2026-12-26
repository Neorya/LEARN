# Modulo 04 — Fisica, Collision Detection (AABB/OBB/SAT) & Spatial Partitioning

Un motore fisico real-time esegue a ogni *fixed step* una pipeline a tre stadi: **Broad Phase** (filtraggio spaziale $O(N \log N)$), **Narrow Phase** (intersezione geometrica esatta + calcolo contact manifold) e **Constraint Solver** (risoluzione impulsi, attrito, giunti).

---

## 1. Integrazione Numerica e Dinamica dei Corpi Rigidi

### 1.1 Integratori a Confronto

Dato $\mathbf{a} = \mathbf{F}/m$:
- **Explicit Euler** (INSTABILE — aggiunge energia):
  $$\mathbf{x}_{n+1} = \mathbf{x}_n + \mathbf{v}_n \Delta t, \qquad \mathbf{v}_{n+1} = \mathbf{v}_n + \mathbf{a}_n \Delta t$$
- **Semi-Implicit (Symplectic) Euler** (Standard nei game engine — conserva energia nel lungo periodo):
  $$\mathbf{v}_{n+1} = \mathbf{v}_n + \mathbf{a}_n \Delta t, \qquad \mathbf{x}_{n+1} = \mathbf{x}_n + \mathbf{v}_{n+1} \Delta t$$
- **Velocity Verlet**: ordine $O(\Delta t^2)$, eccellente per simulazioni di tessuti (*cloth*), corde e vincoli di distanza (*Position-Based Dynamics / XPBD*).

### 1.2 Risoluzione delle Collisioni ad Impulsi

Per due corpi $A$ e $B$ con velocità relativa $\mathbf{v}_{\text{rel}} = \mathbf{v}_B - \mathbf{v}_A$, normale di collisione $\hat{\mathbf{n}}$ (da $A$ verso $B$), masse inverse $m_A^{-1}, m_B^{-1}$ e coefficiente di restituzione $e \in [0, 1]$:
- Se $\mathbf{v}_{\text{rel}} \cdot \hat{\mathbf{n}} > 0$, i corpi si stanno già separando (nessun impulso).
- Altrimenti l'impulso scalare lungo $\hat{\mathbf{n}}$ (senza rotazione) è:
  $$j = \frac{-(1 + e)(\mathbf{v}_{\text{rel}} \cdot \hat{\mathbf{n}})}{m_A^{-1} + m_B^{-1}}$$
  $$\mathbf{v}_A' = \mathbf{v}_A - j m_A^{-1} \hat{\mathbf{n}}, \qquad \mathbf{v}_B' = \mathbf{v}_B + j m_B^{-1} \hat{\mathbf{n}}$$

> **Continuous Collision Detection (CCD)**: Oggetti molto veloci (proiettili) possono attraversare muri sottili tra un tick e l'altro (*tunneling*). Si risolve con **Swept AABB / Raycast** o **Conservative Advancement**.

---

## 2. Narrow Phase: AABB, OBB, SAT e GJK

### 2.1 AABB (Axis-Aligned Bounding Box)

Definita da `min` e `max` (oppure `center` e `halfExtents`). Il test di sovrapposizione è immediato (6 confronti):
```cpp
struct AABB {
    Vec3 min, max;
};

inline bool intersects(const AABB& a, const AABB& b) {
    return (a.min.x <= b.max.x && a.max.x >= b.min.x) &&
           (a.min.y <= b.max.y && a.max.y >= b.min.y) &&
           (a.min.z <= b.max.z && a.max.z >= b.min.z);
}
```
- **Pro**: Rapidissimo, facilissimo da aggiornare nelle strutture spaziali.
- **Contro**: Non ruota con l'oggetto; oggetti lunghi e sottili ruotati a $45^\circ$ generano AABB molto larghe con falsi positivi.

### 2.2 OBB (Oriented Bounding Box) e SAT (Separating Axis Theorem)

Un **OBB** è definito da: centro $\mathbf{c}$, tre assi ortonormali locali $(\mathbf{u}_0, \mathbf{u}_1, \mathbf{u}_2)$ e semi-estensioni $(e_0, e_1, e_2)$.

#### Teorema dell'Asse di Separazione (SAT)
> **Enunciato**: Due poligoni/poliedri **convessi** $A$ e $B$ **non si intersecano** se e solo se esiste almeno un asse $\mathbf{L}$ sul quale le loro proiezioni (intervalli 1D) sono disgiunte.

Per testare due **OBB in 3D** occorre verificare al massimo **15 assi candidati**:
- **3** normali alle facce di $A$: $\mathbf{A}_0, \mathbf{A}_1, \mathbf{A}_2$
- **3** normali alle facce di $B$: $\mathbf{B}_0, \mathbf{B}_1, \mathbf{B}_2$
- **9** prodotti vettoriali tra gli spigoli di $A$ e di $B$: $\mathbf{A}_i \times \mathbf{B}_j$ ($i, j \in \{0, 1, 2\}$)

La semi-lunghezza proiettata (raggio di proiezione) di un OBB sull'asse $\mathbf{L}$ è:
$$r_A(\mathbf{L}) = e_{A0} |\mathbf{A}_0 \cdot \mathbf{L}| + e_{A1} |\mathbf{A}_1 \cdot \mathbf{L}| + e_{A2} |\mathbf{A}_2 \cdot \mathbf{L}|$$
Se esiste un asse per cui $|\mathbf{T} \cdot \mathbf{L}| > r_A(\mathbf{L}) + r_B(\mathbf{L})$ (dove $\mathbf{T} = \mathbf{c}_B - \mathbf{c}_A$), i due OBB sono **separati** (*early-out* immediato!). Se tutti i 15 assi mostrano sovrapposizione, c'è collisione e l'asse con **minima penetrazione** $(r_A + r_B) - |\mathbf{T} \cdot \mathbf{L}|$ fornisce il **Minimum Translation Vector (MTV)**.

> **Trappola numerica nel SAT 3D**: Quando uno spigolo di $A$ è quasi parallelo a uno spigolo di $B$, $\mathbf{A}_i \times \mathbf{B}_j \approx \mathbf{0}$. Bisogna aggiungere un $\epsilon$ (es. `1e-5f`) alla matrice dei valori assoluti $|R_{ij}|$ o saltare gli assi con norma quadrata $< 10^{-6}$ per evitare falsi positivi/NaN.

### 2.3 Cenni a GJK e EPA (Convex Hulls generici)
Per poliedri convessi con molte facce (dove il SAT avrebbe centinaia di assi), i motori moderni (PhysX, Jolt, Box2D, Bullet) usano **GJK (Gilbert-Johnson-Keerthi)** sulla *Minkowski Difference* $A \ominus B$ (verifica se l'origine è contenuta costruendo un simplesso tramite *Support Function* in $O(1)$ iterazioni tipiche), affiancato da **EPA (Expanding Polytope Algorithm)** per estrarre la normale e profondità di penetrazione.

---

## 3. Spatial Partitioning: Broad Phase & Raycasting

Testare tutte le coppie di $N$ oggetti costa $O(N^2)$ (con 10.000 oggetti = 50 milioni di test per frame!). Le strutture di partizionamento spaziale riducono la complessità a $O(N \log N)$ o $O(\log N)$ per singola query.

```mermaid
flowchart TB
    SP["Spatial Partitioning"] --> SD["Space Decomposition\n(Divide lo spazio fisso)"]
    SP --> OD["Object Decomposition\n(Raggruppa gli oggetti)"]
    SD --> QT["Quadtree (2D)\n4 figli per nodo"]
    SD --> OT["Octree (3D)\n8 figli per nodo"]
    SD --> GR["Uniform / Spatial Hash Grid\nO(1) cell lookup"]
    OD --> BVH["BVH (Bounding Volume Hierarchy)\nAlbero binario di AABB con SAH"]
```

### 3.1 Quadtree (2D) & Octree (3D)
Suddividono ricorsivamente lo spazio in 4 quadranti (2D) o 8 ottanti (3D) quando un nodo supera una soglia `MAX_OBJECTS` fino a `MAX_DEPTH`.
- **Pro**: Semplici da implementare, ottimi per terreni/mappe statiche e culling 2D/3D.
- **Contro**: Gli oggetti a cavallo dei confini tra quadranti restano bloccati nei nodi alti dell'albero (o vengono duplicati). Aggiornare molti oggetti dinamici in movimento richiede frequenti re-inserimenti.

### 3.2 BVH (Bounding Volume Hierarchy) con SAH (Surface Area Heuristic)
La **BVH** è la struttura regina per **Raytracing**, **Frustum Culling** e **Broad Phase dinamica** (es. Dynamic AABB Tree in Box2D/Bullet/Jolt). Ogni foglia contiene 1 o pochi oggetti; ogni nodo interno contiene l'AABB unione dei due figli.

#### Surface Area Heuristic (SAH)
Durante la costruzione, la probabilità che un raggio casuale colpisca una box figlia $B_L$ dentro il padre $B_P$ è proporzionale al rapporto delle aree superficiali $SA(B_L) / SA(B_P)$. La SAH sceglie il piano di taglio che minimizza il costo atteso:
$$C_{\text{split}} = C_{\text{trav}} + \frac{SA(B_L)}{SA(B_P)} N_L \, C_{\text{isect}} + \frac{SA(B_R)}{SA(B_P)} N_R \, C_{\text{isect}}$$
In pratica si valuta un numero finito di tagli (**Binned SAH**, es. 8–16 bucket per asse) per costruire la BVH in $O(N \log N)$.

#### Test Ray-AABB (Slab Method — Branchless)
```cpp
struct Ray { Vec3 origin, invDir; };

inline bool intersectRayAABB(const Ray& r, const AABB& b, float& tMinOut) {
    float tx1 = (b.min.x - r.origin.x) * r.invDir.x;
    float tx2 = (b.max.x - r.origin.x) * r.invDir.x;
    float tmin = std::min(tx1, tx2);
    float tmax = std::max(tx1, tx2);

    float ty1 = (b.min.y - r.origin.y) * r.invDir.y;
    float ty2 = (b.max.y - r.origin.y) * r.invDir.y;
    tmin = std::max(tmin, std::min(ty1, ty2));
    tmax = std::min(tmax, std::max(ty1, ty2));

    float tz1 = (b.min.z - r.origin.z) * r.invDir.z;
    float tz2 = (b.max.z - r.origin.z) * r.invDir.z;
    tmin = std::max(tmin, std::min(tz1, tz2));
    tmax = std::min(tmax, std::max(tz1, tz2));

    tMinOut = tmin;
    return tmax >= std::max(0.0f, tmin);
}
```

### 3.3 Tabella Comparativa Spatial Partitioning

| Struttura | Miglior Caso d'Uso | Oggetti Dinamici | Memoria & Cache |
|---|---|---|---|
| **Spatial Hash Grid** | Migliaia di particelle/proiettili di dimensioni uniformi | Eccellente ($O(1)$) | Rischio collisioni hash se dimensioni molto diverse |
| **Quadtree / Octree** | Terreni, mondi voxel, culling statico | Mediocre | Discreta (lineare con Morton Codes) |
| **BVH (SAH / Dynamic)** | Raycasting, Broad Phase AAA, Frustum Culling | Ottima (refit + rotazioni locali) | **Eccellente** (array flat di nodi da 32B/64B) |
| **Sweep and Prune (SAP)** | Broad Phase con alta coerenza temporale | Eccellente (Insertion Sort quasi $O(N)$) | Molto bassa; soffre se tutti gli oggetti si muovono sull'asse scelto |

---

## 4. Anti-Pattern nella Fisica e Collisioni

- **Usare la mesh grafica ad alta risoluzione come collider**: Catastrofico per CPU e memoria. Usare sempre primitive analitiche (Sfere, Capsule, Box) o **Convex Hulls semplificati** (es. decomposizione V-HACD).
- **Non implementare *Sleeping* dei corpi rigidi**: Lasciare attive migliaia di casse ferme consuma l'intero budget CPU nel solver e introduce micro-jittering.
- **BVH costruita con puntatori `Node*` allocati con `new`**: Causa cache miss a ogni livello dell'albero. Impacchettare i nodi BVH in un **array contiguo piatto** (`std::vector<BVHNode>` allineato a 32 o 64 byte) in ordine *depth-first*.
