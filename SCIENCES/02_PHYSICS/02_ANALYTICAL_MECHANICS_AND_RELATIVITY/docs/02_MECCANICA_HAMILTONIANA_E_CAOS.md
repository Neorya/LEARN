# Capitolo 02 — Meccanica Hamiltoniana, Spazio delle Fasi e Caos

> **Corso**: 02 — Meccanica Analitica e Relatività Ristretta  
> **Obiettivi**: Derivare il formalismo Hamiltoniano tramite la trasformata di Legendre, studiare la geometria dello spazio delle fasi (Teorema di Liouville), le parentesi di Poisson, le trasformazioni canoniche e l'insorgenza del caos deterministico.

---

## 1. Trasformata di Legendre ed Equazioni Canoniche di Hamilton

Nella formulazione Lagrangiana le variabili indipendenti sono $(q_j, \dot{q}_j, t)$ e le equazioni del moto sono $n$ ODE del **2° ordine**. Per passare alle variabili canoniche $(q_j, p_j, t)$ con $p_j = \frac{\partial L}{\partial \dot{q}_j}$, applichiamo la **trasformata di Legendre** per definire l'**Hamiltoniana**:
$$H(q, p, t) = \sum_{j=1}^n p_j \dot{q}_j - L(q, \dot{q}(q,p,t), t)$$

Calcoliamo il differenziale totale di $H$ in due modi:
1. Dalla definizione: $dH = \sum_j (\dot{q}_j dp_j + p_j d\dot{q}_j) - \sum_j \left(\frac{\partial L}{\partial q_j}dq_j + \frac{\partial L}{\partial \dot{q}_j}d\dot{q}_j\right) - \frac{\partial L}{\partial t}dt$.  
   I termini in $d\dot{q}_j$ si cancellano identicamente (perché $p_j = \partial L/\partial \dot{q}_j$) e per Eulero-Lagrange $\frac{\partial L}{\partial q_j} = \dot{p}_j$, quindi:
   $$dH = \sum_{j=1}^n (\dot{q}_j dp_j - \dot{p}_j dq_j) - \frac{\partial L}{\partial t}dt$$
2. Come funzione di $(q, p, t)$: $dH = \sum_j \left(\frac{\partial H}{\partial q_j}dq_j + \frac{\partial H}{\partial p_j}dp_j\right) + \frac{\partial H}{\partial t}dt$.

Confrontando i coefficienti otteniamo le **Equazioni Canoniche di Hamilton** ($2n$ ODE del **1° ordine**):
$$\dot{q}_j = \frac{\partial H}{\partial p_j}, \qquad \dot{p}_j = -\frac{\partial H}{\partial q_j}, \qquad \frac{\partial H}{\partial t} = -\frac{\partial L}{\partial t}$$

> **Esempio Svolto 2.1 (Particella Carica in Campo Elettromagnetico)**  
> Dalla Lagrangiana $L = \frac{1}{2}m\mathbf{v}^2 - q\phi + q\mathbf{v}\cdot\mathbf{A}$, il momento canonico è $\mathbf{p} = \frac{\partial L}{\partial \mathbf{v}} = m\mathbf{v} + q\mathbf{A}$ (diverso dal momento meccanico $m\mathbf{v}$!). Invertendo $\mathbf{v} = \frac{\mathbf{p} - q\mathbf{A}}{m}$, otteniamo l'Hamiltoniana fondamentale della fisica classica e quantistica:
> $$H(\mathbf{r}, \mathbf{p}, t) = \frac{(\mathbf{p} - q\mathbf{A}(\mathbf{r},t))^2}{2m} + q\phi(\mathbf{r},t)$$

---

## 2. Spazio delle Fasi e Teorema di Liouville

Lo stato istantaneo di un sistema con $n$ gradi di libertà è rappresentato da un singolo punto $\mathbf{z} = (q_1, \dots, q_n, p_1, \dots, p_n)$ nello **Spazio delle Fasi** $\Gamma$ di dimensione $2n$.

- Poiché le equazioni di Hamilton sono del 1° ordine, per un sistema autonomo ($\partial_t H = 0$) le traiettorie nello spazio delle fasi **non si intersecano mai**.
- Consideriamo un insieme (nuvola) di condizioni iniziali di densità $\rho(q, p, t)$ nello spazio delle fasi che fluisce con campo di velocità $\mathbf{v}_\Gamma = (\dot{q}, \dot{p})$. Calcoliamone la divergenza:
  $$\nabla_\Gamma \cdot \mathbf{v}_\Gamma = \sum_{j=1}^n \left(\frac{\partial \dot{q}_j}{\partial q_j} + \frac{\partial \dot{p}_j}{\partial p_j}\right) = \sum_{j=1}^n \left(\frac{\partial^2 H}{\partial q_j \partial p_j} - \frac{\partial^2 H}{\partial p_j \partial q_j}\right) = 0$$

### 2.1 Teorema di Liouville
Poiché il flusso hamiltoniano è **incomprimibile** ($\nabla_\Gamma \cdot \mathbf{v}_\Gamma = 0$), il volume nello spazio delle fasi $\Omega = \int dq_1\cdots dq_n dp_1\cdots dp_n$ si **conserva** lungo l'evoluzione temporale (anche se la forma della regione si deforma e si allunga enormemente!), e la densità soddisfa l'**Equazione di Liouville**:
$$\frac{d\rho}{dt} = \frac{\partial \rho}{\partial t} + \{\rho, H\} = 0$$
Questo teorema è il pilastro su cui poggia l'intera **Meccanica Statistica** (Corso 03).

---

## 3. Parentesi di Poisson e Ponte verso la Meccanica Quantistica

Date due funzioni regolari $f(q, p, t)$ e $g(q, p, t)$ sullo spazio delle fasi, la loro **Parentesi di Poisson** è definita come:
$$\{f, g\} \equiv \sum_{j=1}^n \left(\frac{\partial f}{\partial q_j}\frac{\partial g}{\partial p_j} - \frac{\partial f}{\partial p_j}\frac{\partial g}{\partial q_j}\right)$$

### 3.1 Proprietà Algebriche (Algebra di Lie)
- Antisimmetria: $\{f, g\} = -\{g, f\}$
- Regola di Leibniz: $\{f, gh\} = \{f, g\}h + g\{f, h\}$
- Identità di Jacobi: $\{f, \{g, h\}\} + \{g, \{h, f\}\} + \{h, \{f, g\}\} = 0$
- **Parentesi Fondamentali**: $\{q_i, q_j\} = 0$, $\; \{p_i, p_j\} = 0$, $\; \{q_i, p_j\} = \delta_{ij}$.

### 3.2 Evoluzione Temporale e Teorema di Poisson
La derivata temporale totale di qualsiasi osservabile $f(q, p, t)$ è:
$$\frac{df}{dt} = \{f, H\} + \frac{\partial f}{\partial t}$$
In particolare, $\dot{q}_j = \{q_j, H\}$ e $\dot{p}_j = \{p_j, H\}$. Un'osservabile priva di dipendenza esplicita da $t$ è una **costante del moto** se e solo se $\{f, H\} = 0$.

> **Ponte verso la Meccanica Quantistica (Dirac)**: nella quantizzazione canonica, le parentesi di Poisson diventano commutatori fra operatori:
> $$\{A, B\} \;\longrightarrow\; \frac{1}{i\hbar}[\hat{A}, \hat{B}]$$

### 3.3 Trasformazioni Canoniche e Cenni su Hamilton-Jacobi
Un cambio di coordinate $(q, p) \to (Q, P)$ nello spazio delle fasi si dice **canonico** se preserva la forma delle equazioni di Hamilton (equivalentemente, preserva le parentesi fondamentali $\{Q_i, P_j\} = \delta_{ij}$). Le trasformazioni canoniche si costruiscono tramite funzioni generatrici (es. $F_2(q, P, t)$); scegliendo una trasformazione che rende la nuova Hamiltoniana identicamente nulla ($K = 0$), si ottiene l'**equazione di Hamilton-Jacobi**:
$$H\left(q, \frac{\partial S}{\partial q}, t\right) + \frac{\partial S}{\partial t} = 0$$
che costituisce il limite di ottica geometrica ($\hbar \to 0$) dell'equazione di Schrödinger!

---

## 4. Sistemi Integrabili vs Sistemi Caotici

| Caratteristica | Sistema Integrabile (es. Keplero, SHO) | Sistema Caotico (es. Doppio Pendolo, 3 Corpi) |
| :--- | :--- | :--- |
| **Costanti del moto** | $n$ integrali primi indipendenti in involuzione ($\{I_i, I_j\}=0$) | Meno di $n$ integrali primi |
| **Geometria in $\Gamma$** | Moto quasi-periodico su **tori invarianti** (Teorema di Liouville-Arnold) | Traiettorie che riempiono regioni estese / attrattori strani |
| **Sensibilità a condizioni iniziali** | Divergenza lineare/polinomiale | Divergenza **esponenziale**: $|\delta\mathbf{z}(t)| \sim |\delta\mathbf{z}(0)|e^{\lambda t}$ |
| **Esponente di Lyapunov $\lambda$** | $\lambda \le 0$ | **Esponente massimo di Lyapunov** $\lambda_{\max} > 0$ |

```mermaid
flowchart TD
    DYN["Sistema Dinamico Deterministico"] --> INT["Integrabile (λ ≤ 0)<br/>Prevedibile a lungo termine"]
    DYN --> CAOS["Caotico (λ_max > 0)<br/>Deterministico ma imprevedibile oltre t_L ~ 1/λ"]
    CAOS --> HAM["Caos Conservativo (Hamiltoniano)<br/>Volume fasi conservato (Liouville), Teorema KAM"]
    CAOS --> DISS["Caos Dissipativo (es. Lorenz)<br/>Volume fasi si contrae su Attrattori Strani (frattali)"]
```

- **Sezione di Poincaré**: tecnica diagnostica che interseca la traiettoria nello spazio delle fasi con un iperpiano trasversale; un moto periodico produce punti isolati, un moto quasi-periodico produce curve chiuse, un moto **caotico** produce una nube diffusa di punti.
- **Teorema KAM (Kolmogorov-Arnold-Moser)**: piccole perturbazioni di un sistema integrabile preservano la maggior parte dei tori invarianti (quelli con frequenze sufficientemente irrazionali), mentre i tori risonanti si distruggono generando isole di caos.
