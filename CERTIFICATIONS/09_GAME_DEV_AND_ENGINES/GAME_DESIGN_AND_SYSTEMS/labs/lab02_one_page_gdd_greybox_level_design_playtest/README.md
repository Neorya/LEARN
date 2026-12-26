# Lab 02: One-Page GDD, Level Design Blueprint e Protocollo di Blind Playtest

## Obiettivo del Laboratorio
In questo laboratorio pratico (*Learn by Doing*) affronterai il flusso di lavoro completo di un Game & Level Designer in fase di pre-produzione:
1. Redigere un **One-Page Design Document** professionale per una nuova meccanica d'azione;
2. Progettare il **Layout Top-Down** di un livello completo applicando *Kishōtenketsu*, *Leading Lines*, *Landmarks* e *Pacing Chart*;
3. Costruire un **Protocollo di Blind Playtest** e compilare un report di iterazione basato su dati qualitativi e quantitativi.

## Strumenti Consigliati
- Carta a quadretti e penna/evidenziatori, **oppure** uno strumento digitale gratuito come *draw.io / Excalidraw / Miro / Figma* e un editor Markdown.

---

## Fase 1: Definire Pillars, MDA e One-Page Design Document

Crea un file `one_page_design.md` nella tua cartella di lavoro per un prototipo di gioco Action-Platformer 2D intitolato **"Solar Grapple"** (un esploratore dotato di un rampino magnetico che si ricarica solo colpendo prismi di luce).

Compila le seguenti **6 sezioni obbligatorie** rimanendo entro il limite di **una sola pagina stampabile**:

1. **High Concept (2 righe):** Pitch immediato del gioco e del suo *hook* unico.
2. **Design Pillars (esattamente 3):** Devono fungere da *Design Razor*. Esempio:
   - *Momentum is Life:* Fermarsi è pericoloso; mantenere velocità amplifica raggio e potenza del rampino.
   - *Read at a Glance:* Ogni punto agganciabile usa una silhouette circolare dorata ad alto contrasto.
   - *Fair Mastery:* Nessuna morte improvvisa; ogni salto offre Coyote Time (100 ms) e Input Buffering (120 ms).
3. **Mappatura MDA:**
   - **Aesthetics target:** Sensation, Challenge, Discovery.
   - **Dynamics attese:** Concatenazione fluida di oscillazioni (*flow-state swinging*), scelta tra percorso sicuro basso e percorso veloce alto (*Risk vs Reward*).
   - **Mechanics core:** Parametri numerici precisi (lunghezza massima rampino `6m`, tempo di aggancio `0.05s`, cooldown `0.4s`, boost in uscita `+25%` velocità tangenziale).
4. **Core Gameplay Loop (Diagramma testuale o ASCII/Mermaid):** Micro Loop (10s) e Meso Loop (5 min).
5. **Edge Cases & Stati:** Cosa succede se il giocatore aggancia un prisma mentre è già in caduta libera? Cosa succede se preme salto durante l'oscillazione?
6. **Design Razor (Cosa NON è questo gioco):** Elenca almeno 3 meccaniche esplicitamente escluse (es. "Nessun inventario, nessun albero delle abilità passivo, nessun danno da caduta").

---

## Fase 2: Level Design Blueprint con Struttura Kishōtenketsu

Disegna (su carta a quadretti o su Excalidraw/draw.io, salvando l'immagine o il diagramma ASCII nel tuo file `level_blueprint.md`) un livello completo suddiviso in **4 Zone + 1 Landmark Centrale**, rispettando una griglia metrica dove `1 quadretto = 1 metro` (altezza salto base = `3 m`, raggio rampino = `6 m`).

### Vincoli Progettuali delle 4 Zone
- **Zona 1 — Ki (Introduzione Sicura):**
  - Il giocatore entra da sinistra; un burrone di soli `2 m` (con fondo sicuro/risalita immediata, **impossibile morire**) ha sopra di sé un singolo prisma dorato illuminato da un fascio di luce (*Leading Line*).
  - **Vincolo:** Nessun testo tutorial! Usa solo posizione, luce e una scia di 3 gemme (*Breadcrumb Trail*) che disegnano l'arco di oscillazione.
- **Zona 2 — Shō (Sviluppo con Rischio):**
  - Una sequenza di 3 prismi consecutivi sopra un precipizio reale (morte al contatto), intervallati da una piattaforma intermedia di respiro.
  - Inserisci un **bivio Risk vs Reward**: percorso basso sicuro (lento) vs percorso alto con 2 agganci rapidi che porta a un collezionabile segreto.
- **Zona 3 — Ten (Svolta / Twist):**
  - Introduci un **Prisma Mobile** (o un Prisma Fragile che si spezza 1 secondo dopo l'aggancio), costringendo il giocatore a combinare il tempismo del salto con lo slancio del rampino.
- **Zona 4 — Ketsu (Climax & Decompressione):**
  - Una scalata verticale spettacolare verso il **Landmark** visibile fin dalla Zona 1 (la Torre Solare), seguita da una piattaforma panoramica calma con l'uscita del livello.

### Pacing Chart
Sotto la mappa, traccia un grafico a 2 assi (`X = Progressione % del livello 0..100%`, `Y = Intensità Emotiva 1..10`) assicurandoti che siano presenti **almeno 2 valli di decompressione** tra i picchi di tensione.

---

## Fase 3: Costruzione del Protocollo di Blind Playtest

Crea un file `playtest_protocol.md` strutturato in 4 parti pronte per una sessione reale con 5 tester esterni:

1. **Ipotesi da Validare (3 domande precise):**
   - *Ipotesi A (Onboarding):* Almeno 4 tester su 5 capiscono come agganciare il primo prisma nella Zona 1 entro 15 secondi senza istruzioni verbali?
   - *Ipotesi B (Leggibilità):* I tester riconoscono immediatamente la differenza visiva tra Prisma Normale e Prisma Fragile nella Zona 3?
   - *Ipotesi C (Pacing):* Il tasso di morte nella Zona 2 resta tra 1 e 3 tentativi (Flow Channel) senza causare frustrazione?
2. **Script del Moderatore (Introduzione neutra):** Scrivi il testo esatto di 5 righe da leggere al tester per attivare il *Think-Aloud Protocol* senza influenzarlo ("Non stiamo testando te, stiamo testando il gioco...").
3. **Griglia di Osservazione (Tabella):** Colonne per `Timestamp`, `Zona`, `Evento Osservato (Morti/Esitazioni)`, `Citazione Testuale del Tester`, `Severità (P0 Bloccante / P1 Alto / P2 Minore)`.
4. **Questionario Post-Test (5 domande aperte non pilotate):** Evita domande sì/no; indaga il momento più confuso, il momento più esaltante e la percezione della difficoltà.

---

## Fase 4: Simulazione di Analisi e Piano di Iterazione

Immagina di aver completato i 5 playtest e di aver raccolto i seguenti dati reali:
- **Telemetria:** 80% delle morti avviene all'ingresso della Zona 3 (primo Prisma Fragile).
- **Osservazione qualitativa:** 4 tester su 5 esclamano *"Eh?! Perché si è rotto subito?!"* e propongono *"Rendi il livello più corto"*.

Scrivi nel tuo `playtest_protocol.md` una sezione **"Analisi e Action Plan"** rispondendo a:
1. Qual è la **vera causa radice** del problema (distinguendo il sintomo dalla soluzione errata proposta dai tester)?
2. Quali **2 modifiche mirate** (una di *Signifier/Telegraphing* visivo-sonoro e una di *Kishōtenketsu/Safe Space*) applicheresti prima del prossimo ciclo di test?
3. Come misureresti il successo della modifica nella prossima sessione di playtest?

---

## Criteri di Completamento
- [ ] `one_page_design.md` contiene tutte le 6 sezioni, parametri numerici concreti e un *Design Razor* esplicito.
- [ ] `level_blueprint.md` presenta la mappa completa in 4 zone *Kishōtenketsu* con metrica coerente, Landmark visibile e Pacing Chart con decompressioni.
- [ ] `playtest_protocol.md` distingue chiaramente dati quantitativi, osservazioni qualitative, causa radice e piano di iterazione con variabili isolate.
