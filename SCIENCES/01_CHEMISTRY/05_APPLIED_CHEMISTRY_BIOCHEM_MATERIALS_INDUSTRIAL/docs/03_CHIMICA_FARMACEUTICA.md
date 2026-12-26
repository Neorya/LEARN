# Capitolo 3 — Chimica Farmaceutica

La chimica farmaceutica (*Medicinal Chemistry*) progetta, sintetizza e ottimizza molecole biologicamente attive capaci di modulare selettivamente un bersaglio terapeutico (proteina, enzima, recettore, acido nucleico) con un profilo di sicurezza e biodisponibilità adeguato.

---

## 1. Relazioni Struttura-Attività (SAR e QSAR)

### 1.1 Farmacoforo e Ottimizzazione del Lead
- **Hit $\to$ Lead $\to$ Candidato Clinico**: dopo lo screening (*High-Throughput Screening* o *Fragment-Based Drug Design*), si identifica il **farmacoforo**, ovvero l'insieme minimo di caratteristiche steriche ed elettroniche (donatori/accettori di legame H, anelli aromatici, centri carichi) indispensabili per il riconoscimento molecolare.
- **SAR (Structure-Activity Relationship)**: studio sistematico di come modifiche strutturali (omologazione, ramificazione, sostituzione elettronica su anelli aromatici, rigidificazione conformazionale) influenzano potenza e selettività.
- **Bioisosteria**: sostituzione di un gruppo funzionale con un altro avente dimensioni, polarità o proprietà elettroniche simili per migliorare stabilità metabolica o permeabilità (es. $-\text{COOH} \leftrightarrow \text{tetrazolo}$; $-\text{H} \leftrightarrow -\text{F}$ per bloccare l'ossidazione metabolica CYP450).

### 1.2 QSAR ed Equazione di Hansch
La **QSAR** (*Quantitative Structure-Activity Relationship*) correla matematicamente l'attività biologica (es. $\log(1/C)$ o $\text{p}IC_{50}$) con descrittori chimico-fisici:
$$\log\left(\frac{1}{C}\right) = -a(\log P)^2 + b\log P + \rho\sigma + c E_s + \text{cost}$$
dove:
- $\log P = \log_{10}\left(\frac{[\text{Farmaco}]_{\text{ottanolo}}}{[\text{Farmaco}]_{\text{acqua}}}\right)$ è il coefficiente di ripartizione (lipofilia; il termine quadratico riflette l'esistenza di un $\log P_{\text{ott}}$);
- $\sigma$ è la costante elettronica di Hammett;
- $E_s$ è il parametro sterico di Taft.

Per farmaci ionizzabili (acidi/basi deboli) a pH fisiologico ($7.4$), si usa il **coefficiente di distribuzione $\log D_{7.4}$**, che tiene conto della frazione ionizzata tramite l'equazione di Henderson-Hasselbalch.

---

## 2. Drug-Likeness: Regola del 5 di Lipinski e Regole di Veber

Per avere una buona probabilità di **assorbimento orale** per diffusione passiva, Christopher Lipinski formulò la **Regola del 5 (Ro5)**: un candidato farmaco rischia scarsa biodisponibilità orale se viola **più di una** delle seguenti condizioni:

| Parametro | Soglia di Lipinski (Ro5) | Significato Chimico-Fisico |
| :--- | :---: | :--- |
| **Peso Molecolare (MW)** | $\le 500\text{ Da}$ | Diffusione paracellulare e transcellulare |
| **Lipofilia ($\text{cLogP}$)** | $\le 5$ | Bilancio tra solubilità acquosa e permeabilità di membrana |
| **Donatori di legame H (HBD)** | $\le 5$ ($\text{OH} + \text{NH}$) | Energia di desolvatazione per attraversare il doppio strato lipidico |
| **Accettori di legame H (HBA)** | $\le 10$ ($\text{N} + \text{O}$) | Eccessiva polarità riduce la permeabilità |

- **Regole di Veber (complementari)**: Area Superficiale Polare Topologica $\text{TPSA} \le 140\text{ \AA}^2$ (per attraversare la barriera emato-encefalica BBB: $\text{TPSA} < 60\text{--}70\text{ \AA}^2$) e numero di legami ruotabili $\le 10$.
- *Eccezioni note alla Ro5*: antibiotici naturali (macrolidi), peptidi ciclici (ciclosporina), farmaci trasportati attivamente, PROTAC (*Beyond Rule of 5*).

---

## 3. Farmacocinetica: ADME

La farmacocinetica (PK) descrive "cosa fa l'organismo al farmaco" attraverso quattro fasi: **Assorbimento, Distribuzione, Metabolismo, Escrezione (ADME)**.

```mermaid
flowchart LR
    A["Assorbimento (Tratto GI)\nBiodisponibilità F"] --> D["Distribuzione (Plasma ↔ Tessuti)\nVolume di Distribuzione V_d"]
    D --> M["Metabolismo (Fegato)\nFase I (CYP450) & Fase II (Coniugazione)"]
    M --> E["Escrezione (Reni / Bile)\nClearance CL & Emivita t_1/2"]
```

### 3.1 Parametri Farmacocinetici Chiave (Modello Monocompartimentale)
- **Biodisponibilità orale ($F$)**: frazione di dose somministrata che raggiunge inalterata la circolazione sistemica ($F = \frac{\text{AUC}_{\text{orale}} \cdot \text{Dose}_{\text{iv}}}{\text{AUC}_{\text{iv}} \cdot \text{Dose}_{\text{orale}}}$, influenzata dall'**effetto di primo passaggio epatico**).
- **Volume apparente di distribuzione ($V_d$)**: $V_d = \frac{\text{Dose}}{C_0}$ (alto $V_d$ indica forte accumulo tissutale).
- **Clearance totale ($CL$)**: volume di plasma depurato dal farmaco nell'unità di tempo ($CL = k_e V_d$).
- **Emivita plasmatica ($t_{1/2}$)**:
$$t_{1/2} = \frac{\ln 2}{k_e} = \frac{0.693 \cdot V_d}{CL}$$

### 3.2 Metabolismo dei Farmaci (Biotrasformazione)
Scopo principale: trasformare xenobiotici lipofili in metaboliti polari facilmente escreti dai reni.
- **Reazioni di Fase I (funzionalizzazione)**: ossidazioni (soprattutto mediate dalla superfamiglia eme-proteica **Citocromo P450**, es. CYP3A4, CYP2D6), riduzioni, idrolisi (introducono/smascherano $-\text{OH}, -\text{NH}_2, -\text{COOH}$).
- **Reazioni di Fase II (coniugazione)**: legame covalente con molecole endogene altamente polari — glucuronidazione (UGT), solfatazione, coniugazione con glutatione (GST, detossificazione di elettrofili reattivi), acetilazione.
- **Profarmaci (*Prodrugs*)**: molecole inattive progettate per superare barriere ADME (es. esteri lipofili come l'enalapril) che vengono attivate enzimaticamente in vivo.

---

## 4. Farmacodinamica: Interazione Farmaco-Recettore

La farmacodinamica (PD) descrive "cosa fa il farmaco all'organismo". Il legame reversibile farmaco ($L$) – recettore ($R$) segue la legge di azione di massa:
$$L + R \underset{k_{\text{off}}}{\overset{k_{\text{on}}}{\rightleftharpoons}} LR, \qquad K_d = \frac{[L][R]}{[LR]} = \frac{k_{\text{off}}}{k_{\text{on}}}$$
L'occupazione frazionaria del recettore è descritta dall'equazione di **Clark / Langmuir**:
$$\frac{[LR]}{[R]_{\text{tot}}} = \frac{[L]}{K_d + [L]}$$

### 4.1 Classificazione dei Ligandi e Parametri Quantitativi
- **Agonista pieno**: si lega al recettore e induce la risposta biologica massimale ($E_{\max}$, attività intrinseca $\alpha = 1$).
- **Agonista parziale**: anche a saturazione produce una risposta sub-massimale ($0 < \alpha < 1$).
- **Antagonista competitivo**: si lega al sito ortosterico senza attivare il recettore ($\alpha = 0$); sposta la curva dose-risposta dell'agonista verso destra (aumenta $EC_{50}$ senza ridurre $E_{\max}$).
- **Agonista inverso**: stabilizza la conformazione inattiva di un recettore costitutivamente attivo ($\alpha < 0$).

- **$EC_{50}$**: concentrazione di agonista che produce il $50\%$ dell'effetto massimo (potenza; spesso espressa come $\text{p}EC_{50} = -\log_{10} EC_{50}$).
- **$IC_{50}$**: concentrazione di inibitore/antagonista che riduce del $50\%$ il segnale o il legame del radioligando.
- **Equazione di Cheng-Prusoff** (converte $IC_{50}$ sperimentale nella costante di inibizione intrinseca $K_i$ per inibitori competitivi):
$$K_i = \frac{IC_{50}}{1 + \dfrac{[\text{S}]}{K_M}}$$
- **Indice Terapeutico (TI)**: $\text{TI} = \dfrac{TD_{50}}{ED_{50}}$ (finestra di sicurezza tra dose tossica e dose efficace).

---

## 5. Esempio Numerico Svolto

**Problema**: Un nuovo inibitore competitivo di una chinasi mostra $IC_{50} = 45\text{ nM}$ in un saggio condotto con $[\text{ATP}] = 200\ \mu\text{M}$ (dove $K_M(\text{ATP}) = 50\ \mu\text{M}$). Inoltre, in vivo il farmaco ha $V_d = 42\text{ L}$ e $CL = 3.5\text{ L/h}$. Calcolare $K_i$, $\text{p}K_i$ e l'emivita plasmatica $t_{1/2}$.

**Svolgimento:**
1. **Costante di inibizione $K_i$ (Cheng-Prusoff)**:
$$K_i = \frac{45\text{ nM}}{1 + \dfrac{200\ \mu\text{M}}{50\ \mu\text{M}}} = \frac{45\text{ nM}}{1 + 4} = 9.0\text{ nM} = 9.0 \times 10^{-9}\text{ M}$$
$$\text{p}K_i = -\log_{10}(9.0 \times 10^{-9}) = 8.05$$
2. **Emivita plasmatica $t_{1/2}$**:
$$t_{1/2} = \frac{0.693 \times V_d}{CL} = \frac{0.693 \times 42\text{ L}}{3.5\text{ L/h}} = 8.32\text{ h}$$
(Profilo compatibile con somministrazione orale bis-in-die, ogni 12 ore.)
