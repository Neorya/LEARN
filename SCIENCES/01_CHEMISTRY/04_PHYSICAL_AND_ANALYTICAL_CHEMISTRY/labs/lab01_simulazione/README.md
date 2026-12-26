# Lab 01 — Simulazione Computazionale in Python: Cinetica, Arrhenius, Michaelis-Menten e Lambert-Beer

In questo laboratorio computazionale imparerai a modellare dati sperimentali reali di Chimica Fisica e Chimica Analitica utilizzando Python (`numpy`, `scipy`, `matplotlib`).

## Obiettivi Didattici
1. Simulare e confrontare il decadimento temporale di reazioni di **ordine 0, 1 e 2**.
2. Estrarre $E_a$ e $A$ da dati sperimentali $k(T)$ mediante **fit non lineare e linearizzato di Arrhenius**.
3. Determinare $V_{\max}$ e $K_M$ di un enzima mediante regressione non lineare sull'equazione di **Michaelis-Menten** (evitando la distorsione statistica di Lineweaver-Burk).
4. Costruire una **curva di calibrazione UV-Vis (Lambert-Beer)** calcolando $R^2$, LOD, LOQ e la concentrazione di un campione incognito con incertezza.

## Requisiti
```bash
pip install numpy scipy matplotlib
```

## Passo 1 — Creazione dello Script `lab01_chemphys_anal.py`

Salva il seguente codice in un file chiamato `lab01_chemphys_anal.py` ed eseguilo con `python3 lab01_chemphys_anal.py`:

```python
import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import linregress

R = 8.3145  # J mol^-1 K^-1

print("=" * 65)
print("1. SIMULAZIONE ORDINI DI REAZIONE (0, 1, 2)")
print("=" * 65)
A0 = 1.0  # M
t = np.linspace(0, 100, 6)  # s
k0, k1, k2 = 0.008, 0.02, 0.05

A_ord0 = np.maximum(A0 - k0 * t, 0.0)
A_ord1 = A0 * np.exp(-k1 * t)
A_ord2 = A0 / (1.0 + k2 * A0 * t)

print(f"{'t (s)':>8} | {'[A] Ord 0':>10} | {'[A] Ord 1':>10} | {'[A] Ord 2':>10}")
for ti, a0, a1, a2 in zip(t, A_ord0, A_ord1, A_ord2):
    print(f"{ti:8.1f} | {a0:10.4f} | {a1:10.4f} | {a2:10.4f}")

print("\n" + "=" * 65)
print("2. FIT DI ARRHENIUS: k(T) = A * exp(-Ea / (R*T))")
print("=" * 65)
T_exp = np.array([290.0, 300.0, 310.0, 320.0, 330.0, 340.0])  # K
k_exp = np.array([1.15e-4, 3.12e-4, 7.95e-4, 1.92e-3, 4.35e-3, 9.48e-3])  # s^-1

# Fit linearizzato: ln(k) vs 1/T
slope, intercept, r_val, _, _ = linregress(1.0 / T_exp, np.log(k_exp))
Ea_lin = -slope * R / 1000.0  # kJ/mol
A_lin = np.exp(intercept)

print(f"Ea (linearizzato) = {Ea_lin:.2f} kJ/mol")
print(f"A  (linearizzato) = {A_lin:.3e} s^-1")
print(f"R^2               = {r_val**2:.6f}")

print("\n" + "=" * 65)
print("3. FIT NON LINEARE DI MICHAELIS-MENTEN")
print("=" * 65)
S_exp = np.array([0.5, 1.0, 2.0, 5.0, 10.0, 25.0, 50.0, 100.0])  # mM
v_exp = np.array([1.22, 2.15, 3.55, 5.75, 7.30, 8.75, 9.40, 9.72])  # uM/s

def michaelis_menten(S, Vmax, Km):
    return (Vmax * S) / (Km + S)

popt, pcov = curve_fit(michaelis_menten, S_exp, v_exp, p0=[10.0, 3.0])
Vmax_fit, Km_fit = popt
perr = np.sqrt(np.diag(pcov))

print(f"Vmax = {Vmax_fit:.3f} +/- {perr[0]:.3f} uM/s")
print(f"Km   = {Km_fit:.3f} +/- {perr[1]:.3f} mM")

print("\n" + "=" * 65)
print("4. CALIBRAZIONE UV-VIS (LAMBERT-BEER) + LOD/LOQ")
print("=" * 65)
c_std = np.array([0.0, 1.0, 2.0, 4.0, 6.0, 8.0, 10.0]) * 1e-5  # M
A_std = np.array([0.002, 0.121, 0.245, 0.482, 0.719, 0.961, 1.198])  # b = 1 cm
A_blank_rep = np.array([0.002, 0.003, 0.001, 0.002, 0.004, 0.002])

m, q, r_lb, _, std_err = linregress(c_std, A_std)
s_blank = np.std(A_blank_rep, ddof=1)
LOD = 3.3 * s_blank / m
LOQ = 10.0 * s_blank / m

A_unknown = 0.542
c_unknown = (A_unknown - q) / m

print(f"Assorbivita molare (epsilon, b=1 cm) = {m:.1f} M^-1 cm^-1")
print(f"Intercetta = {q:.4f}, R^2 = {r_lb**2:.6f}")
print(f"LOD = {LOD:.2e} M | LOQ = {LOQ:.2e} M")
print(f"Campione incognito (A = {A_unknown}): c = {c_unknown:.3e} M")
```

## Passo 2 — Esercizi di Estensione per lo Studente
1. **Plot di Eyring**: modifica la sezione 2 per plottare $\ln(k/T)$ vs $1/T$ ed estrarre $\Delta^\ddagger H^\circ$ e $\Delta^\ddagger S^\circ$.
2. **Confronto Lineweaver-Burk vs Fit Non Lineare**: aggiungi rumore gaussiano ($\sigma = 0.15\ \mu\text{M/s}$) a `v_exp` e verifica perché il fit lineare su $1/v$ vs $1/[\text{S}]$ amplifica enormemente l'errore ai bassi $[\text{S}]$.
3. **Grafici**: usa `matplotlib.pyplot` per salvare un pannello $2 \times 2$ con tutti e quattro gli esperimenti.
