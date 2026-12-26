# Capitolo 04 — Termodinamica

> **Corso**: 01 — Matematica per la Fisica e Fisica Classica  
> **Obiettivi**: Comprendere i 4 Principi della Termodinamica, le trasformazioni dei gas ideali, il concetto di Entropia, il Ciclo di Carnot, i Potenziali Termodinamici ($U, H, F, G$) e le Relazioni di Maxwell.

---

## 1. I Quattro Principi della Termodinamica

| Principio | Enunciato Fondamentale | Grandezza di Stato Definita |
| :--- | :--- | :--- |
| **Principio Zero** | Se $A$ è in equilibrio termico con $C$ e $B$ è in equilibrio termico con $C$, allora $A$ e $B$ sono in equilibrio termico tra loro (transitività). | **Temperatura empirica** $T$ |
| **Primo Principio** | Conservazione dell'energia: $dU = \delta Q - \delta W$ (con $\delta W = P\,dV$ per lavoro di espansione). | **Energia Interna** $U$ |
| **Secondo Principio** | **Kelvin-Planck**: impossibile convertire integralmente calore da una sola sorgente in lavoro in un ciclo. **Clausius**: impossibile trasferire spontaneamente calore da un corpo freddo a uno caldo. | **Entropia** $S$ |
| **Terzo Principio (Nernst)** | $\lim_{T \to 0^+} S(T) = S_0$ (costante indipendente dagli altri parametri; $0$ per un cristallo perfetto). Impossibile raggiungere lo zero assoluto $T = 0\,\text{K}$ in un numero finito di passi. | **Zero dell'entropia** |

> **Nota matematica critica**: $dU$ e $dS$ sono **differenziali esatti** (dipendono solo dagli stati iniziale e finale), mentre $\delta Q$ e $\delta W$ sono **differenziali inesatti** (dipendono dalla trasformazione/cammino nel piano $P$-$V$).

---

## 2. Gas Ideali e Trasformazioni Termodinamiche

L'equazione di stato di $n$ moli di gas ideale è $PV = nRT$ ($R = 8.314\,\text{J/(mol}\cdot\text{K)}$). L'energia interna dipende *solo* dalla temperatura: $dU = n C_V dT$, con la **relazione di Mayer** $C_P - C_V = R$ e l'esponente adiabatico $\gamma = C_P / C_V$ ($\gamma = 5/3$ gas monoatomico, $7/5$ biatomico a temperatura ambiente).

| Trasformazione (Quasi-statica) | Vincolo | Lavoro $W = \int P\,dV$ | Calore $Q$ | $\Delta U$ |
| :--- | :---: | :---: | :---: | :---: |
| **Isocora** | $V = \text{cost}$ | $0$ | $n C_V \Delta T$ | $n C_V \Delta T$ |
| **Isobara** | $P = \text{cost}$ | $P\Delta V = nR\Delta T$ | $n C_P \Delta T$ | $n C_V \Delta T$ |
| **Isoterma** | $T = \text{cost}$ | $nRT\ln(V_f / V_i)$ | $W$ | $0$ |
| **Adiabatica Reversibile** | $\delta Q = 0$ ($PV^\gamma = \text{cost}$) | $-\Delta U = \frac{P_i V_i - P_f V_f}{\gamma - 1}$ | $0$ | $n C_V \Delta T$ |

---

## 3. Ciclo di Carnot, Macchine Termiche ed Entropia

### 3.1 Teorema di Carnot
Una macchina termica ciclica assorbe calore $Q_H > 0$ da una sorgente calda a temperatura $T_H$, cede $|Q_C|$ a una sorgente fredda a $T_C$ e compie lavoro $W = Q_H - |Q_C|$. Il rendimento è $\eta = W / Q_H = 1 - |Q_C|/Q_H$.
Il **Ciclo di Carnot** è composto da 2 isoterme reversibili ($T_H, T_C$) e 2 adiabatiche reversibili. Il **Teorema di Carnot** dimostra che:
1. Tutte le macchine reversibili operanti fra $T_H$ e $T_C$ hanno lo stesso rendimento massimo:
   $$\eta_{\text{Carnot}} = 1 - \frac{T_C}{T_H}$$
2. Ogni macchina irreversibile ha rendimento strettamente inferiore: $\eta_{\text{irrev}} < \eta_{\text{Carnot}}$.

Per un frigorifero o pompa di calore si definisce il coefficiente di prestazione ($\text{COP}_{\text{frig}} = |Q_C|/W \le \frac{T_C}{T_H - T_C}$).

### 3.2 Disuguaglianza di Clausius ed Entropia
Per qualsiasi trasformazione ciclica vale il **Teorema di Clausius**:
$$\oint \frac{\delta Q}{T} \le 0$$
con l'uguaglianza valida *se e solo se* il ciclo è **reversibile**. Ciò permette di definire la funzione di stato **Entropia** $S$:
$$dS = \frac{\delta Q_{\text{rev}}}{T} \implies \Delta S_{AB} = \int_A^B \frac{\delta Q_{\text{rev}}}{T}$$
Per un sistema isolato ($\delta Q = 0$), il Secondo Principio si esprime nella forma sintetica:
$$\Delta S_{\text{universo}} = \Delta S_{\text{sistema}} + \Delta S_{\text{ambiente}} \ge 0$$

Per un gas ideale tra gli stati $(T_i, V_i)$ e $(T_f, V_f)$:
$$\Delta S = n C_V \ln\frac{T_f}{T_i} + n R \ln\frac{V_f}{V_i}$$

> **Esempio Svolto 4.1 (Espansione Libera di Joule)**  
> $n$ moli di gas ideale si espandono liberamente nel vuoto raddoppiando il volume ($V_f = 2V_i$) in un contenitore adiabatico. Calcolare $\Delta U, \Delta T, \Delta S_{\text{gas}}, \Delta S_{\text{univ}}$.  
> **Soluzione**:  
> Poiché $Q = 0$ e $W = 0$, dal Primo Principio $\Delta U = 0 \implies \Delta T = 0$. Anche se la trasformazione è irreversibile e adiabatica, l'entropia è una funzione di stato: la calcoliamo lungo un'isoterma reversibile con gli stessi estremi:
> $$\Delta S_{\text{gas}} = nR\ln\frac{2V_i}{V_i} = nR\ln 2 > 0$$
> Poiché l'ambiente non scambia calore, $\Delta S_{\text{amb}} = 0 \implies \Delta S_{\text{univ}} = nR\ln 2 > 0$ (processo irreversibile).

---

## 4. Potenziali Termodinamici e Relazioni di Maxwell

Combinando il Primo e il Secondo Principio per processi reversibili otteniamo l'**identità termodinamica fondamentale**:
$$dU = T\,dS - P\,dV + \mu\,dN$$

Tramite **trasformate di Legendre** si costruiscono gli altri potenziali termodinamici, ciascuno naturale per specifiche condizioni sperimentali (a $N$ costante):

```mermaid
flowchart TD
    U["Energia Interna U(S, V)<br/>dU = T dS - P dV"]
    H["Entalpia H(S, P) = U + PV<br/>dH = T dS + V dP"]
    F["Energia Libera di Helmholtz F(T, V) = U - TS<br/>dF = -S dT - P dV"]
    G["Energia Libera di Gibbs G(T, P) = U + PV - TS<br/>dG = -S dT + V dP"]

    U --> H
    U --> F
    H --> G
    F --> G
```

| Potenziale | Definizione | Variabili Naturali | Condizione di Equilibrio Spontaneo |
| :--- | :--- | :---: | :--- |
| **Energia Interna** $U$ | $U$ | $(S, V)$ | $dU \le 0$ a $S, V$ costanti |
| **Entalpia** $H$ | $H = U + PV$ | $(S, P)$ | $dH \le 0$ a $S, P$ costanti ($\Delta H = Q_P$) |
| **Helmholtz** $F$ | $F = U - TS$ | $(T, V)$ | $dF \le 0$ a $T, V$ costanti (lavoro max isotermo) |
| **Gibbs** $G$ | $G = H - TS$ | $(T, P)$ | $dG \le 0$ a $T, P$ costanti (reazioni chimiche / fasi) |

### 4.1 Le Quattro Relazioni di Maxwell
Applicando il **teorema di Schwarz** (uguaglianza delle derivate parziali seconde miste) ai 4 differenziali esatti $dU, dH, dF, dG$ si ricavano le celebri **Relazioni di Maxwell**:
1. Da $dU = T\,dS - P\,dV$: $\quad \left(\frac{\partial T}{\partial V}\right)_S = -\left(\frac{\partial P}{\partial S}\right)_V$
2. Da $dH = T\,dS + V\,dP$: $\quad \left(\frac{\partial T}{\partial P}\right)_S = \left(\frac{\partial V}{\partial S}\right)_P$
3. Da $dF = -S\,dT - P\,dV$: $\quad \left(\frac{\partial S}{\partial V}\right)_T = \left(\frac{\partial P}{\partial T}\right)_V$
4. Da $dG = -S\,dT + V\,dP$: $\quad \left(\frac{\partial S}{\partial P}\right)_T = -\left(\frac{\partial V}{\partial T}\right)_P$

Queste relazioni sono potentissime: permettono di esprimere derivate dell'entropia (non direttamente misurabili) in termini di grandezze misurabili sperimentalmente come pressione, volume e temperatura!
