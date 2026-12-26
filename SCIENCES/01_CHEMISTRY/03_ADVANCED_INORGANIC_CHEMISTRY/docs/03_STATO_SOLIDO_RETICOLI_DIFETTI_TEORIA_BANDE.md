# Capitolo 3 — Chimica dello Stato Solido: Reticoli, Difetti e Teoria delle Bande

## 1. Reticoli Cristallini, Impacchettamento Compatto e Strutture Ioniche

Un cristallo è descritto dalla **cella elementare** ripetuta periodicamente nello spazio (7 sistemi cristallini, **14 reticoli di Bravais**). Nei metalli gli atomi si dispongono massimizzando il fattore di impacchettamento:

| Struttura | Sequenza Strati | N. Coordinazione | Atomi per Cella ($Z$) | Fattore di Impacchettamento |
| :--- | :---: | :---: | :---: | :---: |
| **Cubica semplice (sc)** | AAAA | 6 | 1 | $52{,}4\%$ |
| **Cubica a corpo centrato (bcc)** | — | 8 | 2 | $68{,}0\%$ |
| **Cubica a facce centrate (fcc / ccp)** | ABCABC | 12 | 4 | $74{,}0\%$ |
| **Esagonale compatta (hcp)** | ABAB | 12 | 2 (cella prim.) | $74{,}0\%$ |

In un reticolo compatto di $N$ sfere (anioni) esistono esattamente **$N$ siti ottaedrici ($O_h$)** e **$2N$ siti tetraedrici ($T_d$)**.

### Strutture Ioniche Fondamentali
Il rapporto dei raggi ionici ($r_+/r_-$) guida il numero di coordinazione (regola del rapporto dei raggi):
- **$\text{NaCl}$ (salgemma)**: anioni $\text{Cl}^-$ in *fcc*, cationi $\text{Na}^+$ nel **100% dei siti ottaedrici** $\implies$ coordinazione **(6, 6)**, $Z = 4$.
- **$\text{CsCl}$**: reticolo cubico semplice di $\text{Cl}^-$ con $\text{Cs}^+$ al centro del cubo $\implies$ coordinazione **(8, 8)**, $Z = 1$.
- **$\text{ZnS}$ (blenda di zinco)**: $\text{S}^{2-}$ in *fcc*, $\text{Zn}^{2+}$ nel **50% dei siti tetraedrici** $\implies$ coordinazione **(4, 4)**, $Z = 4$.
- **$\text{CaF}_2$ (fluorite)**: $\text{Ca}^{2+}$ in *fcc*, $\text{F}^-$ nel **100% dei siti tetraedrici** $\implies$ coordinazione **(8, 4)**, $Z = 4$.
- **Perovskite ($\text{ABO}_3$, es. $\text{BaTiO}_3$)**: $\text{A}$ ai vertici, $\text{B}$ al centro (coordinazione ottaedrica con 6 $\text{O}$), $\text{O}$ ai centri delle facce; cruciale per ferroelettrici, superconduttori ad alta $T_c$ e celle solari!

---

## 2. Difetti Cristallini

Per ragioni termodinamiche ($\Delta G = \Delta H - T\Delta S$, a $T > 0\ \text{K}$ l'entropia configurazionale impone difetti), nessun cristallo reale è perfetto:
- **Difetto di Schottky**: coppia di vacanze stechiometriche (un catione e un anione mancanti dal reticolo, es. in $\text{NaCl}$). **Riduce la densità** del cristallo.
- **Difetto di Frenkel**: uno ione (tipicamente il catione più piccolo, es. $\text{Ag}^+$ in $\text{AgCl}$) lascia il suo sito reticolare occupando un **sito interstiziale**. **La densità resta invariata**.
- **Centri $F$ (*Farbzentren*)**: una vacanza anionica intrappola un elettrone per mantenere l'elettroneutralità (conferisce colore a cristalli altrimenti incolori, es. $\text{NaCl}$ riscaldato in vapori di $\text{Na}$ diventa giallo).
- **Difetti non stechiometrici**: comuni negli ossidi di metalli di transizione con stati di ossidazione multipli (es. wüstite $\text{Fe}_{1-x}\text{O}$ con $x \approx 0{,}05$, dove alcuni $\text{Fe}^{2+}$ sono sostituiti da $\text{Fe}^{3+}$ più vacanze cationiche).

---

## 3. Teoria delle Bande e Semiconduttori

Estendendo la teoria MO da 2 atomi a $N \sim 10^{23}$ atomi in un cristallo, gli $N$ orbitali molecolari si fondono in **bande energetiche quasi continue** separate da intervalli proibiti (**band gap**, $E_g$):
- **Banda di Valenza (BV)**: banda più alta occupata dagli elettroni a $0\ \text{K}$.
- **Banda di Conduzione (BC)**: banda più bassa vuota (o parzialmente riempita).

```mermaid
flowchart LR
    MET["METALLO\nBanda parzialmente piena\no BV/BC sovrapposte (Eg = 0)\nConducibilità ↓ con T"]
    SEMI["SEMICONDUTTORE\nBand gap piccolo (Eg ≈ 0,5–3 eV)\nEs. Si (1,1 eV), GaAs (1,4 eV)\nConducibilità ↑ con T"]
    ISO["ISOLANTE\nBand gap ampio (Eg > 4 eV)\nEs. Diamante (5,5 eV), SiO2\nNessuna conduzione"]
```

### Semiconduttori Intrinseci ed Estrinseci (Drogaggio)
- **Intrinseci** (es. $\text{Si}$ ultrapuro, gruppo 14): l'eccitazione termica promuove elettroni dalla BV alla BC creando coppie elettrone-lacuna ($n_e = n_h \propto e^{-E_g / 2k_B T}$).
- **Drogaggio di tipo $n$**: introduzione di impurezze del **gruppo 15** ($\text{P, As}$, 5 $e^-$ di valenza) nel silicio. L'elettrone extra occupa un **livello donatore** appena sotto la BC ed è facilmente promosso in BC (portatori maggioritari: **elettroni**).
- **Drogaggio di tipo $p$**: introduzione di impurezze del **gruppo 13** ($\text{B, Ga}$, 3 $e^-$ di valenza). Crea un **livello accettore** appena sopra la BV che accetta elettroni lasciando **lacune positive ($h^+$)** mobili in BV (portatori maggioritari: **lacune**).
- L'unione di un semiconduttore $p$ e uno $n$ genera la **giunzione $p\text{-}n$**, base di diodi, transistor, LED e celle fotovoltaiche.

### Esempio Numerico Svolto (Densità Teorica del Rame *fcc*)
**Problema:** Il rame ($M = 63{,}55\ \text{g/mol}$) cristallizza in un reticolo *fcc* ($Z = 4$) con parametro di cella $a = 361{,}5\ \text{pm} = 3{,}615 \times 10^{-8}\ \text{cm}$. Calcola la densità teorica $\rho$.
**Soluzione:**
$$\rho = \frac{Z \cdot M}{N_A \cdot a^3} = \frac{4 \cdot 63{,}55}{6{,}022 \times 10^{23} \cdot (3{,}615 \times 10^{-8})^3} = \frac{254{,}2}{6{,}022 \times 10^{23} \cdot 4{,}724 \times 10^{-23}} = \frac{254{,}2}{28{,}45} = \mathbf{8{,}94\ \text{g/cm}^3}.$$
