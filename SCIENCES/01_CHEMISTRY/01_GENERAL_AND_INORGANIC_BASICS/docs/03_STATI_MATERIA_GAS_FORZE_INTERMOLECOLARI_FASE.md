# Capitolo 3 — Forze Intermolecolari, Stati della Materia, Gas e Diagrammi di Fase

## 1. Stato Gassoso: Gas Ideali e Reali

### 1.1 Equazione di Stato dei Gas Ideali
Un gas ideale è costituito da particelle puntiformi prive di interazioni intermolecolari con urti perfettamente elastici. La sua equazione di stato è:
$$PV = nRT$$
Valori della costante universale dei gas $R$:
- $R = 0{,}082057\ \text{L}\cdot\text{atm}\cdot\text{mol}^{-1}\cdot\text{K}^{-1}$
- $R = 8{,}3145\ \text{J}\cdot\text{mol}^{-1}\cdot\text{K}^{-1} = 8{,}3145\ \text{Pa}\cdot\text{m}^3\cdot\text{mol}^{-1}\cdot\text{K}^{-1}$

Da $PV = nRT$ si ricava la densità $d$ in funzione della massa molare $M$:
$$d = \frac{m}{V} = \frac{PM}{RT}$$

### 1.2 Miscele di Gas: Legge di Dalton
In una miscela di gas ideali, la pressione totale è la somma delle pressioni parziali:
$$P_{\text{tot}} = \sum_i P_i, \qquad P_i = x_i P_{\text{tot}}, \qquad x_i = \frac{n_i}{n_{\text{tot}}}$$

### 1.3 Teoria Cinetica Molecolare e Legge di Graham
L'energia cinetica media di 1 mole di gas ideale dipende **solo dalla temperatura assoluta**:
$$E_{k,\text{mol}} = \frac{3}{2}RT$$
La velocità quadratica media (*root-mean-square speed*) è:
$$v_{\text{rms}} = \sqrt{\frac{3RT}{M}} \quad (\text{con } M \text{ in kg}\cdot\text{mol}^{-1} \text{ e } R = 8{,}3145\ \text{J}\cdot\text{mol}^{-1}\cdot\text{K}^{-1})$$
Di conseguenza, la velocità di effusione/diffusione di due gas alla stessa $T$ segue la **legge di Graham**:
$$\frac{r_1}{r_2} = \sqrt{\frac{M_2}{M_1}}$$

### 1.4 Gas Reali ed Equazione di van der Waals
Ad alte pressioni e basse temperature, i gas deviano dall'idealità ($Z = \frac{PV}{nRT} \ne 1$) per due motivi: il volume proprio delle molecole ($b$) e le forze attrattive intermolecolari ($a$). L'**equazione di van der Waals** li corregge:
$$\left(P + \frac{an^2}{V^2}\right)(V - nb) = nRT$$
- $a$ aumenta con la polarità e la polarizzabilità delle molecole (forze attrattive).
- $b$ aumenta con la dimensione molecolare (volume escluso).

---

## 2. Forze Intermolecolari

Le forze intermolecolari sono più deboli dei legami covalenti ($150\text{–}1000\ \text{kJ/mol}$), ma determinano punti di fusione/ebollizione, viscosità, tensione superficiale e solubilità.

| Tipo di Interazione | Energia Tipica (kJ/mol) | Molecole Coinvolte | Dipendenza / Esempio |
| :--- | :---: | :--- | :--- |
| **Ione-Dipolo** | $40\text{–}600$ | Ioni + molecole polari | Idratazione di $\text{Na}^+$ e $\text{Cl}^-$ in $\text{H}_2\text{O}$ |
| **Legame a Idrogeno** | $10\text{–}40$ | $\text{H}$ legato a $\text{F, O, N}$ verso coppia solitaria su $\text{F, O, N}$ | $\text{H}_2\text{O}$ ($T_{\text{eb}} = 100^\circ\text{C}$ vs $\text{H}_2\text{S} = -60^\circ\text{C}$), DNA |
| **Dipolo-Dipolo** | $5\text{–}25$ | Molecole polari permanenti | Acetone, $\text{HCl}$, $\text{CH}_3\text{Cl}$ |
| **Dispersione di London** | $0{,}05\text{–}40$ | **Tutte** le molecole (dipoli istantanei indotti) | Crescono con massa molare, numero di $e^-$ e superficie ($\text{I}_2$ solido vs $\text{F}_2$ gas) |

> **Regola pratica di solubilità ("il simile scioglie il simile"):** Soluti polari/ionici si sciolgono in solventi polari (es. $\text{NaCl}$ o glucosio in acqua); soluti apolari si sciolgono in solventi apolari (es. $\text{I}_2$ o oli in esano $\text{C}_6\text{H}_{14}$).

---

## 3. Liquidi, Tensione di Vapore ed Equazione di Clausius-Clapeyron

In un recipiente chiuso a temperatura $T$, si stabilisce un equilibrio dinamico tra evaporazione e condensazione: la pressione del vapore all'equilibrio è la **tensione di vapore** $P_{\text{vap}}$.
- Un liquido bolle quando $P_{\text{vap}}(T) = P_{\text{esterna}}$ (punto di ebollizione normale a $P_{\text{ext}} = 1\ \text{atm}$).
- Più forti sono le forze intermolecolari, più alta è $\Delta H_{\text{vap}}$, più **bassa** è $P_{\text{vap}}$ e più **alto** è $T_{\text{eb}}$.

La dipendenza di $P_{\text{vap}}$ dalla temperatura è descritta dall'**equazione di Clausius-Clapeyron**:
$$\ln\!\left(\frac{P_2}{P_1}\right) = -\frac{\Delta H_{\text{vap}}}{R}\left(\frac{1}{T_2} - \frac{1}{T_1}\right)$$

---

## 4. Diagrammi di Fase ($\text{H}_2\text{O}$ vs $\text{CO}_2$)

Un diagramma di fase ($P$ vs $T$) mostra le regioni di stabilità di solido, liquido e gas, separate dalle curve di coesistenza (fusione, vaporizzazione, sublimazione):

```mermaid
flowchart LR
    S["SOLIDO"] -- "Fusione (ΔH > 0)" --> L["LIQUIDO"]
    L -- "Vaporizzazione (ΔH > 0)" --> G["GAS / VAPORE"]
    S -- "Sublimazione (ΔH > 0)" --> G
    G -- "Brinamento (ΔH < 0)" --> S
    L -- "Solidificazione (ΔH < 0)" --> S
    G -- "Condensazione (ΔH < 0)" --> L
```

**Punti notevoli:**
- **Punto triplo**: unica coppia $(T_t, P_t)$ in cui coesistono all'equilibrio solido, liquido e vapore ($\text{H}_2\text{O}$: $0{,}01^\circ\text{C}$, $0{,}006\ \text{atm}$; $\text{CO}_2$: $-56{,}6^\circ\text{C}$, $5{,}11\ \text{atm}$). Poiché per la $\text{CO}_2$ $P_t > 1\ \text{atm}$, a pressione atmosferica il ghiaccio secco sublima direttamente senza fondere!
- **Punto critico** $(T_c, P_c)$: oltre questo punto scompare il menisco tra liquido e gas e si ottiene un **fluido supercritico** (es. $\text{CO}_2$ supercritica usata per decaffeinare il caffè).
- **Pendenza della curva solido-liquido**: per la maggior parte delle sostanze è positiva ($\rho_{\text{solido}} > \rho_{\text{liquido}}$). Per l'**acqua** è **negativa** perché la struttura aperta a legami a idrogeno del ghiaccio rende $\rho_{\text{ghiaccio}} < \rho_{\text{acqua liquida}}$: aumentando la pressione il ghiaccio fonde.

### Esempio Numerico Svolto (Clausius-Clapeyron)
**Problema:** L'etanolo ha punto di ebollizione normale $T_1 = 78{,}3^\circ\text{C}$ ($351{,}45\ \text{K}$, $P_1 = 760\ \text{torr}$) e $\Delta H_{\text{vap}} = 38{,}56\ \text{kJ/mol}$. Calcola la sua tensione di vapore a $25{,}0^\circ\text{C}$ ($298{,}15\ \text{K}$).
**Soluzione:**
$$\ln\!\left(\frac{P_2}{760}\right) = -\frac{38\,560}{8{,}3145}\left(\frac{1}{298{,}15} - \frac{1}{351{,}45}\right) = -4637{,}7 \cdot (0{,}0033540 - 0{,}0028454) = -2{,}359$$
$$P_2 = 760 \cdot e^{-2{,}359} = 760 \cdot 0{,}0945 = 71{,}8\ \text{torr}$$
