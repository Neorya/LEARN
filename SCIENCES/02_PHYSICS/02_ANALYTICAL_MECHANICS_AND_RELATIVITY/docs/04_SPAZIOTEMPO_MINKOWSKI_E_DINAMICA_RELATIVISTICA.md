# Capitolo 04 — Spaziotempo di Minkowski e Dinamica Relativistica

> **Corso**: 02 — Meccanica Analitica e Relatività Ristretta  
> **Obiettivi**: Padroneggiare la geometria dello spaziotempo di Minkowski, la struttura causale del cono di luce, il formalismo covariante dei quadrivettori, la dinamica relativistica $E^2 = (pc)^2 + (mc^2)^2$ e il tensore elettromagnetico $F^{\mu\nu}$.

---

## 1. Spaziotempo di Minkowski, Metrica e Cono di Luce

Nel 1908 Hermann Minkowski unificò spazio e tempo in una varietà quadridimensionale pseudo-euclidea $\mathbb{M}^4$, i cui punti (eventi) hanno coordinate controvarianti:
$$x^\mu = (x^0, x^1, x^2, x^3) = (ct, x, y, z)$$

Adottiamo la **metrica di Minkowski** con segnatura $(+,-,-,-)$ (convenzione standard in fisica delle particelle):
$$\eta_{\mu\nu} = \text{diag}(+1, -1, -1, -1)$$

L'**intervallo spaziotemporale invariante** tra due eventi separati da $\Delta x^\mu = (c\Delta t, \Delta\mathbf{r})$ è:
$$\Delta s^2 \equiv \eta_{\mu\nu}\Delta x^\mu \Delta x^\nu = c^2\Delta t^2 - \Delta x^2 - \Delta y^2 - \Delta z^2$$
$\Delta s^2$ ha lo **stesso valore in tutti i sistemi di riferimento inerziali** (è uno scalare di Lorentz) e classifica la struttura causale dello spaziotempo:

| Segno di $\Delta s^2$ | Classificazione | Significato Fisico e Causalità |
| :---: | :--- | :--- |
| $\Delta s^2 > 0$ | **Tipo Tempo** (*timelike*) | Connessione causale possibile ($v < c$). Esiste un riferimento in cui gli eventi avvengono nello stesso luogo; il tempo proprio è $\Delta\tau = \Delta s / c$. L'ordine temporale è assoluto. |
| $\Delta s^2 = 0$ | **Tipo Luce** (*null*) | Eventi connessi da un raggio luminoso ($v = c$). Definisce la superficie del **Cono di Luce**. |
| $\Delta s^2 < 0$ | **Tipo Spazio** (*spacelike*) | Nessuna connessione causale possibile (servirebbe $v > c$). Esiste un riferimento in cui sono simultanei; la loro distanza propria è $L = \sqrt{-\Delta s^2}$. L'ordine temporale può invertirsi. |

```mermaid
flowchart TD
    FUT["Cono di Luce Futuro (Δs² > 0, Δt > 0)<br/>Eventi influenzabili dall'Origine"]
    ALT["Altrove / Tipo Spazio (Δs² < 0)<br/>Causalmente disconnesso dall'Origine"]
    ORIG["Evento Origine O (0, 0)"]
    PAS["Cono di Luce Passato (Δs² > 0, Δt < 0)<br/>Eventi che possono aver influenzato O"]

    PAS --> ORIG --> FUT
    ORIG -. "Nessun segnale (v > c)" .- ALT
```

---

## 2. Quadrivettori e Algebra Covariante

Un **quadrivettore** $A^\mu = (A^0, \mathbf{A})$ è un oggetto che si trasforma sotto boost di Lorentz come $x^\mu$: $A'^\mu = \Lambda^\mu_{\;\nu} A^\nu$.
Abbassando l'indice con la metrica si ottiene il quadrivettore covariante $A_\mu = \eta_{\mu\nu}A^\nu = (A^0, -\mathbf{A})$. Il prodotto scalare di Minkowski:
$$A \cdot B \equiv A_\mu B^\mu = \eta_{\mu\nu} A^\mu B^\nu = A^0 B^0 - \mathbf{A}\cdot\mathbf{B}$$
è un **invariante di Lorentz**.

### 2.1 Quadrivelocità e Quadrimpulso
Poiché $dt$ non è invariante, deriviamo $x^\mu$ rispetto al **tempo proprio** $d\tau = dt/\gamma$:
- **Quadrivelocità**:
  $$u^\mu = \frac{dx^\mu}{d\tau} = \gamma(c, \mathbf{v}), \qquad u_\mu u^\mu = \gamma^2(c^2 - v^2) = c^2 \quad (\text{costante!})$$
- **Quadrimpulso** (per una particella di massa invariante $m$):
  $$p^\mu = m u^\mu = (\gamma m c, \gamma m \mathbf{v}) = \left(\frac{E}{c}, \mathbf{p}\right)$$
  dove:
  $$E = \gamma m c^2 = \frac{mc^2}{\sqrt{1 - v^2/c^2}}, \qquad \mathbf{p} = \gamma m \mathbf{v} = \frac{m\mathbf{v}}{\sqrt{1 - v^2/c^2}}$$

---

## 3. Dinamica Relativistica ed Equazione $E^2 = (pc)^2 + (mc^2)^2$

Calcolando la norma invariante del quadrimpulso $p_\mu p^\mu = m^2 u_\mu u^\mu = m^2 c^2$:
$$\left(\frac{E}{c}\right)^2 - |\mathbf{p}|^2 = m^2 c^2 \implies \boxed{E^2 = (pc)^2 + (mc^2)^2}$$

Questa relazione di dispersione relativistica è una delle equazioni più importanti della fisica:
1. **Particella a riposo ($p = 0$)**: $E_0 = mc^2$ (equivalenza massa-energia di Einstein).
2. **Energia cinetica relativistica**:
   $$K = E - mc^2 = (\gamma - 1)mc^2 \xrightarrow{v \ll c} \frac{1}{2}mv^2 + \frac{3}{8}m\frac{v^4}{c^2} + \dots$$
3. **Particelle a massa nulla ($m = 0$, es. fotoni)**: $E = pc$, e la velocità è necessariamente $v = \frac{pc^2}{E} = c$.
4. **Relazione utile tra velocità, impulso ed energia**: $\boldsymbol{\beta} = \frac{\mathbf{v}}{c} = \frac{\mathbf{p}c}{E}$.

### 3.1 Conservazione del Quadrimpulso negli Urti e Decadimenti
In ogni processo isolato (urti elastici/anelastici, decadimenti, produzione di coppie) si conserva il **quadrimpulso totale**:
$$P^\mu_{\text{tot, in}} = P^\mu_{\text{tot, out}} \implies \begin{cases} \sum E_{\text{in}} = \sum E_{\text{out}} \\ \sum \mathbf{p}_{\text{in}} = \sum \mathbf{p}_{\text{out}} \end{cases}$$
La **massa invariante** (o energia nel centro di massa $\sqrt{s}$) di un sistema di particelle è $M_{\text{inv}}c^2 = \sqrt{(\sum E_i)^2 - (\sum \mathbf{p}_i c)^2}$: è la quantità chiave negli acceleratori di particelle (es. LHC) per calcolare le **energie di soglia**.

> **Esempio Svolto 4.1 (Soglia di Produzione di una Coppia Protone-Antiprotone)**  
> Un protone (massa $m$) urta un protone bersaglio fermo per produrre $p + p \to p + p + p + \bar{p}$. Trovare l'energia cinetica minima $K_{\text{th}}$ del protone incidente.  
> **Soluzione**:  
> L'invariante $P_\mu P^\mu c^2 = (\sum E)^2 - (\sum pc)^2$ si conserva tra stato iniziale (in Lab) e finale (valutato nel CM alla soglia, dove tutte e 4 le particelle sono ferme: $E_{\text{CM}} = 4mc^2, \mathbf{P}_{\text{CM}} = \mathbf{0}$):
> - Iniziale (Lab): $P_{\text{in}}^\mu = (E/c + mc, \mathbf{p}) \implies (P_{\text{in}})^2 c^2 = (E + mc^2)^2 - (pc)^2 = E^2 - (pc)^2 + 2Emc^2 + m^2c^4 = 2m^2c^4 + 2Emc^2$.
> - Finale (CM alla soglia): $(P_{\text{out}})^2 c^2 = (4mc^2)^2 = 16m^2c^4$.
> Uguagliando: $2m^2c^4 + 2Emc^2 = 16m^2c^4 \implies E = 7mc^2 \implies K_{\text{th}} = E - mc^2 = 6mc^2 \approx 5.63\,\text{GeV}$!

---

## 4. Formulazione Covariante dell'Elettromagnetismo

Le Equazioni di Maxwell sono *già* intrinsecamente relativistiche! Introducendo il quadripotenziale $A^\mu = (\phi/c, \mathbf{A})$ e la quadricorrente $J^\mu = (c\rho, \mathbf{J})$, si costruisce il **Tensore Elettromagnetico antisimmetrico** $F^{\mu\nu} = \partial^\mu A^\nu - \partial^\nu A^\mu$:
$$F^{\mu\nu} = \begin{pmatrix} 0 & -E_x/c & -E_y/c & -E_z/c \\ E_x/c & 0 & -B_z & B_y \\ E_y/c & B_z & 0 & -B_x \\ E_z/c & -B_y & B_x & 0 \end{pmatrix}$$
Le 4 Equazioni di Maxwell si compattano in **due sole equazioni tensoriali** manifestamente covarianti:
$$\partial_\mu F^{\mu\nu} = \mu_0 J^\nu \quad (\text{Gauss + Ampère-Maxwell}), \qquad \partial_\lambda F_{\mu\nu} + \partial_\mu F_{\nu\lambda} + \partial_\nu F_{\lambda\mu} = 0 \quad (\text{Gauss B + Faraday})$$
e la **Forza di Lorentz** diventa semplicemente $\frac{dp^\mu}{d\tau} = q F^{\mu\nu} u_\nu$. I due invarianti di Lorentz del campo EM sono $E^2 - c^2 B^2$ e $\mathbf{E}\cdot\mathbf{B}$: ciò dimostra che $\mathbf{E}$ e $\mathbf{B}$ sono facce diverse dello stesso campo tensoriale!
