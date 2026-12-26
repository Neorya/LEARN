# Modulo 01 — Architetture Multiplayer & Protocolli di Trasporto (TCP HoL vs Reliable UDP / ENet / QUIC)

Nel networking per videogiochi in tempo reale la metrica dominante non è il throughput medio, ma la **latenza di coda (p99 RTT)** e il **jitter**. Una variazione improvvisa di 80 ms rompe l'illusione di simultaneità molto più di una latenza costante di 60 ms.

---

## 1. Topologie e Modelli di Autorità

```mermaid
flowchart TB
    subgraph AUTH["Authoritative Dedicated Server"]
        S["Dedicated Server\n(Unica fonte di verità)"]
        C1["Client A"] <-->|Input / Snapshot| S
        C2["Client B"] <-->|Input / Snapshot| S
        C3["Client C"] <-->|Input / Snapshot| S
    end
    subgraph P2P["Peer-to-Peer (Full Mesh)"]
        P1["Peer A"] <--> P2["Peer B"]
        P2 <--> P3["Peer C"]
        P3 <--> P1
    end
```

### 1.1 Authoritative Dedicated Server (Standard FPS, Battle Royale, MMO, MOBA)
Il server gira in datacenter senza grafica (*headless*), riceve solo **input** (o richieste di intent) dai client, esegue la simulazione autorevole e trasmette gli **snapshot di stato**.
- **Pro**: Massima sicurezza anti-cheat ("*Never Trust the Client*"), latenza equa, nessuna esposizione degli IP dei giocatori (protezione DDoS), nessun *Host Advantage*.
- **Contro**: Costi infrastrutturali cloud continui (CPU + egress bandwidth).

### 1.2 Client-Hosted (Listen Server)
Uno dei giocatori funge contemporaneamente da client e da server autorevole.
- **Pro**: Costo server quasi nullo (serve solo un servizio di lobby/NAT punchthrough STUN/TURN).
- **Contro**: **Host Advantage** (ping 0 ms per l'host), facilità di cheating lato host, complessità della **Host Migration** quando l'host si disconnette, e limiti di banda upload residenziale.

### 1.3 Peer-to-Peer (P2P): Lockstep vs Rollback (GGPO)
Usato dove i costi server sono proibitivi o la precisione al singolo frame è vitale:
- **Deterministic Lockstep** (RTS con migliaia di unità, es. *Age of Empires*, *StarCraft*): ogni peer invia solo gli input di comando (pochi byte) ed esegue una simulazione 100% deterministica (fixed-point math). **Limite**: tutti i peer devono attendere il peer più lento (*input delay* = RTT massimo).
- **Rollback Netcode / GGPO** (Fighting games 1v1, es. *Street Fighter 6*, *Guilty Gear*): ogni peer predice che l'input dell'avversario resti invariato e simula immediatamente senza delay. Quando l'input reale arriva in ritardo e differisce dalla predizione, il gioco **riavvolge lo stato** al frame corretto e risimula fino al presente in < 1 ms (invisibile se entro 2–4 frame).

### 1.4 Matrice Decisionale

| Modello | Costo Cloud | Sicurezza Anti-Cheat | Banda Client | Genere Tipico |
|---|---|---|---|---|
| **Dedicated Authoritative** | Alto | **Massima** | Bassa ($O(1)$ verso server) | FPS, Battle Royale, MOBA, MMO |
| **Listen Server** | Minimo | Bassa (Host può barare) | Alta per Host ($O(N)$) | Co-op 2–4 giocatori |
| **P2P Lockstep** | Minimo | Media (Desync detection) | Minima (solo input) | RTS con 5.000+ unità |
| **P2P Rollback (GGPO)** | Minimo | Media | Bassa ($1\text{v}1$) | Fighting Games 1v1 |

---

## 2. Il Problema di TCP: Head-of-Line (HoL) Blocking

Molti sviluppatori junior scelgono TCP pensando "mi serve affidabilità". Nei giochi real-time (FPS, racing, action), **TCP è quasi sempre un anti-pattern** per lo streaming di stato:

```mermaid
sequenceDiagram
    participant S as Server (60 Hz)
    participant N as Rete (2% Packet Loss)
    participant C as Client TCP Stack

    S->>N: Pkt #100 (t=0ms)
    N--xC: PERSO!
    S->>C: Pkt #101 (t=16ms) -> Buffering in Kernel!
    S->>C: Pkt #102 (t=33ms) -> Buffering in Kernel!
    S->>C: Pkt #103 (t=50ms) -> Buffering in Kernel!
    Note over C: Applicazione bloccata!<br/>I dati nuovi #101-#103 sono già in RAM<br/>ma il kernel non li consegna finché #100 non viene ritrasmesso.
    S->>C: Retransmit Pkt #100 (t=120ms)
    C->>C: Consegna in blocco #100..#103 (Freeze + Teleport!)
```

Tre difetti fatali di TCP nei giochi real-time:
1. **Head-of-Line (HoL) Blocking**: Un singolo pacchetto perso blocca la consegna di tutti gli snapshot successivi, anche se lo snapshot #100 è ormai obsoleto e sostituito dal #103!
2. **Ritrasmissione obbligatoria di dati scaduti**: Nel gaming, un vecchio aggiornamento di posizione perso **non va ritrasmesso** — basta ricevere il prossimo snapshot aggiornato.
3. **Congestion Control aggressivo + Algoritmo di Nagle**: Anche disabilitando Nagle (`TCP_NODELAY`), una singola perdita dimezza la *congestion window* (`cwnd`) introducendo spike di latenza.

---

## 3. Reliable UDP (RUDP), ENet e QUIC

La soluzione industriale è costruire sopra **UDP** un layer leggero con **canali logici multipli**:
- **Canale Unreliable Unordered**: posizioni, rotazioni, snapshot di stato (se un pacchetto si perde, si ignora).
- **Canale Unreliable Sequenced**: stato continuo dove i pacchetti più vecchi dell'ultimo ricevuto vengono scartati immediatamente.
- **Canale Reliable Ordered**: chat, eventi di inventario, cambio fase partita, RPC critici.

### 3.1 Meccanismo di ACK Bitfield (Zero Overhead per ACK)

Invece di inviare pacchetti di ACK separati, ogni pacchetto UDP trasporta un header compatto (es. 10–12 byte):

```cpp
struct PacketHeader {
    uint16_t protocolId;    // Magic number per filtrare traffico spurio
    uint16_t sequence;      // Numero di sequenza del pacchetto corrente (con wrap-around)
    uint16_t ack;           // Ultimo sequence ricevuto dal peer remoto
    uint32_t ackBitfield;   // Bitmask dei 32 pacchetti precedenti ad 'ack' (1 = ricevuto)
};
```

- Con soli **4 byte** (`ackBitfield`), ogni singolo pacchetto conferma la ricezione degli ultimi **33 pacchetti**!
- **Wrap-around sicuro (RFC 1982)**: per confrontare due `uint16_t` `s1` e `s2` gestendo il rollover da `65535` a `0`:
  ```cpp
  inline bool sequenceGreaterThan(uint16_t s1, uint16_t s2) {
      return ((s1 > s2) && (s1 - s2 <= 32768)) ||
             ((s1 < s2) && (s2 - s1 >  32768));
  }
  ```
- **MTU e Frammentazione**: Mantenere i datagrammi UDP sotto **1200 byte** (safe MTU su IPv4/IPv6 + tunnel VPN/PPPoE) per evitare frammentazione IP (se un frammento IP si perde, l'intero datagramma viene scartato dal router).

### 3.2 Librerie e Protocolli Moderni a Confronto

| Tecnologia | Livello | Crittografia | Multi-Stream senza HoL | Note Produzione |
|---|---|---|---|---|
| **ENet** | C lightweight RUDP | No (da aggiungere) | Sì (canali indipendenti) | Semplicissimo, usato in Godot e indie/AA |
| **Valve GameNetworkingSockets** | C++ RUDP + SDR | **Sì** (Curve25519 + AES-GCM) | Sì (Reliable + Unreliable) | Supporta Steam Datagram Relay (protezione DDoS nativa) |
| **QUIC (RFC 9000) + Datagram (RFC 9221)** | IETF Standard su UDP | **TLS 1.3 obbligatorio** (0-RTT) | Sì (Stream indipendenti + Unreliable Datagrams) | **Connection Migration** (cambio Wi-Fi -> 5G senza cadere!), nativo su Web via **WebTransport** |

> **QUIC Connection Migration**: Identificando la connessione tramite un `Connection ID` invece che tramite la tupla `(IP, Porta)`, un giocatore mobile che passa da Wi-Fi a 5G durante un match non subisce disconnessione!
