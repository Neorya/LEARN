# Capitolo 1 — Fisica dello Stato Solido: Reticoli Cristallini, Spazio Reciproco e Fononi

## 1.1 Reticoli di Bravais e Struttura Cristallina

Un **cristallo ideale** è costituito dalla ripetizione periodica nello spazio di un'unità strutturale identica. Matematicamente si separa la geometria periodica (**reticolo di Bravais**) dal contenuto fisico (**base**):

$$\text{Cristallo} = \text{Reticolo di Bravais} + \text{Base}$$

Un **reticolo di Bravais** tridimensionale è l'insieme infinito di punti generati da combinazioni lineari intere di tre vettori primitivi non complanari $\mathbf{a}_1, \mathbf{a}_2, \mathbf{a}_3$:

$$\mathbf{R} = n_1 \mathbf{a}_1 + n_2 \mathbf{a}_2 + n_3 \mathbf{a}_3, \qquad n_1, n_2, n_3 \in \mathbb{Z}$$

Ogni punto del reticolo ha esattamente lo stesso intorno e lo stesso orientamento geometrico.

### Celle Primitive, Convenzionali e di Wigner-Seitz

- **Cella primitiva**: regione di spazio di volume minimo $\Omega_c = |\mathbf{a}_1 \cdot (\mathbf{a}_2 \times \mathbf{a}_3)|$ che, traslata lungo tutti i vettori $\mathbf{R}$, riempie lo spazio senza vuoti né sovrapposizioni. Contiene esattamente **1 punto reticolare**.
- **Cella convenzionale**: cella scelta per rendere manifesta la simmetria del cristallo (es. cubo di lato $a$), che può contenere più di un punto reticolare.
- **Cella di Wigner-Seitz**: cella primitiva costruita geometricamente come l'insieme dei punti dello spazio più vicini a un dato punto reticolare che a qualsiasi altro. Si ottiene tracciando i piani perpendicolari ai segmenti che congiungono il punto scelto ai suoi vicini nei rispettivi punti medi.

### I 7 Sistemi Cristallini e i 14 Reticoli di Bravais in 3D

| Sistema Cristallino | Condizioni sui lati e angoli | Reticoli di Bravais | Esempi fisici |
| :--- | :--- | :--- | :--- |
| **Triclino** | $a \neq b \neq c$, $\alpha \neq \beta \neq \gamma$ | P (1) | $\text{K}_2\text{Cr}_2\text{O}_7$ |
| **Monoclino** | $a \neq b \neq c$, $\alpha = \gamma = 90^\circ \neq \beta$ | P, C (2) | Gesso ($\text{CaSO}_4 \cdot 2\text{H}_2\text{O}$) |
| **Ortorombico** | $a \neq b \neq c$, $\alpha = \beta = \gamma = 90^\circ$ | P, C, I, F (4) | Zolfo rombico, $\text{BaSO}_4$ |
| **Tetragonale** | $a = b \neq c$, $\alpha = \beta = \gamma = 90^\circ$ | P, I (2) | $\text{TiO}_2$ (rutilo), Sn bianco |
| **Trigonale (Romboedrico)** | $a = b = c$, $\alpha = \beta = \gamma \neq 90^\circ$ | R (1) | Quarzo ($\text{SiO}_2$), Calcite |
| **Esagonale** | $a = b \neq c$, $\alpha = \beta = 90^\circ, \gamma = 120^\circ$ | P (1) | Grafite, Zn, Mg (HCP) |
| **Cubico** | $a = b = c$, $\alpha = \beta = \gamma = 90^\circ$ | P (SC), I (BCC), F (FCC) (3) | Po (SC), Fe/W (BCC), Cu/Al/Au (FCC) |

#### Confronto dei Reticoli Cubici Principali

| Parametro | Cubico Semplice (SC) | Cubico a Corpo Centrato (BCC) | Cubico a Facce Centrate (FCC) | Diamante (FCC + base di 2 atomi) |
| :--- | :---: | :---: | :---: | :---: |
| Punti per cella convenzionale | $1$ | $2$ | $4$ | $8$ atomi |
| Numero di coordinazione ($z$) | $6$ | $8$ | $12$ | $4$ |
| Distanza primi vicini | $a$ | $\frac{\sqrt{3}}{2}a$ | $\frac{\sqrt{2}}{2}a$ | $\frac{\sqrt{3}}{4}a$ |
| Fattore di impacchettamento (APF) | $\frac{\pi}{6} \approx 0.524$ | $\frac{\sqrt{3}\pi}{8} \approx 0.680$ | $\frac{\sqrt{2}\pi}{6} \approx 0.740$ | $\frac{\sqrt{3}\pi}{16} \approx 0.340$ |
| Reticolo reciproco | SC | FCC | BCC | BCC (con fattore di struttura) |

> **Nota sulla struttura del silicio e del diamante**: il Silicio (Si), il Germanio (Ge) e il Carbonio (diamante) hanno un reticolo di Bravais **FCC** con una base di due atomi identici posti in $(0,0,0)$ e $\left(\frac{a}{4}, \frac{a}{4}, \frac{a}{4}\right)$. Se i due atomi sono diversi (es. GaAs, InP, SiC), si parla di struttura **blenda di zinco** (*zincblende*).

---

## 1.2 Spazio Reciproco e Zone di Brillouin

Ogni funzione periodica sul reticolo diretto, come la densità elettronica $n(\mathbf{r} + \mathbf{R}) = n(\mathbf{r})$ o il potenziale cristallino $U(\mathbf{r} + \mathbf{R}) = U(\mathbf{r})$, può essere sviluppata in serie di Fourier tridimensionale:

$$n(\mathbf{r}) = \sum_{\mathbf{G}} n_{\mathbf{G}} e^{i \mathbf{G} \cdot \mathbf{r}}$$

I vettori d'onda $\mathbf{G}$ ammessi dalla periodicità soddisfano la condizione:

$$e^{i \mathbf{G} \cdot \mathbf{R}} = 1 \iff \mathbf{G} \cdot \mathbf{R} = 2\pi m \quad (m \in \mathbb{Z})$$

L'insieme di tali vettori forma il **reticolo reciproco**, generato dai vettori primitivi $\mathbf{b}_1, \mathbf{b}_2, \mathbf{b}_3$:

$$\mathbf{b}_1 = 2\pi \frac{\mathbf{a}_2 \times \mathbf{a}_3}{\mathbf{a}_1 \cdot (\mathbf{a}_2 \times \mathbf{a}_3)}, \qquad \mathbf{b}_2 = 2\pi \frac{\mathbf{a}_3 \times \mathbf{a}_1}{\mathbf{a}_1 \cdot (\mathbf{a}_2 \times \mathbf{a}_3)}, \qquad \mathbf{b}_3 = 2\pi \frac{\mathbf{a}_1 \times \mathbf{a}_2}{\mathbf{a}_1 \cdot (\mathbf{a}_2 \times \mathbf{a}_3)}$$

Essi soddisfano la relazione di ortogonalità $\mathbf{a}_i \cdot \mathbf{b}_j = 2\pi \delta_{ij}$. Il volume della cella primitiva reciproca è $\Omega_{BZ} = \frac{(2\pi)^3}{\Omega_c}$.

### Indici di Miller e Piani Cristallini

Un vettore del reticolo reciproco $\mathbf{G}_{hkl} = h\mathbf{b}_1 + k\mathbf{b}_2 + l\mathbf{b}_3$ (con $h, k, l$ interi privi di fattori comuni) è perpendicolare alla famiglia di piani reticolari identificati dagli **indici di Miller** $(hkl)$. La distanza interplanare tra due piani consecutivi della famiglia $(hkl)$ è:

$$d_{hkl} = \frac{2\pi}{|\mathbf{G}_{hkl}|}$$

Per un reticolo cubico di parametro $a$:

$$d_{hkl} = \frac{a}{\sqrt{h^2 + k^2 + l^2}}$$

### Prima Zona di Brillouin (1BZ)

La **Prima Zona di Brillouin** è la cella di Wigner-Seitz del reticolo reciproco. Ogni stato ondulatorio (elettrone o fonone) con vettore d'onda $\mathbf{k}$ arbitrario è fisicamente equivalente a uno stato $\mathbf{k}' = \mathbf{k} - \mathbf{G}$ appartenente alla 1BZ. I bordi della 1BZ sono definiti dai **piani di Bragg**:

$$\mathbf{k} \cdot \hat{\mathbf{G}} = \frac{1}{2} |\mathbf{G}| \iff 2\mathbf{k} \cdot \mathbf{G} = G^2$$

```mermaid
graph LR
    A["Reticolo Diretto (r, a1, a2, a3)"] -->|"Trasformata di Fourier"| B["Reticolo Reciproco (k, b1, b2, b3)"]
    B -->|"Cella di Wigner-Seitz"| C["Prima Zona di Brillouin (1BZ)"]
    C -->|"Bordi: 2 k·G = G²"| D["Diffrazione di Bragg & Gap di Banda"]
```

---

## 1.3 Diffrazione di Bragg, Condizione di Laue e Fattore di Struttura

Per sondare la struttura atomica di un cristallo occorrono radiazioni con lunghezza d'onda $\lambda \sim 1\text{ \AA} = 10^{-10}\text{ m}$ (raggi X con $E \sim 10\text{ keV}$, neutroni termici o elettroni accelerati).

### Legge di Bragg e Formulazione di Laue

Considerando la riflessione speculare su piani paralleli separati da $d_{hkl}$, l'interferenza costruttiva richiede che la differenza di cammino ottico sia un multiplo intero di $\lambda$:

$$2 d_{hkl} \sin\theta = n \lambda \qquad (n \in \mathbb{N}^+)$$

Nella formulazione vettoriale di **von Laue**, per uno scattering elastico ($|\mathbf{k}| = |\mathbf{k}'|$) il vettore di scattering $\Delta\mathbf{k} = \mathbf{k}' - \mathbf{k}$ deve appartenere al reticolo reciproco:

$$\Delta\mathbf{k} = \mathbf{k}' - \mathbf{k} = \mathbf{G}$$

Elevando al quadrato $|\mathbf{k} + \mathbf{G}|^2 = |\mathbf{k}|^2$ si ottiene $2\mathbf{k} \cdot \mathbf{G} + G^2 = 0$, che è esattamente equivalente alla legge di Bragg. La **sfera di Ewald** fornisce la costruzione geometrica immediata di tutti i picchi di diffrazione osservabili.

### Fattore di Struttura Geometrico

Quando la cella convenzionale contiene una base di $N_b$ atomi nelle posizioni $\mathbf{d}_j$ con fattori di forma atomici $f_j(\mathbf{G})$, l'ampiezza dell'onda diffratta è proporzionale al **fattore di struttura**:

$$S(\mathbf{G}) = \sum_{j=1}^{N_b} f_j(\mathbf{G}) e^{-i \mathbf{G} \cdot \mathbf{d}_j}$$

L'intensità diffratta è $I(\mathbf{G}) \propto |S(\mathbf{G})|^2$. Le **regole di estinzione sistematica** derivano dall'annullamento di $S(\mathbf{G})$:
- **BCC** (base $(0,0,0)$ e $(\frac{1}{2},\frac{1}{2},\frac{1}{2})$): $S_{hkl} = f [1 + e^{-i\pi(h+k+l)}]$. Riflessione permessa solo se $h+k+l$ è **pari**.
- **FCC**: $S_{hkl} = f [1 + e^{-i\pi(h+k)} + e^{-i\pi(k+l)} + e^{-i\pi(l+h)}]$. Riflessione permessa solo se $h, k, l$ sono **tutti pari o tutti dispari**.
- **Diamante**: stesse regole dell'FCC, ma se $h, k, l$ sono tutti pari, occorre inoltre che $h+k+l = 4m$ (es. il picco $(200)$ è estinto).

---

## 1.4 Dinamica Reticolare e Fononi

Gli atomi in un cristallo non sono fissi ma oscillano attorno alle loro posizioni di equilibrio. Nell'**approssimazione armonica**, espandendo l'energia potenziale fino al secondo ordine negli spostamenti $u_n$, si ottengono modi normali collettivi i cui quanti di energia sono i **fononi** (bosoni con energia $\hbar\omega(\mathbf{k})$ e quasi-impulso $\hbar\mathbf{k}$).

### Catena Monoatomica 1D

Consideriamo una catena lineare di atomi di massa $M$, passo reticolare $a$ e costante elastica $K$ tra primi vicini. L'equazione del moto per l'$n$-esimo atomo è:

$$M \ddot{u}_n = K (u_{n+1} - 2u_n + u_{n-1})$$

Sostituendo un'onda piana $u_n(t) = A e^{i(kna - \omega t)}$ si ricava la **relazione di dispersione**:

$$\omega(k) = 2 \sqrt{\frac{K}{M}} \left| \sin\left(\frac{ka}{2}\right) \right|, \qquad k \in \left[-\frac{\pi}{a}, \frac{\pi}{a}\right]$$

- Per $k \to 0$ (limite di grandi lunghezze d'onda): $\omega(k) \approx a\sqrt{\frac{K}{M}} |k| = v_s |k|$, dove $v_s$ è la velocità del suono nel solido.
- Al bordo della 1BZ ($k = \pm \frac{\pi}{a}$): la velocità di gruppo $v_g = \frac{d\omega}{dk} = 0$. L'onda è stazionaria (riflessione di Bragg dei fononi).

### Catena Biatomica 1D: Rami Acustici e Ottici

Con due masse diverse $M_1 > M_2$ per cella primitiva (di passo $a$), le equazioni accoppiate generano **due rami di dispersione**:

$$\omega_{\pm}^2(k) = K \left(\frac{1}{M_1} + \frac{1}{M_2}\right) \pm K \sqrt{\left(\frac{1}{M_1} + \frac{1}{M_2}\right)^2 - \frac{4}{M_1 M_2}\sin^2\left(\frac{ka}{2}\right)}$$

1. **Ramo Acustico ($\omega_-$)**: per $k \to 0$, $\omega_- \to 0$; gli atomi adiacenti oscillano **in fase**.
2. **Ramo Ottico ($\omega_+$)**: per $k \to 0$, $\omega_+(0) = \sqrt{2K\left(\frac{1}{M_1} + \frac{1}{M_2}\right)}$; gli atomi nella cella oscillano **in controfase**. Nei cristalli ionici (es. NaCl) ciò genera un momento di dipolo oscillante che interagisce fortemente con la radiazione infrarossa (da cui il nome "ottico").
3. **Band Gap fononico**: tra $\omega_-(\pi/a) = \sqrt{2K/M_1}$ e $\omega_+(\pi/a) = \sqrt{2K/M_2}$ non esistono modi propaganti.

In 3D, un cristallo con $p$ atomi per cella primitiva possiede $3p$ rami fononici: **3 rami acustici** (1 longitudinale LA, 2 trasversali TA) e **$3p - 3$ rami ottici** (LO, TO).

### Calore Specifico Reticolare: Modelli di Einstein e Debye

Classicamente, la legge di Dulong-Petit prevede un calore specifico molare costante $C_V = 3 R = 3 N_A k_B$, ma sperimentalmente $C_V \to 0$ per $T \to 0$.

- **Modello di Einstein (1907)**: tratta gli $N$ atomi come $3N$ oscillatori armonici indipendenti alla stessa frequenza $\omega_E$:
  $$C_V^{\text{Einstein}}(T) = 3 N k_B \left(\frac{\Theta_E}{T}\right)^2 \frac{e^{\Theta_E / T}}{(e^{\Theta_E / T} - 1)^2}, \qquad \Theta_E = \frac{\hbar\omega_E}{k_B}$$
  Spiega la caduta di $C_V$ a basse $T$, ma decade esponenzialmente troppo in fretta ($e^{-\Theta_E/T}$), perché ignora i modi acustici a bassa frequenza.

- **Modello di Debye (1912)**: assume una dispersione acustica lineare $\omega = v_s k$ fino a una frequenza di taglio $\omega_D$ scelta in modo che il numero totale di modi sia $3N$:
  $$\omega_D = v_s \left(6\pi^2 \frac{N}{V}\right)^{1/3}, \qquad \Theta_D = \frac{\hbar\omega_D}{k_B}$$
  L'energia interna è $U = 9 N k_B T \left(\frac{T}{\Theta_D}\right)^3 \int_0^{\Theta_D/T} \frac{x^3}{e^x - 1}\,dx$.
  - Per $T \gg \Theta_D$: si recupera Dulong-Petit ($C_V \to 3 N k_B$).
  - Per $T \ll \Theta_D$: si ottiene la celebre **legge $T^3$ di Debye**, in eccellente accordo con gli esperimenti:
    $$C_V(T) \approx \frac{12\pi^4}{5} N k_B \left(\frac{T}{\Theta_D}\right)^3$$

---

## 1.5 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Risonatori al Quarzo (XTAL) e MEMS**: ogni microcontrollore (ARM Cortex-M, ESP32, STM32) sincronizza il proprio clock tramite l'effetto piezoelettrico del cristallo trigonale di $\text{SiO}_2$. Il taglio cristallografico (es. *AT-cut*, definito da specifici indici di Miller) minimizza la deriva in frequenza rispetto alla temperatura controllando l'accoppiamento dei modi fononici elastici.
- **Gestione termica di SoC e Power Electronics**: la conducibilità termica $\kappa = \frac{1}{3} C_V v_s \ell_{\text{ph}}$ negli isolanti (come i substrati di AlN, SiC o diamante sintetico usati nei moduli IGBT/GaN) è dominata dal cammino libero medio dei fononi $\ell_{\text{ph}}$, limitato dallo *scattering Umklapp* ($\mathbf{k}_1 + \mathbf{k}_2 = \mathbf{k}_3 + \mathbf{G}$).

### Computer Graphics
- **Shader di Iridescenza e Diffrazione**: le microstrutture periodiche naturali (ali di farfalla *Morpho*, opali, CD/DVD) diffrangono la luce visibile secondo la legge di Bragg. Nei motori PBR (*Physically Based Rendering*) si implementano BRDF diffrattive calcolando lo spazio reciproco della micro-geometria superficiale tramite FFT 2D.
- **Visualizzazione Cristallografica 3D**: il rendering interattivo di reticoli di Bravais, celle di Wigner-Seitz e superfici di Fermi sfrutta istanziamento GPU (*GPU instancing*) e mesh poliedriche costruite tramite tassellazione di Voronoi nello spazio diretto e reciproco.
