# Capitolo 5 — Spettroscopia Organica: IR, Spettrometria di Massa, $^1\text{H}$ e $^{13}\text{C}$ NMR

## 1. Indice di Deficienza di Idrogeno (IHD / Gradi di Insaturazione)

Data la formula molecolare $\text{C}_c\text{H}_h\text{N}_n\text{O}_o\text{X}_x$ (dove $\text{X} = \text{F, Cl, Br, I}$), il numero totale di **anelli + legami $\pi$** è:
$$\text{IHD} = \frac{2c + 2 + n - h - x}{2}$$
*(L'ossigeno e lo zolfo non modificano la formula).*
- $\text{IHD} = 1$: un doppio legame o un anello.
- $\text{IHD} = 2$: un triplo legame, due doppi legami o due anelli.
- $\text{IHD} \ge 4$: forte indizio di un **anello benzenico** (1 anello + 3 legami $\pi$ = 4).

---

## 2. Spettroscopia Infrarossa (IR)

L'IR misura le vibrazioni di stiramento (*stretching*) e piegamento (*bending*) dei legami che variano il momento di dipolo molecolare. La frequenza in numeri d'onda $\tilde{\nu}$ ($\text{cm}^{-1}$) obbedisce alla legge di Hooke:
$$\tilde{\nu} = \frac{1}{2\pi c}\sqrt{\frac{k}{\mu}}$$
Legami più forti ($k$ maggiore: $\text{C}\equiv\text{C} > \text{C=C} > \text{C}-\text{C}$) e atomi più leggeri ($\mu$ minore: $\text{C}-\text{H}$ vs $\text{C}-\text{C}$) assorbono a $\tilde{\nu}$ più alti.

| Banda ($\text{cm}^{-1}$) | Forma / Intensità | Gruppo Funzionale |
| :--- | :--- | :--- |
| **$3200\text{–}3600$** | Larga e intensa | $\text{O}-\text{H}$ di alcoli (legame H) |
| **$2500\text{–}3300$** | Molto larga | $\text{O}-\text{H}$ di acidi carbossilici |
| **$3300\text{–}3500$** | Media (1 picco = $2^\circ$, 2 picchi = $1^\circ$) | $\text{N}-\text{H}$ di ammine/ammidi |
| **$2850\text{–}3100$** | Media | $\text{C}-\text{H}$ ($<3000$: $sp^3$; $3000\text{–}3100$: $sp^2$; $\approx 3300$: $sp$) |
| **$2100\text{–}2260$** | Stretta | $\text{C}\equiv\text{C}$ ($2150$) e $\text{C}\equiv\text{N}$ ($2250$) |
| **$1650\text{–}1800$** | Molto intensa e stretta | **$\text{C=O}$**: anidridi ($1810/1760$), esteri ($1735$), aldeidi ($1725$), chetoni ($1715$), acidi ($1710$), ammidi ($1650$). La coniugazione abbassa $\tilde{\nu}$ di $\sim 20\text{–}30\ \text{cm}^{-1}$! |

---

## 3. Spettrometria di Massa (MS)

Un fascio elettronico ($70\ \text{eV}$) ionizza la molecola formando il **catione radicale molecolare $M^{+\bullet}$** ($m/z =$ massa molare esatta) che poi si frammenta:
- **Picco base**: il frammento più intenso (intensità relativa = $100\%$).
- **Regola dell'azoto**: una molecola organica neutra con un numero **dispari** di atomi di azoto ha massa molecolare $M$ **dispari**; con $0$ o un numero **pari** di $\text{N}$ ha massa **pari**.
- **Cluster isotopici diagnostici**:
  - **Cloro ($\text{Cl}$)**: $^{35}\text{Cl} : {}^{37}\text{Cl} \approx 3 : 1 \implies$ picchi $M : M+2$ in rapporto **$3:1$**.
  - **Bromo ($\text{Br}$)**: $^{79}\text{Br} : {}^{81}\text{Br} \approx 1 : 1 \implies$ picchi $M : M+2$ in rapporto **$1:1$**.
- **Frammentazioni tipiche**: perdita di $\text{H}_2\text{O}$ ($M-18$, alcoli), $\alpha$-scissione in chetoni/ammine, **riarrangiamento di McLafferty** (carbonili con $\gamma$-$\text{H}$), ione tropilio ($m/z = 91$, composti benzilici $\text{Ph-CH}_2\text{-R}$).

---

## 4. Spettroscopia $^1\text{H}$ e $^{13}\text{C}$ NMR

I nuclei con spin $I = \tfrac{1}{2}$ ($^1\text{H}$, $^{13}\text{C}$, $^{19}\text{F}$, $^{31}\text{P}$) posti in un campo magnetico $B_0$ assorbono onde radio a frequenze dipendenti dal loro ambiente elettronico (**schermatura**). La posizione del segnale è il **chemical shift $\delta$** (in ppm, rispetto a $\text{TMS} = 0\ \text{ppm}$).

### Quattro Informazioni dallo Spettro $^1\text{H}$ NMR
1. **Numero di segnali**: numero di gruppi di protoni chimicamente non equivalenti.
2. **Posizione ($\delta$, ppm)**:
   - $0{,}8\text{–}1{,}8$: $\text{C}-\text{H}$ alchilici ($-\text{CH}_3 < -\text{CH}_2- < -\text{CH}<$).
   - $2{,}0\text{–}2{,}6$: protoni in $\alpha$ a $\text{C=O}$, $\text{C}\equiv\text{C}$ o anello aromatico (benzilici).
   - $3{,}2\text{–}4{,}5$: protoni legati a carbonio con atomo elettronegativo ($\text{H-C-O}$, $\text{H-C-Cl}$).
   - $4{,}5\text{–}6{,}5$: protoni vinilici ($\text{C=C-H}$).
   - $6{,}5\text{–}8{,}5$: protoni **aromatici** ($\text{Ar-H}$, deschermati dalla corrente d'anello!).
   - $9{,}0\text{–}10{,}0$: protoni **aldeidici** ($\text{R-CHO}$).
   - $10{,}5\text{–}12{,}5$: protoni **carbossilici** ($\text{R-COOH}$).
3. **Integrazione (area del picco)**: proporzionale al numero relativo di protoni in quel segnale.
4. **Molteplicità (regola $n+1$)**: un protone accoppiato a $n$ protoni vicinali equivalenti (tipicamente a 3 legami, $^3J$) si scinde in **$n+1$ picchi** con intensità date dal triangolo di Pascal (singoletto $1$, doppietto $1:1$, tripletto $1:2:1$, quartetto $1:3:3:1$).
   - *Pattern diagnostico celeberrimo*: **gruppo etile ($-\text{CH}_2\text{CH}_3$)** = un **tripletto** ($3\text{H}$) + un **quartetto** ($2\text{H}$).
   - *Gruppo isopropile ($-\text{CH(CH}_3)_2$)* = un **doppietto** ($6\text{H}$) + un **settetto** ($1\text{H}$).
   - *Anello benzenico para-disostituito*: due doppietti simmetrici ($2\text{H}$ ciascuno) nella regione aromatica ($7\text{–}8\ \text{ppm}$).

### Spettroscopia $^{13}\text{C}$ NMR (Disaccoppiata dai Protoni)
Ogni carbonio chimicamente distinto genera un **singoletto** ($\delta$ da $0$ a $220\ \text{ppm}$):
- $0\text{–}50\ \text{ppm}$: $\text{C}\ sp^3$ alchilici.
- $50\text{–}90\ \text{ppm}$: $\text{C}-\text{O}$, $\text{C}-\text{N}$, $\text{C}\equiv\text{C}$.
- $100\text{–}160\ \text{ppm}$: $\text{C=C}$ e carboni aromatici.
- $160\text{–}185\ \text{ppm}$: $\text{C=O}$ di acidi, esteri, ammidi.
- $190\text{–}220\ \text{ppm}$: $\text{C=O}$ di **aldeidi e chetoni**.
- **DEPT-135**: distingue $\text{CH}_3$ e $\text{CH}$ (picchi verso l'alto), $\text{CH}_2$ (picchi verso il basso) e carboni quaternari $\text{C}_q$ (assenti).

### Esempio Svolto (Determinazione Strutturale)
**Dati:** Formula $\text{C}_4\text{H}_8\text{O}_2$. IR: banda forte a $1740\ \text{cm}^{-1}$, assenza di banda larga $\text{O-H}$. $^1\text{H}$ NMR: $\delta\ 1{,}25$ (t, $3\text{H}$), $\delta\ 2{,}05$ (s, $3\text{H}$), $\delta\ 4{,}12$ (q, $2\text{H}$).
**Deduzione:**
1. $\text{IHD} = \frac{2(4)+2-8}{2} = 1$ (un legame $\pi$ del carbonile).
2. IR a $1740\ \text{cm}^{-1}$ senza $\text{O-H} \implies$ **estere**.
3. Tripletto ($1{,}25$, $3\text{H}$) + quartetto deschermato ($4{,}12$, $2\text{H}$) $\implies -\text{O}-\text{CH}_2\text{CH}_3$ (il $\text{CH}_2$ è legato direttamente all'ossigeno dell'estere!).
4. Singoletto a $2{,}05\ \text{ppm}$ ($3\text{H}$) $\implies \text{CH}_3-\text{C(=O)}-$.
5. **Struttura**: **acetato di etile** ($\text{CH}_3\text{COOCH}_2\text{CH}_3$).
