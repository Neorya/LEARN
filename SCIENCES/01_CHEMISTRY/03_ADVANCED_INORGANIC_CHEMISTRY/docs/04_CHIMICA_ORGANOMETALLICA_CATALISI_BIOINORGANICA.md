# Capitolo 4 — Chimica Organometallica, Catalisi e Bioinorganica

## 1. Chimica Organometallica e Regola dei 18 Elettroni

Un composto **organometallico** contiene almeno un legame diretto metallo–carbonio ($\text{M}-\text{C}$). Nei complessi dei metalli di transizione, il riempimento dei 9 orbitali di valenza ($1\,ns + 3\,np + 5\,(n-1)d$) porta alla **regola dei 18 elettroni** (equivalente della regola dell'ottetto): i complessi stabili raggiungono la configurazione del gas nobile successivo ($18\ e^-$ di valenza).

### Conteggio degli Elettroni (Metodo Neutro vs Ionico)
Nel **metodo neutro** (spesso il più rapido e meno soggetto a errori sugli stati di ossidazione):
- Il metallo contribuisce con il suo **numero di gruppo** (es. $\text{Cr}=6, \text{Fe}=8, \text{Rh}=9, \text{Ni}=10$).
- Leganti di tipo **L** (neutri, donatori di $2\ e^-$): $\text{CO}$, $\text{PR}_3$, $\text{NH}_3$, $\eta^2$-alchene.
- Leganti di tipo **X** (radicali neutri, donatori di $1\ e^-$): $\text{H}$, $\text{Cl}$, $\text{CH}_3$, $\text{Ph}$.
- Leganti poliapto ($\eta^n$, apticità = numero di atomi di C legati al metallo): $\eta^5\text{-Cp}$ ($\text{C}_5\text{H}_5$) dona **$5\ e^-$** (metodo neutro) o $6\ e^-$ come $\text{Cp}^-$ (metodo ionico); $\eta^6\text{-C}_6\text{H}_6$ dona **$6\ e^-$**.
- Carica del complesso: sottrai $1\ e^-$ per ogni carica $+$, aggiungi $1\ e^-$ per ogni carica $-$.
- **Legame metallo–metallo ($\text{M}-\text{M}$)**: conta $1\ e^-$ per ciascun metallo.

*Esempi:*
- $\text{Fe(CO)}_5$: $8 + 5(2) = 18\ e^-$.
- **Ferrocene** $[\text{Fe}(\eta^5\text{-Cp})_2]$: $8 + 2(5) = 18\ e^-$.
- **Complessi $d^8$ planari quadrati** (es. $\text{RhCl(PPh}_3)_3$, catalizzatore di Wilkinson): $9 + 1 + 3(2) = \mathbf{16\ e^-}$ (insaturi coordinativamente, ideali per la catalisi!).

### Retrodonazione $\pi$ nei Metallocarbonili ($\text{M}-\text{CO}$)
Il legame $\text{M}-\text{CO}$ è sinergico:
1. Donazione $\sigma$ dalla coppia solitaria del carbonio di $\text{CO}$ a un orbitale vuoto del metallo.
2. **Retrodonazione $\pi$** da un orbitale $d_\pi$ pieno del metallo all'orbitale **$\pi^*$ antilegante** di $\text{CO}$.
Conseguenza diagnostica in **spettroscopia IR**: maggiore è la retrodonazione (metalli ricchi di elettroni o carichi negativamente, es. $[\text{V(CO)}_6]^-$), più si indebolisce il legame $\text{C}\equiv\text{O}$ e più **diminuisce $\tilde{\nu}(\text{CO})$** rispetto a $\text{CO}$ libero ($2143\ \text{cm}^{-1}$).

---

## 2. Reazioni Elementari e Cicli Catalitici

Le quattro reazioni fondamentali che compongono ogni ciclo catalitico organometallico sono:
1. **Addizione Ossidativa (AO)**: $\text{M}^n + \text{A-B} \to \text{M}^{n+2}(\text{A})(\text{B})$ (stato di ossidazione $+2$, conteggio elettronico $+2$, richiede complesso insaturo $\le 16\ e^-$).
2. **Eliminazione Riduttiva (ER)**: inversa della AO (forma il legame $\text{A-B}$, stato di ossidazione $-2$, conteggio $-2$; richiede gruppi in *cis*).
3. **Inserzione Migratoria (1,1 o 1,2)**: un legante $\text{X}$ migra su un legante insaturo adiacente ($\text{CO}$ o alchene); stato di ossidazione invariato, conteggio $-2$.
4. **$\beta$-Eliminazione di Idruro**: inversa dell'inserzione 1,2; un alchile trasferisce un $\beta$-$\text{H}$ al metallo formando un alchene coordinato (richiede un sito vacante in *cis*!).

### Idrogenazione di Wilkinson ($\text{RhCl(PPh}_3)_3$)
Catalizza l'idrogenazione selettiva di alcheni poco ingombrati in condizioni blande ($25^\circ\text{C}$, $1\ \text{atm}\ \text{H}_2$):

```mermaid
flowchart LR
    W1["RhCl(PPh3)3 (16 e-)\n- PPh3"] --> W2["RhCl(PPh3)2 (14 e-)\n+ H2 (Addizione Ossidativa)"]
    W2 --> W3["Rh(III)H2Cl(PPh3)2 (16 e-)\n+ Alchene (Coordinazione)"]
    W3 --> W4["Inserzione Migratoria\n→ Alchil-idruro Rh(III)"]
    W4 --> W5["Eliminazione Riduttiva\n(- Alcano) → rigenera 14 e-"]
    W5 --> W2
```

### Polimerizzazione di Ziegler-Natta ($\text{TiCl}_4 / \text{AlEt}_3$)
Produce polietilene ad alta densità (HDPE) e polipropilene **isotattico** (Premio Nobel 1963, Ziegler e Natta). Il sito attivo è un centro $\text{Ti(IV)}$-alchile elettrofilo con un sito di coordinazione vacante (meccanismo **Cossee-Arlman**):
1. Coordinazione $\eta^2$ dell'olefina al sito vacante su $\text{Ti}$.
2. **Inserzione migratoria 1,2** della catena polimerica crescente sul doppio legame coordinato, rigenerando un sito vacante pronto per il monomero successivo.

---

## 3. Chimica Bioinorganica

Circa un terzo di tutte le proteine sono **metalloproteine** che sfruttano le proprietà redox, acide di Lewis o di coordinazione di ioni metallici essenziali ($\text{Fe, Zn, Cu, Mg, Mo, Mn}$):

| Sistema Biologico | Metallo / Sito Attivo | Funzione e Meccanismo Chiave |
| :--- | :--- | :--- |
| **Emoglobina / Mioglobina** | $\text{Fe(II)}$ in anello porfirinico (eme $b$) | Trasporto/riserva reversibile di $\text{O}_2$. Il legame di $\text{O}_2$ converte $\text{Fe(II)}$ da **HS** (fuori piano) a **LS** (in piano), tirando l'istidina prossimale e inducendo l'**effetto cooperativo** (curva sigmoide). |
| **Citocromi e Cluster $\text{Fe-S}$** | Eme ($\text{Fe}^{2+}/\text{Fe}^{3+}$) o $\text{Fe}_4\text{S}_4$ | Trasferimento elettronico nella catena respiratoria e fotosintesi (senza rompere legami). |
| **Anidrasi Carbonica** | $\text{Zn}^{2+}$ tetraedrico ($d^{10}$, 3 His + $\text{H}_2\text{O}$) | Acido di Lewis fortissimo: abbassa il $pK_a$ di $\text{H}_2\text{O}$ coordinata da $15{,}7$ a $\sim 7$, generando $\text{Zn-OH}^-$ nucleofilo che idrata $\text{CO}_2 \to \text{HCO}_3^-$ a $10^6\ \text{s}^{-1}$. |
| **Nitrogenasi** | Cofattore $\text{FeMo-co}$ ($\text{MoFe}_7\text{S}_9\text{C}$) | Riduzione biologica di $\text{N}_2$ a $\text{NH}_3$ a $T$ e $P$ ambiente ($8e^- + 8\text{H}^+ + 16\text{ATP}$). |
| **Cisplatino** (*farmaco*) | *cis*-$[\text{PtCl}_2(\text{NH}_3)_2]$ | Farmaco antitumorale: idrolisi dei due $\text{Cl}^-$ in cellula e legame chelante a due guanine adiacenti del DNA, piegando la doppia elica e inducendo apoptosi. |
