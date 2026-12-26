# Modulo 03 — Real-Time Netcode: Client-Side Prediction, Server Reconciliation, Entity Interpolation & Lag Compensation

In un'architettura **Authoritative Server**, se il client aspettasse la risposta del server prima di muovere il proprio personaggio, anche un RTT modesto di 80 ms renderebbe i comandi "gommosi" e ingiocabili. Il netcode moderno risolve questo paradosso combinando **quattro tecniche complementari** (rese celebri dal *Source Engine* di Valve e da *Overwatch*).

---

## 1. Client-Side Prediction (CSP)

Quando il giocatore preme `W` (avanti), il client **non aspetta il server**:
1. Assegna un `inputSeq` monotono crescente al comando e lo invia al server.
2. **Simula immediatamente in locale** il movimento usando la **stessa esatta funzione di fisica** del server (`simulateMove(state, input, FIXED_DT)`).
3. Salva la coppia `(inputSeq, input, predictedState)` in un **Ring Buffer locale**.

**Risultato**: Risposta ai comandi a **0 ms percepiti**!

---

## 2. Server Reconciliation

Cosa succede quando la predizione del client diverge dallo stato autorevole del server (es. un altro giocatore ci ha spinto, un'esplosione ci ha spostato, o c'è stato packet loss)?

```mermaid
sequenceDiagram
    participant C as Client (Locale t=105)
    participant S as Server (Autorevole)

    C->>S: Input #101 (W) [Predice x=1.0]
    C->>S: Input #102 (W) [Predice x=2.0]
    C->>S: Input #103 (W) [Predice x=3.0]
    S->>C: Snapshot: lastProcessedInput=#101, authPos=0.5 (collisione!)
    Note over C: Reconciliation su Client:<br/>1. Scarta input <= #101 dal buffer<br/>2. Ripristina stato a authPos=0.5<br/>3. Riapplica (Replay) #102 e #103 in 1 frame!<br/>4. Nuova posizione corretta: x=2.5
```

### Algoritmo di Server Reconciliation (C++20)

```cpp
struct InputCmd {
    uint32_t seq;
    float moveX, moveZ;
    bool jump;
};

struct PlayerState {
    float x, y, z;
    float vx, vy, vz;
};

// Funzione deterministica CONDIVISA tra Client e Server
PlayerState simulateTick(PlayerState s, const InputCmd& cmd, float dt);

void onServerSnapshot(PlayerState& currentState,
                      std::deque<InputCmd>& pendingInputs,
                      uint32_t lastAckedSeq,
                      const PlayerState& authoritativeState,
                      float fixedDt) {
    // 1. Rimuovi tutti gli input già processati dal server
    while (!pendingInputs.empty() && pendingInputs.front().seq <= lastAckedSeq) {
        pendingInputs.pop_front();
    }

    // 2. Parti dallo stato autorevole confermato dal server
    PlayerState reconciled = authoritativeState;

    // 3. Replay di tutti gli input locali ancora "in volo" (unacknowledged)
    for (const auto& cmd : pendingInputs) {
        reconciled = simulateTick(reconciled, cmd, fixedDt);
    }

    // 4. Error Smoothing: evita "scatti" visivi bruschi (rubber-banding)
    // se la differenza è piccola, interpola l'offset visivo verso 0 in ~100ms
    currentState = reconciled;
}
```

> **Visual Error Smoothing**: Se `distance(reconciled, oldPredicted) < 0.01f`, ignora. Se è moderata (es. 0.05–1.0 m), aggiorna subito la fisica ma accumula l'errore in un `visualErrorOffset` che decade esponenzialmente a zero in pochi frame, eliminando il fastidioso *snapping* visivo.

---

## 3. Entity Interpolation (Giocatori Remoti)

Mentre il giocatore locale è simulato **nel presente** (grazie a CSP), gli altri giocatori (remoti) non possono essere predetti in modo affidabile perché il client non conosce i loro input futuri.

- **Problema**: Gli snapshot arrivano a intervalli discreti (es. ogni 50 ms a 20 Hz) e con jitter di rete. Mostrare direttamente l'ultimo snapshot ricevuto fa muovere i nemici a scatti.
- **Soluzione (Entity Interpolation)**: Si renderizzano tutte le entità remote leggermente **nel passato**, con un ritardo fisso `INTERP_DELAY` (tipicamente `2 * snapshotInterval`, es. 100 ms a 20 Hz, o 33–50 ms a 60 Hz).
- Poiché `renderTime = serverTime - INTERP_DELAY` cade sempre **tra due snapshot già ricevuti** $S_k$ e $S_{k+1}$, si interpola fluidamente:
  $$\alpha = \frac{\text{renderTime} - S_k.\text{timestamp}}{S_{k+1}.\text{timestamp} - S_k.\text{timestamp}} \in [0, 1]$$
  $$\mathbf{p} = \text{Lerp}(S_k.\mathbf{p}, S_{k+1}.\mathbf{p}, \alpha), \qquad \mathbf{q} = \text{Slerp}(S_k.\mathbf{q}, S_{k+1}.\mathbf{q}, \alpha)$$

> **Extrapolation (Dead Reckoning)**: Se un picco di packet loss svuota il buffer di interpolazione, si può estrapolare brevemente la velocità (max 100–250 ms) per poi convergere verso il prossimo snapshot reale. Usarla oltre 250 ms causa nemici che attraversano i muri prima di teletrasportarsi indietro.

---

## 4. Lag Compensation (Hitbox Rewind)

Immagina uno sparatutto competitivo: il Giocatore A (ping 80 ms) mira esattamente alla testa del Giocatore B (che sta correndo) e spara.
- A causa di **Entity Interpolation** (es. 50 ms) + **Half-RTT** (40 ms), ciò che A vede sul proprio schermo è la posizione che B occupava **90 ms nel passato**!
- Senza Lag Compensation, quando il pacchetto di sparo arriva al server, B si è già spostato di 0.5 metri e il colpo fallisce (*missing shots* frustrante).

### Come funziona lo Hitbox Rewind sul Server
1. Il server conserva un **History Ring Buffer** delle posizioni/hitbox di tutti i giocatori per l'ultimo secondo (es. 64–128 tick).
2. Quando il server riceve il comando di sparo da A, calcola il timestamp esatto che A stava osservando sullo schermo:
   $$t_{\text{target}} = t_{\text{server}} - \frac{\text{RTT}_A}{2} - \text{InterpDelay}_A$$
3. Il server **riavvolge temporaneamente** le hitbox degli altri giocatori al tempo $t_{\text{target}}$ (interpolando tra i due tick storici adiacenti), esegue il **raycast autorevole**, applica il danno se colpito, e **ripristina** subito le hitbox al presente.

### Trade-off Critici: "Shot Behind Cover" & Peeker's Advantage
- **Shot Behind Cover**: Se il Giocatore A ha 250 ms di ping, può colpire B quando sullo schermo di B quest'ultimo è già corso dietro un muro! **Mitigazione**: imporre un **Max Rewind Cap** rigoroso sul server (es. **150–200 ms** massimi): giocatori con ping > 200 ms non ottengono rewind aggiuntivo.
- **Peeker's Advantage**: Chi sbuca da un angolo (*peeker*) vede il difensore fermo prima che il proprio movimento raggiunga il difensore via rete (vantaggio $\approx \text{Half-RTT}_{\text{peeker}} + \text{Half-RTT}_{\text{defender}} + \text{InterpDelay}$). Si riduce con alto tick rate (64–128 Hz), basso `InterpDelay` e server regionali vicini ai giocatori.

---

## 5. Tabella Riepilogativa del Real-Time Netcode

| Tecnica | Dove gira | Cosa risolve | Costo / Trade-off |
|---|---|---|---|
| **Client-Side Prediction** | Client (entità locale) | Elimina input lag | Richiede fisica condivisa client/server |
| **Server Reconciliation** | Client (entità locale) | Corregge divergenze da stato autorevole | Replay CPU su burst; richiede smoothing |
| **Entity Interpolation** | Client (entità remote) | Elimina scatti e jitter di rete | Aggiunge delay visivo ($1\text{--}2$ snapshot) |
| **Lag Compensation** | Server (hitscan) | Permette di mirare direttamente sul bersaglio | Effetto *shot behind cover* (serve rewind cap) |
