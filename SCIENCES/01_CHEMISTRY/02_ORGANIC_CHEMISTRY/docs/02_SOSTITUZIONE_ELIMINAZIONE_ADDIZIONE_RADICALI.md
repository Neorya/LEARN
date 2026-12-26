# Capitolo 2 — Sostituzione Nucleofila ($S_N1/S_N2$), Eliminazione ($E1/E2$), Addizioni Elettrofile e Radicali

## 1. Sostituzione Nucleofila ed Eliminazione ($S_N2, S_N1, E2, E1$)

Gli alogenuri alchilici ($\text{R-X}$) e i tosilati ($\text{R-OTs}$) reagiscono con nucleofili/basi secondo quattro meccanismi fondamentali.

| Parametro | $S_N2$ | $S_N1$ | $E2$ | $E1$ |
| :--- | :--- | :--- | :--- | :--- |
| **Meccanismo** | Concertato (1 stadio) | 2 stadi (carbocatione $\text{R}^+$) | Concertato (1 stadio) | 2 stadi (carbocatione $\text{R}^+$) |
| **Legge cinetica** | $v = k[\text{RX}][\text{Nu}^-]$ | $v = k[\text{RX}]$ | $v = k[\text{RX}][\text{B}^-]$ | $v = k[\text{RX}]$ |
| **Substrato favorito** | $\text{CH}_3\text{X} > 1^\circ > 2^\circ$ (mai $3^\circ$) | $3^\circ > 2^\circ$ (allilico/benzilico) | $3^\circ > 2^\circ > 1^\circ$ | $3^\circ > 2^\circ$ |
| **Stereochimica** | **Inversione di Walden** (attacco retro) | **Racemizzazione** (attacco da entrambi i lati) | **Anti-periplanare** ($\text{H}$ e $\text{X}$ a $180^\circ$) | Non stereospecifica (preferisce *trans*) |
| **Solvente ideale** | Polare **aprotico** (DMSO, DMF, acetone) | Polare **protico** ($\text{H}_2\text{O}$, EtOH) | Variabile | Polare **protico** |
| **Trasposizioni $\text{R}^+$** | No | **Sì** (shift 1,2 di H o $\text{CH}_3$) | No | **Sì** |

### Regioselettività nelle Eliminazioni: Zaitsev vs Hofmann
- **Regola di Zaitsev** (basi piccole, es. $\text{EtO}^-$, $\text{HO}^-$): forma l'alchene **più sostituito** (termodinamicamente più stabile).
- **Regola di Hofmann** (basi stericamente ingombrate, es. $t\text{-BuO}^-$, DBU, LDA): estrae il protone più accessibile formando l'alchene **meno sostituito**.

### Schema Decisionale per Competizione $S_N2 / S_N1 / E2 / E1$
```mermaid
flowchart TD
    SUB["Tipo di substrato R-X"]
    SUB --> PRIM["Metilico o 1°"]
    SUB --> SEC["Secondario (2°)"]
    SUB --> TERZ["Terziario (3°)"]

    PRIM --> P1["Base ingombrata (t-BuO-) → E2"]
    PRIM --> P2["Nucleofilo forte (CN-, I-, RO-, RS-) → SN2"]

    SEC --> S1["Base forte (HO-, RO-, t-BuO-) → E2 prevalente"]
    SEC --> S2["Buon Nu, base debole (I-, Br-, RS-, CN-, N3-) → SN2"]
    SEC --> S3["Nu/Base debole in solvente protico (H2O, EtOH, Δ) → SN1 + E1"]

    TERZ --> T1["Base forte → E2 (100%)"]
    TERZ --> T2["Nu/Base debole in solvente protico → SN1 (freddo) / E1 (caldo)"]
```

---

## 2. Addizioni Elettrofile ad Alcheni e Alchini

Il doppio legame $\text{C=C}$ è ricco di elettroni $\pi$ e funge da **nucleofilo** verso elettrofili ($\text{H}^+$, $\text{Br}_2$, $\text{BH}_3$).

### 2.1 Addizione di Acidi Alogenidrici ($\text{HX}$) e Regola di Markovnikov
1. Protonazione dell'alchene sul carbonio meno sostituito per generare il **carbocatione più stabile** ($3^\circ > 2^\circ > 1^\circ$).
2. Attacco nucleofilo di $\text{X}^-$ sul carbocatione (attenzione a possibili **trasposizioni di idruro/metile**!).
- **Regola di Markovnikov**: $\text{H}$ si lega al carbonio del doppio legame già legato a più atomi di idrogeno; $\text{X}$ (o $\text{OH}$) va sul carbonio più sostituito.

### 2.2 Idratazione di Alcheni: Tre Metodi Complementari
| Metodo | Reagenti | Regioselettività | Stereochimica | Trasposizioni? |
| :--- | :--- | :--- | :--- | :---: |
| **Idratazione acida** | $\text{H}_2\text{O}, \text{H}_2\text{SO}_4$ | Markovnikov | Non stereospecifica | **Sì** |
| **Ossimercuriazione-riduzione** | 1) $\text{Hg(OAc)}_2, \text{H}_2\text{O}$; 2) $\text{NaBH}_4$ | **Markovnikov** | *Anti* (via ione mercurinio) | **No** |
| **Idroborazione-ossidazione** | 1) $\text{BH}_3\cdot\text{THF}$; 2) $\text{H}_2\text{O}_2, \text{NaOH}$ | **Anti-Markovnikov** | ***Syn*** (concertata) | **No** |

### 2.3 Altre Reazioni Chiave degli Alcheni
- **Alogenazione ($\text{Br}_2$ in $\text{CCl}_4$)**: procede via **ione bromonio ciclico** $\implies$ addizione esclusivamente ***anti*** (in acqua forma l'aloidrina con $\text{OH}$ sul carbonio più sostituito).
- **Idrogenazione catalitica ($\text{H}_2 / \text{Pd-C}$)**: addizione ***syn*** dalla faccia meno ingombrata.
- **Diidrossilazione *syn***: $\text{OsO}_4$ (o $\text{KMnO}_4$ freddo diluito) $\implies$ diolo *cis*.
- **Ozonolisi (1. $\text{O}_3$; 2. $\text{Me}_2\text{S}$ o $\text{Zn/H}_2\text{O}$)**: taglia il doppio legame $\text{C=C}$ trasformando ciascuna estremità in un carbonile ($\text{C=O}$, aldeidi o chetoni).

### 2.4 Alchini
- **Idratazione di alchini terminali**: con $\text{HgSO}_4/\text{H}_2\text{SO}_4/\text{H}_2\text{O}$ produce un **metil chetone** (via tautomeria cheto-enolica Markovnikov); con idroborazione-ossidazione ($\text{Sia}_2\text{BH}$, poi $\text{H}_2\text{O}_2/\text{OH}^-$) produce un'**aldeide** (anti-Markovnikov).
- **Riduzione stereoselettiva di alchini interni**:
  - $\text{H}_2$ + **catalizzatore di Lindlar** ($\text{Pd/CaCO}_3/\text{Pb}$) $\implies$ alchene ***cis* ($Z$)**.
  - $\text{Na}$ in $\text{NH}_3(l)$ $\implies$ alchene ***trans* ($E$)**.

---

## 3. Reazioni Radicaliche

I radicali alchilici hanno lo stesso ordine di stabilità dei carbocationi: **allilico/benzilico $> 3^\circ > 2^\circ > 1^\circ > \cdot\text{CH}_3$**.
Il meccanismo a catena radicalica comprende tre stadi:
1. **Iniziazione**: rottura omolitica (es. $\text{Br}_2 \xrightarrow{h\nu} 2\text{Br}^\bullet$).
2. **Propagazione**: astrazione di $\text{H}$ ($\text{R-H} + \text{Br}^\bullet \to \text{R}^\bullet + \text{HBr}$) seguita da reazione con $\text{Br}_2$ ($\text{R}^\bullet + \text{Br}_2 \to \text{R-Br} + \text{Br}^\bullet$).
3. **Terminazione**: ricombinazione di due radicali.

- **Selettività (Postulato di Hammond)**: la **bromurazione** è endotermica nello stadio lento (stato di transizione tardivo simile al radicale) $\implies$ altissima selettività ($3^\circ : 2^\circ : 1^\circ \approx 1600 : 82 : 1$). La **clorurazione** è esotermica (stato di transizione precoce) $\implies$ poco selettiva ($5 : 3{,}8 : 1$).
- **Addizione radicalica di $\text{HBr}$ con perossidi ($\text{ROOR}$)**: inverte la regioselettività di Markovnikov, dando il prodotto **anti-Markovnikov** (il radicale $\text{Br}^\bullet$ si addiziona al carbonio meno sostituito generando il radicale carbonioso più stabile).
- **Bromurazione allilica/benzilica con NBS** (*N*-bromosuccinimmide, $h\nu$): mantiene bassa $[\text{Br}_2]$ evitando l'addizione al doppio legame.
