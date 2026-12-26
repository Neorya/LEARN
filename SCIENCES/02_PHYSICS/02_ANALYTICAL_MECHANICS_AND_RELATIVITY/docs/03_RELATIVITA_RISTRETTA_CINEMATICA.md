# Capitolo 03 — Relatività Ristretta: Postulati e Cinematica

> **Corso**: 02 — Meccanica Analitica e Relatività Ristretta  
> **Obiettivi**: Comprendere il conflitto tra meccanica galileiana ed elettromagnetismo di Maxwell, derivare le Trasformazioni di Lorentz dai postulati di Einstein e padroneggiare dilatazione dei tempi, contrazione delle lunghezze, composizione delle velocità, effetto Doppler relativistico e paradosso dei gemelli.

---

## 1. Crisi della Fisica Classica e Postulati di Einstein (1905)

Le Equazioni di Maxwell prevedono una velocità della luce nel vuoto $c = 1/\sqrt{\varepsilon_0\mu_0}$ indipendente dal moto della sorgente. Ciò entrava in conflitto diretto con le trasformazioni di Galileo ($x' = x - vt, \; t' = t$, che implicano $c' = c - v$). L'**esperimento di Michelson-Morley (1887)** dimostrò l'inesistenza del "vento d'etere", provando che $c$ è isotropa in tutti i riferimenti inerziali.

Einstein risolse la crisi fondando la **Relatività Ristretta** su due soli postulati:
1. **Principio di Relatività**: Le leggi della fisica (meccanica ed elettromagnetismo) hanno la stessa forma in tutti i sistemi di riferimento inerziali.
2. **Invarianza della velocità della luce**: La velocità della luce nel vuoto $c$ ha lo stesso valore in tutti i sistemi di riferimento inerziali, indipendentemente dal moto della sorgente o dell'osservatore.

---

## 2. Trasformazioni di Lorentz

Consideriamo due sistemi inerziali $S$ e $S'$ in configurazione standard ($S'$ si muove lungo $+x$ con velocità $v$ rispetto a $S$, e le origini coincidono a $t = t' = 0$). Definiamo i parametri adimensionali:
$$\beta \equiv \frac{v}{c} \in (-1, 1), \qquad \gamma \equiv \frac{1}{\sqrt{1 - \beta^2}} = \frac{1}{\sqrt{1 - v^2/c^2}} \ge 1$$

Imponendo linearità (omogeneità dello spaziotempo) e l'invarianza del fronte d'onda luminoso $c^2 t^2 - x^2 - y^2 - z^2 = c^2 t'^2 - x'^2 - y'^2 - z'^2$, si derivano le **Trasformazioni di Lorentz** (boost lungo $x$):
$$\begin{cases}
ct' = \gamma(ct - \beta x) \\
x' = \gamma(x - \beta ct) \\
y' = y \\
z' = z
\end{cases}
\qquad \Longleftrightarrow \qquad
\begin{cases}
ct = \gamma(ct' + \beta x') \\
x = \gamma(x' + \beta ct') \\
y = y' \\
z = z'
\end{cases}$$
Nel limite classico ($v \ll c$, ossia $\beta \to 0, \gamma \to 1$), si recuperano le trasformazioni di Galileo $x' = x - vt, \; t' = t$.

---

## 3. Conseguenze Cinematiche Fondamentali

### 3.1 Relatività della Simultaneità
Due eventi simultanei in $S$ ($\Delta t = 0$) ma separati spazialmente da $\Delta x \neq 0$ **non sono simultanei** in $S'$:
$$\Delta t' = -\gamma \frac{v \Delta x}{c^2}$$
La simultaneità è un concetto relativo al sistema di riferimento!

### 3.2 Dilatazione dei Tempi e Tempo Proprio
Sia un orologio in quiete in $S'$ ($\Delta x' = 0$) che scandisce un intervallo di **tempo proprio** $\Delta \tau = \Delta t'$ (misurato nello stesso punto spaziale in cui accadono i due eventi). In $S$, l'intervallo temporale misurato è:
$$\Delta t = \gamma \Delta \tau > \Delta \tau$$
*"Gli orologi in movimento battono più lentamente."* Verifica sperimentale celebre: i **muoni atmosferici** (vita media propria $\tau_0 \approx 2.2\,\mu\text{s}$, $v \approx 0.995c \implies \gamma \approx 10$) riescono a raggiungere il livello del mare perché nel riferimento terrestre vivono $\sim 22\,\mu\text{s}$ (mentre nel loro riferimento l'atmosfera è contratta di un fattore $\gamma$).

### 3.3 Contrazione delle Lunghezze
Una sbarra a riposo in $S'$ lungo $x'$ ha **lunghezza propria** $L_0 = \Delta x'$. Per misurarne la lunghezza $L$ in $S$, occorre rilevare le posizioni dei due estremi **simultaneamente** in $S$ ($\Delta t = 0$). Da $\Delta x' = \gamma(\Delta x - v\Delta t) = \gamma \Delta x$:
$$L = \frac{L_0}{\gamma} = L_0\sqrt{1 - \frac{v^2}{c^2}} < L_0$$
La contrazione avviene **esclusivamente** lungo la direzione del moto relativo; le dimensioni trasversali ($y, z$) restano invariate.

### 3.4 Composizione Relativistica delle Velocità
Differenziando le trasformazioni di Lorentz ($u_x = dx/dt$, $u'_x = dx'/dt'$):
$$u_x = \frac{u'_x + v}{1 + \frac{u'_x v}{c^2}}, \qquad u_y = \frac{u'_y}{\gamma\left(1 + \frac{u'_x v}{c^2}\right)}, \qquad u_z = \frac{u'_z}{\gamma\left(1 + \frac{u'_x v}{c^2}\right)}$$
Verifica: se $u'_x = c$, allora $u_x = \frac{c + v}{1 + v/c} = c$ per ogni $v < c$. Nessuna composizione di velocità subluminali può mai superare $c$.

### 3.5 Effetto Doppler Relativistico
Per un'onda elettromagnetica (che non ha mezzo di propagazione), la frequenza osservata $f_{\text{oss}}$ dipende solo dalla velocità relativa $v$ tra sorgente e osservatore:
- **Longitudinale** (avvicinamento $\beta > 0$ o allontanamento $\beta < 0$):
  $$f_{\text{oss}} = f_{\text{sorg}} \sqrt{\frac{1 + \beta}{1 - \beta}} \quad (\text{avvicinamento}), \qquad f_{\text{oss}} = f_{\text{sorg}} \sqrt{\frac{1 - \beta}{1 + \beta}} \quad (\text{allontanamento})$$
- **Trasversale** (moto perpendicolare alla linea di vista, effetto puramente relativistico dovuto alla dilatazione dei tempi):
  $$f_{\text{oss}} = \frac{f_{\text{sorg}}}{\gamma} = f_{\text{sorg}}\sqrt{1 - \beta^2}$$

---

## 4. Il Paradosso dei Gemelli (e la sua Risoluzione)

Il gemello $A$ resta sulla Terra (riferimento inerziale). Il gemello $B$ parte su un'astronave a velocità $v = 0.8c$ ($\gamma = 5/3$) verso una stella distante $D = 4\,\text{anni-luce}$ e poi torna indietro alla stessa velocità.
- **Perché non è un paradosso?** La situazione **non è simmetrica**: $A$ rimane sempre in un unico sistema inerziale, mentre $B$ deve **accelerare/invertire la rotta** cambiando sistema di riferimento inerziale al punto di svolta.
- **Calcolo delle età**:
  - Tempo misurato da $A$: $\Delta t_A = 2 \cdot \frac{D}{v} = 2 \cdot \frac{4}{0.8} = 10\,\text{anni}$.
  - Tempo proprio trascorso per $B$: $\Delta \tau_B = \frac{\Delta t_A}{\gamma} = \frac{10}{5/3} = 6\,\text{anni}$.
  Al ritorno, $B$ è **4 anni più giovane** di $A$. Geometricamente, nello spaziotempo di Minkowski una linea d'universo inerziale (retta) **massimizza** il tempo proprio tra due eventi.
