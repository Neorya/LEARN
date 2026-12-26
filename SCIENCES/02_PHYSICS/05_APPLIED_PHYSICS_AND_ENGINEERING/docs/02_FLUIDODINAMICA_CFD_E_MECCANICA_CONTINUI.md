# Capitolo 2 — Fluidodinamica (CFD), Aerodinamica e Meccanica dei Continui

## 2.1 Meccanica dei Continui: Tensori di Stress, Strain ed Elasticità

Nell'ipotesi del **continuo**, la materia è modellata come una distribuzione continua di massa senza discontinuità atomiche.

### Cinematica e Tensore di Deformazione (Strain)
Sia $\mathbf{u}(\mathbf{x}, t)$ il campo vettoriale di spostamento di un punto materiale. Nell'ipotesi di piccole deformazioni ($|\nabla \mathbf{u}| \ll 1$), il **tensore di deformazione infinitesima** (simmetrico, $3\times 3$) è:

$$\varepsilon_{ij} = \frac{1}{2} \left( \frac{\partial u_i}{\partial x_j} + \frac{\partial u_j}{\partial x_i} \right)$$

Gli elementi diagonali $\varepsilon_{xx}, \varepsilon_{yy}, \varepsilon_{zz}$ rappresentano allungamenti relativi (la traccia $\text{tr}(\boldsymbol{\varepsilon}) = \nabla\cdot\mathbf{u} = \frac{\Delta V}{V}$ è la dilatazione volumetrica), mentre i termini extradiagonali rappresentano le deformazioni di taglio (*shear*).

### Tensore degli Sforzi di Cauchy (Stress) ed Equilibrio
Lo stato di tensione interno in un punto è descritto dal **tensore degli sforzi di Cauchy** $\sigma_{ij}$ (simmetrico per conservazione del momento angolare: $\sigma_{ij} = \sigma_{ji}$). Il vettore trazione agente su una superficie con normale unitaria $\mathbf{n}$ è $\mathbf{t} = \boldsymbol{\sigma}\mathbf{n}$ ($t_i = \sigma_{ij} n_j$).

L'equazione locale del moto (seconda legge di Newton nel continuo) è:

$$\rho \frac{\partial^2 u_i}{\partial t^2} = \frac{\partial \sigma_{ij}}{\partial x_j} + f_i \qquad \left(\text{in forma vettoriale: } \rho \ddot{\mathbf{u}} = \nabla \cdot \boldsymbol{\sigma} + \mathbf{f}\right)$$

dove $\mathbf{f}$ è la forza di volume (es. $\rho \mathbf{g}$).

### Legge di Hooke Generalizzata e Criterio di Von Mises
Per un materiale **elastico lineare e isotropo**, la relazione costitutiva dipende da soli due parametri indipendenti (le costanti di Lamé $\lambda, \mu$, oppure il modulo di Young $E$ e il coefficiente di Poisson $\nu$):

$$\sigma_{ij} = \lambda\, \varepsilon_{kk} \delta_{ij} + 2\mu\, \varepsilon_{ij}, \qquad \lambda = \frac{E\nu}{(1+\nu)(1-2\nu)}, \quad \mu = G = \frac{E}{2(1+\nu)}$$

Per prevedere lo snervamento dei materiali duttili (metalli) in stati di sforzo 3D complessi si utilizza la **tensione equivalente di Von Mises**:

$$\sigma_{\text{vM}} = \sqrt{\frac{1}{2}\left[ (\sigma_1 - \sigma_2)^2 + (\sigma_2 - \sigma_3)^2 + (\sigma_3 - \sigma_1)^2 \right]} \le \sigma_y$$

dove $\sigma_1, \sigma_2, \sigma_3$ sono le tensioni principali (autovalori di $\boldsymbol{\sigma}$) e $\sigma_y$ è la tensione di snervamento uniassiale.

---

## 2.2 Fluidodinamica: Equazioni di Navier-Stokes

Un fluido newtoniano ha un tensore degli sforzi viscosi proporzionale al tensore velocità di deformazione: $\tau_{ij} = \mu \left(\frac{\partial v_i}{\partial x_j} + \frac{\partial v_j}{\partial x_i}\right)$.

### Equazione di Continuità e Equazioni di Navier-Stokes
Adottando la descrizione **Euleriana** con derivata materiale $\frac{D}{Dt} = \frac{\partial}{\partial t} + (\mathbf{v}\cdot\nabla)$:

1. **Conservazione della massa (continuità)**:
   $$\frac{\partial \rho}{\partial t} + \nabla \cdot (\rho \mathbf{v}) = 0 \quad \xrightarrow{\text{incomprimibile }(\rho=\text{cost})} \quad \nabla \cdot \mathbf{v} = 0$$

2. **Conservazione della quantità di moto (Navier-Stokes per fluido incomprimibile newtoniano)**:
   $$\rho \left( \frac{\partial \mathbf{v}}{\partial t} + (\mathbf{v} \cdot \nabla)\mathbf{v} \right) = -\nabla p + \mu \nabla^2 \mathbf{v} + \rho \mathbf{g}$$

Nel caso di fluido ideale ($\mu = 0$), stazionario e incomprimibile lungo una linea di flusso si recupera l'**equazione di Bernoulli**:

$$p + \frac{1}{2}\rho v^2 + \rho g z = \text{costante}$$

### Numeri Adimensionali Fondamentali

| Numero Adimensionale | Formula | Significato Fisico | Regimi Caratteristici |
| :--- | :---: | :--- | :--- |
| **Reynolds ($Re$)** | $Re = \frac{\rho v L}{\mu} = \frac{v L}{\nu}$ | Rapporto forze inerziali / forze viscose | Tubo: laminare ($Re < 2300$), turbolento ($Re > 4000$) |
| **Mach ($Ma$)** | $Ma = \frac{v}{c_s}$ | Rapporto velocità fluido / velocità del suono | Incomprimibile ($Ma < 0.3$), transonico ($\sim 1$), supersonico ($> 1$) |
| **Strouhal ($St$)** | $St = \frac{f L}{v}$ | Frequenza di distacco dei vortici (scia di von Kármán) | Cilindro: $St \approx 0.2$ |
| **Prandtl ($Pr$)** | $Pr = \frac{\nu}{\alpha_{\text{th}}}$ | Diffusività quantità di moto / diffusività termica | Aria: $0.71$; Acqua: $\sim 7$ |

---

## 2.3 Strato Limite, Turbolenza e Modelli CFD

### Strato Limite di Prandtl
Ad alti numeri di Reynolds, gli effetti viscosi restano confinati in una sottile regione adiacente alle pareti solide (**strato limite**), dove la velocità cresce da $0$ (condizione di *no-slip*) fino al $99\%$ della velocità esterna $U_\infty$.
Per una lastra piana in regime laminare (**soluzione di Blasius**), lo spessore dello strato limite cresce come:

$$\delta(x) \approx \frac{5.0\, x}{\sqrt{Re_x}}, \qquad Re_x = \frac{U_\infty x}{\nu}$$

Quando il gradiente di pressione è avverso ($\frac{dp}{dx} > 0$), lo strato limite può staccarsi dalla superficie (**separazione del flusso**), generando una scia vorticosa a bassa pressione che fa aumentare drasticamente la resistenza di forma (es. stallo aerodinamico).

### Turbolenza e Cascata Energetica di Kolmogorov
La turbolenza è un moto 3D caotico, rotazionale e multiscala. L'energia cinetica viene iniettata alle grandi scale $L$ e trasferita verso scale sempre più piccole senza dissipazione (spettro di energia $E(k) \propto \varepsilon^{2/3} k^{-5/3}$) fino alla **scala di Kolmogorov** $\eta = (\nu^3 / \varepsilon)^{1/4}$, dove la viscosità la dissipa in calore.

In **CFD (Computational Fluid Dynamics)** esistono tre grandi livelli di simulazione:

```mermaid
graph LR
    DNS["DNS (Direct Numerical Simulation): Risolve tutte le scale fino a η — Costo ~ Re³"]
    LES["LES (Large Eddy Simulation): Risolve i grandi vortici, modella le piccole scale"]
    RANS["RANS (Reynolds-Averaged NS, es. k-ε, k-ω SST): Media temporale — Standard industriale"]
    DNS --- LES --- RANS
```

---

## 2.4 Aerodinamica: Portanza, Resistenza e Profili Alari

Un profilo alare immerso in una corrente di velocità $U_\infty$ genera due forze aerodinamiche: la **portanza** ($L$, perpendicolare al flusso) e la **resistenza** ($D$, parallela al flusso):

$$L = \frac{1}{2} \rho U_\infty^2 S C_L(\alpha), \qquad D = \frac{1}{2} \rho U_\infty^2 S C_D(\alpha)$$

dove $S$ è la superficie alare e $\alpha$ è l'angolo d'attacco.

- **Teorema di Kutta-Joukowski**: per un flusso potenziale 2D attorno a un profilo, la portanza per unità di apertura alare è proporzionale alla **circolazione** $\Gamma = \oint \mathbf{v}\cdot d\mathbf{l}$:
  $$L' = \rho U_\infty \Gamma$$
  La **condizione di Kutta** impone che il flusso lasci dolcemente il bordo d'uscita affilato, fissando univocamente il valore di $\Gamma$.
- **Resistenza indotta (3D)**: su un'ala finita di allungamento $AR = b^2 / S$, i vortici d'estremità alare generano un *downwash* e una resistenza indotta $C_{D,i} = \frac{C_L^2}{\pi e AR}$ (minimizzata tramite *winglet*).

---

## 2.5 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Avionica per Droni (UAV) e Sensori Pitot**: i flight controller embedded (PX4, ArduPilot) misurano la velocità all'aria (*airspeed*) tramite tubi di Pitot collegati a sensori MEMS di pressione differenziale sfruttando Bernoulli: $v = \sqrt{\frac{2(p_{\text{tot}} - p_{\text{stat}})}{\rho}}$.
- **Manutenzione Predittiva Strutturale (SHM)**: estensimetri (*strain gauge*) a ponte di Wheatstone collegati a nodi IoT misurano in tempo reale $\varepsilon_{ij}$ su ponti, pale eoliche e telai per prevenire la fatica meccanica oltre il limite di Von Mises.

### Computer Graphics
- **Simulazione Fluidi Real-Time (*Stable Fluids* di Jos Stam e SPH)**: i motori grafici e gli effetti visivi (Houdini, Blender Mantaflow, Unreal Niagara) risolvono le equazioni di Navier-Stokes incomprimibili su griglie Euleriane tramite **proiezione di Helmholtz-Hodge** (risolvendo l'equazione di Poisson per la pressione per imporre $\nabla\cdot\mathbf{v} = 0$) oppure con metodi particellari lagrangiani **SPH** (*Smoothed Particle Hydrodynamics*).
- **Corpi Deformabili e Tessuti**: i motori fisici simulano la meccanica dei continui iperelastica (Neo-Hookean / St. Venant-Kirchhoff) calcolando il gradiente di deformazione $\mathbf{F} = \mathbf{I} + \nabla\mathbf{u}$ su mesh tetraedriche.
