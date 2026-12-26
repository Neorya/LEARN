# Lab 01 — Progettazione Topologica, Calcolo Carichi & Filter Table KNX

- **Domini Coperti**: 01 — Argomenti di Sistema & Topologia KNX (20%)
- **Durata Stimata**: 45 minuti
- **Prerequisiti**: Ambiente Linux con `python3` (>= 3.8), conoscenza di `docs/01_sistema_topologia_knx.md`.

---

## Obiettivo del Laboratorio

Progettare e validare programmaticamente la topologia KNX TP1 di un edificio uffici di 2 piani (Area 1, Linee `1.1` e `1.2`, collegate via Main Line `1.0`), verificando:
1. Validità degli **Individual Addresses (`A.L.D`)** e codifica esadecimale a 16 bit.
2. Conformità alle **regole fisiche di cablaggio TP1** (<= 1000 m totali, <= 700 m tra dispositivi, <= 350 m dalla PSU, <= 64 dispositivi per segmento).
3. Dimensionamento dell'**alimentatore PSU + Choke** (margine di sicurezza 20%).
4. Generazione automatica e simulazione delle **Filter Table** per i Line Coupler `1.1.0` e `1.2.0` (incluso il decremento del **Routing Counter**).

---

## Step 1 — Preparazione Workspace di Laboratorio

Crea la directory di lavoro temporanea in `/tmp/knx_lab01`:

```bash
mkdir -p /tmp/knx_lab01 && cd /tmp/knx_lab01
```

---

## Step 2 — Validazione Topologia, Distanze e Carico Elettrico PSU

Crea lo script `/tmp/knx_lab01/validate_topology.py` che modella i due piani dell'edificio (Linea `1.1` Piano Terra e Linea `1.2` Primo Piano) e verifica ogni vincolo ufficiale KNX TP1:

```bash
cat << 'EOF' > /tmp/knx_lab01/validate_topology.py
#!/usr/bin/env python3
import json

def encode_individual_address(addr: str) -> str:
    a, l, d = [int(x) for x in addr.split(".")]
    assert 0 <= a <= 15 and 0 <= l <= 15 and 0 <= d <= 255, f"Indirizzo fuori range: {addr}"
    val = (a << 12) | (l << 8) | d
    return f"0x{val:04X}"

lines = [
    {
        "name": "Linea 1.1 (Piano Terra)",
        "coupler": "1.1.0",
        "psu_ma": 640,
        "devices_count": 48,
        "avg_ma_per_device": 10,
        "coupler_sec_ma": 12,
        "total_cable_m": 820,
        "max_dev_to_dev_m": 610,
        "max_psu_to_dev_m": 320,
        "ring_topology": False,
    },
    {
        "name": "Linea 1.2 (Primo Piano - ERRORE INTENZIONALE)",
        "coupler": "1.2.0",
        "psu_ma": 320,
        "devices_count": 35,
        "avg_ma_per_device": 10,
        "coupler_sec_ma": 12,
        "total_cable_m": 950,
        "max_dev_to_dev_m": 740,   # VIOLA 700m!
        "max_psu_to_dev_m": 380,   # VIOLA 350m!
        "ring_topology": False,
    },
]

print("=== AUDIT TOPOLOGICO KNX TP1 ===")
for line in lines:
    print(f"\n[*] {line['name']} | Coupler: {line['coupler']} ({encode_individual_address(line['coupler'])})")
    errors = []
    total_ma = line["devices_count"] * line["avg_ma_per_device"] + line["coupler_sec_ma"]
    max_safe_ma = line["psu_ma"] * 0.80

    if line["devices_count"] > 64:
        errors.append(f"Dispositivi ({line['devices_count']}) > 64 su singolo segmento standard")
    if total_ma > line["psu_ma"]:
        errors.append(f"SOVRACCARICO PSU: {total_ma} mA > {line['psu_ma']} mA nominali")
    elif total_ma > max_safe_ma:
        errors.append(f"MARGINE PSU < 20%: {total_ma} mA > {max_safe_ma:.0f} mA consigliati")
    if line["total_cable_m"] > 1000:
        errors.append(f"Lunghezza totale cavo ({line['total_cable_m']} m) > 1000 m")
    if line["max_dev_to_dev_m"] > 700:
        errors.append(f"Distanza max tra dispositivi ({line['max_dev_to_dev_m']} m) > 700 m")
    if line["max_psu_to_dev_m"] > 350:
        errors.append(f"Distanza max PSU-dispositivo ({line['max_psu_to_dev_m']} m) > 350 m")
    if line["ring_topology"]:
        errors.append("Topologia ad ANELLO (RING) vietata in KNX TP1!")

    print(f"    Carico stimato: {total_ma} mA / PSU {line['psu_ma']} mA (soglia 80%: {max_safe_ma:.0f} mA)")
    if errors:
        print("    STATO: NON CONFORME")
        for e in errors:
            print(f"      - [FAIL] {e}")
    else:
        print("    STATO: CONFORME (PASS)")
EOF
python3 /tmp/knx_lab01/validate_topology.py
```

### Output Atteso
```text
=== AUDIT TOPOLOGICO KNX TP1 ===

[*] Linea 1.1 (Piano Terra) | Coupler: 1.1.0 (0x1100)
    Carico stimato: 492 mA / PSU 640 mA (soglia 80%: 512 mA)
    STATO: CONFORME (PASS)

[*] Linea 1.2 (Primo Piano - ERRORE INTENZIONALE) | Coupler: 1.2.0 (0x1200)
    Carico stimato: 362 mA / PSU 320 mA (soglia 80%: 256 mA)
    STATO: NON CONFORME
      - [FAIL] SOVRACCARICO PSU: 362 mA > 320 mA nominali
      - [FAIL] Distanza max tra dispositivi (740 m) > 700 m
      - [FAIL] Distanza max PSU-dispositivo (380 m) > 350 m
```

**Azione correttiva richiesta**: modifica `/tmp/knx_lab01/validate_topology.py` per la Linea `1.2` sostituendo la PSU con una da `640 mA` e riposizionando la PSU al centro della linea (es. `max_psu_to_dev_m = 310`, `max_dev_to_dev_m = 620`), poi riesegui lo script finché entrambe le linee risultano `CONFORME (PASS)`.

---

## Step 3 — Generazione Automatica delle Filter Table & Simulazione Routing Counter

Crea lo script `/tmp/knx_lab01/filter_table_sim.py` che emula il comportamento di ETS6 nella compilazione delle Filter Table per i Line Coupler `1.1.0` e `1.2.0`:

```bash
cat << 'EOF' > /tmp/knx_lab01/filter_table_sim.py
#!/usr/bin/env python3

# Associazione Group Address -> lista di dispositivi (Individual Address) collegati
ga_bindings = {
    "1/1/1": ["1.1.5", "1.1.20"],             # Locale solo Linea 1.1 (Luce Ufficio 1)
    "1/1/2": ["1.2.4", "1.2.15"],             # Locale solo Linea 1.2 (Luce Sala Riunioni)
    "0/0/1": ["1.1.5", "1.1.20", "1.2.15"],   # Inter-linea: Spegnimento Generale Edificio
    "1/4/1": ["1.2.30", "1.1.22"],            # Inter-linea: Sensore Vento (1.2) -> Tenda (1.1)
}

def line_of(ind_addr: str) -> str:
    a, l, _ = ind_addr.split(".")
    return f"{a}.{l}"

# Calcolo automatico Filter Table per ogni Line Coupler
filter_tables = {"1.1.0": set(), "1.2.0": set()}
for ga, devs in ga_bindings.items():
    involved_lines = {line_of(d) for d in devs}
    if len(involved_lines) > 1:
        for ln in involved_lines:
            filter_tables[f"{ln}.0"].add(ga)

print("=== FILTER TABLES GENERATE DA ETS6 ===")
for coupler, gas in filter_tables.items():
    print(f"  Line Coupler {coupler}: {sorted(gas)}")

# Simulazione invio telegrammi con Routing Counter iniziale = 6
def simulate_telegram(src: str, ga: str, rc: int = 6):
    src_line = line_of(src)
    src_lc = f"{src_line}.0"
    print(f"\n[TX] {src} -> GA {ga} (RC={rc}) su Linea {src_line}")
    if ga not in filter_tables[src_lc]:
        print(f"  -> {src_lc}: BLOCCATO (GA non in Filter Table -> traffico resta locale su {src_line})")
        return
    if rc == 0:
        print(f"  -> {src_lc}: SCARTATO (Routing Counter = 0!)")
        return
    rc_main = rc if rc == 7 else rc - 1
    print(f"  -> {src_lc}: INOLTRATO su Main Line 1.0 (nuovo RC={rc_main})")
    for dst_lc, ft in filter_tables.items():
        if dst_lc == src_lc:
            continue
        if ga in ft:
            if rc_main == 0:
                print(f"  -> {dst_lc}: SCARTATO (RC=0)")
            else:
                rc_dst = rc_main if rc_main == 7 else rc_main - 1
                print(f"  -> {dst_lc}: INOLTRATO su Linea {dst_lc[:-2]} (nuovo RC={rc_dst})")

simulate_telegram("1.1.5", "1/1/1", rc=6)
simulate_telegram("1.1.5", "0/0/1", rc=6)
simulate_telegram("1.2.30", "1/4/1", rc=1)   # Test limite RC=1: attraversa 1.2.0 -> RC=0 -> scartato da 1.1.0!
EOF
python3 /tmp/knx_lab01/filter_table_sim.py
```

### Output Atteso
```text
=== FILTER TABLES GENERATE DA ETS6 ===
  Line Coupler 1.1.0: ['0/0/1', '1/4/1']
  Line Coupler 1.2.0: ['0/0/1', '1/4/1']

[TX] 1.1.5 -> GA 1/1/1 (RC=6) su Linea 1.1
  -> 1.1.0: BLOCCATO (GA non in Filter Table -> traffico resta locale su 1.1)

[TX] 1.1.5 -> GA 0/0/1 (RC=6) su Linea 1.1
  -> 1.1.0: INOLTRATO su Main Line 1.0 (nuovo RC=5)
  -> 1.2.0: INOLTRATO su Linea 1.2 (nuovo RC=4)

[TX] 1.2.30 -> GA 1/4/1 (RC=1) su Linea 1.2
  -> 1.2.0: INOLTRATO su Main Line 1.0 (nuovo RC=0)
  -> 1.1.0: SCARTATO (RC=0)
```

---

## Verifica Finale

Rispondi mentalmente (e verifica con gli script) alle seguenti domande:
1. Perché `1/1/1` **non compare** nella Filter Table del Line Coupler `1.1.0`?
   *(Perché tutti i dispositivi associati sono sulla stessa linea `1.1`, quindi il traffico deve restare locale).*
2. Se `1.1.5` invia `0/0/1` con `RC = 6`, quale valore di Routing Counter riceverà l'attuatore `1.2.15` sulla Linea `1.2`?
   *(Valore `4`, poiché attraversa 2 Line Coupler: `1.1.0` e `1.2.0`).*
3. Se dimentichi di eseguire il *Download* del Line Coupler `1.2.0` dopo aver aggiunto `1/4/1`, cosa succede sul bus?
   *(Il telegramma attraversa `1.2.0`? No, se `1.2.0` non ha la nuova Filter Table, blocca `1/4/1` già in uscita dalla Linea `1.2`!).*
