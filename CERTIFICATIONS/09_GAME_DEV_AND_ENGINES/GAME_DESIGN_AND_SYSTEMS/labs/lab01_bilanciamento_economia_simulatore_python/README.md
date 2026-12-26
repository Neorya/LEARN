# Lab 01: Bilanciamento Economico e Simulatore Matematico in Python

## Obiettivo del Laboratorio
In questo laboratorio pratico (*Learn by Doing*) progetterai e implementerai da zero un **Simulatore di System Design in Python** per modellare, verificare e bilanciare:
1. Una **Curva XP** accoppiata al *Time To Level* ($TTL$);
2. Un modello di combattimento basato su **DPS, Armatura Iperbolica, EHP e TTK**;
3. Un'economia di gioco con **Faucets & Sinks** per prevenire la *Mudflation*;
4. Una **Loot Table pesata con Soft/Hard Pity Timer** validata tramite **simulazione Monte Carlo** (100.000 estrazioni).

## Prerequisiti
- Python 3.8+ installato sul sistema (`python3 --version`).
- Un editor di testo o IDE.
- Nessuna libreria esterna richiesta (useremo solo `math`, `random`, `statistics`).

---

## Fase 1: Preparazione dell'Ambiente di Lavoro

Crea una nuova directory locale per il laboratorio e inizializza il file principale:

```bash
mkdir -p lab01_system_design_sim
cd lab01_system_design_sim
touch economy_and_combat_sim.py
```

---

## Fase 2: Curva XP e Verifica del Time To Level (TTL)

Apri `economy_and_combat_sim.py` e implementa la funzione di progressione.
Supponiamo un Action RPG con livello massimo 20:
- L'XP richiesta per passare dal livello $L$ al livello $L+1$ segue una curva polinomiale:
  $$XP_{\text{req}}(L) = 100 \cdot L^{1.8} + 50$$
- L'XP guadagnata al minuto battendo nemici del livello $L$ cresce linearmente:
  $$XP_{\text{rate}}(L) = 40 \cdot L + 60$$

Aggiungi il seguente codice al tuo script:

```python
import math
import random
import statistics

def xp_required(level: int) -> float:
    return 100.0 * (level ** 1.8) + 50.0

def xp_per_minute(level: int) -> float:
    return 40.0 * level + 60.0

def print_progression_table(max_level: int = 20) -> None:
    print("=== TABELLA PROGRESSIONE XP & TTL ===")
    print(f"{'Liv':>3} | {'XP Req':>10} | {'XP/min':>8} | {'TTL (min)':>10} | {'Cumulativo (h)':>14}")
    print("-" * 58)
    total_minutes = 0.0
    for lvl in range(1, max_level + 1):
        req = xp_required(lvl)
        rate = xp_per_minute(lvl)
        ttl = req / rate
        total_minutes += ttl
        print(f"{lvl:>3} | {req:>10.1f} | {rate:>8.1f} | {ttl:>10.2f} | {total_minutes / 60.0:>14.2f}")
```

### Verifica Step 2
Esegui `python3 economy_and_combat_sim.py` chiamando `print_progression_table()`.
- **Domanda di analisi:** Quanto tempo impiega il giocatore ad arrivare al livello 20? Se volessi che il raggiungimento del livello 20 richieda esattamente ~8 ore, come dovresti cambiare l'esponente `1.8` o il coefficiente `100.0`? Sperimenta!

---

## Fase 3: Modello di Combattimento (DPS, Armatura Iperbolica, EHP, TTK)

Aggiungi al file un modulo per confrontare due armi contro nemici con armatura crescente (da 0 a 300), usando la formula iperbolica $DR = \frac{A}{A + K}$ con $K = 100$:

```python
def damage_reduction(armor: float, k: float = 100.0) -> float:
    return armor / (armor + k)

def effective_hp(hp: float, armor: float, k: float = 100.0) -> float:
    dr = damage_reduction(armor, k)
    return hp / (1.0 - dr)

def sustained_dps(dmg: float, fire_rate: float, mag_size: int, reload_time: float,
                  crit_chance: float = 0.0, crit_mult: float = 2.0) -> float:
    crit_factor = 1.0 + crit_chance * (crit_mult - 1.0)
    cycle_time = (mag_size / fire_rate) + reload_time
    total_dmg = dmg * mag_size * crit_factor
    return total_dmg / cycle_time

def simulate_combat_balance() -> None:
    print("\n=== BILANCIAMENTO ARMI (TTK vs ARMATURA) ===")
    # Arma A: Fucile d'assalto bilanciato
    dps_a = sustained_dps(dmg=25, fire_rate=8.0, mag_size=30, reload_time=2.0, crit_chance=0.10, crit_mult=1.5)
    # Arma B: Fucile da cecchino ad alto critico (ma ricarica lunga)
    dps_b = sustained_dps(dmg=140, fire_rate=1.0, mag_size=5, reload_time=3.0, crit_chance=0.35, crit_mult=2.2)

    print(f"Sustained DPS Arma A (Assalto): {dps_a:.2f}")
    print(f"Sustained DPS Arma B (Cecchino): {dps_b:.2f}")
    print(f"\n{'Armatura':>8} | {'DR %':>7} | {'EHP (HP=500)':>12} | {'TTK A (s)':>10} | {'TTK B (s)':>10}")
    print("-" * 60)
    for armor in [0, 50, 100, 150, 200, 300]:
        dr = damage_reduction(armor)
        ehp = effective_hp(500.0, armor)
        print(f"{armor:>8} | {dr*100:>6.1f}% | {ehp:>12.1f} | {ehp/dps_a:>10.2f} | {ehp/dps_b:>10.2f}")
```

### Verifica Step 3
Osserva nella tabella stampata che:
1. Passare da 0 a 100 armatura aumenta l'EHP di **+500**.
2. Passare da 100 a 200 armatura aumenta l'EHP di **+500** (esattamente lo stesso incremento assoluto!).
3. **Esercizio di design:** Aggiungi una meccanica di *Armor Penetration* (es. l'Arma B ignora il 40% dell'armatura nemica) e osserva a quale soglia di armatura l'Arma B diventa superiore all'Arma A, creando un vero *trade-off situazionale* (Meaningful Choice).

---

## Fase 4: Simulazione Economica (Faucets vs Sinks)

Implementa una simulazione su 30 giorni di gioco per un giocatore medio che completa 5 missioni al giorno (Faucet) e sostiene costi di riparazione, consumabili e tasse di mercato (Sink):

```python
def simulate_economy(days: int = 30) -> None:
    print("\n=== SIMULAZIONE ECONOMIA (30 GIORNI) ===")
    gold = 500.0
    for day in range(1, days + 1):
        # Faucets: ricompense crescenti col progresso
        quest_income = 200.0 + day * 15.0
        monster_drops = random.uniform(80.0, 150.0)
        faucet = quest_income + monster_drops

        # Sinks: consumabili fissi + riparazioni + tassa proporzionale (feedback negativo!)
        consumables = 120.0
        repairs = 50.0 + day * 8.0
        wealth_tax_sink = gold * 0.03  # 3% di sink progressivo (es. craft/upgrade/asta)
        sink = consumables + repairs + wealth_tax_sink

        gold = max(0.0, gold + faucet - sink)
        if day in (1, 5, 10, 15, 20, 25, 30):
            print(f"Giorno {day:>2} | Faucet: +{faucet:>6.1f} | Sink: -{sink:>6.1f} | Saldo: {gold:>8.1f}")
```

### Verifica Step 4
1. Esegui la simulazione con `wealth_tax_sink = gold * 0.03` e osserva come il saldo si stabilizzi in modo sano.
2. Prova ora a impostare `wealth_tax_sink = 0.0` (nessun sink scalabile) e osserva l'esplosione della *Mudflation* al giorno 30.

---

## Fase 5: Simulazione Monte Carlo per Loot Table con Soft/Hard Pity

Implementa un sistema di estrazione leggendaria con:
- Probabilità base: `1.0%` (`0.01`);
- **Soft Pity** dal tentativo 40: `+5%` aggiuntivo per ogni tentativo fallito;
- **Hard Pity** al tentativo 60: `100%` garantito.

```python
def simulate_pity_monte_carlo(trials: int = 50000) -> None:
    print("\n=== MONTE CARLO: LOOT CON SOFT/HARD PITY ===")
    pulls_to_legendary = []
    for _ in range(trials):
        pity_counter = 0
        while True:
            pity_counter += 1
            if pity_counter >= 60:
                prob = 1.0
            elif pity_counter >= 40:
                prob = 0.01 + (pity_counter - 39) * 0.05
            else:
                prob = 0.01
            if random.random() < prob:
                pulls_to_legendary.append(pity_counter)
                break

    avg_pulls = statistics.mean(pulls_to_legendary)
    median_pulls = statistics.median(pulls_to_legendary)
    effective_rate = (1.0 / avg_pulls) * 100.0
    print(f"Campione: {trials} leggendari estratti")
    print(f"Estrazioni medie per 1 Leggendario: {avg_pulls:.2f} (Mediana: {median_pulls:.1f})")
    print(f"Probabilità effettiva consolidata:  {effective_rate:.2f}% (vs 1.00% nominale)")
    print(f"Massimo osservato (Hard Pity):      {max(pulls_to_legendary)}")
```

Aggiungi il blocco `if __name__ == "__main__":` per lanciare tutte e 4 le simulazioni:

```python
if __name__ == "__main__":
    random.seed(42)
    print_progression_table()
    simulate_combat_balance()
    simulate_economy()
    simulate_pity_monte_carlo()
```

---

## Criteri di Completamento
- [ ] Lo script esegue senza errori e stampa tutte e 4 le tabelle di analisi.
- [ ] Hai verificato matematicamente la differenza tra probabilità nominale (`1.00%`) e probabilità effettiva consolidata con Pity Timer (~`2.7–3.1%`).
- [ ] Hai testato l'aggiunta di *Armor Penetration* sull'Arma B trovando il punto di incrocio (*crossover point*) del TTK rispetto all'Arma A.
