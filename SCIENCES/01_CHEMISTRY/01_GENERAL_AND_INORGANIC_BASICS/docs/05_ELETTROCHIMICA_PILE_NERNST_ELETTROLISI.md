# Capitolo 5 — Elettrochimica: Celle Galvaniche, Equazione di Nernst ed Elettrolisi

## 1. Celle Galvaniche (Pile) e Potenziali Standard

Una **cella galvanica** trasforma l'energia chimica di una reazione redox spontanea ($\Delta G < 0$) in lavoro elettrico.
- **Anodo (polo negativo $-$)**: sede dell'**ossidazione** (cede elettroni al circuito esterno).
- **Catodo (polo positivo $+$)**: sede della **riduzione** (riceve elettroni dal circuito esterno).
- **Ponte salino**: mantiene l'elettroneutralità delle semicelle facendo migrare anioni verso l'anodo e cationi verso il catodo.

**Notazione IUPAC di cella** (esempio Pila Daniell):
$$\text{Zn}(s) \mid \text{Zn}^{2+}(aq, 1\ \text{M}) \parallel \text{Cu}^{2+}(aq, 1\ \text{M}) \mid \text{Cu}(s)$$
(Anodo a sinistra, catodo a destra; $|$ indica interfaccia di fase, $\parallel$ indica il ponte salino).

```mermaid
flowchart LR
    AN["ANODO (-)\nZn(s) → Zn²⁺ + 2e⁻\n(Ossidazione)"] -- "Flusso di elettroni (e⁻)\nnel filo esterno" --> CAT["CATODO (+)\nCu²⁺ + 2e⁻ → Cu(s)\n(Riduzione)"]
    CAT -. "Ponte salino: anioni → anodo\ncationi → catodo" .-> AN
```

### Potenziali Standard di Riduzione ($E^\circ$)
Misurati a $298{,}15\ \text{K}$, $1\ \text{M}$ e $1\ \text{bar}$ rispetto all'**elettrodo standard a idrogeno (SHE)**: $2\text{H}^+(1\ \text{M}) + 2e^- \rightleftharpoons \text{H}_2(1\ \text{bar})$, con $E^\circ \equiv 0{,}00\ \text{V}$.
- Più $E^\circ$ è **positivo**, più la specie ossidata è un **forte ossidante** (tende a ridursi, es. $\text{F}_2/\text{F}^-$, $+2{,}87\ \text{V}$).
- Più $E^\circ$ è **negativo**, più la specie ridotta è un **forte riducente** (tende a ossidarsi, es. $\text{Li}^+/\text{Li}$, $-3{,}04\ \text{V}$).

La forza elettromotrice standard della cella è:
$$E^\circ_{\text{cella}} = E^\circ_{\text{catodo}} - E^\circ_{\text{anodo}}$$
> **Regola fondamentale:** $E^\circ$ è una grandezza **intensiva**: se si moltiplica una semireazione per un fattore stechiometrico, $E^\circ$ **non si moltiplica**!

---

## 2. Termodinamica delle Celle ed Equazione di Nernst

Il legame tra potenziale di cella, energia libera di Gibbs e costante di equilibrio $K$ è:
$$\Delta G = -n F E_{\text{cella}}, \qquad \Delta G^\circ = -n F E^\circ_{\text{cella}} = -RT \ln K$$
dove $n$ è il numero di moli di elettroni trasferiti nella reazione bilanciata e $F = 96\,485\ \text{C}\cdot\text{mol}^{-1}$ è la costante di Faraday.

### Equazione di Nernst (Condizioni Non Standard)
Sostituendo $\Delta G = \Delta G^\circ + RT\ln Q$ si ottiene l'**equazione di Nernst**:
$$E_{\text{cella}} = E^\circ_{\text{cella}} - \frac{RT}{nF}\ln Q$$
A $298{,}15\ \text{K}$ ($25^\circ\text{C}$), convertendo in logaritmo decimale ($\frac{2{,}3026\,RT}{F} = 0{,}05916\ \text{V}$):
$$E_{\text{cella}} = E^\circ_{\text{cella}} - \frac{0{,}0592}{n}\log_{10} Q$$
All'equilibrio chimico la pila è scarica ($E_{\text{cella}} = 0$ e $Q = K$), quindi:
$$E^\circ_{\text{cella}} = \frac{0{,}0592}{n}\log_{10} K \quad \Longleftrightarrow \quad K = 10^{\frac{n E^\circ_{\text{cella}}}{0{,}0592}}$$

**Pile a concentrazione:** usano la stessa coppia redox in entrambe le semicelle ma a concentrazioni diverse ($E^\circ_{\text{cella}} = 0$). Il potenziale deriva solo dal gradiente di concentrazione: la semicella più diluita funge da anodo e quella più concentrata da catodo.

---

## 3. Elettrolisi e Leggi di Faraday

In una **cella elettrolitica**, una sorgente esterna di tensione forza una reazione redox **non spontanea** ($\Delta G > 0$, $E_{\text{cella}} < 0$):
- L'**anodo** è comunque sede dell'**ossidazione**, ma qui è collegato al polo **positivo ($+$)**.
- Il **catodo** è sempre sede della **riduzione**, ma è collegato al polo **negativo ($-$)**.
- Per far avvenire l'elettrolisi serve una tensione applicata $V_{\text{app}} > |E_{\text{cella}}| + \eta$ (dove $\eta$ è la **sovratensione**, particolarmente rilevante per lo sviluppo di gas come $\text{O}_2$ e $\text{H}_2$).

### Leggi di Faraday dell'Elettrolisi
La carica totale $Q$ che attraversa la cella con corrente costante $I$ per un tempo $t$ è $Q = I \cdot t$. Le moli di elettroni sono $n_{e^-} = \frac{I \cdot t}{F}$, e la massa $m$ di sostanza depositata o consumata è:
$$m = \frac{I \cdot t \cdot M}{z \cdot F}$$
dove $M$ è la massa molare e $z$ è il numero di elettroni scambiati per mole di sostanza (es. $z = 2$ per $\text{Cu}^{2+} + 2e^- \to \text{Cu}$, $z = 3$ per $\text{Al}^{3+} + 3e^- \to \text{Al}$).

### Esempio Numerico Svolto (Nernst e Costante di Equilibrio)
**Problema:** Data la cella $\text{Zn}(s) \mid \text{Zn}^{2+}(0{,}010\ \text{M}) \parallel \text{Ag}^+(0{,}10\ \text{M}) \mid \text{Ag}(s)$ a $25^\circ\text{C}$, con $E^\circ(\text{Ag}^+/\text{Ag}) = +0{,}80\ \text{V}$ e $E^\circ(\text{Zn}^{2+}/\text{Zn}) = -0{,}76\ \text{V}$, calcola $E^\circ_{\text{cella}}$ ed $E_{\text{cella}}$.
**Soluzione:**
Reazione bilanciata ($n = 2$): $\text{Zn}(s) + 2\text{Ag}^+(aq) \to \text{Zn}^{2+}(aq) + 2\text{Ag}(s)$.
1. $E^\circ_{\text{cella}} = +0{,}80 - (-0{,}76) = +1{,}56\ \text{V}$.
2. Quoziente di reazione: $Q = \frac{[\text{Zn}^{2+}]}{[\text{Ag}^+]^2} = \frac{0{,}010}{(0{,}10)^2} = \frac{0{,}010}{0{,}010} = 1{,}0$.
3. $E_{\text{cella}} = 1{,}56 - \frac{0{,}0592}{2}\log_{10}(1{,}0) = 1{,}56\ \text{V}$.
*(Nota: se $[\text{Ag}^+]$ fosse stata $1{,}0\ \text{M}$, $Q = 0{,}010 \implies E = 1{,}56 - 0{,}0296(-2) = 1{,}62\ \text{V}$.)*
