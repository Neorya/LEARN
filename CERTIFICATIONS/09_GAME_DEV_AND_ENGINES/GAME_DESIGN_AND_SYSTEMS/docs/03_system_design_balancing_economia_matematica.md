# Capitolo 03: System Design, Balancing Matematico ed Economia di Gioco

## 1. Cos'è il Game System Design?

Il **System Design** si occupa di progettare le **strutture interconnesse di regole, risorse, formule e probabilità** che governano il gioco nel medio e lungo periodo: sistemi di combattimento, alberi delle abilità, progressione del personaggio, economie virtuali, loot e crafting.

Mentre il *Combat/Feel Designer* lavora su millisecondi e sensazioni, il *System Designer* lavora su **modelli matematici, fogli di calcolo, grafi di flusso e simulazioni Monte Carlo** per garantire che il gioco resti equilibrato, profondo e privo di exploit dopo 50 o 500 ore di gioco.

---

## 2. Economie di Gioco: Faucets, Sinks e Framework Machinations

Qualsiasi risorsa accumulabile e spendibile (oro, mana, munizioni, legna, gemme, punti abilità) forma un'**economia di gioco**. Il modello standard per analizzarla (formalizzato da Ernest Adams e Joris Dormans nel framework **Machinations**) si basa su quattro nodi fondamentali:

```mermaid
flowchart LR
    F["FAUCET / SOURCE\n(Creazione risorse:\nLoot, Quest, Raccolta)"] -->|"Flusso in entrata"| P(("POOL\n(Inventario / Portafoglio)"))
    P -->|"Trasformazione"| C["CONVERTER\n(Crafting, Cambio Valuta)"]
    C --> P2(("POOL 2\n(Oggetti / Pozioni)"))
    P -->|"Flusso in uscita"| S["SINK / DRAIN\n(Distruzione risorse:\nRiparazioni, Consumabili, Tasse)"]
    P <-->|"Scambio tra giocatori"| T["TRADER / MARKET\n(Casa d'Aste - Non distrugge valuta!)"]
```

### 2.1 I Quattro Elementi Economici
1. **Faucet (Sorgente / Rubinetto):** Genera nuove risorse dal nulla nel sistema (es. oro lasciato dai mostri, ricompense quest, rigenerazione passiva di mana).
2. **Sink (Pozzo / Scarico):** Distrugge permanentemente risorse rimuovendole dal sistema (es. costo di riparazione dell'armatura, pozioni consumate, tasse del 5% sulla casa d'aste, costo di viaggio rapido).
3. **Converter (Convertitore):** Trasforma una risorsa in un'altra (es. 10 minerali di ferro -> 1 spada).
4. **Trader (Mercato P2P):** Sposta risorse da un giocatore all'altro. **Errore critico:** una casa d'aste tra giocatori **non è un Sink**, perché l'oro cambia solo proprietario! Solo la *tassa di transazione* trattenuta dal sistema funge da Sink.

### 2.2 Equilibrio Economico e Mudflation
In un gioco single-player o MMO, la quantità totale di valuta $M(t)$ nel tempo segue:
$$\frac{dM}{dt} = \text{Faucets}(t) - \text{Sinks}(t)$$

- Se $\text{Faucets} \gg \text{Sinks}$: si verifica **Mudflation** (inflazione della valuta di gioco). L'oro perde valore, i prezzi tra giocatori esplodono e i nuovi giocatori non possono accedere al mercato.
- Se $\text{Sinks} \gg \text{Faucets}$: si verifica **Deflazione / Scarsità eccessiva**, costringendo i giocatori a un *grinding* punitivo per mantenere l'equipaggiamento base.
- **Feedback Loop Negativo (Stabilizzatore):** I migliori sistemi legano i Sink alla ricchezza/livello (es. riparazioni o tasse percentuali, oggetti cosmetici di prestigio ad altissimo costo per giocatori endgame).

---

## 3. Curve di Progressione e Formule XP

Le curve di progressione determinano il ritmo con cui il giocatore cresce di livello o sblocca potenziamenti.

| Tipo di Curva | Formula Tipo | Caratteristiche | Uso Tipico |
| :--- | :--- | :--- | :--- |
| **Lineare** | $XP(L) = a \cdot L + b$ | Crescita costante e prevedibile; tende a diventare troppo facile se le ricompense crescono. | Battle Pass, sistemi a step fissi. |
| **Polinomiale (Quadratica/Cubica)** | $XP(L) = a \cdot L^p + b$ (con $p \in [1.5, 3]$) | Inizio rapido (gratificazione iniziale), rallentamento controllato e gestibile nell'endgame. | RPG classici (*D&D*, *Pokémon*, *Elden Ring*). |
| **Esponenziale** | $XP(L) = a \cdot r^L$ (con $r > 1$, es. $1.15$) | Crescita esplosiva; crea un "soft cap" naturale oltre il quale livellare è quasi impossibile. | Idle/Clicker games, MMO con soft cap. |
| **Logaritmica / Sigmoidale (S-Curve)** | $V(L) = V_{\max} \cdot \frac{1}{1 + e^{-k(L - L_0)}}$ | Rendimenti decrescenti verso un tetto massimo ($V_{\max}$). | Statistiche di abilità, curve di armatura, MMR. |

### 3.1 Accoppiamento Curva XP e Curva Ricompense
Il parametro che conta davvero per il giocatore non è il numero assoluto di XP, ma il **Tempo per Salire di Livello** (*Time To Level*, $TTL$):
$$TTL(L) = \frac{XP_{\text{richiesti}}(L)}{XP_{\text{guadagnati/minuto}}(L)}$$

Se $XP_{\text{richiesti}}(L)$ cresce come $100 \cdot L^2$ e l'XP data dai nemici cresce linearmente come $20 \cdot L$, allora il tempo per salire di livello cresce linearmente come $5 \cdot L$: una sensazione di rallentamento graduale e naturale.

---

## 4. Bilanciamento Matematico del Combattimento

### 4.1 DPS, TTK ed EHP
Tre metriche universali governano il bilanciamento di shooter, MOBA, RPG e strategici:

1. **DPS (Damage Per Second):**
   $$\text{DPS} = \text{Danno per Colpo} \times \text{Colpi al Secondo} \times \left(1 + P_{\text{crit}} \cdot (M_{\text{crit}} - 1)\right)$$
   *(Dove $P_{\text{crit}}$ è la probabilità di critico e $M_{\text{crit}}$ il moltiplicatore, es. `2.0` per +100% danno).*
   Per armi con caricatore (FPS), si distingue tra **Burst DPS** (senza ricarica) e **Sustained DPS**:
   $$\text{Sustained DPS} = \frac{\text{Danno} \times \text{Dimensione Caricatore}}{\frac{\text{Dimensione Caricatore}}{\text{Rateo}} + T_{\text{ricarica}}}$$

2. **EHP (Effective Health Points):** La quantità reale di danno *grezzo* (pre-mitigazione) necessaria per uccidere un bersaglio dotato di armatura o riduzione danni ($DR \in [0, 1)$):
   $$\text{EHP} = \frac{\text{HP}}{1 - DR}$$

3. **TTK (Time To Kill):** Il tempo necessario a un attaccante per eliminare un difensore:
   $$\text{TTK} = \frac{\text{EHP}_{\text{difensore}}}{\text{DPS}_{\text{attaccante}}}$$
   - **TTK Basso** (es. *Counter-Strike*, *Valorant*: 0.1–0.4 s): premia posizionamento, riflessi e mira iniziale.
   - **TTK Alto** (es. *Apex Legends*, *Overwatch*, *Halo*: 1.5–4.0 s): premia tracking continuo, movimento, uso di abilità e gioco di squadra.

### 4.2 La Formula dell'Armatura a Rendimenti Decrescenti (Hyperbolic Scaling)

**Errore classico:** Usare una riduzione percentuale lineare (es. 1 punto armatura = 1% riduzione danno). Passare da 80% a 90% di riduzione **raddoppia** l'EHP (da $5\times$ a $10\times$), e arrivare al 100% rende invincibili!

**Soluzione professionale** (usata in *League of Legends*, *Dota 2*, *World of Warcraft*):
$$DR(A) = \frac{A}{A + K}$$
dove $A$ è l'armatura e $K$ è una costante di scala (es. $K = 100$).

Sostituendo $DR(A)$ nella formula dell'EHP otteniamo una proprietà matematica straordinaria:
$$\text{EHP} = \frac{\text{HP}}{1 - \frac{A}{A + K}} = \text{HP} \cdot \left(1 + \frac{A}{K}\right)$$

**Significato:** Anche se la *percentuale* di riduzione danni mostra rendimenti decrescenti (100 armatura = 50% DR, 200 armatura = 66.7% DR), **ogni punto di armatura aumenta l'EHP in modo perfettamente lineare** (+1% di HP base per ogni punto di armatura se $K=100$). Non si raggiunge mai il 100% di immunità e non c'è esplosione iperbolica!

### 4.3 Budget dei Punti (Cost Curve / Power Budget)
Per bilanciare carte (*Hearthstone*, *Magic*), unità RTS o armi, si assegna un **valore in punti** a ogni statistica (es. 1 Mana = 2 punti di budget; 1 Attacco = 1 punto; 1 Salute = 1 punto; abilità *Taunt* = 0.5 punti). Questo fornisce una **baseline matematica** da cui poi deviare intenzionalmente per creare identità di classe e sinergie.

---

## 5. Probabilità, RNG e Percezione Umana

### 5.1 Input Randomness vs Output Randomness
- **Input Randomness:** Il caso determina la *situazione iniziale* prima che il giocatore decida (es. la mano di carte pescata in *Slay the Spire*, la generazione procedurale di una stanza in *Spelunky*). Il giocatore usa l'abilità per adattarsi. **Generalmente percepita come equa e strategica.**
- **Output Randomness:** Il caso determina l'*esito* dopo che il giocatore ha preso una decisione (es. colpo mancato al 95% in *XCOM*, colpo critico casuale). Se eccessiva, genera frustrazione perché punisce decisioni corrette.

### 5.2 Bias Cognitivi e PRD (Pseudo-Random Distribution)
Il cervello umano interpreta male la probabilità indipendente: se un attacco ha il 25% di critico, la probabilità di non fare *nessun* critico in 8 colpi consecutivi è $(0.75)^8 \approx 10\%$, un evento frequente che il giocatore percepisce come "il gioco è truccato".

Per correggere le serie estreme (*clumping* e *droughts*), *Warcraft III* e *Dota 2* usano la **PRD (Pseudo-Random Distribution)**:
$$P(N) = C \cdot N$$
dove $N$ è il numero di tentativi dal precedente successo e $C$ è una costante tarata affinché la media a lungo termine coincida con la probabilità nominale (es. per un 25% reale, $C \approx 0.08475$: al 1° colpo 8.5%, al 2° 17%, al 3° 25.4%... fino a superare il 100% al 12° colpo). Quando il critico scatta, $N$ torna a 1.

### 5.3 Pity Timer (Bad Luck Protection) e Loot Tables Pesate
Nei sistemi di loot/gacha (es. *Hearthstone*, *Genshin Impact*), si applica un **Pity Timer**:
- **Soft Pity:** Dopo $N_{\text{soft}}$ tentativi falliti, la probabilità dell'oggetto raro aumenta linearmente ad ogni estrazione.
- **Hard Pity:** Al tentativo $N_{\text{hard}}$, la probabilità raggiunge forzatamente il `100%`, garantendo il drop.

Per estrarre oggetti da una **Loot Table Pesata** (dove ogni oggetto ha un peso $w_i$ anziché una percentuale rigida che deve sommare a 100):
1. Calcola $W_{\text{tot}} = \sum w_i$.
2. Genera $r \in [0, W_{\text{tot}})$.
3. Scorri gli oggetti sottraendo $w_i$ da $r$ finché $r < 0$.
Vantaggio: aggiungere un nuovo oggetto alla tabella non richiede di ricalcolare tutte le percentuali esistenti.

---

## 6. Anti-Pattern Comuni nel System Design

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **Power Creep** | Ogni nuovo aggiornamento introduce armi/personaggi più forti dei precedenti, rendendo obsoleti i contenuti vecchi. | Preferire **espansione orizzontale** (nuove meccaniche, nicchie situazionali, sinergie) anziché puramente verticale (+10% numeri). |
| **Dominant Strategy (Meta Stagnante)** | Una singola build/arma domina in tutti gli scenari, annullando la varietà del sistema. | Progettare relazioni non transitive (Sasso-Carta-Forbice / *Hard & Soft Counters*) e verificare con telemetria win-rate/pick-rate. |
| **Riduzione Danni Lineare** | Permettere al giocatore di sommare percentuali di riduzione fino al 95–100%, rompendo la matematica del gioco. | Usare formule iperboliche $A/(A+K)$ oppure stacking moltiplicativo: $DR_{\text{tot}} = 1 - \prod(1 - DR_i)$. |
| **Economia Senza Sink Endgame** | I giocatori accumulano milioni di monete senza nulla su cui spenderle. | Progettare sink scalabili (cosmetici di prestigio, reroll statistiche, consumabili avanzati, tasse di mercato). |
| **Bilanciamento Basato Solo su Sensazioni** | Modificare numeri "a occhio" senza misurare impatti a cascata (es. aumentare la velocità d'attacco rompe abilità *on-hit*). | Usare fogli di calcolo collegati e simulazioni Monte Carlo prima di toccare i parametri in produzione. |

---

## 7. Checklist di Revisione del Capitolo
- [ ] Perché una casa d'aste P2P non è un *Sink* ma un *Trader*?
- [ ] Sai dimostrare perché $DR = A / (A + K)$ produce una crescita lineare dell'EHP?
- [ ] Qual è la differenza tra *Input Randomness* e *Output Randomness*?
- [ ] In che modo la distribuzione PRD ($P(N) = C \cdot N$) migliora la percezione di equità rispetto all'RNG puro?
