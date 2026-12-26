# Capitolo 3 — Chimica Quantistica e Computazionale

La chimica quantistica applica i principi della meccanica quantistica alla struttura elettronica e alla reattività delle molecole. La chimica computazionale traduce queste equazioni in algoritmi numerici per predire geometrie, spettri, barriere di attivazione e dinamiche macromolecolari.

---

## 1. Equazione di Schrödinger Molecolare

In unità atomiche ($\hbar = m_e = e = 4\pi\varepsilon_0 = 1$), l'equazione di Schrödinger indipendente dal tempo per un sistema molecolare con $N$ elettroni (coordinate $\mathbf{r}_i$) e $M$ nuclei (coordinate $\mathbf{R}_A$, masse $M_A$, cariche $Z_A$) è:
$$\hat{H}\Psi(\mathbf{r}, \mathbf{R}) = E\Psi(\mathbf{r}, \mathbf{R})$$
L'operatore Hamiltoniano molecolare non relativistico si scompone in cinque termini:
$$\hat{H} = \underbrace{-\frac{1}{2}\sum_{i=1}^N \nabla_i^2}_{\hat{T}_e} \underbrace{-\sum_{A=1}^M \frac{1}{2M_A}\nabla_A^2}_{\hat{T}_N} \underbrace{-\sum_{i=1}^N \sum_{A=1}^M \frac{Z_A}{r_{iA}}}_{\hat{V}_{eN}} + \underbrace{\sum_{i=1}^N \sum_{j>i}^N \frac{1}{r_{ij}}}_{\hat{V}_{ee}} + \underbrace{\sum_{A=1}^M \sum_{B>A}^M \frac{Z_A Z_B}{R_{AB}}}_{\hat{V}_{NN}}$$

---

## 2. Approssimazione di Born-Oppenheimer

Poiché i nuclei sono migliaia di volte più massivi degli elettroni ($M_p / m_e \approx 1836$), gli elettroni si adattano istantaneamente a ogni spostamento nucleare. L'**approssimazione di Born-Oppenheimer (BO)** fattorizza la funzione d'onda totale in una parte elettronica (dipendente parametricamente da $\mathbf{R}$) e una parte nucleare:
$$\Psi(\mathbf{r}, \mathbf{R}) \approx \psi_{\text{el}}(\mathbf{r}; \mathbf{R})\,\chi_{\text{nuc}}(\mathbf{R})$$

1. **Equazione elettronica** (a nuclei fissi, $\hat{T}_N = 0$, $\hat{V}_{NN} = \text{cost}$):
$$\hat{H}_{\text{el}}\psi_{\text{el}}(\mathbf{r}; \mathbf{R}) = E_{\text{el}}(\mathbf{R})\psi_{\text{el}}(\mathbf{r}; \mathbf{R}), \qquad \hat{H}_{\text{el}} = \hat{T}_e + \hat{V}_{eN} + \hat{V}_{ee}$$
2. **Superficie di Energia Potenziale (PES)**:
$$U(\mathbf{R}) = E_{\text{el}}(\mathbf{R}) + V_{NN}(\mathbf{R})$$
I **minimi** sulla PES corrispondono a reagenti, intermedi e prodotti stabili; i **punti di sella del 1° ordine** (un solo autovalore negativo della matrice Hessiana) corrispondono agli **stati di transizione (TS)**.

---

## 3. Principio Variazionale e Metodo Hartree-Fock (HF)

### 3.1 Principio Variazionale
Per qualsiasi funzione d'onda di prova normalizzata $\tilde{\psi}$:
$$E[\tilde{\psi}] = \frac{\langle \tilde{\psi} | \hat{H}_{\text{el}} | \tilde{\psi} \rangle}{\langle \tilde{\psi} | \tilde{\psi} \rangle} \ge E_0$$
dove $E_0$ è l'energia esatta dello stato fondamentale.

### 3.2 Determinante di Slater e Antisimetria
Per soddisfare il principio di esclusione di Pauli (antisimmetria allo scambio di due fermioni), la funzione d'onda a $N$ elettroni nel metodo **Hartree-Fock** è approssimata da un singolo **determinante di Slater** di spin-orbitali $\{\phi_i(\mathbf{x})\}$:
$$\Psi_{\text{HF}}(\mathbf{x}_1, \dots, \mathbf{x}_N) = \frac{1}{\sqrt{N!}} \begin{vmatrix} \phi_1(\mathbf{x}_1) & \phi_2(\mathbf{x}_1) & \cdots & \phi_N(\mathbf{x}_1) \\ \phi_1(\mathbf{x}_2) & \phi_2(\mathbf{x}_2) & \cdots & \phi_N(\mathbf{x}_2) \\ \vdots & \vdots & \ddots & \vdots \\ \phi_1(\mathbf{x}_N) & \phi_2(\mathbf{x}_N) & \cdots & \phi_N(\mathbf{x}_N) \end{vmatrix}$$

### 3.3 Equazioni di Hartree-Fock e Ciclo SCF (Self-Consistent Field)
Minimizzando $E_{\text{HF}}$ rispetto agli spin-orbitali si ottengono le equazioni agli autovalori dell'**operatore di Fock** $\hat{f}$:
$$\hat{f}(1)\phi_i(1) = \varepsilon_i \phi_i(1), \qquad \hat{f}(1) = \hat{h}(1) + \sum_{j=1}^N \left[\hat{J}_j(1) - \hat{K}_j(1)\right]$$
dove:
- $\hat{h}(1) = -\frac{1}{2}\nabla_1^2 - \sum_A \frac{Z_A}{r_{1A}}$ è l'Hamiltoniano monoelettronico;
- $\hat{J}_j$ è l'**operatore di Coulomb** (repulsione elettrostatica media tra elettroni);
- $\hat{K}_j$ è l'**operatore di scambio** (puramente quantistico, dovuto all'antisimmetria).

Espandendo gli orbitali molecolari su un **basis set** di funzioni atomiche Gaussiane (GTO, es. `6-31G*`, `cc-pVTZ`), $\phi_i = \sum_\mu C_{\mu i} \chi_\mu$, si ottengono le **equazioni matriciali di Roothaan-Hall**:
$$\mathbf{F}\mathbf{C} = \mathbf{S}\mathbf{C}\boldsymbol{\varepsilon}$$
risolte iterativamente (**SCF**) perché la matrice di Fock $\mathbf{F}$ dipende dai coefficienti $\mathbf{C}$ stessi.

> **Limite di Hartree-Fock — Energia di Correlazione**: HF tratta la repulsione interelettronica in campo medio e trascura la **correlazione elettronica** dinamica (moto istantaneo correlato di elettroni di spin opposto):
> $$E_{\text{corr}} = E_{\text{esatta}} - E_{\text{HF}} < 0$$
> I metodi *post-HF* (MP2, CCSD(T) — "gold standard" della chimica quantistica) recuperano $E_{\text{corr}}$, ma con costi computazionali elevati ($O(N^5)$ per MP2, $O(N^7)$ per CCSD(T)).

---

## 4. DFT — Density Functional Theory (Teoria del Funzionale della Densità)

La **DFT** è oggi il metodo più utilizzato in chimica computazionale e scienza dei materiali perché include la correlazione elettronica a un costo computazionale simile ad Hartree-Fock ($O(N^3)\text{--}O(N^4)$). Invece della funzione d'onda a $3N$ coordinate spaziali $\Psi(\mathbf{r}_1, \dots, \mathbf{r}_N)$, la variabile fondamentale è la **densità elettronica** $\rho(\mathbf{r})$, funzione di sole **3 coordinate spaziali**:
$$\rho(\mathbf{r}) = N \int \dots \int |\Psi(\mathbf{x}_1, \dots, \mathbf{x}_N)|^2 \,ds_1 d\mathbf{x}_2 \dots d\mathbf{x}_N$$

### 4.1 Teoremi di Hohenberg-Kohn (1964)
1. **Primo Teorema (Esistenza)**: Il potenziale esterno $v_{\text{ext}}(\mathbf{r})$ (e quindi l'Hamiltoniano e tutte le proprietà dello stato fondamentale) è univocamente determinato (a meno di una costante additiva) dalla densità elettronica dello stato fondamentale $\rho_0(\mathbf{r})$. L'energia è un funzionale della densità:
$$E[\rho] = F_{\text{HK}}[\rho] + \int \rho(\mathbf{r})v_{\text{ext}}(\mathbf{r})\,d\mathbf{r}$$
2. **Secondo Teorema (Principio Variazionale)**: La densità esatta dello stato fondamentale $\rho_0(\mathbf{r})$ minimizza il funzionale energia: $E[\rho] \ge E[\rho_0] = E_0$.

### 4.2 Formalismo di Kohn-Sham (1965)
Poiché il funzionale esatto dell'energia cinetica $T[\rho]$ non è noto, Kohn e Sham introdussero un sistema fittizio di $N$ elettroni **non interagenti** aventi la stessa densità $\rho(\mathbf{r}) = \sum_{i=1}^N |\phi_i^{\text{KS}}(\mathbf{r})|^2$ del sistema reale:
$$E_{\text{KS}}[\rho] = T_s[\{\phi_i\}] + J[\rho] + \int \rho(\mathbf{r})v_{\text{ext}}(\mathbf{r})\,d\mathbf{r} + E_{xc}[\rho]$$
dove $E_{xc}[\rho]$ è il **funzionale di scambio-correlazione** (che racchiude tutta la fisica non classica e la correzione all'energia cinetica $T - T_s$). Le **equazioni di Kohn-Sham** risultano:
$$\left[-\frac{1}{2}\nabla^2 + v_{\text{ext}}(\mathbf{r}) + v_H(\mathbf{r}) + v_{xc}(\mathbf{r})\right]\phi_i^{\text{KS}}(\mathbf{r}) = \varepsilon_i^{\text{KS}}\phi_i^{\text{KS}}(\mathbf{r}), \qquad v_{xc}(\mathbf{r}) = \frac{\delta E_{xc}[\rho]}{\delta \rho(\mathbf{r})}$$

### 4.3 La Scala di Giacobbe (Jacob's Ladder) dei Funzionali DFT

```mermaid
flowchart BT
    L1["1. LDA — Local Density Approximation: E_xc[ρ]"] --> L2["2. GGA — Generalized Gradient (PBE, BLYP): E_xc[ρ, ∇ρ]"]
    L2 --> L3["3. meta-GGA (SCAN, TPSS, M06-L): E_xc[ρ, ∇ρ, τ]"]
    L3 --> L4["4. Ibridi (B3LYP, PBE0, ωB97X-D): + % Scambio Esatto HF"]
    L4 --> L5["5. Doppi Ibridi (B2PLYP): + Correlazione MP2 su orbitali virtuali"]
```

| Classe | Esempi Celebri | Dipendenza | Pro / Contro Tipici |
| :--- | :--- | :--- | :--- |
| **LDA** | SVWN | $\rho(\mathbf{r})$ | Veloce; sovrastima energie di legame (*overbinding*) |
| **GGA** | PBE, BLYP | $\rho, \nabla\rho$ | Ottimo per solidi e superfici metalliche; sottostima band gap e barriere |
| **meta-GGA** | SCAN, M06-L | $\rho, \nabla\rho, \tau$ | Migliore descrizione di interazioni deboli e termochimica |
| **Ibridi** | B3LYP, PBE0, $\omega$B97X-D | GGA + $a E_x^{\text{HF}}$ | Standard aureo per chimica organica/inorganica molecolare (es. B3LYP = 20% HF); con correzione D3/D4 include dispersione di London |

---

## 5. Dinamica Molecolare (MD)

Per sistemi con $10^4\text{--}10^6$ atomi (proteine in acqua, membrane, polimeri), la chimica quantistica è troppo costosa. La **Dinamica Molecolare classica (MD)** integra numericamente le equazioni del moto di Newton:
$$m_i \frac{d^2 \mathbf{r}_i}{dt^2} = \mathbf{F}_i = -\nabla_i V_{\text{FF}}(\mathbf{r}_1, \dots, \mathbf{r}_N)$$

### 5.1 Campi di Forza (Force Fields: AMBER, CHARMM, OPLS, GROMOS)
L'energia potenziale classica $V_{\text{FF}}$ somma termini di legame (*bonded*) e non di legame (*non-bonded*):
$$V_{\text{FF}} = \sum_{\text{legami}} k_r(r - r_0)^2 + \sum_{\text{angoli}} k_\theta(\theta - \theta_0)^2 + \sum_{\text{diedri}} \frac{V_n}{2}[1 + \cos(n\phi - \gamma)] + \sum_{i<j} \left\{ 4\varepsilon_{ij}\left[\left(\frac{\sigma_{ij}}{r_{ij}}\right)^{12} - \left(\frac{\sigma_{ij}}{r_{ij}}\right)^6\right] + \frac{q_i q_j}{4\pi\varepsilon_0 r_{ij}} \right\}$$

### 5.2 Integratori e Ensemble Statistici
- **Algoritmo di Velocity-Verlet** (simplettico, reversibile nel tempo, passo temporale tipico $\Delta t = 1\text{--}2\text{ fs}$):
$$\mathbf{r}(t + \Delta t) = \mathbf{r}(t) + \mathbf{v}(t)\Delta t + \frac{1}{2}\mathbf{a}(t)\Delta t^2, \qquad \mathbf{v}(t + \Delta t) = \mathbf{v}(t) + \frac{1}{2}[\mathbf{a}(t) + \mathbf{a}(t + \Delta t)]\Delta t$$
- **Ensemble statistici**:
  - **NVE** (microcanonico): energia totale costante.
  - **NVT** (canonico): temperatura controllata con termostati (Nosé-Hoover, Langevin, Bussi-Donadio-Parrinello).
  - **NPT** (isotermo-isobaro): pressione controllata con barostati (Parrinello-Rahman, Berendsen), il più aderente alle condizioni di laboratorio.
- **Dinamica Molecolare Ab Initio (AIMD / Car-Parrinello)**: le forze $\mathbf{F}_i$ vengono calcolate *on-the-fly* tramite DFT, permettendo di simulare rottura e formazione di legami chimici.

---

## 6. Esempio Numerico Svolto

**Problema**: Un calcolo DFT (B3LYP-D3/def2-TZVP) su una reazione di isomerizzazione $\text{A} \to \text{B}$ fornisce le seguenti energie libere elettroniche + correzioni termiche (in Hartree, $1\text{ Ha} = 2625.5\text{ kJ mol}^{-1}$) a $298.15\text{ K}$:
- $G(\text{A}) = -232.45120\text{ Ha}$
- $G(\text{TS}) = -232.42010\text{ Ha}$
- $G(\text{B}) = -232.46380\text{ Ha}$

Calcolare $\Delta^\ddagger G^\circ$, $\Delta_r G^\circ$ in $\text{kJ mol}^{-1}$ e la costante cinetica $k$ a $298.15\text{ K}$ tramite l'equazione di Eyring ($\kappa = 1$).

**Svolgimento:**
1. **Barriera di attivazione**:
$$\Delta^\ddagger G^\circ = [G(\text{TS}) - G(\text{A})] \times 2625.5 = (0.03110) \times 2625.5 = +81.65\text{ kJ mol}^{-1}$$
2. **Energia libera di reazione**:
$$\Delta_r G^\circ = [G(\text{B}) - G(\text{A})] \times 2625.5 = (-0.01260) \times 2625.5 = -33.08\text{ kJ mol}^{-1}$$
(Reazione termodinamicamente spontanea / esoergonica.)
3. **Costante cinetica (Eyring)**:
$$\frac{k_B T}{h} = \frac{1.38065 \times 10^{-23} \times 298.15}{6.62607 \times 10^{-34}} = 6.212 \times 10^{12}\text{ s}^{-1}$$
$$k = 6.212 \times 10^{12} \cdot \exp\left(-\frac{81650}{8.3145 \times 298.15}\right) = 6.212 \times 10^{12} \cdot e^{-32.937} \approx 3.1 \times 10^{-2}\text{ s}^{-1}$$
La reazione avviene comodamente a temperatura ambiente con un tempo di dimezzamento $t_{1/2} = \ln 2 / k \approx 22\text{ s}$.
