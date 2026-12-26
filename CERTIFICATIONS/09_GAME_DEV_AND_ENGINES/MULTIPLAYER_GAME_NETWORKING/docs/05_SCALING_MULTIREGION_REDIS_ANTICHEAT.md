# Modulo 05 — Scaling Multi-Region, Redis (Leaderboards & Sessioni) & Architettura Anti-Cheat

Portare un gioco multiplayer al lancio globale (*Launch Day Thundering Herd*: 500.000 login simultanei al minuto 0) richiede pattern cloud resilienti per stato persistente, instradamento geografico a bassa latenza e difesa multi-strato contro i cheater.

---

## 1. Redis nel Game Backend: Leaderboards, Sessioni & Presence

Redis (in configurazione **Redis Cluster** con replicazione e persistence AOF/RDB) è il cuore in-memory dei servizi di metagame grazie a latenze sub-millisecondo.

### 1.1 Leaderboards Globali con Sorted Sets (`ZSET`)

Un `ZSET` combina una hash table e una **Skip List**, garantendo operazioni $O(\log N)$ anche su **10 milioni di giocatori**:
- Aggiorna punteggio: `ZADD lb:season5 2450 "player:8821"` — $O(\log N)$.
- Incrementa punteggio atomicamente: `ZINCRBY lb:season5 25 "player:8821"` — $O(\log N)$.
- Top 10 globale: `ZREVRANGE lb:season5 0 9 WITHSCORES` — $O(\log N + 10)$.
- Posizione esatta (rank) del giocatore: `ZREVRANK lb:season5 "player:8821"` — $O(\log N)$.
- **Tie-Breaking deterministico** (a parità di punti vince chi li ha raggiunti prima): codifica lo score come `score = punti + (1.0 - timestamp / 1e13)` (sfruttando i 53 bit di precisione della mantissa `double` IEEE-754).

### 1.2 Gestione Sessioni, Presence e Distributed Locking
- **Sessione + TTL**: `SET session:<playerId> <jwt_metadata> EX 1800` rinnovata tramite heartbeat periodico; se il client crasha, la sessione scade automaticamente senza record orfani.
- **Prevenzione Double-Login / Item Duplication**: usare **Lua Script atomici** su Redis (o transazioni `SET key val NX PX 5000`) per garantire che un giocatore non possa spendere la stessa valuta o aprire lo stesso inventario su due server contemporaneamente.
- **Pub/Sub & Redis Streams**: notifiche real-time di inviti party, stato amici (*Online / In Match*) e code eventi asincrone verso il database SQL persistente (PostgreSQL/Spanner) per non bloccare il Game Server su scritture disco.

---

## 2. Scaling Globale Multi-Region

Un giocatore a Tokyo non può giocare su un server a Francoforte (RTT ~240 ms). L'architettura globale separa il **Control Plane** dal **Data Plane**:

```mermaid
flowchart TB
    Client["Game Client\n(Misura QoS Ping Probes)"] --> Edge["Global Load Balancer / Anycast\n(Auth, Matchmaking, Inventory)"]
    Client -.->|"UDP Ping (10ms)"| EU["Cluster Agones EU-West\n(Francoforte)"]
    Client -.->|"UDP Ping (110ms)"| US["Cluster Agones US-East\n(Virginia)"]
    Client -.->|"UDP Ping (230ms)"| AP["Cluster Agones AP-East\n(Tokyo)"]
    Edge --> Alloc["Agones Multi-Cluster\nAllocator Service (mTLS)"]
    Alloc --> EU
    Alloc --> US
    Alloc --> AP
```

### Pattern Chiave per il Multi-Region
1. **Client-Side QoS Ping Probes**: Prima di entrare in coda su Open Match, il client invia 3–5 pacchetti UDP ping leggeri agli endpoint *Beacon* di ogni regione e allega al proprio `Ticket` la mappa delle latenze reali (`eu-west: 18ms, us-east: 95ms, ap-east: 240ms`). **Non fidarsi solo del GeoIP** (VPN e routing ISP anomali possono falsare la distanza geografica!).
2. **Agones Multi-Cluster Allocation**: Se il cluster `eu-west` raggiunge il 95% di capacità durante il prime-time europeo, il `GameServerAllocation` esegue **spillover automatico** verso il cluster secondario con latenza accettabile (es. `eu-north` o `eu-central`) tramite policy `Priorities` e connessione mTLS tra cluster.
3. **Protezione dal Thundering Herd (Login Queue)**: Al lancio o dopo un patch, usare un **Token Bucket / Waiting Room** davanti all'Auth Service + **Jitter esponenziale** nei retry del client per evitare che i client disconnessi generino un DDoS involontario al riavvio.

---

## 3. Architettura Anti-Cheat Multi-Strato

Nessuna singola misura ferma tutti i cheater. La sicurezza nei giochi competitivi segue il principio di **Defense in Depth** su 4 livelli:

### Livello 1 — Server-Side Authority (Fondamentale, non negoziabile)
- **Validazione di Movimento**: Il server controlla velocità massima, accelerazione, salto e collisioni (blocca *Speedhack*, *Teleport*, *Fly Hack*, *NoClip*).
- **Validazione Risorse & Cooldown**: Munizioni, rateo di fuoco, danno, cooldown abilità ed economia sono calcolati esclusivamente sul server (blocca *Infinite Ammo*, *God Mode*, *One-Shot Kill*).
- **Information Hiding (Fog of War / PVS)**: Il server non replica le entità che il giocatore non può vedere o sentire (mitiga fortemente *Wallhack / ESP*).

### Livello 2 — Server-Side Statistical & Behavioral Analytics (AI / Heuristics)
Alcuni cheat (es. **Aimbot** umano-simulato, **Triggerbot**, **DMA Hardware Cheat** su scheda PCIe esterna) non violano le regole fisiche del server. Si rilevano analizzando telemetria aggregata lato server (es. *Valve VACnet*):
- Percentuale di headshot anomala rispetto alla distribuzione del rank.
- Velocità angolare di snap al target (*flick*) con accelerazione costante non umana e tempo di reazione $< 80\text{ ms}$ (Triggerbot).
- *Crosshair placement* che traccia nemici dietro i muri con correlazione statisticamente impossibile.

### Livello 3 — Client-Side Anti-Cheat (User-Mode vs Kernel-Mode)

| Approccio | Esempi | Cosa rileva | Trade-off |
|---|---|---|---|
| **User-Mode (Ring 3)** | VAC, BattleEye (base) | Scansione firme memoria, rilevamento debugger, DLL injection base | Facile da aggirare con driver cheat in Ring 0 |
| **Kernel-Mode (Ring 0)** | Riot Vanguard, EAC, BattlEye Kernel | Protegge `ReadProcessMemory` / handle sul processo di gioco, rileva driver non firmati e hook di sistema | Impatto privacy/stabilità OS (rischio BSOD), non ferma cheat **DMA hardware** o **CV/AI su secondo PC** |

### Livello 4 — Ban Waves & Friction Operativa
- **Delayed Ban Waves**: Non bannare il cheater nell'istante esatto in cui il cheat viene rilevato! Se il ban è immediato, gli sviluppatori di cheat possono fare *A/B testing* rapido per capire quale funzione ha fatto scattare il rilevamento. Accumulare i rilevamenti e bannare a ondate (settimanali/mensili) distrugge il modello economico dei venditori di cheat.
- **Hardware ID (HWID) + Phone/2FA Verification + Trust Factor**: Aumenta il costo di rientro dopo un ban nei giochi Free-to-Play.
