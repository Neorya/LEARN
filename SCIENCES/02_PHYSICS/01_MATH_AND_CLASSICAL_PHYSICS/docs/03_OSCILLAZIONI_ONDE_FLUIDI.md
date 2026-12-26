# Capitolo 03 — Oscillazioni, Onde Meccaniche e Fluidi

> **Corso**: 01 — Matematica per la Fisica e Fisica Classica  
> **Obiettivi**: Analizzare l'oscillatore armonico semplice, smorzato e forzato (risonanza), l'equazione delle onde meccaniche, le onde stazionarie, l'effetto Doppler e le leggi della statica e dinamica dei fluidi (Stevino, Archimede, Continuità, Bernoulli).

---

## 1. Oscillazioni Armoniche, Smorzate e Forzate

### 1.1 Oscillatore Armonico Semplice (SHO)
Intorno a un minimo stabile di energia potenziale $U(x) \approx U(x_0) + \frac{1}{2}k(x-x_0)^2$ con $k = U''(x_0) > 0$, la forza di richiamo elastica $F = -kx$ produce l'equazione:
$$\ddot{x} + \omega_0^2 x = 0, \qquad \omega_0 = \sqrt{\frac{k}{m}}$$
Soluzione generale: $x(t) = A\cos(\omega_0 t + \varphi)$, con periodo $T = \frac{2\pi}{\omega_0}$ indipendente dall'ampiezza (isocronismo) ed energia meccanica totale $E = \frac{1}{2}kA^2 = \frac{1}{2}m\omega_0^2 A^2$.

### 1.2 Oscillatore Smorzato
Aggiungendo un attrito viscoso $F_v = -b\dot{x}$ e ponendo $2\gamma = b/m$:
$$\ddot{x} + 2\gamma \dot{x} + \omega_0^2 x = 0$$
- **Sottosmorzato** ($\gamma < \omega_0$): $x(t) = A_0 e^{-\gamma t}\cos(\omega_d t + \varphi)$, con pulsazione smorzata $\omega_d = \sqrt{\omega_0^2 - \gamma^2}$. L'energia decade come $E(t) \approx E_0 e^{-2\gamma t}$. Il **fattore di merito** (qualità) è $Q = \frac{\omega_0}{2\gamma}$.
- **Smorzamento critico** ($\gamma = \omega_0$): ritorno all'equilibrio più rapido possibile senza oscillazioni, $x(t) = (C_1 + C_2 t)e^{-\omega_0 t}$.
- **Sovrasmorzato** ($\gamma > \omega_0$): decadimento biesponenziale lento senza oscillazioni.

### 1.3 Oscillatore Forzato e Risonanza
Con una forzante periodica $F(t) = F_0\cos(\omega t)$:
$$\ddot{x} + 2\gamma\dot{x} + \omega_0^2 x = \frac{F_0}{m}\cos(\omega t)$$
Dopo il transitorio, il moto stazionario ha forma $x(t) = A(\omega)\cos(\omega t - \delta(\omega))$ con ampiezza e sfasamento:
$$A(\omega) = \frac{F_0 / m}{\sqrt{(\omega_0^2 - \omega^2)^2 + (2\gamma\omega)^2}}, \qquad \tan\delta(\omega) = \frac{2\gamma\omega}{\omega_0^2 - \omega^2}$$
- **Risonanza di ampiezza**: massima a $\omega_r = \sqrt{\omega_0^2 - 2\gamma^2}$.
- **Risonanza di potenza** (massimo trasferimento di energia dalla forzante): esattamente a $\omega = \omega_0$, dove $\delta = \pi/2$ e la larghezza a metà altezza (FWHM) della curva di potenza è $\Delta\omega = 2\gamma = \omega_0/Q$.

---

## 2. Onde Meccaniche e Acustica

### 2.1 Equazione di D'Alembert (Equazione delle Onde 1D)
Una corda tesa di tensione $T$ e densità lineare $\mu$ soggetta a piccoli spostamenti trasversali $y(x,t)$ soddisfa la PDE iperbolica:
$$\frac{\partial^2 y}{\partial t^2} = v^2 \frac{\partial^2 y}{\partial x^2}, \qquad v = \sqrt{\frac{T}{\mu}}$$
(Nei fluidi, le onde longitudinali acustiche si propagano con $v = \sqrt{B/\rho}$, dove $B$ è il modulo di compressibilità; nei gas ideali $v = \sqrt{\gamma RT/M}$).

La soluzione armonica progressiva è:
$$y(x,t) = A\cos(kx - \omega t + \varphi), \qquad k = \frac{2\pi}{\lambda}, \quad \omega = 2\pi f, \quad v_{\text{fase}} = \frac{\omega}{k} = \lambda f$$
In mezzi dispersivi $\omega = \omega(k)$, i pacchetti d'onda (e l'energia/informazione) si propagano alla **velocità di gruppo** $v_g = \frac{d\omega}{dk}$.

### 2.2 Onde Stazionarie e Modi Normali
Sovrapponendo due onde identiche contro-propaganti su una corda di lunghezza $L$ con estremi fissi ($y(0,t)=y(L,t)=0$):
$$y_n(x,t) = 2A\sin(k_n x)\cos(\omega_n t), \qquad \lambda_n = \frac{2L}{n}, \quad f_n = n\frac{v}{2L} \quad (n = 1, 2, 3, \dots)$$
Ogni modo $n$ possiede $n-1$ nodi interni e $n$ ventri.

### 2.3 Potenza, Intensità ed Effetto Doppler
La potenza media trasportata da un'onda su corda è $\langle P \rangle = \frac{1}{2}\mu v \omega^2 A^2$. Per onde sferiche tridimensionali l'intensità decresce come $I = \frac{\langle P \rangle}{4\pi r^2}$ (livello sonoro in decibel: $\beta = 10\log_{10}(I/I_0)$ con $I_0 = 10^{-12}\,\text{W/m}^2$).

**Effetto Doppler classico** (sorgente $S$ e osservatore $O$ in moto lungo la congiungente rispetto al mezzo):
$$f' = f \frac{v \pm v_O}{v \mp v_S}$$
(segni superiori per avvicinamento, inferiori per allontanamento).

---

## 3. Statica e Dinamica dei Fluidi

### 3.1 Statica dei Fluidi: Pascal, Stevino e Archimede
Un fluido ideale in quiete non sostiene sforzi di taglio; la pressione $P = dF_\perp/dS$ è uno scalare isotropo.
- **Legge di Stevino** (fluido incomprimibile di densità $\rho$ in campo gravitazionale uniforme $g$):
  $$\nabla P = \rho \mathbf{g} \implies P(h) = P_0 + \rho g h$$
- **Principio di Pascal**: una variazione di pressione applicata a un fluido confinato si trasmette inalterata in ogni punto e sulle pareti (torchio idraulico: $F_2/A_2 = F_1/A_1$).
- **Principio di Archimede**: un corpo immerso in un fluido riceve una spinta verso l'alto pari al peso del fluido spostato:
  $$F_A = \rho_{\text{fluido}} V_{\text{imm}} g$$

### 3.2 Dinamica dei Fluidi Ideali: Continuità e Teorema di Bernoulli
Un fluido ideale è **incomprimibile** ($\rho = \text{cost}$), **non viscoso** ($\eta = 0$) e in regime **stazionario** ($\partial_t \mathbf{v} = \mathbf{0}$) e **irrotazionale**.

1. **Equazione di Continuità** (conservazione della massa):
   $$\nabla \cdot (\rho \mathbf{v}) + \frac{\partial \rho}{\partial t} = 0 \;\xrightarrow{\text{staz., incomp.}}\; Q = A_1 v_1 = A_2 v_2 = \text{cost.}$$
   dove $Q$ è la portata volumetrica ($\text{m}^3/\text{s}$).

2. **Teorema di Bernoulli** (conservazione dell'energia per unità di volume lungo una linea di flusso):
   $$P + \frac{1}{2}\rho v^2 + \rho g z = \text{cost.}$$

```mermaid
flowchart LR
    A["Sezione Larga A1<br/>Velocità bassa v1<br/>Pressione alta P1"] --> B["Strettoia A2 < A1<br/>Velocità alta v2 > v1 (Continuità)<br/>Pressione bassa P2 < P1 (Bernoulli)"]
```

**Applicazioni classiche**:
- **Teorema di Torricelli**: velocità di efflusso da un piccolo foro a profondità $h$ sotto il pelo libero: $v = \sqrt{2gh}$.
- **Effetto Venturi**: misurazione della portata tramite caduta di pressione $\Delta P = \frac{1}{2}\rho(v_2^2 - v_1^2)$.
- **Portanza aerodinamica**: differenza di velocità fra dorso e ventre di un profilo alare genera una differenza di pressione netta.

### 3.3 Cenni sui Fluidi Reali (Viscosità e Numero di Reynolds)
Nei fluidi reali interviene la viscosità dinamica $\eta$. Il regime di moto (laminare vs turbolento) è determinato dal **Numero di Reynolds** adimensionale:
$$\text{Re} = \frac{\rho v D}{\eta}$$
In un condotto cilindrico di raggio $R$ e lunghezza $L$ in moto laminare ($\text{Re} \lesssim 2300$), vale la **Legge di Hagen-Poiseuille**:
$$Q = \frac{\pi R^4 \Delta P}{8\eta L}$$
(la dipendenza da $R^4$ è cruciale in emodinamica e ingegneria idraulica).
