# Capitolo 2 — Chimica dei Materiali e Polimeri

La chimica dei materiali mette in relazione la struttura atomica/molecolare, la microstruttura e le proprietà macroscopiche (meccaniche, elettriche, ottiche, elettrochimiche) di polimeri, sistemi di accumulo energetico, nanomateriali, ceramici e semiconduttori.

---

## 1. Scienza dei Polimeri

### 1.1 Pesi Molecolari Medi e Indice di Polidispersità (PDI)
Un polimero sintetico è una distribuzione di catene di diversa lunghezza:
- **Peso molecolare medio numerico**: $M_n = \dfrac{\sum_i N_i M_i}{\sum_i N_i}$
- **Peso molecolare medio ponderale**: $M_w = \dfrac{\sum_i N_i M_i^2}{\sum_i N_i M_i}$
- **Indice di Polidispersità (PDI o $\text{Đ}$)**: $\text{PDI} = \dfrac{M_w}{M_n} \ge 1$ ($\text{PDI} = 1$ per polimeri monodispersi come le proteine).

### 1.2 Polimerizzazione a Catena (Radicalica) vs a Stadi (Condensazione)

| Caratteristica | Polimerizzazione Radicalica (a Catena) | Polimerizzazione a Condensazione (a Stadi) |
| :--- | :--- | :--- |
| **Monomeri Tipici** | Alcheni vinilici ($\text{CH}_2=\text{CHR}$: PE, PP, PVC, PS, PMMA) | Bifunzionali (diacidi + dioli/diammine: PET, Nylon-6,6) |
| **Meccanismo** | Iniziazione (AIBN/perossidi) $\to$ Propagazione $\to$ Terminazione (accoppiamento/disproporzionamento) | Reazione graduale tra qualsiasi coppia di gruppi funzionali (spesso con eliminazione di $\text{H}_2\text{O}$) |
| **Crescita di $M_n$** | Alti pesi molecolari sin da basse conversioni | Alti pesi molecolari solo a conversioni $p > 0.99$ |
| **Equazione Chiave** | Velocità: $R_p = k_p[\text{M}]\sqrt{\dfrac{f k_d [\text{I}]}{k_t}}$ | **Equazione di Carothers**: $\overline{X}_n = \dfrac{1}{1 - p}$ (stechiometrica) |

Per sbilanciamento stechiometrico $r = N_A / N_B \le 1$, l'equazione di Carothers generalizzata diventa:
$$\overline{X}_n = \frac{1 + r}{1 + r - 2rp}$$

### 1.3 Termoplastici, Termoindurenti ed Elastomeri
- **Termoplastici** (PE, PET, PC, Nylon): catene lineari o ramificate unite da forze intermolecolari deboli; fondono per riscaldamento e sono **riciclabili meccanicamente**. Caratterizzati da temperatura di transizione vetrosa $T_g$ (fase amorfa) e temperatura di fusione $T_m$ (fase cristallina).
- **Termoindurenti** (resine epossidiche, bachelite, poliuretani reticolati): rete covalente tridimensionale (*cross-linking*); non fondono ma degradano ad alte $T$; elevata stabilità termica e meccanica.
- **Elastomeri** (gomma vulcanizzata, siliconi): debolmente reticolati con $T_g \ll T_{\text{amb}}$; elasticità prevalentemente **entropica**.

---

## 2. Materiali per l'Energia: Batterie Li-Ion e Celle a Combustibile

### 2.1 Batterie agli Ioni di Litio (Li-Ion)
Operano tramite meccanismo di **intercalazione reversibile** (*rocking-chair*):
- **Anodo (polo negativo in scarica)**: grafite ($\text{Li}_x\text{C}_6$, capacità teorica $372\text{ mAh g}^{-1}$); alternative emergenti: silicio ($\text{Li}_{15}\text{Si}_4$, alta capacità ma forte espansione volumetrica).
- **Catodo (polo positivo in scarica)**: ossidi stratificati $\text{LiCoO}_2$ (LCO), $\text{LiNi}_x\text{Mn}_y\text{Co}_z\text{O}_2$ (NMC) o olivina $\text{LiFePO}_4$ (LFP, sicura e longeva).
- **Elettrolita**: sale di litio ($\text{LiPF}_6$) in solventi carbonati organici anidri (EC/DMC) + separatore microporoso; alla prima carica si forma lo strato passivante **SEI** (*Solid Electrolyte Interphase*) sull'anodo.

Reazione globale in scarica (LCO/grafite, $E_{\text{cella}} \approx 3.7\text{ V}$):
$$\text{Li}_x\text{C}_6 + \text{Li}_{1-x}\text{CoO}_2 \underset{\text{Carica}}{\overset{\text{Scarica}}{\rightleftharpoons}} 6\,\text{C} + \text{LiCoO}_2$$

### 2.2 Celle a Combustibile (Fuel Cells)
Convertono direttamente l'energia chimica di un combustibile ($\text{H}_2$) in elettricità senza il limite del ciclo di Carnot ($\eta_{\max} = \Delta G / \Delta H \approx 83\%$ per $\text{H}_2/\text{O}_2$ a $25\,^\circ\text{C}$):
- **PEMFC** (*Proton Exchange Membrane*, membrana Nafion, $T \approx 80\,^\circ\text{C}$, catalizzatore Pt/C):
  - Anodo: $\text{H}_2 \to 2\,\text{H}^+ + 2\,e^-$
  - Catodo: $\frac{1}{2}\text{O}_2 + 2\,\text{H}^+ + 2\,e^- \to \text{H}_2\text{O}$ ($E^\circ = 1.23\text{ V}$)
- **SOFC** (*Solid Oxide Fuel Cell*, elettrolita ceramico YSZ conduttore di $\text{O}^{2-}$, $T = 700\text{--}1000\,^\circ\text{C}$): flessibile ai combustibili (anche $\text{CH}_4$, syngas), non richiede platino.

---

## 3. Nanomateriali, Ceramici e Semiconduttori

### 3.1 Nanomateriali (Dimensioni $1\text{--}100\text{ nm}$)
A scala nanometrica, il rapporto superficie/volume esplode e compare l'**effetto di confinamento quantistico** (modello particella in una scatola: $\Delta E \propto 1/R^2$).
- **0D**: Quantum Dots (CdSe, perovskiti — colore di fluorescenza modulabile dalla dimensione $R$), fullereni ($\text{C}_{60}$), nanoparticelle metalliche (Au/Ag con risonanza plasmonica LSPR).
- **1D**: Nanotubi di carbonio (CNT), nanofili.
- **2D**: **Grafene** (monostrato $sp^2$ a nido d'ape, mobilità elettronica record), $\text{MoS}_2$, MXeni.

### 3.2 Materiali Ceramici
Composti inorganici non metallici (ossidi $\text{Al}_2\text{O}_3, \text{ZrO}_2$, carburi $\text{SiC}$, nitruri $\text{Si}_3\text{N}_4$) caratterizzati da legami ionico-covalenti molto forti: elevatissima durezza, refrattarietà, inerzia chimica, ma **fragilità** intrinseca (bassa tenacità a frattura $K_{Ic}$ per assenza di scorrimento delle dislocazioni).

### 3.3 Semiconduttori e Teoria delle Bande
Nei solidi cristallini gli orbitali atomici formano **bande energetiche**: Banda di Valenza (BV) e Banda di Conduzione (BC) separate dal **Band Gap ($E_g$)**:
- Metalli: $E_g = 0$ (bande sovrapposte).
- **Semiconduttori**: $E_g \approx 0.5\text{--}3.5\text{ eV}$ (es. Si: $1.12\text{ eV}$; GaAs: $1.42\text{ eV}$; GaN: $3.4\text{ eV}$).
- Isolanti: $E_g > 4\text{ eV}$.

```mermaid
flowchart LR
    SI["Silicio Intrinseco (Gruppo 14)"] --> N["Drogaggio tipo-n (+ P, As: Gruppo 15)\nElettroni maggioritari"]
    SI --> P["Drogaggio tipo-p (+ B, Ga: Gruppo 13)\nLacune maggioritarie"]
    N --> PN["Giunzione p-n\nDiodi, LED, Celle Fotovoltaiche, MOSFET"]
    P --> PN
```

---

## 4. Esempio Numerico Svolto

**Problema**: Nella sintesi del Nylon-6,6 da acido adipico ed esametilendiammina in rapporto stechiometrico esatto ($r = 1$), calcolare la conversione $p$ necessaria per ottenere un grado medio di polimerizzazione $\overline{X}_n = 200$. Cosa accade a $\overline{X}_n$ (per $p = 0.995$) se è presente un eccesso del $2\%$ di un monomero ($r = 0.980$)?

**Svolgimento:**
1. Con $r = 1$, dall'equazione di Carothers $\overline{X}_n = \frac{1}{1-p}$:
$$200 = \frac{1}{1 - p} \implies 1 - p = 0.005 \implies p = 0.995 \quad (99.5\%)$$
2. Con sbilanciamento stechiometrico $r = 0.980$ e la stessa conversione $p = 0.995$:
$$\overline{X}_n = \frac{1 + 0.980}{1 + 0.980 - 2(0.980)(0.995)} = \frac{1.980}{1.980 - 1.9502} = \frac{1.980}{0.0298} \approx 66.4$$
Un errore stechiometrico di appena il $2\%$ fa crollare il peso molecolare di un fattore $3$!
