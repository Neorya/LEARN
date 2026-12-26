# Mock Exam — Foundations: C++, 3D Math & Software Rendering (18 Domande)

> **Formato:** 18 domande tecniche in stile colloquio **Junior → Senior Graphics Programmer**. Prova a rispondere prima di aprire le soluzioni dettagliate nei blocchi `<details>`.

---

### Domanda 1 — Data-Oriented Design & Cache Lines
Hai una scena con 100.000 sfere. Devi eseguire un frustum culling che legge solo `(center.x, center.y, center.z, radius)`. La struct `Sphere` attuale pesa 128 byte perché include materiale, nome, transform e puntatori a mesh. Perché la performance è scarsa e come la ristrutturi?

<details>
<summary>Soluzione</summary>

Una cache line CPU è da **64 byte**. Con `Sphere` da 128 byte (AoS), ogni sfera occupa 2 cache line ma solo 16 byte (12.5%) sono usati dal frustum culling: sprechi l'87.5% della banda di memoria e riempi la cache L1/L2 di *cold data*.
**Soluzione:** passare a **SoA** (Structure of Arrays) o **AoSoA** separando i dati *hot* (`float x[], y[], z[], r[]`) dai dati *cold* (materiale, debug name). In SoA ogni cache line da 64 byte contiene **16 float utili** e il loop diventa direttamente auto-vettorizzabile in AVX2/SSE (8 sfere testate in parallelo per istruzione).
</details>

---

### Domanda 2 — False Sharing in Multithreading
In un software path tracer multithreaded, ogni thread incrementa `stats[threadId].raysTraced++` dove `struct Stats { uint64_t raysTraced; };`. Nonostante non ci siano mutex, lo scaling su 16 core è pessimo. Perché?

<details>
<summary>Soluzione</summary>

È un classico caso di **False Sharing**. Ogni `Stats` pesa 8 byte, quindi 8 elementi consecutivi dell'array finiscono nella **stessa cache line da 64 byte**. Quando due core modificano elementi adiacenti, il protocollo di coerenza hardware (MESI) invalida e trasferisce continuamente la cache line tra le cache L1 dei core (*cache line bouncing*).
**Fix:** allineare la struct alla dimensione della cache line: `struct alignas(64) Stats { uint64_t raysTraced; };` (oppure accumulare in una variabile locale sullo stack e sommare una sola volta a fine tile).
</details>

---

### Domanda 3 — Type Punning e Strict Aliasing in C++20
Perché `uint32_t bits = *reinterpret_cast<uint32_t*>(&myFloat);` è Undefined Behavior in C++, e qual è l'alternativa standard a costo zero in C++20?

<details>
<summary>Soluzione</summary>

Dereferenziare un `uint32_t*` che punta a un `float` viola la **Strict Aliasing Rule** del C++: il compilatore può assumere che i due puntatori non facciano alias e riordinare o eliminare letture/scritture con `-O2`/`-O3`.
**Alternativa C++20:** `std::bit_cast<uint32_t>(myFloat)` (da `<bit>`), che è `constexpr`, 100% priva di UB e compila a una singola istruzione `movd` (o zero istruzioni).
</details>

---

### Domanda 4 — Matrice delle Normali
Perché trasformare la normale di un vertice usando la normale Model Matrix $\mathbf{M}$ produce illuminazione errata quando l'oggetto ha scala non uniforme (es. `(1, 5, 1)`)? Qual è la matrice corretta?

<details>
<summary>Soluzione</summary>

Una scala non uniforme allunga i vettori tangenti lungo un asse; se applichiamo la stessa matrice alla normale, questa viene "stirata" verso lo stesso asse e **non resta più ortogonale** alla superficie.
Poiché $\mathbf{n}^T \mathbf{t} = 0$, imponendo $(\mathbf{G}\mathbf{n})^T (\mathbf{M}\mathbf{t}) = 0$ otteniamo $\mathbf{G}^T \mathbf{M} = \mathbf{I} \implies \mathbf{G} = (\mathbf{M}_{3\times 3}^{-1})^T$ (inversa trasposta della sottomatrice $3\times 3$). Poi la normale risultante va rinormalizzata.
</details>

---

### Domanda 5 — Reverse-Z e IEEE-754
Spiega matematicamente perché mappare $z_{\text{near}} \mapsto 1.0$ e $z_{\text{far}} \mapsto 0.0$ (Reverse-Z) con un depth buffer `D32_SFLOAT` elimina quasi del tutto lo Z-fighting a grandi distanze rispetto al mapping standard $[0, 1]$.

<details>
<summary>Soluzione</summary>

Dopo la divisione prospettica, $z_{\text{ndc}}$ varia in modo iperbolico come $1/z_{\text{view}}$. Nel mapping standard, tutta la distanza lontana viene compressa vicino a `1.0`, dove i `float` IEEE-754 hanno un solo esponente (`2^-1`) e quindi solo 23 bit di mantissa distribuiti linearmente.
Con **Reverse-Z**, la distanza lontana viene compressa vicino a **`0.0`**, dove i `float` IEEE-754 possiedono decine di esponenti negativi (`2^-2, 2^-3, ..., 2^-126`) con densità logaritmica crescente verso zero. Questa distribuzione logaritmica **compensa la compressione iperbolica** di $1/z$, offrendo precisione quasi uniforme su tutta la profondità.
*(Attenzione: funziona con depth buffer floating-point `D32F`, NON con interi `D24_UNORM` che hanno distribuzione lineare uniforme!)*
</details>

---

### Domanda 6 — Quaternioni: Double Cover & Shortest Path
Due quaternioni $q_a$ e $q_b$ rappresentano rotazioni molto vicine (es. $5^\circ$ di differenza), ma `slerp(q_a, q_b, t)` fa compiere all'oggetto un giro completo di $355^\circ$! Qual è la causa e come si corregge?

<details>
<summary>Soluzione</summary>

I quaternioni unitari formano un **doppio rivestimento** (double cover) di $SO(3)$: $q$ e $-q$ rappresentano esattamente la stessa rotazione 3D, ma si trovano agli antipodi sulla 4-sfera. Se $q_a \cdot q_b < 0$, l'angolo tra loro sulla 4-sfera è maggiore di $90^\circ$ e lo SLERP percorre l'arco lungo.
**Fix:** se `dot(q_a, q_b) < 0.0f`, negare `q_b = -q_b` prima di eseguire SLERP o NLERP.
</details>

---

### Domanda 7 — Back-Face Culling e Winding Order
Come si determina in 2D (Screen Space) se un triangolo $(V_0, V_1, V_2)$ è front-facing o back-facing senza calcolare la normale 3D?

<details>
<summary>Soluzione</summary>

Si calcola il determinante 2×2 (area con segno doppia) dei due lati in coordinate schermo:
$$A_2 = (V_{1x} - V_{0x})(V_{2y} - V_{0y}) - (V_{1y} - V_{0y})(V_{2x} - V_{0x})$$
A seconda della convenzione (CCW vs CW e schermo Y-up vs Y-down), il segno di $A_2$ indica univocamente l'orientamento. Se $A_2 = 0$ il triangolo è degenere (area nulla) e va scartato. Inoltre $A_2$ serve subito dopo per normalizzare le coordinate baricentriche!
</details>

---

### Domanda 8 — Top-Left Fill Rule
Perché un software rasterizer che testa `w0 >= 0 && w1 >= 0 && w2 >= 0` produce artefatti sui bordi tra triangoli adiacenti, e come risolve il problema la Top-Left Rule?

<details>
<summary>Soluzione</summary>

Se un centro pixel cade esattamente sul lato condiviso ($E = 0$), con `>= 0` **entrambi** i triangoli disegnano quel pixel (causando doppio blending su oggetti semitrasparenti e spreco di shading); con `> 0` **nessuno** dei due lo disegna (creando buchi/cracks di 1 pixel).
La **Top-Left Rule** stabilisce che un pixel sul bordo ($E = 0$) appartiene al triangolo solo se il bordo è un *top edge* (orizzontale superiore) o un *left edge* (lato sinistro). Poiché due triangoli adiacenti condividono lo stesso bordo con orientamento opposto, esattamente uno dei due soddisferà la regola.
</details>

---

### Domanda 9 — Perspective-Correct Interpolation
Interpoli le coordinate UV di un pavimento inclinato usando direttamente le baricentriche 2D `(b0, b1, b2)`. Che artefatto visivo appare e qual è la formula corretta?

<details>
<summary>Soluzione</summary>

Appare **affine texture warping** (distorsione ondulata lungo la diagonale del quad, tipica della PS1), perché la proiezione prospettica è non lineare.
**Formula corretta:** interpolare linearmente in screen space $A_i / w_i$ e $1 / w_i$ (dove $w_i$ è la componente $w$ in clip space), quindi dividere:
$$A_P = \frac{b_0 (A_0 / w_0) + b_1 (A_1 / w_1) + b_2 (A_2 / w_2)}{b_0 (1 / w_0) + b_1 (1 / w_1) + b_2 (1 / w_2)}$$
</details>

---

### Domanda 10 — Clipping prima del Perspective Divide
Perché il clipping contro il Near Plane DEVE avvenire in Homogeneous Clip Space (prima di dividere per $w$) e non in NDC?

<details>
<summary>Soluzione</summary>

Un vertice dietro la camera ha $w_{\text{clip}} \le 0$. Se dividiamo per $w = 0$ otteniamo `Inf`/`NaN`; se dividiamo per $w < 0$ le coordinate $x/w, y/w$ **si invertono di segno**, proiettando il vertice dal lato opposto dello schermo e generando triangoli giganti corrotti che attraversano l'intero viewport. In Clip Space il test $z_{\text{clip}} \ge 0$ (o $\ge -w_{\text{clip}}$) è lineare e sicuro.
</details>

---

### Domanda 11 — Möller–Trumbore: Costo e Back-Face Culling
Nell'algoritmo di Möller–Trumbore, cosa rappresenta `det = dot(e1, cross(dir, e2))` e come si abilita il back-face culling con un singolo confronto?

<details>
<summary>Soluzione</summary>

`det` è il determinante della matrice $[-\mathbf{D}, \mathbf{E}_1, \mathbf{E}_2]$, proporzionale a $-\mathbf{D} \cdot (\mathbf{E}_1 \times \mathbf{E}_2)$, cioè al coseno tra la direzione del raggio e la normale geometrica del triangolo.
- Se `abs(det) < EPS`: il raggio è parallelo al piano del triangolo.
- Per abilitare il **back-face culling** (per triangoli CCW): basta sostituire `abs(det) < EPS` con **`if (det < EPS) return false;`** (se il raggio colpisce da dietro, `det` è negativo).
</details>

---

### Domanda 12 — Shadow Acne nel Ray Tracing
Nel tuo path tracer compaiono macchie nere puntinate (*shadow acne*) sulle superfici illuminate. Qual è la causa fisica/numerica e come la risolvi in modo robusto?

<details>
<summary>Soluzione</summary>

A causa della precisione finita dei `float`, il punto di intersezione calcolato $\mathbf{P}_{\text{hit}}$ può cadere leggermente *sotto* la superficie geometrica reale. Il raggio secondario (shadow ray o bounce ray) lanciato da $\mathbf{P}_{\text{hit}}$ con $t_{\min} = 0$ re-interseca immediatamente lo stesso triangolo a $t \approx 10^{-7}$.
**Soluzioni:** (1) usare un $t_{\min}$ piccolo (es. `1e-4f`), oppure (2) metodo robusto multi-scala di Wächter & Binder: spostare l'origine lungo la normale geometrica di pochi ULP (*Unit in the Last Place*) tramite aritmetica intera sui bit del `float`.
</details>

---

### Domanda 13 — Riflessione Interna Totale e Schlick Fresnel
Un raggio viaggia **dentro** un blocco di vetro ($\eta_i = 1.5$) verso l'aria ($\eta_t = 1.0$) con angolo d'incidenza $\theta_i = 50^\circ$. Cosa succede fisicamente e matematicamente?

<details>
<summary>Soluzione</summary>

L'angolo critico è $\theta_c = \arcsin(\eta_t / \eta_i) = \arcsin(1.0 / 1.5) \approx 41.8^\circ$. Poiché $50^\circ > 41.8^\circ$, abbiamo $\frac{\eta_i}{\eta_t}\sin 50^\circ = 1.5 \times 0.766 = 1.149 > 1.0$. Non esiste $\sin\theta_t$ reale: si verifica **Riflessione Interna Totale (TIR)** e il 100% dell'energia viene riflessa all'interno del vetro.
</details>

---

### Domanda 14 — BVH: Surface Area Heuristic (SAH)
Perché una BVH costruita con SAH è molto più veloce in traversal rispetto a una costruita con *spatial median split* o *object median split*?

<details>
<summary>Soluzione</summary>

Per un raggio casuale che interseca il bounding box padre $P$, la probabilità geometrica di colpire un sotto-box convesso $C \subset P$ è data dal rapporto delle loro **aree superficiali** $SA(C)/SA(P)$. La SAH sceglie il piano di taglio che minimizza il costo atteso $C_{\text{trav}} + \frac{SA(L)}{SA(P)}N_L C_{\text{isect}} + \frac{SA(R)}{SA(P)}N_R C_{\text{isect}}$, evitando di creare box enormi vuoti o fortemente sovrapposti che costringerebbero il raggio a visitare entrambi i rami.
</details>

---

### Domanda 15 — BVH Traversal Order
Durante il traversal iterativo della BVH, perché conviene controllare l'intersezione con **entrambi** i figli di un nodo interno e spingere sullo stack il figlio più lontano?

<details>
<summary>Soluzione</summary>

Visitando per primo il figlio **più vicino** (front-to-back traversal), se troviamo un'intersezione a distanza $t_{\text{hit}}$, aggiorniamo `ray.tMax = tHit`. Quando poi estraiamo dallo stack il figlio lontano, se il suo `tNear > ray.tMax` possiamo **scartarlo istantaneamente** senza mai visitarlo. In scene dense questo elimina oltre il 50–70% dei test di intersezione.
</details>

---

### Domanda 16 — Monte Carlo: Convergenza e Varianza
Se il tuo path tracer produce un'immagine rumorosa a 64 spp (*samples per pixel*), quanti spp servono per ridurre il rumore (errore RMS) di un fattore **4×**?

<details>
<summary>Soluzione</summary>

L'errore standard di Monte Carlo decade come $O(1/\sqrt{N})$. Per ridurre l'errore di un fattore $4$, bisogna moltiplicare $N$ per $4^2 = 16$: servono $64 \times 16 = \mathbf{1024\text{ spp}}$. Per questo tecniche di riduzione della varianza (Importance Sampling, MIS, NEE, Denoising) sono molto più efficaci della forza bruta.
</details>

---

### Domanda 17 — Multiple Importance Sampling (MIS)
Perché in una scena con una piccola luce intensa e un pavimento lucido, sommare semplicemente i contributi di *Direct Light Sampling* e *BRDF Sampling* (senza pesi MIS) è sbagliato?

<details>
<summary>Soluzione</summary>

Sommando entrambi senza pesi si **conta la luce due volte** (double counting, energia raddoppiata = bias!). Facendo invece la media semplice ($0.5 + 0.5$) si ereditano i picchi di varianza (*fireflies*) di entrambi gli stimatori. La **MIS** (es. Power Heuristic $w_i = \frac{p_i^2}{p_1^2 + p_2^2}$) garantisce che $w_1 + w_2 = 1$ (unbiased!) dando quasi peso 1 allo stimatore con PDF alta (bassa varianza) e quasi 0 allo stimatore con PDF bassa.
</details>

---

### Domanda 18 — Russian Roulette
Nella Russian Roulette, se sopravviviamo con probabilità $p = 0.25$, perché dobbiamo moltiplicare il throughput del raggio per $1 / 0.25 = 4$?

<details>
<summary>Soluzione</summary>

Per mantenere lo stimatore **unbiased**: il valore atteso dello stimatore modificato è:
$$\mathbb{E}[L_{\text{RR}}] = p \cdot \left(\frac{L}{p}\right) + (1 - p) \cdot 0 = L$$
Senza la divisione per $p$, eliminare il 75% dei percorsi sottrarrebbe sistematicamente il 75% dell'energia di illuminazione indiretta, scurendo l'immagine.
</details>
