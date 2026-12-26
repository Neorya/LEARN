# Capitolo 4 — Stechiometria, Redox, Soluzioni, Equilibrio Chimico, Acidi-Basi e $K_{ps}$

## 1. Stechiometria e Bilanciamento Redox

### 1.1 Mole, Reagente Limitante e Resa
La quantità di sostanza $n$ lega massa, numero di particelle e volume molare:
$$n = \frac{m}{M} = \frac{N}{N_A} = C_M \cdot V$$
Per trovare il **reagente limitante**, si divide il numero di moli iniziali di ciascun reagente per il proprio coefficiente stechiometrico: il valore minore identifica il reagente limitante, che determina la **resa teorica** di prodotto. La resa percentuale è $\eta\% = \frac{\text{resa effettiva}}{\text{resa teorica}} \times 100$.

### 1.2 Bilanciamento Redox (Metodo delle Semireazioni)
1. Assegna i numeri di ossidazione (n.o.) e separa la **semireazione di ossidazione** (perdita di $e^-$, n.o. $\uparrow$) da quella di **riduzione** (acquisto di $e^-$, n.o. $\downarrow$).
2. Bilancia gli atomi diversi da $\text{O}$ e $\text{H}$.
3. Bilancia $\text{O}$ aggiungendo $\text{H}_2\text{O}$, poi $\text{H}$ aggiungendo $\text{H}^+$.
4. Bilancia le cariche aggiungendo elettroni ($e^-$).
5. Moltiplica le semireazioni affinché $e^-$ ceduti $=$ $e^-$ acquistati e sommale.
6. *Se in ambiente basico*: aggiungi ad entrambi i membri tanti $\text{OH}^-$ quanti sono gli $\text{H}^+$, trasformando $\text{H}^+ + \text{OH}^- \to \text{H}_2\text{O}$ e semplificando l'acqua.

---

## 2. Soluzioni e Proprietà Colligative

- **Molarità**: $M = \frac{n_{\text{soluto}}}{V_{\text{soluzione (L)}}}$ (dipende da $T$).
- **Molalità**: $m = \frac{n_{\text{soluto}}}{m_{\text{solvente (kg)}}}$ (indipendente da $T$).
- **Diluizione**: $M_1 V_1 = M_2 V_2$.

Le **proprietà colligative** dipendono solo dal numero di particelle di soluto (fattore di van 't Hoff $i$ per elettroliti):
- **Legge di Raoult** (abbassamento tensione di vapore): $P_{\text{sol}} = x_{\text{solvente}} P^\circ_{\text{solvente}}$.
- **Innalzamento ebullioscopico**: $\Delta T_{\text{eb}} = i \cdot K_{\text{eb}} \cdot m$.
- **Abbassamento crioscopico**: $\Delta T_{\text{cr}} = i \cdot K_{\text{cr}} \cdot m$.
- **Pressione osmotica**: $\Pi = i \cdot M \cdot R \cdot T$.

---

## 3. Equilibrio Chimico e Principio di Le Châtelier

Per una reazione reversibile $a\text{A} + b\text{B} \rightleftharpoons c\text{C} + d\text{D}$, all'equilibrio il quoziente di reazione $Q$ eguaglia la costante di equilibrio $K$ (funzione solo della temperatura $T$):
$$K_c = \frac{[\text{C}]^c[\text{D}]^d}{[\text{A}]^a[\text{B}]^b}, \qquad K_p = \frac{P_C^c P_D^d}{P_A^a P_B^b} = K_c(RT)^{\Delta n_{\text{gas}}}, \quad \Delta n_{\text{gas}} = (c+d)-(a+b)$$
*(Solidi puri e liquidi puri hanno attività unitaria e non compaiono in $K$).*

**Direzione spontanea:**
- $Q < K \implies$ procede verso destra (prodotti).
- $Q = K \implies$ equilibrio dinamico.
- $Q > K \implies$ procede verso sinistra (reagenti).

**Principio di Le Châtelier:** un sistema all'equilibrio sottoposto a una perturbazione reagisce opponendosi ad essa:
- Aumento di $P$ (diminuzione di $V$): sposta verso il lato con **meno moli di gas**.
- Aumento di $T$: favorisce la reazione **endotermica** ($\Delta H > 0$, quindi $K$ aumenta per reazioni endotermiche e diminuisce per reazioni esotermiche).
- Catalizzatore: abbassa $E_a$ di entrambe le direzioni, accelera il raggiungimento dell'equilibrio ma **non modifica $K$**.

---

## 4. Equilibri Acido-Base, pH, Tamponi e Titolazioni

### 4.1 Definizioni e Autoprotolisi dell'Acqua
- **Brønsted-Lowry**: acido = donatore di $\text{H}^+$; base = accettore di $\text{H}^+$ (coppie coniugate $\text{HA}/\text{A}^-$).
- **Lewis**: acido = accettore di coppia elettronica (es. $\text{BF}_3$, $\text{AlCl}_3$, $\text{Fe}^{3+}$); base = donatore di coppia elettronica (es. $\text{NH}_3$, $\text{OH}^-$).
- A $25^\circ\text{C}$: $K_w = [\text{H}_3\text{O}^+][\text{OH}^-] = 1{,}0 \times 10^{-14}$, $\text{pH} + \text{pOH} = 14{,}00$, e per ogni coppia coniugata $K_a \cdot K_b = K_w$.

### 4.2 Formule Operative per il Calcolo del pH

```mermaid
flowchart TD
    START["Identifica la specie in soluzione"]
    START --> STRONG["Acido forte (HCl, HNO3, HClO4) o Base forte (NaOH, Ba(OH)2)\nDissociazione 100%: [H3O+] = Ca o [OH-] = Cb"]
    START --> WEAK["Acido debole HA (Ka) o Base debole B (Kb)\nTabella ICE: x^2 / (C - x) = K\nSe C/K > 100: [H3O+] ≈ sqrt(Ka * Ca)"]
    START --> SALT["Sale (Idrolisi)\nCatione di base debole -> acido\nAnione di acido debole -> basico"]
    START --> BUF["Tampone (HA + A- insieme)\nHenderson-Hasselbalch:\npH = pKa + log([A-]/[HA])"]
```

### 4.3 Soluzioni Tampone ed Equazione di Henderson-Hasselbalch
Un tampone è una miscela di un acido debole $\text{HA}$ e della sua base coniugata $\text{A}^-$ in concentrazioni comparabili ($0{,}1 \le \frac{[\text{A}^-]}{[\text{HA}]} \le 10$):
$$\text{pH} = \text{p}K_a + \log_{10}\!\left(\frac{[\text{A}^-]}{[\text{HA}]}\right)$$
Il potere tamponante è massimo quando $[\text{A}^-] = [\text{HA}]$, cioè $\text{pH} = \text{p}K_a$.

### 4.4 Titolazione Acido Debole ($\text{HA}$) con Base Forte ($\text{NaOH}$)
1. **Punto iniziale ($V_b = 0$)**: pH di acido debole $\approx -\log\sqrt{K_a C_a}$.
2. **Regione tampone ($0 < V_b < V_{\text{eq}}$)**: $\text{pH} = \text{p}K_a + \log\frac{n_b}{n_a - n_b}$. A metà equivalenza ($V_b = \tfrac{1}{2}V_{\text{eq}}$), $\text{pH} = \text{p}K_a$.
3. **Punto di equivalenza ($n_b = n_a$)**: in soluzione c'è solo la base coniugata $\text{A}^-$ (concentrazione diluita $C_{\text{eq}} = \frac{n_a}{V_a + V_{\text{eq}}}$) $\implies$ idrolisi basica, $\text{pH} > 7$!
4. **Dopo l'equivalenza ($V_b > V_{\text{eq}}$)**: pH dominato dall'eccesso di $\text{OH}^-$ libero.

---

## 5. Equilibri di Solubilità ($K_{ps}$)

Per un sale poco solubile $\text{A}_x\text{B}_y(s) \rightleftharpoons x\text{A}^{y+}(aq) + y\text{B}^{x-}(aq)$ con solubilità molare $s$:
$$K_{ps} = [\text{A}^{y+}]^x [\text{B}^{x-}]^y = (xs)^x (ys)^y = x^x y^y s^{x+y}$$
- **Precipitazione**: avviene se il prodotto ionico $Q_{ps} > K_{ps}$.
- **Effetto dello ione comune**: l'aggiunta di uno ione già presente nell'equilibrio sposta la reazione a sinistra e **riduce** drasticamente la solubilità $s$.
- **Effetto del pH**: sali con anioni basici (es. $\text{CaCO}_3$, $\text{Mg(OH)}_2$, $\text{Ag}_3\text{PO}_4$) diventano molto più solubili in ambiente acido.

### Esempio Numerico Svolto (Tampone dopo aggiunta di acido forte)
**Problema:** Un tampone contiene $0{,}20\ \text{mol}$ di $\text{CH}_3\text{COOH}$ ($pK_a = 4{,}76$) e $0{,}20\ \text{mol}$ di $\text{CH}_3\text{COONa}$ in $1{,}0\ \text{L}$. Calcola il pH dopo l'aggiunta di $0{,}04\ \text{mol}$ di $\text{HCl}$.
**Soluzione:**
L'acido forte reagisce quantitativamente con la base coniugata: $\text{CH}_3\text{COO}^- + \text{H}_3\text{O}^+ \to \text{CH}_3\text{COOH} + \text{H}_2\text{O}$.
Nuove moli: $n(\text{A}^-) = 0{,}20 - 0{,}04 = 0{,}16\ \text{mol}$; $n(\text{HA}) = 0{,}20 + 0{,}04 = 0{,}24\ \text{mol}$.
$$\text{pH} = 4{,}76 + \log_{10}\!\left(\frac{0{,}16}{0{,}24}\right) = 4{,}76 - 0{,}18 = 4{,}58$$
Il pH varia solo di $0{,}18$ unità (in acqua pura sarebbe crollato a $1{,}40$!).
