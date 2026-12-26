# Corso 01 — Matematica per la Fisica e Fisica Classica

> **Livello**: 0 → 1 (Propedeutico & Triennale Base)  
> **Prerequisiti**: Algebra delle scuole superiori, trigonometria, nozioni elementari di funzioni.  
> **Torna all'Hub**: [02_PHYSICS/README.md](../README.md)

Questo corso fornisce l'intera impalcatura matematica e fisica necessaria per affrontare la fisica moderna e analitica. Tutti gli argomenti sono trattati con derivazioni complete, notazione vettoriale rigorosa e applicazioni concrete.

---

## Mappa degli Argomenti

```mermaid
flowchart LR
    C1["01. Matematica per la Fisica<br/>Analisi, Vettori, ODE/PDE, Fourier, Tensori"]
    C2["02. Meccanica Classica<br/>Newton, Coriolis, Urti, Corpo Rigido, Gravitazione"]
    C3["03. Oscillazioni, Onde e Fluidi<br/>Armonico, Risonanza, Onde, Archimede, Bernoulli"]
    C4["04. Termodinamica<br/>4 Principi, Entropia, Carnot, Potenziali"]
    C5["05. Elettromagnetismo e Ottica<br/>4 Eq. di Maxwell, Circuiti, Poynting, Ottica"]

    C1 --> C2 --> C3 --> C4
    C1 --> C5
    C3 --> C5
```

---

## Indice del Corso

### Dispense Teoriche (`docs/`)
1. [01_MATEMATICA_PER_LA_FISICA.md](./docs/01_MATEMATICA_PER_LA_FISICA.md) — Analisi 1 e 2, Analisi Vettoriale ($\nabla f$, $\nabla\cdot\mathbf{F}$, $\nabla\times\mathbf{F}$), Teoremi di Gauss e Stokes, ODE e PDE, Trasformate di Fourier e Laplace, Algebra Tensoriale.
2. [02_MECCANICA_CLASSICA.md](./docs/02_MECCANICA_CLASSICA.md) — Cinematica, Leggi di Newton, Sistemi non inerziali e Forza di Coriolis, Lavoro/Energia/Impulso/Urti, Dinamica del Corpo Rigido e Momento d'Inerzia, Gravitazione Universale e Leggi di Keplero.
3. [03_OSCILLAZIONI_ONDE_FLUIDI.md](./docs/03_OSCILLAZIONI_ONDE_FLUIDI.md) — Oscillatore armonico semplice, smorzato e forzato, risonanza, equazione delle onde meccaniche, onde stazionarie, effetto Doppler, statica e dinamica dei fluidi (Stevino, Archimede, continuità, Bernoulli).
4. [04_TERMODINAMICA.md](./docs/04_TERMODINAMICA.md) — Principio Zero, Primo, Secondo e Terzo Principio, Gas ideali e trasformazioni, Entropia e disuguaglianza di Clausius, Ciclo di Carnot e macchine termiche, Potenziali termodinamici ($U, H, F, G$) e Relazioni di Maxwell.
5. [05_ELETTROMAGNETISMO_E_OTTICA.md](./docs/05_ELETTROMAGNETISMO_E_OTTICA.md) — Elettrostatica e Legge di Gauss, circuiti RC/RL/RLC, Magnetostatica (Biot-Savart, Ampère), Induzione di Faraday-Lenz, **4 Equazioni di Maxwell**, Onde Elettromagnetiche e Vettore di Poynting, Ottica Geometrica e Ondulatoria (Young, Diffrazione, Polarizzazione).

### Esami, Laboratori e PDF
- **Esame Svolto (15 problemi universitari)**: [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](./exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md)
- **Laboratorio Computazionale Python**: [labs/lab01_simulazione/README.md](./labs/lab01_simulazione/README.md)
- **Study Guide PDF**: [01_MATH_AND_CLASSICAL_PHYSICS_Study_Guide.pdf](./01_MATH_AND_CLASSICAL_PHYSICS_Study_Guide.pdf) (sorgente: [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))

---

<!-- UNIVERSITY_LECTURES_START -->
## Lezioni Universitarie (Dispense LaTeX->PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 01 — Matematica per la Fisica | [MD](./docs/01_MATEMATICA_PER_LA_FISICA.md) | [Dispensa PDF](./lezioni/01_MATEMATICA_PER_LA_FISICA/dispensa_01_MATEMATICA_PER_LA_FISICA.pdf) | [Slide PDF](./lezioni/01_MATEMATICA_PER_LA_FISICA/slide_01_MATEMATICA_PER_LA_FISICA.pdf) |
| **02** | Capitolo 02 — Meccanica Classica | [MD](./docs/02_MECCANICA_CLASSICA.md) | [Dispensa PDF](./lezioni/02_MECCANICA_CLASSICA/dispensa_02_MECCANICA_CLASSICA.pdf) | [Slide PDF](./lezioni/02_MECCANICA_CLASSICA/slide_02_MECCANICA_CLASSICA.pdf) |
| **03** | Capitolo 03 — Oscillazioni, Onde Meccaniche e Fluidi | [MD](./docs/03_OSCILLAZIONI_ONDE_FLUIDI.md) | [Dispensa PDF](./lezioni/03_OSCILLAZIONI_ONDE_FLUIDI/dispensa_03_OSCILLAZIONI_ONDE_FLUIDI.pdf) | [Slide PDF](./lezioni/03_OSCILLAZIONI_ONDE_FLUIDI/slide_03_OSCILLAZIONI_ONDE_FLUIDI.pdf) |
| **04** | Capitolo 04 — Termodinamica | [MD](./docs/04_TERMODINAMICA.md) | [Dispensa PDF](./lezioni/04_TERMODINAMICA/dispensa_04_TERMODINAMICA.pdf) | [Slide PDF](./lezioni/04_TERMODINAMICA/slide_04_TERMODINAMICA.pdf) |
| **05** | Capitolo 05 — Elettromagnetismo e Ottica | [MD](./docs/05_ELETTROMAGNETISMO_E_OTTICA.md) | [Dispensa PDF](./lezioni/05_ELETTROMAGNETISMO_E_OTTICA/dispensa_05_ELETTROMAGNETISMO_E_OTTICA.pdf) | [Slide PDF](./lezioni/05_ELETTROMAGNETISMO_E_OTTICA/slide_05_ELETTROMAGNETISMO_E_OTTICA.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
