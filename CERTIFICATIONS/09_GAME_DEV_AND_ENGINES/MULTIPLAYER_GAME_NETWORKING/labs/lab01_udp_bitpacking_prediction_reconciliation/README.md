# Lab 01 — Simulatore Netcode UDP in C++20: Bit-Packing, Quantizzazione, Client-Side Prediction & Server Reconciliation

> **Obiettivo**: Implementare ed eseguire localmente un simulatore deterministico C++20 che riproduce un canale UDP imperfetto (latenza 80 ms, jitter 15 ms, packet loss 10%) e dimostra in azione:
> 1. **BitWriter / BitReader** con **quantizzazione** di posizione (da 32 bit a 14 bit).
> 2. **Client-Side Prediction** (movimento istantaneo a 0 ms percepiti).
> 3. **Server Reconciliation** (correzione autorevole con replay degli input *unacknowledged* dopo una collisione/ostacolo lato server).

---

## Passo 1 — Creare il Progetto

```bash
mkdir -p ~/lab01_netcode_sim && cd ~/lab01_netcode_sim
```

Crea `main.cpp`:

```cpp
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <deque>
#include <iostream>
#include <random>
#include <vector>

// ============================================================
// 1. BIT-PACKING & QUANTIZZAZIONE
// ============================================================
class BitWriter {
    std::vector<uint8_t> m_bytes;
    uint32_t m_bitBuf = 0;
    int      m_bitCount = 0;
public:
    void writeBits(uint32_t value, int numBits) {
        m_bitBuf |= (value & ((1u << numBits) - 1u)) << m_bitCount;
        m_bitCount += numBits;
        while (m_bitCount >= 8) {
            m_bytes.push_back(static_cast<uint8_t>(m_bitBuf & 0xFF));
            m_bitBuf >>= 8;
            m_bitCount -= 8;
        }
    }
    void writeQuantizedFloat(float val, float minV, float maxV, int bits) {
        float norm = std::clamp((val - minV) / (maxV - minV), 0.0f, 1.0f);
        uint32_t q = static_cast<uint32_t>(std::round(norm * ((1u << bits) - 1u)));
        writeBits(q, bits);
    }
    std::vector<uint8_t> finish() {
        if (m_bitCount > 0) m_bytes.push_back(static_cast<uint8_t>(m_bitBuf & 0xFF));
        return m_bytes;
    }
};

class BitReader {
    const std::vector<uint8_t>& m_bytes;
    size_t m_bytePos = 0;
    uint32_t m_bitBuf = 0;
    int m_bitCount = 0;
public:
    explicit BitReader(const std::vector<uint8_t>& b) : m_bytes(b) {}
    uint32_t readBits(int numBits) {
        while (m_bitCount < numBits && m_bytePos < m_bytes.size()) {
            m_bitBuf |= static_cast<uint32_t>(m_bytes[m_bytePos++]) << m_bitCount;
            m_bitCount += 8;
        }
        uint32_t val = m_bitBuf & ((1u << numBits) - 1u);
        m_bitBuf >>= numBits;
        m_bitCount -= numBits;
        return val;
    }
    float readQuantizedFloat(float minV, float maxV, int bits) {
        uint32_t q = readBits(bits);
        return minV + (static_cast<float>(q) / ((1u << bits) - 1u)) * (maxV - minV);
    }
};

// ============================================================
// 2. SIMULAZIONE CONDIVISA CLIENT / SERVER (1D)
// ============================================================
struct InputCmd { uint32_t seq; int8_t dir; }; // dir in {-1, 0, +1}
struct Snapshot { uint32_t lastProcessedSeq; float authX; };

constexpr float FIXED_DT = 1.0f / 60.0f;
constexpr float SPEED = 6.0f;

float simulateMove(float x, int8_t dir, bool serverHasWall) {
    float nextX = x + dir * SPEED * FIXED_DT;
    // Il server ha un muro invisibile/dinamico a x = 1.50 per forzare una misprediction!
    if (serverHasWall && nextX > 1.50f) nextX = 1.50f;
    return nextX;
}

// ============================================================
// 3. FAKE UDP CHANNEL (Latenza + Packet Loss)
// ============================================================
template <typename T>
struct DelayedPacket { int deliverTick; T payload; };

int main() {
    // --- Test 1: Verifica Bit-Packing ---
    BitWriter bw;
    bw.writeBits(1042, 12);                         // inputSeq (12 bit)
    bw.writeQuantizedFloat(12.345f, -50.f, 50.f, 14); // posizione (14 bit -> precision ~0.006)
    bw.writeBits(1, 1);                             // jump flag (1 bit)
    auto rawPacket = bw.finish();

    BitReader br(rawPacket);
    uint32_t decSeq = br.readBits(12);
    float decPos = br.readQuantizedFloat(-50.f, 50.f, 14);
    uint32_t decJump = br.readBits(1);
    std::cout << "[BitPacking] Dimensione pacchetto: " << rawPacket.size()
              << " byte (27 bit totali vs 96 bit raw!)\n"
              << "  Decoded -> seq=" << decSeq << ", pos=" << decPos
              << " (err=" << std::fabs(decPos - 12.345f) << "), jump=" << decJump << "\n\n";

    // --- Test 2: Client-Side Prediction & Server Reconciliation ---
    std::mt19937 rng(42);
    std::uniform_real_distribution<float> lossDist(0.0f, 1.0f);

    float clientX = 0.0f;
    float serverX = 0.0f;
    uint32_t serverLastSeq = 0;

    std::deque<InputCmd> pendingInputs;
    std::deque<DelayedPacket<InputCmd>> c2sQueue;
    std::deque<DelayedPacket<Snapshot>> s2cQueue;

    constexpr int ONE_WAY_LATENCY_TICKS = 3; // ~50ms one-way (100ms RTT @ 60Hz)
    constexpr float PACKET_LOSS = 0.10f;

    std::cout << "[Netcode Sim] 100ms RTT, 10% Loss, Server Wall @ x=1.50\n";
    for (int tick = 1; tick <= 30; ++tick) {
        // 1. Client genera input (cammina verso +X) e PREDICE subito
        InputCmd cmd{ static_cast<uint32_t>(tick), +1 };
        clientX = simulateMove(clientX, cmd.dir, /*serverHasWall=*/false);
        pendingInputs.push_back(cmd);

        if (lossDist(rng) >= PACKET_LOSS) {
            c2sQueue.push_back({ tick + ONE_WAY_LATENCY_TICKS, cmd });
        }

        // 2. Server riceve pacchetti arrivati in questo tick
        while (!c2sQueue.empty() && c2sQueue.front().deliverTick <= tick) {
            auto in = c2sQueue.front().payload;
            c2sQueue.pop_front();
            if (in.seq > serverLastSeq) {
                serverX = simulateMove(serverX, in.dir, /*serverHasWall=*/true);
                serverLastSeq = in.seq;
            }
        }
        // Server invia snapshot autorevole
        if (tick % 2 == 0 && lossDist(rng) >= PACKET_LOSS) {
            s2cQueue.push_back({ tick + ONE_WAY_LATENCY_TICKS, { serverLastSeq, serverX } });
        }

        // 3. Client riceve snapshot ed esegue SERVER RECONCILIATION
        bool reconciled = false;
        while (!s2cQueue.empty() && s2cQueue.front().deliverTick <= tick) {
            auto snap = s2cQueue.front().payload;
            s2cQueue.pop_front();
            while (!pendingInputs.empty() && pendingInputs.front().seq <= snap.lastProcessedSeq) {
                pendingInputs.pop_front();
            }
            float reconX = snap.authX;
            for (const auto& pending : pendingInputs) {
                reconX = simulateMove(reconX, pending.dir, /*serverHasWall=*/false);
            }
            if (std::fabs(reconX - clientX) > 1e-4f) {
                clientX = reconX;
                reconciled = true;
            }
        }

        if (tick % 3 == 0 || reconciled) {
            std::cout << "  Tick " << tick << " | ClientX=" << clientX
                      << " | ServerX=" << serverX
                      << " | PendingInputs=" << pendingInputs.size()
                      << (reconciled ? "  <-- RECONCILED!" : "") << "\n";
        }
    }
    return 0;
}
```

---

## Passo 2 — Compilazione ed Esecuzione

```bash
g++ -std=c++20 -O2 main.cpp -o lab01_netcode_sim
./lab01_netcode_sim
```

---

## Passo 3 — Analisi & Sfide di Estensione

1. Osserva come il client avanza immediatamente a `0.10` per tick (0 ms input lag) e come, non appena il server blocca il giocatore al muro `x = 1.50`, lo snapshot di riconciliazione corregge il client riapplicando solo gli input ancora in volo (`PendingInputs`).
2. **Sfida 1**: Implementa la compressione **Smallest-Three** (29 bit) per un quaternione unitario usando `BitWriter`/`BitReader` e verifica che l'errore angolare dopo decode sia $< 0.1^\circ$.
3. **Sfida 2**: Aggiungi un secondo giocatore remoto simulato sul server e implementa un **Entity Interpolation Buffer** con `INTERP_DELAY = 3 tick` per renderizzarlo senza scatti nonostante il 10% di packet loss.
