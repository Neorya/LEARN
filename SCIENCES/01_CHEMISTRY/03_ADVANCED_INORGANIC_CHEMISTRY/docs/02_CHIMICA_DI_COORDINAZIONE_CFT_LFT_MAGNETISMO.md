# Capitolo 2 — Chimica di Coordinazione: CFT, LFT, Colore, Magnetismo e Meccanismi di Sostituzione

## 1. Complessi di Coordinazione e Isomeria

Un complesso di coordinazione è formato da un centro metallico (acido di Lewis) circondato da **leganti** (basi di Lewis monodentati o chelanti/polidentati, come etilendiammina `en` o `EDTA`$^{4-}$). L'**effetto chelato** rende i complessi con leganti polidentati molto più stabili termodinamicamente per ragioni **entropiche** ($\Delta S^\circ > 0$: un legante chelante spiazza più molecole d'acqua aumentando il numero di particelle libere).

- **Isomerie strutturali**: di ionizzazione, di idratazione, di legame (leganti ambidentati come $\text{NO}_2^-$ nitro vs nitrito, $\text{SCN}^-$).
- **Stereoisomerie**: geometrica (*cis/trans* in $\text{MA}_2\text{B}_2$ planari quadrati o $\text{MA}_4\text{B}_2$ ottaedrici; *fac/mer* in $\text{MA}_3\text{B}_3$ ottaedrici) e ottica ($\Delta/\Lambda$ in $[\text{M(en)}_3]^{n+}$).

---

## 2. Teoria del Campo Cristallino (CFT)

Nella CFT i leganti sono modellati come cariche puntiformi negative che creano un campo elettrostatico, rimuovendo la degenerazione dei 5 orbitali $d$ del metallo:
- **Campo Ottaedrico ($O_h$)**: i leganti si avvicinano lungo gli assi $\pm x, \pm y, \pm z$.
  - Gli orbitali **$e_g$** ($d_{z^2}, d_{x^2-y^2}$) puntano direttamente verso i leganti $\implies$ destabilizzati di **$+\frac{3}{5}\Delta_o = +0{,}6\Delta_o$**.
  - Gli orbitali **$t_{2g}$** ($d_{xy}, d_{xz}, d_{yz}$) puntano tra gli assi $\implies$ stabilizzati di **$-\frac{2}{5}\Delta_o = -0{,}4\Delta_o$**.
- **Campo Tetraedrico ($T_d$)**: lo splitting è **invertito** ($e$ a $-0{,}6\Delta_t$ sotto $t_2$ a $+0{,}4\Delta_t$) e molto più piccolo:
  $$\Delta_t \approx \frac{4}{9}\Delta_o$$
  Poiché $\Delta_t < P$ (energia di appaiamento), **i complessi tetraedrici sono quasi sempre ad alto spin**.
- **Campo Planare Quadrato ($D_{4h}$)**: derivabile dall'ottaedro rimuovendo i leganti lungo $z$; l'orbitale $d_{x^2-y^2}$ sale molto in energia, rendendo questa geometria ideale per complessi **$d^8$ a basso spin** (es. $\text{Pt}^{2+}, \text{Pd}^{2+}, \text{Au}^{3+}, [\text{Ni(CN)}_4]^{2-}$).

### Energia di Stabilizzazione del Campo Cristallino (CFSE) e Spin
Per un complesso ottaedrico con $x$ elettroni in $t_{2g}$ e $y$ in $e_g$:
$$\text{CFSE} = (-0{,}4x + 0{,}6y)\Delta_o + (\text{eventuale costo di appaiamento } \Delta n_P \cdot P)$$
Per configurazioni **$d^4, d^5, d^6, d^7$** in geometria ottaedrica esiste competizione tra $\Delta_o$ ed energia di appaiamento $P$:
- **Campo debole ($\Delta_o < P$) $\implies$ Alto Spin (HS)**: gli elettroni occupano $e_g$ prima di appaiarsi (massimo numero di $e^-$ spaiati).
- **Campo forte ($\Delta_o > P$) $\implies$ Basso Spin (LS)**: gli elettroni si appaiano in $t_{2g}$ prima di occupare $e_g$.

### Serie Spettrochimica e Teoria del Campo dei Leganti (LFT / MO)
L'ordine sperimentale di forza del campo ($\Delta_o$ crescente) è la **serie spettrochimica**:
$$\underbrace{\text{I}^- < \text{Br}^- < \text{S}^{2-} < \text{Cl}^- < \text{F}^- < \text{OH}^-}_{\text{Donatori }\pi\text{ (campo debole, riducono }\Delta_o\text{)}} < \underbrace{\text{H}_2\text{O} < \text{NH}_3 < \text{en}}_{\text{Solo donatori }\sigma\text{ (intermedi)}} < \underbrace{\text{bpy} < \text{NO}_2^- < \text{CN}^- \approx \text{CO}}_{\text{Accettori }\pi\text{ (campo forte, aumentano }\Delta_o\text{)}}$$
La **LFT (teoria MO dei complessi)** spiega ciò che la CFT puramente elettrostatica non riesce a giustificare (perché $\text{CO}$ neutro crea un campo enorme mentre $\text{F}^-$ anionico è debole):
- I **$\pi$-donatori** ($\text{Cl}^-, \text{F}^-$) hanno orbitali $p$ pieni più bassi dei $t_{2g}$, spingendo i $t_{2g}$ (ora $\pi^*$) verso l'alto $\implies \Delta_o$ **diminuisce**.
- I **$\pi$-accettori** ($\text{CO}, \text{CN}^-$) hanno orbitali $\pi^*$ vuoti più alti dei $t_{2g}$, abbassando i $t_{2g}$ per retrodonazione $\implies \Delta_o$ **aumenta**.

---

## 3. Effetto Jahn-Teller, Colore e Magnetismo

- **Teorema di Jahn-Teller**: qualsiasi sistema molecolare non lineare in uno stato elettronico degenerato si distorce geometricamente per rimuovere la degenerazione e abbassare l'energia. L'effetto è **forte** quando gli orbitali $e_g$ sono occupati asimmetricamente: **$d^9$** ($\text{Cu}^{2+}$), **$d^4$ HS** ($\text{Cr}^{2+}, \text{Mn}^{3+}$) e **$d^7$ LS** (tipico allungamento assiale lungo $z$).
- **Colore e Spettri Elettronici**: il colore nasce da transizioni $d\text{--}d$ (energia $\sim \Delta_o$) o di trasferimento di carica (**LMCT / MLCT**, intensissime, es. $\text{MnO}_4^-$ viola scuro nonostante sia $d^0$!).
  - Regola di **spin**: $\Delta S = 0$ (transizioni con inversione di spin sono proibite, es. $[\text{Mn(H}_2\text{O)}_6]^{2+}$ $d^5$ HS è rosa pallidissimo).
  - Regola di **Laporte**: nei complessi centrosimmetrici ($O_h$) sono permesse solo transizioni $g \leftrightarrow u$; le transizioni $d\text{--}d$ ($g \to g$) sono formalmente proibite ma debolmente osservabili grazie all'accoppiamento vibronico (nei tetraedri $T_d$, privi di $i$, i colori sono molto più intensi, es. $[\text{CoCl}_4]^{2-}$ blu intenso).
- **Magnetismo**: la formula del momento magnetico di solo spin (in magnetoni di Bohr $\mu_B$) per $n$ elettroni spaiati è:
  $$\mu_{\text{so}} = \sqrt{n(n+2)}\ \mu_B$$
  (es. $n=1 \to 1{,}73$; $n=2 \to 2{,}83$; $n=3 \to 3{,}87$; $n=4 \to 4{,}90$; $n=5 \to 5{,}92\ \mu_B$).

---

## 4. Meccanismi di Sostituzione nei Complessi ed Effetto *Trans*

- **Complessi ottaedrici**: tipicamente procedono con meccanismo **dissociativo ($D$ o $I_d$)**. I complessi $d^3$ ($\text{Cr}^{3+}$) e $d^6$ LS ($\text{Co}^{3+}$) sono **cineticamente inerti** perché perdere un legante comporta una grande perdita di CFSE; i complessi $d^4$ HS, $d^9$ ($\text{Cu}^{2+}$) e $d^{10}$ sono **labili**.
- **Complessi planari quadrati ($\text{Pt(II)}$, $d^8$)**: procedono con meccanismo **associativo ($A$ o $I_a$)** via intermedio bipiramidale trigonale a 5 leganti, con **ritenzione di configurazione**.
- **Effetto *trans***: alcuni leganti accelerano la sostituzione del legante situato in posizione *trans* rispetto a sé. Serie dell'effetto *trans*:
  $$\text{CO}, \text{CN}^-, \text{C}_2\text{H}_4 > \text{PR}_3, \text{H}^- > \text{CH}_3^- > \text{Ph}^- > \text{NO}_2^-, \text{I}^- > \text{Br}^- > \text{Cl}^- > \text{py} > \text{NH}_3 > \text{OH}^- > \text{H}_2\text{O}$$
  *Applicazione sintetica*: partendo da $[\text{PtCl}_4]^{2-}$ + $2\text{NH}_3$ si ottiene ***cis*-$[\text{PtCl}_2(\text{NH}_3)_2]$ (cisplatino)** perché $\text{Cl}^-$ ha effetto *trans* maggiore di $\text{NH}_3$; partendo da $[\text{Pt(NH}_3)_4]^{2+}$ + $2\text{Cl}^-$ si ottiene l'isomero ***trans***!
