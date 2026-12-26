# Corso 03 — Chimica Inorganica Avanzata

Corso universitario completo e autosufficiente (Livello 3) dedicato alla chimica inorganica moderna: simmetria molecolare e teoria dei gruppi, chimica di coordinazione (CFT, LFT, serie spettrochimica, magnetismo, colore e cinetica di sostituzione), stato solido e teoria delle bande, chimica organometallica (regola dei 18 elettroni, catalisi omogenea) e bioinorganica.

> **Study Guide PDF stampabile:** [03_ADVANCED_INORGANIC_Study_Guide.pdf](03_ADVANCED_INORGANIC_Study_Guide.pdf)
> **Ritorna all'Hub Chimica:** [../README.md](../README.md)

---

## Mappa del Corso

```mermaid
flowchart LR
    I1["01. Simmetria Molecolare\ne Teoria dei Gruppi"] --> I2["02. Chimica di Coordinazione\nCFT, LFT, Magnetismo,\nSostituzione"]
    I2 --> I3["03. Stato Solido\nReticoli, Difetti,\nTeoria delle Bande"]
    I2 --> I4["04. Organometallica (18 e-),\nWilkinson, Ziegler-Natta\ne Bioinorganica"]
    I3 --> EX["Esame ed Esercizi\n15 Problemi Svolti"]
    I4 --> EX
    I4 --> LAB["Lab 01 Python\nCalcolatore CFSE, Spin & 18 e-"]
```

---

## Capitoli Teorici (`docs/`)

1. **[01 — Simmetria Molecolare e Teoria dei Gruppi](docs/01_SIMMETRIA_MOLECOLARE_TEORIA_DEI_GRUPPI.md)**
   - Elementi e operazioni di simmetria ($E, C_n, \sigma_h/\sigma_v/\sigma_d, i, S_n$).
   - Flowchart di assegnazione dei gruppi puntuali ($C_{nv}, D_{nh}, T_d, O_h, C_{2v}, D_{3h}$, ecc.).
   - Tavole dei caratteri, rappresentazioni riducibili e irriducibili, formula di riduzione, chiralità e polarità per simmetria, attività IR e Raman dei modi vibrazionali.
2. **[02 — Chimica di Coordinazione: CFT, LFT, Colore, Magnetismo e Sostituzione](docs/02_CHIMICA_DI_COORDINAZIONE_CFT_LFT_MAGNETISMO.md)**
   - Nomenclatura, numero di coordinazione, isomerie (geometrica *cis/trans*, *fac/mer*, ottica $\Delta/\Lambda$, di legame).
   - Teoria del Campo Cristallino (CFT): splitting ottaedrico ($\Delta_o$, $t_{2g}$ vs $e_g$), tetraedrico ($\Delta_t = \tfrac{4}{9}\Delta_o$) e planare quadrato.
   - Alto spin vs basso spin, calcolo della CFSE, serie spettrochimica, effetto Jahn-Teller ($d^9$, $d^4$ HS), Teoria del Campo dei Leganti (LFT, donatori $\pi$ e accettori $\pi$).
   - Spettroscopia elettronica (regole di selezione di spin e di Laporte), momento magnetico di solo spin ($\mu_{\text{so}} = \sqrt{n(n+2)}\ \mu_B$), meccanismi di sostituzione ($I_d, I_a$, effetto *trans*).
3. **[03 — Chimica dello Stato Solido: Reticoli, Difetti e Teoria delle Bande](docs/03_STATO_SOLIDO_RETICOLI_DIFETTI_TEORIA_BANDE.md)**
   - Reticoli di Bravais, impacchettamento compatto (*hcp*, *ccp/fcc*, *bcc*), siti tetraedrici e ottaedrici, strutture ioniche ($\text{NaCl}$, $\text{CsCl}$, blenda $\text{ZnS}$, fluorite $\text{CaF}_2$, perovskite $\text{ABO}_3$).
   - Difetti cristallini puntuali: difetti di Schottky e Frenkel, centri $F$, composti non stechiometrici.
   - Teoria delle bande: banda di valenza, banda di conduzione, *band gap* ($E_g$), metalli, isolanti, semiconduttori intrinseci ed estrinseci (drogaggio di tipo $n$ e $p$, giunzione $p\text{-}n$).
4. **[04 — Chimica Organometallica, Catalisi e Bioinorganica](docs/04_CHIMICA_ORGANOMETALLICA_CATALISI_BIOINORGANICA.md)**
   - Regola dei 18 elettroni (metodo neutro e metodo ionico), apticità ($\eta^n$), retrodonazione $\pi$ nei metallocarbonili ($\text{M}-\text{CO}$), complessi alchenici (modello Dewar-Chatt-Duncanson) e metalloceni (ferrocene).
   - Reazioni elementari organometalliche: addizione ossidativa, eliminazione riduttiva, inserzione migratoria, $\beta$-eliminazione di idruro.
   - Cicli catalitici industriali: idrogenazione di **Wilkinson** ($\text{RhCl(PPh}_3)_3$), polimerizzazione di **Ziegler-Natta** ($\text{TiCl}_4/\text{AlEt}_3$) e processo Monsanto.
   - Chimica Bioinorganica: trasporto di $\text{O}_2$ (emoglobina/mioglobina, effetto cooperativo), trasferimento elettronico (citocromi, cluster $\text{Fe-S}$), fissazione dell'azoto (nitrogenasi), anidrasi carbonica ($\text{Zn}^{2+}$) e cisplatino.

---

## Pratica, Esame e Laboratorio

- **Preparazione all'Esame:** [exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md](exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) — 15 problemi d'esame universitario (gruppi puntuali, tavole dei caratteri, CFSE, magnetismo, bande, regola dei 18 elettroni, catalisi).
- **Laboratorio Computazionale:** [labs/lab01_simulazione/README.md](labs/lab01_simulazione/README.md) — Calcolatore Python per configurazioni $d^1\text{–}d^{10}$ (alto/basso spin), CFSE, momento magnetico $\mu_{\text{so}}$ e verificatore automatico della regola dei 18 elettroni.
- **Sorgente LaTeX della Guida:** [src_pdf/study_guide.tex](src_pdf/study_guide.tex)

---

<!-- UNIVERSITY_LECTURES_START -->
## Lezioni Universitarie (Dispense LaTeX->PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | Capitolo 1 — Simmetria Molecolare e Teoria dei Gruppi | [MD](./docs/01_SIMMETRIA_MOLECOLARE_TEORIA_DEI_GRUPPI.md) | [Dispensa PDF](./lezioni/01_SIMMETRIA_MOLECOLARE_TEORIA_DEI_GRUPPI/dispensa_01_SIMMETRIA_MOLECOLARE_TEORIA_DEI_GRUPPI.pdf) | [Slide PDF](./lezioni/01_SIMMETRIA_MOLECOLARE_TEORIA_DEI_GRUPPI/slide_01_SIMMETRIA_MOLECOLARE_TEORIA_DEI_GRUPPI.pdf) |
| **02** | Capitolo 2 — Chimica di Coordinazione: CFT, LFT, Colore, Magnetismo e Meccanismi di Sostituzione | [MD](./docs/02_CHIMICA_DI_COORDINAZIONE_CFT_LFT_MAGNETISMO.md) | [Dispensa PDF](./lezioni/02_CHIMICA_DI_COORDINAZIONE_CFT_LFT_MAGNETISMO/dispensa_02_CHIMICA_DI_COORDINAZIONE_CFT_LFT_MAGNETISMO.pdf) | [Slide PDF](./lezioni/02_CHIMICA_DI_COORDINAZIONE_CFT_LFT_MAGNETISMO/slide_02_CHIMICA_DI_COORDINAZIONE_CFT_LFT_MAGNETISMO.pdf) |
| **03** | Capitolo 3 — Chimica dello Stato Solido: Reticoli, Difetti e Teoria delle Bande | [MD](./docs/03_STATO_SOLIDO_RETICOLI_DIFETTI_TEORIA_BANDE.md) | [Dispensa PDF](./lezioni/03_STATO_SOLIDO_RETICOLI_DIFETTI_TEORIA_BANDE/dispensa_03_STATO_SOLIDO_RETICOLI_DIFETTI_TEORIA_BANDE.pdf) | [Slide PDF](./lezioni/03_STATO_SOLIDO_RETICOLI_DIFETTI_TEORIA_BANDE/slide_03_STATO_SOLIDO_RETICOLI_DIFETTI_TEORIA_BANDE.pdf) |
| **04** | Capitolo 4 — Chimica Organometallica, Catalisi e Bioinorganica | [MD](./docs/04_CHIMICA_ORGANOMETALLICA_CATALISI_BIOINORGANICA.md) | [Dispensa PDF](./lezioni/04_CHIMICA_ORGANOMETALLICA_CATALISI_BIOINORGANICA/dispensa_04_CHIMICA_ORGANOMETALLICA_CATALISI_BIOINORGANICA.pdf) | [Slide PDF](./lezioni/04_CHIMICA_ORGANOMETALLICA_CATALISI_BIOINORGANICA/slide_04_CHIMICA_ORGANOMETALLICA_CATALISI_BIOINORGANICA.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
