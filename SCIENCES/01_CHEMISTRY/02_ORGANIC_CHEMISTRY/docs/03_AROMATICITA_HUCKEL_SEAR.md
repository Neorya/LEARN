# Capitolo 3 — Aromaticità, Regola di Hückel e Sostituzione Elettrofila Aromatica (SEAr)

## 1. Aromaticità e Regola di Hückel

Il benzene ($\text{C}_6\text{H}_6$) possiede un'eccezionale stabilità termodinamica (**energia di risonanza** $\approx 150\ \text{kJ/mol}$): invece di dare addizione elettrofila come gli alcheni, subisce **sostituzione elettrofila aromatica (SEAr)** per preservare il sestetto aromatico.

### I 4 Criteri di Aromaticità (Regola di Hückel)
Una specie è **aromatica** se e solo se soddisfa contemporaneamente tutte e 4 le condizioni:
1. È **ciclica**.
2. È **completamente coniugata** (ogni atomo dell'anello dispone di un orbitale $p$ non ibridato).
3. È **planare** (per massimizzare la sovrapposizione $\pi$).
4. Contiene **$4n + 2$ elettroni $\pi$** ($n = 0, 1, 2, \dots \implies 2, 6, 10, 14\ e^-\ \pi$).

- **Antiaromatica**: ciclica, planare, completamente coniugata, ma con **$4n$ elettroni $\pi$** ($4, 8, 12\dots$, es. ciclobutadiene $4\ e^-$): fortemente destabilizzata!
- **Non aromatica**: manca di almeno una delle condizioni 1–3 (es. cicloottatetraene, $8\ e^-$ $\pi$, che si piega a "vasca" per evitare l'antiaromaticità).

### Esempi Classici d'Esame (Ioni ed Eterocicli)
- **Anione ciclopentadienile ($\text{C}_5\text{H}_5^-$)**: $4 + 2 = 6\ e^-\ \pi$ $\implies$ **aromatico** (per questo il ciclopentadiene ha $pK_a = 16$, eccezionalmente acido per un idrocarburo!).
- **Catione tropilio ($\text{C}_7\text{H}_7^+$)**: $6\ e^-\ \pi$ $\implies$ **aromatico**.
- **Piridina ($\text{C}_5\text{H}_5\text{N}$)**: $6\ e^-\ \pi$ dall'anello; la coppia solitaria dell'azoto giace in un orbitale $sp^2$ nel piano dell'anello (non partecipa al sestetto $\implies$ è una base moderata).
- **Pirrolo ($\text{C}_4\text{H}_5\text{N}$)**: la coppia solitaria dell'azoto occupa un orbitale $p$ per completare i $6\ e^-\ \pi$ $\implies$ **aromatico**, ma **non basico** (protonarlo distruggerebbe l'aromaticità).

---

## 2. Meccanismo della Sostituzione Elettrofila Aromatica (SEAr)

Tutte le SEAr seguono lo stesso meccanismo in due stadi:
1. **Stadio lento (rate-determining)**: l'anello aromatico attacca l'elettrofilo $\text{E}^+$, perdendo temporaneamente l'aromaticità e formando il carbocatione stabilizzato per risonanza (**ione arenio** o **complesso $\sigma$ di Wheland**).
2. **Stadio veloce**: una base estrae il protone $\text{H}^+$ dal carbonio $sp^3$, ripristinando l'anello aromatico.

### Le 5 Reazioni SEAr Fondamentali

| Reazione | Reagenti | Elettrofilo Attivo ($\text{E}^+$) | Prodotto ($\text{Ph-E}$) |
| :--- | :--- | :--- | :--- |
| **Alogenazione** | $\text{Br}_2/\text{FeBr}_3$ o $\text{Cl}_2/\text{AlCl}_3$ | $\text{Br}^+-\text{FeBr}_4^-$ | $\text{Ph-Br}$ / $\text{Ph-Cl}$ |
| **Nitrazione** | $\text{HNO}_3 / \text{H}_2\text{SO}_4$ | $\text{NO}_2^+$ (ione nitronio) | $\text{Ph-NO}_2$ |
| **Solfonazione** | $\text{SO}_3 / \text{H}_2\text{SO}_4$ (fumante) | $\text{SO}_3$ / $\text{HSO}_3^+$ | $\text{Ph-SO}_3\text{H}$ (**reversibile** con $\text{H}_2\text{O}/\text{H}^+/\Delta$!) |
| **Alchilazione Friedel-Crafts** | $\text{R-Cl} / \text{AlCl}_3$ | $\text{R}^+$ (o complesso polarizzato) | $\text{Ph-R}$ (attenzione a **trasposizioni** e polialchilazioni!) |
| **Acilazione Friedel-Crafts** | $\text{RCOCl} / \text{AlCl}_3$ | $\text{R-C}\equiv\text{O}^+$ (ione acilio) | $\text{Ph-COR}$ (**nessuna trasposizione**; poi riducibile a $\text{Ph-CH}_2\text{R}$ con Clemmensen/Wolff-Kishner) |

> **Limitazione critica di Friedel-Crafts:** sia l'alchilazione che l'acilazione di Friedel-Crafts **NON avvengono** su anelli fortemente disattivati (contenenti $-\text{NO}_2, -\text{CN}, -\text{SO}_3\text{H}, -\text{COR}, -\text{NR}_3^+$) né su aniline non protette ($-\text{NH}_2$ complessa l'acido di Lewis $\text{AlCl}_3$).

---

## 3. Effetti Orientanti e Attivanti/Disattivanti (*Orto/Para* vs *Meta*)

Un sostituente già presente sul benzene influenza sia la **velocità** della seconda SEAr sia la **regioselettività** stabilizzando o destabilizzando il complesso $\sigma$ di Wheland:

```mermaid
flowchart LR
    G["Sostituente sull'anello"]
    G --> ATT["ATTIVANTI → Orto/Para orientanti\n(donano densità elettronica per +M o +I)\nForti: -OH, -OR, -NH2, -NR2\nModerati: -NHCOR, -OCOR\nDeboli: -R (alchili), -Ph"]
    G --> ALO["DISATTIVANTI DEBOLI → Orto/Para orientanti\n(ECCEZIONE!)\n-F, -Cl, -Br, -I\n(-I rallenta la reazione, ma +M stabilizza attacco o/p)"]
    G --> DIS["DISATTIVANTI FORTI → Meta orientanti\n(attraggono elettroni per -M e/o -I)\n-NO2, -CN, -SO3H, -CHO, -COR, -COOH, -CF3, -NR3+"]
```

### Strategie Sintetiche Classiche su Benzeni Disostituiti
1. **Ordine di introduzione**: per sintetizzare il *m*-bromonitrobenzene dal benzene si fa **prima** nitrazione ($-\text{NO}_2$ è *meta*-orientante) e **poi** bromurazione. Per il *p*-bromonitrobenzene si fa **prima** bromurazione ($-\text{Br}$ è *o/p*-orientante) e **poi** nitrazione!
2. **Conversione di gruppi orientanti**:
   - Ossidazione benzilica ($\text{KMnO}_4, \Delta$): trasforma $-\text{CH}_3$ (*o/p*-orientante) in $-\text{COOH}$ (*meta*-orientante).
   - Riduzione del gruppo nitro ($\text{H}_2/\text{Pd}$ o $\text{Fe/HCl}$): trasforma $-\text{NO}_2$ (*meta*) in $-\text{NH}_2$ (*o/p*).
   - **Gruppo bloccante**: la solfonazione reversibile ($-\text{SO}_3\text{H}$) blocca la posizione *para* per forzare la sostituzione in *orto*, per poi essere rimossa con vapore acido ($\text{H}_2\text{O}/\text{H}_2\text{SO}_4, \Delta$).
