# 💻 Lab 01 — Risoluzione Numerica dell'Equazione di Schrödinger 1D e Modello di Ising 2D (Monte Carlo)

> **Corso**: 03 — Meccanica Quantistica e Meccanica Statistica  
> **Obiettivo**: Unire i due pilastri del corso in Python:
> 1. **Meccanica Quantistica**: diagonalizzazione numerica dell'Hamiltoniana 1D alle differenze finite per trovare autovalori e autofunzioni di qualunque potenziale $V(x)$ (buca finita, oscillatore armonico, doppia buca a effetto tunnel).
> 2. **Meccanica Statistica**: simulazione **Monte Carlo (algoritmo di Metropolis)** del **Modello di Ising 2D** per osservare la transizione di fase ferromagnetica attorno alla temperatura critica di Onsager $T_c \approx 2.269\,J/k_B$.

---

## 1. Parte 1 — Equazione di Schrödinger 1D alle Differenze Finite

Discretizzando lo spazio su una griglia di $N$ punti equispaziati $x_j$ con passo $\Delta x$, la derivata seconda diventa:
$$\frac{d^2\psi}{dx^2}\bigg|_{x_j} \approx \frac{\psi_{j+1} - 2\psi_j + \psi_{j-1}}{\Delta x^2}$$
L'operatore Hamiltoniano $\hat{H} = -\frac{\hbar^2}{2m}\frac{d^2}{dx^2} + V(x)$ si trasforma in una matrice tridiagonale simmetrica $N \times N$ che diagonalizziamo esattamente con `scipy.linalg.eigh_tridiagonal` o `numpy.linalg.eigh`.

Crea `schrodinger_1d.py`:

```python
import numpy as np
import matplotlib.pyplot as plt

# Unità naturali: hbar = 1, m = 1
N = 400
x = np.linspace(-6.0, 6.0, N)
dx = x[1] - x[0]

# Potenziale: Doppia buca simmetrica (effetto tunnel tra le due buche!)
V = 0.25 * (x**2 - 4.0)**2

# Matrice Hamiltoniana tridiagonale
diag = 1.0 / dx**2 + V
off_diag = -0.5 / dx**2 * np.ones(N - 1)
H = np.diag(diag) + np.diag(off_diag, 1) + np.diag(off_diag, -1)

E, psi = np.linalg.eigh(H)

print("Primi 4 autovalori (osserva il tunnel splitting tra E0 ed E1!):")
for n in range(4):
    print(f"  E_{n} = {E[n]:.6f}")

plt.figure(figsize=(8, 5))
plt.plot(x, V, "k--", linewidth=1.5, label="Potenziale V(x)")
for n in range(4):
    norm_psi = psi[:, n] / np.sqrt(np.trapz(psi[:, n]**2, x))
    plt.plot(x, E[n] + 0.8 * norm_psi, label=f"n={n}, E={E[n]:.3f}")
plt.ylim(-0.2, 5.0)
plt.xlabel("x")
plt.ylabel("Energia / ψₙ(x)")
plt.title("Doppia Buca Quantistica e Tunnel Splitting")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
```

---

## 2. Parte 2 — Modello di Ising 2D con Algoritmo di Metropolis (Ensemble Canonico)

L'Hamiltoniana di Ising su reticolo quadrato $L \times L$ con spin $s_i \in \{-1, +1\}$ e accoppiamento ferromagnetico $J = 1$ è $H = -J\sum_{\langle i,j \rangle} s_i s_j$. L'algoritmo di **Metropolis** campiona i microstati con il peso di Boltzmann $p \propto e^{-\beta H}$:
1. Scegli uno spin casuale e calcola la variazione di energia $\Delta E$ se lo inverti.
2. Accetta il flip se $\Delta E \le 0$, oppure con probabilità $e^{-\Delta E / T}$ se $\Delta E > 0$.

Crea `ising_2d.py`:

```python
import numpy as np
import matplotlib.pyplot as plt

def metropolis_sweep(spins, T):
    L = spins.shape[0]
    for _ in range(L * L):
        i, j = np.random.randint(0, L, size=2)
        s = spins[i, j]
        nb = (spins[(i+1)%L, j] + spins[(i-1)%L, j] +
              spins[i, (j+1)%L] + spins[i, (j-1)%L])
        dE = 2 * s * nb
        if dE <= 0 or np.random.rand() < np.exp(-dE / T):
            spins[i, j] = -s

L = 20
temps = np.linspace(1.5, 3.5, 25)
mags = []

for T in temps:
    spins = np.ones((L, L), dtype=int)
    for _ in range(200):  # termalizzazione
        metropolis_sweep(spins, T)
    m_samples = []
    for _ in range(300):  # campionamento
        metropolis_sweep(spins, T)
        m_samples.append(abs(np.mean(spins)))
    mags.append(np.mean(m_samples))

plt.figure(figsize=(8, 4.5))
plt.plot(temps, mags, "o-", label="Magnetizzazione media <|M|>")
plt.axvline(2.269, color="red", linestyle="--", label="T_c Onsager ≈ 2.269")
plt.xlabel("Temperatura T [J/k_B]")
plt.ylabel("Magnetizzazione per spin <|M|>")
plt.title(f"Transizione di Fase nel Modello di Ising 2D (L={L})")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
```

---

## 3. Esercizi di Estensione
1. In `schrodinger_1d.py`, cambia `V = 0.5 * x**2` (oscillatore armonico) e verifica che gli autovalori riproducono $E_n = n + \frac{1}{2}$ con precisione superiore a $10^{-4}$.
2. In `ising_2d.py`, calcola la **suscettività magnetica** $\chi = \frac{L^2}{T}(\langle M^2 \rangle - \langle |M| \rangle^2)$ e osserva il picco divergente a $T \approx T_c$.
