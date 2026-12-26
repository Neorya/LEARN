# Capitolo 05 — Elettromagnetismo e Ottica

> **Corso**: 01 — Matematica per la Fisica e Fisica Classica  
> **Obiettivi**: Padroneggiare elettrostatica, circuiti RC/RL/RLC, magnetostatica, induzione elettromagnetica, le **4 Equazioni di Maxwell**, le onde elettromagnetiche con il vettore di Poynting e i fondamenti di ottica geometrica e ondulatoria.

---

## 1. Elettrostatica e Legge di Gauss

La forza di Coulomb tra due cariche $q_1, q_2$ a distanza $r$ definisce il campo elettrico $\mathbf{E} = \mathbf{F}/q_0$:
$$\mathbf{E}(\mathbf{r}) = \frac{1}{4\pi\varepsilon_0}\int \frac{\rho(\mathbf{r}')(\mathbf{r}-\mathbf{r}')}{|\mathbf{r}-\mathbf{r}'|^3}\,dV'$$
con $\varepsilon_0 = 8.854 \times 10^{-12}\,\text{F/m}$.

- **Legge di Gauss** (forma integrale e differenziale):
  $$\oiint_S \mathbf{E}\cdot d\mathbf{S} = \frac{Q_{\text{int}}}{\varepsilon_0} \iff \nabla \cdot \mathbf{E} = \frac{\rho}{\varepsilon_0}$$
- **Potenziale Elettrostatico**: poiché $\nabla \times \mathbf{E} = \mathbf{0}$, esiste un potenziale scalare $V$ tale che $\mathbf{E} = -\nabla V$, che soddisfa l'**equazione di Poisson** $\nabla^2 V = -\rho/\varepsilon_0$.
- **Condensatori ed Energia Elettrostatica**: $C = Q/\Delta V$ (piano: $C = \varepsilon_0 \varepsilon_r A/d$). L'energia immagazzinata è $U_E = \frac{1}{2}CV^2 = \int \frac{1}{2}\varepsilon_0 E^2\,dV$, con densità di energia $u_E = \frac{1}{2}\varepsilon_0 E^2$.

---

## 2. Correnti e Circuiti RC, RL, RLC

Dalle leggi di Kirchhoff ($\sum I_{\text{nodo}} = 0$ e $\sum \Delta V_{\text{maglia}} = 0$) e dalla legge di Ohm ($V = IR$):

| Circuito | Equazione Differenziale | Costante di Tempo / Pulsazione | Soluzione Tipica (Scarica / Libera) |
| :--- | :--- | :---: | :--- |
| **RC** | $R\dot{q} + \frac{q}{C} = \mathcal{E}$ | $\tau = RC$ | $q(t) = q_0 e^{-t/(RC)}$ |
| **RL** | $L\dot{I} + RI = \mathcal{E}$ | $\tau = L/R$ | $I(t) = I_0 e^{-(R/L)t}$ |
| **RLC Serie** | $L\ddot{q} + R\dot{q} + \frac{q}{C} = \mathcal{E}(t)$ | $\omega_0 = \frac{1}{\sqrt{LC}}, \; \gamma = \frac{R}{2L}$ | Analogo esatto all'oscillatore meccanico! |

In corrente alternata (AC) di pulsazione $\omega$, tramite i fasori si definisce l'**impedenza complessa**:
$$Z = R + i\left(\omega L - \frac{1}{\omega C}\right), \qquad |Z| = \sqrt{R^2 + \left(\omega L - \frac{1}{\omega C}\right)^2}$$
Alla **risonanza** ($\omega = \omega_0 = 1/\sqrt{LC}$), le reattanze si annullano e l'impedenza è puramente resistiva ($|Z| = R$).

---

## 3. Magnetostatica e Induzione Elettromagnetica

Una carica $q$ in moto con velocità $\mathbf{v}$ risente della **Forza di Lorentz**:
$$\mathbf{F} = q(\mathbf{E} + \mathbf{v} \times \mathbf{B})$$
Poiché $\mathbf{F}_B \perp \mathbf{v}$, il campo magnetico **non compie mai lavoro** sulle cariche libere (curva le traiettorie in cerchi di raggio di ciclotrone $R = mv/(qB)$ e frequenza $\omega_c = qB/m$).

### 3.1 Biot-Savart e Legge di Ampère
- **Legge di Biot-Savart**: il campo generato da una corrente $I$ è:
  $$\mathbf{B}(\mathbf{r}) = \frac{\mu_0 I}{4\pi} \oint \frac{d\mathbf{l}' \times (\mathbf{r}-\mathbf{r}')}{|\mathbf{r}-\mathbf{r}'|^3}$$
  (per filo rettilineo infinito: $B = \frac{\mu_0 I}{2\pi r}$; al centro di una spira: $B = \frac{\mu_0 I}{2R}$).
- **Legge di Ampère** (stazionaria): $\oint_\gamma \mathbf{B}\cdot d\mathbf{l} = \mu_0 I_{\text{conc}} \iff \nabla \times \mathbf{B} = \mu_0 \mathbf{J}$ (solenoide ideale: $B = \mu_0 n I$).

### 3.2 Legge di Induzione di Faraday-Lenz
Una variazione del flusso magnetico $\Phi_B = \iint_S \mathbf{B}\cdot d\mathbf{S}$ genera una forza elettromotrice indotta che si oppone alla causa che l'ha prodotta (segno meno = Legge di Lenz):
$$\mathcal{E}_{\text{ind}} = \oint_{\partial S} \mathbf{E}\cdot d\mathbf{l} = -\frac{d\Phi_B}{dt} \iff \nabla \times \mathbf{E} = -\frac{\partial \mathbf{B}}{\partial t}$$
La densità di energia magnetica è $u_B = \frac{B^2}{2\mu_0}$ (per un induttore $U_B = \frac{1}{2}LI^2$).

---

## 4. Le 4 Equazioni di Maxwell e le Onde Elettromagnetiche

Maxwell introdusse il termine della **corrente di spostamento** $\mu_0 \varepsilon_0 \frac{\partial \mathbf{E}}{\partial t}$ nella legge di Ampère per garantire la conservazione della carica ($\nabla\cdot\mathbf{J} + \partial_t \rho = 0$).

| # | Nome | Forma Differenziale (nel vuoto) | Forma Integrale | Significato Fisico |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Gauss Elettrico** | $\nabla \cdot \mathbf{E} = \frac{\rho}{\varepsilon_0}$ | $\oiint \mathbf{E}\cdot d\mathbf{S} = \frac{Q_{\text{int}}}{\varepsilon_0}$ | Le cariche generano $\mathbf{E}$ |
| **2** | **Gauss Magnetico** | $\nabla \cdot \mathbf{B} = 0$ | $\oiint \mathbf{B}\cdot d\mathbf{S} = 0$ | Non esistono monopoli magnetici |
| **3** | **Faraday-Lenz** | $\nabla \times \mathbf{E} = -\frac{\partial \mathbf{B}}{\partial t}$ | $\oint \mathbf{E}\cdot d\mathbf{l} = -\frac{d\Phi_B}{dt}$ | $\mathbf{B}$ variabile genera $\mathbf{E}$ vorticoso |
| **4** | **Ampère-Maxwell** | $\nabla \times \mathbf{B} = \mu_0 \mathbf{J} + \mu_0 \varepsilon_0 \frac{\partial \mathbf{E}}{\partial t}$ | $\oint \mathbf{B}\cdot d\mathbf{l} = \mu_0 I + \mu_0\varepsilon_0\frac{d\Phi_E}{dt}$ | Correnti e $\mathbf{E}$ variabile generano $\mathbf{B}$ |

### 4.1 Derivazione dell'Equazione delle Onde EM e Vettore di Poynting
Nel vuoto senza sorgenti ($\rho = 0, \mathbf{J} = \mathbf{0}$), applicando il rotore alla 3ª equazione e usando $\nabla\times(\nabla\times\mathbf{E}) = \nabla(\nabla\cdot\mathbf{E}) - \nabla^2\mathbf{E}$:
$$-\nabla^2 \mathbf{E} = -\frac{\partial}{\partial t}(\nabla \times \mathbf{B}) = -\mu_0 \varepsilon_0 \frac{\partial^2 \mathbf{E}}{\partial t^2} \implies \nabla^2 \mathbf{E} = \frac{1}{c^2}\frac{\partial^2 \mathbf{E}}{\partial t^2}$$
(e identicamente per $\mathbf{B}$), dove la **velocità della luce nel vuoto** emerge unificando elettricità e magnetismo:
$$c = \frac{1}{\sqrt{\varepsilon_0 \mu_0}} \approx 2.998 \times 10^8\,\text{m/s}$$

Le onde EM piane nel vuoto sono **trasversali** ($\mathbf{E} \perp \mathbf{B} \perp \mathbf{k}$), in fase, con $E = cB$. Il flusso di energia per unità di area e tempo è descritto dal **Vettore di Poynting**:
$$\mathbf{S} = \frac{1}{\mu_0}(\mathbf{E} \times \mathbf{B}), \qquad I = \langle |\mathbf{S}| \rangle = \frac{1}{2}c\varepsilon_0 E_0^2 = \frac{E_0 B_0}{2\mu_0}$$
La pressione di radiazione vale $P_{\text{rad}} = I/c$ (assorbimento totale) oppure $2I/c$ (riflessione totale).

---

## 5. Ottica Geometrica e Ottica Ondulatoria

### 5.1 Ottica Geometrica ($\lambda \ll \text{dimensioni degli ostacoli}$)
- **Legge di Snell-Cartesio**: $n_1 \sin\theta_1 = n_2 \sin\theta_2$ (con $n = c/v$). Riflessione totale interna se $n_1 > n_2$ e $\theta_1 > \theta_c = \arcsin(n_2/n_1)$.
- **Equazione delle Lenti Sottili** (e specchi sferici):
  $$\frac{1}{p} + \frac{1}{q} = \frac{1}{f}, \qquad G = -\frac{q}{p}$$

### 5.2 Ottica Ondulatoria: Interferenza, Diffrazione e Polarizzazione
1. **Esperimento della Doppia Fenditura di Young** (fenditure a distanza $d$, schermo a distanza $L \gg d$):
   - Differenza di cammino ottico: $\Delta r = d\sin\theta$.
   - Massimi costruttivi: $d\sin\theta = m\lambda$ ($m \in \mathbb{Z}$); Minimi distruttivi: $d\sin\theta = \left(m+\frac{1}{2}\right)\lambda$.
   - Intensità: $I(\theta) = 4I_0 \cos^2\left(\frac{\pi d\sin\theta}{\lambda}\right)$.
2. **Diffrazione di Fraunhofer da Singola Fenditura** (larghezza $a$):
   - Minimi di diffrazione: $a\sin\theta = m\lambda$ ($m = \pm 1, \pm 2, \dots$).
   - Intensità: $I(\theta) = I_{\max}\left(\frac{\sin\beta}{\beta}\right)^2$, con $\beta = \frac{\pi a\sin\theta}{\lambda}$.
   - **Criterio di Rayleigh** (risoluzione di un'apertura circolare di diametro $D$): $\theta_{\min} \approx 1.22 \frac{\lambda}{D}$.
3. **Polarizzazione**:
   - **Legge di Malus**: luce linearmente polarizzata di intensità $I_0$ che attraversa un analizzatore orientato a un angolo $\theta$ emerge con intensità $I = I_0\cos^2\theta$.
   - **Angolo di Brewster**: luce riflessa completamente polarizzata parallelamente alla superficie quando $\tan\theta_B = n_2/n_1$.
