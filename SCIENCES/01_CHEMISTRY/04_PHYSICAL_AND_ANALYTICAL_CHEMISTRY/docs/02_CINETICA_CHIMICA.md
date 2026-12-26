# Capitolo 2 — Cinetica Chimica

Mentre la termodinamica stabilisce *se* una reazione è spontanea, la **cinetica chimica** determina *quanto velocemente* avviene e attraverso quale **meccanismo molecolare**.

---

## 1. Legge Cinetica, Ordini di Reazione e Tempo di Dimezzamento

Per una generica reazione $a\text{A} + b\text{B} \to c\text{C}$, la velocità è definita come:
$$v = -\frac{1}{a}\frac{d[\text{A}]}{dt} = -\frac{1}{b}\frac{d[\text{B}]}{dt} = +\frac{1}{c}\frac{d[\text{C}]}{dt}$$
La **legge cinetica empirica** assume spesso la forma $v = k[\text{A}]^\alpha[\text{B}]^\beta$, dove $\alpha$ e $\beta$ sono gli ordini parziali (determinati sperimentalmente, non necessariamente uguali ai coefficienti stechiometrici) e $n = \alpha + \beta$ è l'ordine globale.

### Tabella Comparativa degli Ordini Integrati (Reagente Unico $\text{A} \to \text{Prodotti}$)

| Ordine $n$ | Legge Differenziale | Legge Integrata | Grafico Lineare | Tempo di Dimezzamento $t_{1/2}$ | Unità di $k$ |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | $-\dfrac{d[\text{A}]}{dt} = k$ | $[\text{A}]_t = [\text{A}]_0 - kt$ | $[\text{A}]_t$ vs $t$ | $\dfrac{[\text{A}]_0}{2k}$ | $\text{M s}^{-1}$ |
| **1** | $-\dfrac{d[\text{A}]}{dt} = k[\text{A}]$ | $\ln[\text{A}]_t = \ln[\text{A}]_0 - kt$ | $\ln[\text{A}]_t$ vs $t$ | $\dfrac{\ln 2}{k} \approx \dfrac{0.693}{k}$ | $\text{s}^{-1}$ |
| **2** | $-\dfrac{d[\text{A}]}{dt} = k[\text{A}]^2$ | $\dfrac{1}{[\text{A}]_t} = \dfrac{1}{[\text{A}]_0} + kt$ | $\dfrac{1}{[\text{A}]_t}$ vs $t$ | $\dfrac{1}{k[\text{A}]_0}$ | $\text{M}^{-1}\text{ s}^{-1}$ |

> **Nota sul 1° Ordine**: il tempo di dimezzamento $t_{1/2} = (\ln 2)/k$ è **indipendente** dalla concentrazione iniziale $[\text{A}]_0$. Questo è il segno distintivo dei decadimenti radioattivi e delle reazioni unimolecolari pure.

### Reazioni di Secondo Ordine con Due Reagenti ($\text{A} + \text{B} \to \text{P}$)
Se $[\text{A}]_0 \neq [\text{B}]_0$ con $v = k[\text{A}][\text{B}]$:
$$\frac{1}{[\text{B}]_0 - [\text{A}]_0}\ln\left(\frac{[\text{A}]_0[\text{B}]_t}{[\text{B}]_0[\text{A}]_t}\right) = kt$$
Quando $[\text{B}]_0 \gg [\text{A}]_0$, $[\text{B}] \approx [\text{B}]_0$ rimane costante e si ottiene una cinetica di **pseudo-primo ordine** con $k_{\text{oss}} = k[\text{B}]_0$.

---

## 2. Dipendenza dalla Temperatura: Equazione di Arrhenius

Svante Arrhenius formulò la relazione empirica tra costante cinetica $k$ e temperatura assoluta $T$:
$$k(T) = A \exp\left(-\frac{E_a}{RT}\right)$$
dove:
- $A$ è il **fattore pre-esponenziale** (o fattore di frequenza, stesse unità di $k$), legato alla frequenza degli urti e al fattore sterico;
- $E_a$ è l'**energia di attivazione** ($\text{J mol}^{-1}$).

In forma logaritmica (linearizzata per il plot di Arrhenius $\ln k$ vs $1/T$):
$$\ln k = \ln A - \frac{E_a}{R}\cdot\frac{1}{T}, \qquad \ln\left(\frac{k_2}{k_1}\right) = -\frac{E_a}{R}\left(\frac{1}{T_2} - \frac{1}{T_1}\right)$$

---

## 3. Meccanismi Multistep e Approssimazione dello Stato Stazionario (SSA)

Una reazione complessa procede attraverso una sequenza di **stadi elementari** (unimolecolari, bimolecolari, raramente termolecolari), per i quali la molecolarità coincide con l'ordine cinetico.

### 3.1 Reazioni Consecutive e Approssimazione dello Stato Stazionario (SSA)
Consideriamo il meccanismo con un intermedio reattivo $\text{I}$:
$$\text{A} \xrightarrow{k_1} \text{I} \xrightarrow{k_2} \text{P}$$
Le equazioni differenziali esatte danno:
$$[\text{I}]_t = \frac{k_1}{k_2 - k_1}[\text{A}]_0\left(e^{-k_1 t} - e^{-k_2 t}\right)$$
Quando l'intermedio $\text{I}$ è altamente reattivo ($k_2 \gg k_1$), la sua concentrazione resta molto piccola e pressoché costante dopo un breve periodo di induzione. Si applica l'**Approssimazione dello Stato Stazionario (Steady-State Approximation, SSA)**:
$$\frac{d[\text{I}]}{dt} \approx 0$$

### 3.2 Meccanismo di Lindemann-Hinshelwood (Reazioni Unimolecolari in Fase Gas)
Come fa una molecola isolata $\text{A}$ a decomporsi con cinetica del 1° ordine?
1. Attivazione collisionale: $\text{A} + \text{M} \underset{k_{-1}}{\overset{k_1}{\rightleftharpoons}} \text{A}^* + \text{M}$
2. Decomposizione: $\text{A}^* \xrightarrow{k_2} \text{P}$

Applicando la SSA a $[\text{A}^*]$:
$$\frac{d[\text{A}^*]}{dt} = k_1[\text{A}][\text{M}] - k_{-1}[\text{A}^*][\text{M}] - k_2[\text{A}^*] = 0 \implies [\text{A}^*] = \frac{k_1[\text{A}][\text{M}]}{k_{-1}[\text{M}] + k_2}$$
La velocità di formazione del prodotto è quindi:
$$v = \frac{d[\text{P}]}{dt} = k_2[\text{A}^*] = \frac{k_1 k_2 [\text{A}][\text{M}]}{k_{-1}[\text{M}] + k_2}$$
- **Alta pressione** ($k_{-1}[\text{M}] \gg k_2$): $v \approx \frac{k_1 k_2}{k_{-1}}[\text{A}]$ (**1° ordine**).
- **Bassa pressione** ($k_{-1}[\text{M}] \ll k_2$): $v \approx k_1[\text{A}][\text{M}]$ (**2° ordine**, lo stadio lento diventa l'attivazione collisionale).

---

## 4. Teoria dello Stato di Transizione (Equazione di Eyring)

La **Teoria dello Stato di Transizione (TST)**, sviluppata da Eyring, Evans e Polanyi, descrive la reazione come passaggio attraverso un **complesso attivato** ($\text{X}^\ddagger$) posto al punto di sella della superficie di energia potenziale (PES), in quasi-equilibrio termodinamico con i reagenti:
$$\text{A} + \text{B} \rightleftharpoons \text{X}^\ddagger \longrightarrow \text{Prodotti}$$

```mermaid
flowchart LR
    R["Reagenti (A + B)"] -- "K‡ = exp(-ΔG‡/RT)" --> TS["Stato di Transizione (X‡)"]
    TS -- "ν = k_B T / h" --> P["Prodotti"]
```

La costante cinetica è data dall'**equazione di Eyring**:
$$k(T) = \kappa \frac{k_B T}{h} \exp\left(-\frac{\Delta^\ddagger G^\circ}{RT}\right) = \kappa \frac{k_B T}{h} \exp\left(\frac{\Delta^\ddagger S^\circ}{R}\right)\exp\left(-\frac{\Delta^\ddagger H^\circ}{RT}\right)$$
dove:
- $k_B = 1.3806 \times 10^{-23}\text{ J K}^{-1}$ è la costante di Boltzmann;
- $h = 6.6261 \times 10^{-34}\text{ J s}$ è la costante di Planck;
- $\kappa \in (0, 1]$ è il coefficiente di trasmissione (spesso assunto $\kappa = 1$);
- $\Delta^\ddagger H^\circ$ e $\Delta^\ddagger S^\circ$ sono l'**entalpia** e l'**entropia di attivazione**.

Linearizzando (plot di Eyring $\ln(k/T)$ vs $1/T$):
$$\ln\left(\frac{k}{T}\right) = -\frac{\Delta^\ddagger H^\circ}{R}\cdot\frac{1}{T} + \ln\left(\frac{\kappa k_B}{h}\right) + \frac{\Delta^\ddagger S^\circ}{R}$$

### Relazione tra Parametri di Arrhenius ed Eyring
- In soluzione (fase condensata): $E_a = \Delta^\ddagger H^\circ + RT$.
- In fase gas per reazioni bimolecolari ($\Delta^\ddagger n = -1$): $E_a = \Delta^\ddagger H^\circ + 2RT$.
- Segno di $\Delta^\ddagger S^\circ$: $\Delta^\ddagger S^\circ < 0$ indica un meccanismo **associativo** (stato di transizione più ordinato); $\Delta^\ddagger S^\circ > 0$ indica un meccanismo **dissociativo**.

---

## 5. Catalisi e Cinetica Enzimatica di Michaelis-Menten

Un **catalizzatore** accelera una reazione offrendo un percorso alternativo con energia di attivazione $E_a$ inferiore, senza alterare $\Delta_r G^\circ$ né la posizione dell'equilibrio $K_{\text{eq}}$.

### 5.1 Catalisi Eterogenea: Isoterma di Langmuir
L'adsorbimento chimico su una superficie omogenea (monostrato, siti equivalenti, nessuna interazione laterale) porta all'**isoterma di Langmuir**:
$$\theta = \frac{K P}{1 + K P}$$
dove $\theta$ è la frazione di siti occupati e $K = k_{\text{ads}} / k_{\text{des}}$. Se la reazione superficiale è lenta ($v = k\theta$):
- A basse $P$: $v \approx k K P$ (1° ordine).
- Ad alte $P$ (saturazione, $\theta \to 1$): $v \approx k$ (ordine zero).

### 5.2 Cinetica Enzimatica di Michaelis-Menten
Consideriamo il meccanismo enzimatico classico (Briggs-Haldane):
$$\text{E} + \text{S} \underset{k_{-1}}{\overset{k_1}{\rightleftharpoons}} \text{ES} \xrightarrow{k_2} \text{E} + \text{P}$$
Con la conservazione dell'enzima $[\text{E}]_0 = [\text{E}] + [\text{ES}]$ e la SSA su $[\text{ES}]$:
$$\frac{d[\text{ES}]}{dt} = k_1([\text{E}]_0 - [\text{ES}])[\text{S}] - (k_{-1} + k_2)[\text{ES}] = 0$$
Definendo la **costante di Michaelis** $K_M = \frac{k_{-1} + k_2}{k_1}$ e la velocità massima $V_{\max} = k_2 [\text{E}]_0 = k_{\text{cat}}[\text{E}]_0$:
$$v = \frac{V_{\max}[\text{S}]}{K_M + [\text{S}]}$$

- Per $[\text{S}] \ll K_M$: $v \approx \frac{V_{\max}}{K_M}[\text{S}]$ (1° ordine rispetto a $[\text{S}]$; $\frac{k_{\text{cat}}}{K_M}$ è l'**efficienza catalitica**).
- Per $[\text{S}] = K_M$: $v = V_{\max}/2$.
- Per $[\text{S}] \gg K_M$: $v \approx V_{\max}$ (ordine zero, enzima saturo).

Linearizzazione di **Lineweaver-Burk** (doppi reciproci):
$$\frac{1}{v} = \frac{K_M}{V_{\max}}\cdot\frac{1}{[\text{S}]} + \frac{1}{V_{\max}}$$

---

## 6. Esempio Numerico Svolto

**Problema**: Una reazione del primo ordine ha costante cinetica $k_1 = 2.5 \times 10^{-4}\text{ s}^{-1}$ a $300\text{ K}$ e $k_2 = 1.8 \times 10^{-3}\text{ s}^{-1}$ a $320\text{ K}$. Calcolare $E_a$, $A$, il tempo di dimezzamento a $300\text{ K}$ e $\Delta^\ddagger H^\circ$ a $310\text{ K}$ (in soluzione).

**Svolgimento:**
1. **Energia di attivazione $E_a$**:
$$\ln\left(\frac{1.8 \times 10^{-3}}{2.5 \times 10^{-4}}\right) = \ln(7.2) = 1.9741$$
$$\frac{1}{T_2} - \frac{1}{T_1} = \frac{1}{320} - \frac{1}{300} = -2.0833 \times 10^{-4}\text{ K}^{-1}$$
$$E_a = -\frac{8.3145 \times 1.9741}{-2.0833 \times 10^{-4}} = 78784\text{ J mol}^{-1} \approx 78.8\text{ kJ mol}^{-1}$$
2. **Fattore pre-esponenziale $A$**:
$$A = k_1 \exp\left(\frac{E_a}{RT_1}\right) = 2.5 \times 10^{-4} \cdot \exp\left(\frac{78784}{8.3145 \times 300}\right) = 2.5 \times 10^{-4} \cdot e^{31.585} \approx 1.30 \times 10^{10}\text{ s}^{-1}$$
3. **Tempo di dimezzamento a $300\text{ K}$**:
$$t_{1/2} = \frac{\ln 2}{k_1} = \frac{0.6931}{2.5 \times 10^{-4}} = 2773\text{ s} \approx 46.2\text{ min}$$
4. **Entalpia di attivazione $\Delta^\ddagger H^\circ$ a $310\text{ K}$**:
$$\Delta^\ddagger H^\circ = E_a - RT = 78.78 - (8.3145 \times 10^{-3} \times 310) = 76.2\text{ kJ mol}^{-1}$$
