# 02 — Matematica 3D Completa per la Computer Grafica

Ogni pixel sullo schermo è il risultato di una catena di trasformazioni geometriche, proiezioni prospettiche, interpolazioni e integrali di luce. In questo capitolo consolidiamo tutta la matematica 3D indispensabile a un Graphics Programmer.

---

## 1. Vettori, Prodotto Scalare e Prodotto Vettoriale

Siano $\mathbf{a} = (a_x, a_y, a_z)$ e $\mathbf{b} = (b_x, b_y, b_z) \in \mathbb{R}^3$.

### 1.1 Prodotto Scalare (Dot Product)
$$\mathbf{a} \cdot \mathbf{b} = a_x b_x + a_y b_y + a_z b_z = \|\mathbf{a}\|\,\|\mathbf{b}\|\cos\theta$$

Usi fondamentali in grafica:
- **Illuminazione Lambertiana:** $\max(0, \mathbf{N} \cdot \mathbf{L})$ misura il coseno dell'angolo tra normale e luce.
- **Test di semispazio / Back-face culling:** $\mathbf{a} \cdot \mathbf{b} > 0$ (stesso verso), $= 0$ (ortogonali), $< 0$ (versi opposti).
- **Proiezione ortogonale** di $\mathbf{a}$ su $\hat{\mathbf{b}}$ (versore): $\text{proj}_{\hat{\mathbf{b}}}(\mathbf{a}) = (\mathbf{a} \cdot \hat{\mathbf{b}})\hat{\mathbf{b}}$.
- **Riflessione speculare** di un raggio incidente $\mathbf{I}$ rispetto alla normale unitaria $\mathbf{N}$:
  $$\mathbf{R} = \mathbf{I} - 2(\mathbf{I} \cdot \mathbf{N})\mathbf{N}$$

### 1.2 Prodotto Vettoriale (Cross Product)
$$\mathbf{a} \times \mathbf{b} = \begin{pmatrix} a_y b_z - a_z b_y \\ a_z b_x - a_x b_z \\ a_x b_y - a_y b_x \end{pmatrix}, \qquad \|\mathbf{a} \times \mathbf{b}\| = \|\mathbf{a}\|\,\|\mathbf{b}\|\sin\theta$$

Usi fondamentali:
- **Normale di un triangolo** $(v_0, v_1, v_2)$: $\mathbf{n} = \text{normalize}((v_1 - v_0) \times (v_2 - v_0))$.
- **Area del triangolo:** $A = \frac{1}{2}\|(v_1 - v_0) \times (v_2 - v_0)\|$.
- **Costruzione di una Base Ortonormale (ONB)** da un singolo versore $\mathbf{n}$ (es. per campionare l'emisfero in un path tracer). Il metodo di **Duff et al. (2017)** è branchless e privo di singolarità:

```cpp
struct Vec3 { float x, y, z; };

inline void buildOrthonormalBasis(const Vec3& n, Vec3& b1, Vec3& b2) noexcept {
    float sign = (n.z >= 0.0f) ? 1.0f : -1.0f;
    const float a = -1.0f / (sign + n.z);
    const float b = n.x * n.y * a;
    b1 = { 1.0f + sign * n.x * n.x * a, sign * b, -sign * n.x };
    b2 = { b, sign + n.y * n.y * a, -n.y };
}
```

---

## 2. Coordinate Omogenee e Trasformazioni Affini (Matrici 4×4)

Una matrice $3 \times 3$ rappresenta solo trasformazioni **lineari** (rotazione, scala, shear), ma non la **traslazione**. Introducendo la coordinata omogenea $w$:
- **Punto:** $\mathbf{p} = (x, y, z, 1)^T$ — subisce traslazioni.
- **Vettore direzione:** $\mathbf{v} = (x, y, z, 0)^T$ — invariante alle traslazioni.

La composizione standard di una trasformazione di modello (con vettori colonna, convenzione OpenGL/Vulkan/GLM) è **TRS** (si legge da destra a sinistra: prima Scale, poi Rotate, poi Translate):

$$\mathbf{M}_{\text{model}} = \mathbf{T} \cdot \mathbf{R} \cdot \mathbf{S} = \begin{pmatrix} r_{00}s_x & r_{01}s_y & r_{02}s_z & t_x \\ r_{10}s_x & r_{11}s_y & r_{12}s_z & t_y \\ r_{20}s_x & r_{21}s_y & r_{22}s_z & t_z \\ 0 & 0 & 0 & 1 \end{pmatrix}$$

### 2.1 Pipeline degli Spazi di Coordinate (MVP)

```mermaid
flowchart LR
    OS["Object / Local\nSpace"] -->|Model Matrix M| WS["World\nSpace"]
    WS -->|View Matrix V\nLookAt| VS["View / Camera\nSpace"]
    VS -->|Projection P| CS["Clip Space\n(x,y,z,w)"]
    CS -->|Perspective Divide\n/ w| NDC["NDC\n[-1,1] o [0,1]"]
    NDC -->|Viewport Transform| SS["Screen Space\n(px, py, depth)"]
```

### 2.2 La Matrice delle Normali (Trappola Classica!)
Se trasformiamo un vettore normale $\mathbf{n}$ direttamente con la matrice $\mathbf{M}$ in presenza di **scala non uniforme** (es. $s_x = 2, s_y = 1$), $\mathbf{n}$ non rimane più perpendicolare alla superficie tangente $\mathbf{t}$!
Poiché $\mathbf{n}^T \mathbf{t} = 0$, imponendo $(\mathbf{G}\mathbf{n})^T (\mathbf{M}\mathbf{t}) = \mathbf{n}^T \mathbf{G}^T \mathbf{M} \mathbf{t} = 0$, otteniamo $\mathbf{G}^T \mathbf{M} = \mathbf{I}$, quindi:

$$\mathbf{G} = (\mathbf{M}_{3\times 3}^{-1})^T$$

*(Se $\mathbf{M}_{3\times 3}$ è puramente ortogonale — solo rotazione o scala uniforme — allora $(\mathbf{M}^{-1})^T = \mathbf{M}$ e non serve l'inversa!)*

---

## 3. Proiezioni Prospettiche, Convenzioni API e Reverse-Z

Una matrice di proiezione prospettica trasforma il frustum piramidale in un cubo canonico (**NDC — Normalized Device Coordinates**). Dopo la moltiplicazione per $\mathbf{P}$, il punto in Clip Space ha $w_{\text{clip}} = -z_{\text{view}}$ (in sistemi right-handed dove la camera guarda lungo $-Z$). L'hardware esegue poi la **divisione prospettica** $(x/w, y/w, z/w)$.

### Differenze di NDC tra API

| API | Sistema View | Range $Z$ in NDC | Orientamento $Y$ in NDC |
| :--- | :--- | :--- | :--- |
| **OpenGL** | Right-Handed ($-Z$ avanti) | $[-1, +1]$ | $+Y$ in alto |
| **Vulkan** | Right-Handed ($-Z$ avanti) | $[0, 1]$ | $+Y$ **in basso** |
| **DirectX 11/12 / Metal / WebGPU** | Left o Right-Handed | $[0, 1]$ | $+Y$ in alto |

### Matrice Prospettica Standard ($Z_{\text{NDC}} \in [0, 1]$, Right-Handed, $f = \frac{1}{\tan(\text{fovY}/2)}$, $a = \text{aspect}$):
$$\mathbf{P}_{\text{std}} = \begin{pmatrix} f/a & 0 & 0 & 0 \\ 0 & f & 0 & 0 \\ 0 & 0 & \frac{z_f}{z_n - z_f} & \frac{z_f z_n}{z_n - z_f} \\ 0 & 0 & -1 & 0 \end{pmatrix} \implies z_{\text{ndc}} = \frac{z_f}{z_f - z_n}\left(1 - \frac{z_n}{-z_v}\right)$$

### 3.1 Il Problema della Precisione del Depth Buffer e il Reverse-Z
Osserva la formula sopra: $z_{\text{ndc}}$ varia in modo **iperbolico** come $1/z$. Con il mapping classico ($z_{\text{near}} \mapsto 0$, $z_{\text{far}} \mapsto 1$):
- Il 50% del range $[0, 1]$ viene consumato tra $z_n$ e $2z_n$!
- Tutti gli oggetti lontani vengono schiacciati vicino a $1.0$, dove i `float` IEEE-754 hanno la **minor densità** di valori rappresentabili → grave **Z-fighting** a grandi distanze!

**Soluzione moderna (standard in UE5, Unity HDRP, tutti gli engine AAA): Reverse-Z + Infinite Far Plane con Depth Buffer `D32_SFLOAT`:**
Mappiamo $z_{\text{near}} \mapsto 1.0$ e $z_{\text{far}} \mapsto 0.0$ (con $z_f \to \infty$):
$$\mathbf{P}_{\text{rev-inf}} = \begin{pmatrix} f/a & 0 & 0 & 0 \\ 0 & f & 0 & 0 \\ 0 & 0 & 0 & z_n \\ 0 & 0 & -1 & 0 \end{pmatrix} \implies z_{\text{ndc}} = \frac{z_n}{-z_v}$$

La distribuzione logaritmica degli esponenti `float` vicino a $0.0$ **cancella quasi perfettamente** la non-linearità di $1/z$, garantendo precisione millimetrica da 10 cm fino a chilometri di distanza!
*(Nota: con Reverse-Z il clear del depth buffer è `0.0` e il depth test diventa `GREATER` o `GREATER_EQUAL`. In OpenGL richiede `glClipControl(GL_LOWER_LEFT, GL_ZERO_TO_ONE)`!)*

---

## 4. Quaternioni e Gimbal Lock

### 4.1 Perché gli Angoli di Eulero Falliscono
Gli angoli di Eulero (Pitch, Yaw, Roll) applicano tre rotazioni sequenziali attorno agli assi locali. Quando l'asse intermedio ruota di $\pm 90^\circ$, il primo e il terzo asse si **allineano**, perdendo un grado di libertà: è il **Gimbal Lock**. Inoltre, interpolare linearmente angoli di Eulero produce traiettorie curve e velocità angolari irregolari.

### 4.2 Algebra dei Quaternioni Unitari
Un quaternione è un numero ipercomplesso:
$$q = w + xi + yj + zk = (w, \mathbf{v}), \qquad i^2 = j^2 = k^2 = ijk = -1$$

Una rotazione di angolo $\theta$ attorno a un versore $\hat{\mathbf{u}}$ è rappresentata dal **quaternione unitario**:
$$q = \left(\cos\frac{\theta}{2},\; \hat{\mathbf{u}}\sin\frac{\theta}{2}\right), \qquad \|q\| = \sqrt{w^2 + x^2 + y^2 + z^2} = 1$$

- **Coniugato e Inverso** (per $\|q\|=1$): $q^{-1} = q^* = (w, -\mathbf{v})$.
- **Composizione di rotazioni** ($q_1$ seguita da $q_2$): $q_{\text{tot}} = q_2 \otimes q_1$ (non commutativa!).
- **Rotazione di un vettore $\mathbf{p}$**: $p' = q \otimes (0, \mathbf{p}) \otimes q^*$. In forma vettoriale veloce (senza convertire in matrice):
  ```cpp
  Vec3 rotateVector(const Quat& q, const Vec3& v) noexcept {
      Vec3 t = cross(q.v, v) * 2.0f;
      return v + t * q.w + cross(q.v, t);
  }
  ```
- **Doppio rivestimento (Double Cover):** $q$ e $-q$ rappresentano la **stessa rotazione 3D**. Prima di interpolare tra $q_a$ e $q_b$, controlla sempre se $\text{dot}(q_a, q_b) < 0$; in tal caso nega $q_b$ per percorrere l'arco più breve (*shortest path*).

### 4.3 SLERP vs NLERP
- **SLERP (Spherical Linear Interpolation):** velocità angolare costante lungo la geodetica della 4-sfera:
  $$\text{slerp}(q_a, q_b, t) = \frac{\sin((1-t)\Omega)}{\sin\Omega}q_a + \frac{\sin(t\Omega)}{\sin\Omega}q_b, \quad \cos\Omega = q_a \cdot q_b$$
- **NLERP (Normalized Linear Interpolation):** $\text{normalize}((1-t)q_a + t q_b)$. Non ha velocità perfettamente costante per grandi angoli, ma è **molto più veloce** (niente `acos`/`sin`), commutativa e ideale per animazione scheletrica quando i keyframe sono ravvicinati.

---

## 5. Curve di Bézier e Spline Parametriche

Le curve parametriche servono per traiettorie di camera, animazioni, font vettoriali e superfici di suddivisione.

### 5.1 Curva di Bézier Cubica (Polinomi di Bernstein)
Dati 4 punti di controllo $\mathbf{P}_0, \mathbf{P}_1, \mathbf{P}_2, \mathbf{P}_3$ e $t \in [0, 1]$:
$$\mathbf{B}(t) = (1-t)^3\mathbf{P}_0 + 3(1-t)^2 t\mathbf{P}_1 + 3(1-t)t^2\mathbf{P}_2 + t^3\mathbf{P}_3$$

- **Algoritmo di de Casteljau:** interpolazioni lineari ricorsive numericamente stabili, utili anche per suddividere una curva in due sotto-curve esatte.
- **Derivata (vettore tangente):** $\mathbf{B}'(t) = 3(1-t)^2(\mathbf{P}_1 - \mathbf{P}_0) + 6(1-t)t(\mathbf{P}_2 - \mathbf{P}_1) + 3t^2(\mathbf{P}_3 - \mathbf{P}_2)$.

### 5.2 Confronto Spline

| Tipo di Spline | Interpola i punti di controllo? | Controllo locale? | Continuità tipica | Uso in Grafica |
| :--- | :--- | :--- | :--- | :--- |
| **Bézier Cubica** | Solo estremi $\mathbf{P}_0, \mathbf{P}_3$ | Globale sul segmento | $C^0$ (o $C^1$ manuale) | Font, UI, curve 2D |
| **Hermite Cubica** | Sì (punti + tangenti) | Sì | $C^1$ | Keyframe animation |
| **Catmull-Rom** | **Sì (tutti i punti)** | Sì | $C^1$ | Camera paths, binari |
| **B-Spline Cubica** | No (approssima) | Sì | **$C^2$** | Modellazione CAD/NURBS |

---

## 6. Calcolo e Coordinate Sferiche per il Rendering

Nel shading fisicamente basato (PBR) e nel ray tracing si integra continuamente sull'**emisfero** attorno alla normale $\mathbf{N}$:
- **Coordinate sferiche** (con $Z$ verso l'alto, $\theta \in [0, \pi]$ angolo polare, $\phi \in [0, 2\pi)$ azimut):
  $$\mathbf{\omega} = (\sin\theta\cos\phi,\; \sin\theta\sin\phi,\; \cos\theta)$$
- **Angolo Solido differenziale** ($d\omega$, in steradianti):
  $$d\omega = \sin\theta\,d\theta\,d\phi$$
  Il fattore $\sin\theta$ (lo Jacobiano della trasformazione sferica) è fondamentale: i poli hanno meno area dell'equatore! L'intera sfera sottende $4\pi\text{ sr}$, l'emisfero $2\pi\text{ sr}$.
- **Integrale del coseno sull'emisfero** (usato per normalizzare la BRDF Lambertiana $\frac{\rho}{\pi}$):
  $$\int_{\Omega^+} \cos\theta\,d\omega = \int_0^{2\pi} d\phi \int_0^{\pi/2} \cos\theta\sin\theta\,d\theta = 2\pi \cdot \left[\frac{\sin^2\theta}{2}\right]_0^{\pi/2} = \pi$$
