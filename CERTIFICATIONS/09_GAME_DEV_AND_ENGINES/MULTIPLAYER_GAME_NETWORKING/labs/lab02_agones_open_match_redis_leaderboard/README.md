# Lab 02 — Cloud Game Backend: Agones Fleet, Open Match Profile & Redis Leaderboard/Session Engine

> **Obiettivo**: Costruire e testare in locale un mini-backend multiplayer cloud-native composto da:
> 1. Un'istanza **Redis** in Docker che gestisce una **Leaderboard globale con Tie-Breaking deterministico (`ZSET`)**, **Session Locking atomico (Lua)** e una **Matchmaking Queue simulata** con finestra MMR espansiva (logica *Open Match Match Function*).
> 2. Manifest YAML pronti per Kubernetes di un **Agones `Fleet`**, **`FleetAutoscaler`** e **`GameServerAllocation`** con validazione strutturale.

---

## Prerequisiti

- Docker (per lanciare Redis in locale) e Python 3.10+ (`pip install redis`).

---

## Passo 1 — Avviare Redis in Locale

```bash
docker run -d --name game-redis -p 6379:6379 redis:7-alpine
```

---

## Passo 2 — Implementare Leaderboard, Session Locking & Matchmaking Engine (`backend_lab.py`)

Crea la cartella `~/lab02_cloud_game_backend` e il file `backend_lab.py`:

```python
import time
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.flushdb()

# ============================================================
# 1. LEADERBOARD CON TIE-BREAKING DETERMINISTICO (ZSET)
# ============================================================
def update_leaderboard(lb_key: str, player_id: str, points: int):
    # A parita di punti, vince chi li ha raggiunti PRIMA (timestamp piu piccolo)
    tie_breaker = 1.0 - (time.time() / 1e13)
    composite_score = float(points) + tie_breaker
    r.zadd(lb_key, {player_id: composite_score})

update_leaderboard("lb:season1", "player:alice", 2500)
time.sleep(0.01)
update_leaderboard("lb:season1", "player:bob", 2500)   # Stessi punti di Alice, ma dopo!
update_leaderboard("lb:season1", "player:carol", 2800)

print("=== TOP 3 LEADERBOARD (Tie-breaking deterministico) ===")
for rank, (pid, score) in enumerate(r.zrevrange("lb:season1", 0, 2, withscores=True), start=1):
    print(f"  #{rank} {pid} -> points={int(score)} (raw={score:.6f})")

# ============================================================
# 2. SESSION LOCK ATOMICO CON LUA (Anti Double-Login / Item Dup)
# ============================================================
ACQUIRE_SESSION_LUA = """
local current = redis.call('GET', KEYS[1])
if not current then
    redis.call('SET', KEYS[1], ARGV[1], 'EX', tonumber(ARGV[2]))
    return 1
elseif current == ARGV[1] then
    redis.call('EXPIRE', KEYS[1], tonumber(ARGV[2]))
    return 1
else
    return 0
end
"""
acquire_session = r.register_script(ACQUIRE_SESSION_LUA)

ok1 = acquire_session(keys=["session:alice"], args=["server-eu-01", 60])
ok2 = acquire_session(keys=["session:alice"], args=["server-us-02", 60]) # Tentativo double-login!
print(f"\n=== ATOMIC SESSION LOCK ===\n  server-eu-01: {bool(ok1)} | server-us-02 (bloccato): {bool(ok2)}")

# ============================================================
# 3. SIMULAZIONE OPEN MATCH: FINESTRA MMR ESPANSIVA
# ============================================================
now = time.time()
tickets = [
    {"id": "t1", "player": "p1", "mmr": 1500, "region": "eu-west", "created": now - 5},
    {"id": "t2", "player": "p2", "mmr": 1530, "region": "eu-west", "created": now - 4},
    {"id": "t3", "player": "p3", "mmr": 1640, "region": "eu-west", "created": now - 35}, # Aspetta da 35s!
    {"id": "t4", "player": "p4", "mmr": 1510, "region": "us-east", "created": now - 2},
]

def max_mmr_delta(wait_seconds: float) -> int:
    if wait_seconds < 15: return 50
    if wait_seconds < 30: return 120
    return 250 # Espansione finestra dopo 30s

def run_match_function(pool, target_region="eu-west", match_size=2):
    regional = [t for t in pool if t["region"] == target_region]
    regional.sort(key=lambda t: t["mmr"])
    matches, used = [], set()
    for i, a in enumerate(regional):
        if a["id"] in used: continue
        for b in regional[i + 1:]:
            if b["id"] in used: continue
            allowed = max(max_mmr_delta(now - a["created"]), max_mmr_delta(now - b["created"]))
            if abs(a["mmr"] - b["mmr"]) <= allowed:
                matches.append((a, b))
                used.update([a["id"], b["id"]])
                break
    return matches

print("\n=== OPEN MATCH FUNCTION (eu-west) ===")
for m in run_match_function(tickets):
    print(f"  Match creato: {m[0]['player']}({m[0]['mmr']}) vs {m[1]['player']}({m[1]['mmr']})")
```

Esegui lo script:

```bash
python3 backend_lab.py
```

---

## Passo 3 — Manifest Agones `GameServerAllocation` (Riferimento Kubernetes)

Salva `allocation.yaml` per studiare come il **Director** di Open Match richiede un server caldo in stato `Ready` nella regione `eu-west` senza mai toccare i server già `Allocated`:

```yaml
apiVersion: allocation.agones.dev/v1
kind: GameServerAllocation
metadata:
  namespace: gameservers
spec:
  required:
    matchLabels:
      agones.dev/fleet: fps-arena-fleet
      region: eu-west
  scheduling: Packed
  metadata:
    labels:
      match-id: "match-9f81a2"
      mode: "ranked-5v5"
```

---

## Passo 4 — Pulizia

```bash
docker rm -f game-redis
```
