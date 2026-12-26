# Lab 01 — Simulatore Computazionale di pH, Curve di Titolazione ed Equazione di Nernst in Python

In questo laboratorio pratico costruirai un simulatore Python autosufficiente (usando solo la libreria standard `math` e opzionalmente `matplotlib`) per:
1. Calcolare il **pH esatto** di un acido debole (risolvendo l'equazione di secondo grado senza approssimazioni).
2. Generare la **curva di titolazione completa** di un acido debole ($\text{CH}_3\text{COOH}$, $pK_a = 4{,}76$) con una base forte ($\text{NaOH}$) e verificare il punto di semiequivalenza e il punto di equivalenza.
3. Simulare la variazione del **potenziale di Nernst** di una pila Daniell al variare del rapporto $[\text{Zn}^{2+}]/[\text{Cu}^{2+}]$.

---

## Prerequisiti
- Python 3.8+ installato nel sistema (`python3 --version`).
- Nessuna dipendenza esterna obbligatoria per il calcolo numerico (opzionale: `pip install matplotlib` se vuoi esportare il grafico PNG).

---

## Passo 1 — Crea lo Script `simulatore_chimica_generale.py`

Crea una cartella di lavoro locale e salva il codice seguente in `simulatore_chimica_generale.py`:

```python
import math

KW = 1.0e-14
R_GAS = 8.3145
FARADAY = 96485.0


def ph_acido_debole_esatto(ca: float, ka: float) -> float:
    """Risolve x^2 + Ka*x - Ka*Ca = 0 (trascurando solo autoprotolisi se Ca > 1e-6)."""
    if ca <= 0:
        return 7.0
    discriminante = ka**2 + 4.0 * ka * ca
    h3o = (-ka + math.sqrt(discriminante)) / 2.0
    return -math.log10(h3o)


def curva_titolazione_acido_debole(
    va_ml: float, ca: float, ka: float, cb: float, vb_list_ml: list[float]
) -> list[tuple[float, float, str]]:
    """Calcola il pH lungo la titolazione HA + NaOH."""
    na = (va_ml / 1000.0) * ca
    pka = -math.log10(ka)
    kb = KW / ka
    risultati = []

    for vb_ml in vb_list_ml:
        nb = (vb_ml / 1000.0) * cb
        v_tot_l = (va_ml + vb_ml) / 1000.0

        if vb_ml == 0.0:
            ph = ph_acido_debole_esatto(ca, ka)
            regione = "Iniziale (acido debole)"
        elif nb < na - 1e-12:
            # Regione tampone: Henderson-Hasselbalch
            ph = pka + math.log10(nb / (na - nb))
            regione = "Tampone (semiequivalenza)" if abs(nb - 0.5 * na) < 1e-9 else "Regione tampone"
        elif abs(nb - na) <= 1e-12:
            # Punto di equivalenza: idrolisi della base coniugata A-
            c_sale = na / v_tot_l
            oh = (-kb + math.sqrt(kb**2 + 4.0 * kb * c_sale)) / 2.0
            ph = 14.0 + math.log10(oh)
            regione = "PUNTO DI EQUIVALENZA (pH > 7)"
        else:
            # Eccesso di base forte
            oh = (nb - na) / v_tot_l
            ph = 14.0 + math.log10(oh)
            regione = "Eccesso base forte"

        risultati.append((vb_ml, ph, regione))
    return risultati


def potenziale_nernst(e0: float, n: int, q: float, temp_k: float = 298.15) -> float:
    """Calcola E = E0 - (RT / nF) * ln(Q)."""
    return e0 - (R_GAS * temp_k / (n * FARADAY)) * math.log(q)


if __name__ == "__main__":
    print("=== 1. TITOLAZIONE 50.0 mL CH3COOH 0.100 M (Ka=1.8e-5) CON NaOH 0.100 M ===")
    volumi = [0.0, 10.0, 25.0, 40.0, 49.0, 50.0, 51.0, 60.0]
    curva = curva_titolazione_acido_debole(
        va_ml=50.0, ca=0.100, ka=1.8e-5, cb=0.100, vb_list_ml=volumi
    )
    print(f"{'V(NaOH) mL':>10} | {'pH':>6} | Regione")
    print("-" * 55)
    for vb, ph, reg in curva:
        print(f"{vb:10.1f} | {ph:6.2f} | {reg}")

    print("\n=== 2. EQUAZIONE DI NERNST: PILA DANIELL (E0 = +1.10 V, n = 2, T = 298.15 K) ===")
    for q in [1e-4, 1e-2, 1.0, 1e2, 1e4]:
        e_cell = potenziale_nernst(e0=1.10, n=2, q=q)
        print(f"Q = {q:8.4g}  -->  E_cella = {e_cell:+.4f} V")
```

---

## Passo 2 — Esecuzione e Analisi dei Risultati

Esegui lo script da terminale:
```bash
python3 simulatore_chimica_generale.py
```

### Verifica Concettuale dell'Output Atteso
1. **A $V(\text{NaOH}) = 0{,}0\ \text{mL}$**: il pH deve risultare $\approx 2{,}88$ (acido acetico $0{,}100\ \text{M}$).
2. **A $V(\text{NaOH}) = 25{,}0\ \text{mL}$ (semiequivalenza)**: il pH coincide esattamente con $\text{p}K_a = 4{,}74$.
3. **A $V(\text{NaOH}) = 50{,}0\ \text{mL}$ (punto di equivalenza)**: il pH salta a $\approx 8{,}72$ (basico per idrolisi dello ione acetato $\text{CH}_3\text{COO}^-$). Per questo l'indicatore ideale è la **fenolftaleina** (viraggio $8{,}2\text{–}10{,}0$) e non il metilarancio!
4. **Nella pila Daniell**: ogni aumento di un fattore $100$ nel quoziente $Q = [\text{Zn}^{2+}]/[\text{Cu}^{2+}]$ abbassa $E_{\text{cella}}$ di esattamente $\frac{0{,}0592}{2} \cdot 2 = 0{,}0592\ \text{V}$.

---

## Passo 3 — Estensione Consigliata (Sfida)
Modifica lo script per aggiungere:
- Un confronto tra curva di titolazione di acido forte ($\text{HCl}$) e acido debole ($\text{CH}_3\text{COOH}$).
- Il calcolo del volume di tampone necessario per resistere a una variazione di $\Delta\text{pH} < 0{,}20$ dopo aggiunta di $\text{HCl}$ $0{,}01\ \text{mol}$.
