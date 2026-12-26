# Esame ed Esercizi Svolti — Fisica Moderna (Stato Solido, Particelle/QFT, Relatività Generale)

Raccolta di **15 esercizi e problemi d'esame** di livello universitario con svolgimento passo-passo. Clicca su **"Mostra soluzione"** per verificare il procedimento e il risultato finale.

---

## Parte I — Fisica dello Stato Solido, Bande, Magnetismo e Superconduttività

### Esercizio 1 — Diffrazione di Bragg su un cristallo FCC
Il rame (Cu) cristallizza in un reticolo cubico a facce centrate (FCC) con parametro reticolare $a = 3.61\text{ \AA}$. Un fascio di raggi X monocromatici con $\lambda = 1.54\text{ \AA}$ (linea Cu $K_\alpha$) incide su una polvere di rame. Calcolare l'angolo di Bragg $\theta$ per il primo picco di diffrazione consentito.

<details>
<summary>Mostra soluzione</summary>

1. **Regole di estinzione FCC**: sono permessi solo i piani $(hkl)$ con indici tutti pari o tutti dispari. Il piano con il valore minimo di $h^2 + k^2 + l^2$ è $(111)$ (poiché $1^2+1^2+1^2 = 3$; il piano $(100)$ ha indici misti ed è estinto).
2. **Distanza interplanare**:
   $$d_{111} = \frac{a}{\sqrt{1^2+1^2+1^2}} = \frac{3.61}{\sqrt{3}} \approx 2.084\text{ \AA}$$
3. **Legge di Bragg** ($n = 1$):
   $$\sin\theta = \frac{\lambda}{2 d_{111}} = \frac{1.54}{2 \times 2.084} \approx 0.3695 \implies \theta \approx 21.68^\circ$$
   L'angolo di diffrazione misurato al diffrattometro è $2\theta \approx 43.37^\circ$.
</details>

---

### Esercizio 2 — Dispersione fononica di una catena biatomica
Una catena 1D biatomica ha masse $M_1 = 2m$, $M_2 = m$, passo della cella primitiva $a$ e costante elastica $K$. Determinare le frequenze angolari al centro ($k = 0$) e al bordo ($k = \pi/a$) della Prima Zona di Brillouin e l'ampiezza del gap fononico.

<details>
<summary>Mostra soluzione</summary>

La relazione di dispersione è:
$$\omega_\pm^2(k) = K\left(\frac{1}{M_1} + \frac{1}{M_2}\right) \pm K\sqrt{\left(\frac{1}{M_1} + \frac{1}{M_2}\right)^2 - \frac{4}{M_1 M_2}\sin^2\left(\frac{ka}{2}\right)}$$

- **Al centro ($k = 0$)**: $\sin(0) = 0$:
  - Ramo acustico: $\omega_-(0) = 0$.
  - Ramo ottico: $\omega_+(0) = \sqrt{2K\left(\frac{1}{2m} + \frac{1}{m}\right)} = \sqrt{\frac{3K}{m}}$.
- **Al bordo ($k = \pi/a$)**: $\sin(\pi/2) = 1$:
  - $\omega_-(\pi/a) = \sqrt{\frac{2K}{M_1}} = \sqrt{\frac{K}{m}}$.
  - $\omega_+(\pi/a) = \sqrt{\frac{2K}{M_2}} = \sqrt{\frac{2K}{m}}$.
- **Gap fononico**: $\Delta\omega = \omega_+(\pi/a) - \omega_-(\pi/a) = (\sqrt{2} - 1)\sqrt{\frac{K}{m}} \approx 0.414\sqrt{\frac{K}{m}}$.
</details>

---

### Esercizio 3 — Calore specifico a basse temperature (Debye + Sommerfeld)
Per un metallo con temperatura di Debye $\Theta_D = 340\text{ K}$ e temperatura di Fermi $T_F = 8.1 \times 10^4\text{ K}$, stimare a quale temperatura $T^*$ il contributo elettronico $C_{V,\text{el}}$ eguaglia quello fononico $C_{V,\text{ph}}$.

<details>
<summary>Mostra soluzione</summary>

A basse temperature ($T \ll \Theta_D \ll T_F$):
$$C_{V,\text{el}} = \frac{\pi^2}{2} N k_B \frac{T}{T_F}, \qquad C_{V,\text{ph}} = \frac{12\pi^4}{5} N k_B \left(\frac{T}{\Theta_D}\right)^3$$
Uguagliando le due espressioni:
$$\frac{\pi^2}{2}\frac{T^*}{T_F} = \frac{12\pi^4}{5}\left(\frac{T^*}{\Theta_D}\right)^3 \implies (T^*)^2 = \frac{5}{24\pi^2} \frac{\Theta_D^3}{T_F}$$
Sostituendo i valori numerici:
$$(T^*)^2 = \frac{5}{236.87} \cdot \frac{(340)^3}{8.1 \times 10^4} \approx 0.02111 \cdot 485.23 \approx 10.24\text{ K}^2 \implies T^* \approx 3.2\text{ K}$$
Sotto $3.2\text{ K}$ domina il contributo elettronico lineare; sopra domina quello reticolare $T^3$.
</details>

---

### Esercizio 4 — Massa efficace in un modello Tight-Binding 1D
Un elettrone in un cristallo 1D ha relazione di dispersione $E(k) = E_0 - 2t \cos(ka)$ con $t = 0.5\text{ eV}$ e $a = 4\text{ \AA}$. Calcolare la massa efficace $m^*$ al fondo della banda ($k = 0$) e al tetto della banda ($k = \pi/a$), esprimendola in unità della massa dell'elettrone libero $m_0$.

<details>
<summary>Mostra soluzione</summary>

Calcoliamo la derivata seconda rispetto a $k$:
$$\frac{dE}{dk} = 2ta \sin(ka), \qquad \frac{d^2 E}{dk^2} = 2ta^2 \cos(ka)$$
Dalla definizione $\frac{1}{m^*} = \frac{1}{\hbar^2}\frac{d^2 E}{dk^2}$:
- **A $k = 0$**: $\cos(0) = +1 \implies m^*(0) = \frac{\hbar^2}{2ta^2}$.
  Con $\hbar = 1.0546 \times 10^{-34}\text{ J}\cdot\text{s}$, $t = 0.5 \times 1.602 \times 10^{-19} = 8.01 \times 10^{-20}\text{ J}$, $a = 4 \times 10^{-10}\text{ m}$:
  $$m^*(0) = \frac{(1.0546 \times 10^{-34})^2}{2 \times 8.01 \times 10^{-20} \times 16 \times 10^{-20}} \approx 4.34 \times 10^{-31}\text{ kg} \approx 0.476\, m_0$$
- **A $k = \pi/a$**: $\cos(\pi) = -1 \implies m^*(\pi/a) = -0.476\, m_0$ (cioè lacune con massa efficace positiva $m_h^* = +0.476\, m_0$).
</details>

---

### Esercizio 5 — Semiconduttore drogato di tipo n e posizione del livello di Fermi
Un campione di silicio a $T = 300\text{ K}$ ($n_i = 1.5 \times 10^{10}\text{ cm}^{-3}$, $k_B T = 0.0259\text{ eV}$) viene drogato con fosforo a concentrazione $N_d = 10^{16}\text{ cm}^{-3}$. Calcolare le concentrazioni di elettroni $n$ e lacune $p$, e lo spostamento del livello di Fermi $E_F - E_{F,i}$ rispetto al silicio intrinseco.

<details>
<summary>Mostra soluzione</summary>

1. Poiché $N_d \gg n_i$ e a $300\text{ K}$ la ionizzazione è completa:
   $$n \approx N_d = 10^{16}\text{ cm}^{-3}$$
2. Dalla legge di azione di massa $np = n_i^2$:
   $$p = \frac{n_i^2}{n} = \frac{(1.5 \times 10^{10})^2}{10^{16}} = 2.25 \times 10^{4}\text{ cm}^{-3}$$
3. Poiché $n = n_i e^{(E_F - E_{F,i})/(k_B T)}$:
   $$E_F - E_{F,i} = k_B T \ln\left(\frac{n}{n_i}\right) = 0.0259 \cdot \ln\left(\frac{10^{16}}{1.5 \times 10^{10}}\right) = 0.0259 \cdot \ln(6.67 \times 10^5) \approx 0.347\text{ eV}$$
   Il livello di Fermi sale di $0.347\text{ eV}$ sopra la metà del gap (avvicinandosi a $E_c$).
</details>

---

### Esercizio 6 — Gap BCS e frequenza di taglio ottica di un superconduttore
Il niobio (Nb) è un superconduttore con temperatura critica $T_c = 9.25\text{ K}$. Stimare mediante la teoria BCS l'energia minima di un fotone necessaria per rompere una coppia di Cooper a $T \to 0$ e la relativa frequenza elettromagnetica.

<details>
<summary>Mostra soluzione</summary>

1. Nella teoria BCS debolmente accoppiata, il gap a $T = 0$ è $\Delta(0) = 1.764\, k_B T_c$.
2. L'energia minima per rompere una coppia di Cooper è $E_{\min} = 2\Delta(0) = 3.528\, k_B T_c$:
   $$E_{\min} = 3.528 \times (8.617 \times 10^{-5}\text{ eV/K}) \times 9.25\text{ K} \approx 2.81 \times 10^{-3}\text{ eV} = 2.81\text{ meV}$$
3. La frequenza corrispondente è:
   $$\nu = \frac{E_{\min}}{h} = \frac{2.81 \times 10^{-3} \times 1.602 \times 10^{-19}}{6.626 \times 10^{-34}} \approx 6.80 \times 10^{11}\text{ Hz} = 680\text{ GHz}$$
   (regione delle microonde / lontano infrarosso).
</details>

---

## Parte II — Fisica Nucleare, Particelle e QFT

### Esercizio 7 — Energia di legame e raggio nucleare del ${}^{56}_{26}\text{Fe}$
Stimare il raggio nucleare del ferro ${}^{56}_{26}\text{Fe}$ e calcolare la sua energia di legame per nucleone $B/A$ usando la formula semi-empirica di Bethe-Weizsäcker ($a_V = 15.8$, $a_S = 18.3$, $a_C = 0.714$, $a_A = 23.2$, $a_P = 12.0$ in MeV).

<details>
<summary>Mostra soluzione</summary>

1. **Raggio nucleare**:
   $$R = R_0 A^{1/3} = 1.2 \times 56^{1/3} \approx 1.2 \times 3.826 \approx 4.59\text{ fm}$$
2. **Formula di Bethe-Weizsäcker** ($Z = 26, N = 30, A = 56$, nucleo pari-pari quindi $\delta = +a_P A^{-1/2}$):
   - Volume: $15.8 \times 56 = 884.8\text{ MeV}$
   - Superficie: $-18.3 \times 56^{2/3} = -18.3 \times 14.637 = -267.9\text{ MeV}$
   - Coulomb: $-0.714 \times \frac{26 \times 25}{56^{1/3}} = -0.714 \times \frac{650}{3.826} = -121.3\text{ MeV}$
   - Asimmetria: $-23.2 \times \frac{(56 - 52)^2}{56} = -23.2 \times \frac{16}{56} = -6.6\text{ MeV}$
   - Accoppiamento: $+\frac{12.0}{\sqrt{56}} = +1.6\text{ MeV}$
3. **Totale**: $B \approx 884.8 - 267.9 - 121.3 - 6.6 + 1.6 = 490.6\text{ MeV}$.
   $$\frac{B}{A} = \frac{490.6}{56} \approx 8.76\text{ MeV/nucleone}$$
   (valore sperimentale: $8.79\text{ MeV/nucleone}$).
</details>

---

### Esercizio 8 — Cinematica del decadimento $\alpha$
Il radio ${}^{226}_{88}\text{Ra}$ decade $\alpha$ in ${}^{222}_{86}\text{Rn}$ da fermo con un valore $Q = 4.87\text{ MeV}$. Calcolare l'energia cinetica della particella $\alpha$ emessa e quella di rinculo del nucleo di radon.

<details>
<summary>Mostra soluzione</summary>

Per conservazione dell'energia e della quantità di moto ($p_\alpha = p_{\text{Rn}}$ in approssimazione non relativistica):
$$K_\alpha + K_{\text{Rn}} = Q, \qquad \frac{K_{\text{Rn}}}{K_\alpha} = \frac{m_\alpha}{m_{\text{Rn}}} \approx \frac{4}{222}$$
Dunque:
$$K_\alpha = Q \frac{m_{\text{Rn}}}{m_\alpha + m_{\text{Rn}}} = 4.87 \times \frac{222}{226} \approx 4.784\text{ MeV}$$
$$K_{\text{Rn}} = Q - K_\alpha \approx 0.086\text{ MeV} = 86\text{ keV}$$
Quasi tutta l'energia rilasciata è trasportata dalla particella $\alpha$ leggera.
</details>

---

### Esercizio 9 — Leggi di conservazione nel Modello Standard
Stabilire quali delle seguenti reazioni sono permesse e quali vietate nel Modello Standard, indicando l'interazione responsabile o la legge di conservazione violata:
(a) $\mu^- \to e^- + \gamma$
(b) $\pi^- + p \to K^0 + \Lambda^0$
(c) $p \to e^+ + \pi^0$

<details>
<summary>Mostra soluzione</summary>

- **(a) $\mu^- \to e^- + \gamma$: VIETATA** (almeno nel SM con neutrini privi di massa / a livello perturbativo standard). Viola la conservazione dei numeri leptonici di famiglia $L_\mu$ ($1 \to 0$) e $L_e$ ($0 \to 1$).
- **(b) $\pi^- + p \to K^0 + \Lambda^0$: PERMESSA tramite interazione FORTE**.
  Verifica: Carica $Q$: $-1 + 1 = 0 + 0$ (OK); Numero barionico $B$: $0 + 1 = 0 + 1$ (OK); Stranezza $S$: $0 + 0 = (+1) + (-1) = 0$ (OK, *produzione associata* di quark $s\bar{s}$).
- **(c) $p \to e^+ + \pi^0$: VIETATA nel Modello Standard**. Viola sia la conservazione del numero barionico $B$ ($1 \to 0$) sia del numero leptonico $L_e$ ($0 \to -1$). (Prevista solo da alcune teorie GUT oltre il SM).
</details>

---

### Esercizio 10 — Soglia energetica di produzione di coppie in QFT
Calcolare l'energia minima (soglia nel sistema del laboratorio) che un fotone deve possedere per creare una coppia elettrone-positrone interagendo con un elettrone libero fermo ($\gamma + e^- \to e^- + e^- + e^+$).

<details>
<summary>Mostra soluzione</summary>

Usiamo l'invarianza del quadrato del quadrimpulso totale $s = (P_\gamma + P_e)^2$ (con $c = 1$):
- **Nel laboratorio (stato iniziale)**: $P_\gamma = (E_\gamma, \mathbf{p}_\gamma)$ con $P_\gamma^2 = 0$, $P_e = (m_e, \mathbf{0})$ con $P_e^2 = m_e^2$:
  $$s = (P_\gamma + P_e)^2 = m_e^2 + 2 E_\gamma m_e$$
- **Alla soglia nel centro di massa (stato finale)**: tutte e 3 le particelle finali sono ferme, quindi $s_{\min} = (3m_e)^2 = 9m_e^2$.
Uguagliando:
$$m_e^2 + 2 E_\gamma m_e = 9 m_e^2 \implies E_\gamma = 4 m_e c^2 \approx 4 \times 0.511\text{ MeV} = 2.044\text{ MeV}$$
(Nota: su un nucleo pesante fermo la soglia scende a $\approx 2 m_e c^2 = 1.022\text{ MeV}$).
</details>

---

### Esercizio 11 — Annichilazione $e^+e^- \to \mu^+\mu^-$ e diagramma di Feynman
Scrivere il fattore di scala dell'ampiezza $|\mathcal{M}|^2$ in QED all'ordine più basso (*tree-level*) per il processo $e^+e^- \to \mu^+\mu^-$ nel limite ultrarelativistico ($\sqrt{s} \gg m_\mu c^2$) e indicare la dipendenza della sezione d'urto totale $\sigma(s)$ da $s$.

<details>
<summary>Mostra soluzione</summary>

1. Il diagramma di Feynman *tree-level* contiene 2 vertici QED (ciascuno $\propto e$) e 1 propagatore fotonico interno $\propto 1/q^2 = 1/s$.
2. Pertanto l'ampiezza è $\mathcal{M} \propto e^2 = 4\pi\alpha$ (la dipendenza $1/s$ del propagatore si cancella con i fattori $\sqrt{s}$ degli spinori esterni ad alte energie), quindi $|\mathcal{M}|^2 \propto \alpha^2$.
3. Per analisi dimensionale in unità naturali ($\hbar = c = 1$), la sezione d'urto ha dimensioni di $[\text{energia}]^{-2}$. L'unica scala disponibile nel limite $m_e, m_\mu \to 0$ è $s = E_{\text{CM}}^2$. Il calcolo esatto QED fornisce:
   $$\sigma(e^+e^- \to \mu^+\mu^-) = \frac{4\pi \alpha^2}{3 s}$$
</details>

---

## Parte III — Relatività Generale, Astrofisica e Cosmologia

### Esercizio 12 — Raggio di Schwarzschild e densità media di un buco nero
Calcolare il raggio di Schwarzschild $r_s$ e la densità media $\bar{\rho} = M / (\frac{4}{3}\pi r_s^3)$ per (a) un buco nero stellare di $10\, M_\odot$ e (b) il buco nero supermassiccio Sagittarius A* ($M \approx 4.3 \times 10^6\, M_\odot$). ($M_\odot = 1.989 \times 10^{30}\text{ kg}$, $G = 6.674 \times 10^{-11}\text{ m}^3\text{kg}^{-1}\text{s}^{-2}$, $c = 2.998 \times 10^8\text{ m/s}$).

<details>
<summary>Mostra soluzione</summary>

Per $1\, M_\odot$, $r_{s,\odot} = \frac{2GM_\odot}{c^2} \approx 2.953\text{ km}$.
- **(a) $M = 10\, M_\odot$**:
  $$r_s = 29.53\text{ km}, \qquad \bar{\rho} = \frac{10 \times 1.989 \times 10^{30}}{\frac{4}{3}\pi (2.953 \times 10^4)^3} \approx 1.84 \times 10^{17}\text{ kg/m}^3$$
  (simile alla densità nucleare).
- **(b) Sgr A* ($M = 4.3 \times 10^6\, M_\odot$)**:
  $$r_s \approx 1.27 \times 10^7\text{ km} \approx 0.085\text{ UA}$$
  Poiché $\bar{\rho} \propto M^{-2}$, la densità media scende drasticamente:
  $$\bar{\rho} \approx 1.0 \times 10^6\text{ kg/m}^3$$
  (Per buchi neri ancora più massicci come M87* da $6.5 \times 10^9\, M_\odot$, la densità media è inferiore a quella dell'aria!).
</details>

---

### Esercizio 13 — Redshift gravitazionale e dilatazione temporale in metrica di Schwarzschild
Un segnale luminoso di frequenza $\nu_{\text{em}}$ viene emesso da una sonda stazionaria posta a distanza radiale $r = 4 r_s$ da un buco nero di Schwarzschild e ricevuto da un osservatore a distanza infinita ($r \to \infty$). Calcolare il rapporto $\nu_{\text{oss}} / \nu_{\text{em}}$ e il redshift gravitazionale $z$.

<details>
<summary>Mostra soluzione</summary>

Per un osservatore statico in metrica di Schwarzschild, il tempo proprio è legato al tempo coordinato da $d\tau = \sqrt{1 - \frac{r_s}{r}}\, dt$.
Di conseguenza, le frequenze osservate all'infinito e alla quota $r$ sono legate da:
$$\frac{\nu_{\text{oss}}}{\nu_{\text{em}}} = \sqrt{1 - \frac{r_s}{r}}$$
Sostituendo $r = 4 r_s$:
$$\frac{\nu_{\text{oss}}}{\nu_{\text{em}}} = \sqrt{1 - \frac{1}{4}} = \frac{\sqrt{3}}{2} \approx 0.8660$$
Il redshift gravitazionale è:
$$z = \frac{\nu_{\text{em}} - \nu_{\text{oss}}}{\nu_{\text{oss}}} = \frac{2}{\sqrt{3}} - 1 \approx 0.1547$$
</details>

---

### Esercizio 14 — Equazione di Friedmann per un Universo piatto dominato dalla materia
Risolvere l'equazione di Friedmann per un universo spazialmente piatto ($k = 0$), privo di costante cosmologica ($\Lambda = 0$) e dominato da materia non relativistica ($\rho(a) = \rho_0 a^{-3}$, modello di Einstein-de Sitter). Determinare $a(t)$ e l'età dell'universo $t_0$ in funzione di $H_0$.

<details>
<summary>Mostra soluzione</summary>

1. L'equazione di Friedmann diventa:
   $$\left(\frac{\dot{a}}{a}\right)^2 = \frac{8\pi G}{3} \rho_0 a^{-3} = H_0^2 a^{-3}$$
2. Estraendo la radice quadrata (universo in espansione, $\dot{a} > 0$):
   $$a^{1/2} \frac{da}{dt} = H_0 \implies \int_0^a \tilde{a}^{1/2}\, d\tilde{a} = \int_0^t H_0\, d\tilde{t}$$
3. Integrando:
   $$\frac{2}{3} a^{3/2} = H_0 t \implies a(t) = \left(\frac{3}{2} H_0 t\right)^{2/3}$$
4. Imponendo $a(t_0) = 1$ oggi:
   $$t_0 = \frac{2}{3 H_0}$$
   Con $H_0 \approx 70\text{ km s}^{-1}\text{ Mpc}^{-1}$ ($H_0^{-1} \approx 14.0\text{ Gyr}$), questo modello darebbe $t_0 \approx 9.3\text{ Gyr}$, troppo piccolo rispetto alle stelle più antiche ($\sim 13\text{ Gyr}$): una delle prove storiche della necessità di $\Lambda > 0$.
</details>

---

### Esercizio 15 — Redshift cosmologico e temperatura della CMB
Una galassia viene osservata con redshift cosmologico $z = 5$. Qual era il fattore di scala $a$ dell'Universo al momento dell'emissione della luce? Qual era la temperatura della Radiazione Cosmica di Fondo (CMB) a quell'epoca, sapendo che oggi è $T_0 = 2.725\text{ K}$?

<details>
<summary>Mostra soluzione</summary>

1. **Fattore di scala**:
   $$1 + z = \frac{1}{a} \implies a = \frac{1}{1 + 5} = \frac{1}{6} \approx 0.1667$$
   Le distanze cosmologiche erano 6 volte più piccole di oggi.
2. **Temperatura della CMB**: poiché la lunghezza d'onda di tutti i fotoni della radiazione di corpo nero si allunga con $a(t)$, per la legge di Wien $T(z) = T_0 (1 + z)$:
   $$T(z = 5) = 2.725\text{ K} \times 6 = 16.35\text{ K}$$
</details>
