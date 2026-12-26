# 🌌 Corso 02 — Meccanica Analitica e Relatività Ristretta

> **Livello**: 2 (Triennale Intermedio)  
> **Prerequisiti**: [Corso 01 — Matematica per la Fisica e Fisica Classica](../01_MATH_AND_CLASSICAL_PHYSICS/README.md)  
> **Torna all'Hub**: [02_PHYSICS/README.md](../README.md)

Questo corso compie il salto dalla meccanica vettoriale di Newton alla formulazione geometrica e variazionale della fisica teorica moderna: **Lagrangiana, Teorema di Noether, Hamiltoniana, Spazio delle Fasi, Caos** e la struttura quadridimensionale dello **Spaziotempo di Minkowski** in **Relatività Ristretta**.

---

## 🗺️ Mappa degli Argomenti

```mermaid
flowchart LR
    C1["01. Meccanica Lagrangiana<br/>Vincoli, Hamilton, Eulero-Lagrange, Noether"]
    C2["02. Meccanica Hamiltoniana & Caos<br/>Legendre, Spazio Fasi, Liouville, Poisson, Caos"]
    C3["03. Relatività Ristretta: Cinematica<br/>Postulati, Lorentz, Dilatazione, Contrazione"]
    C4["04. Minkowski & Dinamica Relativistica<br/>Cono Luce, Quadrivettori, E²=(pc)²+(mc²)²"]

    C1 --> C2
    C3 --> C4
    C1 --> C4
```

---

## 📖 Indice del Corso

### Dispense Teoriche (`docs/`)
1. [01_MECCANICA_LAGRANGIANA_E_NOETHER.md](./docs/01_MECCANICA_LAGRANGIANA_E_NOETHER.md) — Vincoli olonomi/anolonomi, Coordinate generalizzate, Principio di D'Alembert, Principio di Minima Azione di Hamilton, Equazioni di Eulero-Lagrange, **Teorema di Noether** (simmetrie $\leftrightarrow$ leggi di conservazione).
2. [02_MECCANICA_HAMILTONIANA_E_CAOS.md](./docs/02_MECCANICA_HAMILTONIANA_E_CAOS.md) — Trasformata di Legendre, Equazioni di Hamilton, Spazio delle Fasi, Teorema di Liouville, Parentesi di Poisson, Trasformazioni Canoniche, Sistemi Caotici ed Esponenti di Lyapunov.
3. [03_RELATIVITA_RISTRETTA_CINEMATICA.md](./docs/03_RELATIVITA_RISTRETTA_CINEMATICA.md) — Postulati di Einstein, Trasformazioni di Lorentz, Dilatazione dei tempi, Contrazione delle lunghezze, Relatività della simultaneità, Composizione delle velocità, Effetto Doppler relativistico, Paradosso dei gemelli.
4. [04_SPAZIOTEMPO_MINKOWSKI_E_DINAMICA_RELATIVISTICA.md](./docs/04_SPAZIOTEMPO_MINKOWSKI_E_DINAMICA_RELATIVISTICA.md) — Spazio-Tempo di Minkowski e metrica $\eta_{\mu\nu}$, Cono di luce e causalità, Quadrivettori, Dinamica Relativistica $E^2 = (pc)^2 + (mc^2)^2$, Urti relativistici e Tensore EM $F^{\mu\nu}$.

### Esami, Laboratori e PDF
- 📝 **Esame Svolto (15 problemi universitari)**: [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](./exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md)
- 💻 **Laboratorio Computazionale Python**: [labs/lab01_simulazione/README.md](./labs/lab01_simulazione/README.md)
- 📄 **Study Guide PDF**: [02_ANALYTICAL_AND_RELATIVITY_Study_Guide.pdf](./02_ANALYTICAL_AND_RELATIVITY_Study_Guide.pdf) (sorgente: [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))
