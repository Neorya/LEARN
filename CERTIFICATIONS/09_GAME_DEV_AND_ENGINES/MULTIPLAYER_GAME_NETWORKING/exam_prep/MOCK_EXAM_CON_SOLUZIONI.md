# Mock Exam — Multiplayer Game Networking & Cloud Game Backend

> **Formato**: 18 Domande di System Design e Architettura Avanzata (livello Senior Network & Cloud Game Backend Engineer)  
> **Soglia consigliata**: Almeno 14/18 risposte strutturate correttamente.

---

### Domanda 1 — Dedicated Server vs P2P Lockstep vs Rollback (GGPO)
Devi scegliere l'architettura di rete per tre giochi diversi: (A) un Fighting Game 1v1 competitivo a 60 FPS, (B) un RTS con 4.000 unità simultanee per 4 giocatori, (C) un Battle Royale da 100 giocatori. Quale architettura scegli per ciascuno e perché?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **(A) Fighting Game 1v1 -> P2P Rollback (GGPO)**: Solo 2 peer, stato di gioco piccolissimo (pochi KB, facilissimo da salvare/ripristinare in < 1 ms) e input lag inaccettabile. Rollback garantisce risposta istantanea a 0–1 frame di delay.
- **(B) RTS 4.000 unità -> P2P Deterministic Lockstep** (o Server Relay Lockstep): Replicare lo stato di 4.000 unità a 30 Hz saturerebbe qualsiasi banda. Inviando solo i comandi di input (~pochi KB/s) ed eseguendo simulazione 100% deterministica (fixed-point math), la banda è minima.
- **(C) Battle Royale 100 giocatori -> Authoritative Dedicated Server**: Protezione anti-cheat indispensabile, Interest Management (AoI) per ridurre la banda e protezione IP contro DDoS tra giocatori.

</details>

---

### Domanda 2 — TCP Head-of-Line Blocking nel Gaming Real-Time
Un prototipo di sparatutto usa TCP con `TCP_NODELAY` abilitato (Nagle disabilitato). Su rete LAN (0% loss) è fluido, ma su Wi-Fi (2% packet loss, 60 ms RTT) il gioco si congela per ~150 ms e poi i nemici si teletrasportano. Perché `TCP_NODELAY` non risolve il problema?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- `TCP_NODELAY` elimina solo il ritardo di buffering lato mittente (algoritmo di Nagle), ma **non elimina l'affidabilità ordinata stretta di TCP**.
- Con il 2% di packet loss, quando un singolo segmento contenente lo snapshot `#100` viene perso, lo stack TCP del kernel trattiene in coda gli snapshot `#101`, `#102`, `#103` (già arrivati!) fino alla ritrasmissione di `#100` (**Head-of-Line Blocking**). Inoltre TCP dimezza la congestion window.
- **Soluzione**: Usare **UDP** (o **QUIC Unreliable Datagrams**) con invio non affidabile degli snapshot: se `#100` si perde, viene scartato e `#101` viene applicato immediatamente.

</details>

---

### Domanda 3 — Reliable UDP: ACK Bitfield e Rollover dei Sequence Number
In un protocollo RUDP custom con `uint16_t sequence`, come confermi fino a 33 pacchetti in ogni singolo header senza pacchetti di ACK dedicati, e perché il confronto ingenuo `if (incomingSeq > lastSeq)` rompe la connessione dopo ~18 minuti a 60 Hz?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **ACK Bitfield**: Ogni header porta `uint16_t ack` (ultimo sequence ricevuto) + `uint32_t ackBitfield` (ogni bit $i \in [0..31]$ indica se `ack - 1 - i` è stato ricevuto). Totale: 33 pacchetti confermati con 6 byte.
- **Wrap-around bug**: A 60 pacchetti/s, `uint16_t` (0..65535) va in overflow dopo $65536 / 60 \approx 1092\text{ s}$ (~18.2 minuti). Quando `incomingSeq` passa da `65535` a `0`, `0 > 65535` è falso e il ricevitore scarta tutti i pacchetti!
- **Fix (RFC 1982)**: `((s1 > s2) && (s1 - s2 <= 32768)) || ((s1 < s2) && (s2 - s1 > 32768))`.

</details>

---

### Domanda 4 — QUIC vs ENet per un Gioco Mobile Cross-Platform
Perché **QUIC (con estensione RFC 9221 Unreliable Datagrams)** sta sostituendo RUDP custom nei giochi mobile moderni? Cita almeno tre vantaggi strutturali.

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

1. **Connection Migration**: QUIC identifica le sessioni tramite `Connection ID` anziché la tupla `(IP, Porta)`, permettendo al giocatore di passare da Wi-Fi a 5G senza disconnessione.
2. **Crittografia TLS 1.3 nativa (con 0-RTT)**: Autenticazione e confidenzialità di livello industriale senza implementare crittografia custom su UDP (evitando errori fatali di sicurezza).
3. **Stream indipendenti senza HoL tra stream + Unreliable Datagrams** nella stessa connessione, più supporto diretto nei browser tramite **WebTransport**.

</details>

---

### Domanda 5 — Compressione Quaternioni "Smallest-Three"
Un'animazione di rete invia 60 quaternioni per secondo per 50 giocatori. Come riduci un quaternione da 128 bit (`4 float`) a **29–32 bit** mantenendo precisione $< 0.1^\circ$?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- Sfruttando il vincolo unitario $x^2 + y^2 + z^2 + w^2 = 1$ e la doppia copertura ($\mathbf{q} \equiv -\mathbf{q}$):
  1. Individua la componente con valore assoluto massimo (indice `0..3` -> **2 bit**).
  2. Se è negativa, nega tutte e 4 le componenti così quella omessa è certamente positiva.
  3. Le altre 3 componenti giacciono obbligatoriamente in $[-1/\sqrt{2}, +1/\sqrt{2}]$: quantizzale ciascuna su **9 o 10 bit** (totale 29 o 32 bit).
  4. Lato ricevitore ricostruisci la quarta componente con $c_{\max} = \sqrt{\max(0, 1 - a^2 - b^2 - c^2)}$.

</details>

---

### Domanda 6 — Delta Compression: Il Bug della Baseline Non Confermata
Un ingegnere implementa la Delta Compression calcolando sempre `Delta(Snapshot_N - Snapshot_{N-1})` su UDP unreliable. Al primo pacchetto perso, tutti i client vanno in desync permanente. Perché e come si corregge?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa**: Se `Snapshot_{N-1}` si perde su UDP, il client non possiede lo stato `N-1`, quindi non può applicare `Delta(N - (N-1))`, né tutti i delta successivi.
- **Soluzione**: Calcolare sempre il delta rispetto all'**ultimo snapshot confermato (ACKed)** da quel singolo client (`LastAckedSnapshot`), mantenendo sul server un **Ring Buffer** degli ultimi $K$ snapshot inviati per client. Se `LastAckedSnapshot` è troppo vecchio (fuori dal ring buffer), inviare un **Full Baseline Snapshot**.

</details>

---

### Domanda 7 — Interest Management & Difesa Anti-Wallhack
In uno sparatutto tattico 5v5, i cheater creano facilmente un *Wallhack / Radar Hack* leggendo la RAM del client per disegnare i box dei nemici dall'altra parte della mappa. Come si mitiga questo problema lato architettura di rete?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Server-Side Visibility / PVS (Potentially Visible Set) Interest Management**: Il server esegue un controllo di visibilità/udibilità (PVS per stanze + raycast/occlusion leggeri) e **non replica affatto** i dati di posizione/stato dei nemici che il client non potrebbe legittimamente vedere o sentire.
- Se i dati non arrivano mai sulla scheda di rete del client, nessun lettore di RAM o scheda DMA può disegnare il nemico! (Occorre un piccolo margine predittivo di pre-invio di ~100 ms vicino agli angoli per evitare il *pop-in* visivo dei nemici).

</details>

---

### Domanda 8 — Client-Side Prediction & Server Reconciliation
Spiega i 4 passi esatti che il client esegue durante la **Server Reconciliation** quando riceve uno snapshot autorevole con `lastProcessedInput = 104`, mentre il client ha già simulato fino all'input `109`. Cosa accade se la fisica del client e quella del server differiscono leggermente?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

1. Scarta dal buffer locale tutti gli input con `seq <= 104`.
2. Imposta lo stato locale al valore autorevole contenuto nello snapshot (`authState @ 104`).
3. Riesegue (**replay**) in sequenza gli input rimasti in coda (`105, 106, 107, 108, 109`) usando la funzione `simulateTick()`.
4. Applica **Visual Error Smoothing** se la differenza tra posizione vecchia e riconciliata supera una micro-soglia.
- **Se la fisica client/server diverge**: Il client genera una misprediction ad ogni singolo snapshot, provocando un continuo *rubber-banding* (scatti indietro). Per questo client e server devono condividere esattamente lo stesso codice di movimento/collisione e lo stesso `FIXED_DT`.

</details>

---

### Domanda 9 — Entity Interpolation vs Extrapolation
Perché i giocatori remoti vengono renderizzati leggermente nel passato (**Entity Interpolation**), come si sceglie `INTERP_DELAY`, e quali rischi introduce l'**Extrapolation** prolungata?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Perché nel passato**: Gli snapshot arrivano a intervalli discreti (es. 50 ms a 20 Hz) con jitter. Ritardando il rendering di `INTERP_DELAY` (tipicamente $2 \times \text{snapshotInterval}$, es. 100 ms a 20 Hz o 33 ms a 60 Hz), il client dispone quasi sempre di due snapshot $S_k$ e $S_{k+1}$ tra cui interpolare fluidamente anche se un pacchetto si perde.
- **Rischi Extrapolation**: Predire la posizione futura oltre ~150–250 ms assume velocità costante; se il giocatore sterza o si ferma, il client lo mostra attraversare muri o sparire per poi teletrasportarsi violentemente indietro all'arrivo del pacchetto successivo.

</details>

---

### Domanda 10 — Lag Compensation (Hitbox Rewind) e Max Rewind Cap
In un FPS con Lag Compensation, un giocatore con 350 ms di ping continua a uccidere avversari quando questi, sul proprio schermo, sono già al riparo dietro un muro da un terzo di secondo. Qual è la causa esatta e come si risolve?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Causa**: Con **Hitbox Rewind**, il server riavvolge le hitbox al tempo $t_{\text{server}} - \text{RTT}/2 - \text{InterpDelay}$. Senza un limite superiore, un attaccante con 350 ms di ping vede ancora la vittima allo scoperto e il server convalida il colpo retroattivamente (*Shot Behind Cover*).
- **Soluzione**: Imporre un **Max Rewind Cap** (tipicamente **150–200 ms** massimi). Oltre quella soglia, il server non riavvolge ulteriormente e il giocatore ad alto ping deve compensare manualmente mirando leggermente davanti al bersaglio (*leading the shot*).

</details>

---

### Domanda 11 — Perché Kubernetes `Deployment` fallisce con i Dedicated Game Servers
Un team DevOps propone di deployare i Dedicated Game Servers come un normale `Deployment` Kubernetes con `HorizontalPodAutoscaler` (CPU 70%) dietro un `Service` `LoadBalancer`. Elenca i 3 guasti critici che accadranno in produzione e come **Agones** li risolve.

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

1. **Scale-Down distruttivo**: L'HPA uccide pod arbitrari durante il calo di carico, disconnettendo brutalmente giocatori a metà partita. **Agones**: protegge i pod in stato `Allocated` finché il Game Server stesso non chiama `sdk.Shutdown()`.
2. **Nessun Warm Pool (Cold Start)**: Avviare un pod + caricare la mappa 3D richiede 20–40 s. **Agones**: `Fleet` + `FleetAutoscaler (Buffer)` mantengono un pool pronto in stato `Ready` allocabile in < 50 ms.
3. **Frammentazione nodi e overhead UDP**: Il `Deployment` sparge i pod su tutti i nodi impedendo al Cluster Autoscaler di spegnere VM, e `kube-proxy` UDP conntrack soffre ad alto pps. **Agones**: scheduling `Packed` + accesso diretto via `HostPort` UDP.

</details>

---

### Domanda 12 — Agones Lifecycle e Protezione da Memory Leak
Come deve interagire un Game Server C++ con l'**Agones Sidecar SDK** dall'avvio fino alla fine del match, e perché si preferisce terminare il pod dopo ogni partita (`sdk.Shutdown()`) anziché riutilizzarlo all'infinito?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Lifecycle SDK**:
  1. Avvio processo + caricamento mappa -> chiama `sdk.Ready()`.
  2. Loop periodico (ogni 2–3 s) -> chiama `sdk.Health()` per confermare assenza di deadlock/freeze.
  3. Matchmaking alloca il server (`Ready -> Allocated`) e i giocatori si connettono.
  4. A fine partita, salvati i risultati -> chiama `sdk.Shutdown()`.
- **Perché non riutilizzare all'infinito**: I container sono effimeri e ricreati in pochi secondi dal `Fleet` buffer; terminare il processo dopo ogni partita garantisce RAM pulita, zero memory leak cumulativi, zero stati residui di entità e facilita rollout senza downtime di nuove versioni.

</details>

---

### Domanda 13 — Open Match: Match Function vs Evaluator
Nel framework **Open Match**, qual è la responsabilità della **Match Function (MMF)** rispetto all'**Evaluator**, e cosa succede se si dimentica di implementare una deduplicazione corretta nell'Evaluator?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Match Function (MMF)**: Legge un `MatchProfile` e il pool di `Ticket` filtrati, eseguendo l'algoritmo di dominio (MMR, ruoli, latenza) per proporre una lista di match candidati. Più MMF possono girare in parallelo su profili sovrapposti (es. un giocatore in coda sia per "2v2" che per "3v3").
- **Evaluator**: Riceve tutte le proposte concorrenti di tutte le MMF nello stesso ciclo di fetch e risolve i **conflitti di ticket condivisi**, approvando i match con punteggio qualitativo migliore e scartando quelli in collisione.
- **Senza deduplicazione**: Lo stesso giocatore verrebbe assegnato simultaneamente a due Dedicated Game Servers diversi, lasciando uno dei due match monco (4v5) e sprecando risorse server!

</details>

---

### Domanda 14 — Redis Leaderboard: Complessità e Tie-Breaking
Stai progettando una Leaderboard globale per 8 milioni di giocatori. Perché una query SQL `ORDER BY score DESC` fallisce sotto carico, quale struttura Redis usi, e come garantisci che a parità di punteggio chi ha raggiunto lo score **prima** compaia più in alto?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **SQL vs Redis**: Un `ORDER BY` + calcolo del `RANK()` su 8 milioni di righe con migliaia di aggiornamenti/s mette in ginocchio il DB relazionale. **Redis Sorted Set (`ZSET`)** esegue `ZADD`, `ZINCRBY` e `ZREVRANK` in **$O(\log N)$** in RAM (~sub-millisecondo).
- **Tie-Breaking deterministico**: Poiché lo score `ZSET` è un `double` IEEE-754 (53 bit interi esatti), si codifica `compositeScore = integerPoints + (1.0 - timestamp / 1e13)`. Chi ottiene gli stessi punti a un `timestamp` minore avrà parte decimale più grande, posizionandosi automaticamente più in alto in `ZREVRANGE`.

</details>

---

### Domanda 15 — Prevenzione Item Duplication & Double-Login con Redis
In un gioco con economia reale, un attaccante apre due sessioni contemporanee su due server diversi e tenta di scambiare/spendere lo stesso oggetto raro nello stesso millisecondo (*Race Condition*). Quale meccanismo Redis blocca questo exploit?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Atomic Distributed Session Lock + Versioning**:
  1. Usare uno **script Lua atomico su Redis** (eseguito in single-thread senza interleaving) per acquisire un lock esclusivo sulla sessione/inventario (`SET session:<uid> <serverId> NX PX <ttl>`), rifiutando il secondo login finché il primo server non rilascia e persiste lo stato.
  2. Sul database persistente, usare **Optimistic Concurrency Control** (`UPDATE inventory SET gold = gold - 100, version = version + 1 WHERE uid = ? AND version = ? AND gold >= 100`) con `idempotency_key` sulle transazioni.

</details>

---

### Domanda 16 — Multi-Region Routing: Perché il GeoIP non basta
Un giocatore in Europa usa una VPN aziendale o un ISP con peering scadente: il GeoIP lo assegna al cluster `eu-west`, dove però sperimenta 160 ms di ping invece dei 45 ms che avrebbe su `eu-north`. Come progettano i giochi AAA la selezione della regione?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Client-Side QoS Ping Probes**: Prima del matchmaking, il client invia brevi sonde UDP ping a un elenco di endpoint *Beacon* in tutte le regioni candidate (es. 5 pacchetti per regione), calcola RTT mediano e packet loss reali, e include la mappa delle latenze nel `Ticket` Open Match.
- Il Matchmaker seleziona solo regioni sotto soglia accettabile (es. `< 80 ms`) e può delegare ad **Agones Multi-Cluster Allocation** lo spillover automatico verso la seconda regione più vicina se il cluster primario è saturo.

</details>

---

### Domanda 17 — Thundering Herd al Launch Day
Al lancio globale di un titolo attesissimo, 300.000 giocatori premono "Play" nello stesso minuto. Un bug momentaneo riavvia l'Auth Service e tutti i 300.000 client ritentano immediatamente ogni 1 secondo, tenendo il servizio permanentemente giù. Come si previene questo scenario?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

1. **Exponential Backoff with Full Jitter** lato client: il ritardo tra retry cresce esponenzialmente con una componente casuale (`sleep = random(0, min(cap, base * 2^attempt))`), spalmando il traffico invece di sincronizzarlo a ondate.
2. **Login Queue / Waiting Room** all'edge (Token Bucket): ammette solo $N$ login/secondo sostenibili dal backend, restituendo agli altri client la posizione in coda e un token temporaneo.
3. **Circuit Breaker & Graceful Degradation**: disabilitare servizi non essenziali (es. leaderboard storica, cosmetici) preservando il core loop Login -> Matchmaking -> Play.

</details>

---

### Domanda 18 — Architettura Anti-Cheat: Limiti del Kernel Anti-Cheat & Ban Waves
Un gioco FPS adotta un anti-cheat Kernel-Mode (Ring 0), ma i giocatori lamentano comunque la presenza di Aimbot. Come fanno i cheater ad aggirare un anti-cheat Ring 0, quale contromisura lato server li intercetta, e perché gli studi usano **Ban Waves** ritardate invece del ban istantaneo?

<details>
<summary><strong>Soluzione dettagliata</strong></summary>

- **Bypass del Ring 0**: Cheat basati su **schede DMA PCIe** (leggono la RAM fisica via hardware su un secondo PC senza eseguire alcun driver sul PC di gioco) oppure **AI Computer Vision** che catturano il segnale video HDMI e muovono il mouse via microcontrollore USB esterno (es. Arduino/KMBox).
- **Contromisura Server-Side**: **Behavioral / ML Telemetry Analytics** (come *VACnet*): analizza traiettorie angolari di mira, tempi di reazione sub-umani, accelerazioni sintetiche e statistiche aggregate su decine di round direttamente sul server autorevole (impossibile da nascondere al server).
- **Perché Ban Waves ritardate**: Un ban istantaneo funge da "oracolo gratuito" per gli sviluppatori di cheat, permettendo loro di testare singole feature e individuare subito la firma rilevata. Ritardare i ban in ondate periodiche massimizza l'incertezza e colpisce l'intera base utenti del cheat contemporaneamente.

</details>
