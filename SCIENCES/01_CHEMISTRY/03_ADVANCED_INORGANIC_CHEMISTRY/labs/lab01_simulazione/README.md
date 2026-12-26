# Lab 01 — Calcolatore di Campo Cristallino (CFSE, Spin, Magnetismo) e Regola dei 18 Elettroni in Python

In questo laboratorio computazionale costruirai uno script Python autosufficiente (solo libreria standard) per:
1. Calcolare automaticamente la configurazione elettronica $t_{2g}^x e_g^y$, la **CFSE** (in unità di $\Delta_o$), il numero di elettroni spaiati, il **momento magnetico di solo spin $\mu_{\text{so}}$** e la presenza di **effetto Jahn-Teller** per qualsiasi configurazione $d^1\text{–}d^{10}$ ottaedrica (alto spin e basso spin).
2. Verificare la **regola dei 18 elettroni** (metodo neutro) per complessi organometallici a partire dal metallo di transizione e dalla lista dei suoi leganti.

---

## Passo 1 — Crea lo Script `simulatore_inorganica_avanzata.py`

```python
import math

GRUPPI_METALLI = {
    "Ti": 4, "V": 5, "Cr": 6, "Mn": 7, "Fe": 8, "Co": 9, "Ni": 10, "Cu": 11,
    "Zr": 4, "Mo": 6, "Ru": 8, "Rh": 9, "Pd": 10, "W": 6, "Re": 7, "Os": 8, "Ir": 9, "Pt": 10,
}

ELETTRONI_LEGANTI_NEUTRO = {
    "CO": 2, "PPh3": 2, "PR3": 2, "NH3": 2, "H2O": 2, "C2H4": 2, "py": 2,
    "H": 1, "Cl": 1, "Br": 1, "I": 1, "CH3": 1, "Ph": 1, "CN": 1,
    "Cp": 5, "C6H6": 6, "allyl": 3, "NO_lin": 3, "NO_bent": 1,
}


def analizza_ottaedrico_cft(n_d: int, spin: str = "HS") -> dict:
    """Calcola t2g, eg, CFSE, elettroni spaiati, mu_so e Jahn-Teller per complessi Oh."""
    if not (1 <= n_d <= 10):
        raise ValueError("n_d deve essere compreso tra 1 e 10.")

    if spin.upper() == "HS" or n_d in (1, 2, 3, 8, 9, 10):
        # Riempimento Hund: t2g(3) -> eg(2) -> t2g(3) -> eg(2)
        if n_d <= 3:
            t2g, eg = n_d, 0
        elif n_d <= 5:
            t2g, eg = 3, n_d - 3
        elif n_d <= 8:
            t2g, eg = n_d - 2, 2
        else:
            t2g, eg = 6, n_d - 6
    else:
        # Basso spin (d4-d7): riempie prima tutto t2g (fino a 6)
        t2g = min(6, n_d)
        eg = max(0, n_d - 6)

    spaiati_t2g = t2g if t2g <= 3 else 6 - t2g
    spaiati_eg = eg if eg <= 2 else 4 - eg
    n_spaiati = spaiati_t2g + spaiati_eg

    cfse = round(-0.4 * t2g + 0.6 * eg, 2)
    mu_so = round(math.sqrt(n_spaiati * (n_spaiati + 2)), 2)

    if eg in (1, 3):
        jt = "FORTE (eg asimmetrico)"
    elif t2g in (1, 2, 4, 5):
        jt = "Debole (t2g asimmetrico)"
    else:
        jt = "Nessuno"

    return {
        "config": f"t2g^{t2g} eg^{eg}",
        "CFSE_Delta_o": cfse,
        "spaiati": n_spaiati,
        "mu_so_BM": mu_so,
        "Jahn_Teller": jt,
    }


def conta_18_elettroni(metallo: str, leganti: list[str], carica: int = 0) -> tuple[int, str]:
    """Applica la regola dei 18 elettroni con il metodo neutro."""
    e_tot = GRUPPI_METALLI[metallo] - carica
    for lig in leganti:
        e_tot += ELETTRONI_LEGANTI_NEUTRO[lig]
    stato = "SATURO (18 e-)" if e_tot == 18 else f"INSATURO/ECCEZIONE ({e_tot} e-)"
    return e_tot, stato


if __name__ == "__main__":
    print("=== 1. TABELLA CFT OTTAEDRICA (d4 - d7: ALTO SPIN vs BASSO SPIN) ===")
    for nd in range(4, 8):
        hs = analizza_ottaedrico_cft(nd, "HS")
        ls = analizza_ottaedrico_cft(nd, "LS")
        print(f"d^{nd} HS: {hs['config']:10s} | CFSE={hs['CFSE_Delta_o']:5.1f} Do | n={hs['spaiati']} | mu={hs['mu_so_BM']:4.2f} BM | JT: {hs['Jahn_Teller']}")
        print(f"d^{nd} LS: {ls['config']:10s} | CFSE={ls['CFSE_Delta_o']:5.1f} Do | n={ls['spaiati']} | mu={ls['mu_so_BM']:4.2f} BM | JT: {ls['Jahn_Teller']}")

    print("\n=== 2. VERIFICA REGOLA DEI 18 ELETTRONI ===")
    esempi = [
        ("Cr(CO)6", "Cr", ["CO"] * 6, 0),
        ("Ferrocene Fe(Cp)2", "Fe", ["Cp", "Cp"], 0),
        ("[Mn(CO)5]-", "Mn", ["CO"] * 5, -1),
        ("Wilkinson RhCl(PPh3)3", "Rh", ["Cl", "PPh3", "PPh3", "PPh3"], 0),
    ]
    for nome, m, ligs, q in esempi:
        e_tot, stato = conta_18_elettroni(m, ligs, q)
        print(f"{nome:24s} -> {e_tot:2d} e-  [{stato}]")
```

---

## Passo 2 — Esecuzione e Analisi

```bash
python3 simulatore_inorganica_avanzata.py
```

### Verifica Concettuale
- Osserva che **$d^6$ LS** ($t_{2g}^6 e_g^0$) raggiunge il picco assoluto di stabilizzazione ($\text{CFSE} = -2{,}4\ \Delta_o$, $\mu_{\text{so}} = 0\ \mu_B$), spiegando la straordinaria inerzia cinetica dei complessi di $\text{Co(III)}$ e $\text{Fe(II)}$ a campo forte.
- Osserva che il catalizzatore di Wilkinson risulta **$16\ e^-$**: è proprio questa insaturazione elettronica che gli permette di attivare $\text{H}_2$ per addizione ossidativa!

---

## Passo 3 — Estensione Consigliata
Aggiungi il supporto per complessi **tetraedrici ($T_d$)** (con $e$ a $-0{,}6\Delta_t$ e $t_2$ a $+0{,}4\Delta_t$) e calcola l'**OSPE** (*Octahedral Site Preference Energy* $= \text{CFSE}_{\text{ott}} - \text{CFSE}_{\text{tet}}$) per prevedere quali spinelli $\text{AB}_2\text{O}_4$ sono normali e quali inversi.
