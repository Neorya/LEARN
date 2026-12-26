# Capitolo 03 — Teoria delle Perturbazioni, Particelle Identiche ed Entanglement

> **Corso**: 03 — Meccanica Quantistica e Meccanica Statistica  
> **Obiettivi**: Applicare la teoria delle perturbazioni stazionarie e dipendenti dal tempo (Regola d'Oro di Fermi), comprendere il postulato di simmetrizzazione e il Principio di Esclusione di Pauli, e analizzare l'entanglement quantistico, il paradosso EPR e le Disuguaglianze di Bell.

---

## 1. Teoria delle Perturbazioni Indipendenti dal Tempo

Consideriamo un'Hamiltoniana $\hat{H} = \hat{H}_0 + \lambda \hat{V}$ dove $\hat{H}_0 |n^{(0)}\rangle = E_n^{(0)} |n^{(0)}\rangle$ è risolvibile esattamente e $\lambda \hat{V}$ è una piccola perturbazione ($\lambda \ll 1$).

### 1.1 Caso Non Degenere
Sviluppando $E_n = E_n^{(0)} + \lambda E_n^{(1)} + \lambda^2 E_n^{(2)} + \dots$ e $|n\rangle = |n^{(0)}\rangle + \lambda |n^{(1)}\rangle + \dots$:
- **Correzione al 1° ordine sull'energia** (valore di aspettazione di $\hat{V}$ sullo stato imperturbato):
  $$E_n^{(1)} = \langle n^{(0)} | \hat{V} | n^{(0)} \rangle$$
- **Correzione al 1° ordine sullo stato**:
  $$|n^{(1)}\rangle = \sum_{m \neq n} \frac{\langle m^{(0)} | \hat{V} | n^{(0)} \rangle}{E_n^{(0)} - E_m^{(0)}} |m^{(0)}\rangle$$
- **Correzione al 2° ordine sull'energia**:
  $$E_n^{(2)} = \sum_{m \neq n} \frac{|\langle m^{(0)} | \hat{V} | n^{(0)} \rangle|^2}{E_n^{(0)} - E_m^{(0)}}$$
  (Si noti che per lo stato fondamentale $E_0^{(2)} \le 0$: la perturbazione al 2° ordine *abbassa sempre* lo stato fondamentale!).

### 1.2 Caso Degenere
Se il livello $E_n^{(0)}$ ha degenerazione $g > 1$ (sottospazio $\mathcal{S}_n$), la formula precedente diverge per denominatore nullo. La soluzione consiste nel **diagonalizzare la matrice $g \times g$ della perturbazione** $V_{ij} = \langle n, i | \hat{V} | n, j \rangle$ ristretta a $\mathcal{S}_n$: i suoi autovalori forniscono le correzioni $E_{n,\alpha}^{(1)}$ e rimuovono (parzialmente o totalmente) la degenerazione.
**Applicazioni celebri**: Effetto **Stark** lineare sul livello $n=2$ dell'idrogeno, **struttura fine** (relativistica + spin-orbita) ed Effetto **Zeeman** (campo magnetico esterno).

### 1.3 Perturbazioni Dipendenti dal Tempo e Regola d'Oro di Fermi
Per una perturbazione armonica $\hat{V}(t) = \hat{V}_0 e^{\pm i\omega t}$ che induce transizioni da uno stato iniziale $|i\rangle$ a un continuo di stati finali $|f\rangle$ con densità degli stati $\rho(E_f)$, il tasso di transizione per unità di tempo (probabilità/s) è dato dalla **Regola d'Oro di Fermi**:
$$\Gamma_{i \to f} = \frac{2\pi}{\hbar} \left|\langle f | \hat{V}_0 | i \rangle\right|^2 \rho(E_f), \qquad E_f = E_i \pm \hbar\omega$$

---

## 2. Particelle Identiche e Principio di Esclusione di Pauli

In meccanica quantistica, particelle identiche (es. due elettroni) sono **intrinsecamente indistinguibili**: l'operatore di scambio $\hat{P}_{12}\psi(1, 2) = \psi(2, 1)$ commuta con $\hat{H}$ e ha autovalori $\pm 1$.

### 2.1 Teorema Spin-Statistica (Pauli)
| Classe di Particelle | Spin $s$ | Simmetria di $\psi(1, 2)$ | Esempi | Conseguenza Fisica |
| :--- | :---: | :---: | :--- | :--- |
| **Bosoni** | Intero ($0, 1, 2, \dots$) | **Simmetrica**: $\psi(2,1) = +\psi(1,2)$ | Fotoni, gluoni, bosone di Higgs, atomi $^4\text{He}$ | Tendono ad aggregarsi nello stesso stato (Laser, BEC) |
| **Fermioni** | Semintero ($\frac{1}{2}, \frac{3}{2}, \dots$) | **Antisimmetrica**: $\psi(2,1) = -\psi(1,2)$ | Elettroni, protoni, neutroni, quark, neutrini | **Principio di Esclusione di Pauli**: al più 1 fermione per stato quantico |

Per $N$ fermioni indipendenti negli stati $\{\phi_1, \dots, \phi_N\}$, lo stato antisimmetrico si scrive come **Determinante di Slater**:
$$\Psi(1, \dots, N) = \frac{1}{\sqrt{N!}} \begin{vmatrix} \phi_1(1) & \cdots & \phi_N(1) \\ \vdots & \ddots & \vdots \\ \phi_1(N) & \cdots & \phi_N(N) \end{vmatrix}$$
Se due stati coincidono, due colonne sono uguali e $\Psi \equiv 0$: il Principio di Pauli spiega la **tavola periodica degli elementi**, il legame chimico e la stabilità della materia (pressione di degenerazione nelle nane bianche e stelle di neutroni).

---

## 3. Entanglement, Paradosso EPR e Disuguaglianze di Bell

Uno stato composto di due sottosistemi $|\Psi\rangle \in \mathcal{H}_A \otimes \mathcal{H}_B$ è **separabile** se può scriversi come prodotto tensoriale $|\Psi\rangle = |\psi_A\rangle \otimes |\psi_B\rangle$. Altrimenti è detto **entangled** (intrecciato), come i 4 **Stati di Bell** per due qubit:
$$|\Phi^\pm\rangle = \frac{1}{\sqrt{2}}(|00\rangle \pm |11\rangle), \qquad |\Psi^\pm\rangle = \frac{1}{\sqrt{2}}(|01\rangle \pm |10\rangle)$$

### 3.1 Paradosso EPR (1935) e Teorema di Bell (1964)
Einstein, Podolsky e Rosen (EPR) sostennero che le correlazioni perfette a distanza dello stato di singoletto $|\Psi^-\rangle$ implicassero l'esistenza di **variabili nascoste locali** (realismo locale) per evitare una "spooky action at a distance".

Nel 1964 John Bell tradusse questo dibattito filosofico in un **test sperimentale quantitativo**. Nella forma **CHSH** (Clauser-Horne-Shimony-Holt), misurando spin lungo due direzioni $(a, a')$ per Alice e $(b, b')$ per Bob, *qualsiasi* teoria a variabili nascoste locali deve soddisfare la **Disuguaglianza di Bell-CHSH**:
$$S_{\text{CHSH}} = \left|E(a, b) - E(a, b') + E(a', b) + E(a', b')\right| \le 2$$
In **Meccanica Quantistica**, sullo stato di singoletto $E(a,b) = -\cos\theta_{ab}$. Scegliendo gli angoli ottimali ($0^\circ, 45^\circ, 90^\circ, 135^\circ$), si ottiene il **limite di Tsirelson**:
$$S_{\text{QM}} = 2\sqrt{2} \approx 2.828 > 2$$
Gli esperimenti di **Aspect (1982), Clauser e Zeilinger** (Premio Nobel per la Fisica 2022) hanno violato inequivocabilmente la disuguaglianza di Bell, confermando che la natura è **non-locale** (pur non violando la relatività: l'entanglement non permette di trasmettere segnali più veloci della luce — *teorema di no-signaling*).
