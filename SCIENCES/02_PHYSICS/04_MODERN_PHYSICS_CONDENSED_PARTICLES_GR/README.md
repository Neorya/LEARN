# 04 — Fisica Moderna: Materia Condensata, Particelle, QFT e Relatività Generale

Corso universitario avanzato e autosufficiente dedicato ai tre grandi pilastri della fisica moderna contemporanea: la **Fisica della Materia Condensata e dello Stato Solido**, la **Fisica Nucleare, delle Particelle e Introduzione alla Teoria Quantistica dei Campi (QFT)**, e la **Relatività Generale, Astrofisica e Cosmologia**.

Ogni capitolo combina derivazioni matematiche rigorose, interpretazione fisica, diagrammi architetturali, tabelle comparative e collegamenti diretti con l'**Ingegneria Embedded/IoT** e la **Computer Graphics**.

---

## Mappa del Corso

```mermaid
graph TD
    A[04 - Fisica Moderna] --> B[Modulo 1: Stato Solido e Fononi]
    A --> C[Modulo 2: Bande, Semiconduttori, Magnetismo e BCS]
    A --> D[Modulo 3: Fisica Nucleare, Modello Standard e QFT]
    A --> E[Modulo 4: Relatività Generale, Astrofisica e Cosmologia]
    A --> F[Esame ed Esercizi Svolti]
    A --> G[Laboratorio Python di Simulazione]
    A --> H[Study Guide PDF]
```

---

## Indice dei Contenuti

| Risorsa | Descrizione | Link |
| :--- | :--- | :--- |
| **Capitolo 1** | Reticoli di Bravais, spazio reciproco, zone di Brillouin, diffrazione di Bragg/Laue, dinamica reticolare e fononi (Einstein e Debye). | [docs/01_STATO_SOLIDO_RETICOLI_E_FONONI.md](./docs/01_STATO_SOLIDO_RETICOLI_E_FONONI.md) |
| **Capitolo 2** | Modelli di Drude e Sommerfeld, teorema di Bloch, teoria delle bande, semiconduttori intrinseci e drogati, magnetismo (Ising/Heisenberg) e superconduttività BCS. | [docs/02_BANDE_SEMICONDUTTORI_MAGNETISMO_BCS.md](./docs/02_BANDE_SEMICONDUTTORI_MAGNETISMO_BCS.md) |
| **Capitolo 3** | Struttura nucleare, formula di Bethe-Weizsäcker, decadimenti $\alpha,\beta,\gamma$, fissione e fusione, Modello Standard, introduzione alla QFT, QED, QCD e diagrammi di Feynman. | [docs/03_FISICA_NUCLEARE_PARTICELLE_E_QFT.md](./docs/03_FISICA_NUCLEARE_PARTICELLE_E_QFT.md) |
| **Capitolo 4** | Principio di equivalenza, geometria differenziale, tensori di Riemann/Ricci, equazioni di Einstein, buchi neri di Schwarzschild e Kerr, onde gravitazionali, evoluzione stellare e cosmologia $\Lambda\text{CDM}$. | [docs/04_RELATIVITA_GENERALE_ASTROFISICA_COSMOLOGIA.md](./docs/04_RELATIVITA_GENERALE_ASTROFISICA_COSMOLOGIA.md) |
| **Esame** | 15 esercizi e problemi d'esame universitari con soluzioni passo-passo espandibili. | [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](./exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) |
| **Laboratorio** | Simulazione numerica in Python: bande elettroniche 1D, dispersione fononica biatomica e precessione geodetica in metrica di Schwarzschild (RK4). | [labs/lab01_simulazione/README.md](./labs/lab01_simulazione/README.md) |
| **Dispensa PDF** | Guida allo studio compatta e stampabile compilata da LaTeX (`src_pdf/study_guide.tex`). | [04_MODERN_PHYSICS_Study_Guide.pdf](./04_MODERN_PHYSICS_Study_Guide.pdf) |

---

## Prerequisiti Consigliati

- Analisi matematica multivariata, analisi di Fourier, equazioni differenziali ordinarie e alle derivate parziali.
- Meccanica analitica (Lagrangiana e Hamiltoniana) e Relatività Ristretta (quadrivettori, metrica di Minkowski).
- Meccanica Quantistica (equazione di Schrödinger, momento angolare, spin, teoria delle perturbazioni) e Meccanica Statistica (distribuzioni di Fermi-Dirac e Bose-Einstein).

---

## Obiettivi di Apprendimento

1. **Analizzare la struttura cristallina** tramite spazio reciproco, zone di Brillouin e spettri di diffrazione a raggi X.
2. **Modellare le proprietà elettroniche, magnetiche e superconduttive** dei solidi a partire dal teorema di Bloch e dalle statistiche quantistiche.
3. **Descrivere interazioni nucleari e subnucleari** nel linguaggio del Modello Standard, delle simmetrie di gauge e dei diagrammi di Feynman.
4. **Applicare la geometria differenziale alla gravitazione** per studiare buchi neri, onde gravitazionali ed espansione cosmologica $\Lambda\text{CDM}$.
5. **Collegare i principi fondamentali alle tecnologie moderne**, dall'elettronica rad-hard e GPS fino al geodesic ray-marching in Computer Graphics.

---

<!-- UNIVERSITY_LECTURES_START -->
## Lezioni Universitarie (Dispense LaTeX->PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 1 — Fisica dello Stato Solido: Reticoli Cristallini, Spazio Reciproco e Fononi | [MD](./docs/01_STATO_SOLIDO_RETICOLI_E_FONONI.md) | [Dispensa PDF](./lezioni/01_STATO_SOLIDO_RETICOLI_E_FONONI/dispensa_01_STATO_SOLIDO_RETICOLI_E_FONONI.pdf) | [Slide PDF](./lezioni/01_STATO_SOLIDO_RETICOLI_E_FONONI/slide_01_STATO_SOLIDO_RETICOLI_E_FONONI.pdf) |
| **02** | Capitolo 2 — Bande Elettroniche, Semiconduttori, Magnetismo e Superconduttività BCS | [MD](./docs/02_BANDE_SEMICONDUTTORI_MAGNETISMO_BCS.md) | [Dispensa PDF](./lezioni/02_BANDE_SEMICONDUTTORI_MAGNETISMO_BCS/dispensa_02_BANDE_SEMICONDUTTORI_MAGNETISMO_BCS.pdf) | [Slide PDF](./lezioni/02_BANDE_SEMICONDUTTORI_MAGNETISMO_BCS/slide_02_BANDE_SEMICONDUTTORI_MAGNETISMO_BCS.pdf) |
| **03** | Capitolo 3 — Fisica Nucleare, Modello Standard e Introduzione alla QFT | [MD](./docs/03_FISICA_NUCLEARE_PARTICELLE_E_QFT.md) | [Dispensa PDF](./lezioni/03_FISICA_NUCLEARE_PARTICELLE_E_QFT/dispensa_03_FISICA_NUCLEARE_PARTICELLE_E_QFT.pdf) | [Slide PDF](./lezioni/03_FISICA_NUCLEARE_PARTICELLE_E_QFT/slide_03_FISICA_NUCLEARE_PARTICELLE_E_QFT.pdf) |
| **04** | Capitolo 4 — Relatività Generale, Astrofisica e Cosmologia | [MD](./docs/04_RELATIVITA_GENERALE_ASTROFISICA_COSMOLOGIA.md) | [Dispensa PDF](./lezioni/04_RELATIVITA_GENERALE_ASTROFISICA_COSMOLOGIA/dispensa_04_RELATIVITA_GENERALE_ASTROFISICA_COSMOLOGIA.pdf) | [Slide PDF](./lezioni/04_RELATIVITA_GENERALE_ASTROFISICA_COSMOLOGIA/slide_04_RELATIVITA_GENERALE_ASTROFISICA_COSMOLOGIA.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
