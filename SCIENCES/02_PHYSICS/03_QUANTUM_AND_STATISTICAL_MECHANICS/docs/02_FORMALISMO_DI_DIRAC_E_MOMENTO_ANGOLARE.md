# Capitolo 02 — Formalismo di Dirac, Momento Angolare, Idrogeno e Spin 1/2

> **Corso**: 03 — Meccanica Quantistica e Meccanica Statistica  
> **Obiettivi**: Padroneggiare i postulati della meccanica quantistica nel formalismo bra-ket di Dirac, il principio di indeterminazione generalizzato, l'algebra del momento angolare orbitale, la soluzione esatta dell'atomo di idrogeno e la teoria dello spin $1/2$.

---

## 1. Formalismo di Dirac e Postulati della Meccanica Quantistica

Lo spazio degli stati fisici è uno **spazio di Hilbert** complesso $\mathcal{H}$ dotato di prodotto interno $\langle \phi | \psi \rangle$:
- **Ket** $|\psi\rangle$: vettore colonna in $\mathcal{H}$.
- **Bra** $\langle\phi|$: funzionale lineare duale (vettore riga coniugato trasposto, $|\psi\rangle^\dagger = \langle\psi|$).
- **Proprietà**: $\langle\phi|\psi\rangle = \langle\psi|\phi\rangle^*$, norma $\|\psi\| = \sqrt{\langle\psi|\psi\rangle} = 1$.
- **Relazione di completezza** su una base ortonormale $\{|u_n\rangle\}$: $\sum_n |u_n\rangle\langle u_n| = \hat{I}$.

### 1.1 I 5 Postulati Operativi
1. **Stato**: descritto da un raggio normalizzato $|\psi\rangle \in \mathcal{H}$.
2. **Osservabili**: ogni grandezza fisica misurabile è rappresentata da un **operatore Hermitiano (autoaggiunto)** $\hat{A} = \hat{A}^\dagger$. Gli autovalori $a_n$ sono **reali** e gli autostati relativi ad autovalori distinti sono **ortogonali** (Teorema Spettrale).
3. **Misura e Regola di Born**: la misura di $\hat{A}$ sullo stato $|\psi\rangle$ può dare solo uno degli autovalori $a_n$, con probabilità $P(a_n) = |\langle a_n | \psi \rangle|^2$. Valore di aspettazione: $\langle \hat{A} \rangle = \langle\psi|\hat{A}|\psi\rangle$.
4. **Collasso della Funzione d'Onda**: subito dopo aver misurato $a_n$, lo stato si proietta in $|a_n\rangle$.
5. **Evoluzione Unitaria**: tra una misura e l'altra, $|\psi(t)\rangle = \hat{U}(t)|\psi(0)\rangle$ obbedisce a $i\hbar\frac{d}{dt}|\psi(t)\rangle = \hat{H}|\psi(t)\rangle$ (per $\hat{H}$ indipendente dal tempo, $\hat{U}(t) = e^{-i\hat{H}t/\hbar}$).

---

## 2. Commutatori e Indeterminazione Generalizzata di Heisenberg

Due osservabili $\hat{A}$ e $\hat{B}$ sono **compatibili** (ammettono una base comune di autostati e possono essere misurate simultaneamente con precisione arbitraria) se e solo se **commutano**: $[\hat{A}, \hat{B}] = \hat{A}\hat{B} - \hat{B}\hat{A} = 0$.

### 2.1 Relazione di Indeterminazione di Robertson-Heisenberg
Definita l'incertezza (deviazione standard) $\Delta A = \sqrt{\langle\hat{A}^2\rangle - \langle\hat{A}\rangle^2}$, applicando la disuguaglianza di Cauchy-Schwarz in $\mathcal{H}$ si dimostra per qualsiasi coppia di operatori hermitiani:
$$\Delta A \cdot \Delta B \ge \frac{1}{2}\left|\langle [\hat{A}, \hat{B}] \rangle\right|$$
Per posizione e impulso, $[\hat{x}, \hat{p}_x] = i\hbar$, da cui il **Principio di Indeterminazione di Heisenberg**:
$$\Delta x \cdot \Delta p_x \ge \frac{\hbar}{2}$$
(Per energia-tempo: $\Delta E \cdot \Delta t \ge \hbar/2$, dove $\Delta t$ è la scala temporale su cui evolve sensibilmente il valore medio di un'osservabile).

---

## 3. Momento Angolare Orbitale e Armoniche Sferiche

L'operatore momento angolare orbitale $\hat{\mathbf{L}} = \hat{\mathbf{r}} \times \hat{\mathbf{p}}$ soddisfa le relazioni di commutazione dell'algebra $\mathfrak{so}(3)$:
$$[\hat{L}_i, \hat{L}_j] = i\hbar \varepsilon_{ijk} \hat{L}_k, \qquad [\hat{L}^2, \hat{L}_i] = 0$$
Poiché $\hat{L}^2$ e $\hat{L}_z$ commutano, ammettono autostati simultanei $|l, m\rangle$ (rappresentati in coordinate sferiche dalle **Armoniche Sferiche** $Y_l^m(\theta, \varphi)$):
$$\hat{L}^2 |l, m\rangle = \hbar^2 l(l+1)|l, m\rangle, \qquad \hat{L}_z |l, m\rangle = \hbar m |l, m\rangle$$
dove $l = 0, 1, 2, \dots$ e $m = -l, -l+1, \dots, +l$ ($2l+1$ valori). Usando gli operatori di scala $\hat{L}_\pm = \hat{L}_x \pm i\hat{L}_y$:
$$\hat{L}_\pm |l, m\rangle = \hbar\sqrt{l(l+1) - m(m\pm 1)}|l, m\pm 1\rangle$$

---

## 4. L'Atomo di Idrogeno

Per un elettrone in campo coulombiano centrale $V(r) = -\frac{e^2}{4\pi\varepsilon_0 r}$ (con massa ridotta $\mu \approx m_e$), l'equazione di Schrödinger in coordinate sferiche si separa in $\psi_{nlm}(r, \theta, \varphi) = R_{nl}(r) Y_l^m(\theta, \varphi)$.

L'equazione radiale per $u(r) = r R(r)$ è un problema 1D col potenziale efficace $V_{\text{eff}}(r) = -\frac{e^2}{4\pi\varepsilon_0 r} + \frac{\hbar^2 l(l+1)}{2\mu r^2}$. Imponendo la normalizzabilità per $r \to \infty$ (troncamento dei polinomi associati di Laguerre), emergono tre numeri quantici e lo spettro di Bohr:
- **Numero quantico principale**: $n = 1, 2, 3, \dots$
- **Numero quantico orbitale**: $l = 0, 1, \dots, n-1$ ($s, p, d, f, \dots$)
- **Numero quantico magnetico**: $m = -l, \dots, +l$
- **Livelli energetici** (dipendenti solo da $n$, con degenerazione accidentale $n^2$, o $2n^2$ includendo lo spin):
  $$E_n = -\frac{\mu e^4}{2(4\pi\varepsilon_0)^2 \hbar^2 n^2} = -\frac{13.6\,\text{eV}}{n^2}$$
- **Raggio di Bohr**: $a_0 = \frac{4\pi\varepsilon_0 \hbar^2}{\mu e^2} \approx 0.529\,\text{\AA}$. Lo stato fondamentale $1s$ è $\psi_{100}(r) = \frac{1}{\sqrt{\pi a_0^3}} e^{-r/a_0}$.

---

## 5. Spin $1/2$, Matrici di Pauli ed Esperimento di Stern-Gerlach

L'esperimento di **Stern-Gerlach (1922)** dimostrò che un fascio di atomi di argento in un campo magnetico disomogeneo si divide in **due soli fasci** ($2s + 1 = 2 \implies s = 1/2$), rivelando l'esistenza di un momento angolare intrinseco puramente quantistico: lo **Spin** $\hat{\mathbf{S}}$, che obbedisce a $[\hat{S}_i, \hat{S}_j] = i\hbar\varepsilon_{ijk}\hat{S}_k$.

Per una particella di spin $1/2$ (elettrone, protone, quark), lo spazio di Hilbert è $\mathbb{C}^2$ (spinori) con base $|\uparrow\rangle = \binom{1}{0}$ e $|\downarrow\rangle = \binom{0}{1}$, e $\hat{\mathbf{S}} = \frac{\hbar}{2}\boldsymbol{\sigma}$, dove le **Matrici di Pauli** sono:
$$\sigma_x = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}, \qquad \sigma_y = \begin{pmatrix} 0 & -i \\ i & 0 \end{pmatrix}, \qquad \sigma_z = \begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}$$
Proprietà fondamentali: $\sigma_i^2 = I$, $\; \{\sigma_i, \sigma_j\} = 2\delta_{ij}I$, $\; [\sigma_i, \sigma_j] = 2i\varepsilon_{ijk}\sigma_k$, $\; \text{Tr}(\sigma_i) = 0$, $\; \det(\sigma_i) = -1$.

### 5.1 Somma di Momenti Angolari
Componendo due momenti angolari $\hat{\mathbf{J}} = \hat{\mathbf{J}}_1 + \hat{\mathbf{J}}_2$, i possibili valori del numero quantico totale $j$ vanno da $|j_1 - j_2|$ a $j_1 + j_2$ a passi di 1.
Per **due particelle di spin $1/2$** ($1/2 \otimes 1/2 = 1 \oplus 0$), i 4 stati si organizzano in:
- **Tripletto ($S = 1$, simmetrico)**: $|\uparrow\uparrow\rangle$, $\;\frac{1}{\sqrt{2}}(|\uparrow\downarrow\rangle + |\downarrow\uparrow\rangle)$, $\;|\downarrow\downarrow\rangle$.
- **Singoletto ($S = 0$, antisimmetrico)**: $|\Psi^-\rangle = \frac{1}{\sqrt{2}}(|\uparrow\downarrow\rangle - |\downarrow\uparrow\rangle)$ (stato massimamente entangled!).
