# Capitolo 01: Fondamenti — MDA Framework, Core Gameplay Loop e Flow Channel

## 1. Introduzione al Game Design come Disciplina Formale

Il **Game Design** non consiste nello scrivere storie o disegnare grafica, bensì nel progettare **sistemi di regole e interazioni** capaci di generare esperienze emotive significative nei giocatori. Come sintetizzato da Jesse Schell (*The Art of Game Design*), il gioco è lo strumento, ma il vero prodotto del designer è l'**esperienza** che nasce nella mente del giocatore durante l'interazione.

Per passare dall'intuizione empirica a un metodo ingegneristico replicabile, l'industria adotta tre pilastri teorici fondamentali:
1. **MDA Framework** (per collegare regole e risposte emotive);
2. **Core Gameplay Loop** (per strutturare il ritmo delle azioni nel tempo);
3. **Flow Channel** (per mantenere l'equilibrio psicologico tra abilità e sfida).

---

## 2. Il Framework MDA (Mechanics, Dynamics, Aesthetics)

Introdotto da Robin Hunicke, Marc LeBlanc e Robert Zubek (2004), il framework **MDA** formalizza il divario di prospettiva tra chi **crea** il gioco e chi lo **gioca**.

```mermaid
flowchart LR
    subgraph Designer["Prospettiva del Designer (Creazione)"]
        M["MECHANICS\n(Regole, Dati, Algoritmi)"]
        D["DYNAMICS\n(Comportamenti Emergenti a Runtime)"]
        A["AESTHETICS\n(Risposte Emotive del Giocatore)"]
        M --> D --> A
    end

    subgraph Player["Prospettiva del Giocatore (Esperienza)"]
        A2["AESTHETICS"] --> D2["DYNAMICS"] --> M2["MECHANICS"]
    end
```

### 2.1 I Tre Livelli dell'MDA

1. **Mechanics (Meccaniche):** I componenti base del gioco a livello di rappresentazione dei dati e algoritmi. Esempi: un mazzo di 52 carte, il consumo di 20 punti stamina per una schivata, una tabella dei danni delle armi, le regole di movimento degli scacchi.
2. **Dynamics (Dinamiche):** Il comportamento *emergente* delle meccaniche durante l'esecuzione, in risposta agli input del giocatore e all'interazione reciproca tra sistemi. Esempi: il *bluff* nel Poker (non esiste un pulsante "bluffa", ma nasce dalle meccaniche di puntata e informazione nascosta), il *kiting* negli ARPG, la *pressione temporale* generata da un timer.
3. **Aesthetics (Estetiche):** Le risposte emotive desiderabili evocate nel giocatore. **Attenzione:** in MDA, *Aesthetics* **non** significa "grafica bella" o stile visivo, ma *esperienza emotiva*.

### 2.2 Le 8 Estetiche Fondamentali di LeBlanc

| Estetica | Definizione | Esempi Tipici |
| :--- | :--- | :--- |
| **1. Sensation** | Gioco come piacere sensoriale (visivo, uditivo, tattile/aptico) | *Tetris Effect*, *Journey*, *Rez* |
| **2. Fantasy** | Gioco come finzione e immedesimazione in un ruolo altro | *The Witcher 3*, *Skyrim*, *Microsoft Flight Simulator* |
| **3. Narrative** | Gioco come dramma e progressione narrativa | *The Last of Us*, *Disco Elysium*, *Hades* |
| **4. Challenge** | Gioco come percorso a ostacoli e maestria tecnica | *Dark Souls*, *Celeste*, *Hollow Knight* |
| **5. Fellowship** | Gioco come quadro sociale, cooperazione o competizione | *It Takes Two*, *World of Warcraft*, *Among Us* |
| **6. Discovery** | Gioco come territorio inesplorato da mappare e comprendere | *Outer Wilds*, *Zelda: Breath of the Wild*, *Subnautica* |
| **7. Expression** | Gioco come scoperta di sé, personalizzazione e creatività | *Minecraft*, *The Sims*, *Animal Crossing* |
| **8. Submission** | Gioco come passatempo rilassante e flusso abitudinario (*abnegation*) | *Vampire Survivors*, *Candy Crush*, *PowerWash Simulator* |

### 2.3 Come Usare MDA in Fase di Progettazione (Design-First vs Player-First)

Un errore classico dei junior designer è partire dalle meccaniche ("mettiamo un doppio salto e un sistema di crafting") senza definire le estetiche target. Il processo professionale è **inverso**:
1. **Definisci 2–3 Estetiche primarie** (es. *Challenge* + *Discovery* per un Soulslike).
2. **Deriva le Dinamiche necessarie** (es. gestione attenta delle risorse, tensione durante l'esplorazione, apprendimento tramite fallimento).
3. **Progetta le Meccaniche** che generano quelle dinamiche (es. barra stamina condivisa tra attacco e schivata, perdita delle anime alla morte con possibilità di recupero, falò distanziati).

---

## 3. Core Gameplay Loop (Micro, Meso, Macro)

Il **Core Gameplay Loop** è la sequenza ripetitiva di azioni fondamentali che costituiscono il cuore dell'esperienza di gioco. Nei giochi moderni, i loop sono organizzati in **tre scale temporali concentriche** (*Nested Loops*).

```mermaid
flowchart TD
    subgraph Micro["MICRO LOOP (Secondi: 5s - 30s)"]
        A1["Osserva minaccia / opportunità"] --> A2["Agisci (Spara / Salta / Schiva)"]
        A2 --> A3["Feedback immediato & Ricompensa"]
        A3 --> A1
    end

    subgraph Meso["MESO LOOP (Minuti: 5m - 30m)"]
        B1["Esplora stanza / Completa missione"] --> B2["Raccogli risorse / XP / Loot"]
        B2 --> B3["Torna all'Hub / Potenzia build"]
        B3 --> B1
    end

    subgraph Macro["MACRO LOOP (Ore / Giorni)"]
        C1["Sblocca nuovi biomi / Abilità"] --> C2["Affronta Boss / Contenuti Endgame"]
        C2 --> C3["Meta-progressione / Nuova Stagione"]
        C3 --> C1
    end

    Micro -.->|"Alimenta"| Meso
    Meso -.->|"Alimenta"| Macro
```

### 3.1 Anatomia delle Tre Scale

- **Micro Loop (30-Second Loop — Jamie Griesemer, Halo):** È ciò che il giocatore fa ogni pochi secondi. Se il Micro Loop non è intrinsecamente divertente (*fun in a vacuum*), nessuna quantità di contenuti o storia salverà il gioco. Esempio in *Hades*: entra nella stanza -> leggi i pattern nemici -> attacca/dasha -> incassa il boon/oro.
- **Meso Loop (Session Loop):** Guida gli obiettivi di una singola sessione di gioco (15–45 minuti). Crea senso di progressione a medio termine e fornisce punti naturali di pausa o decisione strategica (*"faccio un'altra run?"*).
- **Macro Loop (Meta Loop):** Definisce la retention sul lungo periodo (giorni/settimane). Include sblocco di classi, albero delle abilità permanente, costruzione della base, completamento della trama o scalata competitiva (MMR/Rank).

### 3.2 Il Ciclo Compulsivo: Azione -> Ricompensa -> Espansione

Ogni loop efficace collega tre ingranaggi:
1. **Azione (Investment):** Il giocatore spende tempo, attenzione o abilità.
2. **Ricompensa (Reward):** Può essere *estrinseca* (oro, XP, badge) o *intrinseca* (senso di maestria, scoperta di un segreto, avanzamento narrativo).
3. **Espansione (Reinvestment):** La ricompensa amplia le opzioni o il potere del giocatore, permettendogli di affrontare il ciclo successivo con strumenti nuovi.

---

## 4. Flow Channel e Gestione della Difficoltà

Formulato dallo psicologo Mihály Csíkszentmihályi (1990) e adattato al game design da Jenova Chen (*flOw*, *Journey*), il **Flow** (flusso) è lo stato mentale di immersione totale in cui la percezione del tempo si altera e l'attività risulta autotelica (gratificante di per sé).

```mermaid
xychart-beta
    title "Flow Channel: Sfida vs Abilità nel Tempo"
    x-axis "Abilità del Giocatore (Skill)" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y-axis "Livello di Sfida (Challenge)" 0 --> 10
    line "Limite Ansia (Troppo Difficile)" [2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5, 10, 10]
    line "Percorso Ottimale (Onda di Pacing)" [1.2, 2.8, 2.5, 4.5, 4.0, 6.2, 5.8, 8.0, 7.2, 9.2]
    line "Limite Noia (Troppo Facile)" [0, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5]
```

### 4.1 Condizioni del Flow nei Videogiochi
1. **Obiettivi chiari** (il giocatore sa sempre cosa deve ottenere, anche se non sa ancora come).
2. **Feedback immediato e non ambiguo** (ogni azione produce una risposta leggibile).
3. **Equilibrio dinamico tra Sfida e Abilità**:
   - Se `Sfida >> Abilità` -> **Ansia / Frustrazione** (abbandono del gioco).
   - Se `Abilità >> Sfida` -> **Noia / Apatia** (perdita di interesse).

### 4.2 Onda di Pacing vs Crescita Lineare
Una curva di difficoltà puramente lineare è estenuante. I migliori giochi applicano un'**oscillazione a dente di sega** (*Sawtooth Difficulty Curve*):
- Picco di sfida (es. nuovo nemico o boss);
- Breve valle di rilascio (il giocatore usa la nuova abilità su nemici più deboli per percepire il proprio potenziamento — *Power Fantasy*);
- Nuovo picco leggermente più alto del precedente.

### 4.3 Dynamic Difficulty Adjustment (DDA)
Alcuni titoli regolano la sfida in tempo reale in base alle performance del giocatore:
- **Resident Evil 4:** Un contatore nascosto (*Game Rank*) modifica aggressività dei nemici, danni subiti e frequenza di drop delle munizioni in base a quanto il giocatore muore o colpisce con precisione.
- **Left 4 Dead (AI Director):** Monitora l'"intensità emotiva" dei sopravvissuti (salute, colpi subiti, compagni a terra) per orchestrare orde e momenti di quiete.
- **Mario Kart (Rubber Banding):** I giocatori indietro ricevono oggetti più potenti (Guscio Blu, Pallottolo Bill) per mantenere la gara combattuta.

> **Attenzione al DDA trasparente:** Se il giocatore si accorge che il gioco lo sta "aiutando" o "punendo artificialmente", percepisce la propria abilità come irrilevante (rottura della *Player Agency*). Il DDA efficace deve rimanere invisibile o essere esplicitamente opt-in (es. modalità *Assist Mode* di *Celeste*).

---

## 5. Tassonomie dei Giocatori e Scelte Significative

### 5.1 Tassonomia di Bartle (1996) e Modello Quantic Foundry

Richard Bartle classificò i giocatori di MUD lungo due assi: **Azione vs Interazione** e **Giocatori vs Mondo**.

| Archetipo Bartle | Orientamento | Motivazione Primaria |
| :--- | :--- | :--- |
| **Achiever** | Agire sul Mondo | Accumulare punti, completare obiettivi al 100%, ottenere trofei |
| **Explorer** | Interagire col Mondo | Scoprire mappe, segreti, meccaniche nascoste, lore |
| **Socializer** | Interagire coi Giocatori | Relazioni, gilde, cooperazione, comunicazione |
| **Killer** | Agire sui Giocatori | Competizione diretta, dominio, PvP, impatto sugli altri |

Il modello moderno **Quantic Foundry** (Nick Yee, basato su oltre 1 milione di profili empirici) supera la rigidità di Bartle proponendo **6 cluster motivazionali continui**: *Action*, *Social*, *Mastery*, *Achievement*, *Immersion*, *Creativity*. Un singolo giocatore non è "un tipo fisso", ma un vettore di pesi su queste 6 dimensioni.

### 5.2 Meaningful Choices (Sid Meier)

Sid Meier ha definito un gioco come **"una serie di scelte interessanti"**. Affinché una scelta sia *significativa* (*Meaningful Choice*), deve soddisfare 4 criteri:
1. **Non deve esistere una strategia dominante** (se l'opzione A è sempre migliore di B, non c'è scelta).
2. **Trade-off reale** (scegliere A implica rinunciare a un vantaggio concreto di B, oppure assumersi un rischio diverso: *Risk vs Reward*).
3. **Informazione sufficiente per decidere** (una scelta alla cieca è una lotteria, non una decisione strategica).
4. **Conseguenze percepibili** (il giocatore deve vedere l'effetto della propria scelta sul mondo o sul gameplay).

---

## 6. Anti-Pattern Comuni nel Game Design Fondamentale

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **Feature Creep / Kitchen Sink Design** | Aggiungere meccaniche non allineate alle estetiche core (es. crafting inutile in uno shooter arcade). | Applicare un **Design Razor**: ogni meccanica deve servire direttamente almeno uno dei 3 Design Pillars. |
| **False Choice (Illusione di Scelta)** | Offrire 3 opzioni dove una è matematicamente superiore in ogni contesto, o dove tutte portano allo stesso identico esito senza feedback. | Bilanciare i trade-off situazionali (es. arma precisa a lungo raggio vs arma a corto raggio ad alto danno). |
| **Punizione Senza Apprendimento** | Far morire il giocatore istantaneamente per trappole non telegrafate o RNG puro (*unfair difficulty*). | Garantire sempre **telegraphing** chiaro e un feedback che spieghi *perché* il giocatore ha fallito. |
| **Macro Loop Sconnesso dal Micro Loop** | Un meta-gioco complesso (es. gestione base) che non impatta in modo tangibile il gameplay momento-per-momento. | Creare ponti bidirezionali: le risorse del Micro Loop sbloccano strumenti che trasformano il Micro Loop stesso. |
| **Curva di Flow Piatta** | Difficoltà costante dall'inizio alla fine senza introduzione di nuove varianti o picchi di tensione. | Introdurre nuove meccaniche a cadenza regolare e ricombinarle in sfide crescenti (curva a dente di sega). |

---

## 7. Checklist di Revisione del Capitolo
- [ ] Sai distinguere *Mechanics*, *Dynamics* e *Aesthetics* e partire dalle Estetiche per progettare le Meccaniche?
- [ ] Sai scomporre qualsiasi gioco commerciale nei suoi Micro, Meso e Macro Loop?
- [ ] Comprendi perché una curva di difficoltà a dente di sega mantiene meglio il Flow rispetto a una retta lineare?
- [ ] Sai identificare una *False Choice* e trasformarla in una *Meaningful Choice* con trade-off reali?
