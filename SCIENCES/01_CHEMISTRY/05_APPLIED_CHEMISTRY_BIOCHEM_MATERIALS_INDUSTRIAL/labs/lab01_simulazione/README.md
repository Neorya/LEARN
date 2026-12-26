# Lab 01 — Simulazione Computazionale in Python: Reattori CSTR vs PFR, Inibizione Enzimatica e Green Chemistry

In questo laboratorio computazionale simulerai tre problemi chiave della Chimica Applicata usando Python (`numpy`, `scipy`, `matplotlib`):
1. **Ingegneria Chimica**: dimensionamento comparativo di reattori **CSTR vs PFR** (1° e 2° ordine) e profilo termico adiabatico.
2. **Biochimica & Farmaceutica**: simulazione delle curve di **Michaelis-Menten** con inibizione competitiva, incompetitiva e non competitiva + calcolo di $K_i$ con Cheng-Prusoff.
3. **Green Chemistry & Analisi di Processo**: calcolo automatico di **Atom Economy (AE)**, **E-Factor** e **PMI** per confrontare due rotte sintetiche.

## Requisiti
```bash
pip install numpy scipy matplotlib
```

## Passo 1 — Creazione dello Script `lab01_applied_chem.py`

Salva il seguente codice come `lab01_applied_chem.py` ed eseguilo con `python3 lab01_applied_chem.py`:

```python
import numpy as np

print("=" * 68)
print("1. CONFRONTO VOLUMI REATTORI IDEALI: CSTR vs PFR (1° e 2° ordine)")
print("=" * 68)
v0 = 10.0     # L/min
CA0 = 2.0     # mol/L
k1 = 0.20     # min^-1 (1° ordine)
k2 = 0.20     # L mol^-1 min^-1 (2° ordine)
X_vals = np.array([0.50, 0.70, 0.80, 0.90, 0.95])

print(f"{'Conv X':>8} | {'V_PFR(1°)':>10} | {'V_CSTR(1°)':>11} | {'V_PFR(2°)':>10} | {'V_CSTR(2°)':>11}")
for X in X_vals:
    V_pfr_1 = (v0 / k1) * np.log(1.0 / (1.0 - X))
    V_cstr_1 = (v0 / k1) * (X / (1.0 - X))
    V_pfr_2 = (v0 / (k2 * CA0)) * (X / (1.0 - X))
    V_cstr_2 = (v0 / (k2 * CA0)) * (X / (1.0 - X)**2)
    print(f"{X:8.2f} | {V_pfr_1:10.1f} | {V_cstr_1:11.1f} | {V_pfr_2:10.1f} | {V_cstr_2:11.1f}")

print("\n" + "=" * 68)
print("2. BIOCHIMICA & FARMACEUTICA: INIBIZIONE ENZIMATICA E CHENG-PRUSOFF")
print("=" * 68)
Vmax = 100.0   # uM/min
Km = 2.0       # mM
Ki = 2.5       # mM
I_conc = 5.0   # mM
S_grid = np.array([0.5, 1.0, 2.0, 5.0, 10.0, 20.0])

alpha = 1.0 + I_conc / Ki
v_no_inh = (Vmax * S_grid) / (Km + S_grid)
v_comp   = (Vmax * S_grid) / (alpha * Km + S_grid)
v_nonc   = ((Vmax / alpha) * S_grid) / (Km + S_grid)
v_uncomp = ((Vmax / alpha) * S_grid) / ((Km / alpha) + S_grid)

print(f"{'[S] (mM)':>8} | {'No Inib':>9} | {'Compet.':>9} | {'Non-Comp':>9} | {'Incomp.':>9}")
for s, v0_, vc, vnc, vu in zip(S_grid, v_no_inh, v_comp, v_nonc, v_uncomp):
    print(f"{s:8.1f} | {v0_:9.2f} | {vc:9.2f} | {vnc:9.2f} | {vu:9.2f}")

IC50_exp = 45.0  # nM
S_assay = 200.0  # uM
Km_assay = 50.0  # uM
Ki_calc = IC50_exp / (1.0 + S_assay / Km_assay)
print(f"\nCheng-Prusoff: IC50 = {IC50_exp} nM -> Ki = {Ki_calc:.2f} nM (pKi = {-np.log10(Ki_calc*1e-9):.2f})")

print("\n" + "=" * 68)
print("3. GREEN CHEMISTRY: ATOM ECONOMY, E-FACTOR E PMI")
print("=" * 68)
def green_metrics(name, mw_prod, mw_reagents_sum, mass_prod_kg, mass_waste_kg):
    ae = (mw_prod / mw_reagents_sum) * 100.0
    e_factor = mass_waste_kg / mass_prod_kg
    pmi = e_factor + 1.0
    print(f"{name:32s} | AE = {ae:5.1f}% | E-Factor = {e_factor:5.1f} | PMI = {pmi:5.1f}")

green_metrics("Via Cloridrina (Tradizionale)", 44.05, 173.0, 100.0, 420.0)
green_metrics("Ossidazione Catalitica (Ag)",   44.05, 44.05, 100.0, 15.0)
```

## Passo 2 — Esercizi di Estensione per lo Studente
1. **Serie di $N$ CSTR**: calcola il volume totale di $N = 1, 2, 5, 10$ CSTR uguali in serie per raggiungere $X = 0.90$ al 1° ordine e verifica numericamente che per $N \to \infty$ il volume totale converge a $V_{\text{PFR}}$.
2. **Equazione di Carothers**: aggiungi una funzione che plotti $\overline{X}_n$ in funzione della conversione $p \in [0.80, 0.999]$ per $r = 1.00, 0.99, 0.95$.
3. **Filtro di Lipinski automatico**: scrivi una funzione `check_lipinski(mw, clogp, hbd, hba)` che restituisca il numero di violazioni e un verdetto *Pass / Fail* per un elenco di farmaci reali (es. Aspirina, Ibuprofene, Atorvastatina, Ciclosporina).
