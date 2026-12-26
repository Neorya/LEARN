# Lab 01 — Analizzatore Spettroscopico Organico in Python (IHD, Pattern $^1\text{H}$ NMR e Cluster Isotopici MS)

In questo laboratorio computazionale realizzerai uno script Python (solo libreria standard) che riproduce gli strumenti usati dai chimici organici per la **determinazione strutturale**:
1. Calcolo automatico dell'**Indice di Deficienza di Idrogeno (IHD)** e verifica della **regola dell'azoto** a partire da una formula molecolare $\text{C}_c\text{H}_h\text{N}_n\text{O}_o\text{X}_x$.
2. Generazione dei **multipletti $^1\text{H}$ NMR** del primo ordine secondo la regola $(n+1)$ e il triangolo di Pascal.
3. Simulazione dei **cluster isotopici di spettrometria di massa ($M, M+2, M+4$)** per composti contenenti cloro ($^{35}\text{Cl}/^{37}\text{Cl}$) e bromo ($^{79}\text{Br}/^{81}\text{Br}$).

---

## Passo 1 — Crea lo Script `analizzatore_spettri_organici.py`

```python
import math


def calcola_ihd_e_massa(c: int, h: int, n: int = 0, o: int = 0, cl: int = 0, br: int = 0) -> dict:
    """Calcola IHD, massa monoisotopica nominale e regola dell'azoto."""
    x = cl + br
    ihd = (2 * c + 2 + n - h - x) / 2.0
    massa_nom = 12 * c + 1 * h + 14 * n + 16 * o + 35 * cl + 79 * br
    regola_n = "Dispari (numero dispari di N)" if n % 2 == 1 else "Pari (0 o numero pari di N)"
    return {
        "IHD": ihd,
        "M_nominale": massa_nom,
        "Regola_Azoto": regola_n,
        "Indizio_Aromatico": ihd >= 4 and c >= 6,
    }


def multipletto_nmr(n_vicini: int) -> tuple[str, list[int]]:
    """Restituisce nome del multipletto e rapporti di intensita (Triangolo di Pascal)."""
    nomi = {
        0: "singoletto (s)",
        1: "doppietto (d)",
        2: "tripletto (t)",
        3: "quartetto (q)",
        4: "quintetto (quint)",
        5: "sestetto (sext)",
        6: "settetto (sept)",
    }
    nome = nomi.get(n_vicini, f"multipletto ({n_vicini + 1} picchi)")
    rapporti = [math.comb(n_vicini, k) for k in range(n_vicini + 1)]
    return nome, rapporti


def cluster_isotopico_alogeni(n_cl: int = 0, n_br: int = 0) -> list[tuple[str, float]]:
    """Calcola la distribuzione binomiale relativa per M, M+2, M+4..."""
    p_cl37 = 0.2423  # 35Cl = 75.77%, 37Cl = 24.23%
    p_br81 = 0.4931  # 79Br = 50.69%, 81Br = 49.31%

    dist = {0: 1.0}
    for _ in range(n_cl):
        nuova = {}
        for shift, prob in dist.items():
            nuova[shift] = nuova.get(shift, 0.0) + prob * (1.0 - p_cl37)
            nuova[shift + 2] = nuova.get(shift + 2, 0.0) + prob * p_cl37
        dist = nuova

    for _ in range(n_br):
        nuova = {}
        for shift, prob in dist.items():
            nuova[shift] = nuova.get(shift, 0.0) + prob * (1.0 - p_br81)
            nuova[shift + 2] = nuova.get(shift + 2, 0.0) + prob * p_br81
        dist = nuova

    max_p = max(dist.values())
    return [(f"M+{k}" if k > 0 else "M  ", round(100.0 * p / max_p, 1)) for k, p in sorted(dist.items())]


if __name__ == "__main__":
    print("=== 1. ANALISI FORMULA: ACETOFENONE (C8H8O) ===")
    print(calcola_ihd_e_massa(c=8, h=8, o=1))

    print("\n=== 2. PATTERN 1H NMR: GRUPPO ETILE (-CH2CH3) E ISOPROPILE (-CH(CH3)2) ===")
    for desc, vicini in [("CH3 di etile", 2), ("CH2 di etile", 3), ("CH di isopropile", 6)]:
        nome, rap = multipletto_nmr(vicini)
        print(f"{desc:18s} -> {nome:16s} | Intensita: {':'.join(map(str, rap))}")

    print("\n=== 3. CLUSTER ISOTOPICI MS (INTENSITA RELATIVA %) ===")
    for label, ncl, nbr in [("1 Cl (es. PhCl)", 1, 0), ("1 Br (es. PhBr)", 0, 1), ("2 Cl (es. CH2Cl2)", 2, 0), ("1 Cl + 1 Br", 1, 1)]:
        cluster = cluster_isotopico_alogeni(n_cl=ncl, n_br=nbr)
        stampa = ", ".join(f"{picco}={val}%" for picco, val in cluster)
        print(f"{label:20s} -> {stampa}")
```

---

## Passo 2 — Esecuzione e Verifica

```bash
python3 analizzatore_spettri_organici.py
```

### Cosa Osservare nell'Output
- Per **1 Cl**: $M : M+2 \approx 100\% : 32\%$ (rapporto classico **$3:1$**).
- Per **1 Br**: $M : M+2 \approx 100\% : 97{,}3\%$ (rapporto classico **$1:1$**).
- Per **2 Cl**: $M : M+2 : M+4 \approx 100\% : 64\% : 10\%$ (rapporto classico **$9:6:1$**).
- Per **1 Cl + 1 Br**: il picco più intenso diventa **$M+2$** ($M : M+2 : M+4 \approx 3:4:1$).

---

## Passo 3 — Estensione Consigliata
Aggiungi una funzione che, dato un valore di chemical shift $\delta$ (ppm) o una banda IR ($\text{cm}^{-1}$), restituisca i possibili gruppi funzionali compatibili.
