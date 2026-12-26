# Capitolo 02 — Meccanica Classica

> **Corso**: 01 — Matematica per la Fisica e Fisica Classica  
> **Obiettivi**: Derivare e applicare le leggi di Newton, la dinamica nei sistemi non inerziali (forza di Coriolis), i teoremi di conservazione, gli urti, la dinamica del corpo rigido e la gravitazione universale.

---

## 1. Cinematica del Punto Materiale

La posizione $\mathbf{r}(t)$ determina velocità $\mathbf{v}(t) = \dot{\mathbf{r}}$ e accelerazione $\mathbf{a}(t) = \ddot{\mathbf{r}}$. In coordinate intrinseche (lungo la traiettoria di raggio di curvatura $\rho$):
$$\mathbf{a} = a_t \hat{\mathbf{u}}_t + a_n \hat{\mathbf{u}}_n = \frac{dv}{dt}\hat{\mathbf{u}}_t + \frac{v^2}{\rho}\hat{\mathbf{u}}_n$$
In coordinate polari piane $(r, \theta)$ con versori rotanti $\hat{\mathbf{u}}_r, \hat{\mathbf{u}}_\theta$ (dove $\dot{\hat{\mathbf{u}}}_r = \dot{\theta}\hat{\mathbf{u}}_\theta$ e $\dot{\hat{\mathbf{u}}}_\theta = -\dot{\theta}\hat{\mathbf{u}}_r$):
$$\mathbf{v} = \dot{r}\hat{\mathbf{u}}_r + r\dot{\theta}\hat{\mathbf{u}}_\theta, \qquad \mathbf{a} = (\ddot{r} - r\dot{\theta}^2)\hat{\mathbf{u}}_r + (r\ddot{\theta} + 2\dot{r}\dot{\theta})\hat{\mathbf{u}}_\theta$$

---

## 2. Leggi di Newton e Sistemi Non Inerziali

### 2.1 I Tre Principi della Dinamica
1. **Principio d'Inerzia**: Esistono sistemi di riferimento (detti *inerziali*) in cui un punto materiale soggetto a forza risultante nulla permane in quiete o in moto rettilineo uniforme.
2. **Legge Fondamentale**: $\mathbf{F}_{\text{tot}} = \frac{d\mathbf{p}}{dt}$, con quantità di moto $\mathbf{p} = m\mathbf{v}$. Per massa costante, $\mathbf{F} = m\mathbf{a}$.
3. **Principio di Azione e Reazione**: $\mathbf{F}_{12} = -\mathbf{F}_{21}$ (dirette lungo la congiungente nella forma forte).

### 2.2 Sistemi di Riferimento Non Inerziali e Forza di Coriolis
Consideriamo un sistema non inerziale $S'$ la cui origine ha accelerazione $\mathbf{A}_0$ rispetto a un sistema inerziale $S$ e che ruota con velocità angolare $\boldsymbol{\omega}(t)$. Dalla formula di Poisson $\left(\frac{d\mathbf{u}}{dt}\right)_S = \left(\frac{d\mathbf{u}}{dt}\right)_{S'} + \boldsymbol{\omega} \times \mathbf{u}$, derivando due volte $\mathbf{r} = \mathbf{R}_0 + \mathbf{r}'$:
$$\mathbf{a}_S = \mathbf{A}_0 + \mathbf{a}' + \dot{\boldsymbol{\omega}} \times \mathbf{r}' + 2\boldsymbol{\omega} \times \mathbf{v}' + \boldsymbol{\omega} \times (\boldsymbol{\omega} \times \mathbf{r}')$$
Moltiplicando per $m$, l'equazione del moto in $S'$ diventa $m\mathbf{a}' = \mathbf{F}_{\text{vere}} + \mathbf{F}_{\text{app}}$, con le **forze apparenti**:
$$\mathbf{F}_{\text{app}} = \underbrace{-m\mathbf{A}_0}_{\text{trascinamento trasl.}} \underbrace{- m\dot{\boldsymbol{\omega}} \times \mathbf{r}'}_{\text{Eulero}} \underbrace{- 2m\boldsymbol{\omega} \times \mathbf{v}'}_{\text{Coriolis}} \underbrace{- m\boldsymbol{\omega} \times (\boldsymbol{\omega} \times \mathbf{r}')}_{\text{Centrifuga}}$$

- **Effetto Coriolis sulla Terra**: nell'emisfero boreale ($\boldsymbol{\omega}$ uscente al Polo Nord), un corpo in moto orizzontale viene deviato verso **destra** (spiega la rotazione antioraria dei cicloni e la precessione del pendolo di Foucault con periodo $T = 24\,\text{h} / \sin\lambda$, dove $\lambda$ è la latitudine).

---

## 3. Lavoro, Energia, Impulso e Urti

### 3.1 Teorema dell'Energia Cinetica e Forze Conservative
Il lavoro elementare è $dW = \mathbf{F} \cdot d\mathbf{r}$. Integrando da $A$ a $B$:
$$W_{AB} = \int_A^B \mathbf{F} \cdot d\mathbf{r} = \Delta K = \frac{1}{2}mv_B^2 - \frac{1}{2}mv_A^2$$
Una forza è **conservativa** se $\nabla \times \mathbf{F} = \mathbf{0}$, ossia $\mathbf{F} = -\nabla U(\mathbf{r})$. In tal caso si conserva l'**energia meccanica totale** $E = K + U$. In presenza di forze non conservative (attriti), $\Delta E = W_{\text{nc}}$.

### 3.2 Impulso e Classificazione degli Urti
Il teorema dell'impulso stabilisce $\mathbf{J} = \int_{t_1}^{t_2} \mathbf{F}\,dt = \Delta \mathbf{p}$. In un urto fra corpi isolati (forze interne impulsive $\gg$ forze esterne), la quantità di moto totale $\mathbf{P}_{\text{tot}} = \sum m_i \mathbf{v}_i$ si **conserva sempre**.

| Tipo di Urto | Quantità di Moto $\mathbf{P}$ | Energia Cinetica $K$ | Coefficiente di Restituzione $e$ |
| :--- | :---: | :---: | :---: |
| **Elastico** | Conservata | Conservata | $e = 1$ |
| **Anelastico** | Conservata | Parzialmente dissipata | $0 < e < 1$ |
| **Completamente Anelastico** | Conservata | Massima dissipazione (corpi uniti) | $e = 0$ |

> **Esempio Svolto 2.1 (Urto Elastico 1D)**  
> Una particella di massa $m_1$ e velocità $v_1$ urta elasticamente una particella $m_2$ inizialmente ferma ($v_2 = 0$). Trovare le velocità finali $v'_1, v'_2$.  
> **Soluzione**:  
> Conservazione di $p$: $m_1(v_1 - v'_1) = m_2 v'_2$.  
> Conservazione di $K$: $m_1(v_1^2 - v'^2_1) = m_2 v'^2_2$. Dividendo la seconda per la prima si ottiene $v_1 + v'_1 = v'_2$. Sostituendo:
> $$v'_1 = \frac{m_1 - m_2}{m_1 + m_2}v_1, \qquad v'_2 = \frac{2m_1}{m_1 + m_2}v_1$$

---

## 4. Dinamica del Corpo Rigido e Momento d'Inerzia

Un corpo rigido è un sistema di punti a distanze mutue invariabili. Il suo moto generale si decompone (Teorema di Mozzi-Chasles) nella traslazione del centro di massa $\mathbf{R}_{\text{CM}} = \frac{1}{M}\sum m_i \mathbf{r}_i$ e in una rotazione attorno a un asse passante per il CM.

### 4.1 Equazioni Cardinali della Dinamica
1. **Prima Equazione Cardinale**: $\mathbf{F}_{\text{ext}} = \frac{d\mathbf{P}}{dt} = M\mathbf{a}_{\text{CM}}$.
2. **Seconda Equazione Cardinale** (rispetto a un polo fisso o al CM):
   $$\boldsymbol{\tau}_{\text{ext}} = \sum \mathbf{r}_i \times \mathbf{F}_{i,\text{ext}} = \frac{d\mathbf{L}}{dt}$$

### 4.2 Momento d'Inerzia e Teorema di Huygens-Steiner
Per rotazione attorno a un asse fisso $z$, $L_z = I_z \omega$ e $\tau_z = I_z \alpha$, dove il **momento d'inerzia** è:
$$I = \iiint_V r_\perp^2\,dm = \iiint_V \rho(\mathbf{r}) r_\perp^2\,dV$$
**Teorema di Huygens-Steiner (degli assi paralleli)**: il momento d'inerzia rispetto a un asse parallelo a uno passante per il CM a distanza $d$ è:
$$I = I_{\text{CM}} + M d^2$$
**Energia cinetica (Teorema di König)**:
$$K = \frac{1}{2}M v_{\text{CM}}^2 + \frac{1}{2}I_{\text{CM}}\omega^2$$
Nel **moto di puro rotolamento** senza strisciamento vale il vincolo cinematico $v_{\text{CM}} = \omega R$ (e $a_{\text{CM}} = \alpha R$).

| Corpo Omogeneo (massa $M$) | Asse di Rotazione (per il CM) | Momento d'Inerzia $I_{\text{CM}}$ |
| :--- | :--- | :---: |
| Sbarra sottile di lunghezza $L$ | Ortogonale alla sbarra | $\frac{1}{12}ML^2$ |
| Anello / Cilindro cavo (raggio $R$) | Asse di simmetria | $MR^2$ |
| Disco / Cilindro pieno (raggio $R$) | Asse di simmetria | $\frac{1}{2}MR^2$ |
| Sfera piena (raggio $R$) | Qualsiasi diametro | $\frac{2}{5}MR^2$ |
| Guscio sferico sottile (raggio $R$) | Qualsiasi diametro | $\frac{2}{3}MR^2$ |

Nel caso generale 3D, $\mathbf{L} = \mathbf{I}\boldsymbol{\omega}$ dove $\mathbf{I}$ è il **tensore d'inerzia** simmetrico ($I_{ij} = \int (r^2 \delta_{ij} - x_i x_j)\,dm$), sempre diagonalizzabile lungo gli **assi principali d'inerzia**.

---

## 5. Gravitazione Universale e Leggi di Keplero

La legge di gravitazione universale di Newton afferma che due masse $M$ e $m$ a distanza $r$ si attraggono con forza centrale e conservativa:
$$\mathbf{F}_g = -\frac{GMm}{r^2}\hat{\mathbf{u}}_r, \qquad U(r) = -\frac{GMm}{r} \quad (U(\infty) = 0)$$
dove $G = 6.674 \times 10^{-11}\,\text{N}\cdot\text{m}^2/\text{kg}^2$.

### 5.1 Riduzione al Problema a Un Corpo e Potenziale Efficace
Poiché la forza è centrale ($\boldsymbol{\tau} = \mathbf{r} \times \mathbf{F} = \mathbf{0}$), il momento angolare $\mathbf{L} = \mathbf{r} \times \mathbf{p}$ è costante: il moto è **piano** e la velocità areolare è costante:
$$\frac{dA}{dt} = \frac{1}{2}r^2\dot{\theta} = \frac{L}{2m} = \text{cost.} \quad \text{(2ª Legge di Keplero)}$$
L'energia totale si scrive come un moto 1D radiale nel **potenziale efficace** $U_{\text{eff}}(r)$:
$$E = \frac{1}{2}m\dot{r}^2 + \underbrace{\frac{L^2}{2mr^2} - \frac{GMm}{r}}_{U_{\text{eff}}(r)}$$

### 5.2 Orbite, Eccentricità e Velocità di Fuga
Risolvendo l'equazione dell'orbita (equazione di Binet) si ottengono le sezioni coniche $r(\theta) = \frac{p}{1 + e\cos\theta}$:
- $E < 0$ ($0 \le e < 1$): **orbita ellittica** (cerchio se $e=0$, **1ª Legge di Keplero**). Energia legata al semiasse maggiore $a$: $E = -\frac{GMm}{2a}$.
- $E = 0$ ($e = 1$): **orbita parabolica** (condizione di fuga). La **velocità di fuga** dalla superficie di raggio $R$ è:
  $$v_f = \sqrt{\frac{2GM}{R}}$$
- $E > 0$ ($e > 1$): **orbita iperbolica** (traiettoria non legata, scattering gravitazionale).
- **3ª Legge di Keplero**: per orbite chiuse di periodo $T$ e semiasse maggiore $a$:
  $$T^2 = \frac{4\pi^2}{GM} a^3$$
