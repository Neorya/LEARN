# Capitolo 05: Documentazione (GDD), Prototipazione e Playtesting

## 1. Documentazione Moderna nel Game Design

L'epoca del "GDD Bibbia" monolitico da 300 pagine scritto prima di scrivere una singola riga di codice è tramontata: un documento così lungo diventa obsoleto nella prima settimana di sviluppo e nessuno nel team lo legge.

Oggi gli studi professionali (da indie a AAA) adottano una **documentazione modulare, visiva e viva** (spesso su Confluence, Notion, Miro o Obsidian).

### 1.1 I Tre Documenti Chiave

| Documento | Lunghezza | Scopo Principale | Destinatari |
| :--- | :--- | :--- | :--- |
| **Design Pillars & High Concept** | 1 pagina | Fissa identità, 3–4 pilastri non negoziabili, target audience e *Design Razor* (cosa il gioco **non** è). | Tutto il team, publisher, stakeholder. |
| **One-Page Design Document** | 1 pagina (spesso A3 visivo) | Comunica un intero sistema, livello o meccanica con diagrammi, schizzi, metriche e flusso in un colpo d'occhio. | Designer, programmer, artist, QA. |
| **GDD Modulare / Feature Brief** | 2–5 pagine per feature | Specifica in dettaglio regole, edge case, stati, parametri numerici, requisiti audio/VFX e criteri di accettazione per una singola feature. | Implementatori (code/art/audio) durante uno sprint. |

### 1.2 Anatomia dei Design Pillars (Pilastri di Progetto)
Un buon Pilastro è **specifico e decisionale** (ti aiuta a dire "no" alle idee fuori tema):
- *Pilastro debole:* "Combattimento divertente e grafica bella." (Inutile: vale per qualsiasi gioco).
- *Pilastro forte (es. DOOM 2016):* **"Push-Forward Combat"** — La salute e le munizioni si ottengono solo aggredendo i nemici da vicino; nascondersi dietro una copertura porta alla morte. (Questo pilastro da solo elimina subito rigenerazione passiva, coperture tattiche e fucili da cecchino passivi!).

---

## 2. Prototipazione: "Fail Faster"

Come insegna il celebre motto di Extra Credits e Rami Ismail (**Fail Faster**), l'obiettivo di un prototipo non è scrivere codice pulito o bella grafica, ma **rispondere a una domanda di design precisa nel minor tempo possibile** (ore o giorni, non mesi).

```mermaid
flowchart LR
    Q["1. Ipotesi / Domanda\n(Es. Il rampino è divertente\ncon questa gravità?)"] --> P["2. Prototipo Minimo\n(Carta, Greybox, Script)"]
    P --> T["3. Playtest\n(Osservazione reale)"]
    T --> A["4. Analisi & Decisione"]
    A -->|"Funziona -> Espandi"| Next["Feature / Vertical Slice"]
    A -->|"Non funziona -> Pivot / Scarta"| Q
```

### 2.1 Tipologie di Prototipi
1. **Paper Prototyping (Prototipo Cartaceo):** Carta, forbici, dadi, pedine, post-it. Ideale per giochi a turni, card game, sistemi economici, flussi UI e layout di livello. Costo prossimo allo zero, iterazione in tempo reale durante il test stesso!
2. **Digital Toy / Greybox Prototype (Minimum Viable Toy):** Un singolo ambiente vuoto con cubi e sfere per testare il **Core Mechanic** e il **Game Feel** (es. movimento, salto, guida, sparo). *Regola:* Se il "giocattolo" base non è divertente senza punteggio e senza nemici, il gioco parte svantaggiato.
3. **Spreadsheet / Monte Carlo Prototype:** Fogli di calcolo (Google Sheets / Excel) o script Python per simulare economie, curve XP e bilanciamento del combattimento su 10.000 run prima di implementare l'UI.
4. **Vertical Slice:** Una fetta giocabile di 10–15 minuti che rappresenta la **qualità finale** (arte, audio, UI, gameplay, prestazioni) di tutti i sistemi principali integrati. Serve per validare il *pipeline produttivo* e convincere publisher/investitori (tipicamente alla fine della Pre-Produzione).

---

## 3. Metodologia Scientifica di Playtesting

Il designer è il peggior tester del proprio gioco: conosce ogni trucco, ogni scorciatoia e la logica interna di ogni pulsante (*Curse of Knowledge*). Il **Playtesting** è il processo strutturato di osservazione di giocatori reali che interagiscono col gioco.

### 3.1 Tipologie di Playtest
- **Kleenex Test (Usa e Getta):** Test con giocatori che **non hanno mai visto il gioco prima** per valutare l'onboarding, la leggibilità visiva e le prime impressioni. Poiché una persona può giocare "per la prima volta" una sola volta nella vita, questi tester vanno usati con parsimonia!
- **Blind Playtest:** Il tester riceve il controller senza alcuna spiegazione verbale da parte del designer. Il designer resta in silenzio dietro di lui a prendere appunti.
- **Think-Aloud Protocol:** Si chiede al tester di verbalizzare ad alta voce i propri pensieri mentre gioca (*"Mmm, penso che questa leva apra il cancello... no, aspetta, perché non succede niente?"*). Rivela immediatamente discrepanze tra il **Modello Mentale** del giocatore e il modello del designer.
- **Focused / Combat Playtest:** Test ripetuti con giocatori esperti per scovare exploit, strategie dominanti e problemi di bilanciamento endgame.

### 3.2 Le 5 Regole d'Oro del Moderatore di Playtest
1. **NON difendere mai il gioco e NON spiegare cosa fare:** Se il giocatore si blocca, il problema è nel design, non nel giocatore. Aiutalo solo se il blocco supera i 2–3 minuti per poter testare il resto del livello.
2. **Osserva cosa fanno, non solo cosa dicono:** I giocatori sono spesso educati e dicono "mi è piaciuto molto", mentre il loro linguaggio corporeo mostrava confusione o noia.
3. **Distingui il Problema dalla Soluzione proposta dal giocatore:** Come diceva Bill Hader / Mark Rosewater (Magic: The Gathering): *"I giocatori sono bravissimi a individuare quando qualcosa non va, ma quasi sempre pessimi nel proporre la soluzione giusta."* Se un tester dice "questo boss ha troppa vita", il vero problema potrebbe essere che le finestre di attacco sono poco leggibili o che l'arma manca di feedback!
4. **Fai domande aperte e neutre:** Evita *"Ti è piaciuto il salto?"* (domanda pilotata). Chiedi *"Qual è stato il momento più frustrante e quello più divertente?"*.
5. **Registra video + audio + input:** Rivedere la registrazione consente di notare micro-esitazioni sfuggite dal vivo.

---

## 4. Telemetria, Metriche e Analisi Quantitativa

Quando il numero di tester cresce (beta, Early Access, live ops), l'osservazione qualitativa si integra con la **Game Analytics (Telemetria)**.

### 4.1 Strumenti e Metriche Chiave

| Metrica / Strumento | Definizione | Cosa Permette di Scoprire |
| :--- | :--- | :--- |
| **Death Heatmap** | Mappa spaziale colorata delle coordinate `(x, y, z)` in cui i giocatori muoiono di più. | Picchi di difficoltà imprevisti, salti mal calibrati, nemici in posizioni scorrette. |
| **Funnel Analysis (Imbuto)** | Percentuale di giocatori che completano ogni step sequenziale (es. Avvio -> Tutorial -> Livello 1 -> Boss 1). | Identifica il punto esatto di abbandono (*drop-off cliff*). |
| **Retention (D1 / D7 / D30)** | Percentuale di giocatori che tornano dopo 1, 7 o 30 giorni dalla prima sessione. | **D1** misura onboarding e Core Loop; **D7** misura Meso Loop; **D30** misura Macro Loop e profondità. |
| **Session Length & Frequency** | Durata media di una sessione e numero di sessioni al giorno/settimana. | Verifica se il ritmo reale corrisponde al Meso Loop progettato. |
| **Pick Rate vs Win Rate** | Frequenza con cui un'arma/eroe viene scelto rispetto a quanto spesso vince. | Alta pick rate + alta win rate = **Overpowered / Strategia Dominante**. Bassa pick rate + alta win rate = meccanica di nicchia per esperti. |

### 4.2 Combinare Qualitativo e Quantitativo
- La **Telemetria (Quantitativo)** ti dice **COSA** sta succedendo e **DOVE** (*"Il 42% dei giocatori abbandona al minuto 8 nella Stanza 3"*).
- Il **Playtest (Qualitativo)** ti dice **PERCHÉ** sta succedendo (*"I giocatori non capiscono che il muro crepato è distruttibile con la bomba"*).

---

## 5. Iterazione e Post-Mortem

Ogni ciclo di sviluppo o milestone dovrebbe concludersi con un breve **Post-Mortem** strutturato in tre colonne:
1. **What Went Right (Cosa ha funzionato):** Pratiche e decisioni da replicare.
2. **What Went Wrong (Cosa non ha funzionato):** Problemi di design, scope, comunicazione o stima.
3. **Action Items (Azioni concrete):** Modifiche specifiche al processo per il prossimo sprint/progetto.

---

## 6. Anti-Pattern Comuni nella Documentazione e nel Playtesting

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **GDD Enciclopedico Statico** | Scrivere 200 pagine prima di testare un prototipo; il documento diverge dal codice dopo 2 settimane. | Usare **One-Page Design** e documenti modulari aggiornati ad ogni iterazione. |
| **Testare Solo con Amici/Colleghi** | Amici e dev conoscono già il gioco o evitano critiche per gentilezza (*Confirmation Bias*). | Organizzare **Blind Playtest** con utenti del target reale che non hanno alcun legame personale col team. |
| **Over-Engineering del Prototipo** | Passare 3 settimane a scrivere un'architettura perfetta e shader avanzati per una meccanica che verrà scartata. | Codice usa-e-getta (*throwaway code*) e asset primitivi in fase di prototipazione; rifattorizzare solo dopo la validazione del divertimento. |
| **Cambiare 10 Variabili tra Due Playtest** | Modificare gravità, danni, mappa e UI insieme rende impossibile capire quale modifica abbia causato il miglioramento o il peggioramento. | Isolare le variabili: testare 1–2 ipotesi mirate per ciclo di playtest. |

---

## 7. Checklist di Revisione del Capitolo
- [ ] Qual è la differenza tra un *Design Pillar* efficace e uno generico?
- [ ] Perché un *Paper Prototype* è spesso superiore a un prototipo digitale nelle prime 48 ore di un sistema a turni?
- [ ] Qual è la regola fondamentale quando un playtester propone una soluzione specifica durante un test?
- [ ] Come si integrano *Funnel Analysis* (quantitativo) e *Think-Aloud Protocol* (qualitativo)?
