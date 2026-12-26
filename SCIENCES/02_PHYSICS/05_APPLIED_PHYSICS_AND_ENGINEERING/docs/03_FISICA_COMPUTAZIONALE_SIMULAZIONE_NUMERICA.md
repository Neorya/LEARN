# Capitolo 3 — Fisica Computazionale e Simulazione Numerica

## 3.1 Errori Numerici, Stabilità e Condizione CFL

Nella simulazione scientifica esistono due fonti di errore in competizione: l'**errore di troncamento** (dovuto alla discretizzazione della formula continua, decresce al diminuire del passo $h$) e l'**errore di arrotondamento** (dovuto alla precisione finita IEEE 754 `float32`/`float64`, cresce al diminuire di $h$).

Per equazioni alle derivate parziali (PDE) iperboliche esplicite (come l'equazione del trasporto o delle onde con velocità $c$), la stabilità numerica impone la **condizione di Courant-Friedrichs-Lewy (CFL)**:

$$C = \frac{c\, \Delta t}{\Delta x} \le C_{\max} \approx 1$$

Fisicamente, il dominio di dipendenza numerico deve contenere il dominio di dipendenza fisico: l'informazione non può propagarsi più velocemente di una cella di griglia per singolo passo temporale.

---

## 3.2 Integrazione Numerica di ODE: Runge-Kutta (RK4) e Velocity Verlet

Consideriamo un problema ai valori iniziali $\frac{d\mathbf{y}}{dt} = \mathbf{f}(t, \mathbf{y})$ con $\mathbf{y}(t_0) = \mathbf{y}_0$.

### Metodo di Runge-Kutta al 4° Ordine (RK4)
Lo schema **RK4** è lo standard di riferimento per sistemi dinamici generali non rigidi (*non-stiff*). Ha errore di troncamento locale $\mathcal{O}(h^5)$ e globale $\mathcal{O}(h^4)$:

$$\begin{aligned}
\mathbf{k}_1 &= \mathbf{f}(t_n, \mathbf{y}_n) \\
\mathbf{k}_2 &= \mathbf{f}\left(t_n + \frac{h}{2}, \mathbf{y}_n + \frac{h}{2}\mathbf{k}_1\right) \\
\mathbf{k}_3 &= \mathbf{f}\left(t_n + \frac{h}{2}, \mathbf{y}_n + \frac{h}{2}\mathbf{k}_2\right) \\
\mathbf{k}_4 &= \mathbf{f}(t_n + h, \mathbf{y}_n + h\mathbf{k}_3) \\
\mathbf{y}_{n+1} &= \mathbf{y}_n + \frac{h}{6}\left(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4\right)
\end{aligned}$$

### Integratori Simplettici: Velocity Verlet
Nei sistemi Hamiltoniani conservativi (dinamica molecolare, meccanica celeste a lungo termine), RK4 introduce una lenta **deriva secolare dell'energia** perché non conserva la forma simplettica nello spazio delle fasi. L'integratore **Velocity Verlet** (ordine $\mathcal{O}(h^2)$, reversibile nel tempo e simplettico) mantiene l'energia limitata per milioni di orbite con una sola valutazione della forza $\mathbf{a}(\mathbf{x}) = \mathbf{F}(\mathbf{x})/m$ per passo:

$$\begin{aligned}
\mathbf{x}_{n+1} &= \mathbf{x}_n + \mathbf{v}_n h + \frac{1}{2}\mathbf{a}_n h^2 \\
\mathbf{a}_{n+1} &= \frac{\mathbf{F}(\mathbf{x}_{n+1})}{m} \\
\mathbf{v}_{n+1} &= \mathbf{v}_n + \frac{1}{2}(\mathbf{a}_n + \mathbf{a}_{n+1}) h
\end{aligned}$$

| Integratore | Ordine Globale | Valutazioni di $\mathbf{f}$ per passo | Simplettico (Energia) | Uso Ottimale |
| :--- | :---: | :---: | :---: | :--- |
| **Eulero Esplicito** | $\mathcal{O}(h)$ | 1 | No (energia diverge) | Solo didattico |
| **RK4** | $\mathcal{O}(h^4)$ | 4 | No (deriva lenta) | Controllo, circuiti, ODE generiche |
| **Velocity Verlet** | $\mathcal{O}(h^2)$ | 1 | **Sì** (oscilla senza deriva) | Dinamica molecolare, N-body, giochi |
| **BDF / Radau (Implicito)** | $\mathcal{O}(h^k)$ | Sistema non lineare | No (A-stabile) | Sistemi *stiff* (chimica, circuiti SPICE) |

---

## 3.3 Metodo alle Differenze Finite (FDM) per PDE

Il metodo FDM sostituisce le derivate continue su una griglia regolare ($x_i = i\Delta x$, $t_n = n\Delta t$) con rapporti incrementali ottenuti da sviluppi di Taylor:

$$\frac{\partial u}{\partial x} \approx \frac{u_{i+1} - u_{i-1}}{2\Delta x} + \mathcal{O}(\Delta x^2), \qquad \frac{\partial^2 u}{\partial x^2} \approx \frac{u_{i+1} - 2u_i + u_{i-1}}{\Delta x^2} + \mathcal{O}(\Delta x^2)$$

### Esempio: Equazione del Calore 1D ($\frac{\partial u}{\partial t} = \alpha \frac{\partial^2 u}{\partial x^2}$)
- **Schema FTCS (Esplicito)**:
  $$u_i^{n+1} = u_i^n + r (u_{i+1}^n - 2u_i^n + u_{i-1}^n), \qquad r = \frac{\alpha \Delta t}{\Delta x^2}$$
  L'analisi di stabilità di Von Neumann dimostra che FTCS è stabile solo per $r \le \frac{1}{2}$ (vincolo quadratico severo $\Delta t \propto \Delta x^2$).
- **Schema di Crank-Nicolson (Semi-Implicito)**: media tra passo $n$ e passo $n+1$; è **incondizionatamente stabile** per ogni $\Delta t$ e accurato al secondo ordine sia in spazio che in tempo $\mathcal{O}(\Delta t^2 + \Delta x^2)$, richiedendo la risoluzione di un sistema lineare tridiagonale (algoritmo di Thomas in $\mathcal{O}(N)$).

---

## 3.4 Metodo agli Elementi Finiti (FEM — Finite Element Method)

Quando la geometria del dominio $\Omega$ è complessa (un motore, una protesi, un ponte), le griglie strutturate FDM diventano inadatte. Il **FEM** opera su mesh non strutturate (triangoli/tetraedri) partendo dalla **formulazione debole (variazionale)** della PDE.

### Pipeline del Metodo FEM (Formulazione di Galerkin)

```mermaid
graph LR
    A["PDE in Forma Forte (es. -∇·(k∇u) = f)"] --> B["Forma Debole (Integrazione per parti)"]
    B --> C["Discretizzazione su Mesh (Funzioni di forma φ_i)"]
    C --> D["Assemblaggio Matrice di Rigidezza K e Vettore F"]
    D --> E["Imposizione Condizioni al Contorno & Risoluzione K u = F"]
```

Consideriamo l'equazione di Poisson 1D $-u''(x) = f(x)$ su $[0, L]$ con $u(0) = u(L) = 0$:
1. **Forma debole**: moltiplichiamo per una funzione test $v(x)$ nulla ai bordi e integriamo per parti:
   $$\int_0^L u'(x) v'(x)\, dx = \int_0^L f(x) v(x)\, dx$$
2. **Approssimazione di Galerkin**: esprimiamo $u(x) \approx \sum_{j=1}^N u_j \phi_j(x)$, dove $\phi_j(x)$ sono le **funzioni di forma** (es. funzioni "a tenda" lineari a tratti, nulle ovunque tranne sugli elementi adiacenti al nodo $j$).
3. **Sistema lineare algebrico**: scegliendo $v = \phi_i$ otteniamo $\mathbf{K}\mathbf{u} = \mathbf{F}$, dove:
   $$K_{ij} = \int_0^L \phi_i'(x) \phi_j'(x)\, dx \quad (\text{Matrice di Rigidezza, sparsa e simmetrica}), \qquad F_i = \int_0^L f(x)\phi_i(x)\, dx$$
   La sparsità di $\mathbf{K}$ consente di risolvere sistemi con milioni di gradi di libertà mediante metodi iterativi come il **Gradiente Coniugato (CG)** precondizionato.

---

## 3.5 Metodi Monte Carlo e Algoritmo di Metropolis-Hastings

I metodi **Monte Carlo** usano il campionamento casuale per calcolare integrali ad alta dimensionalità o simulare sistemi stocastici/termodinamici.

### Integrazione Monte Carlo
Per stimare $I = \int_\Omega f(\mathbf{x})\, d\mathbf{x}$ in dimensione $d$ usando $N$ punti uniformi $\mathbf{x}_k \in \Omega$:

$$I_N = \frac{\text{Vol}(\Omega)}{N} \sum_{k=1}^N f(\mathbf{x}_k), \qquad \sigma(I_N) \propto \frac{1}{\sqrt{N}}$$

A differenza delle quadrature deterministiche (il cui errore peggiora esponenzialmente con $d$, *curse of dimensionality*), la convergenza $\mathcal{O}(N^{-1/2})$ è **indipendente dalla dimensione $d$**. La varianza può essere drasticamente ridotta con l'**Importance Sampling** (campionando $\mathbf{x}_k$ da una distribuzione $p(\mathbf{x}) \propto |f(\mathbf{x})|$).

### Catene di Markov (MCMC) e Metropolis-Hastings
In meccanica statistica (es. modello di Ising 2D), calcolare la funzione di partizione $Z = \sum_s e^{-\beta H(s)}$ è intrattabile ($2^{N}$ stati). L'algoritmo di **Metropolis-Hastings** genera configurazioni distribuite secondo Boltzmann $\pi(s) \propto e^{-\beta H(s)}$ senza conoscere $Z$:
1. Proponi una mossa locale $s \to s'$ (es. *flip* di uno spin) con variazione di energia $\Delta E = H(s') - H(s)$.
2. Accetta la mossa con probabilità:
   $$P_{\text{acc}}(s \to s') = \min\left(1,\; e^{-\beta \Delta E}\right)$$
   (Se $\Delta E \le 0$ accetta sempre; se $\Delta E > 0$ accetta se un numero casuale $u \sim U(0,1)$ soddisfa $u < e^{-\beta \Delta E}$).

---

## 3.6 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Calcolo Real-Time e Fixed-Point su MCU**: i microcontrollori privi di FPU eseguono integratori numerici leggeri (Verlet o RK2/RK4) in aritmetica *fixed-point* (Q15/Q31) per la fusione sensoriale (quaternioni di orientamento IMU) e il controllo predittivo (MPC) a frequenze di $1 - 10\text{ kHz}$.

### Computer Graphics
- **Path Tracing Monte Carlo**: il rendering fotorealistico risolve l'**Equazione del Rendering di Kajiya** (un integrale multidimensionale su tutti i cammini luminosi) tramite integrazione Monte Carlo con *Multiple Importance Sampling* (MIS) e *denoising* AI.
- **Motori Fisici Real-Time**: *Velocity Verlet* e *XPBD* (*Extended Position Based Dynamics*) alimentano la simulazione di corpi rigidi, corde e tessuti in Unity, Unreal Engine e Bullet Physics, mentre il FEM in tempo reale simula deformazioni elastiche e fratture.
