# Capitolo 4 — Chimica Analitica e Strumentale

La chimica analitica risponde a due domande fondamentali: *cosa* è presente in un campione (analisi qualitativa) e *quanto* ne è presente (analisi quantitativa), associando sempre a ogni misura un'incertezza statisticamente rigorosa.

---

## 1. Statistica degli Errori, Validazione e Calibrazione

### 1.1 Errori Sistematici vs Casuali
- **Accuratezza (Esattezza)**: vicinanza della media misurata $\bar{x}$ al valore vero $\mu$ (influenzata da **errori sistematici / bias**).
- **Precisione**: riproducibilità delle misure replicate, espressa dalla deviazione standard campionaria $s$ e dalla deviazione standard relativa $\text{RSD}\% = (s/\bar{x})\times 100$ (influenzata da **errori casuali**).

### 1.2 Intervallo di Confidenza e Test Statistici
Per $n$ replicati con media $\bar{x}$ e deviazione standard $s$, l'intervallo di confidenza per la media vera $\mu$ è:
$$\mu = \bar{x} \pm \frac{t_{\alpha/2,\,n-1}\,s}{\sqrt{n}}$$
- **Test $Q$ di Dixon / Test di Grubbs**: identificazione di valori anomali (*outlier*):
$$Q_{\text{calc}} = \frac{|x_{\text{sospetto}} - x_{\text{più vicino}}|}{x_{\max} - x_{\min}}, \qquad G_{\text{calc}} = \frac{|x_{\text{sospetto}} - \bar{x}|}{s}$$
- **Test $F$**: confronto tra due varianze ($F = s_1^2 / s_2^2$ con $s_1 > s_2$).
- **Test $t$ di Student**: confronto tra media sperimentale e valore certificato, oppure tra due medie campionarie.

### 1.3 Curva di Calibrazione, LOD e LOQ
Nella regressione lineare ai minimi quadrati $y = m x + b$:
- **Sensibilità di calibrazione**: pendenza $m$.
- **Limite di Rivelabilità (LOD)**: minima concentrazione distinguibile dal bianco con segnale $y_{\text{LOD}} = y_{\text{bianco}} + 3s_{\text{bianco}}$:
$$\text{LOD} = \frac{3.3\,\sigma}{m}$$
- **Limite di Quantificazione (LOQ)**: minima concentrazione quantificabile con precisione accettabile:
$$\text{LOQ} = \frac{10\,\sigma}{m}$$
Quando la matrice del campione causa interferenze (*effetto matrice*), si usa il **metodo delle aggiunte standard** (standard addition).

---

## 2. Titolazioni Avanzate

### 2.1 Titolazioni Acido-Base Poliprotiche e Bilancio di Carica
Per un acido diprotico $\text{H}_2\text{A}$ ($K_{a1}, K_{a2}$), si osservano due punti equivalenti distinti solo se $K_{a1}/K_{a2} \ge 10^4$. Al primo punto equivalente (specie anfotera $\text{HA}^-$), il pH è ben approssimato da:
$$\text{pH} \approx \frac{\text{p}K_{a1} + \text{p}K_{a2}}{2}$$

### 2.2 Titolazioni Complessometriche con EDTA
L'acido etilendiamminotetraacetico ($\text{H}_4\text{Y}$) forma complessi esadentati 1:1 stabilissimi con quasi tutti gli ioni metallici ($\text{M}^{n+} + \text{Y}^{4-} \rightleftharpoons \text{MY}^{(n-4)+}$). Poiché la specie chelante attiva è $\text{Y}^{4-}$, si utilizza la **costante di formazione condizionale** a pH tamponato:
$$K'_f = \alpha_{\text{Y}^{4-}}(\text{pH}) \cdot K_f$$
dove $\alpha_{\text{Y}^{4-}} = [\text{Y}^{4-}]/C_{\text{EDTA}}$ cresce all'aumentare del pH. Gli indicatori metallocromici (es. Nero Eriocromo T, Muresside) cambiano colore quando il metallo viene strappato dall'indicatore all'EDTA al punto finale.

### 2.3 Titolazioni Redox e di Precipitazione
- **Redox** (es. permanganometria, iodometria): il potenziale al punto equivalente di $a\text{Ox}_1 + b\text{Red}_2 \rightleftharpoons a\text{Red}_1 + b\text{Ox}_2$ con scambio di $n_1$ e $n_2$ elettroni è:
$$E_{\text{eq}} = \frac{n_1 E_1^\circ + n_2 E_2^\circ}{n_1 + n_2}$$
- **Precipitazione** (argentometria per alogenuri): metodi di Mohr ($\text{CrO}_4^{2-}$), Volhard (retrotitolazione con $\text{SCN}^-$ e $\text{Fe}^{3+}$), Fajans (indicatori di adsorbimento).

---

## 3. Cromatografia (GC e HPLC)

La cromatografia separa i componenti di una miscela sfruttando la loro diversa ripartizione tra una **fase stazionaria** e una **fase mobile** ($K = C_S / C_M$).

### 3.1 Parametri Cromatografici Fondamentali
- **Fattore di ritenzione (capacità)**: $k = \dfrac{t_R - t_M}{t_M}$ (ideale: $1 < k < 10$).
- **Fattore di selettività**: $\alpha = \dfrac{k_B}{k_A} > 1$.
- **Efficienza (Numero di Piatti Teorici $N$ e Altezza del Piatto $H$)**:
$$N = 16\left(\frac{t_R}{W_b}\right)^2 = 5.54\left(\frac{t_R}{W_{1/2}}\right)^2, \qquad H = \frac{L}{N}$$
- **Equazione di Van Deemter** (dipendenza di $H$ dalla velocità lineare della fase mobile $u$):
$$H = A + \frac{B}{u} + (C_S + C_M)u$$
dove $A$ è la diffusione turbolenta (percorsi multipli, $A=0$ in colonne capillari WCOT), $B/u$ è la diffusione longitudinale, e $Cu$ è la resistenza al trasferimento di massa.
- **Risoluzione cromatografica** (equazione di Purnell; $R_s \ge 1.5$ per separazione alla linea di base):
$$R_s = \frac{2(t_{R,B} - t_{R,A})}{W_{b,A} + W_{b,B}} = \frac{\sqrt{N}}{4}\left(\frac{\alpha - 1}{\alpha}\right)\left(\frac{k_B}{1 + k_B}\right)$$

### 3.2 Confronto GC vs HPLC

| Caratteristica | Gascromatografia (GC) | Cromatografia Liquida (HPLC / UHPLC) |
| :--- | :--- | :--- |
| **Fase Mobile** | Gas inerte ($\text{He}, \text{H}_2, \text{N}_2$) | Liquido (acqua, MeOH, ACN, tamponi) — isocratica o a gradiente |
| **Analiti Idonei** | Volatili e termicamente stabili ($< 350\,^\circ\text{C}$) | Non volatili, termolabili, polari, biomolecole, polimeri |
| **Modalità Principale** | Colonne capillari rivestite (PDMS, PEG) | Fase inversa (**RP-HPLC**: colonna apolare C18, eluente polare) |
| **Rivelatori Tipici** | FID (universale organici), ECD (alogenati), MS | UV-Vis / DAD, Fluorescenza, RI, MS |

---

## 4. Spettrometria di Massa (GC-MS e LC-MS)

La spettrometria di massa misura il rapporto **massa/carica ($m/z$)** di ioni in fase gassosa sotto alto vuoto.

```mermaid
flowchart LR
    I[Introduzione Campione GC/LC] --> S[Sorgente di Ionizzazione EI / ESI / APCI]
    S --> A[Analizzatore di Massa Q / TOF / Orbitrap]
    A --> D[Rivelatore Moltiplicatore di Elettroni]
    D --> SP[Spettro di Massa: Intensità vs m/z]
```

### 4.1 Sorgenti di Ionizzazione
- **EI (Electron Ionization, 70 eV — tipica GC-MS)**: ionizzazione *hard*; produce radicali cationi $\text{M}^{+\bullet}$ e frammentazione riproducibile, ideale per ricerca in librerie spettrali (NIST).
- **ESI (Electrospray Ionization — tipica LC-MS)**: ionizzazione *soft* a pressione atmosferica; genera ioni pseudo-molecolari $[\text{M}+\text{H}]^+$ o $[\text{M}-\text{H}]^-$ e ioni multicarica $[\text{M}+z\text{H}]^{z+}$ per proteine/peptidi.

### 4.2 Analizzatori di Massa
- **Quadrupolo (Q) e Triplo Quadrupolo (QqQ)**: filtro di massa selettivo; in modalità **MS/MS (MRM)** offre massima sensibilità quantitativa in tracce.
- **Tempo di Volo (TOF)**: tutti gli ioni ricevono la stessa energia cinetica $z e V = \frac{1}{2}mv^2$, quindi il tempo di volo è $t = L\sqrt{\frac{m}{2zeV}}$ (alta risoluzione e velocità).
- **Orbitrap / FT-ICR**: altissima risoluzione ($R = m/\Delta m > 10^5$), determina la **massa esatta** e quindi la formula molecolare univoca.

---

## 5. Spettroscopia Atomica e Molecolare

### 5.1 Spettroscopia UV-Vis e Legge di Lambert-Beer
Le transizioni elettroniche di valenza ($\pi \to \pi^*$, $n \to \pi^*$, trasferimento di carica) assorbono tra $190$ e $800\text{ nm}$. La **legge di Lambert-Beer** mette in relazione l'assorbanza $A$ con la concentrazione $c$:
$$A = -\log_{10} T = \log_{10}\left(\frac{I_0}{I}\right) = \varepsilon \cdot b \cdot c$$
dove $\varepsilon$ è l'**assorbività molare** ($\text{L mol}^{-1}\text{ cm}^{-1}$) e $b$ è il cammino ottico ($\text{cm}$). Le assorbanze sono additive per miscele di specie non interagenti: $A(\lambda) = \sum_i \varepsilon_i(\lambda)\,b\,c_i$.
*Deviazioni dalla linearità*: elevate concentrazioni ($c > 0.01\text{ M}$), equilibri chimici dipendenti da $c$ (es. indicatori acido-base), luce policromatica o luce parassita (*stray light*).

### 5.2 Tecniche Strumentali Avanzate a Confronto

| Tecnica | Principio Fisico | Informazione Fornita | Sensibilità / Applicazione Tipica |
| :--- | :--- | :--- | :--- |
| **UV-Vis** | Assorbimento elettronico molecolare | Quantificazione cromofori, cinetica | $\text{ppm}$–$\text{sub-ppm}$; rapida, economica |
| **AAS** (Fiamma / Fornetto di Grafite) | Assorbimento atomico risonante (lampada a catodo cavo) | Analisi elementare metalli (1 elemento alla volta) | FAAS: $\text{ppm}$; GFAAS: $\text{ppb}$ ($\mu\text{g/L}$) |
| **ICP-MS** | Plasma ad accoppiamento induttivo ($\sim 8000\text{ K}$) + MS | Analisi multi-elementare e rapporti isotopici | **$\text{ppt}$ ($\text{ng/L}$)**; ultratracce, metalli pesanti |
| **Spettroscopia Raman** | Scattering anelastico di luce laser (variazione di **polarizzabilità**) | Modi vibrazionali simmetrici (complementare all'IR) | Analisi non distruttiva anche in acqua, polimeri, farmaci, beni culturali |
| **XRF** (Fluorescenza a Raggi X) | Emissione di raggi X caratteristici dopo espulsione di elettroni di *core* (K, L) | Composizione elementare ($Z \ge 11$) di solidi/polveri/leghe | $\text{ppm}$–$100\%$; **non distruttiva**, geologia, metallurgia, RoHS |

---

## 6. Esempio Numerico Svolto

**Problema**: Due picchi cromatografici in RP-HPLC hanno tempi di ritenzione $t_{R,A} = 6.20\text{ min}$ e $t_{R,B} = 6.80\text{ min}$, con tempo morto $t_M = 1.20\text{ min}$ e larghezze alla base $W_{b,A} = 0.38\text{ min}$ e $W_{b,B} = 0.42\text{ min}$. Calcolare $k_A$, $k_B$, $\alpha$, $N_B$ e la risoluzione $R_s$.

**Svolgimento:**
1. **Fattori di ritenzione**:
$$k_A = \frac{6.20 - 1.20}{1.20} = 4.17, \qquad k_B = \frac{6.80 - 1.20}{1.20} = 4.67$$
2. **Selettività**:
$$\alpha = \frac{k_B}{k_A} = \frac{4.67}{4.17} = 1.12$$
3. **Numero di piatti teorici per B**:
$$N_B = 16\left(\frac{6.80}{0.42}\right)^2 = 16 \times 262.13 \approx 4194\text{ piatti}$$
4. **Risoluzione**:
$$R_s = \frac{2(6.80 - 6.20)}{0.38 + 0.42} = \frac{1.20}{0.80} = 1.50$$
La risoluzione è esattamente $1.50$: i due picchi sono separati alla linea di base.
