# 💻 Lab 01 — Doppio Pendolo Caotico, Esponente di Lyapunov e Diagramma di Minkowski

> **Corso**: 02 — Meccanica Analitica e Relatività Ristretta  
> **Obiettivo**: Integrare numericamente le **equazioni di Eulero-Lagrange del doppio pendolo** in Python per osservare:
> 1. La conservazione dell'energia meccanica $H = T + U$ (verifica di stabilità numerica).
> 2. La **sensibilità estrema alle condizioni iniziali** (caos deterministico) e la stima dell'**esponente massimo di Lyapunov** $\lambda_{\max} > 0$.

---

## 1. Derivazione delle Equazioni di Eulero-Lagrange

Per un doppio pendolo piano con masse uguali $m_1 = m_2 = m$ e lunghezze $l_1 = l_2 = l$, la Lagrangiana in termini degli angoli $(\theta_1, \theta_2)$ è:
$$L = ml^2\dot{\theta}_1^2 + \frac{1}{2}ml^2\dot{\theta}_2^2 + ml^2\dot{\theta}_1\dot{\theta}_2\cos(\theta_1 - \theta_2) + 2mgl\cos\theta_1 + mgl\cos\theta_2$$

Applicando $\frac{d}{dt}\frac{\partial L}{\partial \dot{\theta}_i} - \frac{\partial L}{\partial \theta_i} = 0$ e risolvendo il sistema lineare $2 \times 2$ per $(\ddot{\theta}_1, \ddot{\theta}_2)$ (posto $\Delta = \theta_1 - \theta_2$ e $D = 2 - \cos^2\Delta$):
$$\ddot{\theta}_1 = \frac{-\dot{\theta}_1^2\sin\Delta\cos\Delta - \dot{\theta}_2^2\sin\Delta - \frac{g}{l}(2\sin\theta_1 - \sin\theta_2\cos\Delta)}{D}$$
$$\ddot{\theta}_2 = \frac{2\dot{\theta}_1^2\sin\Delta + \dot{\theta}_2^2\sin\Delta\cos\Delta + \frac{2g}{l}(\sin\theta_1\cos\Delta - \sin\theta_2)}{D}$$

---

## 2. Script Python: Caos ed Esponente di Lyapunov

Crea `sim_doppio_pendolo.py`:

```python
import numpy as np
import matplotlib.pyplot as plt

g, l = 9.81, 1.0

def derivs(y):
    th1, w1, th2, w2 = y
    delta = th1 - th2
    D = 2.0 - np.cos(delta)**2
    a1 = (-w1**2 * np.sin(delta)*np.cos(delta) - w2**2 * np.sin(delta)
          - (g/l)*(2*np.sin(th1) - np.sin(th2)*np.cos(delta))) / D
    a2 = (2*w1**2 * np.sin(delta) + w2**2 * np.sin(delta)*np.cos(delta)
          + (2*g/l)*(np.sin(th1)*np.cos(delta) - np.sin(th2))) / D
    return np.array([w1, a1, w2, a2])

def rk4_step(y, h):
    k1 = derivs(y)
    k2 = derivs(y + 0.5*h*k1)
    k3 = derivs(y + 0.5*h*k2)
    k4 = derivs(y + h*k3)
    return y + (h/6.0)*(k1 + 2*k2 + 2*k3 + k4)

def energy(y):
    th1, w1, th2, w2 = y
    T = l**2 * (w1**2 + 0.5*w2**2 + w1*w2*np.cos(th1 - th2))
    U = -g*l*(2*np.cos(th1) + np.cos(th2))
    return T + U

# Due condizioni iniziali identiche salvo una perturbazione di 10^-6 rad!
yA = np.array([2.2, 0.0, 2.2, 0.0])
yB = np.array([2.2 + 1e-6, 0.0, 2.2, 0.0])

h, N = 0.005, 4000
t = np.arange(N) * h
dist = np.zeros(N)
E_vals = np.zeros(N)

for i in range(N):
    dist[i] = np.linalg.norm(yA - yB)
    E_vals[i] = energy(yA)
    yA = rk4_step(yA, h)
    yB = rk4_step(yB, h)

print(f"Variazione relativa massima dell'energia: {np.max(np.abs(E_vals - E_vals[0]))/abs(E_vals[0]):.2e}")

# Stima dell'esponente di Lyapunov nella regione di crescita lineare in scala log
mask = (t > 1.0) & (t < 8.0)
slope, _ = np.polyfit(t[mask], np.log(dist[mask]), 1)
print(f"Esponente di Lyapunov stimato λ ≈ {slope:.2f} s^-1")

plt.figure(figsize=(8, 4.5))
plt.semilogy(t, dist, label="|δz(t)| tra due traiettorie vicine")
plt.xlabel("Tempo t [s]")
plt.ylabel("Distanza nello spazio delle fasi |δz(t)|")
plt.title(f"Divergenza Esponenziale Caotica (λ ≈ {slope:.2f} s⁻¹)")
plt.grid(True, which="both")
plt.legend()
plt.tight_layout()
plt.show()
```

---

## 3. Esercizi di Estensione
1. **Regime quasi-integrabile**: abbassa gli angoli iniziali a $\theta_1(0) = \theta_2(0) = 0.1\,\text{rad}$ (piccole oscillazioni) e verifica che $|\delta\mathbf{z}(t)|$ non cresce esponenzialmente ($\lambda \approx 0$).
2. **Sezione di Poincaré**: registra i punti $(\theta_2, \dot{\theta}_2)$ ogni volta che $\theta_1$ attraversa $0$ con $\dot{\theta}_1 > 0$ e confronta il grafico a bassa energia (curve chiuse) con quello ad alta energia (nube caotica).
