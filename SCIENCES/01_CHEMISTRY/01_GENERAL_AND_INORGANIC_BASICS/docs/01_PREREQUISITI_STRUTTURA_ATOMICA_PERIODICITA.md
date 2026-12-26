# Capitolo 1 — Prerequisiti Matematici, Struttura Atomica e Tavola Periodica

## 1. Prerequisiti Matematici per la Chimica (Livello 0)

Prima di affrontare la chimica quantitativa è indispensabile padroneggiare tre strumenti matematici ricorrenti in ogni problema d'esame: **notazione scientifica e analisi dimensionale**, **logaritmi** ed **equazioni di secondo grado**.

### 1.1 Unità SI, Cifre Significative e Analisi Dimensionale
Il Sistema Internazionale (SI) definisce grandezze fondamentali usate costantemente in chimica:
- Massa: chilogrammo ($\text{kg}$), in laboratorio spesso grammo ($\text{g}$).
- Quantità di sostanza: mole ($\text{mol}$), con $N_A = 6{,}02214076 \times 10^{23}\ \text{mol}^{-1}$.
- Temperatura assoluta: kelvin ($\text{K}$), con $T(\text{K}) = t(^\circ\text{C}) + 273{,}15$.
- Pressione: pascal ($\text{Pa} = \text{N}\cdot\text{m}^{-2}$); conversioni essenziali: $1\ \text{atm} = 101\,325\ \text{Pa} = 1{,}01325\ \text{bar} = 760\ \text{mmHg (torr)}$.
- Energia: joule ($\text{J} = \text{kg}\cdot\text{m}^2\cdot\text{s}^{-2}$); $1\ \text{cal} = 4{,}184\ \text{J}$; $1\ \text{L}\cdot\text{atm} = 101{,}325\ \text{J}$.

**Regole delle cifre significative:**
- In **moltiplicazioni e divisioni**, il risultato mantiene il numero minimo di cifre significative tra i fattori.
- In **addizioni e sottrazioni**, il risultato mantiene il numero minimo di cifre decimali.
- Nel **logaritmo** $\log_{10}(x)$ (es. pH), il numero di **cifre decimali** della mantissa è uguale al numero di cifre significative di $x$ (es. $[\text{H}_3\text{O}^+] = 2{,}5 \times 10^{-4}\ \text{M}$ ha 2 c.s. $\Rightarrow \text{pH} = 3{,}60$ ha 2 decimali).

### 1.2 Logaritmi Decimali e Naturali
I logaritmi compaiono nel pH, nell'equazione di Nernst, in Clausius-Clapeyron e nella termodinamica ($\Delta G^\circ = -RT\ln K$):
$$\log_{10}(a \cdot b) = \log_{10} a + \log_{10} b, \qquad \log_{10}\!\left(\frac{a}{b}\right) = \log_{10} a - \log_{10} b, \qquad \log_{10}(a^n) = n\log_{10} a$$
Relazione fondamentale di cambio base tra logaritmo naturale ($\ln = \log_e$) e decimale ($\log_{10}$):
$$\ln(x) = \ln(10) \cdot \log_{10}(x) \approx 2{,}302585 \cdot \log_{10}(x)$$

> **Esempio numerico svolto (Logaritmi e pH):**
> Calcola $\text{pH} = -\log_{10}(3{,}2 \times 10^{-5})$ senza calcolatrice stimando $\log_{10}(3{,}2) \approx 0{,}505$.
> $$\text{pH} = -\big(\log_{10}(3{,}2) + \log_{10}(10^{-5})\big) = -(0{,}505 - 5) = 4{,}495 \approx 4{,}50$$

---

## 2. Struttura Atomica e Meccanica Quantistica di Base

### 2.1 Particelle Subatomiche e Isotopi
Un nuclide è indicato come ${}^A_Z\text{X}$, dove:
- $Z$ = **numero atomico** (numero di protoni; identifica l'elemento).
- $A = Z + N$ = **numero di massa** (protoni + neutroni).
- **Isotopi**: atomi con stesso $Z$ e diverso $N$ (es. $^{12}_6\text{C}$, $^{13}_6\text{C}$, $^{14}_6\text{C}$).
- La **massa atomica relativa** riportata in tavola periodica è la media ponderata sulle abbondanze isotopiche naturali $f_i$:
$$M_r = \sum_i f_i \, m_i$$

### 2.2 Quantizzazione dell'Energia e Modello di Bohr
La radiazione elettromagnetica obbedisce a $c = \lambda \nu$ ($c = 2{,}998 \times 10^8\ \text{m/s}$) e l'energia di un fotone (Planck-Einstein) è:
$$E = h\nu = \frac{hc}{\lambda}, \qquad h = 6{,}626 \times 10^{-34}\ \text{J}\cdot\text{s}$$
Per l'atomo di idrogeno (e ioni idrogenoidi con carica nucleare $Z$), i livelli energetici di Bohr sono:
$$E_n = -R_H \frac{Z^2}{n^2}, \qquad R_H = 2{,}179 \times 10^{-18}\ \text{J} = 13{,}6\ \text{eV}, \quad n = 1, 2, 3, \dots$$
Una transizione da $n_i$ a $n_f$ emette o assorbe un fotone di lunghezza d'onda data dalla formula di Rydberg:
$$\frac{1}{\lambda} = R_\infty Z^2 \left(\frac{1}{n_f^2} - \frac{1}{n_i^2}\right), \qquad R_\infty = 1{,}097 \times 10^7\ \text{m}^{-1}$$

### 2.3 Dualismo Onda-Particella, Heisenberg e Schrödinger
- **de Broglie**: ogni particella di massa $m$ e velocità $v$ possiede una lunghezza d'onda $\lambda = \frac{h}{mv}$.
- **Principio di indeterminazione di Heisenberg**: è impossibile determinare simultaneamente posizione $x$ e quantità di moto $p$ con precisione arbitraria:
$$\Delta x \cdot \Delta p \ge \frac{\hbar}{2} = \frac{h}{4\pi}$$
- **Equazione di Schrödinger** ($\hat{H}\psi = E\psi$): descrive gli elettroni mediante funzioni d'onda $\psi$ (**orbitali**); $|\psi(x,y,z)|^2$ rappresenta la densità di probabilità elettronica.

---

## 3. Numeri Quantici e Configurazioni Elettroniche

Ogni orbitale atomico è identificato univocamente da tre numeri quantici spaziali ($n, l, m_l$), mentre lo stato di un elettrone include lo spin ($m_s$):

| Numero Quantico | Simbolo | Valori Ammessi | Significato Fisico |
| :--- | :---: | :--- | :--- |
| **Principale** | $n$ | $1, 2, 3, \dots$ | Guscio energetico e dimensione media dell'orbitale |
| **Angolare (azimutale)** | $l$ | $0, 1, \dots, n-1$ | Sottoguscio e forma: $0=s$, $1=p$, $2=d$, $3=f$ |
| **Magnetico** | $m_l$ | $-l, \dots, 0, \dots, +l$ | Orientazione nello spazio ($2l+1$ orbitali per sottoguscio) |
| **Di spin** | $m_s$ | $+\tfrac{1}{2}, -\tfrac{1}{2}$ | Momento magnetico intrinseco dell'elettrone |

**Nodi orbitalici:**
- Numero totale di nodi = $n - 1$.
- Nodi angolari (piani/coni nodali) = $l$.
- Nodi radiali (superfici sferiche) = $n - l - 1$.

### Regole di Riempimento degli Orbitali
1. **Principio di Aufbau (regola di Madelung $n+l$)**: si riempiono prima gli orbitali con valore $(n+l)$ minore; a parità di $(n+l)$, prevale $n$ minore.
   Ordine: $1s < 2s < 2p < 3s < 3p < 4s < 3d < 4p < 5s < 4d < 5p < 6s < 4f < 5d < 6p < 7s$.
2. **Principio di esclusione di Pauli**: due elettroni nello stesso atomo non possono avere tutti e quattro i numeri quantici uguali (al massimo 2 elettroni per orbitale, con spin antiparalleli).
3. **Regola di Hund (massima molteplicità)**: negli orbitali degeneri (stessa energia, es. $2p_x, 2p_y, 2p_z$), gli elettroni si dispongono prima singolarmente con spin paralleli per minimizzare la repulsione interelettronica.

**Eccezioni celebri nei metalli di transizione** (stabilità di sottogusci $d$ semiriempiti $d^5$ o completi $d^{10}$):
- $\text{Cr}$ ($Z=24$): $[\text{Ar}]\,4s^1 3d^5$ (non $4s^2 3d^4$).
- $\text{Cu}$ ($Z=29$): $[\text{Ar}]\,4s^1 3d^{10}$ (non $4s^2 3d^9$).

> **Attenzione agli ioni dei metalli di transizione!** Quando un metallo di transizione si ionizza, perde **prima gli elettroni $ns$** rispetto ai $(n-1)d$.
> Esempio: $\text{Fe}$ ($Z=26$) è $[\text{Ar}]\,4s^2 3d^6 \implies \text{Fe}^{2+}$ è $[\text{Ar}]\,3d^6$ e $\text{Fe}^{3+}$ è $[\text{Ar}]\,3d^5$.

---

## 4. Tavola Periodica e Proprietà Periodiche

La tavola periodica riflette direttamente il riempimento dei blocchi $s, p, d, f$. Il motore fisico di quasi tutti gli andamenti periodici è la **carica nucleare efficace**:
$$Z_{\text{eff}} = Z - \sigma$$
dove $\sigma$ è la costante di schermo esercitata dagli elettroni interni (e parzialmente da quelli dello stesso guscio, stimabile con le **regole di Slater**).

```mermaid
flowchart TB
    ZEFF["Aumento di Z_eff lungo un periodo (→)\ne aumento di n lungo un gruppo (↓)"]
    ZEFF --> R["Raggio Atomico\nDiminuisce → | Aumenta ↓"]
    ZEFF --> EI["Energia di Ionizzazione (EI)\nAumenta → | Diminuisce ↓"]
    ZEFF --> AE["Affinità Elettronica (AE)\nPiù esotermica → | Meno esotermica ↓"]
    ZEFF --> EN["Elettronegatività (χ)\nAumenta → (max F = 3,98) | Diminuisce ↓"]
```

### Tabella Riassuntiva delle Proprietà Periodiche

| Proprietà | Definizione | Lungo il Periodo ($\to$) | Lungo il Gruppo ($\downarrow$) | Eccezioni / Note d'Esame |
| :--- | :--- | :---: | :---: | :--- |
| **Raggio atomico** | Metà distanza internucleare | $\downarrow$ | $\uparrow$ | Cationi $<$ atomo neutro $<$ anioni (serie isoelettroniche: raggio $\downarrow$ al crescere di $Z$) |
| **Energia di 1ª ionizzazione ($EI_1$)** | $\text{X}(g) \to \text{X}^+(g) + e^-$ | $\uparrow$ | $\downarrow$ | $\text{B} < \text{Be}$ (orbitale $2p$ più alto di $2s$); $\text{O} < \text{N}$ (repulsione di coppia in $2p^4$) |
| **Affinità elettronica ($AE$)** | $\text{X}(g) + e^- \to \text{X}^-(g)$ | Più negativa | Meno negativa | $\text{Cl}$ ha $AE$ più negativa di $\text{F}$ (forte repulsione elettronica nel piccolo guscio $2p$ di $\text{F}$) |
| **Elettronegatività ($\chi$)** | Capacità di attrarre $e^-$ di legame | $\uparrow$ | $\downarrow$ | Scala Pauling: $\text{F}(3{,}98) > \text{O}(3{,}44) > \text{Cl}(3{,}16) > \text{N}(3{,}04)$ |

### Esempio Numerico Svolto (Transizione di Bohr e Serie di Balmer)
**Problema:** Calcola la lunghezza d'onda $\lambda$ (in nm) del fotone emesso dall'atomo di idrogeno nella transizione da $n_i = 4$ a $n_f = 2$.
**Soluzione:**
$$\frac{1}{\lambda} = R_\infty \left(\frac{1}{2^2} - \frac{1}{4^2}\right) = 1{,}097 \times 10^7\ \text{m}^{-1} \left(\frac{1}{4} - \frac{1}{16}\right) = 1{,}097 \times 10^7 \cdot \frac{3}{16} = 2{,}057 \times 10^6\ \text{m}^{-1}$$
$$\lambda = \frac{1}{2{,}057 \times 10^6\ \text{m}^{-1}} = 4{,}86 \times 10^{-7}\ \text{m} = 486\ \text{nm} \quad (\text{riga blu-ciano } H_\beta \text{ nel visibile}).$$
