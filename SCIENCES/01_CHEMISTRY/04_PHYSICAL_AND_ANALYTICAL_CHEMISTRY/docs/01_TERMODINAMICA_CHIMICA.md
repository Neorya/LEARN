# Capitolo 1 — Termodinamica Chimica

La termodinamica chimica descrive la spontaneità, la direzione e il limite di equilibrio delle trasformazioni chimiche e fisiche attraverso funzioni di stato macroscopiche.

---

## 1. Funzioni di Stato Fondamentali: $\Delta H$, $\Delta S$, $\Delta G$

### 1.1 Primo Principio ed Entalpia ($H$)
Per un sistema chiuso che scambia solo lavoro meccanico ($P\text{-}V$):
$$dU = \delta q + \delta w = \delta q - P_{\text{est}}\,dV$$
Definendo l'**entalpia** come $H = U + PV$, a pressione costante ($dP = 0$) il calore scambiato eguaglia la variazione di entalpia:
$$dH = dU + P\,dV + V\,dP \implies (\Delta H)_P = q_P$$

La dipendenza dell'entalpia di reazione dalla temperatura è governata dalla **legge di Kirchhoff**:
$$\Delta_r H^\circ(T_2) = \Delta_r H^\circ(T_1) + \int_{T_1}^{T_2} \Delta_r C_p^\circ(T)\,dT$$
dove $\Delta_r C_p^\circ = \sum_i \nu_i C_{p,i}^\circ$ (con coefficienti stechiometrici $\nu_i > 0$ per i prodotti e $\nu_i < 0$ per i reagenti).

### 1.2 Secondo e Terzo Principio: Entropia ($S$)
Per una trasformazione reversibile:
$$dS = \frac{\delta q_{\text{rev}}}{T}$$
Per qualsiasi processo spontaneo (irreversibile) in un sistema isolato:
$$\Delta S_{\text{univ}} = \Delta S_{\text{sis}} + \Delta S_{\text{amb}} > 0$$
Il **Terzo Principio** stabilisce che l'entropia di un cristallo perfetto puro allo zero assoluto ($T = 0\text{ K}$) è nulla ($S(0) = 0$), consentendo di calcolare le entropie molari assolute $S_m^\circ(T)$.

### 1.3 Energia Libera di Gibbs ($G$) e Criterio di Spontaneità
A temperatura e pressione costanti ($T, P = \text{cost}$), la funzione di stato determinante è l'**energia libera di Gibbs**:
$$G = H - TS \implies \Delta G = \Delta H - T\Delta S \quad (T = \text{cost})$$

| $\Delta H$ | $\Delta S$ | $\Delta G = \Delta H - T\Delta S$ | Comportamento Termodinamico |
| :---: | :---: | :---: | :--- |
| $< 0$ | $> 0$ | Sempre $< 0$ | Spontanea a tutte le $T$ |
| $> 0$ | $< 0$ | Sempre $> 0$ | Mai spontanea (spontanea l'inversa) |
| $< 0$ | $< 0$ | $< 0$ a basse $T$ | Spontanea per $T < \Delta H / \Delta S$ (controllo entalpico) |
| $> 0$ | $> 0$ | $< 0$ ad alte $T$ | Spontanea per $T > \Delta H / \Delta S$ (controllo entropico) |

Le quattro relazioni differenziali fondamentali (per composizione costante) sono:
$$dU = T\,dS - P\,dV, \quad dH = T\,dS + V\,dP, \quad dA = -S\,dT - P\,dV, \quad dG = -S\,dT + V\,dP$$
Da $dG$ seguono immediatamente le derivate fondamentali:
$$\left(\frac{\partial G}{\partial T}\right)_P = -S, \qquad \left(\frac{\partial G}{\partial P}\right)_T = V$$

---

## 2. Equazione di Gibbs-Helmholtz e Dipendenza di $K_{\text{eq}}$ da $T$

### 2.1 Derivazione dell'Equazione di Gibbs-Helmholtz
Calcoliamo la derivata rispetto a $T$ del rapporto $G/T$ a pressione costante:
$$\left(\frac{\partial (G/T)}{\partial T}\right)_P = \frac{1}{T}\left(\frac{\partial G}{\partial T}\right)_P - \frac{G}{T^2} = -\frac{S}{T} - \frac{H - TS}{T^2} = -\frac{H}{T^2}$$
Per una reazione chimica, prendendo la variazione tra prodotti e reagenti, si ottiene l'**equazione di Gibbs-Helmholtz**:
$$\left(\frac{\partial (\Delta_r G / T)}{\partial T}\right)_P = -\frac{\Delta_r H}{T^2} \qquad \Longleftrightarrow \qquad \left(\frac{\partial (\Delta_r G / T)}{\partial (1/T)}\right)_P = \Delta_r H$$

### 2.2 Equazione di van 't Hoff
Poiché all'equilibrio $\Delta_r G^\circ = -RT \ln K_{\text{eq}}$, sostituendo $\Delta_r G^\circ / T = -R \ln K_{\text{eq}}$ nell'equazione di Gibbs-Helmholtz si ricava l'**equazione di van 't Hoff**:
$$\frac{d \ln K_{\text{eq}}}{dT} = \frac{\Delta_r H^\circ}{RT^2}$$
Assumendo $\Delta_r H^\circ$ costante nell'intervallo $[T_1, T_2]$, integrando si ottiene:
$$\ln \left(\frac{K_2}{K_1}\right) = -\frac{\Delta_r H^\circ}{R}\left(\frac{1}{T_2} - \frac{1}{T_1}\right)$$

---

## 3. Potenziale Chimico, Fugacità e Attività

### 3.1 Potenziale Chimico ($\mu_i$)
Per un sistema aperto o reagente con $c$ componenti, il differenziale di $G$ diventa:
$$dG = -S\,dT + V\,dP + \sum_{i=1}^{c} \mu_i\,dn_i, \qquad \mu_i \equiv \left(\frac{\partial G}{\partial n_i}\right)_{T,P,n_{j\neq i}}$$
Il potenziale chimico $\mu_i$ è l'energia libera molare parziale del componente $i$. La materia fluisce spontaneamente da regioni (o fasi) a potenziale chimico più elevato verso regioni a potenziale chimico più basso fino al raggiungimento dell'equilibrio ($\mu_i^{\alpha} = \mu_i^{\beta}$).

L'**equazione di Gibbs-Duhem** vincola le variazioni dei potenziali chimici in una miscela a $T$ e $P$ costanti:
$$\sum_{i=1}^{c} n_i\,d\mu_i = 0 \quad (T, P = \text{cost})$$

### 3.2 Fugacità ($f$) per Gas Reali
Per un gas ideale, $\mu(T, P) = \mu^\circ(T) + RT \ln(P / P^\circ)$. Per un gas reale si introduce la **fugacità** $f$ (pressione effettiva) e il **coefficiente di fugacità** $\phi = f/P$:
$$\mu(T, P) = \mu^\circ(T) + RT \ln\left(\frac{f}{P^\circ}\right), \qquad \ln \phi = \int_0^P \frac{Z - 1}{P'}\,dP'$$
dove $Z = \frac{PV_m}{RT}$ è il fattore di comprimibilità. Al limite di bassa pressione ($P \to 0$), $Z \to 1$, $\phi \to 1$ e $f \to P$.

### 3.3 Attività ($a_i$) per Soluzioni Reali
Per componenti in fase condensata si definisce l'**attività** $a_i$ tramite il coefficiente di attività $\gamma_i$:
$$\mu_i = \mu_i^\circ + RT \ln a_i$$
- **Convenzione di Raoult** (solventi e miscele liquide): $a_i = \gamma_i x_i$, con $\gamma_i \to 1$ per $x_i \to 1$.
- **Convenzione di Henry** (soluti diluiti): $a_i = \gamma_i \frac{b_i}{b^\circ}$ (molalità) o $a_i = \gamma_i \frac{c_i}{c^\circ}$ (molarità), con $\gamma_i \to 1$ per $b_i \to 0$.

Per elettroliti in soluzione diluita, il coefficiente di attività ionico medio $\gamma_\pm$ è stimato dalla **legge limite di Debye-Hückel**:
$$\log_{10} \gamma_\pm = -A |z_+ z_-| \sqrt{I}, \qquad I = \frac{1}{2}\sum_i c_i z_i^2$$
dove $I$ è la **forza ionica** e $A \approx 0.509\text{ kg}^{1/2}\text{ mol}^{-1/2}$ in acqua a $298.15\text{ K}$.

---

## 4. Equilibri di Fase ed Equazione di Clausius-Clapeyron

### 4.1 Regola delle Fasi di Gibbs
Il numero di gradi di libertà (varianza $F$) di un sistema in equilibrio con $C$ componenti chimicamente indipendenti e $P$ fasi coesistenti è:
$$F = C - P + 2$$
Per una sostanza pura ($C = 1$):
- 1 fase ($P = 1$): $F = 2$ (regioni di $T, P$ indipendenti).
- 2 fasi ($P = 2$): $F = 1$ (curve di coesistenza monovarianti).
- 3 fasi ($P = 3$): $F = 0$ (punto triplo invariante).

```mermaid
flowchart LR
    S[Solido] -- "Fusione (ΔH_fus > 0)" --> L[Liquido]
    L -- "Vaporizzazione (ΔH_vap > 0)" --> V[Vapore]
    S -- "Sublimazione (ΔH_sub = ΔH_fus + ΔH_vap)" --> V
    V -- "Condensazione" --> L
    L -- "Solidificazione" --> S
```

### 4.2 Equazione di Clapeyron
Lungo una curva di coesistenza tra due fasi $\alpha$ e $\beta$, $d\mu^\alpha = d\mu^\beta$:
$$-S_m^\alpha\,dT + V_m^\alpha\,dP = -S_m^\beta\,dT + V_m^\beta\,dP \implies \frac{dP}{dT} = \frac{\Delta_{\text{trs}} S}{\Delta_{\text{trs}} V} = \frac{\Delta_{\text{trs}} H}{T\,\Delta_{\text{trs}} V}$$
Questa è l'**equazione esatta di Clapeyron**, valida per qualsiasi transizione di fase del primo ordine (fusione, vaporizzazione, sublimazione, transizioni solido-solido).

### 4.3 Equazione di Clausius-Clapeyron
Per equilibri liquido-vapore o solido-vapore lontani dal punto critico, valgono due approssimazioni:
1. $V_{m,\text{gas}} \gg V_{m,\text{cond}} \implies \Delta V \approx V_{m,\text{gas}}$.
2. Il vapore si comporta come gas ideale: $V_{m,\text{gas}} = RT / P$.

Sostituendo nell'equazione di Clapeyron:
$$\frac{dP}{dT} = \frac{P\,\Delta_{\text{vap}} H}{RT^2} \implies \frac{d\ln P}{dT} = \frac{\Delta_{\text{vap}} H}{RT^2}$$
Integrando con $\Delta_{\text{vap}} H$ costante:
$$\ln\left(\frac{P_2}{P_1}\right) = -\frac{\Delta_{\text{vap}} H}{R}\left(\frac{1}{T_2} - \frac{1}{T_1}\right)$$

---

## 5. Esempi Numerici Svolti

### Esempio 1 — Calcolo di $K_{\text{eq}}$ a diversa temperatura (van 't Hoff)
La sintesi dell'ammoniaca $\text{N}_2(g) + 3\,\text{H}_2(g) \rightleftharpoons 2\,\text{NH}_3(g)$ ha $\Delta_r H^\circ = -92.22\text{ kJ mol}^{-1}$ e $K_p(298.15\text{ K}) = 6.8 \times 10^5$. Calcolare $K_p$ a $500\text{ K}$ assumendo $\Delta_r H^\circ$ costante.

**Svolgimento:**
$$\ln\left(\frac{K_2}{K_1}\right) = -\frac{-92220\text{ J mol}^{-1}}{8.3145\text{ J mol}^{-1}\text{ K}^{-1}} \left(\frac{1}{500} - \frac{1}{298.15}\right)$$
$$\frac{1}{500} - \frac{1}{298.15} = 0.002000 - 0.003354 = -0.001354\text{ K}^{-1}$$
$$\ln\left(\frac{K_2}{K_1}\right) = (11091.5)(-0.001354) = -15.018$$
$$K_2 = 6.8 \times 10^5 \cdot e^{-15.018} = 6.8 \times 10^5 \cdot 3.00 \times 10^{-7} \approx 0.204$$
La reazione è esotermica: aumentando $T$ la costante di equilibrio crolla drasticamente (principio di Le Châtelier quantitativo).

### Esempio 2 — Temperatura di ebollizione a pressione ridotta (Clausius-Clapeyron)
L'acqua bolle a $373.15\text{ K}$ a $P_1 = 101.325\text{ kPa}$ con $\Delta_{\text{vap}} H = 40.66\text{ kJ mol}^{-1}$. A quale temperatura bolle in alta quota dove $P_2 = 70.0\text{ kPa}$?

**Svolgimento:**
$$\ln\left(\frac{70.0}{101.325}\right) = -\frac{40660}{8.3145}\left(\frac{1}{T_2} - \frac{1}{373.15}\right)$$
$$-0.3698 = -4890.25\left(\frac{1}{T_2} - 0.0026799\right)$$
$$\frac{1}{T_2} = 0.0026799 + \frac{0.3698}{4890.25} = 0.0027555\text{ K}^{-1} \implies T_2 = 362.9\text{ K} \approx 89.8\,^\circ\text{C}$$
