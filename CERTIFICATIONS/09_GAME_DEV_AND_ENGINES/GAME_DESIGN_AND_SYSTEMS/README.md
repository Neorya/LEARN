# Game Design & Game System Design — Percorso Completo

Benvenuto nel manuale completo e autosufficiente di **Game Design & Game System Design**. Questo percorso di livello universitario/professionale copre l'intera disciplina della progettazione videoludica: dalla teoria formale dell'esperienza di gioco (MDA, Flow, Game Feel) fino al bilanciamento matematico dei sistemi, all'architettura dei livelli, alla narrativa interattiva e ai processi produttivi di prototipazione e playtesting.

---

## Obiettivi Formativi e Competenze Acquisite

Al termine di questo percorso sarai in grado di:

1. **Decostruire e progettare esperienze di gioco** usando il framework **MDA** (*Mechanics, Dynamics, Aesthetics*), progettare **Core Gameplay Loop** (Micro, Meso, Macro) e calibrare la curva di difficoltà lungo il **Flow Channel**.
2. **Ingegnerizzare il Game Feel e il Juice** intervenendo su frame data, input buffering, coyote time, fisica del salto asimmetrica, hitstop, camera design e feedback audiovisivo reattivo.
3. **Modellare e bilanciare sistemi matematici ed economie** tramite il paradigma *Faucets & Sinks*, curve di progressione XP, modelli di danno/armatura (EHP, TTK, DPS) e sistemi RNG equi (PRD, Pity Timer, simulazioni Monte Carlo).
4. **Progettare livelli e architetture spaziali leggibili** applicando *Greyboxing*, *Leading Lines*, *Landmarks*, *Sightlines*, pacing a cicli tensione-rilascio, *Kishōtenketsu*, *Environmental Storytelling* e *Invisible Tutorial*.
5. **Gestire il ciclo iterativo di produzione** redigendo *One-Page Design Document* e *GDD* vivi, costruendo prototipi cartacei e digitali, conducendo *Blind Playtest* rigorosi e interpretando telemetria e funnel di ritenzione.

---

## Struttura del Percorso

| Modulo | Titolo | Argomenti Principali | Link |
| :--- | :--- | :--- | :--- |
| **Cap. 01** | Fondamenti: MDA, Core Loop e Flow | MDA Framework, 8 Estetiche, Micro/Meso/Macro Loop, Flow Channel, DDA, Bartle & Quantic Foundry, Meaningful Choices | [01_fondamenti_mda_core_loop_flow.md](./docs/01_fondamenti_mda_core_loop_flow.md) |
| **Cap. 02** | Game Feel, Juice, Controlli e Feedback | Pilastri di Swink, Frame Data, Input Buffer, Coyote Time, Fisica del Salto, Hitstop, Screen Shake, Camera Design | [02_game_feel_juice_controlli_feedback.md](./docs/02_game_feel_juice_controlli_feedback.md) |
| **Cap. 03** | System Design, Balancing ed Economia | Faucets & Sinks, Machinations, Curve XP, DPS/TTK/EHP, Rendimenti Decrescenti, RNG, PRD, Pity Timer, Monte Carlo | [03_system_design_balancing_economia_matematica.md](./docs/03_system_design_balancing_economia_matematica.md) |
| **Cap. 04** | Level Design, Pacing, Narrativa e Onboarding | Greyboxing, Metriche di Scala, Leading Lines, Kishōtenketsu, Curva di Pacing, Environmental Storytelling, Diegetic UI, Onboarding | [04_level_design_spazio_pacing_narrativa_onboarding.md](./docs/04_level_design_spazio_pacing_narrativa_onboarding.md) |
| **Cap. 05** | Documentazione (GDD), Prototipazione e Playtesting | Design Pillars, One-Page Design, GDD Vivo, Paper & Digital Prototyping, Vertical Slice, Blind Playtest, Telemetria & Funnel | [05_documentazione_gdd_prototipazione_playtesting.md](./docs/05_documentazione_gdd_prototipazione_playtesting.md) |

---

## Laboratori Pratici (*Learn by Doing*)

| Lab | Titolo | Focus Operativo | Link |
| :--- | :--- | :--- | :--- |
| **Lab 01** | Bilanciamento Economico e Simulatore Matematico in Python | Modellazione Faucets & Sinks, curve XP, formule EHP/TTK e simulazione Monte Carlo per Loot Table con Pity Timer | [lab01_bilanciamento_economia_simulatore_python](./labs/lab01_bilanciamento_economia_simulatore_python/README.md) |
| **Lab 02** | One-Page GDD, Level Design Blueprint e Protocollo Playtest | Redazione One-Page Design, layout top-down con Kishōtenketsu e Pacing Chart, script di Blind Playtest e analisi metriche | [lab02_one_page_gdd_greybox_level_design_playtest](./labs/lab02_one_page_gdd_greybox_level_design_playtest/README.md) |

---

## Verifica e Guida PDF

- **Mock Exam (18 Scenari con Soluzioni Dettagliate):** [MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Study Guide Compilata in PDF:** [GAME_DESIGN_AND_SYSTEMS_Study_Guide.pdf](./GAME_DESIGN_AND_SYSTEMS_Study_Guide.pdf)
- **Sorgente LaTeX della Guida:** [src_pdf/study_guide.tex](./src_pdf/study_guide.tex)
