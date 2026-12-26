# Laboratorio 01 — Simulazione Numerica di Fisica Moderna in Python

In questo laboratorio implementeremo passo-passo tre simulazioni fondamentali della Fisica Moderna in un unico script Python modulare (usando solo `numpy` e `matplotlib`):

1. **Stato Solido — Dispersione Fononica Biatomica 1D**: visualizzazione del ramo acustico, del ramo ottico e del band gap fononico nella Prima Zona di Brillouin.
2. **Teoria delle Bande — Modello di Kronig-Penney 1D**: calcolo numerico delle bande energetiche permesse e dei gap elettronici al variare della forza del potenziale periodico $P$.
3. **Relatività Generale — Precessione del Perielio in Metrica di Schwarzschild (RK4)**: integrazione numerica dell'equazione orbitale relativistica con il metodo di Runge-Kutta al 4° ordine.

---

## Prerequisiti

Assicurati di avere Python 3 con `numpy` e `matplotlib` installati:

```bash
pip install numpy matplotlib
```

---

## Codice Completo della Simulazione (`sim_modern_physics.py`)

Salva il seguente codice come `sim_modern_physics.py` ed eseguilo con `python3 sim_modern_physics.py`.

```python
import numpy as np
import matplotlib.pyplot as plt


# ==============================================================================
# 1. DISPERSIONE FONONICA BIATOMICA 1D
# ==============================================================================
def simulate_diatomic_phonons(M1=2.0, M2=1.0, K=1.0, a=1.0):
    k = np.linspace(-np.pi / a, np.pi / a, 600)
    term1 = K * (1.0 / M1 + 1.0 / M2)
    rad = np.sqrt((1.0 / M1 + 1.0 / M2) ** 2 - (4.0 / (M1 * M2)) * np.sin(k * a / 2.0) ** 2)
    w_acoustic = np.sqrt(np.maximum(0.0, term1 - K * rad))
    w_optical = np.sqrt(term1 + K * rad)
    return k, w_acoustic, w_optical


# ==============================================================================
# 2. BANDE ELETTRONICHE: MODELLO DI KRONIG-PENNEY 1D
#    cos(k a) = cos(q a) + P * sin(q a) / (q a), con E proportional a (q a)^2
# ==============================================================================
def simulate_kronig_penney(P=4.0, qa_max=4.0 * np.pi, n_points=5000):
    qa = np.linspace(1e-5, qa_max, n_points)
    rhs = np.cos(qa) + P * np.sin(qa) / qa
    allowed = np.abs(rhs) <= 1.0

    ka_allowed = np.arccos(rhs[allowed])
    E_allowed = (qa[allowed] / np.pi) ** 2  # Energia in unità di hbar^2 pi^2 / (2 m a^2)
    return qa, rhs, ka_allowed, E_allowed


# ==============================================================================
# 3. RELATIVITA' GENERALE: ORBITA IN METRICA DI SCHWARZSCHILD (RK4)
#    Equazione di Binet relativistica per u(phi) = 1 / r(phi):
#    d^2u / dphi^2 + u = (G M / L^2) + (3 G M / c^2) * u^2
#    In unità adimensionali (G = M = c = 1, r_s = 2):
#    u'' = -u + 1/L^2 + 3 * u^2
# ==============================================================================
def rk4_step(f, phi, y, h):
    k1 = f(phi, y)
    k2 = f(phi + 0.5 * h, y + 0.5 * h * k1)
    k3 = f(phi + 0.5 * h, y + 0.5 * h * k2)
    k4 = f(phi + h, y + h * k3)
    return y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def simulate_schwarzschild_orbit(L=4.2, u0=0.05, n_orbits=6, gr_factor=3.0):
    """
    gr_factor = 3.0 -> Relatività Generale (metrica di Schwarzschild)
    gr_factor = 0.0 -> Gravità Newtoniana classica (ellisse chiusa)
    """
    def rhs(phi, y):
        u, du = y
        d2u = -u + 1.0 / (L ** 2) + gr_factor * (u ** 2)
        return np.array([du, d2u])

    phi_max = 2.0 * np.pi * n_orbits
    h = 0.005
    n_steps = int(phi_max / h)
    phis = np.linspace(0.0, phi_max, n_steps)
    y = np.array([u0, 0.0])  # Partenza dall'afelio/perielio (du/dphi = 0)

    us = np.zeros(n_steps)
    for i, phi in enumerate(phis):
        us[i] = y[0]
        y = rk4_step(rhs, phi, y, h)

    r = 1.0 / us
    x = r * np.cos(phis)
    y_coord = r * np.sin(phis)
    return x, y_coord, r, phis


def main():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    # Plot 1: Fononi biatomici
    k, w_ac, w_op = simulate_diatomic_phonons(M1=2.5, M2=1.0)
    axes[0].plot(k / np.pi, w_ac, label="Ramo Acustico", color="#1d4ed8", lw=2)
    axes[0].plot(k / np.pi, w_op, label="Ramo Ottico", color="#dc2626", lw=2)
    axes[0].axhspan(w_ac.max(), w_op.min(), color="#f59e0b", alpha=0.2, label="Band Gap Fononico")
    axes[0].set_title("1. Dispersione Fononica Biatomica 1D")
    axes[0].set_xlabel(r"$k a / \pi$ (Prima Zona di Brillouin)")
    axes[0].set_ylabel(r"$\omega(k)$ [u.a.]")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=8)

    # Plot 2: Bande di Kronig-Penney (schema a zona ridotta)
    _, _, ka, E_band = simulate_kronig_penney(P=4.0)
    axes[1].scatter(ka / np.pi, E_band, s=2, color="#0f766e")
    axes[1].scatter(-ka / np.pi, E_band, s=2, color="#0f766e")
    axes[1].set_title("2. Bande Elettroniche (Kronig-Penney, P=4)")
    axes[1].set_xlabel(r"$k a / \pi$ (Zona Ridotta)")
    axes[1].set_ylabel(r"Energia $E / E_1$")
    axes[1].set_ylim(0, 10)
    axes[1].grid(True, alpha=0.3)

    # Plot 3: Orbita di Schwarzschild vs Newton
    x_gr, y_gr, _, _ = simulate_schwarzschild_orbit(L=4.2, u0=0.045, n_orbits=5, gr_factor=3.0)
    x_nw, y_nw, _, _ = simulate_schwarzschild_orbit(L=4.2, u0=0.045, n_orbits=2, gr_factor=0.0)
    axes[2].plot(x_nw, y_nw, "--", color="#64748b", lw=1.2, label="Newton (ellisse chiusa)")
    axes[2].plot(x_gr, y_gr, color="#7c3aed", lw=1.5, label="Schwarzschild (precessione)")
    bh = plt.Circle((0, 0), 2.0, color="black", label=r"Orizzonte $r_s = 2M$")
    axes[2].add_patch(bh)
    axes[2].set_aspect("equal")
    axes[2].set_title("3. Precessione Relativistica (RK4)")
    axes[2].set_xlabel(r"$x / (GM/c^2)$")
    axes[2].set_ylabel(r"$y / (GM/c^2)$")
    axes[2].grid(True, alpha=0.3)
    axes[2].legend(fontsize=8, loc="upper right")

    plt.tight_layout()
    plt.savefig("modern_physics_lab.png", dpi=150)
    print("Simulazione completata! Grafico salvato in modern_physics_lab.png")


if __name__ == "__main__":
    main()
```

---

## Analisi dei Risultati e Domande di Verifica

1. **Fononi Biatomici**: cosa succede al band gap fononico quando imposti `M1 = M2 = 1.0`? Verifica che il gap si chiuda esattamente al bordo zona ($k = \pm \pi/a$), recuperando la catena monoatomica ripiegata.
2. **Kronig-Penney**: varia il parametro `P` tra `0.1` (elettrone quasi-libero) e `20.0` (tight-binding forte). Osserva come per `P` grande le bande si restringono fino a diventare livelli atomici discreti $q a = n\pi$.
3. **Orbita di Schwarzschild**: prova a ridurre il momento angolare $L$ sotto il valore critico $L_{\text{ISCO}} = \sqrt{12} \approx 3.464$ (in unità $GM/c = 1$). Cosa accade alla traiettoria della particella? (Suggerimento: verifica la cattura oltre l'orizzonte degli eventi $r_s = 2$).
