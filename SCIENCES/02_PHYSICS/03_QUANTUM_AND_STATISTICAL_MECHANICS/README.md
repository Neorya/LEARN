# Corso 03 — Meccanica Quantistica e Meccanica Statistica

> **Livello**: 3 (Triennale Avanzato / Magistrale Base)  
> **Prerequisiti**: [Corso 01](../01_MATH_AND_CLASSICAL_PHYSICS/README.md) e [Corso 02](../02_ANALYTICAL_MECHANICS_AND_RELATIVITY/README.md)  
> **Torna all'Hub**: [02_PHYSICS/README.md](../README.md)

Questo corso unisce i due grandi pilastri della fisica microscopica e macroscopica moderna: la **Meccanica Quantistica I & II** (da Schrödinger al formalismo di Dirac, atomo di idrogeno, spin, perturbazioni, particelle identiche ed entanglement) e la **Meccanica Statistica** (entropia di Boltzmann, ensemble statistici e distribuzioni di Maxwell-Boltzmann, **Fermi-Dirac** e **Bose-Einstein**).

---

## Mappa degli Argomenti

```mermaid
flowchart LR
    C1["01. Fondamenti QM & Schrödinger<br/>Crisi classica, TDSE/TISE, Tunnel, Oscillatore"]
    C2["02. Dirac, Momento Angolare & Idrogeno<br/>Bra-Ket, Heisenberg, L²/Lz, Idrogeno, Spin 1/2"]
    C3["03. Perturbazioni, Pauli & Entanglement<br/>Perturbazioni, Fermi, Bosoni/Fermioni, Bell"]
    C4["04. Meccanica Statistica Classica<br/>S = k_B ln Ω, Micro/Canonico/Gran Canonico, Z"]
    C5["05. Statistiche Quantistiche<br/>Fermi-Dirac, Bose-Einstein, Planck, BEC"]

    C1 --> C2 --> C3 --> C5
    C4 --> C5
```

---

## Indice del Corso

### Dispense Teoriche (`docs/`)
1. [01_MECCANICA_QUANTISTICA_FONDAMENTI_E_SCHRODINGER.md](./docs/01_MECCANICA_QUANTISTICA_FONDAMENTI_E_SCHRODINGER.md) — Crisi della fisica classica (Planck, Einstein, Compton, Bohr, de Broglie), Funzione d'onda e regola di Born, **Equazione di Schrödinger** dipendente e indipendente dal tempo, Buche di potenziale, Effetto Tunnel, Oscillatore Armonico con operatori di scala $a, a^\dagger$.
2. [02_FORMALISMO_DI_DIRAC_E_MOMENTO_ANGOLARE.md](./docs/02_FORMALISMO_DI_DIRAC_E_MOMENTO_ANGOLARE.md) — **Formalismo di Dirac** (spazio di Hilbert, bra-ket, operatori hermitiani, commutatori), Indeterminazione generalizzata di Heisenberg-Robertson, Momento Angolare orbitale, **Atomo di Idrogeno**, Spin $1/2$ e matrici di Pauli.
3. [03_PERTURBAZIONI_PARTICELLE_IDENTICHE_E_ENTANGLEMENT.md](./docs/03_PERTURBAZIONI_PARTICELLE_IDENTICHE_E_ENTANGLEMENT.md) — Teoria delle Perturbazioni (non degenere, degenere, dipendente dal tempo e Regola d'Oro di Fermi), Particelle Identiche (Principio di Esclusione di Pauli, bosoni e fermioni), Entanglement, Paradosso EPR e **Disuguaglianze di Bell**.
4. [04_MECCANICA_STATISTICA_CLASSICA_E_ENSEMBLE.md](./docs/04_MECCANICA_STATISTICA_CLASSICA_E_ENSEMBLE.md) — Microstati e Macrostati, **Entropia di Boltzmann** $S = k_B \ln\Omega$, Ensemble Microcanonico, Canonico e Gran Canonico, Funzione di Partizione $Z$, Equipartizione e distribuzione di Maxwell-Boltzmann.
5. [05_STATISTICHE_QUANTISTICHE.md](./docs/05_STATISTICHE_QUANTISTICHE.md) — Numeri di occupazione medi quantistici, Statistica di **Fermi-Dirac** (Energia di Fermi, gas degenere di elettroni), Statistica di **Bose-Einstein** (Fotoni/Planck, Fononi, **Condensazione di Bose-Einstein** BEC).

### Esami, Laboratori e PDF
- **Esame Svolto (15 problemi universitari)**: [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](./exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md)
- **Laboratorio Computazionale Python**: [labs/lab01_simulazione/README.md](./labs/lab01_simulazione/README.md)
- **Study Guide PDF**: [03_QUANTUM_AND_STATISTICAL_Study_Guide.pdf](./03_QUANTUM_AND_STATISTICAL_Study_Guide.pdf) (sorgente: [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))

---

<!-- UNIVERSITY_LECTURES_START -->
## Lezioni Universitarie (Dispense LaTeX->PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Meccanica Quantistica: Fondamenti ed Equazione di Schrödinger | [MD](./docs/01_MECCANICA_QUANTISTICA_FONDAMENTI_E_SCHRODINGER.md) | [Dispensa PDF](./lezioni/01_MECCANICA_QUANTISTICA_FONDAMENTI_E_SCHRODINGER/dispensa_01_MECCANICA_QUANTISTICA_FONDAMENTI_E_SCHRODINGER.pdf) | [Slide PDF](./lezioni/01_MECCANICA_QUANTISTICA_FONDAMENTI_E_SCHRODINGER/slide_01_MECCANICA_QUANTISTICA_FONDAMENTI_E_SCHRODINGER.pdf) |
| **02** | Capitolo 02 — Formalismo di Dirac, Momento Angolare, Idrogeno e Spin 1/2 | [MD](./docs/02_FORMALISMO_DI_DIRAC_E_MOMENTO_ANGOLARE.md) | [Dispensa PDF](./lezioni/02_FORMALISMO_DI_DIRAC_E_MOMENTO_ANGOLARE/dispensa_02_FORMALISMO_DI_DIRAC_E_MOMENTO_ANGOLARE.pdf) | [Slide PDF](./lezioni/02_FORMALISMO_DI_DIRAC_E_MOMENTO_ANGOLARE/slide_02_FORMALISMO_DI_DIRAC_E_MOMENTO_ANGOLARE.pdf) |
| **03** | Capitolo 03 — Teoria delle Perturbazioni, Particelle Identiche ed Entanglement | [MD](./docs/03_PERTURBAZIONI_PARTICELLE_IDENTICHE_E_ENTANGLEMENT.md) | [Dispensa PDF](./lezioni/03_PERTURBAZIONI_PARTICELLE_IDENTICHE_E_ENTANGLEMENT/dispensa_03_PERTURBAZIONI_PARTICELLE_IDENTICHE_E_ENTANGLEMENT.pdf) | [Slide PDF](./lezioni/03_PERTURBAZIONI_PARTICELLE_IDENTICHE_E_ENTANGLEMENT/slide_03_PERTURBAZIONI_PARTICELLE_IDENTICHE_E_ENTANGLEMENT.pdf) |
| **04** | Capitolo 04 — Meccanica Statistica Classica ed Ensemble | [MD](./docs/04_MECCANICA_STATISTICA_CLASSICA_E_ENSEMBLE.md) | [Dispensa PDF](./lezioni/04_MECCANICA_STATISTICA_CLASSICA_E_ENSEMBLE/dispensa_04_MECCANICA_STATISTICA_CLASSICA_E_ENSEMBLE.pdf) | [Slide PDF](./lezioni/04_MECCANICA_STATISTICA_CLASSICA_E_ENSEMBLE/slide_04_MECCANICA_STATISTICA_CLASSICA_E_ENSEMBLE.pdf) |
| **05** | Capitolo 05 — Statistiche Quantistiche: Fermi-Dirac e Bose-Einstein | [MD](./docs/05_STATISTICHE_QUANTISTICHE.md) | [Dispensa PDF](./lezioni/05_STATISTICHE_QUANTISTICHE/dispensa_05_STATISTICHE_QUANTISTICHE.pdf) | [Slide PDF](./lezioni/05_STATISTICHE_QUANTISTICHE/slide_05_STATISTICHE_QUANTISTICHE.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
