# Modulo 02 — Serializzazione: Bit-Packing, Quantizzazione, Delta Compression & Interest Management

In un Battle Royale da 100 giocatori a 30–60 Hz di tick rate, serializzare lo stato in JSON o persino in struct C++ raw (`float` a 32 bit) satura la banda del server e del client in pochi secondi. Un Senior Network Engineer ragiona **al singolo bit**.

---

## 1. Calcolo del Budget di Banda

Supponiamo un server con $P = 100$ giocatori, $E = 200$ entità dinamiche visibili, tick rate $f = 30\text{ Hz}$:
- **Senza ottimizzazione** (struct raw da 64 byte/entità):
  $$200 \times 64\text{ B} \times 30\text{ Hz} = 384\text{ KB/s} \approx 3.07\text{ Mbps per client}$$
  Egress totale del singolo server: $3.07 \times 100 = \mathbf{307\text{ Mbps}}$ (insostenibile in cloud e su reti mobili!).
- **Con Bit-Packing + Quantizzazione + Delta Compression + AoI** (~6 byte medi/entità attiva, ~40 entità rilevanti):
  $$40 \times 6\text{ B} \times 30\text{ Hz} = 7.2\text{ KB/s} \approx \mathbf{58\text{ Kbps per client}}$$
  Riduzione di oltre **50x** della banda e dei costi egress cloud!

---

## 2. Bit-Packing e Quantizzazione

Un `bool` in C++ occupa 8 bit; un `enum` con 6 valori occupa 32 bit; un intero `health` in $[0, 100]$ occupa 32 bit. Un **Bitstream** scrive esattamente il numero minimo di bit necessari ($\lceil \log_2(\text{range}) \rceil$):
- `bool` -> **1 bit**
- `enum` (6 valori) -> **3 bit**
- `health` $[0, 100]$ -> **7 bit** (rappresenta 0..127)

### 2.1 Quantizzazione di Valori in Virgola Mobile (Bounded Floats)

Se una coordinata $x \in [x_{\min}, x_{\max}]$ richiede precisione $\Delta$ (es. 1 mm = `0.001` su una mappa di `[-500, +500]` m):
$$N_{\text{valori}} = \left\lceil \frac{x_{\max} - x_{\min}}{\Delta} \right\rceil, \qquad B = \lceil \log_2(N_{\text{valori}} + 1) \rceil$$
Per `[-500, 500]` con risoluzione `0.01 m` (1 cm): $100{,}000$ valori $\implies$ **17 bit** (invece di 32 bit!).
- **Encode**: $q = \text{round}\left(\frac{\text{clamp}(x, x_{\min}, x_{\max}) - x_{\min}}{x_{\max} - x_{\min}} \cdot (2^B - 1)\right)$
- **Decode**: $\hat{x} = x_{\min} + \frac{q}{2^B - 1} \cdot (x_{\max} - x_{\min})$

### 2.2 Compressione dei Quaternioni: "Smallest-Three" (128 bit -> 29–32 bit!)

Un quaternione unitario $\mathbf{q} = (x, y, z, w)$ soddisfa $x^2 + y^2 + z^2 + w^2 = 1$ (e $\mathbf{q} \equiv -\mathbf{q}$).
**Algoritmo Smallest-Three**:
1. Trova l'indice `largestIdx` ($0..3$) della componente con valore assoluto massimo (codificabile in **2 bit**).
2. Se quella componente è negativa, nega l'intero quaternione (così la componente omessa è garantita $> 0$!).
3. Poiché la componente maggiore è esclusa, le altre 3 componenti giacciono tutte nell'intervallo stretto $\left[-\frac{1}{\sqrt{2}}, +\frac{1}{\sqrt{2}}\right] \approx [-0.7071, +0.7071]$.
4. Quantizza ciascuna delle 3 componenti rimanenti su **9 bit** (o **10 bit**):
   - Totale: $2 + 3 \times 9 = \mathbf{29\text{ bit}}$ (o 32 bit con 10 bit per componente, precisione $< 0.05^\circ$!).
5. **Decodifica**: ricostruisci la componente omessa come:
   $$c_{\text{largest}} = \sqrt{\max\big(0, \; 1 - (a^2 + b^2 + c^2)\big)}$$

---

## 3. Delta Compression (Snapshot Diffing)

In un gioco multiplayer, la maggior parte degli oggetti in un dato tick **non cambia stato** (o cambia solo posizione e non inventario/salute). La **Delta Compression** invia solo le differenze rispetto a uno stato precedente (**Baseline**) che il client ha **già confermato di aver ricevuto**!

```mermaid
sequenceDiagram
    participant S as Server (Ring Buffer Snapshot)
    participant C as Client

    S->>C: Snapshot #10 (Full Baseline)
    C->>S: Input + LastAckedSnapshot = #10
    S->>S: Calcola Delta(#11 - #10)
    S->>C: Snapshot #11 (Delta vs #10)
    Note over S,C: Snapshot #11 viene PERSO in rete!
    C->>S: Input + LastAckedSnapshot = #10 (ancora #10!)
    S->>S: Calcola Delta(#12 - #10) [NON vs #11!]
    S->>C: Snapshot #12 (Delta vs #10) -> Client recupera subito senza ritrasmissioni!
```

### Regole Fondamentali della Delta Compression
1. **Mai calcolare il delta rispetto a uno snapshot non confermato**: se il pacchetto intermedio si perde, il client non potrebbe decodificare nessun pacchetto futuro!
2. Il server mantiene un **Ring Buffer** degli ultimi $K$ snapshot inviati a ciascun client (es. 64 snapshot $\approx$ 1–2 secondi).
3. Se `LastAckedSnapshot` del client è troppo vecchio (uscito dal ring buffer), il server invia un **Full Snapshot** (baseline refresh).
4. **Bitmask di presenza**: ogni entità/campo ha 1 bit iniziale (`changed?`): se `0`, si saltano completamente tutti i bit di quel campo!

---

## 4. Interest Management (Area of Interest — AoI) & Prioritization

Un giocatore in un angolo della mappa non deve ricevere aggiornamenti sui giocatori a 2 km dietro una montagna (sia per risparmiare banda, sia per **prevenire i Wallhack/ESP**!).

### Tecniche di Interest Management
1. **Spatial Grid / Cell-based AoI**: il mondo è diviso in celle; il client riceve solo le entità nella propria cella e nelle 8 celle adiacenti.
2. **Visibility / PVS (Potentially Visible Set)**: pre-calcolo delle zone visibili tra stanze/corridoi (usato da *Counter-Strike* e *Valorant* come difesa anti-wallhack: il server semplicemente **non invia** i pacchetti dei nemici non visibili!).
3. **Priority Accumulator (Bandwidth Budgeting)**: quando ci sono troppe entità dentro l'AoI per entrare in un singolo datagramma da 1200 byte:
   - Ogni entità accumula una priorità ogni tick: `priority += baseWeight / distance`.
   - Si ordinano le entità per priorità decrescente e si impacchettano nel datagramma fino a esaurimento del budget (es. 1100 byte).
   - Le entità inviate azzerano la propria priorità; quelle rimaste fuori continuano ad accumulare priorità così da garantire l'invio nei tick successivi (*zero starvation*, frequenza adattiva con la distanza!).

---

## 5. Anti-Pattern nella Serializzazione

| Anti-Pattern | Conseguenza | Soluzione |
|---|---|---|
| **Inviare JSON / XML / Protobuf non compresso nel tick real-time** | Overhead enorme, allocazioni heap, latency spike | Bitstream binario custom con bit-packing e quantizzazione; riservare JSON/gRPC a lobby/matchmaking |
| **Inviare la posizione di tutti i nemici al client** | Facilita **Wallhack / Radar Hack** (basta leggere la RAM del client) | **Server-Side Fog of War / PVS Interest Management** |
| **Scrivere struct C++ direttamente con `memcpy` sul socket** | Bug di **Endianness**, **Struct Padding** diverso tra compilatori/architetture (x86 vs ARM) | Serializzatore esplicito campo-per-campo in Network Byte Order (o Little-Endian fisso) |
