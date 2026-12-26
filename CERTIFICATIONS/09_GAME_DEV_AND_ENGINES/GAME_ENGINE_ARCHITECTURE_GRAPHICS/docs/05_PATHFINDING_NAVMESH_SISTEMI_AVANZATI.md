# Modulo 05 — Pathfinding (A\*), NavMesh, Local Avoidance & Job Systems

La navigazione intelligente in ambienti 3D complessi richiede di separare la **pianificazione globale del percorso** (Pathfinding su grafo/NavMesh) dal **movimento locale continuo** (Steering & Local Avoidance), il tutto scalato su più core tramite un **Job System**.

---

## 1. Algoritmo A\* (A-Star)

A\* è un algoritmo di ricerca informata su grafo pesato $G = (V, E)$ che minimizza la funzione di costo stimato:
$$f(n) = g(n) + h(n)$$
dove:
- $g(n)$ è il costo esatto accumulato dal nodo iniziale `start` al nodo $n$.
- $h(n)$ è l'**euristica** che stima il costo rimanente da $n$ a `goal`.

### 1.1 Proprietà Formali dell'Euristica
- **Ammissibilità**: $h(n) \le h^*(n)$ (non sovrastima mai il costo reale). Garantisce che A\* trovi il **percorso ottimo**.
- **Consistenza (Monotonicità)**: $h(n) \le c(n, n') + h(n')$ per ogni arco $(n, n')$. Garantisce che quando un nodo viene estratto dalla *Open List*, il suo $g(n)$ è già definitivo (nessuna riapertura necessaria).

| Tipo di Griglia / Grafo | Euristica Consigliata | Formula |
|---|---|---|
| Griglia 4 direzioni | **Manhattan** | $|x_1 - x_2| + |y_1 - y_2|$ |
| Griglia 8 direzioni | **Octile / Chebyshev** | $\max(\Delta x, \Delta y) + (\sqrt{2} - 1)\min(\Delta x, \Delta y)$ |
| Spazio continuo / NavMesh | **Euclidea** | $\sqrt{(x_1 - x_2)^2 + (y_1 - y_2)^2 + (z_1 - z_2)^2}$ |

> **Weighted A\***: Usando $f(n) = g(n) + w \cdot h(n)$ con $w > 1$ (es. $w = 1.2$), si perde la garanzia di ottimalità stretta ma si riduce drasticamente il numero di nodi esplorati (fino a 5–10x più veloce in giochi real-time).

### 1.2 Ottimizzazioni Critiche di A\* in Produzione
1. **Strutture dati**: La *Open List* deve essere un **Binary Min-Heap** (o *4-ary Heap* per migliore località L1) con $O(\log N)$ su `push`/`pop`.
2. **Zero-Allocation Reset (Generation Counter)**: Invece di fare `memset` dell'intera griglia di 100.000 nodi a ogni ricerca A\*, si mantiene un `uint32_t searchId` globale incrementato a ogni query: un nodo è considerato visitato solo se `node.lastSearchId == currentSearchId`.
3. **Time-Slicing**: Limitare A\* a un budget massimo di nodi espansi per frame (es. 200 nodi/frame per agente) salvando lo stato della ricerca tra un frame e l'altro.
4. **HPA\* (Hierarchical Pathfinding A\*)**: Per mappe enormi, suddividere il mondo in cluster collegati da portali ed eseguire A\* prima sul grafo astratto dei cluster, poi localmente.

---

## 2. Navigation Mesh (NavMesh) & Funnel Algorithm

Le griglie uniformi esplodono in memoria in ambienti 3D con piani multipli (ponti, scale, edifici). Lo standard industriale (adottato da Unreal, Unity, Godot via **Recast & Detour**) è la **NavMesh**: una partizione della superficie calpestabile in **poligoni convessi** (triangoli o poligoni fino a 6 vertici).

### 2.1 Pipeline di Generazione (Recast)

```mermaid
flowchart LR
    G["Geometria Livello\n(Triangoli 3D)"] --> V["Voxelizzazione\n(Heightfield)"]
    V --> F["Filtraggio Walkable\n(Slope max, Step height, Agent radius)"]
    F --> R["Watershed / Region\nPartitioning"]
    R --> C["Contour Tracing\n& Semplificazione"]
    C --> P["Poligoni Convessi\n(NavMesh + Adiacenze)"]
```

### 2.2 Perché A\* sulla NavMesh non basta: String Pulling (Funnel Algorithm)

Eseguire A\* sul grafo duale della NavMesh (dove ogni nodo è un poligono e ogni arco è uno spigolo condiviso / *portale*) produce un **corridor** (sequenza di poligoni attraversati). Connettere i centroidi dei poligoni genera un percorso a zig-zag innaturale!

La soluzione è il **Simple Stupid Funnel Algorithm (SSFA)**:
1. Si estrae la sequenza di **portali** (segmenti $[L_i, R_i]$ condivisi tra poligoni adiacenti).
2. Si mantiene un "imbuto" (*funnel*) definito da un vertice `apex` e due raggi (`left`, `right`).
3. Si avanza lungo i portali restringendo l'imbuto finché un lato non attraversa l'altro: in quel momento quel vertice diventa un **angolo obbligatorio** (waypoint reale) e il nuovo `apex`.
4. Risultato: il percorso **euclideo più breve possibile** all'interno del corridor in tempo lineare $O(P)$!

---

## 3. Steering Behaviors & Local Avoidance (RVO / ORCA)

La NavMesh conosce solo ostacoli statici; per evitare collisioni dinamiche tra decine o centinaia di agenti:
- **Reynolds Steering Behaviors**: forze additive (*Seek, Arrive, Separation, Alignment, Cohesion*). Semplici ma soggette a oscillazioni (*jitter*) in corridoi stretti.
- **ORCA (Optimal Reciprocal Collision Avoidance / RVO2)**: ogni agente costruisce nel piano delle velocità i semipiani delle velocità "sicure" assumendo che anche l'altro agente si assuma metà della responsabilità di schivata (*reciprocity*), risolvendo un piccolo problema di programmazione lineare 2D. Garantisce movimento fluido senza oscillazioni nelle folle.

---

## 4. Multi-Threading: Fiber / Work-Stealing Job System

Nel game engine moderno il modello classico "1 thread per sottosistema" (Render Thread, Physics Thread, Audio Thread, AI Thread) lascia i core sottoutilizzati quando un sottosistema ha un picco di carico.

Lo standard AAA (es. Naughty Dog, Unreal TaskGraph, Unity C# Job System) è un **Job System** basato su **Work-Stealing Deques**:

```mermaid
flowchart TB
    Main["Main Thread\nSottomette Job DAG"] --> Q0["Worker 0 Deque\n(Pinned Core 0)"]
    Main --> Q1["Worker 1 Deque\n(Pinned Core 1)"]
    Main --> Q2["Worker 2 Deque\n(Pinned Core 2)"]
    Q2 -.->|"Work Stealing (coda vuota)"| Q0
    Q0 --> C["Atomic Counter\n(Dipendenze DAG)"]
    Q1 --> C
    Q2 --> C
```

- **1 Worker Thread per core fisico** (evita context-switch costosi dell'OS).
- **Dipendenze via Atomic Counter**: un job padre (es. `RenderSubmit`) viene schedulato automaticamente quando il contatore atomico dei suoi job figli (es. `FrustumCull`, `Skinning`, `ParticleUpdate`) raggiunge `0`.
- **Nessun Mutex nel percorso critico**: i dati sono partizionati per range disgiunti di array ECS (es. Worker 0 processa entità `[0..999]`, Worker 1 `[1000..1999]`), eliminando la contesa sui lock.

---

## 5. Checklist Architetturale Finale (Budget 16.67 ms @ 60 FPS)

| Sottosistema | Budget Indicativo | Tecnica Chiave |
|---|---|---|
| Input & Gameplay Logic | 2.0 ms | ECS Sparse-Set / Archetype + Arena Allocator |
| Physics & Collisions | 3.0 ms | Fixed Timestep + Dynamic BVH + Sleeping |
| AI & Pathfinding | 1.5 ms | NavMesh + Time-Sliced A\* + ORCA su Job System |
| Animation & Skinning | 2.0 ms | SIMD Nlerp + Parallel Job System |
| Render Prep & Command Gen | 3.0 ms | Frustum Culling su BVH + Parallel Command Buffers |
| GPU Execution (Pipelined 1 frame) | < 14.0 ms | Reverse-Z, Clustered PBR, CSM, Render Graph |
