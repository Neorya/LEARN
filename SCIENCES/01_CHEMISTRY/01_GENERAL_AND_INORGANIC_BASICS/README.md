# Corso 01 — Chimica Generale e Inorganica di Base

Corso universitario completo e autosufficiente (Livelli 0 → 1) che copre i prerequisiti matematici fondamentali, la struttura dell'atomo, il legame chimico, gli stati della materia, la stechiometria, gli equilibri in fase gassosa e acquosa (acidi, basi, tamponi, solubilità) e l'elettrochimica.

> **Study Guide PDF stampabile:** [01_GENERAL_AND_INORGANIC_Study_Guide.pdf](01_GENERAL_AND_INORGANIC_Study_Guide.pdf)
> **Ritorna all'Hub Chimica:** [../README.md](../README.md)

---

## Mappa del Corso

```mermaid
flowchart LR
    C1["01. Prerequisiti, Atomo\ne Tavola Periodica"] --> C2["02. Legame Chimico\nLewis, VSEPR, MO"]
    C2 --> C3["03. Gas, Forze Intermolecolari\ne Diagrammi di Fase"]
    C3 --> C4["04. Stechiometria, Redox,\nEquilibrio, pH e Kps"]
    C4 --> C5["05. Elettrochimica\ne Equazione di Nernst"]
    C5 --> EX["Esame ed Esercizi\n15 Problemi Svolti"]
    C5 --> LAB["Lab 01 Python\nSimulatore pH e Titolazioni"]
```

---

## Capitoli Teorici (`docs/`)

1. **[01 — Prerequisiti Matematici, Struttura Atomica e Tavola Periodica](docs/01_PREREQUISITI_STRUTTURA_ATOMICA_PERIODICITA.md)**
   - Logaritmi, notazione scientifica, cifre significative, analisi dimensionale.
   - Modello quantomeccanico dell'atomo, numeri quantici ($n, l, m_l, m_s$), principio di Aufbau, Pauli e Hund.
   - Carica nucleare efficace ($Z_{\text{eff}}$), raggio atomico, energia di ionizzazione, affinità elettronica, elettronegatività.
2. **[02 — Legame Chimico: Lewis, VSEPR, Ibridazione e Teoria MO](docs/02_LEGAME_CHIMICO_VSEPR_IBRIDAZIONE_MO.md)**
   - Legame ionico (energia reticolare, ciclo di Born-Haber), covalente e metallico.
   - Strutture di Lewis, carica formale, risonanza, eccezioni all'ottetto.
   - Geometria molecolare VSEPR, polarità, teoria del legame di valenza (ibridazione $sp, sp^2, sp^3, sp^3d, sp^3d^2$).
   - Teoria degli orbitali molecolari (MO) per molecole biatomiche omonucleari ed eteronucleari, ordine di legame e paramagnetismo di $\text{O}_2$.
3. **[03 — Forze Intermolecolari, Stati della Materia, Gas e Diagrammi di Fase](docs/03_STATI_MATERIA_GAS_FORZE_INTERMOLECOLARI_FASE.md)**
   - Equazione di stato dei gas ideali ($PV=nRT$), legge di Dalton, teoria cinetica dei gas, diffusione di Graham, gas reali (van der Waals).
   - Forze intermolecolari: London, dipolo-dipolo, legame a idrogeno, ione-dipolo.
   - Liquidi, tensione di vapore (Clausius-Clapeyron), solidi e diagrammi di fase ($\text{H}_2\text{O}$ e $\text{CO}_2$).
4. **[04 — Stechiometria, Redox, Soluzioni, Equilibrio Chimico, Acidi-Basi e $K_{ps}$](docs/04_STECHIOMETRIA_REDOX_SOLUZIONI_EQUILIBRIO_ACIDI_BASI.md)**
   - Mole, reagente limitante, resa percentuale, bilanciamento redox (metodo delle semireazioni in ambiente acido e basico).
   - Concentrazioni (molarità, molalità, frazione molare) e proprietà colligative.
   - Equilibrio chimico ($K_c$, $K_p$, $Q$), principio di Le Châtelier, tabelle ICE.
   - Acidi e basi (Arrhenius, Brønsted-Lowry, Lewis), pH di acidi/basi forti e deboli, idrolisi salina, soluzioni tampone (Henderson-Hasselbalch), curve di titolazione e prodotto di solubilità ($K_{ps}$).
5. **[05 — Elettrochimica, Celle Galvaniche, Equazione di Nernst ed Elettrolisi](docs/05_ELETTROCHIMICA_PILE_NERNST_ELETTROLISI.md)**
   - Celle galvaniche, notazione di cella, potenziali standard di riduzione ($E^\circ$), spontaneità ($\Delta G^\circ = -nFE^\circ$).
   - Equazione di Nernst, pile a concentrazione, relazione tra $E^\circ$ e costante di equilibrio $K$.
   - Celle elettrolitiche, leggi di Faraday, sovratensione, corrosione e protezione catodica.

---

## Pratica, Esame e Laboratorio

- **Preparazione all'Esame:** [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) — 15 problemi d'esame universitario con soluzioni passo-passo in `<details>`.
- **Laboratorio Computazionale:** [labs/lab01_simulazione/README.md](labs/lab01_simulazione/README.md) — Simulatore Python per calcolo del pH, curve di titolazione acido debole/base forte, capacità tamponante e potenziale di Nernst.
- **Sorgente LaTeX della Guida:** [src_pdf/study_guide.tex](src_pdf/study_guide.tex)
