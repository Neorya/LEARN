# Capitolo 1 — Gruppi Funzionali, Nomenclatura IUPAC, Risonanza e Stereochimica

## 1. Gruppi Funzionali e Priorità IUPAC

La nomenclatura IUPAC individua la **catena principale** (contenente il gruppo funzionale a massima priorità e il maggior numero di insaturazioni/atomi di carbonio) e numera dando il locante più basso al gruppo principale.

| Priorità | Classe | Gruppo | Suffisso (principale) | Prefisso (sostituente) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Acido carbossilico | $-\text{COOH}$ | acido ...-oico | carbossi- |
| 2 | Estere | $-\text{COOR}$ | ...-oato di alchile | alcossicarbonil- |
| 3 | Alogenuro acilico | $-\text{COX}$ | alogenuro di ...-oile | alocarbonil- |
| 4 | Ammide | $-\text{CONR}_2$ | ...-ammide | carbamoil- |
| 5 | Nitrile | $-\text{C}\equiv\text{N}$ | ...-nitrile | ciano- |
| 6 | Aldeide | $-\text{CHO}$ | ...-ale | formil- / osso- |
| 7 | Chetone | $>\text{C=O}$ | ...-one | osso- |
| 8 | Alcol | $-\text{OH}$ | ...-olo | idrossi- |
| 9 | Ammina | $-\text{NH}_2$ | ...-ammina | ammino- |
| 10 | Alchene / Alchino | $\text{C=C}$ / $\text{C}\equiv\text{C}$ | -ene / -ino | alchenil- / alchinil- |
| 11 | Etere / Alogenuro / Nitro | $-\text{OR}$, $-\text{X}$, $-\text{NO}_2$ | *(solo prefissi)* | alcossi- / alo- / nitro- |

---

## 2. Risonanza e Acidità Organica (Regola ARIO)

La **risonanza** delocalizza elettroni $\pi$ o coppie solitarie attraverso orbitali $p$ paralleli adiacenti (sistemi coniugati), abbassando l'energia della molecola.
- Le frecce curve mostrano sempre il movimento di **elettroni** (dalla fonte ricca di $e^-$ verso l'atomo povero di $e^-$).
- Non si violano mai l'ottetto degli elementi del 2° periodo ($\text{C, N, O, F}$).

### Prevedere l'Acidità Organica ($pK_a$): Stabilità della Base Coniugata (ARIO)
Un acido $\text{HA}$ è tanto più forte (basso $pK_a$) quanto più è stabile la sua base coniugata $\text{A}^-$. Si valuta nell'ordine **ARIO**:
1. **A — Atomo**: lungo un periodo conta l'elettronegatività ($\text{CH}_4\ [50] < \text{NH}_3\ [38] < \text{H}_2\text{O}\ [15{,}7] < \text{HF}\ [3{,}2]$); lungo un gruppo conta la dimensione/polarizzabilità ($\text{HF} < \text{HCl} < \text{HBr} < \text{HI}\ [-10]$; $\text{ROH}\ [16] < \text{RSH}\ [10]$).
2. **R — Risonanza**: la delocalizzazione della carica negativa stabilizza enormemente $\text{A}^-$ (es. etanolo $pK_a \approx 16$ vs acido acetico $pK_a = 4{,}76$, dove lo ione acetato ha due forme limite equivalenti su due ossigeni).
3. **I — Effetto Induttivo**: gruppi elettron-attrattori ($-\text{F}, -\text{Cl}, -\text{CF}_3$) stabilizzano $\text{A}^-$ tramite legami $\sigma$ ($\text{CH}_3\text{COOH}\ [4{,}76]$ vs $\text{CF}_3\text{COOH}\ [0{,}23]$).
4. **O — Orbitale (ibridazione)**: maggiore è il carattere $s$, più gli elettroni sono vicini al nucleo e stabilizzati ($sp\ [50\% s] > sp^2\ [33\% s] > sp^3\ [25\% s]$). Perciò gli alchini terminali ($\text{RC}\equiv\text{CH}$, $pK_a \approx 25$) sono molto più acidi di alcheni ($44$) e alcani ($50$).

---

## 3. Stereochimica: Chiralità, $R/S$, Diastereoisomeri e Composti *Meso*

```mermaid
flowchart TD
    ISO["ISOMERI\n(stessa formula molecolare)"]
    ISO --> COST["Isomeri Costituzionali\n(diversa connettività)"]
    ISO --> STEREO["Stereoisomeri\n(stessa connettività, diversa disposizione 3D)"]
    STEREO --> EN["Enantiomeri\nImmagini speculari non sovrapponibili\n(stesse proprietà fisiche tranne rotazione ottica ±α)"]
    STEREO --> DIA["Diastereoisomeri\nNON immagini speculari\n(es. cis/trans, E/Z, epimeri; proprietà fisiche diverse)"]
```

### Regole di Cahn-Ingold-Prelog (CIP) per Configurazione $R/S$
Un carbonio $sp^3$ legato a 4 gruppi diversi è uno **stereocentro (centro chirale)**:
1. Assegna priorità $1 \to 4$ ai 4 sostituenti in base al **numero atomico $Z$** dell'atomo direttamente legato ($1 =$ $Z$ maggiore). In caso di parità, prosegui lungo le catene fino al primo punto di differenza (i legami multipli si contano come atomi duplicati/triplicati: $\text{C=O}$ vale come $\text{C}$ legato a due $\text{O}$).
2. Orienta il gruppo a priorità **4** (più bassa) lontano dall'osservatore (tratteggiato).
3. Segui il verso $1 \to 2 \to 3$:
   - Senso **orario** $\implies$ configurazione **$R$** (*Rectus*).
   - Senso **antiorario** $\implies$ configurazione **$S$** (*Sinister*).
   - *(Trucco d'esame: se il gruppo 4 è sul cuneo pieno verso di te, leggi $1 \to 2 \to 3$ e **inverti** il risultato!)*

### Composti *Meso* e Numero di Stereoisomeri
Una molecola con $n$ stereocentri ha al massimo $2^n$ stereoisomeri. Se però possiede un **piano di simmetria interno ($\sigma$)** (o centro di inversione $i$) che scambia stereocentri $R$ e $S$ identici, è un **composto *meso***: contiene centri chirali ma è complessivamente **achirale** (otticamente inattivo, sovrapponibile alla propria immagine speculare).
Esempio classico: **acido tartarico** ($n=2$): ha solo **3 stereoisomeri** — la coppia di enantiomeri $(2R,3R)$ e $(2S,3S)$, più il composto *meso* $(2R,3S) \equiv (2S,3R)$.

---

## 4. Analisi Conformazionale del Cicloesano

Il cicloesano adotta la **conformazione a sedia** (priva di tensione angolare e torsionale, tutti gli angoli $\approx 109{,}5^\circ$ e legami sfalsati).
- Ogni carbonio porta un legame **assiale** (verticale su/giù alternati) e uno **equatoriale** (inclinato verso l'esterno).
- Nell'**inversione d'anello (*ring flip*)**, tutti i legami assiali diventano equatoriali e viceversa, mentre i sostituenti **up** restano **up** e i **down** restano **down**.
- I sostituenti ingombranti preferiscono la posizione **equatoriale** per evitare le **interazioni 1,3-diassiali** (valori $A$: $-\text{CH}_3 = 7{,}3\ \text{kJ/mol}$, $-\text{C(CH}_3)_3 \approx 20\ \text{kJ/mol}$, che "blocca" la sedia!).

> **Esempio svolto (Cicloesano disostituito):**
> Confronta la stabilità di *cis*-1,4-dimetilcicloesano e *trans*-1,4-dimetilcicloesano.
> - In *trans*-1,4 (uno *up* in C1, uno *down* in C4): la conformazione più stabile è **(e, e)** (nessuna interazione 1,3-diassiale).
> - In *cis*-1,4 (entrambi *up*): entrambe le sedie sono **(a, e)** (un metile sempre assiale).
> Quindi il ***trans*-1,4-dimetilcicloesano** è termodinamicamente più stabile del *cis* di circa $7{,}3\ \text{kJ/mol}$.
