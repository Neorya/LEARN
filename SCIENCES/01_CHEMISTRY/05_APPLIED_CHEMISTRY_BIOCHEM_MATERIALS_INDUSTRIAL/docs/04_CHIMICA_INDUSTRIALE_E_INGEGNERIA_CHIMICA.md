# Capitolo 4 — Chimica Industriale e Ingegneria Chimica

La chimica industriale e l'ingegneria chimica traducono le reazioni di laboratorio in impianti sicuri, efficienti, economicamente sostenibili e a minimo impatto ambientale, combinando bilanci di materia ed energia, reattoristica, operazioni unitarie e Green Chemistry.

---

## 1. Bilanci di Materia ed Energia

### 1.1 Equazione Generale di Bilancio
Per un volume di controllo (reattore, scambiatore, colonna), per qualsiasi grandezza estensiva (massa totale, moli della specie $i$, energia):
$$\text{Accumulo} = \text{Ingresso} - \text{Uscita} + \text{Generazione} - \text{Consumo}$$

- **Bilancio molare della specie $i$**:
$$\frac{dN_i}{dt} = F_{i,0} - F_i + \int_V r_i\,dV$$
In **regime stazionario** ($\frac{dN_i}{dt} = 0$): $F_{i,0} - F_i + \int_V r_i\,dV = 0$.
- **Bilancio di energia (stazionario, flusso aperto, trascurando energia cinetica/potenziale)**:
$$\dot{Q} - \dot{W}_s = \sum_{\text{out}} F_i H_i - \sum_{\text{in}} F_{i,0} H_{i,0} = \dot{m} C_p (T - T_0) + F_{A,0} X \Delta_r H(T)$$
In un **reattore adiabatico** ($\dot{Q} = 0, \dot{W}_s = 0$), per una reazione esotermica ($\Delta_r H < 0$) la temperatura cresce linearmente con la conversione $X$:
$$T = T_0 + \frac{(-\Delta_r H) F_{A,0}}{\sum F_{i,0} C_{p,i}}\,X$$

---

## 2. Reattori Chimici Ideali: Batch, CSTR e PFR

Definiamo la **conversione** del reagente limitante A come $X = \frac{F_{A,0} - F_A}{F_{A,0}}$ (o $\frac{N_{A,0} - N_A}{N_{A,0}}$ in batch) e il **tempo di permanenza (spaziale)** come $\tau = \frac{V}{v_0}$ (dove $v_0$ è la portata volumetrica).

| Reattore | Regime e Miscelazione | Equazione di Progetto | Volume per 1° Ordine ($-r_A = k C_A$, $\rho = \text{cost}$) |
| :--- | :--- | :--- | :--- |
| **Batch (Discontinuo)** | Non stazionario, perfettamente miscelato | $t = N_{A,0} \displaystyle\int_0^X \frac{dX'}{(-r_A)V}$ | $t = \dfrac{1}{k}\ln\left(\dfrac{1}{1 - X}\right)$ |
| **CSTR** (*Continuous Stirred Tank*) | Stazionario, miscelazione perfetta ($C_A$ uniforme = uscita) | $V_{\text{CSTR}} = \dfrac{F_{A,0} X}{(-r_A)_{\text{out}}}$ | $\tau_{\text{CSTR}} = \dfrac{X}{k(1 - X)}$ |
| **PFR** (*Plug Flow Reactor*) | Stazionario, flusso a pistone (nessuna miscelazione assiale) | $V_{\text{PFR}} = F_{A,0} \displaystyle\int_0^X \frac{dX'}{-r_A}$ | $\tau_{\text{PFR}} = \dfrac{1}{k}\ln\left(\dfrac{1}{1 - X}\right)$ |

### Confronto CSTR vs PFR (Diagramma di Levenspiel)
Per qualsiasi reazione con ordine positivo ($n > 0$), la velocità $-r_A$ diminuisce all'aumentare della conversione $X$. Poiché il CSTR opera interamente alla bassa concentrazione di uscita $C_{A,\text{out}}$, a parità di conversione $X$ si ha sempre:
$$V_{\text{CSTR}} > V_{\text{PFR}} \qquad (\text{per } n > 0)$$
Al contrario, per reazioni **autocatalitiche** (dove $-r_A$ cresce inizialmente con $X$) o per un migliore controllo termico di reazioni fortemente esotermiche, il CSTR può risultare vantaggioso. Una serie di $N$ CSTR uguali tende al comportamento di un PFR per $N \to \infty$.

---

## 3. Operazioni Unitarie di Separazione

Le operazioni unitarie separano i prodotti di reazione dai reagenti non convertiti e dai sottoprodotti sfruttando differenze di proprietà fisiche (volatilità, solubilità, diffusività).

```mermaid
flowchart LR
    F["Alimentazione (Reagenti)"] --> R["Reattore (CSTR / PFR)"]
    R --> S["Separazione (Distillazione / Estrazione)"]
    S --> P["Prodotto Puro"]
    S -- "Riciclo Reagenti Non Convertiti" --> R
```

### 3.1 Distillazione Binaria (Metodo di McCabe-Thiele)
Sfrutta la differenza di **volatilità relativa** $\alpha_{AB} = \frac{y_A/x_A}{y_B/x_B} = \frac{P_A^\circ}{P_B^\circ}$ (per miscele ideali secondo Raoult).
- Una colonna a piatti comprende la **sezione di arricchimento** (sopra l'alimentazione, condensatore in testa con rapporto di riflusso $R = L/D$) e la **sezione di esaurimento** (sotto l'alimentazione, ribollitore in coda).
- Il numero minimo di stadi teorici (a riflusso totale $R = \infty$) è dato dall'**equazione di Fenske**:
$$N_{\min} = \frac{\ln\left[\dfrac{x_D / (1 - x_D)}{x_B / (1 - x_B)}\right]}{\ln \alpha_{AB}}$$
- **Azeotropi** (es. etanolo-acqua $95.6\%$ in peso): miscele in cui $y_A = x_A$ ($\alpha = 1$), non separabili per distillazione semplice; richiedono distillazione azeotropica, estrattiva, a pressione variabile o setacci molecolari.

### 3.2 Estrazione Liquido-Liquido e Assorbimento
- **Estrazione liquido-liquido**: trasferimento di un soluto da una fase liquida a un solvente immiscibile con elevato coefficiente di ripartizione $K_D = C_{\text{estratto}} / C_{\text{raffinato}}$. Ideale per composti termolabili (farmaceutica) o azeotropi.
- **Assorbimento gas-liquido**: rimozione di un gas (es. $\text{CO}_2, \text{H}_2\text{S}, \text{NH}_3$) mediante un solvente liquido in colonne a riempimento (legge di Henry: $P_i = H_i x_i$).

---

## 4. I 12 Principi della Green Chemistry e Metriche di Sostenibilità

Formulati da Paul Anastas e John Warner (1998), i **12 Principi della Chimica Verde** guidano la progettazione di processi intrinsecamente puliti:

1. **Prevenzione dei rifiuti** (meglio prevenire che trattare).
2. **Economia Atomica** (massimizzare l'incorporazione di tutti gli atomi dei reagenti nel prodotto finale).
3. **Sintesi chimiche meno pericolose**.
4. **Progettazione di prodotti chimici più sicuri**.
5. **Solventi e ausiliari più sicuri** (acqua, $\text{CO}_2$ supercritica, solventi bio-based, o reazioni *solvent-free*).
6. **Efficienza energetica** (operare a $T$ e $P$ ambiente ove possibile).
7. **Uso di materie prime rinnovabili** (biomasse anziché petrolchimica).
8. **Riduzione dei derivati** (evitare gruppi protettori non necessari).
9. **Catalisi** (reagenti catalitici selettivi sono superiori ai reagenti stechiometrici).
10. **Progettazione per la degradazione** (prodotti biodegradabili a fine vita).
11. **Analisi in tempo reale** per prevenire l'inquinamento (PAT — *Process Analytical Technology*).
12. **Chimica intrinsecamente più sicura** per prevenire incidenti (esplosioni, rilasci tossici).

### Metriche Quantitative Verdi
- **Economia Atomica (AE)**:
$$\text{AE}(\%) = \frac{MM_{\text{prodotto desiderato}}}{\sum MM_{\text{reagenti}}} \times 100$$
- **Fattore E (E-Factor di Sheldon)**:
$$E = \frac{\text{Massa totale dei rifiuti (kg)}}{\text{Massa del prodotto desiderato (kg)}}$$
Tipicamente: raffinazione petrolchimica $E < 0.1$; chimica di base $E \approx 1\text{--}5$; chimica fine $E \approx 5\text{--}50$; industria farmaceutica $E \approx 25\text{--}100+$ (principalmente a causa dei solventi).
- **PMI (Process Mass Intensity)**: $\text{PMI} = \frac{\text{Massa totale in ingresso}}{\text{Massa prodotto}} = E + 1$.

---

## 5. Esempio Numerico Svolto

**Problema**: Una reazione in fase liquida del 1° ordine $\text{A} \to \text{B}$ con $k = 0.20\text{ min}^{-1}$ viene alimentata con portata volumetrica $v_0 = 10.0\text{ L min}^{-1}$ e richiede una conversione $X = 0.90$ ($90\%$). Confrontare il volume necessario di un singolo **CSTR** rispetto a un **PFR**.

**Svolgimento:**
1. **Volume del CSTR**:
$$\tau_{\text{CSTR}} = \frac{X}{k(1 - X)} = \frac{0.90}{0.20 \times (1 - 0.90)} = \frac{0.90}{0.020} = 45.0\text{ min}$$
$$V_{\text{CSTR}} = v_0 \cdot \tau_{\text{CSTR}} = 10.0\text{ L min}^{-1} \times 45.0\text{ min} = 450\text{ L}$$
2. **Volume del PFR**:
$$\tau_{\text{PFR}} = \frac{1}{k}\ln\left(\frac{1}{1 - X}\right) = \frac{1}{0.20}\ln(10) = 5.0 \times 2.3026 = 11.51\text{ min}$$
$$V_{\text{PFR}} = v_0 \cdot \tau_{\text{PFR}} = 10.0\text{ L min}^{-1} \times 11.51\text{ min} = 115.1\text{ L}$$
A $90\%$ di conversione il CSTR richiede un volume quasi **4 volte maggiore** ($450 / 115.1 = 3.91$) rispetto al PFR!
