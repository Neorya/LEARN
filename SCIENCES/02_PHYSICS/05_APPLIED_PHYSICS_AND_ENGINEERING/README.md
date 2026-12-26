# 05 — Fisica Applicata e Ingegneria

Corso universitario multidisciplinare e autosufficiente dedicato ai ponti diretti tra la fisica fondamentale e l'ingegneria moderna: **Elettronica e Fisica dei Semiconduttori**, **Fluidodinamica (CFD), Aerodinamica e Meccanica dei Continui**, **Fisica Computazionale e Simulazione Numerica**, **Teoria del Controllo, Meccatronica e Robotica**, **Fotonica e Laser**, **Acustica & DSP (FFT)** e **Biofisica / Fisica Medica**.

Ogni capitolo include equazioni rigorose, schemi architetturali, diagrammi Mermaid, tabelle comparative e connessioni pratiche con **Embedded/IoT** e **Computer Graphics**.

---

## Mappa del Corso

```mermaid
graph TD
    A[05 - Fisica Applicata e Ingegneria] --> B[Modulo 1: Elettronica & Semiconduttori]
    A --> C[Modulo 2: CFD, Aerodinamica & Meccanica dei Continui]
    A --> D[Modulo 3: Fisica Computazionale, FEM & Monte Carlo]
    A --> E[Modulo 4: Controllo, PID, Kalman, Fotonica, DSP & Biofisica]
    A --> F[Esame ed Esercizi Svolti]
    A --> G[Laboratorio Python: PID + RK4 + Kalman + FFT]
    A --> H[Study Guide PDF]
```

---

## Indice dei Contenuti

| Risorsa | Descrizione | Link |
| :--- | :--- | :--- |
| **Capitolo 1** | Giunzione p-n, diodi, transistor BJT e MOSFET, porte logiche CMOS, amplificatori operazionali, elettronica digitale e RF (linee di trasmissione, carta di Smith, parametri S). | [docs/01_ELETTRONICA_E_FISICA_SEMICONDUTTORI.md](./docs/01_ELETTRONICA_E_FISICA_SEMICONDUTTORI.md) |
| **Capitolo 2** | Meccanica dei continui (tensori di stress/strain, legge di Hooke generalizzata, Von Mises), fluidodinamica (Navier-Stokes, Reynolds, strato limite, turbolenza) e aerodinamica (portanza, Kutta-Joukowski). | [docs/02_FLUIDODINAMICA_CFD_E_MECCANICA_CONTINUI.md](./docs/02_FLUIDODINAMICA_CFD_E_MECCANICA_CONTINUI.md) |
| **Capitolo 3** | Integrazione ODE (Runge-Kutta RK4, Velocity Verlet), Differenze Finite (FDM), Metodo agli Elementi Finiti (FEM — formulazione debole di Galerkin) e Metodi Monte Carlo (Metropolis-Hastings). | [docs/03_FISICA_COMPUTAZIONALE_SIMULAZIONE_NUMERICA.md](./docs/03_FISICA_COMPUTAZIONALE_SIMULAZIONE_NUMERICA.md) |
| **Capitolo 4** | Teoria del controllo (Laplace, PID, Spazio di Stato, Filtro di Kalman), Fotonica e Laser (cavità, fibre, radiometria), Acustica & DSP (FFT, filtri) e Biofisica/Fisica Medica (MRI, TAC, PET, Radioterapia). | [docs/04_CONTROLLO_MECCATRONICA_FOTONICA_DSP_BIOFISICA.md](./docs/04_CONTROLLO_MECCATRONICA_FOTONICA_DSP_BIOFISICA.md) |
| **Esame** | 15 esercizi e problemi d'esame universitari con soluzioni passo-passo espandibili. | [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](./exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) |
| **Laboratorio** | Simulazione completa in Python: controllo PID integrato con RK4, stima dello stato rumoroso via Filtro di Kalman 1D e analisi spettrale FFT. | [labs/lab01_simulazione/README.md](./labs/lab01_simulazione/README.md) |
| **Dispensa PDF** | Guida allo studio compatta e stampabile compilata da LaTeX (`src_pdf/study_guide.tex`). | [05_APPLIED_PHYSICS_ENGINEERING_Study_Guide.pdf](./05_APPLIED_PHYSICS_ENGINEERING_Study_Guide.pdf) |

---

## Obiettivi di Apprendimento

1. **Analizzare e progettare dispositivi e circuiti elettronici** dalla fisica della giunzione p-n fino a CMOS, Op-Amp e linee RF.
2. **Formulare e interpretare i modelli del continuo** (elasticità lineare 3D e fluido-dinamica Navier-Stokes) in ambito aerodinamico e strutturale.
3. **Implementare metodi numerici affidabili** (RK4, Velocity Verlet, FDM, FEM, Monte Carlo) controllandone stabilità e convergenza.
4. **Progettare sistemi di controllo in retroazione** (PID, spazio di stato, Filtro di Kalman) e analizzare segnali tramite FFT.
5. **Comprendere la fisica dei laser, delle fibre ottiche e delle principali tecnologie di diagnostica medica** (MRI, TAC, PET, Radioterapia).

---

<!-- UNIVERSITY_LECTURES_START -->
## Lezioni Universitarie (Dispense LaTeX->PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 1 — Elettronica e Fisica dei Semiconduttori | [MD](./docs/01_ELETTRONICA_E_FISICA_SEMICONDUTTORI.md) | [Dispensa PDF](./lezioni/01_ELETTRONICA_E_FISICA_SEMICONDUTTORI/dispensa_01_ELETTRONICA_E_FISICA_SEMICONDUTTORI.pdf) | [Slide PDF](./lezioni/01_ELETTRONICA_E_FISICA_SEMICONDUTTORI/slide_01_ELETTRONICA_E_FISICA_SEMICONDUTTORI.pdf) |
| **02** | Capitolo 2 — Fluidodinamica (CFD), Aerodinamica e Meccanica dei Continui | [MD](./docs/02_FLUIDODINAMICA_CFD_E_MECCANICA_CONTINUI.md) | [Dispensa PDF](./lezioni/02_FLUIDODINAMICA_CFD_E_MECCANICA_CONTINUI/dispensa_02_FLUIDODINAMICA_CFD_E_MECCANICA_CONTINUI.pdf) | [Slide PDF](./lezioni/02_FLUIDODINAMICA_CFD_E_MECCANICA_CONTINUI/slide_02_FLUIDODINAMICA_CFD_E_MECCANICA_CONTINUI.pdf) |
| **03** | Capitolo 3 — Fisica Computazionale e Simulazione Numerica | [MD](./docs/03_FISICA_COMPUTAZIONALE_SIMULAZIONE_NUMERICA.md) | [Dispensa PDF](./lezioni/03_FISICA_COMPUTAZIONALE_SIMULAZIONE_NUMERICA/dispensa_03_FISICA_COMPUTAZIONALE_SIMULAZIONE_NUMERICA.pdf) | [Slide PDF](./lezioni/03_FISICA_COMPUTAZIONALE_SIMULAZIONE_NUMERICA/slide_03_FISICA_COMPUTAZIONALE_SIMULAZIONE_NUMERICA.pdf) |
| **04** | Capitolo 4 — Controllo, Meccatronica, Fotonica, Acustica/DSP e Biofisica | [MD](./docs/04_CONTROLLO_MECCATRONICA_FOTONICA_DSP_BIOFISICA.md) | [Dispensa PDF](./lezioni/04_CONTROLLO_MECCATRONICA_FOTONICA_DSP_BIOFISICA/dispensa_04_CONTROLLO_MECCATRONICA_FOTONICA_DSP_BIOFISICA.pdf) | [Slide PDF](./lezioni/04_CONTROLLO_MECCATRONICA_FOTONICA_DSP_BIOFISICA/slide_04_CONTROLLO_MECCATRONICA_FOTONICA_DSP_BIOFISICA.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
