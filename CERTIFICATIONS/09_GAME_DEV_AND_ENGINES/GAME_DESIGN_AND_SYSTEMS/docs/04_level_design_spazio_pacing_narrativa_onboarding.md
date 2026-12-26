# Capitolo 04: Level Design, Spazio, Pacing, Narrativa e Onboarding

## 1. Level Design: Architettura al Servizio del Gameplay

Il **Level Design** non è "decorare una mappa" (quello è *Environment Art*), ma progettare lo **spazio interattivo** in modo che guidi naturalmente il comportamento del giocatore, comunichi informazioni senza testo, orchestrando ritmo emotivo e sfide meccaniche.

### 1.1 Metriche di Scala e Greyboxing (Whiteboxing)
Prima di modellare un singolo asset grafico, il Level Designer lavora in **Greybox** (geometrie primitive grigie con texture a griglia metrica) basandosi sulle **Metriche del Personaggio** (concordate con i programmer):
- **Altezza/Larghezza personaggio:** es. $1.8\text{ m} \times 0.8\text{ m}$.
- **Lunghezza/Altezza massima salto:** es. salto fermo $2.2\text{ m}$, salto in corsa $4.5\text{ m}$.
- **Altezza copertura bassa/alta:** es. $1.0\text{ m}$ (crouch cover), $2.0\text{ m}$ (full cover).
- **Larghezza minima corridoi:** almeno $3\times$ la larghezza del personaggio in 3D (per evitare che la camera in terza persona si incastri nelle pareti!).

> **Regola d'oro del Greyboxing:** Se un livello non è divertente, chiaro e navigabile in blocchi grigi, nessuna quantità di illuminazione fotorealistica o texture 4K lo renderà un buon livello.

---

## 2. Composizione Spaziale e Navigazione Senza UI

Un grande Level Designer guida il giocatore senza abusare di minimappe, frecce fluttuanti o muri invisibili, sfruttando i principi dell'architettura reale e della fotografia:

| Principio | Funzionamento | Esempio Celebre |
| :--- | :--- | :--- |
| **Leading Lines (Linee Guida)** | Cavi a terra, tubi, rotaie, strade, fasci di luce o crepe che convergono visivamente verso l'obiettivo. | I cavi elettrici in *Portal* che collegano un pulsante alla porta che apre. |
| **Landmarks / Weenies** | Punti di riferimento monumentali e unici visibili da lontano (termine coniato da Walt Disney per il Castello di Disneyland). | La Cittadella in *Half-Life 2*, l'Albero Madre (Erdtree) in *Elden Ring*, il Castello di Hyrule in *Breath of the Wild*. |
| **Sightlines & Framing** | Inquadrare l'obiettivo o un pericolo attraverso un arco, una finestra o un corridoio nel momento in cui il giocatore entra in un'area. | Il primo scorcio della montagna in *Journey* appena si supera la prima duna. |
| **Affordance & Signifiers** | L'*Affordance* è ciò che un oggetto permette di fare; il *Signifier* (Don Norman) è il segnale visivo che lo comunica (es. vernice gialla/bianca su sporgenze scalabili, barili rossi esplosivi). | Le sporgenze consumate/imbiancate in *Uncharted* e *Mirror's Edge* (Runner's Vision in rosso). |
| **Breadcrumb Trail** | Posizionamento di monete, nemici deboli, luci o oggetti collezionabili lungo la traiettoria ideale. | Le file di monete in *Super Mario* che disegnano esattamente la parabola ottimale del salto. |
| **Gating & Shortcuts (Metroidvania)** | Porte bloccate da un lato o ostacoli superabili solo con abilità future; sbloccare una scorciatoia crea un "momento Eureka" topologico. | L'ascensore dalla Chiesa dei Non Morti al Santuario del Legame del Fuoco in *Dark Souls*. |

---

## 3. Strutture Topologiche dei Livelli

```mermaid
flowchart LR
    subgraph Linear["1. Lineare / Corridoio"]
        L1((A)) --> L2((B)) --> L3((C)) --> L4((Boss))
    end

    subgraph Hub["2. Hub & Spoke"]
        H((Hub)) <--> S1((Ala 1))
        H <--> S2((Ala 2))
        H <--> S3((Ala 3))
    end

    subgraph Loop["3. Interconnesso / Loop"]
        I1((Start)) --> I2((Zona A)) --> I3((Zona B))
        I3 -.->|"Shortcut"| I1
        I2 <--> I4((Segreto))
    end
```

- **Lineare:** Massimo controllo su pacing, regia e narrativa (*The Last of Us*, *Uncharted*). Rischio: sensazione di "binari".
- **Wide-Linear (Aree Aperte Concatenate):** Corridoi ampi con più percorsi tattici (stealth, frontale, verticale) che convergono in strozzature (*chokepoints*) narrative (*Dishonored*, *Halo*, *Crysis*).
- **Hub & Spoke:** Uno spazio sicuro centrale da cui diramano missioni o biomi (*Super Mario 64*, *Demon's Souls*, *Hades*).
- **Interconnesso / Metroidvania:** Grafo denso con chiavi/abilità e scorciatoie circolari che premiano la memoria spaziale.
- **Open World (Triangle Rule — *Breath of the Wild*):** Montagne e colline a forma triangolare nascondono ciò che c'è dietro, creando curiosità continua e linee di vista calibrate in modo che il giocatore veda sempre 2–3 punti di interesse dall'alto.

---

## 4. Pacing, Ritmo e Struttura Kishōtenketsu

### 4.1 Il Ciclo Tensione-Rilascio
Un livello di azione ininterrotta per 40 minuti non è emozionante: è **spossante** (assuefazione sensoriale). Il pacing alterna:
1. **Esplorazione / Quietude** (bassa intensità: narrativa ambientale, raccolta risorse);
2. **Escalation / Incontro** (media intensità: schermaglie, puzzle);
3. **Climax / Set-Piece** (alta intensità: arena, fuga, boss);
4. **Decompressione** (calo brusco: ricompensa, salvataggio, panorama mozzafiato).

### 4.2 Il Metodo Kishōtenketsu (Nintendo Level Design)
Molti livelli di *Super Mario 3D World* e *Donkey Kong Country: Tropical Freeze* seguono la struttura narrativa giapponese in **4 atti senza conflitto esplicito**:
1. **Ki (Introduzione):** Presenta una nuova meccanica in un ambiente **totalmente sicuro** (impossibile morire).
2. **Shō (Sviluppo):** Applica la meccanica in un contesto con **rischio reale** (es. sopra un burrone o con un nemico).
3. **Ten (Svolta / Twist):** Combina la meccanica con un'altra meccanica precedente o ne **ribalta l'uso** in modo inatteso.
4. **Ketsu (Conclusione):** Prova finale spettacolare che sfrutta la maestria acquisita per raggiungere l'obiettivo (es. bandiera finale).

---

## 5. Narrative Design e Integrazione Ludonarrativa

Il **Narrative Design** non è la semplice sceneggiatura (*Game Writing*): è il modo in cui **storia e meccaniche collaborano** per raccontare qualcosa attraverso l'interazione.

### 5.1 Risonanza vs Dissonanza Ludonarrativa
Coniato da Clint Hocking (2007), il termine **Ludonarrative Dissonance** indica il conflitto tra ciò che la storia afferma e ciò che le meccaniche fanno fare al giocatore.
- *Esempio di Dissonanza:* Un protagonista descritto nelle cutscene come un giovane spaventato e pacifista, che poi nel gameplay stermina 400 mercenari senza esitazione.
- *Esempio di Risonanza (Ludonarrative Resonance):* In *Papers, Please*, la burocrazia ripetitiva e stressante **è** sia la meccanica sia il tema emotivo del regime totalitario. In *Brothers: A Tale of Two Sons*, il controllo simultaneo dei due fratelli sui due stick analogici diventa esso stesso il climax emotivo finale.

### 5.2 Strumenti del Narrative Designer
- **Environmental Storytelling:** Raccontare eventi passati tramite lo spazio (una stanza con sedie rovesciate, segni di artigli e un diario lasciato a metà). *Half-Life 2*, *BioShock*, *Fallout* eccellono in questa tecnica.
- **Diegetic UI:** Elementi di interfaccia che esistono fisicamente dentro il mondo di gioco e sono percepiti anche dal personaggio (la barra della salute sulla spina dorsale della tuta in *Dead Space*, la mappa cartacea fisica in *Far Cry 2*).
- **Architetture Narrative Ramificate:**
  - *String of Pearls (Foldback / Diamond):* Scelte locali che divergono temporaneamente e poi convergono in snodi comuni per contenere i costi di produzione (es. giochi *Telltale*).
  - *State-Tracking / Reactive World:* Variabili di stato (*world flags*) che alterano dialoghi, fazioni e finali senza dover duplicare interi livelli (es. *Disco Elysium*, *Baldur's Gate 3*).

---

## 6. Onboarding e Tutorial Design

I primi 5–15 minuti determinano se un giocatore resterà o disinstallerà il gioco (in ambito mobile/F2P fino al 40–60% degli utenti abbandona durante il tutorial!).

### 6.1 Gerarchia dell'Efficacia dei Tutorial (dal migliore al peggiore)
1. **Invisible Tutorial (Level-Driven):** Lo spazio stesso insegna la meccanica senza una parola di testo. *Esempio iconico:* **World 1-1 di Super Mario Bros.** — Il giocatore nasce a sinistra con ampio spazio a destra; un Goomba arriva verso di lui; un blocco `?` è posto esattamente all'altezza del salto; il fungo rimbalza sul tubo e viene inevitabilmente raccolto dal giocatore, insegnando in 10 secondi movimento, salto, nemici e power-up.
2. **Contextual Prompt & Safe Space:** Un singolo suggerimento grafico discreto (icona del tasto) nel momento esatto in cui serve, in una zona sicura dove il giocatore può sperimentare subito.
3. **Progressive Disclosure:** Svelare una meccanica alla volta, mai un muro di 10 sistemi nei primi 3 minuti.
4. **Wall of Text / Modal Pop-up (DA EVITARE):** Interrompere il flusso di gioco con schermate testuali che i giocatori chiudono istintivamente senza leggere.

---

## 7. Anti-Pattern Comuni in Level Design, Narrativa e Onboarding

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **Pixel Hunting / Percorso Oscuro** | Il giocatore si perde perché la porta o la sporgenza si confonde con lo sfondo decorativo. | Usare contrasto cromatico/luminoso (regola *60-30-10*), *Leading Lines* e *Signifiers* coerenti in tutto il gioco. |
| **Info-Dump Iniziale** | 15 minuti di cutscene o 20 pop-up di testo prima di lasciare il controllo al giocatore. | Mettere il giocatore in controllo entro i primi 30–60 secondi e applicare *Progressive Disclosure*. |
| **Muri Invisibili Arbitrari** | Un muretto alto 50 cm blocca il passaggio mentre altrove il personaggio salta ostacoli alti 2 metri. | Allineare sempre la geometria visibile alle metriche fisiche di traversata (barriere chiare, burroni, cancelli alti). |
| **Arena Piatta Senza Coperture o Verticalità** | Stanze di combattimento rettangolari vuote che riducono il gameplay a "cammina all'indietro e spara". | Introdurre linee di vista spezzate, dislivelli, coperture distruttibili e loop di fuga (*flanking routes*). |

---

## 8. Checklist di Revisione del Capitolo
- [ ] Perché il *Greyboxing* deve sempre precedere l'*Environment Art*?
- [ ] Sai progettare un breve livello di 4 stanze applicando esattamente la struttura *Kishōtenketsu*?
- [ ] Qual è la differenza tra *Affordance* e *Signifier*, e tra *UI Diegetica* e *Non Diegetica*?
- [ ] Perché il World 1-1 di Super Mario Bros. è considerato l'archetipo dell'*Invisible Tutorial*?
