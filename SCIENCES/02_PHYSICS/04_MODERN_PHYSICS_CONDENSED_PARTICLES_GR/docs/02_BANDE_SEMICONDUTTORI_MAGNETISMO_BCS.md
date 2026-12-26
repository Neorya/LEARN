# Capitolo 2 — Bande Elettroniche, Semiconduttori, Magnetismo e Superconduttività BCS

## 2.1 Dai Metalli Classici al Gas di Fermi: Drude e Sommerfeld

### Modello di Drude (1900)
Tratta gli elettroni di conduzione come un gas classico di particelle che subiscono urti elastici con tempo medio di rilassamento $\tau$. L'equazione del moto in presenza di un campo elettrico $\mathbf{E}$ è:

$$m \frac{d\mathbf{v}_d}{dt} + \frac{m}{\tau}\mathbf{v}_d = -e\mathbf{E}$$

A regime stazionario ($\frac{d\mathbf{v}_d}{dt} = 0$) si ottiene la legge di Ohm microscopica $\mathbf{J} = -ne\mathbf{v}_d = \sigma \mathbf{E}$ con conducibilità:

$$\sigma = \frac{n e^2 \tau}{m}, \qquad \mu = \frac{e\tau}{m} \text{ (mobilità)}$$

In presenza di un campo magnetico $\mathbf{B} = B\hat{\mathbf{z}}$ si osserva l'**effetto Hall**, con coefficiente di Hall $R_H = -\frac{1}{ne}$. Il modello di Drude spiega la **legge di Wiedemann-Franz** ($\frac{\kappa}{\sigma T} = L_0$), ma fallisce clamorosamente sul calore specifico elettronico (sovrastimato di un fattore $\sim 100$) e sul segno positivo di $R_H$ in alcuni metalli (es. Al, Be, Zn).

### Modello di Sommerfeld (1928)
Applica la statistica quantistica di **Fermi-Dirac** al gas di elettroni liberi in una scatola di volume $V$:

$$f(E) = \frac{1}{e^{(E - \mu_c)/(k_B T)} + 1}$$

A $T = 0$, tutti gli stati con $E \le E_F$ sono occupati e quelli con $E > E_F$ sono vuoti. Il vettore d'onda di Fermi $k_F$, l'energia di Fermi $E_F$ e la densità degli stati 3D $g(E)$ sono:

$$k_F = (3\pi^2 n)^{1/3}, \qquad E_F = \frac{\hbar^2 k_F^2}{2m}, \qquad g(E) = \frac{1}{2\pi^2}\left(\frac{2m}{\hbar^2}\right)^{3/2}\sqrt{E}$$

Poiché solo gli elettroni entro una fascia di ampiezza $\sim k_B T$ attorno a $E_F$ possono eccitarsi termicamente (per il principio di Pauli), il calore specifico elettronico è lineare in $T$:

$$C_{V,\text{el}} = \frac{\pi^2}{2} N k_B \frac{T}{T_F} = \gamma T, \qquad T_F = \frac{E_F}{k_B} \sim 10^4 - 10^5\text{ K}$$

A basse temperature, il calore specifico totale di un metallo segue $C_V(T) = \gamma T + \beta T^3$ (contributo elettronico + fononico di Debye).

---

## 2.2 Teorema di Bloch e Teoria delle Bande Elettroniche

In un cristallo reale gli elettroni si muovono in un potenziale periodico $U(\mathbf{r} + \mathbf{R}) = U(\mathbf{r})$.

### Teorema di Bloch
Gli autostati dell'Hamiltoniana $\hat{H} = -\frac{\hbar^2}{2m}\nabla^2 + U(\mathbf{r})$ hanno la forma di **onde di Bloch**:

$$\psi_{n\mathbf{k}}(\mathbf{r}) = e^{i\mathbf{k}\cdot\mathbf{r}} u_{n\mathbf{k}}(\mathbf{r}), \qquad u_{n\mathbf{k}}(\mathbf{r} + \mathbf{R}) = u_{n\mathbf{k}}(\mathbf{r})$$

dove $n$ è l'**indice di banda** e $\mathbf{k} \in \text{1BZ}$ è il vettore d'onda cristallino. Di conseguenza, $\psi_{n\mathbf{k}}(\mathbf{r}+\mathbf{R}) = e^{i\mathbf{k}\cdot\mathbf{R}}\psi_{n\mathbf{k}}(\mathbf{r})$.

### Origine dei Gap Energetici (Elettroni Quasi-Liberi & Tight-Binding)

1. **Modello degli elettroni quasi-liberi (NFE)**: vicino a un piano di Bragg ($\mathbf{k} \approx \frac{1}{2}\mathbf{G}$), due onde piane $e^{i\mathbf{k}\cdot\mathbf{r}}$ e $e^{i(\mathbf{k}-\mathbf{G})\cdot\mathbf{r}}$ sono degeneri. Il potenziale periodico $U_{\mathbf{G}}$ rimuove la degenerazione aprendo un **band gap**:
   $$E_g = 2 |U_{\mathbf{G}}|$$
   Le combinazioni stazionarie $\cos(\frac{1}{2}Gx)$ e $\sin(\frac{1}{2}Gx)$ concentrano la carica rispettivamente sui nuclei (energia minore) o tra i nuclei (energia maggiore).

2. **Modello di Kronig-Penney (1D)**: potenziale periodico a barriere rettangolari (o delta di Dirac $U(x) = \alpha \sum_n \delta(x - na)$). La condizione di quantizzazione è:
   $$\cos(ka) = \cos(qa) + P \frac{\sin(qa)}{qa}, \qquad q = \frac{\sqrt{2mE}}{\hbar}, \quad P = \frac{m\alpha a}{\hbar^2}$$
   Le bande permesse corrispondono agli intervalli in cui il membro destro è compreso tra $-1$ e $+1$.

3. **Modello Tight-Binding (LCAO)**: parte dagli orbitali atomici localizzati e introduce l'integrale di salto (*hopping*) $t$ tra primi vicini. Per un reticolo cubico semplice 3D:
   $$E(\mathbf{k}) = E_0 - 2t \big[\cos(k_x a) + \cos(k_y a) + \cos(k_z a)\big]$$

### Massa Efficace e Lacune
La dinamica semiclassica di un pacchetto d'onde di Bloch in un campo esterno $\mathbf{F}$ obbedisce a $\hbar\frac{d\mathbf{k}}{dt} = \mathbf{F}$, con velocità di gruppo $\mathbf{v}_g = \frac{1}{\hbar}\nabla_{\mathbf{k}} E(\mathbf{k})$ e **tensore di massa efficace**:

$$\left(\frac{1}{m^*}\right)_{ij} = \frac{1}{\hbar^2} \frac{\partial^2 E(\mathbf{k})}{\partial k_i \partial k_j}$$

In prossimità del massimo di una banda quasi piena, la curvatura è negativa ($m^* < 0$): è fisicamente equivalente descrivere gli stati mancanti come **lacune** (*holes*) con carica $+e$ e massa efficace positiva $m_h^* = -m_e^* > 0$.

```mermaid
graph TD
    subgraph Metallo
        M1["Banda di Conduzione (parzialmente piena)"]
        M2["Livello di Fermi E_F dentro la banda"]
    end
    subgraph Semiconduttore
        S1["Banda di Conduzione (vuota a T=0)"]
        S2["Gap E_g ~ 0.5 - 3.5 eV (E_F nel gap)"]
        S3["Banda di Valenza (piena a T=0)"]
        S1 --- S2 --- S3
    end
    subgraph Isolante
        I1["Banda di Conduzione"]
        I2["Gap E_g > 4 - 5 eV"]
        I3["Banda di Valenza"]
        I1 --- I2 --- I3
    end
```

---

## 2.3 Semiconduttori Intrinseci e Drogati

Un semiconduttore ha una banda di valenza (massimo $E_v$) separata dalla banda di conduzione (minimo $E_c$) da un gap $E_g = E_c - E_v$ moderato (es. Si: $1.12\text{ eV}$, Ge: $0.67\text{ eV}$, GaAs: $1.42\text{ eV}$, GaN: $3.4\text{ eV}$).
- **Gap diretto** (GaAs, GaN): minimo di $E_c$ e massimo di $E_v$ allo stesso $\mathbf{k}$ $\implies$ emissione/assorbimento ottico efficiente (LED, laser).
- **Gap indiretto** (Si, Ge): minimo di $E_c$ e massimo di $E_v$ a $\mathbf{k}$ diversi $\implies$ richiede un fonone per conservare il momento.

### Legge di Azione di Massa
Nell'approssimazione non degenere ($E_c - E_F \gg k_B T$ e $E_F - E_v \gg k_B T$), le concentrazioni di elettroni $n$ e lacune $p$ sono:

$$n = N_c e^{-(E_c - E_F)/(k_B T)}, \qquad p = N_v e^{-(E_F - E_v)/(k_B T)}$$

dove $N_{c,v} = 2\left(\frac{2\pi m_{e,h}^* k_B T}{h^2}\right)^{3/2}$. Il loro prodotto è indipendente dal drogaggio (**legge di azione di massa**):

$$n \cdot p = n_i^2 = N_c N_v e^{-E_g / (k_B T)}$$

Per un **semiconduttore intrinseco** ($n = p = n_i$), il livello di Fermi giace circa a metà gap:
$$E_{F,i} = \frac{E_c + E_v}{2} + \frac{3}{4} k_B T \ln\left(\frac{m_h^*}{m_e^*}\right)$$

### Drogaggio di Tipo n e di Tipo p
- **Tipo n (Donatori, es. P, As, Sb nel Si)**: atomi del gruppo V introducono livelli energetici $E_d$ appena sotto $E_c$ ($E_c - E_d \approx 0.045\text{ eV}$ nel Si). A temperatura ambiente tutti i donatori sono ionizzati: $n \approx N_d$, $p = n_i^2 / N_d$, e $E_F$ si sposta verso $E_c$.
- **Tipo p (Accettori, es. B, Al, Ga nel Si)**: atomi del gruppo III introducono livelli $E_a$ appena sopra $E_v$. A temperatura ambiente $p \approx N_a$, $n = n_i^2 / N_a$, e $E_F$ si sposta verso $E_v$.

---

## 2.4 Magnetismo nei Solidi

La risposta magnetica di un materiale è descritta dalla magnetizzazione $\mathbf{M} = \chi \mathbf{H}$ (suscettività magnetica $\chi$).

| Classe Magnetica | Segno e ordine di $\chi$ | Origine fisica | Legge di temperatura | Esempi |
| :--- | :---: | :--- | :--- | :--- |
| **Diamagnetismo** | $\chi < 0$ ($-10^{-5}$) | Correnti indotte di Larmor (presente in tutta la materia) | Indipendente da $T$ | Bi, Cu, Au, $\text{H}_2\text{O}$ |
| **Paramagnetismo** | $\chi > 0$ ($10^{-5} - 10^{-3}$) | Dipoli permanenti non interagenti (Curie) o elettroni liberi (Pauli) | $\chi = \frac{C}{T}$ (Curie) | Al, $\text{O}_2$, sali di terre rare |
| **Ferromagnetismo** | $\chi \gg 0$ ($10^2 - 10^6$) | Interazione di scambio quantistica ($J > 0$) | $\chi = \frac{C}{T - T_C}$ per $T > T_C$ (Curie-Weiss) | Fe, Co, Ni, Gd |
| **Antiferromagnetismo** | $\chi > 0$ (piccola) | Scambio antiparallelo ($J < 0$) su due sottoreticoli | Picco alla temperatura di Néel $T_N$ | MnO, Cr, $\text{Fe}_2\text{O}_3$ |

### Interazione di Scambio, Modello di Heisenberg e Modello di Ising
Il ferromagnetismo non deriva dall'interazione dipolo-dipolo magnetica (troppo debole di 3 ordini di grandezza), bensì dal principio di esclusione di Pauli combinato con la repulsione coulombiana (**integrale di scambio** $J_{ij}$):

$$\hat{H}_{\text{Heisenberg}} = -\sum_{\langle i,j \rangle} J_{ij} \hat{\mathbf{S}}_i \cdot \hat{\mathbf{S}}_j - g\mu_B \mathbf{B} \cdot \sum_i \hat{\mathbf{S}}_i$$

Nel limite di forte anisotropia uniassiale ($\hat{S}_i^z \to s_i = \pm 1$) si ottiene il **modello di Ising**:

$$H_{\text{Ising}} = -J \sum_{\langle i,j \rangle} s_i s_j - h \sum_i s_i$$

In campo medio, la magnetizzazione spontanea soddisfa l'equazione autoconsistente $m = \tanh\left(\frac{z J m}{k_B T}\right)$, che prevede una transizione di fase del secondo ordine alla temperatura critica $T_C = \frac{zJ}{k_B}$.

---

## 2.5 Superconduttività e Teoria BCS

Sotto una temperatura critica $T_c$, molti metalli e leghe entrano in uno stato macroscopico quantistico caratterizzato da:
1. **Resistività elettrica esattamente nulla** ($\rho = 0$, correnti persistenti).
2. **Effetto Meissner-Ochsenfeld**: espulsione attiva del campo magnetico dall'interno del materiale ($\mathbf{B} = 0$, diamagnetismo perfetto $\chi = -1$) oltre la profondità di penetrazione di London $\lambda_L = \sqrt{\frac{m}{\mu_0 n_s e^2}}$.

### Tipi di Superconduttori
- **Tipo I** (Pb, Hg, Al): un solo campo critico $H_c(T) \approx H_c(0)\left[1 - (T/T_c)^2\right]$; transizione brusca allo stato normale.
- **Tipo II** (NbTi, $\text{Nb}_3\text{Sn}$, cuprati YBCO ad alta $T_c$): tra $H_{c1}$ e $H_{c2}$ si instaura uno **stato misto** (reticolo di vortici di Abrikosov), ciascuno portatore di un **quanto di flusso magnetico**:
  $$\Phi_0 = \frac{h}{2e} \approx 2.067 \times 10^{-15}\text{ Wb}$$

### Teoria BCS (Bardeen, Cooper, Schrieffer — 1957)
Nonostante la repulsione coulombiana, lo scambio di **fononi virtuali** tra due elettroni vicino alla superficie di Fermi genera un'interazione effettiva attrattiva. Due elettroni con momenti e spin opposti $(\mathbf{k}\uparrow, -\mathbf{k}\downarrow)$ formano uno stato legato chiamato **coppia di Cooper** (bosone composito con spin $0$ e carica $-2e$).

Le coppie di Cooper condensano in un unico stato quantistico coerente macroscopico $\Psi(\mathbf{r}) = \sqrt{n_s} e^{i\phi(\mathbf{r})}$, aprendo un **gap superconduttivo** $\Delta(T)$ attorno a $E_F$:

$$\Delta(0) = 1.764\, k_B T_c, \qquad k_B T_c = 1.13\, \hbar\omega_D e^{-\frac{1}{N(E_F) V_0}}$$

Per rompere una coppia di Cooper occorre un'energia minima pari a $2\Delta(T)$ (spiegando l'assenza di dissipazione per scattering deboli).

### Effetto Josephson
Separando due superconduttori con una sottile barriera isolante (giunzione SIS), le coppie di Cooper attraversano la barriera per effetto tunnel:
- **Effetto Josephson DC**: scorre una supercorrente senza tensione applicata $I = I_c \sin(\Delta\phi)$.
- **Effetto Josephson AC**: una tensione continua $V$ genera una corrente oscillante alla frequenza $f_J = \frac{2eV}{h} \approx 483.6\text{ GHz/mV}$.

---

## 2.6 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Sensori ad Effetto Hall e Magnetometri**: i sensori Hall integrati nei motori BLDC, negli encoder rotativi e nelle bussole IoT sfruttano direttamente la tensione di Hall $V_H = \frac{I B}{n e d}$ in semiconduttori drogati (GaAs, InSb) ad alta mobilità.
- **SQUID e Quantum Computing**: i magnetometri SQUID (*Superconducting Quantum Interference Device*) usano due giunzioni Josephson in parallelo per rilevare campi fino a $10^{-15}\text{ T}$ (magnetoencefalografia). I qubit superconduttori (*transmon*) sono circuiti risonanti LC non lineari basati su giunzioni Josephson.

### Computer Graphics
- **Rendering Fisicamente Basato (PBR) dei Metalli**: il modello di Drude esteso in frequenza fornisce la funzione dielettrica complessa dei metalli $\varepsilon(\omega) = 1 - \frac{\omega_p^2}{\omega^2 + i\omega/\tau}$ (con frequenza di plasma $\omega_p = \sqrt{\frac{ne^2}{\varepsilon_0 m}}$). Da questa derivano l'indice di rifrazione complesso $\tilde{n} = n + i\kappa$ e le equazioni di Fresnel per i conduttori che determinano il colore riflesso dell'oro, del rame e dell'argento nei motori di ray-tracing.
