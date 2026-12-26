# Capitolo 01 — Matematica per la Fisica

> **Corso**: 01 — Matematica per la Fisica e Fisica Classica  
> **Obiettivi**: Padroneggiare il calcolo differenziale e integrale in una e più variabili, gli operatori dell'analisi vettoriale, i teoremi integrali di Gauss e Stokes, le equazioni differenziali (ODE/PDE), le trasformate di Fourier e Laplace e l'algebra tensoriale.

---

## 1. Analisi 1 e 2: Richiami Essenziali per la Fisica

### 1.1 Sviluppi di Taylor e Approssimazioni Fisiche
In fisica raramente le equazioni non lineari ammettono soluzioni analitiche esatte: lo **sviluppo di Taylor** intorno a un punto di equilibrio $x_0$ consente di linearizzare il sistema:
$$f(x) = \sum_{n=0}^{\infty} \frac{f^{(n)}(x_0)}{n!}(x - x_0)^n = f(x_0) + f'(x_0)(x - x_0) + \frac{1}{2}f''(x_0)(x - x_0)^2 + O((x - x_0)^3)$$

Sviluppi fondamentali per $|x| \ll 1$:
- $\sin x \approx x - \frac{x^3}{6}$, $\quad \cos x \approx 1 - \frac{x^2}{2}$
- $e^x \approx 1 + x + \frac{x^2}{2}$, $\quad \ln(1+x) \approx x - \frac{x^2}{2}$
- $(1+x)^\alpha \approx 1 + \alpha x + \frac{\alpha(\alpha-1)}{2}x^2$ (es. energia cinetica relativistica a basse velocità)

### 1.2 Derivate Parziali, Differenziale Totale e Regola della Catena
Dato un campo scalare $f(x, y, z)$, il **differenziale totale** misura la variazione infinitesima lungo uno spostamento $d\mathbf{r} = (dx, dy, dz)$:
$$df = \frac{\partial f}{\partial x}dx + \frac{\partial f}{\partial y}dy + \frac{\partial f}{\partial z}dz = \nabla f \cdot d\mathbf{r}$$

Se le coordinate dipendono dal tempo $t$ lungo una traiettoria $\mathbf{r}(t)$, la **regola della catena** fornisce la derivata totale temporale:
$$\frac{df}{dt} = \frac{\partial f}{\partial t} + \frac{\partial f}{\partial x}\dot{x} + \frac{\partial f}{\partial y}\dot{y} + \frac{\partial f}{\partial z}\dot{z} = \frac{\partial f}{\partial t} + (\mathbf{v} \cdot \nabla) f$$
Questa espressione è la **derivata materiale** (o sostanziale) fondamentale in meccanica dei fluidi.

### 1.3 Integrali Multipli e Cambi di Coordinate (Jacobiano)
Nel passaggio da coordinate cartesiane $(x,y,z)$ a curvilinee $(u,v,w)$, l'elemento di volume si trasforma tramite il determinante della matrice Jacobiana $J$:
$$dV = dx\,dy\,dz = \left|\det\frac{\partial(x,y,z)}{\partial(u,v,w)}\right| du\,dv\,dw$$

| Sistema di Coordinate | Relazioni con $(x,y,z)$ | Elemento di Volume $dV$ |
| :--- | :--- | :--- |
| **Polari 2D** $(\rho, \varphi)$ | $x=\rho\cos\varphi,\; y=\rho\sin\varphi$ | $dA = \rho\,d\rho\,d\varphi$ |
| **Cilindriche** $(\rho, \varphi, z)$ | $x=\rho\cos\varphi,\; y=\rho\sin\varphi,\; z=z$ | $dV = \rho\,d\rho\,d\varphi\,dz$ |
| **Sferiche** $(r, \theta, \varphi)$ | $x=r\sin\theta\cos\varphi,\; y=r\sin\theta\sin\varphi,\; z=r\cos\theta$ | $dV = r^2\sin\theta\,dr\,d\theta\,d\varphi$ |

---

## 2. Analisi Vettoriale: Gradiente, Divergenza, Rotore e Laplaciano

Definiamo l'operatore differenziale vettoriale **nabla** in coordinate cartesiane:
$$\nabla \equiv \hat{\mathbf{i}}\frac{\partial}{\partial x} + \hat{\mathbf{j}}\frac{\partial}{\partial y} + \hat{\mathbf{k}}\frac{\partial}{\partial z}$$

### 2.1 I Quattro Operatori Fondamentali
1. **Gradiente** (da campo scalare $f$ a campo vettoriale $\nabla f$):
   $$\nabla f = \left(\frac{\partial f}{\partial x}, \frac{\partial f}{\partial y}, \frac{\partial f}{\partial z}\right)$$
   Indica direzione e verso di **massima crescita** di $f$; è ortogonale alle superfici equipotenziali $f = \text{cost}$.
2. **Divergenza** (da campo vettoriale $\mathbf{F}$ a campo scalare $\nabla \cdot \mathbf{F}$):
   $$\nabla \cdot \mathbf{F} = \frac{\partial F_x}{\partial x} + \frac{\partial F_y}{\partial y} + \frac{\partial F_z}{\partial z}$$
   Misura la **densità di sorgente** (flusso uscente per unità di volume). Un campo con $\nabla \cdot \mathbf{F} = 0$ è detto **solenoidale** (es. campo magnetico $\mathbf{B}$).
3. **Rotore** (da campo vettoriale $\mathbf{F}$ a campo vettoriale $\nabla \times \mathbf{F}$):
   $$\nabla \times \mathbf{F} = \begin{vmatrix} \hat{\mathbf{i}} & \hat{\mathbf{j}} & \hat{\mathbf{k}} \\ \partial_x & \partial_y & \partial_z \\ F_x & F_y & F_z \end{vmatrix} = \left(\frac{\partial F_z}{\partial y} - \frac{\partial F_y}{\partial z},\; \frac{\partial F_x}{\partial z} - \frac{\partial F_z}{\partial x},\; \frac{\partial F_y}{\partial x} - \frac{\partial F_x}{\partial y}\right)$$
   Misura la **circuitazione locale** (vorticità). Un campo con $\nabla \times \mathbf{F} = \mathbf{0}$ è detto **irrotazionale** (in domini semplicemente connessi, è conservativo: $\mathbf{F} = -\nabla U$).
4. **Laplaciano**:
   $$\nabla^2 f = \nabla \cdot (\nabla f) = \frac{\partial^2 f}{\partial x^2} + \frac{\partial^2 f}{\partial y^2} + \frac{\partial^2 f}{\partial z^2}$$

### 2.2 Identità Vettoriali Cruciali
- $\nabla \times (\nabla f) = \mathbf{0}$ (il rotore di un gradiente è identicamente nullo)
- $\nabla \cdot (\nabla \times \mathbf{A}) = 0$ (la divergenza di un rotore è identicamente nulla)
- $\nabla \times (\nabla \times \mathbf{F}) = \nabla(\nabla \cdot \mathbf{F}) - \nabla^2 \mathbf{F}$ (usata nella derivazione delle onde elettromagnetiche)

---

## 3. Teoremi Integrali di Gauss e Stokes

```mermaid
flowchart TD
    TFC["Teorema Fondamentale del Calcolo<br/>1D: integrale di derivata = valori al bordo"]
    GAUSS["Teorema della Divergenza (Gauss)<br/>3D Volume ↔ 2D Superficie chiusa"]
    STOKES["Teorema del Rotore (Stokes)<br/>2D Superficie aperta ↔ 1D Curva chiusa"]
    TFC --> GAUSS
    TFC --> STOKES
```

### 3.1 Teorema della Divergenza (Gauss-Ostrogradskij)
Per un volume $V$ delimitato da una superficie chiusa orientata verso l'esterno $\partial V = S$:
$$\iiint_V (\nabla \cdot \mathbf{F})\,dV = \oiint_{\partial V} \mathbf{F} \cdot \hat{\mathbf{n}}\,dS$$
**Applicazione fisica**: permette di passare dalla forma integrale alla forma differenziale della Legge di Gauss in elettrostatica ($\nabla \cdot \mathbf{E} = \rho / \varepsilon_0$) e dell'equazione di continuità ($\partial_t \rho + \nabla \cdot \mathbf{J} = 0$).

### 3.2 Teorema del Rotore (Stokes)
Per una superficie aperta orientata $S$ avente come bordo la curva chiusa $\partial S = \gamma$ (orientata secondo la regola della mano destra):
$$\iint_S (\nabla \times \mathbf{F}) \cdot \hat{\mathbf{n}}\,dS = \oint_{\partial S} \mathbf{F} \cdot d\mathbf{l}$$
**Applicazione fisica**: collega la forma integrale e differenziale della Legge di Faraday ($\nabla \times \mathbf{E} = -\partial_t \mathbf{B}$) e della Legge di Ampère-Maxwell.

> **Esempio Svolto 1.1 (Teorema della Divergenza)**  
> Calcolare il flusso del campo $\mathbf{F}(x,y,z) = (x^3, y^3, z^3)$ attraverso la sfera di raggio $R$ centrata nell'origine.  
> **Soluzione**:  
> Calcoliamo $\nabla \cdot \mathbf{F} = 3x^2 + 3y^2 + 3z^2 = 3r^2$. Usando Gauss in coordinate sferiche:
> $$\Phi = \iiint_{r \le R} 3r^2 \cdot r^2\sin\theta\,dr\,d\theta\,d\varphi = 3 \left(\int_0^{2\pi} d\varphi\right)\left(\int_0^\pi \sin\theta\,d\theta\right)\left(\int_0^R r^4\,dr\right) = 3(2\pi)(2)\frac{R^5}{5} = \frac{12\pi}{5}R^5$$

---

## 4. Equazioni Differenziali Ordinarie (ODE) e alle Derivate Parziali (PDE)

### 4.1 ODE Lineari del Secondo Ordine a Coefficienti Costanti
Forma standard (oscillatore smorzato, circuiti RLC):
$$a\ddot{x} + b\dot{x} + cx = f(t)$$
La soluzione generale è $x(t) = x_h(t) + x_p(t)$, dove $x_h$ risolve l'omogenea associata tramite l'equazione caratteristica $a\lambda^2 + b\lambda + c = 0$:
- $\Delta = b^2 - 4ac > 0$: $x_h(t) = C_1 e^{\lambda_1 t} + C_2 e^{\lambda_2 t}$ (sovrasmorzato)
- $\Delta = 0$: $x_h(t) = (C_1 + C_2 t)e^{\lambda t}$ (smorzamento critico)
- $\Delta < 0$ ($\lambda = \alpha \pm i\omega$): $x_h(t) = e^{\alpha t}(A\cos\omega t + B\sin\omega t)$ (sottosmorzato)

### 4.2 Le 3 PDE Canoniche della Fisica Matematica
| Equazione | Formula | Fenomeno Fisico |
| :--- | :--- | :--- |
| **Equazione di Laplace / Poisson** (Ellittica) | $\nabla^2 \phi = 0 \;\; / \;\; \nabla^2 \phi = -\rho/\varepsilon_0$ | Elettrostatica, gravitazione, equilibrio termico stazionario |
| **Equazione del Calore / Diffusione** (Parabolica) | $\frac{\partial T}{\partial t} = \alpha \nabla^2 T$ | Conduzione termica, diffusione molecolare |
| **Equazione delle Onde** (Iperbolica) | $\frac{\partial^2 u}{\partial t^2} = v^2 \nabla^2 u$ | Onde meccaniche, acustiche ed elettromagnetiche |

Il metodo risolutivo classico in domini regolari è la **separazione delle variabili**: si pone $u(x,t) = X(x)T(t)$, separando la PDE in due ODE accoppiate da una costante di separazione (autovalore).

---

## 5. Trasformate di Fourier e Laplace

### 5.1 Serie e Trasformata di Fourier
Ogni segnale (sufficientemente regolare) può essere decomposto in una sovrapposizione di onde armoniche (spettro in frequenza):
$$\hat{f}(\omega) = \mathcal{F}\{f(t)\} = \int_{-\infty}^{+\infty} f(t) e^{-i\omega t}\,dt, \qquad f(t) = \frac{1}{2\pi} \int_{-\infty}^{+\infty} \hat{f}(\omega) e^{i\omega t}\,d\omega$$
**Proprietà chiave**:
- Derivazione: $\mathcal{F}\{f'(t)\} = i\omega \hat{f}(\omega)$ (trasforma equazioni differenziali in equazioni algebriche!)
- Convoluzione: $\mathcal{F}\{f * g\} = \hat{f}(\omega)\hat{g}(\omega)$
- Identità di Parseval: $\int_{-\infty}^{\infty} |f(t)|^2\,dt = \frac{1}{2\pi}\int_{-\infty}^{\infty} |\hat{f}(\omega)|^2\,d\omega$ (conservazione dell'energia)
- Relazione di indeterminazione tempo-frequenza: $\Delta t \cdot \Delta \omega \ge \frac{1}{2}$

### 5.2 Trasformata di Laplace
Ideale per sistemi causali ($t \ge 0$) con condizioni iniziali assegnate (es. transitori in circuiti RC/RL/RLC):
$$F(s) = \mathcal{L}\{f(t)\} = \int_0^{\infty} f(t) e^{-st}\,dt, \qquad s \in \mathbb{C}$$
Proprietà della derivata:
$$\mathcal{L}\{f'(t)\} = sF(s) - f(0^+), \qquad \mathcal{L}\{f''(t)\} = s^2 F(s) - sf(0^+) - f'(0^+)$$

---

## 6. Algebra Tensoriale e Notazione Indiciale di Einstein

### 6.1 Convenzione di Somma di Einstein
Quando un indice appare ripetuto una volta in alto (controvariante) e una in basso (covariante) — o due volte in basso in spazio euclideo $\mathbb{R}^3$ — si sottintende la sommatoria:
$$\mathbf{a} \cdot \mathbf{b} = a_i b_i \equiv \sum_{i=1}^3 a_i b_i$$

Due tensori isotropi fondamentali in $\mathbb{R}^3$:
- **Delta di Kronecker**: $\delta_{ij} = 1$ se $i=j$, $0$ altrimenti.
- **Simbolo di Levi-Civita**: $\varepsilon_{ijk} = +1$ per permutazioni pari di $(1,2,3)$, $-1$ per dispari, $0$ se indici ripetuti. Permette di scrivere il prodotto vettoriale e il rotore:
  $$(\mathbf{a} \times \mathbf{b})_i = \varepsilon_{ijk} a_j b_k, \qquad (\nabla \times \mathbf{F})_i = \varepsilon_{ijk} \partial_j F_k$$
  Identità fondamentale di contrazione: $\varepsilon_{ijk}\varepsilon_{imn} = \delta_{jm}\delta_{kn} - \delta_{jn}\delta_{km}$.

### 6.2 Definizione di Tensore (Legge di Trasformazione)
Un **tensore** di rango $(p, q)$ è un oggetto geometrico le cui componenti si trasformano in modo multilineare sotto un cambio di coordinate $x^\mu \to x'^\mu$:
$$T'^{\mu_1 \dots \mu_p}_{\nu_1 \dots \nu_q} = \frac{\partial x'^{\mu_1}}{\partial x^{\alpha_1}} \cdots \frac{\partial x'^{\mu_p}}{\partial x^{\alpha_p}} \frac{\partial x^{\beta_1}}{\partial x'^{\nu_1}} \cdots \frac{\partial x^{\beta_q}}{\partial x'^{\nu_q}} T^{\alpha_1 \dots \alpha_p}_{\beta_1 \dots \beta_q}$$
- Rango 0: **Scalare** (massa, temperatura, energia).
- Rango 1: **Vettore** (velocità, forza, campo elettrico).
- Rango 2: **Tensore di rango 2** (tensore d'inerzia $I_{ij}$, tensore degli sforzi $\sigma_{ij}$, tensore metrico $g_{\mu\nu}$, tensore elettromagnetico $F^{\mu\nu}$).

La forza fisica dei tensori risiede nella **covarianza**: un'equazione tensoriale vera in un sistema di riferimento è automaticamente vera in *ogni* altro sistema di riferimento.
