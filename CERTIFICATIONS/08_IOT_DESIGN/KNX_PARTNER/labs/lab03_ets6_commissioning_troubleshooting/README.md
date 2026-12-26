# Lab 03 — Simulazione Esame Pratico ETS6: Group Objects, Flags & Troubleshooting

- **Domini Coperti**: 04 — Progettazione & Programmazione con ETS6 (30%), 05 — Diagnostica & Troubleshooting (15%)
- **Durata Stimata**: 60 minuti
- **Prerequisiti**: Ambiente Linux con `python3` (>= 3.8), conoscenza di `docs/04_progettazione_programmazione_ets6.md` e `docs/05_diagnostica_commissioning_troubleshooting.md`.

---

## Obiettivo del Laboratorio

Simulare la progettazione e il collaudo diagnostico della prova pratica **KNX Partner su ETS6**:
1. Definire la matrice completa dei **Group Addresses** (3 livelli), **DPT** e **Flags (`C/R/W/T/U/I`)** per una sala conferenze smart (Luce On/Off con LED stato, Dimmer, Tapparella, Scenario "Presentazione").
2. Eseguire un **Audit Automatico dei Flag e DPT** per scovare 4 errori tipici d'esame (flag `R` duplicato, mismatch DPT, flag `W` mancante su pulsante Toggle, `T` dimenticato su Status).
3. Analizzare un log **Bus Monitor / Group Monitor** con 3 guasti reali e formulare la diagnosi corretta.

---

## Step 1 — Preparazione Workspace

```bash
mkdir -p /tmp/knx_lab03 && cd /tmp/knx_lab03
```

---

## Step 2 — Audit Automatico di un Progetto ETS6 (Flags `C/R/W/T/U/I` & DPT)

Crea lo script `/tmp/knx_lab03/ets6_project_auditor.py` contenente un progetto ETS6 con 4 bug intenzionali (gli stessi che fanno bocciare all'esame pratico!) ed eseguilo:

```bash
cat << 'EOF' > /tmp/knx_lab03/ets6_project_auditor.py
#!/usr/bin/env python3

# Modello semplificato di un progetto ETS6: Group Address -> lista di Group Objects associati
project_gas = {
    "1/1/1 - Luce Sala Cmd": [
        {"dev": "1.1.1 (Pulsante A)", "obj": "Switch Toggle", "dpt": "1.001", "flags": "C-T--"}, # BUG 1: manca W su Toggle!
        {"dev": "1.1.2 (Pulsante B)", "obj": "Switch Toggle", "dpt": "1.001", "flags": "C-WT-"},
        {"dev": "1.1.10 (Switch Act)", "obj": "Ch.A Switch",  "dpt": "1.001", "flags": "CRW--"},
        {"dev": "1.1.11 (Logic Mod)",  "obj": "Monitor Ch.A", "dpt": "1.001", "flags": "CRW--"}, # BUG 2: secondo flag R sullo stesso GA!
    ],
    "1/1/101 - Luce Sala Status": [
        {"dev": "1.1.10 (Switch Act)", "obj": "Ch.A Status",  "dpt": "1.001", "flags": "CR---"}, # BUG 3: manca T sullo Status!
        {"dev": "1.1.1 (Pulsante A)",  "obj": "LED 1 Status", "dpt": "1.001", "flags": "C-W-U"},
    ],
    "1/2/1 - Dimmer Sala Rel": [
        {"dev": "1.1.1 (Pulsante A)",  "obj": "Dim Relative", "dpt": "3.007", "flags": "C--T-"},
        {"dev": "1.1.20 (Dimmer Act)", "obj": "Ch.1 Value",   "dpt": "5.001", "flags": "C-W--"}, # BUG 4: DPT mismatch 3.007 vs 5.001!
    ],
    "1/5/1 - Scenario Presentazione": [
        {"dev": "1.1.2 (Pulsante B)",  "obj": "Scene Recall", "dpt": "18.001", "flags": "C--T-"},
        {"dev": "1.1.10 (Switch Act)", "obj": "Ch.A Scene",   "dpt": "18.001", "flags": "C-W--"},
        {"dev": "1.1.20 (Dimmer Act)", "obj": "Ch.1 Scene",   "dpt": "18.001", "flags": "C-W--"},
    ],
}

print("=== ETS6 PROJECT AUDITOR (FLAGS & DPT CHECK) ===")
issues = 0
for ga, objs in project_gas.items():
    print(f"\n[*] Group Address: {ga}")
    dpts = {o["dpt"] for o in objs}
    if len(dpts) > 1:
        print(f"    [FAIL] DPT MISMATCH: trovati DPT incompatibili {sorted(dpts)}!")
        issues += 1

    r_devs = [o["dev"] for o in objs if "R" in o["flags"]]
    if len(r_devs) > 1:
        print(f"    [FAIL] FLAG 'R' DUPLICATO su {r_devs}! Solo 1 dispositivo per GA deve avere R attivo.")
        issues += 1

    t_devs = [o["dev"] for o in objs if "T" in o["flags"]]
    if len(t_devs) == 0:
        print("    [FAIL] NESSUN TRASMETTITORE (Flag 'T' assente su tutti gli oggetti di questo GA)!")
        issues += 1

    for o in objs:
        if "Toggle" in o["obj"] and "W" not in o["flags"]:
            print(f"    [WARN] {o['dev']} ({o['obj']}): Flag 'W' mancante su pulsante Toggle -> si desincronizza!")
            issues += 1
        if "Status" in o["obj"] and "Act" in o["dev"] and "T" not in o["flags"]:
            print(f"    [FAIL] {o['dev']} ({o['obj']}): Flag 'T' mancante su oggetto Status -> non invia feedback!")
            issues += 1

print(f"\nTotale anomalie rilevate: {issues}")
EOF
python3 /tmp/knx_lab03/ets6_project_auditor.py
```

### Output Atteso
```text
=== ETS6 PROJECT AUDITOR (FLAGS & DPT CHECK) ===

[*] Group Address: 1/1/1 - Luce Sala Cmd
    [FAIL] FLAG 'R' DUPLICATO su ['1.1.10 (Switch Act)', '1.1.11 (Logic Mod)']! Solo 1 dispositivo per GA deve avere R attivo.
    [WARN] 1.1.1 (Pulsante A) (Switch Toggle): Flag 'W' mancante su pulsante Toggle -> si desincronizza!

[*] Group Address: 1/1/101 - Luce Sala Status
    [FAIL] NESSUN TRASMETTITORE (Flag 'T' assente su tutti gli oggetti di questo GA)!
    [FAIL] 1.1.10 (Switch Act) (Ch.A Status): Flag 'T' mancante su oggetto Status -> non invia feedback!

[*] Group Address: 1/2/1 - Dimmer Sala Rel
    [FAIL] DPT MISMATCH: trovati DPT incompatibili ['3.007', '5.001']!

[*] Group Address: 1/5/1 - Scenario Presentazione

Totale anomalie rilevate: 5
```

**Esercizio Pratico**: Correggi i 4 bug direttamente in `/tmp/knx_lab03/ets6_project_auditor.py` (attiva `W` su Pulsante A, rimuovi `R` da `1.1.11`, attiva `T` su `Ch.A Status`, cambia l'oggetto del Dimmer in `Ch.1 Dim Relative` con `DPT 3.007`) e riesegui fino a ottenere **`Totale anomalie rilevate: 0`**.

---

## Step 3 — Analisi Log Bus Monitor (Troubleshooting 3 Guasti d'Esame)

Analizza questo estratto realistico di **ETS6 Bus Monitor** salvandolo ed esaminandolo con uno script di triage:

```bash
cat << 'EOF' > /tmp/knx_lab03/bus_monitor_trace.log
# Timestamp    | Prio | Rep | Src    | Dest   | Hops | Service          | Payload     | Ack
10:01:12.104 | Low  | 1   | 1.1.5  | 1/1/10 | 6    | GroupValueWrite  | 01 (ON)     | NO_ACK
10:01:12.126 | Low  | 0   | 1.1.5  | 1/1/10 | 6    | GroupValueWrite  | 01 (ON)     | NO_ACK
10:01:12.148 | Low  | 0   | 1.1.5  | 1/1/10 | 6    | GroupValueWrite  | 01 (ON)     | NO_ACK
10:01:12.170 | Low  | 0   | 1.1.5  | 1/1/10 | 6    | GroupValueWrite  | 01 (ON)     | NO_ACK
10:02:05.010 | Low  | 1   | 1.1.2  | 1/5/1  | 6    | GroupValueWrite  | 02 (Scena3) | ACK
10:03:00.001 | Low  | 1   | 1.1.30 | 2/1/1  | 6    | GroupValueWrite  | 0C 1A (21C) | ACK
10:03:00.250 | Low  | 1   | 1.1.30 | 2/1/1  | 6    | GroupValueWrite  | 0C 1A (21C) | ACK
10:03:00.500 | Low  | 1   | 1.1.30 | 2/1/1  | 6    | GroupValueWrite  | 0C 1A (21C) | ACK
10:03:00.750 | Low  | 1   | 1.1.30 | 2/1/1  | 6    | GroupValueWrite  | 0C 1A (21C) | ACK
EOF
cat /tmp/knx_lab03/bus_monitor_trace.log
```

### Diagnosi Guidata dei 3 Eventi nel Log

1. **Evento `10:01:12` (`1.1.5 -> 1/1/10`, 4 invii con `Rep=0` e `NO_ACK`)**:
   - **Diagnosi**: Nessun dispositivo sulla linea ha riconosciuto il GA `1/1/10` (attuatore spento/scollegato, oppure non ancora programmato con *Download Application*, oppure l'attuatore è su un'altra linea `1.2` e il Line Coupler `1.1.0` non ha `1/1/10` nella sua Filter Table!).
2. **Evento `10:02:05` (`1.1.2 -> 1/5/1`, Payload `0x02`, `ACK`)**:
   - **Diagnosi**: Il cliente lamenta che si attiva la Scena 3 invece della Scena 2! Poiché `DPT 18.001` è **0-based** sul bus, `0x02` richiama la **Scena ETS #3** (`2 + 1`). Per la Scena ETS #2 occorre inviare `0x01`.
3. **Evento `10:03:00` (`1.1.30 -> 2/1/1`, stesso valore `21.0 °C` ogni 250 ms)**:
   - **Diagnosi**: **Sovraccarico Bus (Bus Load anomalo)** causato da un invio ciclico errato del termostato `1.1.30` (4 telegrammi/secondo costanti!). Correggere il parametro *Cyclic Sending* in ETS6 a `5–10 minuti` o *Send on change >= 0.5 K*.

---

## Verifica Finale

- [ ] Lo script `ets6_project_auditor.py` corretto termina con `Totale anomalie rilevate: 0`.
- [ ] Hai identificato correttamente tutti e 3 i guasti nel log Bus Monitor (mancato ACK/Filter Table, off-by-one `DPT 18.001`, invio ciclico eccessivo).
