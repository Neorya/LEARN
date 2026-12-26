# Chimica Universitaria — Hub Completo (Livelli 0 → 5)

Benvenuto nel percorso universitario completo di **Chimica** in italiano, strutturato per accompagnarti dalle basi assolute (Livello 0) fino alla chimica inorganica avanzata, fisica, analitica e applicata (Livello 5). Ogni corso è **completamente indipendente**, corredato da capitoli teorici approfonditi con formule LaTeX, diagrammi Mermaid, esempi numerici svolti, 15 esercizi d'esame universitario risolti passo-passo, un laboratorio computazionale in Python e una **Study Guide in PDF** pronta per la stampa.

---

## Mappa della Roadmap (Livelli 0 → 5)

```mermaid
flowchart TD
    L0["Livello 0: Prerequisiti\nLogaritmi, Notazione Scientifica, Unità SI, Analisi Dimensionale"]
    L1["Livello 1: Chimica Generale e Inorganica di Base\nAtomo, Legame, Gas, Stechiometria, Equilibrio, pH, Elettrochimica"]
    L2["Livello 2: Chimica Organica\nStereochimica, Meccanismi, Aromaticità, Carbonile, Retrosintesi, NMR"]
    L3["Livello 3: Chimica Inorganica Avanzata\nTeoria dei Gruppi, Coordinazione CFT/LFT, Stato Solido, Organometallica"]
    L4["Livello 4: Chimica Fisica e Analitica\nTermodinamica, Cinetica, Quantistica, Spettroscopia, Cromatografia"]
    L5["Livello 5: Chimica Applicata, Biochimica, Materiali e Industriale\nEnzimi, Polimeri, Nanomateriali, Catalisi Industriale, Green Chemistry"]

    L0 --> L1
    L1 --> L2
    L1 --> L3
    L1 --> L4
    L2 --> L5
    L3 --> L5
    L4 --> L5
```

---

## Indice dei 5 Corsi Universitari

| # | Livello | Corso | Pagina Corso | Study Guide (PDF) | Esami ed Esercizi Svolti |
| :-: | :-: | :--- | :--- | :--- | :--- |
| **01** | 0 → 1 | **Chimica Generale e Inorganica di Base** | [Apri Corso 01](01_GENERAL_AND_INORGANIC_BASICS/README.md) | [PDF Corso 01](01_GENERAL_AND_INORGANIC_BASICS/01_GENERAL_AND_INORGANIC_Study_Guide.pdf) | [15 Esercizi Svolti](01_GENERAL_AND_INORGANIC_BASICS/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) |
| **02** | 2 | **Chimica Organica** | [Apri Corso 02](02_ORGANIC_CHEMISTRY/README.md) | [PDF Corso 02](02_ORGANIC_CHEMISTRY/02_ORGANIC_CHEMISTRY_Study_Guide.pdf) | [15 Esercizi Svolti](02_ORGANIC_CHEMISTRY/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) |
| **03** | 3 | **Chimica Inorganica Avanzata** | [Apri Corso 03](03_ADVANCED_INORGANIC_CHEMISTRY/README.md) | [PDF Corso 03](03_ADVANCED_INORGANIC_CHEMISTRY/03_ADVANCED_INORGANIC_Study_Guide.pdf) | [15 Esercizi Svolti](03_ADVANCED_INORGANIC_CHEMISTRY/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) |
| **04** | 4 | **Chimica Fisica e Analitica** | [Apri Corso 04](04_PHYSICAL_AND_ANALYTICAL_CHEMISTRY/README.md) | [PDF Corso 04](04_PHYSICAL_AND_ANALYTICAL_CHEMISTRY/04_PHYSICAL_AND_ANALYTICAL_Study_Guide.pdf) | [15 Esercizi Svolti](04_PHYSICAL_AND_ANALYTICAL_CHEMISTRY/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) |
| **05** | 5 | **Chimica Applicata, Biochimica, Materiali e Industriale** | [Apri Corso 05](05_APPLIED_CHEMISTRY_BIOCHEM_MATERIALS_INDUSTRIAL/README.md) | [PDF Corso 05](05_APPLIED_CHEMISTRY_BIOCHEM_MATERIALS_INDUSTRIAL/05_APPLIED_CHEMISTRY_Study_Guide.pdf) | [15 Esercizi Svolti](05_APPLIED_CHEMISTRY_BIOCHEM_MATERIALS_INDUSTRIAL/exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md) |

---

## Dettaglio dei Percorsi per Livello

### Livelli 0–1: Fondamenti (`01_GENERAL_AND_INORGANIC_BASICS`)
- **Prerequisiti matematici**: logaritmi decimali e naturali, esponenziali, cifre significative, analisi dimensionale, risoluzione di equazioni di secondo grado per equilibri chimici.
- **Struttura atomica e legame**: numeri quantici, configurazioni elettroniche, periodicità, Lewis, VSEPR, ibridazione, teoria degli orbitali molecolari (MO).
- **Stati della materia e termodinamica di base**: gas ideali e reali (van der Waals), forze intermolecolari, diagrammi di fase.
- **Stechiometria, soluzioni, equilibri ed elettrochimica**: bilanciamento redox, $K_c$ e $K_p$, principio di Le Châtelier, acidi/basi, pH, tamponi, titolazioni, $K_{ps}$, celle galvaniche, equazione di Nernst, elettrolisi.

### Livello 2: Chimica del Carbonio (`02_ORGANIC_CHEMISTRY`)
- **Struttura e stereochimica**: gruppi funzionali, nomenclatura IUPAC, risonanza, chiralità, configurazione $R/S$, diastereoisomeri, composti meso, analisi conformazionale del cicloesano.
- **Meccanismi fondamentali**: sostituzioni nucleofile ($S_N1$, $S_N2$), eliminazioni ($E1$, $E2$), addizioni elettrofile su alcheni/alchini (Markovnikov, idroborazione-ossidazione), reazioni radicaliche.
- **Aromaticità e composti carbonilici**: regola di Hückel, SEAr (effetti orientanti orto/meta/para), aldeidi, chetoni, reattivi di Grignard, Wittig, derivati degli acidi carbossilici, enolati (aldolica, Claisen), ammine.
- **Sintesi moderna e spettroscopia**: analisi retrosintetica, cross-coupling al Pd (Suzuki-Miyaura, Heck), spettroscopia IR, spettrometria di massa (MS), $^1\text{H}$ e $^{13}\text{C}$ NMR.

### Livello 3: Chimica Inorganica Avanzata (`03_ADVANCED_INORGANIC_CHEMISTRY`)
- **Simmetria molecolare**: elementi e operazioni di simmetria, gruppi puntuali, tavole dei caratteri, rappresentazioni riducibili e irriducibili, applicazioni a vibrazioni IR/Raman e orbitali molecolari.
- **Chimica di coordinazione**: teoria del campo cristallino (CFT) e del campo dei leganti (LFT), serie spettrochimica, CFSE, colore, magnetismo, effetto Jahn-Teller, meccanismi di sostituzione (effetto trans).
- **Stato solido**: reticoli di Bravais, strutture ioniche, difetti di Schottky e Frenkel, teoria delle bande, metalli, isolanti, semiconduttori intrinseci ed estrinseci ($n$ e $p$).
- **Organometallica e bioinorganica**: regola dei 18 elettroni, leganti $\pi$-accettori, cicli catalitici (idrogenazione di Wilkinson, polimerizzazione di Ziegler-Natta), metalloenzimi (emoglobina, citocromi, nitrogenasi).

### Livello 4: Chimica Fisica e Analitica (`04_PHYSICAL_AND_ANALYTICAL_CHEMISTRY`)
- Termodinamica chimica ($\Delta G, \Delta H, \Delta S$, potenziale chimico), cinetica chimica (leggi di velocità, Arrhenius, stato stazionario), meccanica quantistica applicata, spettroscopia molecolare, chimica analitica strumentale (cromatografia HPLC/GC, spettroscopia atomica, statistica analitica).

### Livello 5: Chimica Applicata, Biochimica, Materiali e Industriale (`05_APPLIED_CHEMISTRY_BIOCHEM_MATERIALS_INDUSTRIAL`)
- Biochimica strutturale e metabolica (proteine, cinetica enzimatica Michaelis-Menten, acidi nucleici), scienza dei polimeri e nanomateriali, processi industriali (Haber-Bosch, contatto, cracking), chimica verde e sostenibilità.

---

## Risorse Gratuite e Testi di Riferimento Top

| Risorsa / Testo | Ambito | Tipo | Link / Riferimento |
| :--- | :--- | :--- | :--- |
| **OpenStax Chemistry 2e** | Chimica Generale | Libro Open Access gratuito (PDF/Web) | [openstax.org/details/books/chemistry-2e](https://openstax.org/details/books/chemistry-2e) |
| **Chemistry LibreTexts** | Generale, Organica, Inorganica, Fisica, Analitica | Enciclopedia universitaria open-source | [chem.libretexts.org](https://chem.libretexts.org/) |
| **MIT OCW 5.111SC** | Principles of Chemical Science | Video lezioni + esercizi MIT | [ocw.mit.edu/courses/5-111sc](https://ocw.mit.edu/courses/5-111sc-principles-of-chemical-science-fall-2014/) |
| **MIT OCW 5.12** | Organic Chemistry I | Dispense e problemi d'esame MIT | [ocw.mit.edu/courses/5-12](https://ocw.mit.edu/courses/5-12-organic-chemistry-i-spring-2003/) |
| **Master Organic Chemistry** | Chimica Organica | Guide visive a meccanismi e sintesi | [masterorganicchemistry.com](https://www.masterorganicchemistry.com/) |
| **Clayden, Greeves, Warren** | *Organic Chemistry* (2nd ed., Oxford) | Testo universitario di riferimento per meccanismi | Oxford University Press |
| **Atkins, de Paula, Keeler** | *Physical Chemistry* & *Shriver-Atkins Inorganic Chemistry* | Bibbia della Chimica Fisica e Inorganica | Oxford University Press |
| **Miessler, Fischer, Tarr** | *Inorganic Chemistry* (5th ed., Pearson) | Testo d'elezione per Teoria dei Gruppi e MO | Pearson Education |

---

## Metodo di Studio Consigliato
1. **Leggi i capitoli in `docs/`** prendendo appunti sulle equazioni chiave e ricopiando a mano i meccanismi di reazione.
2. **Esegui il laboratorio Python in `labs/lab01_simulazione/`** per visualizzare curve di titolazione, spettri o energie di campo cristallino.
3. **Affronta i 15 esercizi in `exam_prep/ESAME_ED_ESERCIZI_SVOLTI.md`** senza aprire subito il tag `<details>`, cronometrandoti come in sede d'esame.
4. **Usa la Study Guide PDF** per il ripasso rapido prima dello scritto e dell'orale.
