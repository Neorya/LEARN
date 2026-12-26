# Multiplayer Game Networking & Cloud Game Backend

> **Livello**: Manuale Universitario Avanzato / Senior Network & Cloud Game Backend Engineer  
> **Stack di riferimento**: C++20 / Go, UDP/ENet/QUIC, Kubernetes + **Agones**, **Open Match**, **Redis**, Protobuf / Custom Bit-Packing  
> **Obiettivo**: Progettare netcode real-time a bassa latenza (60–128 Hz tick rate) e infrastrutture Cloud multi-region resilienti per milioni di giocatori concorrenti.

---

## Obiettivi Formativi

Al termine di questo percorso completamente autonomo saprai:

1. **Scegliere e Progettare l'Architettura di Rete**: confrontare **Authoritative Dedicated Server**, **Client-Hosted (Listen Server + Host Migration)** e **Peer-to-Peer (Lockstep vs Rollback / GGPO)** analizzando latenza, banda, costi operativi e superficie anti-cheat.
2. **Dominare i Protocolli di Trasporto per il Gaming**: spiegare il **TCP Head-of-Line (HoL) Blocking**, il comportamento di Nagle/Delayed ACK, e costruire layer **Reliable UDP** (ack bitfield, canali affidabili/non affidabili, frammentazione, congestion control), confrontando **ENet**, **GameNetworkingSockets** e **QUIC / WebTransport**.
3. **Ottimizzare Banda e Serializzazione**: implementare **Bit-Packing**, **Quantizzazione** (posizioni, rotazioni *Smallest-Three* per quaternioni), **Delta Compression** (snapshot diffing basato su baseline confermate) e **Interest Management / Area of Interest (AoI)** con prioritizzazione per rilevanza.
4. **Ingegnerizzare il Real-Time Netcode**: implementare **Client-Side Prediction**, **Server Reconciliation** (input buffer + replay), **Entity Interpolation** (interpolation delay buffer) e **Lag Compensation / Hitbox Rewind** con mitigazione del *Peeker's Advantage*.
5. **Architettare il Cloud Game Backend su Scala Globale**: orchestrare Dedicated Game Servers stateful su Kubernetes con **Agones** (GameServer, Fleet, FleetAutoscaler, GameServerAllocation), progettare matchmaking personalizzati con **Open Match** (Frontend, Backend, Match Function, Evaluator), gestire **Leaderboards e Sessioni su Redis**, progettare **Multi-Region Scaling** (GeoDNS/Anycast, QoS Ping Probes, *Multi-Cluster Agones*) e difendere il gioco con architetture **Anti-Cheat** (server-side validation, heuristics, kernel-level trade-offs).

---

## Prerequisiti Consigliati

- Conoscenza solida di networking (IP, UDP, TCP, NAT traversal, RTT, jitter, packet loss).
- Esperienza base con **C++** o **Go/Python** e fondamenti di **Kubernetes** (Pod, Deployment, CRD) e **Redis**.

---

## Mappa del Corso

```mermaid
flowchart LR
    M1["01. Architetture & Trasporto\nAuthoritative, P2P, TCP HoL vs RUDP/QUIC"] --> M2["02. Serializzazione & Banda\nBit-Packing, Quantization, Delta, AoI"]
    M2 --> M3["03. Real-Time Netcode\nPrediction, Reconciliation, Interpolation, Lag Comp"]
    M3 --> M4["04. Cloud Backend\nAgones (K8s), Open Match"]
    M4 --> M5["05. Scala Globale & Sicurezza\nRedis, Multi-Region, Anti-Cheat"]
    M3 --> L1["Lab 01: UDP Bit-Packing\n& Prediction/Reconciliation"]
    M4 --> L2["Lab 02: Agones, Open Match\n& Redis Leaderboard"]
    M5 --> EX["Mock Exam\n18 Domande System Design"]
```

---

## Indice dei Contenuti

### Moduli Teorici (`docs/`)

| # | Modulo | Contenuti Principali | File |
|---|---|---|---|
| 1 | **Architetture Multiplayer & Protocolli di Trasporto** | Authoritative vs Listen Server vs P2P (Lockstep/Rollback), TCP HoL Blocking, Reliable UDP (ACK Bitfield), ENet, QUIC | [01_ARCHITETTURE_MULTIPLAYER_E_PROTOCOLLI_TRASPORTO.md](docs/01_ARCHITETTURE_MULTIPLAYER_E_PROTOCOLLI_TRASPORTO.md) |
| 2 | **Serializzazione, Bit-Packing & Delta Compression** | Bitstream, Quantizzazione Float & Quaternioni (*Smallest-Three*), Snapshot Delta Compression, Interest Management (AoI) | [02_SERIALIZZAZIONE_BITPACKING_DELTA_COMPRESSION.md](docs/02_SERIALIZZAZIONE_BITPACKING_DELTA_COMPRESSION.md) |
| 3 | **Real-Time Netcode Avanzato** | Client-Side Prediction, Server Reconciliation, Entity Interpolation, Extrapolation, Lag Compensation / Hitbox Rewind | [03_REALTIME_NETCODE_PREDICTION_RECONCILIATION_LAGCOMP.md](docs/03_REALTIME_NETCODE_PREDICTION_RECONCILIATION_LAGCOMP.md) |
| 4 | **Cloud Game Backend: Agones & Open Match** | Perché Deployment K8s non basta, Agones CRD & Lifecycle (Ready/Allocated/Shutdown), Sidecar SDK, Open Match Pipeline | [04_CLOUD_GAME_BACKEND_AGONES_OPEN_MATCH.md](docs/04_CLOUD_GAME_BACKEND_AGONES_OPEN_MATCH.md) |
| 5 | **Scaling Multi-Region, Redis & Architettura Anti-Cheat** | Redis Sorted Sets / Streams / Session Locking, Multi-Region QoS Routing, Anti-Cheat Server-Side vs Client-Side/Kernel | [05_SCALING_MULTIREGION_REDIS_ANTICHEAT.md](docs/05_SCALING_MULTIREGION_REDIS_ANTICHEAT.md) |

### Laboratori Pratici (`labs/`)

| # | Laboratorio | Tecnologie | File |
|---|---|---|---|
| 1 | **Simulatore Netcode UDP in C++20: Bit-Packing, Packet Loss, Client-Side Prediction & Server Reconciliation** | C++20, BitWriter/BitReader, Fake Network Channel (Latency/Jitter/Loss) | [lab01_udp_bitpacking_prediction_reconciliation/README.md](labs/lab01_udp_bitpacking_prediction_reconciliation/README.md) |
| 2 | **Cloud Game Backend Stack: Agones Fleet + Open Match Manifests & Redis Leaderboard Engine** | Kubernetes YAML (Agones/Open Match), Docker/Redis CLI, Python | [lab02_agones_open_match_redis_leaderboard/README.md](labs/lab02_agones_open_match_redis_leaderboard/README.md) |

### Preparazione Esame & Compendio PDF

- **Mock Exam (18 Domande di System Design & Architettura Avanzata con Soluzioni)**: [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Guida di Studio Compilata in PDF**: [MULTIPLAYER_GAME_NETWORKING_Study_Guide.pdf](MULTIPLAYER_GAME_NETWORKING_Study_Guide.pdf)
- **Sorgente LaTeX**: [src_pdf/study_guide.tex](src_pdf/study_guide.tex)

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Modulo 01 — Architetture Multiplayer & Protocolli di Trasporto (TCP HoL vs Reliable UDP / ENet / QUIC) | [MD](./docs/01_ARCHITETTURE_MULTIPLAYER_E_PROTOCOLLI_TRASPORTO.md) | [Dispensa PDF](./lezioni/01_ARCHITETTURE_MULTIPLAYER_E_PROTOCOLLI_TRASPORTO/dispensa_01_ARCHITETTURE_MULTIPLAYER_E_PROTOCOLLI_TRASPORTO.pdf) | [Slide PDF](./lezioni/01_ARCHITETTURE_MULTIPLAYER_E_PROTOCOLLI_TRASPORTO/slide_01_ARCHITETTURE_MULTIPLAYER_E_PROTOCOLLI_TRASPORTO.pdf) |
| **02** | Modulo 02 — Serializzazione: Bit-Packing, Quantizzazione, Delta Compression & Interest Management | [MD](./docs/02_SERIALIZZAZIONE_BITPACKING_DELTA_COMPRESSION.md) | [Dispensa PDF](./lezioni/02_SERIALIZZAZIONE_BITPACKING_DELTA_COMPRESSION/dispensa_02_SERIALIZZAZIONE_BITPACKING_DELTA_COMPRESSION.pdf) | [Slide PDF](./lezioni/02_SERIALIZZAZIONE_BITPACKING_DELTA_COMPRESSION/slide_02_SERIALIZZAZIONE_BITPACKING_DELTA_COMPRESSION.pdf) |
| **03** | Modulo 03 — Real-Time Netcode: Client-Side Prediction, Server Reconciliation, Entity Interpolation & Lag Compensation | [MD](./docs/03_REALTIME_NETCODE_PREDICTION_RECONCILIATION_LAGCOMP.md) | [Dispensa PDF](./lezioni/03_REALTIME_NETCODE_PREDICTION_RECONCILIATION_LAGCOMP/dispensa_03_REALTIME_NETCODE_PREDICTION_RECONCILIATION_LAGCOMP.pdf) | [Slide PDF](./lezioni/03_REALTIME_NETCODE_PREDICTION_RECONCILIATION_LAGCOMP/slide_03_REALTIME_NETCODE_PREDICTION_RECONCILIATION_LAGCOMP.pdf) |
| **04** | Modulo 04 — Cloud Game Backend: Dedicated Game Servers con Agones & Matchmaking con Open Match | [MD](./docs/04_CLOUD_GAME_BACKEND_AGONES_OPEN_MATCH.md) | [Dispensa PDF](./lezioni/04_CLOUD_GAME_BACKEND_AGONES_OPEN_MATCH/dispensa_04_CLOUD_GAME_BACKEND_AGONES_OPEN_MATCH.pdf) | [Slide PDF](./lezioni/04_CLOUD_GAME_BACKEND_AGONES_OPEN_MATCH/slide_04_CLOUD_GAME_BACKEND_AGONES_OPEN_MATCH.pdf) |
| **05** | Modulo 05 — Scaling Multi-Region, Redis (Leaderboards & Sessioni) & Architettura Anti-Cheat | [MD](./docs/05_SCALING_MULTIREGION_REDIS_ANTICHEAT.md) | [Dispensa PDF](./lezioni/05_SCALING_MULTIREGION_REDIS_ANTICHEAT/dispensa_05_SCALING_MULTIREGION_REDIS_ANTICHEAT.pdf) | [Slide PDF](./lezioni/05_SCALING_MULTIREGION_REDIS_ANTICHEAT/slide_05_SCALING_MULTIREGION_REDIS_ANTICHEAT.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
