# Mock Exam — Game Design & Game System Design (18 Scenari con Soluzioni)

Questo esame simulato comprende **18 domande a scenario e problemi quantitativi di design**. Affronta ogni domanda scrivendo prima la tua risposta e poi apri la sezione `<details>` per verificare il ragionamento completo.

---

### Domanda 1 — MDA Framework (Design-First vs Player-First)
Un team indie vuole realizzare un gioco cooperativo horror ambientato in una stazione sottomarina. Un designer propone subito: *"Aggiungiamo un albero delle abilità con 40 perk e una minimappa radar sempre attiva che mostra i mostri a 50 metri"*. Applicando il framework **MDA**, perché queste meccaniche rischiano di sabotare il gioco?

<details>
<summary>Mostra Soluzione</summary>

Nel framework MDA si parte dalle **Aesthetics** (risposte emotive desiderate). Per un horror cooperativo, le estetiche core sono **Tensione/Paura (Sensation)**, **Fellowship** (dipendenza reciproca) e **Discovery/Ignoto**.
- Una **minimappa radar sempre attiva** genera la *Dinamica* di "informazione perfetta e controllo totale", che distrugge la tensione e la paura dell'ignoto (l'opposto dell'estetica desiderata).
- Un **albero da 40 perk** sposta l'estetica verso *Achievement/Optimization* e appesantisce il ritmo.
- **Alternativa coerente:** un sonar manuale a impulsi rumorosi (che rivela i nemici *solo* a un giocatore per 2 secondi, ma li attira verso il suono): questa meccanica genera dinamiche di comunicazione frenetica (*Fellowship*) e rischio calcolato (*Tensione*).

</details>

---

### Domanda 2 — Core Gameplay Loop (Micro, Meso, Macro)
In un roguelite action, i giocatori lodano il sistema di meta-progressione nella base centrale (Macro Loop), ma i dati di telemetria mostrano che il 65% abbandona dopo 12 minuti nella prima run. Dove si trova il problema strutturale e perché?

<details>
<summary>Mostra Soluzione</summary>

Il problema risiede nel **Micro Loop** (e/o nell'onboarding iniziale). Il Micro Loop (ciclo di 5–30 secondi: movimento, attacco, schivata, feedback) è la fondazione dell'intero gioco: se il giocatore abbandona entro 12 minuti, non raggiunge mai la ricompensa del Meso o del Macro Loop. Nessun Macro Loop ricco può compensare un Micro Loop poco divertente, lento o confuso.

</details>

---

### Domanda 3 — Flow Channel e Curva a Dente di Sega
Un designer progetta una campagna da 10 livelli in cui la salute e il danno dei nemici aumentano linearmente esattamente del +15% a ogni livello, senza alcuna pausa né variazione. Quali due rischi psicologici si presentano rispetto al **Flow Channel** di Csíkszentmihalyi?

<details>
<summary>Mostra Soluzione</summary>

1. **Affaticamento emotivo (Burnout / Ansia):** Senza valli di decompressione (*sawtooth curve*), il giocatore non ha mai l'opportunità di consolidare le abilità appena apprese né di percepire la propria crescita di potere (*Power Fantasy*).
2. **Stagnazione / Noia meccanica:** Aumentare solo i numeri (HP e danno) senza introdurre nuove combinazioni tattiche non aumenta la *profondità* della sfida, generando *bullet sponges* ripetitivi.

</details>

---

### Domanda 4 — Meaningful Choices e Strategia Dominante
In un RPG a turni, il giocatore può scegliere tra 3 incantesimi che costano tutti 10 Mana:
- *Palla di Fuoco:* 50 danni immediati.
- *Dardo di Ghiaccio:* 35 danni immediati.
- *Fulmine:* 40 danni immediati.
Nessuno ha effetti secondari né debolezze elementali. Quale principio di Sid Meier viene violato e come lo correggeresti?

<details>
<summary>Mostra Soluzione</summary>

Viene violato il principio della **Meaningful Choice** perché esiste una **Strategia Dominante** (*Palla di Fuoco* è strettamente superiore in ogni situazione: *strict dominance*). Le altre due opzioni sono *False Choices*.
- **Correzione (Trade-off situazionali):**
  - *Palla di Fuoco:* 50 danni, ma colpisce un bersaglio singolo e ha 1 turno di cooldown.
  - *Dardo di Ghiaccio:* 30 danni + rallenta il nemico (-50% velocità per 2 turni).
  - *Fulmine:* 25 danni, ma rimbalza su 3 nemici vicini (75 danni totali contro gruppi).

</details>

---

### Domanda 5 — Fisica Parametrica del Salto (Calcolo)
Stai progettando un platformer 2D. Il Level Designer richiede che il personaggio salti esattamente un'altezza $h = 3.2\text{ m}$ raggiungendo l'apice in $t_{\text{apex}} = 0.4\text{ s}$. Calcola la gravità $g$ e la velocità iniziale verticale $v_0$ necessarie.

<details>
<summary>Mostra Soluzione</summary>

Usando le formule cinematiche parametriche del salto:
$$g = \frac{2h}{t_{\text{apex}}^2} = \frac{2 \times 3.2}{0.4^2} = \frac{6.4}{0.16} = 40\text{ m/s}^2$$
$$v_0 = \frac{2h}{t_{\text{apex}}} = \frac{2 \times 3.2}{0.4} = \frac{6.4}{0.4} = 16\text{ m/s}$$

*(Verifica: all'apice $v(t) = v_0 - g t = 16 - 40(0.4) = 0$; altezza $y(0.4) = 16(0.4) - \frac{1}{2}(40)(0.16) = 6.4 - 3.2 = 3.2\text{ m}$. Inoltre, in discesa si applicherà un Fall Multiplier es. `1.6x` per rendere la caduta più decisa).*

</details>

---

### Domanda 6 — Coyote Time vs Input Buffering
Durante il playtest di un platformer, i tester si lamentano di due problemi distinti:
- **Problema A:** *"Quando corro fino all'orlo di una piattaforma e premo Salto, spesso cado nel vuoto senza saltare."*
- **Problema B:** *"Quando atterro e premo subito Salto per fare un bunny-hop, il personaggio resta fermo a terra."*
Quali due tecniche di Game Feel risolvono rispettivamente A e B, e con quali finestre temporali tipiche?

<details>
<summary>Mostra Soluzione</summary>

- **Problema A -> Coyote Time (Grace Period):** Consente di eseguire il salto per **80–120 ms** (5–7 frame a 60 FPS) *dopo* aver perso il contatto col suolo (senza aver già saltato).
- **Problema B -> Input Buffering:** Memorizza la pressione del tasto Salto per **100–150 ms** (6–9 frame a 60 FPS) *prima* dell'atterraggio e innesca automaticamente il salto al primo frame in cui il personaggio tocca terra.

</details>

---

### Domanda 7 — Frame Data e Hitstop
Un picchiaduro implementa 6 frame di **Hitstop** (100 ms a 60 FPS) sui colpi pesanti, ma durante quei 6 frame l'input manager viene messo in pausa insieme alla fisica. Quale difetto di Game Feel percepiscono i giocatori e come si corregge?

<details>
<summary>Mostra Soluzione</summary>

I giocatori percepiscono **"input mangiati" (dropped inputs)** e controlli inaffidabili quando provano a concatenare una combo o una schivata subito dopo l'impatto.
- **Correzione:** L'Hitstop deve congelare animazioni, fisica e timer di stato, ma **mai** il campionamento degli input: gli input premuti durante l'Hitstop devono essere registrati nell'**Input Buffer** ed eseguiti al primo frame utile post-Hitstop.

</details>

---

### Domanda 8 — Screen Shake e Trauma
Perché nei sistemi moderni di Screen Shake (modello Squirrel Eiserloh) si calcola l'ampiezza dello scuotimento come $\text{shake} = \text{trauma}^2$ (o $\text{trauma}^3$) usando rumore Perlin, anziché applicare uno spostamento casuale `rand(-1, 1) * trauma`?

<details>
<summary>Mostra Soluzione</summary>

1. **Curva non lineare ($\text{trauma}^2$ / $\text{trauma}^3$):** Poiché `trauma` decade linearmente da `1.0` a `0.0`, elevarlo al quadrato o al cubo garantisce che i piccoli eventi (`trauma = 0.2 -> shake = 0.04`) producano vibrazioni sottili e non fastidiose, mentre gli eventi massivi (`trauma = 1.0 -> shake = 1.0`) risultino esplosivi e decadano in modo naturale e fluido.
2. **Rumore Perlin continuo anziché `rand()` puro:** Il rumore bianco casuale cambia direzione drasticamente a ogni singolo frame generando sfarfallio ad alta frequenza che affatica gli occhi; il rumore Perlin 1D produce oscillazioni coerenti, organiche e indipendenti dal frame rate.

</details>

---

### Domanda 9 — Economia di Gioco e Mudflation
Un MMORPG ha una Casa d'Aste tra giocatori dove migliaia di oggetti vengono scambiati ogni giorno, ma **senza alcuna tassa di transazione**. I designer pensano che la Casa d'Aste risolva l'inflazione dell'oro perché "i giocatori spendono milioni di monete lì". Hanno ragione? Perché?

<details>
<summary>Mostra Soluzione</summary>

**No, hanno torto.** Nel framework Machinations, una Casa d'Aste senza tasse è un **Trader**, non un **Sink**: sposta semplicemente l'oro dal portafoglio del Giocatore A a quello del Giocatore B, lasciando invariata la massa monetaria totale $M(t)$ nel server. Poiché i mostri e le quest (Faucets) continuano a creare nuovo oro ogni secondo, l'economia andrà inevitabilmente in **Mudflation**.
- **Soluzione:** Introdurre una **tassa di transazione** (es. 5%–10% trattenuta e distrutta dal sistema), costi di inserzione e Sink scalabili (riparazioni, potenziamenti endgame, consumabili, cosmetici esclusivi).

</details>

---

### Domanda 10 — Armatura Iperbolica, EHP e TTK (Calcolo)
Un boss ha $\text{HP} = 2000$ e $\text{Armatura} = 150$. Il gioco usa la formula iperbolica $DR = \frac{A}{A + K}$ con $K = 100$.
Un giocatore infligge un $\text{DPS}$ grezzo di $250\text{ danni/s}$.
Calcola: (a) la riduzione danni $DR\%$, (b) l'$\text{EHP}$ del boss, (c) il $\text{TTK}$ in secondi.

<details>
<summary>Mostra Soluzione</summary>

- **(a) Riduzione danni:**
  $$DR = \frac{150}{150 + 100} = \frac{150}{250} = 0.60 = 60\%$$
- **(b) Effective Health Points (EHP):**
  $$\text{EHP} = \frac{\text{HP}}{1 - DR} = \frac{2000}{1 - 0.60} = \frac{2000}{0.40} = 5000\text{ EHP}$$
  *(Oppure con la formula equivalente: $\text{EHP} = 2000 \cdot (1 + 150/100) = 2000 \cdot 2.5 = 5000$).*
- **(c) Time To Kill (TTK):**
  $$\text{TTK} = \frac{\text{EHP}}{\text{DPS}} = \frac{5000}{250} = 20\text{ secondi}$$

</details>

---

### Domanda 11 — Sustained DPS vs Burst DPS (Calcolo)
Un fucile infligge `30` danni per colpo, spara `10` colpi al secondo, ha un caricatore da `20` colpi e un tempo di ricarica di `2.0` secondi (nessun critico). Qual è il suo **Burst DPS** e qual è il suo **Sustained DPS**?

<details>
<summary>Mostra Soluzione</summary>

- **Burst DPS** (finché il caricatore non si svuota):
  $$\text{Burst DPS} = 30 \times 10 = 300\text{ DPS}$$
- **Sustained DPS** (includendo il ciclo di ricarica):
  - Tempo per svuotare il caricatore: $20 / 10 = 2.0\text{ s}$.
  - Tempo totale del ciclo: $2.0\text{ s} + 2.0\text{ s} = 4.0\text{ s}$.
  - Danno totale per caricatore: $30 \times 20 = 600\text{ danni}$.
  $$\text{Sustained DPS} = \frac{600}{4.0} = 150\text{ DPS}$$

*(Nota di design: un'arma con Burst DPS alto ma Sustained DPS basso è eccellente per assassini/imboscate con TTK breve, ma debole contro boss con HP elevati).*

</details>

---

### Domanda 12 — Input Randomness vs Output Randomness e PRD
In un gioco strategico tattico, i giocatori si lamentano che mancare due colpi consecutivi al `90%` di precisione rovina un'intera partita, mentre apprezzano moltissimo la generazione casuale delle mappe e dei mazzi di carte nemici. Spiega questa asimmetria psicologica e proponi una tecnica matematica per attenuare la frustrazione sui colpi critici/miss.

<details>
<summary>Mostra Soluzione</summary>

- La generazione casuale di mappe e carte è **Input Randomness**: presenta un problema nuovo *prima* della scelta del giocatore, stimolando l'adattamento tattico.
- Il colpo mancato al 90% è **Output Randomness**: invalida una decisione tatticamente ottimale *dopo* che il giocatore l'ha presa, generando un senso di ingiustizia.
- **Tecniche correttive:**
  1. **PRD (Pseudo-Random Distribution):** $P(N) = C \cdot N$, che riduce drasticamente la varianza e previene serie estreme di fallimenti/successi consecutivi.
  2. **2RN (True Hit, stile *Fire Emblem*):** Estrarre due numeri casuali e farne la media prima di confrontare col valore nominale, spingendo le probabilità alte (`> 50%`) ancora più vicino al 100% nella percezione del giocatore.
  3. **Danno di striscio (*Graze*):** Trasformare il "miss totale" in un colpo parziale (es. 50% danno) anziché zero assoluto.

</details>

---

### Domanda 13 — Level Design: Greyboxing e Metriche
Un Level Designer costruisce un corridoio 3D largo `1.2 m` per un personaggio largo `0.8 m` in un gioco action in **terza persona**. Durante il primo test, il corridoio risulta claustrofobico e la telecamera penetra nei muri. Cosa è mancato in fase di pre-produzione?

<details>
<summary>Mostra Soluzione</summary>

È mancata la definizione condivisa delle **Metriche di Scala e Camera** in fase di **Greyboxing**. Nei giochi in terza persona, la larghezza minima dei corridoi non è determinata solo dalla capsula di collisione del personaggio, ma dall'ingombro del *camera boom* (generalmente servono almeno `3x–4x` la larghezza del personaggio, ovvero `2.5–3.5 m`, e soffitti più alti della scala realistica, es. `3.5–4.5 m`).

</details>

---

### Domanda 14 — Kishōtenketsu nel Level Design
Devi progettare un livello che introduce una nuova meccanica: **piattaforme che si ribaltano ogni volta che il giocatore salta**. Descrivi brevemente le 4 sezioni del livello secondo il metodo **Kishōtenketsu**.

<details>
<summary>Mostra Soluzione</summary>

1. **Ki (Introduzione sicura):** Un corridoio con pavimento solido sotto le piattaforme ribaltabili (impossibile morire); saltando per prendere una moneta, il giocatore vede e sente la piattaforma ruotare in totale sicurezza.
2. **Shō (Sviluppo con rischio):** Una serie di 3 piattaforme ribaltabili sopra un burrone letale, che obbliga il giocatore a pianificare il numero di salti per atterrare sempre sul lato solido.
3. **Ten (Svolta / Twist):** Introduzione di nemici che costringono a saltare per evitarne i proiettili, trasformando il salto stesso in un rompicapo ritmico (ogni salto difensivo inverte anche il pavimento sotto i piedi!).
4. **Ketsu (Conclusione):** Una breve sequenza ad alta velocità con piattaforme alternate che porta a un trampolino finale spettacolare verso il traguardo.

</details>

---

### Domanda 15 — Ludonarrative Dissonance e Diegetic UI
Spiega con un esempio concreto che cos'è la **Ludonarrative Dissonance** e in che modo l'uso di **Diegetic UI** ed **Environmental Storytelling** contribuisce invece alla *Risonanza Ludonarrativa*.

<details>
<summary>Mostra Soluzione</summary>

- **Ludonarrative Dissonance:** Contraddizione tra il messaggio della storia e le azioni richieste dalle meccaniche (es. un gioco che predica l'urgenza di salvare la figlia rapita "entro poche ore", ma premia il giocatore che passa 30 ore a raccogliere fiori e giocare a carte nelle missioni secondarie).
- **Contributo alla Risonanza:**
  - **Diegetic UI** (es. il visore fisico del casco o la mappa cartacea tenuta in mano) mantiene il giocatore immerso nello stesso piano sensoriale del personaggio, rafforzando la *Fantasy* e la vulnerabilità (guardare la mappa in tempo reale espone ai nemici).
  - **Environmental Storytelling** lascia che sia l'esplorazione attiva del giocatore (meccanica) a ricostruire la storia dello spazio, anziché interrompere il gameplay con cutscene passive.

</details>

---

### Domanda 16 — Onboarding e Invisible Tutorial
In un gioco puzzle-platformer, il funnel di telemetria mostra che il 45% dei giocatori chiude il gioco nei primi 3 minuti, proprio mentre compaiono 6 finestre pop-up consecutive che spiegano tutte le meccaniche di controllo. Qual è la diagnosi e come ristrutturi l'onboarding?

<details>
<summary>Mostra Soluzione</summary>

- **Diagnosi:** **Info-Dump / Wall of Text** — carico cognitivo eccessivo prima che il giocatore abbia sviluppato motivazione o memoria muscolare.
- **Ristrutturazione:**
  1. Eliminare i pop-up modali bloccanti.
  2. Applicare **Progressive Disclosure**: insegnare una sola meccanica alla volta (prima solo movimento, poi salto, poi interazione).
  3. Usare **Invisible Tutorial** e **Safe Spaces** (ostacoli naturali che richiedono di usare il tasto appena introdotto con un piccolo *contextual prompt* non bloccante).

</details>

---

### Domanda 17 — Playtesting: Sintomo vs Soluzione
Durante un Blind Playtest, 4 tester su 5 muoiono più volte contro un nemico dotato di carica improvvisa e dicono al designer: *"Devi dimezzare i suoi HP, è troppo lungo e ingiusto!"*. Come deve reagire un Senior Designer?

<details>
<summary>Mostra Soluzione</summary>

Il Senior Designer **non applica ciecamente la soluzione proposta dai tester** (dimezzare gli HP), ma indaga la **causa radice** del sintomo (*"è ingiusto"*):
- Osservando le registrazioni video, scopre ad esempio che la carica nemica ha solo 4 frame di *Startup* senza alcun segnale audio/visivo (**mancanza di telegraphing**).
- Dimezzare gli HP maschererebbe il difetto senza risolverlo. La vera soluzione è aumentare lo *Startup* a 20–25 frame con un chiaro flash visivo e un suono distintivo prima della carica, restituendo equità e leggibilità al combattimento.

</details>

---

### Domanda 18 — Telemetria: Retention D1 vs D7 vs D30
Un gioco mobile/PC lancia in beta aperta e registra: **D1 Retention = 52%** (ottima), **D7 Retention = 9%** (molto bassa), **D30 Retention = 2%**. Quale parte dell'architettura di gioco sta funzionando e quale invece è gravemente carente?

<details>
<summary>Mostra Soluzione</summary>

- **Cosa funziona (D1 alta = 52%):** L'**Onboarding**, il **Game Feel** iniziale e il **Micro Loop** agganciano molto bene il giocatore nella prima sessione.
- **Cosa è carente (crollo verticale a D7 = 9%):** Il **Meso Loop** e il **Macro Loop**. Dopo i primi 2–3 giorni i giocatori esauriscono la novità, non vedono obiettivi di medio-lungo termine significativi, la curva di progressione si blocca (*paywall/grindwall*), oppure manca profondità strategica/varietà di contenuti.

</details>
