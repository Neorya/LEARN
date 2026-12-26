# Capitolo 1 — Simmetria Molecolare e Teoria dei Gruppi

## 1. Elementi e Operazioni di Simmetria

Un'**operazione di simmetria** è una trasformazione geometrica che lascia una molecola indistinguibile dalla sua configurazione iniziale; l'**elemento di simmetria** è l'entità geometrica (punto, asse o piano) rispetto a cui l'operazione è eseguita.

| Operazione | Simbolo | Elemento | Descrizione |
| :--- | :---: | :--- | :--- |
| **Identità** | $E$ | Tutta la molecola | Lascia invariata la molecola (presente in ogni gruppo) |
| **Rotazione propria** | $C_n$ | Asse di rotazione | Rotazione di $360^\circ / n$; l'asse con $n$ massimo è l'**asse principale** |
| **Riflessione** | $\sigma$ | Piano speculare | $\sigma_h$ ($\perp$ a $C_n$ princ.); $\sigma_v$ (contiene $C_n$); $\sigma_d$ (biseca due assi $C_2 \perp C_n$) |
| **Inversione** | $i$ | Centro di inversione | Trasforma ogni punto $(x,y,z) \to (-x,-y,-z)$ |
| **Rotazione impropria** | $S_n$ | Asse improprio | Rotazione $C_n$ seguita da riflessione $\sigma_h$ perpendicolare ($S_1 = \sigma$, $S_2 = i$) |

---

## 2. Assegnazione del Gruppo Puntuale (Flowchart Sistematico)

```mermaid
flowchart TD
    S0["La molecola è lineare?"] -- Sì --> L1["Ha centro di inversione i?"]
    L1 -- Sì --> DINF["D∞h (es. CO2, H2, C2H2)"]
    L1 -- No --> CINF["C∞v (es. HCl, CO, HCN)"]

    S0 -- No --> S1["Alta simmetria (più assi Cn con n≥3)?"]
    S1 -- Sì --> HIGH["Td (CH4), Oh (SF6), Ih (C60)"]
    S1 -- No --> S2["Ha almeno un asse Cn (n≥2)?"]

    S2 -- No --> LOW["Ha σ → Cs | Ha i → Ci | Nessuno → C1"]
    S2 -- Sì --> S3["Ha n assi C2 ⊥ all'asse principale Cn?"]

    S3 -- Sì --> D1["Ha σh → Dnh (BF3: D3h, XeF4: D4h)\nHa n σd → Dnd (etano sfalsato: D3d)\nNessuno → Dn"]
    S3 -- No --> C1["Ha σh → Cnh\nHa n σv → Cnv (H2O: C2v, NH3: C3v)\nHa S2n → S2n | Nessuno → Cn"]
```

### Conseguenze Immediate della Simmetria
- **Polarità molecolare**: una molecola può avere momento di dipolo permanente ($\mu \ne 0$) **solo** se appartiene ai gruppi $C_1$, $C_s$, $C_n$ o $C_{nv}$ (nessun centro $i$, nessun $C_2 \perp C_n$, nessun $\sigma_h$).
- **Chiralità**: una molecola è **chirale** (otticamente attiva) se e solo se **non possiede alcun asse di rotazione impropria $S_n$** (inclusi $\sigma = S_1$ e $i = S_2$). Gruppi chirali: $C_1, C_n, D_n$ (es. $[\text{Co(en)}_3]^{3+}$ appartiene a $D_3$ ed è chirale!).

---

## 3. Tavole dei Caratteri e Formula di Riduzione

Ogni gruppo puntuale possiede una **tavola dei caratteri** che elenca le **rappresentazioni irriducibili** ($\Gamma_i$) e i loro caratteri $\chi(R)$ (tracce delle matrici di trasformazione) per ogni classe di operazioni.
- **Notazione di Mulliken**:
  - $A, B$: dimensione $1$ ($A$ simmetrica, $B$ antisimmetrica rispetto a $C_n$ principale).
  - $E$: dimensione $2$ (doppiamente degenere); $T$: dimensione $3$ (triplamente degenere).
  - Pedici $g$ (*gerade*, simmetrica) e $u$ (*ungerade*, antisimmetrica) rispetto a $i$; apici $'$ e $''$ rispetto a $\sigma_h$.

### Esempio: Tavola dei Caratteri del Gruppo $C_{2v}$ ($\text{H}_2\text{O}$, $\text{SO}_2$, *cis*-$\text{ML}_2\text{X}_2$, ordine $h = 4$)

| $C_{2v}$ | $E$ | $C_2$ | $\sigma_v(xz)$ | $\sigma_v'(yz)$ | Funzioni Lineari / Rotazioni | Funzioni Quadratiche |
| :--- | :-: | :-: | :-: | :-: | :--- | :--- |
| $A_1$ | $1$ | $1$ | $1$ | $1$ | $z$ | $x^2, y^2, z^2$ |
| $A_2$ | $1$ | $1$ | $-1$ | $-1$ | $R_z$ | $xy$ |
| $B_1$ | $1$ | $-1$ | $1$ | $-1$ | $x, R_y$ | $xz$ |
| $B_2$ | $1$ | $-1$ | $-1$ | $1$ | $y, R_x$ | $yz$ |

### Formula di Riduzione
Una rappresentazione riducibile $\Gamma_{\text{rid}}$ (costruita ad esempio sui legami o sui $3N$ gradi di libertà) si scompone in rappresentazioni irriducibili mediante il **Teorema di Grande Ortogonalità**:
$$n_i = \frac{1}{h} \sum_R g_R \, \chi_{\text{rid}}(R) \, \chi_i(R)$$
dove $h$ è l'ordine del gruppo (numero totale di operazioni) e $g_R$ è il numero di operazioni nella classe $R$.

### Applicazione: Modi Vibrazionali IR e Raman Attivi
- Un modo vibrazionale è **IR-attivo** se la sua rappresentazione irriducibile si trasforma come $x$, $y$ o $z$.
- È **Raman-attivo** se si trasforma come una funzione quadratica ($x^2, y^2, z^2, xy, xz, yz$).
- **Regola di mutua esclusione**: nelle molecole **centrosimmetriche** (con centro $i$), i modi $u$ possono essere IR-attivi e i modi $g$ Raman-attivi, ma **nessun modo può essere attivo in entrambi**!

> **Esempio Numerico Svolto (Stiramenti $\text{O-H}$ in $\text{H}_2\text{O}$, gruppo $C_{2v}$):**
> Usando i 2 legami $\text{O-H}$ come base: $E$ lascia fermi 2 legami ($\chi=2$), $C_2$ li scambia ($\chi=0$), $\sigma_v(xz)$ (piano $\perp$ alla molecola) li scambia ($\chi=0$), $\sigma_v'(yz)$ (piano molecolare) li lascia fermi ($\chi=2$). Quindi $\Gamma_{\text{stretch}} = (2, 0, 0, 2)$.
> Applicando la formula di riduzione ($h=4$):
> - $n(A_1) = \frac{1}{4}[(1)(2)(1) + (1)(0)(1) + (1)(0)(1) + (1)(2)(1)] = \frac{4}{4} = 1$
> - $n(B_2) = \frac{1}{4}[(1)(2)(1) + 0 + 0 + (1)(2)(1)] = 1$ (mentre $n(A_2)=n(B_1)=0$).
> Risultato: $\Gamma_{\text{stretch}} = A_1 + B_2$. Poiché $A_1$ ($z$) e $B_2$ ($y$) compaiono tra le funzioni lineari e quadratiche, entrambi gli stiramenti (simmetrico $A_1$ e antisimmetrico $B_2$) sono **sia IR-attivi che Raman-attivi**.
