# 💻 Lab 01 — Simulazione Numerica di Fisica Classica in Python (RK4)

> **Corso**: 01 — Matematica per la Fisica e Fisica Classica  
> **Obiettivo**: Implementare l'integratore numerico di **Runge-Kutta del 4° ordine (RK4)** da zero in Python per simulare due sistemi fondamentali della fisica classica:
> 1. **Oscillatore armonico smorzato e forzato** (verifica numerica della curva di risonanza e dell'equivalenza con il circuito RLC).
> 2. **Moto di una particella carica in campo elettromagnetico** (Forza di Lorentz 3D e deriva $\mathbf{E} \times \mathbf{B}$).

---

## 1. Prerequisiti e Setup

Assicurati di avere Python 3 con `numpy` e `matplotlib`:

```bash
pip install numpy matplotlib
```

---

## 2. Metodo di Runge-Kutta del 4° Ordine (RK4)

Un'equazione differenziale del 2° ordine (come $m\ddot{x} + b\dot{x} + kx = F_0\cos(\omega t)$) si trasforma in un sistema del 1° ordine per il vettore di stato $\mathbf{y} = [x, v]^T$:
$$\frac{d\mathbf{y}}{dt} = \mathbf{f}(t, \mathbf{y})$$

Dato un passo temporale $h = \Delta t$, RK4 calcola 4 pendenze intermedie raggiungendo un errore globale $O(h^4)$:
$$\mathbf{k}_1 = \mathbf{f}(t_n, \mathbf{y}_n), \quad \mathbf{k}_2 = \mathbf{f}\left(t_n + \frac{h}{2}, \mathbf{y}_n + \frac{h}{2}\mathbf{k}_1\right), \quad \mathbf{k}_3 = \mathbf{f}\left(t_n + \frac{h}{2}, \mathbf{y}_n + \frac{h}{2}\mathbf{k}_2\right), \quad \mathbf{k}_4 = \mathbf{f}(t_n + h, \mathbf{y}_n + h\mathbf{k}_3)$$
$$\mathbf{y}_{n+1} = \mathbf{y}_n + \frac{h}{6}(\mathbf{k}_1 + 2\mathbf{k}_2 + 2\mathbf{k}_3 + \mathbf{k}_4)$$

---

## 3. Parte 1 — Oscillatore Forzato, Risonanza e Circuito RLC

Crea un file `sim_oscillatore.py` e copia il codice seguente:

```python
import numpy as np
import matplotlib.pyplot as plt

def rk4_step(f, t, y, h):
    k1 = f(t, y)
    k2 = f(t + 0.5*h, y + 0.5*h*k1)
    k3 = f(t + 0.5*h, y + 0.5*h*k2)
    k4 = f(t + h, y + h*k3)
    return y + (h/6.0)*(k1 + 2*k2 + 2*k3 + k4)

# Parametri fisici (equivalente a RLC con L=1 H, R=0.3 Ohm, C=0.25 F)
m, k, b, F0 = 1.0, 4.0, 0.3, 1.0
omega0 = np.sqrt(k / m)
gamma = b / (2 * m)

def simulate_steady_amplitude(omega):
    def f(t, y):
        x, v = y
        a = (F0 * np.cos(omega * t) - b * v - k * x) / m
        return np.array([v, a])

    h = 0.02
    t_vals = np.arange(0, 80.0, h)
    y = np.array([0.0, 0.0])
    xs = []
    for t in t_vals:
        y = rk4_step(f, t, y, h)
        if t > 50.0:  # regime stazionario dopo il transitorio
            xs.append(abs(y[0]))
    return max(xs)

omegas = np.linspace(0.2, 4.0, 80)
amp_num = [simulate_steady_amplitude(w) for w in omegas]
amp_ana = (F0 / m) / np.sqrt((omega0**2 - omegas**2)**2 + (2 * gamma * omegas)**2)

plt.figure(figsize=(8, 4.5))
plt.plot(omegas, amp_ana, label="Teoria analitica A(ω)", linewidth=2)
plt.scatter(omegas[::3], amp_num[::3], color="red", s=20, label="Simulazione RK4")
plt.axvline(omega0, linestyle="--", color="gray", label=f"ω₀ = {omega0:.2f} rad/s")
plt.xlabel("Pulsazione forzante ω [rad/s]")
plt.ylabel("Ampiezza stazionaria A [m]")
plt.title("Curva di Risonanza — Confronto RK4 vs Teoria")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
```

---

## 4. Parte 2 — Moto 3D in Campo Elettromagnetico (Deriva $\mathbf{E} \times \mathbf{B}$)

Crea `sim_lorentz.py` per integrare $\frac{d\mathbf{v}}{dt} = \frac{q}{m}(\mathbf{E} + \mathbf{v} \times \mathbf{B})$ e osservare il moto cicloidale con velocità media di deriva $\mathbf{v}_d = \frac{\mathbf{E} \times \mathbf{B}}{B^2}$:

```python
import numpy as np
import matplotlib.pyplot as plt

q_over_m = 1.0
E = np.array([0.0, 0.5, 0.0])  # Campo elettrico lungo y
B = np.array([0.0, 0.0, 1.0])  # Campo magnetico lungo z

def lorentz_ode(t, y):
    r, v = y[:3], y[3:]
    a = q_over_m * (E + np.cross(v, B))
    return np.concatenate([v, a])

h, N = 0.01, 2500
y = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
traj = np.zeros((N, 3))

for i in range(N):
    traj[i] = y[:3]
    k1 = lorentz_ode(i*h, y)
    k2 = lorentz_ode(i*h + h/2, y + h*k1/2)
    k3 = lorentz_ode(i*h + h/2, y + h*k2/2)
    k4 = lorentz_ode(i*h + h, y + h*k3)
    y = y + (h/6.0)*(k1 + 2*k2 + 2*k3 + k4)

v_drift_theory = np.cross(E, B) / np.dot(B, B)
print(f"Velocità di deriva teorica E×B/B² = {v_drift_theory}")

plt.figure(figsize=(8, 4))
plt.plot(traj[:, 0], traj[:, 1])
plt.xlabel("x [m]")
plt.ylabel("y [m]")
plt.title("Traiettoria Cicloidale di Deriva E × B")
plt.axis("equal")
plt.grid(True)
plt.show()
```

---

## 5. Esercizi di Estensione
1. Verifica numericamente che nel caso $\mathbf{E} = \mathbf{0}$ l'energia cinetica $K(t) = \frac{1}{2}m|\mathbf{v}(t)|^2$ resta costante entro l'errore $O(h^4)$ (il campo magnetico non compie lavoro).
2. Modifica `sim_oscillatore.py` per variare $b \in \{0.1, 0.5, 2.0, 4.0\}$ e osserva la transizione da sottosmorzato a smorzamento critico ($b_c = 2\sqrt{mk}$).
