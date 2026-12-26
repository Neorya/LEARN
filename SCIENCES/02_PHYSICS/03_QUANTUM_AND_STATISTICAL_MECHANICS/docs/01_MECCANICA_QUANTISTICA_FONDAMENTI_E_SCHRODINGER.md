# Capitolo 01 — Meccanica Quantistica: Fondamenti ed Equazione di Schrödinger

> **Corso**: 03 — Meccanica Quantistica e Meccanica Statistica  
> **Obiettivi**: Comprendere la crisi della fisica classica, la funzione d'onda e l'interpretazione di Born, risolvere l'equazione di Schrödinger in 1D (buche di potenziale, effetto tunnel) e padroneggiare l'oscillatore armonico quantistico con il metodo algebrico degli operatori di scala.

---

## 1. La Crisi della Fisica Classica (1900–1925)

| Fenomeno | Fallimento Classico | Soluzione Quantistica |
| :--- | :--- | :--- |
| **Radiazione di Corpo Nero** | Catastrofe ultravioletta di Rayleigh-Jeans ($I \propto \nu^2 T$) | **Planck (1900)**: quanti di energia $E = nh\nu$ ($h = 6.626\times 10^{-34}\,\text{J}\cdot\text{s}$) |
| **Effetto Fotoelettrico** | Emissione dipendente dall'intensità, nessuna soglia in frequenza | **Einstein (1905)**: fotoni di energia $E = h\nu$, $K_{\max} = h\nu - W_0$ |
| **Effetto Compton (1923)** | Scattering classico di Thomson non cambia $\lambda$ | Fotone con impulso $p = h/\lambda$: $\Delta\lambda = \frac{h}{m_e c}(1 - \cos\theta)$ |
| **Stabilità Atomica e Spettri** | Elettrone accelerato collasserebbe sul nucleo in $\sim 10^{-11}\,\text{s}$ | **Bohr (1913)**: $L = n\hbar$, $E_n = -\frac{13.6\,\text{eV}}{n^2}$ |
| **Dualismo Onda-Particella** | Onde e particelle categorie distinte | **de Broglie (1924)**: $\lambda = \frac{h}{p}$, $\mathbf{p} = \hbar\mathbf{k}$, $E = \hbar\omega$ |

---

## 2. Funzione d'Onda ed Equazione di Schrödinger

Lo stato di una particella di massa $m$ in un potenziale $V(\mathbf{r}, t)$ è completamente descritto dalla **funzione d'onda complessa** $\psi(\mathbf{r}, t) \in L^2(\mathbb{R}^3)$.

- **Interpretazione Probabilistica di Born**: $|\psi(\mathbf{r}, t)|^2\,d^3r$ è la densità di probabilità di trovare la particella nell'elemento di volume $d^3r$ al tempo $t$, con condizione di normalizzazione $\int_{\mathbb{R}^3} |\psi(\mathbf{r},t)|^2\,d^3r = 1$.

### 2.1 Equazione di Schrödinger Dipendente dal Tempo (TDSE)
$$i\hbar \frac{\partial \psi(\mathbf{r}, t)}{\partial t} = \hat{H}\psi(\mathbf{r}, t) = \left(-\frac{\hbar^2}{2m}\nabla^2 + V(\mathbf{r}, t)\right)\psi(\mathbf{r}, t)$$
La TDSE implica la conservazione locale della probabilità $\frac{\partial \rho}{\partial t} + \nabla \cdot \mathbf{j} = 0$, dove $\rho = |\psi|^2$ e la corrente di probabilità è $\mathbf{j} = \frac{\hbar}{2mi}(\psi^*\nabla\psi - \psi\nabla\psi^*)$.

### 2.2 Stati Stazionari ed Equazione Indipendente dal Tempo (TISE)
Se $V(\mathbf{r})$ non dipende dal tempo, separando le variabili $\psi(\mathbf{r}, t) = \phi(\mathbf{r})e^{-iEt/\hbar}$ si ottiene il problema agli autovalori dell'Hamiltoniana (TISE):
$$\hat{H}\phi(\mathbf{r}) = E\phi(\mathbf{r}) \implies -\frac{\hbar^2}{2m}\nabla^2\phi(\mathbf{r}) + V(\mathbf{r})\phi(\mathbf{r}) = E\phi(\mathbf{r})$$
La soluzione generale della TDSE è la sovrapposizione lineare $\psi(\mathbf{r}, t) = \sum_n c_n \phi_n(\mathbf{r}) e^{-iE_n t/\hbar}$.

---

## 3. Sistemi 1D Fondamentali: Buche di Potenziale ed Effetto Tunnel

### 3.1 Buca di Potenziale Infinita ($0 \le x \le L$)
$V(x) = 0$ per $0 < x < L$, $V(x) = \infty$ altrove. Le condizioni al contorno $\phi(0) = \phi(L) = 0$ quantizzano il numero d'onda $k_n = n\pi/L$:
$$\phi_n(x) = \sqrt{\frac{2}{L}}\sin\left(\frac{n\pi x}{L}\right), \qquad E_n = \frac{\hbar^2 \pi^2 n^2}{2mL^2} \quad (n = 1, 2, 3, \dots)$$
Si noti che l'**energia di punto zero** $E_1 > 0$ (conseguenza diretta del principio di indeterminazione di Heisenberg!).

### 3.2 Buca di Potenziale Finita ($V(x) = -V_0$ per $|x| \le a$, $0$ per $|x| > a$)
All'esterno della buca ($|x| > a$, regione classicamente proibita per $E < 0$), la funzione d'onda **non si annulla** ma decade esponenzialmente: $\phi(x) \sim e^{-\kappa |x|}$ con $\kappa = \sqrt{2m|E|}/\hbar$. Le energie legate risolvono equazioni trascendenti (es. $k\tan(ka) = \kappa$ per gli stati pari); in 1D esiste *sempre* almeno uno stato legato per qualsiasi $V_0 > 0$.

### 3.3 Barriera di Potenziale ed Effetto Tunnel
Una particella di energia $E < V_0$ incide su una barriera rettangolare di altezza $V_0$ e larghezza $a$. Classicamente verrebbe riflessa al 100%. Quantisticamente l'onda evanescente $e^{-\kappa x}$ ($\kappa = \sqrt{2m(V_0 - E)}/\hbar$) raggiunge il lato opposto generando un'onda trasmessa con **coefficiente di trasmissione**:
$$T = \left[1 + \frac{V_0^2 \sinh^2(\kappa a)}{4E(V_0 - E)}\right]^{-1} \;\xrightarrow{\kappa a \gg 1}\; \frac{16E(V_0 - E)}{V_0^2}\,e^{-2\kappa a}$$
L'effetto tunnel spiega il **decadimento $\alpha$** (teoria di Gamow), la **fusione nucleare nelle stelle** e il **microscopio a effetto tunnel (STM)**.

---

## 4. Oscillatore Armonico Quantistico (Operatori di Scala)

Hamiltoniana: $\hat{H} = \frac{\hat{p}^2}{2m} + \frac{1}{2}m\omega^2 \hat{x}^2$, con $[\hat{x}, \hat{p}] = i\hbar$.
Introduciamo gli **operatori di distruzione ($a$) e creazione ($a^\dagger$)** (non hermitiani):
$$a = \sqrt{\frac{m\omega}{2\hbar}}\left(\hat{x} + \frac{i}{m\omega}\hat{p}\right), \qquad a^\dagger = \sqrt{\frac{m\omega}{2\hbar}}\left(\hat{x} - \frac{i}{m\omega}\hat{p}\right)$$
Usando $[\hat{x}, \hat{p}] = i\hbar$ si dimostra immediatamente il commutatore canonico e la riscrittura di $\hat{H}$:
$$[a, a^\dagger] = 1, \qquad \hat{H} = \hbar\omega\left(a^\dagger a + \frac{1}{2}\right) = \hbar\omega\left(\hat{N} + \frac{1}{2}\right)$$
dove $\hat{N} = a^\dagger a$ è l'**operatore numero** ($\hat{N}|n\rangle = n|n\rangle$).

### 4.1 Azione degli Operatori di Scala e Spettro
Poiché $[\hat{H}, a^\dagger] = +\hbar\omega a^\dagger$ e $[\hat{H}, a] = -\hbar\omega a$:
- $a^\dagger |n\rangle = \sqrt{n+1}|n+1\rangle$ (alza l'energia di $\hbar\omega$)
- $a |n\rangle = \sqrt{n}|n-1\rangle$ (abbassa l'energia di $\hbar\omega$)
- Poiché $\langle \psi|\hat{H}|\psi\rangle \ge 0$, deve esistere uno stato fondamentale $|0\rangle$ annichilito da $a$: $a|0\rangle = 0$ (che fornisce la gaussiana $\phi_0(x) = \left(\frac{m\omega}{\pi\hbar}\right)^{1/4} e^{-\frac{m\omega}{2\hbar}x^2}$).

Lo **spettro energetico equispaziato** dell'oscillatore armonico è:
$$E_n = \hbar\omega\left(n + \frac{1}{2}\right), \qquad n = 0, 1, 2, \dots$$
con energia di punto zero $E_0 = \frac{1}{2}\hbar\omega$. Gli stati eccitati si ottengono per applicazione ripetuta: $|n\rangle = \frac{(a^\dagger)^n}{\sqrt{n!}}|0\rangle$ (polinomi di Hermite).
