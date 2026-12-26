# Capitolo 2 — Legame Chimico: Lewis, VSEPR, Ibridazione e Teoria degli Orbitali Molecolari (MO)

## 1. Tipi di Legame Chimico

Un legame chimico si forma quando l'energia potenziale del sistema legato è inferiore a quella degli atomi separati. In prima approssimazione, la differenza di elettronegatività $\Delta\chi = |\chi_A - \chi_B|$ classifica il carattere del legame:
- **Covalente puro (apolare)**: $\Delta\chi \approx 0$ (es. $\text{Cl}_2$, $\text{CH}_4$ con $\Delta\chi = 0{,}35$).
- **Covalente polare**: $0{,}4 \lesssim \Delta\chi \lesssim 1{,}7$ (es. $\text{HCl}$, $\text{H}_2\text{O}$). Genera un momento di dipolo $\vec{\mu} = q\vec{d}$ (espresso in Debye, $1\ \text{D} = 3{,}336 \times 10^{-30}\ \text{C}\cdot\text{m}$).
- **Ionico**: $\Delta\chi \gtrsim 1{,}7$ (tipicamente metallo + non metallo, es. $\text{NaCl}$, $\text{MgO}$).
- **Metallico**: reticolo di cationi immersi in un "mare" di elettroni di valenza delocalizzati (spiegato rigorosamente dalla teoria delle bande).

### Legame Ionico, Energia Reticolare e Ciclo di Born-Haber
L'**energia reticolare** $U$ è l'energia richiesta per dissociare 1 mole di solido ionico nei suoi ioni gassosi (o rilasciata nella formazione, a seconda della convenzione di segno). L'equazione di **Born-Landé** mostra che $|U|$ cresce con le cariche ioniche $|z_+ z_-|$ e diminuisce con la distanza interionica $r_0$:
$$|U| \propto \frac{|z_+ z_-|}{r_0}$$
Ad esempio, $\text{MgO}$ ($+2/-2$, $r_0$ piccolo) ha energia reticolare quasi quadrupla rispetto a $\text{NaF}$ ($+1/-1$), spiegando il suo punto di fusione altissimo ($2852\ ^\circ\text{C}$).
Tramite il **ciclo di Born-Haber** (applicazione della legge di Hess) si ricava $U$ sperimentalmente combinando entalpia di sublimazione, energia di dissociazione, energia di ionizzazione, affinità elettronica ed entalpia standard di formazione $\Delta H_f^\circ$.

---

## 2. Strutture di Lewis, Carica Formale e Risonanza

### Algoritmo in 5 Passi per Disegnare una Struttura di Lewis
1. **Conta gli elettroni di valenza totali** (somma i numeri di gruppo per gli elementi dei blocchi $s$ e $p$; aggiungi 1 $e^-$ per ogni carica negativa, sottrai 1 $e^-$ per ogni carica positiva).
2. **Scegli l'atomo centrale** (generalmente il meno elettronegativo, mai $\text{H}$ né $\text{F}$).
3. **Collega gli atomi periferici** con legami singoli (2 $e^-$ ciascuno).
4. **Completa gli ottetti** degli atomi periferici con coppie solitarie, poi poni gli eventuali elettroni residui sull'atomo centrale.
5. **Forma legami multipli** se l'atomo centrale non raggiunge l'ottetto, e verifica la **carica formale (CF)** di ogni atomo:
$$\text{CF} = V - \left(N_{\text{non leg}} + \frac{N_{\text{leg}}}{2}\right)$$
dove $V$ sono gli elettroni di valenza dell'atomo isolato. La struttura migliore minimizza $|\text{CF}|$ e colloca le cariche formali negative sugli atomi più elettronegativi.

### Eccezioni all'Ottetto
- **Ottetto incompleto**: $\text{BeCl}_2$ (4 $e^-$), $\text{BF}_3$ (6 $e^-$, acido di Lewis).
- **Specie radicaliche** (numero dispari di $e^-$): $\text{NO}$ (11 $e^-$), $\text{NO}_2$ (17 $e^-$).
- **Ottetto espanso** (elementi dal 3° periodo in poi): $\text{PCl}_5$ (10 $e^-$), $\text{SF}_6$ (12 $e^-$), $\text{XeF}_4$ (12 $e^-$), $\text{SO}_4^{2-}$.

### Risonanza
Quando più strutture di Lewis equivalenti (o comparabili) differiscono **solo per la posizione degli elettroni** (mai dei nuclei), la molecola reale è un **ibrido di risonanza** più stabile di ogni singola forma limite.
Esempio: nello ione carbonato $\text{CO}_3^{2-}$, le 3 forme limite equivalenti implicano che tutti e tre i legami $\text{C}-\text{O}$ siano identici con **ordine di legame** $= \frac{1+1+2}{3} = 1{,}33$.

---

## 3. Teoria VSEPR e Polarità Molecolare

La teoria **VSEPR** (*Valence Shell Electron Pair Repulsion*) predice la geometria tridimensionale minimizzando la repulsione tra i **domini elettronici** (numero sterico $\text{SN} = \text{atomi legati} + \text{coppie solitarie}$ sull'atomo centrale).
Ordine di repulsione: $\text{LP}-\text{LP} > \text{LP}-\text{BP} > \text{BP}-\text{BP}$ (dove LP = *lone pair*, BP = *bonding pair*). Per questo l'angolo di legame diminuisce nella serie $\text{CH}_4\ (109{,}5^\circ) > \text{NH}_3\ (107^\circ) > \text{H}_2\text{O}\ (104{,}5^\circ)$.

| SN | Geometria Elettronica | Coppie Solitarie (LP) | Geometria Molecolare | Angoli Tipici | Esempi | Ibridazione |
| :-: | :--- | :-: | :--- | :--- | :--- | :-: |
| **2** | Lineare | 0 | Lineare | $180^\circ$ | $\text{CO}_2$, $\text{BeCl}_2$, $\text{HCN}$ | $sp$ |
| **3** | Trigonale planare | 0 | Trigonale planare | $120^\circ$ | $\text{BF}_3$, $\text{CO}_3^{2-}$, $\text{H}_2\text{CO}$ | $sp^2$ |
| **3** | Trigonale planare | 1 | Piegata (angolare) | $<120^\circ$ | $\text{SO}_2$, $\text{O}_3$, $\text{NO}_2^-$ | $sp^2$ |
| **4** | Tetraedrica | 0 | Tetraedrica | $109{,}5^\circ$ | $\text{CH}_4$, $\text{NH}_4^+$, $\text{SO}_4^{2-}$ | $sp^3$ |
| **4** | Tetraedrica | 1 | Piramidale trigonale | $\approx 107^\circ$ | $\text{NH}_3$, $\text{PCl}_3$, $\text{H}_3\text{O}^+$ | $sp^3$ |
| **4** | Tetraedrica | 2 | Piegata (angolare) | $\approx 104{,}5^\circ$ | $\text{H}_2\text{O}$, $\text{OF}_2$, $\text{SCl}_2$ | $sp^3$ |
| **5** | Bipiramidale trigonale | 0 | Bipiramidale trigonale | $90^\circ, 120^\circ$ | $\text{PCl}_5$ | $sp^3d$ |
| **5** | Bipiramidale trigonale | 1 | Altalena (*seesaw*) | $<90^\circ, <120^\circ$ | $\text{SF}_4$ | $sp^3d$ |
| **5** | Bipiramidale trigonale | 2 | A forma di T | $<90^\circ$ | $\text{ClF}_3$ | $sp^3d$ |
| **5** | Bipiramidale trigonale | 3 | Lineare | $180^\circ$ | $\text{XeF}_2$, $\text{I}_3^-$ | $sp^3d$ |
| **6** | Ottaedrica | 0 | Ottaedrica | $90^\circ$ | $\text{SF}_6$ | $sp^3d^2$ |
| **6** | Ottaedrica | 1 | Piramidale a base quadrata | $<90^\circ$ | $\text{BrF}_5$, $\text{XeOF}_4$ | $sp^3d^2$ |
| **6** | Ottaedrica | 2 | Planare quadrata | $90^\circ$ | $\text{XeF}_4$, $\text{ICl}_4^-$ | $sp^3d^2$ |

> **Nota sulla polarità:** Una molecola con legami polari è **apolare** se i vettori di dipolo si annullano per simmetria (es. $\text{CO}_2$, $\text{BF}_3$, $\text{CCl}_4$, $\text{SF}_6$, $\text{XeF}_4$). È **polare** se la somma vettoriale $\vec{\mu}_{\text{tot}} \ne 0$ (es. $\text{H}_2\text{O}$, $\text{NH}_3$, $\text{CHCl}_3$, $\text{SF}_4$).

---

## 4. Teoria del Legame di Valenza (VB) e Ibridazione

Nella teoria VB, un legame covalente deriva dalla sovrapposizione di due orbitali atomici contenenti elettroni spaiati:
- **Legame $\sigma$**: sovrapposizione frontale lungo l'asse internucleare (simmetria cilindrica, permette la libera rotazione).
- **Legame $\pi$**: sovrapposizione laterale di orbitali $p$ paralleli (blocca la rotazione attorno al legame).
  - Legame singolo = $1\sigma$.
  - Legame doppio = $1\sigma + 1\pi$.
  - Legame triplo = $1\sigma + 2\pi$.

Per spiegare gli angoli sperimentali (es. $109{,}5^\circ$ in $\text{CH}_4$), si combinano linearmente gli orbitali atomici dello stesso atomo formando **orbitali ibridi** ($sp$, $sp^2$, $sp^3$). Il numero di orbitali ibridi generati è sempre uguale al numero di orbitali atomici combinati.

---

## 5. Teoria degli Orbitali Molecolari (MO)

La teoria VB fallisce nel prevedere il **paramagnetismo** dell'ossigeno molecolare $\text{O}_2$. La teoria MO risolve il problema combinando linearmente gli orbitali atomici di tutta la molecola (**LCAO**):
$$\psi_{\text{legante}} = c_1\phi_A + c_2\phi_B \quad (\text{energia più bassa}), \qquad \psi^*_{\text{antilegante}} = c_1\phi_A - c_2\phi_B \quad (\text{energia più alta})$$

L'**ordine di legame (OL)** è definito come:
$$\text{OL} = \frac{N_{\text{leganti}} - N_{\text{antileganti}}}{2}$$
Se $\text{OL} > 0$ la specie esiste; più alto è $\text{OL}$, più il legame è corto e forte.

### Ordine Energetico per Biatomiche del 2° Periodo
A causa del mescolamento $s-p$ (*s-p mixing*), l'ordine cambia tra $\text{N}_2$ e $\text{O}_2$:
- **Da $\text{B}_2$ a $\text{N}_2$** (forte mescolamento $2s-2p$):
  $$\sigma_{2s} < \sigma^*_{2s} < \pi_{2p_x} = \pi_{2p_y} < \sigma_{2p_z} < \pi^*_{2p_x} = \pi^*_{2p_y} < \sigma^*_{2p_z}$$
- **$\text{O}_2$, $\text{F}_2$, $\text{Ne}_2$** (debole mescolamento $2s-2p$):
  $$\sigma_{2s} < \sigma^*_{2s} < \sigma_{2p_z} < \pi_{2p_x} = \pi_{2p_y} < \pi^*_{2p_x} = \pi^*_{2p_y} < \sigma^*_{2p_z}$$

```mermaid
flowchart TB
    subgraph "Diagramma MO semplificato di O2 (12 e- di valenza)"
        S2S["σ_2s (2 e-)"] --> S2SA["σ*_2s (2 e-)"]
        S2SA --> S2P["σ_2pz (2 e-)"]
        S2P --> P2P["π_2px, π_2py (4 e-)"]
        P2P --> P2PA["π*_2px (1 e- ↑), π*_2py (1 e- ↑)\n→ 2 elettroni spaiati = PARAMAGNETICO!"]
        P2PA --> S2PA["σ*_2pz (0 e-)"]
    end
```

### Esempio Numerico Svolto (Confronto $\text{O}_2$, $\text{O}_2^+$, $\text{O}_2^-$, $\text{O}_2^{2-}$)
Usando la configurazione MO di $\text{O}_2$ ($12\ e^-$ di valenza): $(\sigma_{2s})^2(\sigma^*_{2s})^2(\sigma_{2p})^2(\pi_{2p})^4(\pi^*_{2p})^2$:
- $\text{O}_2$: $\text{OL} = \frac{8-4}{2} = 2{,}0$, 2 $e^-$ spaiati (paramagnetico).
- $\text{O}_2^+$ (11 $e^-$): si rimuove un $e^-$ da $\pi^*_{2p} \implies \text{OL} = \frac{8-3}{2} = 2{,}5$ (legame più forte e corto di $\text{O}_2$).
- $\text{O}_2^-$ (superossido, 13 $e^-$): si aggiunge un $e^-$ in $\pi^*_{2p} \implies \text{OL} = 1{,}5$ (paramagnetico, 1 $e^-$ spaiato).
- $\text{O}_2^{2-}$ (perossido, 14 $e^-$): $\pi^*_{2p}$ completo $\implies \text{OL} = 1{,}0$ (diamagnetico, 0 $e^-$ spaiati).
Ordine di lunghezza di legame crescente: $\text{O}_2^+ < \text{O}_2 < \text{O}_2^- < \text{O}_2^{2-}$.
