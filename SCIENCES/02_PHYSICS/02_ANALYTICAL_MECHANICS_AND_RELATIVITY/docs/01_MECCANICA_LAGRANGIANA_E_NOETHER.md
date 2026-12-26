# Capitolo 01 — Meccanica Lagrangiana e Teorema di Noether

> **Corso**: 02 — Meccanica Analitica e Relatività Ristretta  
> **Obiettivi**: Eliminare le incognite reazioni vincolari tramite coordinate generalizzate, derivare le equazioni di Eulero-Lagrange dal Principio di Minima Azione di Hamilton e dimostrare il legame profondo tra simmetrie e conservazione (Teorema di Noether).

---

## 1. Vincoli e Coordinate Generalizzate

Un sistema di $N$ particelle libere in 3D ha $3N$ gradi di libertà. La presenza di **vincoli** (guide, fili inestensibili, superfici) riduce lo spazio accessibile:
- **Vincoli olonomi**: esprimibili come equazioni algebriche fra le coordinate e il tempo: $f_\alpha(\mathbf{r}_1, \dots, \mathbf{r}_N, t) = 0$ ($\alpha = 1, \dots, k$). Se non dipendono esplicitamente da $t$ sono detti **scleronomi**, altrimenti **reonomi**.
- **Vincoli anolonomi**: espressi da disuguaglianze (es. particella su una sfera che può staccarsi) o da relazioni differenziali non integrabili sulle velocità (es. rotolamento puro di una sfera su un piano).

In presenza di $k$ vincoli olonomi indipendenti, il sistema possiede $n = 3N - k$ **gradi di libertà** descritti da **coordinate generalizzate** indipendenti $q = (q_1, \dots, q_n)$ nello **spazio delle configurazioni** $\mathcal{Q}$, tali che $\mathbf{r}_i = \mathbf{r}_i(q_1, \dots, q_n, t)$.

### 1.1 Principio dei Lavori Virtuali e di D'Alembert
Per vincoli ideali (lisci), le reazioni vincolari $\mathbf{R}_i$ non compiono lavoro lungo spostamenti virtuali $\delta \mathbf{r}_i$ compatibili con i vincoli a tempo congelato: $\sum_i \mathbf{R}_i \cdot \delta\mathbf{r}_i = 0$.
Il **Principio di D'Alembert** generalizza questa idea alla dinamica:
$$\sum_{i=1}^N (\mathbf{F}_i^{\text{attive}} - \dot{\mathbf{p}}_i) \cdot \delta \mathbf{r}_i = 0$$

---

## 2. Principio di Minima Azione di Hamilton ed Equazioni di Eulero-Lagrange

Definiamo la **Lagrangiana** di un sistema meccanico (con forze conservative $U(q)$ o potenziali generalizzati dipendenti dalla velocità, come nel campo EM):
$$L(q, \dot{q}, t) = T(q, \dot{q}, t) - U(q, \dot{q}, t)$$
e il **funzionale Azione** lungo una traiettoria $q(t)$ tra due configurazioni fissate $q(t_1) = q_1$ e $q(t_2) = q_2$:
$$S[q] = \int_{t_1}^{t_2} L(q(t), \dot{q}(t), t)\,dt$$

### 2.1 Derivazione delle Equazioni di Eulero-Lagrange
**Principio di Hamilton (dell'Azione Stazionaria)**: il moto effettivo del sistema rende stazionaria l'azione ($\delta S = 0$) rispetto a ogni variazione infinitesima $\delta q_j(t)$ che si annulla agli estremi ($\delta q_j(t_1) = \delta q_j(t_2) = 0$).

Calcoliamo la variazione prima:
$$\delta S = \int_{t_1}^{t_2} \sum_{j=1}^n \left(\frac{\partial L}{\partial q_j}\delta q_j + \frac{\partial L}{\partial \dot{q}_j}\delta \dot{q}_j\right) dt = 0$$
Usando $\delta \dot{q}_j = \frac{d}{dt}(\delta q_j)$ e integrando per parti il secondo termine:
$$\delta S = \sum_{j=1}^n \underbrace{\left[\frac{\partial L}{\partial \dot{q}_j}\delta q_j\right]_{t_1}^{t_2}}_{=0} + \int_{t_1}^{t_2} \sum_{j=1}^n \left(\frac{\partial L}{\partial q_j} - \frac{d}{dt}\frac{\partial L}{\partial \dot{q}_j}\right)\delta q_j\,dt = 0$$
Per il lemma fondamentale del calcolo delle variazioni (essendo le $\delta q_j$ arbitrarie e indipendenti), otteniamo le **Equazioni di Eulero-Lagrange**:
$$\frac{d}{dt}\left(\frac{\partial L}{\partial \dot{q}_j}\right) - \frac{\partial L}{\partial q_j} = 0 \qquad (j = 1, \dots, n)$$

### 2.2 Vantaggi della Formulazione Lagrangiana
1. **Invarianza di forma (covarianza)**: le equazioni hanno la stessa forma in *qualunque* sistema di coordinate (cartesiane, polari, sferiche, curvilinee).
2. **Scalare invece di vettori**: basta scrivere due scalari ($T$ e $U$) invece di scomporre vettori forza e reazioni vincolari.
3. **Invarianza di Gauge**: aggiungere una derivata temporale totale $L' = L + \frac{dF(q,t)}{dt}$ non cambia le equazioni del moto.
4. **Carica in campo EM**: $L = \frac{1}{2}m\mathbf{v}^2 - q\phi + q\mathbf{v}\cdot\mathbf{A}$ riproduce esattamente la Forza di Lorentz!

> **Esempio Svolto 1.1 (Pendolo su Carrello Mobile)**  
> Un carrello di massa $M$ scorre senza attrito su un binario orizzontale ($x$). Ad esso è appeso un pendolo semplice di massa $m$ e lunghezza $l$ (angolo $\theta$ dalla verticale). Trovare le equazioni del moto.  
> **Soluzione**:  
> Coordinate della massa $m$: $x_m = x + l\sin\theta$, $y_m = -l\cos\theta$.  
> Velocità quadrata: $\dot{x}_m^2 + \dot{y}_m^2 = \dot{x}^2 + l^2\dot{\theta}^2 + 2l\dot{x}\dot{\theta}\cos\theta$.  
> Lagrangiana:
> $$L = \frac{1}{2}(M+m)\dot{x}^2 + \frac{1}{2}ml^2\dot{\theta}^2 + ml\dot{x}\dot{\theta}\cos\theta + mgl\cos\theta$$
> - Coordinate ciclica $x$ ($\partial L/\partial x = 0$): si conserva $p_x = (M+m)\dot{x} + ml\dot{\theta}\cos\theta = \text{cost}$.
> - Equazione per $\theta$: $ml^2\ddot{\theta} + ml\ddot{x}\cos\theta + mgl\sin\theta = 0$.

---

## 3. Momenti Coniugati, Coordinate Cicliche e Teorema di Noether

Definiamo il **momento generalizzato (coniugato)** a $q_j$:
$$p_j \equiv \frac{\partial L}{\partial \dot{q}_j}$$
Se una coordinata $q_k$ non compare esplicitamente in $L$ ($\frac{\partial L}{\partial q_k} = 0$), essa si dice **ciclica** (o ignorabile) e il corrispondente momento $p_k$ è una **costante del moto** ($\dot{p}_k = 0$).

### 3.1 Teorema di Noether (1918)
> **Enunciato**: A ogni **simmetria continua differenziabile** dell'azione $S[q]$ corrisponde una **quantità conservata** lungo le traiettorie fisiche del sistema.

**Dimostrazione (simmetria spaziale ad un parametro $\varepsilon$)**:  
Supponiamo che una trasformazione infinitesima $q_j \to q_j + \varepsilon \eta_j(q, t)$ lasci invariata la Lagrangiana fino a una derivata totale: $\delta L = \varepsilon \frac{d\Lambda}{dt}$. D'altra parte, usando le equazioni di Eulero-Lagrange:
$$\delta L = \sum_j \left(\frac{\partial L}{\partial q_j}\delta q_j + \frac{\partial L}{\partial \dot{q}_j}\delta \dot{q}_j\right) = \sum_j \left[\frac{d}{dt}\left(\frac{\partial L}{\partial \dot{q}_j}\right)\delta q_j + \frac{\partial L}{\partial \dot{q}_j}\frac{d}{dt}(\delta q_j)\right] = \frac{d}{dt}\left(\sum_j p_j \delta q_j\right)$$
Uguagliando le due espressioni otteniamo la **Carica di Noether conservata**:
$$Q = \sum_{j=1}^n \frac{\partial L}{\partial \dot{q}_j}\eta_j - \Lambda = \text{cost.}, \qquad \frac{dQ}{dt} = 0$$

```mermaid
flowchart LR
    S1["Omogeneità del Tempo<br/>(Traslazione t → t + ε)"] --> C1["Conservazione Energia<br/>H = Σ pᵢq̇ᵢ - L"]
    S2["Omogeneità dello Spazio<br/>(Traslazione r → r + ε)"] --> C2["Conservazione Impulso<br/>P = Σ pᵢ"]
    S3["Isotropia dello Spazio<br/>(Rotazione δr = ε × r)"] --> C3["Conservazione Mom. Angolare<br/>L = Σ rᵢ × pᵢ"]
    S4["Simmetria di Fase U(1)<br/>(Campi / QM)"] --> C4["Conservazione Carica Elettrica<br/>Q"]
```

### 3.2 Conservazione dell'Energia (Funzione di Jacobi)
Calcoliamo la derivata totale della Lagrangiana rispetto al tempo:
$$\frac{dL}{dt} = \sum_j \left(\frac{\partial L}{\partial q_j}\dot{q}_j + \frac{\partial L}{\partial \dot{q}_j}\ddot{q}_j\right) + \frac{\partial L}{\partial t} = \frac{d}{dt}\left(\sum_j \frac{\partial L}{\partial \dot{q}_j}\dot{q}_j\right) + \frac{\partial L}{\partial t}$$
Riordinando:
$$\frac{d}{dt}\underbrace{\left(\sum_{j=1}^n \dot{q}_j \frac{\partial L}{\partial \dot{q}_j} - L\right)}_{h(q,\dot{q},t)} = -\frac{\partial L}{\partial t}$$
Se $L$ non dipende esplicitamente dal tempo ($\frac{\partial L}{\partial t} = 0$), l'**integrale dell'energia** $h$ si conserva. Se inoltre i vincoli sono scleronomi ($T$ quadratica omogenea nelle $\dot{q}_j$) e $U = U(q)$, allora per il teorema di Eulero sulle funzioni omogenee $h = 2T - (T - U) = T + U = E$.
