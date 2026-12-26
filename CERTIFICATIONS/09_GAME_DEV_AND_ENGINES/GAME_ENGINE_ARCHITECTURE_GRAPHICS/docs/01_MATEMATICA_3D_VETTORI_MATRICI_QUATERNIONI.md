# Modulo 01 — Matematica 3D: Vettori, Matrici MVP, Quaternioni & Interpolazione

La matematica 3D è il linguaggio strutturale di qualsiasi motore grafico o fisico. Errori di convenzione (mano destra vs mano sinistra, ordine di moltiplicazione, perdita di precisione nel depth buffer o *Gimbal Lock*) si manifestano come bug visivi sottili e catastrofici in produzione.

---

## 1. Algebra Vettoriale nel Rendering e nella Fisica

Un vettore $\mathbf{v} = (x, y, z)^T \in \mathbb{R}^3$ rappresenta una direzione e una magnitudine, mentre un punto $P \in \mathbb{R}^3$ rappresenta una posizione nello spazio affine.

### 1.1 Norma e Normalizzazione

$$\|\mathbf{v}\| = \sqrt{x^2 + y^2 + z^2}, \qquad \hat{\mathbf{v}} = \frac{\mathbf{v}}{\|\mathbf{v}\|}$$

> **Ottimizzazione critica**: Per confrontare distanze (es. `dist(A, B) < radius`) **evitare sempre `sqrt()`** e confrontare le norme al quadrato: $\|\mathbf{a} - \mathbf{b}\|^2 < r^2$.

### 1.2 Prodotto Scalare (Dot Product)

$$\mathbf{a} \cdot \mathbf{b} = a_x b_x + a_y b_y + a_z b_z = \|\mathbf{a}\|\,\|\mathbf{b}\| \cos\theta$$

Per vettori unitari ($\|\hat{\mathbf{a}}\| = \|\hat{\mathbf{b}}\| = 1$), $\hat{\mathbf{a}} \cdot \hat{\mathbf{b}} = \cos\theta$:
- $\hat{\mathbf{a}} \cdot \hat{\mathbf{b}} > 0$: stesso emisfero ($\theta < 90^\circ$) — usato nel **Backface Culling** e nel **Lambertian Diffuse** ($\max(0, \hat{\mathbf{N}} \cdot \hat{\mathbf{L}})$).
- $\hat{\mathbf{a}} \cdot \hat{\mathbf{b}} = 0$: ortogonalità ($\theta = 90^\circ$).
- $\hat{\mathbf{a}} \cdot \hat{\mathbf{b}} < 0$: emisfero opposto ($\theta > 90^\circ$).
- **Proiezione ortogonale** di $\mathbf{a}$ su $\hat{\mathbf{b}}$: $\text{proj}_{\hat{\mathbf{b}}}(\mathbf{a}) = (\mathbf{a} \cdot \hat{\mathbf{b}})\,\hat{\mathbf{b}}$.
- **Riflessione** di un raggio incidente $\hat{\mathbf{I}}$ rispetto alla normale $\hat{\mathbf{N}}$:
  $$\mathbf{R} = \hat{\mathbf{I}} - 2(\hat{\mathbf{I}} \cdot \hat{\mathbf{N}})\hat{\mathbf{N}}$$

### 1.3 Prodotto Vettoriale (Cross Product)

$$\mathbf{a} \times \mathbf{b} = \begin{pmatrix} a_y b_z - a_z b_y \\ a_z b_x - a_x b_z \\ a_x b_y - a_y b_x \end{pmatrix}, \qquad \|\mathbf{a} \times \mathbf{b}\| = \|\mathbf{a}\|\,\|\mathbf{b}\| \sin\theta$$

Proprietà fondamentali:
- Anticommutativo: $\mathbf{a} \times \mathbf{b} = -(\mathbf{b} \times \mathbf{a})$.
- Il vettore risultante è ortogonale al piano generato da $\mathbf{a}$ e $\mathbf{b}$.
- **Calcolo normale di un triangolo** $(V_0, V_1, V_2)$ con winding counter-clockwise (CCW):
  $$\mathbf{N} = \text{normalize}\big((V_1 - V_0) \times (V_2 - V_0)\big)$$
- **Costruzione di una base ortonormale (Gram-Schmidt / Camera LookAt)**: dato il vettore `forward` e `worldUp`, si ottiene `right = normalize(cross(forward, worldUp))` e `up = cross(right, forward)`.

---

## 2. Coordinate Omogenee e Pipeline delle Matrici MVP

In $\mathbb{R}^3$ una matrice $3 \times 3$ può rappresentare solo trasformazioni **lineari** (rotazione, scala, shear), ma **non la traslazione**. Estendendo lo spazio a coordinate omogenee $\mathbb{P}^3$ tramite la quarta componente $w$:
- **Punto**: $(x, y, z, 1)^T$ (subisce traslazione).
- **Vettore direzione**: $(x, y, z, 0)^T$ (invariante alla traslazione).

### 2.1 Trasformazioni Affini e Composizione (TRS)

L'ordine standard di composizione di una matrice **Model** (con vettori colonna, convenzione OpenGL/Vulkan/GLM) è **T * R * S** (applica prima Scala, poi Rotazione, infine Traslazione):

$$M_{\text{model}} = T \cdot R \cdot S = \begin{pmatrix} r_{00}s_x & r_{01}s_y & r_{02}s_z & t_x \\ r_{10}s_x & r_{11}s_y & r_{12}s_z & t_y \\ r_{20}s_x & r_{21}s_y & r_{22}s_z & t_z \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

> **Attenzione alle Normali (Non-Uniform Scaling)**: Se $M_{\text{model}}$ contiene una scala non uniforme ($s_x \neq s_y$), trasformare una normale $\mathbf{n}$ direttamente con $M_{3\times 3}$ la deforma facendola perdere l'ortogonalità alla superficie. La matrice corretta è la **Normal Matrix** (inversa trasposta della $3 \times 3$ superiore):
> $$\mathbf{n}' = \text{normalize}\Big((M_{3\times 3}^{-1})^T \, \mathbf{n}\Big)$$

### 2.2 Gli Spazi della Pipeline di Trasformazione (MVP)

```mermaid
flowchart LR
    OS["Object / Local Space\n(Mesh origin)"] -->|Model Matrix M| WS["World Space\n(Scena globale)"]
    WS -->|View Matrix V| VS["View / Camera Space\n(Camera all'origine)"]
    VS -->|Projection Matrix P| CS["Clip Space\n(x,y,z,w omogenei)"]
    CS -->|Perspective Divide / w| NDC["NDC\nx,y in [-1,1]\nz in [0,1] o [-1,1]"]
    NDC -->|Viewport Transform| SS["Screen Space\n(Pixel x,y + Depth)"]
```

#### Matrice View (LookAt, Right-Handed)
Dato l'occhio $\mathbf{e}$, il target $\mathbf{c}$ e il vettore up $\mathbf{u}$:
$$\mathbf{f} = \text{normalize}(\mathbf{e} - \mathbf{c}), \quad \mathbf{r} = \text{normalize}(\mathbf{u} \times \mathbf{f}), \quad \mathbf{u}' = \mathbf{f} \times \mathbf{r}$$
$$V = \begin{pmatrix} r_x & r_y & r_z & -(\mathbf{r} \cdot \mathbf{e}) \\ u'_x & u'_y & u'_z & -(\mathbf{u}' \cdot \mathbf{e}) \\ f_x & f_y & f_z & -(\mathbf{f} \cdot \mathbf{e}) \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

#### Matrice di Proiezione Prospettica e Reverse-Z
Con campo visivo verticale $\text{fov}_y$, aspect ratio $a = W/H$, piani $n$ (near) e $f$ (far), la proiezione prospettica per NDC $z \in [0, 1]$ (Vulkan / DirectX 12) è:

$$P_{\text{persp}} = \begin{pmatrix} \frac{1}{a \tan(\text{fov}_y/2)} & 0 & 0 & 0 \\ 0 & \frac{1}{\tan(\text{fov}_y/2)} & 0 & 0 \\ 0 & 0 & -\frac{f}{f - n} & -\frac{fn}{f - n} \\ 0 & 0 & -1 & 0 \end{pmatrix}$$

Dopo la divisione prospettica ($z_{\text{ndc}} = z_{\text{clip}} / w_{\text{clip}}$, dove $w_{\text{clip}} = -z_{\text{view}}$), la profondità è **non lineare** ($\propto 1/z_{\text{view}}$). Con il mapping standard $n \to 0, f \to 1$, oltre il 90% dei valori float è sprecato vicinissimo al near plane, causando **Z-Fighting** a lunga distanza.

**Soluzione Senior — Reverse-Z con Floating-Point Depth Buffer (`D32_SFLOAT`)**:
Mappando $n \to 1.0$ e $f \to 0.0$ (o addirittura $f \to \infty$):
- La distribuzione logaritmica dell'esponente IEEE-754 vicino allo `0.0` compensa quasi perfettamente la non-linearità $1/z$ della prospettiva.
- Elimina il Z-fighting su mondi aperti di decine di chilometri e permette un *Infinite Far Plane* ($P_{22} = 0, P_{23} = n$).

### 2.3 Convenzioni API a Confronto

| API | Coordinate System (NDC) | Profondità $z_{\text{ndc}}$ | Origine $Y$ NDC |
|---|---|---|---|
| **OpenGL** | Left-handed in NDC (RHS in View) | $[-1, 1]$ (configurabile $[0,1]$ via `glClipControl`) | $+Y$ verso l'alto |
| **DirectX 12** | Left-handed | $[0, 1]$ | $+Y$ verso l'alto |
| **Vulkan** | Right-handed (Y invertita in clip space) | $[0, 1]$ | $+Y$ verso il **basso** |

---

## 3. Rotazioni 3D, Gimbal Lock e Quaternioni

### 3.1 Angoli di Eulero e Gimbal Lock

Rappresentare un orientamento 3D con tre rotazioni sequenziali (Pitch $X$, Yaw $Y$, Roll $Z$) soffre di tre problemi strutturali:
1. **Ambiguità d'ordine**: $R_x R_y R_z \neq R_z R_y R_x$ (esistono 12 convenzioni diverse).
2. **Gimbal Lock**: Quando l'asse intermedio ruota di $\pm 90^\circ$, il primo e il terzo asse si allineano sullo stesso piano, **perdendo un grado di libertà** (da 3 DoF a 2 DoF).
3. **Interpolazione distorta**: Interpolare linearmente gli angoli di Eulero produce traiettorie curve innaturali e velocità angolare non uniforme.

### 3.2 Algebra dei Quaternioni

Un **quaternione** $\mathbf{q} \in \mathbb{H}$ è un numero ipercomplesso a 4 componenti:
$$\mathbf{q} = w + x\mathbf{i} + y\mathbf{j} + z\mathbf{k} = (w, \mathbf{v}), \qquad \mathbf{i}^2 = \mathbf{j}^2 = \mathbf{k}^2 = \mathbf{i}\mathbf{j}\mathbf{k} = -1$$

Un **quaternione unitario** ($\|\mathbf{q}\| = \sqrt{w^2 + x^2 + y^2 + z^2} = 1$) rappresenta una rotazione di angolo $\theta$ attorno a un asse unitario $\hat{\mathbf{u}}$:
$$\mathbf{q} = \left(\cos\frac{\theta}{2}, \; \hat{\mathbf{u}}\sin\frac{\theta}{2}\right)$$

> **Doppia Copertura (Double Cover)**: $\mathbf{q}$ e $-\mathbf{q}$ rappresentano esattamente la **stessa rotazione 3D** ($\theta$ e $\theta + 2\pi$). Questa proprietà è vitale durante lo *Slerp* per evitare di percorrere l'arco lungo ($> 180^\circ$).

#### Operazioni Fondamentali
- **Coniugato**: $\mathbf{q}^* = (w, -\mathbf{v})$. Per quaternioni unitari, l'inverso coincide con il coniugato: $\mathbf{q}^{-1} = \mathbf{q}^*$.
- **Prodotto di Hamilton** (composizione di rotazioni $\mathbf{q}_2$ poi $\mathbf{q}_1$):
  $$\mathbf{q}_1 \otimes \mathbf{q}_2 = \big(w_1 w_2 - \mathbf{v}_1 \cdot \mathbf{v}_2, \; w_1\mathbf{v}_2 + w_2\mathbf{v}_1 + \mathbf{v}_1 \times \mathbf{v}_2\big)$$
- **Rotazione di un vettore** $\mathbf{p} = (0, \mathbf{v})$:
  $$\mathbf{p}' = \mathbf{q} \otimes \mathbf{p} \otimes \mathbf{q}^*$$
  Forma ottimizzata senza moltiplicazione completa (solo 2 cross product):
  $$\mathbf{t} = 2(\mathbf{q}_v \times \mathbf{v}), \qquad \mathbf{v}' = \mathbf{v} + w\mathbf{t} + (\mathbf{q}_v \times \mathbf{t})$$

### 3.3 Confronto tra Rappresentazioni di Rotazione

| Rappresentazione | Memoria | Gimbal Lock | Composizione | Interpolazione |
|---|---|---|---|---|
| **Euler Angles** | 3 float (12 B) | Sì | Complessa | Scadente |
| **Matrice $3\times 3$** | 9 float (36 B) | No | 27 mul + 18 add | Difficile (serve re-ortonormalizzazione) |
| **Quaternione Unitario** | 4 float (16 B) | **No** | 16 mul + 12 add | Eccellente (**Slerp** / **Nlerp**) |

---

## 4. Interpolazione: Lerp, Nlerp e Slerp

### 4.1 Linear Interpolation (Lerp)
$$\text{Lerp}(\mathbf{a}, \mathbf{b}, t) = (1 - t)\mathbf{a} + t\mathbf{b}, \qquad t \in [0, 1]$$
Perfetta per posizioni, colori e scalari; applicata ai quaternioni non mantiene norma unitaria né velocità angolare costante.

### 4.2 Normalized Linear Interpolation (Nlerp)
$$\text{Nlerp}(\mathbf{q}_0, \mathbf{q}_1, t) = \frac{(1 - t)\mathbf{q}_0 + t\mathbf{q}_1}{\|(1 - t)\mathbf{q}_0 + t\mathbf{q}_1\|}$$
- **Pro**: Velocissima (nessuna chiamata a `acos`/`sin`), commutativa, mantiene il percorso geodetico più corto sulla ipersfera $S^3$.
- **Contro**: Velocità angolare leggermente non uniforme (più veloce al centro $t=0.5$), trascurabile per passi temporali brevi (es. animazione scheletrica a 60 Hz).

### 4.3 Spherical Linear Interpolation (Slerp)
Mantiene **velocità angolare rigorosamente costante** lungo l'arco massimo di $S^3$:
$$\text{Slerp}(\mathbf{q}_0, \mathbf{q}_1, t) = \frac{\sin((1-t)\Omega)}{\sin\Omega}\mathbf{q}_0 + \frac{\sin(t\Omega)}{\sin\Omega}\mathbf{q}_1, \qquad \cos\Omega = \mathbf{q}_0 \cdot \mathbf{q}_1$$

#### Implementazione C++20 Production-Ready (con Shortest-Path Check e Fallback Nlerp)

```cpp
#include <cmath>

struct Quat {
    float x, y, z, w;
};

inline float dot(const Quat& a, const Quat& b) {
    return a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w;
}

inline Quat normalize(const Quat& q) {
    float invLen = 1.0f / std::sqrt(dot(q, q));
    return { q.x * invLen, q.y * invLen, q.z * invLen, q.w * invLen };
}

inline Quat slerp(Quat q0, Quat q1, float t) {
    float cosTheta = dot(q0, q1);

    // 1. Shortest-path fix (sfrutta double cover q == -q)
    if (cosTheta < 0.0f) {
        q1 = { -q1.x, -q1.y, -q1.z, -q1.w };
        cosTheta = -cosTheta;
    }

    // 2. Evita divisione per zero (sin(0) == 0) con fallback a Nlerp
    if (cosTheta > 0.9995f) {
        return normalize({
            q0.x + t * (q1.x - q0.x),
            q0.y + t * (q1.y - q0.y),
            q0.z + t * (q1.z - q0.z),
            q0.w + t * (q1.w - q0.w)
        });
    }

    float theta = std::acos(cosTheta);
    float sinTheta = std::sin(theta);
    float w0 = std::sin((1.0f - t) * theta) / sinTheta;
    float w1 = std::sin(t * theta) / sinTheta;

    return {
        w0 * q0.x + w1 * q1.x,
        w0 * q0.y + w1 * q1.y,
        w0 * q0.z + w1 * q1.z,
        w0 * q0.w + w1 * q1.w
    };
}
```

---

## 5. Performance Trade-off e Anti-Pattern

| Anti-Pattern | Conseguenza | Soluzione Senior |
|---|---|---|
| **Invertire una matrice $4\times 4$ generica** per ottenere la View Matrix | ~100 operazioni FP + instabilità numerica | La matrice rigida è ortonormale: $M^{-1} = \begin{pmatrix} R^T & -R^T \mathbf{t} \\ 0 & 1 \end{pmatrix}$ |
| **Accumulare rotazioni senza rinormalizzare** | Drift numerico ($\|\mathbf{q}\| \neq 1$) provoca scaling/skewing della mesh | Rinormalizzare il quaternione periodicamente (o ad ogni integrazione fisica) |
| **Usare `slerp` su 50.000 bone per frame** | Bottleneck su `acos`/`sin` in CPU | Usare **Nlerp** (SIMD AVX2/SSE) per skeletal blending; riservare **Slerp** a camere e rotazioni ampie |
| **Near plane troppo piccolo** (es. `near = 0.0001`, `far = 100000`) | Z-fighting severo su tutta la scena | Usare **Reverse-Z** + `D32_SFLOAT` e tenere `near` il più grande possibile (es. `0.1`–`0.25`) |
| **Non controllare `dot(q0, q1) < 0` in Slerp/Nlerp** | Il personaggio fa una piroetta improvvisa di $350^\circ$ invece di ruotare di $10^\circ$ | Negare sempre `q1` se il prodotto scalare è negativo |
