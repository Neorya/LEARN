# Capitolo 1 — Biochimica

La biochimica studia la struttura molecolare, le interazioni e le trasformazioni energetiche delle biomolecole che sostengono i sistemi viventi.

---

## 1. Amminoacidi, Proteine e Folding

### 1.1 Amminoacidi e Punto Isoelettrico ($\text{pI}$)
I 20 $\alpha$-amminoacidi proteinogenici (tutti in configurazione **L**, tranne la glicina achirale) possiedono un carbonio $\alpha$ legato a $-\text{NH}_3^+$, $-\text{COO}^-$, $-\text{H}$ e una catena laterale $-\text{R}$ (apolare, polare neutra, acida o basica). In soluzione acquosa esistono come **zwitterioni** al pH fisiologico ($7.4$).

Il **punto isoelettrico ($\text{pI}$)** è il pH al quale la carica netta media dell'amminoacido è zero:
- Per amminoacidi con catena laterale non ionizzabile: $\text{pI} = \frac{\text{p}K_{a1} + \text{p}K_{a2}}{2}$.
- Per amminoacidi acidi (Asp, Glu): media dei due $\text{p}K_a$ più bassi.
- Per amminoacidi basici (Lys, Arg, His): media dei due $\text{p}K_a$ più alti.

### 1.2 Gerarchia Strutturale (I–IV) e Folding Proteico
Il **legame peptidico** ($\text{C}-\text{N}$) ha carattere parziale di doppio legame ($\sim 40\%$) per risonanza, imponendo planarità e configurazione prevalentemente *trans*; gli angoli torsionali liberi sono $\phi$ ($\text{N}-\text{C}_\alpha$) e $\psi$ ($\text{C}_\alpha-\text{C}$), descritti dal **grafico di Ramachandran**.

| Livello | Definizione | Interazioni Stabilizzanti |
| :--- | :--- | :--- |
| **Primaria (I)** | Sequenza lineare degli amminoacidi (N-term $\to$ C-term) | Legami covalenti peptidici |
| **Secondaria (II)** | Motivi locali regolari: $\alpha$-elica ($3.6$ residui/giro), foglietto $\beta$ (parallelo/antiparallelo), $\beta$-turn | Legami a idrogeno dello scheletro polipeptidico |
| **Terziaria (III)** | Ripiegamento tridimensionale completo di una singola catena | **Effetto idrofobico** (forza trainante entropica), legami H, ponti salini, ponti disolfuro ($\text{S}-\text{S}$) |
| **Quaternaria (IV)** | Assemblaggio di più subunità polipeptidiche (es. Emoglobina $\alpha_2\beta_2$) | Interazioni non covalenti e ponti disolfuro intercatena |

- **Termodinamica del Folding**: il ripiegamento nativo è guidato dall'imbuto energetico (*folding funnel*, paradosso di Levinthal) con $\Delta G_{\text{fold}} = \Delta H_{\text{fold}} - T\Delta S_{\text{fold}} \approx -20\text{ a }-60\text{ kJ mol}^{-1}$ (stabilità marginale; la perdita di entropia conformazionale della catena è compensata dall'aumento entropico dell'acqua liberata dai residui idrofobici). In vivo, proteine **chaperon** (es. Hsp70, GroEL/GroES) prevengono l'aggregazione (fibrille amiloidi).

---

## 2. Cinetica Enzimatica e Inibizione

Dall'equazione di Michaelis-Menten $v = \frac{V_{\max}[\text{S}]}{K_M + [\text{S}]}$, la presenza di un **inibitore reversibile** $\text{I}$ (con costante di dissociazione $K_I$ o $K'_I$) modifica i parametri apparenti $V_{\max}^{\text{app}}$ e $K_M^{\text{app}}$:

| Tipo di Inibizione | Sito di Legame | $V_{\max}^{\text{app}}$ | $K_M^{\text{app}}$ | Equazione di Lineweaver-Burk |
| :--- | :--- | :---: | :---: | :--- |
| **Competitiva** | Solo enzima libero $\text{E}$ (sito attivo) | Invariata | Aumenta ($\alpha K_M$) | $\dfrac{1}{v} = \dfrac{\alpha K_M}{V_{\max}}\dfrac{1}{[\text{S}]} + \dfrac{1}{V_{\max}}$ |
| **Incompetitiva** | Solo complesso $\text{ES}$ | Diminuisce ($V_{\max}/\alpha'$) | Diminuisce ($K_M/\alpha'$) | Rette parallele |
| **Non competitiva pura** | $\text{E}$ ed $\text{ES}$ con pari affinità ($\alpha = \alpha'$) | Diminuisce ($V_{\max}/\alpha$) | Invariata | Intersezione sull'asse $1/[\text{S}]$ |

dove $\alpha = 1 + [\text{I}]/K_I$ e $\alpha' = 1 + [\text{I}]/K'_I$. Gli **enzimi allosterici** mostrano invece curve sigmoidali descritte dall'**equazione di Hill**: $\theta = \frac{[\text{S}]^{n_H}}{K_{0.5}^{n_H} + [\text{S}]^{n_H}}$ ($n_H > 1$: cooperatività positiva).

---

## 3. Carboidrati, Lipidi, Membrane e Acidi Nucleici

- **Carboidrati**: poliidrossialdeidi/chetoni $(\text{CH}_2\text{O})_n$. In soluzione ciclizzano formando emiacetali/emichetali ($\alpha/\beta$-anomeri, mutarotazione). Il legame **O-glicosidico** forma disaccaridi (saccarosio, lattosio) e polisaccaridi di riserva (amido, glicogeno: legami $\alpha(1\to 4)$ e ramificazioni $\alpha(1\to 6)$) o strutturali (cellulosa: legami $\beta(1\to 4)$).
- **Lipidi e Membrane Biologiche**: acidi grassi (saturi vs insaturi *cis*), trigliceridi (riserva energetica), fosfolipidi e sfingolipidi (molecole **anfipatiche** che si auto-assemblano in doppio strato lipidico). Il **modello a mosaico fluido** descrive la membrana come un fluido bidimensionale la cui fluidità è regolata da insaturazioni e **colesterolo** (tampone di fluidità).
- **Acidi Nucleici (DNA e RNA)**: polimeri di nucleotidi uniti da legami **fosfodiesterei** $3'\to 5'$. Nel DNA (desossiribosio) la doppia elica antiparallela B-DNA è stabilizzata da appaiamento di Watson-Crick ($\text{A}=\text{T}$: 2 legami H; $\text{G}\equiv\text{C}$: 3 legami H) e soprattutto da interazioni di *base stacking* ($\pi\text{-}\pi$). L'RNA (ribosio, uracile al posto della timina) è tipicamente a singolo filamento con strutture secondarie funzionali (mRNA, tRNA, rRNA, ribozimi).

---

## 4. Metabolismo Energetico e Produzione di ATP

L'ATP è la valuta energetica cellulare grazie all'idrolisi fortemente esoergonica del legame fosfoanidridico:
$$\text{ATP} + \text{H}_2\text{O} \longrightarrow \text{ADP} + \text{P}_i \qquad \Delta G^{\circ\prime} = -30.5\text{ kJ mol}^{-1} \quad (\Delta G_{\text{cell}} \approx -50\text{ kJ mol}^{-1})$$

```mermaid
flowchart LR
    G["Glucosio (C6)"] -- "Glicolisi (Citosol)\n+2 ATP, +2 NADH" --> P["2 Piruvato (C3)"]
    P -- "Piruvato Deidrogenasi\n+2 NADH, -2 CO2" --> AC["2 Acetil-CoA (C2)"]
    AC -- "Ciclo di Krebs (Matrice)\n+2 GTP, +6 NADH, +2 FADH2, -4 CO2" --> ETC["Catena Respiratoria\n(Membrana Mitoc. Interna)"]
    ETC -- "Gradiente Protonico Δp\nATP Sintasi" --> ATP["~30–32 ATP totali"]
```

### 4.1 Glicolisi (Citosol, anaerobica)
Ossida 1 molecola di glucosio a 2 piruvato in 10 reazioni (fase preparatoria: $-2\text{ ATP}$; fase di recupero: $+4\text{ ATP}, +2\text{ NADH}$). Reazione netta:
$$\text{Glucosio} + 2\,\text{NAD}^+ + 2\,\text{ADP} + 2\,\text{P}_i \longrightarrow 2\,\text{Piruvato} + 2\,\text{NADH} + 2\,\text{H}^+ + 2\,\text{ATP} + 2\,\text{H}_2\text{O}$$
Enzimi regolatori chiave (irreversibili): **esochinasi**, **fosfofruttochinasi-1 (PFK-1, punto di controllo principale)**, **piruvato chinasi**.

### 4.2 Ciclo di Krebs (Acido Citrico — Matrice Mitocondriale)
Ogni Acetil-CoA condensato con ossalacetato produce: $2\,\text{CO}_2$, $3\,\text{NADH}$, $1\,\text{FADH}_2$, $1\,\text{GTP (ATP)}$. Per 1 glucosio (2 Acetil-CoA) i valori raddoppiano.

### 4.3 Fosforilazione Ossidativa e Teoria Chemiosmotica (Mitchell)
Gli elettroni di $\text{NADH}$ (Complesso I) e $\text{FADH}_2$ (Complesso II) passano attraverso ubichinone (Q), Complesso III, citocromo $c$ e Complesso IV fino a ridurre $\text{O}_2$ a $\text{H}_2\text{O}$. I Complessi I, III e IV pompano protoni nello spazio intermembrana generando la **forza proton-motrice**:
$$\Delta p = \Delta \psi - \frac{2.303\,RT}{F}\Delta\text{pH}$$
Il rientro dei protoni attraverso l'**ATP sintasi ($F_O F_1$)** guida la sintesi di ATP ($\sim 2.5\text{ ATP/NADH}$ e $\sim 1.5\text{ ATP/FADH}_2$), portando la resa totale dell'ossidazione completa del glucosio a **30–32 molecole di ATP**.

---

## 5. Esempio Numerico Svolto

**Problema**: Calcolare il punto isoelettrico dell'acido glutammico ($\text{p}K_{a1}(\alpha\text{-COOH}) = 2.19$, $\text{p}K_{aR}(\gamma\text{-COOH}) = 4.25$, $\text{p}K_{a2}(\alpha\text{-NH}_3^+) = 9.67$) e la variazione di energia libera standard biochimica $\Delta G^{\circ\prime}$ per il trasferimento di 2 elettroni da $\text{NADH}$ ($E^{\circ\prime} = -0.320\text{ V}$) a $\text{O}_2$ ($E^{\circ\prime} = +0.816\text{ V}$), sapendo $F = 96485\text{ C mol}^{-1}$.

**Svolgimento:**
1. **Punto isoelettrico (Glu)**: la specie neutra (carica netta 0) si trova tra $\text{p}K_{a1}$ e $\text{p}K_{aR}$:
$$\text{pI} = \frac{2.19 + 4.25}{2} = 3.22$$
2. **Energia libera redox**:
$$\Delta E^{\circ\prime} = E^{\circ\prime}_{\text{accettore}} - E^{\circ\prime}_{\text{donatore}} = 0.816 - (-0.320) = +1.136\text{ V}$$
$$\Delta G^{\circ\prime} = -n F \Delta E^{\circ\prime} = -2 \times 96485 \times 1.136 = -219214\text{ J mol}^{-1} \approx -219.2\text{ kJ mol}^{-1}$$
Energia sufficiente per pompare 10 protoni e sintetizzare $\sim 2.5\text{ ATP}$!
