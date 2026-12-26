# Corso 02 — Chimica Organica

Corso universitario completo e autosufficiente (Livello 2) che copre struttura, nomenclatura IUPAC, risonanza, stereochimica, meccanismi di reazione ($S_N1, S_N2, E1, E2$, addizioni elettrofile, radicaliche), aromaticità e SEAr, chimica del carbonile, enolati, ammine, analisi retrosintetica, reazioni di cross-coupling al palladio e spettroscopia organica (IR, MS, $^1\text{H}$ e $^{13}\text{C}$ NMR).

> **Study Guide PDF stampabile:** [02_ORGANIC_CHEMISTRY_Study_Guide.pdf](02_ORGANIC_CHEMISTRY_Study_Guide.pdf)
> **Ritorna all'Hub Chimica:** [../README.md](../README.md)

---

## Mappa del Corso

```mermaid
flowchart LR
    O1["01. Gruppi Funzionali,\nIUPAC, Risonanza,\nStereochimica"] --> O2["02. Meccanismi\nSN1/SN2/E1/E2,\nAlcheni, Radicali"]
    O2 --> O3["03. Aromaticità (Hückel)\ne Sostituzione Elettrofila\nAromatica (SEAr)"]
    O3 --> O4["04. Carbonile, Enolati,\nAmmine, Retrosintesi,\nSuzuki & Heck"]
    O4 --> O5["05. Spettroscopia\nIR, MS, 1H-NMR,\n13C-NMR"]
    O5 --> EX["Esame ed Esercizi\n15 Problemi Svolti"]
    O5 --> LAB["Lab 01 Python\nAnalizzatore IHD, MS & NMR"]
```

---

## Capitoli Teorici (`docs/`)

1. **[01 — Gruppi Funzionali, Nomenclatura IUPAC, Risonanza e Stereochimica](docs/01_STRUTTURA_IUPAC_RISONANZA_STEREOCHIMICA.md)**
   - Tavola di priorità IUPAC dei gruppi funzionali, effetti induttivi e mesomerici (risonanza), acidità organica ($pK_a$ e regola ARIO).
   - Chiralità, regole di Cahn-Ingold-Prelog ($R/S$, $E/Z$), enantiomeri, diastereoisomeri, composti *meso*, proiezioni di Fischer.
   - Analisi conformazionale del cicloesano (sedia, assiale/equatoriale, interazioni 1,3-diassiali).
2. **[02 — Sostituzione Nucleofila, Eliminazione, Addizione Elettrofila e Radicali](docs/02_SOSTITUZIONE_ELIMINAZIONE_ADDIZIONE_RADICALI.md)**
   - Meccanismi, stereochimica, cinetica e competizione $S_N2$ vs $S_N1$ vs $E2$ vs $E1$ (regola di Zaitsev vs Hofmann, trasposizioni carbocationiche).
   - Addizioni elettrofile su alcheni e alchini: regola di Markovnikov, idroborazione-ossidazione (anti-Markovnikov, *syn*), ossimercuriazione, alogenazione (*anti*), ozonolisi.
   - Reazioni radicaliche: alogenazione di alcani (selettività $\text{Br}_2$ vs $\text{Cl}_2$), addizione radicalica di $\text{HBr}$ con perossidi.
3. **[03 — Aromaticità, Regola di Hückel e Sostituzione Elettrofila Aromatica (SEAr)](docs/03_AROMATICITA_HUCKEL_SEAR.md)**
   - Criteri di aromaticità, regola di Hückel ($4n+2$ elettroni $\pi$), antiaromaticità ($4n$), eterocicli aromatici (piridina, pirrolo, furano).
   - Meccanismo SEAr (intermedio arenio/Wheland): nitrazione, solfonazione, alogenazione, alchilazione e acilazione di Friedel-Crafts.
   - Effetti orientanti e attivanti/disattivanti (*orto/para* vs *meta*, eccezione degli alogeni), strategie di sintesi polisostituita.
4. **[04 — Chimica del Carbonile, Enolati, Ammine, Retrosintesi e Cross-Coupling](docs/04_CARBONILE_ENOLATI_AMMINE_RETROSINTESI_CROSS_COUPLING.md)**
   - Aldeidi e chetoni: addizione nucleofila, acetali, immine/enammine, reattivi di Grignard, reazione di Wittig, riduzioni ($\text{NaBH}_4$, $\text{LiAlH}_4$).
   - Derivati degli acidi carbossilici: scala di reattività ($\text{RCOCl} > \text{anidridi} > \text{esteri} > \text{ammidi}$), sostituzione nucleofila acilica, esterificazione di Fischer, saponificazione.
   - Chimica degli enolati: condensazione aldolica, condensazione di Claisen, sintesi malonica e acetoacetica, addizione di Michael.
   - Ammine (basicità, amminazione riduttiva, sali di diazonio), analisi retrosintetica (sintoni ed equivalenti sintetici), cross-coupling al Pd (Suzuki-Miyaura, Heck).
5. **[05 — Spettroscopia Organica: IR, Spettrometria di Massa, $^1\text{H}$ e $^{13}\text{C}$ NMR](docs/05_SPETTROSCOPIA_IR_MS_NMR.md)**
   - Indice di deficienza di idrogeno (IHD / gradi di insaturazione).
   - Spettroscopia Infrarossa (IR): bande diagnostiche ($\text{O-H}, \text{N-H}, \text{C=O}, \text{C}\equiv\text{N}$).
   - Spettrometria di Massa (MS): ione molecolare $M^{+\bullet}$, picco base, cluster isotopici ($\text{Cl}, \text{Br}$), regola dell'azoto, frammentazioni ($\alpha$-cleavage, McLafferty).
   - Risonanza Magnetica Nucleare ($^1\text{H}$ e $^{13}\text{C}$ NMR): chemical shift ($\delta$), integrazione, molteplicità ($n+1$), costanti di accoppiamento $J$, DEPT.

---

## Pratica, Esame e Laboratorio

- **Preparazione all'Esame:** [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) — 15 problemi d'esame universitario (stereochimica, meccanismi, sintesi multistadio, determinazione strutturale NMR/IR/MS).
- **Laboratorio Computazionale:** [labs/lab01_simulazione/README.md](labs/lab01_simulazione/README.md) — Script Python per calcolare l'IHD, simulare i multipletti $^1\text{H}$ NMR (triangolo di Pascal) e prevedere i pattern isotopici di massa ($\text{Cl}/\text{Br}$).
- **Sorgente LaTeX della Guida:** [src_pdf/study_guide.tex](src_pdf/study_guide.tex)
