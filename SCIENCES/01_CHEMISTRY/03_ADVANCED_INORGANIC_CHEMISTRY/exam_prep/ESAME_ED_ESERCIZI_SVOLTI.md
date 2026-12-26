# Esame ed Esercizi Svolti — Chimica Inorganica Avanzata

Raccolta di **15 problemi d'esame universitario** di Chimica Inorganica Avanzata (simmetria molecolare, teoria dei gruppi, CFT/LFT, magnetismo, effetto *trans*, stato solido, teoria delle bande, regola dei 18 elettroni, catalisi e bioinorganica) con soluzioni dettagliate in `<details>`.

---

### Esercizio 1 — Assegnazione dei Gruppi Puntuali
Assegna il gruppo puntuale alle seguenti molecole e indica quali sono polari e quali chirali: (a) $\text{NH}_3$; (b) $\text{BF}_3$; (c) $\text{XeF}_4$; (d) *trans*-$[\text{CoCl}_2(\text{NH}_3)_4]^+$ (ignorando gli $\text{H}$); (e) $[\text{Co(en)}_3]^{3+}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **(a) $\text{NH}_3$**: asse $C_3$ + $3\sigma_v$, nessun $C_2 \perp C_3 \implies \mathbf{C_{3v}}$. Polare ($\mu \ne 0$), achirale (ha $\sigma_v$).
- **(b) $\text{BF}_3$**: asse $C_3$ + $3C_2 \perp C_3$ + $\sigma_h \implies \mathbf{D_{3h}}$. Apolare, achirale.
- **(c) $\text{XeF}_4$**: planare quadrata, $C_4$ + $4C_2 \perp C_4$ + $\sigma_h \implies \mathbf{D_{4h}}$. Apolare, achirale.
- **(d) *trans*-$[\text{CoCl}_2(\text{NH}_3)_4]^+$**: $C_4$ lungo $\text{Cl-Co-Cl}$ + $4C_2 \perp C_4$ + $\sigma_h \implies \mathbf{D_{4h}}$. Apolare, achirale.
- **(e) $[\text{Co(en)}_3]^{3+}$**: asse $C_3$ + $3C_2 \perp C_3$, nessun piano speculare né centro $i \implies \mathbf{D_3}$. Apolare, **chirale** (enantiomeri $\Delta$ e $\Lambda$).

</details>

---

### Esercizio 2 — Teoria dei Gruppi: Riduzione di Rappresentazione in $C_{2v}$
Per il complesso *cis*-$[\text{Mo(CO)}_2\text{L}_4]$ (gruppo puntuale $C_{2v}$), determina le rappresentazioni irriducibili dei modi di stiramento $\text{C}\equiv\text{O}$ e prevedi quante bande $\tilde{\nu}(\text{CO})$ si osservano allo spettro IR.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Usiamo i due legami $\text{C}\equiv\text{O}$ in posizione *cis* (nel piano $yz$) come base:
- $E$: entrambi invariati ($\chi = 2$).
- $C_2$ (asse $z$, bisettrice dell'angolo $\text{OC-Mo-CO}$): li scambia ($\chi = 0$).
- $\sigma_v(xz)$ ($\perp$ al piano dei due $\text{CO}$): li scambia ($\chi = 0$).
- $\sigma_v'(yz)$ (contiene i due $\text{CO}$): entrambi invariati ($\chi = 2$).
Dunque $\Gamma_{\text{CO}} = (2, 0, 0, 2)$. Usando la tavola dei caratteri di $C_{2v}$ ($h=4$):
$$n(A_1) = \frac{1}{4}(2+0+0+2) = 1, \qquad n(B_2) = \frac{1}{4}(2+0+0+2) = 1$$
$$\Gamma_{\text{CO}} = A_1 + B_2$$
Sia $A_1$ ($z$) che $B_2$ ($y$) sono IR-attivi $\implies$ si osservano **2 bande IR** intense (stiramento simmetrico e antisimmetrico). *(Nell'isomero trans, $D_{4h}$, lo stiramento simmetrico è IR-inattivo per mutua esclusione, quindi si vede solo 1 banda IR!)*

</details>

---

### Esercizio 3 — Configurazione $d$, CFSE e Momento Magnetico (Ottaedrico)
Confronta $[\text{Fe(H}_2\text{O)}_6]^{2+}$ (campo debole) e $[\text{Fe(CN)}_6]^{4-}$ (campo forte): per ciascuno determina configurazione $d$, stato di spin, CFSE (in unità di $\Delta_o$ e $P$) e momento magnetico $\mu_{\text{so}}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

In entrambi i casi il ferro è $\text{Fe}^{2+}$ $\implies$ configurazione **$d^6$**:
1. **$[\text{Fe(H}_2\text{O)}_6]^{2+}$ (Alto Spin, $t_{2g}^4 e_g^2$)**:
   - $\text{CFSE} = 4(-0{,}4\Delta_o) + 2(+0{,}6\Delta_o) = \mathbf{-0{,}4\Delta_o}$ (nessuna coppia extra rispetto allo ione libero $d^6$ che ha già 1 coppia).
   - Elettroni spaiati: $n = 4 \implies \mu_{\text{so}} = \sqrt{4(4+2)} = \sqrt{24} = \mathbf{4{,}90\ \mu_B}$ (paramagnetico).
2. **$[\text{Fe(CN)}_6]^{4-}$ (Basso Spin, $t_{2g}^6 e_g^0$)**:
   - $\text{CFSE} = 6(-0{,}4\Delta_o) + 2P = \mathbf{-2{,}4\Delta_o + 2P}$ (3 coppie totali contro 1 nello ione libero $\implies +2P$).
   - Elettroni spaiati: $n = 0 \implies \mu_{\text{so}} = \mathbf{0\ \mu_B}$ (**diamagnetico**).

</details>

---

### Esercizio 4 — Complessi Tetraedrici vs Ottaedrici ($\text{Co}^{2+}$)
Lo ione $[\text{Co(H}_2\text{O)}_6]^{2+}$ è rosa pallido, mentre $[\text{CoCl}_4]^{2-}$ è blu intenso. Spiega sia la differenza di colore (energia) sia la differenza di intensità del colore (coefficiente $\varepsilon$).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Energia (colore)**: $\text{Cl}^-$ è più debole di $\text{H}_2\text{O}$ nella serie spettrochimica e, soprattutto, per la geometria tetraedrica vale $\Delta_t \approx \frac{4}{9}\Delta_o$. Quindi $[\text{CoCl}_4]^{2-}$ assorbe a energia molto minore (luce rosso-arancio $\implies$ appare **blu** complementare), mentre $[\text{Co(H}_2\text{O)}_6]^{2+}$ assorbe nel verde-blu ($\implies$ appare **rosa**).
2. **Intensità ($\varepsilon$)**: $[\text{Co(H}_2\text{O)}_6]^{2+}$ ($O_h$) possiede un centro di inversione $i$, per cui le transizioni $d\text{--}d$ sono **proibite da Laporte** ($\varepsilon \sim 5\text{–}10\ \text{M}^{-1}\text{cm}^{-1}$, rosa pallido). $[\text{CoCl}_4]^{2-}$ ($T_d$) **non ha centro di inversione**, quindi il mescolamento $p\text{--}d$ rilassa la regola di Laporte ($\varepsilon \sim 500\ \text{M}^{-1}\text{cm}^{-1}$, blu intensissimo).

</details>

---

### Esercizio 5 — Effetto Jahn-Teller
Quali tra i seguenti complessi ottaedrici presentano una **forte** distorsione di Jahn-Teller?
(a) $[\text{Ti(H}_2\text{O)}_6]^{3+}$ ($d^1$); (b) $[\text{Cr(H}_2\text{O)}_6]^{2+}$ ($d^4$ HS); (c) $[\text{Ni(H}_2\text{O)}_6]^{2+}$ ($d^8$); (d) $[\text{Cu(H}_2\text{O)}_6]^{2+}$ ($d^9$).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

La distorsione di Jahn-Teller è **forte** quando gli orbitali antileganti **$e_g$** (che puntano direttamente sui leganti) sono occupati asimmetricamente ($e_g^1$ o $e_g^3$):
- **(a) $d^1$ ($t_{2g}^1 e_g^0$)**: distorsione molto debole (solo in $t_{2g}$).
- **(b) $d^4$ HS ($t_{2g}^3 e_g^1$)**: **FORTE distorsione Jahn-Teller**.
- **(c) $d^8$ ($t_{2g}^6 e_g^2$)**: occupazione simmetrica $\implies$ **nessuna distorsione**.
- **(d) $d^9$ ($t_{2g}^6 e_g^3$)**: **FORTE distorsione Jahn-Teller** (allungamento assiale tipico del $\text{Cu}^{2+}$).

</details>

---

### Esercizio 6 — Teoria del Campo dei Leganti (LFT) e Serie Spettrochimica
Spiega in termini di orbitali molecolari perché $\text{CN}^-$ e $\text{CO}$ producono valori di $\Delta_o$ molto maggiori rispetto a $\text{F}^-$ e $\text{Cl}^-$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

In geometria ottaedrica, $\Delta_o$ è il divario energetico tra gli orbitali $t_{2g}$ e $e_g^*$ del metallo:
- **$\text{F}^-$ e $\text{Cl}^-$** sono **donatori $\pi$**: possiedono orbitali $p$ pieni ad energia inferiore ai $t_{2g}$ del metallo. La loro interazione con $t_{2g}$ genera orbitali $t_{2g}^*$ **alzati in energia**, riducendo il divario $\Delta_o$ rispetto a $e_g^*$.
- **$\text{CO}$ e $\text{CN}^-$** sono **accettori $\pi$**: possiedono orbitali $\pi^*$ vuoti ad energia superiore ai $t_{2g}$. La retrodonazione $\pi$ **abbassa in energia** i $t_{2g}$ leganti, aumentando drasticamente $\Delta_o$.

</details>

---

### Esercizio 7 — Effetto *Trans* nella Sintesi di Complessi del $\text{Pt(II)}$
Progetta la sintesi selettiva di *cis*-$[\text{PtCl}_2(\text{NH}_3)_2]$ e *trans*-$[\text{PtCl}_2(\text{NH}_3)_2]$ usando la serie dell'effetto *trans* ($\text{Cl}^- > \text{NH}_3$).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Sintesi dell'isomero *cis* (cisplatino)** a partire da $[\text{PtCl}_4]^{2-}$:
   - $[\text{PtCl}_4]^{2-} + \text{NH}_3 \to [\text{PtCl}_3(\text{NH}_3)]^- + \text{Cl}^-$.
   - Nella seconda sostituzione con $\text{NH}_3$, poiché $\text{Cl}^-$ ha effetto *trans* maggiore di $\text{NH}_3$, viene sostituito uno dei due $\text{Cl}^-$ in *trans* a un altro $\text{Cl}^-$ (quindi in *cis* all'$\text{NH}_3$ già presente) $\implies$ ***cis*-$[\text{PtCl}_2(\text{NH}_3)_2]$**.
2. **Sintesi dell'isomero *trans*** a partire da $[\text{Pt(NH}_3)_4]^{2+}$:
   - $[\text{Pt(NH}_3)_4]^{2+} + \text{Cl}^- \to [\text{PtCl(NH}_3)_3]^+ + \text{NH}_3$.
   - Nella seconda sostituzione con $\text{Cl}^-$, il $\text{Cl}^-$ già coordinato dirige il nuovo $\text{Cl}^-$ in posizione *trans* a sé $\implies$ ***trans*-$[\text{PtCl}_2(\text{NH}_3)_2]$**.

</details>

---

### Esercizio 8 — Reticoli Cristallini e Calcolo del Raggio Atomico
L'argento ($M = 107{,}87\ \text{g/mol}$) cristallizza in una cella cubica a facce centrate (*fcc*, $Z=4$) con densità $\rho = 10{,}50\ \text{g/cm}^3$. Calcola lo spigolo della cella $a$ e il raggio atomico $r$ di $\text{Ag}$ in pm.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Volume della cella:
   $$a^3 = \frac{Z \cdot M}{N_A \cdot \rho} = \frac{4 \cdot 107{,}87}{6{,}022 \times 10^{23} \cdot 10{,}50} = 6{,}824 \times 10^{-23}\ \text{cm}^3$$
   $$a = \sqrt[3]{68{,}24 \times 10^{-24}} = 4{,}086 \times 10^{-8}\ \text{cm} = \mathbf{408{,}6\ \text{pm}}.$$
2. In un reticolo *fcc*, gli atomi si toccano lungo la diagonale della faccia: $4r = a\sqrt{2}$:
   $$r = \frac{a\sqrt{2}}{4} = \frac{408{,}6 \cdot 1{,}4142}{4} = \mathbf{144{,}5\ \text{pm}}.$$

</details>

---

### Esercizio 9 — Difetti di Schottky vs Frenkel
Spiega perché $\text{NaCl}$ presenta prevalentemente difetti di Schottky mentre $\text{AgCl}$ presenta prevalentemente difetti di Frenkel, e come ciascun difetto influenza la densità del cristallo.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **$\text{NaCl}$ (Schottky)**: i raggi di $\text{Na}^+$ e $\text{Cl}^-$ sono relativamente simili e il numero di coordinazione è alto (6), quindi è energeticamente sfavorito inserire uno ione in un sito interstiziale; si formano coppie di vacanze cationiche/anioniche, che **diminuiscono la densità** (massa mancante a volume costante).
- **$\text{AgCl}$ (Frenkel)**: $\text{Ag}^+$ è più piccolo e polarizzabile ($d^{10}$, predilige anche coordinazione tetraedrica interstiziale), quindi migra facilmente in un sito interstiziale lasciando una vacanza. Poiché nessuno ione lascia il cristallo, la **densità resta invariata**.

</details>

---

### Esercizio 10 — Teoria delle Bande e Semiconduttori Drogati
Un cristallo di silicio ($E_g = 1{,}12\ \text{eV}$) viene drogato con tracce di boro ($\text{B}$) in una regione e di fosforo ($\text{P}$) in un'altra. Identifica il tipo di semiconduttore ($n$ o $p$), la posizione del livello impurezza nel diagramma a bande e i portatori maggioritari in ciascuna regione.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **Regione drogata con $\text{B}$ (gruppo 13, 3 $e^-$ di valenza)**: **semiconduttore di tipo $p$**. Crea un **livello accettore** vuoto appena sopra la banda di valenza (BV); elettroni della BV saltano nel livello accettore lasciando **lacune positive ($h^+$)** mobili come portatori maggioritari.
- **Regione drogata con $\text{P}$ (gruppo 15, 5 $e^-$ di valenza)**: **semiconduttore di tipo $n$**. Crea un **livello donatore** pieno appena sotto la banda di conduzione (BC); gli elettroni vengono facilmente promossi in BC, diventando i portatori maggioritari (**elettroni $e^-$**).

</details>

---

### Esercizio 11 — Regola dei 18 Elettroni
Applica la regola dei 18 elettroni (metodo neutro) per verificare il conteggio elettronico dei seguenti complessi e determinare l'eventuale ordine di legame metallo–metallo in $\text{Mn}_2(\text{CO})_{10}$:
(a) $\text{Cr(CO)}_6$; (b) $[\text{Mn(CO)}_5]^-$; (c) $[\text{Fe}(\eta^5\text{-Cp})(\text{CO})_2\text{Cl}]$; (d) $\text{Mn}_2(\text{CO})_{10}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **(a) $\text{Cr(CO)}_6$**: $\text{Cr}$ (gruppo 6) + $6 \times 2\ (\text{CO}) = 6 + 12 = \mathbf{18\ e^-}$.
- **(b) $[\text{Mn(CO)}_5]^-$**: $\text{Mn}$ (gruppo 7) + $5 \times 2\ (\text{CO}) + 1\ (\text{carica }-1) = \mathbf{18\ e^-}$.
- **(c) $[\text{Fe}(\eta^5\text{-Cp})(\text{CO})_2\text{Cl}]$**: $\text{Fe}$ (gruppo 8) + $5\ (\eta^5\text{-Cp}) + 2 \times 2\ (\text{CO}) + 1\ (\text{Cl}) = \mathbf{18\ e^-}$.
- **(d) $\text{Mn}_2(\text{CO})_{10}$**: senza legame $\text{Mn-Mn}$ ci sono $2(7) + 10(2) = 34\ e^-$ ($17\ e^-$ per $\text{Mn}$). Con **1 legame singolo $\text{Mn}-\text{Mn}$** (ordine di legame = 1), ciascun $\text{Mn}$ raggiunge **$18\ e^-$** (diamagnetico!).

</details>

---

### Esercizio 12 — Retrodonazione $\pi$ e Frequenze IR nei Carbonili
Ordina la seguente serie isoelettronica per **frequenza di stiramento $\tilde{\nu}(\text{CO})$ crescente** e giustifica: $[\text{V(CO)}_6]^-$, $\text{Cr(CO)}_6$, $[\text{Mn(CO)}_6]^+$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Tutte e tre le specie hanno $18\ e^-$ e geometria $O_h$, ma diversa carica sul centro metallico:
- Più il metallo è **ricco di elettroni (carico negativamente)**, più è forte la **retrodonazione $\pi$** negli orbitali $\pi^*$ antileganti di $\text{CO}$, che indebolisce il legame $\text{C}\equiv\text{O}$ abbassando $\tilde{\nu}(\text{CO})$.
- Ordine di $\tilde{\nu}(\text{CO})$ crescente:
  $$[\text{V(CO)}_6]^-\ (\sim 1860\ \text{cm}^{-1}) < \text{Cr(CO)}_6\ (\sim 2000\ \text{cm}^{-1}) < [\text{Mn(CO)}_6]^+\ (\sim 2090\ \text{cm}^{-1}).$$

</details>

---

### Esercizio 13 — Reazioni Elementari Organometalliche
Per la reazione $\text{IrCl(CO)(PPh}_3)_2 + \text{H}_2 \to \text{IrH}_2\text{Cl(CO)(PPh}_3)_2$ (complesso di Vaska): identifica il tipo di reazione, la variazione del numero di coordinazione, dello stato di ossidazione di $\text{Ir}$ e del conteggio elettronico.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **Tipo di reazione**: **Addizione ossidativa** di $\text{H}_2$ (stereochimica *cis*).
- **Numero di coordinazione**: passa da **4** (planare quadrato) a **6** (ottaedrico).
- **Stato di ossidazione di $\text{Ir}$**: passa da **$\text{Ir(I)}$** ($d^8$) a **$\text{Ir(III)}$** ($d^6$).
- **Conteggio elettronico**: passa da **$16\ e^-$** ($9 + 1 + 2 + 4$) a **$18\ e^-$** ($9 + 2 + 1 + 2 + 4$).

</details>

---

### Esercizio 14 — Catalisi di Wilkinson vs Ziegler-Natta
Qual è il ruolo della dissociazione di una fosfina $\text{PPh}_3$ nel catalizzatore di Wilkinson $\text{RhCl(PPh}_3)_3$, e qual è lo stadio chiave di crescita della catena nella polimerizzazione di Ziegler-Natta?

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Wilkinson**: la dissociazione reversibile di una $\text{PPh}_3$ genera la specie attiva coordinativamente insatura a **$14\ e^-$** ($\text{RhCl(PPh}_3)_2$), che ha un sito libero per legare sia $\text{H}_2$ (addizione ossidativa) che l'alchene.
2. **Ziegler-Natta**: lo stadio di crescita della catena polimerica è l'**inserzione migratoria 1,2** del legante alchilico (catena crescente) sull'olefina coordinata $\eta^2$ al centro $\text{Ti(IV)}$ (meccanismo Cossee-Arlman).

</details>

---

### Esercizio 15 — Bioinorganica: Emoglobina e Anidrasi Carbonica
Spiega brevemente: (a) quale variazione di stato di spin e di raggio ionico subisce $\text{Fe(II)}$ nell'emoglobina al legame con $\text{O}_2$; (b) perché $\text{Zn}^{2+}$ nell'anidrasi carbonica non svolge funzioni redox ma è un catalizzatore eccezionale per l'idratazione di $\text{CO}_2$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **(a) Emoglobina**: nella deossiemoglobina $\text{Fe(II)}$ ($d^6$) è pentacoordinato ad **alto spin** (raggio ionico grande, sporge di $\sim 40\ \text{pm}$ fuori dal piano dell'eme). Il legame di $\text{O}_2$ lo converte in esacoordinato a **basso spin** ($t_{2g}^6$, raggio più piccolo perché gli orbitali $e_g^*$ si svuotano), facendolo rientrare nel piano dell'eme e innescando il cambio conformazionale cooperativo tra le 4 subunità ($T \to R$).
- **(b) Anidrasi carbonica**: $\text{Zn}^{2+}$ ha configurazione $d^{10}$ (stabile, nessuna attività redox che genererebbe radicali tossici), ma agisce da potente **acido di Lewis** polarizzando la molecola d'acqua coordinata e abbassandone il $pK_a$ da $15{,}7$ a $\sim 7$. Così a pH fisiologico genera $\text{Zn-OH}^-$ fortemente nucleofilo che attacca $\text{CO}_2$ formando $\text{HCO}_3^-$.

</details>
