# ⚛️ Fisica Universitaria (SCIENCES / 02_PHYSICS)

Benvenuto nell'hub completo dedicato allo studio rigoroso della **Fisica Universitaria** (dal Livello 0 propedeutico al Livello 4 avanzato e applicato). Ogni corso è autonomo, approfondito dal punto di vista matematico e fisico, e dotato di:
- **Dispense teoriche approfondite** (`docs/`) con derivazioni complete in LaTeX, diagrammi concettuali, tabelle comparative ed esempi svolti.
- **Raccolta di 15 problemi d'esame svolti** (`exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md`) con soluzioni passo-passo nascoste in `<details>`.
- **Laboratorio di Fisica Computazionale** (`labs/`) in Python.
- **Study Guide in PDF** compilata da sorgente LaTeX (`src_pdf/study_guide.tex`).

---

## 🗺️ Roadmap di Studio (Livelli 0 → 4)

```mermaid
flowchart TD
    L0["Livello 0: Matematica per la Fisica<br/>Analisi 1/2, Analisi Vettoriale, ODE/PDE, Fourier, Tensori"]
    L1["Livello 1: Fisica Classica<br/>Meccanica, Fluidi, Termodinamica, Elettromagnetismo, Ottica"]
    L2["Livello 2: Meccanica Analitica & Relatività<br/>Lagrange, Noether, Hamilton, Caos, Relatività Ristretta"]
    L3["Livello 3: Meccanica Quantistica & Statistica<br/>Schrödinger, Dirac, Spin, Entanglement, Ensemble, FD/BE"]
    L4A["Livello 4A: Fisica Moderna Avanzata<br/>Materia Condensata, Particelle/QFT, Relatività Generale"]
    L4B["Livello 4B: Fisica Applicata & Ingegneria<br/>Fotonica, Laser, Semiconduttori, Plasmi, Fisica Medica"]

    L0 --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4A
    L3 --> L4B
```

---

## 📚 Indice Completo dei 5 Corsi

| # | Livello | Corso | Dispense & Hub | Esame Svolto (15 esercizi) | Study Guide PDF |
| :-: | :-: | :--- | :--- | :--- | :--- |
| **01** | 0 → 1 | **Matematica per la Fisica e Fisica Classica** | [Apri Corso 01](./01_MATH_AND_CLASSICAL_PHYSICS/README.md) | [Esame Svolto 01](./01_MATH_AND_CLASSICAL_PHYSICS/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) | [01_MATH_AND_CLASSICAL_PHYSICS_Study_Guide.pdf](./01_MATH_AND_CLASSICAL_PHYSICS/01_MATH_AND_CLASSICAL_PHYSICS_Study_Guide.pdf) |
| **02** | 2 | **Meccanica Analitica e Relatività Ristretta** | [Apri Corso 02](./02_ANALYTICAL_MECHANICS_AND_RELATIVITY/README.md) | [Esame Svolto 02](./02_ANALYTICAL_MECHANICS_AND_RELATIVITY/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) | [02_ANALYTICAL_AND_RELATIVITY_Study_Guide.pdf](./02_ANALYTICAL_MECHANICS_AND_RELATIVITY/02_ANALYTICAL_AND_RELATIVITY_Study_Guide.pdf) |
| **03** | 3 | **Meccanica Quantistica e Meccanica Statistica** | [Apri Corso 03](./03_QUANTUM_AND_STATISTICAL_MECHANICS/README.md) | [Esame Svolto 03](./03_QUANTUM_AND_STATISTICAL_MECHANICS/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) | [03_QUANTUM_AND_STATISTICAL_Study_Guide.pdf](./03_QUANTUM_AND_STATISTICAL_MECHANICS/03_QUANTUM_AND_STATISTICAL_Study_Guide.pdf) |
| **04** | 4A | **Fisica Moderna: Materia Condensata, Particelle e Relatività Generale** | [Apri Corso 04](./04_MODERN_PHYSICS_CONDENSED_PARTICLES_GR/README.md) | [Esame Svolto 04](./04_MODERN_PHYSICS_CONDENSED_PARTICLES_GR/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) | [04_MODERN_PHYSICS_Study_Guide.pdf](./04_MODERN_PHYSICS_CONDENSED_PARTICLES_GR/04_MODERN_PHYSICS_Study_Guide.pdf) |
| **05** | 4B | **Fisica Applicata e Ingegneria Fisica** | [Apri Corso 05](./05_APPLIED_PHYSICS_AND_ENGINEERING/README.md) | [Esame Svolto 05](./05_APPLIED_PHYSICS_AND_ENGINEERING/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) | [05_APPLIED_PHYSICS_ENGINEERING_Study_Guide.pdf](./05_APPLIED_PHYSICS_AND_ENGINEERING/05_APPLIED_PHYSICS_ENGINEERING_Study_Guide.pdf) |

---

## 🎯 Obiettivi Didattici per Livello

### Livello 0 & 1 — Fondamenti Matematici e Fisica Classica (`01_MATH_AND_CLASSICAL_PHYSICS`)
- Padroneggiare il calcolo differenziale e integrale multivariato, gli operatori differenziali ($\nabla f$, $\nabla\cdot\mathbf{F}$, $\nabla\times\mathbf{F}$), i teoremi di Gauss e Stokes, le equazioni differenziali (ODE/PDE), le trasformate di Fourier e Laplace e l'algebra tensoriale.
- Risolvere problemi di meccanica newtoniana, sistemi non inerziali (Coriolis), corpo rigido, gravitazione, oscillazioni, onde, fluidodinamica (Bernoulli), termodinamica (4 principi, entropia, Carnot, potenziali), elettromagnetismo (**4 Equazioni di Maxwell**, Poynting) e ottica (geometrica e ondulatoria).

### Livello 2 — Meccanica Analitica e Relatività Ristretta (`02_ANALYTICAL_MECHANICS_AND_RELATIVITY`)
- Riformulare la meccanica tramite il principio variazionale di Hamilton, le equazioni di Eulero-Lagrange, il **Teorema di Noether**, il formalismo hamiltoniano, lo spazio delle fasi, il teorema di Liouville, le parentesi di Poisson e la teoria del caos.
- Comprendere la struttura dello spaziotempo di Minkowski, le trasformazioni di Lorentz, i quadrivettori e la dinamica relativistica $E^2 = (pc)^2 + (mc^2)^2$.

### Livello 3 — Meccanica Quantistica e Statistica (`03_QUANTUM_AND_STATISTICAL_MECHANICS`)
- Padroneggiare l'equazione di Schrödinger, il **formalismo di Dirac** (bra-ket, operatori hermitiani, commutatori), l'oscillatore armonico, l'atomo di idrogeno, lo spin $1/2$, la teoria delle perturbazioni, le particelle identiche e le disuguaglianze di Bell.
- Derivare la termodinamica dal microscopico tramite l'entropia di Boltzmann $S = k_B \ln\Omega$, gli ensemble (microcanonico, canonico, gran canonico) e le statistiche quantistiche di **Fermi-Dirac** e **Bose-Einstein**.

### Livello 4 — Frontiere della Fisica Teorica e Applicata (`04` & `05`)
- Esplorare fisica dello stato solido, fisica delle particelle/Modello Standard, Relatività Generale (`04`), e applicazioni tecnologiche e ingegneristiche (`05`).

---

## 🌐 Risorse Gratuite Top per Studiare Fisica

| Risorsa | Autore / Istituzione | Livello | Descrizione e Link |
| :--- | :--- | :---: | :--- |
| **The Feynman Lectures on Physics** | R. Feynman, R. Leighton, M. Sands (Caltech) | 1 → 3 | I 3 leggendari volumi (Meccanica/Termodinamica, Elettromagnetismo, Meccanica Quantistica) leggibili gratuitamente online: https://www.feynmanlectures.caltech.edu/ |
| **MIT OpenCourseWare (8.01 – 8.04)** | MIT | 1 → 3 | Lezioni video, appunti e problem sets dei corsi fondamentali: Classical Mechanics (8.01), Electricity & Magnetism (8.02), Vibrations & Waves (8.03), Quantum Physics I (8.04): https://ocw.mit.edu/courses/physics/ |
| **The Theoretical Minimum** | Leonard Susskind (Stanford) | 2 → 4 | Serie di corsi e lezioni video rigorose ma accessibili su Meccanica Classica/Analitica, Meccanica Quantistica, Relatività Ristretta/Generale, Meccanica Statistica e QFT: https://theoreticalminimum.com/ |
| **OpenStax University Physics (Vol. 1–3)** | Rice University | 0 → 2 | Manuale universitario completo peer-reviewed, ricco di esempi svolti ed esercizi graduati, scaricabile gratuitamente in PDF/web: https://openstax.org/subjects/science |
| **So You Want to Learn Physics** | Susan Rigetti | 0 → 4 | La guida autodidatta più celebre al mondo per costruire un curriculum universitario e graduate completo di Fisica con libri di testo consigliati passo per passo: https://www.susanrigetti.com/physics |
