# Mock Exam — Game Engine Architecture, Matematica 3D & Graphics Programming

> **Formato**: 18 Domande di System Design e Architettura Avanzata (livello Senior Engine / Graphics Programmer)  
> **Soglia consigliata**: Almeno 14/18 risposte strutturate correttamente prima di passare alla fase di produzione.

---

### Domanda 1 — Normal Matrix & Non-Uniform Scaling
Una mesh subisce una trasformazione Model $M = T \cdot R \cdot S$ con scala non uniforme $S = \text{diag}(4, 1, 1)$. Lo shader calcola `worldNormal = normalize(mat3(M) * inNormal)`. Quale artefatto visivo compare nell'illuminazione e quale matrice va usata invece?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Artefatto**: Le normali vengono allungate lungo l'asse $X$ di un fattore 4 invece di essere compresse, perdendo l'ortogonalità rispetto ai piani dei triangoli. Di conseguenza l'illuminazione diffusa ($\mathbf{N}\cdot\mathbf{L}$) e gli highlight speculari PBR risultano distorti o spostati.
- **Dimostrazione**: Se un vettore tangente $\mathbf{t}$ soddisfa $\mathbf{n}^T \mathbf{t} = 0$, dopo la trasformazione $\mathbf{t}' = M_{3\times 3}\mathbf{t}$ vogliamo $(\mathbf{n}')^T \mathbf{t}' = 0$. Posto $\mathbf{n}' = G\mathbf{n}$, serve $\mathbf{n}^T G^T M_{3\times 3} \mathbf{t} = 0 \implies G^T M_{3\times 3} = I \implies G = (M_{3\times 3}^{-1})^T$.
- **Soluzione**: Calcolare la **Normal Matrix** $(M_{3\times 3}^{-1})^T$ (o la matrice dei cofattori per evitare divisioni per il determinante) su CPU una volta per oggetto e passarla come uniform/instance buffer.

</details>

---

### Domanda 2 — Z-Fighting su Mondi Aperti e Reverse-Z
In un simulatore di volo open-world (`near = 0.1 m`, `far = 50000 m`), due decal su una pista a 3 km di distanza sfarfallano violentemente (*Z-fighting*) anche con un depth buffer a 24 bit (`D24_UNORM`). Spiega la causa matematica e progetta la soluzione definitiva.

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa**: Dopo la divisione prospettica, $z_{\text{ndc}}$ varia in modo iperbolico ($\propto 1/z_{\text{view}}$). Con il mapping standard $n \to 0, f \to 1$ su un depth buffer a virgola fissa (`D24_UNORM`), oltre il 99% dei valori disponibili si concentra nei primi metri davanti al near plane, lasciando pochissimi bit di precisione oltre 1 km.
- **Soluzione**: Adottare **Reverse-Z** con depth buffer in virgola mobile a 32 bit (`D32_SFLOAT`), mappando `near -> 1.0` e `far -> 0.0` (e cambiando il depth compare op da `LESS` a `GREATER` e il clear value a `0.0`). L'esponente IEEE-754 concentra la massima densità di numeri rappresentabili vicino allo `0.0`, compensando quasi perfettamente la curvatura $1/z$ e fornendo precisione uniforme su decine di chilometri.

</details>

---

### Domanda 3 — Quaternioni, Double Cover e Pirouette Bug
Durante un'animazione di transizione della telecamera tramite `slerp(q0, q1, t)`, occasionalmente la telecamera ruota di quasi $360^\circ$ nel verso opposto invece di coprire un piccolo angolo di $10^\circ$. Perché succede e come si risolve in 3 righe di codice?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa**: I quaternioni unitari formano una **doppia copertura** (*double cover*) di $SO(3)$: $\mathbf{q}$ e $-\mathbf{q}$ rappresentano la stessa rotazione 3D, ma si trovano agli antipodi sulla ipersfera $S^3$. Se `dot(q0, q1) < 0`, lo Slerp percorre l'arco lungo ($\Omega > \pi/2$, che corrisponde a una rotazione $> 180^\circ$ in 3D).
- **Soluzione**: Verificare `if (dot(q0, q1) < 0.0f) { q1 = -q1; cosTheta = -cosTheta; }` prima di calcolare `acos(cosTheta)`. Inoltre aggiungere un fallback a **Nlerp** quando `cosTheta > 0.9995f` per evitare `0/0` in $\sin(\Omega)$.

</details>

---

### Domanda 4 — Fixed Timestep e Spiral of Death
Un motore fisico usa un Fixed Timestep da `1/120 s` (8.33 ms) con Accumulator. Su una macchina di fascia bassa, un picco di collisioni porta `stepPhysics()` a impiegare 10 ms. Cosa accade al gioco nei secondi successivi e come si mitiga architetturalmente?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Fenomeno (*Spiral of Death*)**: Poiché ogni step fisico impiega 10 ms per consumare solo 8.33 ms di `accumulator`, il frame successivo avrà un `frameTime` ancora più grande, causando 2 step (20 ms), poi 3 step (30 ms), crescendo esponenzialmente fino al freeze totale dell'applicazione.
- **Mitigazione**:
  1. Applicare un **clamp** al `frameTime` in ingresso (es. `min(frameTime, 0.25)`) oppure imporre un **massimo di substep per frame** (es. `maxSubsteps = 4`) scartando o congelando l'eccesso di accumulatore (il gioco degrada con grazia in *slow-motion*).
  2. Ridurre il tick rate fisico a 60 Hz dove possibile e abilitare *sleeping* + parallelizzazione su Job System.

</details>

---

### Domanda 5 — Data-Oriented Design: False Sharing nel Multi-Threading
Hai parallelizzato un sistema ECS su 8 worker thread. Ogni thread aggiorna il proprio contatore `uint64_t processedCount[8]` in un array condiviso. Nonostante zero mutex, il codice parallelo è più lento della versione single-thread! Identifica la causa hardware e la correzione.

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa (*False Sharing*)**: 8 `uint64_t` occupano esattamente 64 byte, ovvero una **singola Cache Line**! Quando il Core 0 scrive su `processedCount[0]`, il protocollo di coerenza cache (MESI/MOESI) invalida l'intera cache line nelle cache L1 dei Core 1–7, innescando un continuo *cache line ping-pong* attraverso il bus di interconnessione.
- **Soluzione**: Accumulare in una variabile locale su registro/stack durante il loop e scrivere una sola volta alla fine, oppure allineare ogni contatore a 64 byte con `struct alignas(64) PaddedCounter { uint64_t value; };`.

</details>

---

### Domanda 6 — Archetype ECS vs Sparse-Set ECS in un Action RPG
Stai progettando un Action RPG con 50.000 entità in cui status effect temporanei (`Burning`, `Frozen`, `Poisoned`, `Stunned`, `Invulnerable`, ecc. — oltre 40 tag diversi) vengono aggiunti e rimossi decine di volte al secondo. Sceglieresti un Archetype ECS o uno Sparse-Set ECS? Giustifica i trade-off.

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Scelta consigliata**: **Sparse-Set ECS** (oppure Archetype ECS con bitmask/componenti disabilitabili invece di tag strutturali).
- **Motivazione**: Con 40 tag booleani dinamici, un Archetype ECS puro soffrirebbe di **esplosione combinatoria degli Archetype** (frammentazione in migliaia di chunk semi-vuoti, perdendo la località di cache) e di **structural changes costosi** (copia di tutti i componenti dell'entità ogni volta che entra/esce da `Burning`). Uno Sparse-Set ECS aggiunge/rimuove qualsiasi tag in $O(1)$ toccando solo il singolo pool di quel tag, senza spostare mai gli altri componenti.

</details>

---

### Domanda 7 — Strategia Custom Memory Allocators per un Frame
Disegna la strategia di allocazione memoria per tre tipi di dati in un motore AAA: (A) risultati temporanei di raycast/culling validi solo nel frame corrente, (B) 100.000 proiettili creati/distrutti in ordine casuale, (C) asset del livello corrente rilasciati al cambio mappa.

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **(A) Frame temporanei -> Linear / Arena Allocator (Double-Buffered Frame Arena)**: Allocazione in 2 istruzioni (bump pointer), zero `free()` individuali, `reset()` istantaneo a fine frame. Double-buffered se il Render Thread legge i dati del frame N-1 mentre il Main Thread genera il frame N.
- **(B) Proiettili -> Pool Allocator (Fixed-Size Intrusive Free-List)**: Blocchi di dimensione fissa, `alloc`/`free` in $O(1)$, zero frammentazione esterna indipendentemente dall'ordine di distruzione.
- **(C) Asset di livello -> Stack Allocator (o Arena per-livello)**: Si salva un `Marker` dopo aver caricato gli asset persistenti (UI, audio core) e si richiama `freeToMarker()` al cambio livello, liberando tutta la memoria del livello senza leak né frammentazione.

</details>

---

### Domanda 8 — GPU Architecture: Branch Divergence e Quad Overdraw
Un Fragment Shader esegue un `if (materialType == 0) { ... } else { ... }` e renderizza una mesh ad altissima densità di poligoni (triangoli grandi ~1x1 pixel a 200 metri di distanza). Spiega i due colli di bottiglia hardware che si verificano sulla GPU.

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

1. **Warp/Wavefront Branch Divergence**: Se pixel adiacenti nello stesso Warp (32 thread) hanno `materialType` diverso, la GPU serializza entrambi i rami mascherando i lane inattivi, dimezzando il throughput ALU. Soluzione: ordinare i draw call per materiale/PSO o usare *Visibility Buffer / Material Classification*.
2. **Quad Overdraw (2x2 Helper Lanes)**: Il rasterizer genera sempre frammenti in blocchi $2\times 2$ per calcolare `dFdx/dFdy` (selezione mipmap). Su triangoli sub-pixel, 3 pixel su 4 del quad sono *helper lanes* che eseguono l'intero Fragment Shader ma vengono scartati all'output — uno spreco fino al **75%** della potenza shader! Soluzione: **LOD (Level of Detail)** aggressivi o sistemi a micro-poligoni con software rasterization (es. Nanite).

</details>

---

### Domanda 9 — Early-Z Disabilitato da `discard`
Un artista crea un fogliame alpha-tested usando `if (alpha < 0.5) discard;` nello stesso shader PBR pesante usato per le rocce opache. Il frame time GPU raddoppia anche quando le rocce sono coperte da un muro. Perché?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa**: Quando un Fragment Shader contiene `discard` (o scrive `gl_FragDepth`), la GPU non può sapere *prima* di eseguire lo shader se il frammento sopravviverà e scriverà nello Z-Buffer. Pertanto l'hardware **disabilita l'ottimizzazione Early-Z**, costringendo la GPU a eseguire il pesante calcolo PBR anche per frammenti completamente occlusi dietro altri oggetti.
- **Soluzione**: Separare le PSO: materiale opaco senza `discard` (con **Depth Pre-Pass** front-to-back per massimizzare Early-Z), e pass separato per gli oggetti alpha-tested.

</details>

---

### Domanda 10 — Vulkan/DX12: Shader Compilation Stutter e Render Graph
Perché un gioco portato ingenuamente da OpenGL a Vulkan/DX12 può comunque soffrire di micro-freeze ("Shader Compilation Stutter") la prima volta che un effetto appare su schermo, e come si risolve?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa**: In Vulkan/DX12, la creazione di un `Pipeline State Object` (PSO) — che compila SPIR-V/DXIL nel codice macchina specifico della GPU — è un'operazione pesante (decine di millisecondi). Se il motore crea i PSO *on-demand* durante il gameplay al primo incontro di una combinazione materiale+luce, il Render Thread si blocca.
- **Soluzione**:
  1. **PSO Pre-warming** su thread background nella schermata di caricamento tramite una lista di PSO raccolti offline (*PSO Cache*).
  2. Salvataggio su disco della **Pipeline Cache** binaria (`VkPipelineCache`) per gli avvii successivi.
  3. Riduzione delle permutazioni di shader (es. *Uber-shader* controllati da bindless resources / GPU-driven rendering).

</details>

---

### Domanda 11 — PBR: Conservazione dell'Energia e Spazio Colore Lineare
In un motore PBR Metallic-Roughness, quali due errori critici si verificano se: (1) una texture Albedo in sRGB viene campionata come lineare senza conversione, e (2) si dimentica di moltiplicare $k_d$ per $(1 - \text{metallic})$?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

1. **Albedo sRGB campionata come lineare**: I colori vengono elevati di fatto a una doppia gamma (risultando slavati, troppo chiari e con ombre innaturali) perché le operazioni fisiche di somma/moltiplicazione della luce sono valide **solo in spazio lineare**. Le texture colore (Albedo, Emissive) devono usare formati `SRGB` (conversione hardware gratuita in lettura), mentre Normal, Roughness e Metallic devono restare **Linear**.
2. **Dimenticare `(1 - metallic)` su `kD`**: I metalli puri nella realtà assorbono completamente la luce rifratta e non hanno riflessione diffusa. Senza `(1 - metallic)`, i metalli appaiono "plastificati" e **violano la conservazione dell'energia** emettendo più luce di quella ricevuta.

</details>

---

### Domanda 12 — Shadow Mapping: Shadow Acne vs Peter-Panning e Texel Snapping
Stai implementando Cascaded Shadow Maps (CSM) per una luce direzionale solare. Come bilanci *Shadow Acne* e *Peter-Panning*, e perché le ombre "friggono" (*shimmering*) quando il giocatore ruota o muove la telecamera?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Acne vs Peter-Panning**:
  - Lo *Shadow Acne* (auto-ombreggiamento) si risolve combinando uno **Slope-Scaled Depth Bias** (proporzionale a $\tan(\arccos(\mathbf{N}\cdot\mathbf{L}))$) e un **Normal Offset Bias** (spostando il punto di campionamento lungo la normale geometrica).
  - Per evitare il *Peter-Panning* (ombre staccate) si mantiene il bias minimo possibile e si può abilitare il **Front-Face Culling** durante lo Shadow Pass per geometrie chiuse e spesse.
- **Shadow Shimmering**: Mentre la telecamera si muove, il frustum della cascata trasla di frazioni di texel della shadow map, facendo "saltare" i bordi delle ombre tra un texel e l'altro. **Soluzione**: **Texel Snapping** — arrotondare la traslazione della matrice ortografica della luce in *light space* a multipli esatti della dimensione di un singolo texel (`texelSize = frustumWidth / shadowMapResolution`).

</details>

---

### Domanda 13 — Forward vs Deferred vs Clustered Forward+
Un progetto richiede: 500 luci dinamiche puntiformi in una città cyberpunk, supporto **MSAA 4x** per VR a 90 FPS e molti materiali traslucidi/vetri. Quale architettura di rendering scegli e perché?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Scelta**: **Clustered Forward+**.
- **Analisi**:
  - *Forward classico* collassa con 500 luci ($O(\text{Oggetti} \times 500)$).
  - *Deferred Rendering* gestisce bene 500 luci ma **non supporta MSAA hardware** in modo efficiente (critico in VR per evitare aliasing temporale) e non gestisce le trasparenze nel G-Buffer.
  - *Clustered Forward+* suddivide il frustum 3D in cluster $(X, Y, Z)$ tramite un Compute Shader che assegna a ogni cluster solo le luci che lo intersecano; il pass Forward esegue poi lo shading solo sulle poche luci del cluster del frammento, mantenendo **MSAA 4x nativo** e supporto diretto alle trasparenze.

</details>

---

### Domanda 14 — SAT 3D: Numero di Assi e Caso Degenerato
Nel test di collisione OBB vs OBB in 3D con il Separating Axis Theorem, quanti assi occorre testare al massimo e quale bug numerico si verifica quando due cubi sono perfettamente allineati agli assi mondiali?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Assi**: Al massimo **15 assi** (3 normali facce di A + 3 normali facce di B + 9 prodotti vettoriali $\mathbf{A}_i \times \mathbf{B}_j$).
- **Caso degenerato**: Quando due OBB sono allineati (spigoli paralleli), il prodotto vettoriale $\mathbf{A}_i \times \mathbf{B}_j = \mathbf{0}$ (vettore nullo). Se si normalizza questo asse si ottiene `NaN`, oppure un confronto `0 <= 0` genera falsi contatti o corrompe il Minimum Translation Vector.
- **Fix**: Aggiungere un piccolo $\epsilon$ (es. `1e-5f`) agli elementi della matrice delle rotazioni assolute $|R_{ij}|$ o scartare esplicitamente ogni asse edge-edge con $\|\mathbf{L}\|^2 < 10^{-6}$.

</details>

---

### Domanda 15 — BVH con SAH vs Octree per Raycasting in Scena Dinamica
Devi implementare un sistema di Line-of-Sight (2.000 raycast per frame) in una scena 3D con edifici statici e 1.000 veicoli in movimento. Perché una **BVH (con SAH)** supera un **Octree**?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Adattamento alla distribuzione**: L'Octree divide rigidamente lo spazio vuoto; in scene non uniformi crea alberi profondi e sbilanciati, e oggetti che attraversano il piano centrale restano bloccati nella radice.
- **Ottimalità per i raggi**: La BVH costruita con **Surface Area Heuristic (SAH)** minimizza matematicamente la probabilità di attraversamento di nodi vuoti. Inoltre può essere serializzata in un array piatto cache-friendly (nodi da 32/64 byte) e aggiornata per gli oggetti dinamici tramite **refit** rapido + rotazioni locali senza ricostruire l'intero albero.
- **Architettura consigliata**: Due BVH (Top-Level/Bottom-Level, o Static BVH + Dynamic BVH) per evitare di ricostruire la geometria statica ogni frame.

</details>

---

### Domanda 16 — A\* Performance: Reset $O(1)$ e Euristica Non Ammissibile
In uno strategico RTS, 300 unità richiedono un pathfinding A\* su una mappa $512 \times 512$ (262.144 celle). Il profiler mostra che il 40% del tempo A\* è speso a fare `std::fill` dell'array `closedSet` prima di ogni ricerca. Come si elimina quel 40% e cosa succede se si usa $f(n) = g(n) + 1.5 \cdot h(n)$?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Eliminazione del reset ($O(1)$)**: Sostituire i booleani `inOpen`/`inClosed` con un intero `uint32_t searchId` memorizzato in ogni nodo e un contatore globale `currentSearchId`. All'inizio di ogni ricerca A\* si incrementa semplicemente `++currentSearchId` (in $O(1)$, zero `memset`!). Un nodo è chiuso solo se `node.closedId == currentSearchId`.
- **Weighted A\* ($w = 1.5$)**: L'euristica $1.5 \cdot h(n)$ **non è più ammissibile** (può sovrastimare il costo reale), quindi il percorso trovato non è garantito minimo (al massimo $1.5\times$ più lungo dell'ottimo), ma la ricerca diventa molto più *greedy* verso il goal, riducendo drasticamente i nodi espansi — un trade-off standard nei giochi RTS.

</details>

---

### Domanda 17 — NavMesh e Funnel Algorithm
Un agente esegue A\* sui poligoni convessi di una NavMesh, collegando i centroidi dei poligoni trovati. Il movimento risultante è a zig-zag innaturale anche in una stanza rettangolare vuota. Quale algoritmo risolve il problema e qual è la sua complessità?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa**: I poligoni convessi della NavMesh (es. triangoli allungati) hanno centroidi che non giacciono sulla linea retta tra `start` e `goal`.
- **Soluzione**: **Simple Stupid Funnel Algorithm (String Pulling)**. Dato il *corridor* di poligoni e la sequenza dei relativi portali (spigoli condivisi $[L_i, R_i]$), l'algoritmo restringe progressivamente un cono (*funnel*) dall'`apex` corrente fino a identificare gli spigoli che forzano una curva.
- **Complessità**: Lineare **$O(P)$** nel numero di portali del corridor, producendo il percorso euclideo più breve possibile.

</details>

---

### Domanda 18 — Architettura Job System & Prevenzione Deadlock
In un Job System basato su Work-Stealing con 8 worker thread (uno per core), un job di fisica lancia 4 sub-job e chiama `mutex.lock()` / `condVar.wait()` in attesa che completino. Perché questo può causare un **deadlock totale** del motore e qual è il pattern corretto?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa del Deadlock**: Se tutti gli 8 worker thread sono occupati da job genitori che si bloccano su `condVar.wait()` in attesa dei propri sub-job (che giacciono ancora nelle code in attesa di un worker libero), nessun thread rimane disponibile per eseguire i sub-job: **Thread Pool Starvation Deadlock**.
- **Pattern Corretto**:
  1. **Cooperative Helping (Work-Stealing during Wait)**: `waitForCounter(counter)` non mette il thread in sleep, ma continua a pescare ed eseguire altri job dalla coda finché `counter == 0`.
  2. **Continuation / DAG Scheduling**: Invece di bloccare il job genitore, si registra un job di continuazione che viene accodato automaticamente quando il contatore atomico dei figli raggiunge 0 (o si usano **Fibers** con stack switching).

</details>
