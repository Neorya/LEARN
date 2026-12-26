# Capitolo 3 — Fisica Nucleare, Modello Standard e Introduzione alla QFT

## 3.1 Struttura Nucleare ed Energia di Legame

Un nucleo atomico ${}^A_Z X$ è composto da $Z$ protoni e $N = A - Z$ neutroni (collettivamente **nucleoni**), tenuti insieme dall'**interazione nucleare forte residua** (a corto raggio, $\sim 1 - 2\text{ fm}$, indipendente dalla carica e saturabile).

### Dimensioni e Densità Nucleare
Gli esperimenti di scattering elastico di elettroni ad alta energia mostrano che la densità di carica segue la distribuzione di Woods-Saxon e che il raggio nucleare scala con il numero di massa $A$:

$$R(A) = R_0 A^{1/3}, \qquad R_0 \approx 1.2\text{ fm} = 1.2 \times 10^{-15}\text{ m}$$

Il volume cresce proporzionalmente ad $A$, quindi la densità nucleare è approssimativamente costante per tutti i nuclei: $\rho_{\text{nuc}} \approx 2.3 \times 10^{17}\text{ kg/m}^3$.

### Energia di Legame e Formula Semi-Empirica di Bethe-Weizsäcker
La massa di un nucleo legato è minore della somma delle masse dei nucleoni liberi (**difetto di massa**). L'energia di legame è:

$$B(Z, A) = \big[ Z m_p + (A - Z) m_n - m_{\text{nuc}}(Z, A) \big] c^2$$

Nel **modello a goccia liquida**, $B(Z, A)$ è descritta dalla formula semi-empirica di Bethe-Weizsäcker:

$$B(Z, A) = \underbrace{a_V A}_{\text{volume}} - \underbrace{a_S A^{2/3}}_{\text{superficie}} - \underbrace{a_C \frac{Z(Z-1)}{A^{1/3}}}_{\text{Coulomb}} - \underbrace{a_A \frac{(A - 2Z)^2}{A}}_{\text{asimmetria}} + \underbrace{\delta(Z, A)}_{\text{accoppiamento}}$$

con parametri tipici (in MeV): $a_V \approx 15.8$, $a_S \approx 18.3$, $a_C \approx 0.714$, $a_A \approx 23.2$, e $\delta = +a_P A^{-1/2}$ per nuclei pari-pari, $0$ per $A$ dispari, $-a_P A^{-1/2}$ per dispari-dispari ($a_P \approx 12.0\text{ MeV}$).

L'energia di legame per nucleone $B/A$ raggiunge il suo massimo attorno al ${}^{56}\text{Fe}$ e ${}^{62}\text{Ni}$ ($B/A \approx 8.8\text{ MeV}$):
- Nuclei leggeri ($A < 56$) rilasciano energia tramite **fusione**.
- Nuclei pesanti ($A > 56$) rilasciano energia tramite **fissione**.

> **Modello a Shell Nucleare**: analogo al modello a orbitali atomici, con un forte accoppiamento spin-orbita $\mathbf{L}\cdot\mathbf{S}$, spiega la stabilità eccezionale dei **numeri magici** di protoni o neutroni: $2, 8, 20, 28, 50, 82, 126$ (es. ${}^4\text{He}$, ${}^{16}\text{O}$, ${}^{40}\text{Ca}$, ${}^{208}\text{Pb}$ sono doppiamente magici).

---

## 3.2 Decadimenti Radioattivi, Fissione e Fusione

La legge del decadimento radioattivo statistico è $N(t) = N_0 e^{-\lambda t}$, con vita media $\tau = 1/\lambda$, tempo di dimezzamento $t_{1/2} = \frac{\ln 2}{\lambda}$ e attività $A(t) = \lambda N(t)$ (misurata in Becquerel, $1\text{ Bq} = 1\text{ decadimento/s}$).

### I Tre Decadimenti Fondamentali

| Tipo | Processo | Interazione | Meccanismo Fisico |
| :--- | :--- | :--- | :--- |
| **Decadimento $\alpha$** | ${}^A_Z X \to {}^{A-4}_{Z-2} Y + {}^4_2\text{He}$ | Forte + EM | **Effetto tunnel quantistico** attraverso la barriera coulombiana (teoria di Gamow: $\lambda \propto e^{-2G}$, legge di Geiger-Nuttall). Spettro energetico discreto. |
| **Decadimento $\beta^-$** | $n \to p + e^- + \bar{\nu}_e$ | Debole ($W^-$) | Un quark $d$ si trasforma in $u$ emettendo un $W^-$ virtuale. Spettro energetico **continuo** dell'elettrone (prova dell'esistenza del neutrino, Pauli 1930 / Fermi 1934). |
| **Decadimento $\beta^+$ / EC** | $p \to n + e^+ + \nu_e$ | Debole ($W^+$) | Possibile solo nei nuclei (poiché $m_n > m_p$); compete con la cattura elettronica $p + e^- \to n + \nu_e$. |
| **Decadimento $\gamma$** | ${}^A_Z X^* \to {}^A_Z X + \gamma$ | Elettromagnetica | Diseccitazione di un nucleo da uno stato eccitato a uno inferiore; fotoni nell'ordine dei keV–MeV. |

### Fissione e Fusione Nucleare
- **Fissione indotta**: es. ${}^{235}_{92}\text{U} + n_{\text{termico}} \to {}^{236}_{92}\text{U}^* \to {}^{141}_{56}\text{Ba} + {}^{92}_{36}\text{Kr} + 3n + Q$, con $Q \approx 200\text{ MeV}$ per singolo evento. Il fattore di moltiplicazione $k_{\text{eff}}$ controlla la criticità della reazione a catena ($k_{\text{eff}} = 1$ critico).
- **Fusione termonucleare**: reazione Deuterio-Trizio (la più accessibile sulla Terra):
  $${}^2_1\text{H} + {}^3_1\text{H} \to {}^4_2\text{He}\ (3.5\text{ MeV}) + n\ (14.1\text{ MeV}), \qquad Q = 17.6\text{ MeV}$$
  Per superare la barriera coulombiana serve un plasma ad alta temperatura ($T \sim 10^8\text{ K} \approx 10\text{ keV}$) e il soddisfacimento del **criterio di Lawson** sul prodotto triplo $n T \tau_E > 3 \times 10^{21}\text{ keV}\cdot\text{s}\cdot\text{m}^{-3}$. Nelle stelle di massa solare domina invece la **catena protone-protone** ($4p \to {}^4\text{He} + 2e^+ + 2\nu_e + 26.7\text{ MeV}$).

---

## 3.3 Il Modello Standard delle Particelle Elementari

Il **Modello Standard (SM)** descrive tutta la materia visibile e tre delle quattro interazioni fondamentali (elettromagnetica, debole e forte) attraverso una teoria quantistica di campo basata sul gruppo di simmetria di gauge:

$$G_{\text{SM}} = SU(3)_C \times SU(2)_L \times U(1)_Y$$

### Classificazione delle Particelle

| Famiglia | Spin | Particelle (3 generazioni) | Carica elettrica $Q$ | Interazioni |
| :--- | :---: | :--- | :---: | :--- |
| **Quark (tipo up)** | $1/2$ | $u$ (up), $c$ (charm), $t$ (top) | $+2/3$ | Forte, Debole, EM |
| **Quark (tipo down)** | $1/2$ | $d$ (down), $s$ (strange), $b$ (bottom) | $-1/3$ | Forte, Debole, EM |
| **Leptoni carichi** | $1/2$ | $e^-, \mu^-, \tau^-$ | $-1$ | Debole, EM |
| **Neutrini** | $1/2$ | $\nu_e, \nu_\mu, \nu_\tau$ | $0$ | Solo Debole |
| **Fotone ($\gamma$)** | $1$ | Mediatore QED ($m = 0$) | $0$ | Elettromagnetica |
| **Gluoni ($g$, 8 stati)** | $1$ | Mediatori QCD ($m = 0$, portano carica di colore) | $0$ | Forte |
| **Bosoni $W^\pm, Z^0$** | $1$ | Mediatori deboli ($m_W \approx 80.4\text{ GeV}$, $m_Z \approx 91.2\text{ GeV}$) | $\pm 1, 0$ | Debole (e EM per $W^\pm$) |
| **Bosone di Higgs ($H^0$)** | $0$ | Eccitazione del campo di Higgs ($m_H \approx 125.1\text{ GeV}$) | $0$ | Conferisce massa a $W^\pm, Z^0$ e fermioni |

### Meccanismo di Brout-Englert-Higgs (Rottura Spontanea di Simmetria)
Un termine di massa esplicito per i bosoni di gauge violerebbe l'invarianza di gauge. Si introduce un doppietto scalare complesso $\Phi$ con potenziale "a cappello messicano":

$$V(\Phi) = -\mu^2 \Phi^\dagger \Phi + \lambda (\Phi^\dagger \Phi)^2, \qquad (\mu^2 > 0, \lambda > 0)$$

Lo stato di vuoto non è a $\Phi = 0$, bensì a $|\Phi| = \frac{v}{\sqrt{2}}$ con $v \approx 246\text{ GeV}$. Questa **rottura spontanea della simmetria elettrodebole** $SU(2)_L \times U(1)_Y \to U(1)_{\text{EM}}$ fa acquisire massa a $W^\pm$ e $Z^0$, lascia il fotone $\gamma$ privo di massa, e genera le masse dei fermioni tramite accoppiamenti di Yukawa $m_f = y_f v / \sqrt{2}$.

---

## 3.4 Introduzione alla Teoria Quantistica dei Campi (QFT), QED, QCD e Diagrammi di Feynman

Nella Meccanica Quantistica relativistica una singola particella non basta: a energie $E \ge 2mc^2$ si creano coppie particella-antiparticella. La **QFT** promuove i campi classici $\phi(x), \psi(x), A_\mu(x)$ a **operatori quantistici** definiti sullo spaziotempo; le particelle sono i quanti di eccitazione di questi campi.

### Campi Liberi Fondamentali
1. **Campo scalare (spin 0) — Equazione di Klein-Gordon**:
   $$(\partial_\mu \partial^\mu + m^2)\phi = 0, \qquad \mathcal{L}_{\text{KG}} = \frac{1}{2}(\partial_\mu \phi)(\partial^\mu \phi) - \frac{1}{2} m^2 \phi^2$$
2. **Campo spinoriale (spin 1/2) — Equazione di Dirac** (in unità naturali $\hbar = c = 1$):
   $$(i \gamma^\mu \partial_\mu - m)\psi = 0, \qquad \mathcal{L}_{\text{Dirac}} = \bar{\psi}(i\gamma^\mu \partial_\mu - m)\psi$$
   dove $\gamma^\mu$ sono le matrici di Dirac $4\times 4$ soddisfacenti l'algebra di Clifford $\{\gamma^\mu, \gamma^\nu\} = 2\eta^{\mu\nu}$. Predice naturalmente lo spin $1/2$, il fattore giromagnetico $g = 2$ e l'esistenza dell'**antimateria** (positrone $e^+$).

### Elettrodinamica Quantistica (QED)
Imponendo l'invarianza di gauge **locale** $U(1)$, $\psi(x) \to e^{i q \alpha(x)}\psi(x)$, si deve sostituire $\partial_\mu$ con la **derivata covariante** $D_\mu = \partial_\mu + i q A_\mu$, che introduce automaticamente il campo fotonico $A_\mu$ e la sua interazione con i fermioni:

$$\mathcal{L}_{\text{QED}} = \bar{\psi}(i \gamma^\mu D_\mu - m)\psi - \frac{1}{4} F_{\mu\nu} F^{\mu\nu}$$

La costante di accoppiamento adimensionale è la costante di struttura fine $\alpha = \frac{e^2}{4\pi\varepsilon_0 \hbar c} \approx \frac{1}{137}$. Poiché $\alpha \ll 1$, le ampiezze di transizione $\mathcal{M}$ si calcolano in serie perturbativa tramite i **diagrammi di Feynman**:
- Ogni **vertice** QED porta un fattore $-i e \gamma^\mu$.
- Ogni **propagatore fotonico** interno porta $\frac{-i g_{\mu\nu}}{q^2 + i\epsilon}$.
- Ogni **propagatore fermionico** interno porta $\frac{i(\not{p} + m)}{p^2 - m^2 + i\epsilon}$.
- Le divergenze ultraviolette nei diagrammi a loop si gestiscono rigorosamente tramite la **rinormalizzazione**, che rende $\alpha(Q^2)$ dipendente dalla scala di energia (*running coupling*).

```mermaid
graph LR
    e1["e⁻ (p1)"] --> V1(("Vertice QED -ieγμ"))
    e2["e⁺ (p2)"] --> V1
    V1 -->|"Fotone virtuale γ* (q)"| V2(("Vertice QED -ieγν"))
    V2 --> m1["μ⁻ (p3)"]
    V2 --> m2["μ⁺ (p4)"]
```

### Cromodinamica Quantistica (QCD)
La QCD è una teoria di gauge **non-abeliana** basata su $SU(3)_C$ con 3 cariche di colore (rosso, verde, blu) e 8 gluoni. Poiché i gluoni stessi portano carica di colore, auto-interagiscono (vertici a 3 e 4 gluoni). Ciò produce un comportamento opposto alla QED per la costante forte $\alpha_s(Q^2)$:

1. **Libertà Asintotica**: ad alte energie ($Q^2 \to \infty$, brevi distanze), $\alpha_s(Q^2) \to 0$. I quark all'interno dei protoni si comportano come quasi-liberi (scattering profondamente inelastico).
2. **Confinamento di Colore**: a basse energie (grandi distanze, $\sim 1\text{ fm}$), $\alpha_s$ diventa $\mathcal{O}(1)$ e il potenziale tra quark cresce linearmente $V(r) \approx \sigma r$. Non esistono quark o gluoni liberi: si osservano solo stati neutri di colore (**adroni**: barioni $qqq$ e mesoni $q\bar{q}$).

---

## 3.5 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Elettronica Rad-Hard e SEU (Single Event Upset)**: nei satelliti, nei rover spaziali e nell'avionica, i raggi cosmici (protoni e ioni pesanti ad alta energia) ionizzano il silicio dei MOSFET e delle SRAM provocando *bit-flip* (SEU) o *latch-up* (SEL). L'ingegneria embedded mitiga questi effetti fisici con memorie ECC (*Error-Correcting Code*), *Triple Modular Redundancy* (TMR) e processi SOI (*Silicon-on-Insulator*).
- **Rivelatori a Stato Solido (SiPM) e IoT Ambientale**: i fotomoltiplicatori al silicio (SiPM) e i contatori Geiger digitali collegati a microcontrollori IoT permettono il monitoraggio distribuito della radiazione di fondo $\gamma/\beta$ e la spettroscopia nucleare portatile.

### Computer Graphics
- **Simulazione Monte Carlo e Visualizzazione Scientifica (Geant4 / CERN)**: il trasporto di particelle attraverso rivelatori come ATLAS o CMS è simulato con librerie Monte Carlo (Geant4) e visualizzato in tempo reale con engine 3D (OpenGL/Vulkan/WebGL) che renderizzano milioni di tracce curve in campi magnetici solenoidali e depositi calorimetrici volumetrici.
