# Esame ed Esercizi Svolti — Chimica Organica

Raccolta di **15 esercizi e problemi d'esame universitario** di Chimica Organica (nomenclatura, acidità, stereochimica, meccanismi, sintesi multistadio, retrosintesi, cross-coupling e spettroscopia IR/MS/NMR) con soluzioni dettagliate in `<details>`.

---

### Esercizio 1 — Acidità Organica e Regola ARIO
Ordina i seguenti composti per **acidità crescente** ($pK_a$ decrescente) e giustifica usando ARIO:
(A) etanolo $\text{CH}_3\text{CH}_2\text{OH}$; (B) acido acetico $\text{CH}_3\text{COOH}$; (C) acido trifluoroacetico $\text{CF}_3\text{COOH}$; (D) etano $\text{CH}_3\text{CH}_3$; (E) acetilene $\text{HC}\equiv\text{CH}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Confrontiamo la stabilità delle basi coniugate:
- **(D) $\text{CH}_3\text{CH}_2^-$**: carica su carbonio $sp^3$ (poco elettronegativo, 25% $s$) $\implies pK_a \approx 50$ (meno acido).
- **(E) $\text{HC}\equiv\text{C}^-$**: carica su carbonio $sp$ (50% $s$, orbitale più vicino al nucleo) $\implies pK_a \approx 25$.
- **(A) $\text{CH}_3\text{CH}_2\text{O}^-$**: carica su ossigeno (più elettronegativo del carbonio), ma localizzata $\implies pK_a \approx 16$.
- **(B) $\text{CH}_3\text{COO}^-$**: carica su ossigeno **delocalizzata per risonanza** su due atomi di ossigeno equivalenti $\implies pK_a = 4{,}76$.
- **(C) $\text{CF}_3\text{COO}^-$**: risonanza + **forte effetto induttivo elettron-attrattore** ($-I$) dei tre atomi di fluoro $\implies pK_a = 0{,}23$ (più acido).

Ordine di acidità crescente: **$\text{D} < \text{E} < \text{A} < \text{B} < \text{C}$**.

</details>

---

### Esercizio 2 — Stereochimica: Configurazione $R/S$ e Composti *Meso*
Assegna la configurazione assoluta ($R$ o $S$) al 2-bromobutano in cui su C2 i legami sono: $-\text{Br}$ (cuneo pieno), $-\text{H}$ (tratteggiato), $-\text{CH}_2\text{CH}_3$ (in piano a destra), $-\text{CH}_3$ (in piano in basso a sinistra). Spiega poi perché il $(2R,3S)$-2,3-dibromobutano è otticamente inattivo.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Priorità CIP su C2**: (1) $-\text{Br}$ ($Z=35$) $>$ (2) $-\text{CH}_2\text{CH}_3$ (C legato a C,H,H) $>$ (3) $-\text{CH}_3$ (C legato a H,H,H) $>$ (4) $-\text{H}$ ($Z=1$).
2. Il gruppo (4) $-\text{H}$ è già tratteggiato (lontano dall'osservatore).
3. Seguendo il percorso $1\ (-\text{Br}) \to 2\ (-\text{Et}) \to 3\ (-\text{Me})$ ci si muove in senso **orario** $\implies$ **$(R)$-2-bromobutano**.
4. Il **$(2R,3S)$-2,3-dibromobutano** possiede un piano di simmetria interno $\sigma$ tra C2 e C3 (nella conformazione eclissata) che riflette il centro $R$ nel centro $S$ con identici sostituenti: è un **composto *meso***, quindi achirale e otticamente inattivo.

</details>

---

### Esercizio 3 — Analisi Conformazionale del Cicloesano
Disegna le due conformazioni a sedia del *cis*-1-*terz*-butil-3-metilcicloesano e determina quale è nettamente favorita all'equilibrio.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

In un cicloesano 1,3-disostituito *cis* (entrambi i sostituenti *up*):
- **Sedia 1**: entrambi i sostituenti sono **equatoriali (e, e)** $\implies$ zero interazioni 1,3-diassiali.
- **Sedia 2** (dopo *ring flip*): entrambi i sostituenti sono **assiali (a, a)** $\implies$ fortissime interazioni 1,3-diassiali ($\Delta G^\circ > 27\ \text{kJ/mol}$).
Pertanto la **Sedia 1 (e, e)** è favorita al $>99{,}99\%$.

</details>

---

### Esercizio 4 — Competizione $S_N2$ vs $E2$
Prevedi il prodotto principale (con stereochimica) delle seguenti reazioni sul $(R)$-2-bromobutano:
(a) con $\text{NaCN}$ in DMSO;
(b) con $t\text{-BuOK}$ in $t\text{-BuOH}$ a caldo;
(c) con $\text{EtONa}$ in $\text{EtOH}$ a caldo.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Il substrato è un alogenuro **secondario ($2^\circ$)**:
- **(a) $\text{NaCN}$ / DMSO**: $\text{CN}^-$ è un ottimo nucleofilo ma base debole, in solvente polare aprotico $\implies$ **$S_N2$** con inversione di Walden $\implies$ **$(S)$-2-metilbutanonitrile**.
- **(b) $t\text{-BuOK}$ / $t\text{-BuOH}$**: base forte e molto ingombrata $\implies$ **$E2$ di Hofmann** (alchene meno sostituito) $\implies$ **1-butene**.
- **(c) $\text{EtONa}$ / $\text{EtOH}$**: base forte e piccola $\implies$ **$E2$ di Zaitsev** (alchene più sostituito e meno ingombrato) $\implies$ **$(E)$-2-butene** (prodotto maggioritario).

</details>

---

### Esercizio 5 — Trasposizione Carbocationica in $S_N1$ / Addizione Elettrofila
Qual è il prodotto maggioritario dell'addizione di $\text{HBr}$ al 3-metil-1-butene? Spiega il meccanismo.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Protonazione di C1 (Markovnikov) forma il carbocatione **secondario** $\text{CH}_3-\text{CH}(\text{CH}_3)-\text{CH}^+-\text{CH}_3$.
2. **Shift 1,2 di idruro ($\text{H}^-$)** da C3 a C2 genera il carbocatione **terziario** molto più stabile: $(\text{CH}_3)_2\text{C}^+-\text{CH}_2\text{CH}_3$.
3. Attacco nucleofilo di $\text{Br}^-$ sul carbocatione terziario $\implies$ **2-bromo-2-metilbutano** (prodotto maggioritario).

</details>

---

### Esercizio 6 — Regioselettività e Stereochimica su Alcheni
Trattando l'1-metilcicloesene con: (a) 1. $\text{BH}_3\cdot\text{THF}$, 2. $\text{H}_2\text{O}_2/\text{NaOH}$; (b) $\text{Br}_2$ in $\text{CCl}_4$. Indica i prodotti con la corretta stereochimica.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **(a) Idroborazione-ossidazione**: addizione **anti-Markovnikov** e ***syn*** ($\text{H}$ su C1 e $\text{OH}$ su C2 dalla stessa faccia) $\implies$ racemato di ***trans*-2-metilcicloesanolo** (il metile su C1 e l'$\text{OH}$ su C2 risultano *trans*!).
- **(b) Bromurazione ($\text{Br}_2/\text{CCl}_4$)**: via ione bromonio ciclico, addizione ***anti*** $\implies$ racemato di ***trans*-1,2-dibromo-1-metilcicloesano**.

</details>

---

### Esercizio 7 — Aromaticità (Regola di Hückel)
Classifica le seguenti specie come **aromatiche**, **antiaromatiche** o **non aromatiche**: (a) anione ciclopentadienile $\text{C}_5\text{H}_5^-$; (b) catione ciclopentadienile $\text{C}_5\text{H}_5^+$; (c) furano; (d) ciclobutadiene.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **(a) $\text{C}_5\text{H}_5^-$**: ciclico, planare, completamente coniugato, $6\ e^-\ \pi$ ($4(1)+2$) $\implies$ **Aromatico**.
- **(b) $\text{C}_5\text{H}_5^+$**: ciclico, planare, completamente coniugato, $4\ e^-\ \pi$ ($4n$) $\implies$ **Antiaromatico**.
- **(c) Furano ($\text{C}_4\text{H}_4\text{O}$)**: una delle due coppie solitarie dell'ossigeno entra in coniugazione $p$ completando $6\ e^-\ \pi$ $\implies$ **Aromatico**.
- **(d) Ciclobutadiene**: ciclico, planare, coniugato, $4\ e^-\ \pi$ $\implies$ **Antiaromatico**.

</details>

---

### Esercizio 8 — Sintesi SEAr su Benzeni Disostituiti
Proponi una sequenza sintetica efficiente a partire dal benzene per ottenere: (a) acido *m*-bromobenzoico; (b) *p*-propilnitrobenzene.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **(a) Acido *m*-bromobenzoico**:
  1. Alchilazione di Friedel-Crafts: $\text{CH}_3\text{Cl}/\text{AlCl}_3 \to$ toluene.
  2. Ossidazione benzilica: $\text{KMnO}_4, \text{H}_2\text{O}, \Delta$ (poi $\text{H}_3\text{O}^+$) $\to$ acido benzoico ($-\text{COOH}$ è *meta*-orientante!).
  3. Bromurazione: $\text{Br}_2 / \text{FeBr}_3 \to$ **acido *m*-bromobenzoico**.
- **(b) *p*-propilnitrobenzene** (attenzione: non usare 1-cloropropano/$\text{AlCl}_3$ che traspone a isopropile!):
  1. Acilazione di Friedel-Crafts: $\text{CH}_3\text{CH}_2\text{COCl}/\text{AlCl}_3 \to$ propiofenone.
  2. Riduzione di Clemmensen ($\text{Zn(Hg)}/\text{HCl}$) o Wolff-Kishner ($\text{NH}_2\text{NH}_2/\text{KOH},\Delta$) $\to$ propilbenzene ($-\text{Pr}$ è *o/p*-orientante).
  3. Nitrazione: $\text{HNO}_3/\text{H}_2\text{SO}_4 \to$ ***p*-propilnitrobenzene** (separato dall'isomero *orto*).

</details>

---

### Esercizio 9 — Chimica del Carbonile: Grignard e Protezione con Acetali
Come trasformeresti il 4-oxopentanoato di etile ($\text{CH}_3\text{COCH}_2\text{CH}_2\text{COOEt}$) in 5-idrossi-5-metilesan-2-one usando un reattivo di Grignard?

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Il chetone è più reattivo dell'estere verso $\text{CH}_3\text{MgBr}$, quindi va **protetto** prima della reazione di Grignard:
1. **Protezione selettiva del chetone**: glicole etilenico ($\text{HOCH}_2\text{CH}_2\text{OH}$), $\text{TsOH}$ cat., rimozione di $\text{H}_2\text{O}$ $\to$ acetale ciclico sul chetone (l'estere non reagisce).
2. **Reazione di Grignard sull'estere**: 2 eq. di $\text{CH}_3\text{MgBr}$ in THF anidro $\to$ trasforma l'estere in alcol terziario $-\text{C(OH)(CH}_3)_2$.
3. **Deprotezione acida**: $\text{H}_3\text{O}^+$ acquoso idrolizza l'acetale rigenerando il chetone $\implies$ **5-idrossi-5-metilesan-2-one**.

</details>

---

### Esercizio 10 — Reazione di Wittig
Progetta la sintesi del metilenecicloesano a partire dal cicloesanone e dal bromometano ($\text{CH}_3\text{Br}$).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Preparazione dell'ilide di fosforo**:
   - $\text{Ph}_3\text{P} + \text{CH}_3\text{Br} \xrightarrow{S_N2} [\text{Ph}_3\text{P}^+-\text{CH}_3]\text{Br}^-$ (sale di fosfonio).
   - Deprotonazione con base forte ($n\text{-BuLi}$ in THF) $\to \text{Ph}_3\text{P}^+-\text{C}^-\text{H}_2$.
2. **Reazione di Wittig**: aggiunta di cicloesanone all'ilide $\to$ formazione di ossafosfetano intermedio ed eliminazione di $\text{Ph}_3\text{P=O}$ $\implies$ **metilenecicloesano** (con doppio legame esociclico regiospecifico).

</details>

---

### Esercizio 11 — Condensazione Aldolica e di Claisen
Scrivi il prodotto principale di: (a) autocondensazione aldolica dell'acetaldeide ($\text{CH}_3\text{CHO}$) con $\text{NaOH}$ acquoso a caldo; (b) condensazione di Claisen dell'acetato di etile con $\text{NaOEt/EtOH}$ seguita da $\text{H}_3\text{O}^+$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **(a) Aldolica a caldo**: l'enolato $\text{CH}_2=\text{CH}-\text{O}^-$ attacca una seconda molecola di $\text{CH}_3\text{CHO}$ dando 3-idrossibutanale, che a caldo disidrata (E1cb) formando **$(E)$-2-butenale (crotonaldeide)**: $\text{CH}_3\text{CH=CH-CHO}$.
- **(b) Claisen**: l'enolato di $\text{CH}_3\text{COOEt}$ attacca il carbonile di un secondo estere con espulsione di $\text{EtO}^-$, seguito da deprotonazione irreversibile e work-up acido $\implies$ **acetoacetato di etile** ($\text{CH}_3\text{COCH}_2\text{COOEt}$).

</details>

---

### Esercizio 12 — Ammine e Sali di Diazonio
Partendo dal benzene, sintetizza l'*m*-fluorofenolo o il *p*-bromobenzonitrile. Svolgi la sintesi del ***p*-bromobenzonitrile**.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Bromurazione**: $\text{C}_6\text{H}_6 + \text{Br}_2/\text{FeBr}_3 \to$ bromobenzene ($-\text{Br}$ è *o/p*-orientante).
2. **Nitrazione**: $\text{HNO}_3/\text{H}_2\text{SO}_4 \to$ *p*-bromonitrobenzene (separato da *orto*).
3. **Riduzione**: $\text{Fe/HCl}$ (poi $\text{NaOH}$) $\to$ *p*-bromoanilina.
4. **Diazotazione**: $\text{NaNO}_2 / \text{HCl}, 0^\circ\text{C} \to$ cloruro di *p*-bromobenzendiazonio.
5. **Reazione di Sandmeyer**: $\text{CuCN} \to$ ***p*-bromobenzonitrile**.

</details>

---

### Esercizio 13 — Cross-Coupling di Suzuki-Miyaura
Come sintetizzeresti il 4-metilbifenile mediante accoppiamento di Suzuki-Miyaura? Indica i reagenti, il catalizzatore e i tre stadi del ciclo catalitico.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- **Reagenti**: 4-bromotoluene ($\text{p-Me-C}_6\text{H}_4\text{-Br}$) + acido fenilboronico ($\text{Ph-B(OH)}_2$).
- **Condizioni**: $\text{Pd(PPh}_3)_4$ (catalizzatore, 1–5 mol\%) + base ($\text{K}_2\text{CO}_3$ o $\text{NaOH}$ aq.) in THF/$\text{H}_2\text{O}$ a riflusso.
- **Ciclo catalitico**:
  1. **Addizione ossidativa** di $\text{Ar-Br}$ su $\text{Pd}(0) \to \text{Ar-Pd(II)-Br}$.
  2. **Transmetallazione** (attivata dalla base che forma il boronato $[\text{Ph-B(OH)}_3]^-$) $\to \text{Ar-Pd(II)-Ph}$.
  3. **Eliminazione riduttiva** $\to$ rilascio del **4-metilbifenile** e rigenerazione di $\text{Pd}(0)$.

</details>

---

### Esercizio 14 — Spettrometria di Massa e IR
Un composto incognito mostra nello spettro di massa due picchi di pari intensità ($1:1$) a $m/z = 122$ e $m/z = 124$, e un picco base molto intenso a $m/z = 43$. Nell'IR sono assenti bande sopra $3000\ \text{cm}^{-1}$ e tra $1600\text{–}1800\ \text{cm}^{-1}$. Proponi una struttura compatibile.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Rapporto $M : M+2 = 1:1$ a $122/124 \implies$ presenza di **1 atomo di bromo** ($^{79}\text{Br} = 79$, $^{81}\text{Br} = 81$).
2. Massa residua: $122 - 79 = 43\ \text{Da}$, che corrisponde esattamente a un gruppo propile/isopropile $-\text{C}_3\text{H}_7$ ($3 \times 12 + 7 = 43$, coerente con il picco base $m/z=43$ ottenuto per perdita del radicale $\text{Br}^\bullet$!).
3. Assenza di bande IR per $\text{O-H}$, $\text{C=O}$ o $\text{C=C}$ conferma un alogenuro saturo ($\text{C}_3\text{H}_7\text{Br}$, $\text{IHD}=0$).
4. **Strutture compatibili**: **1-bromopropano** o **2-bromopropano** (distinguibili immediatamente via $^1\text{H}$ NMR!).

</details>

---

### Esercizio 15 — Determinazione Strutturale Completa (IHD + IR + $^1\text{H}$ NMR)
Determina la struttura di un composto di formula $\text{C}_8\text{H}_8\text{O}$ con i seguenti dati spettroscopici:
- **IR**: banda intensa a $1685\ \text{cm}^{-1}$ (assenza di banda larga $\text{O-H}$).
- **$^1\text{H}$ NMR**: $\delta\ 2{,}60$ (singoletto, $3\text{H}$); $\delta\ 7{,}45\text{–}7{,}96$ (multipletti, $5\text{H}$).
- **$^{13}\text{C}$ NMR**: 6 segnali totali, tra cui uno a $\delta\ 198\ \text{ppm}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **IHD**: $\frac{2(8)+2-8}{2} = 5$ $\implies$ un anello benzenico ($4$) + un doppio legame $\text{C=O}$ ($1$).
2. **$^1\text{H}$ NMR**: $5\text{H}$ tra $7{,}45$ e $7{,}96\ \text{ppm}$ indicano un **anello benzenico monosostituito** ($\text{Ph}-$). Un singoletto di $3\text{H}$ a $2{,}60\ \text{ppm}$ indica un metile legato a un carbonile ($\text{CH}_3-\text{C=O}$).
3. **IR & $^{13}\text{C}$ NMR**: la banda a $1685\ \text{cm}^{-1}$ è un **chetone coniugato** (abbassato da $1715$ a $1685\ \text{cm}^{-1}$ per coniugazione con il fenile); il segnale $^{13}\text{C}$ a $198\ \text{ppm}$ conferma il carbonile chetonico (6 segnali totali: 4 aromatici per simmetria + 1 $\text{C=O}$ + 1 $\text{CH}_3$).
4. **Struttura**: **acetofenone** ($\text{Ph-CO-CH}_3$).

</details>
